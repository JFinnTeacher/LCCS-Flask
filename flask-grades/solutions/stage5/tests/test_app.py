import pathlib
import sys
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import pytest

from app import app

STATIC = pathlib.Path(__file__).resolve().parent.parent / "static"
SAMPLE = "Name,Subject,Grade\nJane,Maths,85\nJane,English,70\nTom,Maths,30\n"


@pytest.fixture
def client(tmp_path):
    """A test client that uses a throwaway copy of the CSV, never the real one."""
    csv_copy = tmp_path / "grades.csv"
    csv_copy.write_text(SAMPLE, encoding="utf-8")
    app.config["CSV_FILE"] = str(csv_copy)
    app.config["TESTING"] = True
    return app.test_client()


# ---- Stage 1: routes, static pages and JSON ----
def test_home_page_is_served(client):
    r = client.get("/")
    assert r.status_code == 200
    assert b"Student Grades" in r.data


def test_student_route_serves_the_student_page(client):
    r = client.get("/student/Jane")
    assert r.status_code == 200
    assert b"student.js" in r.data


def test_pages_link_files_with_a_leading_slash():
    # /student/Jane is one folder deeper than /, so a plain "style.css" would not be found there
    for page in ("index.html", "student.html"):
        html = (STATIC / page).read_text(encoding="utf-8")
        assert 'href="/style.css"' in html
        assert 'src="/nav.js"' in html


def test_api_grades_lists_every_row(client):
    rows = client.get("/api/grades").get_json()
    assert len(rows) == 3
    assert {"name", "subject", "grade"} <= set(rows[0])
    assert isinstance(rows[0]["grade"], int)             # the CSV gives text, we convert it


def test_api_student_matches_ignoring_case(client):
    d = client.get("/api/students/jane").get_json()
    assert d["name"] == "Jane"
    assert {g["subject"] for g in d["grades"]} == {"Maths", "English"}


def test_names_containing_a_slash_are_still_routed(client):
    r = client.get("/api/students/<b>Jane</b>")
    assert r.status_code == 404 and "No grades found" in r.get_json()["error"]    # JSON, not an HTML error page
    assert client.get("/student/<b>Jane</b>").status_code == 200


def test_api_unknown_student_is_a_404_with_a_message(client):
    r = client.get("/api/students/Nobody")
    assert r.status_code == 404
    assert "No grades found" in r.get_json()["error"]


def test_missing_csv_means_no_grades(client, tmp_path):
    app.config["CSV_FILE"] = str(tmp_path / "does_not_exist.csv")
    assert client.get("/api/grades").get_json() == []


# ---- Stage 2: an HTML form that saves to the CSV ----
def read_csv():
    return open(app.config["CSV_FILE"], encoding="utf-8").read()


def location(response):
    parsed = urlparse(response.headers["Location"])
    return parsed.path, parse_qs(parsed.query)


def test_add_page_has_a_post_form_with_the_right_field_names(client):
    assert client.get("/add.html").status_code == 200
    html = (STATIC / "add.html").read_text(encoding="utf-8").lower()
    assert "<form" in html and 'method="post"' in html and 'action="/add"' in html
    for field in ("name", "subject", "grade"):
        assert f'name="{field}"' in html                 # Flask reads request.form by this name


def test_valid_submission_is_saved_and_redirects(client):
    r = client.post("/add", data={"name": "Ciara", "subject": "Art", "grade": "88"})
    assert r.status_code == 302
    path, query = location(r)
    assert path == "/add.html" and query["status"] == ["saved"]
    assert "Ciara,Art,88" in read_csv()


def test_redirect_target_is_a_normal_page(client):
    r = client.post("/add", data={"name": "Ciara", "subject": "Art", "grade": "88"})
    assert client.get(r.headers["Location"]).status_code == 200     # refreshing it is harmless


def test_grade_over_100_is_rejected_and_not_saved(client):
    r = client.post("/add", data={"name": "Ciara", "subject": "Art", "grade": "150"})
    path, query = location(r)
    assert query["status"] == ["error"]
    assert "between 0 and 100" in query["message"][0]
    assert "Ciara" not in read_csv()


@pytest.mark.parametrize("data", [
    {"name": "  ", "subject": "Art", "grade": "50"},
    {"name": "Ciara", "subject": "", "grade": "50"},
    {"name": "Ciara", "subject": "Art", "grade": "abc"},
    {"name": "Ciara", "subject": "Art", "grade": ""},
])
def test_bad_forms_are_rejected(client, data):
    r = client.post("/add", data=data)
    assert location(r)[1]["status"] == ["error"]
    assert len(read_csv().splitlines()) == 4             # header + the 3 sample rows, nothing added


