# AGENTS.md

Instructions for any AI agent (or person) who has just been pointed at this
repository and knows nothing about it. Read this before changing anything.

## What this project does

`personal-finance-calculator` is a Python command-line tool (program name
`finance`) with four calculators (compound interest, loan payment, months to a
savings goal, 50/30/20 budget) and a simple money tracker (add, list, summary).
It also keeps a history of past calculations. All data lives in one JSON file.

## Setup

- Python **3.9 or newer**. The owner's machine runs **Python 3.9.6**, so the
  code must run there.
- No runtime dependencies. The only dev dependency is `pytest`:

  ```bash
  python3 -m pip install pytest
  ```

## Running the program

From the repository root:

```bash
python3 main.py --help
python3 main.py interest --principal 1000 --monthly 200 --rate 5 --years 10
python3 main.py loan --principal 20000 --rate 6.5 --years 5
python3 main.py goal --target 10000 --current 1000 --monthly 300 --rate 4
python3 main.py budget --income 4000
python3 main.py add --kind expense --amount 12.50 --category food --date 2026-12-07 --note "lunch"
python3 main.py list --month 2026-12
python3 main.py summary --month 2026-12
python3 main.py history
```

The global `--file PATH` option (default `money.json`) goes **before** the
command. When experimenting, use a throwaway file such as
`python3 main.py --file /tmp/scratch.json ...` so you don't touch the owner's real data.

## Running the tests

```bash
python3 -m pytest -v
```

All tests must pass before every commit. CI (`.github/workflows/tests.yml`)
runs the same command on Python 3.9 for every push and pull request to `main`.
The empty-looking `conftest.py` in the root is what lets the tests
`import core`. Don't delete it.

## Where things live

| File | Holds |
|---|---|
| `main.py` | Thin entry point: `sys.exit(cli.main())`. Keep it thin. |
| `cli.py` | argparse setup (`build_parser`), one `run_<command>` handler per sub-command, money formatting, and **all** printing. `main(argv)` returns the exit code. |
| `core.py` | Pure logic: `future_value`, `monthly_payment`, `months_to_goal`, `budget_split`, `make_entry`, `filter_by_month`, `summarize`, plus input-check helpers. |
| `storage.py` | `load_data`, `save_data`, `empty_data`, `check_structure`. JSON file access and nothing else. |
| `tests/test_core.py` | Hand-checkable math tests, edge cases, and tracker tests. |
| `tests/test_storage.py` | Round trip, missing file, malformed and wrong-structure files. |
| `tests/test_cli.py` | Runs real commands against a `tmp_path` data file. |
| `README.md` | User documentation with real example output. |

## Data file format

One JSON object with exactly these two lists:

```json
{
  "entries": [
    {"kind": "income|expense", "amount": 12.5, "category": "food",
     "date": "YYYY-MM-DD", "note": "optional text"}
  ],
  "calculations": [
    {"type": "interest|loan|goal|budget", "timestamp": "YYYY-MM-DDTHH:MM:SS",
     "inputs": {"...": 0}, "results": {"...": 0}}
  ]
}
```

- `amount` is always positive and rounded to cents. `kind` says whether it's money in or out.
- `category` is stored in lowercase.
- `calculations` is in the order the calculations were run. Always append to it, never reorder it.
- `load_data` must **raise `ValueError` and leave the file untouched** if the
  file is not valid JSON or has the wrong structure. Never "repair" the file by
  overwriting it.

## Conventions

- **Standard library only** at runtime. Do not add dependencies.
- **Python 3.9 compatible.** No `match` statements, no `X | Y` type unions, no
  other 3.10+ syntax or library features. The project uses no type hints.
- **`core.py` stays pure**: no `print`, no `input`, no file or network access,
  and no reading the clock. Anything that needs those goes in `cli.py` or `storage.py`.
- **Errors:** invalid values raise `ValueError` with a clear, user-facing
  message. `cli.main` turns them into `Error: <message>` on stderr with exit
  code 1. Users must never see a traceback.
- **Money output** is always formatted by `cli.money()`: two decimals with
  thousands separators, like `$12,345.67`, or `-$5.00` for negative amounts.
- **Style:** keep the code simple and readable. Use short functions, a docstring
  on every function, plain descriptive names, and PEP 8. The owner must be able
  to explain every line, so avoid clever one-liners.
- **Tests:** every new behaviour gets a pytest test whose expected value can be
  checked by hand. CLI tests must use `tmp_path`, never the real `money.json`.
- **Commits:** small, focused commits with a short imperative subject line,
  e.g. `Add delete command`, `Fix rounding in summary`.
- **Docs:** if you change any output, re-run the commands and paste the real
  output into `README.md`. Never type example output by hand.

## Must not change

- The **command names** (`interest`, `loan`, `goal`, `budget`, `add`, `list`,
  `summary`, `history`), their **flags**, and the global `--file` option. The
  default data file name `money.json` must also stay.
- The **data file structure** described above. Existing data files must keep
  loading. New fields may be added only if old files without them still work.
- `AI_USAGE.md` is the owner's personal disclosure. Do not edit it.
