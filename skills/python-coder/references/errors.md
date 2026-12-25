# Exceptions, chaining, ExceptionGroup & partial progress

Write the caller's recovery branch first to decide what a failure must expose.

## Exceptions vs outcome unions

- **Use exceptions for abnormal failures (EAFP).** Idiomatic Python raises typed exceptions for invalid input, I/O failure, violated preconditions, and broken boundaries rather than wrapping every return value in custom `Result` monads that fight `with`, `TaskGroup`, and tracebacks.
- **Use union return types for expected domain outcomes.** When callers must branch on every non-exceptional result (for example `Admitted | RateLimited | Denied`, or `CommitConfirmed | CommitUnknown`), return a small union of frozen dataclasses and enforce exhaustive handling with `match` + `typing.assert_never`.
- **Keep exception hierarchies shallow and matchable.** Define one package base exception (`class BillingError(Exception): ...`) with concrete subclasses only for failure modes a caller actually branches on. Branch on concrete exception types or structured attributes, and emit bounded static error codes in metric labels rather than matching error message text.

## Chaining, BaseException & ExceptionGroup

- **Keep `BaseException` propagating.** Catch concrete `Exception` subclasses; if a teardown block must observe `BaseException` (such as `KeyboardInterrupt`, `SystemExit`, or `asyncio.CancelledError`), re-raise it unconditionally so cancellation and shutdown signals are never lost.
- **Chain vs translate intentionally:**
  - `raise StorageError("read failed") from err` preserves `__cause__` when callers or operators legitimately trace the underlying failure.
  - `raise ConfigError("invalid port") from None` hides internal parser or driver tracebacks from formatted output (`__suppress_context__ = True`). **Caveat:** Python still attaches the original object to `err.__context__`; audit error reporters and structured loggers so inner secrets cannot leak through `__context__` (call the Skill tool with `python-security`).
- **Handle `ExceptionGroup` with `except*`.** Plain `except DomainError:` does **not** catch `DomainError` wrapped inside an `ExceptionGroup` (raised by structured concurrency and multi-error teardown—call `python-concurrency` for `TaskGroup` cancellation rules). Use `except* DomainError as eg:` wherever grouped exceptions can propagate.
- **Preserve primary failures during teardown.** Guard secondary cleanup failures in `finally` or `__exit__` so they do not silently mask the primary exception unless the contract surfaces both (e.g., via `ExceptionGroup`).

## Partial progress & safe resume

- Returning a count of accepted items or raising an error carrying `accepted: int` supports resuming at `items[accepted:]` **only when a failed item leaves zero partial effect** (atomic per-item sink).
- Against a streaming file, socket, or non-transactional writer, a failed item may have already flushed a prefix; retrying from `accepted` can duplicate bytes. Promise resume only with an explicit byte offset, a transaction, an idempotent sink, or a documented recovery protocol.
- **Flush and close errors matter.** Exiting a `with` block flushes buffered streams (`io.BufferedWriter`, compressed files) and can raise `OSError`; propagate flush/close errors rather than suppressing `__exit__`.

[Built-in Exceptions](https://docs.python.org/3/library/exceptions.html) · [PEP 654 Exception Groups](https://peps.python.org/pep-0654/)
