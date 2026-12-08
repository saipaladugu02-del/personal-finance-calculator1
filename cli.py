"""Command-line interface for the personal finance calculator.

This module builds the argparse commands, calls the logic in core.py,
reads and writes the data file through storage.py, and does all printing.
"""

import argparse
import sys
from datetime import date, datetime

import core
import storage

DEFAULT_DATA_FILE = "money.json"


# ---------------------------------------------------------------------------
# Formatting helpers
# ---------------------------------------------------------------------------

def money(amount):
    """Format a number as money, for example 12345.678 -> "$12,345.68"."""
    amount = round(amount, 2)
    if amount < 0:
        return f"-${abs(amount):,.2f}"
    return f"${abs(amount):,.2f}"


def plain_number(value):
    """Show 1000.0 as "1000" and 6.5 as "6.5"."""
    if float(value).is_integer():
        return str(int(value))
    return str(value)


def months_in_words(months):
    """Describe a month count, for example 29 -> "2 years, 5 months"."""
    years, extra_months = divmod(months, 12)
    year_word = "year" if years == 1 else "years"
    month_word = "month" if extra_months == 1 else "months"
    if years == 0:
        return f"{extra_months} {month_word}"
    if extra_months == 0:
        return f"{years} {year_word}"
    return f"{years} {year_word}, {extra_months} {month_word}"


def print_rows(title, rows):
    """Print a title followed by aligned "label: value" rows."""
    print(title)
    width = max(len(label) for label, _ in rows) + 1
    for label, value in rows:
        print(f"  {(label + ':').ljust(width)}  {value}")


# ---------------------------------------------------------------------------
# History of calculations
# ---------------------------------------------------------------------------

def record_calculation(path, calc_type, inputs, results):
    """Append one calculator result to the history in the data file."""
    data = storage.load_data(path)
    data["calculations"].append({
        "type": calc_type,
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "inputs": inputs,
        "results": results,
    })
    storage.save_data(path, data)


def round_money_values(results):
    """Round every value in a results dict to cents for storing."""
    return {name: round(value, 2) for name, value in results.items()}


# ---------------------------------------------------------------------------
# Command handlers (one per sub-command)
# ---------------------------------------------------------------------------

def run_interest(args):
    """Handle: finance interest"""
    result = core.future_value(args.principal, args.monthly, args.rate, args.years)
    record_calculation(
        args.file,
        "interest",
        {"principal": args.principal, "monthly": args.monthly,
         "rate": args.rate, "years": args.years},
        round_money_values(result),
    )
    print_rows("Savings growth (compound interest)", [
        ("Starting amount", money(args.principal)),
        ("Monthly contribution", money(args.monthly)),
        ("Annual rate", f"{plain_number(args.rate)}%"),
        ("Years", plain_number(args.years)),
        ("Final balance", money(result["balance"])),
        ("Total contributed", money(result["contributed"])),
        ("Interest earned", money(result["interest"])),
    ])


def run_loan(args):
    """Handle: finance loan"""
    result = core.monthly_payment(args.principal, args.rate, args.years)
    record_calculation(
        args.file,
        "loan",
        {"principal": args.principal, "rate": args.rate, "years": args.years},
        round_money_values(result),
    )
    print_rows("Loan payment", [
        ("Loan amount", money(args.principal)),
        ("Annual rate", f"{plain_number(args.rate)}%"),
        ("Years", plain_number(args.years)),
        ("Monthly payment", money(result["payment"])),
        ("Total paid", money(result["total_paid"])),
        ("Total interest", money(result["total_interest"])),
    ])


def run_goal(args):
    """Handle: finance goal"""
    months = core.months_to_goal(args.target, args.current, args.monthly, args.rate)
    record_calculation(
        args.file,
        "goal",
        {"target": args.target, "current": args.current,
         "monthly": args.monthly, "rate": args.rate},
        {"months": months},
    )
    if months == 0:
        time_needed = "0 months (goal already reached)"
    else:
        time_needed = f"{months} months ({months_in_words(months)})"
    print_rows("Savings goal", [
        ("Target", money(args.target)),
        ("Current savings", money(args.current)),
        ("Monthly contribution", money(args.monthly)),
        ("Annual rate", f"{plain_number(args.rate)}%"),
        ("Time needed", time_needed),
    ])


def run_budget(args):
    """Handle: finance budget"""
    result = core.budget_split(args.income)
    record_calculation(
        args.file,
        "budget",
        {"income": args.income},
        round_money_values(result),
    )
    print_rows("50/30/20 budget", [
        ("Monthly income", money(args.income)),
        ("Needs (50%)", money(result["needs"])),
        ("Wants (30%)", money(result["wants"])),
        ("Savings (20%)", money(result["savings"])),
    ])


def run_add(args):
    """Handle: finance add"""
    entry_date = args.date if args.date is not None else date.today().isoformat()
    entry = core.make_entry(args.kind, args.amount, args.category, entry_date, args.note)
    data = storage.load_data(args.file)
    data["entries"].append(entry)
    storage.save_data(args.file, data)
    print(f"Added {entry['kind']}: {money(entry['amount'])} "
          f"({entry['category']}) on {entry['date']}")


