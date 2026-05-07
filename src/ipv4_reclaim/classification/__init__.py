"""Classification — Bedrock + Claude agent that labels each address.

Step 3 of the build plan will:

* Build a structured prompt per address (usage metrics, attachment age,
  resource type, tags, IPAM context).
* Invoke Claude via ``bedrock-runtime:InvokeModel``.
* Parse the response into one of: ``ACTIVE``, ``UNDERUTILIZED``, ``IDLE``,
  ``RECLAIMABLE``, plus a short justification string.
* Honor the threshold knobs in :class:`ipv4_reclaim.config.Thresholds` as
  guardrails so the model can't classify against obvious evidence.
"""

from __future__ import annotations

import logging
from typing import Any

from ipv4_reclaim.config import Config

log = logging.getLogger(__name__)

LABELS: tuple[str, ...] = ("ACTIVE", "UNDERUTILIZED", "IDLE", "RECLAIMABLE")


def classify_addresses(
    discovered: list[dict[str, Any]], config: Config
) -> list[dict[str, Any]]:
    """Classify each discovered address (stub).

    Returns the input list with two added fields per record:

    * ``classification``: one of :data:`LABELS`
    * ``justification``: short string explaining the label

    The Step-1 stub returns the input unchanged so downstream commands work
    end-to-end against an empty discovery file.
    """
    log.warning(
        "classify_addresses is a Step-1 stub; no Bedrock calls will be made. "
        "Implementation lands in Step 3."
    )
    return list(discovered)
