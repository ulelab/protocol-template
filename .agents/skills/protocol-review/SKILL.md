---
name: protocol-review
description: Review an existing protocol README directly against its original PDF and report omissions, changed meaning, and uncertainty without editing files. Use for source-fidelity review, not migration or rewriting.
---

Review `README.md` directly against its original PDF. Do not edit files, regenerate outputs, or run the style fixer.

## Review

1. Read `README.md`, including migration notes, and compare it directly against the original PDF in `legacy/`. Use `legacy/source.md` and `legacy/source.txt` only as optional navigation aids. Verify substantive discrepancies against the PDF; agreement with an extraction alone does not establish fidelity.
2. Compare PDF and README for missing or changed steps, order, reagent names, numerical values, units, timings, temperatures, conditions, and warnings. Check table cells, row grouping, and cycle counts. Flag unsupported additions as well as omissions.
3. Account for protocol-relevant figures and images in the PDF and any files in `legacy/images/`: confirm accurate conversion or retention, appropriate placement, and valid image paths. Report anything unreadable or unavailable instead of guessing.
4. Check `CHECK:` items and migration notes. Accept formatting changes and documented unit-notation corrections when source context supports the intended meaning; flag unsupported corrections or unresolved interpretations.
5. From the repository root, run both validators, even if one fails:

   ```bash
   python scripts/validate_protocol_content.py README.md
   python scripts/validate_protocol_style.py README.md
   ```

## Report

Return findings in chat, most consequential first. For each, give the README line or section, PDF page where inspected, discrepancy, and smallest suggested correction. Distinguish confirmed discrepancies, uncertainty, and formatting failures. Label findings based only on extracts as unverified against the PDF.

Report both validator results, including checks that could not run. State which sources and PDF pages were inspected and any coverage gaps. If the PDF is unavailable or cannot be inspected, clearly label the review as partial and limited to the available material. If no findings were identified, say so within that scope; source fidelity and passing validators do not establish scientific validity.
