# Example: use common Terraform plan script

Use the language-agnostic Terraform plan template script from any pipeline:

```bash
chmod +x templates/terraform/terraform-plan-v1.0.0.sh
TF_FMT_CHECK=true \
TF_VALIDATE=true \
TF_VAR_FILE=infra/dev.auto.tfvars \
TF_PLAN_ARGS="-lock-timeout=300s" \
templates/terraform/terraform-plan-v1.0.0.sh infra tfplan
```

The script generates `tfplan` and `tfplan.sha256` for downstream review and approval.
