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
  const trace = {
    x: d.subjects.map(s => s.subject),
    y: d.subjects.map(s => s.average),
    type: "bar",
    // Bars below the pass mark turn red
    marker: { color: d.subjects.map(s => (s.average < d.pass_mark ? "#c0392b" : "#1b6ca8")) },
    hovertemplate: "%{x}<br>Average %{y}<extra></extra>",
  };
  const layout = {
    title: "Average grade by subject",
    yaxis: { title: "Average %", range: [0, 100] },
    shapes: [{ type: "line", xref: "paper", x0: 0, x1: 1, y0: d.pass_mark, y1: d.pass_mark,
               line: { color: "#555", dash: "dash" } }],
  };
  Plotly.react("chart-averages", [trace], layout, { responsive: true });
}

function drawSpread(d) {
  const trace = {
    x: d.rows.map(r => r.grade),
    type: "histogram",
    xbins: { start: 0, end: 100, size: 10 },
    marker: { color: "#1b6ca8" },
  };
  const layout = {
    title: "Spread of grades",
    xaxis: { title: "Grade %", range: [0, 100] },
    yaxis: { title: "Number of results" },
  };
  Plotly.react("chart-spread", [trace], layout, { responsive: true });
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
