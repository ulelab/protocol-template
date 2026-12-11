# Living Protocols repository instructions

This repository stores laboratory protocols in `README.md`. Paths below are relative to the repository root.

## Shared rules

- Preserve scientific meaning, protocol content, and source provenance. Do not invent missing steps, quantities, or conditions.
- Preserve unit identity and numerical values. Correct unit notation only when source context clearly establishes the intended meaning.
- When editing a protocol, mark genuine unresolved uncertainty with `CHECK:`. During source-fidelity review, report uncertainty without editing files.
- Keep the `README.md` filename and the Ule Lab Protocol Template attribution badge.
- Keep changes focused on the requested task and preserve existing workflow behaviour unless the task requires a change.

## Task workflows

- **Migration:** Read and follow `.agents/skills/protocol-migration/SKILL.md` when converting a legacy protocol into the template README. It defines source selection, image and table handling, permitted normalisation, output requirements, and final verification.
- **Review:** Read and follow `.agents/skills/protocol-review/SKILL.md` when checking an existing README against its source. Compare directly against the original PDF, use extracted Markdown and TXT only as optional navigation aids, and report findings without editing files.
- **Literature comparison:** Read and follow `.agents/skills/protocol-compare/SKILL.md` when comparing a protocol with published methods and protocols.io entries to flag potential mistakes or suboptimal conditions and suggest ideas. Use the skill's fixed report structure, prioritise potential issues, assess consequence and confidence separately, and leave protocol files unchanged. Offer to save the completed Markdown report at the user's chosen destination; delegation is optional.
- **Other tasks:** Follow the requested scope. Migration-specific steps apply only to migration, including the restriction to editing `README.md`.

Equivalent Claude Code skills are in `.claude/skills/`. If skill discovery is unavailable, read the relevant `SKILL.md` directly. `docs/PROMPT.md` remains the complete standalone migration prompt for assistants without skill support.

See `docs/USING_THIS_TEMPLATE.md` for the protocol-author workflow and template-maintainer guidance.
