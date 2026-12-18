# Issue Templates and Labels Policy

This guide covers issue intake, pull request prompts, and label ownership in `repo-template` and generated projects.

> Setting up a new repository? Follow the [Getting Started Guide](getting-started.md) first, and check [Workflow Policy](workflow-policy.md) to understand how `ENABLE_TRIAGE` and `ENABLE_RELEASE_DRAFTS` interact with repository labels.

## 1. Issue Forms, Chooser Config, and Pull Request Template

Structured YAML issue forms live in [`.github/ISSUE_TEMPLATE/`](../.github/ISSUE_TEMPLATE/), and pull requests use [`.github/PULL_REQUEST_TEMPLATE.md`](../.github/PULL_REQUEST_TEMPLATE.md). Legacy Markdown forms were replaced with YAML Issue Forms (`.yml`) so GitHub validates required fields without leftover HTML comment boilerplate, completing across all four default categories the YAML migration started selectively in [`blowhorn-ai/blowhorn-site`](https://github.com/blowhorn-ai/blowhorn-site/tree/master/.github/ISSUE_TEMPLATE) (`bug_report.yml`, `website.yml`, alongside Markdown forms for other categories).

| Form | Default Label | Key Fields |
| --- | --- | --- |
| [`bug_report.yml`](../.github/ISSUE_TEMPLATE/bug_report.yml) | `kind/bug` | Private security notice, summary, reproduction steps, expected/actual behavior, plus optional environment, redacted logs, and context. |
| [`feature_request.yml`](../.github/ISSUE_TEMPLATE/feature_request.yml) | `kind/enhancement` | Problem/use case, proposed improvement, expected benefit, plus optional alternatives and acceptance criteria. |
| [`documentation.yml`](../.github/ISSUE_TEMPLATE/documentation.yml) | `area/docs` | Affected page/file, current gap, expected improvement, plus optional screenshots or proposed wording. |
| [`ci.yml`](../.github/ISSUE_TEMPLATE/ci.yml) | `area/ci` | Affected workflow/script, current problem, expected behavior, plus optional run URL and redacted logs. |

### Template and Chooser Design Decisions

- **No automatic `help wanted` or `good first issue`**: Forms apply only `kind/bug`, `kind/enhancement`, `area/docs`, or `area/ci`. Maintainers add onboarding labels only after triaging scope and assignee status so [`label-commenter.yml`](../.github/workflows/label-commenter.yml) does not fire on unvetted reports.
- **HTTPS chooser `contact_links` ([`config.yml`](../.github/ISSUE_TEMPLATE/config.yml))**: Blank issues are disabled (`blank_issues_enabled: false`). Because GitHub's template chooser rejects `mailto:` links, `config.yml` points to [Layer5 Community Slack](https://slack.layer5.io), [Blowhorn Support](https://blowhorn.ai/support/), and this repository's [Security Policy](https://github.com/blowhorn-ai/repo-template/security/policy) (which `scripts/init.py` updates automatically for generated repositories). Neither GitHub Discussions nor native Private Vulnerability Reporting is assumed enabled.
- **Excluded project-specific templates**: Domain templates (`models.md`, `playground.md`, `mesheryctl_bug.md`, etc.) are omitted; new repositories add project-specific forms only for components they own.
- **Concise PR template ([`.github/PULL_REQUEST_TEMPLATE.md`](../.github/PULL_REQUEST_TEMPLATE.md))**: Covers Summary, Related Issue, Verification and Testing, optional Screenshots/Recordings, optional Configuration and Permissions, contributor-facing and user-facing [Documentation requirements](../CONTRIBUTING.md#documentation-requirements), and a 3-item review/DCO checklist matching [`CONTRIBUTING.md`](../CONTRIBUTING.md).

## 2. Label Ownership and Configuration Strategy

### Authoritative Labels vs. Template Inheritance

- **Organization-provisioned labels are authoritative**: `repo-template` does not include `.github/labels.yml` or `scripts/sync-labels.sh` so templates neither duplicate an org-managed label catalog nor overwrite existing label colors and descriptions.
- **Use this template does not copy labels**: Creating a repository from `repo-template` leaves it with GitHub's built-in defaults (`bug`, `enhancement`, `documentation`, etc.) unless organization-level provisioning or manual seeding runs separately.
- **Excluded unprovisioned labels**: Because labels such as `area/security`, `kind/documentation`, `first-timers-only`, and `status/in-progress` are not consistently provisioned across existing Blowhorn repositories (`blowhorn-mcp`, for example, uses GitHub defaults instead of `kind/*` or `area/docs`), template configs avoid referencing them.
- **GitHub schema vs. template conventions**: In [`scripts/validate.py`](../scripts/validate.py), GitHub form/chooser requirements (invalid `type`, missing `description`/`id`/`attributes`, duplicate `id`, non-`http(s)` chooser `url`, duplicate YAML keys) fail under `[GitHub schema]`, while template defaults (expected form filenames, non-empty `labels`, `blank_issues_enabled: false`, no legacy `.md` duplicates alongside `.yml`) fail under `[Template convention]` when running `--mode template`, and are relaxed under `--mode generated`.

### Reference-Only Label Consumers

| Label | Applied / Consumed By | Notes |
| --- | --- | --- |
| `kind/bug`, `kind/enhancement` | Issue Forms, Release Drafter | Applied by `bug_report.yml` and `feature_request.yml`; grouped into Release Drafter categories. |
| `kind/feature`, `kind/chore`, `dependencies`, `pr/dependencies` | Release Drafter | Optional manual/Dependabot categories in [`.github/release-drafter.yml`](../.github/release-drafter.yml). |
| `area/docs`, `area/ci` | Issue Forms, PR Labeler, Release Drafter | Applied by `documentation.yml`/`ci.yml` and [`.github/labeler.yml`](../.github/labeler.yml) (`sync-labels: false`). |
| `area/tests` | PR Labeler, Release Drafter | Matches `tests/**`, `**/test_*.py`, and `**/*_test.py` in [`.github/labeler.yml`](../.github/labeler.yml). |
| `help wanted`, `good first issue` | Label Commenter, Slack | Manual maintainer triage labels only; triggers guidance comment via [`label-commenter.yml`](../.github/workflows/label-commenter.yml) and Slack alert via [`slack.yml`](../.github/workflows/slack.yml). |
| `first-timers-only` | Slack *(optional)* | Recognized by [`slack.yml`](../.github/workflows/slack.yml) if adopted by a downstream repository. |

## 3. Verifying Labels Read-Only in New Repositories

Before enabling `ENABLE_TRIAGE=true` or `ENABLE_RELEASE_DRAFTS=true` on a new repository, check which referenced labels exist without modifying GitHub state:

```bash
gh label list --limit 200 --json name --jq '.[].name' | sort > /tmp/repo-labels.txt
comm -23 <(printf '%s\n' \
  area/ci area/docs area/tests dependencies good\ first\ issue help\ wanted \
  kind/bug kind/chore kind/enhancement kind/feature pr/dependencies | sort) /tmp/repo-labels.txt
```

1. Create any printed missing labels intentionally, or update `.github/labeler.yml`, `.github/ISSUE_TEMPLATE/*.yml`, and `.github/release-drafter.yml` to match the repository's own taxonomy, before enabling `ENABLE_TRIAGE=true`, because `actions/labeler@v7.0.0` auto-creates missing labels as unstyled gray labels.
2. Adjust [`.github/labeler.yml`](../.github/labeler.yml) file globs to match the repository's language and test layout while preserving `sync-labels: false`.
3. Confirm scope and assignee status before applying `help wanted` or `good first issue`, as both trigger guidance comments via [`label-commenter.yml`](../.github/workflows/label-commenter.yml).
