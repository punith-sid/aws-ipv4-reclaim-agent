"""Click-based CLI for the ipv4-reclaim agent.

This is the supported user-facing entry point. Each subcommand is a thin
wrapper that:

* parses arguments,
* configures logging,
* loads :class:`ipv4_reclaim.config.Config`,
* delegates to the relevant component module, and
* writes structured JSON output that the next subcommand can consume.

The component modules are stubs in this commit (Step 1 of the build plan)
and will be filled in over the following steps.
"""

from __future__ import annotations

import json
import logging
import sys
from pathlib import Path
from typing import Any

import click

from ipv4_reclaim import __version__
from ipv4_reclaim import config as config_mod
from ipv4_reclaim import logging_config
from ipv4_reclaim.classification import classify_addresses
from ipv4_reclaim.discovery import discover_addresses
from ipv4_reclaim.notification import notify_owners
from ipv4_reclaim.reclamation import reclaim_addresses
from ipv4_reclaim.reporting import build_report

log = logging.getLogger("ipv4_reclaim.cli")


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path | None, payload: Any) -> None:
    text = json.dumps(payload, indent=2, default=str)
    if path is None:
        click.echo(text)
    else:
        path.write_text(text + "\n", encoding="utf-8")
        log.info("Wrote %s", path)


# ---------------------------------------------------------------------------
# root group
# ---------------------------------------------------------------------------
@click.group(context_settings={"help_option_names": ["-h", "--help"]})
@click.version_option(__version__, prog_name="ipv4-reclaim")
@click.option("--profile", help="AWS profile to use.")
@click.option(
    "--region",
    "regions",
    multiple=True,
    help="AWS region(s) to operate on. Repeat for multiple. Default: all enabled regions.",
)
@click.option(
    "--config",
    "config_path",
    type=click.Path(dir_okay=False, path_type=Path),
    help="Path to a YAML config file.",
)
@click.option(
    "--log-level",
    type=click.Choice(["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"], case_sensitive=False),
    default="INFO",
    show_default=True,
)
@click.pass_context
def cli(
    ctx: click.Context,
    profile: str | None,
    regions: tuple[str, ...],
    config_path: Path | None,
    log_level: str,
) -> None:
    """Identify and reclaim unused public IPv4 addresses in AWS."""
    logging_config.configure(log_level)

    cfg = config_mod.load(config_path)
    # CLI flags override file config.
    if profile:
        cfg = config_mod.Config(
            profile=profile,
            regions=cfg.regions,
            thresholds=cfg.thresholds,
            bedrock=cfg.bedrock,
            notification=cfg.notification,
        )
    if regions:
        cfg = config_mod.Config(
            profile=cfg.profile,
            regions=regions,
            thresholds=cfg.thresholds,
            bedrock=cfg.bedrock,
            notification=cfg.notification,
        )

    ctx.obj = {"config": cfg}


# ---------------------------------------------------------------------------
# discover
# ---------------------------------------------------------------------------
@cli.command()
@click.option(
    "--output",
    "-o",
    type=click.Path(dir_okay=False, path_type=Path),
    help="Write discovery JSON here. Defaults to stdout.",
)
@click.pass_context
def discover(ctx: click.Context, output: Path | None) -> None:
    """Scan AWS for public IPv4 addresses and usage metrics."""
    cfg = ctx.obj["config"]
    log.info("Starting discovery (profile=%s, regions=%s)", cfg.profile, cfg.regions or "ALL")
    payload = discover_addresses(cfg)
    _write_json(output, payload)


# ---------------------------------------------------------------------------
# classify
# ---------------------------------------------------------------------------
@cli.command()
@click.option(
    "--input",
    "-i",
    "input_path",
    required=True,
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    help="Discovery JSON produced by `ipv4-reclaim discover`.",
)
@click.option(
    "--output",
    "-o",
    type=click.Path(dir_okay=False, path_type=Path),
    help="Write classified JSON here. Defaults to stdout.",
)
@click.pass_context
def classify(ctx: click.Context, input_path: Path, output: Path | None) -> None:
    """Use Claude on Bedrock to label each address ACTIVE / UNDERUTILIZED / IDLE / RECLAIMABLE."""
    cfg = ctx.obj["config"]
    discovered = _read_json(input_path)
    log.info("Classifying %d addresses with model %s", len(discovered), cfg.bedrock.model_id)
    payload = classify_addresses(discovered, cfg)
    _write_json(output, payload)


# ---------------------------------------------------------------------------
# notify
# ---------------------------------------------------------------------------
@cli.command()
@click.option(
    "--input",
    "-i",
    "input_path",
    required=True,
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
)
@click.option(
    "--dry-run/--send",
    default=True,
    show_default=True,
    help="Preview notifications instead of sending them.",
)
@click.pass_context
def notify(ctx: click.Context, input_path: Path, dry_run: bool) -> None:
    """Notify owners of pending reclamation."""
    cfg = ctx.obj["config"]
    classified = _read_json(input_path)
    result = notify_owners(classified, cfg, dry_run=dry_run)
    _write_json(None, result)


# ---------------------------------------------------------------------------
# reclaim
# ---------------------------------------------------------------------------
@cli.command()
@click.option(
    "--input",
    "-i",
    "input_path",
    required=True,
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
)
@click.option("--window-days", type=int, default=7, show_default=True)
@click.option(
    "--reclaim/--dry-run",
    "do_reclaim",
    default=False,
    show_default=True,
    help="Pass --reclaim to actually release addresses. Default is dry-run.",
)
@click.pass_context
def reclaim(
    ctx: click.Context, input_path: Path, window_days: int, do_reclaim: bool
) -> None:
    """Release IPs whose notification window has expired without objection."""
    cfg = ctx.obj["config"]
    classified = _read_json(input_path)

    if do_reclaim:
        click.confirm(
            "This will RELEASE public IPv4 addresses. Continue?", abort=True
        )

    result = reclaim_addresses(
        classified, cfg, window_days=window_days, dry_run=not do_reclaim
    )
    _write_json(None, result)


# ---------------------------------------------------------------------------
# report
# ---------------------------------------------------------------------------
@cli.command()
@click.option(
    "--input",
    "-i",
    "input_path",
    required=True,
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
)
@click.option(
    "--format",
    "fmt",
    type=click.Choice(["csv", "json"], case_sensitive=False),
    default="json",
    show_default=True,
)
@click.option(
    "--output",
    "-o",
    type=click.Path(dir_okay=False, path_type=Path),
    help="Write report here. Defaults to stdout.",
)
@click.pass_context
def report(ctx: click.Context, input_path: Path, fmt: str, output: Path | None) -> None:
    """Produce CSV / JSON output and a cost-savings estimate."""
    cfg = ctx.obj["config"]
    classified = _read_json(input_path)
    rendered = build_report(classified, cfg, fmt=fmt.lower())

    if output is None:
        click.echo(rendered)
    else:
        output.write_text(rendered, encoding="utf-8")
        log.info("Wrote %s", output)


def main() -> None:
    """Entry point used by the ``ipv4-reclaim`` console script."""
    try:
        cli(standalone_mode=True)
    except click.ClickException:
        raise
    except Exception:  # pragma: no cover - top-level safety net
        log.exception("Unhandled error")
        sys.exit(1)


if __name__ == "__main__":  # pragma: no cover
    main()
