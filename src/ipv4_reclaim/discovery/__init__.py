"""Discovery — find every public IPv4 address in the AWS estate.

Step 2 of the build plan will implement, against ``boto3``:

* ``ec2:DescribeAddresses`` for Elastic IPs
* ``ec2:DescribeNetworkInterfaces`` (filter ``association.public-ip``)
* ``ec2:DescribeNatGateways`` for NAT GW public IPs
* ``elbv2:DescribeLoadBalancers`` for public ALB / NLB nodes
* ``rds:DescribeDBInstances`` (``PubliclyAccessible=true``)
* ``cloudwatch:GetMetricStatistics`` for traffic over the lookback window
* ``ec2:DescribeIpamResources`` (when IPAM is enabled) for allocation context

For Step 1 this module exposes the public function signature so the CLI
wires up cleanly and tests have something to import.
"""

from __future__ import annotations

import logging
from typing import Any

from ipv4_reclaim.config import Config

log = logging.getLogger(__name__)


def discover_addresses(config: Config) -> list[dict[str, Any]]:
    """Discover public IPv4 addresses (stub).

    Returns
    -------
    list of dict
        One record per address, with at minimum: ``address``, ``allocation_id``,
        ``resource_type``, ``resource_id``, ``region``, ``account_id``,
        ``tags``, ``attached_at``, ``last_seen_traffic``, ``daily_bytes``.
    """
    log.warning(
        "discover_addresses is a Step-1 stub; no AWS calls will be made. "
        "Implementation lands in Step 2."
    )
    return []
