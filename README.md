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

  <h5><i>If you like this project, please <a href="https://github.com/blowhorn-ai/repo-template/stargazers">★</a> star this repository to show your support!</i></h5>
  <!-- template-cta:end -->

  <!-- project-title:start -->
  <p>Start a new repository with working CI, security checks, issue forms, and five guides for AI coding tools, configured in one command with no secrets to set up first.</p>
  <!-- project-title:end -->

  <!-- template-showcase:start -->
  <p>
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset=".github/readme/images/hero-blueprint-on-dark.svg">
      <img src=".github/readme/images/hero-blueprint.svg" width="820" alt="Overview showing one-command setup, automatic pull request checks, and AI coding tool guides">
    </picture>
  </p>
  <!-- template-showcase:end -->
</div>

<div align="center">
  <h2>Configure a New Repo in Seconds</h2>
  <p>Clone your repository and run one Python command. It updates links, sets your default branch, removes workflows you don't need, and rolls back automatically if anything fails.</p>
  <p>
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset=".github/readme/images/init-terminal-on-dark.svg">
      <img src=".github/readme/images/init-terminal.svg" width="820" alt="Terminal preview of scripts/init.py updating repository links and workflow branches">
    </picture>
  </p>
</div>

<details>
<summary>Show setup and local verification commands</summary>

```bash
python3 scripts/init.py --dry-run   # preview planned edits
python3 scripts/init.py             # apply repository settings
```

### Local Verification

