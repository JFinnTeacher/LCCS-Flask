// student.js: the page at /student/Jane. The name comes from the address, then we ask the API for the data.

const heading = document.getElementById("heading");
const message = document.getElementById("message");
const table = document.getElementById("table");
const tableBody = document.getElementById("table-body");

// "/student/Jane%20Doe" -> "Jane Doe"
const name = decodeURIComponent(location.pathname.split("/").pop());

async function load() {
  const res = await fetch("/api/students/" + encodeURIComponent(name));
  const data = await res.json();

  if (!res.ok) {                       // a 404 still has a JSON body with an "error" message
    heading.textContent = name;
    message.textContent = data.error;
    return;
  }

  document.title = data.name + " | Student Grades";
  heading.textContent = data.name;
  document.getElementById("average").textContent = `Average: ${data.average} across ${data.grades.length} subjects`;
  for (const g of data.grades) {
    const tr = tableBody.insertRow();
    tr.insertCell().textContent = g.subject;       // textContent: typed text can never run as HTML
    const gradeCell = tr.insertCell();
    gradeCell.textContent = g.grade;
    if (g.grade < 40) gradeCell.classList.add("fail");
  }
  table.hidden = false;
}

load();
