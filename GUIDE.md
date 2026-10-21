# Flask From the Ground Up: A Class Grades Site

You will build one small site in eight short steps. Each step adds one idea. You type the code, run it, and see it work before moving on. Steps 1 to 6 need no JavaScript: HTML5 does the form work and Flask does the rest. Steps 7 and 8 add a little JavaScript for the two jobs HTML5 cannot do: changing part of a page without reloading it, and reacting while the user types.

## The one picture to hold in your head

```
 BROWSER                                   FLASK (app.py)                  FILES
 -------                                   --------------                  -----
 types /grades          --- request --->   finds the @app.route("/grades")
                                           runs that function             reads grades.csv
                                           fills in a template            templates/grades.html
 shows the page         <-- response ---   returns the finished HTML
```

Everything in this course is that loop:

1. The browser sends a **request** (an address, plus any form data).
2. Flask picks the **function** whose route matches the address.
3. The function **returns** something. That return value is the response, and the browser shows it.

A route is just a link between an address and a function. If you can say which function a given address runs, you can debug most student problems.

## Setup

All the files for the site go in **one** folder, with two folders inside it:

```
class-grades/
  app.py            the Python (Flask) code
  grades.csv        the data
  templates/        HTML pages that Flask fills in
  static/           files sent exactly as they are: CSS and JavaScript
```

1. Make a folder called `class-grades`. Inside it, make two folders called `templates` and `static`. The names must be exactly these, all lower case, with the `s` on the end. Flask looks for these names and no others.
2. In Thonny, install Flask once: Tools, Manage packages, search `flask`, Install. (`csv` and `pathlib` come with Python.)
3. In Thonny, create `app.py` and save it in `class-grades`. Open the same folder in VS Code for the HTML, CSS and JavaScript files.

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
> Files in `templates` and `static` only need a browser refresh. If a CSS or JavaScript change does not show, press Ctrl+F5 to stop the browser using its old copy.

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

## Step 2: A route returns a template

**Idea.** Writing HTML inside Python is awkward. Keep each page as a real `.html` file in `templates`, and keep CSS in `static`. `render_template` finds the page, fills in anything inside `{{ }}`, and returns the finished HTML.

The new files are `templates/index.html` and `static/style.css`:

```
class-grades/
  app.py
  templates/
    index.html
  static/
    style.css
```

Change `app.py`:

```python
from flask import Flask, render_template

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
```

Now write `templates/index.html` in VS Code:

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Class Grades</title>
  <link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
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

- `render_template("index.html")` looks in the `templates` folder. You give the file name only, not the folder.
- Anything in `static` is served at `/static/...`, so `static/style.css` is at `/static/style.css`.
- `{{ url_for('static', filename='style.css') }}` asks Flask to write that address for you. Flask replaces it with `/static/style.css` before the page leaves the server.

**Try this.**
1. Stop, Run, refresh. Is the page styled?
2. Right-click the page and choose View page source. Look at the stylesheet link. The `{{ }}` is gone, because Flask filled it in. The browser never sees template code.
3. Open `http://127.0.0.1:5000/static/style.css` directly. You should see your CSS as text.
4. Click "All grades". You get a 404. Why? (No route yet. That is next.)

**What this teaches you for students.** "TemplateNotFound" means the page is not in a folder called exactly `templates`, or the file name is misspelt. "My CSS does not load" usually means the file is not in `static`. Test it by opening the CSS address directly.

---

## Step 3: Read a CSV and show a table

**Idea.** A route function can run any Python before it returns. Here it reads a file and passes the rows to a template. A `{% for %}` loop in the template builds one table row per record.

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

Every page will need the same head, stylesheet and menu. Rather than copy them into each file, put them once in `templates/base.html`:

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>{{ title }}</title>
  <link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
</head>
<body>
  <nav>
    <a href="/">Home</a>
    <a href="/grades">All grades</a>
    <a href="/add">Add a grade</a>
  </nav>
  <h1>{{ title }}</h1>
  {% block content %}{% endblock %}
</body>
</html>
```

Replace `templates/index.html` with a page that uses that frame:

```html
{% extends "base.html" %}
{% block content %}
<p>Use the menu to see or add grades.</p>
{% endblock %}
```

Create `templates/grades.html`:

```html
{% extends "base.html" %}
{% block content %}
<table>
  <tr><th>Name</th><th>Subject</th><th>Grade</th></tr>
  {% for r in grades %}
  <tr>
    <td>{{ r.Name }}</td>
    <td>{{ r.Subject }}</td>
    <td>{{ r.Grade }}</td>
  </tr>
  {% endfor %}
