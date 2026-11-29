from __future__ import annotations

from merc.commands.build import build_cmd, clean_cmd, configure_cmd, presets_cmd
from merc.commands.deps import deps_cmd
from merc.commands.docs import docs_cmd
from merc.commands.doctor import doctor_cmd
from merc.commands.test import bench_cmd, test_cmd
from merc.commands.ui import ui_cmd

__all__ = [
    "bench_cmd",
    "build_cmd",
    "clean_cmd",
    "configure_cmd",
    "deps_cmd",
    "docs_cmd",
    "doctor_cmd",
    "presets_cmd",
    "test_cmd",
    "ui_cmd",
]
