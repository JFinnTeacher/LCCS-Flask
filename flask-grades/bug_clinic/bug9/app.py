"""BUG 9. Student says: "I wrote home.html and it is right there next to app.py,
but Flask just says 'Not Found'. Is Flask broken?"
Run:  python app.py   then open http://127.0.0.1:5000
"""
from flask import Flask

app = Flask(__name__, static_folder="static", static_url_path="")


@app.route("/")
def home():
    return app.send_static_file("home.html")


if __name__ == "__main__":
    app.run(debug=True)
