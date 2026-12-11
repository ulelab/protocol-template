"""Tests for the protocol README content validator."""

import unittest

from scripts.validate_protocol_content import validate_readme


VALID_README = """# RNA extraction

### Status: 🟢 `[OK]` | validated and ready to use
| ***Status legend***: | 🟢 `[OK]` working | 🟡 `[?]` unconfirmed / partial | 🔴 `[X]` broken |
|---|---|---|---|

# About

Extract total RNA from cultured cells.

## Contents
1. [Lysis](#1-lysis)
2. [Cleanup](#2-cleanup)
3. [Materials](#3-materials)

# 1. Lysis

Add 10 uL lysis buffer and incubate for 5 min at 20 C.

# 2. Cleanup

Wash with 70% ethanol and elute.

# 3. Materials

- Lysis buffer
- Ethanol
"""

TEMPLATE_NOTE = "> Template repository: Click `Use this template` to create a new protocol repo. Template docs are in [docs/USING_THIS_TEMPLATE.md](https://github.com/ulelab/protocol-template/blob/main/docs/USING_THIS_TEMPLATE.md)\n\n"


class ValidateReadmeContentTests(unittest.TestCase):
    def test_valid_readme_passes(self) -> None:
        self.assertEqual(validate_readme(VALID_README), [])

    def test_missing_protocol_title_before_about_fails(self) -> None:
        readme = VALID_README.replace("# RNA extraction\n\n", "", 1)
        self.assertIn(
            "Missing top-level protocol title before '# About'.",
            validate_readme(readme),
        )

    def test_materials_heading_is_required(self) -> None:
        readme = VALID_README.replace("3. [Materials](#3-materials)\n", "", 1)
        readme = readme.replace("\n# 3. Materials\n\n- Lysis buffer\n- Ethanol\n", "", 1)

        self.assertIn("Missing heading: # Materials", validate_readme(readme))

    def test_placeholder_step_headings_and_contents_are_reported(self) -> None:
        readme = VALID_README.replace("[Lysis](#1-lysis)", "[Step 1](#1-step-1)", 1)
        readme = readme.replace("# 1. Lysis", "# 1. Step 1", 1)

        failures = validate_readme(readme)

        self.assertIn(
            "Found placeholder step heading: # 1. Step 1 (README line 16)",
            failures,
        )
        self.assertIn(
            "Found placeholder contents entry: 1. [Step 1](#1-step-1) (README line 12)",
            failures,
        )

    def test_descriptive_step_headings_are_accepted(self) -> None:
        headings = [
            "## 5.1 Step materials",
            "## 5.2 Step preparation",
            "## 5.3 Sub-step materials",
            "## 5.4 Step 1: Prepare reagents",
            "## 5.5 Sub-step 2 — Wash samples",
        ]

        for heading in headings:
            with self.subTest(heading=heading):
                self.assertEqual(validate_readme(VALID_README + "\n" + heading), [])

    def test_generic_step_and_sub_step_headings_are_still_reported(self) -> None:
        headings = [
            "# 4. Step",
            "# 4. Step 4",
            "# 4. Step 4 #",
            "## 4.1 Sub-step",
            "## 4.1 Sub-step 1",
            "## 4.1 Sub-step of Step 4",
            "## 4.1 Sub-step of Step 4 TODO if Step 4 is complex",
        ]

        for heading in headings:
            with self.subTest(heading=heading):
                failures = validate_readme(VALID_README + "\n" + heading)
                self.assertTrue(
                    any(
                        failure.startswith(f"Found placeholder step heading: {heading} (")
                        for failure in failures
                    ),
                    failures,
                )

    def test_placeholder_heading_matching_does_not_cross_line_breaks(self) -> None:
        readme = VALID_README + "\n# 4.\nStep 1\n"

        self.assertEqual(validate_readme(readme), [])

    def test_missing_status_line_is_reported(self) -> None:
        readme = VALID_README.replace(
            "### Status: 🟢 `[OK]` | validated and ready to use\n",
            "",
            1,
        )
        self.assertIn(
            "Missing or malformed status line: expected '### Status: ...'.",
            validate_readme(readme),
        )

    def test_template_repository_note_must_be_removed(self) -> None:
        readme = TEMPLATE_NOTE + VALID_README
        self.assertIn(
            f"Found template-only text that must be removed: {TEMPLATE_NOTE.strip()} (README line 1)",
            validate_readme(readme),
        )


if __name__ == "__main__":
    unittest.main()
