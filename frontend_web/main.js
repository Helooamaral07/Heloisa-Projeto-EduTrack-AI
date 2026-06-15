/* ===================== EduTrack AI — SPA ===================== */
const API = window.location.origin;

const state = {
  token: localStorage.getItem("edutrack_token") || "",
  user: JSON.parse(localStorage.getItem("edutrack_user") || "null"),
  theme: localStorage.getItem("edutrack_theme") || "light",
  view: "dashboard",
  subjects: [],
  charts: {},
};

const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));
const esc = (s) =>
  String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

const STATUS_LABEL = { pending: "Pendente", in_progress: "Em progresso", completed: "Concluída" };

/* ===================== Ícones (SVG) ===================== */
const ICONS = {
  cap: '<path d="M22 10 12 5 2 10l10 5 10-5Z"/><path d="M6 12v5c0 1.2 2.7 3 6 3s6-1.8 6-3v-5"/><path d="M22 10v5.5"/>',
  target: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.6"/>',
  sparkle: '<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/>',
  shield: '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>',
  mail: '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7.5 9 6 9-6"/>',
  lock: '<rect x="4" y="11" width="16" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
  key: '<circle cx="7.5" cy="15.5" r="4.5"/><path d="m11 12 9-9"/><path d="m16 4 3 3"/>',
  grid: '<rect x="3" y="3" width="8" height="8" rx="1.5"/><rect x="13" y="3" width="8" height="5" rx="1.5"/><rect x="13" y="10.5" width="8" height="10.5" rx="1.5"/><rect x="3" y="13" width="8" height="8" rx="1.5"/>',
  book: '<path d="M3 5.5A2.5 2.5 0 0 1 5.5 3H11v16H5.5A2.5 2.5 0 0 0 3 21.5z"/><path d="M21 5.5A2.5 2.5 0 0 0 18.5 3H13v16h5.5A2.5 2.5 0 0 1 21 21.5z"/>',
  checks: '<path d="M3 7h10"/><path d="M3 12h10"/><path d="M3 17h6"/><path d="m15 16 2 2 4-4"/>',
  moon: '<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>',
  logout: '<path d="M15 4h3a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2h-3"/><path d="m10 17 5-5-5-5"/><path d="M15 12H3"/>',
  menu: '<path d="M4 6h16"/><path d="M4 12h16"/><path d="M4 18h16"/>',
  search: '<circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/>',
  plus: '<path d="M12 5v14"/><path d="M5 12h14"/>',
  edit: '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/>',
  trash: '<path d="M3 6h18"/><path d="M8 6V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6"/><path d="M10 11v6"/><path d="M14 11v6"/>',
  check: '<path d="m20 6-11 11-5-5"/>',
  alert: '<path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
  info: '<circle cx="12" cy="12" r="9"/><path d="M12 11v5"/><path d="M12 8h.01"/>',
  lightbulb: '<path d="M9 18h6"/><path d="M10 22h4"/><path d="M12 2a7 7 0 0 0-4 12.7c.6.5 1 1.3 1 2.1h6c0-.8.4-1.6 1-2.1A7 7 0 0 0 12 2z"/>',
  trending: '<path d="m3 17 6-6 4 4 8-8"/><path d="M17 7h4v4"/>',
  clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7.5V12l3 2"/>',
  clipboard: '<rect x="8" y="3" width="8" height="4" rx="1"/><path d="M8 5H6a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-2"/><path d="m9 14 2 2 4-4"/>',
  rocket: '<path d="M5 13c-1.5 1.5-2 5-2 5s3.5-.5 5-2"/><path d="M14.5 4.5C16 3 19 3 21 3c0 2 0 5-1.5 6.5L12 17l-5-5z"/><circle cx="15" cy="9" r="1.3"/>',
};

function svg(name) {
  return `<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICONS[name] || ""}</svg>`;
}
function hydrateIcons(root = document) {
  $$("[data-icon]", root).forEach((el) => { el.innerHTML = svg(el.dataset.icon); });
}

