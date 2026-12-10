<div align="center">
  <a href="https://blowhorn.ai/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset=".github/readme/images/blowhorn-lockup-horizontal-on-dark.svg">
      <img src=".github/readme/images/blowhorn-lockup-horizontal.svg" width="320" alt="Blowhorn AI">
    </picture>
  </a>

  <h1>Blowhorn AI Repository Template</h1>

  <p>
    <strong>A production-ready, AI-native GitHub repository template with hardened workflows, contributor governance, and portable developer tooling.</strong>
  </p>

  <p>
    <a href="https://github.com/blowhorn-ai/repo-template/generate"><strong>Use this template</strong></a>
    &middot;
    <a href="#quick-start">Quick Start</a>
    &middot;
    <a href="#whats-included">What's Included</a>
    &middot;
    <a href="#developer-journey">Developer Journey</a>
    &middot;
    <a href="#documentation">Documentation</a>
    &middot;
    <a href="CONTRIBUTING.md">Contributing</a>
  </p>
</div>

---

## Why This Template

Setting up a new repository repeatedly means recreating CI hardening, issue intake forms, security policies, dependency hygiene, and coding-agent rules from scratch. `blowhorn-ai/repo-template` provides a single-root, verified baseline you can adopt immediately—and adapt without inheriting cross-repo coupling.

- **Hardened by default**: Least-privilege `permissions:`, 40-character SHA-pinned actions, `persist-credentials: false`, safe `pull_request_target` patterns, and environment-quoted inputs.
- **Zero-secret baseline**: Freshly generated repositories pass baseline CI (`ci.yml`) out of the box without requiring secrets, tokens, or repository variables; optional workflows stay gated until you opt in.
- **AI-native out of the box**: Canonical [`AGENTS.md`](AGENTS.md) instructions, automatic Claude Code compatibility via [`CLAUDE.md`](CLAUDE.md), and five focused skills in [`.agents/skills/`](.agents/skills/).
- **Contributor-ready governance**: Structured YAML issue forms, PR checklist, Developer Certificate of Origin (DCO) sign-off guidance, Security Policy, and Code of Conduct.

## Quick Start

### Create a New Repository

