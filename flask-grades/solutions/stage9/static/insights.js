const statusBox = document.getElementById("status");

const LOG_LABELS = [
  ["raw_rows", "Rows in the raw file"],
  ["duplicate", "Removed: duplicate student"],
  ["missing_homework", "Removed: homework time missing or unreadable"],
  ["homework_outlier", "Removed: homework time too high (typing error)"],
  ["missing_grade", "Removed: grade missing or unreadable"],
  ["grade_out_of_range", "Removed: grade outside 0 to 100"],
  ["clean_rows", "Rows kept for analysis"],
];

async function load() {
  const res = await fetch("/api/survey");
  const d = await res.json();
  if (!res.ok) throw new Error(d.error || "Could not load the survey.");
  showLog(d.log);
  drawScatter(d);
  drawGroups(d.groups);
  showFindings(d);
}

function showLog(log) {
  const body = document.getElementById("log-body");
  body.replaceChildren();
  for (const [key, label] of LOG_LABELS) {
    const tr = body.insertRow();
    tr.insertCell().textContent = label;
    tr.insertCell().textContent = log[key];
  }
}

function drawScatter(d) {
  const points = {
    x: d.points.map(p => p.homework_hours),
    y: d.points.map(p => p.maths_grade),
    mode: "markers",
    type: "scatter",
    name: "Student",
    text: d.points.map(p => p.student_id),
    hovertemplate: "%{text}<br>%{x} h, grade %{y}<extra></extra>",
    marker: { color: "#1b6ca8", size: 9 },
  };
  const t = d.trend;
  const line = {
    x: [t.x0, t.x1],
    y: [t.slope * t.x0 + t.intercept, t.slope * t.x1 + t.intercept],
    mode: "lines",
    name: "Trend line",
    line: { color: "#c0392b", width: 3 },
  };
  Plotly.react("chart-scatter", [points, line], {
    title: "Homework per night against Maths grade",
    xaxis: { title: "Homework (hours per night)" },
    yaxis: { title: "Maths grade (%)", range: [0, 100] },
  }, { responsive: true });
}

function drawGroups(groups) {
  const bar = {
    x: groups.map(g => g.label),
    y: groups.map(g => g.mean_grade),
    type: "bar",
    marker: { color: "#2e8b57" },
    text: groups.map(g => `n = ${g.count}`),
  };
  Plotly.react("chart-groups", [bar], {
    title: "Mean Maths grade by homework time",
    yaxis: { title: "Mean grade (%)", range: [0, 100] },
  }, { responsive: true });
}

function showFindings(d) {
  document.getElementById("stat-r").textContent = d.correlation;
  document.getElementById("stat-mean").textContent = d.summary.mean_grade;
  document.getElementById("stat-median").textContent = d.summary.median_grade;
  document.getElementById("stat-trend").textContent =
    `+${d.trend.slope} marks per extra hour`.replace("+-", "-");
  document.getElementById("finding").textContent =
    `Across ${d.log.clean_rows} students there is a ${d.correlation_text} (r = ${d.correlation}) ` +
    `between homework time and Maths grade. On average each extra hour of nightly homework goes ` +
    `with about ${d.trend.slope} extra marks.`;
}

load().catch(e => {
  statusBox.textContent = e.message;
  statusBox.className = "status error";
});
