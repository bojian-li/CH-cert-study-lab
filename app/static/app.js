"use strict";
// ───────────── helpers ─────────────
const $ = (s, el = document) => el.querySelector(s);
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const api = (p, body) => fetch(p, body ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) } : undefined).then(r => r.json());
const STORE_KEY = "chcert.v1";
const load = () => Object.assign({ solved: {}, quiz: {}, wrong: [], exam: null, history: [], editors: {}, sandboxSql: "" }, JSON.parse(localStorage.getItem(STORE_KEY) || "{}"));
let S = load();
const save = () => localStorage.setItem(STORE_KEY, JSON.stringify(S));
const md = t => marked.parse(t.replace(/<script[\s\S]*?<\/script>/gi, ""), { gfm: true, breaks: false });
const stars = n => "★".repeat(n) + "☆".repeat(3 - n);
const shuffle = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.random() * (i + 1) | 0;[a[i], a[j]] = [a[j], a[i]]; } return a; };

let IDX = null, QUIZ = null;
const objById = {}, domOfObj = {};

async function boot() {
  IDX = await api("/api/index");
  QUIZ = await api("/api/quiz");
  $("#ver").textContent = `ClickHouse ${IDX.version} (chDB)`;
  IDX.domains.forEach(d => d.objectives.forEach(o => { objById[o.id] = o; domOfObj[o.id] = d; }));
  if (S.exam && !S.exam.ids.every(id => IDX.challenges[id])) S.exam = null;  // content changed since the exam started
  S.wrong = S.wrong.filter(i => i < QUIZ.length); save();
  window.addEventListener("hashchange", route);
  $("#searchForm").onsubmit = e => { e.preventDefault(); location.hash = "#/search?q=" + encodeURIComponent($("#q").value); };
  document.addEventListener("keydown", e => { if (e.key === "/" && !/INPUT|TEXTAREA/.test(document.activeElement.tagName)) { e.preventDefault(); $("#q").focus(); } });
  setInterval(tickExam, 1000);
  route();
}

// ───────────── sidebar ─────────────
function progressOf(o) {
  const ids = o.challenges, done = ids.filter(i => S.solved[i]).length;
  return { done, total: ids.length };
}
function renderSide(active) {
  let h = `<a href="#/" class="${active === "/" ? "active" : ""}">🏠 Dashboard</a>
  <a href="#/sandbox" class="${active === "/sandbox" ? "active" : ""}">⌨️ SQL sandbox</a>
  <a href="#/quiz" class="${active === "/quiz" ? "active" : ""}">❓ Concept quiz</a>
  <a href="#/exam" class="${active === "/exam" ? "active" : ""}">⏱ Mock exam</a>
  <a href="#/docs" class="${active === "/docs" ? "active" : ""}">📚 Docs library (${IDX.docs})</a>`;
  for (const d of IDX.domains) {
    h += `<h4>${esc(d.title)}</h4>`;
    for (const o of d.objectives) {
      const p = progressOf(o), cls = p.total && p.done === p.total ? "done" : p.done ? "part" : "";
      h += `<a href="#/obj/${o.id}" class="${active === "/obj/" + o.id ? "active" : ""}"><span class="dot ${cls}"></span><span>${esc(o.title)}</span></a>`;
    }
  }
  $("#side").innerHTML = h;
}

// ───────────── router ─────────────
let NAV = 0;  // bumped on every navigation; async views compare it before rendering late results
const stale = nav => nav !== NAV;
async function route() {
  NAV++;
  const hash = location.hash.slice(1) || "/";
  const [path, query] = hash.split("?");
  const qs = new URLSearchParams(query || "");
  renderSide(path);
  updateExamReturn(path);
  const m = $("#main");
  window.scrollTo(0, 0);
  try {
    if (path === "/") return dashboard(m);
    if (path.startsWith("/obj/")) return objective(m, path.slice(5));
    if (path.startsWith("/doc/")) return docView(m, path.slice(5));
    if (path.startsWith("/practice/")) return practice(m, path.slice(10));
    if (path === "/quiz") return quiz(m, qs);
    if (path === "/exam") return exam(m);
    if (path === "/sandbox") return sandboxView(m);
    if (path === "/docs") return docsLibrary(m);
    if (path === "/search") return searchView(m, qs.get("q") || "");
    m.innerHTML = "<h1>Not found</h1>";
  } catch (e) { m.innerHTML = `<div class="err">${esc(e.stack || e)}</div>`; }
}

