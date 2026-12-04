"""Build the two add-on archives and synthetic deck for the worked example."""

from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from anki.collection import Collection, DeckIdLimit, ExportAnkiPackageOptions

HERE = Path(__file__).resolve().parent
DOWNLOADS = HERE.parent / "docs" / "downloads"
PACKAGES = {
    "guidelines_tag_normalizer": (
        "__init__.py", "backend.py", "collection.py", "manifest.json", "planner.py",
        "ui.py", "workflow.py",
    ),
    "guidelines_conflict_fixture": ("__init__.py", "fixture.py", "manifest.json"),
}
DEMO_NOTES = (
    ("Legacy tag only", ("guidelines_demo::legacy",)),
    ("Legacy tag plus an unrelated tag", ("guidelines_demo::legacy", "reading")),
    ("Legacy and destination tags", ("guidelines_demo::legacy", "guidelines_demo::current")),
    ("Already normalized", ("guidelines_demo::current",)),
    ("Unrelated tag only", ("listening",)),
)


def build_addon(package, files, destination):
    with ZipFile(destination, "w") as archive:
        for name in sorted(files):
            info = ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            archive.writestr(info, (HERE / package / name).read_bytes(), ZIP_DEFLATED)


def build_deck(destination):
    with TemporaryDirectory(prefix="anki-guidelines-deck-") as directory:
        col = Collection(str(Path(directory) / "collection.anki2"))
        try:
            deck_id = col.decks.id("Anki Guidelines Demo")
            notetype = col.models.by_name("Basic")
            for index, (front, tags) in enumerate(DEMO_NOTES, start=1):
                note = col.new_note(notetype)
                note.guid = f"AgGuides{index:02}"
                note["Front"] = front
                note["Back"] = (
                    "Synthetic note for testing Anki add-on behavior."
                    "<!-- anki-guidelines-fixture -->"
                )
                note.tags = [*tags, "guidelines_demo::fixture"]
                col.add_note(note, deck_id)
            col.export_anki_package(
                out_path=str(destination),
                options=ExportAnkiPackageOptions(legacy=True),
                limit=DeckIdLimit(deck_id=deck_id),
            )
        finally:
            col.close()


if __name__ == "__main__":
    DOWNLOADS.mkdir(exist_ok=True)
    for package, files in PACKAGES.items():
        build_addon(package, files, DOWNLOADS / f"{package}.ankiaddon")
    build_deck(DOWNLOADS / "guidelines_demo.apkg")
