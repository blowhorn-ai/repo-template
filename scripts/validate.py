#!/usr/bin/env python3
"""scripts/validate.py
Static validation checks for YAML files, GitHub Actions workflows, issue
templates, canonical labels, agent skills, shell scripts, and Markdown links.
"""

import argparse
import os
import re
import subprocess
import sys

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

try:
    import yaml
except ImportError:
    print("Error: PyYAML is required to validate YAML files. Install via: pip install pyyaml")
    sys.exit(1)

EXPECTED_WORKFLOWS = [
    "ci.yml",
    "slack.yml",
    "labeler.yml",
    "label-commenter.yml",
    "release-drafter.yml",
    "multi-platform.yml",
    "codeql-analysis.yml",
]


def log(section: str):
    print(f"\n=== {section} ===")


class UniqueKeyLoader(yaml.SafeLoader):
    """YAML SafeLoader that detects duplicate mapping keys."""

    def construct_mapping(self, node, deep=False):
        mapping = {}
        for key_node, value_node in node.value:
            key = self.construct_object(key_node, deep=deep)
            if key in mapping:
                line = key_node.start_mark.line + 1
                col = key_node.start_mark.column + 1
                raise yaml.constructor.ConstructorError(
                    f"Duplicate key '{key}' found at line {line}, column {col}"
                )
            mapping[key] = self.construct_object(value_node, deep=deep)
        return mapping


def parse_yaml_file(filepath: str):
    """Loads and validates YAML file using PyYAML with duplicate key detection."""
    with open(filepath, "r", encoding="utf-8") as f:
        return list(yaml.load_all(f, Loader=UniqueKeyLoader))


def parse_frontmatter(filepath: str):
    """Extracts and parses YAML frontmatter delimited by --- lines."""
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()
    if not content.startswith("---\n"):
        raise ValueError("Missing leading YAML frontmatter delimiter '---'")
    parts = content.split("\n---\n", 1)
    if len(parts) != 2:
        raise ValueError("Missing closing YAML frontmatter delimiter '---'")
    frontmatter_text = parts[0][4:]
    data = yaml.load(frontmatter_text, Loader=UniqueKeyLoader)
    if not isinstance(data, dict):
        raise ValueError("Frontmatter must be a YAML mapping")
    return data


def validate_yaml_files(repo_root: str = REPO_ROOT):
    log("1. Validating YAML Syntax & Duplicate Keys (PyYAML)")
    yaml_files = []
    for root, dirs, files in os.walk(repo_root):
        if ".git" in dirs:
            dirs.remove(".git")
        for file in files:
            if file.endswith((".yml", ".yaml")):
                yaml_files.append(os.path.join(root, file))

    errors = 0
    for yf in sorted(yaml_files):
        rel = os.path.relpath(yf, repo_root)
        try:
            parse_yaml_file(yf)
            print(f"  [OK] Valid YAML: {rel}")
        except Exception as e:
            print(f"  [FAIL] YAML error in {rel}: {e}")
            errors += 1
    return errors == 0


def _validate_single_workflow(wf_path: str, wf_name: str, repo_root: str) -> int:
    rel_path = os.path.relpath(wf_path, repo_root)
    with open(wf_path, "r", encoding="utf-8") as f:
        content = f.read()

    try:
        docs = parse_yaml_file(wf_path)
    except Exception as e:
        print(f"  [FAIL] Failed to parse workflow {rel_path}: {e}")
        return 1

    wf_doc = docs[0] if len(docs) == 1 and isinstance(docs[0], dict) else None
    if wf_doc is None:
        print(f"  [FAIL] Workflow must contain a single YAML mapping: {rel_path}")
        return 1

    errors = 0
    # PyYAML SafeLoader parses unquoted 'on:' as boolean True.
    if ("on" not in wf_doc and True not in wf_doc) or not isinstance(wf_doc.get("jobs"), dict):
        print(f"  [FAIL] Missing 'on' or 'jobs' mapping in {rel_path}")
        errors += 1

    perms = wf_doc.get("permissions")
    if perms is None:
        print(f"  [FAIL] Missing top-level 'permissions:' block in {rel_path}")
        errors += 1
    elif not isinstance(perms, dict) or perms == "write-all":
        print(f"  [FAIL] Overly broad or non-granular 'permissions:' in {rel_path}")
        errors += 1
    else:
        print(f"  [OK] Security permissions verified in {rel_path}")

    if "wrangler" in content.lower() or "cloudflare" in content.lower():
        print(f"  [FAIL] Cloudflare deployment leak in {rel_path}")
        errors += 1
    if "publish-blowhorn-tells" in content:
        print(f"  [FAIL] Tells npm publish leak in {rel_path}")
        errors += 1

    if wf_name == "multi-platform.yml":
        if "meshery" in content.lower() or "layer5" in content.lower():
            print(f"  [FAIL] Meshery/Layer5 image name leaked in {rel_path}")
            errors += 1
        else:
            print(f"  [OK] Generic container configuration in {rel_path}")
    return errors


