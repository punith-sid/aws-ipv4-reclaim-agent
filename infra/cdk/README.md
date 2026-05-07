# AWS CDK app — `ipv4-reclaim-agent`

Same resources as the Terraform module, in Python CDK.

## Quickstart

```bash
cd infra/cdk
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

cdk bootstrap                            # first-time per account/region
cdk synth
cdk deploy                                # read-only by default
cdk deploy -c enable_reclaim=true         # opt in to destructive permissions
```

## Notes

* IAM policies are loaded from `../../iam/*.json` to stay in sync with the
  repo's documented policies.
* The Lambda code is a placeholder until Step 5; `cdk deploy` will succeed
  but the function only returns a stub response.
