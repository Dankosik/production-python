from decimal import Decimal

from quota import admit, parse_quota_limit


def test_admit_accepts_exact_cap_equality() -> None:
    limit = parse_quota_limit('{"cap": "8.00"}')
    assert admit(amount=Decimal("8.00"), limit=limit) is True
