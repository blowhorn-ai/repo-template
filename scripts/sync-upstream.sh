#!/usr/bin/env bash
set -euo pipefail

# scripts/sync-upstream.sh
# Checks that expected shared template files exist at root and under upstream/,
# and scans upstream/ for unintended Blowhorn identifiers.
# Does not synchronize files or compare file contents between root and upstream/.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
UPSTREAM_DIR="${REPO_ROOT}/upstream"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --check)
      shift
      ;;
    -h|--help)
      echo "Usage: bash scripts/sync-upstream.sh [--check]"
      echo "Checks expected shared files under upstream/ and scans for Blowhorn identifiers."
      exit 0
      ;;
    *)
      echo "Error: Unknown option '$1'. Only --check is supported." >&2
      exit 2
      ;;
  esac
done

if [[ ! -d "${UPSTREAM_DIR}" ]]; then
  echo "Error: upstream directory does not exist at ${UPSTREAM_DIR}" >&2
  exit 1
fi

echo "================================================================="
echo "Upstream Template Verification"
echo "================================================================="
echo "Checking expected shared files and Blowhorn identifiers in upstream/..."

FAILURES=0

# Expected shared template files (31 files mirrored between root and upstream/)
EXPECTED_FILES=(
  "README.md"
  "CONTRIBUTING.md"
  "CODE_OF_CONDUCT.md"
  "LICENSE"
  "SECURITY.md"
  "AGENTS.md"
  "CLAUDE.md"
  "docs/workflow-policy.md"
  "docs/templates-and-labels.md"
  "scripts/sync-labels.sh"
  ".github/labels.yml"
  ".github/labeler.yml"
  ".github/label-commenter-config.yml"
  ".github/release-drafter.yml"
  ".github/PULL_REQUEST_TEMPLATE.md"
  ".github/ISSUE_TEMPLATE/bug_report.md"
  ".github/ISSUE_TEMPLATE/feature_request.md"
  ".github/ISSUE_TEMPLATE/documentation.md"
  ".github/ISSUE_TEMPLATE/ci.md"
  ".github/ISSUE_TEMPLATE/config.yml"
  ".github/workflows/ci.yml"
  ".github/workflows/slack.yml"
  ".github/workflows/labeler.yml"
  ".github/workflows/label-commenter.yml"
  ".github/workflows/release-drafter.yml"
  ".github/workflows/multi-platform.yml"
  ".github/workflows/codeql-analysis.yml"
  ".agents/skills/code-review/SKILL.md"
  ".agents/skills/documentation/SKILL.md"
  ".agents/skills/repo-navigation/SKILL.md"
  ".agents/skills/testing/SKILL.md"
)

echo "1. Checking presence of expected shared template files..."
for file in "${EXPECTED_FILES[@]}"; do
  if [[ ! -f "${REPO_ROOT}/${file}" ]]; then
    echo "  [FAIL] Missing at repository root: ${file}"
    FAILURES=$((FAILURES + 1))
  elif [[ ! -f "${UPSTREAM_DIR}/${file}" ]]; then
    echo "  [FAIL] Missing in upstream: ${file}"
    FAILURES=$((FAILURES + 1))
  else
    echo "  [OK] Found ${file} and upstream/${file}"
  fi
done

echo ""
echo "2. Checking for Blowhorn identifiers in upstream/ (case-insensitive)..."
LEAK_MATCHES=$(grep -rni "blowhorn" "${UPSTREAM_DIR}" 2>/dev/null || true)
if [[ -n "${LEAK_MATCHES}" ]]; then
  echo "  [FAIL] Detected Blowhorn identifier(s) in upstream files:"
  echo "${LEAK_MATCHES}"
  FAILURES=$((FAILURES + 1))
else
  echo "  [OK] No occurrences of 'blowhorn' found in upstream/"
fi

echo ""
echo "================================================================="
if [[ ${FAILURES} -eq 0 ]]; then
  echo "All upstream file-presence and identifier checks passed!"
  exit 0
else
  echo "Upstream verification failed with ${FAILURES} error(s)." >&2
  exit 1
fi
