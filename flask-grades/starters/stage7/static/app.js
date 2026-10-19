// app.js: the Grade Book page. Everything goes through the JSON API.

const statusBox = document.getElementById("status");
const tableBody = document.getElementById("table-body");
const filterStudent = document.getElementById("filter-student");
const filterSubject = document.getElementById("filter-subject");

// ---- helpers ----
function say(message, kind = "ok") {
  statusBox.textContent = message;
  statusBox.className = "status " + kind;
}

// A small wrapper so every request handles errors the same way.
async function api(url, options = {}) {
  const res = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const body = res.status === 204 ? null : await res.json();
  if (!res.ok) throw new Error(body && body.error ? body.error : "Something went wrong.");
  return body;
}

// Fill a <select> with a list of plain strings, keeping the current choice if it still exists.
function fillSelect(select, names, allLabel) {
  const keep = select.value;
  select.replaceChildren(new Option(allLabel, ""));
  for (const name of names) select.appendChild(new Option(name, name));
  select.value = names.includes(keep) ? keep : "";
}

// Fill a <datalist> (the suggestions under a text box)
function fillList(listId, names) {
  const list = document.getElementById(listId);
  list.replaceChildren();
  for (const name of names) list.appendChild(new Option(name));
}

// ---- loading data ----
async function loadOptions() {
  const o = await api("/api/options");
  fillList("student-list", o.students);
  fillList("class-list", o.class_groups);
  fillList("subject-list", o.subjects);
  fillSelect(filterStudent, o.students, "All students");
  fillSelect(filterSubject, o.subjects, "All subjects");
}

async function loadGrades() {
  const params = new URLSearchParams();
  if (filterStudent.value) params.set("student", filterStudent.value);
  if (filterSubject.value) params.set("subject", filterSubject.value);
  const rows = await api("/api/grades?" + params);
  tableBody.replaceChildren();
  if (rows.length === 0) {
    const tr = tableBody.insertRow();
    const td = tr.insertCell();
    td.colSpan = 5;
    td.textContent = "No grades found.";
    return;
  }
  for (const r of rows) tableBody.appendChild(buildRow(r));
}

function buildRow(r) {
  const tr = document.createElement("tr");
  for (const text of [r.student, r.class_group, r.subject]) {
    tr.insertCell().textContent = text;     // textContent keeps user text safe
  }
  const gradeCell = tr.insertCell();
  gradeCell.textContent = r.grade;
  if (r.grade < 40) gradeCell.classList.add("fail");

  const actions = tr.insertCell();
  const edit = button("Edit", "secondary small", () => startEdit(r, gradeCell, actions));
  edit.setAttribute("aria-label", `Edit ${r.student} ${r.subject} grade`);
  const del = button("Delete", "danger small", () => removeGrade(r));
  del.setAttribute("aria-label", `Delete ${r.student} ${r.subject} grade`);
  actions.append(edit, " ", del);
  return tr;
}

function button(text, classes, onClick) {
  const b = document.createElement("button");
  b.type = "button";
  b.textContent = text;
  b.className = classes;
  b.addEventListener("click", onClick);
  return b;
}

// ---- edit and delete ----
function startEdit(r, gradeCell, actions) {
  // TODO 3: turn the grade cell into an editable box.
  //   a) create an <input type="number"> with min 0, max 100 and value r.grade
  //   b) gradeCell.replaceChildren(input)   (swaps the text for the input)
  //   c) actions.replaceChildren(saveButton, " ", cancelButton) using the button() helper above
  //   d) Save: await api(`/api/grades/${r.id}`, { method: "PUT", body: JSON.stringify({ grade: input.value }) })
  //      then say("Grade updated.") and await loadGrades(), all inside try/catch so errors reach say(message, "error")
  //   e) Cancel: just call loadGrades
  //   f) input.focus() so keyboard users land in the box
}

async function removeGrade(r) {
  // TODO 4: ask first with confirm(`Delete ${r.student}'s ${r.subject} grade?`)  (return if they say no)
  //   then await api(`/api/grades/${r.id}`, { method: "DELETE" }), say("Grade deleted."), reload the table.
  //   Wrap in try/catch and report errors with say(e.message, "error").
}

// ---- the add form ----
document.getElementById("grade-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  // TODO 5: POST the new grade to /api/grades.
  //   body: JSON.stringify({ student: ..., class_group: ..., subject: ..., grade: ... })
  //         using the .value of the four inputs (ids: student, class-group, subject, grade)
  //   success: say("Grade saved."), clear the grade box, await loadOptions() then await loadGrades()
  //   failure: say(e.message, "error")   <- try saving the same student and subject twice to see it
});

filterStudent.addEventListener("change", loadGrades);
filterSubject.addEventListener("change", loadGrades);

loadOptions().then(loadGrades).catch(e => say(e.message, "error"));
