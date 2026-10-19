"""BUG 1. Student says: "I type my name, press Join and get a 'Bad Request' error page."
Run:  python app.py   then open http://127.0.0.1:5000
"""
from flask import Flask, request

app = Flask(__name__, static_folder="static", static_url_path="")


@app.route("/")
def home():
    return app.send_static_file("index.html")


@app.route("/join", methods=["POST"])
def join():
    name = request.form["name"]
    return f"Welcome, {name}!"


if __name__ == "__main__":
    app.run(debug=True)
