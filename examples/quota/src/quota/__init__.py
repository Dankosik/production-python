"""Strict boundary parsing and admission for decimal quotas."""

from .limit import QuotaLimit, QuotaRejection, admit, parse_quota_limit

__all__ = ["QuotaLimit", "QuotaRejection", "admit", "parse_quota_limit"]
