"""Bundle the compatibility runner and its runnable release exercise."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


HERE = Path(__file__).resolve().parent
DOWNLOADS = HERE.parent / "docs" / "downloads"
SCRIPTS = (
    "README.md", "run.py", "kit_profile.py", "probe.py", "example_probe.py",
    "example-config.json", "example-expected-config.json", "failure_probe.py", "audio_failure_probe.py",
)
FIXTURES = (
    "tag_normalizer_v1.ankiaddon", "tag_normalizer_v2.ankiaddon",
    "guidelines_demo.apkg", "guidelines_edge_cases.apkg", "guidelines_pronunciation.apkg",
    "guidelines_pronunciation.ankiaddon",
)


if __name__ == "__main__":
    with ZipFile(DOWNLOADS / "anki-compatibility-kit.zip", "w") as archive:
        files = [(name, HERE / "compatibility_kit" / name) for name in SCRIPTS]
        files += [(f"fixtures/{name}", DOWNLOADS / name) for name in FIXTURES]
        for name, file in sorted(files):
            info = ZipInfo(f"anki-compatibility-kit/{name}", date_time=(2026, 1, 1, 0, 0, 0))
            archive.writestr(info, file.read_bytes(), ZIP_DEFLATED)
