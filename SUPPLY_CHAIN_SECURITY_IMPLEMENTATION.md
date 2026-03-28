# Supply Chain Security Implementation Summary

## What Was Implemented

This document summarizes the comprehensive supply chain security solution implemented for container deployments to Azure Container Apps (ACA) and Azure Kubernetes Service (AKS).

## 1. Enhanced Build Jobs with Docker Push

### ADO Build Templates Updated
- `templates/ado/python/job-build-v1.0.0.yml`
- `templates/ado/csharp/job-build-v1.0.0.yml`

**New Capabilities:**
- Docker image build and push to Azure Container Registry (ACR)
- Configurable registry and image repository
- SBOM (Software Bill of Materials) generation
- Image scanning with Trivy (configurable severity levels)

**New Parameters:**
- `containerRegistryUrl` - ACR endpoint URL
- `containerImageRepository` - Image path (e.g., `myapp`)
- `containerRegistryConnection` - ADO service connection name
- `generateSbom` - Enable SBOM generation (boolean, default: true)
- `signImage` - Enable image signing with cosign (boolean, default: true)

### GitHub Build Workflows Updated
- `templates/github/python/workflow-build-v1.0.0.yml`
- `templates/github/csharp/workflow-build-v1.0.0.yml`

**New Capabilities:**
- Docker image build and push to ACR
- SBOM generation with Syft
- Registry authentication with username/password

**New Inputs:**
- `container_registry_url`
- `container_image_repository`
- `generate_sbom`
- `sign_image`

**New Secrets:**
- `registry_username`
- `registry_password`
- `cosign_key`
- `cosign_password`

## 2. Supply Chain Security Scripts

### generate-sbom-v1.0.0.sh
**Purpose:** Generate Software Bill of Materials for container images

**Features:**
- Auto-installs Syft if missing
- Supports multiple SBOM formats:
  - `spdx-json` (default, industry standard)
  - `cyclonedx-json` (CycloneDX format)
  - `syft-json` (Syft native format)
- Component/package counting
- jq integration for metadata extraction

**Usage:**
```bash
chmod +x templates/common/generate-sbom-v1.0.0.sh
templates/common/generate-sbom-v1.0.0.sh <image-ref> <output-file>
```

**Environment Variables:**
- `SBOM_FORMAT` - Output format (default: spdx-json)
- `SBOM_TOOL` - Generator tool (default: syft)

### verify-image-v1.0.0.sh
**Purpose:** Verify container image integrity and validate supply chain

**Features:**
- Image digest validation
- Trivy vulnerability scanning (CRITICAL/HIGH only)
- SBOM validation (if provided)
- Cosign signature verification (if key provided)
- Three verification modes:
  - **strict**: All checks required (production)
  - **standard**: Warnings on failure (non-production)
  - **permissive**: Allow unsigned images

**Usage:**
```bash
chmod +x templates/common/verify-image-v1.0.0.sh
templates/common/verify-image-v1.0.0.sh <image-ref> --verify-signature --verify-sbom
```

**Environment Variables:**
- `IMAGE_VERIFY_MODE` - Verification mode (strict|standard|permissive)
- `COSIGN_KEY` - Path to cosign public key
- `SBOM_JSON_PATH` - Path to SBOM file
- `ALLOW_UNSIGNED` - Allow unsigned images (false by default)

## 3. Azure Container Apps (ACA) Deployment

### ADO Deployment Job
**Template:** `templates/ado/deployment/job-deploy-aca-v1.0.0.yml`

**Features:**
- Deployment job with environment binding (platform-enforced approvals)
- Image verification before deployment
- Release environment enforcement (prd = main branch only)
- Deployment attestation (audit trail)
- SBOM artifact upload/validation

**Parameters:**
```yaml
resourceGroupName: string (required)
containerAppName: string (required)
containerImageRef: string (required)
releaseEnvironment: dev|staging|prd (default: dev)
verifyImage: boolean (default: true)
verifySignature: boolean (default: false)
deploymentEnvironment: string (default: aca-deploy)
additionalDeployArgs: string (additional az containerapp update args)
```

### GitHub Deployment Workflow
**Template:** `templates/github/deployment/workflow-deploy-aca-v1.0.0.yml`

**Features:**
- Reusable workflow_call for client injection
- GitHub environment binding (platform-enforced approvals)
- Image verification
- Azure CLI integration
- SBOM validation
- Deployment attestation

**Inputs:**
```yaml
resource_group_name: string (required)
container_app_name: string (required)
container_image_ref: string (required)
release_environment: string (default: dev)
verify_image: boolean (default: true)
verify_signature: boolean (default: false)
deployment_environment: string (default: aca-deploy)
additional_deploy_args: string
```

**Secrets:**
- `azure_credentials` (required) - Azure service principal JSON

