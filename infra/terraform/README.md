# Terraform module — `ipv4-reclaim-agent`

Deploys the agent as a scheduled Lambda. Read-only by default; pass
`-var enable_reclaim=true` to additionally attach the reclaim policy.

## Quickstart

```bash
cd infra/terraform

# Create a placeholder zip so Terraform can plan. Step 5 replaces this with
# the real Lambda package.
zip placeholder.zip ../../README.md

terraform init
terraform plan  -var profile=my-profile -var region=us-east-1
terraform apply -var profile=my-profile -var region=us-east-1
```

## Variables

| Name | Default | Notes |
|---|---|---|
| `name_prefix` | `ipv4-reclaim` | Prefix on every resource name. |
| `region` | `us-east-1` | Deployment region. |
| `profile` | `null` | AWS named profile. |
| `enable_reclaim` | `false` | Attach the destructive policy. |
| `schedule_expression` | `rate(1 day)` | EventBridge expression. |
| `tags` | `{ManagedBy=..., Project=...}` | Resource tags. |

## Outputs

`role_arn`, `lambda_function_name`, `sns_topic_arn`.

## Notes

* The IAM policies are read from `../../iam/*.json` so they stay in sync
  with the policies documented in the repo root.
* For multi-account, run this in each account or wrap it in a CloudFormation
  StackSet via `terraform_remote_state`.
