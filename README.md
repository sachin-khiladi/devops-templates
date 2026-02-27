# Azure DevOps Template Generator

This repository holds a simple utility for producing **Azure DevOps YAML templates** at both stage and job level. The output files adhere to official best practices, respect versioning, and are meant to be referenced from your pipelines.

## Features

- Generate `stage-<name>-v<version>.yml` and `job-<name>-v<version>.yml` files
- Interactive or CLI-driven input for stage/job names and semantic version
- Basic skeletons include parameters, display names, pool definitions, and placeholder spots for DevSecOps tasks
- Files are placed under `templates/` and will not be overwritten if they already exist

## Usage

```bash
# install dependencies (none beyond Python3)
python3 -m venv .venv && source .venv/bin/activate
pip install -U pip

# generate example templates in one shot
./scripts/generate_templates.py --stages build,test,deploy --jobs build,test --version 1.0.0

# or interactively
./scripts/generate_templates.py

# examine generated files under templates/
```

The generated YAML conforms to guidance from the [Azure Pipelines documentation](https://learn.microsoft.com/azure/devops/pipelines/?view=azure-devops). Stage templates can `include` job templates and each file is versioned so you can track changes safely.

## Incorporating into your pipelines

```yaml
# azure-pipelines.yml
trigger:
- main

# using a stage template (common pattern)
stages:
- template: templates/stage-build-v1.0.0.yml
  parameters:
    dependsOn: []
    condition: 'succeeded()'
```

### Versioning the templates

Because templates live in source control, you can expose them to other teams in several ways:

1. **Filename-based semantic versioning** (shown above) – each time you update a template, bump `v1.0.0` to `v1.0.1`, `v2.0.0`, etc. Consumers reference the exact filename; changes are additive and old versions remain available.

2. **Git tags/branches** – maintain a `templates/v1` branch or tag and have pipelines pull from `https://dev.azure.com/org/_git/repo?path=/templates/stage-build.yml&version=GBv1` (branch) or `GTv1.2.3` (tag). This lets you keep a stable “major” version track and apply hot‑fixes.

3. **Azure Artifacts or Package Feed** – package your templates into a NuGet or Git package and publish them. Pipelines can then consume with `download` tasks or by referring to the feed URL; versioning is controlled by the package version.

4. **Repository paths with folder structure** – organise directories like `templates/v1.0/` and update references accordingly. This is simpler but may clutter the tree.

> **Best practice:** use a combination: bump filenames for quick lookups and tag each release in Git. That way you can audit which commit produced a given template version and rollback by checking out the corresponding tag.

Consumers in Azure DevOps typically reference them via the repo URL and path, which supports `?version=` query parameters:

```yaml
- template: repo://MyProject/_apis/git/repositories/MyRepo/items?path=/templates/stage-build-v1.0.0.yml&version=GV1.0.0
```

Adjust the URL scheme above to your organization’s settings.  

With these strategies you can safely evolve your templates while teams pin to specific versions.
You can also bypass stages entirely and pull in job templates directly. This is useful for very simple pipelines, or when you want to compose custom stages yourself. For example:

```yaml
trigger:
- main

jobs:
- template: templates/job-build-v1.0.0.yml
  parameters:
    jobName: 'build'

# subsequent jobs can reference other templates too
- template: templates/job-test-v1.0.0.yml
  parameters:
    jobName: 'test'
```

The generator produces both stage and job files so you have flexibility: include jobs under `jobs:` in a pipeline or nest them inside a `stages:` entry just as above. Both approaches are officially supported by Azure Pipelines (see https://learn.microsoft.com/azure/devops/pipelines/process/jobs).

## Adding DevSecOps tasks

The job template contains commented examples of tasks like SonarCloud or WhiteSource; insert whatever scanning tools your organization requires. See the official guidance on [securing pipelines](https://learn.microsoft.com/azure/devops/learn/devops-at-microsoft/devsecops-pipelines) for more.
