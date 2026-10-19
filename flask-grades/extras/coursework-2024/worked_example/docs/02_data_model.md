# 2. Data model (worked example: Grade Book)

Data is stored in a flat file, because a relational database is not required. One JSON file holds a list of records, one record per grade.

## Fields

| Field | Type | Example | Rule |
|---|---|---|---|
| id | whole number | 7 | unique, one more than the biggest id so far |
| student | text | "Jane" | not empty |
| class_group | text | "5A" | not empty |
| subject | text | "Maths" | not empty |
| grade | whole number | 85 | 0 to 100 |

## What the file looks like

```json
[
  {"id": 1, "student": "Jane", "class_group": "5A", "subject": "Maths", "grade": 85},
  {"id": 2, "student": "Jane", "class_group": "5A", "subject": "English", "grade": 72}
]
```

## Why a flat file?

The data is small (a class of about 30 students), one person uses it at a time, and a file can be opened in a text editor to check what is stored. The trade-off is that a name like "Jane" is repeated on every row, so a typo creates a "different" student. The page reduces this by suggesting existing names as you type.

## Rules the program enforces (validation)

| Rule | How |
|---|---|
| Every record can be found uniquely | `id` |
| Fields are not empty | check in the route, return 400 |
| Grades are whole numbers 0 to 100 | `int()` then a range check, return 400 |
| One grade per student per subject per class | loop over the records before adding, return 409 |
| A crash cannot leave a half-written file | write a temporary file, then `os.replace` |
| Two requests cannot overwrite each other | `threading.Lock` around load, change and save |

## Operations I need

| Operation | Code idea |
|---|---|
| All grades with a filter | list comprehension over the records |
| Distinct subjects | `sorted({r["subject"] for r in records})` |
| Update one grade | find the record by `id`, change it, save |
| Delete one grade | build a new list without that `id`, save |
| Statistics per subject | collect the grades for the subject, pass to my own functions |

## Security note

Files are written with `json.dump`, never by joining strings, so a name containing a comma, quote or `<script>` is stored as plain text. The page shows names with `textContent`, so the browser never treats them as HTML. The test suite includes an awkward name.
