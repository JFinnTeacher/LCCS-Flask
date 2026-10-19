// grades.js: reads the choices from the address, asks the API, builds the table.
// The <form> on the page is a normal GET form, so pressing Show reloads the page
// with ?subject=...&sort=... in the address. This script reads them back out.

const params = new URLSearchParams(location.search);
const subjectSelect = document.getElementById("subject");
const sortSelect = document.getElementById("sort");
const tableBody = document.getElementById("table-body");

async function load() {
  // Fill the subject drop-down from the API
  const subjects = await (await fetch("/api/subjects")).json();
  subjectSelect.appendChild(new Option("All subjects", ""));
  for (const s of subjects) subjectSelect.appendChild(new Option(s, s));

  // Show the choices that are in the address
  subjectSelect.value = params.get("subject") || "";
  sortSelect.value = params.get("sort") || "name";

  const query = new URLSearchParams({ subject: subjectSelect.value, sort: sortSelect.value });
  const rows = await (await fetch("/api/grades?" + query)).json();

  if (rows.length === 0) {
    const td = tableBody.insertRow().insertCell();
    td.colSpan = 3;
    td.textContent = "No grades found.";
    return;
  }
  for (const r of rows) {
    const tr = tableBody.insertRow();
    const link = document.createElement("a");
    link.href = "/student/" + encodeURIComponent(r.name);
    link.textContent = r.name;
    tr.insertCell().appendChild(link);
    tr.insertCell().textContent = r.subject;
    const gradeCell = tr.insertCell();
    gradeCell.textContent = r.grade;
    if (r.grade < 40) gradeCell.classList.add("fail");
  }
}

load();
