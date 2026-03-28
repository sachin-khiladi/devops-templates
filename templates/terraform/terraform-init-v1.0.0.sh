#!/usr/bin/env bash
set -euo pipefail

WORKING_DIR="${1:-.}"

TF_INIT_ARGS="${TF_INIT_ARGS:-}"
TF_BACKEND_CONFIG_FILE="${TF_BACKEND_CONFIG_FILE:-}"

cd "$WORKING_DIR"

INIT_CMD=(terraform init -input=false)

if [[ -n "$TF_BACKEND_CONFIG_FILE" ]]; then
  INIT_CMD+=("-backend-config=${TF_BACKEND_CONFIG_FILE}")
fi

if [[ -n "$TF_INIT_ARGS" ]]; then
  read -r -a extra_init_args <<< "$TF_INIT_ARGS"
  INIT_CMD+=("${extra_init_args[@]}")
fi

"${INIT_CMD[@]}"
