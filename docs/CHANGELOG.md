# Template changelog

This changelog tracks shared template changes. Protocol repositories keep their
own scientific content and release history.

## 1.2.0 — 2026-12-11

### Added

- A template updater with preview and apply modes for existing protocol
  repositories. It updates shared infrastructure, preserves protocol content and
  nonconflicting local customisations, stops on conflicts before writing files,
  and records the installed template commit.
- An `update-template` GitHub Actions workflow that previews updates or opens an
  update PR. Apply mode runs unit tests and both README validators; validation
  findings produce a draft PR and a failed run, while unit-test failures stop PR
  creation.
- A `protocol-review` skill for checking a README directly against its original
  PDF, and a `protocol-compare` skill for comparing a protocol with published
  methods. Both report findings without editing protocol files and are available
  for Codex and Claude Code.
- An optional protocol commit SHA field in the protocol-change issue form.

### Changed

- Shared assistant instructions now route migration, source review, and literature
  comparison to their respective skills. The standalone migration prompt remains
  available.
- Migration guidance now permits context-supported unit-notation corrections,
  requires a record of corrections that change interpretation, and preserves
  unresolved ambiguity with `CHECK:`.
- Fast PDF extraction dependencies are pinned in
  `scripts/pdf_to_md/requirements.txt`. New extractions record the full source PDF
  SHA-256, extractor version, extraction mode, Python version, and dependency
  versions. Cached output retains its original provenance.
- Actions updater setup now specifies a fine-grained `TEMPLATE_UPDATE_TOKEN`
  limited to selected protocol repositories, with Contents, Pull requests, and
  Workflows write permissions. Organisation-secret visibility must be limited to
  the same repositories.

### Fixed

- Style validation and deterministic fixes handle length-unit spacing and micro
  signs while preserving distinctions such as `nm`/`nM` and `mm`/`mM`.
- Content validation distinguishes template placeholder step headings from real
  headings that begin with “Step” or “Sub-step”.

### Updating existing protocol repositories

- Use Python 3.11 and Git. Repositories without the updater can run it from a
  checkout of this template; see [the update guide](USING_THIS_TEMPLATE.md#update-template-infrastructure).
- Preview the update, then apply the reviewed `1.2.0` tag. Supply `--from-ref` only
  when the installed template baseline cannot be determined from metadata.
- Local updates and Actions preview need no additional secret. Actions apply
  needs the restricted `TEMPLATE_UPDATE_TOKEN` configured in GitHub.
- Review the update diff and validation findings before merging. Protocol content,
  source files, PDFs, ownership, licensing, and protocol release history are
  preserved; scientific changes require separate review.
