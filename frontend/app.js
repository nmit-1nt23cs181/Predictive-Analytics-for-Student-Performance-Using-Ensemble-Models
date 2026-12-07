/* JEE Performance Lab - single-page frontend (no build step). */
const $ = (s, r = document) => r.querySelector(s);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const view = $("#view"), topbar = $("#topbar"), banner = $("#banner"), modal = $("#modal");
let token = localStorage.getItem("jee_token"), user = null, META = null, cleanup = null;
const fmtN = n => (n === null || n === undefined) ? "-" : Number(n).toLocaleString("en-IN");
const fmtDate = t => t ? new Date(t * 1000).toLocaleString() : "-";
const mmss = s => { s = Math.max(0, Math.floor(s)); const h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60); return `${h}:${String(m).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}`; };
const DISCLAIMER = "These predictions are generated using synthetic training data and are for academic demonstration purposes only.";

async function api(path, { method = "GET", body, blob } = {}) {
  const res = await fetch("/api" + path, { method, headers: { ...(body ? { "Content-Type": "application/json" } : {}), ...(token ? { Authorization: "Bearer " + token } : {}) }, body: body ? JSON.stringify(body) : undefined });
  if (res.status === 401 && token && !path.startsWith("/auth/login")) { logout(false); throw new Error("Session expired. Please log in again."); }
  if (!res.ok) {
    let d = res.statusText; try { const j = await res.json(); d = Array.isArray(j.detail) ? j.detail.map(x => (x.loc || []).slice(-1)[0] + ": " + x.msg).join("; ") : (j.detail || d); } catch (e) { }
    const err = new Error(d); err.status = res.status; throw err;
  }
  return blob ? res.blob() : res.json();
}
function setAuth(t, u) { token = t; user = u; localStorage.setItem("jee_token", t); }
function logout(redirect = true) { token = null; user = null; localStorage.removeItem("jee_token"); if (redirect) location.hash = "#/login"; else location.hash = "#/login"; }
function showModal(html) { modal.innerHTML = `<div class="box" role="dialog" aria-modal="true">${html}</div>`; modal.hidden = false; }
function closeModal() { modal.hidden = true; modal.innerHTML = ""; }
const disc = () => `<div class="notice"><b>${esc(DISCLAIMER)}</b> ${esc(META?.normalisation_note || "")} ${esc(META?.college_note || "")}</div>`;

/* ---------- nav / router ---------- */
function renderNav(path) {
  if (!user || path.startsWith("/exam")) { topbar.hidden = true; return; }
  const links = [["/dashboard", "Dashboard"], ["/predict", "Predict"], ["/mock", "Mock test"], ["/dream", "Dream college"], ["/history", "History"], ["/profile", user.name]];
  topbar.hidden = false;
  topbar.innerHTML = `<a class="brand" href="#/dashboard">JEE Performance Lab</a><nav>${links.map(([p, t]) => `<a href="#${p}" class="${path.startsWith(p) ? "on" : ""}">${esc(t)}</a>`).join("")}<a href="#/login" id="lo">Log out</a></nav>`;
  $("#lo").onclick = e => { e.preventDefault(); api("/auth/logout", { method: "POST" }).catch(() => { }); logout(); };
}
const routes = [[/^\/login$/, loginPage], [/^\/register$/, registerPage], [/^\/dashboard$/, dashboardPage], [/^\/predict$/, predictPage], [/^\/mock$/, mockIntroPage],
[/^\/exam\/(\d+)$/, examPage], [/^\/result\/(\d+)$/, resultPage], [/^\/history$/, historyPage], [/^\/dream$/, dreamPage], [/^\/profile$/, profilePage]];
async function route() {
  if (cleanup) { cleanup(); cleanup = null; }
  closeModal();
  const path = (location.hash.slice(1) || "/dashboard");
  view.className = ""; banner.hidden = true;
  if (!META) { try { META = await (await fetch("/api/meta")).json(); } catch (e) { } }
  if (token && !user) { try { user = await api("/auth/me"); } catch (e) { token = null; } }
  const pub = path === "/login" || path === "/register";
  if (!token && !pub) { location.hash = "#/login"; return; }
  if (token && pub) { location.hash = "#/dashboard"; return; }
  renderNav(path);
  for (const [re, fn] of routes) { const m = path.match(re); if (m) { try { await fn(...m.slice(1)); } catch (e) { view.innerHTML = `<div class="card"><h2>Something went wrong</h2><p class="err">${esc(e.message)}</p></div>`; } return; } }
  view.innerHTML = `<div class="card"><h2>Page not found</h2><a href="#/dashboard">Go to dashboard</a></div>`;
}
window.addEventListener("hashchange", route); window.addEventListener("load", route);

