from decimal import Decimal

import pytest
from quota import QuotaLimit, QuotaRejection, admit, parse_quota_limit


def test_parse_rejects_nan_bool_and_unknown_fields() -> None:
    with pytest.raises(QuotaRejection, match="non-finite"):
        parse_quota_limit('{"cap": NaN}')
    with pytest.raises(QuotaRejection, match="not bool"):
        parse_quota_limit('{"cap": true}')
    with pytest.raises(QuotaRejection, match="unknown fields"):
        parse_quota_limit('{"cap": 10, "extra": 1}')


def test_zero_cap_denies_positive_instead_of_acting_unlimited() -> None:
    zero = parse_quota_limit('{"cap": 0}')
    unlimited = parse_quota_limit('{"cap": null}')

    assert zero == QuotaLimit(cap=Decimal("0"))
    assert admit(amount=Decimal("1"), limit=zero) is False
    assert admit(amount=Decimal("1"), limit=unlimited) is True


def test_inside_and_outside_cap() -> None:
    limit = parse_quota_limit('{"cap": "8.00"}')
    assert admit(amount=Decimal("0"), limit=limit) is True
    assert admit(amount=Decimal("7.99"), limit=limit) is True
    assert admit(amount=Decimal("8.01"), limit=limit) is False

    exact_float = parse_quota_limit('{"cap": 0.12345678901234567890}')
    assert exact_float == QuotaLimit(cap=Decimal("0.12345678901234567890"))


def test_admit_rejects_negative_and_non_finite_amounts() -> None:
    limit = parse_quota_limit('{"cap": "8.00"}')
    with pytest.raises(QuotaRejection, match="finite non-negative"):
        admit(amount=Decimal("-0.01"), limit=limit)
    with pytest.raises(QuotaRejection, match="finite non-negative"):
        admit(amount=Decimal("NaN"), limit=limit)
