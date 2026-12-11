# Workflow Architecture, Policy, and Security

All GitHub Actions workflows live in [`.github/workflows/`](../.github/workflows/). A newly generated repository passes its baseline checks without custom secrets or repository variables, while keeping continuous automation active on `blowhorn-ai/repo-template`.

> Setting up a newly generated repository? See [Getting Started](getting-started.md) for initial customization and [Issue Templates and Labels](templates-and-labels.md) before enabling triage or release drafts.

## 1. Architecture and Scope

- **Self-contained workflows**: GitHub's **Use this template** copies tracked files on the default branch. Workflows stay self-contained in `.github/workflows/` rather than calling external `workflow_call` workflows so new repositories operate without cross-repo coupling until shared contracts are standardized.
- **Portable defaults**: Standard automation (`ci`, `dependency-review`, `labeler`, `label-commenter`, `release-drafter`, `multi-platform`, optional `codeql-analysis`, and Dependabot) uses SHA-pinned Node 24 actions, `@AGENTS.md` (instead of symlinks), a built-in `gh` script for `label-commenter.yml`, split dry-run/publish container jobs, and `push:` triggers scoped to `["main", "master"]`.
- **Custom default branches and merge queues**: Unfiltered `pull_request` triggers prevent stuck PR checks on any base branch. Repositories whose default branch is neither `main` nor `master` must add that branch to `on.push.branches` in `ci.yml`, `template-validation.yml`, `codeql-analysis.yml`, and `release-drafter.yml` (or run `python3 scripts/init.py --default-branch <branch>`). Add `merge_group` triggers only when enabling GitHub Merge Queue.
- **Excluded project-specific workflows**: Application deployments (`deploy.yml`, `publish-blowhorn-tells.yml`), language/CLI release pipelines, Helm chart releasers, and Meshery-specific generators belong in their owning repositories rather than this template.

## 2. Default Workflows