/* ---------- auth pages ---------- */
function authForm(kind) {
  const reg = kind === "register";
  view.innerHTML = `<div class="card auth"><h1>${reg ? "Create your account" : "Welcome back"}</h1>
  <p class="muted">Predictive analytics for JEE Main preparation: mock tests, rank estimates and a plan for your dream college.</p>
  <form id="f">${reg ? `<label for="n">Full name</label><input id="n" required minlength="2" autocomplete="name">` : ""}
  <label for="e">Email</label><input id="e" type="email" required autocomplete="email">
  <label for="p">Password ${reg ? "(8+ characters)" : ""}</label><input id="p" type="password" required ${reg ? 'minlength="8"' : ""} autocomplete="${reg ? "new-password" : "current-password"}">
  <p class="err" id="er"></p><button class="btn" style="width:100%">${reg ? "Register" : "Log in"}</button></form>
  <p class="small" style="margin-top:1rem">${reg ? 'Already registered? <a href="#/login">Log in</a>' : 'New here? <a href="#/register">Create an account</a>'}</p>
  <div class="notice">${esc(DISCLAIMER)}</div></div>`;
  $("#f").onsubmit = async e => {
    e.preventDefault(); $("#er").textContent = "";
    try {
      const body = { email: $("#e").value, password: $("#p").value }; if (reg) body.name = $("#n").value;
      const r = await api(reg ? "/auth/register" : "/auth/login", { method: "POST", body }); setAuth(r.token, r.user); location.hash = "#/dashboard";
    } catch (er) { $("#er").textContent = er.message; }
  };
}
function loginPage() { authForm("login"); }
function registerPage() { authForm("register"); }

/* ---------- small chart helpers ---------- */
function lineChart(vals, labels, { min = 0, max = null, w = 520, h = 160 } = {}) {
  if (!vals.length) return `<p class="muted">No data yet.</p>`;
  max = max ?? Math.max(...vals, 1); const lo = Math.min(min, ...vals), pad = 28, dx = vals.length > 1 ? (w - pad * 2) / (vals.length - 1) : 0;
  const y = v => h - pad - (v - lo) / ((max - lo) || 1) * (h - pad * 2), pts = vals.map((v, i) => [pad + i * dx, y(v)]);
  return `<svg viewBox="0 0 ${w} ${h}" width="100%" role="img" aria-label="trend chart"><line x1="${pad}" y1="${h - pad}" x2="${w - pad}" y2="${h - pad}" stroke="var(--line)"/><line x1="${pad}" y1="${y(0)}" x2="${w - pad}" y2="${y(0)}" stroke="var(--line)" stroke-dasharray="3"/>
  <polyline fill="none" stroke="var(--accent)" stroke-width="2.5" points="${pts.map(p => p.join(",")).join(" ")}"/>${pts.map((p, i) => `<circle cx="${p[0]}" cy="${p[1]}" r="4" fill="var(--accent)"><title>${esc(labels[i])}: ${vals[i]}</title></circle><text x="${p[0]}" y="${p[1] - 8}" font-size="10" text-anchor="middle" fill="var(--ink)">${vals[i]}</text>`).join("")}</svg>`;
}
const barPct = (p, cls = "") => `<div class="bar ${cls}"><i style="width:${Math.max(0, Math.min(100, p))}%"></i></div>`;
const chip = l => `<span class="chip ${l}">${l}</span>`;
function topicRows(list) { return list.length ? `<table><tr><th>Subject</th><th>Topic group</th><th>Correct</th><th>Score</th><th>Level</th></tr>${list.map(c => `<tr><td>${esc(c.subject)}</td><td>${esc(c.name)}</td><td>${c.correct}/${c.total}</td><td style="width:28%">${barPct(c.score_pct, c.level === "strong" ? "ok" : c.level === "weak" ? "bad" : "")}<span class="small">${c.score_pct}%</span></td><td>${chip(c.level)}</td></tr>`).join("")}</table>` : `<p class="muted">No data yet.</p>`; }
const catSelect = (id, sel) => `<select id="${id}">${(META.categories || ["General"]).map(c => `<option ${c === (sel || "General") ? "selected" : ""}>${esc(c)}</option>`).join("")}</select>`;
const collegeTable = opts => `<div class="scroll"><table><tr><th>College</th><th>Branch</th><th>Closing rank*</th><th>Location</th></tr>${opts.map(o => `<tr><td>${esc(o.college_name)}</td><td>${esc(o.branch)}</td><td>${fmtN(o.closing_rank)}</td><td>${esc(o.location)}</td></tr>`).join("")}</table></div>`;
function collegeCard(p) {
  const cat = esc(p.category || "General");
  return `<h3>Expected college (illustrative) - ${cat} category</h3><p><b>${esc(p.expected_college)}</b></p>${p.college_options?.length ? collegeTable(p.college_options) : ""}
  <h3>Expected IIIT (illustrative) - ${cat} category</h3><p><b>${esc(p.iiit_expected || "-")}</b></p>${p.iiit_options?.length ? collegeTable(p.iiit_options) : ""}<p class="small muted">* Closing ranks are category ranks for ${cat}. Illustrative values, not official JoSAA/CSAB/IIIT cutoffs. ${esc(p.category_note || "")}</p>`;
}
function predictionCard(p, title = "Estimated performance") {
  return `<div class="card"><h2 style="margin-top:0">${esc(title)}</h2>${disc()}<div class="grid g3"><div class="stat"><div class="v">${p.predicted_total_marks}</div><div class="l">Predicted total marks (/300)</div></div><div class="stat"><div class="v">${p.predicted_percentage ?? (p.predicted_total_marks / 3).toFixed(2)}%</div><div class="l">Predicted percentage (marks / 300)</div></div><div class="stat"><div class="v">${p.predicted_percentile}</div><div class="l">Predicted percentile</div></div><div class="stat"><div class="v">${fmtN(p.predicted_rank)}</div><div class="l">Predicted All India Rank</div></div><div class="stat"><div class="v">${fmtN(p.category_rank)}</div><div class="l">Est. ${esc(p.category || "General")} category rank</div></div><div class="stat"><div class="v" style="font-size:1.05rem">${esc(p.expected_college)}</div><div class="l">Expected college</div></div></div>${collegeCard(p)}<p class="small muted">Models used: ${Object.entries(p.models_used || {}).map(([k, v]) => `${esc(k.replace("expected_", ""))}: ${esc(v)}`).join(", ")}. Training data type: ${esc(p.data_type)}.</p></div>`;
}

