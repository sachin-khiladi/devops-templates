# GitHub Copilot Instructions for Azure DevOps Template Repository

This repository includes a script and examples for generating Azure DevOps YAML templates at stage and job level.
You can prompt Copilot to help you extend, fix or refactor those templates.

**Typical Copilot prompts**

- 
> Generate a new job template named `security-scan` based on the existing `job-build-v1.0.0.yml` but include a task for running OWASP ZAP and publishing results.

- 
> Convert the `stage-build-v1.0.0.yml` file into a `docker` action equivalent for GitHub Actions.

- 
> Update the generator script `scripts/generate_templates.py` to accept a `--output` directory argument and support SHA-versioning.

- 
> Enhance the README and generator script to automatically tag new template versions with Git tags (e.g. `v1.0.1`).

- 
> Add examples showing how to reference templates using Git branches or tags, such as using `?version=GBtemplates/v1` or `?version=GTv1.0.0`.

- 
> Write a new README section describing how to add service connection credentials securely in Azure DevOps pipelines.

**How to use**

1. Open any file (e.g. `templates/job-build-v1.0.0.yml`).
2. Place the cursor where you want assistance.
3. Start typing a comment or natural language request, e.g. `# TODO: add vulnerability scan`. Copilot will suggest YAML or code.
4. Accept (`Tab`) or edit the suggestion.

Copilot respects existing patterns in the repository and the Azure DevOps documentation. Use it for quick expansions or to generate variants of templates without leaving the editor.