/* ===================== HTTP ===================== */
async function req(path, options = {}) {
  const headers = { ...(options.headers || {}) };
  if (options.body) headers["Content-Type"] = "application/json";
  if (state.token) headers["Authorization"] = `Bearer ${state.token}`;
  const res = await fetch(`${API}${path}`, { ...options, headers });
  const text = await res.text();
  let data = {};
  try { data = text ? JSON.parse(text) : {}; } catch { data = { raw: text }; }
  if (!res.ok) {
    if (res.status === 401 && state.token) logout();
    throw new Error(data.detail || data.message || `Erro HTTP ${res.status}`);
  }
  return data;
}

/* ===================== Toasts ===================== */
function toast(msg, type = "success") {
  const el = document.createElement("div");
  el.className = `toast ${type}`;
  const ico = type === "success" ? "check" : type === "error" ? "alert" : "info";
  el.innerHTML = `<span class="t-ico">${svg(ico)}</span><span class="t-msg">${esc(msg)}</span>`;
  $("#toasts").appendChild(el);
  setTimeout(() => { el.style.opacity = "0"; setTimeout(() => el.remove(), 250); }, 3400);
}

/* ===================== Tema ===================== */
function applyTheme() {
  document.documentElement.setAttribute("data-theme", state.theme);
  localStorage.setItem("edutrack_theme", state.theme);
}
function toggleTheme() {
  state.theme = state.theme === "light" ? "dark" : "light";
  applyTheme();
  if (state.view === "dashboard") renderDashboard();
}

/* ===================== Auth ===================== */
function setScreens() {
  const authed = !!state.token;
  $("#authScreen").classList.toggle("hidden", authed);
  $("#appScreen").classList.toggle("hidden", !authed);
  if (authed && state.user) {
    $("#userEmail").textContent = state.user.email;
    $("#userAvatar").textContent = (state.user.email[0] || "U").toUpperCase();
  }
}
function saveSession(data) {
  state.token = data.token;
  state.user = data.user;
  localStorage.setItem("edutrack_token", state.token);
  localStorage.setItem("edutrack_user", JSON.stringify(state.user));
}
function logout() {
  state.token = ""; state.user = null;
  localStorage.removeItem("edutrack_token");
  localStorage.removeItem("edutrack_user");
  setScreens();
}
function switchAuthTab(tab) {
  $$(".tab").forEach((t) => t.classList.toggle("active", t.dataset.authTab === tab));
  $("#loginForm").classList.toggle("hidden", tab !== "login");
  $("#registerForm").classList.toggle("hidden", tab !== "register");
  $("#recoverForm").classList.toggle("hidden", tab !== "recover");
}

async function doLogin(e) {
  e.preventDefault();
  try {
    const email = $("#logEmail").value.trim();
    const password = $("#logPass").value;
    if (!email || !password) throw new Error("Preencha email e senha.");
    const data = await req("/auth/login", { method: "POST", body: JSON.stringify({ email, password }) });
    saveSession(data);
    enterApp();
    toast("Bem-vindo de volta!");
  } catch (err) { toast(err.message, "error"); }
}

async function doRegister(e) {
  e.preventDefault();
  try {
    const email = $("#regEmail").value.trim();
    const password = $("#regPass").value;
    if (!email || !password) throw new Error("Preencha email e senha.");
    if (password.length < 6) throw new Error("A senha precisa de ao menos 6 caracteres.");
    await req("/auth/register", { method: "POST", body: JSON.stringify({ email, password }) });
    // Não loga automaticamente: leva para o login.
    $("#regEmail").value = ""; $("#regPass").value = "";
    switchAuthTab("login");
    $("#logEmail").value = email;
    $("#logPass").focus();
    toast("Conta criada! Faça login para continuar.");
  } catch (err) { toast(err.message, "error"); }
}

async function doForgot() {
  try {
    const email = $("#fpEmail").value.trim();
    if (!email) throw new Error("Informe o email.");
    const data = await req("/auth/forgot-password", { method: "POST", body: JSON.stringify({ email }) });
    const info = $("#recoverInfo");
    if (data.delivery === "local" && data.reset_token) {
      $("#rpToken").value = data.reset_token;
      info.innerHTML = `${svg("info")}<div><strong>Modo local (sem servidor de e-mail).</strong> Em produção este token seria enviado ao seu e-mail. Use o token abaixo:<br/><code>${esc(data.reset_token)}</code></div>`;
    } else {
      info.innerHTML = `${svg("mail")}<div>${esc(data.message || "Se o e-mail existir, enviaremos as instruções.")}</div>`;
    }
    info.classList.remove("hidden");
    $("#resetFields").classList.remove("hidden");
  } catch (err) { toast(err.message, "error"); }
}

