#!/usr/bin/env python3
"""Root launcher for the MERC developer CLI."""

from __future__ import annotations

from pathlib import Path
import sys

_ROOT = Path(__file__).resolve().parent
_TOOLS_DIR = str(_ROOT / "tools")
if _TOOLS_DIR not in sys.path:
    sys.path.insert(0, _TOOLS_DIR)

from merc.cli import main  # noqa: E402

if __name__ == "__main__":
    main()
