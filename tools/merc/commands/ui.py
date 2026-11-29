from __future__ import annotations

import os
from pathlib import Path
import shutil
import subprocess

import click
from loguru import logger
from rich.table import Table

from merc.console import console
from merc.paths import find_project_root


def find_imrad_executable() -> Path | None:
    """Locate the ImRAD visual designer binary via env var or PATH."""
    env_override = os.environ.get("MERC_IMRAD_EXECUTABLE")
    if env_override:
        p = Path(env_override)
        if p.is_file():
            return p

    for name in ("imrad", "ImRAD"):
        found = shutil.which(name)
        if found:
            return Path(found)
    return None


@click.command("ui")
@click.argument("file", required=False, type=click.Path(path_type=Path))
@click.option("--list", "list_files", is_flag=True, help="List ImRAD UI files under src/ui/.")
@click.option(
    "--imrad",
    "imrad_path",
    type=click.Path(path_type=Path),
    default=None,
    help="Path to the ImRAD executable.",
)
def ui_cmd(file: Path | None, list_files: bool, imrad_path: Path | None) -> None:
    """Launch ImRAD visual designer for MERC's Dear ImGui UI (src/ui/)."""
    paths = find_project_root()
    ui_dir = paths.root / "src" / "ui"

    if list_files:
        table = Table(title="MERC ImRAD UI Files (src/ui/)", border_style="red")
        table.add_column("File", style="bold cyan")
        table.add_column("Size", justify="right", style="dim")
        if ui_dir.is_dir():
            for entry in sorted(ui_dir.rglob("*")):
                if entry.is_file() and entry.suffix in {".h", ".hpp", ".cpp", ".ini"}:
                    rel = entry.relative_to(paths.root)
                    table.add_row(str(rel), f"{entry.stat().st_size:,} B")
        console.print(table)
        return

    exe = imrad_path or find_imrad_executable()
    if exe is None or not exe.is_file():
        raise click.ClickException(
            "ImRAD executable not found in PATH.\n"
            "Download a release from https://github.com/tpecholt/imrad/releases, "
            "add 'imrad' to PATH, or set MERC_IMRAD_EXECUTABLE."
        )

    cmd = [str(exe)]
    if file is not None:
        cmd.append(str(file.resolve()))

    logger.info("Launching ImRAD in {}", ui_dir)
    subprocess.Popen(cmd, cwd=ui_dir if ui_dir.is_dir() else paths.root)
    console.print(f"[success]Launched ImRAD[/success] ([accent]{exe}[/accent])")