async function doReset(e) {
  e.preventDefault();
  try {
    const email = $("#fpEmail").value.trim();
    const token = $("#rpToken").value.trim();
    const new_password = $("#rpPass").value;
    if (!email || !token || !new_password) throw new Error("Preencha email, token e nova senha.");
    await req("/auth/reset-password", { method: "POST", body: JSON.stringify({ email, token, new_password }) });
    toast("Senha redefinida! Faça login.");
    switchAuthTab("login");
    $("#logEmail").value = email;
  } catch (err) { toast(err.message, "error"); }
}

/* ===================== Router ===================== */
const VIEW_TITLES = { dashboard: "Dashboard", subjects: "Disciplinas", tasks: "Tarefas" };

function navigate(view) {
  state.view = view;
  $$(".nav-item[data-view]").forEach((b) => b.classList.toggle("active", b.dataset.view === view));
  $("#viewTitle").textContent = VIEW_TITLES[view] || "";
  $("#appScreen").classList.remove("nav-open");
  renderView();
}
function renderView() {
  if (state.view === "subjects") return renderSubjects();
  if (state.view === "tasks") return renderTasks();
  return renderDashboard();
}
function loadingCard() {
  return `<div class="card"><div class="skeleton" style="height:18px;width:38%;margin-bottom:14px;"></div>
    <div class="skeleton" style="height:64px;margin-bottom:10px;"></div><div class="skeleton" style="height:64px;"></div></div>`;
}
async function enterApp() { setScreens(); navigate("dashboard"); }

/* ===================== Dados ===================== */
async function fetchSubjects(search) {
  const qs = search ? `?search=${encodeURIComponent(search)}` : "";
  const data = await req(`/subjects${qs}`);
  state.subjects = data.items || [];
  return state.subjects;
}
function subjectName(id) {
  const s = state.subjects.find((x) => x.id === id);
  return s ? s.name : id;
}

/* ===================== Dashboard (com Insights) ===================== */
async function renderDashboard() {
  const c = $("#content");
  c.innerHTML = `<div class="view-head"><div><h2>Visão geral</h2><p>Seu progresso acadêmico em um só lugar.</p></div></div>${loadingCard()}`;
  try {
    const [progress] = await Promise.all([req("/dashboard/progress"), fetchSubjects()]);
    const subs = progress.subjects || [];
    const totalTasks = subs.reduce((a, s) => a + (s.total_tasks || 0), 0);
    const completed = subs.reduce((a, s) => a + (s.completed_tasks || 0), 0);

    const kpis = `<div class="grid kpi-grid">
      ${kpiCard("trending", "Progresso ponderado", `${progress.weighted_progress_percent ?? 0}<small>%</small>`)}
      ${kpiCard("target", "Progresso médio", `${progress.overall_progress_percent ?? 0}<small>%</small>`)}
      ${kpiCard("book", "Disciplinas", String(subs.length))}
      ${kpiCard("check", "Tarefas concluídas", `${completed}<small>/${totalTasks}</small>`)}
    </div>`;

    let body;
    if (subs.length === 0) {
      body = `<div class="card"><div class="empty"><span class="empty-ic">${svg("rocket")}</span>
        <h3>Comece criando uma disciplina</h3>
        <p>Cadastre suas matérias e tarefas para acompanhar o progresso e gerar insights.</p>
        <button class="btn" onclick="navigate('subjects')">${svg("plus")} Nova disciplina</button></div></div>`;
    } else {
      const rows = subs.map((s) => `
        <div class="progress-row"><div class="progress-top"><span class="name">${esc(s.subject_name)}</span>
          <span class="meta">${s.completed_tasks}/${s.total_tasks} · ${s.progress_percent}%</span></div>
          <div class="bar"><span style="width:${s.progress_percent}%"></span></div></div>`).join("");
      body = `
        <div class="grid cols-2" style="margin-top:18px;">
          <div class="card pad-lg">${cardHead("checks", "Progresso por disciplina")}${rows}</div>
          <div class="card pad-lg">${cardHead("clock", "Tempo gasto por disciplina (min)")}
            <div style="position:relative;height:262px;"><canvas id="chartTime"></canvas></div></div>
        </div>
        <div class="grid cols-2" style="margin-top:18px;">
          <div class="card pad-lg">${cardHead("trending", "Conclusão por disciplina (%)")}
            <div style="position:relative;height:262px;"><canvas id="chartProgress"></canvas></div></div>
          <div class="card pad-lg">${cardHead("target", "Distribuição de tarefas")}
            <div style="position:relative;height:262px;"><canvas id="chartStatus"></canvas></div></div>
        </div>`;
    }

    const insights = `<div class="card pad-lg" style="margin-top:18px;">
      <div class="card-head">${headIc("sparkle")}<h3>Insights com IA</h3>
        <div class="head-action"><button class="btn btn-ghost btn-sm" id="refreshInsights">${svg("sparkle")} Gerar insights</button></div></div>
      <div id="dashInsights">${loadingCard()}</div></div>`;

    c.innerHTML = `<div class="view-head"><div><h2>Visão geral</h2><p>Seu progresso acadêmico em um só lugar.</p></div>
      <button class="btn" onclick="openSubjectModal()">${svg("plus")} Nova disciplina</button></div>${kpis}${body}${insights}`;
    hydrateIcons(c);

    if (subs.length) drawDashboardCharts(progress, subs, totalTasks, completed);
    $("#refreshInsights").onclick = loadInsights;
    loadInsights();
  } catch (err) {
    c.innerHTML = errorCard(err.message);
    hydrateIcons(c);
  }
}

