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

  // TODO 5: if rows is empty, add one row with a single cell (colSpan 3) saying "No grades found." and return.
  // TODO 6: for each row r, build a table row:
  //   const tr = tableBody.insertRow();
  //   cell 1: a link <a> with href "/student/" + encodeURIComponent(r.name) and textContent r.name
  //   cell 2: r.subject         cell 3: r.grade (add class "fail" when below 40)
  //   Use textContent, never innerHTML.
}

load();
