# Flask Basics: A Learning Path for Supporting Students

This is for you to learn the Flask a student is likely to need, so you can help them when they are stuck. It is not tied to any particular assessment or project. A small Student Grades site is used throughout only because one project is easier to follow than ten.

**There are no templates anywhere in this course.** You write every page as plain HTML, CSS and JavaScript, the way students do in their own projects. Flask has only three jobs: serve the pages, receive form posts, and return data as JSON.

You learn by building: each stage adds one idea, and you write the key code yourself. Alongside the build there is a guide to diagnosing student problems and a set of broken apps to practise on.

## What is in the folder

```
flask-grades/
  LEARNING_GUIDE.md      this file: a hands-on path in nine stages
  SUPPORT_GUIDE.md       how to diagnose what a stuck student is seeing, with an error decoder
  bug_clinic/            nine broken apps with the mistakes students really make, plus answers
  starters/stageN/       your working copy: everything before stage N works, TODOs for stage N
  solutions/stageN/      a finished, tested version of each stage (peek only when stuck)
  extras/                optional material written for one specific coursework brief
```

Each starter comes with a `tests/` folder. The tests for the current stage fail until you finish the TODOs, and go green when you are done. They are optional (they need `pytest`). Checking the page in the browser works too.

## The path, and why each stage matters for helping students

| Stage | You build | What students will ask you about |
|---|---|---|
| 1 | Routes, static HTML pages and JSON | 404 errors, CSS missing on some pages, "Not Found" for a file that exists |
| 2 | An HTML form that saves to a CSV | "Bad Request", 405 errors, duplicates on refresh, validation |
| 3 | JSON data, filters and a table built in JavaScript | Query strings, GET forms, "my data does not show" |
| 4 | Live search with `fetch` and a chart | "Unexpected token <", blank charts, async confusion |
| 5 | An interactive dashboard | Events, redrawing, keeping state in the page |
| 6 | A JSON data file and a JSON API | Data not saving, damaged files, commas in names, lost updates |
| 7 | A JavaScript front end with edit and delete | PUT and DELETE, error messages, accessibility |
| 8 | Statistics written from scratch, with tests | "My function gives the wrong answer", testing |
| 9 | Cleaning messy data and drawing a conclusion | Bad data, correlation, honest interpretation |

### If you only have a few evenings

Do the essentials first and the rest as the need appears.

| Time | Do |
|---|---|
| Essentials | Stages 1 to 4, then read `SUPPORT_GUIDE.md` and work through `bug_clinic/` |
| If students store data in JSON | Add stage 6 |
| For depth | Stages 5 and 7 to 9 |

Flask's own documentation and many tutorials use Jinja templates, and students will sometimes paste them into their projects. This course leaves them out on purpose. If a student shows you `{{ }}` or `render_template`, the idea is the same (the server fills gaps in a page), but in this course the browser does that job with JavaScript.

### One-off setup (Thonny for Python, VS Code for HTML)

You need only Python and one package, Flask. There is no web server, PHP or Node to install, and `pytest` is optional.

1. Open **Thonny**, then **Tools, Manage packages**. Type `flask`, press Search, click the result and press Install. (It needs internet once. Flask is not part of Python itself, so the code cannot run without it.)
2. Check it worked: in Thonny's Shell type `import flask` and press Enter. No error means it is installed.
3. In **VS Code**, open the `starters\stageN` folder and edit the HTML, CSS and JavaScript files there. Thonny and VS Code are both working on the same files, so save in one before running in the other.
4. Optional: install `pytest` the same way (Manage packages) if you want the automatic checks.

### The loop for every stage

1. Read the stage notes below.
2. Work through the numbered `TODO`s in order. Python TODOs are in `app.py` (open it in Thonny). HTML and JavaScript TODOs are in `static\` (open in VS Code).
3. Run the site: open `app.py` in Thonny and press **Run** (the green button). The Shell shows `Running on http://127.0.0.1:5000`. Open that address in a browser. Press **Stop** (red button) to end it.
4. After editing a Python file, press Stop and Run again. After editing HTML, CSS or JavaScript, just refresh the browser (Ctrl+F5 if it looks unchanged).
5. Check your work: look at the page and the JSON in the browser. If you installed `pytest`, also run `python -m pytest tests` in a terminal opened in the stage folder.
6. Stuck for more than ten minutes? Compare with `solutions\stageN`, then close it and retype from memory.

To carry on to the next stage, start from `starters\stage(N+1)`. It already contains a working copy of everything you have just built, so a stuck stage never blocks the next one.

