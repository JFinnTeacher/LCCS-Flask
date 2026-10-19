import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import pytest

import analytics
import survey


@pytest.mark.parametrize("text, expected", [
    ("2", 2.0), ("2.5", 2.5), (" 3 ", 3.0), ("1h30", 1.5), ("3 hr", 3.0),
    ("45 mins", 0.75), ("120 mins", 2.0), ("two", 2.0), ("One", 1.0),
    ("", None), ("N/A", None), ("-", None), ("lots", None),
])
def test_parse_hours(text, expected):
    assert survey.parse_hours(text) == expected


@pytest.mark.parametrize("text, expected", [
    ("72", 72.0), ("72%", 72.0), (" 55 ", 55.0), ("", None), ("N/A", None), ("-", None),
])
def test_parse_grade(text, expected):
    assert survey.parse_grade(text) == expected


def test_normalise_group():
    assert survey.normalise_group(" 5 a ") == "5A"


def raw(**kw):
    base = {"student_id": "S1", "class_group": "5A", "homework_hours": "2",
            "sleep_hours": "7", "maths_grade": "60"}
    base.update(kw)
    return base


def test_duplicates_removed_keeping_first():
    clean, log = survey.clean_rows([raw(), raw(maths_grade="99")])
    assert len(clean) == 1 and clean[0]["maths_grade"] == 60 and log["duplicate"] == 1


def test_each_rule_is_logged():
    rows = [
        raw(student_id="A", homework_hours="N/A"),
        raw(student_id="B", homework_hours="25"),
        raw(student_id="C", maths_grade=""),
        raw(student_id="D", maths_grade="105"),
        raw(student_id="E"),
    ]
    clean, log = survey.clean_rows(rows)
    assert (log["missing_homework"], log["homework_outlier"],
            log["missing_grade"], log["grade_out_of_range"]) == (1, 1, 1, 1)
    assert [r["student_id"] for r in clean] == ["E"]


def test_bad_sleep_keeps_row_but_blanks_value():
    clean, _ = survey.clean_rows([raw(sleep_hours="75")])
    assert len(clean) == 1 and clean[0]["sleep_hours"] is None


def test_every_raw_row_is_accounted_for():
    """The most important cleaning test: nothing disappears without a reason."""
    rows = survey.load_raw(ROOT / "data" / "survey_raw.csv")
    clean, log = survey.clean_rows(rows)
    removed = sum(log[k] for k in ("duplicate", "missing_homework", "homework_outlier",
                                   "missing_grade", "grade_out_of_range"))
    assert log["raw_rows"] == len(rows) == len(clean) + removed


def test_cleaned_data_is_usable():
    rows = survey.load_raw(ROOT / "data" / "survey_raw.csv")
    clean, _ = survey.clean_rows(rows)
    assert len(clean) >= 30
    assert all(0 <= r["maths_grade"] <= 100 for r in clean)
    assert all(0 < r["homework_hours"] <= survey.MAX_HOMEWORK_HOURS for r in clean)
    assert all(r["class_group"] in ("5A", "5B", "5C") for r in clean)


def test_group_by_homework_counts_add_up():
    rows = [{"homework_hours": h, "maths_grade": g} for h, g in [(0.5, 40), (1.5, 60), (2.5, 70), (4, 90)]]
    groups = survey.group_by_homework(rows)
    assert [g["count"] for g in groups] == [1, 1, 1, 1]
    assert groups[3]["mean_grade"] == 90


def test_pearson_perfect_and_opposite():
    assert analytics.pearson([1, 2, 3, 4], [2, 4, 6, 8]) == pytest.approx(1.0)
    assert analytics.pearson([1, 2, 3, 4], [8, 6, 4, 2]) == pytest.approx(-1.0)


def test_pearson_matches_statistics_module():
    import statistics
    xs = [1, 2, 3, 4, 5, 6]
    ys = [2, 1, 4, 3, 7, 5]
    assert analytics.pearson(xs, ys) == pytest.approx(statistics.correlation(xs, ys))


def test_linear_fit():
    slope, intercept = analytics.linear_fit([0, 1, 2, 3], [1, 3, 5, 7])
    assert slope == pytest.approx(2) and intercept == pytest.approx(1)


def test_describe_correlation():
    assert survey.describe_correlation(0.85) == "strong positive relationship"
    assert survey.describe_correlation(-0.45) == "moderate negative relationship"
    assert survey.describe_correlation(0.05) == "no meaningful relationship"
