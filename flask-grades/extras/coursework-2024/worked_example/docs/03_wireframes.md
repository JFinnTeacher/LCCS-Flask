# 3. Design: wireframes and user-centred checks (worked example)

Learning outcome 3.1/3.3: design for the user, then build.

## Wireframe: Grade Book page

```
+--------------------------------------------------------------+
| Grade Book | Analytics                                       |  <- same nav on every page
+--------------------------------------------------------------+
| Grade Book                                                   |
| [ status message appears here ]                              |
|                                                              |
| +-- Add a grade ---------------------------------------+     |
| | Student [Jane v]  Subject [Maths v]  Grade [__]  (Save)|   |
| +------------------------------------------------------+     |
|                                                              |
| Show student [All v]   Show subject [All v]                  |
|                                                              |
| Student | Class | Subject | Grade | Actions                  |
| ----------------------------------------------------------   |
| Jane    | 5A    | Maths   |  85   | (Edit) (Delete)          |
+--------------------------------------------------------------+
```

On a phone the three form fields stack vertically and the table scrolls inside its own box.

## Design decisions and the reason for each

| Decision | Reason (link to a user need) |
|---|---|
| Dropdowns for student and subject | Teachers said typing names causes mistakes (R2) |
| Failing grades shown in red AND bold | Colour alone is not enough for colour-blind users |
| Status message under the title, announced by screen readers | Users need to know the save worked |
| Delete asks "are you sure?" | Deleting a grade by accident is costly |
| Same navigation bar on every page | Consistency means users never feel lost |

## Accessibility checklist (tick when verified)

- [ ] Every input has a visible `<label>`
- [ ] Whole site usable with keyboard only (Tab, Enter, Space)
- [ ] Focus outline visible
- [ ] Text contrast at least 4.5 to 1 (check with a contrast checker)
- [ ] Buttons say what they do, and icon-only buttons have an `aria-label`
- [ ] Error messages say what is wrong AND how to fix it
- [ ] Works zoomed to 200 percent
- [ ] Page has one `<h1>` and headings in order

## Compare two existing interfaces (spec item 1.16)

| | Existing system A (e.g. school MIS) | Existing system B (spreadsheet) | My design |
|---|---|---|---|
| Good | | | |
| Bad | | | |
| Design decision that shapes the user experience | | | |
