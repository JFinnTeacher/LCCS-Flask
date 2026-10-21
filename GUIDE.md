# Flask From the Ground Up: A Class Grades Site

You will build one small site in six short steps. Each step adds one idea. You type the code, run it, and see it work before moving on. No JavaScript is needed anywhere. HTML5 does the form work and Flask does the rest.

## The one picture to hold in your head

```
 BROWSER                                   FLASK (app.py)                  FILES
 -------                                   --------------                  -----
 types /grades          --- request --->   finds the @app.route("/grades")
                                           runs that function             reads grades.csv
 shows the page         <-- response ---   returns text (HTML)  <--------
```

Everything in this course is that loop:

1. The browser sends a **request** (an address, plus any form data).
2. Flask picks the **function** whose route matches the address.
3. The function **returns** something. That return value is the response, and the browser shows it.

A route is just a link between an address and a function. If you can say which function a given address runs, you can debug most student problems.

## Setup

1. Make a folder called `class-grades`.
2. In Thonny, install Flask once: Tools, Manage packages, search `flask`, Install.
3. In Thonny, create `app.py` and save it in `class-grades`. Open the same folder in VS Code for the HTML and CSS files.

> **Remember: restart the server after every change to `app.py`.**
>
> Flask does not see changes to `app.py` while it is running. If you add a route and keep the old server going, the new address gives **404 Not Found** even though your code is correct.
>
> - **Thonny:** press Stop, then Run.
> - **VS Code terminal:** close the terminal (or press Ctrl+C), open a new one, then start the server again:
>
>   ```
>   cd class-grades
>   python app.py
>   ```
>
> HTML and CSS files only need a browser refresh.

---

## Step 1: A route returns text

**Idea.** An address maps to a function. Whatever the function returns is what the browser gets.

Type this into `app.py`:

```python
from flask import Flask

app = Flask(__name__)


@app.route("/")
def home():
    return "Hello from Flask"


if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
```

Run it, then open `http://127.0.0.1:5000` in your browser.

- `Flask(__name__)` creates the app.
- `@app.route("/")` says: when someone asks for `/`, run the function underneath.
- `return` sends text back. That is the whole response.

**Try this.**
1. Change the text, press Stop and Run, refresh. Did it change?
2. Visit `http://127.0.0.1:5000/about`. What do you see, and why?
3. Add a second function with `@app.route("/about")` that returns `"About page"`.

**What this teaches you for students.** A 404 means "no route matches that address". Check the spelling and the slash first.

---

## Step 2: A route returns an HTML file

**Idea.** Writing HTML inside Python is awkward. Keep pages as real `.html` files in a `static` folder and let Flask hand them over.

Make this layout (the new files are `static/index.html` and `static/style.css`):

```
class-grades/
  app.py
  static/
    index.html
    style.css
```

Change `app.py`:

```python
from flask import Flask

app = Flask(__name__, static_folder="static", static_url_path="")


@app.route("/")
def home():
    return app.send_static_file("index.html")


if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
```

Now write `static/index.html` in VS Code. Start with the minimum:

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Class Grades</title>
  <link rel="stylesheet" href="/style.css">
</head>
<body>
  <h1>Class Grades</h1>
  <nav>
    <a href="/grades">All grades</a>
    <a href="/add">Add a grade</a>
  </nav>
