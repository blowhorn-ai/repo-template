"""Behavior and failure-mode tests for repository validation scripts and workflows."""

import contextlib
import io
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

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
            ignore=shutil.ignore_patterns(".git", ".venv", "node_modules", "__pycache__", "*.pyc"),
        )

    def tearDown(self):
        self._tmp.cleanup()

    def _run_quiet(self, fn, *args):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            return fn(*args), buf.getvalue()

    def _path(self, rel: str) -> Path:
        return Path(self.tmp_root, rel)

    def _assert_fails(self, fn, expected_substr: str):
        ok, out = self._run_quiet(fn, self.tmp_root)
        self.assertFalse(ok, msg=f"Expected failure containing {expected_substr!r}, got pass:\n{out}")
        self.assertIn(expected_substr, out)

    def _run_bash(self, script: str, env_overrides=None):
        env = os.environ.copy()
        if env_overrides:
            env.update(env_overrides)
        return subprocess.run(
            ["bash", "-c", script],
            cwd=self.tmp_root,
            env=env,
            capture_output=True,
            text=True,
        )

    def _write_executable(self, directory: Path, name: str, content: str):
        path = directory / name
        path.write_text(content, encoding="utf-8")
        path.chmod(path.stat().st_mode | stat.S_IEXEC)
        return path

    def test_validate_passes_on_repository(self):
        res = subprocess.run(
            [sys.executable, os.path.join(REPO_ROOT, "scripts", "validate.py")],
            capture_output=True,
            text=True,
        )
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)

    def test_yaml_and_config_schema_reject_empty_duplicate_and_malformed_inputs(self):
        self._path(".github/labeler.yml").write_text("area/docs:\n  - test\narea/docs:\n  - dup\n", encoding="utf-8")
        self._assert_fails(validate.validate_yaml_files, "Duplicate key 'area/docs'")

        self._path(".github/labeler.yml").write_text("# comment only\n", encoding="utf-8")
        self._assert_fails(validate.validate_yaml_files, "Empty or comment-only YAML")

        self._path(".github/labeler.yml").write_text("not-a-mapping\n", encoding="utf-8")
        self._assert_fails(validate.validate_yaml_files, "Invalid mapping in .github/labeler.yml")

        self._path(".github/labeler.yml").write_text("area/docs:\n  - changed-files: []\n", encoding="utf-8")
        self._path(".github/dependabot.yml").write_text("version: 2\nupdates: []\n", encoding="utf-8")
        self._assert_fails(validate.validate_yaml_files, "missing non-empty 'updates' list")

    def test_workflow_permissions_pinning_and_pull_request_target_safety(self):
        ci = self._path(".github/workflows/ci.yml")
        ci.write_text("name: CI\non: push\n# permissions:\njobs:\n  test:\n    runs-on: ubuntu-latest\n", encoding="utf-8")
        self._assert_fails(validate.validate_workflows, "Missing top-level 'permissions:'")

        ci.write_text("name: CI\non: push\npermissions: write-all\njobs:\n  test:\n    runs-on: ubuntu-latest\n", encoding="utf-8")
        self._assert_fails(validate.validate_workflows, "Overly broad or non-granular 'permissions:'")

        ci.write_text(Path(REPO_ROOT, ".github/workflows/ci.yml").read_text(encoding="utf-8").replace("  verify:", "  verify:\n    permissions: write-all"))
        self._assert_fails(validate.validate_workflows, "Invalid job or permissions")

        ci.write_text(Path(REPO_ROOT, ".github/workflows/ci.yml").read_text(encoding="utf-8").replace("actions/checkout@", "actions/checkout@main # "))
        self._assert_fails(validate.validate_workflows, "Unpinned action")
        ci.write_text(Path(REPO_ROOT, ".github/workflows/ci.yml").read_text(encoding="utf-8"))

        labeler = self._path(".github/workflows/labeler.yml")
        labeler.write_text(labeler.read_text(encoding="utf-8").replace("actions/labeler@", "actions/checkout@"))
        self._assert_fails(validate.validate_workflows, "Unexpected privileged step")

    def test_container_destination_and_publish_default(self):
        workflow = validate.parse_single_mapping(self._path(".github/workflows/multi-platform.yml"))
        triggers = workflow.get("on", workflow.get(True))
        inputs = triggers["workflow_dispatch"]["inputs"]
        self.assertIs(inputs["push"]["default"], False)
        self.assertNotIn("registry", inputs)
        self.assertEqual(workflow["permissions"], {"contents": "read"})

        build_job = workflow["jobs"]["build"]
        self.assertEqual(build_job["permissions"], {"contents": "read"})
        self.assertEqual(build_job["if"], "${{ !inputs.push }}")
        self.assertFalse(
            any(step.get("uses", "").startswith("docker/login-action@") for step in build_job["steps"])
        )

        publish_job = workflow["jobs"]["publish"]
        self.assertEqual(publish_job["permissions"], {"contents": "read", "packages": "write"})
        self.assertIn("refs/heads/{0}", publish_job["if"])
        self.assertIn("github.event.repository.default_branch", publish_job["if"])
        login = next(step for step in publish_job["steps"] if step.get("uses", "").startswith("docker/login-action@"))
        self.assertEqual(login["with"]["registry"], "ghcr.io")

    def test_issue_form_and_config_reject_schema_and_convention_violations(self):
        bug = self._path(".github/ISSUE_TEMPLATE/bug_report.yml")
        orig_bug = bug.read_text(encoding="utf-8")

        bug.write_text(orig_bug.replace('["kind/bug"]', "[]"), encoding="utf-8")
        self._assert_fails(validate.validate_issue_templates, "Invalid label references")

        bug.write_text(orig_bug.replace("description: Report a reproducible bug or unexpected error.", "description: ''"), encoding="utf-8")
        self._assert_fails(validate.validate_issue_templates, "Incomplete form metadata")

        bug.write_text(orig_bug.replace("type: textarea", "type: multiselect", 1), encoding="utf-8")
        self._assert_fails(validate.validate_issue_templates, "Unsupported form element type 'multiselect'")

        bug.write_text('name: Bug Report\ndescription: Bug\nlabels: ["kind/bug"]\nbody: []\n', encoding="utf-8")
        self._assert_fails(validate.validate_issue_templates, "Missing or empty 'body'")
        bug.write_text(orig_bug, encoding="utf-8")

        doc = self._path(".github/ISSUE_TEMPLATE/documentation.yml")
        orig_doc = doc.read_text(encoding="utf-8")
        doc.write_text(orig_doc.replace("id: problem", "id: location"), encoding="utf-8")
        self._assert_fails(validate.validate_issue_templates, "Duplicate field id 'location'")

        doc.write_text(
            "name: Documentation Improvement\ndescription: Docs\nlabels: [\"area/docs\"]\n"
            "body:\n  - type: markdown\n    id: bad\n    attributes:\n      value: hi\n",
            encoding="utf-8",
        )
        self._assert_fails(validate.validate_issue_templates, "Markdown element cannot declare 'id' or 'validations'")
        doc.write_text(orig_doc, encoding="utf-8")

        ci_form = self._path(".github/ISSUE_TEMPLATE/ci.yml")
        orig_ci = ci_form.read_text(encoding="utf-8")
        ci_form.write_text(orig_ci + 'title: "[CI] dup"\n', encoding="utf-8")
        self._assert_fails(validate.validate_issue_templates, "Invalid YAML issue form")
        ci_form.write_text(orig_ci, encoding="utf-8")

        legacy = self._path(".github/ISSUE_TEMPLATE/bug_report.md")
        legacy.write_text("---\nname: Legacy\nabout: Legacy\n---\nBody\n", encoding="utf-8")
        self._assert_fails(validate.validate_issue_templates, "Unexpected Markdown issue template")
        legacy.unlink()

        cfg = self._path(".github/ISSUE_TEMPLATE/config.yml")
        orig_cfg = cfg.read_text(encoding="utf-8")
        cfg.write_text(orig_cfg.replace("https://blowhorn.ai/support/", "mailto:support@blowhorn.ai"), encoding="utf-8")
        self._assert_fails(validate.validate_issue_templates, "contact_links URL must use http:// or https://")

        cfg.write_text(orig_cfg.replace("blank_issues_enabled: false", "blank_issues_enabled: true"), encoding="utf-8")
        self._assert_fails(validate.validate_issue_templates, "blank_issues_enabled is not false")

    def test_downstream_extensions_are_validated_and_permitted(self):
        # Additional workflow, form (with custom label), skill, and PNG image asset must pass.
        self._path(".github/workflows/docs-check.yml").write_text(
            "name: Docs\non: [pull_request]\npermissions:\n  contents: read\njobs:\n  lint:\n    runs-on: ubuntu-latest\n    steps:\n      - run: echo ok\n",
            encoding="utf-8",
        )
        custom_form = self._path(".github/ISSUE_TEMPLATE/component_api.yml")
        custom_form.write_text(
            "name: API Request\ndescription: Request an API change\nlabels: [\"component/api\"]\n"
            "body:\n  - type: input\n    id: endpoint\n    attributes:\n      label: Endpoint\n    validations:\n      required: true\n",
            encoding="utf-8",
        )
        custom_skill = self._path(".agents/skills/api-design/SKILL.md")
        custom_skill.parent.mkdir()
        custom_skill.write_text("---\nname: api-design\ndescription: API conventions\n---\nBody\n", encoding="utf-8")
        self._path("docs/diagram.png").write_bytes(b"\x89PNG\r\n\x1a\n")
        with open(self._path("docs/setup.md"), "a", encoding="utf-8") as f:
            f.write("\n![Architecture](diagram.png)\n")

        self.assertTrue(self._run_quiet(validate.validate_yaml_files, self.tmp_root)[0])
        self.assertTrue(self._run_quiet(validate.validate_workflows, self.tmp_root)[0])
        self.assertTrue(self._run_quiet(validate.validate_issue_templates, self.tmp_root)[0])
        self.assertTrue(self._run_quiet(validate.validate_agent_skills, self.tmp_root)[0])
        self.assertTrue(self._run_quiet(validate.validate_markdown_links, self.tmp_root)[0])

        # Additional custom form with invalid schema must still be caught.
        custom_form.write_text(custom_form.read_text(encoding="utf-8").replace("type: input", "type: invalid_type"), encoding="utf-8")
        self._assert_fails(validate.validate_issue_templates, "component_api.yml")

    def test_skills_and_frontmatter_validation(self):
        bad_file = os.path.join(self.tmp_root, "bad.md")
        with open(bad_file, "w", encoding="utf-8") as f:
            f.write("# No frontmatter\n")
        with self.assertRaises(ValueError):
            validate.parse_frontmatter(bad_file)

        with open(bad_file, "w", encoding="utf-8") as f:
            f.write("---\n- list\n- not-mapping\n---\nBody\n")
        with self.assertRaises(ValueError):
            validate.parse_frontmatter(bad_file)

        new_skill = self._path(".agents/skills/new/SKILL.md")
        new_skill.parent.mkdir()
        new_skill.write_text("---\nname: wrong\ndescription: example\n---\nBody", encoding="utf-8")
        self._assert_fails(validate.validate_agent_skills, "new/SKILL.md")

        self._path("CLAUDE.md").write_text("Separate instructions", encoding="utf-8")
        self._assert_fails(validate.validate_markdown_links, "must import AGENTS.md")

    def test_path_containment_and_symlink_boundaries(self):
        outside_md = Path(self._tmp.name, "outside_secret.md")
        outside_md.write_text("# External Secret\n", encoding="utf-8")
        outside_yml = Path(self._tmp.name, "outside.yml")
        outside_yml.write_text("secret: value\n", encoding="utf-8")

        # 1. Legitimate internal symlink passes cleanly.
        self._path("docs/contrib-link.md").symlink_to("../CONTRIBUTING.md")
        with open(self._path("docs/setup.md"), "a", encoding="utf-8") as f:
            f.write("\n[Internal Symlink](contrib-link.md#local-checks)\n")
        self.assertTrue(self._run_quiet(validate.validate_markdown_links, self.tmp_root)[0])

        # 2. Markdown symlink escaping repo root is blocked without reading target anchors.
        self._path("docs/leak.md").symlink_to(outside_md)
        with open(self._path("docs/setup.md"), "a", encoding="utf-8") as f:
            f.write("\n[Leak](leak.md#external-secret)\n")
        self._assert_fails(validate.validate_markdown_links, "escapes repository root")
        self._path("docs/leak.md").unlink()

        # 3. Parent traversal escaping repo root fails cleanly.
        doc = self._path("docs/setup.md")
        orig_doc = doc.read_text(encoding="utf-8")
        doc.write_text(orig_doc + "\n[Escape](../../outside_secret.md)\n", encoding="utf-8")
        self._assert_fails(validate.validate_markdown_links, "escapes repository root")
        doc.write_text(orig_doc, encoding="utf-8")

        # 4. Image/SVG symlink escaping repo root is blocked before reading or XML parsing.
        outside_svg = Path(self._tmp.name, "outside.svg")
        outside_svg.write_text("<svg><unclosed>", encoding="utf-8")
        self._path("docs/leak.svg").symlink_to(outside_svg)
        doc.write_text(orig_doc + "\n![Leak SVG](leak.svg)\n", encoding="utf-8")
        self._assert_fails(validate.validate_markdown_links, "escapes repository root")
        self._path("docs/leak.svg").unlink()
        doc.write_text(orig_doc, encoding="utf-8")

        # 5. YAML traversal blocks escaping symlinks.
        self._path(".github/leak.yml").symlink_to(outside_yml)
        self._assert_fails(validate.validate_yaml_files, "Symlink file escapes repository root")

    def test_markdown_anchors_inline_code_images_and_unreadable_files(self):
        doc = self._path("docs/setup.md")
        orig_doc = doc.read_text(encoding="utf-8")

        # Unicode, Setext headings, explicit HTML ids, double backticks, and unmatched backticks must behave accurately.
        doc.write_text(
            orig_doc
            + "\n## Café\n\nSetext Heading\n===\n\n<a id=\"custom-anchor\"></a>\n\n"
            + "[OK Unicode](#café) [OK Setext](#setext-heading) [OK HTML](#custom-anchor)\n"
            + "\nUse ``[Ignored](MISSING_EXAMPLE.md)`` and stray ` backtick.\n",
            encoding="utf-8",
        )
        self.assertTrue(self._run_quiet(validate.validate_markdown_links, self.tmp_root)[0])

        # Stray backtick in prior paragraph must not mask dead link in later paragraph.
        doc.write_text(
            orig_doc + "\nHere is a stray ` backtick.\n\n[Broken](DOES_NOT_EXIST.md)\n\nAnd another `.\n",
            encoding="utf-8",
        )
        self._assert_fails(validate.validate_markdown_links, "DOES_NOT_EXIST.md")

        # Broken heading anchor and HTML href fail.
        doc.write_text(orig_doc + "\n[Broken anchor](workflow-policy.md#nonexistent-anchor)\n", encoding="utf-8")
        self._assert_fails(validate.validate_markdown_links, "Broken heading anchor")

        # Missing Markdown image target fails.
        doc.write_text(orig_doc + "\n![Dead image](nonexistent.png)\n", encoding="utf-8")
        self._assert_fails(validate.validate_markdown_links, "Missing or invalid image asset")
        doc.write_text(orig_doc, encoding="utf-8")

        # Non-UTF-8 Markdown file fails cleanly without uncaught traceback.
        self._path("docs/binary.md").write_bytes(b"\xff\xfe\x00\x00invalid")
        self._assert_fails(validate.validate_markdown_links, "Unreadable Markdown file")
        self._path("docs/binary.md").unlink()

        # Broken HTML <a href> anchor in README fails cleanly.
        readme = self._path("README.md")
        orig_readme = readme.read_text(encoding="utf-8")
        readme.write_text(orig_readme + '\n<a href="#missing-html-anchor">Bad</a>\n', encoding="utf-8")
        self._assert_fails(validate.validate_markdown_links, "Broken heading anchor")

    def test_readme_html_branding_and_svg_validation(self):
        readme = self._path("README.md")
        orig_readme = readme.read_text(encoding="utf-8")

        readme.write_text(re.sub(r"<source[^>]+prefers-color-scheme: dark[^>]+>", "", orig_readme), encoding="utf-8")
        self._assert_fails(validate.validate_markdown_links, "theme-aware <picture> SVG logo")

        readme.write_text(
            orig_readme.replace('<img src=".github/readme/images/blowhorn-lockup-horizontal.svg" width="320" alt="Blowhorn AI">', ""),
            encoding="utf-8",
        )
        self._assert_fails(validate.validate_markdown_links, "theme-aware <picture> SVG logo")

        readme.write_text(
            orig_readme.replace('<img src=".github/readme/images/slack-mark.svg" width="24" height="24" align="absmiddle" alt="Slack">', ""),
            encoding="utf-8",
        )
        self._assert_fails(validate.validate_markdown_links, "Slack mark SVG")
        readme.write_text(orig_readme, encoding="utf-8")

        light_svg = self._path(".github/readme/images/blowhorn-lockup-horizontal.svg")
        orig_svg = light_svg.read_text(encoding="utf-8")

        # Comma-separated viewBox must be accepted.
        light_svg.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0, 0, 100, 40"><rect width="10" height="10"/></svg>', encoding="utf-8")
        self.assertTrue(self._run_quiet(validate.validate_markdown_links, self.tmp_root)[0])

        # Non-positive SVG dimensions, missing viewBox, malformed XML, and missing file must fail.
        light_svg.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 0 40"><rect width="10" height="10"/></svg>', encoding="utf-8")
        self._assert_fails(validate.validate_markdown_links, "non-positive dimensions")

        light_svg.write_text('<svg xmlns="http://www.w3.org/2000/svg"><rect width="10" height="10"/></svg>', encoding="utf-8")
        self._assert_fails(validate.validate_markdown_links, "viewBox")

        light_svg.write_text("<svg><unclosed>", encoding="utf-8")
        self._assert_fails(validate.validate_markdown_links, "Malformed SVG XML")

        light_svg.unlink()
        self._assert_fails(validate.validate_markdown_links, "Missing or invalid image asset")
        light_svg.write_text(orig_svg, encoding="utf-8")

    def test_ci_doc_check_detects_missing_empty_and_whitespace_files(self):
        wf = validate.parse_single_mapping(self._path(".github/workflows/ci.yml"))
        script = wf["jobs"]["verify"]["steps"][1]["run"]
        self.assertEqual(self._run_bash(script).returncode, 0)

        self._path("SECURITY.md").unlink()
        self._path("README.md").write_text("", encoding="utf-8")
        self._path("CONTRIBUTING.md").write_text("   \n\t\n", encoding="utf-8")

        fail = self._run_bash(script)
        self.assertNotEqual(fail.returncode, 0)
        for name in ("SECURITY.md", "README.md", "CONTRIBUTING.md"):
            self.assertIn(f"::error file={name}::", fail.stdout)

    def test_multi_platform_preflight_validates_inputs_ref_and_dockerfile(self):
        wf = validate.parse_single_mapping(self._path(".github/workflows/multi-platform.yml"))
        steps = wf["jobs"]["prepare"]["steps"]
        validate_script, dockerfile_script = steps[0]["run"], steps[2]["run"]

        base_env = {
            "TAG": "v1.0.0",
            "PLATFORMS": "linux/amd64,linux/arm64",
            "PUSH": "false",
            "REF": "refs/heads/feat/test",
            "DEFAULT_BRANCH": "master",
        }
        self.assertEqual(self._run_bash(validate_script, base_env).returncode, 0)

        for key, bad_val, err_text in (
            ("TAG", "bad:tag", "::error::Invalid container image tag"),
            ("PLATFORMS", "windows/amd64", "::error::Invalid container platforms"),
            ("PUSH", "true", "::error::Publishing container images"),
        ):
            res = self._run_bash(validate_script, {**base_env, key: bad_val})
            self.assertNotEqual(res.returncode, 0)
            self.assertIn(err_text, res.stdout)

        self.assertNotEqual(self._run_bash(validate_script, {**base_env, "PUSH": "true", "REF": "refs/tags/master"}).returncode, 0)
        self.assertEqual(self._run_bash(validate_script, {**base_env, "PUSH": "true", "REF": "refs/heads/master"}).returncode, 0)

        missing_df = self._run_bash(dockerfile_script)
        self.assertNotEqual(missing_df.returncode, 0)
        self.assertIn("::error file=Dockerfile::", missing_df.stdout)

        self._path("Dockerfile").write_text("FROM scratch\n", encoding="utf-8")
        self.assertEqual(self._run_bash(dockerfile_script).returncode, 0)

    def test_slack_notification_script_handles_sanitization_and_failures(self):
        if shutil.which("jq") is None:
            self.skipTest("jq executable not installed locally")

        wf = validate.parse_single_mapping(self._path(".github/workflows/slack.yml"))
        script = wf["jobs"]["notify"]["steps"][0]["run"]

        fake_bin = self._path("_fake_bin")
        fake_bin.mkdir()
        payload_capture = self._path("captured_payload.json")
        self._write_executable(
            fake_bin,
            "curl",
            f"""#!/usr/bin/env bash
set -euo pipefail
out_file=""
data_arg=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --output) out_file="$2"; shift 2 ;;
    --data) data_arg="$2"; shift 2 ;;
    *) shift ;;
  esac
done
printf '%s' "$data_arg" > "{payload_capture}"
printf '%s' "${{MOCK_CURL_BODY:-}}" > "$out_file"
if [[ -n "${{MOCK_CURL_EXIT:-}}" && "${{MOCK_CURL_EXIT}}" != "0" ]]; then
  echo "simulated transport error" >&2
  exit "${{MOCK_CURL_EXIT}}"
fi
printf '%s' "${{MOCK_HTTP_CODE:-200}}"
""",
        )

        secret_token = "xoxb-secret-do-not-leak"
        base_env = {
            "PATH": f"{fake_bin}:{os.environ['PATH']}",
            "TOKEN": secret_token,
            "CHANNEL": "C012345",
            "EVENT": "issues",
            "ACTION": "labeled",
            "ACTOR": "alice",
            "REPO": "blowhorn-ai/repo-template",
            "LABEL": "help wanted",
            "ISSUE_TITLE": "Bug <!channel> @HERE\nspoof <https://evil.test|link>",
            "TARGET_URL": "https://github.com/blowhorn-ai/repo-template/issues/8",
            "GITHUB_REPOSITORY": "blowhorn-ai/repo-template",
        }

        self.assertEqual(self._run_bash(script, {**base_env, "TOKEN": ""}).returncode, 0)
        self.assertFalse(payload_capture.exists())

        ok = self._run_bash(script, {**base_env, "MOCK_CURL_BODY": '{"ok":true}'})
        self.assertEqual(ok.returncode, 0, msg=ok.stdout + ok.stderr)
        self.assertNotIn(secret_token, ok.stdout + ok.stderr)
        sent = json.loads(payload_capture.read_text(encoding="utf-8"))
        self.assertIs(sent["mrkdwn"], False)
        self.assertIs(sent["link_names"], False)
        self.assertIs(sent["unfurl_links"], False)
        self.assertNotIn("\n", sent["text"])
        self.assertNotIn("<!channel>", sent["text"])
        self.assertNotIn("@HERE", sent["text"])

        self.assertEqual(self._run_bash(script, {**base_env, "ACTION": "opened", "LABEL": "", "MOCK_CURL_BODY": '{"ok":true}'}).returncode, 0)
        self.assertTrue(json.loads(payload_capture.read_text(encoding="utf-8"))["text"].startswith("New issue in blowhorn-ai/repo-template by @alice:"))

        watch_env = {**base_env, "EVENT": "watch", "ACTION": "started", "LABEL": "", "ISSUE_TITLE": "", "TARGET_URL": "https://github.com/blowhorn-ai/repo-template", "MOCK_CURL_BODY": '{"ok":true}'}
        self.assertEqual(self._run_bash(script, watch_env).returncode, 0)
        self.assertEqual(json.loads(payload_capture.read_text(encoding="utf-8"))["text"], "Starred blowhorn-ai/repo-template by @alice — https://github.com/blowhorn-ai/repo-template")

        for extra in (
            {"MOCK_HTTP_CODE": "503", "MOCK_CURL_BODY": "unavailable"},
            {"MOCK_HTTP_CODE": "200", "MOCK_CURL_BODY": "not-json"},
            {"MOCK_HTTP_CODE": "200", "MOCK_CURL_BODY": '{"ok":false,"error":"channel_not_found"}'},
            {"MOCK_CURL_EXIT": "28"},
        ):
            res = self._run_bash(script, {**base_env, **extra})
            self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
            self.assertIn("::warning::", res.stdout)
            self.assertNotIn(secret_token, res.stdout + res.stderr)

    def test_label_commenter_deduplicates_and_blocks_marker_spoofing(self):
        if shutil.which("jq") is None:
            self.skipTest("jq executable not installed locally")

        wf = validate.parse_single_mapping(self._path(".github/workflows/label-commenter.yml"))
        script = wf["jobs"]["comment"]["steps"][0]["run"]

        fake_bin = self._path("_fake_gh_bin")
        fake_bin.mkdir()
        posted_file = self._path("posted_comment.txt")
        self._write_executable(
            fake_bin,
            "gh",
            f"""#!/usr/bin/env bash
set -euo pipefail
if [[ "$1" == "api" ]]; then
  printf '%s' "${{MOCK_GH_COMMENTS}}"
elif [[ "$1" == "issue" && "$2" == "comment" ]]; then
  printf '%s' "$*" > "{posted_file}"
else
  exit 1
fi
""",
        )

        env = {
            "PATH": f"{fake_bin}:{os.environ['PATH']}",
            "GH_TOKEN": "ghs_dummy",
            "NUMBER": "42",
            "LABEL": "help wanted",
            "GITHUB_REPOSITORY": "example-org/sample-repo",
        }

        spoof = json.dumps([{"user": {"login": "contributor"}, "body": "<!-- blowhorn-label-commenter:help-wanted -->"}])
        first = self._run_bash(script, {**env, "MOCK_GH_COMMENTS": spoof})
        self.assertEqual(first.returncode, 0, msg=first.stdout + first.stderr)
        body = posted_file.read_text(encoding="utf-8")
        self.assertIn("<!-- blowhorn-label-commenter:help-wanted -->", body)
        self.assertIn("`CONTRIBUTING.md`", body)
        self.assertNotIn("blowhorn-ai/repo-template", body)

        posted_file.unlink()
        paginated = json.dumps([]) + json.dumps([
            {"user": {"login": "github-actions[bot]"}, "body": "Help\n\n<!-- blowhorn-label-commenter:help-wanted -->"}
        ])
        dup = self._run_bash(script, {**env, "MOCK_GH_COMMENTS": paginated})
        self.assertEqual(dup.returncode, 0, msg=dup.stdout + dup.stderr)
        self.assertFalse(posted_file.exists())

    def test_workflows_and_dependabot_security_and_trigger_contracts(self):
        wf_dir = self._path(".github/workflows")
        for wf_path in sorted(wf_dir.glob("*.yml")):
            doc = validate.parse_single_mapping(wf_path)
            triggers = doc.get("on", doc.get(True))
            if isinstance(triggers, dict) and "push" in triggers:
                self.assertEqual(sorted(triggers["push"].get("branches", [])), ["main", "master"], msg=wf_path.name)
            for job_name, job in doc["jobs"].items():
                self.assertIsInstance(job.get("timeout-minutes"), int, msg=f"{wf_path.name}:{job_name}")
                self.assertGreater(job["timeout-minutes"], 0)
                for step in job.get("steps", []):
                    uses = str(step.get("uses", ""))
                    if uses:
                        self.assertRegex(uses, r"^[^@ ]+@[a-f0-9]{40}$", msg=f"{wf_path.name}:{uses}")
                    if uses.startswith("actions/checkout@"):
                        self.assertIs(step.get("with", {}).get("persist-credentials"), False, msg=wf_path.name)

        rd = validate.parse_single_mapping(wf_dir / "release-drafter.yml")
        rd_step = rd["jobs"]["update_release_draft"]["steps"][0]
        self.assertRegex(rd_step["uses"], r"^release-drafter/release-drafter@[a-f0-9]{40}$")
        self.assertEqual(rd_step["with"]["config-name"], "release-drafter.yml")
        self.assertNotIn("pull_request", rd.get("on", rd.get(True)))
        self.assertNotIn("publish", rd_step.get("with", {}))
        self.assertIn("refs/heads/{0}", rd["jobs"]["update_release_draft"]["if"])

        dep = validate.parse_single_mapping(self._path(".github/dependabot.yml"))
        ecosystems = {u["package-ecosystem"]: u for u in dep["updates"]}
        self.assertEqual(set(ecosystems.keys()), {"github-actions", "pip"})
        for eco, cfg in ecosystems.items():
            self.assertEqual(cfg["schedule"]["interval"], "weekly", msg=eco)
            self.assertGreater(cfg["open-pull-requests-limit"], 0, msg=eco)
            self.assertNotIn("labels", cfg, msg=eco)

    def test_codeql_configuration_contract(self):
        # Structural configuration contract; live GitHub expression evaluation requires hosted runs.
        codeql = validate.parse_single_mapping(self._path(".github/workflows/codeql-analysis.yml"))
        triggers = codeql.get("on", codeql.get(True))
        for req_event in ("pull_request", "push", "schedule", "workflow_dispatch"):
            self.assertIn(req_event, triggers)
        self.assertEqual(sorted(triggers["push"]["branches"]), ["main", "master"])

        analyze_job = codeql["jobs"]["analyze"]
        self.assertEqual(analyze_job["strategy"]["matrix"]["language"], ["python"])
        expr = " ".join(str(analyze_job["if"]).split())
        self.assertNotIn("dependabot[bot]", expr)
        for clause in (
            "github.event_name == 'workflow_dispatch'",
            "vars.ENABLE_CODEQL != 'false'",
            "vars.ENABLE_CODEQL == 'true'",
            "github.event.repository.is_template == true",
            "github.event_name == 'schedule' && github.repository == 'blowhorn-ai/repo-template'",
        ):
            self.assertIn(clause, expr)

        init_step = next(s for s in analyze_job["steps"] if s.get("uses", "").startswith("github/codeql-action/init@"))
        self.assertEqual(init_step["with"]["build-mode"], "none")
        self.assertFalse(any("autobuild" in s.get("uses", "") for s in analyze_job["steps"]))
        analyze_step = next(s for s in analyze_job["steps"] if s.get("uses", "").startswith("github/codeql-action/analyze@"))
        self.assertEqual(
            analyze_step["with"]["upload"],
            "${{ (github.event_name == 'pull_request' && github.event.pull_request.head.repo.full_name != github.repository) && 'never' || 'always' }}",
        )

    def test_triage_configs_follow_policy_and_allow_downstream_labels(self):
        unprovisioned_or_unvetted = {
            "area/security",
            "status/in-progress",
            "kind/documentation",
            "first-timers-only",
        }
        auto_comment_triggers = {"help wanted", "good first issue"}

        labeler = validate.parse_single_mapping(self._path(".github/labeler.yml"))
        self.assertTrue({"area/docs", "area/ci", "area/tests"}.issubset(labeler.keys()))
        self.assertFalse(set(labeler.keys()) & (unprovisioned_or_unvetted | auto_comment_triggers))

        rd = validate.parse_single_mapping(self._path(".github/release-drafter.yml"))
        rd_labels = {lbl for cat in rd["categories"] for lbl in cat["labels"]}
        self.assertFalse(rd_labels & unprovisioned_or_unvetted)

        for form_name in validate.EXPECTED_ISSUE_FORMS:
            form = validate.parse_single_mapping(self._path(f".github/ISSUE_TEMPLATE/{form_name}"))
            self.assertTrue(form["labels"], msg=form_name)
            self.assertFalse(set(form["labels"]) & (unprovisioned_or_unvetted | auto_comment_triggers), msg=form_name)

        fr_path = self._path(".github/ISSUE_TEMPLATE/feature_request.yml")
        fr_path.write_text(fr_path.read_text(encoding="utf-8").replace('["kind/enhancement"]', '["kind/enhancement", "component/api"]'), encoding="utf-8")
        self.assertTrue(self._run_quiet(validate.validate_issue_templates, self.tmp_root)[0])


if __name__ == "__main__":
    unittest.main()
