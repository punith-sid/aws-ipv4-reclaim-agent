"""Reporting — CSV / JSON output, cost-savings, and dashboard hooks.

Step 6 of the build plan will:

* Aggregate reclamations and forecast monthly / annual savings using the
  current AWS public-IPv4 list price ($0.005/hour ≈ $3.60/month/IP).
* Render CSV and JSON; optionally publish a CloudWatch dashboard.
"""

from __future__ import annotations

import csv
import io
import json
import logging
from typing import Any

from ipv4_reclaim.config import Config

log = logging.getLogger(__name__)

#: AWS list price for a public IPv4 address.
HOURLY_PRICE_USD: float = 0.005
MONTHLY_PRICE_USD: float = HOURLY_PRICE_USD * 24 * 30  # ≈ $3.60


def build_report(
    classified: list[dict[str, Any]], config: Config, *, fmt: str = "json"
) -> str:
    """Render a report from classified records.

    The Step-1 stub aggregates by classification label and computes the
    headline savings number. Per-IP breakdowns are added in Step 6.
    """
    counts: dict[str, int] = {}
    for record in classified:
        counts[record.get("classification", "UNKNOWN")] = (
            counts.get(record.get("classification", "UNKNOWN"), 0) + 1
        )

    reclaimable = counts.get("RECLAIMABLE", 0)
    savings_monthly = round(reclaimable * MONTHLY_PRICE_USD, 2)
    savings_annual = round(savings_monthly * 12, 2)

    summary = {
        "total_addresses": len(classified),
        "by_classification": counts,
        "estimated_savings_usd": {
            "monthly": savings_monthly,
            "annual": savings_annual,
            "assumed_unit_price_per_month": round(MONTHLY_PRICE_USD, 2),
        },
    }

    if fmt == "json":
        return json.dumps(summary, indent=2)

    if fmt == "csv":
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(["metric", "value"])
        writer.writerow(["total_addresses", summary["total_addresses"]])
        for label, n in counts.items():
            writer.writerow([f"count_{label.lower()}", n])
        writer.writerow(["estimated_monthly_savings_usd", savings_monthly])
        writer.writerow(["estimated_annual_savings_usd", savings_annual])
        return buf.getvalue()

    raise ValueError(f"Unknown report format: {fmt!r}")
