# Architecture

This document describes the high-level architecture of the `ipv4-reclaim`
agent and the contract between its five components. Implementation details
land over Steps 2–6 of the build plan; the contracts here are stable.

## Components

```mermaid
flowchart TB
    classDef impl fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    classDef stub fill:#fff3e0,stroke:#ef6c00,color:#e65100
    classDef ext fill:#e3f2fd,stroke:#1565c0,color:#0d47a1

    subgraph CLI["CLI (Step 1)"]
        C[ipv4-reclaim]:::impl
    end

    subgraph Pipe["Pipeline"]
        D[discovery]:::stub
        K[classification]:::stub
        N[notification]:::stub
        R[reclamation]:::stub
        RP[reporting]:::stub
    end

    subgraph AWS["AWS"]
        EC2[(EC2 / ENI / EIP)]:::ext
        NAT[(NAT GW)]:::ext
        ELB[(ELBv2)]:::ext
        RDS[(RDS)]:::ext
        CW[(CloudWatch)]:::ext
        IPAM[(IPAM)]:::ext
        BR[(Bedrock<br/>Claude)]:::ext
        SNS[(SNS / Email)]:::ext
        S3[(S3 audit)]:::ext
    end

    C --> D --> K --> N --> R --> RP
    D --> EC2 & NAT & ELB & RDS & CW & IPAM
    K --> BR
    N --> SNS
    R --> EC2
    R --> S3
    RP --> S3
```

Legend: green = implemented (Step 1), orange = stub (filled in Steps 2–6),
blue = external dependency.

## Data contracts between stages

Each stage reads JSON produced by the previous stage so the pipeline is
**resumable, auditable, and testable in isolation**.

### `discover` → list of `Address`

```json
{
  "address": "203.0.113.42",
  "allocation_id": "eipalloc-0123456789abcdef0",
  "resource_type": "elastic-ip | nat-gateway | elb | rds | enni",
  "resource_id": "i-0123... or null",
  "region": "us-east-1",
  "account_id": "111122223333",
  "tags": { "Owner": "team-platform" },
  "attached_at": "2025-11-03T14:22:00Z",
  "last_seen_traffic": "2026-04-29T08:00:00Z",
  "daily_bytes": [12345, 0, 0, 0, ...]
}
```

### `classify` → adds two fields per `Address`

```json
{
  "classification": "ACTIVE | UNDERUTILIZED | IDLE | RECLAIMABLE",
  "justification": "No traffic for 30 days; attached to a stopped EC2 instance."
}
```

### `notify` → emits a notification record

```json
{
  "address": "203.0.113.42",
  "owner": "team-platform@example.com",
  "channel": "sns | slack | email",
  "sent_at": "2026-05-06T10:00:00Z",
  "respond_by": "2026-05-13T10:00:00Z"
}
```

### `reclaim` → emits an audit record

```json
{
  "address": "203.0.113.42",
  "action": "release | skip | error",
  "reason": "no objection within window",
  "executed_at": "2026-05-13T10:01:23Z",
  "operator_arn": "arn:aws:iam::111122223333:role/ipv4-reclaim"
}
```

## Security boundaries

* **Read-only by default.** Reclaim requires the explicit `--reclaim` flag
  and an interactive confirmation.
* **Two IAM policies** (read-only and reclaim) are issued separately. The
  reclaim policy further scopes `ec2:ReleaseAddress` to addresses tagged
  `ManagedBy=ipv4-reclaim-agent`.
* **Audit trail** of every reclamation goes to CloudWatch Logs and
  optionally S3 with object lock for tamper-evidence.

## Multi-account

The agent is designed to assume a per-account role discovered via AWS
Organizations. Each account's results carry `account_id` end-to-end so the
report can be sliced per OU or account.