/* ---------- dashboard ---------- */
async function dashboardPage() {
  const d = await api("/dashboard"), lp = d.latest_prediction;
  view.innerHTML = `<h1>Hello, ${esc(d.user.name)}</h1><div class="notice">${esc(DISCLAIMER)}</div>
  <div class="grid g4"><div class="card stat"><div class="v">${d.latest_marks ? d.latest_marks.total : "-"}</div><div class="l">Latest marks (/300)${d.latest_marks ? `<br>P ${d.latest_marks.physics} · C ${d.latest_marks.chemistry} · M ${d.latest_marks.mathematics}` : ""}</div></div>
  <div class="card stat"><div class="v">${lp ? lp.pred_percentile : "-"}</div><div class="l">Predicted percentile${lp ? `<br>${lp.pred_percentage ?? (lp.pred_total / 3).toFixed(2)}% · ${esc(lp.category || "General")}` : ""}</div></div>
  <div class="card stat"><div class="v">${lp ? fmtN(lp.pred_rank) : "-"}</div><div class="l">Predicted rank</div></div>
  <div class="card stat"><div class="v" style="font-size:1rem">${lp ? esc(lp.expected_college) : "-"}</div><div class="l">Expected college (illustrative)</div></div></div>
  <div class="grid g4"><div class="card stat"><div class="v">${d.mock_count}</div><div class="l">Mock tests taken</div></div><div class="card stat"><div class="v">${d.average_score ?? "-"}</div><div class="l">Average mock score (/240)</div></div><div class="card stat"><div class="v">${d.best_score ?? "-"}</div><div class="l">Best mock score</div></div></div>
  <div class="grid g2"><div class="card"><h3>Mock test scores</h3>${lineChart(d.mock_history.map(m => Math.round(m.score)), d.mock_history.map(m => "Test #" + m.id), { max: 240 })}</div>
  <div class="card"><h3>Dream college progress</h3>${d.dream ? `<p><b>${esc(d.dream.college)}</b> · ${esc(d.dream.branch)}</p>${barPct(d.dream.progress_pct)}<p class="small">${d.dream.progress_pct}% of the target marks (${d.dream.latest_marks} of ${d.dream.target_marks}). ${d.dream.remaining_marks > 0 ? `About ${d.dream.remaining_marks} marks to go.` : "Target reached on current estimates."}</p>` : `<p class="muted">You have not set a dream college yet.</p>`}<a class="btn sm ghost" href="#/dream">${d.dream ? "Update analysis" : "Set dream college"}</a></div></div>
  <div class="grid g2"><div class="card"><h3>Strong topics</h3>${topicRows(d.strong_topics)}</div><div class="card"><h3>Weak topics</h3>${topicRows(d.weak_topics)}</div></div>
  <div class="card"><h3>Prediction history</h3>${d.prediction_history.length ? `<div class="scroll"><table><tr><th>Date</th><th>Source</th><th>P / C / M</th><th>Category</th><th>Total</th><th>%</th><th>Percentile</th><th>AIR</th><th>College</th></tr>${[...d.prediction_history].reverse().map(p => `<tr><td>${fmtDate(p.created_at)}</td><td>${p.source === "mock" ? "Mock #" + p.mock_id : "Manual"}</td><td>${Math.round(p.physics)} / ${Math.round(p.chemistry)} / ${Math.round(p.mathematics)}</td><td>${esc(p.category || "General")}</td><td>${p.pred_total}</td><td>${p.pred_percentage ?? (p.pred_total / 3).toFixed(2)}</td><td>${p.pred_percentile}</td><td>${fmtN(p.pred_rank)}</td><td>${esc(p.expected_college)}</td></tr>`).join("")}</table></div>` : `<p class="muted">No predictions yet. <a href="#/predict">Enter your marks</a> or <a href="#/mock">take a mock test</a>.</p>`}</div>`;
}

