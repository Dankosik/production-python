---
name: python-concurrency
description: >-
  Python concurrency ownership across asyncio, threads, processes, and
  free-threading. Use when designing or auditing TaskGroup, cancellation,
  locks, queues, executors, ContextVar, or shutdown.
license: MIT OR Apache-2.0
---

# Concurrency, cancellation & execution models

Keep work sequential whenever sequential code meets the **caller contract**. Before launching concurrent work, choose the runtime model matching the bottleneck and name who owns every task, slot, and cleanup step after the caller cancels or exits.

## Choose the right Python model

| Workload | Default model |
| --- | --- |
| High-fanout network I/O | `asyncio` (`TaskGroup`) or `anyio` |
| Blocking sync I/O or sync C driver called from async | Bounded `asyncio.to_thread` / `ThreadPoolExecutor` |
| CPU-bound Python bytecode (standard GIL build) | `ProcessPoolExecutor` with `spawn`/`forkserver` (or C/Rust extension releasing the GIL) |
| CPU-bound Python on verified free-threaded 3.14t+ (PEP 779) | Bounded `ThreadPoolExecutor` with explicit locks or immutable state |

## Core invariants

- **Structured ownership**: spawn tasks inside an owning `asyncio.TaskGroup` or `anyio.create_task_group()` so failures cancel siblings and teardown joins every child. Never fire-and-forget `asyncio.create_task()` (`RUF006`—the event loop holds only a weak reference and can GC running tasks).
- **Bound work before launching**: apply `asyncio.Semaphore`, a bounded `asyncio.Queue(maxsize=N)`, or a bounded worker pool *before* creating coroutines or futures. Recheck eligibility after waiting.
- **Keep the event loop non-blocking**: never run synchronous I/O, `time.sleep`, heavy JSON/regex/compression, or password hashing on the event loop thread.
- **Distinct stop states**: separate *cancellation requested*, *work stopped*, and *resource released*. Remember a caller timing out or disconnecting can leave a background thread, process, or remote call still holding capacity.

## Branch references

Open only the branch you are deciding:

| When deciding | Read |
| --- | --- |
| `TaskGroup`, `CancelledError`/`uncancel`, `asyncio.shield`, `asyncio.timeout`, queues, shielded async cleanup | [references/asyncio.md](references/asyncio.md) |
| GIL myths, free-threaded 3.14t+ (PEP 779), `to_thread`, `ProcessPoolExecutor` `spawn` vs `fork`, `ContextVar` | [references/threads-and-processes.md](references/threads-and-processes.md) |

## Done when

Tests (with `-W error::RuntimeWarning` and deterministic event synchronization via `python-testing`) exercise the last permitted admission, a cancelled waiter, and the next caller after cleanup, with zero dangling tasks or unawaited coroutines.
