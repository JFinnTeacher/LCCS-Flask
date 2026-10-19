// search.js: talks to the Flask JSON routes using fetch() and draws a Plotly chart.

const form = document.getElementById("search-form");
const input = document.getElementById("searchname");
const responseBox = document.getElementById("response");
const suggestions = document.getElementById("student-names");

// 1. On page load, fill the <datalist> so the browser offers name suggestions.
async function loadSuggestions() {
  // TODO 4: const res = await fetch("/api/students");   then   const names = await res.json();
  // TODO 5: for each name create an <option>, set option.value = name, and append it to `suggestions`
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
  responseBox.replaceChildren();          // clears the old results
  if (!data.found) {
    // TODO 6: add a <p> showing data.error, and call Plotly.purge("graph") to clear the old chart, then return
    //         Use element.textContent. If someone types a tag into the box it must stay as plain text.
    return;
  }
  // TODO 7: add an <h2> with data.name and a <ul> with one <li> per grade:  "Maths: 85"
}

// 4. Draw the bar chart.
function drawChart(data) {
  if (!data.found) return;
  // TODO 8: build a trace {x: [...subjects], y: [...grades], type: "bar"}
  //         Hint: data.grades.map(g => g.subject)
  // TODO 9: build a layout with a title and axis titles (y range 0 to 100)
  // TODO 10: Plotly.newPlot("graph", [trace], layout, { responsive: true });
  // STRETCH: colour bars below 40 red using marker: { color: [...] }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();               // stop the normal page reload
  const data = await searchStudent(input.value.trim());
  showResults(data);
  drawChart(data);
});

loadSuggestions();
