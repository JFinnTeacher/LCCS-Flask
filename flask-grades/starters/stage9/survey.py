"""Turning messy survey data into something we can analyse.

Raw data is never edited. We read it, apply written rules, and keep a log of
everything we removed so the report can explain every decision.
"""
import csv

NUMBER_WORDS = {"zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5}
MISSING = ("", "n/a", "na", "-", "none")

MAX_HOMEWORK_HOURS = 8       # more than this per night is treated as a typing error
MIN_SLEEP, MAX_SLEEP = 3, 14


def parse_hours(text):
    """'2', '2.5', '1h30', '3 hr', '45 mins', 'two'  ->  hours as a float, or None if unusable."""
    # TODO 3: work through the formats in order. Lower case and strip the text first.
    #   - in MISSING            -> None
    #   - in NUMBER_WORDS       -> that number as a float
    #   - ends with "min"/"mins"-> the number part divided by 60
    #   - ends with "hr"/"hrs"  -> the number part
    #   - contains "h" like 1h30-> hours + minutes / 60   (split on "h")
    #   - otherwise             -> float(t)
    #   Wrap the float() conversions in try/except ValueError and return None when they fail.
    #   Read data/survey_raw.csv and list every format you can find BEFORE you start. The tests list more.
    raise NotImplementedError


def parse_grade(text):
    """'72' or '72%' -> 72.0, or None if missing or not a number."""
    # TODO 4: strip, remove any "%", treat MISSING values as None, otherwise float() with try/except
    raise NotImplementedError


def normalise_group(text):
    """' 5 a ' -> '5A'"""
    return str(text).replace(" ", "").upper()


def load_raw(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def clean_rows(raw_rows):
    """Apply the cleaning rules IN THIS ORDER. Returns (clean_rows, log).

    1. duplicate student_id          -> remove the later copy
    2. homework missing/unreadable   -> remove
    3. homework above the maximum    -> remove (outlier)
    4. grade missing/unreadable      -> remove
    5. grade outside 0 to 100        -> remove
    Sleep is optional: a bad sleep value becomes None but the row is kept.
    """
    log = {"raw_rows": len(raw_rows), "duplicate": 0, "missing_homework": 0,
           "homework_outlier": 0, "missing_grade": 0, "grade_out_of_range": 0}
    seen = set()
    clean = []
    for row in raw_rows:
        sid = row["student_id"].strip()
        # TODO 5: apply the five rules from the docstring IN ORDER. For each rule that fails,
        #   add 1 to the matching key in log and `continue` to the next row.
        #   Rows that pass everything are appended to `clean` as a dictionary with keys
        #   student_id, class_group (normalised), homework_hours (rounded to 2 dp),
        #   sleep_hours (None if outside MIN_SLEEP to MAX_SLEEP), maths_grade.
        #   Remember to add sid to `seen` so later copies count as duplicates.
        pass
    log["clean_rows"] = len(clean)
    return clean, log


HOMEWORK_GROUPS = [
    ("Under 1 hour", 0, 1),
    ("1 to 2 hours", 1, 2),
    ("2 to 3 hours", 2, 3),
    ("3 hours or more", 3, float("inf")),
]


def group_by_homework(rows):
    """Mean grade for each group in HOMEWORK_GROUPS. Empty groups have mean_grade None.
    Returns [{"label": "Under 1 hour", "count": 10, "mean_grade": 43.4}, ...]
    """
    # TODO 6: for each (label, low, high): collect grades where low <= homework_hours < high,
    #         then use YOUR mean() from analytics.py (import it) rounded to 1 dp.
    return []


def describe_correlation(r):
    """Plain English for the report. These cut-offs are a convention, not a law."""
    size = abs(r)
    if size >= 0.7:
        strength = "strong"
    elif size >= 0.4:
        strength = "moderate"
    elif size >= 0.2:
        strength = "weak"
    else:
        return "no meaningful relationship"
    return f"{strength} {'positive' if r > 0 else 'negative'} relationship"
