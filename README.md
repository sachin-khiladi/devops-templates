# DevOps Template Repository (Reusable Only)

This repository provides **client-reusable templates** for:
- GitHub Actions workflows
- Azure DevOps YAML pipelines
- Terraform CI/CD supporting templates
- Container application builds (Python/CSharp)
- Secure deployments to Azure Container Apps (ACA) and Azure Kubernetes Service (AKS)

All templates include **supply chain security controls** to prevent deployment-time attacks:
- Image integrity verification (Trivy scanning + SBOM validation)
- Platform-enforced approval gates
- Deployment attestation for audit trails
- Kubernetes security policies

It intentionally contains **templates and examples only** (no app/runtime consumption code).

## Agent Ecosystem

The repository defines 3 user-invokable custom agents:

- `devops-github-agent` → GitHub templates and examples
- `devops-ado-agent` → Azure DevOps templates and examples
- `terraform-agent` → Terraform-focused templates and integration examples

Location:
- `.github/agents/devops-github-agent.agent.md`
- `.github/agents/devops-ado-agent.agent.md`
- `.github/agents/terraform-agent.agent.md`

All three are configured as **`user-invocable: true`**.

## Separation and Non-Interference

Template ownership is folder-based to prevent interference:

- `templates/github/**` → GitHub workflow templates
- `templates/ado/**` → Azure DevOps templates
- `templates/terraform/**` → Terraform supporting templates/contracts
- `templates/common/**` → shared cross-platform CI/CD scripts (security scan, release stamp)

Technology variants are organized by folders (for example `python/` and `csharp/`) so Python and CSharp templates stay isolated and reusable.

Examples are also separated:

- `examples/github/**`
- `examples/ado/**`
- `examples/terraform/**`

All Azure DevOps templates are kept in `templates/ado/**`.

## Terraform Across GitHub and ADO

Terraform templates are language agnostic and stored only under `templates/terraform/**`.
GitHub and Azure DevOps templates should call these common Terraform scripts locally.

## Shared Deployment Controls

All deployment-oriented templates use shared controls:
- `templates/common/docker-trivy-scan-v1.0.0.sh` for container image scanning (Trivy)
- `templates/common/release-stamp-v1.0.0.sh` for release metadata stamping with tags
- production release enforcement from `main` branch only

## Every Template Has an Example

This repo includes usage examples for:
- shared Terraform scripts
- Terraform support templates
- Python and CSharp platform build templates

## Current Template Inventory

### GitHub
- `templates/github/python/workflow-build-v1.0.0.yml`
- `templates/github/csharp/workflow-build-v1.0.0.yml`
- `templates/github/terraform/workflow-terraform-init-v1.0.0.yml`
- `templates/github/terraform/workflow-terraform-plan-v1.0.0.yml`
- `templates/github/terraform/workflow-terraform-apply-v1.0.0.yml`
- `templates/github/deployment/workflow-deploy-aca-v1.0.0.yml`
- `templates/github/deployment/workflow-deploy-aks-helm-v1.0.0.yml`

Examples:
- `examples/github/python/use-workflow-build-v1.0.0.yml`
- `examples/github/csharp/use-workflow-build-v1.0.0.yml`
- `examples/github/terraform/use-terraform-workflow-v1.0.0.yml`
- `examples/github/deployment/use-deploy-aca-workflow-v1.0.0.yml`
- `examples/github/deployment/use-deploy-aks-helm-workflow-v1.0.0.yml`

### Azure DevOps
- `templates/ado/python/job-build-v1.0.0.yml`
- `templates/ado/csharp/job-build-v1.0.0.yml`
- `templates/ado/terraform/job-terraform-init-v1.0.0.yml`
- `templates/ado/terraform/job-terraform-plan-v1.0.0.yml`
- `templates/ado/terraform/job-terraform-apply-v1.0.0.yml`
- `templates/ado/deployment/job-deploy-aca-v1.0.0.yml`
- `templates/ado/deployment/job-deploy-aks-helm-v1.0.0.yml`

Examples:
- `examples/ado/python/use-job-build-v1.0.0.yml`
- `examples/ado/csharp/use-job-build-v1.0.0.yml`
- `examples/ado/terraform/use-terraform-pipeline-v1.0.0.yml`
- `examples/ado/deployment/use-deploy-aca-pipeline-v1.0.0.yml`
- `examples/ado/deployment/use-deploy-aks-helm-pipeline-v1.0.0.yml`

### Terraform Support
- `templates/terraform/backend-config-template-v1.0.0.hcl`
- `templates/terraform/terraform.auto.tfvars.template-v1.0.0`
- `templates/terraform/terraform-init-v1.0.0.sh`
- `templates/terraform/terraform-plan-v1.0.0.sh`
- `templates/terraform/terraform-apply-v1.0.0.sh`

### Common CI/CD & Security Controls
- `templates/common/docker-trivy-scan-v1.0.0.sh` (container image vulnerability scanning)
- `templates/common/release-stamp-v1.0.0.sh` (release metadata generation)
- `templates/common/generate-sbom-v1.0.0.sh` (Software Bill of Materials generation)
- `templates/common/verify-image-v1.0.0.sh` (image integrity verification with supply chain controls)

