#!/usr/bin/env python3
"""scripts/init.py
Lightweight, stdlib-only initializer for repositories created from blowhorn-ai/repo-template.
Updates template-specific URLs, branch triggers, and optional template checks safely without
requiring third-party packages or replacing GitHub's native template workflow.
"""

import argparse
import html
import os
import re
import stat
import subprocess
import sys
import tempfile

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TEMPLATE_REPO_SLUG = "blowhorn-ai/repo-template"
OWNER_REPO_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
BRANCH_RE = re.compile(r"^[A-Za-z0-9._-]+(?:/[A-Za-z0-9._-]+)*$")
EMAIL_RE = re.compile(r"^[^@\s<>]+@[^@\s<>]+\.[^@\s<>]+$")
OPTIONAL_WORKFLOWS = {
    "codeql-analysis",
    "dependency-review",
    "label-commenter",
    "labeler",
    "multi-platform",
    "release-drafter",
    "slack",
}


def _run_git(repo_root: str, *args: str) -> str:
    res = subprocess.run(
        ["git", "-C", repo_root, *args],
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode != 0:
        return ""
    return res.stdout.strip()


def detect_owner_repo(repo_root: str) -> str:
    """Infer GitHub owner/repo from origin remote URL when available."""
    url = _run_git(repo_root, "remote", "get-url", "origin")
    if not url:
        return ""
    patterns = (
        r"github\.com[:/]([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+?)(?:\.git)?/?$",
    )
    for pat in patterns:
        match = re.search(pat, url)
        if match:
            return match.group(1)
    return ""


def detect_default_branch(repo_root: str) -> str:
    """Infer default branch from origin/HEAD or current branch, falling back to main."""
    ref = _run_git(repo_root, "symbolic-ref", "--quiet", "--short", "refs/remotes/origin/HEAD")
    if ref.startswith("origin/"):
        return ref[len("origin/") :]
    branch = _run_git(repo_root, "branch", "--show-current")
    if branch and branch not in {"HEAD"} and "/" not in branch:
        return branch
    return "main"


def _validate_inputs(
    owner_repo: str,
    default_branch: str,
    security_email: str,
    support_url: str,
    project_name: str = "",
    description: str = "",
):
    if not OWNER_REPO_RE.fullmatch(owner_repo) or ".." in owner_repo:
        raise ValueError(f"Invalid --owner-repo '{owner_repo}'. Expected '<owner>/<repo>'.")
    if not BRANCH_RE.fullmatch(default_branch) or ".." in default_branch:
        raise ValueError(f"Invalid --default-branch '{default_branch}'.")
    if security_email and not EMAIL_RE.fullmatch(security_email):
        raise ValueError(f"Invalid --security-email '{security_email}'.")
    if support_url and (
        not support_url.startswith(("https://", "http://"))
        or any(ch.isspace() or ord(ch) < 32 or ord(ch) == 127 for ch in support_url)
    ):
        raise ValueError(f"Invalid --support-url '{support_url}'. Must be an http(s) URL without spaces.")
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in project_name):
        raise ValueError("Invalid --project-name: control characters and newlines are not allowed.")
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in description):
        raise ValueError("Invalid --description: control characters and newlines are not allowed.")


def _parse_drop_workflows(raw: str) -> list:
    if not raw.strip():
        return []
    selected = []
    for item in raw.split(","):
        name = item.strip()
        if not name:
            continue
        if name.endswith(".yml"):
            name = name[:-4]
        if name not in OPTIONAL_WORKFLOWS:
            allowed = ", ".join(sorted(OPTIONAL_WORKFLOWS))
            raise ValueError(f"Cannot drop '{item.strip()}'. Allowed optional workflows: {allowed}")
        if name not in selected:
            selected.append(name)
    return selected


def _resolve_contained(repo_root: str, rel_path: str) -> str:
    root_real = os.path.realpath(repo_root)
    raw = os.path.join(repo_root, rel_path)
    full = os.path.realpath(raw)
    if os.path.commonpath([root_real, full]) != root_real:
        raise ValueError(f"Path escapes repository root: {rel_path}")
    if os.path.islink(raw):
        raise ValueError(f"Refusing to modify symlink: {rel_path}")
    return full


