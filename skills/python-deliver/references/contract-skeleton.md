# Contract skeleton

Use only the task, existing sources, real callers, and `pyproject.toml`. Keep implementation logic, new tests, and audit material out of scope.

## Design the caller contract

- Compare two materially different public designs for the hardest choice (call the Skill tool with `python-engineering-craft` and `python-coder` as needed).
- Exercise boundary cases in real caller syntax: malformed untrusted input, omitted vs `None`, equality at limits, single-pass iterables, caller container mutation, and partial failure. Confirm resolved dependencies can satisfy the contract.
- Make direction, units, timezone awareness, runtime validation rules, mutability/iterator guarantees, exception or union outcomes, concurrency safety, context cleanup, and safe retry/resume explicit in signatures, type annotations, `__all__`, and docstrings.
- Expose only data a caller constructs, passes, or inspects; preserve existing calls and wire formats outside the authorized change; disambiguate swappable same-type arguments with keyword-only `*` without wrapping simple values unnecessarily.

## Deliver a verified skeleton

- Edit only required public declarations (`Protocol`s, frozen dataclasses, exception classes, function signatures, schema definitions, `__all__`, contract docstrings) and minimal placeholders (`raise NotImplementedError` for nontrivial new or changed bodies—skeleton only, never shipped). Leave untouched bodies, files, tests, and lockfiles intact (except a minimal `pyproject.toml` for a genuinely new package).
- Run `ruff format --check`, `ruff check`, the repository's strict static type checker (`ty` / `basedpyright` / `pyrefly` / `mypy --strict`), and a clean import check on affected production modules and dependent production callers. If a mandated breaking change fails type checking in a frozen caller, report that exact blocker instead of silently adding compatibility shims.

## Required output

Return the verified snapshot, exact lint/type-check/import commands, and **3–5 falsifiable invariants** for downstream testing.