Run `make check` locally, or `make validate-generated` after initialization (see [Local Checks](CONTRIBUTING.md#local-checks) without Make):

```bash
python3 -m venv .venv && source .venv/bin/activate
python3 -m pip install -r requirements-dev.txt
make check
```

</details>

<div align="center">
  <h2>Five Workflows for AI Coding Tools</h2>
  <p>Instead of repeating instructions across different tools, every coding assistant reads <code>AGENTS.md</code> (and <code>CLAUDE.md</code> imports it automatically). When a task matches one of these five areas, it loads the matching guide from <code>.agents/skills/</code>.</p>
  <p>
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset=".github/readme/images/ai-workflows-on-dark.svg">
      <img src=".github/readme/images/ai-workflows.svg" width="820" alt="Diagram showing AGENTS.md and CLAUDE.md routing to five workflows: repo-navigation, documentation, github-workflows, testing, and code-review">
    </picture>
  </p>
</div>

<details>
<summary>See what each of the 5 workflows checks</summary>

1. **[`repo-navigation`](.agents/skills/repo-navigation/SKILL.md)**: Looks up real build and test commands in `Makefile` before editing, and preserves custom labels, `CODEOWNERS`, and CI steps during upgrades.
2. **[`documentation`](.agents/skills/documentation/SKILL.md)**: Updates contributor-facing and user-facing docs for functional changes, keeps canonical guides in one place, catches broken links and anchors, and checks light/dark images.
3. **[`github-workflows`](.agents/skills/github-workflows/SKILL.md)**: Checks triggers, fork pull request safety, job permissions, pinned commit SHAs, and untrusted inputs before workflow edits land.
4. **[`testing`](.agents/skills/testing/SKILL.md)**: Reproduces bugs first, runs isolated checks in temporary folders without calling live APIs or touching your working tree, and avoids duplicate runs.
5. **[`code-review`](.agents/skills/code-review/SKILL.md)**: Reviews diffs from highest risk down across regressions, security, missing tests, contributor and user docs, and DCO commit sign-off.

</details>

<div align="center">
  <h2>Checks That Run on Every Pull Request</h2>
  <p>Baseline checks pass immediately on new repositories without tokens or variables. Extra tools like CodeQL, auto-labeling, release drafts, Slack alerts, and container builds stay off until you turn them on.</p>
  <p>
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset=".github/readme/images/ci-checks-on-dark.svg">
      <img src=".github/readme/images/ci-checks.svg" width="820" alt="Comparison of automatic baseline CI checks and opt-in automation workflows">
    </picture>
  </p>
</div>

<details>
<summary>Browse workflow files and guides</summary>

- **Automatic**: [`ci.yml`](.github/workflows/ci.yml) · [`template-validation.yml`](.github/workflows/template-validation.yml) · [`dependency-review.yml`](.github/workflows/dependency-review.yml) · [`dependabot.yml`](.github/dependabot.yml)
- **Opt-in**: [`codeql-analysis.yml`](.github/workflows/codeql-analysis.yml) · [`labeler.yml`](.github/workflows/labeler.yml) · [`label-commenter.yml`](.github/workflows/label-commenter.yml) · [`release-drafter.yml`](.github/workflows/release-drafter.yml) · [`slack.yml`](.github/workflows/slack.yml) · [`multi-platform.yml`](.github/workflows/multi-platform.yml)
- **Guides**: [Getting Started](docs/getting-started.md) · [Setup & Maintenance](docs/setup.md) · [Workflow Policy](docs/workflow-policy.md) · [Templates & Labels](docs/templates-and-labels.md)

</details>

<div align="center">
  <h2>Clean Issue Forms Out of the Box</h2>
  <p>Contributors pick from four structured YAML forms instead of a blank box, while security issues route privately to <code>SECURITY.md</code>.</p>
  <p>
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset=".github/readme/images/issue-forms-on-dark.svg">
      <img src=".github/readme/images/issue-forms.svg" width="820" alt="Preview of GitHub issue chooser with Bug Report, Feature Request, Documentation, and CI forms">
    </picture>
  </p>
</div>

<!-- template-ecosystem:start -->
<div align="center">
  <h2>Part of the Blowhorn AI &amp; Layer5 Ecosystem</h2>
  <!-- template-brand:start -->
  <p>
    <a href="https://layer5.io"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/readme/images/layer5-logo-on-dark.svg"><img src=".github/readme/images/layer5-logo.svg" width="160" alt="Layer5"></picture></a>
  </p>
  <!-- template-brand:end -->
  <p>Built by Layer5 across Blowhorn desktop apps, Chrome extensions, hosted MCP tooling, and open browser security standards.</p>
  <p>
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset=".github/readme/images/ecosystem-projects-on-dark.svg">
      <img src=".github/readme/images/ecosystem-projects.svg" width="820" alt="Blowhorn open-source suite and verified milestones built by Layer5: Blowhorn App, Blowhorn MCP, Tells, and Shared Standard">
    </picture>
  </p>
  <p>
    <a href="https://blowhorn.ai/download/"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/readme/images/pill-download-on-dark.svg"><img src=".github/readme/images/pill-download.svg" height="32" alt="Download App (v3.0.11)"></picture></a>
    <a href="https://chromewebstore.google.com/detail/fcflpiagmpcfifgknledeknedfopnapf"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/readme/images/pill-extension-on-dark.svg"><img src=".github/readme/images/pill-extension.svg" height="32" alt="Chrome Extension"></picture></a>
    <a href="https://blowhorn.ai/integrations/"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/readme/images/pill-platforms-on-dark.svg"><img src=".github/readme/images/pill-platforms.svg" height="32" alt="11 Platforms"></picture></a>
    <a href="https://github.com/blowhorn-ai/blowhorn-mcp"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/readme/images/pill-mcp-on-dark.svg"><img src=".github/readme/images/pill-mcp.svg" height="32" alt="Blowhorn MCP"></picture></a>
    <a href="https://tells.blowhorn.ai/"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/readme/images/pill-tells-on-dark.svg"><img src=".github/readme/images/pill-tells.svg" height="32" alt="Tells Bot Check"></picture></a>
    <a href="https://blowhorn.ai/brand/"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/readme/images/pill-brand-on-dark.svg"><img src=".github/readme/images/pill-brand.svg" height="32" alt="Brand Kit"></picture></a>
  </p>
</div>
<!-- template-ecosystem:end -->

<div align="center">
  <h2>Community</h2>
  <p>Contributions are welcome across code, workflows, docs, and issue triage.</p>
</div>

<!-- template-community:start -->
<div align="center">
  <table>
    <tr>
      <td align="center" width="76">
        <img src=".github/readme/images/community.svg" width="46" height="35" alt="Layer5 and Blowhorn Community">
      </td>
      <td>
        <a href="https://github.com/search?q=is%3Aopen+is%3Aissue+archived%3Afalse+org%3Ablowhorn-ai+label%3A%22help+wanted%22&amp;type=issues"><strong>Starter Issues</strong></a> · Browse open <code>help wanted</code> tasks across Blowhorn AI<br>
        <a href="CONTRIBUTING.md"><strong>Contributing</strong></a> · Human review + <code>git commit -s</code> DCO · <a href="CODE_OF_CONDUCT.md">Code of Conduct</a><br>
        <a href="SECURITY.md"><strong>Security</strong></a> · Private reporting (<code>security@blowhorn.ai</code>) · <a href="https://blowhorn.ai/docs/">Blowhorn Docs</a>
      </td>
    </tr>
    <tr>
      <td align="center" width="76">
        <a href="https://slack.layer5.io"><img src=".github/readme/images/slack-mark.svg" width="40" height="40" alt="Layer5 Slack"></a>
      </td>
      <td>
        <a href="https://slack.layer5.io"><strong>Join Layer5 Slack</strong></a> · Ask setup questions and connect with maintainers
      </td>
    </tr>
  </table>
</div>
<!-- template-community:end -->

<!-- template-stargazers:start -->
<div align="center">
  <h3>Stargazers</h3>
  <p><i>If you like this project, please <a href="https://github.com/blowhorn-ai/repo-template/stargazers">★</a> star this repository to show your support!</i></p>
</div>
<!-- template-stargazers:end -->

<div align="center">

Licensed under [Apache-2.0](LICENSE). Replace the logos in [`.github/readme/images/`](.github/readme/images/) and community links when adapting outside Blowhorn AI.

</div>
