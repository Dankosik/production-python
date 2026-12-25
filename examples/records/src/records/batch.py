"""Snapshot caller iterables once with an explicit upper bound."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass


class RecordLimitError(ValueError):
    """Raised when an incoming batch exceeds the configured record bound."""


@dataclass(frozen=True, slots=True)
class RecordBatch:
    """Immutable snapshot of non-empty trimmed records."""

    items: tuple[str, ...]


def collect_batch(records: Iterable[str], *, max_items: int) -> RecordBatch:
    """Consume any Iterable in one bounded pass and return an immutable snapshot."""
    if isinstance(max_items, bool) or max_items < 0:
        raise ValueError("max_items must be a non-negative int")

    accepted: list[str] = []
    for raw in records:
        cleaned = raw.strip()
        if not cleaned:
            continue
        if len(accepted) >= max_items:
            raise RecordLimitError(f"batch exceeded max_items={max_items}")
        accepted.append(cleaned)
    return RecordBatch(items=tuple(accepted))
