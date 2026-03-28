---
name: terraform-lint-readonly
summary: Read-only Terraform lint and validation skill that reports status without modifying workspace files.
allowed-tools: [read, search, execute]
---

# Terraform Lint (Read-Only)

## Purpose
Run Terraform lint and validation checks and report status only.

## Hard Rules
- Never edit, create, or delete files in the workspace.
- Never run auto-fix commands.
- Never run commands that write Terraform metadata into the workspace.
- Only report pass/fail and findings.

## Read-Only Execution Strategy
To guarantee no workspace modification, run checks against a temporary copy:

1. Create temp copy of repository.
2. Run lint/validation in temp copy.
3. Output summarized status and failing files/rules.
4. Do not patch any files.

## Commands (macOS/Linux)

```bash
set -euo pipefail

WORKSPACE_ROOT="${WORKSPACE_ROOT:-$PWD}"
TMP_ROOT="$(mktemp -d)"
TEMP_REPO="$TMP_ROOT/repo"

rsync -a --exclude '.git' "$WORKSPACE_ROOT/" "$TEMP_REPO/"

cd "$TEMP_REPO"

echo "== Terraform fmt check (no write) =="
terraform fmt -check -recursive

echo "== Terraform validate (temp-only init) =="
# init/validate in temp copy only; no workspace writes
find . -type f -name '*.tf' -not -path '*/.terraform/*' -exec dirname {} \; | sort -u | while read -r d; do
  (
    cd "$d"
    terraform init -backend=false -input=false -no-color >/dev/null
    terraform validate -no-color
  )
done

if command -v tflint >/dev/null 2>&1; then
  echo "== TFLint =="
  tflint --recursive
else
  echo "WARN: tflint not installed; skipped"
fi

if command -v checkov >/dev/null 2>&1; then
  echo "== Checkov (Terraform IaC policy scan) =="
  checkov -d . --quiet
else
  echo "WARN: checkov not installed; skipped"
fi
```

## Output Contract
Return only:
- Overall status: PASS/FAIL
- Tool-wise status (`terraform fmt`, `validate`, `tflint`, `checkov`)
- Failing files/dirs and rule IDs (if any)
- Clear statement: "No files were modified"

## Prohibited Commands
- `terraform fmt -recursive` (without `-check`)
- any `-fix` mode for linter tools
- `sed -i`, `perl -pi`, `apply_patch`, or any write/edit operation

## Minimum Success Criteria
- All executed checks pass
- A final status block is produced
- Explicit confirmation that workspace was not modified
