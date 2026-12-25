---
name: python-coder
description: >-
  Python 3.12+ caller contracts, runtime boundaries, and ownership. Use when
  editing Python code or deciding Protocols, validation, exceptions,
  immutability, iterators, or cleanup.
license: MIT OR Apache-2.0
---

# Python caller contracts & ownership

Read the repo's `GLOSSARY.md` and relevant ADRs if present so module, type, and exception names match the project's domain language.

## Engineering judgment

Read a real call and the line after it. On error or cancellation, what can the caller still use, what has already been sent or committed, what must be closed, and may mutating the caller's container corrupt retained state? Put those answers in the **caller contract**.

- Enforce untrusted invariants at runtime once at the trust boundary, then rely on immutable domain objects and strict static typing inside the trusted core.
- Choose the simplest Python representation that makes ordinary calls and recovery clear—functions before classes, `Protocol` before inheritance, keyword-only arguments (`*`) before positional ambiguity. Give each domain decision one owner.
- Keep orchestration readable in execution order. Validate before spending resources, leave rejected input recoverable, and carry the parsed value into the effect. Keep resource lifetimes (`with` / `async with`) and cleanup visible.
- Judge a simplification by what becomes easier to verify. Leave sound code alone when only preference remains.

## Choose the path

- **Small mechanical edit** (private rename, typo, constant, unchanged contract): edit directly, verify green (`ruff format --check`, `ruff check`, strict type checker, `pytest -W error::RuntimeWarning`), and inspect the diff.
- **Substantive change** (features, refactors, bugfixes, contract or seam changes): read [references/pipeline.md](references/pipeline.md) before editing.
- **Multi-branch competitive delivery** (high-stakes irreversible seam with two viable internal designs): tell the user to run `/python-deliver` (user-invoked).
- **Assigned a phase inside `/python-deliver`?** Follow only your phase brief, frozen contract, primary sources, and matching decision references. A review or diagnosis grants no write access.

## Coordinate with other Python skills

Call the Skill tool directly (one skill per call) when entering these branches:

| Need | Skill |
| --- | --- |
| New mechanism, module seam, shared policy, Deletion Test, Design It Twice | `python-engineering-craft` |
| Environments, `pyproject.toml`, `uv.lock`, stdlib replacements, wheels | `python-dependencies` |
| Writing or auditing `pytest` suites, `Hypothesis`, verified runs, mutations | `python-testing` |
| Concurrency, ASGI/HTTP, PostgreSQL, security, or profiling seams | `python-concurrency` · `python-http-api` · `python-postgres` · `python-security` · `python-performance` |
| Root-cause bug diagnosis or independent review | `python-debugging` · `python-review` |

## Core Python references

Read only the references for the decisions you face:

| When deciding | Read |
| --- | --- |
| Functions vs classes, `Protocol`, keyword-only `*`, `__all__`, `src/` layout, docstrings, compatibility | [references/modules.md](references/modules.md) |
| Runtime parsing vs static types, `frozen`/`slots`, `bool`/`None`/`_UNSET`/`NaN`/`Decimal`, UTC `datetime`, unions | [references/values.md](references/values.md) |
| Exceptions vs outcome unions, `BaseException`/`CancelledError`, `from err` vs `from None`, `ExceptionGroup`/`except*`, partial progress | [references/errors.md](references/errors.md) |
| Reference aliasing, `lru_cache` poisoning, `Iterable` vs `Sequence`, generator resource leaks, `ExitStack`, import side effects | [references/ownership.md](references/ownership.md) |
