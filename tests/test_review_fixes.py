"""Bugs found in review on 2026-11-27, each with the input that showed it."""

from datetime import date

import pytest

from loanservicer.amortization import level_payment, schedule
from loanservicer.money import fmt_rate, monthly_interest

D = date(2026, 1, 1)


def test_interest_only_for_the_whole_term_is_refused():
    with pytest.raises(ValueError, match="never repaid"):
        schedule(100_000_00, 6_000, 12, D, io_months=12)


def test_interest_only_for_most_of_the_term_still_repays():
    rows = schedule(100_000_00, 6_000, 12, D, io_months=11)
    assert rows[-1].balance == 0
    assert sum(r.principal for r in rows) == 100_000_00


def test_payment_below_interest_is_refused_not_quietly_raised():
    interest = monthly_interest(100_000_00, 6_000)
    with pytest.raises(ValueError, match="below the first month's interest"):
        schedule(100_000_00, 6_000, 360, D, payment=interest - 1)


def test_payment_equal_to_interest_is_allowed():
    interest = monthly_interest(100_000_00, 6_000)
    rows = schedule(100_000_00, 6_000, 12, D, payment=interest)
    assert all(r.payment == interest for r in rows[:-1])
    assert rows[-1].balance == 0


@pytest.mark.parametrize("mp, want", [(6_125, "6.125%"), (0, "0.000%"), (-1_500, "-1.500%"), (-250, "-0.250%"), (-3_000, "-3.000%")])
def test_rate_format(mp, want):
    assert fmt_rate(mp) == want


def test_negative_balance_is_refused():
    with pytest.raises(ValueError, match="negative"):
        level_payment(-100, 6_000, 12)


def test_zero_balance_pays_nothing():
    assert level_payment(0, 6_000, 12) == 0