def test_error_redirect_hands_back_what_was_typed(client):
    r = client.post("/add", data={"name": "Ciara", "subject": "Art", "grade": "150"})
    query = location(r)[1]
    assert query["name"] == ["Ciara"] and query["subject"] == ["Art"] and query["grade"] == ["150"]


def test_add_route_is_not_a_page_you_can_visit(client):
    assert client.get("/add").status_code != 200         # /add only accepts POST. The page is /add.html


def test_new_csv_gets_a_header_row(client, tmp_path):
    app.config["CSV_FILE"] = str(tmp_path / "fresh.csv")
    client.post("/add", data={"name": "Ciara", "subject": "Art", "grade": "88"})
    assert read_csv().splitlines() == ["Name,Subject,Grade", "Ciara,Art,88"]


def test_a_comma_in_a_name_is_kept_safe(client):
    client.post("/add", data={"name": "Murphy, Aoife", "subject": "Art", "grade": "72"})
    names = [r["name"] for r in client.get("/api/grades").get_json()]
    assert "Murphy, Aoife" in names                      # csv.writer put quotes around it


# ---- Stage 3: reading the CSV, filters and sorting ----
def test_grades_page_has_a_get_form():
    html = (STATIC / "grades.html").read_text(encoding="utf-8").lower()
    assert 'method="get"' in html
    assert 'name="subject"' in html and 'name="sort"' in html


def test_grades_can_be_filtered_by_subject(client):
    rows = client.get("/api/grades?subject=Maths").get_json()
    assert {r["name"] for r in rows} == {"Jane", "Tom"}
    assert all(r["subject"] == "Maths" for r in rows)


def test_grades_can_be_sorted_by_grade_highest_first(client):
    rows = client.get("/api/grades?sort=grade").get_json()
    assert [r["grade"] for r in rows] == [85, 70, 30]


def test_default_order_is_name_then_subject(client):
    rows = client.get("/api/grades").get_json()
    assert [(r["name"], r["subject"]) for r in rows] == [("Jane", "English"), ("Jane", "Maths"), ("Tom", "Maths")]


def test_filter_with_no_matches_gives_an_empty_list(client):
    assert client.get("/api/grades?subject=Nothing").get_json() == []


def test_subjects_are_distinct_and_sorted(client):
    assert client.get("/api/subjects").get_json() == ["English", "Maths"]


def test_student_api_includes_the_average(client):
    d = client.get("/api/students/jane").get_json()
    assert d["average"] == 77.5


# ---- Stage 4: JSON routes, fetch and a chart ----
def test_search_page_is_served_and_has_a_datalist(client):
    assert client.get("/search.html").status_code == 200
    assert "<datalist" in (STATIC / "search.html").read_text(encoding="utf-8")


def test_api_students_returns_sorted_unique_names(client):
    assert client.get("/api/students").get_json() == ["Jane", "Tom"]


def test_search_script_never_uses_innerhtml():
    js = (STATIC / "search.js").read_text(encoding="utf-8")
    assert "textContent" in js
    assert "innerHTML" not in js                          # typed text must never be run as HTML


def test_plotly_version_is_pinned():
    html = (STATIC / "search.html").read_text(encoding="utf-8")
    assert "plotly-latest" not in html and "plotly-2." in html


# ---- Stage 5: the dashboard ----
def test_dashboard_page_is_served(client):
    assert client.get("/dashboard.html").status_code == 200


def test_summary_statistics(client):
    d = client.get("/api/summary").get_json()
    assert d["count"] == 3
    assert d["average"] == 61.7
    assert d["highest"] == 85 and d["lowest"] == 30
    assert d["pass_rate"] == 66.7              # 85 and 70 pass at the default mark of 40


def test_summary_respects_subject_and_pass_mark(client):
    d = client.get("/api/summary?subject=Maths&pass_mark=80").get_json()
    assert d["count"] == 2
    assert d["pass_rate"] == 50.0
    assert [s["subject"] for s in d["subjects"]] == ["Maths"]


def test_summary_with_no_matching_rows(client):
    d = client.get("/api/summary?subject=Nothing").get_json()
    assert d["count"] == 0 and d["average"] is None


def test_every_page_in_the_menu_exists(client):
    import re
    nav = (STATIC / "nav.js").read_text(encoding="utf-8")
    pages = re.findall(r'\["([a-z]+\.html)"', nav)
    assert len(pages) == 5
    for page in pages:
        assert client.get("/" + page).status_code == 200, page
