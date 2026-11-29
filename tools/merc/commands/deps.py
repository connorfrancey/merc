from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
import re

import click
import orjson
from rich.table import Table

from merc.console import console
from merc.paths import find_project_root

_SECTION_RE = re.compile(r"^#\s*([^=\-#\n].+?)\s*$")
_SET_RE = re.compile(r"^\s*set\(\s*([A-Z0-9_]+)\s+([^\)\s]+)\s*\)(?:\s*#\s*(.*))?$")


@dataclass(frozen=True, slots=True)
class DependencyPin:
    category: str
    variable: str
    version: str
    note: str


def parse_versions_cmake(versions_file: Path) -> list[DependencyPin]:
    if not versions_file.is_file():
        return []

    pins: list[DependencyPin] = []
    category = "General"
    lines = versions_file.read_text(encoding="utf-8").splitlines()
    for idx, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith("#") and idx > 0 and lines[idx - 1].strip().startswith("# ==="):
            match = _SECTION_RE.match(stripped)
            if match:
                category = match.group(1).strip()
            continue

        set_match = _SET_RE.match(line)
        if set_match:
            pins.append(
                DependencyPin(
                    category=category,
                    variable=set_match.group(1),
                    version=set_match.group(2),
                    note=(set_match.group(3) or "").strip(),
                )
            )
    return pins


@click.command("deps")
@click.option("--json", "as_json", is_flag=True, help="Output pinned dependencies as JSON.")
def deps_cmd(as_json: bool) -> None:
    """List pinned CPM dependencies from cmake/Versions.cmake."""
    paths = find_project_root()
    pins = parse_versions_cmake(paths.versions_cmake)

    if as_json:
        payload = orjson.dumps(
            [asdict(p) for p in pins],
            option=orjson.OPT_INDENT_2,
        ).decode("utf-8")
        click.echo(payload)
        return

    table = Table(title="MERC Pinned Dependencies (cmake/Versions.cmake)", border_style="red")
    table.add_column("Category", style="magenta")
    table.add_column("Variable", style="bold cyan", no_wrap=True)
    table.add_column("Version / Tag", style="green")
    table.add_column("Notes", style="dim")

    for pin in pins:
        short_ver = pin.version[:12] + "…" if len(pin.version) == 40 else pin.version
        table.add_row(pin.category, pin.variable, short_ver, pin.note)

    console.print(table)