</table>
{% endblock %}
```

Replace `app.py` with:

```python
import csv
from pathlib import Path

from flask import Flask, render_template

app = Flask(__name__)
CSV_FILE = Path(__file__).parent / "grades.csv"


def read_grades():
    with open(CSV_FILE, newline="") as f:
        return list(csv.DictReader(f))


@app.route("/")
def home():
    return render_template("index.html", title="Class Grades")


@app.route("/grades")
def all_grades():
    return render_template("grades.html", title="All grades", grades=read_grades())


if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
```

Go through it slowly:

- `csv.DictReader` turns each row into a dictionary. The first line of the CSV gives the keys, so it is not shown as a row.
- `Path(__file__).parent` finds the folder `app.py` is in, so the site works wherever you run it from.
- `render_template("grades.html", title=..., grades=...)` hands Python values to the template. Inside the template they are called `title` and `grades`.
- `{% for r in grades %}` ... `{% endfor %}` repeats the row for every record. `{% %}` runs a command. `{{ }}` prints a value.
- `r.Name` reads the `Name` key from the dictionary. `r["Name"]` also works.
- `{% extends "base.html" %}` takes the frame from `base.html` and puts this page's `{% block content %}` where the frame has its empty block.
- Flask **escapes** everything printed with `{{ }}`. A name containing `<` or `&` shows as text and cannot break the page.

**Try this.**
1. Stop, Run, click "All grades".
2. Add a row to the CSV in Thonny or VS Code, refresh. It appears. The file is the database.
3. Put `<b>Test</b>` in a name in the CSV. Refresh. Then change `{{ r.Name }}` to `{{ r.Name|safe }}` and refresh again. What changes? Change it back.
4. In `grades.html`, misspell `grades` in the `for` line. Refresh. The table is empty but there is no error. Why?

**What this teaches you for students.** If the data does not show, check three things in order: is the route being reached, is the file found, does the name in the template match the name passed to `render_template`? Add `print(read_grades())` and look in Thonny's shell.

---

## Step 4: A URL that carries a value

**Idea.** A part of the address can be a variable. `/student/Aoife Murphy` runs one function and passes `Aoife Murphy` into it.

In `templates/grades.html`, make the name into a link:

```html
    <td><a href="/student/{{ r.Name|urlencode }}">{{ r.Name }}</a></td>
```

Create `templates/student.html`:

```html
{% extends "base.html" %}
{% block content %}
<table>
  <tr><th>Subject</th><th>Grade</th></tr>
  {% for r in grades %}
  <tr><td>{{ r.Subject }}</td><td>{{ r.Grade }}</td></tr>
  {% endfor %}
</table>
<p>Average: {{ average }}</p>
{% endblock %}
```

Create `templates/message.html`. Any page that only needs to show one sentence can use it:

```html
{% extends "base.html" %}
{% block content %}
<p>{{ text }}</p>
{% endblock %}
```

Add this new route to `app.py`, above the `if __name__` line:

```python
@app.route("/student/<path:name>")
def one_student(name):
    mine = [r for r in read_grades() if r["Name"].lower() == name.lower()]
    if not mine:
        return render_template("message.html", title="Not found", text=f"No student called {name}."), 404
    average = round(sum(int(r["Grade"]) for r in mine) / len(mine), 1)
    return render_template("student.html", title=mine[0]["Name"], grades=mine, average=average)
