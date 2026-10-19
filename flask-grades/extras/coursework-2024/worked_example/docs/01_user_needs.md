# 1. User needs and requirements (worked example: Grade Book)

Learning outcome 3.1: understand and list user needs/requirements before defining a solution.

Rule of thumb: do this BEFORE you open an editor. A requirement written after the code is just a description of what you happened to build.

## Who will use it?

| User | What they are trying to do | How comfortable with technology |
|---|---|---|
| Class teacher | Record grades quickly, spot students who are struggling | Confident, but short of time |
| Year head | See how a whole class is doing | Moderate |
| Student (view only) | Check their own results | Very confident on a phone |

## How I found out (evidence, not guesses)

- Asked 3 teachers: "What do you do with grades after a test?" (notes below)
- Watched one teacher use the current spreadsheet for 5 minutes
- Looked at two existing systems and listed what each does well and badly

Notes: "I never remember which column is which." "I only need to see the failing ones." "Typing a grade and having it wrong by a zero happens a lot."

## User stories

Format: *As a [user], I want [goal], so that [reason].*

1. As a teacher, I want to add a grade for a student in a subject, so that results are recorded in one place.
2. As a teacher, I want the form to reject a grade over 100, so that typing errors do not get saved.
3. As a teacher, I want to correct or delete a grade, so that mistakes can be fixed.
4. As a teacher, I want to filter by subject, so that I can look at one class at a time.
5. As a year head, I want average, median and most common grade, so that I can compare subjects.
6. As a student, I want to use the site on my phone, so that I can check it anywhere.

## Requirements

| ID | Requirement | Priority | From story |
|---|---|---|---|
| R1 | Store every grade in a flat data file (JSON) | Must | 1 |
| R2 | Add a grade using a form with dropdowns for student and subject | Must | 1 |
| R3 | Grades must be whole numbers from 0 to 100, checked on the server | Must | 2 |
| R4 | Edit and delete an existing grade | Must | 3 |
| R5 | Filter the table by student and by subject | Should | 4 |
| R6 | Show mean, median, mode and a chart of grade bands | Should | 5 |
| R7 | Works on a phone-sized screen, usable with keyboard only | Should | 6 |
| R8 | Export to CSV | Could | 5 |

Priority key: **Must** = no use without it. **Should** = important. **Could** = nice if time allows.

## Acceptance criteria (how will I know a requirement is met?)

- R3: Submitting 101 shows the message "Grade must be between 0 and 100." and nothing is saved.
- R5: Choosing "Maths" shows only Maths rows, and the row count matches the data file.
- R7: At 400px wide there is no horizontal scrolling.

## What is out of scope

Logins, parent access, reports sent by email. (Writing this down stops the project growing.)
