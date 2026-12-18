# Getting Started Guide

This guide is for developers creating a **new repository** from `blowhorn-ai/repo-template`.

> Maintaining `repo-template` itself or porting updates to an existing project? See the [Setup & Maintenance Guide](setup.md).

## Step 1: Create, Initialize, and Verify Your Repository

1. On GitHub, select **[Use this template](https://github.com/blowhorn-ai/repo-template/generate)** to create a new repository (GitHub copies the default branch only).
2. Clone your repository locally and record the source `repo-template` commit SHA in your initial launch pull request so future selective upgrades know your starting baseline.
3. Run the stdlib-only initializer [`scripts/init.py`](../scripts/init.py) (preview first, then apply) to configure repository URLs, default branch triggers, branding, optional workflows, and validation mode without extra Python dependencies:

   ```bash
   # Preview planned edits and deletions
   python3 scripts/init.py --dry-run

   # Run interactively (infers owner/repo and default branch from git)
   python3 scripts/init.py
   ```

   Or run non-interactively with explicit options (for example, adapting outside Blowhorn AI while pruning unused workflows and switching validation to `--mode generated`):

   ```bash
   python3 scripts/init.py \
     --owner-repo "<owner>/<repo>" \
     --default-branch main \
     --project-name "<Project Name>" \
     --description "<Short project description>" \
     --external-brand \
     --security-email security@example.org \
     --support-url https://example.org/support \
     --drop-workflows slack,multi-platform \
     --retire-template-tests \
     --non-interactive
   ```

   `scripts/init.py` refuses to modify `blowhorn-ai/repo-template` without `--force`, writes files atomically with full rollback on error, and unlinks references to dropped workflows across documentation.

4. Verify your checkout locally:
   - Before retiring template tests, run the [baseline checks](../README.md#local-verification) (`make check`, which runs `scripts/validate.py` in `--mode template` plus `tests/test_validation.py`).
   - After initializing and retiring template-only tests, run `make validate-generated` (or `python3 scripts/validate.py --mode generated`) to verify YAML schemas, workflow security, issue forms, agent skills, Markdown links, and zero stale `blowhorn-ai/repo-template` config references.

## Step 2: File Disposition Reference

Use this table to decide what to keep as-is, customize for your project, enable selectively, or retire once your own CI is running:

| File or Directory | Action | Notes |
| --- | --- | --- |
| `LICENSE`, `CODE_OF_CONDUCT.md` | **Keep** | Confirm license compatibility and conduct email (`community@blowhorn.ai`, or replace outside Blowhorn AI) with maintainers. |
| `.editorconfig`, `.github/dependabot.yml` | **Keep** | Preserve editor defaults and weekly grouped Dependabot updates with cooldowns. |
| `.github/ISSUE_TEMPLATE/*.yml`, `.github/PULL_REQUEST_TEMPLATE.md` | **Keep or adapt** | Update `config.yml` links (`scripts/init.py` handles this automatically) and adapt form fields as your project grows. |
| `README.md`, `AGENTS.md`, `CONTRIBUTING.md`, `.gitignore` | **Customize** | Replace template overview with project docs, build/test commands, support contacts, and language ignores (retain `.env*`). |
| `SECURITY.md`, `.github/ISSUE_TEMPLATE/config.yml` | **Customize** | Confirm `security@blowhorn.ai`, `support@blowhorn.ai`, 48-hour SLA (or replace outside Blowhorn AI), and your repository's HTTPS `contact_links`. |
| `.github/readme/images/` | **Keep or replace** | Retain Blowhorn SVGs for Blowhorn AI projects; strip or replace branding assets and community links outside Blowhorn AI (`--external-brand`). |
| `.github/labeler.yml`, `.github/release-drafter.yml`, `.github/workflows/ci.yml` | **Customize** | Adapt path globs, release categories, and real language build/lint/test steps. |
| `.claude/settings.json`, `.claude/hooks/no-ai-attribution.sh` | **Keep** | Blocks AI attribution (co-author trailers, "generated with" footers, session links) in commits, pull requests, issues, and comments in every Claude Code session, local and cloud; files are not checked. Add project settings alongside the `attribution` keys and the PreToolUse hook rather than replacing them. |
| `.agents/skills/` | **Keep or adapt** | Tailor examples to your stack and conventions while preserving workflow and review boundaries. |
| `dependency-review` workflow | **Public default / private opt-in** | Runs automatically on public repositories; private repos opt in via `ENABLE_DEPENDENCY_REVIEW=true` (see [Workflow Policy](workflow-policy.md)). |
| Optional workflows (`labeler`, `label-commenter`, `release-drafter`, `codeql-analysis`, `slack`, `multi-platform`) | **Enable or drop** | Gated off by default on generated repos until opted in (`ENABLE_*=true`, secrets, or manual dispatch), or remove unneeded ones via `--drop-workflows`. |
| `.github/workflows/template-validation.yml`, `scripts/validate.py`, `scripts/init.py`, `tests/test_validation.py`, `requirements-dev.txt`, `Makefile` | **Switch mode or retire** | Switch to `--mode generated` via `scripts/init.py --retire-template-tests`, or retire completely once your project CI covers these checks. |

## Step 3: Customize Remaining Identity, Commands, and CI

Even after running `scripts/init.py`, check and tailor these project-specific items:

1. **Check for any remaining template references**: Run the search below and update any remaining template URLs, repository slugs, or contacts:
   ```bash
   git grep -nE 'blowhorn-ai|blowhorn\.ai|repo-template|slack\.layer5'
   ```
   - Outside Blowhorn AI, delete or replace the unused assets in [`.github/readme/images/`](../.github/readme/images/) (originally sourced from [`blowhorn-site`](https://github.com/blowhorn-ai/blowhorn-site/tree/1ba452c70b980695d10a0dddfc8a213bb318b095/static/assets/brand/logo)).
2. **Update project docs and AI instructions**:
   - Expand [`README.md`](../README.md) with your project architecture, installation, and usage documentation.
   - Update [`AGENTS.md`](../AGENTS.md) with your repository map and real lint, test, and build commands (keep [`CLAUDE.md`](../CLAUDE.md) as `@AGENTS.md` if you use Claude Code).
   - Review [`SECURITY.md`](../SECURITY.md), [`CODE_OF_CONDUCT.md`](../CODE_OF_CONDUCT.md), and [`CONTRIBUTING.md`](../CONTRIBUTING.md) contacts, and update [Documentation requirements](../CONTRIBUTING.md#documentation-requirements) if your contributor or user docs live in another directory or repository.
3. **Configure language CI and default branch triggers**:
   - Update [`Makefile`](../Makefile) and [`.github/workflows/ci.yml`](../.github/workflows/ci.yml) with your project's build, lint, and test steps.
   - If your default branch is neither `main` nor `master` and you customized workflows manually instead of running `scripts/init.py`, add your default branch to `on.push.branches` in [`ci.yml`](../.github/workflows/ci.yml), [`template-validation.yml`](../.github/workflows/template-validation.yml) (while retained), [`codeql-analysis.yml`](../.github/workflows/codeql-analysis.yml), and [`release-drafter.yml`](../.github/workflows/release-drafter.yml).

## Step 4: Enable Optional Workflows and Verify Labels

1. **Verify repository labels before enabling triage or release drafts**:
   Run the read-only check in [Verifying Labels Read-Only](templates-and-labels.md#3-verifying-labels-read-only-in-new-repositories) before setting `ENABLE_TRIAGE=true` or `ENABLE_RELEASE_DRAFTS=true` so `actions/labeler` does not auto-create unstyled labels.
2. **Configure CodeQL language matrix**:
   Update `strategy.matrix.language` and `build-mode` in [`.github/workflows/codeql-analysis.yml`](../.github/workflows/codeql-analysis.yml) before enabling `ENABLE_CODEQL=true`, or delete that workflow (`--drop-workflows codeql-analysis`) if you enable GitHub Default Setup.
3. **Review Dependency Review and optional Slack / container workflows**:
   See [Workflow Policy](workflow-policy.md) for `ENABLE_DEPENDENCY_REVIEW`, `SLACK_CHANNEL`, `SLACK_BOT_TOKEN`, and container publishing safeguards.

## Step 5: Keep Generic Validation or Retire Validation Completely

Because [`scripts/validate.py`](../scripts/validate.py) separates `--mode template` from `--mode generated`:

- **Keep generic static checks (recommended)**: Run `python3 scripts/init.py --retire-template-tests` (or switch [`Makefile`](../Makefile)'s `validate` target and [`template-validation.yml`](../.github/workflows/template-validation.yml) to `python3 scripts/validate.py --mode generated`, guard `make test` when `tests/` is absent, and delete `tests/test_validation.py`). Your repository keeps YAML, workflow security, issue-form, skill, and Markdown link validation without enforcing template-only branding or file-list assertions.
- **Retire validation completely**: Once your project's own tests and CI cover these checks, remove [`.github/workflows/template-validation.yml`](../.github/workflows/template-validation.yml), [`scripts/validate.py`](../scripts/validate.py), [`scripts/init.py`](../scripts/init.py), `tests/test_validation.py`, and [`requirements-dev.txt`](../requirements-dev.txt) (unless tracking other Python `pip` dependencies), plus the `pip` block in [`.github/dependabot.yml`](../.github/dependabot.yml) and `"requirements-dev.txt"` in [`.github/labeler.yml`](../.github/labeler.yml). Update [`Makefile`](../Makefile), [`README.md`](../README.md), [`CONTRIBUTING.md`](../CONTRIBUTING.md), [`AGENTS.md`](../AGENTS.md), [`.agents/skills/`](../.agents/skills/), and `docs/` (`docs/getting-started.md`, `docs/setup.md`, `docs/workflow-policy.md`) so no commands or anchors point to `#local-verification`, `#local-checks`, or retired scripts.

## Step 6: Verify Your First PR and Harden Branch Protection

1. Open a draft pull request from a fork to verify PR template prompts, required doc checks, and your CI test suite. Deliberately fail one test once, confirm CI blocks it, and revert the failure.
2. Confirm fork pull requests cannot publish artifacts or access repository secrets, and test any enabled triage workflows on a documentation change.
3. Configure branch protection on your default branch:
   - Require pull requests and at least one independent approval.
   - Require only status checks that always run (never require optional or conditionally skipped jobs).
   - Restrict force pushes and branch deletion; if enabling GitHub Merge Queue, add and verify `merge_group` triggers first.
4. Add `.github/CODEOWNERS` only after verifying listed teams or maintainers have repository write access, covering `.github/workflows/`, `AGENTS.md`, `SECURITY.md`, and release configuration.
5. Note that DCO sign-off (`git commit -s`) is documented as contributor policy in [`CONTRIBUTING.md`](../CONTRIBUTING.md); install a DCO check app separately if automated enforcement is desired.
