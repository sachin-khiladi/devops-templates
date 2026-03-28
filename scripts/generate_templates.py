#!/usr/bin/env python3
"""Generate Azure DevOps YAML stage and job templates.

This utility creates files under technology-specific folders:

  templates/ado/python/<kind>-<name>-v<version>.yml
  templates/ado/csharp/<kind>-<name>-v<version>.yml

Generated templates follow Azure DevOps best practices.
"""

import argparse
from pathlib import Path

TEMPLATE_DIR = Path(__file__).parent.parent / "templates" / "ado"

STAGE_TEMPLATE = """# generated stage template for '{name}' version {version}
# see https://learn.microsoft.com/azure/devops/pipelines/process/stages
parameters:
  - name: stageName
    type: string
    default: '{name}'
  - name: dependsOn
    type: string
    default: ''
  - name: condition
    type: string
    default: 'succeeded()'

stages:
- stage: ${{{{ parameters.stageName }}}}
  displayName: ${{{{ parameters.stageName }}}}
  dependsOn: ${{{{ parameters.dependsOn }}}}
  condition: ${{{{ parameters.condition }}}}
  jobs:
  # include your job templates here, for example:
  # - template: {job_template_hint}
"""

JOB_TEMPLATE_PYTHON = """# generated python job template for '{name}' version {version}
# see https://learn.microsoft.com/azure/devops/pipelines/process/jobs
parameters:
  - name: jobName
    type: string
    default: '{name}_python'
  - name: pythonVersion
    type: string
    default: '3.11'
  - name: workingDirectory
    type: string
    default: '.'

jobs:
- job: ${{{{ parameters.jobName }}}}
  displayName: ${{{{ parameters.jobName }}}}
  pool:
    vmImage: 'ubuntu-latest'
  steps:
    - checkout: self
    - task: UsePythonVersion@0
      displayName: Use Python ${{{{ parameters.pythonVersion }}}}
      inputs:
        versionSpec: ${{{{ parameters.pythonVersion }}}}
    - script: |
        python -m pip install --upgrade pip
        if [ -f requirements.txt ]; then pip install -r requirements.txt; fi
      workingDirectory: ${{{{ parameters.workingDirectory }}}}
      displayName: Install dependencies
    - script: python -m compileall .
      workingDirectory: ${{{{ parameters.workingDirectory }}}}
      displayName: Validate python source
"""

JOB_TEMPLATE_CSHARP = """# generated csharp job template for '{name}' version {version}
# see https://learn.microsoft.com/azure/devops/pipelines/process/jobs
parameters:
  - name: jobName
    type: string
    default: '{name}_csharp'
  - name: dotnetVersion
    type: string
    default: '8.0.x'
  - name: projectOrSolution
    type: string
    default: '**/*.sln'

jobs:
- job: ${{{{ parameters.jobName }}}}
  displayName: ${{{{ parameters.jobName }}}}
  pool:
    vmImage: 'ubuntu-latest'
  steps:
    - checkout: self
    - task: UseDotNet@2
      displayName: Use .NET SDK ${{{{ parameters.dotnetVersion }}}}
      inputs:
        packageType: sdk
        version: ${{{{ parameters.dotnetVersion }}}}
    - task: DotNetCoreCLI@2
      displayName: Restore
      inputs:
        command: restore
        projects: ${{{{ parameters.projectOrSolution }}}}
    - task: DotNetCoreCLI@2
      displayName: Build
      inputs:
        command: build
        projects: ${{{{ parameters.projectOrSolution }}}}
        arguments: '--configuration Release --no-restore'
    - task: DotNetCoreCLI@2
      displayName: Test
      inputs:
        command: test
        projects: ${{{{ parameters.projectOrSolution }}}}
        arguments: '--configuration Release --no-build'
"""


def ensure_template_dir(technology: str) -> Path:
    output_dir = TEMPLATE_DIR / technology
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir


def build_template_filename(kind: str, name: str, version: str) -> str:
    return f"{kind}-{name}-v{version}.yml"


def resolve_job_template(technology: str) -> str:
    if technology == "python":
        return JOB_TEMPLATE_PYTHON
    return JOB_TEMPLATE_CSHARP


def write_template(kind: str, name: str, version: str, technology: str) -> Path:
    output_dir = ensure_template_dir(technology)
    fname = build_template_filename(kind, name, version)
    dest = output_dir / fname

    if dest.exists():
        print(f"warning: {dest} already exists, skipping")
        return dest

    if kind == "stage":
        job_template_hint = build_template_filename("job", name, version)
        content = STAGE_TEMPLATE.format(name=name, version=version, job_template_hint=job_template_hint)
    else:
        content = resolve_job_template(technology).format(name=name, version=version)

    dest.write_text(content)
    print(f"created {dest}")
    return dest


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Azure DevOps templates")
    parser.add_argument("--stages", help="comma-separated list of stage names")
    parser.add_argument("--jobs", help="comma-separated list of job names")
    parser.add_argument(
        "--technology",
        choices=["python", "csharp"],
        required=True,
        help="technology profile for generated templates",
    )
    parser.add_argument("--version", default="1.0.0", help="semantic version for templates")
    args = parser.parse_args()

    stages = [s.strip() for s in (args.stages or "").split(",") if s.strip()]
    jobs = [j.strip() for j in (args.jobs or "").split(",") if j.strip()]

    if not stages and not jobs:
        print("nothing to do, please supply --stages or --jobs")
        return

    for name in stages:
        write_template("stage", name, args.version, args.technology)
    for name in jobs:
        write_template("job", name, args.version, args.technology)

    print(f"Generation complete for technology='{args.technology}'. See templates/ado/{args.technology}/ directory.")


if __name__ == "__main__":
    main()
