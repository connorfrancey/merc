from __future__ import annotations

import logging
import os
from pathlib import Path
import platform
import shutil
import socket
import threading
import webbrowser

import click
from loguru import logger

from merc.console import console
from merc.msvc import load_msvc_env
from merc.paths import find_project_root
from merc.runner import run_command, safe_parallel_jobs


def _find_available_port(host: str, preferred_port: int, *, max_attempts: int = 50) -> int:
    """Return `preferred_port` if bindable, otherwise pick the next free port (avoids WinError 10013)."""
    for candidate in range(preferred_port, preferred_port + max_attempts):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            try:
                sock.bind((host, candidate))
                return candidate
            except OSError:
                continue
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind((host, 0))
        return int(sock.getsockname()[1])


def _serve_with_flask(out_dir: Path, host: str, port: int, open_browser: bool) -> None:
    try:
        from flask import Flask, abort, send_from_directory
    except ImportError as exc:
        raise click.ClickException(
            "Flask is not installed. Run `uv sync` to install dependencies."
        ) from exc

    bound_port = _find_available_port(host, port)
    if bound_port != port:
        logger.warning(
            "Port {} is unavailable or reserved by Windows; using port {} instead.",
            port,
            bound_port,
        )

    app = Flask(__name__, static_folder=None)

    # Silence Werkzeug's noisy default banner/logs in favor of Loguru/Rich
    logging.getLogger("werkzeug").setLevel(logging.ERROR)

    @app.route("/", defaults={"req_path": ""})
    @app.route("/<path:req_path>")
    def serve_docs(req_path: str) -> object:
        target = (out_dir / req_path).resolve()
        try:
            target.relative_to(out_dir)
        except ValueError:
            abort(403)

        if target.is_dir():
            index_file = target / "index.html"
            if index_file.is_file():
                rel = index_file.relative_to(out_dir).as_posix()
                return send_from_directory(out_dir, rel)
            abort(404)

        if target.is_file():
            rel = target.relative_to(out_dir).as_posix()
            return send_from_directory(out_dir, rel)

        html_fallback = target.with_suffix(".html")
        if html_fallback.is_file():
            rel = html_fallback.relative_to(out_dir).as_posix()
            return send_from_directory(out_dir, rel)

        abort(404)

    url = f"http://{host}:{bound_port}"
    logger.info("Serving MERC docs with Flask at {} (Ctrl+C to stop)", url)
    console.print(f"[accent]Serving docs (Flask):[/accent] {url}  [dim](Ctrl+C to stop)[/dim]")

    if open_browser:
        threading.Timer(0.6, webbrowser.open, args=(url,)).start()

    try:
        app.run(host=host, port=bound_port, debug=False, use_reloader=False, threaded=True)
    except KeyboardInterrupt:
        logger.info("Stopped Flask docs server.")


@click.command("docs")
@click.option(
    "-o",
    "--output",
    type=click.Path(path_type=Path),
    default=None,
    help="Output directory for generated Flash docs (default: build/docs/site).",
)
@click.option("--serve", is_flag=True, help="Host generated docs locally with Flask.")
@click.option("--host", default="127.0.0.1", show_default=True, help="Bind address for Flask.")
@click.option("--port", type=int, default=5000, show_default=True, help="Preferred HTTP port.")
@click.option(
    "--open/--no-open",
    "open_browser",
    default=True,
    help="Automatically open the docs URL in your browser when serving.",
)
@click.option("--skip-build", is_flag=True, help="Skip running flash (useful with --serve).")
@click.option(
    "-j",
    "--jobs",
    type=int,
    default=None,
    help="Parallel worker count (defaults to safe CPU/RAM-aware core count).",
)
def docs_cmd(
    output: Path | None,
    serve: bool,
    host: str,
    port: int,
    open_browser: bool,
    skip_build: bool,
    jobs: int | None,
) -> None:
    """Generate MERC documentation with Flash (geode-sdk/flash) and optionally host with Flask."""
    paths = find_project_root()
    out_dir = (output or (paths.build_dir / "docs" / "site")).resolve()

    if not skip_build:
        flash_bin = shutil.which("flash")
        if flash_bin is None:
            raise click.ClickException(
                "'flash' was not found in PATH.\n"
                "Install it with: cargo +nightly install --git https://github.com/geode-sdk/flash"
            )
        if not paths.flash_toml.is_file():
            raise click.ClickException(f"flash.toml not found at {paths.flash_toml}")

        out_dir.mkdir(parents=True, exist_ok=True)
        parallel_jobs = jobs if jobs is not None else safe_parallel_jobs()
        base_env = (
            load_msvc_env("x86")
            if platform.system() == "Windows" and not shutil.which("cl")
            else dict(os.environ)
        )
        env = {
            **base_env,
            "CMAKE_BUILD_PARALLEL_LEVEL": str(parallel_jobs),
            "RAYON_NUM_THREADS": str(parallel_jobs),
        }
        logger.info("Generating docs with {} parallel jobs", parallel_jobs)
        run_command(
            [flash_bin, "-i", str(paths.root), "-o", str(out_dir), "--overwrite"],
            cwd=paths.root,
            env=env,
        )
        console.print(f"[success]Docs generated at[/success] [accent]{out_dir}[/accent]")

    if serve:
        if not out_dir.is_dir():
            raise click.ClickException(f"Docs directory does not exist: {out_dir}")
        _serve_with_flask(out_dir, host, port, open_browser)
