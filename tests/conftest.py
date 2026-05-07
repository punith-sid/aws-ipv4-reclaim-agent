"""Shared pytest fixtures."""

from __future__ import annotations

import json
from pathlib import Path

import pytest


@pytest.fixture
def tmp_json(tmp_path: Path):
    """Helper to dump a JSON object to a temp file and return the path."""

    def _write(payload, name: str = "data.json") -> Path:
        path = tmp_path / name
        path.write_text(json.dumps(payload), encoding="utf-8")
        return path

    return _write


@pytest.fixture
def sample_classified() -> list[dict]:
    """A small classified-records fixture used across tests."""
    return [
        {
            "address": "203.0.113.1",
            "region": "us-east-1",
            "classification": "ACTIVE",
            "justification": "Steady inbound traffic.",
        },
        {
            "address": "203.0.113.2",
            "region": "us-east-1",
            "classification": "RECLAIMABLE",
            "justification": "No traffic for 30 days; attached to a stopped instance.",
        },
        {
            "address": "203.0.113.3",
            "region": "us-west-2",
            "classification": "RECLAIMABLE",
            "justification": "Detached EIP, attached_at > 30 days ago.",
        },
    ]