// ───────────── dashboard ─────────────
function dashboard(m) {
  const all = Object.values(IDX.challenges), solved = all.filter(c => S.solved[c.id]).length;
  const qs = Object.values(S.quiz).reduce((a, x) => ({ c: a.c + x.c, t: a.t + x.t }), { c: 0, t: 0 });
  const next = all.find(c => !S.solved[c.id]);
  let h = `<h1>ClickHouse Certified Developer – Study Lab</h1>
  <p class="muted">Hands-on, performance-based exam · 2 hours · work in <code>clickhouse-client</code> with the docs open · $200/attempt ·
  <a href="${esc(IDX.cert_url || "https://clickhouse.com/learn/certification")}" target="_blank">official page</a></p>
  <div class="grid">
    <div class="card"><b>Practice</b><div style="font-size:28px">${solved}/${all.length}</div><div class="bar"><i style="width:${solved / all.length * 100}%"></i></div>
      <div class="muted">challenges solved</div><p>${next ? `<a class="btn primary" href="#/practice/${next.id}">Next: ${esc(next.title)}</a>` : "🎉 All solved!"} <a class="btn" href="#/sandbox">SQL sandbox</a></p></div>
    <div class="card"><b>Concept quiz</b><div style="font-size:28px">${qs.t ? Math.round(qs.c / qs.t * 100) + "%" : "–"}</div>
      <div class="bar"><i style="width:${qs.t ? qs.c / qs.t * 100 : 0}%"></i></div><div class="muted">${qs.c}/${qs.t} answered correctly · ${QUIZ.length} questions</div>
      <p><a class="btn" href="#/quiz">Start quiz</a> ${S.wrong.length ? `<a class="btn" href="#/quiz?scope=wrong">Review ${S.wrong.length} missed</a>` : ""}</p></div>
    <div class="card"><b>Mock exam</b><div style="font-size:28px">${S.history.length ? S.history[0].passed + "/" + S.history[0].total : "–"}</div>
      <div class="muted">last attempt${S.exam ? " · <b>exam in progress</b>" : ""}</div><p><a class="btn" href="#/exam">${S.exam ? "Resume" : "Set up"} exam</a></p></div>
    <div class="card"><b>Crawled content</b><div style="font-size:28px">${IDX.docs}</div><div class="muted">doc pages · ${esc(IDX.generated || "run the crawler")}</div>
      <p><a class="btn" href="#/docs">Browse library</a></p></div>
  </div><h2>Exam blueprint</h2>`;
  for (const d of IDX.domains) {
    const ch = d.objectives.flatMap(o => o.challenges), done = ch.filter(i => S.solved[i]).length;
    h += `<div class="card"><b>${esc(d.title)}</b> <span class="chip">${done}/${ch.length} solved</span><div class="bar" style="margin:6px 0"><i style="width:${ch.length ? done / ch.length * 100 : 0}%"></i></div><div class="list">`;
    for (const o of d.objectives) { const p = progressOf(o); h += `<a href="#/obj/${o.id}"><span class="dot ${p.total && p.done === p.total ? "done" : p.done ? "part" : ""}"></span> ${esc(o.title)} <span class="chip">${p.done}/${p.total} labs</span><span class="chip">${o.quiz} Qs</span><span class="chip">${o.pages.length} docs</span></a>`; }
    h += "</div></div>";
  }
  m.innerHTML = h;
}