def validate_workflows(repo_root: str = REPO_ROOT):
    log("2. Validating GitHub Actions Workflows")
    wf_dir = os.path.join(repo_root, ".github", "workflows")
    if not os.path.isdir(wf_dir):
        print("  [FAIL] Missing workflow directory: .github/workflows")
        return False

    errors = 0
    for wf_name in EXPECTED_WORKFLOWS:
        wf_path = os.path.join(wf_dir, wf_name)
        if not os.path.isfile(wf_path):
            print(f"  [FAIL] Missing expected workflow: .github/workflows/{wf_name}")
            errors += 1

    for entry in sorted(os.listdir(wf_dir)):
        if entry.endswith((".yml", ".yaml")):
            wf_path = os.path.join(wf_dir, entry)
            if os.path.isfile(wf_path):
                errors += _validate_single_workflow(wf_path, entry, repo_root)
    return errors == 0


def validate_issue_templates(repo_root: str = REPO_ROOT):
    log("3. Validating Issue Templates, Config & Labels")
    t_dir = os.path.join(repo_root, ".github", "ISSUE_TEMPLATE")
    errors = 0
    expected_templates = ["bug_report.md", "feature_request.md", "documentation.md", "ci.md", "config.yml"]

    for t_file in expected_templates:
        p = os.path.join(t_dir, t_file)
        rel = os.path.relpath(p, repo_root)
        if not os.path.isfile(p):
            print(f"  [FAIL] Missing template: {rel}")
            errors += 1
            continue

        if t_file == "config.yml":
            try:
                cfg_docs = parse_yaml_file(p)
                cfg = cfg_docs[0] if cfg_docs else {}
            except Exception as e:
                print(f"  [FAIL] Invalid config YAML in {rel}: {e}")
                errors += 1
                continue
            if not isinstance(cfg, dict) or cfg.get("blank_issues_enabled") is not False:
                print(f"  [FAIL] blank_issues_enabled is not false in {rel}")
                errors += 1
            else:
                print(f"  [OK] Blank issues disabled in {rel}")
        else:
            try:
                fm = parse_frontmatter(p)
            except Exception as e:
                print(f"  [FAIL] Invalid YAML frontmatter in {rel}: {e}")
                errors += 1
                continue
            if not fm.get("name") or not fm.get("about"):
                print(f"  [FAIL] Incomplete frontmatter ('name'/'about') in {rel}")
                errors += 1
            else:
                print(f"  [OK] Valid issue template: {rel}")

    labels_path = os.path.join(repo_root, ".github", "labels.yml")
    try:
        labels = parse_yaml_file(labels_path)[0]
        if not isinstance(labels, list) or not labels:
            print("  [FAIL] .github/labels.yml must contain a non-empty list")
            errors += 1
        else:
            for item in labels:
                if not isinstance(item, dict) or not item.get("name") or not item.get("color"):
                    print(f"  [FAIL] Invalid label entry in .github/labels.yml: {item}")
                    errors += 1
                    break
            else:
                print(f"  [OK] Canonical labels verified ({len(labels)} labels)")
    except Exception as e:
        print(f"  [FAIL] Error validating labels.yml: {e}")
        errors += 1
    return errors == 0


