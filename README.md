# aws-ipv4-reclaim-agent

> Identify and reclaim unused public IPv4 addresses in AWS using an AI agent powered by Claude on Amazon Bedrock.

[![CI](https://github.com/OWNER/aws-ipv4-reclaim-agent/actions/workflows/ci.yml/badge.svg)](../../actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)

## Why this exists

Since **February 1, 2024**, AWS charges **$0.005/hour (~$3.60/month)** for every public IPv4 address — attached or not. Across a typical mid-size org, hundreds of forgotten Elastic IPs, idle NAT Gateways, and abandoned load-balancer addresses quietly bleed thousands of dollars per month.

This tool:

1. Discovers every public IPv4 in your AWS estate (multi-account, multi-region)
2. Asks Claude (via Amazon Bedrock) to classify each one as `ACTIVE | UNDERUTILIZED | IDLE | RECLAIMABLE` with a written justification
3. Notifies the resource owner (tag/Org/IAM lookup) and waits a configurable response window
4. Reclaims the IP if no objection — with a full audit trail

Read-only by default. Destructive actions require an explicit `--reclaim` flag and pass a notification window.

## Architecture

```mermaid
flowchart LR
    subgraph AWS["AWS Account(s)"]
        EC2[EC2 / EIP]
        NAT[NAT Gateways]
        ELB[Load Balancers]
        RDS[RDS Public]
        CW[CloudWatch Metrics]
        IPAM[IPAM]
    end

    subgraph Agent["ipv4-reclaim agent"]
        D[Discovery] --> CLF[Classification]
        CLF -->|prompt + usage data| BR[(Amazon Bedrock<br/>Claude)]
        BR -->|reasoning + label| CLF
        CLF --> N[Notification]
        N -->|SNS / Email / Slack| OWNER[Resource Owner]
        OWNER -->|ack / objection| N
        N --> R[Reclamation<br/>dry-run by default]
        R --> RPT[Reporting]
    end

    EC2 & NAT & ELB & RDS & CW & IPAM --> D
    R -.release.-> AWS
    RPT -->|CSV / JSON / dashboard| USER[You]
```

See [docs/architecture.md](docs/architecture.md) for the full diagram and component contracts.

## Quickstart

```bash
# 1. Install
pip install -e .

# 2. Configure AWS credentials (read-only role recommended)
export AWS_PROFILE=ipv4-reclaim-readonly
export AWS_REGION=us-east-1

# 3. Discover public IPs across all regions
ipv4-reclaim discover --output discovery.json

# 4. Classify with Claude on Bedrock
ipv4-reclaim classify --input discovery.json --output classified.json

# 5. Notify owners (dry-run preview first)
ipv4-reclaim notify --input classified.json --dry-run
ipv4-reclaim notify --input classified.json

# 6. After the response window, reclaim
ipv4-reclaim reclaim --input classified.json --window-days 7 --dry-run
ipv4-reclaim reclaim --input classified.json --window-days 7 --reclaim   # destructive

# 7. Report
ipv4-reclaim report --input classified.json --format csv --output report.csv
```

## CLI

```
ipv4-reclaim --help

Commands:
  discover   Scan AWS for public IPv4 addresses and usage metrics
  classify   Use Claude on Bedrock to classify each address
  notify     Notify resource owners of pending reclamation
  reclaim    Release IPs whose notification window has expired
  report     Produce CSV / JSON / dashboard outputs
```

Global flags: `--profile`, `--region(s)`, `--log-level`, `--config`.

## Cost-savings calculator

Quick math: `IPs reclaimed × $3.60 / month`. The `report` command computes this automatically and includes a 12-month projection.

| Reclaimed IPs | Monthly savings | Annual savings |
| ------------: | --------------: | -------------: |
|            10 |          $36.00 |        $432.00 |
|           100 |         $360.00 |      $4,320.00 |
|         1,000 |       $3,600.00 |     $43,200.00 |

## IAM

Two least-privilege policies are provided:

- [`iam/readonly-policy.json`](iam/readonly-policy.json) — discovery + classification + reporting
- [`iam/reclaim-policy.json`](iam/reclaim-policy.json) — adds `ec2:ReleaseAddress` and SNS publish

Attach the read-only policy first. Only attach the reclaim policy to the role/user that runs `ipv4-reclaim reclaim`.

## Deployment

One-click deployment is provided in two flavors — pick whichever your org uses:

- [`infra/terraform`](infra/terraform/README.md)
- [`infra/cdk`](infra/cdk/README.md)

Both deploy: an IAM role, a Lambda runner, an EventBridge schedule, an SNS topic for notifications, and a CloudWatch dashboard.

## Project status

This is **Step 1 of an 8-step build** — the project skeleton, CLI scaffold, IaC stubs, and tests are in place. Discovery, Bedrock classification, notification, reclamation, and reporting modules will be built out in subsequent commits. See [CHANGELOG.md](CHANGELOG.md).

## Contributing

PRs welcome. See [CONTRIBUTING.md](CONTRIBUTING.md). Please run `pre-commit run --all-files` and `pytest` before opening a PR.

## License

MIT — see [LICENSE](LICENSE).
