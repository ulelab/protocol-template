---
name: protocol-migration
description: Convert legacy/source.md into README.md using the repository template, using source.txt only as fallback and marking uncertainty with CHECK:.
---

Use this skill when migrating a legacy protocol into this repository template.

Goal:
Convert `legacy/source.md` into `README.md`, using the existing `README.md` as the target template and structure.

## Primary rule
Do not change protocol meaning.
Use `legacy/source.md` as the primary source when rewriting `README.md`.
Use `legacy/source.txt` only as a fallback when `legacy/source.md` looks malformed, incomplete, or unclear.
Use the PDF file in `legacy/` as the final reference source of truth for tables, figures, layout-dependent content, and anything still ambiguous.
Treat image references in `legacy/source.md` and files in `legacy/images/` as extracted protocol content, not decorative artifacts, until they have been reviewed.
If `legacy/source.md` and `legacy/source.txt` disagree, prefer `legacy/source.md` for general structure and prose, but use the original PDF as the final tie-breaker.

## Migration behavior
When converting legacy protocol content into the repository template:

- Preserve all protocol content.
- Preserve all procedural content, warnings, notes, reagent names, quantities, timings, temperatures, and conditions, preserving their location.
- Do not change scientific meaning.
- Do not invent missing information.
- Do not invent missing values or steps.
- Do not delete any content from the source.
- Do not silently summarize, compress, or merge steps.
- Keep exact reagent names, quantities, temperatures, timings, and conditions unless only formatting is being normalized. Unit-notation typos may be corrected only under the contextual unit rules below.
- Preserve exact reagent and equipment names unless only formatting is changing.
- Preserve the step order from the source unless the source clearly indicates otherwise.
- Do not delete repeated warnings or notes.
- If any text does not fit cleanly into the template, place it under `# Migration notes` or `## Unplaced content`.
- Mark uncertainty with `CHECK:` instead of guessing.

## Images, figures, and image-based tables
PDF-to-Markdown conversion may extract protocol-relevant content as images, especially tables, thermocycler programs, reagent layouts, flow diagrams, gel/example images, or figure panels.

Before drafting `README.md`, do a mandatory image/table pass. Do not finish the migration until every image reference in `legacy/source.md` and every file in `legacy/images/` has been accounted for as converted, retained, omitted, or uncertain.

When migrating:

- Scan `legacy/source.md` for image references such as `![](images/...)`, and inspect `legacy/images/` for extracted images.
- For each extracted image, decide whether it is a table-like protocol artifact, another protocol-relevant visual, decorative/non-protocol content, or a duplicate.
- Keep images that contain protocol content needed to perform or interpret the protocol.
- Omit only clearly decorative images such as logos, icons, page chrome, ornamental separators, or duplicated images that add no protocol content.
- Convert image-based tables into Markdown tables when all headers, rows, values, units, grouping, and notes are legible and unambiguous. This is required; do not leave a legible image-based table as an image merely because the source was extracted as an image.
- Preserve row grouping and cycle counts from thermocycler/program tables. If Markdown cannot represent the original grouping cleanly, add a short note or use repeated values rather than losing meaning.
- Do not OCR or transcribe illegible values by guesswork. If any value, header, grouping, or placement is uncertain, keep the image and add `CHECK:`.
- If an image contains non-tabular protocol content that cannot be safely converted to text, include the image in `README.md`.
- Place converted tables or retained images at the same logical location as the source image, near the step or section they support.
- In `README.md`, image paths must be valid from the repository root. Change extracted paths from `images/<file>` to `legacy/images/<file>` unless the image has deliberately been moved.
- Use descriptive alt text, for example `![Thermocycler program](legacy/images/page-3-image-2.png)`, not empty alt text.
- Mention in `# Migration notes` which extracted images were converted to Markdown tables, which were retained as images, which were omitted as non-protocol/decorative, and which require `CHECK:`.

## Allowed formatting normalization
You may normalize formatting only when the meaning is unchanged and unambiguous:

- Add a space between numbers and units.
- Use full-word time units: `seconds`, `minutes`, `hours`.
- Use standard units and spacing, for example `37 °C`, `10 µL`, `1 mM`, `100 nM`.
- Standardize pH formatting to `pH 7.4`.
- Standardize chemical names without changing meaning, for example `Tris-HCl` instead of `Tris HCl`.
- Standardize chemical formulas with HTML subscripts, for example H2O to H<sub>2</sub>O and MgCl2 to MgCl<sub>2</sub>.
- Do not use Unicode subscript characters such as `₂`.
- Standardize names such as `RNAseq` or `RNA-Seq` to `RNA-seq`, and similarly for `ChIP-seq`, `ATAC-seq`, and related names.
- Use numbered lists for procedural actions in sequence, bullets for non-procedural lists, and tables for reaction mixes or other tabular content.
- Normalize note-like labels such as Note, NB, Optional, Recommended, and Warning to blockquote style, for example `> **Note:**`.
- Normalize headings, bullets, Markdown tables, and `Contents` links to match the repository template.
- Convert image-based tables to Markdown tables when legible and unambiguous; otherwise retain the image with `CHECK:`.
- Remove empty columns from tables.

