<div align="center">
  <a href="https://blowhorn.ai/"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/readme/images/blowhorn-lockup-horizontal-on-dark.svg"><img src=".github/readme/images/blowhorn-lockup-horizontal.svg" width="320" alt="Blowhorn AI"></picture></a>

  <h1>Repository Template</h1>

  <p>Hardened CI, standardized governance, and AI-native workflows ready in minutes.</p>

  <!-- template-cta:start -->
  <p><a href="https://github.com/blowhorn-ai/repo-template/generate"><img src=".github/readme/images/cta-use-template.svg" width="180" height="38" alt="Use this template"></a>&nbsp;&nbsp;<a href="docs/getting-started.md"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/readme/images/cta-getting-started-on-dark.svg"><img src=".github/readme/images/cta-getting-started.svg" width="168" height="38" alt="Getting Started Guide"></picture></a></p>

  <p>
    <a href="https://github.com/blowhorn-ai/repo-template/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/blowhorn-ai/repo-template/ci.yml?branch=master&label=CI" alt="CI Status"></a>
    <a href="https://github.com/blowhorn-ai/repo-template/actions/workflows/template-validation.yml"><img src="https://img.shields.io/github/actions/workflow/status/blowhorn-ai/repo-template/template-validation.yml?branch=master&label=Validation" alt="Template Validation Status"></a>
    <a href="https://github.com/blowhorn-ai/repo-template/actions/workflows/codeql-analysis.yml"><img src="https://img.shields.io/github/actions/workflow/status/blowhorn-ai/repo-template/codeql-analysis.yml?branch=master&label=CodeQL" alt="CodeQL Status"></a>
    <a href="LICENSE"><img src="https://img.shields.io/github/license/blowhorn-ai/repo-template?color=00B39F" alt="Apache-2.0 License"></a>
    <a href="https://slack.layer5.io"><img src="https://img.shields.io/badge/Slack-Layer5-00B39F?logo=slack&logoColor=white" alt="Join Layer5 Slack"></a>
  </p>

  <p><picture><source media="(prefers-color-scheme: dark)" srcset=".github/readme/images/hero-specs-on-dark.svg"><img src=".github/readme/images/hero-specs.svg" width="564" height="28" alt="Apache-2.0, Zero-Secret CI, Stdlib init.py, and AGENTS plus CLAUDE.md"></picture></p>

  <p>
    <a href="#why-this-template">Highlights</a> ·
    <a href="#quick-start">Quick Start</a> ·
    <a href="#five-reusable-ai-agent-workflows">AI Workflows</a> ·
    <a href="#ci-and-automation-workflows">CI &amp; Security</a> ·
    <a href="#documentation">Docs</a> ·
    <a href="#join-the-blowhorn-community">Community</a>
  </p>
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

- **Security-first CI** -> Least-privilege permissions, full commit-SHA pinning, credential-free checkouts, and automated PR dependency review.
- **Zero-secret baseline** -> Baseline checks pass immediately on new repositories while optional workflows stay dormant until opted in.
- **Atomic initializer** -> Zero-dependency `scripts/init.py` configures repository URLs, default branches, branding, and validation mode with rollback safety.
- **AI-native & governed** -> Canonical [`AGENTS.md`](AGENTS.md) and [`CLAUDE.md`](CLAUDE.md) instructions, five reusable agent workflows, YAML issue forms, and DCO sign-off.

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

## Five Reusable AI Agent Workflows

[`AGENTS.md`](AGENTS.md) serves as the single canonical instruction file, imported directly by [`CLAUDE.md`](CLAUDE.md) (`@AGENTS.md`) so every coding agent shares one set of guardrails without duplicating prompts. Task-specific agent workflows live under [`.agents/skills/`](.agents/skills/) and load on demand:

