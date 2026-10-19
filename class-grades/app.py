from flask import Flask

app = Flask(__name__, static_folder='static', static_url_path='')

@app.route('/')
@app.route("/about")

def home():
    return app.send_static_file('index.html')

if __name__ == '__main__':
    app.run(debug=True, use_reloader=False)