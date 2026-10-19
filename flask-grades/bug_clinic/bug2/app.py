"""BUG 2. Student says: "The page loads fine, but when I press Save I get 'Method Not Allowed'."
Run:  python app.py   then open http://127.0.0.1:5000/add.html
"""
from flask import Flask, redirect, request

app = Flask(__name__, static_folder="static", static_url_path="")


@app.route("/add")
def add():
    if request.method == "POST":
        return "Saved grade " + request.form["grade"]
    return redirect("/add.html")


if __name__ == "__main__":
    app.run(debug=True)