/* ---------- predict ---------- */
async function predictPage() {
  view.innerHTML = `<h1>Marks, percentile, rank and college</h1><p class="muted">Enter your subject marks (each out of 100) to get an estimate from the ensemble models.</p>
  <div class="card"><form id="f" class="row"><div><label for="p1">Physics</label><input id="p1" type="number" min="0" max="100" step="0.5" required></div><div><label for="p2">Chemistry</label><input id="p2" type="number" min="0" max="100" step="0.5" required></div><div><label for="p3">Mathematics</label><input id="p3" type="number" min="0" max="100" step="0.5" required></div><div><label for="pcat">Category</label>${catSelect("pcat", user.category)}</div><div style="align-self:end"><button class="btn" style="width:100%">Predict</button></div></form><p class="err" id="er"></p></div><div id="out"></div>`;
  $("#f").onsubmit = async e => {
    e.preventDefault(); $("#er").textContent = "";
    try { const p = await api("/predict", { method: "POST", body: { physics: +$("#p1").value, chemistry: +$("#p2").value, mathematics: +$("#p3").value, category: $("#pcat").value } }); $("#out").innerHTML = predictionCard(p) + `<a class="btn" href="#/dream">Compare with my dream college</a>`; } catch (er) { $("#er").textContent = er.message; }
  };
}

/* ---------- mock intro ---------- */
async function mockIntroPage() {
  const [ins, hist] = await Promise.all([api("/mock/instructions"), api("/mock/history")]);
  const open = hist.find(h => h.status === "in_progress");
  view.innerHTML = `<h1>Mock examination</h1><div class="card"><h2 style="margin-top:0">Instructions</h2><div class="notice">${esc(ins.format_note)}</div>
  <dl class="kv"><dt>Questions</dt><dd>${ins.total_questions} (${Object.entries(ins.structure).map(([k, v]) => `${v} ${k}`).join(", ")})</dd><dt>Duration</dt><dd>${ins.duration_minutes} minutes</dd><dt>Marking scheme</dt><dd>+${ins.marking.correct} correct, ${ins.marking.wrong} incorrect, 0 unattempted</dd></dl>
  <h3 style="margin-top:1rem">Rules</h3><ul class="tight">${ins.rules.map(r => `<li>${esc(r)}</li>`).join("")}</ul>
  <h3>Question palette colours</h3><div class="legend" style="max-width:520px"><span><i style="background:var(--idle);color:var(--ink)">1</i>Not visited</span><span><i style="background:var(--bad)">2</i>Not answered</span><span><i style="background:var(--ok)">3</i>Answered</span><span><i style="background:var(--mark);border-radius:99px">4</i>Marked for review</span><span><i style="background:var(--mark);border-radius:99px">5</i>Answered and marked (green dot)</span></div>
  <p style="margin-top:1.2rem"><button class="btn" id="go">${open ? "Resume examination in progress" : "Start examination"}</button></p><p class="err" id="er"></p></div>`;
  $("#go").onclick = async () => { try { const r = await api("/mock/start", { method: "POST" }); location.hash = "#/exam/" + r.id; } catch (e) { $("#er").textContent = e.message; } };
}

