from __future__ import annotations

import platform

import click
from loguru import logger

from merc.msvc import env_for_preset
from merc.paths import find_project_root
from merc.presets import select_preset
from merc.runner import run_command, safe_parallel_jobs


@click.command("test")
@click.option("-p", "--preset", default=None, help="CTest preset name.")
@click.option("-R", "--filter", "test_filter", default=None, help="Run tests matching regex.")
@click.option("-j", "--jobs", type=int, default=None, help="Parallel test jobs.")
@click.option(
    "--output-on-failure/--no-output-on-failure",
    default=True,
    help="Print test output on failure.",
)
def test_cmd(
    preset: str | None,
    test_filter: str | None,
    jobs: int | None,
    output_on_failure: bool,
) -> None:
    """Run CTest unit tests for a preset."""
    paths = find_project_root()
    chosen = select_preset(
        paths.cmake_presets,
        preset,
        prompt="Select test preset",
        only_test_presets=True,
    )

    parallel_jobs = jobs if jobs is not None else safe_parallel_jobs(gib_per_job=1.0)
    cmd = ["ctest", "--preset", chosen.name, "-j", str(parallel_jobs)]
    if output_on_failure:
        cmd.append("--output-on-failure")
    if test_filter:
        cmd.extend(["-R", test_filter])

    run_command(cmd, cwd=paths.root, env=env_for_preset(chosen))


@click.command("bench")
@click.option("-p", "--preset", default=None, help="CMake preset containing merc_bench.")
@click.option("--filter", "bench_filter", default=None, help="Google Benchmark --benchmark_filter.")
@click.option("--build/--no-build", "build_first", default=True, help="Build merc_bench first.")
def bench_cmd(
    preset: str | None,
    bench_filter: str | None,
    build_first: bool,
) -> None:
    """Build and run Google Benchmark suites (merc_bench)."""
    paths = find_project_root()
    chosen = select_preset(paths.cmake_presets, preset, prompt="Select preset for benchmarks")
    env = env_for_preset(chosen)

    if build_first:
        run_command(
            [
                "cmake",
                "--build",
                "--preset",
                chosen.name,
                "--parallel",
                str(safe_parallel_jobs()),
                "--target",
                "merc_bench",
            ],
            cwd=paths.root,
            env=env,
        )

    if chosen.binary_dir is None:
        raise click.ClickException(f"Preset '{chosen.name}' has no binaryDir configured.")

    exe_name = "merc_bench.exe" if platform.system() == "Windows" else "merc_bench"
    candidates = [
        chosen.binary_dir / "bench" / exe_name,
        chosen.binary_dir / "bench" / "Release" / exe_name,
        chosen.binary_dir / "bench" / "Debug" / exe_name,
    ]
    bench_exe = next((c for c in candidates if c.is_file()), None)
    if bench_exe is None:
        raise click.ClickException(
            f"Benchmark binary '{exe_name}' not found under {chosen.binary_dir / 'bench'}. "
            "Ensure -DMERC_BUILD_BENCHMARKS=ON."
        )

    cmd = [str(bench_exe)]
    if bench_filter:
        cmd.append(f"--benchmark_filter={bench_filter}")

    logger.info("Executing benchmark suite: {}", bench_exe.name)
    run_command(cmd, cwd=paths.root)
