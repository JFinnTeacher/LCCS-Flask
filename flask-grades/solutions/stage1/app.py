import csv
import os

from flask import Flask, jsonify

# static_url_path="" serves everything in /static from the site root:
# static/index.html is at /index.html and static/style.css is at /style.css
app = Flask(__name__, static_folder="static", static_url_path="")
app.config["CSV_FILE"] = os.path.join(app.root_path, "grades.csv")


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
