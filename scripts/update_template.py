"""Preview or apply shared template updates to an existing protocol repository."""

import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import urllib.request


TEMPLATE_URL = "https://github.com/ulelab/protocol-template.git"
LATEST_RELEASE_URL = "https://api.github.com/repos/ulelab/protocol-template/releases/latest"
METADATA_PATH = "docs/template-metadata.yml"

# Only these paths belong to the shared infrastructure. Local-only files are
# preserved because updates use the difference between two template commits.
MANAGED_PATHS = (
    "scripts/",
    "tests/",
    ".github/workflows/",
    ".github/ISSUE_TEMPLATE/",
    ".github/pull_request_template.md",
    ".github/copilot-instructions.md",
    ".agents/skills/",
    ".claude/skills/",
    "docs/PROMPT.md",
    "docs/USING_THIS_TEMPLATE.md",
    "docs/CHANGELOG.md",
    "NOTICE",
    "THIRD_PARTY_NOTICES.md",
)


def git(repo: Path, *args: str, input_data: bytes = None) -> bytes:
    result = subprocess.run(
        ["git", "-C", str(repo), *args],
        input=input_data,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.decode("utf-8", errors="replace").strip())
    return result.stdout


def metadata_value(text: str, key: str):
    match = re.search(rf"^{re.escape(key)}:[ \t]*([^\s#]+)", text, re.MULTILINE)
    return match.group(1).strip("\"'") if match else None


def without_commit(text: str) -> str:
    return re.sub(r"^template_commit:[^\n]*\n?", "", text, flags=re.MULTILINE).rstrip() + "\n"


def latest_release() -> str:
    request = urllib.request.Request(
        LATEST_RELEASE_URL,
        headers={"Accept": "application/vnd.github+json", "User-Agent": "protocol-template-updater"},
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response)["tag_name"]


def fetch_commit(repo: Path, source: str, ref: str) -> str:
    git(repo, "fetch", "--quiet", "--depth=1", "--no-tags", "--", source, ref)
    return git(repo, "rev-parse", "FETCH_HEAD^{commit}").decode().strip()


def update_template(repo: Path, source: str, ref: str, from_ref=None, apply=False) -> None:
    repo = Path(git(repo, "rev-parse", "--show-toplevel").decode().strip())
    if apply and git(repo, "status", "--porcelain"):
        raise RuntimeError("Commit or stash existing changes before applying a template update.")

    metadata_path = repo / METADATA_PATH
    if metadata_path.is_symlink() or metadata_path.parent.is_symlink():
        raise RuntimeError(f"{METADATA_PATH} must not use symlinks.")
    current_metadata = metadata_path.read_text(encoding="utf-8") if metadata_path.exists() else ""
    installed_ref = (
        from_ref
        or metadata_value(current_metadata, "template_commit")
        or metadata_value(current_metadata, "template_version")
    )
    if not installed_ref:
        raise RuntimeError("Cannot determine the installed template version; supply --from-ref TAG_OR_COMMIT.")

    if Path(source).exists():
        source = str(Path(source).resolve())
    with tempfile.TemporaryDirectory(prefix="protocol-template-update-") as temp_dir:
        template = Path(temp_dir)
        git(template, "init", "--quiet")
        old_commit = fetch_commit(template, source, installed_ref)
        new_commit = fetch_commit(template, source, ref)
        old_metadata = git(template, "show", f"{old_commit}:{METADATA_PATH}").decode("utf-8")
        new_metadata = git(template, "show", f"{new_commit}:{METADATA_PATH}").decode("utf-8")
        if not metadata_value(new_metadata, "template_version"):
            raise RuntimeError("The selected template has no template_version metadata.")
        if current_metadata and without_commit(current_metadata) != without_commit(old_metadata):
            raise RuntimeError(f"Local customisations in {METADATA_PATH}; reconcile them before updating.")
        new_metadata = without_commit(new_metadata) + f"template_commit: {new_commit}\n"

        diff_args = ("--no-ext-diff", "--no-renames", old_commit, new_commit, "--", *MANAGED_PATHS)
        patch = git(template, "diff", "--binary", *diff_args)
        metadata_changed = current_metadata != new_metadata
        print(f"Installed template: {installed_ref} ({old_commit})")
        print(f"Target template: {ref} ({new_commit})")
        if not patch and not metadata_changed:
            print("No template changes needed.")
            return
        print(git(template, "diff", "--name-status", *diff_args).decode(), end="")
        if metadata_changed:
            print(f"{'M' if metadata_path.exists() else 'A'}\t{METADATA_PATH}")
        if patch:
            git(repo, "apply", "--check", "-", input_data=patch)
        if not apply:
            print("Preview only. Run again with --apply to prepare these changes.")
            return
        if patch:
            git(repo, "apply", "-", input_data=patch)
        metadata_path.parent.mkdir(parents=True, exist_ok=True)
        metadata_path.write_text(new_metadata, encoding="utf-8")
        print("Applied template updates. Review git diff and run tests before committing.")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", nargs="?", default=".", type=Path, help="Protocol repository (default: current directory).")
    parser.add_argument("--ref", help="Template tag, branch, or commit (default: latest published release).")
    parser.add_argument("--from-ref", help="Installed template tag or commit, if not recorded in template metadata.")
    parser.add_argument("--source", default=TEMPLATE_URL, help="Template Git URL or local repository; requires --ref when overridden.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--preview", dest="apply", action="store_false", help="Preview updates without changing files (default).")
    mode.add_argument("--apply", action="store_true", help="Apply the previewed updates to the working tree.")
    parser.set_defaults(apply=False)
    args = parser.parse_args(argv)
    try:
        if args.source != TEMPLATE_URL and not args.ref:
            raise ValueError("Supply --ref when using a different --source.")
        ref = args.ref or latest_release()
        update_template(args.repo, args.source, ref, args.from_ref, args.apply)
    except (OSError, RuntimeError, ValueError, KeyError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