def _atomic_write_bytes(full_path: str, data: bytes, mode: int = None):
    parent = os.path.dirname(full_path)
    fd, tmp_path = tempfile.mkstemp(prefix=".init-tmp-", dir=parent)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        if mode is not None:
            os.chmod(tmp_path, stat.S_IMODE(mode))
        os.replace(tmp_path, full_path)
    except BaseException:
        if os.path.lexists(tmp_path):
            os.remove(tmp_path)
        raise


def _transform_issue_config(
    text: str,
    *,
    owner_repo: str,
    security_email: str,
    support_url: str,
    external_brand: bool,
) -> str:
    new_security_url = f"https://github.com/{owner_repo}/security/policy"
    updated = re.sub(
        r"https://github\.com/[^/\s]+/[^/\s]+/security/policy",
        lambda _: new_security_url,
        text,
    )
    if security_email:
        updated = updated.replace("security@blowhorn.ai", security_email)
    if support_url:
        updated = updated.replace("https://blowhorn.ai/support/", support_url)
        if external_brand:
            updated = updated.replace("name: Blowhorn Support", "name: Project Support")
    if external_brand:
        # Remove Layer5 Slack link cleanly while keeping remaining YAML items valid.
        updated = re.sub(
            r"  - name: Layer5 Community Slack\n    url: [^\n]+\n    about: [^\n]+\n",
            "",
            updated,
        )
        if not support_url:
            updated = re.sub(
                r"  - name: Blowhorn Support\n    url: [^\n]+\n    about: [^\n]+\n",
                "",
                updated,
            )
    return updated


def _transform_codeql(text: str, *, default_branch: str) -> str:
    updated = re.sub(
        r"    # Run automatically on blowhorn-ai/repo-template[^\n]*\n"
        r"    # docs\.github\.com[^\n]*\n"
        r"    # workflow_dispatch[^\n]*\n",
        "    # Run on manual workflow_dispatch or when downstream projects opt in via ENABLE_CODEQL=true.\n",
        text,
    )
    updated = re.sub(
        r"[ \t]*\|\|\n[ \t]*\(github\.event_name == 'schedule' && github\.repository == 'blowhorn-ai/repo-template'\)\n",
        "\n",
        updated,
    )
    updated = updated.replace(
        "github.repository == 'blowhorn-ai/repo-template'",
        "github.repository == github.repository",
    )
    return _transform_push_branches(updated, default_branch=default_branch)


def _transform_push_branches(text: str, *, default_branch: str) -> str:
    return re.sub(
        r'(^[ \t]*branches:\s*)\["main",\s*"master"\]',
        lambda m: f'{m.group(1)}["{default_branch}"]',
        text,
        flags=re.MULTILINE,
    )


def _transform_readme(text: str, *, project_name: str, description: str, external_brand: bool) -> str:
    updated = text
    if project_name:
        escaped_name = html.escape(project_name, quote=False)
        if re.search(r"<h1>.*?</h1>", updated, flags=re.DOTALL):
            updated = re.sub(
                r"<h1>.*?</h1>",
                lambda _: f"<h1>{escaped_name}</h1>",
                updated,
                count=1,
            )
        else:
            updated = re.sub(
                r"([ \t]*<!-- project-title:start -->)",
                lambda m: f"  <h1>{escaped_name}</h1>\n\n{m.group(1)}",
                updated,
                count=1,
            )
    if description:
        escaped_desc = html.escape(description, quote=False)
        if "<!-- project-title:start -->" in updated:
            updated = re.sub(
                r"(<!-- project-title:start -->\s*\n\s*<p>)(.*?)(</p>)",
                lambda m: f"{m.group(1)}{escaped_desc}{m.group(3)}",
                updated,
                count=1,
                flags=re.DOTALL,
            )
        else:
            updated = re.sub(
                r"(<h1>.*?</h1>\s*\n\s*<p>)(.*?)(</p>)",
                lambda m: f"{m.group(1)}{escaped_desc}{m.group(3)}",
                updated,
                count=1,
                flags=re.DOTALL,
            )
    if project_name or external_brand:
        for marker in ("template-cta", "template-showcase", "template-stargazers"):
            updated = re.sub(
                rf"[ \t]*<!-- {marker}:start -->.*?<!-- {marker}:end -->[ \t]*\n\n?",
                "",
                updated,
                count=1,
                flags=re.DOTALL,
            )
    if external_brand:
        for marker in ("template-brand", "template-ecosystem"):
            updated = re.sub(
                rf"[ \t]*<!-- {marker}:start -->.*?<!-- {marker}:end -->[ \t]*\n\n?",
                "",
                updated,
                count=1,
                flags=re.DOTALL,
            )
        updated = re.sub(
            r'\s*<a href="https://blowhorn\.ai/">\s*<picture>.*?</picture>\s*</a>\s*\n',
            "\n",
            updated,
            count=1,
            flags=re.DOTALL,
        )
        generic_community = (
            '<div align="center">\n'
            '  <p><a href="CONTRIBUTING.md">Contributing</a> · <a href="CODE_OF_CONDUCT.md">Code of Conduct</a> · <a href="SECURITY.md">Security</a></p>\n'
            "</div>\n"
        )
        updated = re.sub(
            r"<!-- template-community:start -->.*?<!-- template-community:end -->[ \t]*\n?",
            generic_community,
            updated,
            count=1,
            flags=re.DOTALL,
        )
        updated = updated.replace(
            " Replace the logos in [`.github/readme/images/`](.github/readme/images/) and community links when adapting outside Blowhorn AI.",
            "",
        )
    return updated


