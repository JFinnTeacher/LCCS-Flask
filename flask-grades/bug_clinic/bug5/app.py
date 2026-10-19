"""BUG 5. Student says: "Everything works until I add Murphy, Aoife. After that the whole list disappears."
Run:  python app.py   then open http://127.0.0.1:5000
Try adding  Jane  with 85,  then  Murphy, Aoife  with 72.
"""
import csv
import os

from flask import Flask, jsonify, redirect, request

app = Flask(__name__, static_folder="static", static_url_path="")
FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "grades.csv")


def load():
    if not os.path.exists(FILE):
        return []
    with open(FILE, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["grade"] = int(r["grade"])
    return rows


@app.route("/")
def home():
    return app.send_static_file("index.html")


@app.route("/api/grades")
def grades():
    return jsonify(load())


@app.route("/add", methods=["POST"])
def add():
    name = request.form["name"]
    grade = request.form["grade"]
    is_new = not os.path.exists(FILE)
    with open(FILE, "a", encoding="utf-8") as f:
        if is_new:
            f.write("name,grade\n")
        f.write(f"{name},{grade}\n")
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)