### Helm Charts for AKS
- `templates/helm/aks-app-helm-chart/` (reusable Helm chart for AKS deployments with security labels)

## Generate ADO Templates

The generator script creates ADO templates in technology folders under `templates/ado/`.

Python templates:

```bash
./scripts/generate_templates.py --jobs build --technology python --version 1.0.0
```

CSharp templates:

```bash
./scripts/generate_templates.py --jobs build --technology csharp --version 1.0.0
```

Output path:
- `templates/ado/<technology>/<kind>-<name>-v<version>.yml`

## Local Validation

Run the fast static validation harness:

```bash
python3 tests/run_static_validations.py
```

Run the deterministic local artifact and template contract tests:

```bash
python3 -m unittest discover -s tests -p 'test_*.py'
```

The current local suite is designed to avoid live Azure dependencies. It validates:
- shell script syntax and optional shellcheck
- YAML parsing/lint when available
- Helm chart lint when available
- artifact contracts for `release-stamp.json`, `sbom.json`, Terraform plan/checksum, and deployment metadata
- template contracts for ADO, GitHub, Terraform, deployment, and Helm examples

## Production Release Policy

For all CI/CD templates:
- if `releaseEnvironment` / `release_environment` is `prd`, execution is allowed only from the `main` branch.

## Terraform Review + Approval Flow

Terraform templates are designed for explicit review and client extensibility:
- `terraform-init-v1.0.0.sh`: supports backend config and extra init args.
- `terraform-plan-v1.0.0.sh`: supports fmt/validate toggles, var-file, extra plan args, and emits `tfplan.sha256`.
- `terraform-apply-v1.0.0.sh`: requires `TF_PLAN_REVIEW_APPROVED=true` and `TF_APPROVAL_BY`, verifies plan checksum when present, and applies reviewed plan.

Client projects should inject Terraform using reusable YAML templates:
- Azure DevOps: call `templates/ado/terraform/job-terraform-init-v1.0.0.yml`, `job-terraform-plan-v1.0.0.yml`, `job-terraform-apply-v1.0.0.yml`
- GitHub: call `templates/github/terraform/workflow-terraform-init-v1.0.0.yml`, `workflow-terraform-plan-v1.0.0.yml`, `workflow-terraform-apply-v1.0.0.yml`

## Platform-Enforced Approval Gates

The Terraform apply templates are hardened with **platform-enforced approval gates** for production safety:

- **GitHub Actions**: Apply job runs in protected `environment` context (e.g., `terraform-prd`). Execution requires approvals configured on that environment.
- **Azure DevOps**: Apply job is a `deployment` job bound to an ADO environment. Execution requires approval checks configured on that environment.

This ensures **no Terraform apply can execute without platform approval**, preventing accidental or unauthorized infrastructure changes.

## Container Build, Push & Deployment

### Build & Push Workflow

All build jobs support secure container image builds with supply chain controls:

**Python Build:**
```yaml
- template: templates/ado/python/job-build-v1.0.0.yml
  parameters:
    pythonVersion: '3.11'
    containerRegistryUrl: '$(containerRegistry)'
    containerImageRepository: 'myapp'
    containerRegistryConnection: 'AzureContainerRegistry'
    generateSbom: true  # Generate SBOM for transparency
```

**CSharp Build:**
```yaml
- template: templates/ado/csharp/job-build-v1.0.0.yml
  parameters:
    dotnetVersion: '8.0.x'
    containerRegistryUrl: '$(containerRegistry)'
    containerImageRepository: 'myapp'
    generateSbom: true
```

**Build Job Features:**
- Docker image build and push to ACR
- Multi-stage Docker support
- Trivy vulnerability scanning (CRITICAL/HIGH severity)
- SBOM generation with Syft
- Release metadata stamping (branch, commit, environment)
- Production release enforcement (main branch only)

### Deployment Options

#### Azure Container Apps (ACA)

Use `job-deploy-aca-v1.0.0.yml` (ADO) or `workflow-deploy-aca-v1.0.0.yml` (GitHub) for serverless container deployments.

**Features:**
- Image integrity verification before deployment
- Release environment enforcement
- Deployment attestation (audit trail)
- Platform-enforced approval gates

**Example:**
```yaml
# ADO
- template: templates/ado/deployment/job-deploy-aca-v1.0.0.yml
  parameters:
    resourceGroupName: 'rg-myapp-prd'
    containerAppName: 'ca-myapp-prd'
    containerImageRef: '$(containerRegistry)/myapp:$(Build.Repository.Name)-$(Build.BuildId)-$(Build.SourceVersion)'
    releaseEnvironment: 'prd'
    verifyImage: true
    deploymentEnvironment: 'aca-prd'

# GitHub
- uses: your-org/templates/github/deployment/workflow-deploy-aca-v1.0.0.yml@v1
  with:
    resource_group_name: rg-myapp-prd
    container_app_name: ca-myapp-prd
    container_image_ref: ${{ env.IMAGE_REF }}
    release_environment: prd
    verify_image: true
    deployment_environment: aca-prd
  secrets:
    azure_credentials: ${{ secrets.AZURE_CREDENTIALS }}
```

