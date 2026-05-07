"""Reclamation — actually release the addresses.

Step 5 of the build plan will:

* Re-check each address against current AWS state (race-condition safe).
* Verify the notification window has elapsed and no objection was recorded.
* Call ``ec2:ReleaseAddress`` (or the resource-specific equivalent).
* Write a full audit record to CloudWatch Logs and (optionally) S3.

Read-only-by-default is enforced here: ``dry_run=True`` is the default and
the CLI requires an interactive confirmation before passing ``False``.
"""

from __future__ import annotations

import logging
from typing import Any

from ipv4_reclaim.config import Config

log = logging.getLogger(__name__)


def reclaim_addresses(
    classified: list[dict[str, Any]],
    config: Config,
    *,
    window_days: int = 7,
    dry_run: bool = True,
) -> dict[str, Any]:
    """Release reclaimable addresses (stub)."""
    eligible = [r for r in classified if r.get("classification") == "RECLAIMABLE"]
    log.warning(
        "reclaim_addresses is a Step-1 stub; would release %d address(es) "
        "(window_days=%d, dry_run=%s). Implementation lands in Step 5.",
        len(eligible),
        window_days,
        dry_run,
    )
    return {
        "dry_run": dry_run,
        "window_days": window_days,
        "eligible": len(eligible),
        "released": 0,
    }
