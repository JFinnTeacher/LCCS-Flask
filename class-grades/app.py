import csv
import html
from pathlib import Path

from flask import Flask

app = Flask(__name__, static_folder="static", static_url_path="")
CSV_FILE = Path(__file__).parent /"grades.csv"

def read_grades():
    with open(CSV_FILE, newline="") as f:
        return list(csv.DictReader(f))

def page(title, body):
    return(
        "<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'>" 
        f"<title>{title}</title><link rel='stylesheet' href='/style.css'></head>" 
        "<body><nav><a href='/'>Home</a> <a href='/grades'>All Grades</a>" 
        f"<a href='/add'>Add a Grade</a></nav><h1>{title}</h1>{body}</body></html>"
        )


@app.route("/")
def home():
    return app.send_static_file("index.html")

@app.route("/grades")
def all_grades():
    rows = ""
    for r in read_grades():
        rows += (
            f"<tr><td>{html.escape(r['Name'])}</td>" 
            f"<td>{html.escape(r['Subject'])}</td>" 
            f"<td>{r['Grade']}</td></tr>"
            )
    table = f"<table><tr><th>Name</th><th>Subject</th><th>Grade</th></tr>{rows}</table>"
    return page("All Grades",table)

if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)