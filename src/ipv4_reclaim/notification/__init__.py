"""Notification — tell owners we plan to reclaim their IPs.

Step 4 of the build plan will:

* Resolve the owner of each address from tags / AWS Organizations / IAM.
* Send a structured notification via SNS, email, or Slack webhook.
* Persist a record of the notification (S3 / DynamoDB) so the reclaim step
  can look up the response window and any objections.
"""

from __future__ import annotations

import logging
from typing import Any

from ipv4_reclaim.config import Config

log = logging.getLogger(__name__)


def notify_owners(
    classified: list[dict[str, Any]],
    config: Config,
    *,
    dry_run: bool = True,
) -> dict[str, Any]:
    """Notify the owner of each reclaimable address (stub)."""
    targets = [r for r in classified if r.get("classification") == "RECLAIMABLE"]
    log.warning(
        "notify_owners is a Step-1 stub; would notify %d owner(s) (dry_run=%s). "
        "Implementation lands in Step 4.",
        len(targets),
        dry_run,
    )
    return {"dry_run": dry_run, "would_notify": len(targets), "sent": 0}
