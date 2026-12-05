"""Check the tracked Pages output without modifying it or contacting external sites."""

from collections import Counter
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path, PurePosixPath
import posixpath
import re
import stat
import subprocess
import sys
from urllib.parse import unquote, urljoin, urlsplit
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from build import (  # noqa: E402
    BASE_URL,
    CASE_FINDING_EVIDENCE,
    CASE_FINDING_KIND,
    CASE_REDIRECTS,
    CASE_STUDIES,
    SITE,
    rendered_pages,
)

DOWNLOADS = "downloads/"
BASE = urlsplit(BASE_URL)
CASE_SECTION = CASE_STUDIES.relative_to(ROOT)
CASE_NAME = re.compile(r"case-[a-z0-9]+(?:-[a-z0-9]+)*\.(?:md|html)")
CASE_TITLE = re.compile(r"\bcase (?:stud(?:y|ies)|reviews?)\b", re.IGNORECASE)
SYNTHETIC_CASES = {"failure-cases.md", "failure-cases.html"}
FINDING_LABEL = re.compile(rf"\*\*(?:{CASE_FINDING_KIND})\*\* · \*\*(?:{CASE_FINDING_EVIDENCE})\*\*")
FINDING_MARKER = re.compile(rf"^\*\*(?:{CASE_FINDING_KIND}|{CASE_FINDING_EVIDENCE})\b", re.MULTILINE)
WHY_IT_MATTERS = re.compile(r"\*\*Why it matters\.\*\*[ \t]+\S")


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


def tracked_files():
    result = subprocess.check_output(["git", "ls-files", "--stage", "-z"], cwd=ROOT)
    tracked = {}
    for entry in result.decode().split("\0"):
        if entry:
            metadata, name = entry.split("\t", 1)
            tracked[name] = metadata.split()[0]
    return tracked


def published_files(tracked, errors):
    files = set()
    for name, mode in tracked.items():
        if name.startswith("skills/") and not name.startswith("skills/anki-addon-audit/"):
            errors.append(f"{name}: skill is outside the public skills allowlist")
        if not name.startswith("docs/"):
            continue
        if mode != "100644" or (ROOT / name).is_symlink():
            errors.append(f"{name}: Pages files must be regular, non-executable files")
        elif not (ROOT / name).is_file():
            errors.append(f"{name}: tracked Pages file is missing")
        else:
            files.add(name.removeprefix("docs/"))
    for path in SITE.rglob("*"):
        if path.is_file() and path.relative_to(SITE).as_posix() not in files:
            errors.append(f"{path.relative_to(ROOT)}: file is outside the tracked Pages tree")
    return files


