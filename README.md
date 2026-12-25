# Production Python

[![Checks](https://github.com/Dankosik/production-python/actions/workflows/check.yml/badge.svg)](https://github.com/Dankosik/production-python/actions/workflows/check.yml) · [Research and validation](docs/study.md)

Twelve English [Agent Skills](https://agentskills.io/specification) (11 **model-invoked** domain disciplines plus 1 **user-invoked** multi-branch delivery orchestrator `python-deliver` with zero ambient context load), verified Python 3.12+ references, and a drop-in async-safe [Ruff mechanical floor](lints/ruff.toml) for **production Python services and libraries**.

Start at a real call and the line after it. Static type annotations disappear at runtime: `json.loads` accepts `NaN` by default, `isinstance(True, int)` is `True`, and `if limit:` turns a zero cap into unlimited admission. In [examples/records](examples/records/src/records/batch.py), iterating an `Iterable` twice silently drops a generator, and mutating a caller's `list` after the call corrupts un-snapshotted state.

## What It Changes

A typed quota check passes strict static type checking yet fails open on valid JSON (`{"amount": NaN}`) and treats `limit=0` as unlimited:

```python
from __future__ import annotations

import json
from decimal import Decimal, InvalidOperation
from typing import NoReturn

import pytest


class QuotaError(ValueError):
    """Raised when an untrusted quota payload violates boundary invariants."""


def naive_admit(*, amount: float, limit: float | None) -> bool:
    if amount < 0:
        raise ValueError("negative amount")
    return not (limit and amount > limit)


def _reject_constant(token: str) -> NoReturn:
    raise QuotaError(f"non-finite JSON constant: {token}")


def parse_decimal(raw: object) -> Decimal:
    if isinstance(raw, bool) or not isinstance(raw, int | str):
        raise QuotaError("expected int or decimal string")
    try:
        value = Decimal(raw)
    except InvalidOperation as err:
        raise QuotaError("malformed decimal") from err
    if not value.is_finite():
        raise QuotaError("non-finite decimal")
    return value


def strict_admit(*, payload: str, limit: Decimal | None) -> bool:
    data = json.loads(payload, parse_constant=_reject_constant)
    if not isinstance(data, dict) or set(data) != {"amount"}:
        raise QuotaError("expected closed object with 'amount'")
    amount = parse_decimal(data["amount"])
    if amount < 0:
        raise QuotaError("negative amount")
    if limit is None:
        return True
    return amount <= limit


def test_naive_fails_open_while_strict_boundary_rejects_nan_and_enforces_zero() -> None:
    # Counterexample: NaN bypasses `< 0` and `> limit`; `limit=0` is falsy.
    assert naive_admit(amount=json.loads('{"amount": NaN}')["amount"], limit=10.0) is True
    assert naive_admit(amount=50.0, limit=0.0) is True

    # Strict boundary: NaN rejected at decode, bool rejected, zero cap denies positive amounts.
    with pytest.raises(QuotaError, match="non-finite"):
        strict_admit(payload='{"amount": NaN}', limit=Decimal("10"))
    with pytest.raises(QuotaError, match="expected int"):
        strict_admit(payload='{"amount": true}', limit=Decimal("10"))
    assert strict_admit(payload='{"amount": "50"}', limit=Decimal("0")) is False
    assert strict_admit(payload='{"amount": "10.00"}', limit=Decimal("10.00")) is True
```

## Install

### Any agent (Skills CLI)

```sh
npx skills add Dankosik/production-python
```

Install specific skills or target one harness:

```sh
npx skills add Dankosik/production-python --skill python-coder --skill python-concurrency --skill python-review
npx skills add Dankosik/production-python -a codex    # or -a cursor, -a claude-code, -a gemini-cli
```

### Project-local installation

Clone this repository and copy `skills/python-*` into your project's `.agents/skills` (or `.claude/skills`) directory without overwriting existing skills. All names start with `python-`, so `python-engineering-craft` stays separate when `production-rust` or `production-go` is also installed.

```sh
(
  set -eu
  project=/absolute/path/to/your/project
  test -d "$project"
  dest="$project/.agents/skills"
  mkdir -p "$dest"
  for src in skills/python-*; do
    target="$dest/${src##*/}"
    if test -e "$target" || test -L "$target"; then
      echo "Already present: $target" >&2
      exit 1
    fi
  done
  cp -R skills/python-* "$dest/"
)
```

For shell-based hosts without automatic discovery, see the [optional project note](recipes/freehand/README.md). Choose one installation method (Skills CLI, plugin marketplace, or manual copy) to avoid duplicate discovery.

## Skills Included

### Model-invoked

Always discoverable by the agent and callable across skills via the Skill tool.

| Skill | Decision |
| --- | --- |
| [python-engineering-craft](skills/python-engineering-craft/SKILL.md) | Deep Python modules, `Deletion Test`, `Native-First`, and shared vocabulary |
| [python-coder](skills/python-coder/SKILL.md) | Caller contracts, runtime boundaries, immutability, iterators, exceptions, and daily workflow |
| [python-testing](skills/python-testing/SKILL.md) | Vertical red-green slices, anti-`MagicMock` seams, `Hypothesis`, `Mutation Mental Test`, verified runs, and `mutmut` |
| [python-debugging](skills/python-debugging/SKILL.md) | Gated 6-phase root-cause diagnosis loop and Python runtime probes (`-X dev`, `asyncio ps/pstree`) |
| [python-review](skills/python-review/SKILL.md) | Independent fresh-context review: `Contract & Falsifiability` vs `Invariants & Craft` |
| [python-concurrency](skills/python-concurrency/SKILL.md) | `asyncio` `TaskGroup`, cancellation, threads/free-threading (PEP 779), `spawn` processes, and `ContextVar` |
| [python-http-api](skills/python-http-api/SKILL.md) | Mounted ASGI/FastAPI auth precedence, body bounds, strict Pydantic/RFC 9457, `Idempotency-Key`, SSE, and `httpx` |
| [python-postgres](skills/python-postgres/SKILL.md) | `psycopg` 3 / `asyncpg` / SQLAlchemy 2.0 async, PgBouncer pooling & RLS, `CommitUnknown`, and rolling Alembic DDL |
| [python-security](skills/python-security/SKILL.md) | Fail-closed tenant auth, JWT profiles, SSRF/DNS rebinding, safe deserialization, paths/archives/exec, and redaction |
| [python-performance](skills/python-performance/SKILL.md) | Measured latency, event-loop lag, `py-spy`/Tachyon/`memray`/`tracemalloc`, `pyperf`, and import startup |
| [python-dependencies](skills/python-dependencies/SKILL.md) | `pyproject.toml`, `uv.lock`, PEP 735 groups, stdlib replacements, wheels/C-ABI, and toolchain alignment |

### User-invoked

Explicit human invocation only (`disable-model-invocation: true`, zero ambient context load).

| Skill | Decision |
| --- | --- |
| [python-deliver](skills/python-deliver/SKILL.md) | Multi-branch isolated-clone delivery for high-stakes irreversible Python seams |

## Drop-In Mechanical Floor (`lints/`)

Enforce deterministic async-safety, value-trap, and security rules directly in Ruff alongside strict static typing (`ty`, `basedpyright`, `pyrefly`, or `mypy --strict`):

- [lints/ruff.toml](lints/ruff.toml) — Python 3.12+ rules covering `B`, `BLE`, `S` (including production `assert` `S101`), `ASYNC`, `DTZ`, `FBT`, `TRY`, `PTH`, `SIM`, `PERF`, `RUF006`/`RUF012`, and `TID251` banned APIs (`pickle`, `shelve`, `marshal`, `yaml.load`, `datetime.utcnow`, `asyncio.get_event_loop`, `requests`).
- [lints/testdata/rejected.py](lints/testdata/rejected.py) — live failing fixture verified line-by-line by `scripts/check-lints.py`.
- [lints/README.md](lints/README.md) — mechanical floor summary plus reproducible `mutmut` and manual mutation exercises.

## Verify this distribution

Run from this directory with Python 3.12+ and `uv` on `PATH` (CI tests Python 3.12 and 3.14):

```sh
python3 scripts/check-skill.py
python3 scripts/check-lints.py
python3 scripts/check-examples.py --python 3.12 --with-mypy
python3 scripts/check-leaks.py
for pkg in examples/*; do
  uvx ruff format --config lints/ruff.toml --check "$pkg"
  uvx ruff check --config lints/ruff.toml "$pkg"
  tmp_venv=$(mktemp -d)
  uv venv --python 3.12 "$tmp_venv/venv"
  uv pip install --python "$tmp_venv/venv/bin/python" pytest -e "$pkg"
  uvx ty check --python "$tmp_venv/venv" --python-version 3.12 --error-on-warning "$pkg"
  "$tmp_venv/venv/bin/python" -m pytest -v "$pkg"
  rm -rf "$tmp_venv"
done
```

Adapted from [Production Rust](https://github.com/Dankosik/production-rust) and [Production Go](https://github.com/Dankosik/production-go) with Python-specific philosophy, invariants, runnable examples, lint fixtures, and validation. Distributed under [MIT](LICENSE-MIT) or [Apache-2.0](LICENSE-APACHE). [Privacy](PRIVACY.md) · [Contributing](CONTRIBUTING.md)
