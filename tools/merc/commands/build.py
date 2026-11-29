from __future__ import annotations

from pathlib import Path
import re
import shutil

import click
from loguru import logger
import questionary
from rich.table import Table

from merc.console import QUESTIONARY_STYLE, console
from merc.msvc import env_for_preset
from merc.paths import find_project_root
from merc.presets import list_configure_presets, select_preset
from merc.runner import run_command, safe_parallel_jobs

_OPTION_RE = re.compile(
    r'^\s*option\(\s*(MERC_[A-Z0-9_]+)\s+"([^"]+)"\s+([^\)\s]+)\s*\)',
    re.MULTILINE,
)


def parse_cmake_options(options_file: Path) -> list[tuple[str, str, str]]:
    """Extract (name, description, default) tuples from cmake/Options.cmake."""
    if not options_file.is_file():
        return []
    text = options_file.read_text(encoding="utf-8")
    return [(m.group(1), m.group(2), m.group(3)) for m in _OPTION_RE.finditer(text)]


@click.command("presets")
@click.option("--all", "show_all", is_flag=True, help="Show presets for all platforms.")
def presets_cmd(show_all: bool) -> None:
    """List available CMake presets from CMakePresets.json."""
    paths = find_project_root()
    presets = list_configure_presets(paths.cmake_presets, all_platforms=show_all)

    table = Table(title="CMake Presets", border_style="red")
    table.add_column("Preset", style="bold cyan", no_wrap=True)
    table.add_column("Platform", style="magenta", no_wrap=True)
    table.add_column("Description")
    table.add_column("Configured", justify="center")

    for p in presets:
        configured = (
            "[green]yes[/green]"
            if p.binary_dir is not None and (p.binary_dir / "CMakeCache.txt").is_file()
            else "[dim]no[/dim]"
        )
        table.add_row(p.name, p.host_system or "Any", p.description or p.display_name, configured)

    console.print(table)


@click.command("configure")
@click.option("-p", "--preset", default=None, help="CMake configure preset name.")
@click.option(
    "-D",
    "--define",
    "defines",
    multiple=True,
    metavar="KEY=VALUE",
    help="Extra CMake cache definitions (repeatable).",
)
@click.option(
    "-i",
    "--interactive-options",
    is_flag=True,
    help="Interactively toggle MERC_* CMake options.",
)
@click.option("--fresh", is_flag=True, help="Pass --fresh to CMake to discard cached state.")
def configure_cmd(
    preset: str | None,
    defines: tuple[str, ...],
    interactive_options: bool,
    fresh: bool,
) -> None:
    """Configure the CMake build tree for a preset."""
    paths = find_project_root()
    chosen = select_preset(paths.cmake_presets, preset, prompt="Select preset to configure")

    cmd = ["cmake", "--preset", chosen.name]
    if fresh:
        cmd.append("--fresh")

    if interactive_options:
        options = parse_cmake_options(paths.options_cmake)
        if options:
            choices = [
                questionary.Choice(
                    title=f"{name:<28} {desc}",
                    value=name,
                    checked=(default.upper() in {"ON", "TRUE", "1"}),
                )
                for name, desc, default in options
            ]
            selected: list[str] | None = questionary.checkbox(
                "Toggle MERC CMake options:",
                choices=choices,
                style=QUESTIONARY_STYLE,
            ).ask()
            if selected is None:
                raise click.Abort()
            selected_set = set(selected)
            for name, _, _ in options:
                val = "ON" if name in selected_set else "OFF"
                cmd.append(f"-D{name}={val}")

    for item in defines:
        cmd.append(f"-D{item}")

    run_command(cmd, cwd=paths.root, env=env_for_preset(chosen))


@click.command("build")
@click.option("-p", "--preset", default=None, help="CMake build preset name.")
@click.option("-t", "--target", "targets", multiple=True, help="Specific target(s) to build.")
@click.option(
    "-j",
    "--jobs",
    type=int,
    default=None,
    help="Parallel build jobs (defaults to safe CPU/RAM-aware core count).",
)
@click.option("--clean-first", is_flag=True, help="Clean targets before building.")
@click.option(
    "--configure/--no-configure",
    default=True,
    help="Automatically configure first if the build directory is missing.",
)
def build_cmd(
    preset: str | None,
    targets: tuple[str, ...],
    jobs: int | None,
    clean_first: bool,
    configure: bool,
) -> None:
    """Build MERC using a CMake preset."""
    paths = find_project_root()
    chosen = select_preset(paths.cmake_presets, preset, prompt="Select preset to build")
    env = env_for_preset(chosen)
    parallel_jobs = jobs if jobs is not None else safe_parallel_jobs()

    if configure and chosen.binary_dir is not None:
        if not (chosen.binary_dir / "CMakeCache.txt").is_file():
            logger.info("Build cache not found for '{}'; running configure first.", chosen.name)
            run_command(["cmake", "--preset", chosen.name], cwd=paths.root, env=env)

    cmd = ["cmake", "--build", "--preset", chosen.name, "--parallel", str(parallel_jobs)]
    for target in targets:
        cmd.extend(["--target", target])
    if clean_first:
        cmd.append("--clean-first")

    logger.info("Building with {} parallel jobs", parallel_jobs)
    run_command(cmd, cwd=paths.root, env=env)


@click.command("clean")
@click.option("-p", "--preset", default=None, help="Delete a specific preset build directory.")
@click.option("--all", "clean_all", is_flag=True, help="Delete the entire build/ directory.")
@click.option("-y", "--yes", is_flag=True, help="Skip confirmation prompt.")
def clean_cmd(preset: str | None, clean_all: bool, yes: bool) -> None:
    """Remove CMake build directories."""
    paths = find_project_root()
    if not paths.build_dir.exists():
        logger.info("Nothing to clean — {} does not exist.", paths.build_dir)
        return

    targets: list[Path] = []
    if clean_all:
        targets = [paths.build_dir]
    elif preset is not None:
        target = paths.build_dir / preset
        if not target.exists():
            raise click.ClickException(f"Build directory not found: {target}")
        targets = [target]
    else:
        subdirs = sorted(p for p in paths.build_dir.iterdir() if p.is_dir())
        if not subdirs:
            logger.info("No build subdirectories found in {}.", paths.build_dir)
            return
        selected: list[Path] | None = questionary.checkbox(
            "Select build directories to remove:",
            choices=[questionary.Choice(title=d.name, value=d) for d in subdirs],
            style=QUESTIONARY_STYLE,
        ).ask()
        if not selected:
            logger.info("Clean cancelled.")
            return
        targets = selected

    if not yes:
        names = ", ".join(str(t.relative_to(paths.root)) for t in targets)
        confirmed = questionary.confirm(
            f"Delete {names}?",
            default=False,
            style=QUESTIONARY_STYLE,
        ).ask()
        if not confirmed:
            logger.info("Clean aborted.")
            return

    for target in targets:
        logger.info("Removing {}", target)
        shutil.rmtree(target)
    logger.success("Cleaned {} director{}.", len(targets), "y" if len(targets) == 1 else "ies")
