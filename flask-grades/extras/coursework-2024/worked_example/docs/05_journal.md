# 5. Development journal (template with example entries)

Keep a short entry for every session. It is the evidence that the work is your own and that you made decisions along the way. Dates and honesty matter more than polish.

---

## Journal: Mon 19 Oct, 40 minutes

**Today's tasks**
- Write user stories
- Sketch the data model

**Log (what actually happened)**
- Interviewed one teacher. Surprise: she mostly cares about failing grades, not averages.
- Noticed "Jane" is repeated on every row. Decided a flat file is fine at this size and added name suggestions to the form.

**Problems and how I solved them**
- Two quick saves lost one change. Wrapped load, change and save in a lock.

**Next steps**
- Write store.py (load, save, next id)
- Load the old CSV into the JSON file

---

## Journal: DD MMM, minutes

**Today's tasks**
-

**Log (what actually happened)**
-

**Problems and how I solved them**
-

**Next steps**
-

---

### Prompts if you are stuck for something to write

- What did I try that did NOT work?
- Which error message did I get and what did it mean?
- What did a user say that changed my design?
- Which decision did I make and what were the alternatives?
- What would I do differently?


---

## What the Create section of the report needs from your journal

Mark these entries as you go, so the report almost writes itself.

- **Progress log:** key milestones each week or fortnight. The brief's example: "Week 5: wrote code to collect data, cleaned it and stored it. Tested and fixed the code, it would not accept float values."
- **Unit testing:** which function you tested, with which inputs, and what the test caught.
- **One problem and how you overcame it:** pick the best one from your log. Describe the symptom, what you tried, and what finally worked.
- **One important piece of code:** one function you designed and wrote yourself. Take a screenshot and be ready to explain it line by line.