### Unit notation and uncertainty

- Interpret units using the surrounding procedure, table headings, and the original PDF. Correct a source unit-notation or capitalisation typo only when the context clearly establishes the intended quantity, such as concentration, wavelength, or pore size. Typical numerical values alone are insufficient evidence.
- Normalise ASCII `u` and Greek `μ` to the micro sign `µ` where appropriate. Choose `µm` for length or `µM` for concentration according to the established context; preserve correctly used units such as `nm`/`nM` and `mm`/`mM`.
- For example, `Final primer concentration: 10 um` may become `Final primer concentration: 10 µM`, `0.22 um pore-size filter` becomes `0.22 µm pore-size filter`, and `Measure absorbance at 260 nm` stays unchanged. Keep numerical values unchanged; do not convert scales or invent missing quantities.
- Record corrections that change the interpretation of a source unit in `# Migration notes`, including the source location, original and corrected unit symbols, and contextual reason.
- In correction notes, quote unit symbols without numerical values; refer to the source location instead of reproducing malformed number-unit tokens. For example: Source unit `nm` → `nM`; concentration table, row 3; column specifies final concentration.
- If the intended quantity remains uncertain, preserve the original notation, add `CHECK:` beside it, and list the possible interpretations in `# Migration notes`. For example, `Use 10 um` without further context needs confirmation.

## Disallowed changes
- Do not infer omitted concentrations, times, temperatures, or volumes.
- Do not infer values for missing quantities.
- Do not try to calculate or infer values that are not explicitly stated.
- Do not convert `overnight`, `RT`, `briefly`, `room temperature` or similar vague language into precise values.
- Do not replace vague language with precise values.
- Do not reorder steps unless the source clearly numbers them in that order.
- Do not remove duplicate-looking content unless it is truly identical and both copies are preserved in review notes.
- Do not rewrite scientific wording for style if that risks changing meaning.
- Do not fill in table cells with values that are missing from the source.
- Do not replace one reagent name with another.
- Do not remove repeated warnings or notes.
- Do not omit unmapped text.
- Do not omit protocol-relevant images, image-based tables, figures, diagrams, or visual instructions.

## Output requirements
- Only edit `README.md`.
- Preserve the required structural headings and their Markdown levels: `# About`, `## Contents`, and a top-level `# Materials` heading, optionally numbered.
- Replace placeholder step and sub-step names with descriptive names from the source. Adjust the number of step sections to match the actual protocol while preserving source content and order, and update `Contents` links to match.
- Keep all source content.
- Keep the Ule Lab Protocol Template attribution badge at the top of the file, but do not add or preserve a template release-version badge.
- Remove the template instruction note and the "Template repository: Click `Use this template`..." note.
- Add `CHECK:` markers only for genuine unresolved uncertainty.
- Add an `# Migration notes` section covering:
  - imported protocol metadata from `source-metadata.yml`, using only non-blank lines
  - `template_version` from `template-metadata.yml`
  - formatting normalizations performed
  - ambiguities and uncertainty flagged
  - content placed in `## Unplaced content`
  - extracted images converted to Markdown tables
  - extracted images retained in `README.md`
  - extracted images omitted because they were decorative or duplicated non-protocol content
  - extracted images that could not be confidently classified or converted
  - content copied verbatim but not confidently placed

## Verification
After drafting, verify the migration against the source:
- compare the migrated `README.md` against `legacy/source.md`
- compare any malformed, incomplete, or ambiguous passages against `legacy/source.txt`
- compare the migrated `README.md` against the PDF in `legacy/` for tables, figures, layout-dependent content, and any remaining ambiguity
- compare every protocol-relevant image reference in `legacy/source.md` and every relevant file in `legacy/images/` against the migrated `README.md`
- check that all protocol steps, notes, warnings, reagent names, quantities, temperatures, timings, and conditions are still present
- check that image-based tables were converted accurately or retained as images with valid `legacy/images/...` paths
- check that no protocol-relevant figure, table image, diagram, gel/example image, or visual instruction was silently omitted
- check that no source content has been silently omitted, merged, or reordered without justification
- check any tables, layout-dependent content, or ambiguous sections against the PDF in `legacy/`
- leave `CHECK:` anywhere the mapping is uncertain rather than guessing

Verification checklist:
- `README.md` still matches the scientific content of `legacy/source.md`
- any malformed, incomplete, or ambiguous passages were cross-checked against `legacy/source.txt`
- no protocol steps or warnings were omitted
- no values were invented or made more precise than in the source
- tables and layout-dependent content were checked against the PDF in `legacy/`
- protocol-relevant extracted images were either converted to Markdown tables or retained at the correct location
- retained image links resolve from `README.md`
- any uncertain mappings are marked with `CHECK:`
- any meaningful normalization choices are noted in `# Migration notes`

Prefer preserving meaning over making the output prettier.
