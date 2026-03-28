---
description: "Use when authoring or updating Azure DevOps YAML templates and examples for this repository."
applyTo: "templates/ado/**, examples/ado/**"
---
# Azure DevOps Template Best Practices

- Keep templates composable (stage/job/step) with clear parameter contracts.
- Externalize secrets/service connections; do not hardcode sensitive values.
- Use deterministic agent images and explicit execution steps.
- Use semantic versioning in template filenames.
- Ensure every template has a matching example file.
- Keep file changes limited to ADO-owned folders unless explicitly requested.
