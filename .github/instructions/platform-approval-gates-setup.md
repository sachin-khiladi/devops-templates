# Platform Approval Gates Setup Guide

## Overview

The Terraform apply templates (`job-terraform-apply-v1.0.0.yml` for ADO, `workflow-terraform-apply-v1.0.0.yml` for GitHub) are now hardened with **platform-enforced approval gates**. This guide explains how to configure these environments in your CI/CD platform to enable production-grade safety for Terraform deployments.

---

## GitHub Actions: Protected Environments

### Step 1: Create Repository Environments

1. Go to your GitHub repository
2. Navigate to **Settings** → **Environments**
3. Create environments matching your release targets:
   - `terraform-dev`
   - `terraform-staging` (or similar)
   - `terraform-prd`

### Step 2: Configure Required Reviewers for Production

For **`terraform-prd`** environment (critical):

1. Open the `terraform-prd` environment settings
2. Enable **Deployment branches and tags**
3. Select **Protected branches** and target `main` (enforces main-branch-only applies)
4. Under **Required reviewers**, enable this option
5. Add authorized approvers (e.g., infrastructure team, release managers)
6. Set **Dismiss stale pull request approvals** to enabled
7. Set **Require new approvals when new commits are pushed** to enabled
8. **Save protection rules**

For **`terraform-dev`** and **`terraform-staging`**:
- Optionally enable required reviewers for governance
- Or leave without reviewers for automatic approval (if appropriate for non-production)

### Step 3: Update Your Workflows

The template `workflow-terraform-apply-v1.0.0.yml` automatically generates environment names:

```yaml
jobs:
  terraform-apply:
    uses: your-org/your-template-repo/templates/github/terraform/workflow-terraform-apply-v1.0.0.yml@v1
    with:
      working_directory: infra
      release_environment: prd        # This maps to "terraform-prd" environment
      plan_review_approved: true
      approval_by: your-team@org.com
```

**The approval will now be enforced by GitHub before the job executes.**

### GitHub Environment Variables (Optional)

You can set environment-specific variables under each environment to inject secrets or configuration:

1. Go to environment settings
2. Add **Environment secrets** (for sensitive data like API keys)
3. Add **Environment variables** (for non-sensitive configuration)

Example:
```
TF_VAR_environment = prd
TF_VAR_region = eastus
```

---

## Azure DevOps: Deployment Environments with Checks

### Step 1: Create Environment Resources

1. Go to your ADO project
2. Navigate to **Pipelines** → **Environments**
3. Create environment resources for each release target:
   - `terraform-dev`
   - `terraform-staging` (or similar)
   - `terraform-prd`

### Step 2: Configure Approval Checks for Production

For **`terraform-prd`** environment (critical):

1. Open the `terraform-prd` environment
2. Click on **Approvals and checks** (gear icon)
3. Add **Approval** check:
   - Select **Required approvers**
   - Add authorized users (e.g., infrastructure team leads)
   - Set timeout (e.g., 24 hours) 
   - **Save**
4. Optionally add **Exclusive lock** to prevent parallel deployments:
   - Forces serial execution on this environment
   - Prevents race conditions in Terraform state

For **`terraform-dev`** and **`terraform-staging`**:
- Optionally add approvals for governance
- Or leave without checks for automatic deployment (if appropriate for non-production)

### Step 3: Update Your Pipelines

The template `job-terraform-apply-v1.0.0.yml` automatically creates deployment jobs bound to environments:

```yaml
stages:
- stage: Apply
  displayName: Terraform Apply
  jobs:
  - template: ../../../templates/ado/terraform/job-terraform-apply-v1.0.0.yml
    parameters:
      jobName: terraform_apply
      releaseEnvironment: prd  # This maps to "terraform-prd" environment
      planReviewApproved: true
      approvalBy: release-manager@contoso.com
```

**The approval will now be enforced by ADO before the deployment job executes.**

### ADO Variable Groups

Attach variable groups to environments for environment-specific secrets:

1. Go to environment settings
2. Click **Variable groups** 
3. Link existing variable groups (or create new ones)
4. Enable **Scope to environment** (makes them accessible only within this environment)

Example setup:
- Variable group: `terraform-prd-secrets` → Linked to `terraform-prd` environment
- Contains: `TF_VAR_api_key`, `ARM_CLIENT_ID`, etc.

---

## Safety Guarantees After Implementation

### GitHub Actions
✅ **Platform-enforced approval gate:** Apply job cannot execute until environment approvers review and approve  
✅ **Branch protection:** Production environments bound to `main` branch only  
✅ **Audit trail:** All approvals logged in GitHub Actions run history  
✅ **Secrets isolation:** Environment secrets never leak to unapproved jobs  

### Azure DevOps
✅ **Platform-enforced approval gate:** Deployment job cannot execute until approvers sign off  
✅ **Exclusive lock:** Prevents concurrent applies on production (state corruption risk)  
✅ **Branch protection:** Applied via conditional step guards in template  
✅ **Audit trail:** All approvals logged in ADO Release history  
✅ **Secrets isolation:** Variable groups scoped to environment  

---

## Best Practices

1. **Production approvers should include:**
   - Infrastructure/DevOps lead
   - Security team representative (recommended)
   - At least 2 people for mission-critical changes

2. **Non-production environments:**
   - `dev`: Allow automatic deployment (or single approver)
   - `staging`: Require approval (mimics production process)
   - `prd`: Require 2+ approvals + branch protection

3. **Approval timeout:**
   - ADO: Set 24–48 hours for enterprise workflows
   - GitHub: Adjust as needed; default is 30 days

4. **Revision management:**
   - Document approver changes in your team's change log
   - Rotate approvers periodically
   - Review environment configs quarterly

5. **Integration with plan review:**
   - Approver should **always** review the Terraform plan output before approving
   - Plan is published as artifact in both platforms
   - Verify no destructive changes before clicking "Approve"

---

## Troubleshooting

### GitHub: Workflow waits indefinitely for approval
- Check if `terraform-prd` environment exists
- Verify reviewers are added to the environment
- Ensure current user/service account is not in disabled state

### ADO: Deployment job shows "awaiting approval" but no prompt
- Verify environment exists in **Pipelines** → **Environments**
- Check **Approval and checks** are properly configured
- Navigate to the deployment approval queue to approve

### Skipped approvals due to conditions
- If release environment is `dev` and no approvers are configured, job proceeds immediately
- To enforce approvals on all environments, add approvers to every environment

---

## Reference

- [GitHub Environments Documentation](https://docs.github.com/en/actions/deployment/targeting-different-environments)
- [ADO Approvals and Checks](https://docs.microsoft.com/en-us/azure/devops/pipelines/release/approvals/approvals)
- [Terraform State Locking Best Practices](https://www.terraform.io/language/state/locking)
