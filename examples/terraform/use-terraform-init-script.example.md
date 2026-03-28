# Example: use common Terraform init script

Use the language-agnostic Terraform init template script from any pipeline:

```bash
chmod +x templates/terraform/terraform-init-v1.0.0.sh
TF_BACKEND_CONFIG_FILE=infra/backend.dev.hcl TF_INIT_ARGS="-upgrade" templates/terraform/terraform-init-v1.0.0.sh infra
```
