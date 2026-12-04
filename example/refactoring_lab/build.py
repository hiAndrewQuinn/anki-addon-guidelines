"""Build the current walkthrough, or package one of its Git checkpoints."""

import argparse
from pathlib import Path
import subprocess
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
PACKAGE = HERE / "guidelines_legacy_audit"
SHIPPING_FILES = ("__init__.py", "manifest.json", "rules.json")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--ref", help="Package a walkthrough commit from this repository")
    args = parser.parse_args()
    files = {}
    for name in SHIPPING_FILES:
        path = PACKAGE / name
        files[name] = (
            subprocess.check_output(
                ["git", "show", f"{args.ref}:{path.relative_to(REPO).as_posix()}"],
                cwd=REPO,
            ) if args.ref else path.read_bytes()
        )
    with ZipFile(args.archive, "w") as archive:
        for name, data in files.items():
            entry = ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            archive.writestr(entry, data, ZIP_DEFLATED)


if __name__ == "__main__":
    main()
