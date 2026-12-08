# personal-finance-calculator

A personal finance calculator with a built-in money tracker, run from the command line.

I built this to plan a savings goal and keep track of my everyday money. It has
**four calculators**: compound interest on savings, a loan's monthly payment,
how many months it will take to reach a savings goal, and a 50/30/20 budget
split. These answer "what if" questions before you commit to a plan. The
**money tracker** records income and expenses, lists them, and summarizes them
by month and by spending category, so you can see where your money actually goes.

Everything is saved to one JSON data file (`money.json` by default). Every
calculator result is also kept in a history, so nothing is lost between runs.
The program needs only Python's standard library.

## Installation

You need **Python 3.9 or newer**. Check your version with:

```bash
python3 --version
```

1. Download the project:

   ```bash
   git clone https://github.com/YOUR_GITHUB_USERNAME/personal-finance-calculator.git
   cd personal-finance-calculator
   ```

2. That's all you need to run the program, because it has no runtime dependencies.

3. *(Optional, only to run the tests)* install pytest:

   ```bash
   python3 -m pip install pytest
   python3 -m pytest -v
   ```

## Usage

Run every command from the project folder:

```bash
python3 main.py <command> [options]
```

The program calls itself `finance` in its help and error messages.
`python3 main.py --help` lists every command, and `python3 main.py <command> --help`
shows the options for one command.

### Global option

| Option | Meaning |
|---|---|
| `--file PATH` | Data file to use (default `money.json` in the current folder). Put it **before** the command, e.g. `python3 main.py --file test.json list` |

### Calculators

Every calculator prints its result and also saves it to the history in the data file.

| Command | Options | What it does |
|---|---|---|
| `interest` | `--principal`, `--rate`, `--years` (required); `--monthly` (default 0) | Final balance with monthly compounding, with contributions added at the end of each month |
| `loan` | `--principal`, `--rate`, `--years` (all required) | Monthly payment, total paid and total interest on a fixed-rate loan |
| `goal` | `--target`, `--monthly` (required); `--current` (default 0), `--rate` (default 0) | Months needed to reach a savings target (any part of a month counts as a full month) |
| `budget` | `--income` (required) | 50/30/20 split: needs 50%, wants 30%, savings 20% |

`--rate` is always an **annual percentage**: type `6.5` for 6.5%.
`--years` may be a decimal, e.g. `2.5`.

### Money tracker

| Command | Options | What it does |
|---|---|---|
| `add` | `--kind income\|expense`, `--amount`, `--category` (required); `--date YYYY-MM-DD` (default today), `--note` (optional) | Record one income or expense |
| `list` | `--month YYYY-MM` (optional) | Show entries sorted by date, for one month or all of them |
| `summary` | `--month YYYY-MM` (optional) | Total income, total expenses, net (income − expenses) and spending by category. Without `--month` it covers everything |
| `history` | none | Show past calculator results in the order they were recorded |

Categories are stored in lowercase, so `Food` and `food` are grouped together.

### Errors

Invalid input never shows a Python traceback. The program prints a one-line
`Error: ...` message and exits with code 1:

```
$ python3 main.py add --kind expense --amount -5 --category food
Error: Amount must be greater than zero.
```

If the data file exists but is not valid JSON, or doesn't have the expected
structure, the program stops with an error and **does not change or delete the file**.

## Examples

All output below was copied from real runs that started from an empty data file.

### Example 1: Compound interest on savings

You start with $1,000, add $200 every month, and earn 5% a year for 10 years:

```
$ python3 main.py interest --principal 1000 --monthly 200 --rate 5 --years 10
Savings growth (compound interest)
  Starting amount:       $1,000.00
  Monthly contribution:  $200.00
  Annual rate:           5%
  Years:                 10
  Final balance:         $32,703.47
  Total contributed:     $25,000.00
  Interest earned:       $7,703.47
```

### Example 2: How long until I reach my savings goal?

You want $10,000, have $1,000 saved, can put away $300 a month, and earn 4%:

```
$ python3 main.py goal --target 10000 --current 1000 --monthly 300 --rate 4
Savings goal
  Target:                $10,000.00
  Current savings:       $1,000.00
  Monthly contribution:  $300.00
  Annual rate:           4%
  Time needed:           29 months (2 years, 5 months)
```

If the goal can never be reached, you get an error instead of an endless loop:

```
$ python3 main.py goal --target 10000 --current 1000 --monthly 0
Error: This goal can never be reached: add a monthly contribution or an interest rate on existing savings.
```

### Example 3: Tracking money (add, list, summary)