def _transform_agents(text: str, *, owner_repo: str, retire_template_tests: bool = False) -> str:
    updated = text.replace(
        "working in `blowhorn-ai/repo-template` and repositories generated from it.",
        f"working in `{owner_repo}`.",
    )
    if retire_template_tests:
        updated = updated.replace(
            "| [`scripts/`](scripts/), [`tests/`](tests/) | Template static validator (`validate.py`), lightweight repo initializer (`init.py`), and unit tests |",
            "| [`scripts/`](scripts/) | Repository static validator (`validate.py`) and initializer (`init.py`) |",
        )
    return updated


def _transform_makefile_generated(text: str) -> str:
    updated = re.sub(
        r"^(\tpython3 scripts/validate\.py)$",
        r"\1 --mode generated",
        text,
        flags=re.MULTILINE,
    )
    return re.sub(
        r"^(\tpython3 -m unittest discover -s tests -v)$",
        '\t@if [ -d tests ]; then python3 -m unittest discover -s tests -v; else echo "No tests directory present; skipping unit tests."; fi',
        updated,
        flags=re.MULTILINE,
    )


def _unlink_removed_workflow_refs(text: str, *, dropped: list) -> str:
    updated = text
    for wf_name in dropped:
        updated = re.sub(
            rf"\[([^\]]+)\]\((?:\.\./)?\.github/workflows/{re.escape(wf_name)}\.yml\)",
            r"\1",
            updated,
        )
    return updated


def _transform_template_validation_generated(text: str) -> str:
    return re.sub(
        r"      - name: Validate template and run tests\n"
        r"        if: github\.event\.repository\.is_template == true\n"
        r"        run: make check\n\n"
        r"      - name: Validate generated repository structure\n"
        r"        if: github\.event\.repository\.is_template != true\n"
        r"        run: python3 scripts/validate\.py --mode generated",
        "      - name: Validate repository configuration and links\n"
        "        run: python3 scripts/validate.py --mode generated",
        text,
    )


