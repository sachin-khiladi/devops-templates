from __future__ import annotations

import json
import os
import shutil
import stat
import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
COMMON_ROOT = REPO_ROOT / "templates" / "common"
TERRAFORM_ROOT = REPO_ROOT / "templates" / "terraform"


def write_executable(path: Path, content: str) -> None:
    path.write_text(textwrap.dedent(content), encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IEXEC)


def run_script(script_path: Path, args: list[str], *, cwd: Path | None = None, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    command = ["bash", str(script_path), *args]
    return subprocess.run(command, cwd=cwd, env=env, text=True, capture_output=True)


class ArtifactContractTests(unittest.TestCase):
    def make_env(self, bin_dir: Path, **extra: str) -> dict[str, str]:
        env = os.environ.copy()
        env["PATH"] = f"{bin_dir}:{env['PATH']}"
        env.update(extra)
        return env

    def make_terraform_stub(self, bin_dir: Path) -> None:
        write_executable(
            bin_dir / "terraform",
            """
            #!/usr/bin/env bash
            set -euo pipefail
            cmd="${1:-}"
            if [[ -n "$cmd" ]]; then
              shift
            fi
            case "$cmd" in
              fmt|init|validate)
                exit 0
                ;;
              plan)
                out_file=""
                for arg in "$@"; do
                  case "$arg" in
                    -out=*) out_file="${arg#-out=}" ;;
                  esac
                done
                : "${out_file:?missing plan output}"
                printf 'stub plan\n' > "$out_file"
                ;;
              apply)
                if [[ -n "${TRACE_FILE:-}" ]]; then
                  printf '%s\n' "$*" > "$TRACE_FILE"
                fi
                ;;
              *)
                echo "unexpected terraform command: $cmd" >&2
                exit 1
                ;;
            esac
            """,
        )

    def copy_terraform_scripts(self, temp_path: Path) -> Path:
        terraform_copy = temp_path / "terraform-scripts"
        shutil.copytree(TERRAFORM_ROOT, terraform_copy)
        for script in terraform_copy.glob("*.sh"):
            script.chmod(script.stat().st_mode | stat.S_IEXEC)
        return terraform_copy

    def make_docker_stub(self, bin_dir: Path) -> None:
        write_executable(
            bin_dir / "docker",
            """
            #!/usr/bin/env bash
            set -euo pipefail
            cmd="${1:-}"
            shift || true
            case "$cmd" in
              inspect)
                for arg in "$@"; do
                  if [[ "$arg" == --format=* ]]; then
                    echo "example.azurecr.io/repo@sha256:deadbeef"
                    exit 0
                  fi
                done
                exit 0
                ;;
              pull)
                exit 0
                ;;
              *)
                exit 0
                ;;
            esac
            """,
        )

    def make_auxiliary_stubs(self, bin_dir: Path) -> None:
        write_executable(
            bin_dir / "trivy",
            """
            #!/usr/bin/env bash
            set -euo pipefail
            exit 0
            """,
        )
        write_executable(
            bin_dir / "jq",
            """
            #!/usr/bin/env bash
            set -euo pipefail
            if [[ "$#" -ge 2 ]]; then
              cat "$2" >/dev/null
            fi
            echo 1
            """,
        )
        write_executable(
            bin_dir / "syft",
            """
            #!/usr/bin/env bash
            set -euo pipefail
            cat <<'EOF'
            {"artifacts":[{"name":"pkg-a"}]}
            EOF
            """,
        )

    def test_release_stamp_generates_expected_json_contract(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "release-stamp.json"
            completed = run_script(
                COMMON_ROOT / "release-stamp-v1.0.0.sh",
                [str(output), "prd", "main", "abcdef123456", "pipeline-name", "service:api,team:platform"],
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            payload = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(payload["environment"], "prd")
            self.assertEqual(payload["branch"], "main")
            self.assertEqual(payload["commit"], "abcdef123456")
            self.assertEqual(payload["pipeline"], "pipeline-name")
            self.assertIn("service:api", payload["tags"])
            self.assertIn("team:platform", payload["tags"])
            self.assertIn("createdUtc", payload)

    def test_generate_sbom_creates_json_output_with_syft_stub(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            bin_dir = temp_path / "bin"
            bin_dir.mkdir()
            self.make_auxiliary_stubs(bin_dir)
            output = temp_path / "sbom.json"
            completed = run_script(
                COMMON_ROOT / "generate-sbom-v1.0.0.sh",
                ["example.azurecr.io/repo:tag", str(output)],
                cwd=temp_path,
                env=self.make_env(bin_dir),
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            payload = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(payload["artifacts"][0]["name"], "pkg-a")

    def test_terraform_plan_emits_plan_and_checksum(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            bin_dir = temp_path / "bin"
            work_dir = temp_path / "workspace"
            bin_dir.mkdir()
            work_dir.mkdir()
            self.make_terraform_stub(bin_dir)
            terraform_scripts = self.copy_terraform_scripts(temp_path)
            completed = run_script(
                terraform_scripts / "terraform-plan-v1.0.0.sh",
                [str(work_dir), "tfplan"],
                cwd=temp_path,
                env=self.make_env(bin_dir),
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            self.assertTrue((work_dir / "tfplan").exists())
            self.assertTrue((work_dir / "tfplan.sha256").exists())
            checksum = subprocess.run(
                ["shasum", "-a", "256", "-c", "tfplan.sha256"],
                cwd=work_dir,
                text=True,
                capture_output=True,
            )
            self.assertEqual(checksum.returncode, 0, checksum.stderr)

    def test_terraform_apply_blocks_without_review_approval(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            bin_dir = temp_path / "bin"
            work_dir = temp_path / "workspace"
            bin_dir.mkdir()
            work_dir.mkdir()
            self.make_terraform_stub(bin_dir)
            terraform_scripts = self.copy_terraform_scripts(temp_path)
            completed = run_script(
                terraform_scripts / "terraform-apply-v1.0.0.sh",
                [str(work_dir), "tfplan"],
                cwd=temp_path,
                env=self.make_env(bin_dir, TF_PLAN_REVIEW_APPROVED="false"),
            )
            self.assertEqual(completed.returncode, 1)
            self.assertIn("apply blocked: set TF_PLAN_REVIEW_APPROVED=true", completed.stdout)

    def test_terraform_apply_requires_approver_identity(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            bin_dir = temp_path / "bin"
            work_dir = temp_path / "workspace"
            bin_dir.mkdir()
            work_dir.mkdir()
            self.make_terraform_stub(bin_dir)
            terraform_scripts = self.copy_terraform_scripts(temp_path)
            completed = run_script(
                terraform_scripts / "terraform-apply-v1.0.0.sh",
                [str(work_dir), "tfplan"],
                cwd=temp_path,
                env=self.make_env(bin_dir, TF_PLAN_REVIEW_APPROVED="true"),
            )
            self.assertEqual(completed.returncode, 1)
            self.assertIn("apply blocked: TF_APPROVAL_BY must identify the approver", completed.stdout)

    def test_terraform_apply_uses_reviewed_plan_and_checksum(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            bin_dir = temp_path / "bin"
            work_dir = temp_path / "workspace"
            trace_file = temp_path / "terraform-apply.trace"
            bin_dir.mkdir()
            work_dir.mkdir()
            self.make_terraform_stub(bin_dir)
            terraform_scripts = self.copy_terraform_scripts(temp_path)
            (work_dir / "tfplan").write_text("stub plan\n", encoding="utf-8")
            checksum = subprocess.run(
                ["shasum", "-a", "256", "tfplan"],
                cwd=work_dir,
                text=True,
                capture_output=True,
                check=True,
            )
            (work_dir / "tfplan.sha256").write_text(checksum.stdout, encoding="utf-8")
            completed = run_script(
                terraform_scripts / "terraform-apply-v1.0.0.sh",
                [str(work_dir), "tfplan"],
                cwd=temp_path,
                env=self.make_env(
                    bin_dir,
                    TF_PLAN_REVIEW_APPROVED="true",
                    TF_APPROVAL_BY="approver@example.com",
                    TRACE_FILE=str(trace_file),
                ),
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            applied_args = trace_file.read_text(encoding="utf-8")
            self.assertIn("-input=false -auto-approve tfplan", applied_args)
            self.assertIn("applying with explicit approval by: approver@example.com", completed.stdout)

    def test_verify_image_requires_signature_configuration_in_strict_mode(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            bin_dir = temp_path / "bin"
            bin_dir.mkdir()
            self.make_docker_stub(bin_dir)
            completed = run_script(
                COMMON_ROOT / "verify-image-v1.0.0.sh",
                ["example.azurecr.io/repo:tag"],
                cwd=temp_path,
                env=self.make_env(bin_dir, IMAGE_VERIFY_MODE="strict"),
            )
            self.assertEqual(completed.returncode, 2)
            self.assertIn("Error: Signature verification required in strict mode", completed.stdout)

    def test_verify_image_passes_in_standard_mode_with_valid_sbom(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            bin_dir = temp_path / "bin"
            bin_dir.mkdir()
            self.make_docker_stub(bin_dir)
            self.make_auxiliary_stubs(bin_dir)
            sbom_path = temp_path / "sbom.json"
            sbom_path.write_text('{"artifacts": [{"name": "pkg-a"}]}', encoding="utf-8")
            completed = run_script(
                COMMON_ROOT / "verify-image-v1.0.0.sh",
                ["example.azurecr.io/repo:tag", "--verify-signature", "--verify-sbom"],
                cwd=temp_path,
                env=self.make_env(bin_dir, IMAGE_VERIFY_MODE="standard", SBOM_JSON_PATH=str(sbom_path)),
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            self.assertIn("Status: ✓ PASSED", completed.stdout)


if __name__ == "__main__":
    unittest.main()