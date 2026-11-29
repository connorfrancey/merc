from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class ProjectPaths:
    root: Path

    @property
    def cmake_lists(self) -> Path:
        return self.root / "CMakeLists.txt"

    @property
    def cmake_presets(self) -> Path:
        return self.root / "CMakePresets.json"

    @property
    def cmake_dir(self) -> Path:
        return self.root / "cmake"

    @property
    def options_cmake(self) -> Path:
        return self.cmake_dir / "Options.cmake"

    @property
    def versions_cmake(self) -> Path:
        return self.cmake_dir / "Versions.cmake"

    @property
    def build_dir(self) -> Path:
        return self.root / "build"

    @property
    def docs_dir(self) -> Path:
        return self.root / "docs"

    @property
    def flash_toml(self) -> Path:
        return self.root / "flash.toml"


def find_project_root(start: Path | None = None) -> ProjectPaths:
    """Walk upwards from `start` (default: cwd) to locate the MERC repository root."""
    current = (start or Path.cwd()).resolve()
    for candidate in (current, *current.parents):
        if (candidate / "CMakeLists.txt").is_file() and (
            (candidate / "CMakePresets.json").is_file()
            or (candidate / "cmake" / "Options.cmake").is_file()
        ):
            return ProjectPaths(root=candidate)
    return ProjectPaths(root=current)
