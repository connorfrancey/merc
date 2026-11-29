from __future__ import annotations

from importlib.metadata import PackageNotFoundError, version as pkg_version
from pathlib import Path

import click
import questionary

from merc.commands import (
    bench_cmd,
    build_cmd,
    clean_cmd,
    configure_cmd,
    deps_cmd,
    docs_cmd,
    doctor_cmd,
    presets_cmd,
    test_cmd,
    ui_cmd,
)
from merc.console import QUESTIONARY_STYLE, configure_logging, print_banner
from merc.paths import find_project_root


def get_version() -> str:
    try:
        return pkg_version("merc")
    except PackageNotFoundError:
        return "0.1.0"


def _run_interactive_menu(ctx: click.Context) -> None:
    print_banner(get_version())

    actions: list[questionary.Choice] = [
        questionary.Choice("Configure   — Run CMake configure for a preset", value="configure"),
        questionary.Choice("Build       — Compile MERC targets", value="build"),
        questionary.Choice("Test        — Run CTest unit tests", value="test"),
        questionary.Choice("Bench       — Run Google Benchmark suites", value="bench"),
        questionary.Choice("Docs        — Build documentation with Flash", value="docs"),
        questionary.Choice("Docs Serve  — Host generated docs locally in browser", value="docs_serve"),
        questionary.Choice("UI          — Launch ImRAD visual ImGui designer", value="ui"),
        questionary.Choice("Presets     — List CMake presets", value="presets"),
        questionary.Choice("Deps        — Show pinned CPM dependencies", value="deps"),
        questionary.Choice("Doctor      — Check toolchain & environment", value="doctor"),
        questionary.Choice("Clean       — Delete build directories", value="clean"),
        questionary.Separator(),
        questionary.Choice("Exit", value="exit"),
    ]

    command_map: dict[str, click.Command] = {
        "configure": configure_cmd,
        "build": build_cmd,
        "test": test_cmd,
        "bench": bench_cmd,
        "docs": docs_cmd,
        "ui": ui_cmd,
        "presets": presets_cmd,
        "deps": deps_cmd,
        "doctor": doctor_cmd,
        "clean": clean_cmd,
    }

    choice: str | None = questionary.select(
        "What would you like to do?",
        choices=actions,
        style=QUESTIONARY_STYLE,
    ).ask()

    if choice is None or choice == "exit":
        return

    if choice == "docs_serve":
        ctx.invoke(docs_cmd, serve=True, skip_build=True)
        return

    cmd = command_map[choice]
    ctx.invoke(cmd)


@click.group(
    name="merc",
    invoke_without_command=True,
    context_settings={"help_option_names": ["-h", "--help"]},
)
@click.version_option(version=get_version(), prog_name="merc")
@click.option("-v", "--verbose", is_flag=True, help="Enable verbose (DEBUG) logging.")
@click.option("-q", "--quiet", is_flag=True, help="Only show warnings and errors.")
@click.option(
    "--log-file",
    type=click.Path(path_type=Path),
    default=None,
    help="Write detailed logs to a file via Loguru.",
)
@click.pass_context
def cli(ctx: click.Context, verbose: bool, quiet: bool, log_file: Path | None) -> None:
    """MERC — Mirror's Edge Runtime Core developer CLI.

    Run without a subcommand to launch the interactive menu.
    """
    paths = find_project_root()
    configure_logging(
        verbose=verbose,
        quiet=quiet,
        log_file=log_file,
        log_dir=paths.root / "logs",
    )
    if ctx.invoked_subcommand is None:
        _run_interactive_menu(ctx)


@cli.command("menu")
@click.pass_context
def menu_cmd(ctx: click.Context) -> None:
    """Open the interactive Questionary menu."""
    _run_interactive_menu(ctx)


cli.add_command(presets_cmd)
cli.add_command(configure_cmd)
cli.add_command(build_cmd)
cli.add_command(clean_cmd)
cli.add_command(test_cmd)
cli.add_command(bench_cmd)
cli.add_command(docs_cmd)
cli.add_command(ui_cmd)
cli.add_command(deps_cmd)
cli.add_command(doctor_cmd)


def main() -> None:
    cli(prog_name="merc")
