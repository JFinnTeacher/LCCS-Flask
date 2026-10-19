import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import pytest

import store
from app import app

SAMPLE = "Name,Subject,Grade\nJane,Maths,85\nJane,English,70\nTom,Maths,30\n"


@pytest.fixture
def client(tmp_path):
    """A brand new throwaway data file for every test."""
    csv_file = tmp_path / "grades.csv"
    csv_file.write_text(SAMPLE, encoding="utf-8")
    app.config["DATA_FILE"] = str(tmp_path / "gradebook.json")
    app.config["TESTING"] = True
    store.seed_from_csv(str(csv_file), app.config["DATA_FILE"])
    return app.test_client()


def add(client, **overrides):
    body = {"student": "Ciara", "class_group": "5A", "subject": "Art", "grade": 88}
    body.update(overrides)
    return client.post("/api/grades", json=body)


# ---- Stage 6: a flat JSON file as the data store ----
def test_seed_writes_one_record_per_csv_row(client):
    records = store.load(app.config["DATA_FILE"])
    assert len(records) == 3
    assert [r["id"] for r in records] == [1, 2, 3]
    assert records[0] == {"id": 1, "student": "Jane", "class_group": "5A", "subject": "Maths", "grade": 85}


def test_missing_file_means_no_data(tmp_path):
    assert store.load(str(tmp_path / "nothing_here.json")) == []


def test_next_id():
    assert store.next_id([]) == 1
    assert store.next_id([{"id": 4}, {"id": 9}]) == 10


def test_options_lists_distinct_sorted_values(client):
    d = client.get("/api/options").get_json()
    assert d["students"] == ["Jane", "Tom"]
    assert d["subjects"] == ["English", "Maths"]
    assert d["class_groups"] == ["5A"]


def test_grades_are_sorted_by_student_then_subject(client):
    rows = client.get("/api/grades").get_json()
    assert [(r["student"], r["subject"]) for r in rows] == [
        ("Jane", "English"), ("Jane", "Maths"), ("Tom", "Maths")]


def test_grades_can_be_filtered(client):
    rows = client.get("/api/grades?subject=Maths").get_json()
    assert {r["student"] for r in rows} == {"Jane", "Tom"}
    rows = client.get("/api/grades?student=Jane&subject=Maths").get_json()
    assert len(rows) == 1 and rows[0]["grade"] == 85
    assert client.get("/api/grades?student=Nobody").get_json() == []


def test_add_grade_returns_the_new_record(client):
    r = add(client)
    assert r.status_code == 201
    body = r.get_json()
    assert body["id"] == 4 and body["student"] == "Ciara" and body["grade"] == 88


def test_added_grade_is_saved_to_the_file(client):
    add(client)
    on_disk = json.loads(pathlib.Path(app.config["DATA_FILE"]).read_text(encoding="utf-8"))
    assert len(on_disk) == 4 and on_disk[-1]["student"] == "Ciara"   # survives a restart


def test_duplicate_grade_is_rejected(client):
    r = add(client, student="Jane", subject="Maths")
    assert r.status_code == 409
    assert len(client.get("/api/grades").get_json()) == 3


def test_same_student_name_in_another_class_is_allowed(client):
    assert add(client, student="Jane", class_group="5B", subject="Maths").status_code == 201


@pytest.mark.parametrize("field", ["student", "class_group", "subject"])
def test_blank_text_fields_are_rejected(client, field):
    assert add(client, **{field: "   "}).status_code == 400


@pytest.mark.parametrize("bad", [-1, 101, "abc", None])
def test_bad_grade_values_are_rejected(client, bad):
    assert add(client, grade=bad).status_code == 400


def test_awkward_text_is_stored_as_plain_text(client):
    nasty = "O'Brien <script>alert(1)</script>"
    assert add(client, student=nasty).status_code == 201
    assert nasty in client.get("/api/options").get_json()["students"]
    json.loads(pathlib.Path(app.config["DATA_FILE"]).read_text(encoding="utf-8"))   # file still valid


# ---- Stage 7: update, delete and the page itself ----
def test_update_grade(client):
    gid = client.get("/api/grades").get_json()[0]["id"]
    r = client.put(f"/api/grades/{gid}", json={"grade": 99})
    assert r.status_code == 200 and r.get_json()["grade"] == 99
    assert client.get("/api/grades").get_json()[0]["grade"] == 99      # change was saved


def test_update_rejects_bad_value_and_unknown_id(client):
    gid = client.get("/api/grades").get_json()[0]["id"]
    assert client.put(f"/api/grades/{gid}", json={"grade": 500}).status_code == 400
    assert client.put("/api/grades/9999", json={"grade": 50}).status_code == 404


def test_delete_grade(client):
    gid = client.get("/api/grades").get_json()[0]["id"]
    assert client.delete(f"/api/grades/{gid}").status_code == 204
    assert len(client.get("/api/grades").get_json()) == 2
    assert client.delete(f"/api/grades/{gid}").status_code == 404


def test_delete_is_saved_to_the_file(client):
    client.delete("/api/grades/1")
    assert [r["id"] for r in store.load(app.config["DATA_FILE"])] == [2, 3]


def test_ids_are_not_reused_after_a_delete_in_the_middle(client):
    client.delete("/api/grades/1")
    new_id = add(client).get_json()["id"]
    assert new_id == 4


def test_front_page_is_served(client):
    r = client.get("/")
    assert r.status_code == 200 and b"Grade Book" in r.data
    assert client.get("/app.js").status_code == 200


# ---- Stage 8: analytics ----
def test_api_analytics_all_grades(client):
    d = client.get("/api/analytics").get_json()
    assert d["count"] == 3
    assert d["mean"] == 61.7 and d["median"] == 70
    assert d["minimum"] == 30 and d["maximum"] == 85


def test_api_analytics_one_subject(client):
    d = client.get("/api/analytics?subject=Maths").get_json()
    assert d["count"] == 2 and d["mean"] == 57.5


def test_api_analytics_agrees_with_python_statistics_module(client):
    import statistics
    d = client.get("/api/analytics").get_json()
    grades = [r["grade"] for r in store.load(app.config["DATA_FILE"])]
    assert d["mean"] == round(statistics.mean(grades), 1)
    assert d["median"] == statistics.median(grades)


def test_api_analytics_on_an_empty_file(client):
    store.save(app.config["DATA_FILE"], [])
    d = client.get("/api/analytics").get_json()
    assert d["count"] == 0 and d["by_subject"] == []


def test_analytics_page_is_served(client):
    assert client.get("/analytics.html").status_code == 200


# ---- Stage 9: survey cleaning and insights ----
def test_api_survey(client):
    d = client.get("/api/survey").get_json()
    assert d["log"]["raw_rows"] == 70
    assert d["log"]["clean_rows"] == len(d["points"]) >= 30
    assert d["correlation"] > 0.4                       # the data was built to show a link
    assert d["trend"]["slope"] > 0
    assert len(d["groups"]) == 4


def test_insights_page_is_served(client):
    assert client.get("/insights.html").status_code == 200