A note on debug mode: `app.run(debug=True)` reloads the server when you save, which is handy in VS Code. Under Thonny the Stop button can occasionally leave the server running in the background, so the next Run says the port is already in use. If that happens, use `app.run(debug=True, use_reloader=False)`, or close and reopen Thonny.

---

## Part 1: Flask foundations

### First, a code review of your sample

Your sample works, and it is a good first Flask app. Reading it with a reviewer's eye gives us the learning goals for the rebuild.

| In your sample | Why it matters | Where we fix it |
|---|---|---|
| `open('grades.csv')` inside `/search` | Relative path. It only works if you start the app from the same folder. The `/submit` route uses a safe path, the search route does not. | Stage 1 (one `CSV_FILE` setting, used everywhere) |
| `.innerHTML` with text from the server | If a student name contained HTML, it would be run by the browser (cross-site scripting). | Stage 4 (`textContent`) |
| `plotly-latest.min.js` | "latest" stopped updating at v1.58 years ago. Pin a version instead. | Stage 4 |
| Not found returns a 404 | Correct. The page just has to check `res.ok` before using the data. | Stage 1 |
| No validation on `/submit` | Blank names or a grade of 5000 get saved. HTML `required` is only a hint, a user can bypass it. | Stage 2 |
| `next(reader)` to skip the header | Crashes on an empty file and breaks if the header is missing. | Stage 1 (`csv.DictReader`) |
| The `socketserver` free-port block | Not needed. `app.run()` already picks port 5000. `host="0.0.0.0"` also exposes your app to the whole network. | Stage 1 |
| `test_app.py` is a hello world | A good "is Flask installed?" check. | Stage 2 onwards (real tests) |

---

### Stage 1: Routes, static HTML pages and JSON

**You will learn:** the `Flask` object, `@app.route`, dynamic URLs like `/student/<path:name>`, serving your own HTML files from the `static` folder (`send_static_file`), returning data with `jsonify`, and the first `fetch` call.

**Build:** a Home page, a `/student/<name>` page, and a JSON API that reads `grades.csv`. You write the HTML by hand.

**Mental model:** the browser asks for a URL, Flask finds the function whose route matches, and the function sends something back. Sometimes that is a file you wrote (`index.html`), and sometimes it is data (`/api/students/Jane`). The page then uses JavaScript to ask for the data it needs. Python never builds HTML in this course.

**Key ideas:**
- `static_url_path=""` makes everything in `static/` available at the site root, so `static/index.html` is at `/index.html` and `static/style.css` is at `/style.css`.
- **Always start links to your own files with a slash** (`/style.css`, `/nav.js`). `/student/Jane` is "one folder deeper" than `/`, so a plain `style.css` is looked for at `/student/style.css`. This is the single most common reason a page works at `/` and looks broken elsewhere (Bug 3 in the clinic).
- `<path:name>` accepts any text. A plain `<name>` stops at the first slash, so a name like `<b>Jane</b>` would not match.
- `nav.js` builds the menu once, because every page needs the same one. Add a page to the list and it appears everywhere.
- A **404** is the right answer for "no such student". The page checks `res.ok` before using the data.

**Try it:**
- Open `/api/grades` and `/api/students/Jane` directly in the browser. You are looking at the JSON the pages use.
- Visit `/student/Jane`, then `/student/Tom`. Same page, different data.
- Change `href="/style.css"` to `href="style.css"` in `student.html` and reload. Open the Network tab and see which address was asked for.

**Challenge:** show how many grades each student has on their page.

---

### Stage 2: An HTML form that saves to a CSV

**You will learn:** writing a `<form>` by hand, `methods=["POST"]`, `request.form`, the `name` attribute on inputs, server-side validation, and the **Post/Redirect/Get** pattern.

**Build:** an Add Grade page (`add.html`) whose form posts to `/add`. Flask validates it, appends a row to `grades.csv`, and redirects back with a message.

**Key ideas:**
- Browsers send form data using the input's **`name`**, not its `id`. If `request.form.get("grade")` is `None`, check the `name` attribute first. A test in this stage checks that your HTML and your Python agree.
- Everything in `request.form` is a string. `"85"` is not `85`.
- After a POST, `redirect()` to a normal page. If you skip this, pressing refresh re-submits the form and saves a duplicate. Try it once to see.
- There are no flash messages, so the message travels in the address: `/add.html?status=saved&message=...`. `add.js` reads it and shows it with `textContent`. The address can contain anything, so it must never go in with `innerHTML`.
- `csv.writer` writes the row, so a name such as `Murphy, Aoife` is quoted correctly (Bug 5 in the clinic).
- `app.config["CSV_FILE"]` holds the path in one place. The tests use this to point at a throwaway file so they never touch your real data.

