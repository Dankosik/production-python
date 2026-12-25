# Exception chaining, `__context__` leakage, and atomic partial progress

`raise DomainError(...) from None` suppresses formatted chaining (`__suppress_context__ = True`), yet Python still retains the inner exception on `__context__`. For partial failure, returning an `accepted` count supports resuming at `items[accepted:]` only when a failed write leaves no partial effect.

```python
from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass

import pytest


class PublicStorageError(RuntimeError):
    """Sanitized boundary exception without raw driver details."""


@dataclass(frozen=True, slots=True)
class PartialSendError(RuntimeError):
    accepted: int


def _connect(secret_dsn: str) -> None:
    raise ConnectionError(f"failed connecting to {secret_dsn}")


def translate_error(secret_dsn: str) -> None:
    try:
        _connect(secret_dsn)
    except ConnectionError:
        raise PublicStorageError("storage unavailable") from None


def send_atomic_batch(
    items: Sequence[str],
    *,
    deliver: Callable[[str], None],
) -> int:
    accepted = 0
    for item in items:
        try:
            deliver(item)
        except OSError as err:
            raise PartialSendError(accepted=accepted) from err
        accepted += 1
    return accepted


def test_from_none_still_retains_inner_exception_on_context() -> None:
    canary = "postgres://user:SECRET_CANARY_99@db.internal/app"
    with pytest.raises(PublicStorageError) as exc_info:
        translate_error(canary)

    err = exc_info.value
    assert canary not in str(err)
    assert err.__cause__ is None
    assert err.__suppress_context__ is True
    assert err.__context__ is not None
    assert canary in str(err.__context__)


def test_atomic_sink_resumes_from_accepted_without_duplicates() -> None:
    delivered: list[str] = []
    fail_once = True

    def flaky_queue(item: str) -> None:
        nonlocal fail_once
        if item == "b" and fail_once:
            fail_once = False
            raise OSError("transient disconnect")
        delivered.append(item)

    batch = ("a", "b", "c")
    with pytest.raises(PartialSendError) as exc_info:
        send_atomic_batch(batch, deliver=flaky_queue)

    assert exc_info.value.accepted == 1
    remaining = send_atomic_batch(batch[exc_info.value.accepted :], deliver=flaky_queue)
    assert remaining == 2
    assert delivered == ["a", "b", "c"]
```
