---
name: yaml-lint-readonly
summary: Read-only YAML lint skill for generic YAML, GitHub workflows, and pipeline YAML status verification without workspace changes.
allowed-tools: [read, search, execute]
---

# YAML Lint (Read-Only)

## Purpose
Lint YAML files and verify status only, with zero workspace modifications.

## Hard Rules
- Never edit, create, or delete workspace files.
- Never run auto-fix operations.
- Only run read-only lint/status commands.

## Checks
1. Generic YAML syntax/style lint with `yamllint`
2. GitHub Actions workflow lint with `actionlint` (if available)
3. Summary status report by file and tool

## Commands (macOS/Linux)

```bash
set -euo pipefail

WORKSPACE_ROOT="${WORKSPACE_ROOT:-$PWD}"
cd "$WORKSPACE_ROOT"

echo "== YAML lint (yamllint) =="
if command -v yamllint >/dev/null 2>&1; then
  yamllint .
else
  echo "WARN: yamllint not installed; skipped"
fi

echo "== GitHub workflow lint (actionlint) =="
if command -v actionlint >/dev/null 2>&1; then
  actionlint -color
else
  echo "WARN: actionlint not installed; skipped"
fi
```

## Optional Scoped Commands

```bash
# Lint only templates and examples
yamllint templates examples

# Lint only GitHub workflows/templates
actionlint -color
```

## Output Contract
Return only:
- Overall status: PASS/FAIL
- `yamllint` status
- `actionlint` status
- Failing files with line numbers/messages
- Clear statement: "No files were modified"

## Prohibited Commands
- Any formatter/fixer (`prettier --write`, `yq -i`, etc.)
- Any edit command (`apply_patch`, `sed -i`, file writes)

## Minimum Success Criteria
- Lint checks executed (or explicitly skipped with reason)
- Final status produced
- Explicit confirmation that workspace was not modified
