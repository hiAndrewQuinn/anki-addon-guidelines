"""Render the published page from its plain Markdown source."""

from html import escape
from pathlib import Path
import json
import re
from string import Template

from markdown import Markdown
from markdown.extensions.toc import slugify

ROOT = Path(__file__).resolve().parent
SITE = ROOT / "docs"
HOME = SITE / "llms.txt"
CASE_STUDIES = SITE / "case-studies"
CASE_FINDING_KIND = r"(?:[A-Za-z][A-Za-z -]* )?([Dd]efect|[Rr]isk)|Good example|Compatibility note"
CASE_FINDING_EVIDENCE = r"Observed in source|Observed at runtime|Hypothesis"
CASE_REDIRECTS = {
    "guides/case-review-heatmap.html": "../case-studies/case-review-heatmap.html",
    "guides/failure-cases.html": "../case-studies/failure-cases.html",
}
BASE_URL = "https://hiandrewquinn.github.io/anki-addon-guidelines/"


def render_markdown(renderer: Markdown, text: str, is_case_study: bool) -> str:
    html = renderer.reset().convert(text)
    html = re.sub(
        r'href="((?:\.\.?/)?(?:(?:guides|case-studies)/)?[\w-]+)\.md(?=[#"])',
        r'href="\1.html',
        html,
    )
    return render_case_content(html) if is_case_study else html


def render_case_content(html: str) -> str:
    sources = []

    label_pattern = re.compile(r"<p><strong>(Sources|Hypothesis)</strong></p>")

    def render_note(match: re.Match[str]) -> str:
        content = match.group(1).strip()
        if not label_pattern.match(content):
            return match.group(0)
        # Python Markdown can join adjacent labeled block quotes into one element.
        parts = label_pattern.split(content)
        notes = []
        for label, body in zip(parts[1::2], parts[2::2], strict=True):
            if label == "Hypothesis":
                notes.append(
                    '<aside class="case-hypothesis" aria-label="Hypothesis">'
                    '<p class="case-hypothesis-label" aria-hidden="true">Hypothesis</p>'
                    f"{body}</aside>"
                )
            elif source_list := re.fullmatch(r"\s*<ul>(.*?)</ul>\s*", body, flags=re.DOTALL):
                sources.append(source_list.group(1))
            else:
                notes.append(f"<blockquote><p><strong>{label}</strong></p>{body}</blockquote>")
        return "\n".join(notes)

    reading = re.sub(r"<blockquote>(.*?)</blockquote>", render_note, html, flags=re.DOTALL).strip()
    reading = re.sub(
        rf"<p><strong>({CASE_FINDING_KIND})</strong> · <strong>({CASE_FINDING_EVIDENCE})</strong></p>",
        lambda match: (
            '<p class="case-finding">'
            f'<strong class="case-finding-kind {slugify(match.group(2) or match.group(1), "-")}">'
            f'{match.group(1)}</strong> <span class="case-finding-evidence">{match.group(3)}</span></p>'
        ),
        reading,
    )
    reading = reading.replace(
        "<p><strong>Why it matters.</strong>",
        '<p class="case-significance"><strong>Why it matters.</strong>',
    )
    if not reading and not sources:
        return ""
    rail = ""
    if sources:
        rail = (
            '<aside class="case-sources" aria-label="Sources">'
            '<p class="case-sources-label" aria-hidden="true">Sources</p>'
            f'<ul>{"".join(sources)}</ul></aside>'
        )
    return f'<div class="case-content">\n<div class="case-reading">\n{reading}\n</div>\n{rail}\n</div>'


def build(source_path: Path = HOME) -> str:
    source = source_path.read_text(encoding="utf-8")
    is_home = source_path == HOME
    is_case_study = source_path.parent == CASE_STUDIES
    opening, *chapters = re.split(r"^## ", source, flags=re.MULTILINE)
    title, opening = opening.removeprefix("# ").split("\n\n", 1)
    summary, introduction = opening.split("\n\n", 1)
    agent_prompt = ""
    if is_home:
        prompt_block, introduction = introduction.split("\n\n", 1)
        agent_prompt = prompt_block.removeprefix("```text\n").removesuffix("\n```")
    renderer = Markdown(extensions=["fenced_code", "sane_lists", "tables"])
    contents = []
    sections = []
    number = 0

    for chapter in chapters:
        heading, body = chapter.split("\n\n", 1)
        anchor = slugify(heading, "-")
        heading = escape(heading)
        body = render_markdown(renderer, body, is_case_study)
        for label in ("Avoid", "Prefer"):
            body = body.replace(
                f"<p><strong>{label}</strong> — ",
                f'<p class="example-caption {label.lower()}"><strong>{label}</strong> ',
            )

        marker = ""
        if is_home and '<p class="example-caption avoid">' in body:
            number += 1
            marker = f'<span class="principle-number" aria-hidden="true">{number:02}</span>'
        contents.append(f'<li><a href="#{anchor}">{marker}<span>{heading}</span></a></li>')
        sections.append(
            f'<section class="chapter" aria-labelledby="{anchor}">'
            f'<h2 id="{anchor}">{marker}{heading}'
            f'<a class="permalink" href="#{anchor}" aria-label="Link to {heading}">#</a>'
            f'</h2>\n{body}\n</section>'
        )

    template_name = "page.html" if is_home else "guide.html"
    template = Template((ROOT / template_name).read_text(encoding="utf-8"))
    title_first, title_last = title.rsplit(" ", 1)
    return template.substitute(
        title=escape(title),
        agent_prompt=escape(agent_prompt),
        canonical=BASE_URL + output_path(source_path).relative_to(SITE).as_posix(),
        markdown_file=escape(source_path.name),
        body_class=' class="case-page"' if is_case_study else "",
        article_class="guide case-study" if is_case_study else "guide",
        section_id="case-studies" if is_case_study else "technical-guides",
        section_title="Case studies" if is_case_study else "Technical guides",
        section_title_lower="case studies" if is_case_study else "technical guides",
        title_first=escape(title_first),
        title_last=escape(title_last),
        summary=escape(summary.removeprefix("> ")),
        introduction=render_markdown(renderer, introduction, is_case_study),
        contents="\n".join(contents),
        chapters="\n".join(sections),
    )


def output_path(source_path: Path) -> Path:
    return SITE / "index.html" if source_path == HOME else source_path.with_suffix(".html")


def render_redirect(target: str) -> str:
    href = escape(target, quote=True)
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Case study moved</title>
  <link rel="canonical" href="{href}">
  <script>location.replace({json.dumps(target)} + location.search + location.hash);</script>
  <meta http-equiv="refresh" content="0; url={href}">
</head>
<body>
  <p><a href="{href}">Read the case study at its new address.</a></p>
</body>
</html>
"""


def rendered_pages():
    for source in [HOME, *sorted(SITE.glob("guides/*.md")), *sorted(CASE_STUDIES.glob("*.md"))]:
        yield output_path(source), build(source)
    for name, target in CASE_REDIRECTS.items():
        yield SITE / name, render_redirect(target)


if __name__ == "__main__":
    for path, html in rendered_pages():
        path.write_text(html, encoding="utf-8")
