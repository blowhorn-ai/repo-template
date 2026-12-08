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
| Optional workflows (`labeler`, `label-commenter`, `release-drafter`, `codeql-analysis`, `slack`, `multi-platform`) | **Enable as needed** | Gated off by default on generated repos until configured (`ENABLE_*=true` or manual dispatch; see [Workflow Policy](workflow-policy.md)). |
| `.github/workflows/template-validation.yml`, `scripts/validate.py`, `tests/test_validation.py`, `requirements-dev.txt`, `Makefile` | **Customize or retire** | `scripts/validate.py` checks both `[GitHub schema]` and `[Template convention]` rules (`EXPECTED_*`, `CLAUDE.md` `@AGENTS.md`, README SVG pairs) to protect `repo-template` itself; retire or replace together once project CI is ready. |

### Launch Checklist

1. **Update identity and references**: Run `git grep -nE 'blowhorn-ai|blowhorn\.ai|repo-template|slack\.layer5'` and update template-specific references. Outside Blowhorn AI, replace [`.github/readme/images/`](../.github/readme/images/) assets (sourced from [`blowhorn-site`](https://github.com/blowhorn-ai/blowhorn-site/tree/1ba452c70b980695d10a0dddfc8a213bb318b095/static/assets/brand/logo)) and community links.
2. **Configure commands, default branch, and CI**: Update `README.md`, `AGENTS.md`, `CONTRIBUTING.md`, `Makefile`, and [`.github/workflows/ci.yml`](../.github/workflows/ci.yml) with real language build/lint/test steps. If the default branch is neither `main` nor `master`, add it to `on.push.branches` in `ci.yml`, `template-validation.yml`, `codeql-analysis.yml`, and `release-drafter.yml`.
3. **Review labels and optional integrations**: Check existing labels via `gh label list --limit 200` against [Labels and Issue Templates](templates-and-labels.md) before enabling `ENABLE_TRIAGE=true` or `ENABLE_RELEASE_DRAFTS=true`. Update [`codeql-analysis.yml`](../.github/workflows/codeql-analysis.yml) language matrix before enabling `ENABLE_CODEQL=true` (or delete it to use GitHub Default Setup). Review legal contacts in [`SECURITY.md`](../SECURITY.md) and [`CODE_OF_CONDUCT.md`](../CODE_OF_CONDUCT.md).

### Retiring Template-Only Validation Safely

Because [`scripts/validate.py`](../scripts/validate.py) enforces template conventions (expected workflows, issue forms, starter skills, `CLAUDE.md`, and README SVG branding) alongside structural checks, retire template-only validation files together once your project's own tests and CI are working:

- Remove [`.github/workflows/template-validation.yml`](../.github/workflows/template-validation.yml), [`scripts/validate.py`](../scripts/validate.py), [`tests/test_validation.py`](../tests/test_validation.py), and [`requirements-dev.txt`](../requirements-dev.txt) (unless tracking other Python `pip` dependencies), plus the `pip` block in [`.github/dependabot.yml`](../.github/dependabot.yml) and `"requirements-dev.txt"` in [`.github/labeler.yml`](../.github/labeler.yml).
- Update [`Makefile`](../Makefile), [`README.md`](../README.md), [`CONTRIBUTING.md`](../CONTRIBUTING.md), [`AGENTS.md`](../AGENTS.md), [`.agents/skills/`](../.agents/skills/), and template-specific `docs/` links so no commands or anchors point to `#verify-the-template`, `#local-checks`, or `scripts/validate.py`.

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
