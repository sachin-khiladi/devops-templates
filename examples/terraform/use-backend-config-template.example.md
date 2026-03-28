# Example: backend config template usage

Use the backend template to provide environment-specific state settings in CI.

```bash
cp templates/terraform/backend-config-template-v1.0.0.hcl infra/backend.dev.hcl
terraform init -backend-config=infra/backend.dev.hcl -input=false
```