function kpiCard(icon, label, value) {
  return `<div class="card kpi"><span class="icon">${svg(icon)}</span><span class="label">${label}</span><span class="value">${value}</span></div>`;
}
function cardHead(icon, title, action = "") {
  return `<div class="card-head">${headIc(icon)}<h3>${esc(title)}</h3>${action ? `<div class="head-action">${action}</div>` : ""}</div>`;
}
function headIc(icon) { return `<span class="h-ic">${svg(icon)}</span>`; }
function errorCard(msg) { return `<div class="card"><div class="empty"><span class="empty-ic">${svg("alert")}</span><p>${esc(msg)}</p></div></div>`; }

async function loadInsights() {
  const box = $("#dashInsights");
  if (!box) return;
  box.innerHTML = loadingCard();
  try {
    const data = await req("/insights");
    const srcMap = {
      ai: `<span class="source-badge ai">${svg("sparkle")} Gerado por IA</span>`,
      heuristic: `<span class="source-badge heuristic">${svg("info")} Heurística local</span>`,
      none: `<span class="source-badge none">${svg("info")} Sem dados</span>`,
    };
    const recs = (data.recommendations || []).map((r) =>
      `<div class="rec"><span class="rec-ico">${svg("lightbulb")}</span><p>${esc(r)}</p></div>`).join("");
    const items = data.items || [];
    let table = "";
    if (items.length) {
      const rows = items.map((m) => {
        const d = m.delta_percent;
        const color = d > 0 ? "var(--danger)" : d < 0 ? "var(--success)" : "var(--text-muted)";
        return `<tr><td><strong>${esc(m.subject_name)}</strong></td><td>${m.estimated_minutes} min</td>
          <td>${m.actual_minutes} min</td><td style="color:${color};font-weight:700;">${d > 0 ? "+" : ""}${d}%</td></tr>`;
      }).join("");
      table = `<div class="table-wrap" style="margin-top:16px;"><table>
        <thead><tr><th>Disciplina</th><th>Estimado</th><th>Real</th><th>Desvio</th></tr></thead><tbody>${rows}</tbody></table></div>`;
    }
    box.innerHTML = `<div style="display:flex;justify-content:flex-end;margin-bottom:12px;">${srcMap[data.source] || ""}</div>
      <div class="rec-list">${recs || '<p style="color:var(--text-muted)">Sem recomendações.</p>'}</div>${table}
      ${data.source === "heuristic" ? `<div class="callout" style="margin-top:16px;">${svg("info")}<div>Configure <code>ANTHROPIC_API_KEY</code> no arquivo <code>.env</code> para gerar recomendações com IA real.</div></div>` : ""}`;
    hydrateIcons(box);
  } catch (err) { box.innerHTML = errorCard(err.message); hydrateIcons(box); }
}

