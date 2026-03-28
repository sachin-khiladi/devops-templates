# Skills Catalog

This repository defines read-only lint skills for CI/CD template verification.

## Available Skills

1. `yaml-lint-readonly`
   - File: `.github/skills/yaml-lint-readonly/SKILL.md`
   - Purpose: lint YAML files (ADO and GitHub pipeline YAML) and report status only.
   - Behavior: read-only; no file modifications, no auto-fix.

2. `terraform-lint-readonly`
   - File: `.github/skills/terraform-lint-readonly/SKILL.md`
   - Purpose: run Terraform lint/validate checks and report status only.
   - Behavior: read-only; runs in temp copy; no workspace modification.

## Invocation Rules

- For YAML lint requests, follow `yaml-lint-readonly` command block exactly.
- For Terraform lint requests, follow `terraform-lint-readonly` command block exactly.
- Do not use fixers or editing tools during lint verification.
- Always include: overall status, tool status, failures, and explicit statement: "No files were modified".
