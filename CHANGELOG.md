# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Project skeleton: package layout, CLI scaffold, IAM policy stubs, Terraform + CDK scaffolds, CI pipeline, MIT license
- `ipv4-reclaim` CLI with `discover`, `classify`, `notify`, `reclaim`, `report` subcommands (stubs)
- README with architecture diagram and quickstart
- pytest scaffolding with at least one passing test
- GitHub Actions workflow (lint, test, security scan)

### Planned
- Step 2: Discovery module — boto3 calls for EIP, ENI, NAT GW, ELB, RDS + CloudWatch metrics
- Step 3: Bedrock classification with Claude
- Step 4: Notification workflow (SNS / Slack / email)
- Step 5: Reclamation engine with dry-run + audit trail
- Step 6: Reporting + CloudWatch dashboard
- Step 7: Test coverage > 80%
- Step 8: Demo GIF
