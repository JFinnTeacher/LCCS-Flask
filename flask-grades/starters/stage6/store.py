"""All the file code lives here so app.py stays about web routes.

The whole "database" is one JSON file holding a flat list of records:

    [{"id": 1, "student": "Jane", "class_group": "5A", "subject": "Maths", "grade": 85}, ...]

One record per grade. No tables, no joins. To find something we loop over the list.
"""
import csv
import json
import os
import tempfile
import threading

# Flask's development server can handle two requests at once. Without a lock, two
# "load, change, save" sequences could overlap and one change would be lost.
LOCK = threading.Lock()


def load(path):
    """Read every record. A missing file just means there is no data yet."""
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save(path, records):
    """Write the whole list back, safely."""
    folder = os.path.dirname(path) or "."
    os.makedirs(folder, exist_ok=True)
    # TODO A1: write to a temporary file first, then swap it into place, so a crash halfway
    #          through never leaves a half written data file.
    #   fd, temp_path = tempfile.mkstemp(dir=folder, suffix=".tmp")
    #   with os.fdopen(fd, "w", encoding="utf-8") as f:   json.dump(records, f, indent=2)
    #   os.replace(temp_path, path)
    raise NotImplementedError("finish save")


def next_id(records):
    """One more than the biggest id so far (1 for an empty list)."""
    # TODO A2: max() over the ids. max(..., default=0) copes with an empty list.
    raise NotImplementedError("finish next_id")


def seed_from_csv(csv_path, json_path, class_group="5A"):
    """Turn the old Name,Subject,Grade CSV into the JSON file."""
    records = []
    # TODO A3: open csv_path and loop over csv.DictReader. For each row append a dictionary:
    #   {"id": next_id(records), "student": row["Name"].strip(), "class_group": class_group,
    #    "subject": row["Subject"].strip(), "grade": int(row["Grade"])}
    #   (open with newline="" and encoding="utf-8")
    # Then save(json_path, records) and return records.
    raise NotImplementedError("finish seed_from_csv")
