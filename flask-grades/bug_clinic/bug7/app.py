"""BUG 7. Student says: "It worked yesterday. Today I opened the parent folder in VS Code,
ran it from there and now I get FileNotFoundError. I did not change the code!"
Run from INSIDE this folder:   python app.py       then open http://127.0.0.1:5000/api/grades
Run from the folder ABOVE it:  python bug7/app.py
"""
import csv

from flask import Flask, jsonify

app = Flask(__name__)


@app.route("/api/grades")
def grades():
    with open("grades.csv", newline="") as f:
        rows = list(csv.reader(f))
    return jsonify(rows)


if __name__ == "__main__":
    app.run(debug=True)