// ───────────── objective page ─────────────
function objective(m, id) {
  const o = objById[id]; if (!o) { m.innerHTML = "<h1>Unknown objective</h1>"; return; }
  let h = `<div class="muted">${esc(domOfObj[id].title)}</div><h1>${esc(o.title)}</h1>
  <h2>Cheat sheet</h2><div class="card md">${md(o.cheat || "_no cheat sheet_")}</div>
  <h2>Practice labs</h2>`;
  h += o.challenges.map(cid => { const c = IDX.challenges[cid]; return `<div class="card"><a href="#/practice/${cid}"><b>${esc(c.title)}</b></a> ${S.solved[cid] ? '<span class="chip ok">solved</span>' : ""}
    <span class="chip">${stars(c.difficulty)}</span><span class="chip">~${c.minutes} min</span>${c.needs_internet ? '<span class="chip warn">internet</span>' : ""}</div>`; }).join("") || '<p class="muted">No labs.</p>';
  h += `<p><a class="btn" href="#/quiz?scope=${id}">Quiz this objective (${o.quiz})</a></p><h2>Docs to read (${o.pages.length})</h2><div class="list">`;
  h += o.pages.map(p => `<a href="#/doc/${p.slug}">${esc(p.title)} <span class="muted">· ${(p.bytes / 1024).toFixed(0)} KB</span></a>`).join("");
  m.innerHTML = h + "</div>";
  enhanceCode(m);
}

// ───────────── docs ─────────────
async function docView(m, slug) {
  m.innerHTML = "Loading…";
  const nav = NAV, d = await api("/api/doc/" + slug);
  if (stale(nav)) return;
  if (d.error) { m.innerHTML = "<h1>Doc not found</h1>"; return; }
  m.innerHTML = `<p><a href="javascript:history.back()">← back</a> · <a href="${esc(d.url)}" target="_blank">open on clickhouse.com ↗</a></p><div class="md">${md(d.markdown)}</div>`;
  m.querySelectorAll(".md a").forEach(a => { if (/^https?:/.test(a.getAttribute("href"))) a.target = "_blank"; });
  enhanceCode(m);
}
function docsLibrary(m) {
  const items = [];
  IDX.domains.forEach(d => d.objectives.forEach(o => o.pages.forEach(p => items.push({ ...p, group: o.title }))));
  (IDX.related || []).forEach(p => items.push({ ...p, group: "Related (linked from seed pages)" }));
  const seen = new Set(), uniq = items.filter(p => !seen.has(p.slug) && seen.add(p.slug));
  m.innerHTML = `<h1>Docs library</h1><input id="flt" type="search" placeholder="filter by title…" style="padding:6px 10px;width:320px"><div id="lib" class="list"></div>`;
  const draw = () => { const f = $("#flt").value.toLowerCase(); $("#lib").innerHTML = uniq.filter(p => p.title.toLowerCase().includes(f)).map(p => `<a href="#/doc/${p.slug}">${esc(p.title)} <span class="muted">· ${esc(p.group)}</span></a>`).join(""); };
  $("#flt").oninput = draw; draw();
}
async function searchView(m, q) {
  $("#q").value = q;
  m.innerHTML = `<h1>Search “${esc(q)}”</h1>Searching…`;
  const nav = NAV, r = await api("/api/search?q=" + encodeURIComponent(q));
  if (stale(nav)) return;
  const re = new RegExp("(" + (q.match(/\w+/g) || []).filter(t => t.length > 1).map(t => t.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("|") + ")", "ig");
  m.innerHTML = `<h1>Search “${esc(q)}”</h1><p class="muted">${r.length} results in ${IDX.docs} crawled pages</p><div class="list">` +
    r.map(x => `<a href="#/doc/${x.slug}"><b>${esc(x.title)}</b><br><span class="muted">${esc(x.snippet).replace(re, "<mark>$1</mark>")}</span></a>`).join("") + "</div>";
}

// code block helpers: copy / send to sandbox editor
function enhanceCode(root) {
  root.querySelectorAll("pre").forEach(pre => {
    if (pre.querySelector(".codebtns")) return;
    const code = pre.innerText, box = document.createElement("div"); box.className = "codebtns";
    box.innerHTML = `<button>Copy</button><button>→ Sandbox</button>`;
    box.children[0].onclick = () => { navigator.clipboard.writeText(code); box.children[0].textContent = "Copied"; };
    box.children[1].onclick = () => { S.sandboxSql = code; save(); location.hash = "#/sandbox"; };
    pre.appendChild(box);
  });
}

// ───────────── SQL editor + results ─────────────
function editorHTML(id, value) { return `<textarea id="${id}" class="editor" spellcheck="false" placeholder="-- write SQL here, Ctrl/⌘+Enter to run">${esc(value || "")}</textarea>`; }
function bindEditor(ta, onRun) {
  ta.addEventListener("keydown", e => {
    if (e.key === "Tab") { e.preventDefault(); const s = ta.selectionStart; ta.setRangeText("  ", s, ta.selectionEnd, "end"); }
    if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) { e.preventDefault(); onRun(); }
  });
}
function renderResults(results) {
  return results.map(r => {
    const src = `<div class="sqlsrc">${esc(r.sql)}</div>`;
    if (r.error) return `<div class="res">${src}<div class="err">${esc(r.error)}</div></div>`;
    if (!r.meta.length) return `<div class="res">${src}<span class="chip ok">OK</span></div>`;
    const rows = r.rows.slice(0, 500);
    const t = `<div class="scroll"><table><thead><tr>${r.meta.map(c => `<th title="${esc(c.type)}">${esc(c.name)}<br><small class="muted">${esc(c.type)}</small></th>`).join("")}</tr></thead><tbody>` +
      rows.map(row => `<tr>${row.map(v => `<td>${esc(typeof v === "object" && v !== null ? JSON.stringify(v) : v)}</td>`).join("")}</tr>`).join("") + "</tbody></table></div>";
    const stat = `<div class="muted" style="font-size:12px">${r.total} rows${r.rows.length < r.total ? ` (showing ${r.rows.length})` : ""}${r.elapsed != null ? ` · ${(r.elapsed * 1000).toFixed(1)} ms` : ""}${r.rows_read != null ? ` · read ${r.rows_read} rows` : ""}</div>`;
    return `<div class="res">${src}${t}${stat}</div>`;
  }).join("");
}
async function runSql(sql, outEl, btn) {
  if (btn) btn.disabled = true;
  outEl.innerHTML = '<span class="muted">running…</span>';
  const r = await api("/api/query", { sql });
  outEl.innerHTML = r.error ? `<div class="err">${esc(r.error)}</div>` : renderResults(r.results);
  if (btn) btn.disabled = false;
}
async function schemaHTML() {
  const s = await api("/api/schema"), by = {};
  s.columns.forEach(c => (by[c[0] + "." + c[1]] ||= []).push(`${c[2]} <span class="muted">${esc(c[3])}</span>`));
  let h = s.tables.map(t => `<div><code>${esc(t[0])}.${esc(t[1])}</code> <span class="chip">${esc(t[2])}</span><span class="chip">${t[3] ?? "?"} rows</span><div style="margin-left:12px">${(by[t[0] + "." + t[1]] || []).join(", ")}</div></div>`).join("") || "<i>no tables yet</i>";
  if (s.files.length) h += `<div style="margin-top:6px">Files: ${s.files.map(f => `<code>data/${esc(f)}</code>`).join(" ")}</div>`;
  return h;
}