def check_case_studies(tracked, errors):
    studies = set()
    records = {}
    redirects = {"docs/" + name for name in CASE_REDIRECTS}
    for name, mode in tracked.items():
        path = Path(name)
        if path.parts[0] == "case-studies":
            listed = len(path.parts) == 2 and re.fullmatch(r"[0-9]+\.json", path.name)
            unlisted = (
                path.parent == Path("case-studies/unlisted")
                and path.suffix == ".json"
                and CASE_NAME.fullmatch(f"case-{path.stem}.md")
            )
            if (
                not (listed or unlisted)
                or mode != "100644" or (ROOT / path).is_symlink() or not (ROOT / path).is_file()
            ):
                errors.append(f"{name}: use case-studies/<ankiweb-id>.json or case-studies/unlisted/<slug>.json")
                continue
            try:
                record = json.loads((ROOT / path).read_text(encoding="utf-8"))
            except (OSError, ValueError):
                errors.append(f"{name}: invalid case metadata JSON")
                continue
            if (
                not isinstance(record, dict)
                or type(record.get("schema_version")) is not int
                or record["schema_version"] != 1
                or "ankiweb_id" not in record
                or record["ankiweb_id"] != (path.stem if listed else None)
                or (unlisted and ("listing_url" not in record or record["listing_url"] is not None))
            ):
                errors.append(f"{name}: case metadata must declare schema version 1 and the appropriate listing identity")
                continue
            guide = record.get("guide")
            directory, _, filename = guide.rpartition("/") if isinstance(guide, str) else ("", "", "")
            if directory != CASE_SECTION.as_posix() or not filename.endswith(".md") or not CASE_NAME.fullmatch(filename):
                errors.append(f"{name}: guide must point to docs/case-studies/case-<slug>.md")
                continue
            if unlisted and filename != f"case-{path.stem}.md":
                errors.append(f"{name}: unlisted metadata filename must match the study slug")
                continue
            if guide in records:
                errors.append(f"{name}: {guide} already has metadata in {records[guide]}")
            records[guide] = name
        elif path.is_relative_to(CASE_SECTION):
            if path.parent != CASE_SECTION or not (CASE_NAME.fullmatch(path.name) or path.name in SYNTHETIC_CASES):
                errors.append(f"{name}: the case-study section accepts case Markdown and generated HTML only")
            elif path.suffix == ".md" and path.name not in SYNTHETIC_CASES:
                studies.add(name)
        elif name not in redirects:
            if (
                "case-studies" in path.parts
                or path.name.casefold().startswith(("case-", "case_"))
                or path.name in SYNTHETIC_CASES
            ):
                errors.append(f"{name}: put case-study pages in docs/case-studies/")
            elif mode == "100644" and (ROOT / path).is_file() and not (ROOT / path).is_symlink():
                check_misplaced_case_content(path, errors)
    for study in sorted(studies - records.keys()):
        errors.append(f"{study}: missing case study metadata")
    for study in sorted(records.keys() - studies):
        errors.append(f"{records[study]}: {study} does not name a tracked case-study source")

    for study in sorted(studies):
        path = ROOT / study
        if not path.is_symlink() and path.is_file():
            errors.extend(check_case_findings(study, path.read_text(encoding="utf-8")))


def check_case_findings(name, text):
    errors = []
    introduction, *sections = re.split(r"^## ([^\n]+)$", text, flags=re.MULTILINE)
    if FINDING_MARKER.search(introduction):
        errors.append(f"{name}: place findings in their own level-two sections")
    finding_count = 0
    for index, (heading, content) in enumerate(zip(sections[::2], sections[1::2], strict=True)):
        location = f"{name} [{heading}]"
        if index == 0 and heading == "Source and release evidence":
            if FINDING_MARKER.search(content):
                errors.append(f"{location}: place findings in their own level-two sections")
            continue
        finding_count += 1
        paragraphs = re.split(r"\n[ \t]*\n", content.strip(), maxsplit=2)
        label = paragraphs[0]
        why = paragraphs[1] if len(paragraphs) > 1 else ""
        details = paragraphs[2] if len(paragraphs) > 2 else ""
        if not FINDING_LABEL.fullmatch(label):
            errors.append(f"{location}: start with a finding tag and evidence label")
        if not WHY_IT_MATTERS.match(why):
            errors.append(f"{location}: follow the labels with a nonempty **Why it matters.** paragraph")
        if FINDING_MARKER.search(details):
            errors.append(f"{location}: place each finding in its own level-two section")
    if finding_count == 0:
        errors.append(f"{name}: add at least one labeled finding")
    return errors


def check_misplaced_case_content(path, errors):
    if path.suffix.lower() == ".md":
        with (ROOT / path).open(encoding="utf-8") as source:
            title = next((line for line in source if line.startswith("# ")), "")
        if CASE_TITLE.search(title):
            errors.append(f"{path}: put case-study pages in docs/case-studies/")
    elif path.suffix.lower() == ".json":
        try:
            record = json.loads((ROOT / path).read_text(encoding="utf-8"))
        except ValueError:
            return  # The JSON pre-commit hook reports malformed JSON.
        if isinstance(record, dict) and {"ankiweb_id", "guide", "source_commit"} <= record.keys():
            errors.append(f"{path}: put case metadata in case-studies/<ankiweb-id>.json")


def check_pages(files, errors):
    expected = set()
    for path, html in rendered_pages():
        name = path.relative_to(SITE).as_posix()
        expected.add(name)
        if name not in files or path.read_bytes() != html.encode("utf-8"):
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
    tracked = tracked_files()
    files = published_files(tracked, errors)
    check_case_studies(tracked, errors)
    if not errors:
        check_pages(files, errors)
        check_downloads(files, errors)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"Checked {len(files)} published files, generated HTML, local links, and downloads.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
