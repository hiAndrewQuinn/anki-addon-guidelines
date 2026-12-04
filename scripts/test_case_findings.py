"""Regression cases for the publication gate on add-on findings."""

import unittest

from check_site import check_case_findings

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


if __name__ == "__main__":
    unittest.main()
