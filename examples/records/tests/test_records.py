import pytest
from records import RecordBatch, RecordLimitError, collect_batch


def test_collect_single_list() -> None:
    batch = collect_batch([" alpha ", "", "beta"], max_items=2)
    assert batch == RecordBatch(items=("alpha", "beta"))


def test_rejects_excess_records() -> None:
    with pytest.raises(RecordLimitError):
        collect_batch(["a", "b", "c"], max_items=2)
