---
name: python-debugging
description: >-
  Gated Python root-cause diagnosis loop. Use when debugging Python
  regressions, flakes, asyncio hangs, dangling tasks, wrong values, import
  issues, or ambiguous commits.
license: MIT OR Apache-2.0
---

# Root-cause Python diagnostics

Read the repo's `GLOSSARY.md` and relevant ADRs if present. Skip a phase only when explicitly justified. Redact secrets (`<REDACTED>`) in every shown command, log, or artifact.

## Phase 1: Build a tight red loop (hard gate)

Produce **one command** you have already run that goes **red** on the exact user symptom, matching `sys.executable`, virtual environment, `PYTHONHASHSEED`, Hypothesis/random seed, and service state.
- Run with `-X dev -W error::RuntimeWarning -W error::ResourceWarning` where applicable (`-X dev` surfaces unclosed resource warnings while both `-W error` flags fail immediately on unawaited coroutines and leaked files/sockets).
- For filtered `pytest` commands, call the Skill tool with `python-testing` to confirm **verified test events** (zero hidden skips or empty selections).
- For flakes or async races, raise the reproduction rate first (repeat loop, stress concurrency, `pytest-randomly`, narrower timing windows) until it fails reliably.
- If you cannot construct a red loop, stop, list what you tried, and ask the user for access, a redacted artifact, or permission to add temporary instrumentation.

**Done when:** one fast, repeatable command is already red on the exact symptom. **No red command, no Phase 2**—stop if you catch yourself theorizing from source before reproducing.

## Phase 2: Minimise

Shrink inputs, concurrency, fixtures, and call path one cut at a time, re-running the loop after each cut.

**Done when:** every remaining element is load-bearing—removing any single piece turns the loop green.

## Phase 3: Hypothesise

Write **3–5 ranked falsifiable hypotheses** before editing or instrumenting:
- Format: *"If `<X>` is the cause, changing `<Y>` will `<observable outcome>`."* Discard any hypothesis without a concrete prediction.
- Show the ranked list to the user when interactive (proceed if unattended).

## Phase 4: Probe (by symptom branch)

Map each probe to one hypothesis and change one variable at a time. Tag temporary debug logs `[DEBUG-<id>]`.

- **Async hang, stall, or leaked task:** inspect live task graphs with `python -m asyncio ps <pid>` / `pstree <pid>` (Python 3.14+), `PYTHONASYNCIODEBUG=1` (`slow_callback_duration`), `asyncio.all_tasks()`, and `faulthandler.dump_traceback_later()`. Separate event-loop blocking from waiting on a semaphore/pool/lock, `CancelledError` swallowing from live hangs, and cancelled commits from confirmed rollbacks (`python-postgres`).
- **Wrong value or silent corruption:** trace the value across runtime boundaries—check single-pass generator exhaustion, caller container aliasing or `lru_cache` mutation, `bool`-as-`int` / Pydantic coercion, `NaN` comparison bypass, falsy `0`/`""`/`[]` treated as `None`, naive vs UTC `datetime`, and `ContextVar` mutable leaks.
- **Import, environment, or memory bug:** verify `mod.__file__`, `sys.executable`, `sys.path`, shadowed stdlib filenames, and `python -X importtime`; for growth/leaks, compare `tracemalloc` diffs or `memray` profiles and `gc.get_referrers` before blaming RSS.

Discard falsified hypotheses immediately.

## Phase 5: Fix & lock down

If authorized to modify code, call the Skill tool with `python-coder` to fix the **owner**. Turn the minimised reproducer into a failing regression test before applying the fix, apply the fix, and re-run both the regression test and the original Phase 1 loop.

## Phase 6: Cleanup (done when all checked)

- [ ] Original Phase 1 loop is green
- [ ] Regression test passes with **verified test events**
- [ ] Zero `[DEBUG-...]` instrumentation or throwaway harnesses remain
- [ ] Report states the reproducer, earliest proven divergence, winning hypothesis, and any unresolved alternatives
