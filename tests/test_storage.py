"""Tests for storage.py: loading and saving the JSON data file."""

import json

import pytest

import storage

SAMPLE_DATA = {
    "entries": [
        {"kind": "expense", "amount": 12.5, "category": "food",
         "date": "2026-12-07", "note": "lunch"},
    ],
    "calculations": [
        {"type": "budget", "timestamp": "2026-12-07T20:00:00",
         "inputs": {"income": 4000.0},
         "results": {"needs": 2000.0, "wants": 1200.0, "savings": 800.0}},
    ],
}


def test_save_then_load_round_trip(tmp_path):
    path = str(tmp_path / "money.json")
    storage.save_data(path, SAMPLE_DATA)
    assert storage.load_data(path) == SAMPLE_DATA


def test_saved_file_is_readable_json(tmp_path):
    path = tmp_path / "money.json"
    storage.save_data(str(path), SAMPLE_DATA)
    text = path.read_text(encoding="utf-8")
    assert "\n  " in text                 # indented, not one long line
    assert json.loads(text) == SAMPLE_DATA
    assert not (tmp_path / "money.json.tmp").exists()


def test_load_missing_file_returns_empty_data(tmp_path):
    path = str(tmp_path / "does_not_exist.json")
    assert storage.load_data(path) == {"entries": [], "calculations": []}


def test_load_invalid_json_raises_and_leaves_file_unchanged(tmp_path):
    path = tmp_path / "money.json"
    original = '{"entries": [ this is not json'
    path.write_text(original, encoding="utf-8")

    with pytest.raises(ValueError, match="not valid JSON"):
        storage.load_data(str(path))

    assert path.read_text(encoding="utf-8") == original


@pytest.mark.parametrize("content", [
    "[1, 2, 3]",                                    # not an object
    '{"entries": []}',                              # missing calculations
    '{"entries": {}, "calculations": []}',          # entries is not a list
    '{"entries": [5], "calculations": []}',         # entry is not an object
    '{"entries": [{"kind": "income"}], "calculations": []}',  # entry missing fields
])
def test_load_wrong_structure_raises_and_leaves_file_unchanged(tmp_path, content):
    path = tmp_path / "money.json"
    path.write_text(content, encoding="utf-8")

    with pytest.raises(ValueError):
        storage.load_data(str(path))

    assert path.read_text(encoding="utf-8") == content
