---
name: python-performance
description: >-
  Measured Python profiling and benchmarks. Use when measuring latency, event
  loop lag, CPU hotspots, tracemalloc/memray RSS retention, or import startup.
license: MIT OR Apache-2.0
---

# Performance profiling & benchmarks

Fix the workload, baseline, target, and rollback threshold before changing code. Include the final byte for streaming clients, event-loop queue wait time under load, and identical failure mixes on both sides—a microbenchmark alone cannot prove service p99.

## Measure before optimizing

- **Comparable runs:** match Python version, GIL vs free-threaded build (`sys._is_gil_enabled()`), C-extension versions, worker count, and environment. Repeat and interleave base and candidate runs using `pyperf` or `pytest-benchmark` (never a single `time.perf_counter()` run, which misses warmup, GC pauses, and variance).
- **Pick the right tool:**
  - Low-overhead CPU & wall-time sampling → `py-spy`, `scalene`, or Python 3.15+ built-in Tachyon (`python -m profiling.sampling`, PEP 799) rather than `cProfile` alone (deterministic tracing inflates small Python calls and hides C/GIL waits).
  - Event-loop stalls → `PYTHONASYNCIODEBUG=1` (`loop.slow_callback_duration`) and loop-lag histograms.
  - Memory & native leaks → `tracemalloc` (Python allocations) and `memray` (Python + C/Rust native allocations); separate retained Python objects (`gc.get_referrers`) from `pymalloc` / `glibc` arena RSS fragmentation (OS RSS alone does not prove a leak).
  - Startup latency (CLIs / serverless) → `python -X importtime`.

For a confirmed hotspot, read [references/cost.md](references/cost.md) (algorithmic/I/O wins, C/vectorized offloading, `slots=True`, serialization, import latency).

## Done when

Measured before/after evidence supports the added complexity while preserving cancellation, ordering, backpressure, memory bounds, and recovery; keep the simpler implementation whenever measurements cannot separate them, and state remaining hypotheses separately from measured effects.
