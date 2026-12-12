#!/usr/bin/env python3
"""scripts/validate.py
Static validation for YAML configs, GitHub Actions workflows, issue forms,
agent skills, local Markdown links/anchors, referenced SVG/image assets, and
Claude Code settings (the no-AI-attribution guard).

Diagnostics separate GitHub/format rules ([GitHub schema], YAML, security,
broken links) from template-maintenance defaults ([Template convention]).
"""

import argparse
from html.parser import HTMLParser
import json
import math
import os
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
IGNORED_DIRS = {".git", ".venv", "node_modules"}
EXTERNAL_SCHEMES = ("http://", "https://", "mailto:", "tel:", "data:")

try:
    import yaml
except ImportError:
    print("Error: PyYAML is required to validate YAML files. Install via: pip install pyyaml")
    sys.exit(1)

EXPECTED_WORKFLOWS = (
    "ci.yml",
    "template-validation.yml",
    "dependency-review.yml",
    "slack.yml",
    "labeler.yml",
    "label-commenter.yml",
    "release-drafter.yml",
    "multi-platform.yml",
    "codeql-analysis.yml",
)
EXPECTED_ISSUE_FORMS = (
    "bug_report.yml",
    "feature_request.yml",
    "documentation.yml",
    "ci.yml",
)
EXPECTED_SKILLS = {"code-review", "documentation", "repo-navigation", "testing", "github-workflows"}
ALLOWED_FORM_TYPES = {"markdown", "input", "textarea", "dropdown", "checkboxes", "upload"}
ALLOWED_PERMISSION_LEVELS = {"read", "write", "none"}
UNTRUSTED_EXPR_CONTEXT_RE = re.compile(
    r"(?<![.\w-])(?:"
    r"github\s*(?:\.\s*(?:event|head_ref)|\[\s*['\"](?:event|head_ref)['\"]\s*\])"
    r"|inputs"
    r")(?![A-Za-z0-9_-])",
    re.IGNORECASE,
)
TEMPLATE_REPO_SLUG = "blowhorn-ai/repo-template"
CLAUDE_SETTINGS_REL = ".claude/settings.json"
NO_AI_ATTRIBUTION_HOOK_REL = ".claude/hooks/no-ai-attribution.sh"
CLAUDE_PROJECT_HOOK_RE = re.compile(r"\$\{?CLAUDE_PROJECT_DIR\}?/([^\s\"']+)")


def log(section: str):
    print(f"\n=== {section} ===")


def _is_within_root(path: str, root_real: str) -> bool:
    """Return True if path's resolved realpath stays inside root_real."""
    try:
        return os.path.commonpath([root_real, os.path.realpath(path)]) == root_real
    except (OSError, ValueError):
        return False


def _resolve_repo_path(base_dir: str, rel_ref: str, repo_root: str, *, require_file: bool = False):
    """Resolve rel_ref from base_dir safely inside repo_root before checking/reading targets."""
    if not rel_ref or "\x00" in rel_ref:
        return None, rel_ref, "invalid empty or NUL path"
    root_real = os.path.realpath(repo_root)
    try:
        joined = os.path.normpath(os.path.join(base_dir, rel_ref))
        target_real = os.path.realpath(joined)
        rel_base = root_real if (joined == root_real or joined.startswith(root_real + os.sep)) else repo_root
        rel_disp = os.path.relpath(joined, rel_base)
        contained = os.path.commonpath([root_real, target_real]) == root_real
    except (OSError, ValueError):
        return None, rel_ref, "invalid path"
    if not contained:
        return None, rel_disp, "escapes repository root"
    if not os.path.exists(target_real):
        return None, rel_disp, "missing target"
    if require_file and not os.path.isfile(target_real):
        return None, rel_disp, "target is not a file"
    return target_real, rel_disp, None


def _read_text(filepath: str, repo_root: str) -> str:
    """Verify containment inside repo_root and read UTF-8 text."""
    if not _is_within_root(filepath, os.path.realpath(repo_root)):
        raise ValueError("Path resolves outside repository root")
    with open(filepath, "r", encoding="utf-8") as f:
        return f.read()


def _walk_repo_files(repo_root: str, suffixes: tuple):
    """Return sorted [(rel_path, full_path)] and any symlink-escape errors found."""
    root_real = os.path.realpath(repo_root)
    matches, errors = [], []
    for root, dirs, files in os.walk(repo_root):
        safe_dirs = []
        for d in sorted(dirs):
            if d in IGNORED_DIRS:
                continue
            d_path = os.path.join(root, d)
            if os.path.islink(d_path) and not _is_within_root(d_path, root_real):
                errors.append(f"Symlink directory escapes repository root: {os.path.relpath(d_path, repo_root)}")
            else:
                safe_dirs.append(d)
        dirs[:] = safe_dirs
        for file in sorted(files):
            if not file.endswith(suffixes):
                continue
            full = os.path.join(root, file)
            if not _is_within_root(full, root_real):
                errors.append(f"Symlink file escapes repository root: {os.path.relpath(full, repo_root)}")
            else:
                matches.append((os.path.relpath(full, repo_root), full))
    matches.sort(key=lambda item: item[0])
    return matches, errors


class UniqueKeyLoader(yaml.SafeLoader):
    """YAML SafeLoader that rejects duplicate mapping keys."""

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
    """Load non-empty YAML documents from filepath with duplicate-key detection."""
    with open(filepath, "r", encoding="utf-8") as f:
        docs = list(yaml.load_all(f, Loader=UniqueKeyLoader))
    if not docs or all(doc is None for doc in docs):
        raise ValueError("Empty or comment-only YAML file")
    return docs


