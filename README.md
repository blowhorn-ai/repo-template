<div align="center">
  <a href="https://blowhorn.ai/"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/readme/images/blowhorn-lockup-horizontal-on-dark.svg"><img src=".github/readme/images/blowhorn-lockup-horizontal.svg" width="320" alt="Blowhorn AI"></picture></a>

  <h1>Repository Template</h1>

  <p>Hardened CI, standardized governance, and AI native workflows ready in minutes.</p>

  <!-- template-cta:start -->
  <p><a href="https://github.com/blowhorn-ai/repo-template/generate"><img src=".github/readme/images/cta-use-template.svg" width="180" height="38" alt="Use this template"></a>&nbsp;&nbsp;<a href="docs/getting-started.md"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/readme/images/cta-getting-started-on-dark.svg"><img src=".github/readme/images/cta-getting-started.svg" width="168" height="38" alt="Getting Started Guide"></picture></a></p>

  <p><picture><source media="(prefers-color-scheme: dark)" srcset=".github/readme/images/hero-specs-on-dark.svg"><img src=".github/readme/images/hero-specs.svg" width="564" height="28" alt="Apache-2.0, Zero-Secret CI, Stdlib init.py, and AGENTS plus CLAUDE.md"></picture></p>
  <!-- template-cta:end -->
</div>

<!-- template-showcase:start -->
<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset=".github/readme/images/template-showcase-on-dark.svg">
    <img src=".github/readme/images/template-showcase.svg" width="780" alt="Three-step Blowhorn Repository Template flow: Step 01 Create and Initialize, Step 02 Verify Baseline CI, Step 03 Ship with AI and Policy">
  </picture>
</div>
<!-- template-showcase:end -->

## Why This Template

- **Security-first CI** -> Least-privilege permissions, SHA-pinned actions, and automated PR dependency review.
- **Zero-secret baseline** -> Baseline checks pass immediately; optional workflows stay dormant until enabled.
- **Atomic initializer** -> Stdlib-only `scripts/init.py` updates repo URLs, branches, and branding with rollback safety.
- **AI-native & governed** -> Canonical [`AGENTS.md`](AGENTS.md) and [`CLAUDE.md`](CLAUDE.md) rules, five skills, YAML forms, and DCO.

## Quick Start

1. Click **Use this template** above to create a new repository from the default branch.
2. Clone your repository and run the initializer:
   ```bash
   python3 scripts/init.py --dry-run   # preview planned edits
   python3 scripts/init.py             # apply configuration
   ```
3. Follow the **[Getting Started Guide](docs/getting-started.md)** to customize language CI, labels, and branch protection.

> [!TIP]
> **Zero extra packages required to initialize:** `scripts/init.py` uses Python's standard library only, validates every input, writes atomically, and rolls back automatically if any step fails.

### Verify the Template

Run `make check` on the template repo or `make validate-generated` in a generated repo.

<details>
<summary>Show local verification setup (Python 3 + Make, no credentials needed)</summary>

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements-dev.txt
make check
```

See [Local Checks](CONTRIBUTING.md#local-checks) to run checks directly without Make.

</details>

## What's Included

| Component | What You Get |
| --- | --- |
| **[Workflows & CI](.github/workflows/)** | Baseline CI, PR dependency review, dual-mode validation, and gated automation |
| **[Issue & PR Forms](.github/ISSUE_TEMPLATE/)** | Four YAML issue forms, chooser config, and [PR checklist](.github/PULL_REQUEST_TEMPLATE.md) |
| **[AI Agent Setup](AGENTS.md)** | Canonical instructions, [`CLAUDE.md`](CLAUDE.md) import, and [five task skills](.agents/skills/) |
| **[Init & Validation](scripts/init.py)** | Stdlib initializer, [`validate.py`](scripts/validate.py), [`Makefile`](Makefile), and unit tests |
| **[Automation Config](.github/dependabot.yml)** | Weekly Dependabot updates, [path labeler](.github/labeler.yml), and [release drafter](.github/release-drafter.yml) |
| **[Policies & License](CONTRIBUTING.md)** | DCO workflow, [Security Policy](SECURITY.md), [Code of Conduct](CODE_OF_CONDUCT.md), and [Apache-2.0](LICENSE) |

## Developer Journey

```mermaid
flowchart LR
  A(["1. Use this template"]) --> B(["2. Run init.py"])
  B --> C(["3. Validate repo"])
  C --> D(["4. Customize CI"])
  D --> E(["5. Protect branch"])

  style A fill:#EE5A44,stroke:#D94832,color:#FFFFFF
  style B fill:#3C494F,stroke:#57606A,color:#FFFFFF
  style C fill:#3C494F,stroke:#57606A,color:#FFFFFF
  style D fill:#00B39F,stroke:#008F80,color:#FFFFFF
  style E fill:#00B39F,stroke:#008F80,color:#FFFFFF
  linkStyle default stroke:#6E7781,stroke-width:2px
```

> [!NOTE]
> Switch permanently to generic checks with `python3 scripts/init.py --retire-template-tests`, or port upstream improvements selectively via the [Upgrade Guide](docs/setup.md#review-template-updates).

## AI-Native Development

[`AGENTS.md`](AGENTS.md) is the canonical instruction file, imported by [`CLAUDE.md`](CLAUDE.md) (`@AGENTS.md`). Task-specific skills live in [`.agents/skills/`](.agents/skills/):

- [`repo-navigation`](.agents/skills/repo-navigation/SKILL.md) -> Explore structure and plan selective upgrades
- [`documentation`](.agents/skills/documentation/SKILL.md) -> Edit docs while keeping links, anchors, and branding valid
- [`github-workflows`](.agents/skills/github-workflows/SKILL.md) -> Author or audit workflows and Dependabot safely
- [`testing`](.agents/skills/testing/SKILL.md) -> Write and run isolated unit and integration tests
- [`code-review`](.agents/skills/code-review/SKILL.md) -> Review diffs for correctness, security, and DCO compliance

All agent-assisted contributions require human review and `git commit -s` DCO sign-off.

## Documentation

| Guide | Audience | Covers |
| --- | --- | --- |
| **[Getting Started](docs/getting-started.md)** | New repositories | Initializer flags, file disposition, labels, and branch hardening |
| **[Setup & Maintenance](docs/setup.md)** | Template maintainers | Maintaining `repo-template`, validation modes, and upgrades |
| **[Workflow Policy](docs/workflow-policy.md)** | CI & security authors | Triggers, `ENABLE_*` opt-ins, permissions, and secrets |
| **[Templates & Labels](docs/templates-and-labels.md)** | Triage & maintainers | YAML issue forms, chooser config, and label ownership |

## Community, Security, and License

<p>
  <a href="https://slack.layer5.io"><img src=".github/readme/images/slack-mark.svg" width="24" height="24" align="absmiddle" alt="Slack"></a>
  &nbsp;<a href="https://slack.layer5.io"><strong>Join Layer5 Slack</strong></a> -> Ask setup questions and connect with Blowhorn contributors.
</p>

- **Contributing** -> [`CONTRIBUTING.md`](CONTRIBUTING.md) (see [Setup & Maintenance](docs/setup.md) when editing the template)
- **Code of Conduct** -> [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md)
- **Security** -> [`SECURITY.md`](SECURITY.md) (`security@blowhorn.ai`)
- [Blowhorn Documentation](https://blowhorn.ai/docs/)

---

Licensed under the [Apache License 2.0](LICENSE). Replace the logos in [`.github/readme/images/`](.github/readme/images/) and community links when adapting outside Blowhorn AI.
