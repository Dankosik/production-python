"""Runtime boundary parsing and inclusive quota admission."""

from __future__ import annotations

import json
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import NoReturn


class QuotaRejection(ValueError):
    """Raised when an untrusted quota input violates boundary invariants."""


def _reject_constant(token: str) -> NoReturn:
    raise QuotaRejection(f"non-finite JSON constant: {token}")


def _parse_decimal(raw: object, *, field: str) -> Decimal:
    if isinstance(raw, bool):
        raise QuotaRejection(f"{field} must be a number, not bool")
    if isinstance(raw, Decimal):
        if not raw.is_finite():
            raise QuotaRejection(f"{field} must be finite")
        return raw
    if isinstance(raw, int):
        return Decimal(raw)
    if isinstance(raw, str):
        try:
            value = Decimal(raw)
        except InvalidOperation as err:
            raise QuotaRejection(f"{field} is not a valid decimal") from err
        if not value.is_finite():
            raise QuotaRejection(f"{field} must be finite")
        return value
    raise QuotaRejection(f"{field} must be a decimal number")


@dataclass(frozen=True, slots=True)
class QuotaLimit:
    """Validated non-negative cap. None means unlimited; 0 denies positive amounts."""

    cap: Decimal | None

    def __post_init__(self) -> None:
        if self.cap is not None and (not self.cap.is_finite() or self.cap < 0):
            raise QuotaRejection("cap must be a finite non-negative decimal")


def parse_quota_limit(payload: str) -> QuotaLimit:
    """Parse a closed JSON object `{"cap": number | string | null}` strictly."""
    try:
        data = json.loads(payload, parse_float=Decimal, parse_constant=_reject_constant)
    except json.JSONDecodeError as err:
        raise QuotaRejection("malformed JSON payload") from err

    if not isinstance(data, dict):
        raise QuotaRejection("quota payload must be a JSON object")

    unknown = set(data) - {"cap"}
    if unknown:
        raise QuotaRejection(f"unknown fields: {sorted(unknown)}")
    if "cap" not in data:
        raise QuotaRejection("missing required field 'cap'")

    raw_cap = data["cap"]
    if raw_cap is None:
        return QuotaLimit(cap=None)
    return QuotaLimit(cap=_parse_decimal(raw_cap, field="cap"))


def admit(*, amount: Decimal, limit: QuotaLimit) -> bool:
    """Return True when a finite non-negative amount fits within the inclusive cap."""
    if not amount.is_finite() or amount < 0:
        raise QuotaRejection("amount must be a finite non-negative decimal")
    if limit.cap is None:
        return True
    return amount <= limit.cap
