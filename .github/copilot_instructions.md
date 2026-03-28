# Copilot Instructions for DevOps Template Agents

This repository is a **template-only** repository for reusable CI/CD assets.
Do not add application/runtime consumption code.

## Platform Boundaries

Use strict ownership boundaries to avoid interference:

- GitHub templates: `templates/github/**`
- Azure DevOps templates: `templates/ado/**`
- Terraform support templates: `templates/terraform/**`
- Examples: `examples/github/**`, `examples/ado/**`, `examples/terraform/**`

All Azure DevOps templates are stored under `templates/ado/**`.

## Template Standards

- Every new template must include at least one matching usage example.
- Version template filenames with semantic versions (`-v<major>.<minor>.<patch>`).
- For language-specific templates, use technology folders (`python/`, `csharp/`) instead of embedding technology in filenames.
- Keep templates reusable: parameterized inputs, no hardcoded tenant/org secrets.
- Follow least privilege and secure credential patterns.

## Terraform Standards

For Terraform DevOps templates:
- enforce `fmt`, `validate`, and `plan` before apply when applicable
- keep non-interactive execution in CI (`-input=false`)
- externalize backend/provider credentials and environment-specific settings
