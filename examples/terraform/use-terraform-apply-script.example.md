# Example: use common Terraform apply script

Use the language-agnostic Terraform apply template script from any pipeline:

```bash
chmod +x templates/terraform/terraform-apply-v1.0.0.sh
TF_PLAN_REVIEW_APPROVED=true \
TF_APPROVAL_BY=release-manager@contoso.com \
TF_REQUIRE_PLAN_FILE=true \
templates/terraform/terraform-apply-v1.0.0.sh infra tfplan
```

Apply is blocked unless reviewed-plan approval metadata is provided.
