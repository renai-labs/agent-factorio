# infra/aws

Terraform for the role that publishes the template catalog.

| File      | Contents                                                                                           |
| --------- | -------------------------------------------------------------------------------------------------- |
| `main.tf` | The template sync role: the sync workflow (`templates.yml`) writes covers under `templates/covers/` and assets under `templates/assets/`, and replaces `templates/catalog.json` in the assets bucket |

```
templates.yml (environment catalog) ──OIDC──▶ agent-factorio-template-sync role ──s3 cp──▶ assets bucket templates/covers/*, templates/assets/*, templates/catalog.json ──▶ cdn.useren.ai ──▶ Ren
```

## Rules

1. The repository names no account. The backend and the variable values come from outside. Do not put `terraform.tfvars` in git.
2. Apply by hand from a workstation. Do not run Terraform in CI: its output is public in this repository.
3. Another stack owns the assets bucket. This stack refers to it, and adds only the role and its policy.

## Apply

```sh
terraform init -backend-config="bucket=<state bucket>" -backend-config="key=<key>" \
  -backend-config="region=<region>" -backend-config="dynamodb_table=<lock table>"
terraform plan -out=plan && terraform apply plan
```

The variables are in `variables.tf`. `github_repository` is the repository as the OIDC subject names it: `renai-labs@249728098/agent-factorio@1483280711`.

## GitHub environment

The sync job runs in the environment that `github_environment` names (`catalog`). Allow only the `main` branch to deploy to it.

| Kind     | Name                         | Value                           |
| -------- | ---------------------------- | ------------------------------- |
| Secret   | `AWS_TEMPLATE_SYNC_ROLE_ARN` | output `template_sync_role_arn` |
| Variable | `AWS_REGION`                 | `region`                        |
| Variable | `ASSETS_BUCKET`              | `assets_bucket`                 |
