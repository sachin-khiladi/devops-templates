#!/usr/bin/env bash
set -euo pipefail

WORKING_DIR="${1:-.}"
PLAN_FILE="${2:-tfplan}"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

TF_REQUIRE_PLAN_FILE="${TF_REQUIRE_PLAN_FILE:-true}"
TF_PLAN_REVIEW_APPROVED="${TF_PLAN_REVIEW_APPROVED:-false}"
TF_APPROVAL_BY="${TF_APPROVAL_BY:-}"
TF_APPLY_ARGS="${TF_APPLY_ARGS:-}"

cd "$WORKING_DIR"

if [[ "$TF_PLAN_REVIEW_APPROVED" != "true" ]]; then
	echo "apply blocked: set TF_PLAN_REVIEW_APPROVED=true after plan review"
	exit 1
fi

if [[ -z "$TF_APPROVAL_BY" ]]; then
	echo "apply blocked: TF_APPROVAL_BY must identify the approver"
	exit 1
fi

"${SCRIPT_DIR}/terraform-init-v1.0.0.sh" "$WORKING_DIR"

if [[ "$TF_REQUIRE_PLAN_FILE" == "true" && ! -f "$PLAN_FILE" ]]; then
	echo "apply blocked: required plan file '$PLAN_FILE' not found"
	exit 1
fi

if [[ "$TF_REQUIRE_PLAN_FILE" == "true" && -f "${PLAN_FILE}.sha256" ]]; then
	shasum -a 256 -c "${PLAN_FILE}.sha256"
fi

APPLY_CMD=(terraform apply -input=false -auto-approve)

if [[ "$TF_REQUIRE_PLAN_FILE" == "true" ]]; then
	APPLY_CMD+=("$PLAN_FILE")
fi

if [[ -n "$TF_APPLY_ARGS" ]]; then
	read -r -a extra_apply_args <<< "$TF_APPLY_ARGS"
	APPLY_CMD+=("${extra_apply_args[@]}")
fi

echo "applying with explicit approval by: $TF_APPROVAL_BY"
"${APPLY_CMD[@]}"
