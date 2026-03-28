#!/usr/bin/env bash
set -euo pipefail

WORKING_DIR="${1:-.}"
PLAN_FILE="${2:-tfplan}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

TF_FMT_CHECK="${TF_FMT_CHECK:-true}"
TF_VALIDATE="${TF_VALIDATE:-true}"
TF_VAR_FILE="${TF_VAR_FILE:-}"
TF_PLAN_ARGS="${TF_PLAN_ARGS:-}"

cd "$WORKING_DIR"

if [[ "$TF_FMT_CHECK" == "true" ]]; then
	terraform fmt -check -recursive
fi

"${SCRIPT_DIR}/terraform-init-v1.0.0.sh" "$WORKING_DIR"

if [[ "$TF_VALIDATE" == "true" ]]; then
	terraform validate
fi

PLAN_CMD=(terraform plan -input=false -out="$PLAN_FILE")

if [[ -n "$TF_VAR_FILE" ]]; then
	PLAN_CMD+=("-var-file=${TF_VAR_FILE}")
fi

if [[ -n "$TF_PLAN_ARGS" ]]; then
	read -r -a extra_plan_args <<< "$TF_PLAN_ARGS"
	PLAN_CMD+=("${extra_plan_args[@]}")
fi

"${PLAN_CMD[@]}"
shasum -a 256 "$PLAN_FILE" > "${PLAN_FILE}.sha256"

