// nav.js: the menu bar. Every page needs the same menu, so we write it once here
// and each page loads this file. Add a page to the list and it appears everywhere.
const pages = [
  ["index.html", "Home"],
  ["add.html", "Add grade"],
  ["grades.html", "All grades"],
  ["search.html", "Search"],
  ["dashboard.html", "Dashboard"],
];

const nav = document.getElementById("nav");
const here = location.pathname.split("/").pop() || "index.html";
for (const [href, label] of pages) {
  const a = document.createElement("a");
  a.href = "/" + href;                       // the leading slash matters, see the notes on /student/Jane
  a.textContent = label;
  if (href === here) a.setAttribute("aria-current", "page");
  nav.appendChild(a);
}
