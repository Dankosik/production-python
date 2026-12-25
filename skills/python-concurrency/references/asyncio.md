# asyncio cancellation, TaskGroup & bounded queues

## Cancellation & ExceptionGroup

- **Propagate `asyncio.CancelledError`.** Catching `CancelledError` without re-raising breaks `asyncio.timeout()`, `TaskGroup`, and caller cancellation. If you must perform cleanup on cancellation, run cleanup in `finally` or `except asyncio.CancelledError:` and always `raise` (never manually call `task.uncancel()` unless implementing a custom cancel scope).
- **Catch `ExceptionGroup` with `except*`.** `asyncio.TaskGroup` wraps one or more child exceptions in an `ExceptionGroup` (or `BaseExceptionGroup`). Use `except* MyError as eg:` rather than `except MyError:`.
- **Beware `asyncio.shield()`.** Shielding detaches the caller's wait from the inner task, **not** the inner task from its lifecycle. If the outer task cancels while the shielded task continues running, nobody awaits its completion, holds its capacity permit, or collects its exception unless an explicit owner tracks it.
- **Shielded, bounded async cleanup.** Inside `finally` or `__aexit__`, if the task is already cancelled, the first `await` (rollback, lease release, socket close) will immediately raise `CancelledError`. Wrap mandatory remote/DB cleanup in a bounded cleanup scope (`anyio.CancelScope(shield=True)` with a timeout, or a dedicated shutdown task under an explicit supervisor) and bound its duration so shutdown cannot hang forever.

## Admission, queues & loop hygiene

- **Avoid unbounded `asyncio.gather()`.** Materializing a coroutine per item across an unbounded sequence creates unbounded sockets and memory pressure; feed bounded workers via a capped semaphore or bounded queue instead.
- **Preserve `queue.task_done()` on every path.** Always call `queue.task_done()` in `finally` after `queue.get()`, or `queue.join()` will deadlock on the first worker exception. On shutdown, cancel workers or send explicit sentinels after all producers finish.
- **Hold no locks across slow or cancelling external I/O unless required.** Recheck cached state and generation tokens after re-acquiring an `asyncio.Lock`.
- **Defer primitive creation to the running loop.** Create `asyncio.Lock`, `Event`, `Semaphore`, `Queue`, and async clients inside an `async def` factory or lifespan—never at module import time.
- **Keep strong references when a supervisor owns background tasks.** If a task legitimately outlives a request (e.g., an owned supervisor queue), store it in a tracked `set[asyncio.Task[object]]`, attach `add_done_callback` to remove it and log/escalate unexpected failures, and cancel + `await` the set during shutdown.

[asyncio TaskGroup](https://docs.python.org/3/library/asyncio-task.html#task-groups) · [asyncio Cancellation](https://docs.python.org/3/library/asyncio-task.html#task-cancellation)
