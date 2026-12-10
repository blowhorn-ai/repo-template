# Setup and Maintenance Guide

This guide covers maintaining `blowhorn-ai/repo-template` itself and selectively porting template updates into existing downstream repositories.

> Creating a brand-new repository from this template? Follow the [Getting Started Guide](getting-started.md) instead.

## Maintaining `repo-template`

`repo-template` uses a **single-root repository structure** (the historical duplicate `upstream/` mirror was removed in Issue #3 / PR #7), so GitHub's **Use this template** copies one clean baseline directly from the root tree.

When contributing to or maintaining the template repository:

1. **Keep configuration generic and portable**: Support `main`, `master`, and custom default branches cleanly; avoid project-specific build scripts, application deploy workflows, or hardcoded personal URLs.
2. **Preserve the zero-secret baseline**: Ensure a freshly generated repository passes `ci.yml` immediately without secrets or repository variables, while optional workflows remain gated off until opted in (see [Workflow Policy](workflow-policy.md)).
3. **Keep source, docs, and tests synchronized**: Update affected documentation, skill references, workflows, and unit tests in the same change.
4. **Verify before opening a pull request**:
   ```bash
   make check
   actionlint .github/workflows/*.yml
   git diff --check
   git diff --cached --check
   ```

## How Template Validation Works

[`scripts/validate.py`](../scripts/validate.py) separates structural checks from template-specific defaults in its diagnostics:

- **`[GitHub schema]` and security checks**: Validate YAML syntax, duplicate mapping keys, required Dependabot/labeler/release-drafter structure, top-level workflow `permissions:`, 40-character SHA action pins, `pull_request_target` safety, issue form schemas, Markdown relative links and heading anchors, symlink/path containment, and SVG XML/`viewBox` validity.
- **`[Template convention]` checks**: Verify expected template starter workflows (`EXPECTED_WORKFLOWS`), YAML issue forms (`EXPECTED_ISSUE_FORMS`), `blank_issues_enabled: false`, starter agent skills (`EXPECTED_SKILLS`), `CLAUDE.md` importing `@AGENTS.md`, and Blowhorn's light/dark `<picture>` SVG logo and Slack mark in [`README.md`](../README.md).

Downstream repositories can follow [Retire Template-Only Validation Safely](getting-started.md#step-5-retire-template-only-validation-safely) once their own project CI is ready.

## Review template updates

Existing repositories generated from `repo-template` should port improvements selectively rather than attempting to merge unrelated template history:

1. Compare your recorded source `repo-template` commit SHA against the target commit in `blowhorn-ai/repo-template`. Review changes to workflow `permissions:`, SHA-pinned actions, security policies, and contributor guidelines first.
2. On a dedicated feature branch, port applicable updates while preserving downstream customizations such as `.github/CODEOWNERS`, build/test commands, CI language matrices, label taxonomies, release categories, and support contacts.
3. Run your project's full test suite (plus `actionlint .github/workflows/*.yml` when workflows change), verify behavior in a draft pull request, and record the reviewed template commit SHA in the PR description. Revert the PR if hosted behavior regresses.