#### Azure Kubernetes Service (AKS) with Helm

Use `job-deploy-aks-helm-v1.0.0.yml` (ADO) or `workflow-deploy-aks-helm-v1.0.0.yml` (GitHub) for Kubernetes deployments.

**Features:**
- Image integrity verification
- Helm chart validation and linting
- Kubernetes namespace preparation with labels
- Atomic deployments with auto-rollback
- Rollout status monitoring
- Deployment attestation

**Example:**
```yaml
# ADO
- template: templates/ado/deployment/job-deploy-aks-helm-v1.0.0.yml
  parameters:
    resourceGroupName: 'rg-myapp-aks-prd'
    kubernetesClusterName: 'aks-myapp-prd'
    helmChartPath: 'templates/helm/aks-app-helm-chart'
    helmReleaseName: 'myapp-prd'
    helmNamespace: 'myapp'
    containerImageRef: '$(containerRegistry)/myapp:$(Build.Repository.Name)-$(Build.BuildId)-$(Build.SourceVersion)'
    releaseEnvironment: 'prd'
    verifyImage: true
    validateHelmChart: true
    deploymentEnvironment: 'aks-prd'
    additionalHelmArgs: '--atomic --timeout 15m'

# GitHub
- uses: your-org/templates/github/deployment/workflow-deploy-aks-helm-v1.0.0.yml@v1
  with:
    resource_group_name: rg-myapp-aks-prd
    kubernetes_cluster_name: aks-myapp-prd
    helm_chart_path: templates/helm/aks-app-helm-chart
    helm_release_name: myapp-prd
    helm_namespace: myapp
    container_image_ref: ${{ env.IMAGE_REF }}
    release_environment: prd
    verify_image: true
    validate_helm_chart: true
    deployment_environment: aks-prd
    additional_helm_args: --atomic --timeout 15m
  secrets:
    azure_credentials: ${{ secrets.AZURE_CREDENTIALS }}
```

## Supply Chain Security Controls

### Image Integrity Verification

All deployments include **image verification** using `templates/common/verify-image-v1.0.0.sh`:

**Verification Steps:**
1. Image digest validation (ensure correct image)
2. Trivy vulnerability scan (CRITICAL/HIGH severity)
3. SBOM (Software Bill of Materials) validation
4. Signature verification (if cosign key provided)

**Modes:**
- **strict**: All checks must pass (production)
- **standard**: Checks with warnings (non-production)
- **permissive**: Allow unsigned images (not recommended)

### SBOM (Software Bill of Materials)

SBOM is generated during build when `generateSbom: true`:

```yaml
- template: templates/ado/python/job-build-v1.0.0.yml
  parameters:
    generateSbom: true  # Generates sbom.json artifact
```

SBOM provides:
- Complete list of packages in container image
- License compliance information
- Vulnerability tracking across layers
- Supply chain transparency for audits

**Tools Used:**
- Syft (primary SBOM generator)
- Trivy (fallback/supplement)

### Deployment Attestation

Every deployment creates an attestation artifact with:
```json
{
  "deployment_type": "azure-container-apps|aks-helm",
  "container_image": "registry/app:digest",
  "release_environment": "dev|staging|prd",
  "deployed_by": "user@org.com",
  "git_commit": "hash",
  "git_branch": "main",
  "image_verified": true,
  "timestamp": "2024-03-26T14:30:00Z"
}
```

**Location:**
- **ADO:** `deployment-attestation` pipeline artifact
- **GitHub:** `deployment-attestation` workflow artifact

**Use Case:** Compliance audit trail, incident investigation, change tracking.

## Complete Workflow Examples

See `examples/ado/deployment/` and `examples/github/deployment/` for complete, production-ready pipeline and workflow examples:

**ADO Examples:**
- `use-deploy-aca-pipeline-v1.0.0.yml` - Deploy to ACA across dev/staging/prd
- `use-deploy-aks-helm-pipeline-v1.0.0.yml` - Deploy to AKS with Helm across environments

**GitHub Examples:**
- `use-deploy-aca-workflow-v1.0.0.yml` - Deploy to ACA with platform approval gates
- `use-deploy-aks-helm-workflow-v1.0.0.yml` - Deploy to AKS with Helm and strict supply chain controls

## Documentation & Best Practices

See instruction files for detailed guidance:

- [**Deployment & Supply Chain Security**](.github/instructions/deployment-and-supply-chain-security.instructions.md) - Complete guide to secure deployments, SBOM, attestation, and AKS Helm deployments
- [**Platform Approval Gates Setup**](.github/instructions/platform-approval-gates-setup.md) - Configure GitHub/ADO approval gates for production safety
- [**ADO Template Best Practices**](.github/instructions/ado-template-best-practices.instructions.md) - Azure DevOps template standards
- [**GitHub Workflow Best Practices**](.github/instructions/github-template-best-practices.instructions.md) - GitHub Actions standards
- [**Terraform Best Practices**](.github/instructions/terraform-template-best-practices.instructions.md) - Terraform CI/CD standards
