---
description: "Use when authoring or updating reusable GitHub Actions workflow templates and examples for this repository."
applyTo: "templates/github/**, examples/github/**"
---
# GitHub Template Best Practices

- Prefer reusable workflows with `workflow_call` for client reuse.
- Keep workflow contracts explicit (`inputs`, `secrets`, defaults).
- Use least-privilege `permissions` and explicit `concurrency` where needed.
- Pin actions to safe versions according to org standards.
- Ensure every template has a matching example file.
- Keep file changes limited to GitHub-owned folders for non-interference.
