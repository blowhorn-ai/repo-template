# Getting Started Guide

This guide is for developers creating a **new repository** from `blowhorn-ai/repo-template`.

> Maintaining `repo-template` itself or porting updates to an existing project? See the [Setup & Maintenance Guide](setup.md).

## Step 1: Create and Verify Your Baseline Checkout

1. On GitHub, select **[Use this template](https://github.com/blowhorn-ai/repo-template/generate)** to create a new repository (GitHub copies the default branch only).
2. Clone your repository locally and record the source `repo-template` commit SHA in your initial launch pull request so future selective upgrades know your starting baseline.
3. Run the [baseline checks](../README.md#verify-the-template) immediately before making changes:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements-dev.txt
make check
```

## Step 2: File Disposition Reference

Use this table to decide what to keep as-is, customize for your project, enable selectively, or retire once your own CI is running:

| File or Directory | Action | Notes |
| --- | --- | --- |
| `LICENSE`, `CODE_OF_CONDUCT.md` | **Keep** | Confirm license compatibility and conduct email (`community@blowhorn.ai`) with project maintainers. |
| `.editorconfig`, `.github/dependabot.yml` | **Keep** | Preserve editor defaults and weekly Dependabot updates. |
| `.github/ISSUE_TEMPLATE/*.yml`, `.github/PULL_REQUEST_TEMPLATE.md` | **Keep or adapt** | Update `config.yml` links and adapt form fields or component forms as your project grows. |
| `README.md`, `AGENTS.md`, `CONTRIBUTING.md`, `.gitignore` | **Customize** | Replace template overview with project docs, build/test commands, support contacts, and language ignores (retain `.env*`). |
| `SECURITY.md`, `.github/ISSUE_TEMPLATE/config.yml` | **Customize** | Confirm `security@blowhorn.ai`, `support@blowhorn.ai`, 48-hour SLA, and your repository's HTTPS `contact_links`. |
| `.github/readme/images/` | **Keep or replace** | Retain Blowhorn SVGs for Blowhorn AI projects; replace branding assets and community links outside Blowhorn AI. |
| `.github/labeler.yml`, `.github/release-drafter.yml`, `.github/workflows/ci.yml` | **Customize** | Adapt path globs, release categories, and real language build/lint/test steps. |
| `.agents/skills/` | **Keep or adapt** | Tailor examples to your stack and conventions while preserving workflow and review boundaries. |
| Optional workflows (`labeler`, `label-commenter`, `release-drafter`, `codeql-analysis`, `slack`, `multi-platform`) | **Enable as needed** | Gated off by default on generated repos until explicitly enabled (`ENABLE_*=true`, secrets, or manual dispatch; see [Workflow Policy](workflow-policy.md)). |
| `.github/workflows/template-validation.yml`, `scripts/validate.py`, `tests/test_validation.py`, `requirements-dev.txt`, `Makefile` | **Customize or retire** | Protects `repo-template` defaults (`EXPECTED_*`, `CLAUDE.md`, README SVGs); replace or retire cleanly once your project CI is ready. |

## Step 3: Customize Identity, Commands, and Branding

1. **Search and replace template references**: Run the search below and update template-specific URLs, repository slugs, and contacts:
   ```bash
   git grep -nE 'blowhorn-ai|blowhorn\.ai|repo-template|slack\.layer5'
   ```
   - Outside Blowhorn AI, replace the assets in [`.github/readme/images/`](../.github/readme/images/) (originally sourced from [`blowhorn-site`](https://github.com/blowhorn-ai/blowhorn-site/tree/1ba452c70b980695d10a0dddfc8a213bb318b095/static/assets/brand/logo)) and community links.
   - In [`.github/ISSUE_TEMPLATE/config.yml`](../.github/ISSUE_TEMPLATE/config.yml), update the security policy URL from `blowhorn-ai/repo-template` to your repository's `security/policy` URL.
2. **Update project docs and AI instructions**:
   - Replace [`README.md`](../README.md) with your project overview, architecture, and setup commands.
   - Update [`AGENTS.md`](../AGENTS.md) with your repository map and real lint, test, and build commands (keep [`CLAUDE.md`](../CLAUDE.md) as `@AGENTS.md` if you use Claude Code).
   - Review [`SECURITY.md`](../SECURITY.md), [`CODE_OF_CONDUCT.md`](../CODE_OF_CONDUCT.md), and [`CONTRIBUTING.md`](../CONTRIBUTING.md) contacts.
3. **Configure language CI and default branch triggers**:
   - Update [`Makefile`](../Makefile) and [`.github/workflows/ci.yml`](../.github/workflows/ci.yml) with your project's build, lint, and test commands.
   - If your default branch is neither `main` nor `master`, add it to `on.push.branches` in [`ci.yml`](../.github/workflows/ci.yml), [`template-validation.yml`](../.github/workflows/template-validation.yml) (while retained), [`codeql-analysis.yml`](../.github/workflows/codeql-analysis.yml), and [`release-drafter.yml`](../.github/workflows/release-drafter.yml).

## Step 4: Enable Optional Workflows and Verify Labels

1. **Verify repository labels before enabling triage or release drafts**:
   Run the read-only check in [Verifying Labels Read-Only](templates-and-labels.md#3-verifying-labels-read-only-in-new-repositories) before setting `ENABLE_TRIAGE=true` or `ENABLE_RELEASE_DRAFTS=true` so `actions/labeler` does not auto-create unstyled labels.
2. **Configure CodeQL language matrix**:
   Update `strategy.matrix.language` and `build-mode` in [`.github/workflows/codeql-analysis.yml`](../.github/workflows/codeql-analysis.yml) before enabling `ENABLE_CODEQL=true`, or delete that workflow if you enable GitHub Default Setup.
3. **Configure optional Slack or container publishing**:
   See [Optional and Template-Aware Integrations](workflow-policy.md#3-optional-and-template-aware-integrations) for `SLACK_CHANNEL`, `SLACK_BOT_TOKEN`, and container publishing safeguards.

## Step 5: Retire Template-Only Validation Safely

Because [`scripts/validate.py`](../scripts/validate.py) enforces `[Template convention]` rules (expected starter workflows, issue forms, starter skills, `CLAUDE.md`, and Blowhorn README SVG branding) alongside `[GitHub schema]` checks, retire template-only files together once your project's own test suite and CI are active:

- Remove [`.github/workflows/template-validation.yml`](../.github/workflows/template-validation.yml), [`scripts/validate.py`](../scripts/validate.py), [`tests/test_validation.py`](../tests/test_validation.py), and [`requirements-dev.txt`](../requirements-dev.txt) (unless your project tracks Python dependencies there).
- Remove the `pip` ecosystem block in [`.github/dependabot.yml`](../.github/dependabot.yml) and `"requirements-dev.txt"` in [`.github/labeler.yml`](../.github/labeler.yml) if `requirements-dev.txt` was removed.
- Update [`Makefile`](../Makefile), [`README.md`](../README.md), [`CONTRIBUTING.md`](../CONTRIBUTING.md), [`AGENTS.md`](../AGENTS.md), [`.agents/skills/`](../.agents/skills/), and `docs/` so no commands or links reference retired template scripts or `#verify-the-template`.

## Step 6: Verify Your First PR and Harden Branch Protection

1. Open a draft pull request from a fork to verify PR template prompts, required doc checks, and your CI test suite. Deliberately fail one test once, confirm CI blocks it, and revert the failure.
2. Confirm fork pull requests cannot publish artifacts or access repository secrets, and test any enabled triage workflows on a documentation change.
3. Configure branch protection on your default branch:
   - Require pull requests and at least one independent approval.
   - Require only status checks that always run (never require optional or conditionally skipped jobs).
   - Restrict force pushes and branch deletion; if enabling GitHub Merge Queue, add and verify `merge_group` triggers first.
4. Add `.github/CODEOWNERS` only after verifying listed teams or maintainers have repository write access, covering `.github/workflows/`, `AGENTS.md`, `SECURITY.md`, and release configuration.
5. Note that DCO sign-off (`git commit -s`) is documented as contributor policy in [`CONTRIBUTING.md`](../CONTRIBUTING.md); install a DCO check app separately if automated enforcement is desired.
