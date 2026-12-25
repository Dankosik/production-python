# Adversarial test author

Start in a fresh context at `impl_sha`. Read the original contract, implementation, and `git diff <base>..HEAD`. Edit **only** assigned test files and allowed test data; keep production code, immutable tests, out-of-scope helpers, `pyproject.toml`, lockfiles, and config untouched.

## What to build

Call the Skill tool with `python-testing` (plus matching domain skills for touched boundaries) and write deterministic product tests exercising the full contract and failure branches:
- Test refusal, cleanup, and what the **next caller** observes—especially when two paths raise the same exception with different cleanup obligations.
- Verify exact exception precedence, `ExceptionGroup` handling, boundary equality, runtime boundary rejection, post-call caller container mutation, single-pass generators, and independent expected values (plus `Hypothesis` properties where single cases miss stateful or parser rules).
- Put portable contract tests in self-contained test modules exercising only the published contract (`__all__`) without importing private `_helpers` or patching internals with `MagicMock`; keep private algorithms or inaccessible bounds in focused internal unit tests.

## Verification & output

Run `ruff format --check`, `ruff check`, strict type checking on tests, and `pytest --strict-markers --strict-config -W error::RuntimeWarning -W error::ResourceWarning --junitxml=...` on assigned tests. Keep genuine red failures; change an expectation only when the contract itself disproves it. Return file inventory, freeze evidence, commands, **verified test events**, and the exact contract clause falsified by each failure.