```

- `<path:name>` captures the text after `/student/` and gives it to the function as `name`.
- `|urlencode` turns spaces into `%20` so the address is valid.
- The list comprehension keeps only the rows for that student.
- `, 404` is the status code. The browser shows the page but knows nothing was found.

**Try this.**
1. Click a name in the table.
2. Type `/student/aoife murphy` by hand. Does lower case work?
3. Type `/student/Nobody`. Check the status code in the browser dev tools, Network tab.
4. In `base.html`, replace the `url_for(...)` stylesheet link with `href="static/style.css"` (no leading slash). Visit `/student/Aoife Murphy`. The styling breaks. Why? (The browser looked for `/student/static/style.css`.) Put `url_for` back.

**What this teaches you for students.** Relative links such as `static/style.css` break on any page that is inside a "folder" in the address. `url_for` always writes the full address with a leading slash, so it works on every page.

---

## Step 5: A form that filters (GET)

**Idea.** A form with `method="get"` puts its values into the address, as `?subject=Maths`. The route reads them with `request.args`. No JavaScript.

Add this form to `templates/index.html`, after the paragraph and before `{% endblock %}`:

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

In `app.py`, change the import line to `from flask import Flask, render_template, request`, then update `all_grades`:

```python
@app.route("/grades")
def all_grades():
    subject = request.args.get("subject", "")
    grades = read_grades()
    if subject:
        grades = [r for r in grades if r["Subject"] == subject]
    title = f"{subject} grades" if subject else "All grades"
    return render_template("grades.html", title=title, grades=grades)
```

- The `name="subject"` on the select is what becomes `?subject=` in the address. The `id` is only for the label.
- `request.args.get("subject", "")` reads it, with an empty default.
- The list comprehension keeps only the matching rows. The template does not change at all.

**Try this.**
1. Pick Maths and press Show. Look at the address bar.
2. Copy that address into a new tab. It works, because the filter lives in the address. That is why GET is right for filters.
3. Change `name="subject"` to `name="sub"` in the HTML. What happens, and why?

**What this teaches you for students.** If a form value never arrives, the `name` attribute is missing or misspelt. This is the most common form bug.

---

## Step 6: A form that saves (POST)

**Idea.** A form that changes data uses `method="post"`. The values travel in the body of the request, not the address. The route reads them with `request.form`, saves, then **redirects** so refreshing does not save twice.

Create `templates/add.html`:

```html
{% extends "base.html" %}
{% block content %}
<form action="/add" method="post">
  <label for="name">Student name</label>
  <input id="name" name="name" type="text" required>
  <label for="subject">Subject</label>
  <input id="subject" name="subject" type="text" required>
  <label for="grade">Grade (0 to 100)</label>
  <input id="grade" name="grade" type="number" min="0" max="100" required>
  <p><button type="submit">Save grade</button></p>
</form>
{% endblock %}
```

In `app.py`, change the import to `from flask import Flask, redirect, render_template, request` and add this route above the `if __name__` line:

```python
@app.route("/add", methods=["GET", "POST"])
def add():
    if request.method == "GET":
        return render_template("add.html", title="Add a grade")

    name = request.form.get("name", "").strip()
    subject = request.form.get("subject", "").strip()
    grade = request.form.get("grade", "")
    if not name or not subject or not grade.isdigit() or int(grade) > 100:
        return render_template("message.html", title="Problem", text="Please check the form and try again."), 400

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

## Where HTML5 stops

Steps 1 to 6 work with no JavaScript, and for most pages that is the right choice. HTML5 cannot do two jobs, though:

| You want | HTML5 alone | Why JavaScript is needed |
|---|---|---|
| Save a form and see the table update **on the same page** | Every form submit loads a whole new page | Only JavaScript can send a request in the background and change one part of the page |
| Filter rows **while the user types** | A form only does something when it is submitted | Only JavaScript can run code on every key press |

Steps 7 and 8 cover these two jobs and nothing else. The JavaScript goes in `static/script.js`, because the browser runs it exactly as written. Flask does not fill anything in.

---

## Step 7: Save without reloading (AJAX and JSON)

**Idea.** JavaScript in the page sends the form to Flask in the background. This is called **AJAX**. Flask replies with **JSON** (plain data) instead of a page. JavaScript then rebuilds the table, and the page never reloads.

```
 BROWSER (script.js)                        FLASK (app.py)
 -------------------                        --------------
 form submitted, page stays  --- fetch --->  /submit appends to grades.csv
 rebuilds the table body     <-- JSON  ----  returns {"message": ..., "data": [...]}
```

Compare this with Step 6. There, the server built the HTML and the browser loaded a new page. Here, the server sends only data and the browser builds the new rows itself.

The new files are `templates/live.html` and `static/script.js`:

```
class-grades/
  app.py
  grades.csv
  templates/
    base.html  index.html  grades.html  student.html  message.html  add.html  live.html
  static/
    style.css  script.js
```

