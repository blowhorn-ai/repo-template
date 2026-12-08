# Implementation Plan: Blowhorn Repository Template

> **Status**: Completed. All milestones and implementation tasks have been delivered in branch `feat/repository-template` and validated against PR #1 review criteria. This document serves as an architectural record and template reference.

## 1. Context & Objectives

As Blowhorn AI expands across multiple software projects, repositories must maintain high quality, standard governance, automated workflows, and agent ergonomics without drifting apart. Historically, repositories like `blowhorn-ai/tells` adopted portions of Layer5 and Meshery conventions, but no standardized template existed.

This implementation fulfills GitHub issue [#89](https://github.com/blowhorn-ai/tells/issues/89) and official instructions from Lee Calcote for [`blowhorn-ai/repo-template`](https://github.com/blowhorn-ai/repo-template).

### Primary Goals
1. **Blowhorn Standard Template**: Establish an authoritative repository template containing GitHub workflows, issue templates, label taxonomies, PR templates, agent instructions, and community policies adapted specifically for Blowhorn AI.
2. **Single-Copy Baseline**: Keep the repository root as the clean single-copy template copied by GitHub's **Use this template** flow (the experimental `upstream/` mirror introduced in PR #1 was later removed per Issue #3).
3. **Workflow Strategy & Exclusions**: Define clear boundaries between universal, optional, and intentionally excluded workflows (such as Meshery-specific orchestration or Tells-specific Cloudflare/npm deploy pipelines).
4. **Label & Template Accounting**: Account for adopted and excluded issue labels and templates from Layer5 and Meshery, documenting explicit rationales for inclusions, adaptations, and exclusions.
5. **Quality & Security**: Enforce strict workflow permissions (least privilege), action version pinning, secret handling, and automated repository checks.

---

## 2. Issue Templates & Labels Taxonomy

### A. Issue Templates
- **Bug Report (`.github/ISSUE_TEMPLATE/bug_report.md`)**: Structured bug report with reproduction steps, environment details, logs, and default labels `['kind/bug', 'help wanted']`.
- **Feature Request (`.github/ISSUE_TEMPLATE/feature_request.md`)**: Structured enhancement proposal with problem context, proposed solution, alternatives, and default labels `['kind/enhancement', 'help wanted']`.
- **Documentation (`.github/ISSUE_TEMPLATE/documentation.md`)**: Targeted documentation gap or improvement request with default labels `['area/docs', 'help wanted']`.
- **CI / DevOps (`.github/ISSUE_TEMPLATE/ci.md`)**: Automation and workflow task template with default labels `['area/ci', 'help wanted']`.
- **Template Configuration (`.github/ISSUE_TEMPLATE/config.yml`)**: Disables blank issues (`blank_issues_enabled: false`) to enforce structured triage; provides contact links for email support (`support@blowhorn.ai`), security advisories (`security@blowhorn.ai`), and community discussions.
- **Intentionally Excluded Meshery/Layer5 Templates**:
  - `models.md`, `playground.md`, `meshery-ui_bug.md`, `mesheryctl_bug.md`, `meshery-extensions_bug.md` (Meshery-specific) and `question.md` (Layer5, adapted via contact links): Documented in [`docs/templates-and-labels.md`](docs/templates-and-labels.md).

### B. Issue Labels (`.github/labels.yml`)
Defines 32 canonical labels across seven categories:
- **Kinds**: `kind/bug`, `kind/enhancement`, `kind/feature`, `kind/chore`, `kind/documentation`, `kind/refactor`, `kind/test`
- **Areas**: `area/ci`, `area/docs`, `area/security`, `area/infra`, `area/build`
- **Components**: `component/ui`, `component/backend`, `component/cli`, `component/api`
- **Languages**: `language/javascript`, `language/typescript`, `language/python`, `language/go`, `language/rust`
- **Frameworks**: `framework/react`, `framework/node`
- **Status**: `status/accepted`, `status/in-progress`, `status/blocked`, `status/stale`, `status/duplicate`, `status/wontfix`
- **Community**: `help wanted`, `good first issue`, `first-timers-only`
- **Synchronization**: `scripts/sync-labels.sh` parses `.github/labels.yml` with Python/PyYAML and applies labels idempotently via the GitHub CLI (`gh label create ... --force`) with `--dry-run` support.

---

## 3. GitHub Actions Workflows Architecture

### Universal Workflows (Enabled by default)
1. **`ci.yml`**: Baseline continuous integration workflow triggered on `pull_request` and `push` targeting `main` or `master` (plus `workflow_dispatch`), with `contents: read` permissions and structured guidance for adding language-specific setup and test steps.
2. **`labeler.yml`**: Automatic path-based PR labeling using `actions/labeler@v5` triggered on `pull_request_target` (`opened`, `synchronize`, `reopened`, `ready_for_review`), with `contents: read` and `pull-requests: write` permissions.
3. **`label-commenter.yml`**: Guidance bot using `peaceiris/actions-label-commenter@v1.10.0` triggered on `issues` (`labeled`), with `issues: write` and `contents: read` permissions; posts configured comments when `help wanted`, `good first issue`, or `status/in-progress` is applied to an issue.
4. **`release-drafter.yml`**: Automated release notes generator using `release-drafter/release-drafter@v6` triggered on `push` (`main`, `master`) and `workflow_dispatch`, with `contents: write` and `pull-requests: read` permissions, categorizing entries into Features, Bug Fixes, Documentation, Maintenance & CI, and Security.

### Optional & Configurable Workflows
1. **`slack.yml`**: Configurable Slack notifications triggered when issues are opened (`issues: opened`), issues are labeled (`issues: labeled`), or the repository receives a new star (`watch: started`). Checks for `SLACK_BOT_TOKEN` before sending and skips notifications with a clear log message if unavailable; target channel defaults to `general` via `vars.SLACK_CHANNEL`.
2. **`multi-platform.yml`**: Multi-architecture container image builder using Docker Buildx and QEMU (`linux/amd64`, `linux/arm64` by default). Manually triggered through `workflow_dispatch` with configurable `registry`, `image`, `tag`, `platforms`, and `push` inputs. Image publishing is disabled by default (`push: false`); when pushing is enabled, authentication uses GitHub Actions `GITHUB_TOKEN`.
3. **`codeql-analysis.yml`**: Generic optional CodeQL static analysis workflow (`CodeQL Analysis (Optional)`), triggered on `push` and `pull_request` (`main`, `master`), weekly `schedule`, and `workflow_dispatch`. Configured as `python` in this template repository (matching its Python scripts/tests; adopting repositories adjust the matrix for their stack) and skips SARIF upload on external fork PRs (`upload: never`).

### Intentionally Excluded Workflows
- **Tells-specific deployment**: Cloudflare Workers deployment (`deploy.yml`) and npm package publishing (`publish-blowhorn-tells.yml`) are excluded from the template baseline.
- **Meshery-specific workflows**: Customized Meshery workflows (such as Meshery's monolithic/customized CodeQL configuration, `mesheryctl-ci.yml`, `build-and-release-ctl.yml`, `helm-chart-releaser.yml`, `build-ui-and-server.yml`, `model-generator.yml`, etc.) are documented in [`docs/workflow-policy.md`](docs/workflow-policy.md) as excluded.

---

## 4. Agent Guidelines & Skills System

- **`AGENTS.md`**: Canonical instructions for coding agents operating in repositories derived from this template. Defines project boundaries, build commands, verification expectations, and working rules.
- **`CLAUDE.md`**: Claude Code compatibility entry point pointing directly to `AGENTS.md` as the single source of truth.
- **Agent Skills (`.agents/skills/`)**:
  - `code-review`: Checklist and criteria for verifying correctness, security, regressions, and tests.
  - `documentation`: Rules for maintaining single-source-of-truth documentation and updating links.
  - `repo-navigation`: Guidelines for exploring unfamiliar repositories safely.
  - `testing`: Standards for choosing, running, and reporting behavioral tests.

---

## 5. Repository Structure & Verification Strategy

- **Single-Copy Template**: GitHub's **Use this template** feature copies everything on `master`. The duplicate `upstream/` directory, `UPSTREAMING.md`, and `scripts/sync-upstream.sh` added in PR `#1` were removed per Issue `#3` so derived repositories start with one clean template baseline without duplicate files.
- **Template Self-Validation**: [`scripts/validate.py`](scripts/validate.py), [`tests/test_validation.py`](tests/test_validation.py), and [`.github/workflows/template-validation.yml`](.github/workflows/template-validation.yml) verify the template repository itself while keeping [`.github/workflows/ci.yml`](.github/workflows/ci.yml) as a minimal starter for derived projects.

---

## 6. Implementation & Validation Steps

1. [x] Clone `blowhorn-ai/repo-template` and branch to `feat/repository-template`.
2. [x] Flesh out and adapt all Blowhorn configuration files, workflows, documentation, and agent skills.
3. [x] Flesh out `docs/workflow-policy.md` and `docs/templates-and-labels.md`.
4. [x] Initially implemented `upstream/`, `UPSTREAMING.md`, and `scripts/sync-upstream.sh` in PR `#1`, then removed them per Issue `#3` to keep a single-copy template repository.
5. [x] Validate repository files with `scripts/validate.py` and `tests/test_validation.py` (PyYAML parsing with duplicate-key detection, parsed workflow `permissions:`/`on`/`jobs` and exclusion keyword checks, parsed YAML frontmatter checks on issue templates and agent skills, `.github/labels.yml` schema checks, shell script executable permissions and `bash -n` syntax checks, internal relative Markdown link checks across all Markdown files, and behavior/failure-path unit tests). Note: `scripts/validate.py` performs static file checks rather than GitHub Actions runtime execution.
6. [x] Commit focused changes with clear commit messages.
