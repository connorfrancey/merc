from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path
import shlex
import subprocess
import time

import click
from loguru import logger
import psutil


def safe_parallel_jobs(*, gib_per_job: float = 2.0) -> int:
    """Compute the maximum safe parallel job count based on CPU threads and system RAM."""
    logical_cpus = psutil.cpu_count(logical=True) or 1
    if logical_cpus >= 8:
        cpu_budget = logical_cpus - 2
    elif logical_cpus >= 4:
        cpu_budget = logical_cpus - 1
    else:
        cpu_budget = logical_cpus

    total_gib = psutil.virtual_memory().total / (1024**3)
    mem_budget = max(1, int(total_gib // gib_per_job))
    return max(1, min(cpu_budget, mem_budget))


def format_command(cmd: Sequence[str]) -> str:
    return " ".join(shlex.quote(arg) for arg in cmd)


def run_command(
    cmd: Sequence[str],
    *,
    cwd: Path | None = None,
    env: Mapping[str, str] | None = None,
    check: bool = True,
    capture: bool = False,
) -> subprocess.CompletedProcess[str]:
    """Execute a subprocess with Loguru logging and elapsed-time reporting."""
    cmd_list = [str(part) for part in cmd]
    cmd_str = format_command(cmd_list)
    logger.info("Running: {}", cmd_str)

    start = time.perf_counter()
    try:
        result = subprocess.run(
            cmd_list,
            cwd=cwd,
            env=dict(env) if env is not None else None,
            check=False,
            text=True,
            capture_output=capture,
        )
    except FileNotFoundError as exc:
        raise click.ClickException(f"Executable not found: '{cmd_list[0]}'") from exc

    elapsed = time.perf_counter() - start
    if result.returncode != 0:
        logger.error("Command failed with exit code {} ({:.2f}s)", result.returncode, elapsed)
        if check:
            raise click.ClickException(
                f"Command exited with code {result.returncode}: {cmd_str}"
            )
    else:
        logger.success("Completed in {:.2f}s", elapsed)

    return result


def probe_version(executable: str, args: Sequence[str] = ("--version",)) -> str | None:
    """Return the first line of `<executable> --version`, or None if unavailable."""
    try:
        proc = subprocess.run(
            [executable, *args],
            check=False,
            capture_output=True,
            text=True,
            timeout=5,
        )
    except (FileNotFoundError, subprocess.SubprocessError, OSError):
        return None

    output = (proc.stdout or proc.stderr or "").strip()
    if not output:
        return "found" if proc.returncode == 0 else None
    first_line = output.splitlines()[0].strip()
    return first_line
