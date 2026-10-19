// dashboard.js: one function (refresh) asks Flask for fresh numbers and redraws everything.

const subjectSelect = document.getElementById("subject");
const passMarkInput = document.getElementById("pass-mark");
const passMarkOut = document.getElementById("pass-mark-out");
const filterInput = document.getElementById("filter");
const tableBody = document.getElementById("table-body");

let latestRows = [];   // remembered so the name filter works without another request

async function refresh() {
  const params = new URLSearchParams({
    subject: subjectSelect.value,
    pass_mark: passMarkInput.value,
  });
  const res = await fetch(`/api/summary?${params}`);
  const data = await res.json();

  latestRows = data.rows;
  updateStats(data);
  drawAverages(data);
  drawSpread(data);
  drawTable();
}

function updateStats(d) {
  const show = (id, value, suffix = "") =>
    (document.getElementById(id).textContent = value === null ? "-" : value + suffix);
  show("stat-count", d.count);
  show("stat-average", d.average);
  show("stat-highest", d.highest);
  show("stat-lowest", d.lowest);
  show("stat-pass", d.pass_rate, "%");
}

function drawAverages(d) {
  // TODO 6: a bar chart of average grade per subject.
  //   trace: x = d.subjects.map(s => s.subject), y = d.subjects.map(s => s.average), type: "bar"
  //   layout: a title, y range [0, 100] so the bars are not misleading
  //   Plotly.react("chart-averages", [trace], layout, { responsive: true });
  //   STRETCH: colour bars below d.pass_mark red, and draw a dashed line at the pass mark (layout.shapes)
}

function drawSpread(d) {
  // TODO 7: a histogram of every grade in d.rows.
  //   trace: x = d.rows.map(r => r.grade), type: "histogram", xbins: { start: 0, end: 100, size: 10 }
  //   Draw it into the element with id "chart-spread" using Plotly.react
}

function drawTable() {
  const term = filterInput.value.trim().toLowerCase();
  tableBody.replaceChildren();
  for (const r of latestRows) {
    if (term && !r.name.toLowerCase().includes(term)) continue;
    const tr = document.createElement("tr");
    for (const value of [r.name, r.subject, r.grade]) {
      const td = document.createElement("td");
      td.textContent = value;
      tr.appendChild(td);
    }
    if (r.grade < Number(passMarkInput.value)) tr.lastChild.classList.add("fail");
    tableBody.appendChild(tr);
  }
}

subjectSelect.addEventListener("change", refresh);
passMarkInput.addEventListener("input", () => {
  passMarkOut.textContent = passMarkInput.value;
  refresh();
});
filterInput.addEventListener("input", drawTable);

// Start: fill the subject drop-down from the API, then draw everything
async function start() {
  const subjects = await (await fetch("/api/subjects")).json();
  subjectSelect.appendChild(new Option("All subjects", ""));
  for (const s of subjects) subjectSelect.appendChild(new Option(s, s));
  refresh();
}

start();
