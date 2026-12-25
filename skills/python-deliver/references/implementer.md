# Implement the frozen contract

Start at the assigned `contract_sha`. Read the task, existing callers, module, and `pyproject.toml`. Call the Skill tool with `python-coder` and only the specialist Python skills matching the touched seams. Preserve the frozen public surface, compatibility, dependency lockfile, and immutable paths. Replace every assigned skeleton stub and follow the assigned internal design position where sound; if the contract cannot be satisfied, report the exact conflicting call or requirement to the coordinator.

## Write scope (follow only your assigned mode)

- **Production only**: keep tests, fixtures, and `conftest.py` untouched. Run `ruff format --check`, `ruff check`, the repository's strict static type checker, and a clean import check on affected production modules, commit `impl_sha`, and return `impl_sha`, changed paths, and raw check outputs. Stop.
- **Production and tests**: own production code and tests (call the Skill tool with `python-testing`) through the assigned green checks while preserving required existing tests. Return the snapshot, exact commands, verified test event outcomes, and any unresolved contract issue.

Work independently within this clone—keep other branches untouched and spawn no nested agents.
