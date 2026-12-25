# Single-pass iterables, shallow frozen objects, and lru_cache poisoning

Passing a generator to a function that iterates twice silently yields zero items on the second pass. Returning a mutable container from `@lru_cache` lets one caller poison the cache for every future caller.

```python
from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from functools import lru_cache


def naive_count_then_collect(items: Iterable[str]) -> tuple[int, list[str]]:
    count = sum(1 for _ in items)
    return count, list(items)


@dataclass(frozen=True, slots=True)
class Snapshot:
    items: tuple[str, ...]


def safe_collect(items: Iterable[str]) -> Snapshot:
    return Snapshot(items=tuple(items))


@lru_cache(maxsize=16)
def cached_roles(plan: str) -> tuple[str, ...]:
    return ("read", "write") if plan == "pro" else ("read",)


def test_double_iteration_silently_drops_generator_items() -> None:
    gen = (name for name in ("a", "b"))
    count, collected = naive_count_then_collect(gen)
    assert count == 2
    assert collected == []


def test_single_pass_snapshot_preserves_generator_and_isolates_caller() -> None:
    gen = (name for name in ("a", "b"))
    assert safe_collect(gen).items == ("a", "b")

    source = ["a", "b"]
    snap = safe_collect(source)
    source.append("mutated")
    assert snap.items == ("a", "b")
    assert cached_roles("pro") == ("read", "write")
```
