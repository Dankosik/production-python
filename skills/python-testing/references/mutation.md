# Mutation evidence & triage

What did this mutation disprove?

## Diff mutations

Work in an isolated clean Git copy with history back to the integration base. Enumerate changed production Python modules from the full base-to-candidate diff (including additions, renames, and package `__init__.py` exports), and account explicitly for deleted code, generated code, and modules without tests. Establish a green baseline with [verified test events](runs.md) first.

With [mutmut 3+](https://mutmut.readthedocs.io/) configured in `pyproject.toml` (`[tool.mutmut]` setting `source_paths` and `pytest_add_cli_args_test_selection`), scope execution to changed functions or modules:

```sh
mutmut run "pkg.module.x_target_function*"
mutmut results
```

- Verify `mutmut` version, effective `[tool.mutmut]` config, active Python interpreter, changed lines, mutant IDs, statuses, and final tree against the diff. Keep mutation caches (`.mutmut-cache`, `mutants/`) outside committed artifacts.
- **When automated operators miss a Python defect:** AST mutators frequently do not generate a mutant for removing a defensive `tuple(...)` snapshot, removing `isinstance(v, bool)`, removing `math.isfinite`, removing `extra="forbid"`, or dropping `is None` vs truthiness. Apply that single mutation manually in a disposable copy, confirm it still passes linting/typing (or runs cleanly), and run the same named `pytest` case on both trees: it must pass on the original and fail on the mutant. Report manual targeted evidence separately from automated `mutmut` output.

## Outcome triage

A failed baseline invalidates the run. Record file, line, operator/mutant ID, and reason for every outcome:

- **KILLED:** confirm the intended test caught the mutated behavior; investigate incidental failures.
- **SURVIVED or NOT CHECKED:** trace a reachable input. If behavior matters, add a deterministic test that passes on the original and fails on the mutant; if the contract was already broken, retain a red regression and fix production separately.
- **TIMEOUT:** verify the test started and replay with adequate resources; separate a real hang/infinite loop from CPU contention and keep unresolved timeouts visible.
- **SEGFAULT, SUSPICIOUS, or SKIPPED:** identify the runtime/setup error—none proves detection. Explain every uncovered changed region.

Justify equivalent mutants from reachable state, delete dead guards when authorized, and preserve frozen APIs, valid tests, and lockfiles. Re-run `ruff`, strict type checking, affected `pytest` cases, and affected mutations after repairs, reporting both evidence and remaining gaps.
