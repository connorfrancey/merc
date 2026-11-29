from __future__ import annotations

import platform
import shutil

import click
import psutil
from rich.panel import Panel
from rich.table import Table

from merc.console import console
from merc.msvc import find_vcvarsall
from merc.paths import find_project_root
from merc.runner import probe_version


@click.command("doctor")
def doctor_cmd() -> None:
    """Inspect local toolchain, build prerequisites, and host environment."""
    paths = find_project_root()

    tools: list[tuple[str, str, tuple[str, ...], bool]] = [
        ("CMake", "cmake", ("--version",), True),
        ("Ninja", "ninja", ("--version",), True),
        ("Git", "git", ("--version",), True),
        ("MSVC (cl)", "cl", (), platform.system() == "Windows"),
        ("Clang++", "clang++", ("--version",), False),
        ("G++", "g++", ("--version",), False),
        ("ccache", "ccache", ("--version",), False),
        ("sccache", "sccache", ("--version",), False),
        ("Flash (docs)", "flash", ("--version",), False),
        ("ImRAD (UI)", "imrad", ("--version",), False),
        ("Cargo", "cargo", ("--version",), False),
        ("uv", "uv", ("--version",), False),
    ]

    table = Table(title="MERC Toolchain Doctor", border_style="red")
    table.add_column("Tool", style="bold cyan", no_wrap=True)
    table.add_column("Status", justify="center", no_wrap=True)
    table.add_column("Version / Details")

    for label, binary, args, required in tools:
        found = shutil.which(binary)
        if found:
            ver = probe_version(binary, args) or found
            table.add_row(label, "[green]OK[/green]", ver)
        elif binary == "cl" and (vcvars := find_vcvarsall()) is not None:
            table.add_row(label, "[green]OK[/green]", f"via {vcvars}")
        elif required:
            table.add_row(label, "[red]MISSING[/red]", "[red]Required for building MERC[/red]")
        else:
            table.add_row(label, "[dim]optional[/dim]", "[dim]Not found in PATH[/dim]")

    console.print(table)

    mem_gb = psutil.virtual_memory().total / (1024**3)
    env_lines = [
        f"[bold]Project root:[/bold] {paths.root}",
        f"[bold]OS:[/bold]           {platform.system()} {platform.release()} ({platform.machine()})",
        f"[bold]CPU / RAM:[/bold]    {psutil.cpu_count(logical=True)} threads, {mem_gb:.1f} GiB RAM",
        f"[bold]Python:[/bold]       {platform.python_version()}",
    ]
    console.print(Panel("\n".join(env_lines), title="Host Environment", border_style="cyan"))
