<div align="center">
  <a href="https://blowhorn.ai/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset=".github/readme/images/blowhorn-lockup-horizontal-on-dark.svg">
      <img src=".github/readme/images/blowhorn-lockup-horizontal.svg" width="320" alt="Blowhorn AI">
    </picture>
  </a>

  <h1>Repository Template</h1>

  <p>A shared starting point for Blowhorn AI projects, with GitHub workflows, contributor guidelines, and AI coding agent support.</p>

  <p>
    <a href="#getting-started">Getting Started</a> &middot;
    <a href="docs/setup.md">Setup Guide</a> &middot;
    <a href="docs/workflow-policy.md">Workflow Policy</a> &middot;
    <a href="CONTRIBUTING.md">Contributing</a> &middot;
    <a href="SECURITY.md">Security</a>
  </p>
</div>

## About This Template

This repository provides a consistent foundation of workflows, templates, and governance policies for Blowhorn AI projects. Use it to launch a new repository with shared defaults, or replace its branding and contact details when adapting it outside Blowhorn.

## Getting Started

1. On GitHub, select **Use this template** and create a new repository (default branch only).
2. Clone the new repository.
3. Run the verification check below before making changes.
4. Run `python3 scripts/init.py --dry-run` followed by `python3 scripts/init.py` (see the [setup guide](docs/setup.md#launch-checklist) for all options, or configure manually) to update repository URLs, default branch triggers, CI defaults, and branding.

### Verify the template

Requires Python 3 (CI runs on 3.11) and Make, with no GitHub credentials needed:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements-dev.txt
make check
```

See [Local checks](CONTRIBUTING.md#local-checks) to run the checks without Make.

## What's Included

| Component | Purpose |
| --- | --- |
| [GitHub Actions](.github/workflows/) | CI, validation, and optional automation |
| [Issue and PR Templates](.github/ISSUE_TEMPLATE/) | Consistent reporting and reviews |
| [AI Coding Agents](AGENTS.md) | Shared instructions and reusable skills |
| [Developer Tooling](Makefile) | Local setup, initialization, and verification |
| [Governance](CONTRIBUTING.md) | Contribution and community guidelines |
| [Security](SECURITY.md) | Vulnerability reporting and security guidance |
| [Dependency Updates](.github/dependabot.yml) | Automated dependency updates |

## AI Coding Agents

- [`AGENTS.md`](AGENTS.md): Canonical instructions, repository scope, and verification standards.
- [`CLAUDE.md`](CLAUDE.md): Imports `@AGENTS.md` for Claude Code without duplicating guidance.
- [`.agents/skills/`](.agents/skills/): Task-specific instructions loaded before matching work.

Human review and commit sign-off are required for all agent-assisted changes. Update [`AGENTS.md`](AGENTS.md) with your project's commands after generating a new repository.

## Join the Community

<p>
  <a href="https://slack.layer5.io"><img src=".github/readme/images/slack-mark.svg" width="24" height="24" align="absmiddle" alt="Slack"></a>
  &nbsp;<a href="https://slack.layer5.io"><strong>Join Layer5 Slack</strong></a> to ask setup questions and connect with Blowhorn contributors.
</p>

- [Contributing](CONTRIBUTING.md)
- [Code of Conduct](CODE_OF_CONDUCT.md)
- [Security](SECURITY.md)
- [Blowhorn Documentation](https://blowhorn.ai/docs/)

## Maintaining This Template

Update source files, documentation, and tests together, then run `make check` before opening a pull request. Existing projects can follow the [upgrade guide](docs/setup.md#review-template-updates) to port selected changes.

## License

Licensed under the [Apache License 2.0](LICENSE). Replace the Blowhorn logos in [`.github/readme/images/`](.github/readme/images/) and community links if adapting this template outside Blowhorn AI.
