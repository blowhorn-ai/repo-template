<div align="center">
  <a href="https://blowhorn.ai/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset=".github/readme/images/blowhorn-lockup-horizontal-on-dark.svg">
      <img src=".github/readme/images/blowhorn-lockup-horizontal.svg" width="320" alt="Blowhorn AI">
    </picture>
  </a>

  <h1>Repository Template</h1>

  <p>
    <strong>A hardened, AI-native GitHub repository baseline - zero secrets to start, ready to customize in minutes.</strong>
  </p>

  <!-- template-cta:start -->
  <p>
    <a href="https://github.com/blowhorn-ai/repo-template/generate">
      <img src=".github/readme/images/cta-use-template.svg" width="184" height="38" alt="Use this template">
    </a>
    <a href="docs/getting-started.md">
      <picture>
        <source media="(prefers-color-scheme: dark)" srcset=".github/readme/images/cta-getting-started-on-dark.svg">
        <img src=".github/readme/images/cta-getting-started.svg" width="176" height="38" alt="Getting Started Guide">
      </picture>
    </a>
  </p>
  <!-- template-cta:end -->

  <p>
    <a href="#why-this-template">Highlights</a>
    &middot;
    <a href="#architecture">Architecture</a>
    &middot;
    <a href="#quick-start">Quick Start</a>
    &middot;
    <a href="#whats-included">What's Included</a>
    &middot;
    <a href="#ai-native-development">AI-Native</a>
    &middot;
    <a href="#documentation">Docs</a>
    &middot;
    <a href="CONTRIBUTING.md">Contributing</a>
  </p>
</div>

---

## Why This Template

<table>
  <tr>
    <td width="50%" valign="top">
      <strong>Hardened by Default</strong><br>
      Top-level read-only or <code>{}</code> permissions, job-scoped write access, 40-character SHA-pinned actions, <code>persist-credentials: false</code>, positive <code>timeout-minutes</code>, and PR dependency review.
    </td>
    <td width="50%" valign="top">
      <strong>Zero-Secret Baseline</strong><br>
      Freshly generated repositories pass <code>ci.yml</code> and <code>--mode generated</code> checks immediately without secrets or custom variables; optional workflows stay dormant until opted in.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <strong>Stdlib-Only Initializer</strong><br>
      Run <code>python3 scripts/init.py --dry-run</code> and <code>scripts/init.py</code> with zero external packages to update repository URLs, branch triggers, branding, and workflows atomically.
    </td>
    <td width="50%" valign="top">
      <strong>AI-Native &amp; Governed</strong><br>
      Canonical <code>AGENTS.md</code>, automatic <code>CLAUDE.md</code> import (<code>@AGENTS.md</code>), five modular skills in <code>.agents/skills/</code>, four YAML issue forms, PR checklist, and DCO sign-off policy.
    </td>
  </tr>
</table>

## Architecture

<!-- template-overview:start -->
<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset=".github/readme/images/template-overview-on-dark.svg">
    <img src=".github/readme/images/template-overview.svg" width="880" alt="Blowhorn Repository Template architecture showing template creation, initialization, generated-mode validation, and the four core pillars">
  </picture>
</div>
<!-- template-overview:end -->

Every repository generated from `blowhorn-ai/repo-template` runs independently from a single root tree and transitions cleanly from strict `--mode template` rules to project-ready `--mode generated` checks.

## Quick Start

### Create and Initialize a New Repository

