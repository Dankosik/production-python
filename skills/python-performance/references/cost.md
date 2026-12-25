# Hot-path idioms & Python runtime cost

Apply these only to a **measured** bottleneck; preserve readability and bounds everywhere else.

- **Eliminate I/O and N+1 round-trips first.** Batching database queries, eliminating SQLAlchemy lazy loads, and moving repeated remote lookups into bounded caches beat Python bytecode micro-tricks by orders of magnitude.
- **Stream instead of materializing.** Process large files, HTTP bodies, and query cursors in bounded chunks or single-pass iterators rather than loading full lists into RAM—while keeping explicit size caps and context-managed cleanup.
- **Push tight CPU loops to C/Rust/stdlib.** Built-ins (`itertools`, `collections`, `bisect`, `heapq`, `struct`, `memoryview`), vectorized libraries (NumPy/Polars), or targeted Rust/PyO3 kernels run 10–100x faster than clever pure-Python loops without mangling Python control flow.
- **Cut serialization and validation overhead on hot API paths.** Construct Pydantic `TypeAdapter` once at startup rather than per request; when JSON/schema serde dominates a measured profile, switch the boundary parser to `msgspec` or `orjson`.
- **Reduce per-object memory with `slots=True`.** On types instantiated hundreds of thousands of times (domain rows, AST nodes, events), `@dataclass(frozen=True, slots=True)` removes the per-instance `__dict__` and cuts memory footprint substantially.
- **Measure cold-start import graphs.** Profile CLI or serverless startup with `python -X importtime` and defer heavy optional imports to the cold branch that uses them (or PEP 810 lazy imports on Python 3.15+).
