# Contributing to Blowhorn AI

Thank you for contributing. All participants are expected to follow our [Code of Conduct](CODE_OF_CONDUCT.md).

> Starting a **new repository** from this template? See the [Getting Started Guide](docs/getting-started.md) instead of opening template pull requests against `repo-template`.

## Getting Started

1. **Find an issue**: Browse open issues in the repository and look for unassigned tasks labeled `good first issue` or `help wanted`.
2. **Coordinate first**: Comment on the issue to confirm it is free and outline your approach before starting work.
3. **Fork and clone**: Fork the repository on GitHub and clone your fork locally.
4. **Configure upstream**: Add the official repository as `upstream` and fetch its default branch so you branch from current history:
   ```bash
   git remote add upstream <upstream-repository-url>
   git fetch upstream
   ```
5. **Create a feature branch**: Branch from the upstream default branch using a descriptive prefix (`feat/`, `fix/`, `docs/`, or `chore/`):
   ```bash
   git switch -c feat/short-description upstream/<default-branch>
   ```
6. **Install dependencies**: Follow [Local Verification](README.md#local-verification) in the README before making changes.

## Local checks

Run the full verification target from the repository root:

```bash
make check
```

Or run the checks directly without Make:

```bash
python3 scripts/validate.py
python3 -m unittest discover -s tests -v
```

Before committing, inspect whitespace and formatting with `git diff --check` and `git diff --cached --check`. When changing GitHub Actions workflows, follow the [Workflow Policy](docs/workflow-policy.md) and run `actionlint .github/workflows/*.yml` if installed locally. For documentation or template maintenance standards, see [Setup & Maintenance](docs/setup.md) and [Issue Templates and Labels](docs/templates-and-labels.md).

## Commits and DCO Sign-Off

- Keep commits focused on a single logical change and write clear commit messages explaining what changed and why.
- Blowhorn AI uses the [Developer Certificate of Origin (DCO)](https://developercertificate.org/). Sign off every commit with `-s` (`--signoff`):

```bash
git commit -s -m "feat(docs): clarify contributor workflow"
```

This appends `Signed-off-by: Your Name <your.email@example.com>`, certifying that you wrote or have the right to submit the contribution under the repository license. Never sign off on someone else's behalf.

## Documentation requirements

Every pull request that introduces a functional change must update both contributor-facing and user-facing documentation so each accurately reflects the change:

- **Contributor-facing (internal) documentation:** Implementation details, architecture, configuration, maintenance, or development implications.
- **User-facing (external) documentation:** Behavior, usage, configuration, examples, or migration notes.

For example, adding a CLI flag requires contributor-facing notes on how it works or is configured and user-facing documentation showing how to use it. Unrelated `README.md` edits or updating docs for only one group do not satisfy this requirement.

Pull requests limited entirely to website, documentation, or CI changes (including combinations of those three with no functional change) are exempt. Mixed pull requests that include any functional change must update both.

When documentation lives in another repository, link the corresponding documentation PR or commit in the pull request. A tracking issue alone does not substitute for an actual documentation update.

## Pull Requests and Review

1. Push your feature branch to your fork (`origin`), never directly to `upstream`.
2. Open a pull request against the upstream default branch, satisfy [Documentation requirements](#documentation-requirements), and complete all sections of the [pull request template](.github/PULL_REQUEST_TEMPLATE.md).
3. Include the exact commands you ran, the results you observed, and any checks you could not run (such as hosted-only GitHub Actions behavior).
4. Respond to review feedback with focused, signed-off commits and re-run `make check` after updates.

## AI-Assisted Contributions

- Follow the repository instructions in [`AGENTS.md`](AGENTS.md) and matching skills in [`.agents/skills/`](.agents/skills/) (see [`CLAUDE.md`](CLAUDE.md) for Claude Code import).
- Treat AI-assisted changes with the same rigor as manual edits: review the full diff yourself and run every cited check locally.
- Disclose material AI assistance and any verification limits in your pull request description, in your own words.
- Never add AI attribution: no AI co-author or sign-off trailers, "generated with" footers, or session links in commits, pull requests, issues, or comments, and no AI identity as commit author. Claude Code sessions enforce this through [`.claude/settings.json`](.claude/settings.json) and [`.claude/hooks/no-ai-attribution.sh`](.claude/hooks/no-ai-attribution.sh).
- Never paste credentials, tokens, private reports, or confidential logs into prompts, issues, or pull requests.

## Security and Contact

- **Security vulnerabilities**: Report privately via [`SECURITY.md`](SECURITY.md) (`security@blowhorn.ai`). Never disclose vulnerabilities in public issues or pull requests.
- **General support**: Contact [support@blowhorn.ai](mailto:support@blowhorn.ai) or ask setup questions in [Layer5 Slack](https://slack.layer5.io).