// ───────────── sandbox ─────────────
async function sandboxView(m) {
  m.innerHTML = `<h1>SQL sandbox</h1><p class="muted">Embedded ClickHouse ${esc(IDX.version)}. Database <code>lab</code> is selected. Multiple statements allowed (run all with Ctrl/⌘+Enter).
  Data persists until a challenge is started or you reset.</p>${editorHTML("ed", S.sandboxSql)}
  <div class="toolbar"><button class="primary" id="run">▶ Run</button><button id="reset">Reset sandbox</button><button id="sch">Refresh schema</button></div>
  <div id="out"></div><details open><summary>Schema</summary><div class="schema" id="schema"></div></details>`;
  const ta = $("#ed"), run = () => { S.sandboxSql = ta.value; save(); runSql(ta.value, $("#out"), $("#run")).then(refresh); };
  const schemaEl = $("#schema"), refresh = async () => { const h = await schemaHTML(); schemaEl.innerHTML = h; };
  bindEditor(ta, run); $("#run").onclick = run; $("#sch").onclick = refresh;
  $("#reset").onclick = async () => { if (confirm("Drop everything in the sandbox?")) { await api("/api/reset", {}); refresh(); } };
  refresh();
}

// ───────────── practice ─────────────
async function practice(m, id) {
  const c = IDX.challenges[id]; if (!c) { m.innerHTML = "<h1>Unknown challenge</h1>"; return; }
  const o = objById[c.objective], inExam = S.exam && !S.exam.finished && S.exam.ids.includes(id);
  let nav = "";
  if (inExam) {
    if (S.exam.cur !== id) { S.exam.cur = id; save(); updateExamReturn("/practice/" + id); }
    const ids = S.exam.ids, k = ids.indexOf(id), prev = ids[k - 1], next = ids[k + 1];
    nav = `<div class="toolbar examnav">
      ${prev ? `<a class="btn" href="#/practice/${prev}">← Previous task</a>` : `<button disabled>← Previous task</button>`}
      <b>Task ${k + 1} / ${ids.length}</b>
      ${next ? `<a class="btn primary" href="#/practice/${next}">Next task →</a>` : `<a class="btn primary" href="#/exam">Review &amp; finish →</a>`}
      <a class="btn" href="#/exam">Exam overview</a></div>`;
  }
  m.innerHTML = `${nav}<div class="muted"><a href="#/obj/${o.id}">${esc(domOfObj[o.id].title)} › ${esc(o.title)}</a></div>
  <h1>${esc(c.title)} ${S.solved[id] ? '<span class="chip ok">solved</span>' : ""}</h1>
  <span class="chip">${stars(c.difficulty)}</span><span class="chip">~${c.minutes} min</span>${c.needs_internet ? '<span class="chip warn">needs internet</span>' : ""}${inExam ? '<span class="chip warn">exam mode</span>' : ""}
  <div class="split" style="margin-top:12px"><div>
    <div class="card md">${md(c.prompt)}</div>
    <div class="toolbar"><button id="hint" ${inExam ? "disabled" : ""}>💡 Hint</button><button id="sol" ${inExam ? "disabled" : ""}>🔑 Solution</button>
      <button id="rst">↺ Reset challenge</button></div>
    <div id="aux"></div>
    <details open><summary>Sandbox tables &amp; files</summary><div class="schema" id="schema"></div></details>
    <p class="muted" style="font-size:12.5px">Relevant docs: ${o.pages.slice(0, 6).map(p => `<a href="#/doc/${p.slug}" target="_blank">${esc(p.title)}</a>`).join(" · ")}</p>
  </div><div>
    ${editorHTML("ed", S.editors[id])}
    <div class="toolbar"><button class="primary" id="run" disabled>▶ Run</button><button id="chk" disabled>✅ Check my work</button><span id="busy" class="muted">preparing sandbox…</span></div>
    <div id="verdict"></div><div id="out"></div>
  </div></div>`;
  enhanceCode(m);
  // the user may navigate away (e.g. exam Next/Previous) while a request is in flight
  const busy = $("#busy"), schemaEl = $("#schema"), alive = () => busy.isConnected;
  const ta = $("#ed"), refresh = async () => { const h = await schemaHTML(); schemaEl.innerHTML = h; };
  const ensure = async (force) => {
    const btns = ["#run", "#chk", "#rst"].map(sel => $(sel));
    btns.forEach(b => b.disabled = true); busy.textContent = "preparing sandbox…";
    try {
      const st = await api("/api/schema");
      if (!alive()) return false;
      if (force || st.current !== id) {
        const r = await api("/api/start", { id });
        if (!alive()) return false;
        if (r.error) { $("#out").innerHTML = `<div class="err">${esc(r.error)}</div>`; return false; }
      }
      await refresh(); return true;
    } finally {
      if (alive()) { busy.textContent = ""; btns.forEach(b => b.disabled = false); }
    }
  };
  const run = async () => { S.editors[id] = ta.value; save(); await runSql(ta.value, $("#out"), $("#run")); refresh(); };
  bindEditor(ta, run); $("#run").onclick = run;
  $("#rst").onclick = async () => { if (confirm("Reset the sandbox to this challenge's starting state?")) { await ensure(true); $("#verdict").innerHTML = ""; $("#out").innerHTML = ""; } };
  $("#hint").onclick = () => $("#aux").innerHTML = `<div class="card md">💡 ${md(c.hint || "No hint.")}</div>`;
  $("#sol").onclick = async () => { const r = await api("/api/solution/" + id); $("#aux").innerHTML = `<div class="card"><b>Reference solution</b><pre class="sql">${esc(r.solution.join(";\n\n") + ";")}</pre></div>`; };
  $("#chk").onclick = async () => {
    S.editors[id] = ta.value; save(); $("#chk").disabled = true;
    const r = await api("/api/check", { id, sql: ta.value });
    $("#chk").disabled = false;
    if (r.error) { $("#verdict").innerHTML = `<div class="banner bad">${esc(r.error)}</div>`; return; }
    if (r.passed) { S.solved[id] = Date.now(); }
    if (S.exam && !S.exam.finished && S.exam.ids.includes(id)) S.exam.results[id] = r.passed ? 1 : 0;
    save(); renderSide("/practice/" + id);
    $("#verdict").innerHTML = `<div class="banner ${r.passed ? "ok" : "bad"}">${r.passed ? "🎉 All checks passed" : "Not there yet"}</div>` +
      r.checks.map(k => `<div class="check ${k.ok ? "ok" : "fail"}">${esc(k.msg)}${k.detail ? `<span class="d">${esc(k.detail)}</span>` : ""}</div>`).join("");
    refresh();
  };
  await ensure(false);
}