/* ---------- exam ---------- */
async function examPage(id) {
  let st = await api("/mock/" + id);
  if (st.status === "submitted") { location.hash = "#/result/" + id; return; }
  view.className = "wide"; banner.hidden = true;
  const Q = st.questions; let cur = 0, subj = Q[0].subject, qStart = Date.now(), endAt = Date.now() + st.remaining_seconds * 1000, dead = false, typing = null;
  const subjects = [...new Set(Q.map(q => q.subject))];
  Q.forEach(q => { q.marked = q.status === "marked" || q.status === "answered_marked"; q.draft = q.response || ""; });
  const flush = () => { const s = Math.round((Date.now() - qStart) / 1000); qStart = Date.now(); return Math.min(s, 3600); };
  async function persist(q) {
    if (dead) return; const dt = flush();
    try {
      const r = await api(`/mock/${id}/answer`, { method: "POST", body: { question_id: q.question_id, response: q.draft || "", marked: q.marked, time_spent_delta: dt } });
      q.response = q.draft || null; q.status = r.status; q.time_spent += dt; endAt = Date.now() + r.remaining_seconds * 1000;
    } catch (e) { if (e.status === 409) { dead = true; location.hash = "#/result/" + id; } }
  }
  const counts = () => { const c = { answered: 0, not_answered: 0, marked: 0, answered_marked: 0, not_visited: 0 }; Q.forEach(q => c[q.status]++); return c; };
  async function go(i, { save = true } = {}) { const q = Q[cur]; if (save) await persist(q); cur = i; subj = Q[cur].subject; if (Q[cur].status === "not_visited") { Q[cur].status = "not_answered"; } qStart = Date.now(); draw(); }
  function draw() {
    const q = Q[cur], c = counts(), inSub = Q.filter(x => x.subject === subj);
    const body = q.question_type === "MCQ" ? Object.entries(q.options).map(([L, t]) => `<label class="opt ${q.draft === L ? "sel" : ""}"><input type="radio" name="o" value="${L}" ${q.draft === L ? "checked" : ""}><span><b>${L}.</b> ${esc(t)}</span></label>`).join("")
      : `<label for="num">Enter your numerical answer${q.unit ? " (in " + esc(q.unit) + ")" : ""}</label><input id="num" inputmode="decimal" value="${esc(q.draft)}" style="max-width:260px" placeholder="e.g. 12.5">`;
    view.innerHTML = `<div class="exam"><div class="exam-head"><span class="t">JEE Main-style Mock Test #${id}</span><span>${esc(user.name)}</span><span class="timer" id="tm" role="timer">--:--:--</span><button class="btn danger sm" id="sub">Submit examination</button></div>
    <div class="subtabs">${subjects.map(s => `<button class="${s === subj ? "on" : ""}" data-s="${s}">${s}</button>`).join("")}</div>
    <div class="qpane"><div class="qmeta"><span><b>Question ${q.position}</b> of ${Q.length} · ${esc(q.subject)} · ${q.question_type === "MCQ" ? "Single correct" : "Numerical"}</span><span>+${st.marking.correct} / ${st.marking.wrong}</span></div><div class="qtext">${esc(q.question_text)}</div><div id="ans">${body}</div></div>
    <div class="actions"><button class="btn ghost" id="prev" ${cur === 0 ? "disabled" : ""}>Previous</button><button class="btn mark" id="mr">Mark for Review &amp; Next</button><button class="btn ghost" id="clr">Clear Response</button><button class="btn" id="sn">Save &amp; Next</button><button class="btn ghost" id="next" ${cur === Q.length - 1 ? "disabled" : ""}>Next</button></div>
    <aside class="palette"><h3>${esc(subj)} questions</h3><div class="pal-grid">${inSub.map(x => `<button class="pq ${x.status} ${x === q ? "cur" : ""}" data-i="${x.position - 1}" aria-label="Question ${x.position}, ${x.status.replace("_", " ")}">${x.position}</button>`).join("")}</div>
    <div class="legend"><span><i style="background:var(--ok)">${c.answered}</i>Answered</span><span><i style="background:var(--bad)">${c.not_answered}</i>Not answered</span><span><i style="background:var(--idle);color:var(--ink)">${c.not_visited}</i>Not visited</span><span><i style="background:var(--mark);border-radius:99px">${c.marked}</i>Marked</span><span style="grid-column:1/3"><i style="background:var(--mark);border-radius:99px">${c.answered_marked}</i>Answered &amp; marked for review</span></div></aside></div>`;
    view.querySelectorAll(".subtabs button").forEach(b => b.onclick = () => go(Q.findIndex(x => x.subject === b.dataset.s)));
    view.querySelectorAll(".pq").forEach(b => b.onclick = () => go(+b.dataset.i));
    view.querySelectorAll('input[name="o"]').forEach(r => r.onchange = () => { q.draft = r.value; q.status = q.marked ? "answered_marked" : "answered"; persist(q).then(draw); });
    const num = $("#num"); if (num) num.oninput = () => { q.draft = num.value.trim(); clearTimeout(typing); typing = setTimeout(() => persist(q).then(draw), 900); };
    $("#prev").onclick = () => go(cur - 1); $("#next").onclick = () => go(cur + 1);
    $("#sn").onclick = () => { q.marked = false; q.status = q.draft ? "answered" : "not_answered"; go(Math.min(cur + 1, Q.length - 1)); };
    $("#mr").onclick = () => { q.marked = true; q.status = q.draft ? "answered_marked" : "marked"; go(Math.min(cur + 1, Q.length - 1)); };
    $("#clr").onclick = async () => { q.draft = ""; q.marked = false; q.status = "not_answered"; await persist(q); draw(); };
    $("#sub").onclick = confirmSubmit; tick();
  }
  function confirmSubmit() {
    const c = counts();
    showModal(`<h2>Submit examination?</h2><dl class="kv"><dt>Answered</dt><dd>${c.answered + c.answered_marked}</dd><dt>Not answered</dt><dd>${c.not_answered + c.not_visited + c.marked}</dd><dt>Marked for review</dt><dd>${c.marked + c.answered_marked}</dd></dl><p class="muted">You cannot change answers after submitting. Correct answers will then be revealed.</p><div class="row" style="margin-top:1rem"><button class="btn ghost" id="cn">Go back</button><button class="btn danger" id="ok">Yes, submit</button></div>`);
    $("#cn").onclick = closeModal; $("#ok").onclick = () => finish(false);
  }
  async function finish(auto) {
    if (dead) return; await persist(Q[cur]); dead = true; closeModal();
    try { await api(`/mock/${id}/submit`, { method: "POST" }); } catch (e) { }
    location.hash = "#/result/" + id;
  }
  function tick() { const el = $("#tm"); if (!el) return; const left = Math.max(0, Math.round((endAt - Date.now()) / 1000)); el.textContent = mmss(left); el.classList.toggle("low", left <= 300); }
  const timer = setInterval(() => { if (dead) return; tick(); if (endAt - Date.now() <= 0) { dead = true; finish2(); } }, 1000);
  async function finish2() { try { await api(`/mock/${id}/submit`, { method: "POST" }); } catch (e) { } location.hash = "#/result/" + id; }
  const sync = setInterval(async () => { if (dead) return; try { const s = await api("/mock/" + id); if (s.status === "submitted") { dead = true; location.hash = "#/result/" + id; } else endAt = Date.now() + s.remaining_seconds * 1000; } catch (e) { } }, 30000);
  const guard = e => { if (!dead) { e.preventDefault(); e.returnValue = ""; } }; window.addEventListener("beforeunload", guard);
  cleanup = () => { clearInterval(timer); clearInterval(sync); clearTimeout(typing); window.removeEventListener("beforeunload", guard); };
  Q[0].status === "not_visited" && (Q[0].status = "not_answered"); draw();
}