| Workflow | When It Activates | What It Enforces |
| --- | --- | --- |
| [`repo-navigation`](.agents/skills/repo-navigation/SKILL.md) | Orienting in a repo, tracing config ownership, or upgrading downstream | Reads `Makefile` and manifests first, maps canonical owners, and preserves downstream `CODEOWNERS`, CI matrices, and labels |
| [`documentation`](.agents/skills/documentation/SKILL.md) | Editing `README.md`, `CONTRIBUTING.md`, `docs/`, or branding | Enforces single-source doc ownership, accurate CLI/workflow references, valid relative links and heading anchors, and accessible light/dark visuals |
| [`github-workflows`](.agents/skills/github-workflows/SKILL.md) | Creating, editing, or auditing `.github/workflows/` or Dependabot | Enforces portable triggers, fork PR isolation, read-only/empty top-level permissions, commit-SHA pinning, `env:` input isolation, and opt-in gating |
| [`testing`](.agents/skills/testing/SKILL.md) | Reproducing bugs, adding regression tests, or gathering verification evidence | Reproduces failures first, tests real entry points and failure modes inside isolated `tempfile` fixtures, and runs `make check` without duplicate runs |
| [`code-review`](.agents/skills/code-review/SKILL.md) | Reviewing staged/unstaged diffs or preparing pull requests | Audits regressions, input-to-sink security, behavior test coverage, doc sync, and `CONTRIBUTING.md` DCO rules without fabricating sign-offs |

<details>
<summary>Inspect inputs, guardrails, and verification outputs across all five workflows</summary>

1. **[`repo-navigation`](.agents/skills/repo-navigation/SKILL.md)** — Inspects `README.md`, `AGENTS.md`, `CONTRIBUTING.md`, `Makefile`, package manifests, `.github/`, `docs/`, `scripts/`, and `git status`. Ensures edits go into canonical source files (never generated outputs) and selective template upgrades compare recorded source SHAs without overwriting project customizations.
2. **[`documentation`](.agents/skills/documentation/SKILL.md)** — Inspects canonical doc owners alongside underlying code, YAML workflows, and `.github/readme/images/` assets. Requires checking commands from a fresh-checkout mindset, validating `#heading-anchor` links, preserving `<picture>` light/dark SVG pairs, and updating docs in the same PR as behavior changes.
3. **[`github-workflows`](.agents/skills/github-workflows/SKILL.md)** — Inspects workflow YAML, `.github/labeler.yml`, `.github/release-drafter.yml`, `docs/workflow-policy.md`, and upstream `action.yml` manifests. Enforces explicit push branches (`["main", "master"]`), zero untrusted fork execution in `pull_request_target`, `upload: never` on fork CodeQL runs, `persist-credentials: false`, explicit job `timeout-minutes`, and `actionlint` verification.
4. **[`testing`](.agents/skills/testing/SKILL.md)** — Inspects `Makefile` targets (`make check`, `make validate`, `make validate-generated`, `make test`), `scripts/validate.py`, `scripts/init.py`, and `tests/`. Prohibits source-text greps as substitutes for behavior tests and bans live network calls, label writes, or working-tree mutations during tests.
5. **[`code-review`](.agents/skills/code-review/SKILL.md)** — Inspects `git status`, `git diff`, `git diff --cached`, commit history/DCO lines, callers, edge cases, workflow configs, and tests. Reports severity-ordered findings with file paths, line numbers, trigger conditions, and minimal fixes while separating verified defects from open questions.

</details>

All agent-assisted contributions require human review and `git commit -s` DCO sign-off.

## CI and Automation Workflows

All GitHub Actions workflows stay self-contained inside [`.github/workflows/`](.github/workflows/) so newly generated repositories operate without cross-repo coupling or custom secrets:

