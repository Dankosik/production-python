# What should a Python caller be able to tell?

A typed Python function accepts `items: Iterable[str]` and `limit: float | None`. Every static type check passes. Then a caller passes a generator instead of a `list`, or a client sends `{"amount": NaN}` or `limit=0`. The double-iterated generator silently writes zero rows, `NaN` sails past `< 0` and `> limit`, and `if limit:` turns zero into unlimited admission.

This gap between erased static annotations and dynamic runtime behavior drives the [boundary examples](examples/boundary-nan-and-zero.md), the [iterable and snapshot examples](examples/iterable-and-snapshot.md), and the [examples/records](../examples/records/src/records/batch.py) package.

## Which parts came from Production Rust and Production Go?

The architecture builds directly on [Production Rust](https://github.com/Dankosik/production-rust) and [Production Go](https://github.com/Dankosik/production-go):

- Eleven model-invoked domain skills plus one user-invoked multi-branch orchestrator (`python-deliver`) with zero ambient context load and a uniform `python-` prefix so all three suites install side by side cleanly.
- Shared vocabulary (`Deep module`, `Seam`, `Caller contract`, `Owner`, `Deletion Test`, `Native-First`, `Design It Twice`) paired with progressive disclosure (`SKILL.md` routing to focused `references/*.md`), verified test events, gated 6-phase red-loop debugging, and fresh-context parallel two-axis review.
- Mechanical CI verification extracting every fenced Python example, proving a live rejected lint fixture line-by-line, and validating all four plugin manifests.

## Where Python changes the answer

Porting Rust `Result` monads or Java-style wrapper classes into Python fights the language. Conversely, generic PEP 8 style rules miss the defects that actually break production Python services:

- **Runtime boundaries vs erased annotations.** Static types (`int`, `Literal`, `TypedDict`, `Sequence`, `Final`) vanish at runtime. Enforce strict runtime parsing once at trust boundaries (rejecting unknown fields, `NaN`/`Infinity`, and `bool`-as-`int`, distinguishing `0` from `None` and omitted `PATCH` fields from `null`), then trust immutable value objects and strict static checking (`ty` / `basedpyright` / `pyrefly` / `mypy --strict`) inside the core ([values.md](../skills/python-coder/references/values.md)).
- **Mutability, iterators, and resource lifetimes.** `@dataclass(frozen=True, slots=True)` still permits mutating an inner `list` or `dict`; `@lru_cache` returning a mutable container poisons future callers; passing a generator to an `Iterable` parameter that iterates twice silently drops data; and hiding open resources inside a bare generator delays teardown until GC. Snapshot retained inputs (`tuple`, `frozenset`, `MappingProxyType`, or `frozendict` on Python 3.15+), distinguish `Iterable` from `Sequence`, and own resources with context managers and `ExitStack`/`AsyncExitStack` ([ownership.md](../skills/python-coder/references/ownership.md)).
- **Exceptions, `BaseException`, and `ExceptionGroup`.** Idiomatic Python uses EAFP exceptions for failures and reserves discriminated unions (`match` + `assert_never`) for expected domain outcomes. Bare `except:`/`except BaseException:` breaks `asyncio.CancelledError`; `raise ... from None` still leaves the inner exception on `__context__`; and `asyncio.TaskGroup` raises `ExceptionGroup`, which plain `except DomainError:` misses unless caught with `except*` ([errors.md](../skills/python-coder/references/errors.md), [exception chaining example](examples/exception-chaining-resume.md)).
- **Pythonic seams.** Functions, modules, narrow `Protocol`s, and keyword-only arguments (`*`) eliminate stateless single-method classes, deep inheritance/MRO trees, and positional argument swaps ([modules.md](../skills/python-coder/references/modules.md)).
- **Tri-model concurrency.** Choose deliberately between sequential code, `asyncio` (`TaskGroup`, bounded `Semaphore`/`Queue`, non-blocking loop, shielded bounded cleanup), bounded `to_thread` (knowing `asyncio` cancellation does not interrupt OS threads), `ProcessPoolExecutor` with `spawn`/`forkserver` (never `fork` in multithreaded/async apps), and free-threaded Python 3.14t+ (PEP 779, never trusting the GIL as a mutex) ([python-concurrency](../skills/python-concurrency/SKILL.md), [TaskGroup example](examples/taskgroup-cancel-cleanup.md)).
- **Mock drift & unawaited coroutines in tests.** Python's `@patch` and `MagicMock` make mock drift effortless; prefer real local seams (`ASGITransport`, loopback TCP, real PostgreSQL) or typed `Protocol` fakes, enforce `python -X dev -m pytest -W error::RuntimeWarning -W error::ResourceWarning --strict-markers --strict-config` with JUnit XML verification, and pair `Hypothesis` with `mutmut` 3+ / manual targeted mutations ([python-testing](../skills/python-testing/SKILL.md)).

## What was exercised for 0.1.0?

| Probe | Observation |
| --- | --- |
| Three Python toolchains on darwin/arm64 | Python 3.12.13, 3.14.11, and 3.15.2 each passed all 5 fenced Markdown blocks (8 named tests) under `ruff format --check`, `ruff check --config lints/ruff.toml --ignore S101`, `ty 1.5.0 --error-on-warning`, `mypy 2.5.0 --strict`, and `python -X dev -m pytest -W error::RuntimeWarning -W error::ResourceWarning` with verified JUnit XML events. |
| Example packages & scripts | `examples/quota` (5 tests), `examples/records` (5 tests), and `scripts/*.py` passed `ruff`, `ty --error-on-warning`, `mypy --strict`, and `python -X dev -m pytest` on both Python 3.12.13 and 3.14.11. |
| Mechanical lint fixture | `lints/testdata/rejected.py` triggered all 13 deliberate diagnostics (`ASYNC230`, `ASYNC251`, `B006`, `BLE001`, `DTZ005`, `FBT001`, `PTH123`, `RUF006`, `RUF012`, `S101`, `S301`, `S602`, `TID251`) on their exact lines under `ruff 0.17.8` with zero unexpected findings. |
| Mutation sensitivity (`mutmut` 3+) | On `examples/quota`, `quota.limit.x_admit__mutmut_10` (`amount <= limit.cap` → `amount < limit.cap`) survived without `test_equal.py` (8/10 killed) and was killed when `test_equal.py` ran (9/10 killed; the remaining survivor only altered an exception message string inside a matched substring). |
| Manual targeted mutation | Injecting a pre-pass `sum(1 for _ in records)` into `examples/records` left `test_records.py` green (2/2 passed) while immediately turning `test_repro.py` red on single-pass generator capture (`() == ('first', 'second')`) and bounded streaming rejection. |
| Packaging & leak scans | `scripts/check-skill.py` validated all 12 skills, 51 Markdown files, invocation sync, local links/anchors, and 4 plugin manifests; `scripts/check-leaks.py` + `gitleaks` and `actionlint` passed cleanly. |

The local probes verify the distribution's mechanical checks, examples, lint fixture, and mutation behavior. They did not exercise a deployed PostgreSQL instance, PgBouncer pooler, or remote ASGI service. See the [verification commands](../README.md#verify-this-distribution) to reproduce the package checks.
