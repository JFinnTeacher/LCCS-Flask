// add.js: shows the message Flask sent back and re-fills the form after a mistake.
// Flask redirects here with the details in the address, e.g.
//   /add.html?status=saved&message=Saved+Maths+grade+of+85+for+Jane.

const params = new URLSearchParams(location.search);
const box = document.getElementById("message");

if (params.get("message")) {
  box.textContent = params.get("message");          // textContent: the address can contain anything
  box.className = "flash " + (params.get("status") === "saved" ? "success" : "error");
}

// After a mistake the form keeps what the user typed
for (const field of ["name", "subject", "grade"]) {
  if (params.has(field)) document.getElementById(field).value = params.get(field);
}

// Tidy the address so a page refresh does not show the old message again
if (location.search) history.replaceState(null, "", "/add.html");
