# GitHub Actions Workflow Policy & Architecture

This document establishes the official workflow architecture, security standards, and configuration policies for repositories across the Blowhorn AI organization.

---

## 1. Universal vs. Optional vs. Excluded Workflows

Workflows are classified into three distinct categories:

```
┌────────────────────────────────────────────────────────────────────────┐
│                          Workflow Taxonomy                             │
├──────────────────────────┬──────────────────────────┬──────────────────┤
│        Universal         │         Optional         │     Excluded     │
│   (Always active)        │   (Project-specific)     │ (Domain-specific)│
├──────────────────────────┼──────────────────────────┼──────────────────┤
│ • ci.yml                 │ • slack.yml              │ • Meshery custom │
│ • labeler.yml            │ • multi-platform.yml     │ • Tells deploy   │
│ • label-commenter.yml    │ • codeql-analysis.yml    │ • npm publish    │
│ • release-drafter.yml    │                          │                  │
└──────────────────────────┴──────────────────────────┴──────────────────┘
```

### A. Universal Workflows
Included and enabled in every repository created from this template:
1. **`ci.yml`**: Baseline verification gate triggered on `push` and `pull_request` targeting `main` or `master`, plus `workflow_dispatch`. Projects add language setup, dependency installation, linting, and tests to the `verify` job.
2. **`labeler.yml`**: Applies `area/*` and `component/*` labels to pull requests via `actions/labeler@v5` using `.github/labeler.yml`; triggered on `pull_request_target` (`opened`, `synchronize`, `reopened`, `ready_for_review`).
3. **`label-commenter.yml`**: Posts onboarding and triage comments on issues via `peaceiris/actions-label-commenter@v1.10.0` using `.github/label-commenter-config.yml` (configured for `help wanted`, `good first issue`, and `status/in-progress`); triggered on `issues` (`labeled`).
4. **`release-drafter.yml`**: Categorizes release notes via `release-drafter/release-drafter@v6` and `release-drafter.yml` (inside `.github/`); triggered on `push` (`main`, `master`) and `workflow_dispatch`.

### B. Optional & Configurable Workflows
Configured based on specific project needs and technology stack:
1. **`slack.yml`**: Sends distinct Slack notifications via `chat.postMessage` when an issue is opened (`issues: opened`), an issue is labeled (`issues: labeled`), or the repository receives a new star (`watch: started`). Checks for `secrets.SLACK_BOT_TOKEN` first and skips notifications cleanly with a log message if it is unavailable. Target channel is configurable via `vars.SLACK_CHANNEL` (defaults to `general`).
2. **`multi-platform.yml`**: Manual-dispatch (`workflow_dispatch`) multi-architecture container image build (`linux/amd64`, `linux/arm64` by default) using QEMU and Docker Buildx. Accepts inputs for `registry` (default `ghcr.io`), `image` (default `ghcr.io/blowhorn-ai/repo-template`), `tag` (default `latest`), `platforms`, and `push` (default `false`). Publishing is disabled by default; when `push` is set to `true`, `docker/login-action@v3` authenticates using `github.actor` and `secrets.GITHUB_TOKEN` (no separate registry token is configured).
3. **`codeql-analysis.yml`**: Generic optional Static Application Security Testing (SAST) starter workflow (`CodeQL Analysis (Optional)`) using GitHub CodeQL (`github/codeql-action/*@v3`). Triggered on `push` and `pull_request` targeting `main` or `master`, weekly `schedule` (`0 6 * * 1`), and `workflow_dispatch`. Configured as `python` for `blowhorn-ai/repo-template`'s validation scripts/tests (while `upstream/` keeps a `javascript-typescript` starter matrix; adopting repositories customize the matrix for their codebase: `c-cpp`, `csharp`, `go`, `java-kotlin`, `javascript-typescript`, `python`, `ruby`, `swift`), and skips SARIF upload on external fork PRs (`upload: never`) where tokens have read-only `security-events`.

### C. Repository Maintenance & Excluded Workflows
- **Template Repository Self-Validation (`template-validation.yml`)**: Root-only workflow (not included in `upstream/`) that runs `scripts/validate.py`, `scripts/sync-labels.sh --dry-run`, and `tests/test_validation.py` on pushes and pull requests to `main`/`master` in `blowhorn-ai/repo-template`.
- **Intentionally Excluded Workflows**: These organization- or project-specific workflows from Layer5, Meshery, or Tells are **excluded** from this template baseline:
  - **Tells-Specific Workflows**:
    - `deploy.yml`: Cloudflare Workers deployment tightly coupled to Tells edge endpoints and Cloudflare API credentials.
    - `publish-blowhorn-tells.yml`: npm trusted publishing for the `@blowhorn/tells` package.
  - **Meshery-Specific Workflows**:
    - Customized Meshery CodeQL configuration: Excluded in favor of the generic optional `.github/workflows/codeql-analysis.yml` starter workflow included above.
    - `mesheryctl-ci.yml`, `build-and-release-ctl.yml`: Meshery command-line CLI packaging (Homebrew, Scoop).
    - `helm-chart-releaser.yml`: Kubernetes Helm chart releases.
    - `build-ui-and-server.yml`: Monolithic Meshery UI/Server compilation.
    - `model-generator.yml`, `integrations-updater.yml`: Meshery cloud models and meshsync integrations catalog.
    - `preview-site.yml`, `redocly.yml`, `graphql.yml`: Meshery documentation portals and GraphQL schema generators.