def run_list(args):
    """Handle: finance list"""
    data = storage.load_data(args.file)
    entries = core.filter_by_month(data["entries"], args.month)
    if not entries:
        print("No entries found.")
        return

    print(f"{'Date':<12}{'Kind':<9}{'Category':<15}{'Amount':>12}  Note")
    for entry in entries:
        print(f"{entry['date']:<12}{entry['kind']:<9}{entry['category']:<15}"
              f"{money(entry['amount']):>12}  {entry.get('note', '')}")
    print(f"{len(entries)} entries")


def run_summary(args):
    """Handle: finance summary"""
    data = storage.load_data(args.file)
    result = core.summarize(data["entries"], args.month)
    period = args.month if args.month is not None else "all time"

    print_rows(f"Summary ({period}, {result['count']} entries)", [
        ("Income", money(result["income"])),
        ("Expenses", money(result["expenses"])),
        ("Net", money(result["net"])),
    ])
    print("Spending by category:")
    if not result["by_category"]:
        print("  (no expenses)")
        return
    # Largest spending first.
    ordered = sorted(result["by_category"].items(), key=lambda item: item[1], reverse=True)
    width = max(len(name) for name, _ in ordered) + 1
    for name, total in ordered:
        print(f"  {(name + ':').ljust(width)}  {money(total)}")


def run_history(args):
    """Handle: finance history"""
    data = storage.load_data(args.file)
    calculations = data["calculations"]
    if not calculations:
        print("No calculations recorded yet.")
        return

    for number, calc in enumerate(calculations, start=1):
        when = calc.get("timestamp", "").replace("T", " ")
        inputs = ", ".join(
            f"{name}={plain_number(value)}" for name, value in calc.get("inputs", {}).items()
        )
        results = ", ".join(
            f"{name}={value}" if name == "months" else f"{name}={money(value)}"
            for name, value in calc.get("results", {}).items()
        )
        print(f"{number}. [{when}] {calc.get('type', '?')}")
        print(f"     inputs:  {inputs}")
        print(f"     results: {results}")


# ---------------------------------------------------------------------------
# Argument parsing
# ---------------------------------------------------------------------------

class FinanceParser(argparse.ArgumentParser):
    """An ArgumentParser that reports bad arguments as "Error: ..." and exits with code 1."""

    def error(self, message):
        print(f"Error: {message}", file=sys.stderr)
        sys.exit(1)


def build_parser():
    """Create the argparse parser with every sub-command and flag."""
    parser = FinanceParser(
        prog="finance",
        description="Personal finance calculator with a built-in money tracker.",
    )
    parser.add_argument(
        "--file", default=DEFAULT_DATA_FILE,
        help=f"JSON data file to use (default: {DEFAULT_DATA_FILE})",
    )
    commands = parser.add_subparsers(dest="command", metavar="COMMAND", required=True)

    interest = commands.add_parser("interest", help="grow savings with compound interest")
    interest.add_argument("--principal", type=float, required=True, help="starting amount")
    interest.add_argument("--monthly", type=float, default=0.0,
                          help="amount added at the end of each month (default 0)")
    interest.add_argument("--rate", type=float, required=True, help="annual interest rate in percent")
    interest.add_argument("--years", type=float, required=True, help="number of years")
    interest.set_defaults(handler=run_interest)

    loan = commands.add_parser("loan", help="monthly payment on a loan")
    loan.add_argument("--principal", type=float, required=True, help="amount borrowed")
    loan.add_argument("--rate", type=float, required=True, help="annual interest rate in percent")
    loan.add_argument("--years", type=float, required=True, help="loan length in years")
    loan.set_defaults(handler=run_loan)

    goal = commands.add_parser("goal", help="months needed to reach a savings goal")
    goal.add_argument("--target", type=float, required=True, help="amount you want to reach")
    goal.add_argument("--current", type=float, default=0.0, help="amount saved so far (default 0)")
    goal.add_argument("--monthly", type=float, required=True, help="amount saved each month")
    goal.add_argument("--rate", type=float, default=0.0,
                      help="annual interest rate in percent (default 0)")
    goal.set_defaults(handler=run_goal)

    budget = commands.add_parser("budget", help="50/30/20 split of monthly income")
    budget.add_argument("--income", type=float, required=True, help="monthly take-home income")
    budget.set_defaults(handler=run_budget)

    add = commands.add_parser("add", help="record an income or expense")
    add.add_argument("--kind", required=True, choices=core.VALID_KINDS, help="income or expense")
    add.add_argument("--amount", type=float, required=True, help="positive amount")
    add.add_argument("--category", required=True, help="for example food, rent, salary")
    add.add_argument("--date", default=None, help="YYYY-MM-DD (default: today)")
    add.add_argument("--note", default="", help="optional short note")
    add.set_defaults(handler=run_add)

    list_cmd = commands.add_parser("list", help="list recorded entries")
    list_cmd.add_argument("--month", default=None, help="only show this month, YYYY-MM")
    list_cmd.set_defaults(handler=run_list)

    summary = commands.add_parser("summary", help="totals and spending by category")
    summary.add_argument("--month", default=None, help="only summarize this month, YYYY-MM")
    summary.set_defaults(handler=run_summary)

    history = commands.add_parser("history", help="show past calculations")
    history.set_defaults(handler=run_history)

    return parser


def main(argv=None):
    """Run the program. Returns the exit code: 0 on success, 1 on any error.

    argv is the list of arguments (without the program name). When it is
    None, argparse reads the real command line.
    """
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as stop:
        # argparse stops the program for --help (code 0) and for bad
        # arguments (code 1, see FinanceParser.error). Return that code.
        return stop.code
    try:
        args.handler(args)
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0
