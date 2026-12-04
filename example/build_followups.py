"""Package the optional reviewer demo, upgrade exercise, and fixture decks."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from anki.collection import Collection, DeckIdLimit, ExportAnkiPackageOptions

from build_artifacts import DOWNLOADS, HERE, PACKAGES, build_addon


AUDIO = HERE / "guidelines_pronunciation" / "audio"
TAG_NORMALIZER = HERE / "guidelines_tag_normalizer"


def build_upgrade(version):
    config_help = (
        "Set `preview_limit` to an integer from 1 to 1000."
        if version == 1 else
        "Set `preview.limit` to an integer from 1 to 1000. Keep the compatibility fields."
    )
    manifest = json.loads((TAG_NORMALIZER / "manifest.json").read_text())
    manifest.update(human_version=f"{version}.0.0", mod=version)
    files = {
        file: (TAG_NORMALIZER / file).read_bytes()
        for file in PACKAGES[TAG_NORMALIZER.name]
    }
    files["__init__.py"] += b"""
    from .edition import register_edition
    register_edition()
"""
    files.update({
        "manifest.json": json.dumps(manifest).encode(),
        "config.json": b'{"preview_limit": 1000}',
        "config.md": config_help.encode(),
        "edition_version.py": f"EDITION = {version}\n".encode(),
        "user_files/personal.txt": b"Edit this file to rehearse preserving user data.\n",
    })
    for name in ("edition.py", "migration.py", "updates.py"):
        files[name] = (HERE / "upgrade" / name).read_bytes()

    destination = DOWNLOADS / f"tag_normalizer_v{version}.ankiaddon"
    with ZipFile(destination, "w") as archive:
        for name, data in sorted(files.items()):
            archive.writestr(ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0)), data, ZIP_DEFLATED)


def add_note(collection, deck, guid, model, fields, tags):
    note = collection.new_note(model)
    note.guid = guid
    for name, value in fields.items():
        note[name] = value
    note.tags = list(tags)
    collection.add_note(note, deck)


def pronunciation_notes(collection, deck):
    model = collection.models.by_name("Basic")
    media = collection.media.write_data("guidelines-kiitos.wav", (AUDIO / "kiitos.wav").read_bytes())
    for word, answer in (("terve", "Hello."), ("kiitos", f"Thank you. [sound:{media}]")):
        add_note(collection, deck, f"Guides-{word}", model, {
            "Front": word,
            "Back": f"{answer}<!-- guidelines-pronunciation:{word} -->",
        }, ("guidelines_demo::pronunciation",))


def edge_cases(collection, deck):
    model = collection.models.by_name("Basic")
    cloze = collection.models.by_name("Cloze")
    reversed_model = collection.models.by_name("Basic (and reversed card)")
    custom = collection.models.copy(model)
    collection.models.rename_field(custom, custom["flds"][0], "Term")
    collection.models.update_dict(custom)
    add_note(collection, deck, "GuidesCloze", cloze, {
        "Text": "{{c1::First}} and {{c2::second}}", "Back Extra": "Two cards share one note",
    }, ("guidelines_edge::cloze",))
    add_note(collection, deck, "GuidesReverse", reversed_model, {
        "Front": "Two directions", "Back": "One note",
    }, ("guidelines_edge::reversed",))
    add_note(collection, deck, "GuidesAbsent", model, {
        "Front": "Missing audio on purpose", "Back": "[sound:guidelines-missing-demo.wav]",
    }, ("guidelines_edge::missing", "ääni::日本語"))
    add_note(collection, deck, "GuidesRenamed", custom, {
        "Term": "Renamed field", "Back": "No field named Front",
    }, ("guidelines_edge::renamed",))
    for index in range(1001):
        add_note(collection, deck, f"GuidesLarge{index:04}", model, {
            "Front": f"Large selection fixture {index + 1}", "Back": "Synthetic",
        }, ("guidelines_edge::large", "guidelines_demo::legacy"))


def export_deck(filename, title, populate, *, media):
    with TemporaryDirectory(prefix="guidelines-followups-") as directory:
        collection = Collection(str(Path(directory) / "collection.anki2"))
        try:
            deck = collection.decks.id(title)
            populate(collection, deck)
            collection.export_anki_package(
                out_path=str(DOWNLOADS / filename),
                options=ExportAnkiPackageOptions(with_media=media, legacy=True),
                limit=DeckIdLimit(deck_id=deck),
            )
        finally:
            collection.close()


if __name__ == "__main__":
    build_addon("guidelines_pronunciation", (
        "__init__.py", "model.py", "review.py", "manifest.json",
        "audio/terve.wav", "audio/kiitos.wav",
    ), DOWNLOADS / "guidelines_pronunciation.ankiaddon")
    for edition in (1, 2):
        build_upgrade(edition)
    export_deck("guidelines_pronunciation.apkg", "Guidelines Pronunciation Demo", pronunciation_notes, media=True)
    export_deck("guidelines_edge_cases.apkg", "Guidelines Edge Cases", edge_cases, media=False)
