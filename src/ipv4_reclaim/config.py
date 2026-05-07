"""Runtime configuration.

The agent reads configuration from (in priority order):

1. CLI flags
2. Environment variables (``IPV4_RECLAIM_*``)
3. A YAML file passed via ``--config``
4. Built-in defaults

Only defaults and the YAML loader live here; the CLI layer is responsible
for merging in flags and env vars.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


@dataclass(frozen=True)
class Thresholds:
    """Knobs that decide when an IP is considered idle / underutilized."""

    #: Minimum bytes-in-or-out per day to count as "used traffic".
    min_daily_bytes: int = 1_000_000  # 1 MB/day
    #: Look-back window for usage metrics, in days.
    lookback_days: int = 30
    #: An IP attached for fewer than this many hours is "too new to judge".
    min_attachment_hours: int = 24
    #: Days of zero traffic that flip an IP from UNDERUTILIZED → IDLE.
    idle_after_days: int = 14


@dataclass(frozen=True)
class BedrockConfig:
    """Amazon Bedrock invocation settings."""

    model_id: str = "anthropic.claude-sonnet-4-5-v1:0"
    region: str = "us-east-1"
    max_tokens: int = 1024
    temperature: float = 0.0  # deterministic classification


@dataclass(frozen=True)
class NotificationConfig:
    """How and when to notify owners."""

    sns_topic_arn: str | None = None
    slack_webhook_url: str | None = None
    response_window_days: int = 7
    owner_tag_keys: tuple[str, ...] = ("Owner", "owner", "team", "Team")


@dataclass(frozen=True)
class Config:
    """Top-level configuration object."""

    profile: str | None = None
    regions: tuple[str, ...] = ()
    thresholds: Thresholds = field(default_factory=Thresholds)
    bedrock: BedrockConfig = field(default_factory=BedrockConfig)
    notification: NotificationConfig = field(default_factory=NotificationConfig)


def load(path: str | Path | None) -> Config:
    """Load a :class:`Config` from a YAML file (or return defaults).

    Unknown keys are ignored to keep forward-compatibility easy. Type
    coercion is handled by the dataclasses themselves.
    """
    if path is None:
        return Config()

    raw: dict[str, Any] = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}

    return Config(
        profile=raw.get("profile"),
        regions=tuple(raw.get("regions", ())),
        thresholds=Thresholds(**raw.get("thresholds", {})),
        bedrock=BedrockConfig(**raw.get("bedrock", {})),
        notification=NotificationConfig(**raw.get("notification", {})),
    )
