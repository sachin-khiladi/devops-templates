#!/usr/bin/env python3
"""Generate Azure DevOps YAML stage and job templates.

This utility creates files under `templates/` using the convention:

  templates/stage-<name>-v<version>.yml
  templates/job-<name>-v<version>.yml

Both templates follow Azure DevOps best practices (parameters, defaults, minimal security checks).
The script accepts command-line arguments or will prompt interactively if omitted.
"""
import argparse
import os
from pathlib import Path

TEMPLATE_DIR = Path(__file__).parent.parent / "templates"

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
  # - template: job-{name}-v{version}.yml
"""

JOB_TEMPLATE = """# generated job template for '{name}' version {version}
# see https://learn.microsoft.com/azure/devops/pipelines/process/jobs
parameters:
  - name: jobName
    type: string
    default: '{name}'

jobs:
- job: ${{{{ parameters.jobName }}}}
  displayName: ${{{{ parameters.jobName }}}}
  pool:
    vmImage: 'ubuntu-latest'
  steps:
    - checkout: self
    - script: |
        echo "Running ${{{{ parameters.jobName }}}} job"
      displayName: 'Echo job name'

    # add additional tasks or security scans here, e.g.:
    # - task: SonarCloudAnalyze@1
    # - task: WhiteSourceBolt@20
"""


def ensure_template_dir() -> None:
    TEMPLATE_DIR.mkdir(parents=True, exist_ok=True)


def write_template(kind: str, name: str, version: str) -> Path:
    # kind is 'stage' or 'job'
    fname = f"{kind}-{name}-v{version}.yml"
    dest = TEMPLATE_DIR / fname
    if dest.exists():
        print(f"warning: {dest} already exists, skipping")
        return dest
    content = STAGE_TEMPLATE.format(name=name, version=version) if kind == 'stage' else JOB_TEMPLATE.format(name=name, version=version)
    dest.write_text(content)
    print(f"created {dest}")
    return dest


def main():
    parser = argparse.ArgumentParser(description="Generate Azure DevOps templates")
    parser.add_argument("--stages", help="comma-separated list of stage names")
    parser.add_argument("--jobs", help="comma-separated list of job names")
    parser.add_argument("--version", default="1.0.0", help="semantic version for templates")
    args = parser.parse_args()

    stages = []
    jobs = []
    if args.stages:
        stages = [s.strip() for s in args.stages.split(",") if s.strip()]
    if args.jobs:
        jobs = [j.strip() for j in args.jobs.split(",") if j.strip()]

    if not stages:
        raw = input("Enter stage names (comma-separated): ")
        stages = [s.strip() for s in raw.split(",") if s.strip()]
    if not jobs:
        raw = input("Enter job names (comma-separated): ")
        jobs = [j.strip() for j in raw.split(",") if j.strip()]

    if not stages and not jobs:
        print("nothing to do, please supply --stages or --jobs")
        return

    ensure_template_dir()

    for name in stages:
        write_template('stage', name, args.version)
    for name in jobs:
        write_template('job', name, args.version)

    print("Generation complete. See templates/ directory.")
    # remind user about git tagging
    if stages or jobs:
        print("Consider tagging this commit for reference:")
        print(f"  git tag -a v{args.version} -m 'templates at version {args.version}'")
        print("and push the tag with 'git push --tags' so clients can lock to it.")


if __name__ == "__main__":
    main()
