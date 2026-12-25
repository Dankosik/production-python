# Coordinator evidence & isolation

## Freeze

Record the input SHA and clean tree before work begins. Verify allowed scope in the assigned clone using `git status --porcelain -uall`, `git diff --name-status --no-renames <frozen-sha> --`, and `git diff <frozen-sha> -- '*.py'`, covering staged/unstaged edits, HEAD drift, deletions, mode changes, new files, `conftest.py`, fixtures, `pyproject.toml`, lockfiles, and generated files. Review new files directly—a `test_` prefix alone never proves scope.

- **Test author**: allow only assigned tests and test data.
- **Maintainer revision**: allow only assigned production Python files (tests, `conftest.py`, fixtures, contracts, `pyproject.toml`, lockfiles, and config stay frozen).

Reject any scope breach before repair or acceptance, bind uncommitted evidence to the exact materialized tree, and verify the accepted commit matches that tree.

## Peer suites

Build a per-package manifest from `pytest --collect-only -q`, the diff, and **verified test events** (call the Skill tool with `python-testing`), including test modules, `conftest.py`, markers, fixtures, test data, goldens, Hypothesis databases/seeds, and env. Mark exact portable node IDs run on the donor.

| Observation | Action |
| --- | --- |
| Test imports only public `__all__` symbols and uses no internal mocks | Port with its inputs after confirming zero private `_helper` or monkeypatch dependencies. |
| Internal test calls only stable public operations | Port if names, initialization, and dependencies have identical meaning. |
| Test imports private `_symbols`, patches internal module globals, or relies on private scheduling | Keep local; extract a public reproducer in scratch if possible. |
| Donor passes, recipient fails to import or type-check | Resolve fixture helpers, name collisions, and private deps. Verify missing promised symbols with a minimal production client and log contract defects separately. |

Run `A ← B` and `B ← A` **in parallel** in fresh disposable copies of the recipient's green commit with isolated virtual environments, caches, and services. Preserve recipient production code and immutable common tests, replace only candidate-specific tests (using a reviewed patch for mixed files, never overlaying whole directories), and verify zero production/manifest/config drift. Save donor/recipient SHAs, manifests, patches, expected node IDs, and raw JUnit XML test events; empty, skipped, unimportable, or non-portable runs never count as a cross-pass.
