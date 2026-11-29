from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import platform
from typing import Any

import click
import questionary

from merc.console import QUESTIONARY_STYLE


@dataclass(frozen=True, slots=True)
class PresetInfo:
    name: str
    display_name: str
    description: str
    binary_dir: Path | None
    host_system: str | None
    architecture: str | None = None
    hidden: bool = False


def current_cmake_host_system() -> str:
    sys_name = platform.system()
    if sys_name == "Windows":
        return "Windows"
    if sys_name == "Darwin":
        return "Darwin"
    return "Linux"


def _load_presets_json(presets_file: Path) -> dict[str, Any]:
    if not presets_file.is_file():
        raise click.ClickException(f"CMakePresets.json not found at {presets_file}")
    return json.loads(presets_file.read_text(encoding="utf-8"))


def _resolve_inherited_field(
    preset: dict[str, Any],
    by_name: dict[str, dict[str, Any]],
    field: str,
) -> Any:
    if field in preset:
        return preset[field]
    inherits = preset.get("inherits", [])
    if isinstance(inherits, str):
        inherits = [inherits]
    for parent_name in inherits:
        parent = by_name.get(parent_name)
        if parent is not None:
            val = _resolve_inherited_field(parent, by_name, field)
            if val is not None:
                return val
    return None


def _extract_host_system(condition: Any) -> str | None:
    if not isinstance(condition, dict):
        return None
    if condition.get("type") == "equals" and condition.get("lhs") == "${hostSystemName}":
        rhs = condition.get("rhs")
        return str(rhs) if rhs is not None else None
    return None


def list_configure_presets(
    presets_file: Path,
    *,
    all_platforms: bool = False,
) -> list[PresetInfo]:
    """Return non-hidden configure presets from CMakePresets.json."""
    data = _load_presets_json(presets_file)
    raw_presets: list[dict[str, Any]] = data.get("configurePresets", [])
    by_name = {p["name"]: p for p in raw_presets if "name" in p}
    host = current_cmake_host_system()
    source_dir = presets_file.parent

    result: list[PresetInfo] = []
    for raw in raw_presets:
        if raw.get("hidden", False):
            continue
        name = str(raw["name"])
        condition = _resolve_inherited_field(raw, by_name, "condition")
        host_system = _extract_host_system(condition)
        if not all_platforms and host_system is not None and host_system != host:
            continue

        binary_dir_tmpl = _resolve_inherited_field(raw, by_name, "binaryDir")
        binary_dir: Path | None = None
        if isinstance(binary_dir_tmpl, str):
            expanded = binary_dir_tmpl.replace("${sourceDir}", str(source_dir)).replace(
                "${presetName}", name
            )
            binary_dir = Path(expanded)

        arch_raw = _resolve_inherited_field(raw, by_name, "architecture")
        architecture: str | None = None
        if isinstance(arch_raw, dict) and "value" in arch_raw:
            architecture = str(arch_raw["value"])
        elif isinstance(arch_raw, str):
            architecture = arch_raw

        result.append(
            PresetInfo(
                name=name,
                display_name=str(raw.get("displayName", name)),
                description=str(raw.get("description", "")),
                binary_dir=binary_dir,
                host_system=host_system,
                architecture=architecture,
                hidden=False,
            )
        )
    return result


def list_test_preset_names(presets_file: Path) -> set[str]:
    data = _load_presets_json(presets_file)
    return {str(p["name"]) for p in data.get("testPresets", []) if "name" in p}


def select_preset(
    presets_file: Path,
    preset: str | None = None,
    *,
    prompt: str = "Select CMake preset",
    only_test_presets: bool = False,
) -> PresetInfo:
    """Resolve an explicit preset name or prompt interactively with Questionary."""
    presets = list_configure_presets(presets_file, all_platforms=preset is not None)
    if only_test_presets:
        test_names = list_test_preset_names(presets_file)
        presets = [p for p in presets if p.name in test_names]

    if not presets:
        raise click.ClickException(
            f"No matching CMake presets found for {current_cmake_host_system()} in {presets_file}"
        )

    if preset is not None:
        for item in presets:
            if item.name == preset:
                return item
        available = ", ".join(p.name for p in presets)
        raise click.ClickException(f"Unknown preset '{preset}'. Available: {available}")

    choices = [
        questionary.Choice(
            title=f"{p.name:<24}  {p.description or p.display_name}",
            value=p,
        )
        for p in presets
    ]
    selected: PresetInfo | None = questionary.select(
        prompt,
        choices=choices,
        style=QUESTIONARY_STYLE,
    ).ask()

    if selected is None:
        raise click.Abort()
    return selected
