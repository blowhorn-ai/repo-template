---
name: repo-navigation
description: Explore unfamiliar repositories, locate entry points and configuration ownership, discover build/test commands, trace affected components, and preserve project customizations during template upgrades. Use before modifying code or planning structural changes.
---

# Repository Navigation

## When to Use

Activate when orienting yourself in a repository, finding where a behavior or setting is defined, identifying build and test commands, or planning a selective template upgrade.

## What to Inspect

- Root orientation files: `README.md`, `AGENTS.md`, `CONTRIBUTING.md`, `Makefile`, and language package manifests (`package.json`, `pyproject.toml`, `requirements*.txt`, `go.mod`, `Cargo.toml`).
- Automation and policy directories: `.github/`, `docs/`, `scripts/`, and `tests/`.
- Existing `git status` and `git diff` to spot uncommitted work or overrides.

## Procedure

1. **Locate entry points and commands**: Read `Makefile` and package manifests to identify verified build, lint, test, and generator targets rather than guessing commands.
2. **Map ownership and dependencies**: Trace the target feature or configuration to its canonical source, callers, schema/config files, tests, and documentation.
3. **Check generated artifacts**: Look for generation scripts or markers before editing; modify the source input and run the generator when one exists.
4. **Preserve downstream customizations**: When upgrading a repository created from `repo-template` (see `docs/setup.md#review-template-updates`), compare the recorded template commit against the target revision and retain project-specific `CODEOWNERS`, build commands, CI matrices, labels, and support contacts; for initial setup guidance see `docs/getting-started.md`.
5. **Keep scope tight**: Prefer minimal targeted edits over broad refactors.

## Verification and Output

- Confirm every cited file path, symbol, and command exists in the repository.
- Report entry points, configuration owners, affected downstream dependencies, and any local customizations that must stay intact.
