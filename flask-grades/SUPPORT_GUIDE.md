# Supporting Students Who Are Using Flask

A working guide for the moment a student puts their hand up and says "it's broken." It is about diagnosing, not memorising. Most Flask problems come from a small number of causes, and most of them are visible in one of three places.

Practise on the apps in `bug_clinic/`.

## 1. The mental model students are missing

Almost every confusing bug comes from one of these ideas not being clear. If a student seems lost, check which one.

| Idea | In one line |
|---|---|
| Request and response | The browser asks for a URL, Flask runs one function, and sends back text. Then the conversation is over. |
| Two computers, two languages | Python runs on the **server**. HTML, CSS and JavaScript run in the **browser**. Python cannot touch the page and JavaScript cannot read a file on the server. |
| URLs map to functions | `@app.route("/x")` connects the address `/x` to the function underneath it. |
| Names link things | An input's `name` attribute, a route string, the address in a `fetch` call, a key in JSON. If one side is spelt differently, nothing connects. |
| Flask forgets | Variables reset on every request and every restart. Anything that must last goes in a file, and a change to a list in memory is lost until it is written back to the file. |
| Where you run from matters | Relative file paths depend on the terminal's current folder, not on where the `.py` file is. |

## 2. Where the clue lives

Teach students to look in the right place before they ask. There are four places, and the real answer is usually in the first or third.

1. **The terminal where Flask is running.** The full traceback is here. Read from the **bottom**: the last line says what went wrong, the lines above say where.
2. **The browser console** (F12, Console tab). JavaScript errors.
3. **The browser Network tab** (F12, Network). Click the request. Check the **status code** and the **response**. This turns "nothing happens" into a specific fact.
4. **The address bar.** For a GET route, type the URL directly. If an API returns JSON there, the server is fine and the bug is in the JavaScript.

Other useful tools: `print()` or `app.logger.info()` (put one just before the line that fails), opening the CSV or JSON file in a text editor to see what is really stored, and the Flask test client (stage 1 onwards in this course) to call a route without a browser.

## 3. A triage routine

Walk through this out loud with the student. It takes two minutes and finds most bugs.

1. **What did you expect, and what happened instead?** Make them say both.
2. **Reproduce it** yourself. If you cannot, the difference between your setup and theirs is the clue.
3. **Which layer?** Browser, request, Flask or data file.
4. **Read the last line of the traceback.** What is the error type, and which line of their code does it point to?
5. **Shrink it.** Remove things until the smallest version that still fails is left.
6. **Change one thing at a time.** Two changes at once and nobody knows which one helped.

### Questions that guide without giving the answer

- "What does the error message say? Read it to me."
- "Which line does it point to in your code?"
- "What do you think is in that variable right now? How could we check?"
- "What did the browser actually send? Can we see it in the Network tab?"
- "What worked last, and what did you change after that?"
- "If you had to bet, which of these three lines is wrong?"

If a student has been stuck for ten minutes, it is fair to narrow the search for them ("look at the form, not the route") without fixing it.

## 4. Error decoder

| What they see | Usual cause | What to check |
|---|---|---|
| `404 Not Found` | Address does not match any route, or a typo | Route string, trailing slashes, the exact URL in the address bar |
| `405 Method Not Allowed` | Route does not list the method being used | `methods=["GET", "POST"]`, the form's `method` |
| `400 Bad Request` with `KeyError` | Form field name does not match `request.form[...]` | The input's `name` attribute against the Python key |
| `500 Internal Server Error` | Python raised an exception | The terminal. Never debug a 500 from the browser |
| Page works at `/` but is unstyled (or its script fails) at `/student/Jane` | A relative link (`href="style.css"`) is worked out from the page's address | Network tab: what address was asked for? Start every link with `/` |
| `404 Not Found` for a file that exists | The file is not inside the `static` folder, or a typo in the name | Folder name and spelling, file extension (`.html.txt`), `static_folder` setting |
| Link or `fetch` goes to the wrong place | Route string and the address used do not match exactly | Compare the `@app.route(...)` string with the address in the HTML or JavaScript, letter by letter |
| `TypeError: Object of type X is not JSON serializable` | Returning something `jsonify` cannot handle (a `csv.DictReader`, a `datetime`, a set) | Convert to a dict, list or string first |
| `Unexpected token '<'` in the console | JavaScript expected JSON and got HTML | Network tab: the status and the response. Usually a 404 or 500 page |
| `Failed to fetch` | Server not running, wrong port, or the request was blocked | Is Flask running? Does the URL include the right port? |
| `json.decoder.JSONDecodeError` | The JSON file is empty, half written, or was edited by hand with a missing comma or quote | Open the file. Is it valid JSON? Delete it and rebuild from the CSV if it is damaged |
| `ValueError: invalid literal for int()` when reading a CSV | A row has more or fewer columns than expected, often a comma inside a name | Open the CSV in a text editor and count the commas on the failing line. Write rows with `csv.writer` |
| `PermissionError` when saving | The file is open in Excel, or the folder is read-only | Close the other program. On Windows, Excel locks a CSV it has open |
| Blank lines between every CSV row | File opened without `newline=""` | `open(path, "w", newline="", encoding="utf-8")` |
| Data disappears | The change was made to a list in memory and never written back, or the data lives in a variable | Look inside the file. Is there a `save` or `json.dump` after the change? |
| Two quick saves, one is lost | Two requests loaded the same file, changed it, and the second save overwrote the first | Wrap load, change and save in one lock. For many users, a real database is the right tool |
| `FileNotFoundError` | Relative path and a different working folder | `print(os.getcwd())`, then use `app.root_path` |
| `ModuleNotFoundError: No module named 'flask'` | Flask is not installed in the Python being used | Thonny: Tools, Manage packages, install flask. Check which interpreter Thonny is using |
| `Address already in use` | An old copy of the app is still running | Close the other terminal, or use `port=5001` |
| Edit made, no change in the browser | Saved the wrong file, a cached file, or the server is not reloading | Hard refresh (Ctrl+F5), check debug mode is on, check the file path |