**Try it:** submit a grade of 150 by editing the HTML in the browser tools to remove `max="100"`. The server still rejects it. Client-side checks are for convenience, server-side checks are for safety.

**Challenge:** reject a duplicate name and subject pair.

---

### Stage 3: JSON data, filters and a table built in JavaScript

**You will learn:** `csv.DictReader`, turning rows into dictionaries, query strings with `request.args`, a GET form, reading the address with `URLSearchParams`, and building a table with the DOM.

**Build:** an All Grades page you can filter by subject and sort by name or grade, plus an average on the student page.

**Key ideas:**
- A **GET form** puts its fields in the address: `/grades.html?subject=Maths&sort=grade`. You can bookmark and share the result. A **POST form** hides its fields in the request body, which is right for changing data. Here the form is pure HTML. No JavaScript is needed to submit it.
- The page then reads the choices back out of the address, asks `/api/grades` for the matching rows, and builds the table.
- Keep reading and loading in one function (`load_grades`). Every route that needs data calls it.
- Build table cells with `textContent`, so HTML typed into a name is shown as text and never run.

**Challenge:** add `?min=50` to show only grades of 50 or above.

---

### Stage 4: Live search with fetch and a Plotly chart

**You will learn:** calling your own server from JavaScript with `fetch`, `async`/`await`, handling a 404 as data, the DOM safely with `textContent`, the HTML5 `<datalist>`, and drawing a Plotly bar chart.

**Build:** the Search page from your sample, rebuilt without jQuery. It suggests names as you type and draws a chart without reloading the page.

**Mental model:** so far the pages asked for data when they loaded. Now the page also asks while the user is working, and decides how to show the answer. Open `/api/students/Jane` directly in the browser and look at the JSON. You will use this idea in almost every interactive site.

**Compare with your sample:** the jQuery `$.ajax` call and `fetch` do the same job. `fetch` is built into every browser, so no extra script tag is needed.

**Try it:** type `<b>Jane</b>` into the search box. Nothing is bolded. Then swap `textContent` for `innerHTML` in `showResults` and try again to see why we avoid it. (A test in this stage fails if `innerHTML` appears in `search.js`.)

**Challenge:** show the student's average in the results and colour failing bars red.

---

### Stage 5: An interactive dashboard

**You will learn:** one API route that computes statistics, query parameters sent from JavaScript with `URLSearchParams`, event listeners (`change`, `input`), `Plotly.react` for updating charts, and keeping a copy of the data so the page can filter without asking the server again.

**Build:** a dashboard where a subject dropdown and a pass-mark slider update the stat cards, the average-by-subject chart, the grade histogram and a table. A text box filters the table as you type.

**Key ideas:**
- Python does the maths (`/api/summary`), JavaScript does the drawing. Decide which side owns which job, and keep it consistent.
- Divide-by-zero is the classic bug here: what is the average of no grades? The API returns `null` and the page shows a dash.
- One `refresh()` function that fetches and redraws everything is easier to reason about than many small updates.

**Challenge:** add a second slider for a "distinction" mark, or a chart of pass rate per subject.


---

## Part 2: The next things students usually need

Once students move past forms and CSV files, three questions arrive almost at once: "where do I keep the data?", "how do I make the page update without reloading?" and "how do I work out something from the data?" Part 2 covers each one, with a flat data file, a JavaScript front end and some statistics.

One choice here matches what many students do:

- **A flat file** (JSON here, CSV in Part 1) instead of a relational database. It is one file you can open in a text editor, needs no server, no setup and no extra knowledge, and uses only Python's standard library. Databases are not needed for this course.

Setup for stages 6 to 9: the same as Part 1. In Thonny open `starters\stage6\setup_data.py` and press Run once (it creates `data/gradebook.json` from `data/grades.csv`), then open `app.py` and press Run.