| Workflow / Config | Triggers & Concurrency | Permissions & Timeout | Behavior |
| --- | --- | --- | --- |
| [`ci.yml`](../.github/workflows/ci.yml) | `pull_request`, `push` (`main`, `master`), `workflow_dispatch`; cancels stale same-PR runs | Top: `contents: read`; `5` min | Checks out with `persist-credentials: false`; fails with `::error file=...::` if `README.md`, `CONTRIBUTING.md`, `SECURITY.md`, or `LICENSE` is missing, empty, or whitespace-only. New projects add build, lint, and test steps here. |
| [`dependency-review.yml`](../.github/workflows/dependency-review.yml) | `pull_request`; cancels stale same-PR runs | Top: `contents: read`; `10` min | Runs automatically on public repositories (or private repositories with `ENABLE_DEPENDENCY_REVIEW=true` and Dependency Graph enabled; opt out with `'false'`). Checks out with `persist-credentials: false` and runs `actions/dependency-review-action@v5.0.1` to block PRs introducing vulnerable dependencies. |
| [`template-validation.yml`](../.github/workflows/template-validation.yml) *(template / generic)* | `pull_request`, `push` (`main`, `master`), `workflow_dispatch`; cancels stale same-PR runs | Top: `contents: read`; `10` min | Installs Python `3.11` and [`requirements-dev.txt`](../requirements-dev.txt), runs `make check` on `is_template == true` or `python3 scripts/validate.py --mode generated` on generated repos, and runs checksum-verified `actionlint` `v1.7.12` across `.github/workflows/*.yml`. Switch permanently to `--mode generated` via `scripts/init.py --retire-template-tests` or retire via [Getting Started](getting-started.md#step-5-keep-generic-validation-or-retire-validation-completely). |
| [`dependabot.yml`](../.github/dependabot.yml) | Weekly schedule (`github-actions` grouped, `pip` for `requirements-dev.txt`; minor/patch grouped with `7`-day `cooldown`; open PR limit `5` each) | Managed by Dependabot | Updates SHA-pinned actions and `PyYAML`. Review permissions, inputs, and runtime changes before merging (Dependabot commits do not carry DCO `Signed-off-by` lines). Enable Dependabot alerts and security updates separately under `Settings → Code security`. |

## 3. Optional and Template-Aware Integrations

To avoid unwanted label creation or scanning failures on newly generated repositories while keeping `blowhorn-ai/repo-template` covered without manual variables, template-aware integrations (`labeler`, `label-commenter`, `release-drafter`, and `codeql-analysis`) check `github.event.repository.is_template == true` alongside explicit repository variables (`Settings → Secrets and variables → Actions`):

```mermaid
flowchart TD
  A["Template-Aware Workflow Event"] --> B{"is_template == true?"}
  B -- Yes --> C["Runs by default (opt out: ENABLE_* = 'false')"]
  B -- No --> D{"Explicit opt-in configured?"}
  D -- "ENABLE_* = 'true' or workflow_dispatch" --> E["Enabled integration runs"]
  D -- No --> F["Skipped cleanly; baseline ci.yml still runs"]
```

*(Note: `slack.yml` runs whenever `SLACK_CHANNEL` and `SLACK_BOT_TOKEN` are configured, and `multi-platform.yml` runs only on manual `workflow_dispatch`.)*

| Workflow | Triggers & Concurrency | Permissions & Timeout | Variables / Secrets | Behavior & Safety Controls |
| --- | --- | --- | --- | --- |
| [`labeler.yml`](../.github/workflows/labeler.yml) | `pull_request_target` (`opened`, `synchronize`, `reopened`, `ready_for_review`); cancels stale same-PR runs | Top: `contents: read`; Job: `contents: read`, `pull-requests: write`; `5` min | Downstream opt-in: `ENABLE_TRIAGE=true` (template opt-out: `'false'`) | Runs `actions/labeler@v7.0.0` (`sync-labels: false`) via GitHub API without checking out PR code. Gated on new repos because `actions/labeler` auto-creates missing labels as unstyled gray labels. |
| [`label-commenter.yml`](../.github/workflows/label-commenter.yml) | `issues` (`labeled`); queues serially per issue | Top: `{}`; Job: `issues: write`; `3` min | Downstream opt-in: `ENABLE_TRIAGE=true` (template opt-out: `'false'`) | Skips closed issues and non-target labels at job level. For open issues labeled `help wanted` or `good first issue`, checks `github-actions[bot]` comments for an HTML marker before posting with `gh issue comment` so duplicates are avoided and user comments cannot spoof the marker. |
| [`release-drafter.yml`](../.github/workflows/release-drafter.yml) | `push` (`main`, `master`), `workflow_dispatch`; queues serially per ref | Top: `{}`; Job: `contents: write`, `pull-requests: read`; `5` min | Downstream opt-in: `ENABLE_RELEASE_DRAFTS=true` (template opt-out: `'false'`) or `workflow_dispatch` | Enforces `github.ref == format('refs/heads/{0}', github.event.repository.default_branch)`. Runs `release-drafter@v7.11.0` with `config-name: release-drafter.yml` and never auto-publishes releases. |
| [`codeql-analysis.yml`](../.github/workflows/codeql-analysis.yml) | `pull_request`, `push` (`main`, `master`), `schedule` (`23 6 * * 1`), `workflow_dispatch`; cancels stale same-PR runs | Top: `contents: read`; Job: `contents: read`, `security-events: write`; `30` min | Downstream opt-in: `ENABLE_CODEQL=true` (template auto-runs; opt-out: `'false'`) | Uses `build-mode: none` for `["python"]` (update matrix/build mode for compiled languages) and `upload: never` on external fork PRs while allowing same-repo/Dependabot PR uploads. Webhook triggers check `github.event.repository.is_template == true`, and scheduled runs keep a `github.repository == 'blowhorn-ai/repo-template'` fallback (removed by `scripts/init.py`, because `docs.github.com` documents `schedule` without a webhook repository payload guarantee). Manual `workflow_dispatch` remains available; never run Advanced Setup alongside GitHub Default Setup. |
| [`slack.yml`](../.github/workflows/slack.yml) | `issues` (`opened`, `labeled`), `watch` (`started`) | Top: `{}`; `3` min | Var: `SLACK_CHANNEL`; Secret: `SLACK_BOT_TOKEN` | Skips if `SLACK_CHANNEL` or `SLACK_BOT_TOKEN` is unset, filters `labeled` events to open issues (`good first issue`, `first-timers-only`, `help wanted`), escapes mentions/links via `jq` (`mrkdwn: false`, `link_names: false`), enforces `curl` timeouts (`10s`/`20s`), and emits `::warning::` on delivery failure without failing CI or printing tokens. |
| [`multi-platform.yml`](../.github/workflows/multi-platform.yml) | `workflow_dispatch` (`tag`, `platforms`, `push` default `false`); serializes per tag | Top/dry: `contents: read`; `publish`: `contents: read`, `packages: write`; `5`/`30` min | Automatic `GITHUB_TOKEN` (`publish` job only) | `prepare` validates `TAG`/`PLATFORMS` regexes, requires root `Dockerfile`, and blocks `push=true` outside `refs/heads/<default_branch>`. Dry builds omit `packages: write`; `publish` pushes only to `ghcr.io`. Add branch protection and an optional protected GitHub Environment before enabling pushes. |

## 4. Security and Extension Policy

1. **Least-privilege permissions**: Every workflow declares explicit read-only (`contents: read`) or empty (`{}`) top-level `permissions:`, scoping any `write` permissions (`security-events: write`, `pull-requests: write`, `issues: write`, `contents: write`, `packages: write`) strictly to the specific job that needs them. Never use `write-all`.
2. **Safe `pull_request_target` usage**: Never check out or execute untrusted fork code, caches, or artifacts inside `pull_request_target`.
3. **Immutable pins, timeouts, and input hygiene**: Pin external actions to full 40-character commit SHAs, set `persist-credentials: false` on `actions/checkout`, require positive job `timeout-minutes`, and pass untrusted `github.event.*`, `github.head_ref`, or `inputs.*` fields via quoted `env:` variables rather than inline `run:` shell interpolation (enforced by [`scripts/validate.py`](../scripts/validate.py)).
4. **Local and CI linting**: Run `make check` and `actionlint .github/workflows/*.yml` locally (with `shellcheck` installed when validating edits to `run:` scripts, matching `ubuntu-latest` CI), then verify live triggers in a draft PR.
5. **Reusable workflows**: Keep app-specific deploy and release logic in owning repositories; extract `workflow_call` templates only after multiple repositories converge on the same contract.
