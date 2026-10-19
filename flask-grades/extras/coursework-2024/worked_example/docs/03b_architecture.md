# 3b. Architecture diagram and technologies (worked example: Grade Book)

The brief asks for "a detailed flowchart or a detailed architecture diagram which gives an overview of how your system will work", and for each technology and how it is used (hardware and software).

## Architecture diagram

```mermaid
flowchart LR
    A[Browser<br/>HTML, CSS, JavaScript] -- "fetch() JSON requests" --> B[Flask server<br/>app.py]
    B -- "load and save" --> C[(JSON file<br/>gradebook.json)]
    C -- records --> B
    B -- "JSON responses" --> A
    B --> D[analytics.py<br/>mean, median, mode]
    B --> E[survey.py<br/>cleaning rules]
```

(Paste into https://mermaid.live and export as an image or SVG for your report. Hand drawn diagrams are fine too.)

## Flowchart: adding a grade

```mermaid
flowchart TD
    S([User presses Save grade]) --> V{Browser checks:<br/>fields filled in?}
    V -- no --> M1[Show message, stop]
    V -- yes --> P[Send POST /api/grades as JSON]
    P --> C1{Server: whole numbers?}
    C1 -- no --> E1[Return 400 and message]
    C1 -- yes --> C2{Server: grade 0 to 100?}
    C2 -- no --> E1
    C2 -- yes --> I[Load the file and look for a duplicate]
    I --> C3{Already has a grade<br/>for that subject?}
    C3 -- yes --> E2[Return 409 and message]
    C3 -- no --> SV[Add the record and save the file]
    SV --> OK[Return 201 and the new record]
    OK --> R[Browser reloads the table, shows Grade saved]
    E1 --> SH[Browser shows the error message]
    E2 --> SH
```

## Technologies and their role

| Technology | Type | Role in the project | Why this and not something else |
|---|---|---|---|
| Python 3 | Software | All server logic and the statistics | Examined language, already known |
| Flask | Software | Receives requests, returns JSON | Small, readable, no setup on a school network |
| JSON file | Software | Stores every grade as a record | One file, readable in a text editor, no server needed |
| JavaScript (`fetch`) | Software | Updates the page without reloading | Needed for an interactive page |
| Plotly (local file) | Software | Draws the charts | Works offline once saved locally |
| pytest | Software | Automated unit tests | Gives evidence for the Create section |
| School laptop | Hardware | Runs the server and the browser | What was available |

If you build an embedded system, add its hardware here: the board, each sensor or input, each output, and how they connect.