function chartColors() {
  const cs = getComputedStyle(document.documentElement);
  return {
    text: cs.getPropertyValue("--text-muted").trim() || "#6b5d80",
    grid: cs.getPropertyValue("--border").trim() || "#ebe2f6",
    primary: cs.getPropertyValue("--primary").trim() || "#8b5cf6",
    accent: cs.getPropertyValue("--accent").trim() || "#ec4899",
  };
}
function destroyChart(k) { if (state.charts[k]) { state.charts[k].destroy(); delete state.charts[k]; } }

function drawDashboardCharts(progress, subs, totalTasks, completed) {
  if (typeof Chart === "undefined") return;
  const col = chartColors();
  Chart.defaults.color = col.text;
  Chart.defaults.font.family = "Inter, Segoe UI, sans-serif";

  const time = progress.time_spent_chart || [];
  destroyChart("time");
  state.charts.time = new Chart($("#chartTime"), {
    type: "bar",
    data: { labels: time.map((t) => t.subject_name), datasets: [{ data: time.map((t) => t.actual_minutes), backgroundColor: col.primary, borderRadius: 8, maxBarThickness: 46 }] },
    options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true, grid: { color: col.grid } }, x: { grid: { display: false } } } },
  });

  destroyChart("progress");
  state.charts.progress = new Chart($("#chartProgress"), {
    type: "bar",
    data: { labels: subs.map((s) => s.subject_name), datasets: [{ data: subs.map((s) => s.progress_percent), backgroundColor: col.accent, borderRadius: 8, maxBarThickness: 32 }] },
    options: { indexAxis: "y", responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } }, scales: { x: { beginAtZero: true, max: 100, grid: { color: col.grid } }, y: { grid: { display: false } } } },
  });

  const pending = subs.reduce((a, s) => a + (s.total_tasks - s.completed_tasks), 0);
  destroyChart("status");
  state.charts.status = new Chart($("#chartStatus"), {
    type: "doughnut",
    data: { labels: ["Concluídas", "Em aberto"], datasets: [{ data: [completed, pending], backgroundColor: [col.primary, col.grid], borderWidth: 0 }] },
    options: { responsive: true, maintainAspectRatio: false, cutout: "64%", plugins: { legend: { position: "bottom" } } },
  });
}

/* ===================== Disciplinas ===================== */
async function renderSubjects() {
  const c = $("#content");
  c.innerHTML = `<div class="view-head"><div><h2>Disciplinas</h2><p>Gerencie suas matérias.</p></div>
    <button class="btn" id="newSubject">${svg("plus")} Nova disciplina</button></div>
    <div class="toolbar"><div class="input-icon"><span>${svg("search")}</span><input id="subSearch" placeholder="Buscar por nome, professor ou descrição" /></div></div>
    <div id="subjectsBox">${loadingCard()}</div>`;
  hydrateIcons(c);
  $("#newSubject").onclick = () => openSubjectModal();
  $("#subSearch").oninput = debounce((e) => loadSubjectsTable(e.target.value), 300);
  loadSubjectsTable("");
}

async function loadSubjectsTable(search) {
  const box = $("#subjectsBox");
  try {
    const items = await fetchSubjects(search);
    if (!items.length) {
      box.innerHTML = `<div class="card"><div class="empty"><span class="empty-ic">${svg("book")}</span>
        <h3>Nenhuma disciplina ${search ? "encontrada" : "cadastrada"}</h3>
        <p>${search ? "Tente outro termo de busca." : "Crie sua primeira disciplina para começar."}</p>
        ${search ? "" : `<button class="btn" onclick="openSubjectModal()">${svg("plus")} Nova disciplina</button>`}</div></div>`;
      hydrateIcons(box); return;
    }
    const rows = items.map((s) => `
      <tr><td><strong>${esc(s.name)}</strong>${s.description ? `<div style="color:var(--text-soft);font-size:0.8rem;">${esc(s.description)}</div>` : ""}</td>
        <td>${esc(s.professor || "—")}</td><td>${s.load_hours ? esc(s.load_hours) + "h" : "—"}</td>
        <td>${esc(s.start_date || "—")} ${s.end_date ? "→ " + esc(s.end_date) : ""}</td>
        <td><div class="cell-actions">
          <button class="icon-btn btn-icon-only" title="Editar" onclick="openSubjectModal('${s.id}')">${svg("edit")}</button>
          <button class="icon-btn btn-icon-only" title="Excluir" onclick="deleteSubject('${s.id}','${esc(s.name)}')">${svg("trash")}</button>
        </div></td></tr>`).join("");
    box.innerHTML = `<div class="table-wrap"><table>
      <thead><tr><th>Disciplina</th><th>Professor</th><th>Carga</th><th>Período</th><th></th></tr></thead><tbody>${rows}</tbody></table></div>`;
    hydrateIcons(box);
  } catch (err) { box.innerHTML = errorCard(err.message); hydrateIcons(box); }
}

