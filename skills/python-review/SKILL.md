---
name: python-review
description: >-
  Two-axis Python review: Contract & Falsifiability vs Invariants & Craft. Use
  when reviewing a Python diff, PR, or package for runtime bugs, weak tests, or
  Deletion Test issues.
license: MIT OR Apache-2.0
---

# Independent Python review

Read the repo's `GLOSSARY.md` and relevant ADRs if present. Run in a **fresh read-only context window** (do not fork parent conversation history). Start only from the task, immutable base and candidate revisions, target paths, caller contract, and raw verification outputs—omit author rationale and prior deliberations. Read actual callers and modules, stay strictly read-only, and skip exploratory runs for defects already proven in source.

When reviewing a substantive change, spawn both axes **in parallel** as separate fresh non-forked read-only subagents, each assigned only its own section. A standalone review runs both sections. Keep `## Contract & Falsifiability` and `## Invariants & Craft` separate in the assembled report; never merge or re-rank findings across axes.

## Contract & Falsifiability

*Can this pass while the caller contract is broken?*

- Compare the task and caller contract against the diff and real callers across runtime boundary parsing, operation, durable effect, HTTP/wire response, schema, and metrics. Check scope, compatibility, exception propagation, last acknowledged write, and retry state.
- Call the Skill tool with `python-testing` to audit test sensitivity: apply the `Mutation Mental Test`, inspect **verified test events** (executed names, filters, markers, warning flags, skipped cases, mutation outcomes), and flag `@patch`/`MagicMock` **mock drift**, `implementation-coupled`, or `tautological` tests.
- Verify suspicious names against the caller's actual contract before reporting a defect. Separate missing evidence from a proven failure.

## Invariants & Craft

*Who must now know the order, and what fails the Deletion Test?*

- Call the Skill tool with `python-engineering-craft` and `python-coder`, plus each specialist skill matching the touched seams (`python-concurrency`, `python-http-api`, `python-postgres`, `python-security`, `python-performance`, `python-dependencies`), and apply their invariants behind the public seam (including runtime behavior hidden behind erased static annotations).
- Trace real callers, construction paths, deserialization, restoration, and sibling transitions. Flag duplicated policy, stateless single-method classes, pass-through wrappers, speculative exports, leftover superseded paths, and mock tests on scripts or helpers.
- Skip formatting and mechanical checks already enforced by `ruff` or the repository's configured type checker.

## Refutation & verdict

- Every **blocking finding** must cite `file:line`, a reachable counterexample (or two diverging copies of one rule), and a minimal valid remedy. List advisory suggestions separately.
- **Repair rule**: reproduce every confirmed defect in **red** before editing, keep the regression test, check the fix against the `Deletion Test`, and refute false positives with direct evidence. Route unresolved policy questions to their owner.
- Report an explicit result with evidence for each axis, then end with one overall verdict:
  - **`FAIL`**: any anchored blocking finding.
  - **`NEEDS_PARENT`**: missing specification, policy, authority, or decisive evidence without a proven blocker (name who resolves it).
  - **`PASS`**: zero blockers with sufficient evidence (mark unrun checks `pending CI`). A supported `PASS` with zero edits is complete.
