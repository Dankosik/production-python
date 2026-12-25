# Substantive Python change workflow

Use this sequence for substantive single-workspace Python changes (Tier 2). Record the goal, base SHA, starting HEAD, and scope before editing, and preserve unrelated workspace changes. For high-stakes irreversible seams requiring head-to-head isolated clones, tell the user to run `/python-deliver`.

## 1. Lock the caller contract (when costly to reverse)

When introducing or changing a public module API, schema, or wire format that callers will depend on:
- Call the Skill tool with `python-engineering-craft` to validate seam placement, caller obligations, and whether `Design It Twice` applies.
- Define the exported surface, runtime validation boundary, mutability/iterator guarantees, exception or union contract, and 3–5 falsifiable invariants before writing implementation logic.

## 2. Build in vertical red-green slices

- Before writing a new validator, outbound client, CLI harness, or telemetry helper, search sibling modules first—reuse or extract one owner instead of duplicating a mechanism that can drift.
- Call the Skill tool with `python-testing` to agree on the **seams** under test and drive vertical **red → green** slices (one failing test, then minimal passing code).
- Call each specialist skill matching the seams touched (`python-concurrency`, `python-http-api`, `python-postgres`, `python-security`, `python-performance`, `python-dependencies`).

## 3. Pass the green gate

Run the project's native validation commands (`ruff format --check`, `ruff check`, the repository's strict static type checker such as `ty` / `basedpyright` / `pyrefly` / `mypy --strict`, and `python -X dev -m pytest -W error::RuntimeWarning -W error::ResourceWarning --strict-markers --strict-config`).
- Confirm **verified test events** (`python-testing`): every expected test and parametrized case executed and passed with zero hidden skips or unawaited-coroutine warnings.
- For modified security, concurrency, lifetime, or persistence guards, prove test sensitivity with the `Mutation Mental Test`—and run `mutmut` or a disposable manual mutation when uncertainty remains (`python-testing`).

## 4. Read back as the next maintainer

Once green, hold behavior fixed. In the same session, start from a real caller and read through each effect and failure using only what the code and its contract tell you.

- What might the caller reasonably misunderstand about runtime validation, mutability, iterator exhaustion, partial progress, or safe retry?
- Where must a reader combine branches or reconstruct a relationship to see one domain rule? Which edits would have to land together if that rule changed?
- Which class, wrapper, or helper could disappear without making the caller responsible for another decision, ordering constraint, or cleanup step?

Revise only where the answer reveals a concrete improvement. Preserve compatibility, exception precedence, partial progress, snapshotting, and cleanup order. Recheck any edits before review. Self-review in the same session catches local clarity issues but systematically misses own blind spots—use Step 5 rather than treating read-back as independent review.

## 5. Independent review

Trigger independent review on request, under repo policy, or whenever modifying trust, concurrency, persistence, or irreversible public-contract seams:
- Call the Skill tool with `python-review` in a **fresh read-only context window** (do not fork parent conversation history).
- Follow `python-review`'s refutation rule for every finding: reproduce confirmed defects in **red** before fixing, keep the regression test, and re-run affected checks.

## Done when

- Every modified **caller contract** has passing **verified test events**, clean lints, and clean strict type checking on the final tree (re-run checks after every edit; never reuse receipts across changed inputs).
- Every modified critical guard is covered by a test that fails when the guard is inverted or removed.
- Triggered `python-review` returns `PASS`, and any unavailable environment check (for example, live database or free-threaded runtime) is stated explicitly as pending.
- No publishing or pushing authority is assumed.