</body>
</html>
```

And a little CSS in `static/style.css`, for example:

```css
body { font-family: Arial, sans-serif; max-width: 700px; margin: 20px auto; padding: 0 16px; }
nav a { margin-right: 12px; }
table { border-collapse: collapse; width: 100%; }
th, td { border: 1px solid #999; padding: 6px; text-align: left; }
th { background: #eee; }
label { display: block; margin: 10px 0 4px; }
```

- `static_folder="static"` is where the files live.
- `static_url_path=""` means a file in `static` is reached at the top level, so `static/style.css` is at `/style.css`.
- The link is `/style.css` with a leading slash. This matters later.

**Try this.**
1. Stop, Run, refresh. Is the page styled?
2. Open `http://127.0.0.1:5000/style.css` directly. You should see your CSS as text. Flask serves any file in `static` this way.
3. Click "All grades". You get a 404. Why? (No route yet. That is next.)

**What this teaches you for students.** "My CSS does not load" is nearly always a wrong path or a file outside `static`. Open the CSS address directly in the browser to test.

---

## Step 3: Read a CSV and show a table

**Idea.** A route function can run any Python before it returns. Here it reads a file and builds an HTML table.

Create `grades.csv` in the main folder, next to `app.py`:

```
Name,Subject,Grade
Aoife Murphy,Maths,82
Aoife Murphy,Irish,74
Aoife Murphy,Engineering,91
Conor Walsh,Maths,58
Conor Walsh,Irish,66
Conor Walsh,Engineering,77
Sinead Kelly,Maths,95
Sinead Kelly,Irish,88
Sinead Kelly,Engineering,69
Liam Byrne,Maths,45
Liam Byrne,Irish,52
Liam Byrne,Engineering,80
```

Replace `app.py` with:

```python
import csv
import html
from pathlib import Path

from flask import Flask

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
    rows = ""
    for r in read_grades():
        rows += (
            f"<tr><td>{html.escape(r['Name'])}</td>"
            f"<td>{html.escape(r['Subject'])}</td>"
            f"<td>{r['Grade']}</td></tr>"
        )
    table = f"<table><tr><th>Name</th><th>Subject</th><th>Grade</th></tr>{rows}</table>"
    return page("All grades", table)


if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
```

Go through it slowly:

- `csv.DictReader` turns each row into a dictionary, so `r['Name']` works.
- `Path(__file__).parent` finds the folder `app.py` is in, so the site works wherever you run it from.
- `page(...)` is a helper that wraps any content in the same HTML frame, so every page has the same menu.
- The loop builds one table row per student record, as a string.
- `html.escape` stops a name containing `<` or `&` from breaking the page. This is Flask's job here because Python is creating the HTML.

**Try this.**
1. Stop, Run, click "All grades".
2. Add a row to the CSV in Thonny or VS Code, refresh. It appears. The file is the database.
3. Put `<b>Test</b>` in a name in the CSV. Refresh. Then remove `html.escape` from the name and refresh again. What changes?

**What this teaches you for students.** If the data does not show, check three things in order: is the route being reached, is the file found, is the loop producing rows? Add `print(read_grades())` and look in Thonny's shell.

---

## Step 4: A URL that carries a value

**Idea.** A part of the address can be a variable. `/student/Aoife Murphy` runs one function and passes `Aoife Murphy` into it.

Add an import, make the names into links, and add a new route. Changes in `app.py`:

```python
from urllib.parse import quote
```

Replace the loop in `all_grades` so the name is a link:

```python
    for r in read_grades():
        link = f"<a href='/student/{quote(r['Name'])}'>{html.escape(r['Name'])}</a>"
        rows += (
            f"<tr><td>{link}</td>"
            f"<td>{html.escape(r['Subject'])}</td>"
            f"<td>{r['Grade']}</td></tr>"
        )
```

Add this new route above the `if __name__` line:

```python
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
```

- `<path:name>` captures the text after `/student/` and gives it to the function as `name`.
- `quote` turns spaces into `%20` so the address is valid.
- The list comprehension keeps only the rows for that student.
- `, 404` is the status code. The browser shows the page but knows nothing was found.

**Try this.**
1. Click a name in the table.
2. Type `/student/aoife murphy` by hand. Does lower case work?
3. Type `/student/Nobody`. Check the status code in the browser dev tools, Network tab.
4. Move the stylesheet link in `page()` to `href='style.css'` (no slash). Visit `/student/Aoife Murphy`. The styling breaks. Why? (The browser looked for `/student/style.css`.) Put the slash back.

**What this teaches you for students.** Relative links such as `style.css` break on any page that is inside a "folder" in the address. A leading slash fixes it.

---

## Step 5: A form that filters (GET)

**Idea.** A form with `method="get"` puts its values into the address, as `?subject=Maths`. The route reads them with `request.args`. No JavaScript.

Add this form to `static/index.html`, inside the body after the `nav`:

```html
  <h2>Filter by subject</h2>
  <form action="/grades" method="get">
    <label for="subject">Subject</label>
    <select id="subject" name="subject">
      <option value="">All subjects</option>
      <option>Maths</option>
      <option>Irish</option>
      <option>Engineering</option>
    </select>
    <button type="submit">Show</button>
  </form>
```

In `app.py`, change the first import line to `from flask import Flask, request`, then update `all_grades`:

```python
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
```

- The `name="subject"` on the select is what becomes `?subject=` in the address. The `id` is only for the label.
- `request.args.get("subject", "")` reads it, with an empty default.
- `continue` skips rows that do not match.

**Try this.**
1. Pick Maths and press Show. Look at the address bar.
2. Copy that address into a new tab. It works, because the filter lives in the address. That is why GET is right for filters.
3. Change `name="subject"` to `name="sub"` in the HTML. What happens, and why?

**What this teaches you for students.** If a form value never arrives, the `name` attribute is missing or misspelt. This is the most common form bug.

---

## Step 6: A form that saves (POST)

**Idea.** A form that changes data uses `method="post"`. The values travel in the body of the request, not the address. The route reads them with `request.form`, saves, then **redirects** so refreshing does not save twice.

Create `static/add.html`:

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Add a grade</title>
  <link rel="stylesheet" href="/style.css">
</head>
<body>
  <h1>Add a grade</h1>
  <nav><a href="/">Home</a> <a href="/grades">All grades</a></nav>
  <form action="/add" method="post">
    <label for="name">Student name</label>
    <input id="name" name="name" type="text" required>
    <label for="subject">Subject</label>
    <input id="subject" name="subject" type="text" required>
    <label for="grade">Grade (0 to 100)</label>
    <input id="grade" name="grade" type="number" min="0" max="100" required>
    <p><button type="submit">Save grade</button></p>
  </form>
</body>
</html>
```

In `app.py`, change the import to `from flask import Flask, redirect, request` and add this route above the `if __name__` line:

```python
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
```

- `methods=["GET", "POST"]` lets the same address show the form (GET) and receive it (POST).
- `required`, `type="number"`, `min` and `max` are HTML5 checks. They help the user but can be bypassed, so Python checks again.
- `"a"` opens the file for **appending**, so the old rows stay.
- `csv.writer` handles commas in names properly by adding quotes.
- `redirect("/grades")` tells the browser to go and ask for `/grades`. The user sees the new row, and a refresh only reloads the list.

**Try this.**
1. Add a grade. You land on the table with the new row at the bottom.
2. Add `Murphy, Aoife` as a name. Does it survive? Try writing the row by hand with an f-string instead of `csv.writer` and see what breaks.
3. In the browser dev tools remove `max="100"` and submit 150. The server still refuses it.
4. Change `method="post"` to `method="get"` in the form and look at the address after submitting. Why is that wrong for this form?

**What this teaches you for students.** "405 Method Not Allowed" means the form method and the route's `methods` list disagree. "Bad Request" means a field name is missing.

---

## What you now understand

| Idea | Where you saw it |
|---|---|
| Request, route, function, response | Steps 1 and 2 |
| Flask serving plain files | Step 2 |
| A function that reads data and builds HTML | Step 3 |
| A value inside the address | Step 4 |
| Form values in the address (GET) | Step 5 |
| Form values in the body (POST) and redirect | Step 6 |

That covers the Flask a student needs for most projects. Every other feature is a variation on one of these six.

## Where JavaScript fits (later, only if needed)

Everything above works without it. JavaScript only becomes useful when a page must change without reloading, such as live search or a chart. That is one more idea, `fetch`, and is worth learning after this is solid.

## If you get stuck

Reference copies of each step are in `step1` to `step6`. Open the one you are stuck on and compare it with your own `app.py`. Check that first before changing anything else.
