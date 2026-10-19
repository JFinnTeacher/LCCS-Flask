"""BUG 8. Student says: "My /api/grades page shows 'Internal Server Error'. The terminal mentions JSON."
Run:  python app.py   then open http://127.0.0.1:5000/api/grades
"""
import csv
import os

from flask import Flask, jsonify

app = Flask(__name__)
FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "grades.csv")

with open(FILE, "w", encoding="utf-8") as f:       # make a small sample file
    f.write("name,grade\nJane,85\nTom,41\n")


@app.route("/api/grades")
def grades():
    with open(FILE, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return jsonify(reader)


if __name__ == "__main__":
    app.run(debug=True)
