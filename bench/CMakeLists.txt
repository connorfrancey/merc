# ======================================================================================================================
# Benchmarks (Google Benchmark)
# ======================================================================================================================
add_executable(merc_bench
    bench_smoke.cpp
)

merc_configure_target(merc_bench FOLDER "MERC/Benchmarks")

target_link_libraries(merc_bench PRIVATE
    MERC::MERC
    MERC::compiler_options
    benchmark::benchmark
    benchmark::benchmark_main
)
