---
name: python-engineering-craft
description: >-
  Deep Python modules, Deletion Test, Native-First, and shared vocabulary. Use
  when designing Python seams, sharing policy, pruning abstractions, or checking
  build glue.
license: MIT OR Apache-2.0
---

# Deep modules & caller obligations

Read the repo's `GLOSSARY.md` and relevant ADRs if present so module, type, and exception names match the project's domain language.

Ask what a second caller will have to know. An abstraction that hides a hundred lines still leaks complexity if every caller must remember to validate wire shapes, snapshot mutable inputs, enter a context manager, and invalidate a cache in order. Put that sequence inside the **owner** of the state it protects.

## Glossary

Use these terms consistently across Python design, implementation, and review:

- **Deep module**: significant behavior and failure handling behind a small interface at a clean **seam**.
- **Seam**: the location where callers and tests observe behavior without reaching inside. _Avoid_: overloaded "boundary" for module or test seams (reserve "trust boundary" for security).
- **Caller contract**: every guarantee a caller relies on—signature, runtime validation at external inputs, return or exception semantics, mutability and aliasing, iterator exhaustion, concurrency, and context cleanup. _Avoid_: narrow "API" when referring to the full contract.
- **Owner**: the single module, type, context manager, or transaction responsible for enforcing an invariant and its state transitions.

## Principles

- **Native-First.** Check the current module and its callers first, including the failure path. Reuse an operation that already makes the right promise in the project, standard library, platform, database, or resolved packages (call the Skill tool with `python-dependencies` to verify what runs). For unfamiliar or consequential designs, inspect how a mature implementation handles the same failure or ownership problem. Borrow only what fits the local constraints.
- **Locality.** Trace an invariant through constructors, wire decoders, ORM loaders, replay paths, and sibling commands. Converge on one **owner** when two paths share a policy; keep visually similar loops separate when their policies can diverge independently. Parse untrusted data once at the trust boundary and pass the validated object straight into the effect.
- **Deletion Test.** Inline the layer in a real caller. What decision, invariant, or knowledge of the representation would the caller have to reconstruct? Even one caller can justify a module or function that owns a domain rule, ordering, cleanup, or driver semantics. Remove pass-through classes, mock-only `ABC`s, single-method wrappers with no state, and superseded paths together with their callers, options, and docs. Keep published contracts compatible.
- **Design It Twice.** For a package seam, public **caller contract**, database schema, wire format, or recovery protocol that would be costly to reverse, compare two materially different designs in separate read-only passes against the same caller and failure. Which gives callers more capability with fewer obligations, keeps a policy change in one place, and leaves a recoverable state after failure or cancellation? Prefer the simpler design when those answers agree.

## Build and verification glue

- Invoke native tools (`uv`, `ruff`, `ty` / `basedpyright` / `mypy`, `pytest`) directly.
- Add a helper script only when closing a concrete gap native tooling misses (such as extracting runnable Python examples from Markdown).
- Validate scripts, CI workflows, and test glue with native validators (`ruff`, `actionlint`, `shellcheck`), real inputs, and live smoke runs—skip unit, grep, or mock tests on scripts, CI, or test helpers, and remove fixtures that exist only for them.
- Promote recurring deterministic defects into a `ruff` rule (`lints/ruff.toml`) or strict type-checker setting with a failing fixture rather than prose.

## Done when

Every touched capability exposes one stable **seam** where callers can invoke and recover, superseded paths are deleted, and a check at that seam can falsify the **caller contract**.