function openSubjectModal(id) {
  const s = id ? state.subjects.find((x) => x.id === id) : null;
  openModal({
    title: s ? "Editar disciplina" : "Nova disciplina",
    sub: "Preencha os dados da matéria.",
    body: `<div class="form-grid">
      <div class="field full"><label>Nome *</label><input id="f_name" value="${esc(s?.name || "")}" placeholder="Ex.: Python Avançado" /></div>
      <div class="field"><label>Professor</label><input id="f_prof" value="${esc(s?.professor || "")}" /></div>
      <div class="field"><label>Carga horária (h)</label><input id="f_load" type="number" min="0" value="${esc(s?.load_hours ?? "")}" /></div>
      <div class="field"><label>Data início</label><input id="f_start" type="date" value="${esc(s?.start_date || "")}" /></div>
      <div class="field"><label>Data fim</label><input id="f_end" type="date" value="${esc(s?.end_date || "")}" /></div>
      <div class="field full"><label>Descrição</label><textarea id="f_desc" placeholder="Sobre a disciplina">${esc(s?.description || "")}</textarea></div>
    </div>`,
    onSave: async () => {
      const payload = {
        name: $("#f_name").value.trim(),
        professor: $("#f_prof").value.trim() || null,
        load_hours: $("#f_load").value ? Number($("#f_load").value) : null,
        start_date: $("#f_start").value || null,
        end_date: $("#f_end").value || null,
        description: $("#f_desc").value.trim() || null,
      };
      if (!payload.name) throw new Error("Informe o nome da disciplina.");
      if (s) await req(`/subjects/${s.id}`, { method: "PUT", body: JSON.stringify(payload) });
      else await req("/subjects", { method: "POST", body: JSON.stringify(payload) });
      toast(s ? "Disciplina atualizada." : "Disciplina criada.");
      await refreshAfterSave();
    },
  });
}

async function deleteSubject(id, name) {
  if (!confirm(`Excluir "${name}" e suas tarefas?`)) return;
  try { await req(`/subjects/${id}`, { method: "DELETE" }); toast("Disciplina excluída."); await refreshAfterSave(); }
  catch (err) { toast(err.message, "error"); }
}

/* ===================== Tarefas ===================== */
async function renderTasks() {
  const c = $("#content");
  await fetchSubjects();
  const opts = state.subjects.map((s) => `<option value="${s.id}">${esc(s.name)}</option>`).join("");
  c.innerHTML = `<div class="view-head"><div><h2>Tarefas</h2><p>Acompanhe e atualize suas atividades.</p></div>
    <button class="btn" id="newTask">${svg("plus")} Nova tarefa</button></div>
    <div class="toolbar">
      <div class="input-icon"><span>${svg("search")}</span><input id="taskSearch" placeholder="Buscar por título" /></div>
      <select id="taskStatus"><option value="">Todos os status</option><option value="pending">Pendente</option><option value="in_progress">Em progresso</option><option value="completed">Concluída</option></select>
      <select id="taskSubject"><option value="">Todas as disciplinas</option>${opts}</select>
    </div><div id="tasksBox">${loadingCard()}</div>`;
  hydrateIcons(c);
  $("#newTask").onclick = () => {
    if (!state.subjects.length) return toast("Crie uma disciplina antes de adicionar tarefas.", "error");
    openTaskModal();
  };
  $("#taskSearch").oninput = debounce(loadTasksTable, 250);
  $("#taskStatus").onchange = loadTasksTable;
  $("#taskSubject").onchange = loadTasksTable;
  loadTasksTable();
}

