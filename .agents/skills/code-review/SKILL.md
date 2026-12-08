---
name: code-review
description: Review staged or unstaged diffs and pull requests for correctness, regressions, backward compatibility, error handling, security risks, test coverage, documentation sync, and DCO compliance. Use before committing or merging changes.
---

# Code Review

## When to Use

Activate when reviewing proposed changes, inspecting staged or unstaged diffs (`git diff`, `git diff --cached`), or preparing a pull request for human review.

## What to Inspect

- Full working tree and staged diffs (`git status`, `git diff`, `git diff --cached`) plus commit history/DCO lines (`Signed-off-by`) when reviewing commits.
- Modified callers, edge-case paths, error handlers, GitHub Actions/config changes, corresponding tests, and updated docs.

## Review Order

1. **Correctness and regressions**: Verify the change meets stated requirements, preserves backward compatibility for template adopters, and handles empty, missing, or malformed inputs cleanly.
2. **Security and permissions**: Trace new or untrusted inputs to file writes, shell execution, network requests, and token access; verify secret safety and least-privilege workflow permissions; route sensitive findings privately per `SECURITY.md`.
3. **Test coverage**: Confirm behavior-level tests cover both normal paths and failure modes without relying solely on source-text matching.
4. **Documentation and contribution rules**: Confirm user-facing commands, workflows, and links match implementation, and verify `CONTRIBUTING.md` DCO expectations without fabricating sign-offs.

## Verification and Output

- Run `make check`, `git diff --check`, and `git diff --cached --check` (or project equivalents) to verify reported findings.
- Present actionable findings ordered by severity with file paths, line numbers, trigger conditions, impact, and the smallest fix.
- Explicitly separate verified defects from open questions or non-blocking suggestions.