def validate_agent_skills(repo_root: str = REPO_ROOT):
    log("4. Validating Agent Skills")
    s_dir = os.path.join(repo_root, ".agents", "skills")
    errors = 0
    expected_skills = ["code-review", "documentation", "repo-navigation", "testing"]

    for skill in expected_skills:
        skill_md = os.path.join(s_dir, skill, "SKILL.md")
        rel = os.path.relpath(skill_md, repo_root)
        if not os.path.isfile(skill_md):
            print(f"  [FAIL] Missing skill file: {rel}")
            errors += 1
            continue
        try:
            fm = parse_frontmatter(skill_md)
        except Exception as e:
            print(f"  [FAIL] Invalid frontmatter in skill {rel}: {e}")
            errors += 1
            continue
        if not fm.get("name") or not fm.get("description"):
            print(f"  [FAIL] Incomplete frontmatter ('name'/'description') in skill {rel}")
            errors += 1
        else:
            print(f"  [OK] Valid agent skill: {rel}")
    return errors == 0


def validate_shell_scripts(repo_root: str = REPO_ROOT):
    log("5. Validating Shell Scripts")
    scripts = [os.path.join(repo_root, "scripts", "sync-labels.sh")]
    errors = 0
    for s in scripts:
        rel = os.path.relpath(s, repo_root)
        if not os.path.isfile(s):
            print(f"  [FAIL] Script not found: {rel}")
            errors += 1
            continue
        if not os.access(s, os.X_OK):
            print(f"  [FAIL] Script is not executable: {rel}")
            errors += 1
        else:
            print(f"  [OK] Executable permissions verified: {rel}")

        res = subprocess.run(["bash", "-n", s], capture_output=True, text=True)
        if res.returncode != 0:
            print(f"  [FAIL] Shell syntax error in {rel}: {res.stderr}")
            errors += 1
        else:
            print(f"  [OK] Shell syntax valid: {rel}")
    return errors == 0


def validate_markdown_links(repo_root: str = REPO_ROOT):
    log("6. Validating Markdown Links")
    md_files = []
    for root, dirs, files in os.walk(repo_root):
        if ".git" in dirs:
            dirs.remove(".git")
        for file in files:
            if file.endswith(".md"):
                md_files.append(os.path.join(root, file))
    md_files.sort()

    errors = 0
    link_pattern = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")

    for mf in md_files:
        rel_src = os.path.relpath(mf, repo_root)
        src_dir = os.path.dirname(mf)
        with open(mf, "r", encoding="utf-8") as f:
            content = f.read()

        for match in link_pattern.finditer(content):
            _, target = match.groups()
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            clean_target = target.split("#")[0]
            if not clean_target:
                continue
            resolved = os.path.normpath(os.path.join(src_dir, clean_target))
            if not os.path.exists(resolved):
                print(f"  [FAIL] Dead link in {rel_src} -> {target} (resolved: {os.path.relpath(resolved, repo_root)})")
                errors += 1

    if errors == 0:
        print(f"  [OK] All internal relative markdown links verified across {len(md_files)} files.")
    return errors == 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run repository template static checks.")
    parser.add_argument(
        "--repo-root",
        default=REPO_ROOT,
        help="Repository root directory to validate (defaults to repository parent of scripts/).",
    )
    args = parser.parse_args(argv)
    repo_root = os.path.abspath(args.repo_root)

    print("Running repository template static checks...")
    success = True
    success &= validate_yaml_files(repo_root)
    success &= validate_workflows(repo_root)
    success &= validate_issue_templates(repo_root)
    success &= validate_agent_skills(repo_root)
    success &= validate_shell_scripts(repo_root)
    success &= validate_markdown_links(repo_root)

    log("Validation Summary")
    if success:
        print("All static validation checks passed.\n")
        return 0
    print("Static validation detected failures. See details above.\n")
    return 1


if __name__ == "__main__":
    sys.exit(main())
