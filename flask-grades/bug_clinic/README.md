# Bug Clinic

Nine small broken Flask apps. Each one has a bug that students write all the time. Your job is to diagnose it the way you would with a student at their desk, without just reading the answer.

## How to use it

1. Pick a bug folder and read the **student report** at the top of its `app.py`. Do not read the code yet.
2. Run it: `cd bug1` then `python app.py`, and open http://127.0.0.1:5000
3. Reproduce the problem. Then find the real error message: the terminal, the browser console (F12), the Network tab.
4. Say out loud which layer it is in: the browser, the request, Flask or the data file.
5. Decide the question you would ask the student to help them find it themselves.
6. Fix it. Only then check `ANSWERS.md`.

Aim for ten minutes per bug. If you are stuck at ten minutes, read the "Where the clue is" line in the answers, not the fix.

## The reports

| Folder | What the student says |
|---|---|
| `bug1` | "I press Join and get a Bad Request error page." |
| `bug2` | "The page loads, but when I press Save I get Method Not Allowed." |
| `bug3` | "My home page looks great, but the student page has no styling at all." |
| `bug4` | "It says Added, but the list is always empty." |
| `bug5` | "Everything works until I add Murphy, Aoife. After that the whole list disappears." |
| `bug6` | "My list never appears. The console says Unexpected token '<'." |
| `bug7` | "It worked yesterday. I ran it from the parent folder and it broke. I did not change the code." |
| `bug8` | "My /api/grades page says Internal Server Error." |
| `bug9` | "home.html is right next to app.py but Flask says Not Found." |

When you are done, run each app again from a different folder than the one you started in. Notice which ones still work.
