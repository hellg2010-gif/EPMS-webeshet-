/**
 * AURION EPMS Companion – Progressive Web App shell
 * Offline-first. Role-based views. Content can be refreshed from remote when online.
 * This is the presentation layer; core scoring engines remain in the Python companion
 * or can later be ported / called via a thin local API.
 */

const STORAGE_KEY = "aurion_epms_session";
const MANIFEST_URL = "https://aurionglobal.online/epms/version.json";

// Simple demo users (mirrors CLI defaults). In production these would come from
// a local IndexedDB or a Bank-controlled auth endpoint.
const USERS = {
  admin:      { password: "aurion2026", role: "admin", name: "System Admin" },
  worker:     { password: "worker123", role: "worker", name: "Demo Worker" },
  supervisor: { password: "super123", role: "supervisor", name: "Amina Hassan" },
  ceo:        { password: "ceo2026", role: "executive", name: "CEO / Senior Leadership" },
};

function $(id) { return document.getElementById(id); }

function setOnlineStatus() {
  const el = $("conn-status");
  if (navigator.onLine) {
    el.textContent = "Online";
    el.className = "status online";
  } else {
    el.textContent = "Offline – using cached content";
    el.className = "status offline";
  }
}

window.addEventListener("online", setOnlineStatus);
window.addEventListener("offline", setOnlineStatus);
setOnlineStatus();

function show(view) {
  $("login-view").classList.toggle("active", view === "login");
  $("app-view").classList.toggle("active", view === "app");
}

function restoreSession() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return null;
    return JSON.parse(raw);
  } catch {
    return null;
  }
}

function saveSession(user) {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(user));
}

function clearSession() {
  localStorage.removeItem(STORAGE_KEY);
}

function renderApp(user) {
  $("welcome").textContent = `Welcome, ${user.name}`;
  $("role-label").textContent = `Role: ${user.role} · All practice data stays on this device`;
  show("app");
}

// Login
$("login-form").addEventListener("submit", (e) => {
  e.preventDefault();
  const username = $("username").value.trim().toLowerCase();
  const password = $("password").value;
  const record = USERS[username];
  if (record && record.password === password) {
    const user = { username, name: record.name, role: record.role };
    saveSession(user);
    renderApp(user);
  } else {
    alert("Invalid credentials");
  }
});

$("btn-logout").addEventListener("click", () => {
  clearSession();
  show("login");
});

// Module cards (placeholder content – real engines live in the Python companion)
document.querySelectorAll(".role-card").forEach((card) => {
  card.addEventListener("click", () => {
    document.querySelectorAll(".role-card").forEach((c) => c.classList.remove("active"));
    card.classList.add("active");
    const mod = card.dataset.mod;
    const area = $("content-area");
    const titles = {
      goals: "Goal Cascading Engine",
      feedback: "Feedback & Coaching Coach",
      competency: "Competency Assessment",
      succession: "Succession Readiness & Risk",
      learning: "Learning & Micro-learning",
      dashboard: "Executive Dashboard",
    };
    area.innerHTML = `
      <h2>${titles[mod] || mod}</h2>
      <p>This PWA shell demonstrates the offline-first architecture described in the Technical Build Spec.</p>
      <p>Full interactive engines currently run in the Python CLI companion (<code>python main.py</code>). 
      The next evolution ports the same rule engines into pure JavaScript so the PWA becomes fully self-contained.</p>
      <p style="margin-top:0.75rem;color:var(--accent)">Selected: <strong>${mod}</strong></p>
    `;
  });
});

// Update check
$("btn-update").addEventListener("click", async () => {
  const status = $("update-status");
  status.textContent = "Checking remote manifest…";
  try {
    const resp = await fetch(MANIFEST_URL, { cache: "no-store" });
    if (!resp.ok) throw new Error("HTTP " + resp.status);
    const data = await resp.json();
    status.textContent = `Remote version: ${data.version || "unknown"} · ${data.notes || ""}`;
  } catch (err) {
    status.textContent = `Offline or no manifest yet (${err.message}). Continuing with local content.`;
  }
});

// Boot
const session = restoreSession();
if (session) {
  renderApp(session);
} else {
  show("login");
}
