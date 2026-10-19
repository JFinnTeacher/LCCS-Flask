import os

from flask import Flask, jsonify, request

import store

# static_url_path="" serves files in /static from the site root, so
# static/index.html is available at /index.html
app = Flask(__name__, static_folder="static", static_url_path="")
app.config["DATA_FILE"] = os.path.join(app.root_path, "data", "gradebook.json")


def error(message, status):
    return jsonify({"error": message}), status


@app.route("/")
def home():
    return app.send_static_file("index.html")


# TODO B1: GET /api/options  -> {"students": [...], "subjects": [...], "class_groups": [...]}
#   - records = store.load(app.config["DATA_FILE"])
#   - each list holds the DISTINCT values, sorted. A set comprehension removes duplicates:
#       sorted({r["student"] for r in records})
@app.route("/api/options")
def options():
    return jsonify({"students": [], "subjects": [], "class_groups": []})


# TODO B2: GET /api/grades with optional filters ?student=Jane&subject=Maths&class_group=5A
#   - load the records, then for each of the three keys: if request.args.get(key) has a value,
#     keep only the records where r[key] equals it (a list comprehension)
#   - sort by student then subject:  records.sort(key=lambda r: (r["student"], r["subject"]))
#   - return jsonify(records)
@app.route("/api/grades")
def list_grades():
    return jsonify([])


# TODO B3: POST /api/grades with JSON {"student", "class_group", "subject", "grade"}
#   - read the JSON with request.get_json(silent=True) or {}
#   - strip the three text values. Any of them empty: return error("...", 400)
#   - int(grade) inside try/except (TypeError, ValueError) -> 400. Outside 0 to 100 -> 400
#   - inside "with store.LOCK:" load the records, and if one already has the same student,
#     class_group and subject return error("...", 409)
#   - otherwise build a record with id store.next_id(records), append it, store.save(...)
#   - return jsonify(record), 201
@app.route("/api/grades", methods=["POST"])
def add_grade():
    return error("not written yet", 501)


if __name__ == "__main__":
    app.run(debug=True)
