"""Pure logic for the personal finance calculator.

Nothing in this file prints, asks for input, or touches files.
Every function takes plain values and returns plain values (numbers or
dicts), so everything here is easy to test. Bad input raises ValueError
with a message that the command-line layer shows to the user.
"""

import math
from datetime import datetime

# Safety limit for the goal calculator: 100 years, counted in months.
MAX_GOAL_MONTHS = 1200


# ---------------------------------------------------------------------------
# Input checks
# ---------------------------------------------------------------------------

def check_number(value, name):
    """Raise ValueError if value is not a normal finite number (not NaN or inf)."""
    if not math.isfinite(value):
        raise ValueError(f"{name} must be a real number.")


def check_not_negative(value, name):
    """Raise ValueError if value is negative (zero is allowed)."""
    check_number(value, name)
    if value < 0:
        raise ValueError(f"{name} cannot be negative.")


def check_positive(value, name):
    """Raise ValueError if value is zero or negative."""
    check_number(value, name)
    if value <= 0:
        raise ValueError(f"{name} must be greater than zero.")


def years_to_months(years):
    """Convert a number of years to a whole number of months.

    Raises ValueError if the result would be less than one month.
    """
    check_positive(years, "Years")
    months = round(years * 12)
    if months < 1:
        raise ValueError("Years must be at least one month (about 0.09 years).")
    return months


def monthly_rate(annual_rate_percent):
    """Turn an annual rate in percent (for example 6) into a monthly decimal rate (0.005)."""
    check_not_negative(annual_rate_percent, "Rate")
    return annual_rate_percent / 100 / 12


# ---------------------------------------------------------------------------
# Calculators
# ---------------------------------------------------------------------------

def future_value(principal, monthly_contribution, annual_rate_percent, years):
    """Grow savings with monthly compounding.

    Each month, interest is added first, then the contribution is added
    at the end of the month.

    Returns a dict with:
        balance      - the final balance
        contributed  - principal plus every monthly contribution
        interest     - balance minus contributed
    """
    check_not_negative(principal, "Principal")
    check_not_negative(monthly_contribution, "Monthly contribution")
    rate = monthly_rate(annual_rate_percent)
    months = years_to_months(years)

    balance = principal
    for _ in range(months):
        balance = balance + balance * rate
        balance = balance + monthly_contribution

    contributed = principal + monthly_contribution * months
    return {
        "balance": balance,
        "contributed": contributed,
        "interest": balance - contributed,
    }


def monthly_payment(principal, annual_rate_percent, years):
    """Calculate the fixed monthly payment on an amortized loan.

    Uses the standard formula  P * r / (1 - (1 + r) ** -n)
    where r is the monthly rate and n is the number of months.
    At a 0% rate the payment is simply principal / n.

    Returns a dict with:
        payment         - the monthly payment
        total_paid      - payment times the number of months
        total_interest  - total_paid minus principal
    """
    check_positive(principal, "Principal")
    rate = monthly_rate(annual_rate_percent)
    months = years_to_months(years)

    if rate == 0:
        payment = principal / months
    else:
        payment = principal * rate / (1 - (1 + rate) ** -months)

    total_paid = payment * months
    return {
        "payment": payment,
        "total_paid": total_paid,
        "total_interest": total_paid - principal,
    }


def months_to_goal(target, current, monthly_contribution, annual_rate_percent):
    """Count the months needed for savings to reach a target.

    Each month, interest is added and then the contribution is added
    (the same order as future_value). Any part of a month counts as a
    full month, so the answer is rounded up.

    Returns 0 if current is already at or above target.
    Raises ValueError if the goal can never be reached, or would take
    more than 100 years.
    """
    check_positive(target, "Target")
    check_not_negative(current, "Current savings")
    check_not_negative(monthly_contribution, "Monthly contribution")
    rate = monthly_rate(annual_rate_percent)

    if current >= target:
        return 0

    # With no contributions, the balance only grows if there is both
    # some money already saved and a positive interest rate.
    if monthly_contribution == 0 and (rate == 0 or current == 0):
        raise ValueError(
            "This goal can never be reached: add a monthly contribution "
            "or an interest rate on existing savings."
        )

    balance = current
    months = 0
    # The tiny tolerance stops floating-point rounding (for example
    # 999.9999999) from adding an extra month.
    while balance < target - 1e-9:
        balance = balance + balance * rate
        balance = balance + monthly_contribution
        months = months + 1
        if months > MAX_GOAL_MONTHS:
            raise ValueError(
                "This goal would take more than 100 years. "
                "Try a larger monthly contribution."
            )
    return months


