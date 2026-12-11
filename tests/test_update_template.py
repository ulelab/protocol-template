"""Tests for shared template updates using unrelated local Git repositories."""

import contextlib
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from scripts import update_template


class UpdateTemplateTests(unittest.TestCase):
    def git(self, repo, *args):
        return subprocess.run(
            ["git", "-C", str(repo), *args], check=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        ).stdout.decode().strip()

    def write(self, repo, name, content):
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def commit(self, repo):
        self.git(repo, "add", "--all")
        self.git(
            repo, "-c", "user.name=Template test", "-c", "user.email=test@example.invalid",
            "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null",
            "commit", "--quiet", "-m", "Test snapshot",
        )
        return self.git(repo, "rev-parse", "HEAD")

    def snapshot(self):
        return {
            str(path.relative_to(self.target)): path.read_bytes()
            for path in self.target.rglob("*")
            if path.is_file() and ".git" not in path.relative_to(self.target).parts
        }

    def run_update(self, **kwargs):
        with contextlib.redirect_stdout(io.StringIO()) as output:
            update_template.update_template(self.target, str(self.source), "2.0.0", **kwargs)
        return output.getvalue()

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        root = Path(self.temp_dir.name)
        self.source = root / "template"
        self.target = root / "protocol"
        for repo in (self.source, self.target):
            repo.mkdir()
            self.git(repo, "init", "--quiet")

        old_files = {
            "docs/template-metadata.yml": "template_version: 1.0.0\ntemplate_license: MIT\n",
            "scripts/helper.py": "setting = 'old'\n" + "# context\n" * 12 + "# local setting\n",
            "scripts/obsolete.py": "old helper\n",
            ".github/workflows/example.yml": "name: old workflow\n",
            "docs/USING_THIS_TEMPLATE.md": "old guide\n",
        }
        for name, content in old_files.items():
            self.write(self.source, name, content)
            self.write(self.target, name, content)
        self.write(self.source, "README.md", "template placeholder\n")
        self.commit(self.source)
        self.git(self.source, "tag", "1.0.0")

        self.protected_files = {
            "README.md": "actual protocol and migration history\n",
            "legacy/source-metadata.yml": "lab: local lab\n",
            "legacy/source.md": "original extraction\n",
            "legacy/source.txt": "original text\n",
            "legacy/source.pdf": "original PDF bytes\n",
            "legacy/images/figure.png": "original image bytes\n",
            "protocol.pdf": "generated protocol PDF\n",
            "CODEOWNERS": "* @protocol-maintainer\n",
            "LICENSE": "local licence\n",
            "CHANGELOG.md": "protocol release history\n",
            "docs/local-notes.md": "local documentation\n",
            "scripts/local_tool.py": "local-only helper\n",
        }
        for name, content in self.protected_files.items():
            self.write(self.target, name, content)
        self.initial_head = self.commit(self.target)

        self.write(self.source, "scripts/helper.py", old_files["scripts/helper.py"].replace("'old'", "'new'"))
        (self.source / "scripts/obsolete.py").unlink()
        self.write(self.source, "scripts/new.py", "new helper\n")
        (self.source / "scripts/new.py").chmod(0o755)
        self.write(self.source, ".github/workflows/example.yml", "name: new workflow\n")
        self.write(self.source, "docs/USING_THIS_TEMPLATE.md", "new guide\n")
        self.write(self.source, "docs/CHANGELOG.md", "template release notes\n")
        self.write(self.source, "docs/template-metadata.yml", "template_version: 2.0.0\ntemplate_license: MIT\n")
        self.write(self.source, "README.md", "new template placeholder\n")
        for name in self.protected_files:
            if name != "scripts/local_tool.py":
                self.write(self.source, name, "upstream content must not replace protocol files\n")
        self.new_commit = self.commit(self.source)
        self.git(self.source, "tag", "2.0.0")

    def test_preview_does_not_change_the_repository(self):
        before = self.snapshot()

        output = self.run_update()

        self.assertIn("Preview only", output)
        self.assertIn("scripts/helper.py", output)
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(self.git(self.target, "status", "--porcelain"), "")
        self.assertEqual(self.git(self.target, "remote"), "")

    def test_apply_updates_shared_files_and_preserves_protocol_content(self):
        self.run_update(apply=True)

        self.assertIn("'new'", (self.target / "scripts/helper.py").read_text())
        self.assertFalse((self.target / "scripts/obsolete.py").exists())
        self.assertTrue((self.target / "scripts/new.py").stat().st_mode & 0o111)
        self.assertEqual((self.target / ".github/workflows/example.yml").read_text(), "name: new workflow\n")
        self.assertEqual((self.target / "docs/CHANGELOG.md").read_text(), "template release notes\n")
        for name, content in self.protected_files.items():
            with self.subTest(path=name):
                self.assertEqual((self.target / name).read_text(), content)
        metadata = (self.target / update_template.METADATA_PATH).read_text()
        self.assertIn("template_version: 2.0.0", metadata)
        self.assertIn(f"template_commit: {self.new_commit}", metadata)
        self.assertEqual(self.git(self.target, "rev-parse", "HEAD"), self.initial_head)
        self.assertEqual(self.git(self.target, "diff", "--cached", "--name-only"), "")

    def test_nonconflicting_local_customisations_are_preserved(self):
        helper = self.target / "scripts/helper.py"
        helper.write_text(helper.read_text().replace("# local setting", "# customised locally"))
        self.commit(self.target)

        self.run_update(apply=True)

        self.assertIn("'new'", helper.read_text())
        self.assertIn("# customised locally", helper.read_text())

    def test_conflict_stops_before_any_files_are_changed(self):
        helper = self.target / "scripts/helper.py"
        helper.write_text(helper.read_text().replace("'old'", "'custom'"))
        self.commit(self.target)
        before = self.snapshot()

        with self.assertRaisesRegex(RuntimeError, "patch"):
            self.run_update(apply=True)

        self.assertEqual(self.snapshot(), before)

    def test_dirty_working_tree_is_preserved(self):
        self.write(self.target, "README.md", "uncommitted protocol edits\n")
        before = self.snapshot()

        with self.assertRaisesRegex(RuntimeError, "Commit or stash"):
            self.run_update(apply=True)

        self.assertEqual(self.snapshot(), before)

    def test_customised_template_metadata_is_preserved(self):
        self.write(self.target, update_template.METADATA_PATH, "template_version: 1.0.0\ntemplate_license: custom\n")
        self.commit(self.target)
        before = self.snapshot()

        with self.assertRaisesRegex(RuntimeError, "Local customisations"):
            self.run_update(apply=True)

        self.assertEqual(self.snapshot(), before)

    def test_metadata_cannot_write_through_a_symlinked_directory(self):
        outside = Path(self.temp_dir.name) / "external-docs"
        (self.target / "docs").rename(outside)
        (self.target / "docs").symlink_to(outside, target_is_directory=True)
        self.commit(self.target)
        metadata = (outside / "template-metadata.yml").read_bytes()

        with self.assertRaisesRegex(RuntimeError, "symlinks"):
            self.run_update(apply=True)

        self.assertEqual((outside / "template-metadata.yml").read_bytes(), metadata)
        self.assertEqual(self.git(self.target, "status", "--porcelain"), "")

    def test_repeated_update_uses_recorded_commit_and_is_idempotent(self):
        self.run_update(apply=True)
        self.commit(self.target)
        before = self.snapshot()

        output = self.run_update(apply=True)

        self.assertIn("No template changes needed", output)
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(self.git(self.target, "status", "--porcelain"), "")

    def test_explicit_baseline_supports_repositories_without_metadata(self):
        (self.target / update_template.METADATA_PATH).unlink()
        self.commit(self.target)
        before = self.snapshot()
        with self.assertRaisesRegex(RuntimeError, "--from-ref"):
            self.run_update(apply=True)
        self.assertEqual(self.snapshot(), before)

        self.run_update(from_ref="1.0.0", apply=True)

        self.assertIn("template_version: 2.0.0", (self.target / update_template.METADATA_PATH).read_text())

    def test_cli_default_and_explicit_preview_leave_repository_unchanged(self):
        before = self.snapshot()
        for flags in ([], ["--preview"]):
            with self.subTest(flags=flags):
                with mock.patch.object(update_template, "TEMPLATE_URL", str(self.source)):
                    with mock.patch.object(update_template, "latest_release", return_value="2.0.0") as release:
                        with contextlib.redirect_stdout(io.StringIO()):
                            result = update_template.main([str(self.target), *flags])

                self.assertEqual(result, 0)
                release.assert_called_once_with()
                self.assertEqual(self.snapshot(), before)

    def test_cli_rejects_preview_and_apply_together(self):
        before = self.snapshot()
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as error:
                update_template.main([str(self.target), "--preview", "--apply"])

        self.assertEqual(error.exception.code, 2)
        self.assertEqual(self.snapshot(), before)

    def test_workflow_can_run_copied_updater_outside_target_checkout(self):
        runner_script = Path(self.temp_dir.name) / "update_template.py"
        runner_script.write_bytes(Path(update_template.__file__).read_bytes())
        command = [
            sys.executable, "-B", str(runner_script), str(self.target),
            "--source", str(self.source), "--ref", "2.0.0",
        ]
        before = self.snapshot()
        preview = subprocess.run(command + ["--preview"], capture_output=True, text=True)
        self.assertEqual(preview.returncode, 0, preview.stderr)
        self.assertEqual(self.snapshot(), before)

        applied = subprocess.run(command + ["--apply"], capture_output=True, text=True)

        self.assertEqual(applied.returncode, 0, applied.stderr)
        self.assertIn("'new'", (self.target / "scripts/helper.py").read_text())
        for name, content in self.protected_files.items():
            self.assertEqual((self.target / name).read_text(), content)
        self.assertEqual(self.git(self.target, "rev-parse", "HEAD"), self.initial_head)


if __name__ == "__main__":
    unittest.main()
