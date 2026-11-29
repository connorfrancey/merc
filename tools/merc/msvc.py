from __future__ import annotations

from functools import lru_cache
import os
from pathlib import Path
import platform
import shutil
import subprocess

import click
from loguru import logger

from merc.presets import PresetInfo

_ENV_SENTINEL = "---MERC_MSVC_ENV_START---"


def find_vswhere() -> Path | None:
    """Locate vswhere.exe on Windows."""
    if platform.system() != "Windows":
        return None

    in_path = shutil.which("vswhere")
    if in_path:
        return Path(in_path)

    candidates = [
        Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"))
        / "Microsoft Visual Studio"
        / "Installer"
        / "vswhere.exe",
        Path(os.environ.get("ProgramFiles", r"C:\Program Files"))
        / "Microsoft Visual Studio"
        / "Installer"
        / "vswhere.exe",
    ]
    return next((p for p in candidates if p.is_file()), None)


def find_vcvarsall() -> Path | None:
    """Locate Visual Studio's vcvarsall.bat using vswhere.exe (with fallback paths)."""
    if platform.system() != "Windows":
        return None

    vswhere = find_vswhere()
    if vswhere is not None:
        try:
            proc = subprocess.run(
                [
                    str(vswhere),
                    "-latest",
                    "-products",
                    "*",
                    "-requires",
                    "Microsoft.VisualStudio.Component.VC.Tools.x86.x64",
                    "-property",
                    "installationPath",
                ],
                check=False,
                capture_output=True,
                text=True,
                timeout=10,
            )
            install_path = proc.stdout.strip()
            if install_path:
                vcvars = Path(install_path) / "VC" / "Auxiliary" / "Build" / "vcvarsall.bat"
                if vcvars.is_file():
                    return vcvars
        except (OSError, subprocess.SubprocessError):
            pass

    pf86 = Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"))
    pf = Path(os.environ.get("ProgramFiles", r"C:\Program Files"))
    for base in (pf, pf86):
        for year in ("2026", "2022", "2019"):
            for edition in ("BuildTools", "Community", "Professional", "Enterprise"):
                candidate = (
                    base
                    / "Microsoft Visual Studio"
                    / year
                    / edition
                    / "VC"
                    / "Auxiliary"
                    / "Build"
                    / "vcvarsall.bat"
                )
                if candidate.is_file():
                    return candidate
    return None


@lru_cache(maxsize=4)
def load_msvc_env(arch: str) -> dict[str, str]:
    """Invoke vcvarsall.bat for the requested target architecture ('x86' or 'x64')."""
    vcvars = find_vcvarsall()
    if vcvars is None:
        raise click.ClickException(
            "Could not locate Visual Studio's vcvarsall.bat. "
            "Install Visual Studio Build Tools with C++ workload, or run from a Developer Command Prompt."
        )

    vcvars_arg = "amd64_x86" if arch.lower() == "x86" else "amd64"
    logger.info("Loading MSVC environment ({}) via {}", vcvars_arg, vcvars)

    cmd_line = f'cmd.exe /d /s /c "call "{vcvars}" {vcvars_arg} >nul && echo {_ENV_SENTINEL} && set"'
    proc = subprocess.run(
        cmd_line,
        check=False,
        capture_output=True,
        text=True,
        timeout=30,
    )
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or "").strip()
        raise click.ClickException(f"vcvarsall.bat failed ({vcvars_arg}): {detail}")

    env: dict[str, str] = {}
    in_env = False
    for line in proc.stdout.splitlines():
        if line.strip() == _ENV_SENTINEL:
            in_env = True
            continue
        if not in_env or "=" not in line:
            continue
        key, value = line.split("=", 1)
        if key:
            env[key] = value

    if not env:
        raise click.ClickException("Failed to capture environment variables from vcvarsall.bat.")

    return env


def env_for_preset(preset: PresetInfo) -> dict[str, str] | None:
    """Return an MSVC-initialized environment if running a Windows MSVC preset, else None."""
    if platform.system() != "Windows":
        return None
    if preset.host_system != "Windows":
        return None

    target_arch = (preset.architecture or "x64").lower()
    current_arch = os.environ.get("VSCMD_ARG_TGT_ARCH", "").lower()
    if shutil.which("cl") and current_arch == target_arch:
        logger.debug("Using existing MSVC {} environment in PATH.", target_arch)
        return None

    return load_msvc_env(target_arch)
