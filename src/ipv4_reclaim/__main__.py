"""Allow ``python -m ipv4_reclaim`` to invoke the CLI."""

from __future__ import annotations

from ipv4_reclaim.cli import main

if __name__ == "__main__":  # pragma: no cover
    main()
