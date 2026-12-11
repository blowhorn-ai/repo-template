---
name: github-workflows
description: Design, edit, and audit GitHub Actions workflows and Dependabot configs for event triggers, branch/fork safety, least-privilege permissions, SHA pinning, untrusted inputs, optional gating, and portability. Use when changing anything in .github/workflows/ or .github/dependabot.yml.
---

# GitHub Workflows

## When to Use

Activate when creating, modifying, or auditing files under `.github/workflows/` or `.github/dependabot.yml`, or reviewing CI/automation permissions and release safety.

## What to Inspect

- Target workflow YAML, referenced config files (`.github/labeler.yml`, `.github/release-drafter.yml`), and `docs/workflow-policy.md`.
- Upstream `action.yml` manifests for every action to confirm publisher, commit SHA, inputs, and Node runtime compatibility.

## Review and Authoring Checklist

1. **Triggers and portability**: List supported branch names such as `["main", "master"]` explicitly in `on.push.branches` (GitHub Actions expressions cannot dynamically set `on.push.branches`, so downstream repos with custom default branches must add their branch name explicitly), and restrict `github.event.repository.default_branch` checks to job-level `if:` conditions where repository event payload metadata is available; compare PRs, default-branch pushes, `workflow_dispatch`, and schedules, noting skipped-run noise from broad `push:` triggers.
2. **Fork pull requests and `pull_request_target`**: Never check out, execute, or expose caches/artifacts to untrusted fork PR code inside `pull_request_target`; ensure fork PR workflows disable privileged uploads (such as CodeQL `upload: never`) and cannot publish packages or read secrets.
3. **Permissions and secrets**: Declare explicit read-only (`contents: read`) or empty (`{}`) top-level `permissions:`, avoid `write-all`, keep `write` permissions (`packages: write`, `contents: write`, `issues: write`, `pull-requests: write`, `security-events: write`) scoped strictly to the job that needs them, set `persist-credentials: false` on `actions/checkout`, require positive job `timeout-minutes`, and gate secret-backed steps cleanly when secrets are unset.
4. **Untrusted inputs and action pinning**: Pass event fields and dispatch inputs (`github.event.*`, `inputs.*`) via quoted `env:` variables rather than inline `${{ ... }}` shell interpolation, validate dispatch inputs, and pin external actions to full 40-character commit SHAs.
5. **Optional workflow gating**: Document required `vars.*` / `secrets.*` switches in `docs/workflow-policy.md`, verify missing-config skip behavior, and ensure baseline checks pass on fresh repositories with no custom variables.

## Verification and Output

- Run `make check` and `actionlint .github/workflows/*.yml` when `actionlint` is installed; exercise validation failure cases locally without sending Slack messages, posting comments, or pushing images.
- Report required repository variables/secrets, fork PR behavior, rollback steps, and clearly separate local static checks from unverified hosted GitHub Actions runs.
