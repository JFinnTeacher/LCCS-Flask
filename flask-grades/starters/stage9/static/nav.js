// One shared navigation bar for every page, so we only edit it in one place.
// (Flask templates do this job on the server. Here we do it in the browser.)
const pages = [
  ["index.html", "Grade Book"],
  ["analytics.html", "Analytics"],
  ["insights.html", "Survey Insights"],
];
const nav = document.getElementById("nav");
const here = location.pathname.split("/").pop() || "index.html";
for (const [href, label] of pages) {
  const a = document.createElement("a");
  a.href = href;
  a.textContent = label;
  if (href === here) a.setAttribute("aria-current", "page");
  nav.appendChild(a);
}
