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
    """'2', '2.5', '1h30', '3 hr', '45 mins', 'two'  ->  hours as a float, or None."""
    t = str(text).strip().lower()
    if t in MISSING:
        return None
    if t in NUMBER_WORDS:
        return float(NUMBER_WORDS[t])
    try:
        if t.endswith("mins") or t.endswith("min"):
            return float(t.split("min")[0]) / 60
        if t.endswith("hrs") or t.endswith("hr"):
            return float(t.split("hr")[0])
        if "h" in t:                          # 1h30
            hours, minutes = t.split("h")
            return float(hours) + float(minutes) / 60
        return float(t)
    except ValueError:
        return None


def parse_grade(text):
    """'72' or '72%' -> 72.0, or None if missing or not a number."""
    t = str(text).strip().replace("%", "")
    if t.lower() in MISSING:
        return None
    try:
        return float(t)
    except ValueError:
        return None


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
        if sid in seen:
            log["duplicate"] += 1
            continue
        seen.add(sid)

        hours = parse_hours(row["homework_hours"])
        if hours is None:
            log["missing_homework"] += 1
            continue
        if hours > MAX_HOMEWORK_HOURS:
            log["homework_outlier"] += 1
            continue

        grade = parse_grade(row["maths_grade"])
        if grade is None:
            log["missing_grade"] += 1
            continue
        if not 0 <= grade <= 100:
            log["grade_out_of_range"] += 1
            continue

        sleep = parse_hours(row["sleep_hours"])
        if sleep is not None and not MIN_SLEEP <= sleep <= MAX_SLEEP:
            sleep = None

        clean.append({
            "student_id": sid,
            "class_group": normalise_group(row["class_group"]),
            "homework_hours": round(hours, 2),
            "sleep_hours": sleep,
            "maths_grade": grade,
        })
    log["clean_rows"] = len(clean)
    return clean, log


HOMEWORK_GROUPS = [
    ("Under 1 hour", 0, 1),
    ("1 to 2 hours", 1, 2),
    ("2 to 3 hours", 2, 3),
    ("3 hours or more", 3, float("inf")),
]


def group_by_homework(rows):
    """Mean grade for each homework group. Empty groups have mean None."""
    from analytics import mean
    groups = []
    for label, low, high in HOMEWORK_GROUPS:
        grades = [r["maths_grade"] for r in rows if low <= r["homework_hours"] < high]
        groups.append({"label": label, "count": len(grades),
                       "mean_grade": round(mean(grades), 1) if grades else None})
    return groups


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
