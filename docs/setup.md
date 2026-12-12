# Setup and Maintenance Guide

This guide covers maintaining `blowhorn-ai/repo-template` itself and selectively porting template updates into existing downstream repositories.

> Creating a brand-new repository from this template? Follow the [Getting Started Guide](getting-started.md) instead.

## Maintaining `repo-template`

`repo-template` keeps all template files directly at the repository root, so GitHub's **Use this template** copies one clean baseline tree without extra wrapper directories.

When contributing to or maintaining the template repository:

1. **Keep configuration generic and portable**: Support `main`, `master`, and custom default branches cleanly; avoid project-specific build scripts, application deploy workflows, or hardcoded personal URLs.
2. **Preserve the zero-secret baseline**: Ensure a freshly generated repository passes `ci.yml` and `scripts/validate.py --mode generated` without secrets or repository variables, while optional workflows remain gated off until opted in (see [Workflow Policy](workflow-policy.md)).
3. **Keep initializer, validation, docs, and tests synchronized**: If you change `README.md` hero markup, `AGENTS.md` repository rows, workflow triggers, or doc links, update [`scripts/init.py`](../scripts/init.py), [`scripts/validate.py`](../scripts/validate.py), documentation, and `tests/test_validation.py` together.
4. **Verify before opening a pull request**:
   ```bash
   make check
   actionlint .github/workflows/*.yml
   git diff --check
   git diff --cached --check
   ```

## Validation Modes (`--mode template` vs. `--mode generated`)

[`scripts/validate.py`](../scripts/validate.py) supports two modes so template maintenance checks stay strict without blocking downstream customization:

- **`--mode template` (default on `repo-template`, run via `make validate` / `make check`)**:
  - Enforces `[GitHub schema]` and workflow security rules: YAML syntax, duplicate keys, Dependabot `cooldown` / `groups`, top-level read-only/`{}` `permissions:`, job-scoped write access, full commit-SHA action pins, `persist-credentials: false`, positive job `timeout-minutes`, no untrusted inline `run:` expressions (`github.event`, `github.head_ref`, `inputs`), `pull_request_target` safety, issue form schemas, Markdown links/anchors, symlink/path containment, and SVG XML/`viewBox` validity.
  - Enforces `[Template convention]` rules: expected starter workflows (`EXPECTED_WORKFLOWS`), YAML issue forms (`EXPECTED_ISSUE_FORMS`), `blank_issues_enabled: false`, starter skills (`EXPECTED_SKILLS`), `CLAUDE.md` importing `@AGENTS.md`, `.claude/settings.json` blanking Claude Code `attribution` and running `.claude/hooks/no-ai-attribution.sh` as a PreToolUse hook, and Blowhorn's light/dark `<picture>` SVG logo and Slack mark in [`README.md`](../README.md).
- **`--mode generated` (run via `make validate-generated`, used in CI on generated repos)**:
  - Runs all `[GitHub schema]`, security, YAML, workflow, issue form, skill, Markdown link/anchor, and SVG asset checks, Claude Code settings health (valid `.claude/settings.json` JSON and existing, executable `$CLAUDE_PROJECT_DIR` hook scripts, when the file is present), plus `validate_generated_hygiene` (which fails if `.github/ISSUE_TEMPLATE/config.yml` or `.github/workflows/codeql-analysis.yml` still contains stale `blowhorn-ai/repo-template` references).
  - Relaxes `[Template convention]` rules (`EXPECTED_WORKFLOWS`, `EXPECTED_ISSUE_FORMS`, `EXPECTED_SKILLS`, `CLAUDE.md`, the `.claude/settings.json` attribution defaults, and Blowhorn README SVG branding) so generated repositories can delete optional workflows, remove Blowhorn branding, or add custom workflows freely.

Downstream repositories can switch to `--mode generated` with `python3 scripts/init.py --retire-template-tests` or retire validation completely via [Getting Started](getting-started.md#step-5-keep-generic-validation-or-retire-validation-completely).

## Review template updates

Existing repositories generated from `repo-template` should port improvements selectively rather than attempting to merge unrelated template history:

1. Compare your recorded source `repo-template` commit SHA against the target commit in `blowhorn-ai/repo-template`. Review changes to workflow `permissions:`, SHA-pinned actions, `scripts/init.py`, `scripts/validate.py`, security policies, and contributor guidelines first.
2. On a dedicated feature branch, port applicable updates while preserving downstream customizations such as `.github/CODEOWNERS`, build/test commands, CI language matrices, label taxonomies, release categories, and support contacts.
3. Run your project's full test suite (plus `actionlint .github/workflows/*.yml` when workflows change), verify behavior in a draft pull request, and record the reviewed template commit SHA in the PR description. Revert the PR if hosted behavior regresses.
