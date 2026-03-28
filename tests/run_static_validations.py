from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]


def run_command(label: str, command: list[str], cwd: Path | None = None) -> int:
    print(f"== {label} ==")
    completed = subprocess.run(command, cwd=cwd or REPO_ROOT, text=True, capture_output=True)
    if completed.stdout:
        print(completed.stdout.rstrip())
    if completed.stderr:
        print(completed.stderr.rstrip(), file=sys.stderr)
    print(f"status: {'PASS' if completed.returncode == 0 else 'FAIL'}")
    return completed.returncode


def run_optional_command(label: str, executable: str, command: list[str], cwd: Path | None = None) -> int:
    if shutil.which(executable) is None:
        print(f"== {label} ==")
        print(f"status: SKIPPED ({executable} not installed)")
        return 0
    return run_command(label, command, cwd=cwd)


def validate_shell_scripts() -> int:
    failures = 0
    for script in sorted(REPO_ROOT.glob("templates/**/*.sh")):
        failures += run_command(f"bash -n {script.relative_to(REPO_ROOT)}", ["bash", "-n", str(script)])
    return 0 if failures == 0 else 1


def validate_python_files() -> int:
    python_files = [str(path) for path in sorted(REPO_ROOT.glob("scripts/**/*.py"))]
    python_files.extend(str(path) for path in sorted(REPO_ROOT.glob("tests/**/*.py")))
    if not python_files:
        return 0
    return run_command("python compile", [sys.executable, "-m", "py_compile", *python_files])


def validate_yaml_files() -> int:
    yaml_targets = ["templates/ado", "templates/github", "examples/ado", "examples/github"]
    if shutil.which("yamllint"):
        return run_command("yamllint", ["yamllint", *yaml_targets])

    if shutil.which("ruby") is None:
        print("== yaml syntax ==")
        print("status: SKIPPED (yamllint and ruby not installed)")
        return 0

    ruby_program = (
        "files = Dir['templates/ado/**/*.{yml,yaml}','templates/github/**/*.{yml,yaml}',"
        "'examples/ado/**/*.{yml,yaml}','examples/github/**/*.{yml,yaml}'].sort\n"
        "require 'yaml'\n"
        "fails = []\n"
        "files.each do |file|\n"
        "  begin\n"
        "    YAML.load_file(file)\n"
        "  rescue => error\n"
        "    fails << [file, error.message]\n"
        "  end\n"
        "end\n"
        "if fails.empty?\n"
        "  puts 'ruby-yaml-parse: PASS'\n"
        "  exit 0\n"
        "else\n"
        "  fails.each { |file, error| puts \"#{file}: #{error}\" }\n"
        "  exit 1\n"
        "end\n"
    )
    return run_command("ruby yaml parse", ["ruby", "-e", ruby_program])


def validate_github_workflows() -> int:
    return run_optional_command("actionlint", "actionlint", ["actionlint", "-color"])


def validate_shell_lint() -> int:
    shell_scripts = [str(path) for path in sorted(REPO_ROOT.glob("templates/**/*.sh"))]
    if not shell_scripts:
        return 0
    return run_optional_command("shellcheck", "shellcheck", ["shellcheck", *shell_scripts])


def validate_helm_chart() -> int:
    chart_path = REPO_ROOT / "templates/helm/aks-app-helm-chart"
    if not chart_path.exists():
        return 0
    return run_optional_command("helm lint", "helm", ["helm", "lint", str(chart_path)])


def main() -> int:
    checks = [
        validate_shell_scripts,
        validate_python_files,
        validate_yaml_files,
        validate_github_workflows,
        validate_shell_lint,
        validate_helm_chart,
    ]
    failed = False
    for check in checks:
        failed = check() != 0 or failed
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())