async function loadTasksTable() {
  const box = $("#tasksBox");
  const p = new URLSearchParams();
  const q = $("#taskSearch")?.value.trim();
  const status = $("#taskStatus")?.value;
  const subject = $("#taskSubject")?.value;
  if (q) p.set("q", q);
  if (status) p.set("status", status);
  if (subject) p.set("subject_id", subject);
  try {
    const data = await req(`/academic_tasks?${p.toString()}`);
    const items = data.items || [];
    if (!items.length) {
      box.innerHTML = `<div class="card"><div class="empty"><span class="empty-ic">${svg("clipboard")}</span>
        <h3>Nenhuma tarefa encontrada</h3><p>Crie tarefas e registre o tempo estimado e real para gerar insights.</p></div></div>`;
      hydrateIcons(box); return;
    }
    const rows = items.map((t) => `
      <tr><td><strong>${esc(t.title)}</strong>${t.description ? `<div style="color:var(--text-soft);font-size:0.8rem;">${esc(t.description)}</div>` : ""}</td>
        <td>${esc(subjectName(t.subject_id))}</td>
        <td><span class="badge ${t.status}"><span class="dot"></span>${STATUS_LABEL[t.status] || t.status}</span></td>
        <td>${esc(t.due_date || "—")}</td><td>${t.estimated_minutes ?? "—"} / ${t.actual_minutes ?? "—"} min</td>
        <td><div class="cell-actions">
          ${t.status !== "completed" ? `<button class="icon-btn btn-icon-only" title="Concluir" onclick="completeTask('${t.id}')">${svg("check")}</button>` : ""}
          <button class="icon-btn btn-icon-only" title="Editar" onclick="openTaskModal('${t.id}')">${svg("edit")}</button>
          <button class="icon-btn btn-icon-only" title="Excluir" onclick="deleteTask('${t.id}','${esc(t.title)}')">${svg("trash")}</button>
        </div></td></tr>`).join("");
    box.innerHTML = `<div class="table-wrap"><table>
      <thead><tr><th>Tarefa</th><th>Disciplina</th><th>Status</th><th>Prazo</th><th>Estimado/Real</th><th></th></tr></thead><tbody>${rows}</tbody></table></div>`;
    hydrateIcons(box);
    state._tasks = items;
  } catch (err) { box.innerHTML = errorCard(err.message); hydrateIcons(box); }
}

function openTaskModal(id) {
  const t = id ? (state._tasks || []).find((x) => x.id === id) : null;
  const opts = state.subjects.map((s) => `<option value="${s.id}" ${t?.subject_id === s.id ? "selected" : ""}>${esc(s.name)}</option>`).join("");
  openModal({
    title: t ? "Editar tarefa" : "Nova tarefa",
    sub: "Vincule a tarefa a uma disciplina e registre os tempos.",
    body: `<div class="form-grid">
      <div class="field full"><label>Título *</label><input id="t_title" value="${esc(t?.title || "")}" placeholder="Ex.: Estudar capítulo 3" /></div>
      <div class="field"><label>Disciplina *</label><select id="t_subject">${opts}</select></div>
      <div class="field"><label>Status</label><select id="t_status">
        <option value="pending" ${t?.status === "pending" ? "selected" : ""}>Pendente</option>
        <option value="in_progress" ${t?.status === "in_progress" ? "selected" : ""}>Em progresso</option>
        <option value="completed" ${t?.status === "completed" ? "selected" : ""}>Concluída</option></select></div>
      <div class="field"><label>Prazo</label><input id="t_due" type="date" value="${esc(t?.due_date || "")}" /></div>
      <div class="field"></div>
      <div class="field"><label>Tempo estimado (min)</label><input id="t_est" type="number" min="0" value="${esc(t?.estimated_minutes ?? "")}" /></div>
      <div class="field"><label>Tempo real (min)</label><input id="t_act" type="number" min="0" value="${esc(t?.actual_minutes ?? "")}" /></div>
      <div class="field full"><label>Descrição</label><textarea id="t_desc">${esc(t?.description || "")}</textarea></div>
    </div>`,
    onSave: async () => {
      const payload = {
        subject_id: $("#t_subject").value,
        title: $("#t_title").value.trim(),
        status: $("#t_status").value,
        due_date: $("#t_due").value || null,
        estimated_minutes: $("#t_est").value ? Number($("#t_est").value) : null,
        actual_minutes: $("#t_act").value ? Number($("#t_act").value) : null,
        description: $("#t_desc").value.trim() || null,
      };
      if (!payload.title) throw new Error("Informe o título.");
      if (!payload.subject_id) throw new Error("Selecione a disciplina.");
      if (t) await req(`/academic_tasks/${t.id}`, { method: "PUT", body: JSON.stringify(payload) });
      else await req("/academic_tasks", { method: "POST", body: JSON.stringify(payload) });
      toast(t ? "Tarefa atualizada." : "Tarefa criada.");
      await refreshAfterSave();
    },
  });
}

