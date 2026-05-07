"""End-to-end CLI smoke tests.

These tests don't hit AWS — Step-1 module stubs return safe defaults.
They prove that:

* the package installs and the console script is wired up,
* every subcommand parses arguments and exits 0,
* JSON input/output flows correctly between subcommands.
"""

from __future__ import annotations

import json

from click.testing import CliRunner

from ipv4_reclaim import __version__
from ipv4_reclaim.cli import cli


def test_version() -> None:
    runner = CliRunner()
    result = runner.invoke(cli, ["--version"])
    assert result.exit_code == 0
    assert __version__ in result.output


def test_help_lists_all_subcommands() -> None:
    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    for cmd in ("discover", "classify", "notify", "reclaim", "report"):
        assert cmd in result.output


def test_discover_writes_empty_list_to_stdout() -> None:
    runner = CliRunner()
    result = runner.invoke(cli, ["discover"])
    assert result.exit_code == 0
    # Step-1 stub returns []
    assert json.loads(result.output) == []


def test_classify_passes_through_records(tmp_json) -> None:
    discovered = [{"address": "203.0.113.42", "region": "us-east-1"}]
    in_path = tmp_json(discovered, "discovery.json")

    runner = CliRunner()
    result = runner.invoke(cli, ["classify", "-i", str(in_path)])
    assert result.exit_code == 0, result.output
    out = json.loads(result.output)
    assert out == discovered  # stub passes through unchanged


def test_notify_dry_run_counts_reclaimable(tmp_json, sample_classified) -> None:
    in_path = tmp_json(sample_classified, "classified.json")

    runner = CliRunner()
    result = runner.invoke(cli, ["notify", "-i", str(in_path), "--dry-run"])
    assert result.exit_code == 0, result.output
    out = json.loads(result.output)
    assert out == {"dry_run": True, "would_notify": 2, "sent": 0}


def test_reclaim_default_is_dry_run(tmp_json, sample_classified) -> None:
    in_path = tmp_json(sample_classified, "classified.json")

    runner = CliRunner()
    # No --reclaim flag, no confirmation needed.
    result = runner.invoke(cli, ["reclaim", "-i", str(in_path), "--window-days", "7"])
    assert result.exit_code == 0, result.output
    out = json.loads(result.output)
    assert out["dry_run"] is True
    assert out["released"] == 0
    assert out["eligible"] == 2


def test_report_csv(tmp_json, sample_classified) -> None:
    in_path = tmp_json(sample_classified, "classified.json")

    runner = CliRunner()
    result = runner.invoke(cli, ["report", "-i", str(in_path), "--format", "csv"])
    assert result.exit_code == 0, result.output
    assert "metric,value" in result.output
    assert "count_reclaimable,2" in result.output
    # 2 reclaimable * $3.60 = $7.20/month
    assert "estimated_monthly_savings_usd,7.2" in result.output


def test_report_json_savings_math(tmp_json, sample_classified) -> None:
    in_path = tmp_json(sample_classified, "classified.json")

    runner = CliRunner()
    result = runner.invoke(cli, ["report", "-i", str(in_path), "--format", "json"])
    assert result.exit_code == 0, result.output
    out = json.loads(result.output)
    assert out["total_addresses"] == 3
    assert out["by_classification"] == {"ACTIVE": 1, "RECLAIMABLE": 2}
    assert out["estimated_savings_usd"]["monthly"] == 7.2
    assert out["estimated_savings_usd"]["annual"] == 86.4
