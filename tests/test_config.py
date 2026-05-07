"""Config loading tests."""

from __future__ import annotations

from pathlib import Path

from ipv4_reclaim.config import BedrockConfig, Config, NotificationConfig, Thresholds, load


def test_load_defaults_when_path_is_none() -> None:
    cfg = load(None)
    assert isinstance(cfg, Config)
    assert cfg.profile is None
    assert cfg.regions == ()
    assert cfg.thresholds == Thresholds()
    assert cfg.bedrock == BedrockConfig()
    assert cfg.notification == NotificationConfig()


def test_load_yaml_overrides(tmp_path: Path) -> None:
    yaml_path = tmp_path / "config.yaml"
    yaml_path.write_text(
        """
profile: my-profile
regions:
  - us-east-1
  - us-west-2
thresholds:
  min_daily_bytes: 5000
  lookback_days: 60
bedrock:
  model_id: anthropic.claude-haiku-4-5-20251001
  region: us-west-2
notification:
  response_window_days: 14
""",
        encoding="utf-8",
    )

    cfg = load(yaml_path)
    assert cfg.profile == "my-profile"
    assert cfg.regions == ("us-east-1", "us-west-2")
    assert cfg.thresholds.min_daily_bytes == 5000
    assert cfg.thresholds.lookback_days == 60
    assert cfg.bedrock.model_id == "anthropic.claude-haiku-4-5-20251001"
    assert cfg.bedrock.region == "us-west-2"
    assert cfg.notification.response_window_days == 14


def test_load_ignores_unknown_keys(tmp_path: Path) -> None:
    yaml_path = tmp_path / "config.yaml"
    yaml_path.write_text("profile: foo\nbogus_top_level_key: 1\n", encoding="utf-8")

    cfg = load(yaml_path)
    assert cfg.profile == "foo"
