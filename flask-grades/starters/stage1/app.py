# STAGE 1: Routes, static pages and JSON
# Goal: serve the home page and a student page, and an API that returns the CSV data as JSON.
# Run the tests:  python -m pytest tests     (they fail until you finish the TODOs)
# Run the site:   python app.py              then open http://127.0.0.1:5000

import csv
import os

from flask import Flask, jsonify

# static_url_path="" serves everything in /static from the site root:
# static/index.html is at /index.html and static/style.css is at /style.css
app = Flask(__name__, static_folder="static", static_url_path="")
app.config["CSV_FILE"] = os.path.join(app.root_path, "grades.csv")


def load_grades():
    """Read the CSV and return a list of dictionaries, one per row.
    Each dictionary looks like {"name": "Jane", "subject": "Maths", "grade": 85}
    """
    # TODO 1: return [] if the CSV file does not exist (os.path.exists)
    # TODO 2: open app.config["CSV_FILE"] (newline="", encoding="utf-8") and loop over csv.DictReader(f)
    #         DictReader uses the header row, so row["Name"], row["Subject"], row["Grade"] work.
    # TODO 3: build one dictionary per row with lower case keys and the grade converted with int()
    return []


def find_student(name):
    """All rows for one student. Lower case on both sides so "jane" matches "Jane"."""
    return [r for r in load_grades() if r["name"].lower() == name.lower()]


# TODO 4: a route for "/" called home(). It should return the file static/index.html:
#         return app.send_static_file("index.html")
# (static_url_path="" above is why this file also works at /index.html)


# TODO 5: a route for "/student/<path:name>" called student_page(name). It returns static/student.html.
#         The page does not need the name: student.js reads it from the address bar.
#         Why <path:name> and not <name>? Try a name containing a slash, such as <b>Jane</b>.


# TODO 6: a route for "/api/grades" that returns every row as JSON:  return jsonify(load_grades())


# TODO 7: a route for "/api/students/<path:name>" called api_student(name).
#   - rows = find_student(name)
#   - no rows: return jsonify({"error": f"No grades found for {name}."}), 404
#   - otherwise: return jsonify({"name": rows[0]["name"], "grades": rows})
#   Open /api/students/Jane in the browser to see the JSON before you build the page that uses it.


if __name__ == "__main__":
    # TODO 8: start the development server with debug mode on:  app.run(debug=True)
    pass
