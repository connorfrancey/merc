from __future__ import annotations

import json

from click.testing import CliRunner

from merc.cli import cli
from merc.commands.build import parse_cmake_options
from merc.commands.deps import parse_versions_cmake
from merc.paths import find_project_root
from merc.presets import list_configure_presets


def test_help_lists_subcommands(cli_runner: CliRunner) -> None:
    result = cli_runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    for cmd in ("presets", "configure", "build", "test", "bench", "docs", "deps", "doctor", "clean"):
        assert cmd in result.output


def test_presets_command(cli_runner: CliRunner) -> None:
    result = cli_runner.invoke(cli, ["presets", "--all"])
    assert result.exit_code == 0
    assert "win-x86-debug" in result.output
    assert "linux-clang-debug" in result.output


def test_deps_json_output(cli_runner: CliRunner) -> None:
    result = cli_runner.invoke(cli, ["deps", "--json"])
    assert result.exit_code == 0
    data = json.loads(result.output)
    variables = {entry["variable"] for entry in data}
    assert "SPDLOG_VERSION" in variables
    assert "MIRAGEHOOK_TAG" in variables
    assert "UNREALLIB_TAG" in variables


def test_parsers_read_repo_files() -> None:
    paths = find_project_root()
    assert len(list_configure_presets(paths.cmake_presets, all_platforms=True)) >= 5
    assert len(parse_cmake_options(paths.options_cmake)) >= 10
    assert len(parse_versions_cmake(paths.versions_cmake)) >= 15
