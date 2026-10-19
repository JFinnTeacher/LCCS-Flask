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
    """Write the whole list back.

    We write to a temporary file first and then swap it into place. If the program
    stops halfway through, the old file is still complete instead of half written.
    """
    folder = os.path.dirname(path) or "."
    os.makedirs(folder, exist_ok=True)
    fd, temp_path = tempfile.mkstemp(dir=folder, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2)
    os.replace(temp_path, path)


def next_id(records):
    """One more than the biggest id so far (1 for an empty list)."""
    return max((r["id"] for r in records), default=0) + 1


def seed_from_csv(csv_path, json_path, class_group="5A"):
    """Turn the old Name,Subject,Grade CSV into the JSON file."""
    records = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            records.append({
                "id": next_id(records),
                "student": row["Name"].strip(),
                "class_group": class_group,
                "subject": row["Subject"].strip(),
                "grade": int(row["Grade"]),
            })
    save(json_path, records)
    return records