async function completeTask(id) {
  try { await req(`/academic_tasks/${id}`, { method: "PUT", body: JSON.stringify({ status: "completed" }) }); toast("Tarefa concluída!"); await refreshAfterSave(); }
  catch (err) { toast(err.message, "error"); }
}
async function deleteTask(id, title) {
  if (!confirm(`Excluir a tarefa "${title}"?`)) return;
  try { await req(`/academic_tasks/${id}`, { method: "DELETE" }); toast("Tarefa excluída."); await refreshAfterSave(); }
  catch (err) { toast(err.message, "error"); }
}

/* ===================== Modal ===================== */
function openModal({ title, sub, body, onSave }) {
  const root = $("#modalRoot");
  root.innerHTML = `<div class="modal-overlay" id="ov"><div class="modal" role="dialog" aria-modal="true">
    <h3>${esc(title)}</h3>${sub ? `<p class="modal-sub">${esc(sub)}</p>` : ""}${body}
    <div class="modal-foot"><button class="btn btn-ghost" id="mCancel">Cancelar</button><button class="btn" id="mSave">Salvar</button></div>
  </div></div>`;
  const close = () => (root.innerHTML = "");
  $("#mCancel").onclick = close;
  $("#ov").onclick = (e) => { if (e.target.id === "ov") close(); };
  document.addEventListener("keydown", function onEsc(e) { if (e.key === "Escape") { close(); document.removeEventListener("keydown", onEsc); } });
  $("#mSave").onclick = async () => {
    const btn = $("#mSave"); btn.disabled = true; btn.textContent = "Salvando...";
    try { await onSave(); close(); }
    catch (err) { toast(err.message, "error"); btn.disabled = false; btn.textContent = "Salvar"; }
  };
  setTimeout(() => $(".modal input")?.focus(), 30);
}

async function refreshAfterSave() { await renderView(); }

/* ===================== Utils & bootstrap ===================== */
function debounce(fn, ms) { let t; return (...a) => { clearTimeout(t); t = setTimeout(() => fn(...a), ms); }; }

function bindEvents() {
  $$(".tab").forEach((t) => (t.onclick = () => switchAuthTab(t.dataset.authTab)));
  $("#loginForm").onsubmit = doLogin;
  $("#registerForm").onsubmit = doRegister;
  $("#recoverForm").onsubmit = doReset;
  $("#btnForgot").onclick = doForgot;
  $$(".nav-item[data-view]").forEach((b) => (b.onclick = () => navigate(b.dataset.view)));
  $("#btnLogout").onclick = $("#btnLogout2").onclick = () => { logout(); toast("Sessão encerrada.", "info"); };
  $("#btnTheme").onclick = $("#btnTheme2").onclick = toggleTheme;
  $("#menuBtn").onclick = () => $("#appScreen").classList.toggle("nav-open");
  $("#navScrim").onclick = () => $("#appScreen").classList.remove("nav-open");
}

async function bootstrap() {
  applyTheme();
  hydrateIcons(document);
  bindEvents();
  setScreens();
  if (state.token) { try { await enterApp(); } catch { logout(); } }
}

Object.assign(window, { navigate, openSubjectModal, deleteSubject, openTaskModal, deleteTask, completeTask });
bootstrap();
