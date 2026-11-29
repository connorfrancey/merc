from __future__ import annotations

from datetime import datetime
import gzip
from pathlib import Path
import shutil
from typing import Any

from loguru import logger
import questionary
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.theme import Theme

MERC_THEME = Theme(
    {
        "brand": "bold red",
        "accent": "bold cyan",
        "success": "bold green",
        "warning": "bold yellow",
        "error": "bold red",
        "muted": "dim",
        "cmd": "bold bright_white",
    }
)

QUESTIONARY_STYLE = questionary.Style(
    [
        ("qmark", "fg:#ff3344 bold"),
        ("question", "bold"),
        ("answer", "fg:#00d7ff bold"),
        ("pointer", "fg:#ff3344 bold"),
        ("highlighted", "fg:#ff3344 bold"),
        ("selected", "fg:#00d7ff"),
        ("separator", "fg:#666666"),
        ("instruction", "fg:#888888 italic"),
    ]
)

console = Console(theme=MERC_THEME)
err_console = Console(stderr=True, theme=MERC_THEME)


def _rich_sink(message: Any) -> None:
    record = message.record
    level = record["level"].name
    level_styles = {
        "TRACE": "dim",
        "DEBUG": "dim cyan",
        "INFO": "bold cyan",
        "SUCCESS": "bold green",
        "WARNING": "bold yellow",
        "ERROR": "bold red",
        "CRITICAL": "bold white on red",
    }
    style = level_styles.get(level, "white")
    timestamp = record["time"].strftime("%H:%M:%S")
    text = Text()
    text.append(f"{timestamp} ", style="dim")
    text.append(f"{level:<7} ", style=style)
    text.append(record["message"])
    err_console.print(text, highlight=False)


def _compress_file_to_old(src: Path, old_dir: Path) -> Path:
    """Compress a log file into `logs/.old/` using zstandard (falling back to gzip)."""
    old_dir.mkdir(parents=True, exist_ok=True)
    mtime = datetime.fromtimestamp(src.stat().st_mtime).strftime("%Y%m%d_%H%M%S")
    base_name = src.stem if mtime in src.stem else f"{src.stem}_{mtime}"

    try:
        import zstandard as zstd

        dest = old_dir / f"{base_name}.log.zst"
        counter = 1
        while dest.exists():
            dest = old_dir / f"{base_name}_{counter}.log.zst"
            counter += 1

        cctx = zstd.ZstdCompressor(level=3)
        with src.open("rb") as fin, dest.open("wb") as fout:
            cctx.copy_stream(fin, fout)
    except ImportError:
        dest = old_dir / f"{base_name}.log.gz"
        counter = 1
        while dest.exists():
            dest = old_dir / f"{base_name}_{counter}.log.gz"
            counter += 1

        with src.open("rb") as fin, gzip.open(dest, "wb") as fout:
            shutil.copyfileobj(fin, fout)

    src.unlink(missing_ok=True)
    return dest


def archive_old_logs(log_dir: Path) -> None:
    """Compress any existing `.log` files in `log_dir` into `log_dir/.old/`."""
    if not log_dir.is_dir():
        return
    old_dir = log_dir / ".old"
    for existing in sorted(log_dir.glob("*.log")):
        if not existing.is_file():
            continue
        if existing.stat().st_size == 0:
            existing.unlink(missing_ok=True)
            continue
        try:
            _compress_file_to_old(existing, old_dir)
        except OSError:
            # Skip files currently locked by another running process
            continue


def configure_logging(
    *,
    verbose: bool = False,
    quiet: bool = False,
    log_file: Path | None = None,
    log_dir: Path | None = None,
) -> Path | None:
    """Configure Loguru to log via Rich and to `logs/` (archiving old logs to `logs/.old/`)."""
    logger.remove()

    if quiet:
        level = "WARNING"
    elif verbose:
        level = "DEBUG"
    else:
        level = "INFO"

    logger.add(_rich_sink, level=level, colorize=False, backtrace=verbose, diagnose=verbose)

    target_file: Path | None = None
    old_dir: Path | None = None

    if log_file is not None:
        target_file = log_file
        old_dir = log_file.parent / ".old"
    elif log_dir is not None:
        log_dir.mkdir(parents=True, exist_ok=True)
        archive_old_logs(log_dir)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        target_file = log_dir / f"merc_{stamp}.log"
        old_dir = log_dir / ".old"

    if target_file is not None and old_dir is not None:
        target_file.parent.mkdir(parents=True, exist_ok=True)

        def _rotate_compress(path_str: str) -> None:
            _compress_file_to_old(Path(path_str), old_dir)

        logger.add(
            target_file,
            level="DEBUG",
            rotation="10 MB",
            compression=_rotate_compress,
            encoding="utf-8",
            backtrace=True,
            diagnose=verbose,
        )

    return target_file


def print_banner(version: str) -> None:
    title = Text()
    title.append("MERC", style="bold red")
    title.append(" // ", style="dim")
    title.append("Mirror's Edge Runtime Core", style="bold white")
    title.append(f"  v{version}", style="dim cyan")
    console.print(Panel(title, border_style="red", expand=False, padding=(0, 2)))
