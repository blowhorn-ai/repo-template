---
name: code-review
description: Review staged or unstaged diffs and pull requests for correctness, regressions, backward compatibility, error handling, security risks, test coverage, contributor-facing and user-facing documentation, and DCO compliance. Use before committing or merging changes.
---

# Code Review

## When to Use

Activate when reviewing proposed changes, inspecting staged or unstaged diffs (`git diff`, `git diff --cached`), or preparing a pull request for human review.

## What to Inspect

- Full working tree and staged diffs (`git status`, `git diff`, `git diff --cached`), commit history/DCO lines (`Signed-off-by`), and PR description/links when reviewing a PR.
- Modified callers, edge-case paths, error handlers, GitHub Actions/config changes, corresponding tests, and both contributor-facing and user-facing documentation.

## Review Order

1. **Correctness and regressions**: Verify the change meets stated requirements, preserves backward compatibility for template adopters, and handles empty, missing, or malformed inputs cleanly.
2. **Security and permissions**: Trace new or untrusted inputs to file writes, shell execution, network requests, and token access; verify secret safety and least-privilege workflow permissions; route sensitive findings privately per `SECURITY.md`.
3. **Test coverage**: Confirm behavior-level tests cover both normal paths and failure modes without relying solely on source-text matching.
4. **Documentation and contribution rules**:
   - Inspect the functional impact of the diff against the policy in [`CONTRIBUTING.md`](../../../CONTRIBUTING.md#documentation-requirements). PRs limited entirely to website, documentation, or CI changes are exempt; mixed changes require both updates. Do not treat tests, dependencies, refactoring, or generated files as blanket exemptions; if classification is genuinely unclear, flag the uncertainty explicitly.
   - Verify that functional changes include documentation for both contributors and users (or confirm one authoritative document genuinely covers both) and that both accurately reflect the change. Do not rely on checked PR boxes, changed Markdown filenames, labels, or unrelated `README` edits alone.
   - Verify linked external-repository documentation changes when accessible; if they cannot be inspected, report that limitation instead of assuming completeness. Do not accept a tracking issue alone as a substitute.
   - Treat missing, single-audience, or misleading documentation on a functional PR as a blocking review finding.
   - Confirm documented commands, workflows, and links match the implementation, and verify `CONTRIBUTING.md` DCO expectations without fabricating sign-offs.

## Verification and Output

- Run `make check`, `git diff --check`, and `git diff --cached --check` (or project equivalents) to verify reported findings.
- Present actionable findings ordered by severity with file paths, line numbers, trigger conditions, impact, and the smallest fix.
- Explicitly separate verified defects from open questions, inaccessible external-doc limitations, or non-blocking suggestions.
