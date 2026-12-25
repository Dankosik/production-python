"""Safe single-pass snapshot batching for caller-owned iterables."""

from .batch import RecordBatch, RecordLimitError, collect_batch

__all__ = ["RecordBatch", "RecordLimitError", "collect_batch"]