1. Select **[Use this template](https://github.com/blowhorn-ai/repo-template/generate)** on GitHub to create a new repository from the default branch.
2. Clone your new repository locally and record the source `repo-template` commit SHA (`git rev-parse HEAD`) for future selective upgrades.
3. Run the baseline verification checks below before making changes.
4. Follow the **[Getting Started Guide](docs/getting-started.md)** to customize project identity, language CI, labels, and optional workflows.

### Verify the Template

Requires Python 3 (CI runs on 3.11) and Make, with no GitHub credentials needed:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements-dev.txt
make check
```

See [Local Checks](CONTRIBUTING.md#local-checks) to run validation and tests directly without Make.

## What's Included

| Area | Files | Purpose |
| --- | --- | --- |
| **Baseline & Optional CI** | [`.github/workflows/`](.github/workflows/) | Repository checks (`ci.yml`), template validation, and gated triage, release, CodeQL, Slack, and container workflows |
| **Issue & PR Intake** | [`.github/ISSUE_TEMPLATE/`](.github/ISSUE_TEMPLATE/), [`.github/PULL_REQUEST_TEMPLATE.md`](.github/PULL_REQUEST_TEMPLATE.md) | Four structured YAML issue forms, HTTPS chooser config, and a concise PR checklist |
| **AI Coding Agents** | [`AGENTS.md`](AGENTS.md), [`CLAUDE.md`](CLAUDE.md), [`.agents/skills/`](.agents/skills/) | Single-source agent instructions, Claude compatibility import, and five task skills |
| **Static Checks & Tests** | [`scripts/validate.py`](scripts/validate.py), [`tests/test_validation.py`](tests/test_validation.py), [`Makefile`](Makefile) | PyYAML schema checks, workflow security checks, link/anchor checks, and unit tests |
| **Dependency & Triage Config** | [`.github/dependabot.yml`](.github/dependabot.yml), [`.github/labeler.yml`](.github/labeler.yml), [`.github/release-drafter.yml`](.github/release-drafter.yml), [`.editorconfig`](.editorconfig) | Weekly dependency updates, path-based PR labels, draft release notes, and editor defaults |
| **Governance & Security** | [`CONTRIBUTING.md`](CONTRIBUTING.md), [`SECURITY.md`](SECURITY.md), [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md), [`LICENSE`](LICENSE) | DCO sign-off workflow, private vulnerability reporting, community standards, and Apache-2.0 license |

## Developer Journey

Follow this path from creating a repository with **Use this template** to shipping your first verified pull request:

```mermaid
flowchart LR
  A["1. Use this template"] --> B["2. Clone and run make check"]
  B --> C["3. Customize identity and CI"]
  C --> D["4. Enable optional workflows"]
  D --> E["5. Verify PR and protect branch"]
```

Generated repositories own their own history and configuration independently. When your project CI is established, you can retire template-only validation files or selectively port upstream template improvements using the [Upgrade Guide](docs/setup.md#review-template-updates).

## AI-Native Development

This repository treats coding-agent guidance as maintained source configuration with one canonical root:

- [`AGENTS.md`](AGENTS.md) — Canonical instructions, repository map, security boundaries, and verified commands.
- [`CLAUDE.md`](CLAUDE.md) — Imports `@AGENTS.md` directly so Claude Code stays synchronized without duplicate rules.

| Skill | Scope | Location |
| --- | --- | --- |
| `repo-navigation` | Explore structure, locate owners, and plan selective upgrades | [`SKILL.md`](.agents/skills/repo-navigation/SKILL.md) |
| `documentation` | Edit Markdown docs while preserving links, anchors, and branding | [`SKILL.md`](.agents/skills/documentation/SKILL.md) |
| `github-workflows` | Author or audit workflows and Dependabot safely | [`SKILL.md`](.agents/skills/github-workflows/SKILL.md) |
| `testing` | Write and run isolated unit/integration tests | [`SKILL.md`](.agents/skills/testing/SKILL.md) |
| `code-review` | Review diffs for regressions, security, tests, and DCO compliance | [`SKILL.md`](.agents/skills/code-review/SKILL.md) |

Human review and `git commit -s` DCO sign-off are required for all agent-assisted changes. Update [`AGENTS.md`](AGENTS.md) with your project's build, lint, and test commands when creating a new repository.

## Documentation

| Guide | Audience | Covers |
| --- | --- | --- |
| **[Getting Started Guide](docs/getting-started.md)** | New repository adopters | First-run setup, file disposition (keep/customize/retire), branding updates, and branch protection |
| **[Setup & Maintenance Guide](docs/setup.md)** | Template maintainers & upgraders | Maintaining `repo-template` at single root and selectively porting upstream template updates |
| **[Workflow Policy](docs/workflow-policy.md)** | Maintainers & CI authors | Default vs. opt-in workflows (`ENABLE_*`), triggers, permissions, secrets, and security rules |
| **[Issue Templates & Labels](docs/templates-and-labels.md)** | Maintainers & triage owners | YAML issue forms, chooser config, PR template, and organization-owned label conventions |

## Maintaining This Template

Contributors working directly on `blowhorn-ai/repo-template` must keep template configuration generic, avoid project-specific tooling, and update implementation, documentation, and tests together. Run `make check` and `actionlint .github/workflows/*.yml` before opening a pull request—see the [Setup & Maintenance Guide](docs/setup.md) and [`CONTRIBUTING.md`](CONTRIBUTING.md) for details.

## Community, Security, and License

<p>
  <a href="https://slack.layer5.io"><img src=".github/readme/images/slack-mark.svg" width="24" height="24" align="absmiddle" alt="Slack"></a>
  &nbsp;<a href="https://slack.layer5.io"><strong>Join Layer5 Slack</strong></a> to ask setup questions and connect with Blowhorn contributors.
</p>

- **Contributing**: [`CONTRIBUTING.md`](CONTRIBUTING.md)
- **Code of Conduct**: [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md)
- **Security Policy**: [`SECURITY.md`](SECURITY.md) (report vulnerabilities privately to `security@blowhorn.ai`)
- **Documentation**: [Blowhorn Documentation](https://blowhorn.ai/docs/)

Licensed under the [Apache License 2.0](LICENSE). Replace the Blowhorn logos in [`.github/readme/images/`](.github/readme/images/) and community links if adapting this template outside Blowhorn AI.
