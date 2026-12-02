"""Behavior and failure-mode tests for repository validation scripts."""

import contextlib
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO_ROOT, "scripts"))

import validate  # noqa: E402


class ValidationTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp_root = os.path.join(self._tmp.name, "repo")
        shutil.copytree(
            REPO_ROOT,
            self.tmp_root,
            ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"),
        )

    def tearDown(self):
        self._tmp.cleanup()

    def _run_quiet(self, fn, *args):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            return fn(*args), buf.getvalue()

    def test_validate_passes_on_repository(self):
        res = subprocess.run(
            [sys.executable, os.path.join(REPO_ROOT, "scripts", "validate.py")],
            capture_output=True,
            text=True,
        )
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)

    def test_duplicate_yaml_keys_fail(self):
        target = os.path.join(self.tmp_root, ".github", "labeler.yml")
        with open(target, "w", encoding="utf-8") as f:
            f.write("area/docs:\n  - test\narea/docs:\n  - dup\n")
        ok, out = self._run_quiet(validate.validate_yaml_files, self.tmp_root)
        self.assertFalse(ok)
        self.assertIn("Duplicate key 'area/docs'", out)

    def test_workflow_commented_permissions_and_write_all_fail(self):
        wf = os.path.join(self.tmp_root, ".github", "workflows", "ci.yml")
        with open(wf, "w", encoding="utf-8") as f:
            f.write("name: CI\non: push\n# permissions:\njobs:\n  test:\n    runs-on: ubuntu-latest\n")
        ok, out = self._run_quiet(validate.validate_workflows, self.tmp_root)
        self.assertFalse(ok)
        self.assertIn("Missing top-level 'permissions:'", out)

        with open(wf, "w", encoding="utf-8") as f:
            f.write("name: CI\non: push\npermissions: write-all\njobs:\n  test:\n    runs-on: ubuntu-latest\n")
        ok, out = self._run_quiet(validate.validate_workflows, self.tmp_root)
        self.assertFalse(ok)
        self.assertIn("Overly broad or non-granular 'permissions:'", out)

    def test_markdown_links_check_covers_dot_github(self):
        tpl = os.path.join(self.tmp_root, ".github", "ISSUE_TEMPLATE", "bug_report.md")
        with open(tpl, "a", encoding="utf-8") as f:
            f.write("\n[Broken](NONEXISTENT.md)\n")
        ok, out = self._run_quiet(validate.validate_markdown_links, self.tmp_root)
        self.assertFalse(ok)
        self.assertIn(".github/ISSUE_TEMPLATE/bug_report.md", out)

    def test_shared_file_parity_detects_drift(self):
        upstream_slack = os.path.join(self.tmp_root, "upstream", ".github", "workflows", "slack.yml")
        with open(upstream_slack, "a", encoding="utf-8") as f:
            f.write("\n# drift\n")
        ok, out = self._run_quiet(validate.validate_shared_file_parity, self.tmp_root)
        self.assertFalse(ok)
        self.assertIn("Drift detected in identical shared file: .github/workflows/slack.yml", out)

    def test_parse_frontmatter_rejects_malformed_inputs(self):
        bad_file = os.path.join(self.tmp_root, "bad.md")
        with open(bad_file, "w", encoding="utf-8") as f:
            f.write("# No frontmatter\n")
        with self.assertRaises(ValueError):
            validate.parse_frontmatter(bad_file)

        with open(bad_file, "w", encoding="utf-8") as f:
            f.write("---\n- list\n- not-mapping\n---\nBody\n")
        with self.assertRaises(ValueError):
            validate.parse_frontmatter(bad_file)

    def test_sync_upstream_detects_leak_missing_file_and_unknown_flag(self):
        script = os.path.join(self.tmp_root, "scripts", "sync-upstream.sh")

        ok_res = subprocess.run(["bash", script, "--check"], capture_output=True, text=True)
        self.assertEqual(ok_res.returncode, 0, msg=ok_res.stdout + ok_res.stderr)

        bad_flag = subprocess.run(["bash", script, "--sync"], capture_output=True, text=True)
        self.assertEqual(bad_flag.returncode, 2)

        upstream_readme = os.path.join(self.tmp_root, "upstream", "README.md")
        with open(upstream_readme, "a", encoding="utf-8") as f:
            f.write("\nBlowhorn AI leak\n")
        leak_res = subprocess.run(["bash", script, "--check"], capture_output=True, text=True)
        self.assertNotEqual(leak_res.returncode, 0)
        self.assertIn("Detected Blowhorn identifier", leak_res.stdout)

        os.remove(upstream_readme)
        missing_res = subprocess.run(["bash", script, "--check"], capture_output=True, text=True)
        self.assertNotEqual(missing_res.returncode, 0)
        self.assertIn("Missing in upstream: README.md", missing_res.stdout)

    def test_sync_labels_dry_run_and_unknown_flag(self):
        script = os.path.join(REPO_ROOT, "scripts", "sync-labels.sh")
        res = subprocess.run(["bash", script, "--dry-run"], capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        planned = [line for line in res.stdout.splitlines() if "[PLAN] Create/Update label:" in line]
        self.assertEqual(len(planned), 32)

        bad_flag = subprocess.run(["bash", script, "--bogus"], capture_output=True, text=True)
        self.assertEqual(bad_flag.returncode, 2)


if __name__ == "__main__":
    unittest.main()
