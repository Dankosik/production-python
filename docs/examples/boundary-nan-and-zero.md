# Boundary values: NaN, bool-as-int, falsy zero, and tri-state PATCH

Static type annotations vanish at runtime. `json.loads` accepts `NaN` by default, `isinstance(True, int)` is `True`, and `if limit:` conflates `0` with `None`.

```python
from __future__ import annotations

import json
import math
from dataclasses import dataclass
from enum import Enum, auto
from typing import Literal, NoReturn

import pytest


class _UnsetType(Enum):
    UNSET = auto()


UNSET = _UnsetType.UNSET


class PatchError(ValueError):
    """Raised when an untrusted PATCH payload violates boundary invariants."""


def _reject_constant(token: str) -> NoReturn:
    raise PatchError(f"non-finite JSON constant: {token}")


@dataclass(frozen=True, slots=True)
class PatchQuota:
    cap: int | Literal[_UnsetType.UNSET] | None = UNSET


def parse_patch(raw_json: str) -> PatchQuota:
    payload = json.loads(raw_json, parse_constant=_reject_constant)
    if not isinstance(payload, dict):
        raise PatchError("payload must be an object")
    if "cap" not in payload:
        return PatchQuota(cap=UNSET)
    raw_cap = payload["cap"]
    if raw_cap is None:
        return PatchQuota(cap=None)
    if isinstance(raw_cap, bool) or not isinstance(raw_cap, int) or raw_cap < 0:
        raise PatchError("cap must be a non-negative int")
    return PatchQuota(cap=raw_cap)


def test_nan_bypasses_naive_float_bounds_unless_rejected() -> None:
    nan = float("nan")
    assert not (nan < 0 or nan > 100)
    assert not math.isfinite(nan)
    with pytest.raises(PatchError, match="non-finite"):
        parse_patch('{"cap": NaN}')


def test_distinguishes_omitted_null_and_zero_and_rejects_bool() -> None:
    assert parse_patch("{}").cap is UNSET
    assert parse_patch('{"cap": null}').cap is None
    assert parse_patch('{"cap": 0}').cap == 0

    with pytest.raises(PatchError, match="non-negative int"):
        parse_patch('{"cap": true}')
```
