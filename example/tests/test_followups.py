from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from anki.collection import Collection, ImportAnkiPackageOptions, ImportAnkiPackageRequest

from guidelines_pronunciation.model import MARKER, Render, get_capability, valid_result
from upgrade.migration import migrate
from upgrade.updates import MAX_METADATA_BYTES, available_release


class FollowupTests(unittest.TestCase):
    def test_returning_to_the_same_card_cannot_reuse_a_render(self):
        old = Render(1, 7, "terve")
        current = Render(2, 7, "terve")
        self.assertFalse(valid_result(old, current, 7, True))
        self.assertFalse(valid_result(current, current, 7, False))
        self.assertTrue(valid_result(current, current, 7, True))

    def test_capability_uses_plain_snapshots_and_has_explicit_version(self):
        self.assertIsNone(get_capability(2))
        lookup = get_capability(1)
        self.assertEqual(lookup(((1, ("hello", MARKER.format("terve"))), (2, ("other",)))), ((1, "terve"),))

    def test_migration_preserves_both_releases_and_downgrade_edits(self):
        upgraded = migrate({"preview_limit": 7, "custom": True})
        self.assertEqual(upgraded["preview"]["limit"], 7)
        self.assertTrue(upgraded["custom"])
        upgraded["preview"]["limit"] = 9
        updated = migrate(upgraded)
        self.assertEqual(updated["preview_limit"], 9)
        updated["preview_limit"] = 13
        self.assertEqual(migrate(updated)["preview"]["limit"], 13)

    def test_update_metadata_is_bounded_and_typed(self):
        def opener(data):
            def open_fixture(_url, timeout):
                return BytesIO(data)

            return open_fixture
        self.assertEqual(available_release(1, opener(b'{"version":2}')), 2)
        self.assertIsNone(available_release(2, opener(b'{"version":2}')))
        for invalid in (b'{"version":true}', b"malformed", b" " * (MAX_METADATA_BYTES + 1)):
            with self.assertRaises(ValueError):
                available_release(1, opener(invalid))


class FixtureTests(unittest.TestCase):
    def test_portable_audio_and_edge_cases(self):
        downloads = Path(__file__).resolve().parents[2] / "docs" / "downloads"
        with TemporaryDirectory() as directory:
            collection = Collection(str(Path(directory) / "collection.anki2"))
            try:
                for name in ("guidelines_pronunciation.apkg", "guidelines_edge_cases.apkg"):
                    collection.import_anki_package(ImportAnkiPackageRequest(
                        package_path=str(downloads / name), options=ImportAnkiPackageOptions(),
                    ))
                portable = collection.find_notes("Front:kiitos")[0]
                self.assertIn("[sound:guidelines-kiitos.wav]", collection.get_note(portable)["Back"])
                self.assertTrue((Path(collection.media.dir()) / "guidelines-kiitos.wav").is_file())
                self.assertFalse((Path(collection.media.dir()) / "guidelines-missing-demo.wav").exists())
                for tag in ("cloze", "reversed"):
                    query = f"tag:guidelines_edge::{tag}"
                    self.assertEqual(len(collection.find_cards(query)), 2)
                    self.assertEqual(len(collection.find_notes(query)), 1)
                renamed = collection.find_notes("tag:guidelines_edge::renamed")[0]
                self.assertIn("Term", collection.get_note(renamed).keys())
                self.assertNotIn("Front", collection.get_note(renamed).keys())
                self.assertEqual(len(collection.find_notes("tag:guidelines_edge::large")), 1001)
            finally:
                collection.close()
