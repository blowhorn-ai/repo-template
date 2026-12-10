---
name: documentation
description: Author and audit READMEs, contributor guides, setup docs, and architecture policies while preserving a single source of truth, valid relative links and heading anchors, accurate commands, and accessible branding. Use when editing any Markdown documentation.
---

# Documentation

## When to Use

Activate when editing `README.md`, `CONTRIBUTING.md`, `docs/`, templates, or inline setup instructions, or when code/workflow changes require matching documentation updates.

## What to Inspect

- Canonical owner for the topic (`README.md` for overview/quickstart; `docs/getting-started.md` for new-repository onboarding; `docs/setup.md` for template maintenance and upgrades; `docs/workflow-policy.md` for workflows; `docs/templates-and-labels.md` for forms and labels; `CONTRIBUTING.md` for contributor workflow).
- Underlying code, `Makefile`, YAML workflows, and `.github/readme/images/` assets referenced by the documentation.

## Procedure

1. **Maintain single-source ownership**: Keep `README.md` concise and link to `docs/` for operational details; avoid duplicating configuration tables across multiple files.
2. **Verify command and behavior accuracy**: Check every documented CLI command, target, environment variable, secret, and optional workflow condition against repository files; test instructions from a fresh-checkout mindset.
3. **Check links and anchors**: Use relative links for repository files, verify targets exist, and ensure `#heading-anchor` fragments match target headings (including incoming links from `AGENTS.md`, `CONTRIBUTING.md`, or `docs/`).
4. **Enforce accessible branding and visuals**: Provide meaningful `alt` text on images, preserve `<picture>` light/dark SVG pairs and unmodified brand assets in `.github/readme/images/`, avoid broken `align="left"` floats, and verify layout across desktop and mobile widths.
5. **Sync alongside implementation**: Update documentation in the same change whenever user-facing behavior or configuration changes.

## Verification and Output

- Run `make check` and verify heading anchors and rendered output where visual changes occur.
- Distinguish local static checks and local Markdown renders from live GitHub rendering.
