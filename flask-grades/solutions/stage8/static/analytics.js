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
  const trace = {
    x: bands.map(b => b.label),
    y: bands.map(b => b.count),
    type: "bar",
    marker: { color: "#1b6ca8" },
  };
  Plotly.react("chart-bands", [trace], {
    title: "How many students in each grade band",
    xaxis: { title: "Grade band (%)" },
    yaxis: { title: "Frequency", dtick: 1 },
  }, { responsive: true });
}

function drawSubjects(items) {
  const trace = {
    x: items.map(i => i.subject),
    y: items.map(i => i.mean),
    type: "bar",
    marker: { color: "#2e8b57" },
    text: items.map(i => `n = ${i.count}`),
  };
  Plotly.react("chart-subjects", [trace], {
    title: "Mean grade by subject",
    yaxis: { title: "Mean grade (%)", range: [0, 100] },
  }, { responsive: true });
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
