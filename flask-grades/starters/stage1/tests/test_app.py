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