/* ---------- result ---------- */
async function resultPage(id) {
  const r = await api("/mock/" + id + "/result"), t = r.timing, p = r.prediction;
  view.innerHTML = `<h1>Mock test #${id}: performance analysis</h1>${r.auto_submitted ? `<div class="notice">This test was submitted automatically when the timer reached zero.</div>` : ""}<div class="notice">${esc(r.format_note)}</div>
  <div class="grid g4"><div class="card stat"><div class="v">${r.score} <span class="muted" style="font-size:1rem">/ ${r.max_score}</span></div><div class="l">Total score</div></div><div class="card stat"><div class="v">${r.correct}</div><div class="l">Correct</div></div><div class="card stat"><div class="v">${r.incorrect}</div><div class="l">Incorrect (−${Math.abs(r.marking.wrong)} each)</div></div><div class="card stat"><div class="v">${r.unattempted}</div><div class="l">Unattempted</div></div><div class="card stat"><div class="v">${r.accuracy}%</div><div class="l">Accuracy (of attempted)</div></div></div>
  <div class="card"><h2 style="margin-top:0">Subject-wise</h2><div class="scroll"><table><tr><th>Subject</th><th>Marks</th><th>Correct</th><th>Incorrect</th><th>Unattempted</th><th>Accuracy</th><th>Time</th></tr>${Object.entries(r.subjects).map(([k, s]) => `<tr><td><b>${k}</b></td><td>${s.score} / ${s.max_score}</td><td>${s.correct}</td><td>${s.incorrect}</td><td>${s.unattempted}</td><td style="width:20%">${barPct(s.accuracy, s.accuracy >= 70 ? "ok" : s.accuracy < 40 ? "bad" : "")}<span class="small">${s.accuracy}%</span></td><td>${(s.time_spent / 60).toFixed(1)} min</td></tr>`).join("")}</table></div></div>
  <div class="card"><h2 style="margin-top:0">Topic-wise analysis</h2><p class="muted small">Strong ≥ 70%, weak < 40% of the questions in that group answered correctly. Each test samples only a few questions per group, so use trends across several tests.</p>${topicRows(r.categories)}
  <details style="margin-top:.8rem"><summary>Chapter-level detail</summary><div class="scroll"><table><tr><th>Subject</th><th>Chapter</th><th>Correct / Total</th><th>Level</th></tr>${r.chapters.map(c => `<tr><td>${esc(c.subject)}</td><td>${esc(c.name)}</td><td>${c.correct}/${c.total}</td><td>${chip(c.level)}</td></tr>`).join("")}</table></div></details>
  <h3 style="margin-top:1rem">Personalised suggestions</h3><ul class="tight">${r.suggestions.map(s => `<li>${esc(s)}</li>`).join("")}</ul></div>
  <div class="card"><h2 style="margin-top:0">Time management</h2><p><b>${esc(t.verdict)}</b></p><dl class="kv"><dt>Average per question</dt><dd>${t.avg_time_per_question} s (expected about ${t.expected_per_question} s)</dd><dt>Average per attempted question</dt><dd>${t.avg_time_attempted} s</dd><dt>Time used</dt><dd>${t.time_used_pct}% of ${Math.round(t.duration_sec / 60)} min</dd><dt>Took too long</dt><dd>${t.slow_questions.length} question(s) ${t.slow_questions.length ? "(Q" + t.slow_questions.map(x => x.position).join(", Q") + ")" : ""}</dd><dt>Answered very quickly</dt><dd>${t.quick_questions.length} question(s) ${t.quick_questions.length ? "(Q" + t.quick_questions.map(x => x.position).join(", Q") + ")" : ""}</dd><dt>Left unanswered</dt><dd>${t.unattempted_questions.length}</dd></dl>
  <h3 style="margin-top:1rem">Accuracy versus time spent</h3><table><tr><th>Time on question</th><th>Attempted</th><th>Correct</th><th>Accuracy</th></tr>${t.accuracy_vs_time.map(a => `<tr><td>${a.bucket}</td><td>${a.attempted}</td><td>${a.correct}</td><td style="width:35%">${barPct(a.accuracy)}<span class="small">${a.attempted ? a.accuracy + "%" : "-"}</span></td></tr>`).join("")}</table></div>
  ${p ? predictionCard(p, "Estimated JEE Main performance from this test") + `<p class="small muted">${esc(p.note || "")}</p>` : ""}
  <div class="row" style="margin:1rem 0"><button class="btn" id="pdf">Download PDF report</button><a class="btn ghost" href="#/dream">Dream college analysis</a><a class="btn ghost" href="#/mock">Take another test</a></div><p class="err" id="er"></p>
  <div class="card"><h2 style="margin-top:0">Question review</h2>${r.review.map(q => `<div class="review-q ${q.state}"><div class="small muted">Q${q.position} · ${esc(q.subject)} · ${esc(q.chapter)} · ${esc(q.topic)} · ${esc(q.difficulty_level)} ${chip(q.state)} · ${q.marks_awarded >= 0 ? "+" : ""}${q.marks_awarded} · ${q.time_spent}s</div><p>${esc(q.question_text)}</p>${q.options ? Object.entries(q.options).map(([L, tx]) => `<div class="ropt ${L === q.correct_answer ? "right" : (L === q.response ? "wrongsel" : "")}">${L}. ${esc(tx)} ${L === q.correct_answer ? "✔ correct" : (L === q.response ? "✖ your answer" : "")}</div>`).join("") : `<p>Your answer: <b>${esc(q.response ?? "none")}</b> · Correct answer: <b>${esc(q.correct_answer)}</b>${q.unit ? " " + esc(q.unit) : ""}</p>`}<details><summary>Explanation</summary><p>${esc(q.detailed_explanation)}</p></details></div>`).join("")}</div>`;
  $("#pdf").onclick = async () => { try { const b = await api(`/mock/${id}/report.pdf`, { blob: true }); const a = document.createElement("a"); a.href = URL.createObjectURL(b); a.download = `mock_test_${id}_report.pdf`; a.click(); } catch (e) { $("#er").textContent = e.message; } };
}