def initialize_repository(
    repo_root: str,
    *,
    owner_repo: str,
    default_branch: str,
    project_name: str = "",
    description: str = "",
    security_email: str = "",
    support_url: str = "",
    external_brand: bool = False,
    drop_workflows: list = None,
    retire_template_tests: bool = False,
    dry_run: bool = False,
    force: bool = False,
) -> list:
    """Apply lightweight initialization updates to a generated repository atomically."""
    _validate_inputs(
        owner_repo,
        default_branch,
        security_email,
        support_url,
        project_name=project_name,
        description=description,
    )
    if owner_repo.lower() == TEMPLATE_REPO_SLUG and not force:
        raise RuntimeError(
            f"Refusing to modify '{TEMPLATE_REPO_SLUG}' directly; run on a generated repository or pass --force."
        )

    drop_list = drop_workflows or []
    planned_removals = {}

    def _plan_remove(rel_path: str):
        full = _resolve_contained(repo_root, rel_path)
        if os.path.isfile(full):
            planned_removals[rel_path] = full

    for wf_name in drop_list:
        _plan_remove(f".github/workflows/{wf_name}.yml")
    if retire_template_tests:
        _plan_remove("tests/test_validation.py")

    originals = {}
    staged = {}
    full_paths = {}
    orig_modes = {}

    def _plan_update(rel_path: str, transform):
        if rel_path in planned_removals:
            return
        full = _resolve_contained(repo_root, rel_path)
        if not os.path.isfile(full):
            return
        if rel_path not in originals:
            with open(full, "r", encoding="utf-8") as f:
                originals[rel_path] = f.read()
            staged[rel_path] = originals[rel_path]
            full_paths[rel_path] = full
            orig_modes[rel_path] = os.stat(full).st_mode
        staged[rel_path] = transform(staged[rel_path])

    _plan_update(
        ".github/ISSUE_TEMPLATE/config.yml",
        lambda txt: _transform_issue_config(
            txt,
            owner_repo=owner_repo,
            security_email=security_email,
            support_url=support_url,
            external_brand=external_brand,
        ),
    )

    if security_email:
        for rel in ("SECURITY.md", "CONTRIBUTING.md", ".github/ISSUE_TEMPLATE/bug_report.yml"):
            _plan_update(rel, lambda txt: txt.replace("security@blowhorn.ai", security_email))

    for wf_rel in (
        ".github/workflows/ci.yml",
        ".github/workflows/release-drafter.yml",
        ".github/workflows/template-validation.yml",
    ):
        _plan_update(wf_rel, lambda txt: _transform_push_branches(txt, default_branch=default_branch))

    _plan_update(
        ".github/workflows/codeql-analysis.yml",
        lambda txt: _transform_codeql(txt, default_branch=default_branch),
    )

    if drop_list:
        for doc_rel in (
            "README.md",
            "docs/getting-started.md",
            "docs/setup.md",
            "docs/templates-and-labels.md",
            "docs/workflow-policy.md",
        ):
            _plan_update(doc_rel, lambda txt: _unlink_removed_workflow_refs(txt, dropped=drop_list))

    if project_name or description or external_brand:
        _plan_update(
            "README.md",
            lambda txt: _transform_readme(
                txt,
                project_name=project_name,
                description=description,
                external_brand=external_brand,
            ),
        )

    _plan_update(
        "AGENTS.md",
        lambda txt: _transform_agents(
            txt,
            owner_repo=owner_repo,
            retire_template_tests=retire_template_tests,
        ),
    )

    if retire_template_tests:
        _plan_update("Makefile", _transform_makefile_generated)
        _plan_update(".github/workflows/template-validation.yml", _transform_template_validation_generated)

    writes = {rel: text for rel, text in staged.items() if text != originals[rel]}
    changes = [f"update {rel}" for rel in staged if rel in writes] + [
        f"remove {rel}" for rel in planned_removals
    ]

    if dry_run or not changes:
        return changes

    orig_bytes = {}
    for rel, full in full_paths.items():
        if rel in writes:
            with open(full, "rb") as f:
                orig_bytes[rel] = f.read()
    removed_bytes = {}
    removed_modes = {}
    for rel, full in planned_removals.items():
        with open(full, "rb") as f:
            removed_bytes[rel] = f.read()
        removed_modes[rel] = os.stat(full).st_mode

    written = []
    removed = []
    try:
        for rel in writes:
            _atomic_write_bytes(full_paths[rel], writes[rel].encode("utf-8"), orig_modes[rel])
            written.append(rel)
        for rel, full in planned_removals.items():
            os.remove(full)
            removed.append(rel)
    except BaseException:
        for rel in reversed(removed):
            _atomic_write_bytes(planned_removals[rel], removed_bytes[rel], removed_modes[rel])
        for rel in reversed(written):
            _atomic_write_bytes(full_paths[rel], orig_bytes[rel], orig_modes[rel])
        raise

    return changes


def _prompt(label: str, default: str = "") -> str:
    suffix = f" [{default}]" if default else ""
    reply = input(f"{label}{suffix}: ").strip()
    return reply or default