```
$ python3 main.py add --kind income --amount 3200 --category salary --date 2026-12-01 --note paycheck
Added income: $3,200.00 (salary) on 2026-12-01
$ python3 main.py add --kind expense --amount 1100 --category rent --date 2026-12-02
Added expense: $1,100.00 (rent) on 2026-12-02
$ python3 main.py add --kind expense --amount 12.50 --category food --date 2026-12-07 --note lunch
Added expense: $12.50 (food) on 2026-12-07
$ python3 main.py add --kind expense --amount 64.20 --category food --date 2026-12-05 --note groceries
Added expense: $64.20 (food) on 2026-12-05
$ python3 main.py add --kind expense --amount 40 --category gas --date 2026-11-28
Added expense: $40.00 (gas) on 2026-11-28
```

List one month (entries are sorted by date):

```
$ python3 main.py list --month 2026-12
Date        Kind     Category             Amount  Note
2026-12-01  income   salary            $3,200.00  paycheck
2026-12-02  expense  rent              $1,100.00  
2026-12-05  expense  food                 $64.20  groceries
2026-12-07  expense  food                 $12.50  lunch
4 entries
```

Summarize that month, then everything (the November gas expense shows up only in the second one):

```
$ python3 main.py summary --month 2026-12
Summary (2026-12, 4 entries)
  Income:    $3,200.00
  Expenses:  $1,176.70
  Net:       $2,023.30
Spending by category:
  rent:  $1,100.00
  food:  $76.70

$ python3 main.py summary
Summary (all time, 5 entries)
  Income:    $3,200.00
  Expenses:  $1,216.70
  Net:       $1,983.30
Spending by category:
  rent:  $1,100.00
  food:  $76.70
  gas:   $40.00
```

### Example 4: Loan, budget and calculation history

```
$ python3 main.py loan --principal 20000 --rate 6.5 --years 5
Loan payment
  Loan amount:      $20,000.00
  Annual rate:      6.5%
  Years:            5
  Monthly payment:  $391.32
  Total paid:       $23,479.38
  Total interest:   $3,479.38

$ python3 main.py budget --income 4000
50/30/20 budget
  Monthly income:  $4,000.00
  Needs (50%):     $2,000.00
  Wants (30%):     $1,200.00
  Savings (20%):   $800.00
```

After running the four calculators above, `history` shows (your timestamps will differ):

```
$ python3 main.py history
1. [2026-12-07 20:38:05] interest
     inputs:  principal=1000, monthly=200, rate=5, years=10
     results: balance=$32,703.47, contributed=$25,000.00, interest=$7,703.47
2. [2026-12-07 20:38:05] loan
     inputs:  principal=20000, rate=6.5, years=5
     results: payment=$391.32, total_paid=$23,479.38, total_interest=$3,479.38
3. [2026-12-07 20:38:05] goal
     inputs:  target=10000, current=1000, monthly=300, rate=4
     results: months=29
4. [2026-12-07 20:38:05] budget
     inputs:  income=4000
     results: needs=$2,000.00, wants=$1,200.00, savings=$800.00
```

## The data file

`money.json` is plain, readable JSON with one object:

```json
{
  "entries": [
    {"kind": "expense", "amount": 12.5, "category": "food", "date": "2026-12-07", "note": "lunch"}
  ],
  "calculations": [
    {"type": "budget", "timestamp": "2026-12-07T20:38:05",
     "inputs": {"income": 4000.0},
     "results": {"needs": 2000.0, "wants": 1200.0, "savings": 800.0}}
  ]
}
```

`money.json` is listed in `.gitignore` so personal data doesn't get committed by accident.

## Project layout

| File | Purpose |
|---|---|
| `main.py` | Entry point; calls `cli.main()` |
| `cli.py` | argparse commands and all printing |
| `core.py` | Pure logic: finance math and tracker math (no printing, no files) |
| `storage.py` | Loading and saving the JSON data file |
| `tests/` | pytest tests for core, storage and the CLI |
| `.github/workflows/tests.yml` | GitHub Actions: runs the tests on every push and pull request to `main` |
| `AGENTS.md` | Instructions for AI agents and future contributors |

## Running the tests

```bash
python3 -m pip install pytest
python3 -m pytest -v
```

The same tests run automatically on GitHub Actions (Python 3.9) for every push to `main`.

## Known limitations / future ideas

- **One currency, no conversion.** Amounts are shown with a `$` sign.
- **Calculators are estimates.** Interest compounds monthly at a fixed rate. Real
  accounts may compound daily, change rates, or charge fees. Loans assume a
  fixed rate with equal monthly payments.
- **The goal calculator stops at 100 years** and reports an error past that.
- **You can't edit or delete entries** from the command line yet. Fixing a
  mistake currently means editing `money.json` by hand.
- **No concurrent use.** Two copies of the program writing the same file at the
  same moment could lose one change.
- **History has no limit** and is never trimmed.
- Future ideas: `delete`/`edit` commands, CSV export, monthly budgets per
  category with over-budget warnings, and a `--json` output option for scripting.