In `app.py`, change the import to `from flask import Flask, jsonify, redirect, render_template, request` and add two routes above the `if __name__` line:

```python
@app.route("/live")
def live():
    return render_template("live.html", title="Add without reloading", grades=read_grades())


@app.route("/submit", methods=["POST"])
def submit():
    name = request.form.get("name", "").strip()
    subject = request.form.get("subject", "").strip()
    grade = request.form.get("grade", "")
    if not name or not subject or not grade.isdigit() or int(grade) > 100:
        return jsonify({"message": "Please check the form and try again."}), 400

    with open(CSV_FILE, "a", newline="") as f:
        csv.writer(f).writerow([name, subject, int(grade)])
    return jsonify({"message": f"Saved a grade for {name}", "data": read_grades()})
```

- `/live` shows the page. Jinja fills the table the first time, exactly as in Step 3.
- `/submit` does the same checks and the same append as Step 6. Only the reply is different: `jsonify` sends data, not a page or a redirect.
- `jsonify` turns a Python dictionary into JSON. The list of dictionaries from `read_grades()` becomes a list of objects that JavaScript can read directly.

Add a link to the new page in the `nav` of `templates/base.html`:

```html
    <a href="/live">Add without reloading</a>
```

Create `templates/live.html`. The form is the same as `add.html`, with two differences: it has an `id`, and no `action` or `method`, because JavaScript sends it. The table body has an `id` so JavaScript can find it:

```html
{% extends "base.html" %}
{% block content %}
<form id="gradeForm">
  <label for="name">Student name</label>
  <input id="name" name="name" type="text" required>
  <label for="subject">Subject</label>
  <input id="subject" name="subject" type="text" required>
  <label for="grade">Grade (0 to 100)</label>
  <input id="grade" name="grade" type="number" min="0" max="100" required>
  <p><button type="submit">Save grade</button></p>
</form>
<p id="message"></p>
<table>
  <thead>
    <tr><th>Name</th><th>Subject</th><th>Grade</th></tr>
  </thead>
  <tbody id="rows">
    {% for r in grades %}
    <tr><td>{{ r.Name }}</td><td>{{ r.Subject }}</td><td>{{ r.Grade }}</td></tr>
    {% endfor %}
  </tbody>
</table>
<!-- Link to the external JavaScript file -->
<script src="{{ url_for('static', filename='script.js') }}"></script>
{% endblock %}
```

Create `static/script.js`:

```javascript
const form = document.getElementById("gradeForm");
const message = document.getElementById("message");
const rows = document.getElementById("rows");

// Rebuild the table body from a list of grades sent by Flask
function showGrades(grades) {
  rows.innerHTML = "";
  for (const g of grades) {
    const tr = document.createElement("tr");
    for (const value of [g.Name, g.Subject, g.Grade]) {
      const td = document.createElement("td");
      td.textContent = value;
      tr.appendChild(td);
    }
    rows.appendChild(tr);
  }
}

// Send the form in the background instead of loading a new page
form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const response = await fetch("/submit", { method: "POST", body: new FormData(form) });
  const result = await response.json();
  message.textContent = result.message;
  if (response.ok) {
    showGrades(result.data);
    form.reset();
    document.getElementById("name").focus();
  }
});
```

Go through it slowly:

- The `<script>` tag comes after the form and table, so they exist before the script looks for them.
- `event.preventDefault()` stops the normal HTML5 submit, which would load a new page. The HTML5 checks (`required`, `min`, `max`) still run first.
- `new FormData(form)` collects every input by its `name`, just as a normal submit does. That is why Flask's `request.form` works unchanged.
- `fetch` sends the request and `await` waits for the reply without freezing the page.
- `response.json()` turns the JSON back into JavaScript objects, so `g.Name` matches the `Name` column in the CSV.
- `textContent` puts text in the page as text, never as HTML. It does the job here that `{{ }}` escaping did in the template.
- `response.ok` is true for status 200 and false for the 400 that Flask sends when the data is wrong.

**Try this.**
1. Stop, Run, open `/live`. Add a grade. The row appears, the message changes, and the address bar does not move.
2. Open the browser dev tools, Network tab, and add a grade. Click the `submit` request and look at its Payload and Response.
3. Comment out `event.preventDefault();` and submit. What happens, and why?
4. Put `<b>Test</b>` in a name and save it. Then change `td.textContent` to `td.innerHTML`, refresh with Ctrl+F5 and look again. This is the Step 3 lesson from the JavaScript side.

