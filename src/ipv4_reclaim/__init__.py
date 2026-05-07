"""ipv4-reclaim — identify and reclaim unused public IPv4 addresses in AWS.

A read-only-by-default CLI and library that:
    1. discovers public IPv4 addresses across regions and accounts,
    2. asks Claude on Amazon Bedrock to classify each one with a written
       justification,
    3. notifies the responsible owner, and
    4. (with explicit opt-in) releases addresses whose notification window
       has elapsed without objection.

Public surface is intentionally small while the package is in alpha; the CLI
in :mod:`ipv4_reclaim.cli` is the supported entry point.
"""

from __future__ import annotations

__version__ = "0.1.0"
__all__ = ["__version__"]
