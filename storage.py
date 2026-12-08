"""Load and save the JSON data file.

The data file holds one JSON object:

    {"entries": [...], "calculations": [...]}

"entries" are money tracker entries and "calculations" is the history of
calculator results. This module only reads and writes that file.
"""

import json
import os

# Every tracker entry must have these fields ("note" is optional).
ENTRY_FIELDS = ("kind", "amount", "category", "date")


def empty_data():
    """Return a fresh, empty data object."""
    return {"entries": [], "calculations": []}


def check_structure(data, path):
    """Raise ValueError unless data looks like {"entries": [...], "calculations": [...]}."""
    if not isinstance(data, dict):
        raise ValueError(f"{path} does not contain a JSON object.")
    for key in ("entries", "calculations"):
        if not isinstance(data.get(key), list):
            raise ValueError(f"{path} is missing a '{key}' list.")
        for item in data[key]:
            if not isinstance(item, dict):
                raise ValueError(f"{path} has an item in '{key}' that is not an object.")
    for entry in data["entries"]:
        for field in ENTRY_FIELDS:
            if field not in entry:
                raise ValueError(f"{path} has an entry without a '{field}' field.")


def load_data(path):
    """Read the data file at path and return its contents.

    If the file does not exist yet, empty data is returned.
    If the file exists but cannot be read, is not valid JSON, or does not
    have the expected structure, ValueError is raised. The file itself is
    never changed or deleted here.
    """
    if not os.path.exists(path):
        return empty_data()

    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)
    except json.JSONDecodeError:
        raise ValueError(f"{path} is not valid JSON. The file was left unchanged.")
    except (OSError, UnicodeDecodeError) as error:
        raise ValueError(f"Could not read {path}: {error}")

    check_structure(data, path)
    return data


def save_data(path, data):
    """Write data to path as readable (indented) JSON.

    The data is written to a temporary file first and then moved into
    place, so a crash halfway through cannot leave a half-written file.
    """
    temp_path = path + ".tmp"
    try:
        with open(temp_path, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2)
            file.write("\n")
        os.replace(temp_path, path)
    except OSError as error:
        raise ValueError(f"Could not save {path}: {error}")