1. Select **[Use this template](https://github.com/blowhorn-ai/repo-template/generate)** on GitHub to create a new repository from the default branch.
2. Clone your new repository and record the source `repo-template` commit SHA (`git rev-parse HEAD`) for future selective upgrades.
3. Run the stdlib-only initializer to preview and apply your project identity, default branch triggers, branding, and optional workflow choices:
   ```bash
   python3 scripts/init.py --dry-run
   python3 scripts/init.py
   ```
4. Follow the **[Getting Started Guide](docs/getting-started.md)** for full CLI options, file disposition, label checks, and branch protection.

### Verify the Template

Requires Python 3 (CI runs on 3.11) and Make, with no GitHub credentials needed. Run `make check` on the template repository or `make validate-generated` (`python3 scripts/validate.py --mode generated`) in a generated repository.

<details>
<summary>Show local verification commands (venv, <code>make check</code>, and <code>make validate-generated</code>)</summary>

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements-dev.txt
make check
```

See [Local Checks](CONTRIBUTING.md#local-checks) to run validation and unit tests directly without Make.

</details>

## What's Included

| Area | Files | Purpose |
| --- | --- | --- |
| **Baseline & Security CI** | [`.github/workflows/`](.github/workflows/) | Repository checks (`ci.yml`), PR dependency review, template/generated validation, and gated triage, release, CodeQL, Slack, and container workflows |
| **Issue & PR Intake** | [`.github/ISSUE_TEMPLATE/`](.github/ISSUE_TEMPLATE/), [`.github/PULL_REQUEST_TEMPLATE.md`](.github/PULL_REQUEST_TEMPLATE.md) | Four structured YAML issue forms (`bug_report`, `feature_request`, `documentation`, `ci`), HTTPS chooser config, and a concise PR checklist |
| **AI Coding Agents** | [`AGENTS.md`](AGENTS.md), [`CLAUDE.md`](CLAUDE.md), [`.agents/skills/`](.agents/skills/) | Single-source agent instructions, Claude compatibility import, and five task skills |
| **Initialization & Checks** | [`scripts/init.py`](scripts/init.py), [`scripts/validate.py`](scripts/validate.py), `tests/test_validation.py`, [`Makefile`](Makefile) | Atomic stdlib-only repo initializer, dual-mode static validation, and regression tests |
| **Dependency & Triage Config** | [`.github/dependabot.yml`](.github/dependabot.yml), [`.github/labeler.yml`](.github/labeler.yml), [`.github/release-drafter.yml`](.github/release-drafter.yml), [`.editorconfig`](.editorconfig) | Weekly grouped dependency updates with cooldowns, path-based PR labels, draft release notes, and editor defaults |
| **Governance & Security** | [`CONTRIBUTING.md`](CONTRIBUTING.md), [`SECURITY.md`](SECURITY.md), [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md), [`LICENSE`](LICENSE) | DCO sign-off workflow, private vulnerability reporting, community standards, and Apache-2.0 license |

## Developer Journey

Follow this path from creating a repository with **Use this template** to shipping your first verified pull request:

```mermaid
flowchart LR
  A["1. Use this template"] --> B["2. Run scripts/init.py"]
  B --> C["3. Validate --mode generated"]
  C --> D["4. Customize CI and opt-ins"]
  D --> E["5. First PR and branch rules"]

  style A fill:#EE5A44,stroke:#D94832,color:#FFFFFF
  style B fill:#3C494F,stroke:#2B353A,color:#FFFFFF
  style C fill:#3C494F,stroke:#2B353A,color:#FFFFFF
  style D fill:#00B39F,stroke:#008F80,color:#FFFFFF
  style E fill:#00B39F,stroke:#008F80,color:#FFFFFF
```

Run `python3 scripts/init.py --retire-template-tests` to switch `Makefile` and CI to generic `--mode generated` checks, retire validation completely once your own CI covers it, or selectively port upstream template updates via the [Upgrade Guide](docs/setup.md#review-template-updates).

## AI-Native Development

Coding-agent guidance lives in one canonical file ([`AGENTS.md`](AGENTS.md)) imported directly by [`CLAUDE.md`](CLAUDE.md) (`@AGENTS.md`), paired with five focused skills:

| Skill | Scope | Location |
| --- | --- | --- |
| `repo-navigation` | Explore structure, locate owners, and plan selective upgrades | [`SKILL.md`](.agents/skills/repo-navigation/SKILL.md) |
| `documentation` | Edit Markdown docs while preserving links, anchors, and branding | [`SKILL.md`](.agents/skills/documentation/SKILL.md) |
| `github-workflows` | Author or audit workflows and Dependabot safely | [`SKILL.md`](.agents/skills/github-workflows/SKILL.md) |
| `testing` | Write and run isolated unit/integration tests | [`SKILL.md`](.agents/skills/testing/SKILL.md) |
| `code-review` | Review diffs for regressions, security, tests, and DCO compliance | [`SKILL.md`](.agents/skills/code-review/SKILL.md) |

Human review and `git commit -s` DCO sign-off are required for all agent-assisted changes. [`scripts/init.py`](scripts/init.py) updates repository identity in [`AGENTS.md`](AGENTS.md); also add your project's build, lint, and test commands there after creating a new repository.

## Documentation

| Guide | Audience | Covers |
| --- | --- | --- |
| **[Getting Started Guide](docs/getting-started.md)** | New repository adopters | First-run setup, `scripts/init.py` usage, file disposition, retiring template tests, and branch protection |
| **[Setup & Maintenance Guide](docs/setup.md)** | Template maintainers & upgraders | Maintaining `repo-template`, `--mode template` vs. `--mode generated`, and selective upstream upgrades |
| **[Workflow Policy](docs/workflow-policy.md)** | Maintainers & CI authors | Default vs. opt-in workflows (`ENABLE_*`), triggers, permissions, secrets, and security rules |
| **[Issue Templates & Labels](docs/templates-and-labels.md)** | Maintainers & triage owners | YAML issue forms, chooser config, PR template, and organization-owned label conventions |

## Maintaining This Template

Contributors working directly on `blowhorn-ai/repo-template` must keep template configuration generic, avoid project-specific tooling, and update implementation, documentation, and tests together. Run `make check` and `actionlint .github/workflows/*.yml` before opening a pull request - see the [Setup & Maintenance Guide](docs/setup.md) and [`CONTRIBUTING.md`](CONTRIBUTING.md) for details.

## Community, Security, and License

<p>
  <a href="https://slack.layer5.io"><img src=".github/readme/images/slack-mark.svg" width="24" height="24" align="absmiddle" alt="Slack"></a>
  &nbsp;<a href="https://slack.layer5.io"><strong>Join Layer5 Slack</strong></a> to ask setup questions and connect with Blowhorn contributors.
</p>

- **Contributing**: [`CONTRIBUTING.md`](CONTRIBUTING.md)
- **Code of Conduct**: [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md)
- **Security Policy**: [`SECURITY.md`](SECURITY.md) (report vulnerabilities privately to `security@blowhorn.ai`)
- [Blowhorn Documentation](https://blowhorn.ai/docs/)

Licensed under the [Apache License 2.0](LICENSE). Replace the Blowhorn logos in [`.github/readme/images/`](.github/readme/images/) and community links if adapting this template outside Blowhorn AI.