- **Zero-secret baseline** -> [`ci.yml`](.github/workflows/ci.yml) verifies required community and security docs (and hosts project build/test steps), [`template-validation.yml`](.github/workflows/template-validation.yml) runs dual-mode static validation plus `actionlint`, and [`dependency-review.yml`](.github/workflows/dependency-review.yml) blocks PRs introducing vulnerable dependencies on public repos.
- **Gated opt-in automation** -> [`codeql-analysis.yml`](.github/workflows/codeql-analysis.yml), [`labeler.yml`](.github/workflows/labeler.yml), [`label-commenter.yml`](.github/workflows/label-commenter.yml), [`release-drafter.yml`](.github/workflows/release-drafter.yml), [`slack.yml`](.github/workflows/slack.yml), and [`multi-platform.yml`](.github/workflows/multi-platform.yml) stay dormant on generated repositories until enabled via `ENABLE_*` variables, secrets, or manual dispatch.
- **Dependency hygiene** -> [`.github/dependabot.yml`](.github/dependabot.yml) groups weekly minor/patch updates for Actions and Python tooling with a 7-day cooldown.

<details>
<summary>See workflow triggers, gating variables, and security controls</summary>

See [`docs/workflow-policy.md`](docs/workflow-policy.md) for the complete architecture diagram, per-workflow permission/timeout breakdown, `ENABLE_*` opt-in matrix (`ENABLE_DEPENDENCY_REVIEW`, `ENABLE_TRIAGE`, `ENABLE_RELEASE_DRAFTS`, `ENABLE_CODEQL`), and `SLACK_CHANNEL` / `SLACK_BOT_TOKEN` configuration.

</details>

## What's Included

| Component | What You Get |
| --- | --- |
| **[Workflows & CI](.github/workflows/)** | Baseline CI, PR dependency review, dual-mode validation, and gated automation |
| **[Issue & PR Forms](.github/ISSUE_TEMPLATE/)** | Four YAML issue forms, chooser config, and [PR checklist](.github/PULL_REQUEST_TEMPLATE.md) |
| **[AI Agent Workflows](AGENTS.md)** | Canonical instructions, [`CLAUDE.md`](CLAUDE.md) import, and [five task workflows](.agents/skills/) |
| **[Init & Validation](scripts/init.py)** | Stdlib initializer, [`validate.py`](scripts/validate.py), [`Makefile`](Makefile), and unit tests |
| **[Automation Config](.github/dependabot.yml)** | Weekly Dependabot updates, [path labeler](.github/labeler.yml), and [release drafter](.github/release-drafter.yml) |
| **[Policies & License](CONTRIBUTING.md)** | DCO workflow, [Security Policy](SECURITY.md), [Code of Conduct](CODE_OF_CONDUCT.md), and [Apache-2.0](LICENSE) |

## Documentation

| Guide | Audience | Covers |
| --- | --- | --- |
| **[Getting Started](docs/getting-started.md)** | New repositories | Initializer flags, file disposition, labels, and branch hardening |
| **[Setup & Maintenance](docs/setup.md)** | Template maintainers | Maintaining `repo-template`, validation modes, and upgrades |
| **[Workflow Policy](docs/workflow-policy.md)** | CI & security authors | Triggers, `ENABLE_*` opt-ins, permissions, and secrets |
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
      <strong>Contribute</strong> — read <a href="CONTRIBUTING.md"><code>CONTRIBUTING.md</code></a> and <a href="AGENTS.md"><code>AGENTS.md</code></a>, and sign off commits with <code>git commit -s</code> (DCO).<br>
      <strong>Report vulnerabilities privately</strong> — see <a href="SECURITY.md"><code>SECURITY.md</code></a> (<code>security@blowhorn.ai</code>).<br>
      <strong>Standards &amp; guides</strong> — review <a href="CODE_OF_CONDUCT.md"><code>CODE_OF_CONDUCT.md</code></a> and <a href="https://blowhorn.ai/docs/">Blowhorn Documentation</a>.
    </td>
  </tr>
</table>
<!-- template-community:end -->

<!-- template-stargazers:start -->
### Stargazers

<p align="center">
  <i>If you like this template, please <a href="https://github.com/blowhorn-ai/repo-template/stargazers">★</a> star this repository to show your support!</i>
</p>
<!-- template-stargazers:end -->

### License

Licensed under the [Apache License 2.0](LICENSE). Replace the logos in [`.github/readme/images/`](.github/readme/images/) and community links when adapting outside Blowhorn AI.
