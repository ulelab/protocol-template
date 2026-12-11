# How to use this template

This repository is a template for creating new protocol repositories. It includes:

- an editable template Markdown protocol file (`README.md`) that acts as the single source of truth for each protocol
- scripts and GitHub Actions workflows
- agent skills that guide AI-assisted protocol migration, editing, unit cleanup, and consistency improvements
- issue and pull request templates

Together, these tools integrate with GitHub to support the protocol life cycle and evolution by:

- automating migration from legacy PDF files
- validating required protocol sections and improving style formatting
- supporting maintenance and collaboration
- producing a lab-ready PDF
- creating versioned releases

**Do not edit this repository directly unless you are maintaining the template itself.**

Instead, create a new repository from this template and edit that new repository.

If you are new to GitHub, start with this short [GitHub Hello World tutorial](https://docs.github.com/en/get-started/start-your-journey/hello-world).


## Contents

- [Create a new protocol repository](#create-a-new-protocol-repository)
  - [1. Add and update a protocol manually](#1-add-and-update-a-protocol-manually)
  - [2. Add and update a protocol from a legacy PDF using GitHub Actions and AI assistance](#2-add-and-update-a-protocol-from-a-legacy-pdf-using-github-actions-and-ai-assistance)
  - [3. General guidelines for the protocol file (`README.md`)](#3-general-guidelines-for-the-protocol-file-readmemd)
- [Validate and fix protocol style](#validate-and-fix-protocol-style)
- [Make changes to an existing protocol](#make-changes-to-an-existing-protocol)
- [Update template infrastructure](#update-template-infrastructure)
- [Use the protocol in the lab](#use-the-protocol-in-the-lab)
- [Release a protocol](#release-a-protocol)
- [Tips for making the most of the template](#tips-for-making-the-most-of-the-template)
- [Citation information](#citation-information)
- [Maintainer and contributor notes (template maintainers only)](#maintainer-and-contributor-notes)

---

# Create a new protocol repository

1. Open this template repository on GitHub: https://github.com/ulelab/protocol-template
2. Click **Use this template**.
3. Click **Create a new repository**.
4. Choose a repository name. Use a short, clear name starting with `protocol-`.
   > Example: `protocol-rnaseq`
5. Choose the `lab protocols` custom property, if used in your organisation.
6. Choose where to create the repository.
7. Click **Create repository**.

You now have your own copy of the template.

The structure of the template is:
```md
.
├── .agents
│   └── skills/
│       ├── protocol-migration/ # Codex migration skill
│       ├── protocol-review/    # Codex review skill
│       └── protocol-compare/   # Codex literature comparison skill
├── .claude
│   └── skills/
│       ├── protocol-migration/ # Claude Code migration skill
│       ├── protocol-review/    # Claude Code review skill
│       └── protocol-compare/   # Claude Code literature comparison skill
├── .github
│   ├── workflows/              # Automation for validations and PDF generation
│   └── copilot-instructions.md # Shared AI rules and skill routing
├── docs
│   ├── PROMPT.md               # Standalone migration prompt
│   ├── USING_THIS_TEMPLATE.md  # Usage guide for this protocol template
│   ├── CHANGELOG.md            # Template release notes
│   └── template-metadata.yml   # Template metadata
├── legacy
│   └── source-metadata.yml     # [EDIT THIS] Source metadata
├── scripts/                    # Scripts used by GitHub Actions
├── tests/                      # Tests for the protocol validator
├── CODEOWNERS                  # GitHub handles of protocol maintainers
└── README.md                   # [EDIT THIS] Protocol file (initially placeholders)
```

The main file you must edit for protocol content is `README.md`. **Do not rename** this file. For migration, you will also upload a PDF in `legacy/`. It's recommended to also fill in `source-metadata.yml` and `CODEOWNERS`.
> **Warning**: Do not edit any other files unless you want to change template mechanics themselves; that is an advanced action.

#### To proceed, choose one of the following routes:

- [1. Add and update a protocol manually](#1-add-and-update-a-protocol-manually): Useful if you write a protocol from scratch, editing the `README.md` directly.
- [2. Add and update a protocol from a legacy PDF using GitHub Actions and AI assistance](#2-add-and-update-a-protocol-from-a-legacy-pdf-using-github-actions-and-ai-assistance): Useful for one-time conversion from a legacy source.

---

## 1. Add and update a protocol manually

### Suggested step-by-step workflow

1. Create a new repository from the template (see [Create a new protocol repository](#create-a-new-protocol-repository)).
2. Create and switch to a new branch named e.g. `import-protocol`. Do not work on `main` directly for adding protocols.
3. Edit `README.md` on GitHub or locally (after cloning the repo in a code editor such as [VS Code](https://code.visualstudio.com/)) on the `import-protocol` branch.
> **Note**: Alternatively, you can complete steps 3-8 in GitHub Codespaces. On GitHub.com select the branch you want to work on, click **Code**, go to **Codespaces** tab and click **Create codespace on import-protocol**. This will open VS Code in a new browser tab, with all files loaded automatically. Note that this uses GitHub-hosted compute, and free usage is limited.

> **Recommended**: Also fill in the `source-metadata.yml`, even if not fully. Helps track source protocol provenance.

4. Replace all template text with real content.
5. Delete sections you do not need.
6. Check that no `TODO` text remains.
7. Follow the guidelines in [3. General guidelines for the protocol file (`README.md`)](#3-general-guidelines-for-the-protocol-file-readmemd)
8. Commit your changes, then push.
> **Important**: Before making any further local changes after pushing, run `git pull`. GitHub Actions may have added a new commit on your branch.
> **Recommended**: After pushing your changes, go to the GitHub **Actions** tab on your protocol's repo page, and manually run the `validate-protocol-README` workflow. In the **Use workflow from** branch menu, select your own working branch, for example `import-protocol`. This will validate the `README.md` file, or flag content and formatting errors. If there are problems, this check will fail, and the error messages will point you to the specific issues that need addressing. This workflow does not check whether the scientific content is correct.

9. Once you are happy with the result and you've thoroughly checked the created protocol is correct, open a pull request from `import-protocol` into `main`.
10. The validation GitHub Actions workflow (`validate-protocol-README`) will automatically run on that pull request when `README.md` has changed. It runs a content check for the required title, status line, status legend, key headings, unresolved placeholders, and placeholder step names, plus a style check for unit formatting. If checks fail, fix them before merging into `main`.
11. Ask for a reviewer where possible.

> **Review scope**: Before opening the pull request, check the changed files. For a routine protocol edit, expected changes are `README.md`, `CODEOWNERS`, and optionally `legacy/source-metadata.yml` when provenance is updated. This does not apply to the one-time legacy PDF import workflow, where files in `legacy/` may also be created or updated. If any other files changed, remove those changes or explain clearly why they are needed.

> **Note**: Always check accuracy and make sure required sections, such as protocol status and the status legend, are present.

---

## 2. Add and update a protocol from a legacy PDF using GitHub Actions and AI assistance

This repository includes tools to help convert legacy protocol PDFs into Markdown.

This route can save time. It helps keep the template structure consistent, normalizes formatting, standardizes units where this can be done without changing meaning, and highlights parts of the source protocol that need manual review.

> **Important**: This route is AI-assisted, not AI-reliant. Always compare the generated `README.md` against the original PDF before merging. Every migration must be checked by the person carrying it out and by a separate reviewer before it is merged into `main`.

### Suggested step-by-step workflow

1. Create a new repository from the template.
2. Create and switch to a new branch named e.g. `import-protocol`. Do not work on `main` directly for importing protocols.
3. Upload the legacy PDF to the `legacy` folder, then commit and push it.
> **Important**: Please use a high-quality, well-structured protocol as the source. Only one PDF file per protocol is supported.

> **Warning**: Custom content in protocols may represent a challenge for this route. The extraction workflows may create protocol-relevant image files, such as table images, figures, diagrams, or visual instructions, in `legacy/images/`. During the README migration, these should either be converted to Markdown when legible and unambiguous, or retained in `README.md` at the correct location. We strongly recommend that you check these types of elements were handled correctly.

> **Recommended**: Also fill in the `source-metadata.yml`, even if not fully. Helps track source protocol provenance.
4. Keep **exactly one PDF** in the `legacy` folder, otherwise the process will fail.
5. Once you push a PDF change in the `legacy` folder to a non-`main` branch, the migration GitHub Actions will run automatically. `pdf-to-text` writes `legacy/source.txt`, and `pdf-to-markdown` writes `legacy/source.md` and may write extracted images to `legacy/images/`. Check that these files were created before the next step.
> **Note**: If these files were not created within a few minutes, check whether a GitHub Action has failed (`Actions` tab). Manually re-run the failed workflow, or re-run both `pdf-to-text` and `pdf-to-markdown` if you are unsure which one failed. If it still fails, check the error and ask the template maintainers for help.

6. Clone the repo locally, and switch to `import-protocol` branch. If you already have a local clone, run `git pull` to get the latest changes locally.
> **Note**: Alternatively, you can complete steps 6-16 in GitHub Codespaces. On GitHub.com select the branch you want to work on, click **Code**, go to **Codespaces** tab and click **Create codespace on import-protocol**. This will open VS Code in a new browser tab, with all files loaded automatically. Note that this uses GitHub-hosted compute, and free usage is limited.
7. Open the repo folder in a code editor and use GitHub Copilot or another AI coding assistant. We recommend [VS Code](https://code.visualstudio.com/).
8. Use the `protocol-migration` skill (or paste the full standalone prompt in `docs/PROMPT.md` if you prefer or your assistant does not support skills) to ask GitHub Copilot or another AI coding assistant to rewrite `README.md`. Shared repository rules and skill routing are in [`../.github/copilot-instructions.md`](../.github/copilot-instructions.md); the detailed migration workflow is in the skill and standalone prompt. This will edit the `README.md` file in-place, using `legacy/source.md` as the primary source, `legacy/source.txt` as a fallback when needed, extracted images in `legacy/images/` as protocol content to review, and the legacy PDF as the final tie-breaker for tables, figures, and unclear layout-dependent content.
> **Note**: Use the best model you have access to. We tested capability with the Copilot Free Usage plan, and it works reasonably well, but advanced models will likely work even better, especially with more difficult documents.

> **Note**: The initial migration request asks the model to perform the mandatory image/table pass and convert legible image-based tables to Markdown during the first draft. If some images are left unconverted, resolve them manually or ask the AI coding assistant to attempt the conversion.

**In VS Code**:
  - **Codex**: use `/skills` and select the `protocol-migration` skill, or enter `$protocol-migration` in the Codex chat input box.
  - **Claude Code**: enter `/protocol-migration`, or ask it to use the `protocol-migration` skill.
  - **Copilot agent mode**: ask it to use the `protocol-migration` skill (e.g. something like:
  `Migrate this protocol using the protocol-migration skill.`)

9. Review the changes. If most of them look reasonable, commit with a message like `AI-assisted migration`. Do not push yet at this stage.
10. Verify that `README.md` is accurate by comparing it to the original PDF and fix mistakes.
11. Check the `Migration notes` section and every place marked with `CHECK:`.
12. Confirm that protocol-relevant extracted images were converted to Markdown tables where possible, or retained as images.
13. Make any changes necessary. Delete sections you do not need.
14. Check that no `TODO` text remains.
15. Follow the guidelines in [3. General guidelines for the protocol file (`README.md`)](#3-general-guidelines-for-the-protocol-file-readmemd)
> **Note**: Steps 10-15 can be either performed manually or by further prompting the AI coding assistant in your code editor or VS Code.

> **Optional AI review:** Use the `protocol-review` skill for an additional review after migration or later edits. It compares the existing `README.md` directly against the original PDF, uses extracted Markdown and TXT only as optional navigation aids, and reports findings without editing files. It reports which PDF pages were inspected and clearly labels partial reviews when the PDF cannot be inspected. Invoke `$protocol-review` in Codex, `/protocol-review` in Claude Code, or ask Copilot to use the skill.

16. Commit your changes, then push.
> **Important**: Before making any further local changes after pushing, run `git pull`. GitHub Actions will have added a new commit on your branch with a PDF version of `README.md`.
> **Recommended**: After pushing your changes, go to the GitHub **Actions** tab on your protocol's repo page, and manually run the `validate-protocol-README` workflow. In the **Use workflow from** branch menu, select your own working branch, for example `import-protocol`. This will validate the `README.md` file, or flag content and formatting errors. If there are problems, this check will fail, and the error messages will point you to the specific issues that need addressing. This workflow does not check whether the scientific content is correct.

17. Once you are happy with the result and you've thoroughly checked the created protocol is correct, open a pull request from `import-protocol` into `main`.
18. The validation GitHub Actions workflow (`validate-protocol-README`) will automatically run on that pull request when `README.md` has changed. It runs a content check for the required title, status line, status legend, key headings, unresolved placeholders, and placeholder step names, plus a style check for unit formatting. If checks fail, fix them *before* merging into `main`.
19. Ask for a reviewer where possible.

> **Review scope**: Before opening the pull request, check the changed files. For a legacy PDF import pull request, expected changes are `README.md`, `CODEOWNERS`, and files in `legacy/`, such as `legacy/source-metadata.yml`, the source PDF, `legacy/source.txt`, `legacy/source.md`, or `legacy/images/`. If any other files changed, remove those changes or explain clearly why they are needed.

---

## 3. General guidelines for the protocol file (`README.md`)

This section applies whether you updated the protocol manually or generated it from a legacy PDF.

#### Minimum content every protocol should have

At minimum, make sure your protocol includes:

- a clear title, formatted as a top-level Markdown heading using a single `#`, for example `# RNA-seq`
- an accurate `### Status:` line
- a status legend row containing `[OK]`, `[?]`, and `[X]`
- a short description (`# About`)
- contents (`## Contents`)
- a top-level materials section, optionally numbered, for example `# Materials` or `# 7. Materials`

> **Note**: These are mandatory items for validation.

Recommended content:

- the starting material
- the actual steps
- key reagents, volumes, and timings
- notes or warnings if something is easy to get wrong

#### What to change

Modify:

- `TODO: Protocol title`
- all other `TODO` entries
- the status line, according to the legend
- the step names
- the notes, tables, and reagent details
- any table placement or layout that needs adjusting

Fill in:

- the protocol title
- a short description in `# About`
- all protocol steps
- reagents, volumes, and conditions
- QC or output information if needed

#### What to delete

Delete anything you do not need.

The template is intentionally generic.

#### What not to leave in

Before finishing, search `README.md` for:

- `TODO`
- `Optional sub-step`
- placeholder text such as `Step 1` and `Step 2`
- unresolved `CHECK:`

These should usually be replaced or deleted.

#### How to update the status

At the top of the file, update the status line.

Available statuses:

- 🟢 `[OK]` = working
- 🟡 `[?]` = unconfirmed / partial
- 🔴 `[X]` = broken / do not use

Examples:

```md
### Status: 🟢 `[OK]` | validated and ready to use
### Status: 🟡 `[?]` | draft, needs testing
### Status: 🔴 `[X]` | do not use, conditions still under review
```

---

# Validate and fix protocol style

You can manually run protocol validation at any time from the GitHub **Actions** tab:

1. Open **Actions**.
2. Select the `validate-protocol-README` workflow.
3. Click **Run workflow**.
4. In the **Use workflow from** branch menu, select your own working branch, for example `import-protocol`, unless you are intentionally validating another branch.
5. Click **Run workflow** and read the result.

If validation fails, fix the reported problems on your branch, commit, push, and run validation again.

**Optional**: if validation reports unit or notation style issues, you can ask GitHub to open an automated style-fix pull request:

1. Open **Actions**.
2. Select the `fix-protocol-style` workflow.
3. Click **Run workflow**.
4. In the **Use workflow from** branch menu, choose the branch whose workflow file should run. If you are unsure, use `main`.
5. In `base_branch`, enter the branch that contains the `README.md` you want to fix, for example `import-protocol`.
6. Click **Run workflow**.

The `fix-protocol-style` workflow applies deterministic formatting fixes, then opens a new pull request back into the `base_branch` you entered. Review that pull request before merging it. This workflow does not check whether the scientific content is correct.

---

# Make changes to an existing protocol

If you want to adapt or improve an existing protocol on GitHub:

> **Optional literature comparison:** Use the `protocol-compare` skill to flag potential mistakes or suboptimal conditions and suggest ideas by comparing your protocol with published methods papers and protocols.io entries. Give the focus and relevant constraints. Invoke `$protocol-compare` in Codex, `/protocol-compare` in Claude Code, or ask Copilot to use the skill. It returns a structured report with the same six sections: scope, summary, potential issues, improvement ideas, sources, and limitations. Consequence and confidence are assessed separately, with linked evidence and a next check for each finding. It leaves protocol files unchanged and offers to save the completed Markdown report to a folder or file path you choose. You can also specify the destination in your initial request. Delegation is optional.

1. Create a new branch from `main`, or from another branch you want to build on.
2. Do not work directly on `main`.
3. Changes should go into `main` through a pull request.
4. Edit `README.md`.
5. Commit small, clear changes.
6. Make sure the commit message explains what changed.
7. If the change relates to a GitHub Issue, include the Issue number, for example `closes #12`.
8. After pushing to any branch, wait a few minutes.
9. GitHub will automatically generate a PDF version of the protocol on that branch.
10. If the PDF is not generated within a few minutes (you may need to refresh the page), go to the GitHub **Actions** tab, manually run the `README-to-pdf` workflow, and select your working branch in the **Use workflow from** branch menu.
11. PDF generation creates another commit, usually with a message like `Update <repo-name>.pdf`.
12. Before making any further local changes after pushing, run `git pull`. GitHub Actions may have added a new commit on your branch.
13. For issue tracking, Projects, branches, commits, pull requests, and Slack notifications, follow [Tips for making the most of the template](#tips-for-making-the-most-of-the-template).
14. If your change should become part of the main protocol, open a pull request to `main` and request review from relevant people.
15. Before requesting review, check the changed files. For a routine protocol edit, expected changes are `README.md`, `CODEOWNERS`, and optionally `legacy/source-metadata.yml` when provenance is updated. For a legacy PDF import, files in `legacy/` may also be created or updated. If any other files changed, remove those changes or explain clearly why they are needed.
16. Do not merge into `main` without review, unless you are the only person using that protocol.

---

# Update template infrastructure

Use `scripts/update_template.py` to update the shared infrastructure in a protocol
repository. It needs Python 3.11 and Git, with no additional Python packages or
GitHub Actions secrets. Work on an update branch and keep the working tree clean
before applying changes.

If the protocol repository does not have the updater yet, run it from a local
checkout of this template. Preview the latest published template release:

```bash
python /path/to/protocol-template/scripts/update_template.py /path/to/protocol-repo --preview
```

Apply the previewed update, using the release tag printed by the preview:

```bash
python /path/to/protocol-template/scripts/update_template.py /path/to/protocol-repo --ref 1.2.0 --apply
```

Replace `1.2.0` with the release you reviewed. `--ref` also accepts a commit or a
branch such as `main` when you deliberately want unreleased changes. Once the
updater is included in your protocol repository, run `python scripts/update_template.py --preview`
from that repository instead. Preview is also the default when neither mode flag
is supplied. `--preview` and `--apply` cannot be combined.

The script applies template changes to scripts, tests, workflows, skills, shared
instructions, selected documentation, and tool attribution notices. It preserves
`README.md`, `legacy/`, protocol PDFs, `CODEOWNERS`, `LICENSE`, and local-only files.
Nonconflicting local customisations remain; conflicting changes stop the update
before any files are written. It records the installed template commit in
`docs/template-metadata.yml` and preserves migration history in `README.md`.

The starting point comes from `template_commit`, or `template_version` for older
repositories. If it is missing or the repository was created from an unreleased
commit, supply the known starting tag or commit with `--from-ref`.

After applying, inspect `git diff`, run the unit tests and both README validators,
and review any findings from newer validation rules. Commit, push, and open a pull
request using your usual protocol-update workflow.

### Update using GitHub Actions

The `update-template` workflow calls the same script. Once the workflow and updater
are on the repository's default branch, open **Actions → update-template → Run workflow**.
Choose the target `base_branch` and leave the mode as **preview** to see proposed
changes in the run summary. Preview needs no additional secret and changes no files.

To prepare an update PR, run it again in **apply** mode with the template tag or
commit printed by the preview in `template_ref`. Leave `from_ref` blank unless the
installed template baseline needs to be supplied explicitly. Apply requires a
repository or organisation Actions secret named `TEMPLATE_UPDATE_TOKEN`.

Create a [fine-grained personal access token](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens)
with **Repository access → Only select repositories**, selecting only the protocol
repositories that need template updates. Grant **Contents**, **Pull requests**, and
**Workflows** write permissions; workflow changes require the last permission.
Do not use an organisation-wide token or a classic personal access token.

Store it as a repository Actions secret, or have an organisation owner share it
using an [organisation Actions secret](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets#creating-secrets-for-an-organization)
with **Repository access → Selected repositories**, selecting only those protocol
repositories. Users do not each need a token. Restrict both the token's repository
access and the secret's visibility: limiting secret visibility does not narrow the
token's permissions. Configure these restrictions in GitHub; the workflow's
`permissions` block controls `GITHUB_TOKEN`, not `TEMPLATE_UPDATE_TOKEN`.

When changes are available, apply mode runs the unit tests and both README validators before opening the PR.
If README validation fails, it creates a draft PR with the results and marks the
workflow as failed. The protocol README is left for a separate, reviewed correction.
Unit-test failures stop PR creation. If no changes are needed, the workflow finishes
without opening a PR. Review and merge the PR using the usual process.

# Use the protocol in the lab

### Always use the PDF that matches the protocol version you want

After pushing changes to `README.md`, wait a few minutes.

GitHub will automatically generate a PDF version of the protocol on that branch and commit it back to the repository, usually with a message like `Update <repo-name>.pdf`.

If the PDF is not generated within a few minutes, go to the GitHub **Actions** tab, manually run the `README-to-pdf` workflow, and select your working branch in the **Use workflow from** branch menu.

Before making any further local changes after pushing, run `git pull`. GitHub Actions may have added a new commit on your branch.

### Use the commit SHA as the version identifier

The PDF includes a short commit SHA in its header.

Treat that commit SHA as the identifier of the protocol version you are using in the lab.

That SHA tells you exactly which `README.md` version was used to generate the PDF.

Always check that the commit SHA printed on the PDF matches the exact protocol version you want to use.

### Checks to do before using a protocol

Before using a protocol in the lab, check all of the following:
- `README.md` is accurate
- the commit SHA printed on the PDF matches the protocol version you intend to use
- the protocol status
- any `CHECK:` items or migration uncertainties have been resolved

---

# Release a protocol

Once a protocol has been added and confirmed to be working, create the first release: `1.0.0`.

Before releasing:

1. Confirm the protocol status is 🟢 `[OK]`.
2. Confirm validation passes on `main`.
3. Confirm the generated PDF is current and the PDF header commit SHA matches the protocol commit you intend to release.
4. Create a GitHub release and tag, starting with `1.0.0`.
5. Link the release to Zenodo if you want a citable DOI.
6. Tell maintainers listed in `CODEOWNERS` and relevant protocol users when a new version is released.

Further changes can then be released using semantic versioning.

---

# Tips for making the most of the template

Use the repository as both the current protocol and the record of how the protocol changed.

### Issues and Projects

- Open one GitHub Issue per problem, optimisation, question, or protocol aspect. Use the `Protocol issues` template.
- Keep issues modular: if the discussion splits into a separate problem, open a separate issue and link it. If an issue is complex, open sub-issues.
- Link issues to a GitHub Project when work is shared, ongoing, or has multiple follow-up steps.
- Add useful evidence directly to the issue: images, gels, follow-up results, notes, links to analysis repositories, database records, sample sheets, or source data.
- Close the issue when the result is incorporated into `README.md`, rejected with a clear reason, or moved to a new issue. Add comments to explain the reason and to discuss an issue.

### Branches, commits, and pull requests

- Create a branch for each meaningful feature, fix, or experimental optimisation round. Use the appropriate base branch; it does not always need to be `main`.
- Keep commits small and descriptive.
- Mention related issues in commit messages or pull requests, for example `refs #12` while investigating or `closes #12` when the change resolves the issue.
- In pull requests, request reviewers, tag relevant people, and invite discussion before merging changes that affect how people run or interpret the protocol.

### Slack integration

If your team uses Slack, you can connect a protocol repository to a Slack channel with the [GitHub integration for Slack](https://github.com/integrations/slack). In the relevant Slack channel:

```text
/invite @github
/github signin
/github subscribe owner/repo
```

Replace `owner/repo` with the protocol repository, for example `ulelab/protocol-rnaseq`.

You can set what type of notifications you want updates for on Slack by specifying the type of subscription:

Examples:
```text
/github subscribe owner/repo issues pulls reviews comments
/github subscribe owner/repo workflows
/github unsubscribe owner/repo commits
```

Use Slack notifications to keep the channel aware of issues, pull requests, reviews, and workflow status. Tune subscriptions if the channel becomes noisy.

---

# Citation information

When citing work that uses this template, cite both:

1. the exact protocol version used
2. the template, if its tools helped create, migrate, validate, format, or release the protocol

For the protocol citation, prefer the DOI for the specific release if the repository is linked to Zenodo. If there is no DOI, cite the GitHub release or commit URL. Include:

- protocol title
- authors and maintainers
- repository name and GitHub URL
- commit SHA printed in the PDF
- release version and DOI, if available

Template citation:

Ira A. Iosub. `protocol-template`, DOI: https://doi.org/10.5281/zenodo.20148013

The template citation metadata is stored in `docs/template-metadata.yml`.

---

# Maintainer and contributor notes

> **Template maintainers only:** This section is for people maintaining `ulelab/protocol-template` itself. It is not part of the normal protocol-author workflow; most users can stop at [Citation information](#citation-information).

The template assumes a default branch named `main`.

> **Note:** The template `README.md` intentionally contains placeholders, so content validation may fail in this template repository. Protocol repositories created from the template should pass content validation after the placeholders are replaced.

## When to change this template

Change this repository only when the change should apply to future protocol repositories or to the shared template machinery.

> **Important:** Existing protocol repositories do not automatically inherit changes made here after they were created from the template. Use the [template updater](#update-template-infrastructure) for shared infrastructure changes, and communicate any required protocol-content changes separately.

Good reasons to change the template include:

- improving the default protocol structure in `README.md`
- clarifying the user guide
- changing validation or style-fix rules
- improving legacy PDF migration support
- adjusting PDF rendering
- updating shared issue, pull request, or ownership defaults
- updating template metadata, licensing, notices, or release information

For a one-off correction to a single protocol, change that protocol repository instead.

## Keep the user experience lightweight

The template should make the common path obvious: create a repository, edit `README.md`, validate, review, and use the generated PDF.

- Do not add new required user steps unless they prevent a real recurring failure.
- Prefer improving existing workflows, scripts, or docs over adding new files.
- Keep maintainer rationale out of the main protocol-author path.
- Keep generated or temporary files out of the template unless users need them as examples or defaults.
- Avoid broad rewrites when a small, tested change fixes the problem.

## Change checklist

Before merging template changes:

1. For Markdown-only documentation changes, at least inspect the rendered Markdown or diff carefully.
2. For PDF rendering changes, generate or inspect the PDF produced by the `README-to-pdf` workflow.
3. For workflow changes, check triggers, permissions, branch behavior, generated commits, and whether users need to run `git pull` afterwards.
4. For skill behavior changes, keep the corresponding `.agents/skills/` and `.claude/skills/` copies consistent. For migration changes, also keep `docs/PROMPT.md` consistent. Keep `.github/copilot-instructions.md` focused on shared rules and correct skill paths.
5. For validator or fixer changes, add or update exact regression tests for the intended behavior and important false positives.
6. Update this guide if applicable.

## PDF extraction dependencies

The `pdf-to-markdown` workflow installs the tested fast-mode versions in
[`scripts/pdf_to_md/requirements.txt`](../scripts/pdf_to_md/requirements.txt).
Use Python 3.11 and `python -m pip install -r scripts/pdf_to_md/requirements.txt`
to reproduce that environment locally. Optional Docling mode is not pinned by this file.

New Markdown extractions record the full source PDF SHA-256, extractor version,
extraction mode, Python version, and backend dependency versions in the
`legacy/source.md` front matter and local cache metadata. Cache hits retain the
original extraction metadata. Older cache entries may have `null` provenance
fields; use `--clear-cache` to regenerate them. Dependency-aware cache
invalidation is unchanged.

When changing the pins, test representative PDFs with prose, tables, and images,
and inspect the extracted content before accepting the update. Pinning improves
repeatability; the original PDF still needs review for source fidelity.

## Releases

Use template releases for meaningful template changes. Template release notes are
in [CHANGELOG.md](CHANGELOG.md); protocol release history belongs in each protocol
repository.

1. Update `template_version` and `template_release_date` in
   `docs/template-metadata.yml`, and add the corresponding changelog entry covering
   changes since the previous release. Use the publication date for the release
   date, updating it if publication is delayed.
2. Run the unit tests and applicable checks in the change checklist above.
3. Merge the release changes into `main`, then create a tag matching
   `template_version` (for example, `1.2.0`) at the merged commit.
4. Publish the GitHub release from that tag, using the changelog entry as its
   release notes. The updater uses the latest published release by default.