// ───────────── quiz ─────────────
let QZ = null;
function quiz(m, qs) {
  const scope = qs.get("scope");
  if (!scope && !QZ) {
    const opts = IDX.domains.map(d => `<optgroup label="${esc(d.title)}">${d.objectives.map(o => `<option value="${o.id}">${esc(o.title)}</option>`).join("")}</optgroup>`).join("");
    m.innerHTML = `<h1>Concept quiz</h1><p class="muted">${QUIZ.length} questions. The real exam is hands-on – use this to lock in the details that matter.</p>
    <div class="card"><p><label>Scope <select id="sc"><option value="all">All objectives</option>${opts}</select></label>
    <label style="margin-left:12px">Questions <select id="n"><option>10</option><option>20</option><option value="999">all</option></select></label></p>
    <button class="primary" id="go">Start</button> ${S.wrong.length ? `<a class="btn" href="#/quiz?scope=wrong">Review ${S.wrong.length} missed</a>` : ""}</div>`;
    $("#go").onclick = () => { QZ = mkQuiz($("#sc").value, +$("#n").value); route(); };
    return;
  }
  if (scope && (!QZ || QZ.scope !== scope)) { QZ = mkQuiz(scope, 999); QZ.scope = scope; }
  if (!QZ.list.length) { m.innerHTML = "<h1>Nothing to show</h1><a href='#/quiz'>back</a>"; QZ = null; return; }
  drawQ(m);
}
function mkQuiz(scope, n) {
  let list = QUIZ.map((q, i) => ({ ...q, i }));
  if (scope === "wrong") list = list.filter(q => S.wrong.includes(q.i));
  else if (scope !== "all") list = list.filter(q => q.objective === scope);
  // shuffle each question's options (source data has most answers at index 0) and remap the answer
  list = shuffle(list).slice(0, n).map(q => {
    const order = shuffle(q.options.map((_, k) => k));
    return { ...q, options: order.map(k => q.options[k]), answer: order.indexOf(q.answer) };
  });
  return { list, pos: 0, score: 0, answered: false, missed: [] };
}
function drawQ(m) {
  const z = QZ;
  if (z.pos >= z.list.length) {
    m.innerHTML = `<h1>Done: ${z.score}/${z.list.length}</h1><div class="bar"><i style="width:${z.score / z.list.length * 100}%"></i></div>` +
      (z.missed.length ? "<h2>Review</h2>" + z.missed.map(q => `<div class="card"><b>${esc(q.q)}</b><br>✔ ${esc(q.options[q.answer])}<div class="md">${md(q.explain)}</div><a href="#/obj/${q.objective}">${esc(objById[q.objective].title)}</a></div>`).join("") : "<p>Perfect!</p>") +
      `<p><button id="again" class="primary">New quiz</button></p>`;
    $("#again").onclick = () => { QZ = null; location.hash = "#/quiz"; route(); }; return;
  }
  const q = z.list[z.pos];
  m.innerHTML = `<div class="muted">Question ${z.pos + 1}/${z.list.length} · ${esc(objById[q.objective].title)} · <a href="#/quiz" id="quit">end quiz</a></div><h2 style="margin-top:6px">${esc(q.q)}</h2>
  <div id="opts">${q.options.map((o, i) => `<button class="q-opt" data-i="${i}">${esc(o)}</button>`).join("")}</div><div id="fb"></div>`;
  $("#quit").onclick = e => { e.preventDefault(); QZ = null; location.hash = "#/quiz"; route(); };
  m.querySelectorAll(".q-opt").forEach(b => b.onclick = () => {
    if (z.answered) return; z.answered = true;
    const i = +b.dataset.i, ok = i === q.answer, st = (S.quiz[q.objective] ||= { c: 0, t: 0 });
    st.t++; if (ok) { st.c++; z.score++; S.wrong = S.wrong.filter(x => x !== q.i); } else { z.missed.push(q); if (!S.wrong.includes(q.i)) S.wrong.push(q.i); }
    save();
    m.querySelectorAll(".q-opt").forEach((x, k) => {
      if (k === q.answer) x.classList.add("right");
      else if (k === i) x.classList.add("wrong");
    });
    $("#fb").innerHTML = `<div class="card md">${ok ? "✅ Correct." : "❌ Not quite."} ${md(q.explain)}</div><button class="primary" id="nx">${z.pos + 1 < z.list.length ? "Next" : "Finish"}</button>`;
    $("#nx").onclick = () => { z.pos++; z.answered = false; drawQ(m); };
  });
}

