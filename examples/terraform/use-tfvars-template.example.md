# Example: tfvars template usage

Use the variable template as a starting point for environment files.

```bash
cp templates/terraform/terraform.auto.tfvars.template-v1.0.0 infra/dev.auto.tfvars
terraform plan -var-file=infra/dev.auto.tfvars -input=false
```
