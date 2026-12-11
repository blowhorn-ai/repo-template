<div align="center">
  <a href="https://blowhorn.ai/"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/readme/images/blowhorn-lockup-horizontal-on-dark.svg"><img src=".github/readme/images/blowhorn-lockup-horizontal.svg" width="320" alt="Blowhorn AI"></picture></a>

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
    <a href="#getting-started">Getting Started</a> ·
    <a href="#ai-agent-workflows">AI Workflows</a> ·
    <a href="#ci-and-security">CI &amp; Security</a> ·
    <a href="#documentation">Documentation</a> ·
    <a href="#join-the-blowhorn-community">Community</a>
  </p>
</div>

## What You Get

- **Hardened CI out of the box** → Least-privilege permissions, full commit-SHA pinning, and PR dependency review that pass immediately with zero custom secrets.
- **Opt-in automation** → CodeQL analysis, PR labeling, contributor onboarding comments, release drafts, Slack notifications, and multi-platform container builds stay dormant until enabled.
- **Guided repository setup** → A zero-dependency initializer ([`scripts/init.py`](scripts/init.py)) configures URLs, default branches, branding, and validation mode with dry-run preview and rollback safety.
- **Shared AI guardrails** → Canonical instructions in [`AGENTS.md`](AGENTS.md) and [`CLAUDE.md`](CLAUDE.md) paired with five reusable agent workflows, YAML issue forms, and DCO sign-off.

## AI Agent Workflows

[`AGENTS.md`](AGENTS.md) acts as the single instruction entrypoint for coding agents (imported directly by [`CLAUDE.md`](CLAUDE.md) via `@AGENTS.md`). Task-specific workflows live under [`.agents/skills/`](.agents/skills/) and load on demand:

- **[`repo-navigation`](.agents/skills/repo-navigation/SKILL.md)** → Finds verified build and test commands before editing, traces config ownership to canonical sources, and preserves downstream customizations during upgrades.
- **[`documentation`](.agents/skills/documentation/SKILL.md)** → Keeps operational details single-sourced across docs, verifies relative links and heading anchors, and keeps light/dark visuals accessible.
- **[`github-workflows`](.agents/skills/github-workflows/SKILL.md)** → Audits Actions and Dependabot changes for portable branch triggers, fork PR isolation, read-only default permissions, commit-SHA pinning, and safe input handling.
- **[`testing`](.agents/skills/testing/SKILL.md)** → Writes behavior-focused tests inside isolated temporary directories covering failure and boundary cases without live side effects or redundant runs.
- **[`code-review`](.agents/skills/code-review/SKILL.md)** → Reviews diffs by severity for regressions, input-to-sink security, test coverage, documentation sync, and DCO sign-off rules.

All agent-assisted contributions require human review and `git commit -s` DCO sign-off.

## CI and Security

Workflows live self-contained in [`.github/workflows/`](.github/workflows/) with no cross-repo coupling:

- **Baseline checks** → [`ci.yml`](.github/workflows/ci.yml) verifies required community docs and hosts project build/test steps, [`template-validation.yml`](.github/workflows/template-validation.yml) runs YAML/security/link checks plus `actionlint`, and [`dependency-review.yml`](.github/workflows/dependency-review.yml) blocks PRs introducing vulnerable dependencies.
- **Optional automation** → [`codeql-analysis.yml`](.github/workflows/codeql-analysis.yml), [`labeler.yml`](.github/workflows/labeler.yml), [`label-commenter.yml`](.github/workflows/label-commenter.yml), [`release-drafter.yml`](.github/workflows/release-drafter.yml), [`slack.yml`](.github/workflows/slack.yml), and [`multi-platform.yml`](.github/workflows/multi-platform.yml) stay disabled on new repositories until opted in.
- **Dependency updates** → [`.github/dependabot.yml`](.github/dependabot.yml) batches weekly minor and patch updates for Actions and Python tooling with a 7-day cooldown.

See the [Workflow Policy](docs/workflow-policy.md) for triggers, permissions, and `ENABLE_*` configuration details.

## Getting Started

1. Clone the repository and configure your project details:
   ```bash
   python3 scripts/init.py --dry-run   # preview planned edits
   python3 scripts/init.py             # apply configuration
   ```
2. Follow the **[Getting Started Guide](docs/getting-started.md)** to wire language CI, verify labels, and protect your default branch.

### Local Verification

Run `make check` locally, or `make validate-generated` after initializing a new project repository.

<details>
<summary>Show local verification commands (Python 3 + Make)</summary>

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements-dev.txt
make check
```

See [Local Checks](CONTRIBUTING.md#local-checks) to run validation and tests directly without Make.

</details>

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

> [!NOTE]
> Switch permanently to generic checks with `python3 scripts/init.py --retire-template-tests`, or port upstream improvements selectively via the [Upgrade Guide](docs/setup.md#review-template-updates).

## Documentation

| Guide | Audience | Covers |
| --- | --- | --- |
| **[Getting Started](docs/getting-started.md)** | New repositories | Initializer flags, file disposition, labels, and branch protection |
| **[Setup & Maintenance](docs/setup.md)** | Maintainers | Repository maintenance, validation modes, and selective upgrades |
| **[Workflow Policy](docs/workflow-policy.md)** | CI & security authors | Triggers, `ENABLE_*` switches, permissions, and secrets |
| **[Templates & Labels](docs/templates-and-labels.md)** | Triage & maintainers | YAML issue forms, chooser config, and label ownership |

## Join the Blowhorn Community

<!-- template-community:start -->
<table>
  <tr>
    <td align="center" width="120">
      <a href="https://slack.layer5.io"><img src=".github/readme/images/slack-mark.svg" width="64" height="64" alt="Layer5 Slack"></a>
    </td>
    <td>
      <strong>Join</strong> <a href="https://slack.layer5.io">Layer5 Community Slack</a> to ask setup questions and connect with Blowhorn contributors.<br>
      <strong>Find a starter task</strong> — browse open <a href="https://github.com/search?q=is%3Aopen+is%3Aissue+archived%3Afalse+org%3Ablowhorn-ai+label%3A%22help+wanted%22&amp;type=issues"><code>help wanted</code> issues across Blowhorn AI</a>.<br>
      <strong>Report vulnerabilities privately</strong> — see <a href="SECURITY.md"><code>SECURITY.md</code></a> (<code>security@blowhorn.ai</code>).<br>
      <strong>Standards &amp; guides</strong> — review <a href="CODE_OF_CONDUCT.md"><code>CODE_OF_CONDUCT.md</code></a> and <a href="https://blowhorn.ai/docs/">Blowhorn Documentation</a>.
    </td>
  </tr>
</table>
<!-- template-community:end -->

## Contributing

Contributions are welcome across code, workflows, documentation, and issue triage. Read [`CONTRIBUTING.md`](CONTRIBUTING.md) and [`AGENTS.md`](AGENTS.md) before opening a pull request, and sign off commits with `git commit -s` ([DCO](https://developercertificate.org/)).

<!-- template-stargazers:start -->
### Stargazers

<p align="center">
  <i>If you like this project, please <a href="https://github.com/blowhorn-ai/repo-template/stargazers">★</a> star this repository to show your support!</i>
</p>
<!-- template-stargazers:end -->

### License

Licensed under the [Apache License 2.0](LICENSE). Replace the logos in [`.github/readme/images/`](.github/readme/images/) and community links when adapting outside Blowhorn AI.
