import os

from flask import Flask, jsonify, request

import analytics
import store
import survey

# static_url_path="" serves files in /static from the site root, so
# static/index.html is available at /index.html
app = Flask(__name__, static_folder="static", static_url_path="")
app.config["DATA_FILE"] = os.path.join(app.root_path, "data", "gradebook.json")


def error(message, status):
    return jsonify({"error": message}), status


@app.route("/")
def home():
    return app.send_static_file("index.html")


@app.route("/api/options")
def options():
    """The distinct names that exist so far. The page uses these for drop-downs."""
    records = store.load(app.config["DATA_FILE"])
    return jsonify({
        "students": sorted({r["student"] for r in records}),
        "subjects": sorted({r["subject"] for r in records}),
        "class_groups": sorted({r["class_group"] for r in records}),
    })


@app.route("/api/grades")
def list_grades():
    """Optional filters: /api/grades?student=Jane&subject=Maths&class_group=5A"""
    records = store.load(app.config["DATA_FILE"])
    for key in ("student", "subject", "class_group"):
        wanted = request.args.get(key)
        if wanted:
            records = [r for r in records if r[key] == wanted]
    records.sort(key=lambda r: (r["student"], r["subject"]))
    return jsonify(records)


@app.route("/api/grades", methods=["POST"])
def add_grade():
    data = request.get_json(silent=True) or {}
    student = str(data.get("student", "")).strip()
    class_group = str(data.get("class_group", "")).strip()
    subject = str(data.get("subject", "")).strip()
    if not student or not class_group or not subject:
        return error("Student, class group and subject are all required.", 400)
    try:
        grade = int(data.get("grade"))
    except (TypeError, ValueError):
        return error("Grade must be a whole number.", 400)
    if not 0 <= grade <= 100:
        return error("Grade must be between 0 and 100.", 400)

    with store.LOCK:                                   # load, change, save as one unit
        records = store.load(app.config["DATA_FILE"])
        for r in records:
            if (r["student"], r["class_group"], r["subject"]) == (student, class_group, subject):
                return error("That student already has a grade for that subject.", 409)
        record = {"id": store.next_id(records), "student": student,
                  "class_group": class_group, "subject": subject, "grade": grade}
        records.append(record)
        store.save(app.config["DATA_FILE"], records)
    return jsonify(record), 201



@app.route("/api/grades/<int:grade_id>", methods=["PUT"])
def update_grade(grade_id):
    data = request.get_json(silent=True) or {}
    try:
        grade = int(data.get("grade"))
    except (TypeError, ValueError):
        return error("Grade must be a whole number.", 400)
    if not 0 <= grade <= 100:
        return error("Grade must be between 0 and 100.", 400)

    with store.LOCK:
        records = store.load(app.config["DATA_FILE"])
        record = next((r for r in records if r["id"] == grade_id), None)
        if record is None:
            return error("No such grade.", 404)
        record["grade"] = grade
        store.save(app.config["DATA_FILE"], records)
    return jsonify(record)


@app.route("/api/grades/<int:grade_id>", methods=["DELETE"])
def delete_grade(grade_id):
    with store.LOCK:
        records = store.load(app.config["DATA_FILE"])
        kept = [r for r in records if r["id"] != grade_id]
        if len(kept) == len(records):
            return error("No such grade.", 404)
        store.save(app.config["DATA_FILE"], kept)
    return "", 204


@app.route("/api/analytics")
def api_analytics():
    """Statistics for all grades, or one subject: /api/analytics?subject=Maths
    The numbers are worked out by OUR functions in analytics.py, not by a library.
    """
    subject = request.args.get("subject")
    records = store.load(app.config["DATA_FILE"])
    chosen = [r["grade"] for r in records if not subject or r["subject"] == subject]
    result = analytics.describe(chosen)

    # Average per subject, always for every subject, so the page can compare them
    per_subject = []
    for name in sorted({r["subject"] for r in records}):
        g = [r["grade"] for r in records if r["subject"] == name]
        per_subject.append({"subject": name, "mean": round(analytics.mean(g), 1),
                            "median": analytics.median(g), "count": len(g)})
    result["by_subject"] = per_subject
    return jsonify(result)


@app.route("/api/survey")
def api_survey():
    """Clean the raw survey and test: do students who do more homework get higher grades?"""
    raw = survey.load_raw(os.path.join(app.root_path, "data", "survey_raw.csv"))
    rows, log = survey.clean_rows(raw)
    xs = [r["homework_hours"] for r in rows]
    ys = [r["maths_grade"] for r in rows]

    if len(rows) < 3:
        return error("Not enough clean data to analyse.", 422)

    r = analytics.pearson(xs, ys)
    slope, intercept = analytics.linear_fit(xs, ys)
    return jsonify({
        "log": log,
        "points": rows,
        "groups": survey.group_by_homework(rows),
        "summary": {
            "mean_grade": round(analytics.mean(ys), 1),
            "median_grade": analytics.median(ys),
            "mean_homework": round(analytics.mean(xs), 2),
        },
        "correlation": round(r, 2),
        "correlation_text": survey.describe_correlation(r),
        "trend": {"slope": round(slope, 2), "intercept": round(intercept, 1),
                  "x0": min(xs), "x1": max(xs)},
    })


if __name__ == "__main__":
    app.run(debug=True)


if __name__ == "__main__":
    app.run(debug=True)