// ───────────── mock exam ─────────────
const EXAM_SECS = 2 * 3600;
function examLeft() { return S.exam ? Math.max(0, EXAM_SECS - Math.floor((Date.now() - S.exam.start) / 1000)) : 0; }
function fmt(s) { return `${String(s / 3600 | 0).padStart(1, "0")}:${String((s / 60 | 0) % 60).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}`; }
// floating "back to exam" button shown on any page other than the current exam task
function updateExamReturn(path = (location.hash.slice(1) || "/").split("?")[0]) {
  const a = $("#examReturn"), e = S.exam;
  if (!e || e.finished) { a.hidden = true; return; }
  const cur = e.ids.includes(e.cur) ? e.cur : e.ids[0];
  if (path === "/practice/" + cur) { a.hidden = true; return; }
  const k = e.ids.indexOf(cur), href = "#/practice/" + cur, txt = `← Back to exam · task ${k + 1}/${e.ids.length}`;
  if (a.getAttribute("href") !== href) a.setAttribute("href", href);
  if (a.textContent !== txt) a.textContent = txt;
  a.title = IDX.challenges[cur]?.title || "";
  a.hidden = false;
}
function tickExam() {
  updateExamReturn();
  const b = $("#examBar");
  if (!S.exam || S.exam.finished) { b.hidden = true; return; }
  b.hidden = false; const left = examLeft(); b.textContent = `⏱ ${fmt(left)} · exam in progress`; b.onclick = () => location.hash = "#/exam";
  const el = $("#examLeft"); if (el) el.textContent = `⏱ ${fmt(left)} left`;
  if (!left) {  // time is up: stop counting further checks, like the real exam
    finishExam();
    alert("Time is up! The exam has been finished – see your results.");
    if (location.hash === "#/exam") route(); else location.hash = "#/exam";
  }
}
function finishExam() {
  const e = S.exam; if (!e || e.finished) return;
  e.finished = true;
  const passed = e.ids.filter(i => e.results[i] === 1).length;
  S.history.unshift({ when: Date.now(), passed, total: e.ids.length, secs: Math.min(EXAM_SECS, Math.floor((Date.now() - e.start) / 1000)) });
  save(); tickExam();
}
function exam(m) {
  if (!S.exam) {
    const objsWith = net => new Set(Object.values(IDX.challenges).filter(c => net || !c.needs_internet).map(c => c.objective)).size;
    const n = Math.min(objsWith(false), 10);
    m.innerHTML = `<h1>Mock exam</h1><p>Simulates the real exam: a set of hands-on tasks in a fixed <b>2-hour</b> window. Documentation is allowed (use the search / library). Hints and solutions are disabled until you finish. Tasks that need internet are excluded unless you tick the box.</p>
    <div class="card"><label>Tasks <input id="cnt" type="number" min="1" max="${objsWith(false)}" value="${n}" style="width:70px"></label> <span class="muted" id="cntMax">(max ${objsWith(false)}: one task per objective)</span>
    <label style="margin-left:14px"><input type="checkbox" id="net"> include internet tasks</label><p><button class="primary" id="go">Start the 2-hour clock</button></p></div>
    ${S.history.length ? "<h2>History</h2>" + S.history.map(h => `<div class="card">${new Date(h.when).toLocaleString()} – <b>${h.passed}/${h.total}</b> in ${fmt(h.secs)}</div>`).join("") : ""}`;
    $("#net").onchange = () => { const mx = objsWith($("#net").checked); $("#cnt").max = mx; $("#cntMax").textContent = `(max ${mx}: one task per objective)`; };
    $("#go").onclick = () => {
      const mx = objsWith($("#net").checked), want = Math.round(+$("#cnt").value);
      if (!(want >= 1 && want <= mx)) { alert(`Choose between 1 and ${mx} tasks.`); $("#cnt").focus(); return; }
      let pool = Object.values(IDX.challenges).filter(c => $("#net").checked || !c.needs_internet);
      const byObj = {}; shuffle(pool).forEach(c => (byObj[c.objective] ||= []).push(c));
      const picks = shuffle(Object.values(byObj).map(a => a[0])).slice(0, want);
      S.exam = { start: Date.now(), ids: picks.map(c => c.id), results: {}, finished: false }; save(); tickExam(); route();
    };
    return;
  }
  const e = S.exam, left = examLeft();
  const rows = e.ids.map((id, i) => { const c = IDX.challenges[id]; const r = e.results[id]; return `<div class="card">${i + 1}. <a href="#/practice/${id}"><b>${esc(c.title)}</b></a> <span class="chip">${esc(objById[c.objective].title)}</span> ${e.finished ? (r ? '<span class="chip ok">passed</span>' : '<span class="chip">not passed</span>') : r === 1 ? '<span class="chip ok">checked ✔</span>' : r === 0 ? '<span class="chip warn">checked ✘</span>' : ""}</div>`; }).join("");
  const passed = e.ids.filter(i => e.results[i] === 1).length;
  m.innerHTML = `<h1>Mock exam ${e.finished ? "– finished" : ""}</h1>
  ${e.finished ? `<div class="banner ${passed / e.ids.length >= 0.7 ? "ok" : "bad"}">Score ${passed}/${e.ids.length} (${Math.round(passed / e.ids.length * 100)}%)</div>` : `<h2 id="examLeft">⏱ ${fmt(left)} left</h2>`}
  ${!e.finished ? (() => { const nx = e.ids.find(i => e.results[i] == null) || e.ids[0]; return `<p><a class="btn primary" href="#/practice/${nx}">${Object.keys(e.results).length ? "Continue" : "Start"}: task ${e.ids.indexOf(nx) + 1} →</a></p>`; })() : ""}
  ${rows}<p>${e.finished ? '<button id="done" class="primary">Close</button>' : '<button id="fin" class="primary">Finish exam</button> <button id="abort">Abort</button>'}</p>`;
  if (e.finished) $("#done").onclick = () => { S.exam = null; save(); tickExam(); route(); };
  else {
    $("#fin").onclick = () => { if (!confirm("Finish and reveal results?")) return; finishExam(); route(); };
    $("#abort").onclick = () => { if (confirm("Discard this exam?")) { S.exam = null; save(); tickExam(); route(); } };
  }
}

boot();