/* ---------- history ---------- */
async function historyPage() {
  const h = await api("/mock/history");
  view.innerHTML = `<h1>Mock test history</h1><div class="card">${h.length ? `<div class="scroll"><table><tr><th>#</th><th>Started</th><th>Status</th><th>Score</th><th>P / C / M</th><th>Correct / Wrong / Skipped</th><th></th></tr>${h.map(m => `<tr><td>${m.id}</td><td>${fmtDate(m.started_at)}</td><td>${m.status === "in_progress" ? "In progress" : m.auto_submitted ? "Auto-submitted" : "Submitted"}</td><td>${m.score ?? "-"}${m.max_score ? " / " + m.max_score : ""}</td><td>${m.status === "submitted" ? `${m.physics_score} / ${m.chemistry_score} / ${m.mathematics_score}` : "-"}</td><td>${m.status === "submitted" ? `${m.correct} / ${m.incorrect} / ${m.unattempted}` : "-"}</td><td><a class="btn sm ghost" href="#/${m.status === "submitted" ? "result" : "exam"}/${m.id}">${m.status === "submitted" ? "View analysis" : "Resume"}</a></td></tr>`).join("")}</table></div>` : `<p class="muted">No mock tests yet. <a href="#/mock">Start your first one.</a></p>`}</div>`;
}

