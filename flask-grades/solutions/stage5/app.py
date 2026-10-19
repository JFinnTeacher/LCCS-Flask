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
    """Add one row to the CSV, writing the header first if the file is new."""
    path = app.config["CSV_FILE"]
    is_new = not os.path.exists(path) or os.path.getsize(path) == 0
    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if is_new:
            writer.writerow(FIELDS)
        writer.writerow([name, subject, grade])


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
    """Return (list_of_errors, grade_as_int)."""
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


@app.route("/add", methods=["POST"])
def add():
    name = request.form.get("name", "").strip()
    subject = request.form.get("subject", "").strip()
    grade_text = request.form.get("grade", "")
    errors, grade = check_form(name, subject, grade_text)

    if errors:
        # Send the user back to the form with the message and what they typed
        query = urlencode({"status": "error", "message": " ".join(errors),
                           "name": name, "subject": subject, "grade": grade_text})
        return redirect("/add.html?" + query)

    append_grade(name, subject, grade)
    # Post/Redirect/Get: after saving we redirect to a GET page, so pressing refresh
    # cannot send the form again and save a duplicate.
    message = f"Saved {subject} grade of {grade} for {name}."
    return redirect("/add.html?" + urlencode({"status": "saved", "message": message}))


@app.route("/api/grades")
def api_grades():
    """All rows. Optional query string, e.g. /api/grades?subject=Maths&sort=grade"""
    subject = request.args.get("subject", "")
    sort_by = request.args.get("sort", "name")

    rows = [r for r in load_grades() if not subject or r["subject"] == subject]
    if sort_by == "grade":
        rows.sort(key=lambda r: r["grade"], reverse=True)
    else:
        rows.sort(key=lambda r: (r["name"].lower(), r["subject"].lower()))
    return jsonify(rows)


@app.route("/api/subjects")
def api_subjects():
    return jsonify(sorted({r["subject"] for r in load_grades()}))


@app.route("/api/students/<path:name>")
def api_student(name):
    rows = find_student(name)
    if not rows:
        return jsonify({"error": f"No grades found for {name}."}), 404
    average = round(sum(r["grade"] for r in rows) / len(rows), 1)
    return jsonify({"name": rows[0]["name"], "grades": rows, "average": average})


@app.route("/api/students")
def api_students():
    """Every distinct student name, used to fill the search box suggestions."""
    names = sorted({r["name"] for r in load_grades()}, key=str.lower)
    return jsonify(names)


@app.route("/api/summary")
def api_summary():
    """Class statistics as JSON.
    Query string: ?subject=Maths&pass_mark=40  (both optional)
    """
    subject = request.args.get("subject", "")
    pass_mark = request.args.get("pass_mark", default=40, type=int)

    rows = [r for r in load_grades() if not subject or r["subject"] == subject]
    grades = [r["grade"] for r in rows]

    # Average per subject (always across the rows we kept)
    by_subject = {}
    for r in rows:
        by_subject.setdefault(r["subject"], []).append(r["grade"])
    subject_stats = [
        {"subject": s, "average": round(sum(g) / len(g), 1), "count": len(g)}
        for s, g in sorted(by_subject.items())
    ]

    passed = sum(1 for g in grades if g >= pass_mark)
    return jsonify({
        "pass_mark": pass_mark,
        "count": len(grades),
        "average": round(sum(grades) / len(grades), 1) if grades else None,
        "highest": max(grades) if grades else None,
        "lowest": min(grades) if grades else None,
        "pass_rate": round(100 * passed / len(grades), 1) if grades else None,
        "subjects": subject_stats,
        "rows": rows,
    })


if __name__ == "__main__":
    app.run(debug=True)
