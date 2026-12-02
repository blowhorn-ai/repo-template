# Upstreaming & Synchronization Guide

This document explains the relationship, differences, and manual synchronization process between the **Blowhorn AI repository template** (located at the repository root) and the **organization-neutral upstream version** (located in `upstream/`).

---

## 1. Executive Summary

- **Blowhorn Version (Root)**: Tailored for repositories created within the [Blowhorn AI](https://github.com/blowhorn-ai) organization. Includes organizational links, Blowhorn triage channels, Blowhorn-specific policy history, and root-only maintenance files (`.gitignore`, `IMPLEMENTATION_PLAN.md`, `UPSTREAMING.md`, `.github/workflows/template-validation.yml`, `scripts/sync-upstream.sh`, `scripts/validate.py`, `tests/test_validation.py`) that are not part of `upstream/`.
- **Upstream Version (`upstream/`)**: Contains 31 organization-neutral template files with Blowhorn-specific identities, email addresses, and URLs replaced by generic wording or standardized placeholders (`<ORGANIZATION>`, `<PROJECT_NAME>`, `<REPO>`, `support@example.com`, `security@example.com`, `community@example.com`).
- **Shared Template Structure**: Both versions share the same workflow files, 32-label taxonomy (`kind/*`, `area/*`, `component/*`, `language/*`, `framework/*`, `status/*`, and community labels), issue forms, PR template, `scripts/sync-labels.sh`, and four agent skills (`code-review`, `documentation`, `repo-navigation`, `testing`), while branding, contact links, and Blowhorn-specific documentation differ.

---

## 2. Organization-Specific vs. Generic Elements

| Dimension | Blowhorn Version (Root) | Upstream Version (`upstream/`) |
| :--- | :--- | :--- |
| **Organization Name** | `Blowhorn AI` | `<ORGANIZATION>` (or generic project wording) |
| **GitHub Organization** | `blowhorn-ai` | `<ORGANIZATION>` |
| **Project Name / Repo** | `repo-template` | `<PROJECT_NAME>` / `<REPO>` |
| **Support Email** | `support@blowhorn.ai` | `support@example.com` |
| **Security Email** | `security@blowhorn.ai` | `security@example.com` |
| **Community Email** | `community@blowhorn.ai` | `community@example.com` |
| **Discussions URL** | `https://github.com/blowhorn-ai/repo-template/discussions` | `https://github.com/<ORGANIZATION>/<REPO>/discussions` |
| **Default Image Target** | `ghcr.io/blowhorn-ai/repo-template` | `ghcr.io/<ORGANIZATION>/<PROJECT_NAME>` |
| **Community Footer** | *Blowhorn AI Community Automation* | *Community Automation* |

---

## 3. File Comparison & Difference Matrix

The `upstream/` directory contains 31 shared template files corresponding to their counterparts at the repository root:

| Category | File Path | Differences Between Blowhorn & Upstream |
| :--- | :--- | :--- |
| **Root Docs** | `README.md` | Blowhorn branding, setup checklist, and `UPSTREAMING.md` link vs generic quickstart. |
| | `CONTRIBUTING.md` | Blowhorn repository links and contact emails (`support@blowhorn.ai`, `security@blowhorn.ai`) vs generic instructions and `example.com` emails. |
| | `CODE_OF_CONDUCT.md` | Enforcement email (`community@blowhorn.ai` vs `community@example.com`). |
| | `SECURITY.md` | Disclosure email (`security@blowhorn.ai` vs `security@example.com`). |
| | `AGENTS.md` | Organization header (`Blowhorn AI` / `blowhorn-ai/repo-template` vs `<PROJECT_NAME>` / `<ORGANIZATION>`). |
| | `CLAUDE.md` | Identical (points to `AGENTS.md`). |
| | `LICENSE` | Identical (Apache 2.0). |
| **Docs** | `docs/workflow-policy.md` | Blowhorn policy, Meshery/Tells exclusions, and primary branch section vs generic template guidelines. |
| | `docs/templates-and-labels.md` | Support contact details plus Meshery/Layer5 exclusion rationale and technology-label rationale vs generic accounting. |
| **Scripts** | `scripts/sync-labels.sh` | Identical logic (operates on relative `.github/labels.yml`). |
| **GitHub Config** | `.github/labels.yml` | Identical 32 canonical labels (`kind/*`, `area/*`, `component/*`, `language/*`, `framework/*`, `status/*`, and community labels). |
| | `.github/labeler.yml` | Identical path glob rules. |
| | `.github/label-commenter-config.yml` | Blowhorn branding, footer, and `support@blowhorn.ai` link vs generic wording. |
| | `.github/release-drafter.yml` | Identical release drafter categories. |
| | `.github/PULL_REQUEST_TEMPLATE.md`| Identical contributor PR checklist. |
| **Issue Templates**| `.github/ISSUE_TEMPLATE/bug_report.md` | Blowhorn project wording vs generic wording. |
| | `.github/ISSUE_TEMPLATE/feature_request.md`| Identical fields. |
| | `.github/ISSUE_TEMPLATE/documentation.md` | Identical fields. |
| | `.github/ISSUE_TEMPLATE/ci.md` | Identical fields. |
| | `.github/ISSUE_TEMPLATE/config.yml` | Contact links (`support@blowhorn.ai`, `security@blowhorn.ai`, Blowhorn discussions URL vs `example.com` and `<ORGANIZATION>/<REPO>`). |
| **Workflows** | `.github/workflows/ci.yml` | Blowhorn banner and template guidance comments vs generic Repository Template banner (identical verification job). |
| | `.github/workflows/codeql-analysis.yml`| Language matrix (`python` for repo-template validation scripts vs `javascript-typescript` starter). |
| | `.github/workflows/slack.yml` | Identical Slack notification workflow (`issues` opened/labeled, `watch` started, `SLACK_BOT_TOKEN` skip check). |
| | `.github/workflows/labeler.yml` | Identical `actions/labeler@v5` configuration. |
| | `.github/workflows/label-commenter.yml`| Identical `peaceiris/actions-label-commenter@v1.10.0` setup (`issues: labeled`). |
| | `.github/workflows/release-drafter.yml`| Identical release drafter job. |
| | `.github/workflows/multi-platform.yml` | Default `image` input (`ghcr.io/blowhorn-ai/repo-template` vs `ghcr.io/<ORGANIZATION>/<PROJECT_NAME>`). |
| **Agent Skills** | `.agents/skills/code-review/SKILL.md` | Identical review criteria. |
| | `.agents/skills/documentation/SKILL.md`| Identical documentation rules. |
| | `.agents/skills/repo-navigation/SKILL.md`| Identical navigation steps. |
| | `.agents/skills/testing/SKILL.md` | Identical testing guidance. |

### Root-Only Files (Excluded from `upstream/`)
The repository root also contains project-maintenance and validation files that are intentionally outside `upstream/`:
- `.gitignore`: Repository ignore rules (Cargo/Rust and Python ignore patterns).
- [`IMPLEMENTATION_PLAN.md`](IMPLEMENTATION_PLAN.md): Blowhorn architectural record and template implementation plan.
- [`UPSTREAMING.md`](UPSTREAMING.md): This guide documenting root-vs-upstream differences and maintenance.
- [`.github/workflows/template-validation.yml`](.github/workflows/template-validation.yml): Root-only CI workflow running template validation, label dry-run, and unit tests.
- [`scripts/sync-upstream.sh`](scripts/sync-upstream.sh): Upstream file-presence and identifier verification script.
- [`scripts/validate.py`](scripts/validate.py): Repository static validation suite.
- [`tests/test_validation.py`](tests/test_validation.py): Behavior and failure-path unit tests for the validation and label scripts.

---

## 4. Upstream Verification & Maintenance

### Script Capabilities & Limits

#### `scripts/sync-upstream.sh`
```bash
bash scripts/sync-upstream.sh --check
```
What it does:
- Checks that the 31 expected shared template file paths listed in `EXPECTED_FILES` exist at repository root and under `upstream/`.
- Scans files under `upstream/` case-insensitively for `blowhorn`.

What it does **not** do:
- Does **not** synchronize or copy files between root and `upstream/`.
- Does **not** compare file contents between the root and `upstream/` or verify exact content parity.
- Does **not** check that every root file has an upstream counterpart (root-only files such as `IMPLEMENTATION_PLAN.md`, `UPSTREAMING.md`, `.github/workflows/template-validation.yml`, `scripts/sync-upstream.sh`, `scripts/validate.py`, `tests/test_validation.py`, and `.gitignore` are intentionally excluded from `upstream/`).

#### `scripts/validate.py`
```bash
python3 scripts/validate.py
```
Runs static checks across root and `upstream/`:
- YAML parsing with duplicate-key detection (`PyYAML`).
- Parsed workflow structure (`on`, `jobs`), top-level `permissions:` checks (disallowing `write-all`), and keyword exclusion checks.
- Issue template, `config.yml` (`blank_issues_enabled: false`), agent skill YAML frontmatter checks, and `.github/labels.yml` parity against `upstream/.github/labels.yml`.
- Shell script executable permissions and `bash -n` syntax checks.
- Internal relative Markdown link resolution checks across all Markdown files (including `.github/`).
- Byte-for-byte content parity verification across the 18 unbranded shared files (`IDENTICAL_SHARED_FILES`).
- Execution of `bash scripts/sync-upstream.sh --check`.

It does **not** perform full GitHub Actions runtime validation or byte-for-byte parity on the 13 tailored/organization-specific shared files.

### Maintenance Protocol
1. **Update Shared Template Files at Root**: When changing shared workflows, issue templates, labels, or skills, update the root file first.
2. **Apply Corresponding Changes to `upstream/`**: Manually update the corresponding file under `upstream/`, keeping organization-neutral wording and placeholders instead of Blowhorn-specific URLs, emails, or history.
3. **Run Verification Checks & Inspect Diffs**: Run `python3 scripts/validate.py`, `bash scripts/sync-upstream.sh --check`, and `python3 -m unittest discover -s tests -v`, and inspect content differences manually with `diff -ru --exclude=.git --exclude=upstream . upstream` when checking shared files.
4. **Template CI Validation**: [`.github/workflows/template-validation.yml`](.github/workflows/template-validation.yml) runs `python3 scripts/validate.py`, `bash scripts/sync-labels.sh --dry-run`, and `python3 -m unittest discover -s tests -v` on pushes and pull requests targeting `main` or `master`, keeping [`.github/workflows/ci.yml`](.github/workflows/ci.yml) clean for repositories created from this template.

---

## 5. Upstream Contribution Prerequisites & Open Decisions

Before contributing `upstream/` to an external repository or public template catalog:

1. **License Selection**: Confirm whether upstream repositories require Apache 2.0 (current default) or MIT.
2. **Contact Placeholders**: Verify whether the upstream host project specifies its own security and code of conduct contact channels or prefers placeholder addresses.
3. **Default Branch Alignment**: Confirm whether upstream projects use `main` or `master` as their canonical default branch (branch-triggered template workflows support both `main` and `master`).
4. **Container Registry**: The multi-platform build workflow defaults to GitHub Container Registry (`ghcr.io`) and authenticates with `GITHUB_TOKEN`; verify if upstream projects require Docker Hub (`docker.io`) examples or separate registry credential guidance.
