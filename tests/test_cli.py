"""Tests for cli.py: run real commands against a temporary data file."""

import json
import os
import subprocess
import sys

import cli

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(data_file, *args):
    """Run the CLI with --file data_file and the given arguments. Returns the exit code."""
    return cli.main(["--file", str(data_file)] + list(args))


def test_loan_command_prints_payment(tmp_path, capsys):
    code = run(tmp_path / "money.json", "loan", "--principal", "20000", "--rate", "6.5", "--years", "5")
    output = capsys.readouterr().out
    assert code == 0
    assert "Monthly payment:  $391.32" in output
    assert "Total interest:   $3,479.38" in output


def test_calculations_are_saved_to_history(tmp_path, capsys):
    data_file = tmp_path / "money.json"
    run(data_file, "budget", "--income", "4000")
    run(data_file, "goal", "--target", "1200", "--monthly", "100")

    saved = json.loads(data_file.read_text(encoding="utf-8"))
    assert [calc["type"] for calc in saved["calculations"]] == ["budget", "goal"]
    assert saved["calculations"][1]["results"] == {"months": 12}

    capsys.readouterr()                     # throw away the earlier output
    assert run(data_file, "history") == 0
    output = capsys.readouterr().out
    assert output.index("budget") < output.index("goal")
    assert "needs=$2,000.00" in output


def test_add_list_and_summary_flow(tmp_path, capsys):
    data_file = tmp_path / "money.json"
    assert run(data_file, "add", "--kind", "income", "--amount", "3000",
               "--category", "salary", "--date", "2026-12-01") == 0
    assert run(data_file, "add", "--kind", "expense", "--amount", "12.50",
               "--category", "food", "--date", "2026-12-07", "--note", "lunch") == 0
    assert run(data_file, "add", "--kind", "expense", "--amount", "99",
               "--category", "gifts", "--date", "2026-11-20") == 0
    capsys.readouterr()

    assert run(data_file, "list", "--month", "2026-12") == 0
    listing = capsys.readouterr().out
    assert "lunch" in listing
    assert "gifts" not in listing
    assert "2 entries" in listing

    assert run(data_file, "summary", "--month", "2026-12") == 0
    summary = capsys.readouterr().out
    assert "Income:    $3,000.00" in summary
    assert "Expenses:  $12.50" in summary
    assert "Net:       $2,987.50" in summary


def test_invalid_kind_prints_error_and_exits_1(tmp_path, capsys):
    code = run(tmp_path / "money.json", "add", "--kind", "gift", "--amount", "5", "--category", "x")
    captured = capsys.readouterr()
    assert code == 1
    assert captured.err.startswith("Error:")


def test_impossible_goal_prints_error_and_saves_nothing(tmp_path, capsys):
    data_file = tmp_path / "money.json"
    code = run(data_file, "goal", "--target", "1000", "--monthly", "0")
    captured = capsys.readouterr()
    assert code == 1
    assert "Error: This goal can never be reached" in captured.err
    assert not data_file.exists()


def test_corrupt_data_file_is_reported_and_not_touched(tmp_path, capsys):
    data_file = tmp_path / "money.json"
    data_file.write_text("not json at all", encoding="utf-8")
    code = run(data_file, "add", "--kind", "expense", "--amount", "5", "--category", "food")
    captured = capsys.readouterr()
    assert code == 1
    assert "Error:" in captured.err
    assert data_file.read_text(encoding="utf-8") == "not json at all"


def test_main_py_bad_input_shows_no_traceback(tmp_path):
    # Run the real program the way a user would, in a separate process.
    result = subprocess.run(
        [sys.executable, "main.py", "--file", str(tmp_path / "money.json"),
         "loan", "--principal", "abc", "--rate", "5", "--years", "3"],
        cwd=PROJECT_ROOT, capture_output=True, text=True,
    )
    assert result.returncode == 1
    assert result.stderr.startswith("Error:")
    assert "Traceback" not in result.stderr
