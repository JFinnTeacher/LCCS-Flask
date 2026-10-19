# STAGE 2: An HTML form that saves to the CSV
# Goal: static/add.html holds a form. It POSTs to /add, Flask validates and saves, then redirects back.

import csv
import os
from urllib.parse import urlencode

from flask import Flask, jsonify, redirect, request

# static_url_path="" serves everything in /static from the site root:
# static/index.html is at /index.html and static/style.css is at /style.css
app = Flask(__name__, static_folder="static", static_url_path="")
app.config["CSV_FILE"] = os.path.join(app.root_path, "grades.csv")

FIELDS = ["Name", "Subject", "Grade"]


def append_grade(name, subject, grade):
    """Add one row to the CSV."""
    # TODO 1: open app.config["CSV_FILE"] in append mode ("a"), with newline="" and encoding="utf-8"
    # TODO 2: create a csv.writer and call writerow([name, subject, grade])
    #         (never build the line yourself with an f-string, see why in bug_clinic/bug5)
    # STRETCH: if the file does not exist yet (or is empty), write FIELDS as a header row first.
    pass


def load_grades():
    """Read the CSV and return a list of dictionaries, one per row."""
    path = app.config["CSV_FILE"]
    if not os.path.exists(path):
        return []
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            rows.append({
                "name": row["Name"],
                "subject": row["Subject"],
                "grade": int(row["Grade"]),
            })
    return rows


def check_form(name, subject, grade_text):
    """Return (list_of_errors, grade_as_int). Provided for you. Read it carefully."""
    errors = []
    grade = None
    if not name:
        errors.append("Name is required.")
    if not subject:
        errors.append("Subject is required.")
    try:
        grade = int(grade_text)
    except (TypeError, ValueError):
        errors.append("Grade must be a whole number.")
    else:
        if not 0 <= grade <= 100:
            errors.append("Grade must be between 0 and 100.")
    return errors, grade


def find_student(name):
    """All rows for one student. Lower case on both sides so "jane" matches "Jane"."""
    return [r for r in load_grades() if r["name"].lower() == name.lower()]


@app.route("/")
def home():
    return app.send_static_file("index.html")


@app.route("/student/<path:name>")
def student_page(name):
    # <path:name> accepts any text, even one containing a "/". A plain <name> stops at the first slash.
    # The page does not need the name: student.js reads it from the address and asks the API for the data.
    return app.send_static_file("student.html")


# TODO 3: a route for "/add" that accepts POST only (methods=["POST"]), called add().
#   a) read name, subject and grade from request.form (use .get(...) and .strip() on the text).
#      The names must match the name="..." attributes in add.html.
#   b) errors, grade = check_form(name, subject, grade_text)
#   c) if there are errors, redirect back to the form with the details in the address:
#        query = urlencode({"status": "error", "message": " ".join(errors), "name": name, "subject": subject, "grade": grade_text})
#        return redirect("/add.html?" + query)
#   d) otherwise call append_grade(...) and redirect to
#        "/add.html?" + urlencode({"status": "saved", "message": f"Saved {subject} grade of {grade} for {name}."})
#   Why redirect after saving? Try refreshing the page after a save without it, and see what happens.
@app.route("/add", methods=["POST"])
def add():
    return "not written yet", 501


@app.route("/api/grades")
def api_grades():
    return jsonify(load_grades())


@app.route("/api/students/<path:name>")
def api_student(name):
    rows = find_student(name)
    if not rows:
        return jsonify({"error": f"No grades found for {name}."}), 404
    return jsonify({"name": rows[0]["name"], "grades": rows})


if __name__ == "__main__":
    app.run(debug=True)
