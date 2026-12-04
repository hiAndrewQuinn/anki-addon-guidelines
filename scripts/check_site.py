"""Check the tracked Pages output without modifying it or contacting external sites."""

from collections import Counter
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path, PurePosixPath
import posixpath
import stat
import subprocess
import sys
from urllib.parse import unquote, urljoin, urlsplit
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from build import BASE_URL, HOME, SITE, build, output_path  # noqa: E402

DOWNLOADS = "downloads/"
BASE = urlsplit(BASE_URL)


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = Counter()
        self.references = []
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if "id" in attributes:
            self.ids[attributes["id"]] += 1
        for attribute in ("href", "src", "aria-labelledby", "aria-describedby", "for"):
            if attributes.get(attribute):
                self.references.append((attribute, attributes[attribute], self.getpos()[0]))


def published_files(errors):
    result = subprocess.check_output(["git", "ls-files", "--stage", "-z"], cwd=ROOT)
    files = set()
    for entry in result.decode().split("\0"):
        if not entry:
            continue
        metadata, name = entry.split("\t", 1)
        if name.startswith("skills/") and not name.startswith("skills/anki-addon-audit/"):
            errors.append(f"{name}: skill is outside the public skills allowlist")
        if not name.startswith("docs/"):
            continue
        if metadata.split()[0] != "100644" or (ROOT / name).is_symlink():
            errors.append(f"{name}: Pages files must be regular, non-executable files")
        elif not (ROOT / name).is_file():
            errors.append(f"{name}: tracked Pages file is missing")
        else:
            files.add(name.removeprefix("docs/"))
    for path in SITE.rglob("*"):
        if path.is_file() and path.relative_to(SITE).as_posix() not in files:
            errors.append(f"{path.relative_to(ROOT)}: file is outside the tracked Pages tree")
    return files


def check_pages(files, errors):
    expected = set()
    sources = [HOME, *sorted(SITE.glob("guides/*.md"))]
    for source in sources:
        name = output_path(source).relative_to(SITE).as_posix()
        expected.add(name)
        if name not in files or (SITE / name).read_bytes() != build(source).encode("utf-8"):
            errors.append(f"docs/{name}: missing or stale output. Run python build.py")
    pages = {name: Page(SITE / name) for name in sorted(files) if name.endswith(".html")}
    for name in pages.keys() - expected:
        errors.append(f"docs/{name}: HTML has no Markdown source")
    for name, page in pages.items():
        for anchor, count in page.ids.items():
            if count > 1:
                errors.append(f"docs/{name}: duplicate id {anchor!r}")
        for attribute, value, line in page.references:
            location = f"docs/{name}:{line}"
            if attribute in {"aria-labelledby", "aria-describedby", "for"}:
                for anchor in value.split():
                    if anchor not in page.ids:
                        errors.append(f"{location}: missing {attribute} target {anchor!r}")
                continue
            url = urlsplit(urljoin(urljoin(BASE_URL, name), value))
            if url.scheme not in {"http", "https"} or url.netloc != BASE.netloc:
                continue
            path = unquote(url.path)
            if not path.startswith(BASE.path):
                errors.append(f"{location}: URL falls outside the Pages project: {value}")
                continue
            target = posixpath.normpath(path.removeprefix(BASE.path))
            if path.endswith("/"):
                target = str(PurePosixPath(target, "index.html"))
            if target not in files:
                errors.append(f"{location}: missing local target {value}")
            elif url.fragment and target in pages and unquote(url.fragment) not in pages[target].ids:
                errors.append(f"{location}: missing fragment {value}")


def check_downloads(files, errors):
    for name in sorted(files):
        if not name.startswith(DOWNLOADS):
            continue
        path = SITE / name
        if path.suffix in {".ankiaddon", ".apkg", ".zip"}:
            with ZipFile(path) as archive:
                members = archive.namelist()
                if len(set(members)) != len(members) or archive.testzip() is not None:
                    errors.append(f"docs/{name}: duplicate or corrupt ZIP members")
                for member in archive.infolist():
                    parts = PurePosixPath(member.filename).parts
                    if (
                        member.filename.startswith(("/", "\\"))
                        or "\\" in member.filename
                        or ":" in member.filename
                        or ".." in parts
                        or "__pycache__" in parts
                        or stat.S_ISLNK(member.external_attr >> 16)
                    ):
                        errors.append(f"docs/{name}: invalid ZIP member {member.filename!r}")
                if path.suffix == ".ankiaddon":
                    if not {"__init__.py", "manifest.json"}.issubset(members):
                        errors.append(f"docs/{name}: missing root add-on entry point or manifest")
                    else:
                        json.loads(archive.read("manifest.json"))
        if path.suffix == ".json":
            report = json.loads(path.read_text(encoding="utf-8"))
            for entry in report.get("artifacts", {}).values():
                artifact = f"{DOWNLOADS}{entry['archive']}"
                if artifact not in files:
                    errors.append(f"docs/{name}: missing evidence artifact {artifact}")
                elif hashlib.sha256((SITE / artifact).read_bytes()).hexdigest() != entry["sha256"]:
                    errors.append(f"docs/{name}: SHA-256 mismatch for {artifact}")


def main():
    errors = []
    files = published_files(errors)
    check_pages(files, errors)
    check_downloads(files, errors)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"Checked {len(files)} published files, generated HTML, local links, and downloads.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
