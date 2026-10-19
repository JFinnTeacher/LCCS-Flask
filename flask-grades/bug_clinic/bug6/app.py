"""BUG 6. Student says: "My list of students never appears. The browser console says
Uncaught (in promise) SyntaxError: Unexpected token '<'. I do not even have a < in my data."
Run:  python app.py   then open http://127.0.0.1:5000
"""
from flask import Flask, jsonify

app = Flask(__name__, static_folder="static", static_url_path="")


@app.route("/")
def home():
    return app.send_static_file("index.html")


@app.route("/api/student")
def students():
    return jsonify(["Jane", "Tom", "Laura"])


if __name__ == "__main__":
    app.run(debug=True)
