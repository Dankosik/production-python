# Aliasing, iterators, resource ownership & imports

Every Python container variable is a reference to a heap object. Trace who can still mutate a shared container, whether an input can be iterated twice, and when a resource closes on early exit.

## Reference aliasing & cache poisoning

- **Snapshot retained caller containers.** Accepting `Sequence[T]` or `Mapping[K, V]` permits read-only inspection without copying. The moment a callee retains the input beyond the call—on an object, in a queue, or across an `await`—snapshot it (`tuple(items)`, `MappingProxyType(dict(headers))`, or copy nested mutable layers) so later caller mutations cannot corrupt stored invariants.
- **Never return mutable objects from `@functools.lru_cache` / `@cache`.** Returning a cached `list`, `dict`, or mutable object lets one caller mutate the shared entry for every future caller. Return immutable values (`tuple`, `frozenset`, frozen dataclasses) or copy on return.
- **Beware shallow copies.** `list.copy()`, `dict.copy()`, and `copy.copy()` share nested containers; validate whether nested elements are immutable before trusting a shallow snapshot.

## Exhaustible iterators & generator resources

- **Distinguish `Iterable` from `Sequence`.** A generator or `Iterator` yields items once. Any function that inspects, validates, logs, or counts `items` before writing them will silently process **zero items** on the second pass when given a generator. Either process in a single streaming pass or declare `Sequence[T]` / materialize explicitly (`batch = tuple(items)`) with an upper bound.
- **Never hide resource ownership inside a bare generator.** A generator holding an open file, lock, HTTP stream, or database cursor (`with open(path) as f: yield from f`) delays teardown until garbage collection if the caller stops iterating early (`break`, `next()`, exception). Under reference cycles or `async def` generators without explicit `aclose()`, cleanup can run in the wrong task or fail after the event loop closes.
- **Own resources with context managers.** Expose `@contextmanager` / `@asynccontextmanager` (or classes implementing `__enter__`/`__exit__`, `__aenter__`/`__aexit__`), compose dynamic sets of resources with `contextlib.ExitStack` / `AsyncExitStack`, and wrap foreign closeable iterators with `contextlib.closing` / `contextlib.aclosing`.

## Teardown order & import-time purity

- **Register cleanup immediately on acquisition.** Enter resources in LIFO order via stacked `with`/`async with` or `ExitStack` so consumers (workers, flushers, metrics hooks) stop before the underlying connection or file closes.
- **Keep module imports pure.** Avoid reading environment variables, opening files/sockets, starting threads, or connecting pools at module import time. Construct runtime dependencies inside an explicit factory or application lifespan so tests stay isolated and pre-fork workers (`gunicorn`/`uvicorn`) never share descriptors (for loop-bound async primitives, call the Skill tool with `python-concurrency`).

[contextlib](https://docs.python.org/3/library/contextlib.html) · [PEP 533 Iterator cleanup](https://peps.python.org/pep-0533/)
