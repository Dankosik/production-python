---
name: python-testing
description: >-
  Falsifiable pytest suites, vertical red-green slices, Hypothesis, and
  Mutation Mental Test. Use when writing or auditing Python tests, verified
  runs, or diff mutations.
license: MIT OR Apache-2.0
---

# Falsifiable Python tests & Mutation Mental Test

Read the repo's `GLOSSARY.md` and relevant ADRs if present so test and fixture names match the project's domain language.

## Pre-agreed seams & vertical slices

- Name the **seams** under test before writing tests, with a one-line note on what each seam catches and misses. If the interface shape is unclear, call the Skill tool with `python-engineering-craft`.
- Work in **vertical slices**: write one failing test (**red**), implement the minimal code to pass (**green**), then move to the next slice. Keep refactoring separate for review.
- Keep the input, decisive event, and expected outcome visible together. Extract distracting setup into narrow fixtures so a reader can explain a failure without chasing a chain of helpers or `conftest.py` indirection.

## Reject these test anti-patterns

- **Mock drift (`@patch` / `MagicMock`):** patching internal helpers or returning untyped `MagicMock()` lets tests stay green after real signatures, return types, or behaviors break. Test through real local boundaries—mounted ASGI/WSGI apps (`ASGITransport`), loopback TCP for streaming/disconnects, isolated real PostgreSQL/pooler for transactions—or a typed `Protocol` fake tested against the same contract. When mocking a foreign boundary is unavoidable, require `autospec=True` / `spec_set=True`.
- **Implementation-coupled:** tests private `_helpers` or asserts exact internal call counts, breaking on behavior-preserving refactors. Target the public module seam; reserve focused internal unit tests for private algorithms or unreachable limits.
- **Tautological:** computes expected values with the production formula. Derive expected results independently (known-good literals, worked examples, specification).
- **Horizontal slicing:** writing all tests or all production code in bulk before seeing red-green feedback.

## Mutation Mental Test

For every material guard, boundary parser check, defensive snapshot (`tuple(...)`), or cleanup order: mentally delete or invert it and name the exact assertion that turns **red**. When uncertain, apply that mutation in a disposable copy and watch the product test fail for the intended reason.

## Python testing mechanics

- **Caller-visible failure states:** test what the *next* caller observes after rejection, partial progress, exception cleanup, or task cancellation—including mutating caller containers after the call and passing single-pass generators to `Iterable` parameters. Preserve exact assertions on money/Decimal, bounds, tenant isolation, authorization, redaction, and rollback.
- **Deterministic async & time:** pass clocks (`Callable[[], datetime]`) and seeds directly to pure logic; synchronize async tasks with `asyncio.Event` / `asyncio.Barrier` instead of `asyncio.sleep` wall-clock races; cancel and await every test-spawned task.
- **Property-based & stateful testing (`Hypothesis`):** use Hypothesis for parsers, encoders, arithmetic/Decimal invariants, and stateful protocols (`RuleBasedStateMachine`), and pin discovered counterexamples with `@example(...)` regressions.
- **Test isolation:** clear `@lru_cache` / module registries and isolate environment changes via `monkeypatch`; verify order independence with `pytest-randomly` and avoid session-scoped mutable fixtures.
- **Build glue:** call the Skill tool with `python-engineering-craft` for scripts, CI, and test-helper validation.

## Branch references

Open only when entering that branch:

| Need | Read |
| --- | --- |
| Filtered runs, empty selections (exit 5), hidden skips, `-W error::RuntimeWarning`, or test-freeze inventories (**verified test events**) | [references/runs.md](references/runs.md) |
| Diff mutations with `mutmut` 3+, manual targeted mutations, and outcome triage | [references/mutation.md](references/mutation.md) |

## Done when

Every modified invariant has an independent-expectation test at the seam making the promise, kills its `Mutation Mental Test`, and passes with **verified test events** (zero empty selections, zero hidden skips, zero unawaited-coroutine warnings).
