---
name: protocol-compare
description: Compare an existing laboratory protocol with published methods papers and protocols.io entries to flag potential mistakes or suboptimal conditions and suggest ideas supported by sources. Use for literature comparison and optimisation, not migration or source-fidelity review.
---

Compare the protocol specified by the user, or `README.md`, with relevant published methods. Investigate potential mistakes first, then suggest improvements. Return the comparison in chat and leave protocol files unchanged. Save a report file only as described under Optional saving.

## Compare

1. Read the baseline protocol. Establish its category, starting material or organism, scale, equipment constraints, and the user's focus, such as checking potential mistakes or improving yield, purity, time, or cost. Ask only for missing details that materially affect the comparison.
2. Start with 3–5 close matches from methods papers and protocols.io. Prioritise comparable experimental context. Read the actual methods, supplements, or protocol steps; abstracts and search snippets alone do not support detailed recommendations. Report inaccessible sources and use available full text or sources supplied by the user.
3. Record each source's title, DOI or URL, date, protocol version where available, and supporting page, section, or step. Group a paper and its associated protocol, or multiple versions of the same method, rather than counting them as independent evidence. Distinguish reported facts from inference and leave unreported values unknown.
4. Compare meaningful differences in preparation, reagents, conditions, controls, cleanup, and troubleshooting. Assess whether each alternative transfers to the baseline's material, scale, equipment, and goal. A published difference alone establishes neither a mistake nor an improvement; attribute measured benefits only to the conditions actually tested in the source.
5. Look for potentially consequential unit or value inconsistencies, contradictory conditions, and missing prerequisites. Consider whether differences are intentional adaptations, and seek evidence that supports or contradicts each concern.

## Optional delegation

Default to sequential reading for small comparisons or limited usage budgets. If delegation is available and worthwhile, delegate independent source reading after selecting relevant sources. Request extracted facts, source locations, applicability limits, and evidence supporting or contradicting potential issues. The main agent verifies the cited evidence, assigns consequence and confidence, and synthesises the comparison. Agreement between agents is not independent experimental evidence; the workflow must also work without subagents.

## Report

Return structured Markdown in chat using the exact title `# Protocol comparison report` and the six numbered headings below, in this order. Keep every heading and table header. If a findings table has no entries, leave it without data rows and state "None identified within the reviewed scope." Use "Not reported" or "Not available" for unknown fields; do not invent entries to fill the structure.

Use three tiers: **High consequence** for concerns that could substantially affect interpretation or experimental outcome; **Potential improvement** for performance or efficiency opportunities; **Minor refinement** for clarity or convenience. Assess confidence separately as **High**, **Medium**, or **Low**, with a brief reason based on evidence and experimental match. A high-consequence concern may have low confidence; keep it labelled as potential until verified.

### Required structure

1. `## 1. Scope` — State the baseline protocol name, file and version or commit if known; user's focus; material or organism, scale and equipment constraints; search date, search terms, and source-selection criteria.
2. `## 2. Summary` — Give a brief overall assessment, finding counts by tier, and the main priorities. Report how many suitable sources were read and whether fewer than three were available.
3. `## 3. Potential issues` — Use the following table columns exactly, assigning issue IDs `I1`, `I2`, and so on:

   `ID | Baseline location | Concern | Tier | Confidence | Evidence | Next check`

4. `## 4. Improvement ideas` — Use the following table columns exactly, assigning idea IDs `P1`, `P2`, and so on:

   `ID | Baseline location | Idea | Tier | Confidence | Basis | Evidence | Next check`

   Set **Basis** to `Documented alternative`, `Adaptation requiring testing`, or `Speculative idea`. Explain what would need testing before adoption; do not claim untested changes will perform better.

5. `## 5. Sources` — Use the following table columns exactly, assigning source IDs `S1`, `S2`, and so on:

   `ID | Source / DOI | Date / version | Experimental context | Content inspected`

   Link each source to its actual DOI or URL. Finding evidence must include linked source IDs plus the supporting page, section, or step. Identify related entries belonging to the same method family. State whether full methods, supplements, protocol steps, or only an abstract were inspected.

6. `## 6. Limitations` — List missing evidence, inaccessible material, unresolved questions, and important differences between experimental systems. Describe coverage without implying an exhaustive literature review or experimental validation.

Order potential issues by consequence and improvement ideas by likely relevance to the user's goal. Keep table entries concise. Where an explanation needs more room, add a paragraph immediately below the table keyed to the finding ID. For each finding, explain the possible consequence or benefit, tradeoffs, applicability, confidence rationale, and why a difference might be intentional where relevant. The **Next check** must identify a concrete verification or experiment that would resolve the concern or assess the idea.

## Optional saving

- Complete the report first, then ask once: "Would you like to save this as a Markdown file? If so, which folder or full file path should I use?" Keep this question outside the six report sections. Respect an existing preference to keep the report in chat.
- If the user already requested saving and supplied a destination, save without asking again. If saving was requested without a destination, ask only for the folder or file path. Create no report file until saving and the destination are specified; do not choose this repository automatically.
- Save Markdown at the requested location. If only a folder is supplied, use `protocol-comparison-YYYY-MM-DD.md` with the report date and an unused suffix if needed. Preserve existing files unless replacement was explicitly requested.
- Save only the report title and six sections, excluding the save question and other chat text. Confirm the actual saved path. If file-writing tools or destination access are unavailable, explain the limitation and provide the Markdown in chat without claiming a file was saved. Do not commit or push automatically.
