# Threads, free-threading, processes & ContextVar

## Threads & the GIL myth

- **Never rely on the GIL as a mutex.** Compound operations (`if key not in cache: cache[key] = ...`, read-modify-write counters, or any container access invoking Python `__eq__`/`__hash__`) release or switch the GIL between bytecodes even on classic CPython. Protect shared mutable state with `threading.Lock` or publish immutable snapshots (`tuple`, `frozenset`, frozen dataclasses, `frozendict` in Python 3.15+).
- **Free-threaded Python 3.14+ (PEP 779):** officially supported no-GIL builds remove incidental GIL serialization on shared objects and lazy singletons. Check `sys._is_gil_enabled()` when claiming free-threaded execution, verify every loaded C/Rust extension declares no-GIL safety (otherwise importing an incompatible extension re-enables the GIL at runtime!), and guard shared caches/registries explicitly.
- **Threads are not interruptible by `asyncio` cancellation.** When `await asyncio.to_thread(fn)` is cancelled, Python cancels the *await*, **not** the OS thread executing `fn`. The worker thread continues holding its threadpool slot, locks, and downstream connections until `fn` returns. Pass an explicit `threading.Event` stop flag or socket timeout to long-running thread work, and size dedicated `ThreadPoolExecutor(max_workers=...)` pools separately from the default loop executor.

## Processes & fork safety

- **Use `spawn` or `forkserver`, never `fork`, in multithreaded or async apps.** Calling `os.fork()` (the legacy Unix default for `multiprocessing`) inside a process with active threads, locks, logging handlers, OpenSSL state, or an event loop copies locked mutexes with dead owners and duplicates open database/HTTP file descriptors, causing hangs and protocol corruption. Create pools via `multiprocessing.get_context("spawn")` (or `"forkserver"` on POSIX).
- **Treat pickle boundaries as explicit wire contracts.** `ProcessPoolExecutor` pickles arguments and results across processes; pass small immutable data structures or identifiers rather than live clients, sessions, or closures. Always bound `max_workers` and pass timeouts to `future.result(timeout=...)`.

## Request context (`ContextVar`)

- **Use `contextvars.ContextVar` instead of `threading.local()`** for request IDs, tenant scopes, and tracing correlation in async services. `asyncio.to_thread` copies the current context into the worker thread automatically, whereas `loop.run_in_executor(pool, ...)` does **not**—wrap custom executor calls in `contextvars.copy_context().run(...)` so tenant and request context is not silently dropped.
- **Store immutable values in `ContextVar` and reset tokens in `finally`.** `copy_context()` copies the mapping shallowly—storing a mutable `dict` or `list` inside a `ContextVar` leaks mutations across sibling tasks. Always capture `token = var.set(value)` and call `var.reset(token)` in `finally`.

[PEP 779 Free-Threaded Python](https://peps.python.org/pep-0779/) · [contextvars](https://docs.python.org/3/library/contextvars.html) · [multiprocessing contexts](https://docs.python.org/3/library/multiprocessing.html#contexts-and-start-methods)