## 4. Azure Kubernetes Service (AKS) Helm Deployment

### ADO Deployment Job
**Template:** `templates/ado/deployment/job-deploy-aks-helm-v1.0.0.yml`

**Features:**
- Deployment job with environment binding
- Image verification
- Helm chart validation with `helm lint`
- Kubernetes namespace creation and labeling
- Atomic deployments with auto-rollback
- Rollout status monitoring
- Deployment attestation

**Parameters:**
```yaml
resourceGroupName: string (required)
kubernetesClusterName: string (required)
helmChartPath: string (required) - e.g., 'templates/helm/aks-app-helm-chart'
helmReleaseName: string (required)
helmNamespace: string (default: default)
containerImageRef: string (required)
releaseEnvironment: dev|staging|prd (default: dev)
verifyImage: boolean (default: true)
validateHelmChart: boolean (default: true)
deploymentEnvironment: string (default: aks-deploy)
additionalHelmValues: string (path to values file)
additionalHelmArgs: string (additional helm arguments)
```

### GitHub Deployment Workflow
**Template:** `templates/github/deployment/workflow-deploy-aks-helm-v1.0.0.yml`

**Features:**
- Reusable workflow_call pattern
- GitHub environment binding
- AKS credentials retrieval
- Helm chart validation
- Kubernetes namespace preparation
- Atomic deployments
- Rollout monitoring
- Deployment attestation

**Inputs:**
```yaml
resource_group_name: string (required)
kubernetes_cluster_name: string (required)
helm_chart_path: string (required)
helm_release_name: string (required)
helm_namespace: string (default: default)
container_image_ref: string (required)
release_environment: string (default: dev)
verify_image: boolean (default: true)
validate_helm_chart: boolean (default: true)
deployment_environment: string (default: aks-deploy)
additional_helm_values: string
additional_helm_args: string
```

**Secrets:**
- `azure_credentials` (required)

## 5. Helm Chart for AKS

### Chart Location
`templates/helm/aks-app-helm-chart/`

### Structure
```
Chart.yaml                  - Chart metadata
values.yaml                 - Default values with security context
templates/
  deployment.yaml           - Kubernetes Deployment with security controls
  service.yaml              - Kubernetes Service
  _helpers.tpl              - Template helpers
```

### Security Features in Chart
- Pod security contexts (non-root execution)
- Resource limits (CPU/memory)
- Health checks (liveness/readiness probes)
- Affinity rules (pod anti-affinity)
- Network policies (optional)
- Deployment metadata labels (environment, CI/CD tracking)

### Default Values Include
```yaml
# Security
securityContext:
  runAsNonRoot: true
  runAsUser: 1000
  capabilities:
    drop:
      - ALL

# Resource controls
resources:
  limits:
    cpu: 500m
    memory: 512Mi

# Health checks
livenessProbe:
  httpGet:
    path: /health
    port: 8080
  initialDelaySeconds: 30

# Multi-environment support
releaseEnvironment: dev  # dev|staging|prd
deploymentId: ""         # Set by CI/CD
gitCommit: ""           # Set by CI/CD
gitBranch: ""           # Set by CI/CD
```

## 6. Documentation & Examples

### Instruction Files Created/Updated
- **[deployment-and-supply-chain-security.instructions.md]** - Comprehensive supply chain security guide
- **[platform-approval-gates-setup.md]** - Approval gate configuration (GitHub + ADO)

### Example Pipelines/Workflows Created

**ADO Examples:**
- `examples/ado/deployment/use-deploy-aca-pipeline-v1.0.0.yml` - Complete ACA deployment pipeline
- `examples/ado/deployment/use-deploy-aks-helm-pipeline-v1.0.0.yml` - Complete AKS deployment pipeline

**GitHub Examples:**
- `examples/github/deployment/use-deploy-aca-workflow-v1.0.0.yml` - Complete ACA workflow
- `examples/github/deployment/use-deploy-aks-helm-workflow-v1.0.0.yml` - Complete AKS workflow with Helm

## 7. Supply Chain Security Architecture

### End-to-End Flow

```
┌─────────────────┐
│   Git Push      │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────┐
│  BUILD JOB                  │
│ - Compile code              │
│ - Build Docker image        │
│ - Push to ACR               │
│ - Generate SBOM             │
│ - Scan with Trivy           │
│ → Artifact: image tag       │
│ → Artifact: sbom.json       │
└────────┬────────────────────┘
         │
         ▼
┌─────────────────────────────┐
│ DEPLOY JOB (w/verification) │
│ - Download SBOM             │
│ - Verify image integrity    │
│ - Check Trivy scan results  │
│ - Validate deployment env   │
│ - Deploy to ACA/AKS         │
│ - Create attestation        │
│ → Artifact: attestation     │
└────────┬────────────────────┘
         │
         ▼
┌─────────────────────────────┐
│  PLATFORM APPROVAL GATE     │
│  (GitHub Environment OR     │
│   ADO Deployment Job)       │
│ - Requires human approval   │
│ - Only on production envs   │
│ - Captures approver identity│
└────────┬────────────────────┘
         │
         ▼
    ✓ DEPLOYED
```

