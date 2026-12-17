"""Smoke-test case studies in a browser before publishing Pages."""

import os
from pathlib import Path
import re

from playwright.sync_api import expect, sync_playwright

SITE = Path(__file__).resolve().parents[1] / "docs"
LEGACY_LINKS = {
    "case-review-heatmap.html": "preserve-browser-search-ownership",
    "failure-cases.html": "a-sound-plays-on-the-next-card",
}
FINDINGS = {
    "case-extended-editor-for-field.html": 4,
    "case-anki-mcp-server.html": 3,
    "case-add-table.html": 4,
    "case-button-colours.html": 3,
    "case-ankibrain.html": 3,
    "case-ankiwebview-inspector.html": 3,
    "case-symbols-as-you-type.html": 4,
    "case-advanced-browser.html": 3,
    "case-review-heatmap.html": 5,
}


def check_layout(page, filename, viewport_width):
    page.set_viewport_size({"width": viewport_width, "height": 900})
    response = page.goto((SITE / "case-studies" / filename).as_uri())
    assert response and response.ok, f"Could not load {filename}"
    expect(page.get_by_role("main").get_by_role("heading", level=1)).to_be_visible()
    assert page.evaluate(
        "document.documentElement.scrollWidth <= document.documentElement.clientWidth"
    ), f"{filename} overflows at {viewport_width}px"

    rails = page.get_by_role("complementary", name="Sources", exact=True)
    expect(rails.first).to_be_visible()
    for rail in rails.all():
        link = rail.get_by_role("link").first
        expect(link).to_be_visible()
        assert rail.evaluate(
            """(rail, wide) => {
                const prose = rail.previousElementSibling.getBoundingClientRect();
                const sources = rail.getBoundingClientRect();
                return wide ? sources.left >= prose.right
                    : sources.top >= prose.bottom;
            }""",
            viewport_width >= 1152,
        ), f"{filename} source placement is incorrect at {viewport_width}px"

    if filename in FINDINGS:
        findings = page.locator(".case-finding")
        expect(findings).to_have_count(FINDINGS[filename])
        for finding in findings.all():
            expect(finding.locator(".case-finding-kind")).to_be_visible()
            expect(finding.locator(".case-finding-evidence")).to_have_text("Observed in source")
            why = finding.locator("+ .case-significance")
            expect(why).to_be_visible()
            expect(why).to_have_text(re.compile(r"^Why it matters\. .+"))

    if filename == "case-ankibrain.html":
        expect(page.get_by_role("complementary", name="Hypothesis", exact=True)).to_have_count(2)

    if filename in {
        "case-add-table.html",
        "case-anki-mcp-server.html",
        "case-ankiwebview-inspector.html",
        "case-button-colours.html",
        "case-extended-editor-for-field.html",
        "case-symbols-as-you-type.html",
    }:
        expect(page.get_by_role("complementary", name="Hypothesis", exact=True)).to_have_count(1)

    if filename == "case-review-heatmap.html":
        hypotheses = page.get_by_role("complementary", name="Hypothesis", exact=True)
        expect(hypotheses).to_have_count(3)
        expect(rails.get_by_role("link", name="Daily aggregation", exact=True)).to_be_visible()
        expect(rails.get_by_role("link", name="Anki search context", exact=True)).to_be_visible()
        for hypothesis in hypotheses.all():
            expect(hypothesis).to_be_visible()
            assert hypothesis.evaluate(
                """(element) => {
                    const style = getComputedStyle(element);
                    return parseFloat(style.borderInlineStartWidth) > 0
                        && style.backgroundColor !== 'rgba(0, 0, 0, 0)';
                }"""
            ), f"{filename} hypothesis callout is unstyled"

    first_source = rails.first.get_by_role("link").first
    assert first_source.evaluate("link => link.tabIndex === 0")
    first_source.focus()
    expect(first_source).to_be_focused()


def check_legacy_links(page):
    for filename, anchor in LEGACY_LINKS.items():
        page.goto(f"{(SITE / 'guides' / filename).as_uri()}?from=legacy#{anchor}")
        page.wait_for_url(re.compile(rf"/case-studies/{re.escape(filename)}\?from=legacy#{anchor}$"))
        expect(page.locator(":target")).to_have_attribute("id", anchor)


def main():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel=os.environ.get("GUIDELINES_BROWSER_CHANNEL"))
        page = browser.new_page(color_scheme="dark")
        page.set_default_timeout(5000)
        page_errors = []
        page.on("pageerror", lambda error: page_errors.append(str(error)))
        for width in (320, 390, 900, 1152, 1440):
            for filename in sorted(FINDINGS.keys() | LEGACY_LINKS.keys()):
                check_layout(page, filename, width)
        page.emulate_media(color_scheme="light")
        for filename in FINDINGS:
            check_layout(page, filename, 1440)
        check_legacy_links(page)
        assert not page_errors, page_errors
        browser.close()
    print("Checked case-study finding labels, layout, source link focus, and legacy redirects.")


if __name__ == "__main__":
    main()
