"""Render the published page from its plain Markdown source."""

from html import escape
from pathlib import Path
import re
from string import Template

from markdown import Markdown
from markdown.extensions.toc import slugify

ROOT = Path(__file__).resolve().parent
SITE = ROOT / "docs"


def build() -> str:
    source = (SITE / "llms.txt").read_text(encoding="utf-8")
    opening, *chapters = re.split(r"^## ", source, flags=re.MULTILINE)
    title, opening = opening.removeprefix("# ").split("\n\n", 1)
    summary, introduction = opening.split("\n\n", 1)
    renderer = Markdown(extensions=["fenced_code", "sane_lists"])
    contents = []
    sections = []
    number = 0

    for chapter in chapters:
        heading, body = chapter.split("\n\n", 1)
        anchor = slugify(heading, "-")
        heading = escape(heading)
        body = renderer.reset().convert(body)
        for label in ("Avoid", "Prefer"):
            body = body.replace(
                f"<p><strong>{label}</strong> — ",
                f'<p class="example-caption {label.lower()}"><strong>{label}</strong> ',
            )

        marker = ""
        if '<p class="example-caption avoid">' in body:
            number += 1
            marker = f'<span class="principle-number" aria-hidden="true">{number:02}</span>'
        contents.append(f'<li><a href="#{anchor}">{marker}<span>{heading}</span></a></li>')
        sections.append(
            f'<section class="chapter" aria-labelledby="{anchor}">'
            f'<h2 id="{anchor}">{marker}{heading}'
            f'<a class="permalink" href="#{anchor}" aria-label="Link to {heading}">#</a>'
            f'</h2>\n{body}\n</section>'
        )

    template = Template((ROOT / "page.html").read_text(encoding="utf-8"))
    title_first, title_last = title.rsplit(" ", 1)
    return template.substitute(
        title=escape(title),
        title_first=escape(title_first),
        title_last=escape(title_last),
        summary=escape(summary.removeprefix("> ")),
        introduction=renderer.reset().convert(introduction),
        contents="\n".join(contents),
        chapters="\n".join(sections),
    )


if __name__ == "__main__":
    (SITE / "index.html").write_text(build(), encoding="utf-8")
