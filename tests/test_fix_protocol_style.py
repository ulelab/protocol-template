"""Tests for the protocol README style fixer."""

import unittest

from scripts.fix_protocol_style import fix_readme_style


class FixReadmeStyleTests(unittest.TestCase):
    def test_fixer_normalizes_supported_style_issues(self) -> None:
        original = """# RNA extraction

Add 10uL lysis buffer and incubate for 5 min at 20C.
Adjust to PH7.4 with 1uM primer in H2O and MgCl₂.
"""
        expected = """# RNA extraction

Add 10 µL lysis buffer and incubate for 5 minutes at 20 °C.
Adjust to pH 7.4 with 1 µM primer in H<sub>2</sub>O and MgCl<sub>2</sub>.
"""

        self.assertEqual(fix_readme_style(original), expected)

    def test_fixer_normalizes_literal_ddh2o(self) -> None:
        original = """# Wash

Rinse with ddH2O before storage.
Keep the addH2O helper label unchanged.
"""
        expected = """# Wash

Rinse with ddH<sub>2</sub>O before storage.
Keep the addH2O helper label unchanged.
"""

        self.assertEqual(fix_readme_style(original), expected)

    def test_fixer_normalizes_greek_mu_and_note_labels(self) -> None:
        original = """NB: Keep samples cold.
Use 10 μL enzyme, then wait 1hr.
"""
        expected = """> **NB:** Keep samples cold.
Use 10 µL enzyme, then wait 1 hour.
"""

        self.assertEqual(fix_readme_style(original), expected)

    def test_fixer_normalizes_length_spacing_without_changing_unit_identity(self) -> None:
        cases = [
            ("100nm", "100 nm"),
            ("5mm", "5 mm"),
            ("2m", "2 m"),
            ("0.22µm", "0.22 µm"),
            ("0.22μm", "0.22 µm"),
            ("5  mm", "5 mm"),
        ]

        for original, expected in cases:
            with self.subTest(original=original):
                self.assertEqual(fix_readme_style(original), expected)
                self.assertEqual(fix_readme_style(expected), expected)

    def test_fixer_preserves_formatted_length_and_concentration_units(self) -> None:
        readme = """Use 2 m tubing and 1 M reagent.
Use 5 mm tubing and 1 mM reagent.
Measure at 260 nm with 100 nM primer.
Use a 0.22 µm filter and 10 µM primer.
"""

        self.assertEqual(fix_readme_style(readme), readme)

    def test_fixer_does_not_match_length_unit_prefixes_or_cross_line_breaks(self) -> None:
        readme = "Use 100nmol, 5mmol, and 3mRNA. Keep sample100nm unchanged.\n1\nm\n"

        self.assertEqual(fix_readme_style(readme), readme)

    def test_fixer_does_not_rewrite_uppercase_biology_and_figure_labels(self) -> None:
        readme = """# Notes

Measure 25S rRNA and 3S RNA.
See Supplementary Figure 1S, Figure 2H, and Table 2H.
"""

        self.assertEqual(fix_readme_style(readme), readme)

    def test_fixer_does_not_subscript_non_chemical_product_codes(self) -> None:
        readme = """# Reagents

- Totalpure NGS/Ampure XP beads
- 20 µM Cas9 Nuclease, S. pyogenes (M0386T)
- 20 µM Cas9 Nuclease, S. pyogenes (M₀₃₈₆T)
"""

        self.assertEqual(fix_readme_style(readme), readme)

    def test_fixer_does_not_subscript_bioinformatics_acronyms(self) -> None:
        readme = """# Notes

Compare CHIP3, FISH3, and NGS2 annotations before ChIP-seq.
"""

        self.assertEqual(fix_readme_style(readme), readme)

    def test_fixer_is_idempotent(self) -> None:
        readme = """# RNA extraction

> **Note:** Keep samples cold.
Use 10 µL reagent with 25 nM primer for 5 minutes at 37 °C in H<sub>2</sub>O.
"""

        self.assertEqual(fix_readme_style(fix_readme_style(readme)), readme)


if __name__ == "__main__":
    unittest.main()
