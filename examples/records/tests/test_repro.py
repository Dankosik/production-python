from collections.abc import Iterator

import pytest
from records import RecordLimitError, collect_batch


def test_single_pass_generator_is_not_exhausted_before_capture() -> None:
    stream = (line for line in [" first ", "   ", "second"])
    batch = collect_batch(stream, max_items=5)
    assert batch.items == ("first", "second")


def test_mutating_caller_list_after_call_does_not_corrupt_batch() -> None:
    caller_items = ["alpha", "beta"]
    batch = collect_batch(caller_items, max_items=5)
    caller_items.append("corrupted")
    caller_items[0] = "mutated"
    assert batch.items == ("alpha", "beta")


def test_rejects_excess_without_consuming_unbounded_tail() -> None:
    consumed = 0

    def long_stream() -> Iterator[str]:
        nonlocal consumed
        for _ in range(100):
            consumed += 1
            yield f"item-{consumed}"

    with pytest.raises(RecordLimitError):
        collect_batch(long_stream(), max_items=3)

    assert consumed == 4
