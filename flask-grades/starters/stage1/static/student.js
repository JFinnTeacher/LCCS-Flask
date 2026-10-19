// student.js: the page at /student/Jane. The name comes from the address, then we ask the API for the data.

const heading = document.getElementById("heading");
const message = document.getElementById("message");
const table = document.getElementById("table");
const tableBody = document.getElementById("table-body");

// TODO 11: get the name from the address. "/student/Jane%20Doe" should become "Jane Doe"
//          Hint: location.pathname.split("/").pop() gives the last part, decodeURIComponent undoes the %20
const name = "";

async function load() {
  // TODO 12: const res = await fetch("/api/students/" + encodeURIComponent(name));
  //          const data = await res.json();
  // TODO 13: if (!res.ok) { show data.error in the message paragraph and heading.textContent = name; return; }
  // TODO 14: set heading.textContent = data.name, then add one table row per grade:
  //          const tr = tableBody.insertRow();  tr.insertCell().textContent = g.subject;  and the grade cell
  //          Use textContent, never innerHTML. Add class "fail" to grades below 40.
  // TODO 15: show the table:  table.hidden = false
}

load();