Stage 6 starts from scratch (it does not need Part 1's code). Stages 8 and 9 include a local copy of Plotly (`static/plotly-basic.min.js`) so the charts work without internet. That is useful because school networks sometimes block the CDN. Part 1 pages still load Plotly from the CDN, which is fine for learning.

### Stage 6: A JSON data file and a JSON API

**You will learn:** storing a list of records in a JSON file with `json.load` and `json.dump`; the load, change, save pattern; giving each record an `id`; filtering with list comprehensions and sorting with `key=lambda`; HTTP status codes (200, 201, 400, 404, 409); testing against a temporary file.

**Build:** `store.py` (load, save, next id, convert the old CSV) and a JSON API: list the options, list grades with filters, and add a grade.

**Mental model:** the whole data store is one list of dictionaries. A read loads the file and loops. A write loads the file, changes the list in memory, and saves the whole list back. Flask forgets everything between requests, so a change that is not saved is lost. The data is **flat**: Kevin's name is repeated on every row, which is fine at this size and keeps the code easy to read.

**Key ideas:**
- Load, change, save is three steps. Forgetting the last one is the most common bug (Bug 4 in the clinic).
- `save` writes to a temporary file and then swaps it in with `os.replace`, so a crash halfway never leaves a half-written file.
- Flask's development server can run two requests at once. A `threading.Lock` around load, change and save stops one request overwriting another. This is the main limit of flat files: they suit one teacher or a class project, not hundreds of users.
- Let `json.dump` and `csv.writer` build the file text. Never glue it together with an f-string. The tests store a name with an apostrophe and HTML in it, and the file stays valid.
- JSON or CSV? JSON keeps numbers as numbers and handles nested data. CSV opens in Excel. For this stage the same list of records could be stored either way, and only `load` and `save` would change.
- A `409 Conflict` means "that clashes with something already there". Choosing the right status code is part of designing a good API.

**Order:** `store.py` (TODO A) first, because the test setup uses it, and until then every test reports an error. Then the routes (B).

**Try it:** open `data/gradebook.json` in a text editor after adding a grade through the API.

**Challenge:** change `load` and `save` so the data lives in a CSV instead. Which of your tests still pass without any other change?

### Stage 7: The interactive front end

**You will learn:** `PUT` and `DELETE` routes that find a record by `id`; calling them from JavaScript with `fetch`; building and updating a table in the DOM; showing errors from the API to the user; accessibility basics (`<label>`, `aria-live`, `aria-label`, visible focus).

**Build:** the Grade Book page. Add (with name suggestions from a `<datalist>`), edit in place, delete with confirmation, and filter.

**Key ideas:**
- One small `api()` helper wraps `fetch` so every call handles errors in the same way.
- The page never trusts itself. The server checks everything again, and the message the server sends is what the user sees. Try saving the same grade twice.
- Every control needs a name a screen reader can say. An "Edit" button repeated on ten rows needs `aria-label="Edit Jane Maths grade"`.
- `nav.js` builds the navigation bar once for every page, as it has done since stage 1.

**Challenge:** add a `/api/grades.csv` route that exports the table as CSV.

### Stage 8: Statistics from scratch

**You will learn:** writing `frequency`, `mean`, `median` and `mode` yourself, grouping data into bands, testing an algorithm against a trusted one, and drawing charts from an API.

**Build:** `analytics.py`, a `/api/analytics` route and an Analytics page with statistic cards, a bar chart of grade bands, a mean by subject chart and a frequency table.

**Key ideas:**
- The point is to write the algorithm yourself, so **do not use the `statistics` module in your code**. The tests use it as the answer key: 200 random lists are checked against it. Checking your own code against a trusted one is a habit worth teaching.
- Edge cases decide quality. What is the median of an even number of values? What is the mode when two values tie? When nothing repeats? What is the mean of nothing?
- The page and the API compute the same numbers in two places. One test checks that your mean matches Python's `statistics.mean`.
- A chart needs honest scales (the y axis starts at 0), labelled axes with units, and `n =` so readers see how much data sits behind each bar.

**Challenge:** add the range and the interquartile range, with tests.

### Stage 9: From raw data to a conclusion

**You will learn:** cleaning messy real-world data with written rules, keeping a log of everything removed, correlation and a line of best fit, choosing charts that answer a question, and writing a cautious conclusion.

**Build:** `survey.py` and a Survey Insights page that tests the hypothesis "students who do more homework get higher Maths grades".

**The data:** `data/survey_raw.csv` is 70 rows of **synthetic** survey results with invented IDs and no real students. I planted the mess on purpose: duplicates, hours written as `2`, `1h30`, `45 mins` and `two`, grades like `72%`, `N/A` and `105`, and class names like `5 a`. The data was built to contain a link, so a strong result is expected. For real classroom data, use a questionnaire the class designs and fills in (with consent and no names).

**Key ideas:**
- **Never edit the raw file.** Read it, apply rules in code, keep a log. The page shows the log so every removed row has a reason.
- Rule **order** matters. A row with a missing homework time AND a missing grade is only counted once, under whichever rule comes first. The docstring states the order.
- The key cleaning test is: raw rows = rows kept + rows removed. Nothing disappears silently.
- **Correlation is not causation.** r measures how closely points follow a line. It says nothing about why. The page says so, and so should anything a student writes up.
- Pick a chart for the question: a scatter plot for "are these two related", bars for "how do groups compare".
- Evaluate honestly: small sample, self-reported hours, who is missing, what else could explain the pattern?

**Challenge:** test a different hypothesis with the same pipeline, such as sleep and grade (the `sleep_hours` column is already cleaned). Does the data support it? Write two sentences you would be happy to defend.

---

## Cheat sheet

| I want to... | Flask |
|---|---|
| Send one of my own HTML files | `return app.send_static_file("page.html")` |
| Take part of the URL | `@app.route("/student/<path:name>")` |
| Read form data (POST) | `request.form.get("field")` |
| Read `?a=1` from the URL | `request.args.get("a", default)` |
| Accept only form posts | `methods=["POST"]` |
| Go to another page | `redirect("/page.html")` |
| Send a message through a redirect | `redirect("/add.html?" + urlencode({"message": "Saved"}))` |
| Return data to JavaScript | `return jsonify(data)` |
| Link my files from any page | `href="/style.css"` and `src="/nav.js"` (leading slash) |
| Read `?a=1` in JavaScript | `new URLSearchParams(location.search).get("a")` |
| Ask the server for data | `const res = await fetch("/api/x"); const data = await res.json();` |
| Show text safely | `element.textContent = value` (never `innerHTML` with user text) |
| Read a JSON request body | `request.get_json(silent=True) or {}` |
| Return an error with a code | `return jsonify({"error": "..."}), 400` |
| Serve plain HTML files | `Flask(__name__, static_folder="static", static_url_path="")` |
| Take a number from the URL | `@app.route("/api/grades/<int:grade_id>", methods=["PUT"])` |

### Flat file cheat sheet (Python)

| I want to... | Code |
|---|---|
| Read a JSON file | `with open(path, encoding="utf-8") as f: records = json.load(f)` |
| Write a JSON file | `with open(path, "w", encoding="utf-8") as f: json.dump(records, f, indent=2)` |
| Read a CSV as dictionaries | `list(csv.DictReader(f))` (open with `newline=""`) |
| Write a CSV row | `csv.writer(f).writerow([name, grade])` |
| Find one record | `next((r for r in records if r["id"] == 3), None)` |
| Filter | `[r for r in records if r["subject"] == "Maths"]` |
| Sort | `records.sort(key=lambda r: (r["student"], r["subject"]))` |
| Distinct values | `sorted({r["subject"] for r in records})` |
| Next id | `max((r["id"] for r in records), default=0) + 1` |
| Remove a record | `kept = [r for r in records if r["id"] != 3]` |
| Make load, change, save safe | `with store.LOCK:` around the whole sequence |

## Common problems

See `SUPPORT_GUIDE.md` for a full error decoder and a triage routine, and `bug_clinic/` for practice.

## Where next

1. **Sessions and logins** with Flask `session` and hashed passwords (`werkzeug.security`).
2. **Blueprints** to split a growing `app.py` into files.
3. **A real database**, if a project outgrows a flat file (many users, or data that links across tables). It is not needed for this course.
4. **Deployment** on a school server or a home server.
5. **The official Flask tutorial** (the Flaskr blog app) at https://flask.palletsprojects.com/ for a second route through the same ideas.

## Using this with students

- **The starters make good scaffolded tasks.** The numbered TODOs break a stage into steps a student can finish in a lesson. Give weaker students the comments and stronger ones the stage notes.
- **The tests act as the specification.** "Make these tests pass" is a clear target, and "write the tests first" is a good extension. Checking a student's own `mean` or `median` against Python's `statistics` module is a good habit to teach.
- **Bug Clinic works as a class activity too.** Hand a pair a broken app and the student report, and ask them to find the real error before they touch the code.
- **Keep `solutions/` away from students** if the stages are going to be used as assessed work. Students learn more from being stuck for ten minutes than from reading the answer.
- **Bug 4 and Bug 5 in the clinic** (a change that is never saved, and a comma inside a name) make memorable lessons on how flat files go wrong.
- **Teach the habit of reading the terminal first.** It solves more problems than any Flask knowledge.

## Optional extra

`extras/coursework-2024/` holds design documents, a report website template and two checking tools that were written against the 2024 SEC coursework brief. They are not part of this learning path. See the README in that folder.