**What this teaches you for students.** If nothing happens on submit, open the dev tools Console first: a red error usually names the line. If the Console is clean, look in the Network tab. A 404 means the `fetch` address does not match a route. A 400 means a `name` attribute is wrong. If `script.js` itself gives a 404, it is not in the `static` folder.

> **If you see jQuery in other notes.** Older examples load the jQuery library and write `$.ajax({type: 'POST', url: '/submit', data: formData, success: ...})`. That is the same idea as `fetch`. Modern browsers have `fetch` built in, so you do not need the extra library. If a jQuery example builds rows by joining strings, such as `'<td>' + row[0] + '</td>'`, the browser reads the data as HTML. Item 4 above shows why that is a problem.

---

## Step 8: Search as you type (JavaScript only)

**Idea.** Some jobs never need the server. The rows are already in the page, so JavaScript can hide the ones that do not match on every key press. Flask is not involved and `app.py` does not change.

Compare this with the Step 5 filter:

| | Step 5 (GET form) | Step 8 (JavaScript) |
|---|---|---|
| When it runs | When you press Show | On every key press |
| Who does the work | Flask, on the server | The browser |
| Address can be bookmarked | Yes | No |
| Searches | Every row in the CSV | Only the rows already on the page |

In `templates/live.html`, add a search box after the `message` paragraph:

```html
<label for="search">Search names</label>
<input id="search" type="search">
```

In `static/script.js`, add a line under the other `const` lines at the top:

```javascript
const search = document.getElementById("search");
```

Add `applySearch();` as the last line inside `showGrades`, after the loop. New rows then follow the current search. Then add this after `showGrades`:

```javascript
// Hide every row whose name does not contain the search text
function applySearch() {
  const text = search.value.toLowerCase();
  for (const tr of rows.rows) {
    tr.hidden = !tr.cells[0].textContent.toLowerCase().includes(text);
  }
}

// "input" fires on every key press, so there is no button to click
search.addEventListener("input", applySearch);
```

- `rows.rows` is every `<tr>` in the table body, and `tr.cells[0]` is the first cell (the name).
- `hidden` hides the row without deleting it. Clearing the search shows it again.
- The search box has no `name` and is not inside the form, so it is never sent to Flask.

**Try this.**
1. Refresh with Ctrl+F5 and type `ao`. Only Aoife's rows stay.
2. With a search typed, add a grade for someone who does not match. They are saved but stay hidden. Clear the search to check.
3. Change the `"input"` event to `"change"`. When does the filter run now?

**What this teaches you for students.** Before reaching for JavaScript, ask "can a normal form do this?" If the answer is yes, use the form, as in Steps 5 and 6. Use JavaScript only for what is left: updating part of a page, or reacting before the user submits.

---

## What you now understand

| Idea | Where you saw it |
|---|---|
| Request, route, function, response | Step 1 |
| Templates in `templates`, CSS and JavaScript in `static` | Step 2 |
| Passing data to a template and looping over it | Step 3 |
| A value inside the address | Step 4 |
| Form values in the address (GET) | Step 5 |
| Form values in the body (POST) and redirect | Step 6 |
| Flask returning JSON, and JavaScript updating the page without reloading | Step 7 |
| JavaScript reacting in the browser with no server involved | Step 8 |

That covers the Flask a student needs for most projects. Every other feature is a variation on one of these eight.

## Words you will meet

- **Template**: an HTML file in `templates` with gaps (`{{ }}`) and commands (`{% %}`) that Flask fills in before sending it. The template language is called **Jinja**.
- **AJAX** (Asynchronous JavaScript and XML): JavaScript talking to the server in the background, so the page does not reload. It now almost always uses JSON, not XML.
- **JSON** (JavaScript Object Notation): a text format for data. It is written much like a Python list or dictionary. Flask's `jsonify` creates it and JavaScript's `response.json()` reads it.
- **fetch**: the browser's built-in way to send an AJAX request.
- **jQuery**: an older JavaScript library that made AJAX and page changes shorter to write. You will see it in older examples, but modern browsers do not need it.

## If you get stuck

Each step shows all the code it adds. Compare your files with that step line by line, paying attention to spelling, slashes, folder names and `name` attributes. Check that first before changing anything else.
