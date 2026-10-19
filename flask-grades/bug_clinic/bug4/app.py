"""BUG 4. Student says: "I add a student and it says Added, but the list is always empty."
Run:  python app.py   then open http://127.0.0.1:5000
"""
import json
import os

from flask import Flask, jsonify, redirect, request

app = Flask(__name__, static_folder="static", static_url_path="")
FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "students.json")


def load():
    if not os.path.exists(FILE):
        return []
    with open(FILE, encoding="utf-8") as f:
        return json.load(f)


def save(students):
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(students, f)


@app.route("/")
def home():
    return app.send_static_file("index.html")


@app.route("/api/students")
def students():
    return jsonify(load())


@app.route("/add", methods=["POST"])
def add():
    students = load()
    students.append(request.form["name"])
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)
