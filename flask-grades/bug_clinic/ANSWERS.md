# Bug Clinic: answers

Try each bug first. Each entry gives the clue, the cause, the fix and a question you could ask the student instead of telling them.

---

## Bug 1: Bad Request

**Where the clue is:** the terminal shows `werkzeug.exceptions.BadRequestKeyError: 400 Bad Request: The browser (or proxy) sent a request that this server could not understand. KeyError: 'name'`. The `KeyError: 'name'` is the part that matters.

**Cause:** the HTML input has `name="student_name"` but the code asks for `request.form["name"]`. The browser sends the value under the input's `name` attribute, not its `id` or label.

**Fix:** make them match, in either place: `request.form["student_name"]`. (`request.form.get("name")` would hide the problem and return `None` instead, which is a different bug later.)

**Ask:** "What name does the browser send this value under? Where in the HTML is that decided?"

---

## Bug 2: Method Not Allowed

**Where the clue is:** the status is `405`, and the terminal shows `POST /add HTTP/1.1" 405`. The page loaded fine with `GET`, so the route exists.

**Cause:** a route only answers `GET` unless you list other methods. The code checks `if request.method == "POST"` but that branch can never run.

**Fix:** `@app.route("/add", methods=["GET", "POST"])`

**Ask:** "Which HTTP method does your form send? Which methods does your route accept?"

---

## Bug 3: The style sheet only works on some pages

**Where the clue is:** the browser **Network tab**. Reload the student page and look at the request for the CSS file. The URL is `/student/style.css`, not `/style.css`, and the response is an HTML page, not CSS.

**Cause:** `href="style.css"` is a **relative** link. The browser works it out from the address of the current page. On `/` that gives `/style.css`, which exists. On `/student/Jane` the page is "one folder deeper", so it asks for `/student/style.css`. That address matches the `/student/<name>` route, so Flask happily returns the student page as the "CSS".

**Fix:** use a leading slash in every page: `href="/style.css"` (and `src="/nav.js"`, and so on).

**Ask:** "Open the Network tab and find the CSS request. What address did the browser ask for? Why is it different from the home page?"

**Related:** the same thing breaks scripts and images. It is one of the first things that goes wrong when a student adds a page with a URL like `/student/<name>`.

---

## Bug 4: Added, but the list is empty

**Where the clue is:** no error at all. That points to data going nowhere. Open `students.json` (or notice it does not exist) and the new name is not in it.

**Cause:** `add()` loads the list and appends to it, but the list only lives in memory. Nothing writes it back to the file, so the change disappears when the request ends. Flask forgets everything between requests.

**Fix:** call `save(students)` after the `append`.

**Ask:** "Where does the new name exist after `append`? What happens to that variable when the function finishes? Which function writes to the file?"

**Related:** the same bug appears with CSV (`rows.append(...)` but no write) and with a Python list kept at the top of `app.py`, which survives until the debug reloader restarts the server.

---

## Bug 5: One name breaks the file (a comma inside the data)

**Where the clue is:** the page shows an empty list, and the browser console says `Unexpected token '<'`. That is the same symptom as Bug 6, so do not stop there. Open the **terminal**: `ValueError: invalid literal for int() with base 10: ' Aoife'`. It only started after the name `Murphy, Aoife` was added. A crash that depends on the **data** and not the code usually means the data is being mixed into the structure.

**Cause:** the row is written with an f-string, so the file now contains `Murphy, Aoife,72`. That is three columns, not two, so the reader finds `' Aoife'` where it expects the grade. The API then crashes with a 500, and the page's JavaScript receives an HTML error page instead of JSON. A name containing a line break breaks the file in the same way.

**Fix:** let the `csv` module do the writing, because it adds quotes where needed:

```python
writer = csv.writer(f)
writer.writerow([name, grade])
```

(If the file is new, write the header with `writer.writerow(["name", "grade"])` first. The existing broken row has to be deleted from `grades.csv` by hand.)

**Ask:** "Open `grades.csv` in Notepad. How many commas are on Aoife's line? How does the reader know where one column ends?"

**Worth teaching on its own:** JSON has the same trap if you build it by hand. `json.dump` and `csv.writer` exist so you never glue file text together yourself.

---

## Bug 6: Unexpected token '<'

**Where the clue is:** browser **Network tab**: the request to `/api/students` shows status `404` and the response is an HTML page. The console error is JavaScript trying to read HTML (`<!doctype html>`) as JSON.

**Cause:** the JavaScript fetches `/api/students` but the route is `/api/student` (missing the "s"). Flask returned its HTML 404 page.

**Fix:** make the URL in `fetch(...)` and the route match: `@app.route("/api/students")`.

**Ask:** "Open the Network tab. What status did that request get? What did the server send back?" Teach them to open the URL in the address bar first. If it is not JSON there, it will not be JSON in `fetch`.

**General rule:** "Unexpected token <" nearly always means the server sent HTML (an error page or a login page) where JSON was expected.

---

## Bug 7: Works from one folder, not another

**Where the clue is:** `FileNotFoundError: [Errno 2] No such file or directory: 'grades.csv'`. The file clearly exists, so the question is where Python is looking.

**Cause:** `open("grades.csv")` is relative to the **current working directory** (where the terminal was when you ran Python), not to the file `app.py`. Running from the parent folder changes it.

**Fix:** build the path from the file's own location:
```python
import os
CSV_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "grades.csv")
```
(`app.root_path` does the same job inside Flask.)

**Ask:** "What folder was your terminal in each time? Add `print(os.getcwd())` and tell me what you see."

**Related:** this is also why a project that works in VS Code's Run button can fail in a terminal.

---

## Bug 8: Object of type DictReader is not JSON serializable

**Where the clue is:** the terminal traceback ends with `TypeError: Object of type DictReader is not JSON serializable`. The status in the browser is just `500`, so always read the terminal.

**Cause:** `csv.DictReader` is a reader object, not a list. It produces rows one at a time while the file is open. `jsonify` does not know what to do with it.

**Fix:** `return jsonify(list(reader))`

**Ask:** "What type is `reader`? Add `print(type(reader))`. Which types can `jsonify` handle?"

**Related:** the same error appears for a `set`, a `datetime`, or a custom object. Convert to lists, dictionaries, strings and numbers first.

---

## Bug 9: Not Found for a file that exists

**Where the clue is:** the terminal shows `GET / HTTP/1.1" 404`. There is no traceback, only a 404, so the question is where Flask looked.

**Cause:** `send_static_file` only looks inside the app's **static folder** (a folder called `static` next to `app.py`, the name is exact and lower case). The file is next to `app.py` but not inside `static/`.

**Fix:** create a `static` folder and move `home.html` into it. No code change.

**Ask:** "Where does Flask look for static files? Draw me your folder tree."

**Related:** the same applies to CSS, JavaScript and images, and to a file saved as `home.html.txt` because the editor hid the extension on Windows.

---

## Patterns across the nine

| Pattern | Bugs |
|---|---|
| A name has to match in two places (form and code, route and fetch) | 1, 6 |
| Flask only does what it is told (methods, the static folder, saving to the file) | 2, 4, 9 |
| Data is glued into file text by hand | 5 |
| Where something runs from matters (the terminal's folder, or the page's address) | 3, 7 |
| The real error is in the terminal, not the browser | 5, 7, 8, 9 |
| The Network tab shows what the browser really asked for | 3, 6 |