---

## 2. Configuration, Triggers & Secrets Management

| Workflow | Triggers | Required / Optional Secrets, Variables & Inputs | Permissions Declared | Actual Failure & Skip Behavior |
| :--- | :--- | :--- | :--- | :--- |
| `ci.yml` | `pull_request` (`main`, `master`), `push` (`main`, `master`), `workflow_dispatch` | None | `contents: read` | Runs baseline verification step; fails only if configured build/test steps fail |
| `labeler.yml` | `pull_request_target` (`opened`, `synchronize`, `reopened`, `ready_for_review`) | `GITHUB_TOKEN` (auto) | `contents: read`, `pull-requests: write` | Fails if `.github/labeler.yml` is invalid or token lacks write permissions |
| `label-commenter.yml` | `issues` (`labeled`) | `GITHUB_TOKEN` (auto) | `issues: write`, `contents: read` | Fails if config is invalid or token lacks issue write permissions |
| `release-drafter.yml` | `push` (`main`, `master`), `workflow_dispatch` | `GITHUB_TOKEN` (auto) | `contents: write`, `pull-requests: read` | Runs `release-drafter/release-drafter@v6` with `.github/release-drafter.yml`; fails on invalid config or insufficient token permissions |
| `slack.yml` | `issues` (`opened`, `labeled`), `watch` (`started`) | Secret: `SLACK_BOT_TOKEN` (optional); Var: `vars.SLACK_CHANNEL` (defaults to `general`) | `contents: read`, `issues: read` | **Graceful skip**: logs notice and exits 0 if `SLACK_BOT_TOKEN` is unset; logs warning without failing job if Slack API returns an error |
| `multi-platform.yml` | `workflow_dispatch` | Secret: `GITHUB_TOKEN` (auto, used only when `push: true`); Inputs: `registry`, `image`, `tag`, `platforms`, `push` (`false` default) | `contents: read`, `packages: write` | Skips registry login and publishing when `push: false`; when `push: true`, logs in with `GITHUB_TOKEN` and fails if auth or push is rejected |
| `codeql-analysis.yml` | `push` (`main`, `master`), `pull_request` (`main`, `master`), `schedule` (`0 6 * * 1`), `workflow_dispatch` | None (uses default token; matrix set to `python` at root) | `contents: read`, `security-events: write` | Skips SARIF upload on external fork PRs (`upload: never`); fails if CodeQL init, autobuild, or analysis fails (no credential-based skip check) |
| `template-validation.yml` *(root-only)* | `pull_request` (`main`, `master`), `push` (`main`, `master`), `workflow_dispatch` | None | `contents: read` | Runs `scripts/validate.py`, `scripts/sync-labels.sh --dry-run`, and `tests/test_validation.py`; fails on any static check or test failure |

### Optional Workflow Credential & Execution Behavior
Optional workflows differ in how they handle credentials and defaults rather than sharing a single skip mechanism:
- **`slack.yml`** checks `SLACK_BOT_TOKEN` in a dedicated pre-step (`check_token`) and skips the notification step cleanly when the secret is unset:
  ```bash
  if [ -z "$SLACK_BOT_TOKEN" ]; then
    echo "SLACK_BOT_TOKEN secret is not set; skipping Slack notifications."
    echo "configured=false" >> "$GITHUB_OUTPUT"
  else
    echo "configured=true" >> "$GITHUB_OUTPUT"
  fi
  ```
- **`multi-platform.yml`** gates `docker/login-action@v3` on `if: ${{ inputs.push }}` (with `push` defaulting to `false`) and authenticates using `github.actor` and `secrets.GITHUB_TOKEN`. No separate registry token is supported unless the workflow is customized.
- **`codeql-analysis.yml`** uses the workflow's default GitHub token with `security-events: write` and does not check for optional secrets before running.

---

## 3. Primary Branch Conventions (`main` vs. `master`)

Repositories across Blowhorn and open source projects vary in their primary branch naming (`master` in `blowhorn-ai/repo-template` and Layer5; `main` in many modern repositories).

The branch-triggered template workflows (`ci.yml`, `release-drafter.yml`, `codeql-analysis.yml`, and root `template-validation.yml`) are configured with dual-branch triggers for both `main` and `master`:
```yaml
branches: ["main", "master"]
```
This ensures branch-triggered workflows operate immediately upon repository initialization whether the default branch is `main` or `master`. (Event-driven workflows without branch filters—`labeler.yml`, `label-commenter.yml`, `slack.yml`, and `multi-platform.yml`—operate regardless of primary branch name, and `label-commenter.yml` explicitly checks out `github.event.repository.default_branch`.)

---

## 4. Security & Permissions Policy

1. **Principle of Least Privilege**: Each workflow declares explicit top-level `permissions:`. Never grant `permissions: write-all`.
2. **`pull_request_target` Safety**: Used only where PR write permissions are needed for fork PRs (`labeler.yml`). Workflows triggered by `pull_request_target` must **never** check out and execute untrusted code from fork branches (`labeler.yml` does not run checkout).
3. **Third-Party Action Pinning**: Actions must be pinned to version tags or immutable commit SHAs from verified publishers (`actions/*`, `docker/*`, `github/*`, `peaceiris/*`, `release-drafter/*`).
4. **Credential Isolation**: No secrets, auth tokens, Slack webhook URLs, or internal endpoints may ever be committed directly to workflow files.