/* ---------- dream college ---------- */
async function dreamPage() {
  const latest = await api("/dream/latest"), cols = META.colleges, names = Object.keys(cols).sort();
  view.innerHTML = `<h1>Dream College Analysis</h1><p class="muted">Compare your current level with a target college's <b>illustrative</b> closing rank.</p><div class="notice">${esc(META.college_note)} ${esc(DISCLAIMER)}</div>
  <div class="card"><form id="f"><div class="row"><div><label for="c">Dream college</label><select id="c">${names.map(n => `<option ${user.target_college === n ? "selected" : ""}>${esc(n)}</option>`).join("")}</select></div><div><label for="b">Desired branch</label><select id="b"></select></div><div><label for="dcat">Category</label>${catSelect("dcat", user.category)}</div></div>
  <h3 style="margin-top:1rem">Your current performance <span class="muted small">(fill any one; the rest are derived)</span></h3><div class="row"><div><label for="m">Total marks (/300)</label><input id="m" type="number" min="0" max="300" step="0.5"></div><div><label for="pc">Percentile</label><input id="pc" type="number" min="0" max="100" step="0.001"></div><div><label for="rk">All India Rank</label><input id="rk" type="number" min="1"></div></div>
  <details style="margin-top:.6rem"><summary>Optional: subject-wise marks (/100 each)</summary><div class="row"><div><label for="sp">Physics</label><input id="sp" type="number" min="0" max="100"></div><div><label for="sc">Chemistry</label><input id="sc" type="number" min="0" max="100"></div><div><label for="sm">Mathematics</label><input id="sm" type="number" min="0" max="100"></div></div></details>
  <p class="small muted">Leave everything empty to use your latest prediction or mock test.</p><p class="err" id="er"></p><button class="btn">Analyse gap</button></form></div><div id="out"></div>`;
  const fillB = () => { $("#b").innerHTML = cols[$("#c").value].map(x => `<option ${user.target_branch === x.branch ? "selected" : ""}>${esc(x.branch)}</option>`).join(""); };
  $("#c").onchange = fillB; fillB();
  const show = g => { $("#out").innerHTML = dreamResult(g); };
  if (latest) show(latest);
  $("#f").onsubmit = async e => {
    e.preventDefault(); $("#er").textContent = ""; const v = i => $(i).value === "" ? null : +$(i).value;
    try { const g = await api("/dream", { method: "POST", body: { college: $("#c").value, branch: $("#b").value, category: $("#dcat").value, current_marks: v("#m"), current_percentile: v("#pc"), current_rank: v("#rk"), physics: v("#sp"), chemistry: v("#sc"), mathematics: v("#sm") } }); user.target_college = g.college; user.target_branch = g.branch; show(g); } catch (er) { $("#er").textContent = er.message; }
  };
}
function dreamResult(g) {
  const pos = r => Math.max(2, Math.min(98, 100 - Math.log10(Math.max(r, 1)) / Math.log10(1200000) * 100));
  return `<div class="card"><h2 style="margin-top:0">${esc(g.college)} · ${esc(g.branch)}</h2><p class="muted small">${esc(g.location)} · ${esc(g.data_source)}</p><p class="small"><b>Category: ${esc(g.category || "General")}</b> · category closing rank ${fmtN(g.category_closing_rank)} · your estimated category rank ${fmtN(g.your_category_rank)}</p><p><b>${esc(g.status)}</b></p>
  <div class="scroll"><table><tr><th></th><th>Current</th><th>Target (illustrative)</th><th>Gap</th></tr><tr><td>Marks (/300)</td><td>${g.current.marks}</td><td>${g.target.marks}</td><td>${g.gap.marks > 0 ? "+" + g.gap.marks + " needed" : "none"}</td></tr><tr><td>Percentage</td><td>${g.current.percentage}%</td><td>${g.target.percentage}%</td><td>${g.gap.marks > 0 ? "+" + (g.gap.marks / 3).toFixed(2) + "%" : "none"}</td></tr><tr><td>Percentile</td><td>${g.current.percentile}</td><td>${g.target.percentile}</td><td>${g.gap.percentile > 0 ? "+" + g.gap.percentile : "none"}</td></tr><tr><td>All India Rank</td><td>${fmtN(g.current.rank)}</td><td>${fmtN(g.target.rank)}</td><td>${g.gap.rank > 0 ? fmtN(g.gap.rank) + " places to improve" : "none"}</td></tr></table></div>
  <div class="rank-scale" aria-hidden="true"><div class="track"></div><div class="pin" style="left:${pos(g.current.rank)}%"><b></b><span>You</span></div><div class="pin t" style="left:${pos(g.target.rank)}%"><b></b><span>Target</span></div></div>
  ${g.derived_fields.length ? `<p class="small muted">Derived from your input: ${esc(g.derived_fields.join(", "))}.</p>` : ""}${g.subject_split_assumed ? `<p class="small muted">No subject split was available, so marks were assumed to be spread equally across subjects.</p>` : ""}${g.unreachable_within_100_per_subject ? `<div class="notice">This target needs more than 100 marks in some subject. Consider a more reachable target as an intermediate goal.</div>` : ""}
  <h3>Subject-wise improvement</h3><div class="scroll"><table><tr><th>Subject</th><th>Current (/100)</th><th>Target (/100)</th><th>Improve by</th><th>Recommendation</th></tr>${g.per_subject.map(s => `<tr><td><b>${s.subject}</b></td><td>${s.current}</td><td>${s.target}</td><td>${s.improvement}</td><td>${esc(s.recommendation)}</td></tr>`).join("")}</table></div>
  ${g.plan.length ? `<h3 style="margin-top:1rem">Personalised improvement plan (about ${g.estimated_weeks} weeks)</h3>${g.plan.map(p => `<p style="margin-bottom:.1rem"><b>${esc(p.phase)}</b></p><ul class="tight">${p.actions.map(a => `<li>${esc(a)}</li>`).join("")}</ul>`).join("")}<p class="small muted">The duration assumes a steady gain of roughly 4 marks per week; it is a planning heuristic, not a forecast.</p>` : ""}
  <ul class="tight small muted">${g.notes.map(n => `<li>${esc(n)}</li>`).join("")}</ul></div>`;
}

/* ---------- profile ---------- */
async function profilePage() {
  const cols = META.colleges, names = Object.keys(cols).sort();
  view.innerHTML = `<h1>Student profile</h1><div class="card" style="max-width:560px"><form id="f"><label for="n">Name</label><input id="n" value="${esc(user.name)}" minlength="2" required><label>Email</label><input value="${esc(user.email)}" disabled>
  <label for="cat">Category (used for predictions)</label>${catSelect("cat", user.category)}<label for="c">Target college</label><select id="c"><option value="">- none -</option>${names.map(n => `<option ${user.target_college === n ? "selected" : ""}>${esc(n)}</option>`).join("")}</select><label for="b">Target branch</label><select id="b"></select><p class="err" id="er"></p><button class="btn">Save profile</button> <span id="ok" class="small muted"></span></form></div>`;
  const fillB = () => { const c = $("#c").value; $("#b").innerHTML = `<option value="">- none -</option>` + (c ? cols[c].map(x => `<option ${user.target_branch === x.branch ? "selected" : ""}>${esc(x.branch)}</option>`).join("") : ""); };
  $("#c").onchange = fillB; fillB();
  $("#f").onsubmit = async e => { e.preventDefault(); try { user = await api("/auth/profile", { method: "PUT", body: { name: $("#n").value, category: $("#cat").value, target_college: $("#c").value || null, target_branch: $("#b").value || null } }); $("#ok").textContent = "Saved."; renderNav("/profile"); } catch (er) { $("#er").textContent = er.message; } };
}
