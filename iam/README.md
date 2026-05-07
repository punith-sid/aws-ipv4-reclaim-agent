# IAM policies

Two least-privilege policies are provided. Attach **only what you need**.

| File | Purpose | Safe by default? |
|---|---|---|
| [`readonly-policy.json`](readonly-policy.json) | Discovery, classification, reporting | Yes — no destructive actions |
| [`reclaim-policy.json`](reclaim-policy.json) | Releases addresses + writes audit logs + publishes SNS | No — only attach to the role that runs `ipv4-reclaim reclaim --reclaim` |

## Notes

* The reclaim policy scopes `ec2:ReleaseAddress` to addresses tagged
  `ManagedBy=ipv4-reclaim-agent`. Tag the addresses you want the agent to be
  allowed to touch — this is a defense-in-depth guardrail against the agent
  releasing something it shouldn't.
* Bedrock invocation is scoped to `anthropic.claude-*` foundation models in
  any region.
* For multi-account deployments, deploy these as a permission set in IAM
  Identity Center or a `StackSet` across the org.