def parse_single_mapping(filepath: str) -> dict:
    """Parse a YAML file that must contain a single non-empty mapping."""
    docs = parse_yaml_file(filepath)
    if len(docs) != 1 or not isinstance(docs[0], dict):
        raise ValueError("Must contain a single YAML mapping")
    return docs[0]


def parse_frontmatter(filepath: str) -> dict:
    """Extract and parse YAML frontmatter delimited by --- lines."""
    with open(filepath, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()
    if not lines or lines[0] != "---":
        raise ValueError("Missing leading YAML frontmatter delimiter '---'")
    end_idx = next((i for i in range(1, len(lines)) if lines[i] == "---"), None)
    if end_idx is None:
        raise ValueError("Missing closing YAML frontmatter delimiter '---'")
    data = yaml.load("\n".join(lines[1:end_idx]), Loader=UniqueKeyLoader)
    if not isinstance(data, dict):
        raise ValueError("Frontmatter must be a YAML mapping")
    return data


def _check_config_schema(rel: str, cfg: dict):
    """Validate structure for repository config mappings under .github/."""
    if rel == ".github/dependabot.yml":
        if not isinstance(cfg.get("version"), int):
            return "missing integer 'version'"
        updates = cfg.get("updates")
        if not isinstance(updates, list) or not updates:
            return "missing non-empty 'updates' list"
        for item in updates:
            if not (
                isinstance(item, dict)
                and isinstance(item.get("package-ecosystem"), str) and item["package-ecosystem"].strip()
                and isinstance(item.get("directory"), str) and item["directory"].strip()
                and isinstance(item.get("schedule"), dict)
                and isinstance(item["schedule"].get("interval"), str) and item["schedule"]["interval"].strip()
            ):
                return "each update entry needs 'package-ecosystem', 'directory', and 'schedule.interval'"
            cooldown = item.get("cooldown")
            if cooldown is not None:
                if not isinstance(cooldown, dict):
                    return "'cooldown' must be a mapping"
                days = cooldown.get("default-days")
                if days is not None and (isinstance(days, bool) or not isinstance(days, int) or days < 0):
                    return "'cooldown.default-days' must be a non-negative integer"
            groups = item.get("groups")
            if groups is not None and (
                not isinstance(groups, dict) or not groups or any(not isinstance(g, dict) for g in groups.values())
            ):
                return "'groups' must map group names to configuration mappings"
    elif rel == ".github/labeler.yml":
        if not cfg or any(
            not isinstance(k, str) or not k.strip() or not isinstance(v, list) or not v
            for k, v in cfg.items()
        ):
            return "must map non-empty label names to non-empty rule lists"
    elif rel == ".github/release-drafter.yml":
        tpl, cats = cfg.get("template"), cfg.get("categories")
        if (tpl is None and cats is None) or (
            tpl is not None and (not isinstance(tpl, str) or not tpl.strip())
        ) or (
            cats is not None and (not isinstance(cats, list) or not all(isinstance(c, dict) for c in cats))
        ):
            return "must define valid 'template' string or 'categories' list"
    return None


def validate_yaml_files(repo_root: str = REPO_ROOT):
    log("1. Validating YAML Syntax, Config Schemas & Duplicate Keys (PyYAML)")
    yaml_files, walk_errors = _walk_repo_files(repo_root, (".yml", ".yaml"))
    errors = len(walk_errors)
    for err in walk_errors:
        print(f"  [FAIL] {err}")

    parsed_by_rel = {}
    for rel, yf in yaml_files:
        try:
            docs = parse_yaml_file(yf)
            parsed_by_rel[rel] = docs
            print(f"  [OK] Valid YAML: {rel}")
        except Exception as e:
            print(f"  [FAIL] YAML error in {rel}: {e}")
            errors += 1

    for rel in (".github/dependabot.yml", ".github/labeler.yml", ".github/release-drafter.yml"):
        full = os.path.join(repo_root, rel)
        if not os.path.lexists(full) or rel not in parsed_by_rel:
            continue
        docs = parsed_by_rel[rel]
        if len(docs) != 1 or not isinstance(docs[0], dict):
            print(f"  [FAIL] Invalid mapping in {rel}: must contain a single YAML mapping")
            errors += 1
            continue
        msg = _check_config_schema(rel, docs[0])
        if msg:
            print(f"  [FAIL] Invalid configuration in {rel}: {msg}")
            errors += 1
    return errors == 0


def _iter_gha_expressions(text: str):
    """Yield GitHub Actions expression bodies inside ${{ ... }}, respecting quoted strings."""
    i, n = 0, len(text)
    while i < n:
        start = text.find("${{", i)
        if start == -1:
            break
        pos = start + 3
        in_quote = False
        end = -1
        while pos < n:
            ch = text[pos]
            if in_quote:
                if ch == "'" and pos + 1 < n and text[pos + 1] == "'":
                    pos += 2
                    continue
                if ch == "'":
                    in_quote = False
            elif ch == "'":
                in_quote = True
            elif ch == "}" and pos + 1 < n and text[pos + 1] == "}":
                end = pos
                break
            pos += 1
        if end == -1:
            yield text[start + 3 :]
            break
        yield text[start + 3 : end]
        i = end + 2


def _has_untrusted_run_expr(run_cmd: str) -> bool:
    """Return True if a run script embeds untrusted context expressions inline."""
    return any(UNTRUSTED_EXPR_CONTEXT_RE.search(expr) for expr in _iter_gha_expressions(run_cmd))


def _validate_single_workflow(wf_path: str, repo_root: str) -> int:
    rel_path = os.path.relpath(wf_path, repo_root)
    try:
        wf_doc = parse_single_mapping(wf_path)
    except Exception as e:
        print(f"  [FAIL] Failed to parse workflow {rel_path}: {e}")
        return 1

    errors = 0
    # PyYAML SafeLoader parses unquoted 'on:' as boolean True.
    events = wf_doc.get("on", wf_doc.get(True))
    if isinstance(events, str):
        events = [events]
    jobs = wf_doc.get("jobs")
    if not isinstance(events, (list, dict)) or not events or not isinstance(jobs, dict) or not jobs:
        print(f"  [FAIL] Missing or invalid 'on' / 'jobs' mapping in {rel_path}")
        errors += 1

    perms = wf_doc.get("permissions")
    if perms is None:
        print(f"  [FAIL] Missing top-level 'permissions:' block in {rel_path}")
        errors += 1
    elif not isinstance(perms, dict) or perms == "write-all":
        print(f"  [FAIL] Overly broad or non-granular 'permissions:' in {rel_path}")
        errors += 1
    elif any(str(v).lower() not in {"read", "none"} for v in perms.values()):
        print(f"  [FAIL] Top-level 'permissions:' in {rel_path} must be read-only or empty '{{}}'; scope write permissions to individual jobs")
        errors += 1
    else:
        print(f"  [OK] Security permissions verified in {rel_path}")

    if not isinstance(jobs, dict) or not isinstance(events, (list, dict)):
        return errors or 1

    for name, job in jobs.items():
        if not isinstance(job, dict) or not isinstance(job.get("permissions", {}), dict):
            print(f"  [FAIL] Invalid job or permissions in {rel_path}: {name}")
            errors += 1
            continue
        job_perms = job.get("permissions", {})
        if any(str(v).lower() not in ALLOWED_PERMISSION_LEVELS for v in job_perms.values()):
            print(f"  [FAIL] Invalid job permission level in {rel_path}: {name}")
            errors += 1
        if not job.get("uses"):
            timeout = job.get("timeout-minutes")
            if isinstance(timeout, bool) or not isinstance(timeout, int) or timeout <= 0:
                print(f"  [FAIL] Missing or non-positive 'timeout-minutes' in {rel_path}: {name}")
                errors += 1
        steps = job.get("steps", [])
        if not isinstance(steps, list) or (not steps and not job.get("uses")):
            print(f"  [FAIL] Missing steps or reusable workflow in {rel_path}: {name}")
            errors += 1
            continue
        for step in [job, *steps]:
            if not isinstance(step, dict):
                errors += 1
                continue
            action = step.get("uses", "")
            if action and not (
                str(action).startswith("./") or re.fullmatch(r"[^@ ]+@[a-f0-9]{40}", str(action))
            ):
                print(f"  [FAIL] Unpinned action in {rel_path}: {action}")
                errors += 1
            if str(action).startswith("actions/checkout@"):
                with_cfg = step.get("with")
                if not isinstance(with_cfg, dict) or with_cfg.get("persist-credentials") is not False:
                    print(f"  [FAIL] actions/checkout missing 'persist-credentials: false' in {rel_path}: {name}")
                    errors += 1
            run_cmd = step.get("run")
            if isinstance(run_cmd, str) and _has_untrusted_run_expr(run_cmd):
                print(f"  [FAIL] Untrusted inline expression in 'run:' script in {rel_path}: {name} (pass via env:)")
                errors += 1
            if "pull_request_target" in events and (
                "run" in step or (action and not str(action).startswith("actions/labeler@"))
            ):
                print(f"  [FAIL] Unexpected privileged step in {rel_path}")
                errors += 1
    return errors


def validate_workflows(repo_root: str = REPO_ROOT, *, template_mode: bool = True):
    log("2. Validating GitHub Actions Workflows")
    wf_dir = os.path.join(repo_root, ".github", "workflows")
    if not os.path.isdir(wf_dir):
        print("  [FAIL] Missing workflow directory: .github/workflows")
        return False

    errors = 0
    if template_mode:
        for wf_name in EXPECTED_WORKFLOWS:
            if not os.path.isfile(os.path.join(wf_dir, wf_name)):
                print(f"  [FAIL] [Template convention] Missing expected workflow: .github/workflows/{wf_name}")
                errors += 1

    root_real = os.path.realpath(repo_root)
    for entry in sorted(os.listdir(wf_dir)):
        if entry.endswith((".yml", ".yaml")):
            wf_path = os.path.join(wf_dir, entry)
            if not _is_within_root(wf_path, root_real):
                print(f"  [FAIL] Symlink escapes repository root: .github/workflows/{entry}")
                errors += 1
            elif os.path.isfile(wf_path):
                errors += _validate_single_workflow(wf_path, repo_root)
    return errors == 0


def _nonempty_str(val) -> bool:
    return isinstance(val, str) and bool(val.strip())


def _validate_issue_config(config_path: str, repo_root: str, *, template_mode: bool = True) -> int:
    rel = os.path.relpath(config_path, repo_root)
    if not template_mode and not os.path.lexists(config_path):
        return 0
    resolved, _, err = _resolve_repo_path(repo_root, rel, repo_root, require_file=True)
    if err:
        print(f"  [FAIL] Issue config {rel}: {err}")
        return 1
    try:
        cfg = parse_single_mapping(resolved)
    except Exception as e:
        print(f"  [FAIL] Invalid config YAML in {rel}: {e}")
        return 1

    errors = 0
    if template_mode:
        if cfg.get("blank_issues_enabled") is not False:
            print(f"  [FAIL] [Template convention] blank_issues_enabled is not false in {rel}")
            errors += 1
        else:
            print(f"  [OK] Blank issues disabled in {rel}")
    elif "blank_issues_enabled" in cfg and not isinstance(cfg["blank_issues_enabled"], bool):
        print(f"  [FAIL] [GitHub schema] blank_issues_enabled must be boolean in {rel}")
        errors += 1

    links = cfg.get("contact_links")
    if links is not None:
        if not isinstance(links, list) or not links:
            print(f"  [FAIL] [GitHub schema] contact_links must be a non-empty list in {rel}")
            return errors + 1
        for item in links:
            if not isinstance(item, dict) or not _nonempty_str(item.get("name")) or not _nonempty_str(item.get("about")):
                print(f"  [FAIL] [GitHub schema] Incomplete contact_links metadata in {rel}")
                errors += 1
                continue
            url = item.get("url")
            if not isinstance(url, str) or not url.startswith(("https://", "http://")):
                print(f"  [FAIL] [GitHub schema] contact_links URL must use http:// or https:// in {rel}: {url}")
                errors += 1
    return errors


def _validate_issue_form(form_path: str, repo_root: str, *, template_mode: bool = True) -> int:
    rel = os.path.relpath(form_path, repo_root)
    resolved, _, err = _resolve_repo_path(repo_root, rel, repo_root, require_file=True)
    if err:
        print(f"  [FAIL] [GitHub schema] Issue form {rel}: {err}")
        return 1
    try:
        fm = parse_single_mapping(resolved)
    except Exception as e:
        print(f"  [FAIL] [GitHub schema] Invalid YAML issue form in {rel}: {e}")
        return 1

    errors = 0
    if not _nonempty_str(fm.get("name")) or len(fm["name"].strip()) <= 3 or not _nonempty_str(fm.get("description")):
        print(f"  [FAIL] [GitHub schema] Incomplete form metadata ('name'/'description') in {rel}")
        errors += 1

    labels = fm.get("labels")
    if template_mode:
        if not isinstance(labels, list) or not labels or not all(_nonempty_str(lbl) for lbl in labels):
            print(f"  [FAIL] [Template convention] Invalid label references in {rel}")
            errors += 1
    elif labels is not None and (not isinstance(labels, list) or not all(_nonempty_str(lbl) for lbl in labels)):
        print(f"  [FAIL] [GitHub schema] 'labels' must be a list of non-empty strings in {rel}")
        errors += 1

    body = fm.get("body")
    if not isinstance(body, list) or not body:
        print(f"  [FAIL] [GitHub schema] Missing or empty 'body' field list in {rel}")
        return errors + 1

    seen_ids = set()
    for idx, field in enumerate(body):
        if not isinstance(field, dict):
            print(f"  [FAIL] [GitHub schema] Form element #{idx + 1} must be a mapping in {rel}")
            errors += 1
            continue
        ftype, attrs, vals = field.get("type"), field.get("attributes"), field.get("validations")
        if ftype not in ALLOWED_FORM_TYPES or not isinstance(attrs, dict):
            msg = f"Unsupported form element type '{ftype}'" if ftype not in ALLOWED_FORM_TYPES else f"Missing 'attributes' mapping for '{ftype}'"
            print(f"  [FAIL] [GitHub schema] {msg} in {rel}")
            errors += 1
            continue
        if vals is not None and not isinstance(vals, dict):
            print(f"  [FAIL] [GitHub schema] 'validations' must be a mapping in {rel}")
            errors += 1

        if ftype == "markdown":
            if "id" in field or "validations" in field:
                print(f"  [FAIL] [GitHub schema] Markdown element cannot declare 'id' or 'validations' in {rel}")
                errors += 1
            if not _nonempty_str(attrs.get("value")):
                print(f"  [FAIL] [GitHub schema] Markdown element missing 'attributes.value' in {rel}")
                errors += 1
            continue

        fid = field.get("id")
        if fid is not None:
            if not isinstance(fid, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", fid):
                print(f"  [FAIL] [GitHub schema] Invalid field 'id' in {rel}: {fid}")
                errors += 1
            elif fid in seen_ids:
                print(f"  [FAIL] [GitHub schema] Duplicate field id '{fid}' in {rel}")
                errors += 1
            else:
                seen_ids.add(fid)

        tag = fid or idx + 1
        if not _nonempty_str(attrs.get("label")):
            print(f"  [FAIL] [GitHub schema] Field '{tag}' missing 'attributes.label' in {rel}")
            errors += 1

        opts = attrs.get("options")
        if ftype == "dropdown" and (not isinstance(opts, list) or not opts or not all(_nonempty_str(o) for o in opts)):
            print(f"  [FAIL] [GitHub schema] Dropdown '{tag}' requires non-empty string options in {rel}")
            errors += 1
        elif ftype == "checkboxes":
            if "validations" in field:
                print(f"  [FAIL] [GitHub schema] Checkboxes '{tag}' must validate options individually in {rel}")
                errors += 1
            if not isinstance(opts, list) or not opts or not all(
                isinstance(o, dict) and _nonempty_str(o.get("label"))
                and ("required" not in o or isinstance(o["required"], bool))
                for o in opts
            ):
                print(f"  [FAIL] [GitHub schema] Checkboxes '{tag}' requires option mappings with 'label' in {rel}")
                errors += 1

        if isinstance(vals, dict) and "required" in vals and not isinstance(vals["required"], bool):
            print(f"  [FAIL] [GitHub schema] 'validations.required' must be boolean in {rel}")
            errors += 1

    if errors == 0:
        print(f"  [OK] Valid YAML issue form: {rel}")
    return errors


def validate_issue_templates(repo_root: str = REPO_ROOT, *, template_mode: bool = True):
    log("3. Validating Issue Templates and Config")
    t_dir = os.path.join(repo_root, ".github", "ISSUE_TEMPLATE")
    if not os.path.isdir(t_dir):
        if template_mode:
            print("  [FAIL] Missing issue template directory: .github/ISSUE_TEMPLATE")
            return False
        print("  [OK] No .github/ISSUE_TEMPLATE directory present.")
        return True

    errors = _validate_issue_config(os.path.join(t_dir, "config.yml"), repo_root, template_mode=template_mode)
    yaml_forms = set()
    for entry in sorted(os.listdir(t_dir)):
        if entry.endswith(".md"):
            if template_mode:
                print(f"  [FAIL] [Template convention] Unexpected Markdown issue template alongside YAML forms: .github/ISSUE_TEMPLATE/{entry}")
                errors += 1
        elif entry != "config.yml" and entry.endswith((".yml", ".yaml")):
            yaml_forms.add(entry)
            errors += _validate_issue_form(os.path.join(t_dir, entry), repo_root, template_mode=template_mode)

    if template_mode:
        for expected in EXPECTED_ISSUE_FORMS:
            if expected not in yaml_forms:
                print(f"  [FAIL] [Template convention] Missing issue form: .github/ISSUE_TEMPLATE/{expected}")
                errors += 1
    return errors == 0


def validate_agent_skills(repo_root: str = REPO_ROOT, *, template_mode: bool = True):
    log("4. Validating Agent Skills")
    s_dir = os.path.join(repo_root, ".agents", "skills")
    errors = 0
    root_real = os.path.realpath(repo_root)
    discovered = set(EXPECTED_SKILLS) if template_mode else set()

    if os.path.isdir(s_dir):
        for entry in os.scandir(s_dir):
            if entry.is_dir():
                if not _is_within_root(entry.path, root_real):
                    print(f"  [FAIL] Skill symlink escapes repository root: .agents/skills/{entry.name}")
                    errors += 1
                else:
                    discovered.add(entry.name)

    for skill in sorted(discovered):
        rel = os.path.join(".agents", "skills", skill, "SKILL.md")
        resolved, _, err = _resolve_repo_path(repo_root, rel, repo_root, require_file=True)
        if err:
            prefix = "[Template convention] " if skill in EXPECTED_SKILLS else ""
            print(f"  [FAIL] {prefix}Invalid skill file {rel}: {err}")
            errors += 1
            continue
        try:
            fm = parse_frontmatter(resolved)
        except Exception as e:
            print(f"  [FAIL] Invalid frontmatter in skill {rel}: {e}")
            errors += 1
            continue
        if fm.get("name") != skill or not _nonempty_str(fm.get("description")):
            print(f"  [FAIL] Incomplete frontmatter ('name'/'description') in skill {rel}")
            errors += 1
        else:
            print(f"  [OK] Valid agent skill: {rel}")
    return errors == 0


class _MarkdownHtmlParser(HTMLParser):
    """Collects HTML links, images, picture sources, headings, and explicit id/name anchors."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.hrefs, self.images, self.srcset_refs = [], [], []
        self.picture_dark_sources, self.picture_fallback_imgs = [], []
        self.explicit_ids, self.html_headings = set(), []
        self._in_picture = False
        self._heading_tag = None
        self._heading_buf = []

    def handle_starttag(self, tag, attrs):
        tag_l = tag.lower()
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        if attr_map.get("id", "").strip():
            self.explicit_ids.add(attr_map["id"].strip())
        if tag_l == "picture":
            self._in_picture = True
        elif tag_l == "a":
            if "href" in attr_map:
                self.hrefs.append(attr_map["href"])
            if attr_map.get("name", "").strip():
                self.explicit_ids.add(attr_map["name"].strip())
        elif tag_l == "img" and "src" in attr_map:
            info = {"src": attr_map["src"], "alt": attr_map.get("alt", ""), "in_picture": self._in_picture}
            self.images.append(info)
            if self._in_picture:
                self.picture_fallback_imgs.append(info)
        elif tag_l == "source" and "srcset" in attr_map:
            candidates = [part.strip().split()[0] for part in attr_map["srcset"].split(",") if part.strip()]
            self.srcset_refs.extend(candidates)
            if self._in_picture and "prefers-color-scheme: dark" in attr_map.get("media", ""):
                self.picture_dark_sources.append(candidates)
        elif tag_l in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            self._heading_tag, self._heading_buf = tag_l, []

    def handle_endtag(self, tag):
        tag_l = tag.lower()
        if tag_l == "picture":
            self._in_picture = False
        elif tag_l == self._heading_tag:
            text = "".join(self._heading_buf).strip()
            if text:
                self.html_headings.append(text)
            self._heading_tag, self._heading_buf = None, []

    def handle_data(self, data):
        if self._heading_tag is not None:
            self._heading_buf.append(data)


def _strip_fenced_blocks(content: str) -> str:
    """Replace fenced code blocks with empty lines while preserving line structure."""
    out, fence = [], None
    for line in content.splitlines():
        stripped = line.lstrip()
        if fence is None and stripped.startswith(("```", "~~~")):
            fence = stripped[:3]
            out.append("")
        elif fence is not None:
            out.append("")
            if stripped.startswith(fence):
                fence = None
        else:
            out.append(line)
    return "\n".join(out)


def _strip_inline_code(text: str) -> str:
    """Strip balanced inline backtick spans per paragraph so unmatched backticks never bleed."""
    out = []
    for chunk in re.split(r"(\r?\n[ \t]*\r?\n)", text):
        runs = list(re.finditer(r"`+", chunk))
        if not runs:
            out.append(chunk)
            continue
        pos, idx = 0, 0
        while idx < len(runs):
            opener = runs[idx]
            n_ticks = opener.end() - opener.start()
            closer = next((j for j in range(idx + 1, len(runs)) if runs[j].end() - runs[j].start() == n_ticks), -1)
            if closer == -1:
                idx += 1
                continue
            out.extend((chunk[pos : opener.start()], " "))
            pos = runs[closer].end()
            idx = closer + 1
        out.append(chunk[pos:])
    return "".join(out)


def _scan_balanced(text: str, start: int, open_ch: str, close_ch: str) -> int:
    """Return index right after balanced close_ch matching open_ch at start, or -1."""
    depth, i, n = 1, start + 1, len(text)
    while i < n and depth > 0:
        if text[i] == "\\" and i + 1 < n:
            i += 2
            continue
        depth += (text[i] == open_ch) - (text[i] == close_ch)
        i += 1
    return i if depth == 0 else -1


def _iter_markdown_refs(text: str):
    """Yield (is_image, target) for Markdown [text](dest) and ![alt](dest)."""
    i, n = 0, len(text)
    while i < n:
        is_image = text[i] == "!" and i + 1 < n and text[i + 1] == "["
        b_start = i + 1 if is_image else (i if text[i] == "[" else -1)
        if b_start == -1:
            i += 1
            continue
        b_end = _scan_balanced(text, b_start, "[", "]")
        if b_end == -1 or b_end >= n or text[b_end] != "(":
            i = b_start + 1
            continue
        p_end = _scan_balanced(text, b_end, "(", ")")
        if p_end == -1:
            i = b_start + 1
            continue
        inner = text[b_end + 1 : p_end - 1].strip()
        if inner.startswith("<"):
            gt = inner.find(">")
            target = inner[1:gt].strip() if gt != -1 else inner[1:].split()[0]
        else:
            m = re.match(r"^([^\s\"']+)", inner)
            target = m.group(1) if m else ""
        if target:
            yield is_image, target
        i = p_end


def _slugify_heading(text: str) -> str:
    cleaned = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    cleaned = re.sub(r"<[^>]+>", "", cleaned).replace("`", "").strip().lower()
    kept = [ch for ch in cleaned if ch in {" ", "-", "_"} or unicodedata.category(ch)[0] in {"L", "N"}]
    return "".join(kept).replace(" ", "-")


def _extract_heading_anchors(content: str) -> set:
    lines = _strip_fenced_blocks(content).splitlines()
    if lines and lines[0] == "---":
        fm_end = next((i for i in range(1, len(lines)) if lines[i] == "---"), None)
        if fm_end is not None:
            lines = lines[fm_end + 1 :]
    anchors, counts = set(), {}

    def record(raw_title: str):
        slug = _slugify_heading(raw_title)
        if not slug:
            return
        idx = counts.get(slug, 0)
        counts[slug] = idx + 1
        anchors.add(slug if idx == 0 else f"{slug}-{idx}")

    for idx, line in enumerate(lines):
        atx = re.match(r"^\s{0,3}#{1,6}\s+(.*?)\s*#*\s*$", line)
        if atx:
            record(atx.group(1))
        elif (
            idx + 1 < len(lines)
            and line.strip()
            and not line.lstrip().startswith(("#", ">", "-", "*", "+", "|", "<"))
            and re.fullmatch(r"\s{0,3}(=+|-+)\s*", lines[idx + 1])
        ):
            record(line.strip())

    parser = _MarkdownHtmlParser()
    parser.feed("\n".join(lines))
    for htext in parser.html_headings:
        record(htext)
    anchors.update(parser.explicit_ids)
    return anchors


def _validate_svg_asset(svg_real: str, rel_disp: str) -> int:
    try:
        root = ET.parse(svg_real).getroot()
    except (ET.ParseError, OSError, UnicodeDecodeError) as e:
        print(f"  [FAIL] Malformed SVG XML in {rel_disp}: {e}")
        return 1
    if root.tag not in {"{http://www.w3.org/2000/svg}svg", "svg"}:
        print(f"  [FAIL] Asset is not an SVG root element: {rel_disp}")
        return 1
    parts = [p for p in re.split(r"[\s,]+", root.attrib.get("viewBox", "").strip()) if p]
    if len(parts) != 4:
        print(f"  [FAIL] SVG missing valid 4-value viewBox: {rel_disp}")
        return 1
    try:
        vals = [float(p) for p in parts]
    except ValueError:
        print(f"  [FAIL] Non-numeric SVG viewBox in {rel_disp}")
        return 1
    if any(not math.isfinite(v) for v in vals) or vals[2] <= 0 or vals[3] <= 0 or len(list(root)) == 0:
        print(f"  [FAIL] SVG has non-positive dimensions or empty content: {rel_disp}")
        return 1
    for elem in root.iter():
        tag_name = elem.tag.rsplit("}", 1)[-1].lower()
        if tag_name == "script" or any(attr.lower().startswith("on") for attr in elem.attrib):
            print(f"  [FAIL] SVG contains unsafe script or event handler: {rel_disp}")
            return 1
    return 0


def _validate_local_image(base_dir: str, raw_ref: str, src_rel: str, repo_root: str, seen_svgs: set) -> int:
    clean_ref = raw_ref.split("#", 1)[0].split("?", 1)[0].strip()
    if not clean_ref or clean_ref.startswith(EXTERNAL_SCHEMES):
        return 0
    resolved, rel_disp, err = _resolve_repo_path(base_dir, clean_ref, repo_root, require_file=True)
    if err:
        print(f"  [FAIL] Missing or invalid image asset referenced in {src_rel}: {raw_ref} ({err})")
        return 1
    if resolved.endswith(".svg") and resolved not in seen_svgs:
        seen_svgs.add(resolved)
        return _validate_svg_asset(resolved, rel_disp)
    return 0


def validate_markdown_links(repo_root: str = REPO_ROOT, *, template_mode: bool = True):
    log("5. Validating Markdown Links, Anchors, and Image Assets")
    md_files, walk_errors = _walk_repo_files(repo_root, (".md",))
    errors = len(walk_errors)
    for err in walk_errors:
        print(f"  [FAIL] {err}")

    if template_mode:
        for req_name in ("AGENTS.md", "CLAUDE.md"):
            if not os.path.isfile(os.path.join(repo_root, req_name)):
                print(f"  [FAIL] [Template convention] Missing {req_name}")
                errors += 1
        claude_path = os.path.join(repo_root, "CLAUDE.md")
        if os.path.isfile(claude_path):
            try:
                if _read_text(claude_path, repo_root).strip() != "@AGENTS.md":
                    print("  [FAIL] [Template convention] CLAUDE.md must import AGENTS.md")
                    errors += 1
            except Exception as e:
                print(f"  [FAIL] Failed reading CLAUDE.md: {e}")
                errors += 1

    anchor_cache, file_docs = {}, []
    seen_real = set()
    for rel_src, mf in md_files:
        mf_real = os.path.realpath(mf)
        if mf_real in seen_real:
            continue
        seen_real.add(mf_real)
        try:
            raw = _read_text(mf_real, repo_root)
        except Exception as e:
            print(f"  [FAIL] Unreadable Markdown file {rel_src}: {e}")
            errors += 1
            continue
        anchor_cache[mf_real] = _extract_heading_anchors(raw)
        file_docs.append((rel_src, mf_real, raw))

    seen_svgs, readme_parser = set(), None
    readme_real = os.path.realpath(os.path.join(repo_root, "README.md"))

    for rel_src, mf_real, raw in file_docs:
        src_dir = os.path.dirname(mf_real)
        scan_text = _strip_inline_code(_strip_fenced_blocks(raw))
        parser = _MarkdownHtmlParser()
        try:
            parser.feed(scan_text)
        except Exception as e:
            print(f"  [FAIL] Malformed HTML in {rel_src}: {e}")
            errors += 1
            continue
        if mf_real == readme_real:
            readme_parser = parser

        for img in parser.images:
            errors += _validate_local_image(src_dir, img["src"], rel_src, repo_root, seen_svgs)
        for cand in parser.srcset_refs:
            errors += _validate_local_image(src_dir, cand, rel_src, repo_root, seen_svgs)

        targets = [t.strip() for t in parser.hrefs if t.strip()]
        for is_image, target in _iter_markdown_refs(scan_text):
            if is_image:
                errors += _validate_local_image(src_dir, target, rel_src, repo_root, seen_svgs)
            else:
                targets.append(target)

        for target in targets:
            if target.startswith(EXTERNAL_SCHEMES):
                continue
            clean_target, has_hash, frag = target.partition("#")
            if clean_target:
                dest_file, rel_dest, err = _resolve_repo_path(src_dir, clean_target, repo_root)
                if err:
                    print(f"  [FAIL] Invalid link in {rel_src} -> {target} ({err}: {rel_dest})")
                    errors += 1
                    continue
            else:
                dest_file = mf_real

            if has_hash and frag:
                if dest_file not in anchor_cache:
                    print(f"  [FAIL] Anchor target is not a Markdown document in {rel_src} -> {target}")
                    errors += 1
                elif frag not in anchor_cache[dest_file]:
                    print(f"  [FAIL] Broken heading anchor in {rel_src} -> {target}")
                    errors += 1

    if template_mode:
        if readme_parser is None:
            print("  [FAIL] [Template convention] Missing README.md")
            errors += 1
        else:
            has_dark = any(
                any("blowhorn" in c.lower() and c.endswith(".svg") for c in srcs)
                for srcs in readme_parser.picture_dark_sources
            )
            has_light = any(
                "blowhorn" in img["src"].lower() and img["src"].endswith(".svg")
                for img in readme_parser.picture_fallback_imgs
            )
            if not (has_dark and has_light):
                print("  [FAIL] [Template convention] README.md missing theme-aware <picture> SVG logo (dark <source> + fallback <img>)")
                errors += 1
            has_slack = any(
                img["src"].endswith(".svg") and ("slack" in img["src"].lower() or "slack" in img["alt"].lower())
                for img in readme_parser.images
            )
            if not has_slack:
                print("  [FAIL] [Template convention] README.md missing Slack mark SVG <img>")
                errors += 1

    if errors == 0:
        print(f"  [OK] Verified {len(file_docs)} Markdown files, heading anchors, and {len(seen_svgs)} SVG assets.")
    return errors == 0


def _project_hook_paths(settings: dict) -> list:
    """Return (event, script_rel) for every hook command that runs a project-local script."""
    found = []
    hooks = settings.get("hooks") or {}
    if not isinstance(hooks, dict):
        return found
    for event, entries in hooks.items():
        for entry in entries if isinstance(entries, list) else []:
            for hook in (entry.get("hooks") or []) if isinstance(entry, dict) else []:
                cmd = hook.get("command") if isinstance(hook, dict) else None
                if not isinstance(cmd, str):
                    continue
                match = CLAUDE_PROJECT_HOOK_RE.search(cmd)
                if match:
                    found.append((event, match.group(1)))
    return found


def validate_claude_settings(repo_root: str = REPO_ROOT, *, template_mode: bool = True):
    """Check the committed Claude Code settings and the no-AI-attribution guard they wire up."""
    log("6. Validating Claude Code Settings and AI-Attribution Guard")
    errors = 0
    settings_path = os.path.join(repo_root, CLAUDE_SETTINGS_REL)
    if not os.path.isfile(settings_path):
        if template_mode:
            print(f"  [FAIL] [Template convention] Missing {CLAUDE_SETTINGS_REL}")
            return False
        print(f"  [OK] No {CLAUDE_SETTINGS_REL}; skipping.")
        return True
    try:
        settings = json.loads(_read_text(settings_path, repo_root))
    except Exception as e:
        print(f"  [FAIL] Invalid JSON in {CLAUDE_SETTINGS_REL}: {e}")
        return False
    if not isinstance(settings, dict):
        print(f"  [FAIL] {CLAUDE_SETTINGS_REL} must be a JSON object")
        return False

    hook_refs = _project_hook_paths(settings)
    for event, script_rel in hook_refs:
        resolved, rel_disp, err = _resolve_repo_path(repo_root, script_rel, repo_root, require_file=True)
        if err:
            print(f"  [FAIL] {CLAUDE_SETTINGS_REL} {event} hook points to {script_rel} ({err}: {rel_disp})")
            errors += 1
        elif not os.access(resolved, os.X_OK):
            print(f"  [FAIL] {CLAUDE_SETTINGS_REL} {event} hook script is not executable: {rel_disp}")
            errors += 1

    if template_mode:
        attribution = settings.get("attribution")
        if not (isinstance(attribution, dict) and attribution.get("commit") == "" and attribution.get("pr") == ""):
            print(
                f"  [FAIL] [Template convention] {CLAUDE_SETTINGS_REL} must set "
                '"attribution": {"commit": "", "pr": ""}'
            )
            errors += 1
        if settings.get("includeCoAuthoredBy") is not False:
            print(f'  [FAIL] [Template convention] {CLAUDE_SETTINGS_REL} must set "includeCoAuthoredBy": false')
            errors += 1
        if ("PreToolUse", NO_AI_ATTRIBUTION_HOOK_REL) not in hook_refs:
            print(
                f"  [FAIL] [Template convention] {CLAUDE_SETTINGS_REL} must run "
                f"{NO_AI_ATTRIBUTION_HOOK_REL} as a PreToolUse hook"
            )
            errors += 1

    if errors == 0:
        print(f"  [OK] {CLAUDE_SETTINGS_REL} is valid and wires {len(hook_refs)} project hook(s).")
    return errors == 0


def validate_generated_hygiene(repo_root: str = REPO_ROOT):
    """Ensure generated repositories replaced template-specific self-references."""
    log("7. Validating Generated Repository Configuration")
    errors = 0
    config_rel = os.path.join(".github", "ISSUE_TEMPLATE", "config.yml")
    config_resolved, _, err = _resolve_repo_path(repo_root, config_rel, repo_root, require_file=True)
    if err is None:
        try:
            cfg = parse_single_mapping(config_resolved)
            for item in cfg.get("contact_links") or []:
                if isinstance(item, dict) and TEMPLATE_REPO_SLUG in str(item.get("url", "")):
                    print(
                        f"  [FAIL] {config_rel} still points to '{TEMPLATE_REPO_SLUG}'; "
                        "run 'python3 scripts/init.py' or update the security policy URL."
                    )
                    errors += 1
        except Exception:
            pass  # YAML/schema errors already reported by earlier checks.

    codeql_rel = os.path.join(".github", "workflows", "codeql-analysis.yml")
    codeql_resolved, _, codeql_err = _resolve_repo_path(repo_root, codeql_rel, repo_root, require_file=True)
    if codeql_err is None:
        try:
            content = _read_text(codeql_resolved, repo_root)
            if TEMPLATE_REPO_SLUG in content:
                print(
                    f"  [FAIL] {codeql_rel} still references '{TEMPLATE_REPO_SLUG}'; "
                    "run 'python3 scripts/init.py' or remove the template-only repository fallback."
                )
                errors += 1
        except Exception:
            pass

    if errors == 0:
        print("  [OK] No stale template repository URLs or conditions found in generated configs.")
    return errors == 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run repository template static checks.")
    parser.add_argument(
        "--repo-root",
        default=REPO_ROOT,
        help="Repository root directory to validate (defaults to repository parent of scripts/).",
    )
    parser.add_argument(
        "--mode",
        choices=("template", "generated"),
        default="template",
        help="Validation mode: 'template' enforces template defaults; 'generated' checks generic repo health and stale template references.",
    )
    args = parser.parse_args(argv)
    repo_root = os.path.abspath(args.repo_root)
    template_mode = args.mode == "template"

    print(f"Running repository static checks (mode: {args.mode})...")
    success = True
    success &= validate_yaml_files(repo_root)
    success &= validate_workflows(repo_root, template_mode=template_mode)
    success &= validate_issue_templates(repo_root, template_mode=template_mode)
    success &= validate_agent_skills(repo_root, template_mode=template_mode)
    success &= validate_markdown_links(repo_root, template_mode=template_mode)
    success &= validate_claude_settings(repo_root, template_mode=template_mode)
    if not template_mode:
        success &= validate_generated_hygiene(repo_root)

    log("Validation Summary")
    if success:
        print("All static validation checks passed.\n")
        return 0
    print("Static validation detected failures. See details above.\n")
    return 1


if __name__ == "__main__":
    sys.exit(main())
