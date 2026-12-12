// Shared by all screens: main menu, AI status and a small helper to call the API.
const SCREENS = [["events.html", "Events"], ["generate.html", "Generate"],
                 ["dataset.html", "Dataset"], ["quality.html", "Quality Check"]];

function drawMenu() {
  const here = location.pathname.split("/").pop();
  const links = SCREENS.map(([file, name]) =>
    `<a href="/static/${file}" class="${file === here ? "active" : ""}">${name}</a>`).join("");
  document.body.insertAdjacentHTML("afterbegin",
    `<nav><a class="title" href="/static/index.html">SIDGS</a>${links}<span class="status" id="ai-status"></span></nav>`);
  api("/api/status").then(s => {
    document.getElementById("ai-status").textContent = s.use_real_ai
      ? `REAL AI ON - images used on this computer: ${s.images_used} / ${s.image_limit}`
      : "Placeholder images (no API use)";
  }).catch(() => {});
}

// Calls the API; throws an Error with the server's short message if it fails.
async function api(url, options = {}) {
  const response = await fetch(url, options);
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.error || data.detail || `Error ${response.status}`);
  return data;
}

function show(id, html) { document.getElementById(id).innerHTML = html; }
function showError(id, error) { show(id, `<span class="error">${error.message}</span>`); }
function esc(text) { return String(text ?? "").replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c])); }

document.addEventListener("DOMContentLoaded", drawMenu);
