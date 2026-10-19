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
  const input = document.createElement("input");
  input.type = "number";
  input.min = 0;
  input.max = 100;
  input.value = r.grade;
  input.setAttribute("aria-label", `New grade for ${r.student} in ${r.subject}`);
  gradeCell.replaceChildren(input);
  actions.replaceChildren(
    button("Save", "small", async () => {
      try {
        await api(`/api/grades/${r.id}`, { method: "PUT", body: JSON.stringify({ grade: input.value }) });
        say("Grade updated.");
        await loadGrades();
      } catch (e) { say(e.message, "error"); }
    }),
    " ",
    button("Cancel", "secondary small", loadGrades),
  );
  input.focus();
}

async function removeGrade(r) {
  if (!confirm(`Delete ${r.student}'s ${r.subject} grade?`)) return;
  try {
    await api(`/api/grades/${r.id}`, { method: "DELETE" });
    say("Grade deleted.");
    await loadOptions();       // a deleted grade may have been the last one for a student or subject
    await loadGrades();
  } catch (e) { say(e.message, "error"); }
}

// ---- the add form ----
document.getElementById("grade-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  try {
    await api("/api/grades", {
      method: "POST",
      body: JSON.stringify({
        student: document.getElementById("student").value,
        class_group: document.getElementById("class-group").value,
        subject: document.getElementById("subject").value,
        grade: document.getElementById("grade").value,
      }),
    });
    say("Grade saved.");
    document.getElementById("grade").value = "";
    await loadOptions();       // a new name may have appeared
    await loadGrades();
  } catch (e) { say(e.message, "error"); }
});

filterStudent.addEventListener("change", loadGrades);
filterSubject.addEventListener("change", loadGrades);

loadOptions().then(loadGrades).catch(e => say(e.message, "error"));
