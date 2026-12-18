---
name: documentation
description: Update contributor-facing and user-facing documentation for functional changes, and author or audit Markdown docs, links, anchors, and visual assets. Use when editing documentation or implementing code, CLI, API, or configuration changes.
---

# Documentation

## When to Use

Activate when implementing any functional change, even if the request only mentions source code, or when editing `README.md`, `CONTRIBUTING.md`, `docs/`, or templates.

## What to Inspect

- Policy in [`CONTRIBUTING.md`](../../../CONTRIBUTING.md#documentation-requirements) and the repository's actual documentation files without assuming a fixed directory or framework.
- Canonical owners in this template: `README.md`, `CONTRIBUTING.md`, `docs/getting-started.md`, `docs/setup.md`, `docs/workflow-policy.md`, and `docs/templates-and-labels.md`.
- Changed code, `Makefile`, CLI/API interfaces, YAML workflows, and `.github/readme/images/` assets.

## Workflow for Functional Changes

1. **Understand the change**: Inspect the issue, requested behavior, and diff. Determine whether the change is functional or limited entirely to exempt categories (website, documentation, or CI changes). Mixed changes require both updates. Never treat tests, dependencies, refactoring, or generated files as blanket exemptions; if classification is genuinely unclear, flag the uncertainty for the reviewer rather than fabricating user behavior.
2. **Identify both audiences**: Determine what contributors need to know (implementation, architecture, configuration, maintenance, or development details) and what users need to know (behavior, usage, configuration, CLI/API details, examples, or migration notes).
3. **Locate existing documentation**: Check the repository's documentation layout and update existing authoritative pages first rather than duplicating content across files.
4. **Update both audiences**: Update contributor-facing and user-facing documentation proportionately so both reflect the actual change. Unrelated `README` edits or updating only one audience do not satisfy the policy. One authoritative document may serve both audiences when it genuinely covers both in clear sections.
5. **Verify completeness**: Confirm both audiences reflect the implemented behavior and pass link and anchor checks. Link external-repository documentation PRs or commits in the PR (not a tracking issue alone). If required documentation cannot be completed, report the gap explicitly and do not mark the task complete.

## Authoring and Visual Standards

- **Keep one canonical owner**: Keep `README.md` concise and link to detailed guides instead of duplicating tables across files.
- **Verify accuracy**: Check every documented command, target, environment variable, secret, and workflow condition against repository files.
- **Check links and anchors**: Use relative links for repository files and verify targets and `#heading-anchor` fragments match.
- **Protect accessible visuals**: Keep meaningful `alt` text, light/dark `<picture>` SVG pairs, and unmodified brand assets in `.github/readme/images/`, avoid broken `align="left"` floats, and check desktop and mobile layout when visuals change.

## Verification and Output

- Run `make check` (or project equivalent) and confirm heading anchors and visual rendering where applicable.
- Report the updated contributor-facing and user-facing documentation (or exemption/external link status), and distinguish local checks from live GitHub rendering.
