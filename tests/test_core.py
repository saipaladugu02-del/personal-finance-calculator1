"""Tests for core.py: the finance math and the money tracker.

Expected values are ones you can check by hand or with a calculator.
"""

import pytest

import core


# ---------------------------------------------------------------------------
# future_value
# ---------------------------------------------------------------------------

def test_future_value_zero_rate_is_principal_plus_contributions():
    # 0%: 1000 + 200 x 120 months = 25,000 exactly, no interest.
    result = core.future_value(1000, 200, 0, 10)
    assert result["balance"] == 25000
    assert result["contributed"] == 25000
    assert result["interest"] == 0


def test_future_value_lump_sum_compounds_monthly():
    # 12% a year is 1% a month: 1000 x 1.01^12 = 1126.825...
    result = core.future_value(1000, 0, 12, 1)
    assert result["balance"] == pytest.approx(1126.83, abs=0.01)
    assert result["contributed"] == 1000
    assert result["interest"] == pytest.approx(126.83, abs=0.01)


def test_future_value_contributions_added_at_end_of_month():
    # Ordinary annuity: 100 x ((1.01^12 - 1) / 0.01) = 1268.25
    result = core.future_value(0, 100, 12, 1)
    assert result["balance"] == pytest.approx(1268.25, abs=0.01)
    assert result["contributed"] == 1200


def test_future_value_one_month_by_hand():
    # Month 1: 1000 + 1% interest = 1010, then + 50 contribution = 1060.
    result = core.future_value(1000, 50, 12, 1 / 12)
    assert result["balance"] == pytest.approx(1060)


# ---------------------------------------------------------------------------
# monthly_payment
# ---------------------------------------------------------------------------

def test_monthly_payment_zero_rate_divides_evenly():
    result = core.monthly_payment(1200, 0, 1)
    assert result["payment"] == 100
    assert result["total_paid"] == 1200
    assert result["total_interest"] == 0


def test_monthly_payment_standard_mortgage():
    # Classic textbook example: $100,000 at 6% for 30 years -> $599.55/month.
    result = core.monthly_payment(100000, 6, 30)
    assert result["payment"] == pytest.approx(599.55, abs=0.01)
    assert result["total_paid"] == pytest.approx(599.55 * 360, abs=2)


def test_monthly_payment_car_loan():
    result = core.monthly_payment(20000, 6.5, 5)
    assert result["payment"] == pytest.approx(391.32, abs=0.01)
    assert result["total_interest"] == pytest.approx(3479.38, abs=0.01)


# ---------------------------------------------------------------------------
# months_to_goal
# ---------------------------------------------------------------------------

def test_months_to_goal_exact_months_without_interest():
    assert core.months_to_goal(1200, 0, 100, 0) == 12


def test_months_to_goal_rounds_up_partial_month():
    # 1250 / 100 = 12.5 months, which rounds up to 13.
    assert core.months_to_goal(1250, 0, 100, 0) == 13


def test_months_to_goal_with_interest_only():
    # 1% a month on 1000: month 1 -> 1010, month 2 -> 1020.10
    assert core.months_to_goal(1010, 1000, 0, 12) == 1
    assert core.months_to_goal(1020, 1000, 0, 12) == 2


def test_months_to_goal_already_reached_is_zero():
    assert core.months_to_goal(5000, 5000, 100, 3) == 0
    assert core.months_to_goal(5000, 9000, 0, 0) == 0


def test_months_to_goal_impossible_raises():
    # No contribution and no interest: savings never grow.
    with pytest.raises(ValueError, match="never be reached"):
        core.months_to_goal(10000, 1000, 0, 0)
    # Interest on nothing is still nothing.
    with pytest.raises(ValueError, match="never be reached"):
        core.months_to_goal(10000, 0, 0, 5)


def test_months_to_goal_over_100_years_raises():
    with pytest.raises(ValueError, match="100 years"):
        core.months_to_goal(1000000, 0, 1, 0)


# ---------------------------------------------------------------------------
# budget_split
# ---------------------------------------------------------------------------

def test_budget_split_50_30_20():
    result = core.budget_split(4000)
    assert result == {"needs": 2000, "wants": 1200, "savings": 800}


def test_budget_split_parts_add_up_to_income():
    result = core.budget_split(3333.33)
    total = result["needs"] + result["wants"] + result["savings"]
    assert total == pytest.approx(3333.33)


