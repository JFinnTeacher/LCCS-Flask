"""BUG 3. Student says: "My home page looks great, but the student page has no styling at all.
Same style.css, same colours. The CSS file is definitely in the static folder."
Run:  python app.py   then open http://127.0.0.1:5000 and click the link to Jane.
"""
from flask import Flask

app = Flask(__name__, static_folder="static", static_url_path="")


@app.route("/")
def home():
    return app.send_static_file("index.html")


@app.route("/student/<name>")
def student(name):
    return app.send_static_file("student.html")


if __name__ == "__main__":
    app.run(debug=True)
