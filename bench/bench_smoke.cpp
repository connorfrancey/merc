#include <MERC/merc.h>

#include <benchmark/benchmark.h>

static void BM_MercVersion(benchmark::State& state)
{
    for (auto _ : state)
    {
        auto v = merc::version();
        benchmark::DoNotOptimize(v);
    }
}
BENCHMARK(BM_MercVersion);