# ---------------------------------------------------------------------------
# Invalid numbers
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("call", [
    lambda: core.future_value(-1, 0, 5, 1),
    lambda: core.future_value(1000, -50, 5, 1),
    lambda: core.future_value(1000, 0, -5, 1),
    lambda: core.future_value(1000, 0, 5, -1),
    lambda: core.future_value(1000, 0, 5, 0),
    lambda: core.monthly_payment(-20000, 5, 5),
    lambda: core.monthly_payment(0, 5, 5),
    lambda: core.monthly_payment(20000, -1, 5),
    lambda: core.months_to_goal(-100, 0, 10, 0),
    lambda: core.months_to_goal(100, -5, 10, 0),
    lambda: core.months_to_goal(100, 0, -10, 0),
    lambda: core.budget_split(-4000),
    lambda: core.budget_split(0),
    lambda: core.future_value(float("nan"), 0, 5, 1),
    lambda: core.monthly_payment(float("inf"), 5, 5),
])
def test_invalid_numbers_raise_value_error(call):
    with pytest.raises(ValueError):
        call()


# ---------------------------------------------------------------------------
# make_entry
# ---------------------------------------------------------------------------

def test_make_entry_valid_entry_is_cleaned_up():
    entry = core.make_entry("expense", 12.499, "  Food ", "2026-12-07", " lunch ")
    assert entry == {
        "kind": "expense",
        "amount": 12.5,
        "category": "food",
        "date": "2026-12-07",
        "note": "lunch",
    }


def test_make_entry_bad_kind_raises():
    with pytest.raises(ValueError, match="income' or 'expense"):
        core.make_entry("gift", 10, "food", "2026-12-07")


@pytest.mark.parametrize("amount", [0, -5, 0.001])
def test_make_entry_non_positive_amount_raises(amount):
    with pytest.raises(ValueError):
        core.make_entry("expense", amount, "food", "2026-12-07")


@pytest.mark.parametrize("bad_date", ["2026-13-01", "2026-02-30", "12/07/2026", ""])
def test_make_entry_bad_date_raises(bad_date):
    with pytest.raises(ValueError, match="YYYY-MM-DD"):
        core.make_entry("expense", 10, "food", bad_date)


def test_make_entry_empty_category_raises():
    with pytest.raises(ValueError, match="Category"):
        core.make_entry("expense", 10, "   ", "2026-12-07")


# ---------------------------------------------------------------------------
# summarize and filter_by_month
# ---------------------------------------------------------------------------

SAMPLE_ENTRIES = [
    {"kind": "income", "amount": 3000.0, "category": "salary", "date": "2026-11-01", "note": ""},
    {"kind": "expense", "amount": 1200.0, "category": "rent", "date": "2026-11-02", "note": ""},
    {"kind": "expense", "amount": 50.25, "category": "food", "date": "2026-11-15", "note": ""},
    {"kind": "income", "amount": 3000.0, "category": "salary", "date": "2026-12-01", "note": ""},
    {"kind": "expense", "amount": 12.5, "category": "food", "date": "2026-12-07", "note": "lunch"},
    {"kind": "expense", "amount": 30.0, "category": "food", "date": "2026-12-03", "note": ""},
]


def test_summarize_all_entries():
    result = core.summarize(SAMPLE_ENTRIES)
    assert result["income"] == 6000.0
    assert result["expenses"] == 1292.75      # 1200 + 50.25 + 12.5 + 30
    assert result["net"] == 4707.25
    assert result["by_category"] == {"rent": 1200.0, "food": 92.75}
    assert result["count"] == 6


def test_summarize_month_filter():
    result = core.summarize(SAMPLE_ENTRIES, month="2026-12")
    assert result["income"] == 3000.0
    assert result["expenses"] == 42.5
    assert result["net"] == 2957.5
    assert result["by_category"] == {"food": 42.5}
    assert result["count"] == 3


def test_summarize_empty_month_is_all_zero():
    result = core.summarize(SAMPLE_ENTRIES, month="2025-01")
    assert result == {"income": 0, "expenses": 0, "net": 0, "by_category": {}, "count": 0}


def test_summarize_bad_month_raises():
    with pytest.raises(ValueError, match="YYYY-MM"):
        core.summarize(SAMPLE_ENTRIES, month="December")


def test_filter_by_month_sorts_by_date():
    december = core.filter_by_month(SAMPLE_ENTRIES, "2026-12")
    assert [entry["date"] for entry in december] == ["2026-12-01", "2026-12-03", "2026-12-07"]
