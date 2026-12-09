# Setup and Maintenance Guide

This guide separates maintaining `repo-template` itself from creating and operating a new repository generated from it.

## A. Maintaining `repo-template`

Work directly on the single root tree; the historical duplicate `upstream/` mirror was removed in Issue #3 / PR #7 so template copies receive one clean baseline.

1. Keep configurations generic and portable across default branches (`main`, `master`, or other names).
2. Avoid introducing project-specific build scripts, deployment targets, or hardcoded personal URLs.
3. Run `make check`, `git diff --check`, and `git diff --cached --check` (plus `actionlint` when editing workflows) before committing.
4. Keep documentation consistent with actual workflow YAML, scripts, and tests.

## B. Creating a New Project from `repo-template`

Run the [baseline checks](../README.md#verify-the-template) immediately after cloning your generated repository, and record the source `repo-template` commit SHA in your launch pull request for future upgrade tracking.

### File Disposition Reference

| File or Directory | Action | Notes |
| --- | --- | --- |
| `LICENSE`, `CODE_OF_CONDUCT.md` | **Keep** | Confirm applicability and conduct email (`community@blowhorn.ai`) with maintainers. |
| `.editorconfig`, `.github/dependabot.yml` | **Keep** | Maintain formatting defaults and weekly Dependabot updates. |
| `.github/ISSUE_TEMPLATE/*.yml`, `.github/PULL_REQUEST_TEMPLATE.md` | **Keep or adapt** | Customize chooser links in `config.yml` and issue form fields as needed. |
| `README.md`, `AGENTS.md`, `CONTRIBUTING.md`, `.gitignore` | **Customize** | Replace template overview with project commands, support contacts, and language ignores (retain `.env*`). |
| `SECURITY.md`, `.github/ISSUE_TEMPLATE/config.yml` | **Customize** | Confirm `security@blowhorn.ai`, `support@blowhorn.ai`, 48-hour SLA, and HTTPS `contact_links`. |
| `.github/readme/images/` | **Keep or replace** | Retain Blowhorn SVGs for Blowhorn projects; replace branding and community links outside Blowhorn AI. |
| `.github/labeler.yml`, `.github/release-drafter.yml`, `.github/workflows/ci.yml` | **Customize** | Adapt path globs, release categories, and real language CI steps. |
| `.agents/skills/` | **Keep or adapt** | Update examples to project conventions while preserving workflow boundaries. |
| [`.github/workflows/dependency-review.yml`](../.github/workflows/dependency-review.yml) | **Keep** | Runs automatically on public PRs; private repos opt in with `ENABLE_DEPENDENCY_REVIEW=true`. |
| Optional workflows (`labeler`, `label-commenter`, `release-drafter`, `codeql-analysis`, `slack`, `multi-platform`) | **Enable or remove** | Gated off by default on generated repos until configured (`ENABLE_*=true` or manual dispatch; see [Workflow Policy](workflow-policy.md)), or pass `--drop-workflows` to [`scripts/init.py`](../scripts/init.py). |
| `.github/workflows/template-validation.yml`, `scripts/validate.py`, `tests/test_validation.py`, `requirements-dev.txt`, `Makefile` | **Switch to `--mode generated` or retire** | On `is_template != true`, `template-validation.yml` runs `scripts/validate.py --mode generated` (generic YAML, workflow security, skill, Markdown, and stale-template-URL checks). Use `--retire-template-tests` in [`scripts/init.py`](../scripts/init.py) to drop template-only tests while keeping generic checks, or retire all validation files once project CI is ready. |

### Launch Checklist

1. **Run the lightweight initializer (recommended)**: Run `python3 scripts/init.py --dry-run` and then `python3 scripts/init.py` from your cloned repository. It detects `origin` and the default branch, stages updates in memory before writing (no partial writes on error), rewrites `.github/ISSUE_TEMPLATE/config.yml`'s security policy URL, updates `AGENTS.md`, removes the `blowhorn-ai/repo-template` schedule fallback from `codeql-analysis.yml`, and updates workflow push branches. Supported options:
   - `--repo-root <path>`: target repository directory (defaults to the repository containing `scripts/init.py`).
   - `--owner-repo <owner>/<repo>`, `--default-branch <branch>`: override GitHub slug or default branch auto-detected from Git (`main` fallback).
   - `--project-name <name>`, `--description <text>`: update `README.md`'s main `<h1>` heading and `<p>` summary (single-line, HTML-escaped).
   - `--security-email <email>`, `--support-url <url>`: replace `security@blowhorn.ai` (in `SECURITY.md`, `CONTRIBUTING.md`, `bug_report.yml`, `config.yml`) and the `Blowhorn Support` `http(s)://` URL in `config.yml`.
   - `--external-brand`: remove the Blowhorn logo, Blowhorn Documentation link, and Layer5 Slack link from `README.md`, remove `Layer5 Community Slack` from `config.yml`, and either remove `Blowhorn Support` or rename it to `Project Support` when `--support-url` is provided.
   - `--drop-workflows <list>`: comma-separated optional workflows to delete (`codeql-analysis`, `dependency-review`, `label-commenter`, `labeler`, `multi-platform`, `release-drafter`, `slack`; `.yml` suffix accepted) and unlink from Markdown docs.
   - `--retire-template-tests`: remove `tests/test_validation.py` (and unlink `tests/` in `AGENTS.md`), switch `Makefile`'s `validate` target to `--mode generated` (keeping `make check` passing even if `tests/` is absent after a fresh clone), and simplify `.github/workflows/template-validation.yml` to run `--mode generated`.
   - `--non-interactive`, `--dry-run`, `--force`: skip interactive prompts, preview changes without writing files, or override the safety guard against running directly against `blowhorn-ai/repo-template`.
2. **Verify and customize identity/references**: Run `git grep -nE 'blowhorn-ai|blowhorn\.ai|repo-template|slack\.layer5'` and update any remaining references. Outside Blowhorn AI, replace [`.github/readme/images/`](../.github/readme/images/) assets (sourced from [`blowhorn-site`](https://github.com/blowhorn-ai/blowhorn-site/tree/1ba452c70b980695d10a0dddfc8a213bb318b095/static/assets/brand/logo)) and community links.
3. **Configure commands and CI**: Update `README.md`, `AGENTS.md`, `CONTRIBUTING.md`, `Makefile`, and [`.github/workflows/ci.yml`](../.github/workflows/ci.yml) with real language build/lint/test steps. If editing workflows manually for a custom default branch (neither `main` nor `master`), add it to `on.push.branches` in `ci.yml`, `template-validation.yml`, `codeql-analysis.yml`, and `release-drafter.yml`.
4. **Review labels and optional integrations**: Check existing labels via `gh label list --limit 200` against [Labels and Issue Templates](templates-and-labels.md) before enabling `ENABLE_TRIAGE=true` or `ENABLE_RELEASE_DRAFTS=true`. Update [`codeql-analysis.yml`](../.github/workflows/codeql-analysis.yml) language matrix before enabling `ENABLE_CODEQL=true` (or delete it to use GitHub Default Setup). Review legal contacts in [`SECURITY.md`](../SECURITY.md) and [`CODE_OF_CONDUCT.md`](../CODE_OF_CONDUCT.md).

### Retiring Template-Only Validation Safely

Because [`scripts/validate.py`](../scripts/validate.py) separates `--mode template` from `--mode generated`:

- **Keep generic static checks (recommended)**: Run `python3 scripts/init.py --retire-template-tests` (or switch `Makefile`'s `validate` target and `template-validation.yml` to `python3 scripts/validate.py --mode generated`, guard `make test` when `tests/` is absent, and delete `tests/test_validation.py`) so your repository keeps YAML, workflow security, issue-form, skill, and Markdown link validation without enforcing template-only branding or file-list assertions.
- **Retire validation completely**: Once your project's own tests and CI cover these checks, remove `.github/workflows/template-validation.yml`, `scripts/validate.py`, `scripts/init.py`, `tests/test_validation.py`, and `requirements-dev.txt` together (unless tracking other Python `pip` dependencies), plus the `pip` block in [`.github/dependabot.yml`](../.github/dependabot.yml) and `"requirements-dev.txt"` in [`.github/labeler.yml`](../.github/labeler.yml). Update [`Makefile`](../Makefile), [`README.md`](../README.md), [`CONTRIBUTING.md`](../CONTRIBUTING.md), [`AGENTS.md`](../AGENTS.md), and [`.agents/skills/`](../.agents/skills/) so no commands or anchors point to `#verify-the-template`, `#local-checks`, or `scripts/validate.py`.

### Testing Your First Pull Request and Hardening Branch Rules

1. Open a draft pull request from a fork. Verify PR template prompts, required documentation checks, and your project test suite. Deliberately fail a test once, confirm CI blocks it, and revert the failure.
2. Confirm fork pull requests cannot publish artifacts or read secrets, and verify any enabled triage workflows on a documentation-only change.
3. Configure branch protection on the default branch: require pull requests, at least one independent approval, and only the status checks that always execute (never require an optional or conditionally skipped job). Restrict force pushes and branch deletion. If enabling a merge queue, add and verify `merge_group` triggers first.
4. Add `.github/CODEOWNERS` only after confirming listed teams/maintainers have repository write access, covering `.github/workflows/`, `AGENTS.md`, `SECURITY.md`, and release configuration.
5. Note that DCO sign-off is currently contributor policy documented in [`CONTRIBUTING.md`](../CONTRIBUTING.md); install a DCO check app separately if automated enforcement is desired.

## Review template updates

Port improvements from newer `blowhorn-ai/repo-template` commits selectively rather than merging unrelated repository histories:

1. Compare your recorded source template commit against the target commit in `blowhorn-ai/repo-template`. Review changes to workflow permissions, pinned action SHAs, and contributor policy first.
2. On a dedicated feature branch, port applicable updates while preserving project-specific `CODEOWNERS`, build/test commands, CI language matrices, release configs, and support contacts.
3. Run your project's full test suite (plus `actionlint` if workflows changed), verify in a draft PR, and note the reviewed template commit SHA in the PR description. Revert the PR if hosted behavior regresses.
