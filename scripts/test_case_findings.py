"""Regression cases for the publication gate on add-on findings."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from check_site import check_case_findings, check_case_studies

PAGE = "docs/case-studies/case-example.md"
LABEL = "**Compatibility defect** · **Observed in source**"
WHY = "**Why it matters.** A companion's action may disappear from the menu."


class CaseFindingTests(unittest.TestCase):
    def check(self, *sections):
        title = "# Case study of Example\n\n> Study summary.\n\n"
        return check_case_findings(PAGE, title + "\n\n".join(sections))

    def test_valid_findings_and_source_context(self):
        for label in (
            LABEL,
            "**Performance risk** · **Hypothesis**",
            "**Good example** · **Observed at runtime**",
            "**Compatibility note** · **Observed in source**",
        ):
            with self.subTest(label=label):
                self.assertEqual(self.check(
                    "## Source and release evidence\n\nPinned archive.",
                    f"## Browser menu\n\n{label}\n\n{WHY}",
                ), [])

    def test_missing_or_unrecognized_labels(self):
        for label in ("**Observed in source**", "**Observation** · **Observed in source**",
                      "**Compatibility defect**", "**Compatibility defect** · **Observed in tests**"):
            with self.subTest(label=label):
                errors = self.check(f"## Browser menu\n\n{label}\n\n{WHY}")
                self.assertIn(f"{PAGE} [Browser menu]: start with a finding tag and evidence label", errors)

    def test_missing_empty_or_misplaced_explanation(self):
        for why in ("Technical detail.", "**Why it matters.**", f"Technical detail.\n\n{WHY}"):
            with self.subTest(why=why):
                errors = self.check(f"## Browser menu\n\n{LABEL}\n\n{why}")
                self.assertTrue(any("nonempty **Why it matters.** paragraph" in error for error in errors))

    def test_second_finding_without_its_own_section(self):
        for label in (LABEL, "**Observed in source.** The row bypasses the callback."):
            with self.subTest(label=label):
                errors = self.check(f"## Browser menu\n\n{LABEL}\n\n{WHY}\n\n{label}")
                self.assertTrue(any("own level-two section" in error for error in errors))

    def test_context_cannot_replace_finding_sections(self):
        errors = self.check(f"## Source and release evidence\n\n{LABEL}\n\n{WHY}")
        self.assertTrue(any("own level-two sections" in error for error in errors))
        self.assertIn(f"{PAGE}: add at least one labeled finding", errors)

    def test_untagged_additional_section_fails(self):
        errors = self.check(
            f"## Browser menu\n\n{LABEL}\n\n{WHY}",
            "## Extra result\n\nAn additional outcome.",
        )
        self.assertIn(f"{PAGE} [Extra result]: start with a finding tag and evidence label", errors)


class CaseMetadataTests(unittest.TestCase):
    def test_listing_identity_matches_metadata_path(self):
        for record_path, ankiweb_id, listing_url, expected in (
            ("case-studies/123.json", "123", "https://ankiweb.net/shared/info/123", None),
            ("case-studies/123.json", None, None, "listing identity"),
            ("case-studies/unlisted/example.json", None, None, None),
            ("case-studies/unlisted/example.json", "1", None, "listing identity"),
            ("case-studies/unlisted/example.json", None, "https://ankiweb.net/shared/info/1", "listing identity"),
            ("case-studies/unlisted/other.json", None, None, "must match the study slug"),
        ):
            with self.subTest(record_path=record_path, ankiweb_id=ankiweb_id, listing_url=listing_url):
                with TemporaryDirectory() as workdir, patch("check_site.ROOT", Path(workdir)):
                    root = Path(workdir)
                    study = root / PAGE
                    study.parent.mkdir(parents=True)
                    study.write_text(f"# Example\n\n## Finding\n\n{LABEL}\n\n{WHY}\n", encoding="utf-8")
                    metadata = root / record_path
                    metadata.parent.mkdir(parents=True)
                    metadata.write_text(json.dumps({
                        "schema_version": 1,
                        "ankiweb_id": ankiweb_id,
                        "listing_url": listing_url,
                        "guide": PAGE,
                    }), encoding="utf-8")
                    errors = []
                    check_case_studies({PAGE: "100644", record_path: "100644"}, errors)
                if expected is None:
                    self.assertEqual(errors, [])
                else:
                    self.assertTrue(any(expected in error for error in errors), errors)


if __name__ == "__main__":
    unittest.main()
