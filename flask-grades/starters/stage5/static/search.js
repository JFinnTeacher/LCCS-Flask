// search.js: talks to the Flask JSON routes using fetch() and draws a Plotly chart.

const form = document.getElementById("search-form");
const input = document.getElementById("searchname");
const responseBox = document.getElementById("response");
const suggestions = document.getElementById("student-names");

// 1. On page load, fill the <datalist> so the browser offers name suggestions.
async function loadSuggestions() {
  const res = await fetch("/api/students");
  const names = await res.json();
  for (const name of names) {
    const option = document.createElement("option");
    option.value = name;
    suggestions.appendChild(option);
  }
}

// 2. Ask the server for one student's grades. A 404 is a normal answer here ("no such student"),
//    so we return it as data instead of throwing an error.
async function searchStudent(name) {
  const res = await fetch("/api/students/" + encodeURIComponent(name));
  const body = await res.json();
  return res.ok ? { found: true, ...body } : { found: false, error: body.error };
}

// 3. Show the text results. We use textContent so that typed text
//    can never be treated as HTML.
function showResults(data) {
  responseBox.replaceChildren();
  if (!data.found) {
    const p = document.createElement("p");
    p.textContent = data.error;
    responseBox.appendChild(p);
    Plotly.purge("graph");
    return;
  }
  const heading = document.createElement("h2");
  heading.textContent = data.name;
  responseBox.appendChild(heading);

  const list = document.createElement("ul");
  for (const g of data.grades) {
    const li = document.createElement("li");
    li.textContent = `${g.subject}: ${g.grade}`;
    list.appendChild(li);
  }
  responseBox.appendChild(list);
}

// 4. Draw the bar chart.
function drawChart(data) {
  if (!data.found) return;
  const trace = {
    x: data.grades.map(g => g.subject),
    y: data.grades.map(g => g.grade),
    type: "bar",
    marker: { color: data.grades.map(g => (g.grade < 40 ? "#c0392b" : "#1b6ca8")) },
  };
  const layout = {
    title: `Grades for ${data.name}`,
    xaxis: { title: "Subject" },
    yaxis: { title: "Grade %", range: [0, 100] },
  };
  Plotly.newPlot("graph", [trace], layout, { responsive: true });
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();               // stop the normal page reload
  const data = await searchStudent(input.value.trim());
  showResults(data);
  drawChart(data);
});

loadSuggestions();
