<div align="center">
  <a href="https://blowhorn.ai/"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/readme/images/blowhorn-lockup-horizontal-on-dark.svg"><img src=".github/readme/images/blowhorn-lockup-horizontal.svg" width="300" alt="Blowhorn AI"></picture></a>

  <!-- template-cta:start -->
  <p>
    <a href="https://github.com/blowhorn-ai/repo-template/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/blowhorn-ai/repo-template/ci.yml?branch=master&label=CI" alt="CI Status"></a>
    <a href="https://github.com/blowhorn-ai/repo-template/actions/workflows/template-validation.yml"><img src="https://img.shields.io/github/actions/workflow/status/blowhorn-ai/repo-template/template-validation.yml?branch=master&label=Validation" alt="Template Validation Status"></a>
    <a href="https://github.com/blowhorn-ai/repo-template/actions/workflows/codeql-analysis.yml"><img src="https://img.shields.io/github/actions/workflow/status/blowhorn-ai/repo-template/codeql-analysis.yml?branch=master&label=CodeQL" alt="CodeQL Status"></a>
    <a href="LICENSE"><img src="https://img.shields.io/github/license/blowhorn-ai/repo-template?color=00B39F" alt="Apache-2.0 License"></a>
    <a href="https://slack.layer5.io"><img src="https://img.shields.io/badge/Slack-Layer5-00B39F?logo=slack&logoColor=white" alt="Join Layer5 Slack"></a>
  </p>
  <!-- template-cta:end -->

  <!-- project-title:start -->
  <p>Hardened CI, standardized governance, and AI-native workflows ready out of the box.</p>
  <!-- project-title:end -->

  <p>
    <a href="#quick-start">Quick Start</a> ·
    <a href="#five-ai-agent-workflows">AI Workflows</a> ·
    <a href="#ci-and-security">CI &amp; Security</a> ·
    <a href="#docs">Docs</a> ·
    <a href="#community">Community</a>
  </p>
</div>

## Quick Start

```bash
python3 scripts/init.py --dry-run   # preview changes
python3 scripts/init.py             # configure repo, branch, and branding
```

See **[Getting Started](docs/getting-started.md)** for optional workflow flags and branch protection.

```mermaid
flowchart LR
  A(["1. Create repo"]) --> B(["2. Run init.py"])
  B --> C(["3. Verify checks"])
  C --> D(["4. Customize CI"])
  D --> E(["5. Protect branch"])

  style A fill:#EE5A44,stroke:#D94832,color:#FFFFFF
  style B fill:#3C494F,stroke:#57606A,color:#FFFFFF
  style C fill:#3C494F,stroke:#57606A,color:#FFFFFF
  style D fill:#00B39F,stroke:#008F80,color:#FFFFFF
  style E fill:#00B39F,stroke:#008F80,color:#FFFFFF
  linkStyle default stroke:#6E7781,stroke-width:2px
```

### Local Verification

Run `make check` locally, or `make validate-generated` in a generated repository.

<details>
<summary>Python setup commands</summary>

```bash
python3 -m venv .venv && source .venv/bin/activate
python3 -m pip install -r requirements-dev.txt
make check
```

See [Local Checks](CONTRIBUTING.md#local-checks) to run checks without Make.

</details>

## Five AI Agent Workflows

[`AGENTS.md`](AGENTS.md) (`@AGENTS.md` via [`CLAUDE.md`](CLAUDE.md)) provides one shared instruction file and loads five task workflows from [`.agents/skills/`](.agents/skills/):

- **[`repo-navigation`](.agents/skills/repo-navigation/SKILL.md)** → Locate commands, map ownership, and preserve custom configs on upgrade
- **[`documentation`](.agents/skills/documentation/SKILL.md)** → Maintain single-source docs, valid links/anchors, and light/dark assets
- **[`github-workflows`](.agents/skills/github-workflows/SKILL.md)** → Audit triggers, fork safety, permissions, SHA pins, and inputs
- **[`testing`](.agents/skills/testing/SKILL.md)** → Write isolated `tempfile` behavior tests covering failure and boundary cases
- **[`code-review`](.agents/skills/code-review/SKILL.md)** → Review diffs for regressions, security, test coverage, docs, and DCO

## CI and Security

Workflows live self-contained in [`.github/workflows/`](.github/workflows/) so new repositories pass baseline checks with zero secrets.

- **Always active** → Doc checks, static validation + `actionlint`, PR dependency review, weekly Dependabot updates
- **Opt-in automation** → CodeQL, PR labeling, newcomer comments, release drafts, Slack alerts, container builds
- **Governance** → Four YAML issue forms, PR checklist, DCO sign-off (`git commit -s`), [`SECURITY.md`](SECURITY.md)

<details>
<summary>Workflow files and opt-in switches</summary>

- **Baseline** → [`ci.yml`](.github/workflows/ci.yml) · [`template-validation.yml`](.github/workflows/template-validation.yml) · [`dependency-review.yml`](.github/workflows/dependency-review.yml) · [`dependabot.yml`](.github/dependabot.yml)
- **Optional** → [`codeql-analysis.yml`](.github/workflows/codeql-analysis.yml) · [`labeler.yml`](.github/workflows/labeler.yml) · [`label-commenter.yml`](.github/workflows/label-commenter.yml) · [`release-drafter.yml`](.github/workflows/release-drafter.yml) · [`slack.yml`](.github/workflows/slack.yml) · [`multi-platform.yml`](.github/workflows/multi-platform.yml)
- Permissions, triggers, and `ENABLE_*` switches → **[Workflow Policy](docs/workflow-policy.md)**

</details>

## Docs

- **[Getting Started](docs/getting-started.md)** → Initializer flags, file disposition, and branch hardening
- **[Setup & Maintenance](docs/setup.md)** → Validation modes and selective upstream upgrades
- **[Workflow Policy](docs/workflow-policy.md)** → Triggers, permissions, secrets, and `ENABLE_*` switches
- **[Templates & Labels](docs/templates-and-labels.md)** → YAML issue forms, chooser links, and label ownership

## Community

<!-- template-community:start -->
<table>
  <tr>
    <td align="center" width="100">
      <a href="https://slack.layer5.io"><img src=".github/readme/images/slack-mark.svg" width="56" height="56" alt="Layer5 Slack"></a>
    </td>
    <td>
      <a href="https://slack.layer5.io"><strong>Layer5 Slack</strong></a> · Setup help and contributor chat<br>
      <a href="https://github.com/search?q=is%3Aopen+is%3Aissue+archived%3Afalse+org%3Ablowhorn-ai+label%3A%22help+wanted%22&amp;type=issues"><strong>Starter Issues</strong></a> · Open <code>help wanted</code> tasks across Blowhorn AI<br>
      <a href="CONTRIBUTING.md"><strong>Contributing</strong></a> · Human review + <code>git commit -s</code> DCO · <a href="CODE_OF_CONDUCT.md">Code of Conduct</a><br>
      <a href="SECURITY.md"><strong>Security</strong></a> · Private reporting (<code>security@blowhorn.ai</code>) · <a href="https://blowhorn.ai/docs/">Blowhorn Docs</a>
    </td>
  </tr>
</table>
<!-- template-community:end -->

<!-- template-stargazers:start -->
<p align="center">
  <i>If you like this project, please <a href="https://github.com/blowhorn-ai/repo-template/stargazers">★</a> star this repository to show your support!</i>
</p>
<!-- template-stargazers:end -->

Licensed under [Apache-2.0](LICENSE). Replace the logos in [`.github/readme/images/`](.github/readme/images/) and community links when adapting outside Blowhorn AI.
