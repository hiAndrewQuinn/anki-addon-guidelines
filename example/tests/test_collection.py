from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from anki.collection import (
    Collection, DeckIdLimit, ExportAnkiPackageOptions,
    ImportAnkiPackageOptions, ImportAnkiPackageRequest,
)

from guidelines_tag_normalizer.collection import (
    CollectionScope, PreviewStale, PreviewTooLarge, apply_edits, read_snapshots,
)
from guidelines_tag_normalizer.planner import SOURCE_TAG, TARGET_TAG, plan_tags


class CollectionTests(unittest.TestCase):
    def setUp(self):
        self.folder = TemporaryDirectory(prefix="anki-guidelines-test-")
        self.addCleanup(self.folder.cleanup)
        self.col = Collection(str(Path(self.folder.name) / "collection.anki2"))
        self.addCleanup(self.col.close)
        self.scope = CollectionScope(self.col)
        self.ids = tuple(self.add_note(name) for name in ("First", "Second"))

    def add_note(self, front):
        note = self.col.new_note(self.col.models.by_name("Basic"))
        note["Front"] = front
        note.tags = [SOURCE_TAG, "unrelated"]
        self.col.add_note(note, self.col.decks.id("Default"))
        return note.id

    def preview(self):
        return plan_tags(read_snapshots(self.col, self.ids, self.scope))

    def test_snapshot_budget_rejects_large_input(self):
        with patch("guidelines_tag_normalizer.collection.MAX_TAG_TEXT", 10):
            with self.assertRaises(PreviewTooLarge):
                self.preview()

    def test_apply_batch_undo_and_repeat(self):
        before = self.preview()
        apply_edits(self.col, before, self.scope)
        self.assertEqual(self.preview(), ())
        self.assertIn(TARGET_TAG, self.col.get_note(self.ids[0]).tags)
        self.col.undo()
        self.assertEqual(self.preview(), before)

    def test_conflict_prevents_the_entire_batch(self):
        plan = self.preview()
        second = self.col.get_note(self.ids[1])
        second.add_tag("guidelines_demo::conflict")
        self.col.update_note(second)

        with self.assertRaisesRegex(PreviewStale, "tags changed"):
            apply_edits(self.col, plan, self.scope)
        self.assertIn(SOURCE_TAG, self.col.get_note(self.ids[0]).tags)
        self.assertIn("guidelines_demo::conflict", self.col.get_note(self.ids[1]).tags)

    def test_notes_outside_the_approved_plan_are_left_untouched(self):
        second = self.col.get_note(self.ids[1])
        second.remove_tag(SOURCE_TAG)
        self.col.update_note(second)
        plan = self.preview()
        self.assertEqual(len(plan), 1)
        second.add_tag(SOURCE_TAG)
        self.col.update_note(second)

        apply_edits(self.col, plan, self.scope)
        self.assertIn(TARGET_TAG, self.col.get_note(self.ids[0]).tags)
        self.assertIn(SOURCE_TAG, self.col.get_note(self.ids[1]).tags)

    def test_unrelated_field_change_survives(self):
        plan = self.preview()
        first = self.col.get_note(self.ids[0])
        first["Back"] = "New field content"
        self.col.update_note(first)
        apply_edits(self.col, plan, self.scope)
        self.assertEqual(self.col.get_note(self.ids[0])["Back"], "New field content")

    def test_missing_note_and_retired_collection_reject_writes(self):
        plan = self.preview()
        self.col.remove_notes([self.ids[1]])
        with self.assertRaisesRegex(PreviewStale, "no longer exists"):
            apply_edits(self.col, plan, self.scope)
        self.assertIn(SOURCE_TAG, self.col.get_note(self.ids[0]).tags)
        self.scope.invalidate()
        with self.assertRaisesRegex(PreviewStale, "collection changed"):
            apply_edits(self.col, plan, self.scope)

    def test_plan_cannot_cross_profiles(self):
        other = Collection(str(Path(self.folder.name) / "other.anki2"))
        try:
            with self.assertRaisesRegex(PreviewStale, "collection changed"):
                apply_edits(other, self.preview(), self.scope)
        finally:
            other.close()

    def test_restore_pre_edit_export_to_an_empty_collection(self):
        export = Path(self.folder.name) / "before.apkg"
        self.col.export_anki_package(
            out_path=str(export),
            options=ExportAnkiPackageOptions(legacy=True),
            limit=DeckIdLimit(deck_id=self.col.decks.id("Default")),
        )
        apply_edits(self.col, self.preview(), self.scope)
        restored = Collection(str(Path(self.folder.name) / "restored.anki2"))
        try:
            restored.import_anki_package(ImportAnkiPackageRequest(
                package_path=str(export), options=ImportAnkiPackageOptions(),
            ))
            self.assertEqual(len(restored.find_notes(f"tag:{SOURCE_TAG}")), 2)
            self.assertFalse(restored.find_notes(f"tag:{TARGET_TAG}"))
        finally:
            restored.close()

    def test_fixture_deck_imports_with_only_synthetic_notes(self):
        deck = Path(__file__).resolve().parents[2] / "docs" / "downloads" / "guidelines_demo.apkg"
        self.col.import_anki_package(ImportAnkiPackageRequest(
            package_path=str(deck),
            options=ImportAnkiPackageOptions(),
        ))
        self.assertEqual(len(self.col.find_notes("tag:guidelines_demo::fixture")), 5)
        self.assertEqual(len(self.col.find_notes(
            "tag:guidelines_demo::fixture tag:guidelines_demo::legacy"
        )), 3)
