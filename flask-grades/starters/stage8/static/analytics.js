const subjectSelect = document.getElementById("subject");
const statusBox = document.getElementById("status");

async function getJSON(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error("Could not load " + url);
  return res.json();
}

async function loadSubjects() {
  const options = await getJSON("/api/options");
  subjectSelect.appendChild(new Option("All subjects", ""));
  for (const name of options.subjects) subjectSelect.appendChild(new Option(name, name));
}

function show(id, value) {
  document.getElementById(id).textContent = value === null || value === undefined ? "-" : value;
}

async function refresh() {
  try {
    const d = await getJSON("/api/analytics?subject=" + encodeURIComponent(subjectSelect.value));
    statusBox.textContent = "";
    show("stat-count", d.count);
    show("stat-mean", d.mean);
    show("stat-median", d.median);
    show("stat-mode", d.count === 0 ? null : (d.mode.length ? d.mode.join(", ") : "None"));
    drawBands(d.bands);
    drawSubjects(d.by_subject);
    drawFrequencyTable(d.bands);
  } catch (e) {
    statusBox.textContent = e.message;
    statusBox.className = "status error";
  }
}

function drawBands(bands) {
  // TODO 7: a Plotly bar chart of how many grades fall in each band.
  //   trace = { x: bands.map(b => b.label), y: bands.map(b => b.count), type: "bar" }
  //   Plotly.react("chart-bands", [trace], { title: "...", xaxis: {title: "..."}, yaxis: {title: "Frequency", dtick: 1} }, { responsive: true });
}

function drawSubjects(items) {
  // TODO 8: a bar chart of mean grade for each subject (items is [{subject, mean, count}, ...]).
  //   Draw it into the element with id "chart-subjects". Fix the y range to [0, 100] so bars are not misleading.
  //   STRETCH: show "n = count" on each bar using the text property.
}

function drawFrequencyTable(bands) {
  const body = document.getElementById("freq-body");
  body.replaceChildren();
  for (const b of bands) {
    const tr = body.insertRow();
    tr.insertCell().textContent = b.label;
    tr.insertCell().textContent = b.count;
  }
}

subjectSelect.addEventListener("change", refresh);
loadSubjects().then(refresh);
