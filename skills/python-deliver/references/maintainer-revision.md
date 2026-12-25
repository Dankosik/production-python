# Maintainer revision (behavior frozen)

Start in a fresh isolated clone at `green_sha`. Read from the module contract through its callers; for existing files inspect `git diff -U5 <integration-base>..HEAD -- <file>`. Own all of new production files and only changed functions, classes, and cohesive units in existing files—leave unrelated code untouched.

## Invariant: preserve behavior exactly

Keep tests, `conftest.py`, fixtures, generated inputs, `pyproject.toml`, lockfiles, and non-Python files completely frozen. Preserve `__all__`, public names, parameter names and positional/keyword boundaries (`/` and `*`), default values, exception hierarchy and precedence, validation order, diagnostics, metrics, wire JSON, headers, cancellation, fairness, `None` vs omitted, partial writes, snapshotting, and context teardown order.

## Structural clarity pass

Read from a real call. Improve only where a next maintainer could misread mode, state transition, ownership, or last effect:
- Replace custom machinery with a standard-library operation when it settles the question directly.
- Inline stateless classes, wrappers, or helpers that merely relocate a branch without hiding a decision (`Deletion Test`), while keeping shared policy under one owner.
- Before merging similar branches, trace failure and cleanup through both—identical success paths can carry different context-manager or snapshotting obligations.

Stop at personal taste. Leave in-scope production Python edits uncommitted, supply exact verification commands and outputs, and report suspected behavioral defects separately without editing behavior here.

## Required output headings (in order)

### Changes
Group by structural improvement, or `None`.

### Left alone
Sound decisions worth preserving.

### Suspected defects
`file:line`, trigger, and actual vs expected, or `None`.
