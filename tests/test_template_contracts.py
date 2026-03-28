from __future__ import annotations

import re
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]


class TemplateContractTests(unittest.TestCase):
    def read_text(self, relative_path: str) -> str:
        return (REPO_ROOT / relative_path).read_text(encoding="utf-8")

    def test_build_templates_publish_release_stamp_and_sbom_artifacts(self) -> None:
        build_templates = [
            "templates/ado/python/job-build-v1.0.0.yml",
            "templates/ado/csharp/job-build-v1.0.0.yml",
            "templates/github/python/workflow-build-v1.0.0.yml",
            "templates/github/csharp/workflow-build-v1.0.0.yml",
        ]
        for template in build_templates:
            with self.subTest(template=template):
                content = self.read_text(template)
                self.assertIn("release-stamp", content)
                self.assertIn("sbom", content)
                self.assertRegex(content, r"ImageTraceTag|IMAGE_TRACE_TAG")
                self.assertNotRegex(content, r"(^\s*latest\s*$|:latest\b)", msg=f"mutable latest tag found in {template}")

    def test_terraform_templates_reference_plan_and_checksum_artifacts(self) -> None:
        ado_plan = self.read_text("templates/ado/terraform/job-terraform-plan-v1.0.0.yml")
        ado_apply = self.read_text("templates/ado/terraform/job-terraform-apply-v1.0.0.yml")
        github_plan = self.read_text("templates/github/terraform/workflow-terraform-plan-v1.0.0.yml")
        github_apply = self.read_text("templates/github/terraform/workflow-terraform-apply-v1.0.0.yml")

        self.assertIn("terraform-plan", ado_plan)
        self.assertIn("terraform-plan-checksum", github_plan)
        self.assertIn("Download Terraform Plan Checksum", ado_apply)
        self.assertIn("Download Terraform Plan Checksum", github_apply)
        self.assertRegex(ado_apply, r"environment:\s*terraform-\$\{\{ parameters.releaseEnvironment \}\}")
        self.assertRegex(github_apply, r"name:\s*terraform-\$\{\{ inputs.release_environment \}\}")

    def test_deployment_templates_publish_attestation_and_verify_images(self) -> None:
        deployment_templates = [
            "templates/ado/deployment/job-deploy-aca-v1.0.0.yml",
            "templates/ado/deployment/job-deploy-aks-helm-v1.0.0.yml",
            "templates/github/deployment/workflow-deploy-aca-v1.0.0.yml",
            "templates/github/deployment/workflow-deploy-aks-helm-v1.0.0.yml",
        ]
        for template in deployment_templates:
            with self.subTest(template=template):
                content = self.read_text(template)
                self.assertIn("verify-image-v1.0.0.sh", content)
                self.assertIn("deployment-attestation", content)
                self.assertNotRegex(content, r":latest\b", msg=f"mutable latest tag found in {template}")

    def test_example_files_stay_aligned_with_current_template_versions(self) -> None:
        example_files = {
            "examples/ado/terraform/use-terraform-pipeline-v1.0.0.yml": [
                "job-terraform-init-v1.0.0.yml",
                "job-terraform-plan-v1.0.0.yml",
                "job-terraform-apply-v1.0.0.yml",
            ],
            "examples/github/terraform/use-terraform-workflow-v1.0.0.yml": [
                "workflow-terraform-init-v1.0.0.yml",
                "workflow-terraform-plan-v1.0.0.yml",
                "workflow-terraform-apply-v1.0.0.yml",
            ],
            "examples/ado/deployment/use-deploy-aca-pipeline-v1.0.0.yml": ["job-deploy-aca-v1.0.0.yml"],
            "examples/ado/deployment/use-deploy-aks-helm-pipeline-v1.0.0.yml": ["job-deploy-aks-helm-v1.0.0.yml"],
            "examples/github/deployment/use-deploy-aca-workflow-v1.0.0.yml": ["workflow-deploy-aca-v1.0.0.yml"],
            "examples/github/deployment/use-deploy-aks-helm-workflow-v1.0.0.yml": ["workflow-deploy-aks-helm-v1.0.0.yml"],
        }
        for example_file, expected_refs in example_files.items():
            with self.subTest(example=example_file):
                content = self.read_text(example_file)
                for expected_ref in expected_refs:
                    self.assertIn(expected_ref, content)

    def test_helm_chart_defaults_require_explicit_traceable_tag(self) -> None:
        values = self.read_text("templates/helm/aks-app-helm-chart/values.yaml")
        self.assertIn('tag: "replace-with-traceable-tag"', values)
        self.assertNotIn('tag: "latest"', values)


if __name__ == "__main__":
    unittest.main()