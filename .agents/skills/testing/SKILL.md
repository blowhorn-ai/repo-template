---
name: testing
description: Select, write, and run behavior-focused unit and integration tests using temporary fixtures, covering positive, negative, and boundary cases without redundant test runs or live side effects. Use when adding tests, reproducing defects, or verifying fixes.
---

# Testing

## When to Use

Activate when reproducing a defect, adding regression tests, selecting verification commands for a change, or gathering test evidence before handoff.

## What to Inspect

- `Makefile` targets (`make check`, `make validate`, `make validate-generated`, `make test`), `scripts/validate.py`, `scripts/init.py`, `tests/`, and documented commands in `AGENTS.md` or `CONTRIBUTING.md`.
- Public interfaces, validation rules, error paths, and edge-case inputs of the code under test.

## Procedure

1. **Reproduce first**: For bug fixes, add or run a minimal test case demonstrating the failure before changing implementation code.
2. **Test observable behavior**: Exercise real entry points, exit codes, and returned/printed results across valid inputs, invalid/malformed inputs, and boundary conditions. Do not use raw source-text grep assertions as a substitute for behavior tests.
3. **Isolate with temporary fixtures**: Copy or construct minimal test repositories in temporary directories (`tempfile`) so tests never mutate the working tree or perform live network calls, label writes, or package publishes.
4. **Run narrow first, avoid duplicates**: Run the narrowest targeted test case while iterating (for example `python3 -m unittest tests.test_validation.ValidationTests.<case>`), then run `make check` once for full validation without re-running `make test` separately afterward.

## Verification and Output

- Run the final verification suite after your last edit.
- Report exact commands run, test counts/pass results, and any checks skipped due to missing local tools (such as `actionlint`) or hosted-only GitHub Actions dependencies.
