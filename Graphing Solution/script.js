// Lists to store the data
let days = [];
let hours = [];
let schoolDays = [];

// Run this code when the form is submitted
document.getElementById("dataForm").addEventListener("submit", function (event) {
    event.preventDefault();   // stop the page from reloading

    // Read the values from the form
    let day = document.getElementById("dayInput").value;
    let hrs = Number(document.getElementById("hoursInput").value);
    let isSchoolDay = document.getElementById("schoolDay").checked;

    // Store them in the lists
    days.push(day);
    hours.push(hrs);
    schoolDays.push(isSchoolDay);

    drawGraph();     // update the graph
    this.reset();    // clear the form for the next entry
});

function drawGraph() {
    // Choose a colour for each bar using a loop and a condition
    let target = Number(document.getElementById("targetInput").value);
    let colours = [];
    let dayTypes = [];
    for (let i = 0; i < schoolDays.length; i++) {
        if (hours[i] > target) {
            colours.push("crimson");
        } else if (schoolDays[i] === true) {
            colours.push("royalblue");
            dayTypes.push("School Day");
        } else {
            colours.push("orange");
            dayTypes.push("Not a School Day");
        }
    }

    function showStats() {
        let total = 0;
        let maxIndex = 0;

        for (let i = 0; i < hours.length; i++) {
            total = total + hours[i];
            if (hours[i] > hours[maxIndex]) {
                maxIndex = i;
            }
        }

        document.getElementById("stats").innerText = `Total: ${total} hours over ${days.length} days. Highest: ${days[maxIndex]}(${hours[maxIndex]} hours). `;
    }

    // The data: one trace
    let trace = {
        x: days,
        y: hours,
        type: "bar",
        marker: { color: colours },
        customdata: dayTypes,
        hovertemplate: "%{x}<br>%{y} hours<br>%{customdata}<extra></extra>"
    };

    // The layout: title and axis labels
    let layout = {
        title: "Daily Screen Time (blue = school day, orange = not)",
        xaxis: { title: "Day" },
        yaxis: { title: "Hours" },
        shapes: [{
            type: "line",
            xref: "paper",
            x0: 0,
            x1: 1,
            y0: target,
            y1: target,
            line: { color: "red", dash: "dash" }
        }]

    };

    // Draw it in the div with id="graph"
    Plotly.newPlot("graph", [trace], layout);
    document.getElementById("targetInput").addEventListener("input", drawGraph);
    document.getElementById("targetInput").addEventListener("input", showStats);
}