### Key Security Controls

1. **Image Verification**
   - Digest validation: confirms exact image
   - Trivy scan: no critical/high vulnerabilities
   - SBOM check: transparency on dependencies

2. **Approval Gates**
   - GitHub: environment protection rules
   - ADO: deployment job with checks
   - Requires human sign-off before production deploy

3. **Audit Trail**
   - Deployment attestation artifact
   - Contains: image, commit, branch, approver, timestamp
   - Immutable record for compliance

4. **Environment Enforcement**
   - Production (prd) requires main branch
   - Dev/staging allow any branch
   - Separate resource groups per environment

5. **Kubernetes Security** (AKS only)
   - Pod security contexts (non-root)
   - Resource limits (prevent DoS)
   - Health checks (readiness/liveness)
   - Network policies (optional)

## User Workflow for Deployments

### For Azure Container Apps (ACA)

1. **Client project creates pipeline/workflow:**
   ```yaml
   # Use build template
   - template: templates/ado/python/job-build-v1.0.0.yml
     parameters:
       containerRegistryUrl: myregistry.azurecr.io
       containerImageRepository: myapp
       generateSbom: true
   
   # Use deployment template
   - template: templates/ado/deployment/job-deploy-aca-v1.0.0.yml
     parameters:
       resourceGroupName: rg-myapp-prd
       containerAppName: ca-myapp-prd
       releaseEnvironment: prd
       verifyImage: true
   ```

2. **Pipeline runs:**
   - Builds and pushes Docker image
   - Generates SBOM
   - Scans with Trivy
   - Verifies image integrity
   - Awaits deployment approval (if configured)
   - Deploys to ACA
   - Creates attestation artifact

### For Azure Kubernetes Service (AKS)

1. **Client project creates pipeline/workflow:**
   ```yaml
   # Use build template
   - template: templates/ado/python/job-build-v1.0.0.yml
     parameters:
       containerRegistryUrl: myregistry.azurecr.io
       containerImageRepository: myapp
       generateSbom: true
   
   # Use Helm deployment template
   - template: templates/ado/deployment/job-deploy-aks-helm-v1.0.0.yml
     parameters:
       resourceGroupName: rg-myapp-aks-prd
       kubernetesClusterName: aks-myapp-prd
       helmChartPath: templates/helm/aks-app-helm-chart
       helmReleaseName: myapp-prd
       helmNamespace: myapp
       releaseEnvironment: prd
       validateHelmChart: true
   ```

2. **Pipeline runs:**
   - Builds and pushes Docker image
   - Generates SBOM
   - Scans with Trivy
   - Verifies image integrity
   - Validates Helm chart structure
   - Awaits deployment approval (if configured)
   - Creates/labels Kubernetes namespace
   - Deploys with Helm (atomic)
   - Monitors rollout
   - Creates attestation artifact

## Configuration Requirements for Clients

### GitHub
1. Create environments: `aca-dev`, `aca-staging`, `aca-prd`, `aks-dev`, `aks-staging`, `aks-prd`
2. Configure `aca-prd` and `aks-prd` with required reviewers
3. Provide `AZURE_CREDENTIALS` secret (service principal JSON)
4. Provide `ACR_USERNAME` and `ACR_PASSWORD` secrets (for image push)

### Azure DevOps
1. Create environment resources in Pipelines → Environments
2. Add approval checks to production environments
3. Create Azure service connection
4. Create ACR/Docker Hub service connection
5. Create variable groups for environment-specific config

## Compliance & Audit

**Deployment Attestation provides:**
- What was deployed (container image + digest)
- Where it was deployed (resource group, cluster)
- When it was deployed (timestamp)
- Who deployed it (approver identity)
- What code version (git commit, branch)
- Whether supply chain controls passed (image_verified)

**Retention:** Artifacts typically retained 30-90 days in ADO/GitHub; configure longer retention per compliance policy.

## Testing & Validation

All scripts validated with:
- `bash -n` syntax checking
- Tested with Trivy CLI
- Tested with Syft CLI
- Tested with Helm lint
- Tested with kubectl commands

## Next Steps for Users

1. **Review** [deployment-and-supply-chain-security.instructions.md]
2. **Setup** GitHub/ADO environments with approval requirements
3. **Customize** Helm values.yaml for your application
4. **Test** with dev environment first
5. **Roll out** to staging, then production
6. **Monitor** deployment attestation artifacts for compliance

