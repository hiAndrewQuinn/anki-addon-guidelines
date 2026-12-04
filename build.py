"""Render the published page from its plain Markdown source."""

from html import escape
from pathlib import Path
import re
from string import Template

from markdown import Markdown
from markdown.extensions.toc import slugify

ROOT = Path(__file__).resolve().parent
SITE = ROOT / "docs"
HOME = SITE / "llms.txt"
BASE_URL = "https://hiandrewquinn.github.io/anki-addon-guidelines/"


def build(source_path: Path = HOME) -> str:
    source = source_path.read_text(encoding="utf-8")
    is_home = source_path == HOME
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
        body = renderer.reset().convert(body)
        body = re.sub(r'href="((?:guides/)?[\w-]+)\.md(?=[#"])', r'href="\1.html', body)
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
        title_first=escape(title_first),
        title_last=escape(title_last),
        summary=escape(summary.removeprefix("> ")),
        introduction=renderer.reset().convert(introduction),
        contents="\n".join(contents),
        chapters="\n".join(sections),
    )


def output_path(source_path: Path) -> Path:
    return SITE / "index.html" if source_path == HOME else source_path.with_suffix(".html")


if __name__ == "__main__":
    for source_path in [HOME, *sorted((SITE / "guides").glob("*.md"))]:
        output_path(source_path).write_text(build(source_path), encoding="utf-8")