## 5. Setup problems (often the first lesson lost)

These are not Flask bugs. They look like them.

- **`python` is not recognised.** On Windows try `py`. Check Python was added to PATH during installation.
- **`ModuleNotFoundError: No module named 'flask'` in Thonny.** Flask is installed per Python. In Thonny use Tools, Manage packages and install it, then run again. If it is installed but still missing, check Tools, Options, Interpreter: Thonny's own Python and a separately installed Python each have their own packages.
- **Server still running after pressing Stop in Thonny.** The next Run says `Address already in use`. Close and reopen Thonny, or run with `use_reloader=False`.
- **Python in one program, HTML in another.** Saving in VS Code does not run anything. Flask serves the saved file, so refresh the browser (Ctrl+F5). Python changes need Stop and Run again in Thonny.
- **Two terminals, one running copy.** The old copy keeps serving the old code or holds the port.
- **Wrong folder.** The terminal must be in the project folder. Check with `dir` or `ls`.
- **File saved with a hidden extension.** `app.py.txt` or `home.html.txt`.
- **Network restrictions.** A CDN script may be blocked on a school network. If a chart is blank and the console shows a blocked request, host the file locally.
- **Firewall or other devices.** `127.0.0.1` only works on the same computer. Using `host="0.0.0.0"` exposes the app to the whole network, so only do it deliberately.

## 6. Things that are not Flask problems

Flask gets the blame for a lot of other people's bugs. Ask which layer before you start in the Python.

| Looks like Flask | Actually |
|---|---|
| Page layout wrong | CSS |
| Button does nothing | JavaScript. Check the console |
| Form posts but page looks unchanged | The route redirects to the same page, or JavaScript called `preventDefault` |
| Chart does not draw | JavaScript or a blocked library |
| Wrong data returned | The filter logic in Python, or the file holds something different from what they expect |
| Works for some names and not others | Data glued into file text or HTML by hand (a comma, quote or line break in the name) |

## 7. Habits worth teaching early

- **Read the terminal first.** The first lesson. A browser 500 page tells you almost nothing.
- **Commit to version control** (or save a working copy) before each big change, so there is somewhere to go back to.
- **Test one thing at a time.** Add one route, load it, then add the next.
- **Call the route directly** (address bar or a test) before building the page that uses it.
- **Do not "fix" by deleting.** Understand which line is wrong first.
- **Write tests for the part that is doing the thinking** (statistics, validation, cleaning). A test is an answer key the student writes.
- **Validate on the server.** HTML `required` and `max` are a convenience. Anyone can bypass them.
- **Never build CSV, JSON or HTML text by hand from user input.** Use `csv.writer` and `json.dump`, and put text into the page with `textContent`, never `innerHTML`.
- **Write to a temporary file, then swap it in** (`os.replace`), so a crash mid-write cannot leave a half-written data file.
- **Keep `debug=True` for development only.** The debugger lets anyone who can reach it run code.

## 8. When you do not know

It is fine to say "let's find out." A good sequence is: reproduce it, read the real error, search for the **exact error line** (without the file paths), and read the official Flask or Python documentation. Showing students that process is worth more than knowing the answer.