def budget_split(monthly_income):
    """Split monthly income using the 50/30/20 rule.

    Returns a dict with needs (50%), wants (30%) and savings (20%).
    """
    check_positive(monthly_income, "Income")
    return {
        "needs": monthly_income * 50 / 100,
        "wants": monthly_income * 30 / 100,
        "savings": monthly_income * 20 / 100,
    }


# ---------------------------------------------------------------------------
# Money tracker
# ---------------------------------------------------------------------------

VALID_KINDS = ("income", "expense")


def check_date(date_text):
    """Raise ValueError unless date_text is a real date written as YYYY-MM-DD."""
    try:
        datetime.strptime(date_text, "%Y-%m-%d")
    except (TypeError, ValueError):
        raise ValueError(f"Date must be a real date written as YYYY-MM-DD, got '{date_text}'.")


def check_month(month_text):
    """Raise ValueError unless month_text is a month written as YYYY-MM."""
    try:
        datetime.strptime(month_text, "%Y-%m")
    except (TypeError, ValueError):
        raise ValueError(f"Month must be written as YYYY-MM, got '{month_text}'.")


def make_entry(kind, amount, category, date, note=""):
    """Build a validated tracker entry.

    kind must be "income" or "expense", amount must be positive, category
    must not be empty, and date must be YYYY-MM-DD. The category is
    stored in lowercase so "Food" and "food" are grouped together, and
    the amount is rounded to cents.

    Returns a dict with kind, amount, category, date and note.
    """
    if kind not in VALID_KINDS:
        raise ValueError(f"Kind must be 'income' or 'expense', got '{kind}'.")

    check_positive(amount, "Amount")
    amount = round(amount, 2)
    if amount <= 0:
        raise ValueError("Amount must be at least $0.01.")

    category = category.strip().lower()
    if category == "":
        raise ValueError("Category cannot be empty.")

    check_date(date)

    return {
        "kind": kind,
        "amount": amount,
        "category": category,
        "date": date,
        "note": note.strip(),
    }


def filter_by_month(entries, month=None):
    """Return the entries whose date falls in month (YYYY-MM).

    With month=None, every entry is returned. The result is sorted by date;
    entries with the same date keep the order they were added in.
    """
    if month is None:
        chosen = list(entries)
    else:
        check_month(month)
        chosen = [entry for entry in entries if entry["date"][:7] == month]
    return sorted(chosen, key=lambda entry: entry["date"])


def summarize(entries, month=None):
    """Total up tracker entries, optionally for a single month (YYYY-MM).

    Returns a dict with:
        income       - total of income entries
        expenses     - total of expense entries
        net          - income minus expenses
        by_category  - {category: total spent}, expenses only
        count        - how many entries were included
    """
    chosen = filter_by_month(entries, month)

    income = 0.0
    expenses = 0.0
    by_category = {}
    for entry in chosen:
        if entry["kind"] == "income":
            income = income + entry["amount"]
        else:
            expenses = expenses + entry["amount"]
            category = entry["category"]
            by_category[category] = by_category.get(category, 0.0) + entry["amount"]

    return {
        "income": round(income, 2),
        "expenses": round(expenses, 2),
        "net": round(income - expenses, 2),
        "by_category": {name: round(total, 2) for name, total in by_category.items()},
        "count": len(chosen),
    }
