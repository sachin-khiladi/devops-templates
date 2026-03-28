---
description: "Use when authoring Terraform CI/CD templates or Terraform support files for GitHub Actions or Azure DevOps."
applyTo: "templates/terraform/**, examples/terraform/**"
---
# Terraform Template Best Practices

- Validate before planning/applying: `fmt`, `init`, `validate`, then `plan/apply`.
- Run Terraform non-interactively in CI (`-input=false`).
- Keep backend/state and provider auth externalized and parameterized.
- Use artifacts for plan handoff where platform supports it.
- Ensure every Terraform template has a matching usage example.
- Keep Terraform assets reusable across environments and client repositories.
