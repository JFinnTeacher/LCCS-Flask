import csv
import html
from pathlib import Path
from urllib.parse import quote

from flask import Flask, redirect, request

app = Flask(__name__, static_folder="static", static_url_path="")
CSV_FILE = Path(__file__).parent / "grades.csv"


def read_grades():
    with open(CSV_FILE, newline="") as f:
        return list(csv.DictReader(f))


def page(title, body):
    return (
        "<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'>"
        f"<title>{title}</title><link rel='stylesheet' href='/style.css'></head>"
        "<body><nav><a href='/'>Home</a> <a href='/grades'>All grades</a> "
        f"<a href='/add'>Add a grade</a></nav><h1>{title}</h1>{body}</body></html>"
    )


@app.route("/")
def home():
    return app.send_static_file("index.html")


@app.route("/grades")
def all_grades():
    subject = request.args.get("subject", "")
    rows = ""
    for r in read_grades():
        if subject and r["Subject"] != subject:
            continue
        link = f"<a href='/student/{quote(r['Name'])}'>{html.escape(r['Name'])}</a>"
        rows += (
            f"<tr><td>{link}</td>"
            f"<td>{html.escape(r['Subject'])}</td>"
            f"<td>{r['Grade']}</td></tr>"
        )
    table = f"<table><tr><th>Name</th><th>Subject</th><th>Grade</th></tr>{rows}</table>"
    title = "All grades" if not subject else f"{html.escape(subject)} grades"
    return page(title, table)


@app.route("/student/<path:name>")
def one_student(name):
    mine = [r for r in read_grades() if r["Name"].lower() == name.lower()]
    if not mine:
        return page("Not found", f"<p>No student called {html.escape(name)}.</p>"), 404
    rows = ""
    for r in mine:
        rows += f"<tr><td>{html.escape(r['Subject'])}</td><td>{r['Grade']}</td></tr>"
    table = f"<table><tr><th>Subject</th><th>Grade</th></tr>{rows}</table>"
    average = sum(int(r["Grade"]) for r in mine) / len(mine)
    return page(mine[0]["Name"], table + f"<p>Average: {average:.1f}</p>")


@app.route("/add", methods=["GET", "POST"])
def add():
    if request.method == "GET":
        return app.send_static_file("add.html")

    name = request.form.get("name", "").strip()
    subject = request.form.get("subject", "").strip()
    grade = request.form.get("grade", "")
    if not name or not subject or not grade.isdigit() or int(grade) > 100:
        return page("Problem", "<p>Please check the form and try again.</p>"), 400

    with open(CSV_FILE, "a", newline="") as f:
        csv.writer(f).writerow([name, subject, int(grade)])
    return redirect("/grades")

if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