def _prompt_bool(label: str, default: bool = False) -> bool:
    hint = "Y/n" if default else "y/N"
    reply = input(f"{label} [{hint}]: ").strip().lower()
    if not reply:
        return default
    return reply in {"y", "yes"}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Initialize a repository generated from blowhorn-ai/repo-template."
    )
    parser.add_argument("--repo-root", default=REPO_ROOT, help="Repository root directory.")
    parser.add_argument("--owner-repo", default="", help="Target GitHub repository in '<owner>/<repo>' format.")
    parser.add_argument("--default-branch", default="", help="Default branch name (for example 'main' or 'master').")
    parser.add_argument("--project-name", default="", help="Project display name for README.md.")
    parser.add_argument("--description", default="", help="Short project description for README.md.")
    parser.add_argument("--security-email", default="", help="Replacement security contact email.")
    parser.add_argument("--support-url", default="", help="Replacement HTTPS support link for issue chooser.")
    parser.add_argument("--external-brand", action="store_true", help="Remove Blowhorn-specific README/chooser branding.")
    parser.add_argument(
        "--drop-workflows",
        default="",
        help="Comma-separated optional workflows to delete (codeql-analysis,dependency-review,label-commenter,labeler,multi-platform,release-drafter,slack).",
    )
    parser.add_argument(
        "--retire-template-tests",
        action="store_true",
        help="Remove template-only tests/test_validation.py and switch Makefile/CI validation to '--mode generated'.",
    )
    parser.add_argument("--non-interactive", action="store_true", help="Run without interactive prompts.")
    parser.add_argument("--dry-run", action="store_true", help="Print planned changes without writing files.")
    parser.add_argument("--force", action="store_true", help="Allow running even if origin matches blowhorn-ai/repo-template.")
    args = parser.parse_args(argv)

    repo_root = os.path.abspath(args.repo_root)
    detected_repo = detect_owner_repo(repo_root)
    detected_branch = detect_default_branch(repo_root)

    owner_repo = args.owner_repo.strip() or detected_repo
    default_branch = args.default_branch.strip() or detected_branch
    project_name = args.project_name.strip()
    description = args.description.strip()
    security_email = args.security_email.strip()
    support_url = args.support_url.strip()
    external_brand = args.external_brand
    retire_template_tests = args.retire_template_tests
    drop_raw = args.drop_workflows

    if not args.non_interactive:
        if not sys.stdin.isatty():
            if not owner_repo:
                print(
                    "Error: cannot detect GitHub repository in non-interactive mode; pass --owner-repo <owner>/<repo> --non-interactive.",
                    file=sys.stderr,
                )
                return 2
        else:
            try:
                owner_repo = _prompt("Target GitHub repository (<owner>/<repo>)", owner_repo)
                default_branch = _prompt("Default branch", default_branch)
                project_name = _prompt("Project display name (leave blank to keep README heading)", project_name)
                description = _prompt("Short project description (optional)", description)
                external_brand = _prompt_bool(
                    "Adapting outside Blowhorn AI (strip Blowhorn logo/Slack links)?",
                    external_brand,
                )
                if external_brand:
                    security_email = _prompt("Security contact email (optional)", security_email)
                    support_url = _prompt("Support HTTPS URL (optional)", support_url)
                drop_raw = _prompt(
                    "Optional workflows to delete (comma-separated, leave blank to keep all)",
                    drop_raw,
                )
                retire_template_tests = _prompt_bool(
                    "Switch template validation to '--mode generated' and remove tests/test_validation.py?",
                    retire_template_tests,
                )
            except (EOFError, KeyboardInterrupt):
                print("\nAborted; no files modified.", file=sys.stderr)
                return 130

    if not owner_repo:
        print("Error: --owner-repo '<owner>/<repo>' is required when origin remote cannot be detected.", file=sys.stderr)
        return 2

    try:
        drop_workflows = _parse_drop_workflows(drop_raw)
        changes = initialize_repository(
            repo_root,
            owner_repo=owner_repo,
            default_branch=default_branch,
            project_name=project_name,
            description=description,
            security_email=security_email,
            support_url=support_url,
            external_brand=external_brand,
            drop_workflows=drop_workflows,
            retire_template_tests=retire_template_tests,
            dry_run=args.dry_run,
            force=args.force,
        )
    except (ValueError, RuntimeError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    prefix = "[DRY-RUN] " if args.dry_run else ""
    if not changes:
        print(f"{prefix}No changes needed.")
    else:
        for item in changes:
            print(f"{prefix}{item}")
    if not args.dry_run:
        print("\nNext steps:")
        print("  1. Run 'python3 scripts/validate.py --mode generated' (or 'make check').")
        print("  2. Review 'git diff' and customize CI build/test steps in .github/workflows/ci.yml.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
