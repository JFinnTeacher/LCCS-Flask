# 4. Test plan (worked example: Grade Book)

Testing is evidence for your report. Every Must requirement needs at least one test, and every failure you find and fix is a good paragraph in your journal.

## Types of testing used

| Type | What it checks | How in this project |
|---|---|---|
| Unit test | One function alone | `pytest` on `analytics.py` (mean, median, mode) |
| Function test | One feature end to end | `pytest` calling the API: add, edit, delete |
| System test | The whole thing together | Someone uses the real page in a browser |
| User test | Does it meet the user's need | A teacher completes tasks while I watch |

## Test table

| ID | Req | Test | Input | Expected | Actual | Pass? |
|---|---|---|---|---|---|---|
| T1 | R2 | Add valid grade | Jane, Maths, 85 | Row appears, message "Grade saved." | | |
| T2 | R3 | Grade too high | 101 | Rejected, not saved | | |
| T3 | R3 | Grade not a number | "abc" | Rejected | | |
| T4 | R3 | Grade at boundaries | 0 and 100 | Both accepted | | |
| T5 | R1 | Unknown student id | student_id 999 | Rejected | | |
| T6 | R1 | Awkward name | name `O'Brien <script>alert(1)</script>` | Saved as plain text, file is still valid JSON | | |
| T7 | R4 | Edit a grade | 70 changed to 75 | Table shows 75 | | |
| T8 | R4 | Delete a grade | Delete then refresh | Row gone for good | | |
| T9 | R5 | Filter | Subject = Maths | Only Maths rows | | |
| T10 | R6 | Mean | [2, 4, 6] | 4 | | |
| T11 | R6 | Median even count | [4, 1, 3, 2] | 2.5 | | |
| T12 | R6 | Empty data | no grades | No crash, shows a dash | | |
| T13 | R7 | Phone width | 400px wide | No sideways scrolling | | |

Tip: write the Expected column BEFORE you run the test. Then you cannot fool yourself.

## Boundary and erroneous data (always test these)

- **Normal:** 50
- **Boundary:** 0, 100 (valid) and -1, 101 (invalid)
- **Erroneous:** letters, empty box, a very long name, symbols

## User testing script

Give a teacher three tasks without helping:

1. Add a grade of 72 for Tom in English.
2. Fix it because it should have been 77.
3. Find the average Maths grade.

Record: did they finish, how long, where they hesitated, what they said out loud.

| User | Task 1 | Task 2 | Task 3 | Comments | Change I made |
|---|---|---|---|---|---|
| | | | | | |
