/* LeetStats app. Vanilla JS, no build step: build.py inlines this file. */
(() => {
"use strict";

// ===========================================================================
// Utilities
// ===========================================================================
const DATA = JSON.parse(document.getElementById("data").textContent);
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const MIN = 60e3, HOUR = 3600e3, DAY = 86400e3;
const now = () => Date.now();
const pad2 = (n) => String(n).padStart(2, "0");
const dayKey = (t = now()) => { const d = new Date(t); return `${d.getFullYear()}-${pad2(d.getMonth() + 1)}-${pad2(d.getDate())}`; };
const startOfDay = (t = now()) => { const d = new Date(t); d.setHours(0, 0, 0, 0); return d.getTime(); };
const endOfDay = (t = now()) => startOfDay(t) + DAY - 1;
const fmtClock = (ms) => { const s = Math.floor(ms / 1000); const h = Math.floor(s / 3600); const m = Math.floor((s % 3600) / 60); return (h ? h + ":" + pad2(m) : m) + ":" + pad2(s % 60); };
const fmtDur = (ms) => ms == null ? "–" : ms < 60e3 ? Math.round(ms / 1000) + "s" : ms < 3600e3 ? Math.round(ms / 60e3) + " min" : (ms / 3600e3).toFixed(1) + " h";
const fmtIn = (ms) => ms <= 0 ? "now" : ms < HOUR ? Math.round(ms / MIN) + " min" : ms < DAY ? Math.round(ms / HOUR) + " h" : Math.round(ms / DAY) + " d";
const median = (xs) => { if (!xs.length) return null; const s = [...xs].sort((a, b) => a - b); const m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; };
const pct = (x) => x == null || isNaN(x) ? "–" : Math.round(x * 100) + "%";
const isMac = /Mac|iPhone|iPad/.test(navigator.platform || navigator.userAgent);
const MOD = isMac ? "Cmd" : "Ctrl";

function toast(msg, ms = 2200) {
  const t = $("#toast"); t.textContent = msg; t.hidden = false;
  clearTimeout(toast._t); toast._t = setTimeout(() => (t.hidden = true), ms);
}

function modal(html, { onOpen } = {}) {
  const back = $("#modal"); $("#modal-body").innerHTML = html; back.hidden = false;
  const close = () => { back.hidden = true; $("#modal-body").innerHTML = ""; };
  back.onclick = (e) => { if (e.target === back) close(); };
  $$("[data-close]", back).forEach((b) => (b.onclick = close));
  if (onOpen) onOpen(close);
  return close;
}

function confirmBox(title, body, okLabel = "OK") {
  return new Promise((resolve) => {
    modal(`<h2>${esc(title)}</h2><p class="muted">${body}</p><div class="acts"><button class="btn" data-close>Cancel</button><button class="btn primary" id="cb-ok">${esc(okLabel)}</button></div>`, {
      onOpen: (close) => {
        $("#cb-ok").onclick = () => { close(); resolve(true); };
        $$("[data-close]").forEach((b) => b.addEventListener("click", () => resolve(false)));
        $("#cb-ok").focus();
      },
    });
  });
}

function highlight(root = document) {
  if (!window.CodeMirror || !CodeMirror.runMode) return;
  $$("pre.code:not([data-hl])", root).forEach((pre) => {
    const code = pre.querySelector("code") || pre;
    const text = code.textContent;
    code.innerHTML = "";
    const lang = (pre.dataset.lang || "python").toLowerCase();
    const mode = ["shell", "bash", "sh", "console"].includes(lang) ? "shell" : lang;
    CodeMirror.runMode(text, CodeMirror.modes[mode] ? mode : "python", code);
    pre.setAttribute("data-hl", "1");
    pre.classList.add("cm-s-default");
  });
}
const codeBlock = (src, lang) => `<pre class="code"${lang ? ` data-lang="${esc(lang)}"` : ""}><code>${esc(src)}</code></pre>`;

// ===========================================================================
// Data indexes
// ===========================================================================
const PROBS = DATA.problems;                       // already in learning-path order
const BY_ID = Object.fromEntries(PROBS.map((p) => [p.id, p]));
const PATH = PROBS.map((p) => p.id);
const SECTIONS = DATA.sections.filter((s) => PROBS.some((p) => p.section === s.key));
const SEC_TITLE = Object.fromEntries(DATA.sections.map((s) => [s.key, s.title]));
const CHAINS = (DATA.sections.find((s) => s.key === "chains") || {}).chains || {};
const CARD_LEVELS = [["basics", "Basics"], ["core", "Core"], ["advanced", "Advanced"]];
const LEVEL_TITLE = Object.fromEntries(CARD_LEVELS);
const LEVEL_OF_DIFF = { Easy: "basics", Medium: "core", Hard: "advanced" };
const ALL_CARDS = [
  ...PROBS.map((p) => ({ id: "rc:" + p.id, type: "recall", section: p.section, level: LEVEL_OF_DIFF[p.difficulty] || "core",
    topic: p.tags[0] || "", front: p.recall, back: p.hint2, pid: p.id })),
  ...DATA.cards.recall_extra.map((c) => ({ level: "core", ...c, type: "recall", extra: true })),
  ...DATA.cards.predict.map((c) => ({ level: "core", ...c, type: "predict" })),
];
const CARD_BY_ID = Object.fromEntries(ALL_CARDS.map((c) => [c.id, c]));
// Interview deck (content/interview.py): one dated interview, cards unlocked day by day and
// reviewed every day after. Its review state lives in S().cards under its iv-NNN ids (so it syncs).
const IV = DATA.interview && DATA.interview.cards && DATA.interview.cards.length ? DATA.interview : null;
const RUBRIC = [
  "Inspected dtypes, shapes and missing values before modelling",
  "Set a baseline (dummy model or simple heuristic) to beat",
  "Avoided leakage: preprocessing fitted inside the CV / on train only, no future info",
  "Cross-validated properly (stratified / grouped / time-ordered as the data requires)",
  "Chose and justified the metric for the business question",
  "Interpreted the results (drivers, coefficients or importances, error analysis)",
  "Made at least one useful plot",
];

// ===========================================================================
// Store (localStorage; every access wrapped in try/catch)
// ===========================================================================
// NEVER change STORE_KEY or problem/card ids: saved progress is keyed by them.
const STORE_KEY = "dsdrill.v1";   // kept from the old name "DS Drill" so saved progress carries over
let afterSave = null;             // set by Sync: called after every successful local save
const Store = (() => {
  let mem = null, timer = null, ok = true;
  const defaults = () => ({
    v: 1, problems: {}, drafts: {}, reviewDrafts: {}, cards: {}, days: {}, mock: [], pgDrafts: {},
    settings: { theme: "system", newPerSection: 1, cardsNewPerDay: 20, deck: "all" },
    filters: { section: "", topics: [], diff: "", status: "" },
    knownIds: null, newIds: [], today: null, lastVisit: null, lastProblem: null, created: now(),
  });
  function load() {
    let raw = null;
    try { raw = localStorage.getItem(STORE_KEY); } catch (e) { ok = false; }
    try { mem = raw ? merge(defaults(), JSON.parse(raw)) : defaults(); } catch (e) { mem = defaults(); }
  }
  function merge(d, x) {
    for (const k of Object.keys(x || {})) {
      if (d[k] && typeof d[k] === "object" && !Array.isArray(d[k]) && x[k] && typeof x[k] === "object" && !Array.isArray(x[k])) d[k] = { ...d[k], ...x[k] };
      else d[k] = x[k];
    }
    return d;
  }
  function flush() {
    try { localStorage.setItem(STORE_KEY, JSON.stringify(mem)); ok = true; }
    catch (e) { if (ok) toast("Could not save progress (storage blocked or full). Export to keep it."); ok = false; }
    if (afterSave) afterSave();
  }
  function save(immediate) { clearTimeout(timer); if (immediate) flush(); else timer = setTimeout(flush, 250); }
  function replace(obj) { mem = merge(defaults(), obj); flush(); }
  return { load, save, replace, get d() { return mem; }, get ok() { return ok; }, defaults };
})();
const S = () => Store.d;
window.addEventListener("beforeunload", () => Store.save(true));
// Ask the browser not to evict this site's storage under pressure (no prompt in most browsers).
try { if (navigator.storage && navigator.storage.persist) navigator.storage.persist().catch(() => {}); } catch (e) { /* ignore */ }

// ===========================================================================
// Cross-device sync: a private GitHub gist holds a copy of the progress.
// The token and gist id stay on this device (separate key, never exported or synced).
// Every sync = pull, merge (newest activity wins per problem/card), save, push.
// ===========================================================================
const SYNC_KEY = "leetstats.sync";
const SYNC_FILE = "leetstats-progress.json";
function problemActivity(p) {
  return Math.max(p.lastSeen || 0, (p.srs && p.srs.last) || 0, (p.last && p.last.t) || 0, p.lastPassAt || 0, p.lastFailAt || 0, p.solvedAt || 0);
}
// Merge `remote` progress into `local` (in place). Idempotent: merging the same data twice changes nothing.
function mergeProgress(local, remote) {
  let changed = false;
  const lp = local.problems || (local.problems = {}), rp = remote.problems || {};
  for (const [id, r] of Object.entries(rp)) {
    const l = lp[id];
    if (!l) { lp[id] = r; changed = true; continue; }
    if (problemActivity(r) > problemActivity(l)) {
      const keep = { firstSolvedAt: l.firstSolvedAt, firstTry: l.firstTry };
      lp[id] = { ...r };
      if (keep.firstSolvedAt && (!r.firstSolvedAt || keep.firstSolvedAt < r.firstSolvedAt)) Object.assign(lp[id], keep);
      changed = true;
    }
    const m = lp[id];
    for (const k of ["attempts", "passes", "fails", "runs", "peeks", "hintsUsed"]) {
      const v = Math.max(l[k] || 0, r[k] || 0);
      if ((m[k] || 0) !== v) { m[k] = v; changed = true; }
    }
    const solved = Math.max(l.solvedAt || 0, r.solvedAt || 0);
    if (solved && m.solvedAt !== solved) { m.solvedAt = solved; changed = true; }
  }
  const lc = local.cards || (local.cards = {}), rc = remote.cards || {};
  for (const [id, r] of Object.entries(rc)) {
    const l = lc[id];
    if (!l || (r.last || 0) > (l.last || 0)) { lc[id] = r; changed = true; }
  }
  const ld = local.days || (local.days = {}), rd = remote.days || {};
  for (const [k, r] of Object.entries(rd)) {
    const l = ld[k] || (ld[k] = {});
    for (const [f, v] of Object.entries(r)) if (typeof v === "number" && v > (l[f] || 0)) { l[f] = v; changed = true; }
  }
  for (const key of ["drafts", "reviewDrafts", "pgDrafts"]) {      // keep this device's drafts, add missing ones
    const l = local[key] || (local[key] = {});
    for (const [id, v] of Object.entries(remote[key] || {})) if (!(id in l)) { l[id] = v; changed = true; }
  }
  const seen = new Set((local.mock || []).map((a) => a.start));
  for (const a of remote.mock || []) if (!seen.has(a.start)) { (local.mock || (local.mock = [])).push(a); changed = true; }
  if (changed && local.mock) local.mock.sort((a, b) => (a.start || 0) - (b.start || 0));
  if (remote.created && (!local.created || remote.created < local.created)) local.created = remote.created;
  return changed;
}
const Sync = (() => {
  let cfg = null, busy = false, dirty = false, timer = null, again = false;
  const listeners = new Set();
  function loadCfg() { try { cfg = JSON.parse(localStorage.getItem(SYNC_KEY) || "null"); } catch (e) { cfg = null; } }
  function saveCfg() { try { if (cfg) localStorage.setItem(SYNC_KEY, JSON.stringify(cfg)); else localStorage.removeItem(SYNC_KEY); } catch (e) { /* ignore */ } }
  const emit = () => listeners.forEach((f) => { try { f(); } catch (e) { /* ignore */ } });
  async function api(path, opts = {}) {
    const headers = { Accept: "application/vnd.github+json", Authorization: "Bearer " + cfg.token };
    if (opts.body) headers["Content-Type"] = "application/json";
    const r = await fetch("https://api.github.com" + path, { ...opts, headers, cache: "no-store" });
    if (!r.ok) {
      const msg = r.status === 401 ? "the token was rejected (expired or revoked?)"
        : r.status === 403 || r.status === 404 ? "the token can't access gists (it needs the gist permission)" : `GitHub answered ${r.status}`;
      throw new Error(msg);
    }
    return r.json();
  }
  const payload = () => JSON.stringify({ app: "leetstats", synced: new Date().toISOString(), data: S() });
  async function findOrCreate() {
    for (let page = 1; page <= 10; page++) {
      const list = await api(`/gists?per_page=100&page=${page}`);
      const g = list.find((x) => x.files && x.files[SYNC_FILE]);
      if (g) return g.id;
      if (list.length < 100) break;
    }
    const g = await api("/gists", { method: "POST", body: JSON.stringify({
      description: "LeetStats progress (synced between devices)", public: false, files: { [SYNC_FILE]: { content: payload() } } }) });
    return g.id;
  }
  async function pull() {
    const g = await api(`/gists/${cfg.gist}`);
    const f = g.files && g.files[SYNC_FILE];
    if (!f) return null;
    const text = f.truncated ? await (await fetch(f.raw_url, { cache: "no-store" })).text() : f.content;
    const obj = JSON.parse(text);
    return obj && (obj.data || obj);
  }
  async function now_(why) {
    if (!cfg || !cfg.token) return false;
    if (busy) { again = true; return false; }
    busy = true; cfg.state = "syncing"; emit();
    let changed = false;
    try {
      if (!cfg.gist) { cfg.gist = await findOrCreate(); saveCfg(); }
      const remote = await pull();
      dirty = false;
      if (remote && remote.problems) changed = mergeProgress(S(), remote);
      if (changed) Store.save(true);
      await api(`/gists/${cfg.gist}`, { method: "PATCH", body: JSON.stringify({ files: { [SYNC_FILE]: { content: payload() } } }) });
      cfg.lastSync = Date.now(); cfg.error = null; cfg.state = "ok";
    } catch (e) {
      cfg.error = String((e && e.message) || e); cfg.state = "error"; dirty = true;
    } finally {
      busy = false; saveCfg(); emit();
    }
    if (changed) { updateBadges(); if ($("#modal").hidden) route(); }
    if (again) { again = false; schedule(2000); }
    return changed;
  }
  function schedule(ms) { clearTimeout(timer); timer = setTimeout(() => now_("scheduled"), ms); }
  function onSaved() {
    if (!cfg || !cfg.token) return;
    dirty = true;
    if (busy) again = true; else schedule(15000);
  }
  function init() {
    loadCfg();
    afterSave = onSaved;
    document.addEventListener("visibilitychange", () => {
      if (!cfg || !cfg.token) return;
      if (document.visibilityState === "hidden") { if (dirty) { clearTimeout(timer); now_("hidden"); } }
      else schedule(500);                            // back on this tab: fetch the other device's progress
    });
    setInterval(() => { if (cfg && cfg.token && dirty) now_("interval"); }, 120e3);
    if (cfg && cfg.token) now_("start");
  }
  async function connect(token) {
    cfg = { token: token.trim(), gist: null };
    try {
      const me = await api("/user");
      cfg.login = me.login;
    } catch (e) { cfg = null; throw e; }
    saveCfg();
    const changed = await now_("connect");
    if (cfg && cfg.state === "error") throw new Error(cfg.error);
    return changed;
  }
  function disconnect() { cfg = null; saveCfg(); clearTimeout(timer); emit(); }
  return { init, connect, disconnect, now: now_, get cfg() { return cfg; }, on: (f) => listeners.add(f) };
})();

// ===========================================================================
// Progress + spaced repetition (shared by problems and flashcards)
// ===========================================================================
const LADDER = [1, 3, 7, 21, 60, 150];          // days for stage 1..6
function schedule(srs, rating, t = now(), againMs = 10 * MIN) {
  const prev = srs || { stage: 0, reps: 0, lapses: 0 };
  if (rating === "again") return { stage: 0, due: t + againMs, reps: (prev.reps || 0) + 1, lapses: (prev.lapses || 0) + 1, last: t };
  let s = prev.stage || 0;
  if (rating === "hard") s = Math.max(1, s);
  else if (rating === "good") s = s + 1;
  else if (rating === "easy") s = s + 2;
  s = Math.min(s, LADDER.length);
  return { stage: s, due: t + LADDER[s - 1] * DAY, reps: (prev.reps || 0) + 1, lapses: prev.lapses || 0, last: t };
}
function previewInterval(srs, rating, againMs) { const n = schedule(srs, rating, 0, againMs); return fmtIn(n.due); }

const EMPTY = Object.freeze({});
const getP = (id) => S().problems[id] || EMPTY;
function P(id) {
  const all = S().problems;
  if (!all[id]) all[id] = { attempts: 0, passes: 0, fails: 0, runs: 0, peeks: 0, times: [], cur: freshAttempt() };
  if (!all[id].cur) all[id].cur = freshAttempt();
  return all[id];
}
function freshAttempt() { return { fails: 0, hints: 0, peeked: false, unlocked: false, timeMs: 0, submits: 0 }; }
function status(id) { const p = getP(id); return p.solvedAt ? "solved" : (p.attempts || p.runs || p.peeks) ? "attempted" : "new"; }
function isDue(id, t = now()) { const p = getP(id); return !!p.flagged || !!(p.srs && p.srs.due <= t); }
function dueReason(id) {
  const p = getP(id);
  if (p.flagged) return "flagged";
  if (p.cur && p.cur.peeked) return "peeked";
  if (p.last && p.last.ok === false) return "failed";
  return "scheduled";
}
function day(key = dayKey()) { const d = S().days; return d[key] || (d[key] = { solved: 0, reviews: 0, cards: 0, submits: 0, newCards: 0 }); }

function recordRun(id) { const p = P(id); p.runs++; p.lastSeen = now(); Store.save(); }
function recordHint(id, level) { const p = P(id); p.cur.hints = Math.max(p.cur.hints, level); p.hintsUsed = (p.hintsUsed || 0) + 1; Store.save(); }
function recordPeek(id) {
  const p = P(id);
  if (!p.cur.peeked) { p.peeks++; p.cur.peeked = true; }
  p.peeked = true;
  p.srs = { ...(p.srs || {}), stage: 0, due: now(), last: now() };
  Store.save();
}
function recordSubmit(id, passed, review) {
  const p = P(id), t = now(), d = day();
  p.attempts++; p.cur.submits++; d.submits++;
  if (passed) {
    p.passes++;
    const firstEver = !p.solvedAt;
    const clean = !p.cur.hints && !p.cur.peeked && !p.cur.fails;
    if (firstEver) { p.firstTry = p.attempts === 1; p.firstSolvedAt = t; }
    p.solvedAt = t; p.lastPassAt = t;
    p.times.push(Math.round(p.cur.timeMs)); if (p.times.length > 20) p.times.shift();
    const base = p.cur.peeked ? { stage: 0 } : p.srs;
    p.srs = schedule(base, p.cur.peeked ? "hard" : clean ? "good" : "hard", t);
    if (review || !firstEver) d.reviews++; else d.solved++;
    p.last = { ok: true, t, clean, timeMs: p.cur.timeMs };
    p.cur = freshAttempt();
    delete S().reviewDrafts[id];
  } else {
    p.fails++; p.cur.fails++; p.cur.unlocked = true; p.lastFailAt = t;
    p.srs = { ...(p.srs || {}), stage: 0, due: t, last: t };
    p.last = { ok: false, t };
  }
  Store.save();
}

// ===========================================================================
// Python runtime manager (Web Worker from an inline Blob)
// ===========================================================================
const Py = (() => {
  const st = { worker: null, ready: false, booting: false, text: "Python idle", pkgs: {}, bgDone: false, error: null, current: null, seq: 0, waiters: [] };
  const BG = ["matplotlib", "seaborn", "scipy", "scikit-learn", "statsmodels"];
  const listeners = new Set();
  const emit = () => listeners.forEach((f) => f(st));

  function start() {
    if (st.worker) return;
    st.booting = true; st.ready = false; st.error = null; st.pkgs = {}; st.bgDone = false; st.text = "Starting Python…"; emit();
    const src = $("#worker-src").textContent;
    const url = URL.createObjectURL(new Blob([src], { type: "text/javascript" }));
    const w = new Worker(url);
    st.worker = w;
    w.onmessage = (e) => onMsg(e.data);
    w.onerror = (e) => { st.error = e.message || "worker error"; st.text = "Python failed to start"; emit(); };
    w.postMessage({
      type: "init", indexURL: DATA.pyodide.indexURL, seaborn: DATA.pyodide.seaborn,
      files: DATA.runtime, solutions: Object.fromEntries(PROBS.map((p) => [p.id, p.solution])),
    });
  }
  function onMsg(m) {
    if (m.type === "status") { st.text = m.text; }
    else if (m.type === "ready") { st.ready = true; st.booting = false; st.text = "Python ready"; st.waiters.splice(0).forEach((f) => f()); }
    else if (m.type === "fatal") { st.error = m.error; st.booting = false; st.text = "Python failed to load"; st.waiters.splice(0).forEach((f) => f()); }
    else if (m.type === "pkg") { st.pkgs[m.name] = m.state === "error" ? "error: " + m.error : m.state; }
    else if (m.type === "bg-done") { st.bgDone = true; }
    else if (m.type === "waiting") { if (st.current && st.current.id === m.id && st.current.onWaiting) st.current.onWaiting(m.pkg); }
    else if (m.type === "started") {
      const c = st.current;
      if (c && c.id === m.id) { c.started = now(); if (c.onStarted) c.onStarted(); c.timer = setTimeout(() => stop("timeout"), c.timeout); }
    } else if (m.type === "result") {
      const c = st.current;
      if (c && c.id === m.id) { clearTimeout(c.timer); st.current = null; c.resolve(m.result); }
    }
    emit();
  }
  function whenReady() {
    start();
    if (st.ready || st.error) return Promise.resolve();
    return new Promise((r) => st.waiters.push(r));
  }
  let tail = Promise.resolve();
  function run(job, opts) {          // jobs run one at a time, in order
    const p = tail.then(() => runNow(job, opts));
    tail = p.catch(() => {});
    return p;
  }
  async function runNow(job, { needs = [], timeout = 10000, onWaiting, onStarted } = {}) {
    await whenReady();
    if (st.error) return { internal_error: "Python could not be loaded: " + st.error + "\nCheck your connection (Pyodide loads from cdn.jsdelivr.net) and reload." };
    return new Promise((resolve) => {
      const id = ++st.seq;
      st.current = { id, resolve, timeout, onWaiting, onStarted, timer: null };
      st.worker.postMessage({ type: "job", id, job, needs });
      emit();
    });
  }
  function stop(reason = "stopped") {
    const c = st.current;
    if (st.worker) st.worker.terminate();
    st.worker = null; st.ready = false; st.current = null;
    if (c) { clearTimeout(c.timer); c.resolve({ stopped: reason, elapsed: c.started ? now() - c.started : 0 }); }
    start();
  }
  function bgProgress() { const n = BG.filter((k) => st.pkgs[k] === "loaded").length; return { n, total: BG.length }; }
  return { start, run, stop, whenReady, st, on: (f) => listeners.add(f), bgProgress, BG };
})();

function renderPill() {
  const st = Py.st, pill = $("#py-pill");
  pill.classList.remove("loading", "ready", "busy", "error", "bg");
  const { n, total } = Py.bgProgress();
  let text = st.text;
  if (st.error) pill.classList.add("error");
  else if (st.current) { pill.classList.add("busy"); text = "Running…"; }
  else if (st.ready) {
    pill.classList.add("ready");
    if (!st.bgDone && n < total) { pill.classList.add("bg"); const loadingPkg = Py.BG.find((k) => st.pkgs[k] === "loading"); text = loadingPkg ? `Ready · loading ${loadingPkg}` : "Ready · loading extras"; }
    else text = "Python ready";
  } else if (st.booting) pill.classList.add("loading");
  $("#py-text").textContent = text;
  $("#py-bar").style.width = Math.round((n / total) * 100) + "%";
}
Py.on(renderPill);

// ===========================================================================
// Editors (CodeMirror 5; textarea fallback when the CDN is unreachable)
// ===========================================================================
function makeEditor(host, keys) {
  if (window.CodeMirror) {
    const cm = CodeMirror(host, {
      value: "", mode: "python", lineNumbers: true, indentUnit: 4, tabSize: 4, indentWithTabs: false,
      matchBrackets: true, smartIndent: true, electricChars: true, autofocus: false, spellcheck: false,
      autocorrect: false, autocapitalize: false, inputStyle: "textarea", viewportMargin: 50,
      extraKeys: {
        Tab: (c) => { if (c.somethingSelected()) c.indentSelection("add"); else c.replaceSelection(" ".repeat(4 - (c.getCursor().ch % 4)), "end"); },
        "Shift-Tab": (c) => c.indentSelection("subtract"),
        Backspace: (c) => {
          if (c.somethingSelected()) return CodeMirror.Pass;
          const cur = c.getCursor(), line = c.getLine(cur.line), before = line.slice(0, cur.ch);
          if (cur.ch > 0 && /^ +$/.test(before)) { const n = ((cur.ch - 1) % 4) + 1; c.replaceRange("", { line: cur.line, ch: cur.ch - n }, cur); return; }
          return CodeMirror.Pass;
        },
        "Ctrl-/": "toggleComment", "Cmd-/": "toggleComment",
        ...keys,
      },
    });
    return {
      cm, getValue: () => cm.getValue(), setValue: (v) => { cm.setValue(v); cm.clearHistory(); },
      onChange: (f) => cm.on("changes", f), focus: () => cm.focus(), refresh: () => cm.refresh(),
      blur: () => cm.getInputField().blur(), getSelection: () => cm.getSelection(),
      setCursorEnd: () => { const last = cm.lastLine(); cm.setCursor({ line: last, ch: cm.getLine(last).length }); },
    };
  }
  const ta = document.createElement("textarea");
  ta.className = "fallback"; ta.spellcheck = false; ta.setAttribute("autocapitalize", "off"); ta.setAttribute("autocomplete", "off");
  host.appendChild(ta);
  ta.addEventListener("keydown", (e) => {
    if (e.key === "Tab") {
      e.preventDefault();
      const s = ta.selectionStart; ta.setRangeText("    ", s, ta.selectionEnd, "end");
      ta.dispatchEvent(new Event("input"));
    } else if (e.key === "Enter" && !e.ctrlKey && !e.metaKey && !e.shiftKey) {
      e.preventDefault();
      const s = ta.selectionStart, line = ta.value.slice(0, s).split("\n").pop();
      let ind = line.match(/^ */)[0]; if (/:\s*$/.test(line)) ind += "    ";
      ta.setRangeText("\n" + ind, s, ta.selectionEnd, "end"); ta.dispatchEvent(new Event("input"));
    }
  });
  return {
    cm: null, getValue: () => ta.value, setValue: (v) => (ta.value = v), onChange: (f) => ta.addEventListener("input", f),
    focus: () => ta.focus(), refresh: () => {}, blur: () => ta.blur(),
    getSelection: () => ta.value.slice(ta.selectionStart, ta.selectionEnd),
    setCursorEnd: () => { ta.selectionStart = ta.selectionEnd = ta.value.length; },
  };
}

// ===========================================================================
// Rendering values from the harness
// ===========================================================================
function renderPreview(pv, label) {
  if (!pv) return `<div class="muted small">(nothing)</div>`;
  const lab = label ? `<div class="io-label">${esc(label)}</div>` : "";
  switch (pv.kind) {
    case "df": {
      const dt = pv.dtypes.map(([c, t]) => `<tr><td>${esc(c)}</td><td>${esc(t)}</td></tr>`).join("");
      return `${lab}<div class="io-meta">DataFrame · ${pv.shape[0]} rows × ${pv.shape[1]} columns · ${esc(pv.index)}</div>
        <details class="dtypes"><summary>dtypes</summary><table>${dt}</table></details>
        <div class="tbl-wrap">${pv.html}</div>`;
    }
    case "series":
      return `${lab}<div class="io-meta">Series${pv.name != null ? " '" + esc(pv.name) + "'" : ""} · length ${pv.shape[0]} · dtype ${esc(pv.dtype)} · ${esc(pv.index)}</div><div class="tbl-wrap">${pv.html}</div>`;
    case "array":
      return `${lab}<div class="io-meta">ndarray · shape (${pv.shape.join(", ")}${pv.shape.length === 1 ? "," : ""}) · dtype ${esc(pv.dtype)}</div><pre class="out">${esc(pv.text)}</pre>`;
    case "figure":
      return `${lab}<div class="io-meta">${esc(pv.type || "Figure")}</div>${pv.png ? `<div class="fig"><img alt="figure" src="data:image/png;base64,${pv.png}"></div>` : ""}`;
    case "seq":
      return `${lab}<div class="io-meta">${esc(pv.type)} of ${pv.items.length}</div>` + pv.items.map((it, i) => renderPreview(it, `[${i}]`)).join("");
    case "dict":
      return `${lab}<div class="io-meta">dict</div>` + pv.items.map(([k, v]) => renderPreview(v, k)).join("");
    default:
      return `${lab}<div class="io-meta">${esc(pv.type || "")}</div><pre class="out">${esc(pv.text)}</pre>`;
  }
}

// ===========================================================================
// Problems view
// ===========================================================================
const view = {
  id: null, review: false, queue: null, busy: false, accepted: false, solShown: false,
  editor: null, tick: null, lastTick: 0, runStarted: 0,
};

// ---- Problem view layout: draggable gutters and minimizable panes ----------
// Sizes are per device (localStorage key below), never synced: a phone and a PC want different layouts.
const Layout = (() => {
  const KEY = "leetstats.layout", DEF = { side: 300, ed: 55 };
  let st = {};
  try { st = JSON.parse(localStorage.getItem(KEY) || "{}") || {}; } catch { st = {}; }
  st.min = st.min || {};
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch { /* private mode */ } };
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
  const root = () => $("#view-problems");
  let raf = 0;
  const refresh = () => { cancelAnimationFrame(raf); raf = requestAnimationFrame(() => view.editor && view.editor.refresh()); };
  function apply() {
    const r = root(); if (!r) return;
    r.style.setProperty("--side-w", (st.min.side && window.innerWidth > 1180 ? 30 : st.side || DEF.side) + "px");
    const w = r.clientWidth;
    if (st.min.prob) r.style.setProperty("--prob-w", "30px");
    else if (st.prob && w) {
      const sideW = window.innerWidth > 1180 ? (st.min.side ? 30 : st.side || DEF.side) + 6 : 0;
      r.style.setProperty("--prob-w", clamp(st.prob, 240, Math.max(240, w - sideW - 6 - 320)) + "px");
    } else r.style.removeProperty("--prob-w");
    r.style.setProperty("--ed-h", (st.ed || DEF.ed) + "%");
    // the list is a drawer below 1181 px, so "minimized" only means something on wide screens
    r.classList.toggle("min-side", !!st.min.side && window.innerWidth > 1180);
    ["prob", "res"].forEach((k) => r.classList.toggle("min-" + k, !!st.min[k]));
    r.classList.toggle("max-res", !!st.maxRes);
    $$("[data-min='res']", r).forEach((b) => b.classList.toggle("on", !!st.min.res));
    $$("[data-max='res']", r).forEach((b) => b.classList.toggle("on", !!st.maxRes));
    refresh();
  }
  function drag(e, which) {
    if (e.button !== 0 || e.target.closest("button") || window.innerWidth <= 820) return;
    e.preventDefault();
    const r = root(), wb = $(".workbench", r);
    document.body.classList.add("dragging", which === "wb" ? "drag-row" : "drag-col");
    const move = (ev) => {
      if (which === "side") st.side = clamp(ev.clientX - r.getBoundingClientRect().left, 180, r.clientWidth * 0.4);
      else if (which === "main") {
        const left = $(".prob-wrap", r).getBoundingClientRect().left;
        st.prob = clamp(ev.clientX - left, 240, r.getBoundingClientRect().right - left - 326);
        st.min.prob = false;
      } else {
        const top = $("#editor-host").getBoundingClientRect().top, h = wb.getBoundingClientRect().height;
        st.ed = clamp(((ev.clientY - top) / h) * 100, 10, 85);
        st.min.res = false; st.maxRes = false;
      }
      apply();
    };
    const up = () => {
      window.removeEventListener("pointermove", move);
      document.body.classList.remove("dragging", "drag-row", "drag-col");
      save();
    };
    window.addEventListener("pointermove", move);
    window.addEventListener("pointerup", up, { once: true });
  }
  function init() {
    const r = root();
    $$("[data-gutter]", r).forEach((g) => {
      const which = g.dataset.gutter;
      g.addEventListener("pointerdown", (e) => drag(e, which));
      g.addEventListener("dblclick", (e) => {
        if (e.target.closest("button")) return;
        if (which === "side") delete st.side; else if (which === "main") delete st.prob; else delete st.ed;
        save(); apply();
      });
    });
    $$("[data-min]", r).forEach((b) => (b.onclick = () => {
      const k = b.dataset.min;
      st.min[k] = !st.min[k];
      if (k === "res" && st.min.res) st.maxRes = false;
      save(); apply();
    }));
    $$("[data-restore]", r).forEach((b) => (b.onclick = () => { st.min[b.dataset.restore] = false; save(); apply(); }));
    $$("[data-max='res']", r).forEach((b) => (b.onclick = () => { st.maxRes = !st.maxRes; if (st.maxRes) st.min.res = false; save(); apply(); }));
    window.addEventListener("resize", apply);
    apply();
  }
  return { init, apply };
})();

function initProblemsView() {
  // filters
  const fs = $("#f-section");
  SECTIONS.forEach((s) => fs.insertAdjacentHTML("beforeend", `<option value="${s.key}">${esc(s.title)}</option>`));
  const f = S().filters;
  fs.value = f.section || ""; $("#f-diff").value = f.diff || ""; $("#f-status").value = f.status || "";
  fs.onchange = () => { f.section = fs.value; f.topics = []; buildTopicMenu(); Store.save(); renderList(); };
  $("#f-diff").onchange = (e) => { f.diff = e.target.value; Store.save(); renderList(); };
  $("#f-status").onchange = (e) => { f.status = e.target.value; Store.save(); renderList(); };
  $("#search").oninput = () => renderList();
  buildTopicMenu();
  const mb = $("#f-topic .multi-btn"), pop = $("#f-topic .multi-pop");
  mb.onclick = (e) => { e.stopPropagation(); pop.hidden = !pop.hidden; };
  document.addEventListener("click", (e) => { if (!e.target.closest("#f-topic")) pop.hidden = true; });

  view.editor = makeEditor($("#editor-host"), {
    "Ctrl-Enter": () => doRun("run"), "Cmd-Enter": () => doRun("run"),
    "Shift-Ctrl-Enter": () => doRun("submit"), "Shift-Cmd-Enter": () => doRun("submit"),
    "Alt-N": () => navigate("next"),
  });
  view.editor.onChange(() => saveDraft());
  $("#run-btn").onclick = () => doRun("run");
  $("#submit-btn").onclick = () => doRun("submit");
  $("#stop-btn").onclick = () => Py.stop("stopped");
  $("#hint1-btn").onclick = () => showHint(1);
  $("#hint2-btn").onclick = () => showHint(2);
  $("#sol-btn").onclick = () => showSolution();
  $("#reset-btn").onclick = async () => {
    if (await confirmBox("Reset the editor?", "Your current code for this problem will be replaced by the starter.", "Reset")) {
      view.editor.setValue(BY_ID[view.id].starter); saveDraft(); view.editor.focus();
    }
  };
  $("#next-btn").onclick = () => navigate("next");
  $("#next-more").onclick = (e) => { e.stopPropagation(); $("#next-menu").hidden = !$("#next-menu").hidden; };
  $$("#next-menu [data-nav]").forEach((b) => (b.onclick = () => { $("#next-menu").hidden = true; navigate(b.dataset.nav); }));
  document.addEventListener("click", (e) => { if (!e.target.closest(".split")) $("#next-menu").hidden = true; });
  $("#plist").onclick = (e) => {
    const li = e.target.closest("li[data-id]"); if (!li) return;
    document.body.classList.remove("drawer-open");
    openProblem(li.dataset.id, { queue: null });
  };
  $("#drawer-btn").onclick = () => document.body.classList.toggle("drawer-open");
  // stopwatch: accumulate active time while the problem is visible
  setInterval(() => {
    const t = now(), dt = t - (view.lastTick || t); view.lastTick = t;
    if (!view.id || currentView() !== "problems" || document.hidden || view.accepted) return;
    const p = P(view.id); p.cur.timeMs += Math.min(dt, 5000);
    const w = $("#watch"); if (w) w.textContent = fmtClock(p.cur.timeMs);
    if (Math.random() < 0.1) Store.save();
  }, 1000);
}

function buildTopicMenu() {
  const f = S().filters, pop = $("#f-topic .multi-pop");
  const secs = f.section ? SECTIONS.filter((s) => s.key === f.section) : SECTIONS;
  let html = `<div class="acts"><button type="button" data-all>Clear</button><span class="muted small">pick one or more</span></div>`;
  for (const s of secs) {
    const tags = [...new Set(PROBS.filter((p) => p.section === s.key).flatMap((p) => p.tags))];
    const ordered = (DATA.tags[s.key] || []).filter((t) => tags.includes(t));
    html += `<div class="grp">${esc(s.title)}</div>` + ordered.map((t) => {
      const v = s.key + "|" + t, n = PROBS.filter((p) => p.section === s.key && p.tags.includes(t)).length;
      return `<label><input type="checkbox" value="${esc(v)}" ${f.topics.includes(v) ? "checked" : ""}> ${esc(t)} <span class="muted small">${n}</span></label>`;
    }).join("");
  }
  pop.innerHTML = html;
  pop.onchange = () => { f.topics = $$("input:checked", pop).map((i) => i.value); Store.save(); topicLabel(); renderList(); };
  $("[data-all]", pop).onclick = () => { f.topics = []; $$("input", pop).forEach((i) => (i.checked = false)); Store.save(); topicLabel(); renderList(); };
  topicLabel();
}
function topicLabel() {
  const t = S().filters.topics;
  $("#f-topic .multi-btn").textContent = !t.length ? "All topics" : t.length === 1 ? t[0].split("|")[1] : `${t.length} topics`;
}

function filteredProblems() {
  const f = S().filters, q = $("#search").value.trim().toLowerCase(), t = now();
  return PROBS.filter((p) => {
    if (f.section && p.section !== f.section) return false;
    if (f.topics.length && !p.tags.some((tag) => f.topics.includes(p.section + "|" + tag))) return false;
    if (f.diff && p.difficulty !== f.diff) return false;
    if (f.status) {
      const s = status(p.id);
      if (f.status === "due" ? !isDue(p.id, t) : f.status === "flagged" ? !getP(p.id).flagged : s !== f.status) return false;
    }
    if (q && !(p.title + " " + p.id + " " + p.tags.join(" ") + " " + SEC_TITLE[p.section]).toLowerCase().includes(q)) return false;
    return true;
  });
}

function statusIcon(id) {
  const s = status(id), t = now();
  if (isDue(id, t)) return `<span class="st s-due" title="Due for review">↻</span>`;
  if (s === "solved") return `<span class="st s-solved" title="Solved">✓</span>`;
  if (s === "attempted") return `<span class="st s-attempted" title="Attempted">◐</span>`;
  return `<span class="st s-new" title="Not started">○</span>`;
}

function renderList() {
  const list = filteredProblems(), newIds = new Set(S().newIds);
  let html = "", lastSec = null;
  for (const p of list) {
    if (p.section !== lastSec) { html += `<li class="sec-head">${esc(SEC_TITLE[p.section])}</li>`; lastSec = p.section; }
    const flag = getP(p.id).flagged ? `<span title="Flagged" style="color:var(--review)">⚑</span>` : "";
    html += `<li data-id="${p.id}" class="${p.id === view.id ? "active" : ""}">
      <span class="num">${p.num}</span><span class="ttl">${esc(p.title)}</span>${statusIcon(p.id)}
      <span class="meta"><span class="diff ${p.difficulty}">${p.difficulty}</span>${p.tags.map((t) => `<span class="tag">${esc(t)}</span>`).join("")}${flag}${newIds.has(p.id) ? `<span class="new-badge">NEW</span>` : ""}</span></li>`;
  }
  $("#plist").innerHTML = html || `<li class="sec-head">No problems match.</li>`;
  const solved = PROBS.filter((p) => status(p.id) === "solved").length;
  $("#side-count").textContent = `${list.length} shown · ${solved}/${PROBS.length} solved`;
  const act = $("#plist li.active"); if (act) act.scrollIntoView({ block: "nearest" });
}

function problemPayload(p) {
  return { id: p.id, setup: p.setup, tests: p.tests, solution: p.solution, compare: p.compare, plot: p.plot,
    mutation_check: p.mutation_check, expected_plots: p.expected_plots };
}

function openProblem(id, { review = false, queue } = {}) {
  if (!BY_ID[id]) id = PATH[0];
  saveDraft();
  if (queue !== undefined) view.queue = queue;
  view.id = id; view.review = review; view.accepted = false; view.solShown = false;
  S().lastProblem = id;
  const nIdx = S().newIds.indexOf(id); if (nIdx >= 0) S().newIds.splice(nIdx, 1);
  Store.save();
  if (view.queue && !view.queue.ids.includes(id)) view.queue = null;
  if (view.hintLevel) delete view.hintLevel[id];
  const p = BY_ID[id];
  P(id);
  const code = review ? (S().reviewDrafts[id] ?? p.starter) : (S().drafts[id] ?? p.starter);
  view.editor.setValue(code);
  if (location.hash !== "#problems/" + id + (review ? "/review" : "")) history.replaceState(null, "", "#problems/" + id + (review ? "/review" : ""));
  showView("problems");
  renderProblem(); renderList();
  $("#results").innerHTML = `<div class="results-empty">Run (<kbd>${MOD}</kbd>+<kbd>Enter</kbd>) tries your code on the example. Submit (<kbd>${MOD}</kbd>+<kbd>Shift</kbd>+<kbd>Enter</kbd>) runs the hidden tests.${review ? "<br><br><b>Review:</b> the editor starts from the blank starter. Rebuild it from memory." : ""}</div>`;
  updateButtons();
  setTimeout(() => { view.editor.refresh(); view.editor.focus(); view.editor.setCursorEnd(); }, 0);
  if (p.needs.length) Py.start();
}

function saveDraft() {
  if (!view.id || !view.editor) return;
  const code = view.editor.getValue(), p = BY_ID[view.id];
  const store = view.review ? S().reviewDrafts : S().drafts;
  if (code === p.starter) delete store[view.id]; else store[view.id] = code;
  Store.save();
}

function renderProblem() {
  const p = BY_ID[view.id], pr = getP(p.id);
  const chain = p.chain ? `<span class="chip chain" title="${esc(CHAINS[p.chain] || "")}">chain: ${esc(p.chain)} · step ${p.step}</span>` : "";
  const rev = view.review ? `<span class="chip review">Review</span>` : "";
  const solved = pr.solvedAt ? `<span class="chip solved">✓ solved</span>` : "";
  const q = view.queue ? (() => { const i = view.queue.ids.indexOf(p.id); return `<div class="okmsg" style="background:var(--accent-weak);color:var(--accent)">${esc(view.queue.name)} · ${i + 1} of ${view.queue.ids.length} <a href="#" id="q-exit" style="float:right">leave queue</a></div>`; })() : "";
  const ex = p.example || {};
  const inputs = Object.entries(ex.inputs || {}).map(([k, v]) => renderPreview(v, k)).join("");
  let expected = "";
  if (p.target_image) expected = `<div class="target"><img alt="target figure" src="data:image/png;base64,${p.target_image}"></div><div class="muted small">Target figure (tests check structure, not colours or style).</div>`;
  else expected = renderPreview(ex.expected);
  $("#problem").innerHTML = `${q}
    <div class="p-head"><h1>${p.num}. ${esc(p.title)}</h1><span class="watch" id="watch" title="Time on this attempt">${fmtClock((pr.cur && pr.cur.timeMs) || 0)}</span></div>
    <div class="p-sub"><span class="diff ${p.difficulty}">${p.difficulty}</span><span>·</span><span class="pid">${p.id}</span><span>·</span><span>${esc(SEC_TITLE[p.section])}</span>
      ${p.tags.map((t) => `<span class="tag">${esc(t)}</span>`).join("")} ${chain} ${rev} ${solved}
      <span class="grow"></span><button class="flag-btn ${pr.flagged ? "on" : ""}" id="flag-btn" title="Flag for review">⚑ ${pr.flagged ? "Flagged" : "Flag"}</button></div>
    <div class="statement">${p.statement}</div>
    <div class="sig">${codeBlock(p.signature)}</div>
    <div class="block"><h3>Example</h3>${inputs}<div class="io-label" style="margin-top:14px">Expected output</div>${expected}</div>
    <div class="block" id="hints"></div>
    <div class="block" id="sol-block"></div>`;
  $("#flag-btn").onclick = () => {
    const x = P(p.id); x.flagged = !x.flagged; Store.save(); renderProblem(); renderList(); updateBadges();
  };
  const qe = $("#q-exit"); if (qe) qe.onclick = (e) => { e.preventDefault(); view.queue = null; renderProblem(); };
  renderHints(); renderSolutionBlock(); highlight($("#problem"));
}

function renderHints() {
  const p = BY_ID[view.id], lvl = view.hintLevel?.[view.id] ?? (getP(p.id).cur?.hints || 0);
  let html = "";
  if (lvl >= 1) html += `<div class="hint"><div class="h-title">Hint 1</div>${p.hint1}<div class="docs">${p.docs.map((u) => `<a href="${esc(u)}" target="_blank" rel="noopener">${esc(docLabel(u))}</a>`).join("")}</div></div>`;
  if (lvl >= 2) html += `<div class="hint"><div class="h-title">Hint 2 · call shape</div>${codeBlock(p.hint2)}</div>`;
  $("#hints").innerHTML = html ? `<h3>Hints</h3>${html}` : "";
  highlight($("#hints"));
  $("#hint1-btn").classList.toggle("on", lvl >= 1); $("#hint2-btn").classList.toggle("on", lvl >= 2);
}
function docLabel(u) {
  const m = u.match(/\/([^/]+?)(?:\.html)?(?:#(.*))?$/);
  let s = m ? (m[2] || m[1]) : u;
  s = s.replace(/^(pandas|numpy|sklearn|scipy|matplotlib|seaborn|statsmodels|lightgbm)\./, "$1.");
  return s.length > 60 ? s.slice(0, 57) + "…" : s;
}

function renderSolutionBlock() {
  const p = BY_ID[view.id], pr = getP(p.id), el = $("#sol-block");
  if (view.solShown || view.accepted) {
    el.innerHTML = `<h3>Reference solution</h3><div class="solution-box">${codeBlock(p.solution.trimEnd())}<div class="note">${p.explanation}</div>
      <div class="docs">${p.docs.map((u) => `<a href="${esc(u)}" target="_blank" rel="noopener">${esc(docLabel(u))}</a>`).join("")}</div></div>`;
    highlight(el);
  } else {
    const unlocked = pr.cur && pr.cur.unlocked;
    el.innerHTML = `<div class="solution-box locked">${unlocked
      ? `Solution unlocked by a failed submit. <a href="#" id="sol-open">View it</a> (puts this problem into review).`
      : `🔒 The solution unlocks after one failed submit. <a href="#" id="sol-open">Give up and show it</a> (puts this problem into review).`}</div>`;
    $("#sol-open").onclick = (e) => { e.preventDefault(); showSolution(); };
  }
}

function showHint(level) {
  const pr = getP(view.id);
  const cur = Math.max(view.hintLevel?.[view.id] ?? 0, pr.cur?.hints || 0);
  const lvl = Math.max(cur, level === 2 && cur < 1 ? 2 : level);
  view.hintLevel = view.hintLevel || {}; view.hintLevel[view.id] = lvl;
  if (!view.accepted) recordHint(view.id, lvl);
  renderHints();
  $("#hints").scrollIntoView({ behavior: "smooth", block: "nearest" });
}

async function showSolution() {
  const pr = getP(view.id);
  if (view.solShown || view.accepted) { $("#sol-block").scrollIntoView({ behavior: "smooth", block: "start" }); return; }
  const unlocked = pr.cur && pr.cur.unlocked;
  if (!unlocked && !(await confirmBox("Give up and see the solution?", "Viewing the solution puts this problem into your review queue (that's the point: you'll redo it from scratch later).", "Show solution"))) return;
  recordPeek(view.id);
  view.solShown = true;
  renderSolutionBlock(); renderList(); updateBadges();
  $("#sol-block").scrollIntoView({ behavior: "smooth", block: "start" });
}

function updateButtons() {
  const b = view.busy;
  $("#run-btn").disabled = b; $("#submit-btn").disabled = b; $("#stop-btn").hidden = !b;
}

async function doRun(kind) {
  if (view.busy || !view.id) return;
  const p = BY_ID[view.id], code = view.editor.getValue();
  saveDraft(); recordRun(p.id);
  view.busy = true; updateButtons();
  const res = $("#results");
  const label = kind === "run" ? "Running on the example" : "Running hidden tests";
  res.innerHTML = `<div class="verdict info"><span id="run-status">${Py.st.ready ? label + "…" : "Waiting for Python to load…"}</span><span class="sub" id="run-clock"></span></div>`;
  const clock = setInterval(() => { const c = $("#run-clock"); if (c && view.runStarted) c.textContent = ((now() - view.runStarted) / 1000).toFixed(1) + " s"; }, 100);
  view.runStarted = 0;
  const r = await Py.run({ kind, code, problem: problemPayload(p) }, {
    needs: p.needs, timeout: 10000,
    onWaiting: (pkg) => { const s = $("#run-status"); if (s) s.textContent = `Loading ${pkg} (first use)…`; },
    onStarted: () => { view.runStarted = now(); const s = $("#run-status"); if (s) s.textContent = label + "…"; },
  });
  clearInterval(clock);
  view.busy = false; updateButtons();
  if (view.id !== p.id) return;           // navigated away meanwhile
  if (r.stopped) {
    const msg = r.stopped === "timeout" ? "Time limit exceeded (10 s)" : "Stopped";
    res.innerHTML = `<div class="verdict bad">${msg}</div><p class="muted">Python was restarted (a fresh interpreter is loading). Look for an infinite loop or a slow Python-level loop.</p>`;
    if (kind === "submit") { recordSubmit(p.id, false, view.review); afterSubmit(false); }
    return;
  }
  if (r.internal_error) { res.innerHTML = `<div class="verdict bad">Internal error</div><pre class="out err">${esc(r.internal_error)}</pre>`; return; }
  if (kind === "run") renderRunResult(r, p);
  else {
    const passed = !!r.passed && !r.compile_error;
    recordSubmit(p.id, passed, view.review);
    renderSubmitResult(r, p, passed);
    afterSubmit(passed);
  }
  // phones: the results sit below the editor, out of view
  if (window.matchMedia("(max-width: 820px)").matches) res.scrollIntoView({ behavior: "smooth", block: "start" });
}

function afterSubmit(passed) {
  renderList(); updateBadges();
  if (passed) {
    view.accepted = true; renderSolutionBlock();
    const sb = $("#sol-block"); if (sb) $("#problem").scrollTo({ top: sb.offsetTop - 12, behavior: "smooth" });
    const w = $("#watch"); if (w) w.textContent = fmtClock(getP(view.id).last?.timeMs || 0);
    view.editor.blur();
  } else { renderSolutionBlock(); }
}

function warningsHtml(ws) { return ws && ws.length ? ws.map((w) => `<div class="warnmsg">⚠ ${esc(w)}</div>`).join("") : ""; }

function renderRunResult(r, p) {
  const res = $("#results");
  if (r.compile_error) { res.innerHTML = `<div class="verdict bad">Error</div><pre class="out err">${esc(r.compile_error)}</pre>`; return; }
  const c = r.cases[0] || {};
  let html = "";
  if (c.error) html += `<div class="verdict bad">Error <span class="sub">on the example</span></div><pre class="out err">${esc(c.error)}</pre>`;
  else if (c.passed) html += `<div class="verdict ok">✓ Matches the expected output <span class="sub">${c.time != null ? (c.time * 1000).toFixed(0) + " ms" : ""} · now Submit to run the hidden tests</span></div>`;
  else html += `<div class="verdict bad">✗ Differs from the expected output</div><div class="diffmsg">${esc(c.diff)}</div>`;
  html += warningsHtml(r.warnings);
  if (r.stdout) html += `<div class="io-label">stdout</div><pre class="out">${esc(r.stdout)}</pre>`;
  if (!c.error) {
    const got = `<div class="panel-box"><div class="lbl">Your return value</div>${renderPreview(r.got)}</div>`;
    const exp = p.target_image ? `<div class="panel-box"><div class="lbl">Target</div><div class="fig"><img src="data:image/png;base64,${p.target_image}" alt="target"></div></div>`
      : `<div class="panel-box"><div class="lbl">Expected</div>${renderPreview(p.example.expected)}</div>`;
    html += c.passed ? got : `<div class="cols2">${got}${exp}</div>`;
  }
  if (r.figures && r.figures.length) html += `<div class="io-label">Open figures (not returned)</div>` + r.figures.map((f) => `<div class="fig"><img src="data:image/png;base64,${f}"></div>`).join("");
  res.innerHTML = html;
}

function renderSubmitResult(r, p, passed) {
  const res = $("#results");
  if (r.compile_error) { res.innerHTML = `<div class="verdict bad">Error</div><pre class="out err">${esc(r.compile_error)}</pre>`; return; }
  const n = r.cases.length, k = r.cases.filter((c) => c.passed).length;
  const chips = r.cases.map((c) => `<span class="${c.passed ? "pass" : "fail"}" title="${c.time != null ? (c.time * 1000).toFixed(0) + " ms" : ""}">${c.passed ? "✓" : "✗"} ${esc(c.name)}</span>`).join("");
  let html;
  if (passed) {
    const pr = getP(p.id), t = pr.last?.timeMs;
    html = `<div class="verdict ok">Accepted <span class="sub">${k}/${n} tests passed${t ? " · " + fmtClock(t) + " on this attempt" : ""}${pr.last?.clean ? " · clean solve" : ""}</span></div>
      <div class="tests">${chips}</div>${warningsHtml(r.warnings)}
      <div class="okmsg">Compare your code with the reference solution below (problem panel), then move on. Next review: ${fmtIn((pr.srs?.due || now()) - now())}.</div>
      <div class="next-cta"><button class="btn primary" id="cta-next">Next problem ›</button><span class="muted small">or press <kbd>N</kbd></span></div>`;
  } else {
    const f = r.failure || {};
    const c = r.cases[f.index] || r.cases.find((x) => !x.passed) || {};
    html = `<div class="verdict bad">Wrong answer <span class="sub">${k}/${n} tests passed · solution unlocked</span></div><div class="tests">${chips}</div>${warningsHtml(r.warnings)}
      <h3 style="margin-top:6px">First failure: ${esc(f.name || c.name || "")}</h3>`;
    if (c.error) html += `<pre class="out err">${esc(c.error)}</pre>`;
    else html += `<div class="diffmsg">${esc(c.diff)}</div>`;
    if (f.stdout) html += `<div class="io-label">stdout</div><pre class="out">${esc(f.stdout)}</pre>`;
    if (f.inputs) html += `<details open><summary class="io-label" style="cursor:pointer">Input</summary>${Object.entries(f.inputs).map(([k2, v]) => renderPreview(v, k2)).join("")}</details>`;
    if (!c.error) html += `<div class="cols2" style="margin-top:10px"><div class="panel-box"><div class="lbl">Expected</div>${renderPreview(f.expected)}</div><div class="panel-box"><div class="lbl">Got</div>${renderPreview(f.got)}</div></div>`;
    else if (f.expected) html += `<div class="panel-box" style="margin-top:10px"><div class="lbl">Expected</div>${renderPreview(f.expected)}</div>`;
  }
  res.innerHTML = html;
  const b = $("#cta-next"); if (b) { b.onclick = () => navigate("next"); }
}

// ----- navigation --------------------------------------------------------
function navigate(kind) {
  const cur = view.id;
  if (kind === "next" && view.queue) {
    const q = view.queue, i = q.ids.indexOf(cur);
    const rest = q.ids.slice(i + 1).concat(q.ids.slice(0, Math.max(i, 0)));
    const nxt = rest.find((id) => !queueItemDone(q, id));
    if (!nxt) { const back = q.back; view.queue = null; toast(`${q.name}: all done`); location.hash = back || "#today"; return; }
    return openProblem(nxt, { review: q.review && isDue(nxt), queue: q });
  }
  let target;
  const i = PATH.indexOf(cur);
  if (kind === "next") target = PATH[(i + 1) % PATH.length];
  else if (kind === "unsolved") {
    const order = PATH.slice(i + 1).concat(PATH.slice(0, i + 1));
    target = order.find((id) => status(id) !== "solved" && id !== cur);
    if (!target) { toast("Everything is solved. Try Review."); return; }
  } else if (kind === "random") {
    const pool = filteredProblems().map((p) => p.id).filter((id) => id !== cur);
    if (!pool.length) { toast("No other problem matches the current filters."); return; }
    const unsolved = pool.filter((id) => status(id) !== "solved");
    const from = unsolved.length ? unsolved : pool;
    target = from[Math.floor(Math.random() * from.length)];
  }
  openProblem(target, { queue: null });
}

function queueItemDone(q, id) {
  const p = getP(id);
  return !!(p.lastPassAt && p.lastPassAt >= (q.started || startOfDay()));
}

// ===========================================================================
// Today
// ===========================================================================
// New problems are drawn from every selected section (next ones in learning-path
// order within each section) and interleaved: NumPy, pandas, Plotting, ... , NumPy, ...
function todaySettings() {
  const s = S().settings;
  if (!Array.isArray(s.todaySections)) s.todaySections = SECTIONS.map((x) => x.key);
  // sections added in a later build join Today automatically (the user can still switch them off)
  if (!Array.isArray(s.knownSections)) s.knownSections = SECTIONS.map((x) => x.key).filter((k) => k !== "python" || s.todaySections.includes(k));
  const added = SECTIONS.map((x) => x.key).filter((k) => !s.knownSections.includes(k));
  if (added.length) {
    s.todaySections.push(...added.filter((k) => !s.todaySections.includes(k)));
    s.knownSections.push(...added);
    Store.save();
  }
  if (typeof s.newPerSection !== "number") s.newPerSection = 1;
  return { secs: SECTIONS.map((x) => x.key).filter((k) => s.todaySections.includes(k)), per: s.newPerSection };
}
function pickFresh(per, secs, exclude, have = []) {
  const lists = secs.map((k) => {
    const already = have.filter((id) => BY_ID[id] && BY_ID[id].section === k).length;
    return PATH.filter((id) => BY_ID[id].section === k && status(id) === "new" && !exclude.has(id)).slice(0, Math.max(0, per - already));
  });
  const out = [];
  for (let i = 0; i < per; i++) lists.forEach((l) => { if (l[i]) out.push(l[i]); });
  return out;
}
function todayPlan() {
  const key = dayKey(), { secs, per } = todaySettings();
  const sig = secs.join(",") + "|" + per;
  let t = S().today;
  if (!t || t.date !== key) {
    const due = PATH.filter((id) => isDue(id, endOfDay()));
    t = S().today = { date: key, due, fresh: pickFresh(per, secs, new Set(due)), sig, rounds: 0 };
    Store.save();
  } else if (t.sig !== sig) {
    // settings changed today: keep what was already worked on, refill the rest
    const keep = t.fresh.filter((id) => BY_ID[id] && (status(id) !== "new" || doneToday(id)));
    t.fresh = keep.concat(pickFresh(per + (t.rounds || 0), secs, new Set([...t.due, ...keep]), keep));
    t.sig = sig; Store.save();
  }
  return t;
}
const doneToday = (id) => (getP(id).lastPassAt || 0) >= startOfDay();

function streak() {
  const d = S().days; let n = 0, t = now();
  const active = (k) => d[k] && (d[k].solved + d[k].reviews + d[k].cards) > 0;
  if (!active(dayKey(t))) t -= DAY;
  while (active(dayKey(t))) { n++; t -= DAY; }
  return n;
}

function historyChart(days = 30) {
  const d = S().days, vals = [];
  for (let i = days - 1; i >= 0; i--) { const k = dayKey(now() - i * DAY); const x = d[k] || {}; vals.push({ k, solved: x.solved || 0, reviews: x.reviews || 0, cards: x.cards || 0 }); }
  const max = Math.max(4, ...vals.map((v) => v.solved + v.reviews));
  const W = 600, H = 120, bw = W / days;
  const bars = vals.map((v, i) => {
    const h1 = (v.solved / max) * (H - 18), h2 = (v.reviews / max) * (H - 18);
    return `<g><title>${v.k}: ${v.solved} new solved, ${v.reviews} reviews, ${v.cards} cards</title>
      <rect x="${i * bw + 2}" y="${H - 14 - h1}" width="${bw - 4}" height="${h1}" rx="2" fill="var(--accent)"></rect>
      <rect x="${i * bw + 2}" y="${H - 14 - h1 - h2}" width="${bw - 4}" height="${h2}" rx="2" fill="var(--review)" opacity=".75"></rect></g>`;
  }).join("");
  const labels = [[0, "start", 2], [Math.floor(days / 2), "middle", Math.floor(days / 2) * bw + bw / 2], [days - 1, "end", W - 2]]
    .map(([i, anchor, x]) => `<text x="${x}" y="${H - 2}" font-size="10" fill="var(--muted)" text-anchor="${anchor}">${vals[i].k.slice(5)}</text>`).join("");
  return `<div class="chart"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Problems solved per day">${bars}${labels}</svg></div>
    <div class="row small muted"><span><span style="display:inline-block;width:10px;height:10px;background:var(--accent);border-radius:2px"></span> new solved</span><span><span style="display:inline-block;width:10px;height:10px;background:var(--review);border-radius:2px;opacity:.75"></span> reviews</span></div>`;
}

function renderToday() {
  const t = todayPlan(), all = t.due.concat(t.fresh);
  const done = all.filter(doneToday).length, sk = streak();
  const item = (id, kind) => {
    const p = BY_ID[id]; if (!p) return "";
    return `<li><span class="${doneToday(id) ? "done" : "muted"}">${doneToday(id) ? "✓" : "○"}</span><span class="ttl"><a href="#problems/${id}${kind === "due" ? "/review" : ""}" data-q="${id}" data-kind="${kind}">${p.num}. ${esc(p.title)}</a></span>
      <span class="diff ${p.difficulty}">${p.difficulty}</span><span class="tag">${esc(SEC_TITLE[p.section])}</span>${kind === "due" ? `<span class="chip review">${dueReason(id) || "review"}</span>` : ""}</li>`;
  };
  const finished = all.length > 0 && done === all.length;
  const cardsDue = cardQueue("all").due.length;
  const ivq = ivActive() ? ivQueue() : null;
  const el = $("#view-today");
  el.innerHTML = `<div class="inner">
    <div class="page-title"><h1>Today</h1><span class="muted">${new Date().toLocaleDateString(undefined, { weekday: "long", day: "numeric", month: "long" })}</span><span class="grow"></span><span class="chip solved">🔥 ${sk}-day streak</span></div>
    ${ivq ? `<div class="card iv-today"><div class="row"><h2 style="margin:0">${esc(IV.title)}</h2><span class="muted">Day ${ivq.day} of ${IV.days.length}: ${esc(IV.days[ivq.day - 1].focus)}</span><span class="grow"></span>
      <a class="btn ${ivq.todo.length ? "primary" : ""}" href="#cards/interview">${ivq.todo.length ? `Interview deck · ${ivq.todo.length} to go` : "Interview deck ✓"}</a></div></div>` : ""}
    ${finished ? `<div class="card empty"><div class="big">🎉</div><h2>Done for today</h2><p>${done} problem${done === 1 ? "" : "s"} done${cardsDue ? ` · ${cardsDue} flashcards are due` : ""}. Come back tomorrow for the next reviews.</p>
      <div class="row" style="justify-content:center;margin-top:10px"><button class="btn" id="t-more">+1 more per section</button>${cardsDue ? `<a class="btn" href="#cards">Flashcards (${cardsDue})</a>` : ""}<a class="btn" href="#playground">Playground</a></div></div>` : ""}
    <div class="card"><div class="row"><h2 style="margin:0">Queue</h2><span class="muted">${done}/${all.length} done</span><span class="grow"></span>
      <label class="small muted">New per section <input type="number" id="t-n" min="0" max="5" value="${S().settings.newPerSection}" style="width:52px;padding:3px 6px"></label>
      ${!finished && all.length ? `<button class="btn primary" id="t-start">${done ? "Continue" : "Start"} ▶</button>` : ""}</div>
      <div class="sec-toggles" title="Sections that contribute new problems to Today">${SECTIONS.map((s) =>
        `<button type="button" class="sec-chip ${S().settings.todaySections.includes(s.key) ? "on" : ""}" data-sec="${s.key}">${esc(s.title)}</button>`).join("")}</div>
      ${t.due.length ? `<h3 style="margin-top:14px">Due reviews (${t.due.length})</h3><ul class="qlist">${t.due.map((id) => item(id, "due")).join("")}</ul>` : ""}
      ${t.fresh.length ? `<h3 style="margin-top:14px">New problems (${t.fresh.length})</h3><ul class="qlist">${t.fresh.map((id) => item(id, "new")).join("")}</ul>` : ""}
      ${!all.length ? `<p class="muted">Nothing queued: no reviews are due and no new problems are left in the selected sections.</p>` : ""}
    </div>
    <div class="card"><h2>Last 30 days</h2>${historyChart()}</div></div>`;
  const start = () => {
    const ids = all.filter((id) => !doneToday(id));
    if (!ids.length) return;
    const q = { name: "Today", ids: all, review: true, started: startOfDay(), back: "#today" };
    openProblem(ids[0], { review: t.due.includes(ids[0]), queue: q });
  };
  const sb = $("#t-start"); if (sb) sb.onclick = start;
  $("#t-n").onchange = (e) => { S().settings.newPerSection = Math.max(0, Math.min(5, +e.target.value || 0)); Store.save(); renderToday(); updateBadges(); };
  $$("[data-sec]", el).forEach((b) => (b.onclick = () => {
    const s = S().settings, k = b.dataset.sec;
    s.todaySections = s.todaySections.includes(k) ? s.todaySections.filter((x) => x !== k) : [...s.todaySections, k];
    Store.save(); renderToday(); updateBadges();
  }));
  const more = $("#t-more"); if (more) more.onclick = () => {
    t.rounds = (t.rounds || 0) + 1;
    t.fresh = t.fresh.concat(pickFresh(1, todaySettings().secs, new Set([...t.due, ...t.fresh])));
    Store.save(); renderToday(); updateBadges();
  };
  $$("[data-q]", el).forEach((a) => (a.onclick = (e) => {
    e.preventDefault();
    const q = { name: "Today", ids: all, review: true, started: startOfDay(), back: "#today" };
    openProblem(a.dataset.q, { review: a.dataset.kind === "due", queue: q });
  }));
}

// ===========================================================================
// Review
// ===========================================================================
function renderReview() {
  const t = now();
  const due = PATH.filter((id) => isDue(id, t));
  const upcoming = PATH.filter((id) => getP(id).srs && getP(id).srs.due > t && !getP(id).flagged)
    .sort((a, b) => getP(a).srs.due - getP(b).srs.due);
  const el = $("#view-review");
  el.innerHTML = `<div class="inner"><div class="page-title"><h1>Review</h1><span class="muted">failed, peeked and flagged problems, plus solved ones coming back after ~1, 3, 7, 21 days</span></div>
    <div class="card"><div class="row"><h2 style="margin:0">Due now (${due.length})</h2><span class="grow"></span>${due.length ? `<button class="btn primary" id="r-start">Start review ▶</button>` : ""}</div>
      <p class="muted small">In review the editor starts from the blank starter, not your old code.</p>
      ${due.length ? `<ul class="qlist">${due.map((id) => { const p = BY_ID[id]; return `<li><span class="ttl"><a href="#problems/${id}/review" data-r="${id}">${p.num}. ${esc(p.title)}</a></span><span class="diff ${p.difficulty}">${p.difficulty}</span><span class="chip review">${dueReason(id)}</span><span class="muted small">${getP(id).srs ? "stage " + (getP(id).srs.stage || 0) : ""}</span></li>`; }).join("")}</ul>` : `<div class="empty"><div class="big">✓</div>Nothing due. Solved problems come back automatically.</div>`}
    </div>
    <div class="card"><h2>Coming up</h2>${upcoming.length ? `<ul class="qlist">${upcoming.slice(0, 40).map((id) => { const p = BY_ID[id]; return `<li><span class="ttl"><a href="#problems/${id}">${p.num}. ${esc(p.title)}</a></span><span class="muted small">in ${fmtIn(getP(id).srs.due - t)}</span></li>`; }).join("")}</ul>` : `<p class="muted">Solve problems to fill the schedule.</p>`}</div></div>`;
  const q = { name: "Review", ids: due, review: true, started: t, back: "#review" };
  const s = $("#r-start"); if (s) s.onclick = () => openProblem(due[0], { review: true, queue: q });
  $$("[data-r]", el).forEach((a) => (a.onclick = (e) => { e.preventDefault(); openProblem(a.dataset.r, { review: true, queue: q }); }));
}

// ===========================================================================
// Flashcards (no Python needed)
// ===========================================================================
const fc = { deck: null, card: null, shown: false, session: 0, browse: false, iv: false };
const CARD_TYPES = [["all", "All types"], ["syntax", "Syntax"], ["recall", "Recall"], ["predict", "Predict output"]];
// "syntax" = the standalone recall cards (content/cards.py), without the cards made from problem solutions.
const cardRank = (c) => c.rank || 1e6;
const LEVEL_RANK = { basics: 0, core: 1, advanced: 2 };
// Deck = card type x a mix of sections, each with its own level ("all", "basics", "core", "advanced").
// Older saves stored a single `deck`, then one section + one level: both migrate once into `cardMix`.
const CARD_SECTIONS = DATA.sections.map((x) => x.key).filter((k) => ALL_CARDS.some((c) => c.section === k));
function cardFilter() {
  const s = S().settings;
  if (!s.cardType) {
    const d = s.deck || "all";
    s.cardType = d === "recall" || d === "predict" ? d : "all";
    s.cardSection = DATA.sections.some((x) => x.key === d) ? d : "";
    s.cardLevel = "all";
  }
  if (!s.cardMix) {
    const lvl = s.cardLevel || "all";
    s.cardMix = Object.fromEntries((s.cardSection ? [s.cardSection] : CARD_SECTIONS).map((k) => [k, lvl]));
  }
  return { type: s.cardType, mix: s.cardMix, order: s.cardOrder || "order" };
}
function cardMatches(c, f) {
  if (!(f.type === "all" || c.type === f.type || (f.type === "syntax" && c.extra))) return false;
  if (!f.mix) return true;
  const lvl = f.mix[c.section];
  return lvl !== undefined && (lvl === "all" || c.level === lvl);
}
// Seeded PRNG for the "mixed" order: the same day gives the same sequence, so the queue doesn't
// reshuffle on every render.
function seededRandom(seedText) {
  let h = 2166136261;
  for (let i = 0; i < seedText.length; i++) h = Math.imul(h ^ seedText.charCodeAt(i), 16777619);
  return () => {
    h += 0x6d2b79f5; let t = h;
    t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
// Mixed: each next new card comes from a section picked uniformly at random among the chosen
// sections that still have cards; inside a section the essentials-first order is kept.
function mixSections(cards, seed) {
  const groups = new Map();
  cards.forEach((c) => { if (!groups.has(c.section)) groups.set(c.section, []); groups.get(c.section).push(c); });
  const lists = [...groups.values()], rnd = seededRandom(seed), out = [];
  while (lists.length) {
    const i = Math.floor(rnd() * lists.length);
    out.push(lists[i].shift());
    if (!lists[i].length) lists.splice(i, 1);
  }
  return out;
}
function cardQueue(f) {
  if (!f || f === "all") f = { type: "all", mix: null, order: "order" };
  const t = now(), cs = S().cards;
  const inDeck = ALL_CARDS.filter((c) => cardMatches(c, f));
  const due = inDeck.filter((c) => cs[c.id] && cs[c.id].due <= t).sort((a, b) => cs[a.id].due - cs[b.id].due);
  // new cards: basics first, then core, then advanced (stable within a level)
  let fresh = inDeck.filter((c) => !cs[c.id]).map((c, i) => [c, i])
    .sort((a, b) => (LEVEL_RANK[a[0].level] - LEVEL_RANK[b[0].level]) || (cardRank(a[0]) - cardRank(b[0])) || a[1] - b[1]).map((x) => x[0]);
  // reseeded after every review so each pick is a fresh draw, yet stable while a card is on screen
  if (f.order === "mixed") fresh = mixSections(fresh, `${dayKey()}|${day().cards || 0}|${Object.keys(f.mix || {}).sort()}`);
  const left = Math.max(0, S().settings.cardsNewPerDay - (day().newCards || 0));
  const seen = inDeck.length - fresh.length;
  return { due, fresh: fresh.slice(0, left), freshTotal: fresh.length, total: inDeck.length, seen, cards: inDeck };
}
function cardAnswerHtml(card) {
  return card.type === "predict"
    ? `<div class="io-label">Output</div><pre class="out">${esc(card.output)}</pre>${card.note ? `<div class="note">${card.note}</div>` : ""}`
    : `${codeBlock(card.back)}${card.pid ? `<div class="small"><a href="#problems/${card.pid}">Open the problem ›</a></div>` : ""}${card.note ? `<div class="note">${esc(card.note)}</div>` : ""}`;
}
function cardBrowseHtml(cards) {
  if (!cards.length) return `<div class="fc empty"><div class="big">∅</div><h2>No cards</h2><p>No card matches these filters.</p></div>`;
  const groups = new Map();
  [...cards].sort((a, b) => (a.section < b.section ? -1 : a.section > b.section ? 1 : 0) || (LEVEL_RANK[a.level] - LEVEL_RANK[b.level]) || (cardRank(a) - cardRank(b)))
    .forEach((c) => {
      const k = `${SEC_TITLE[c.section] || c.section} · ${LEVEL_TITLE[c.level]}`;
      if (!groups.has(k)) groups.set(k, []);
      groups.get(k).push(c);
    });
  const cs = S().cards;
  return `<div class="fc-browse"><p class="muted small">Click a card to see its answer. Browsing doesn't change your schedule.</p>${[...groups].map(([g, list]) =>
    `<h3>${esc(g)} <span class="muted small">${list.length}</span></h3>${list.map((c) => `<details class="fc-item">
      <summary>${c.type === "predict" ? `<span class="ptag">predict</span>` : ""}${esc(c.type === "predict" ? c.code.split("\n").find((l) => l.trim()) || "" : c.front)}
        ${c.topic ? `<span class="tag">${esc(c.topic)}</span>` : ""}${cs[c.id] ? "" : `<span class="dot-new" title="not studied yet"></span>`}</summary>
      <div class="fc-item-body">${c.type === "predict" ? codeBlock(c.code) : ""}${cardAnswerHtml(c)}</div></details>`).join("")}`).join("")}</div>`;
}
function renderCards() {
  if (cardDeck() === "interview") return renderInterview();
  fc.iv = false;
  const el = $("#view-cards"), f = cardFilter(), q = cardQueue(f);
  const count = (patch) => ALL_CARDS.filter((c) => cardMatches(c, { ...f, ...patch })).length;
  const seg = (attr, items, cur) => `<div class="seg">${items.map(([k, l]) =>
    `<button data-${attr}="${k}" class="${cur === k ? "on" : ""}">${l} <span class="cnt">${count({ type: k })}</span></button>`).join("")}</div>`;
  const ofType = ALL_CARDS.filter((c) => cardMatches(c, { type: f.type, mix: null }));
  const secCount = (k, lvl) => ofType.filter((c) => c.section === k && (lvl === "all" || c.level === lvl)).length;
  const mixHtml = `<div class="fc-mix">${CARD_SECTIONS.filter((k) => secCount(k, "all")).map((k) => {
    const on = f.mix[k] !== undefined, lvl = on ? f.mix[k] : "all";
    return `<div class="mix-row ${on ? "on" : ""}"><label><input type="checkbox" data-mixsec="${k}" ${on ? "checked" : ""}> ${esc(SEC_TITLE[k] || k)}</label>
      <select data-mixlvl="${k}" ${on ? "" : "disabled"} aria-label="Level for ${esc(SEC_TITLE[k] || k)}">${[["all", "All levels"], ...CARD_LEVELS].map(([v, t]) =>
        `<option value="${v}" ${lvl === v ? "selected" : ""}>${t} (${secCount(k, v)})</option>`).join("")}</select></div>`;
  }).join("")}
    <div class="mix-actions"><button class="btn ghost small" data-mixall="1">All</button><button class="btn ghost small" data-mixall="0">None</button>
      <div class="seg"><button data-corder="order" class="${f.order === "mixed" ? "" : "on"}" title="Most-used first: NumPy/pandas essentials, then the rest">In order</button><button data-corder="mixed" class="${f.order === "mixed" ? "on" : ""}" title="Each new card comes from a randomly picked section (equal chances); each section stays essentials-first">Mixed</button></div></div></div>`;
  const card = fc.browse ? null : q.due[0] || q.fresh[0] || null;
  fc.card = card; fc.shown = false;
  let body;
  if (fc.browse) {
    body = cardBrowseHtml(q.cards);
  } else if (!card) {
    body = `<div class="fc empty"><div class="big">✓</div><h2>No cards due</h2><p>${q.freshTotal ? `New-card limit reached for today (${S().settings.cardsNewPerDay}/day). Raise it above, or browse the deck.` : q.total ? "You've seen every card in this deck." : "No card matches these filters."}</p></div>`;
  } else {
    const srs = S().cards[card.id];
    const kind = card.type === "predict" ? "Predict the output" : "Recall the one-liner";
    const front = card.type === "predict"
      ? `${codeBlock(card.code)}<div class="ask">What does this print or show? Say it out loud, then reveal.</div>`
      : `<div class="front">${esc(card.front)}</div><div class="ask">Write the idiomatic call (in your head or on paper), then reveal.</div>`;
    body = `<div class="fc"><div class="kind">${kind}<span class="lvl ${card.level}">${LEVEL_TITLE[card.level] || ""}</span><span class="tag">${esc(SEC_TITLE[card.section] || card.section || "")}</span>${card.topic ? `<span class="tag">${esc(card.topic)}</span>` : ""}${srs ? "" : `<span class="new-badge">NEW</span>`}</div>
      ${front}<div class="answer" id="fc-answer" hidden>${cardAnswerHtml(card)}</div><div class="grow"></div>
      <button class="btn primary reveal-btn" id="fc-reveal">Show answer <kbd>Space</kbd></button>
      <div class="rate" id="fc-rate" hidden>
        ${["again", "hard", "good", "easy"].map((r, i) => `<button class="${r}" data-rate="${r}">${r[0].toUpperCase() + r.slice(1)} <kbd>${i + 1}</kbd><small>${previewInterval(srs, r)}</small></button>`).join("")}
      </div></div>`;
  }
  el.innerHTML = `<div class="fc-wrap">
    <div class="page-title"><h1>Flashcards</h1><span class="muted">${q.due.length} due · ${q.fresh.length} new today · ${q.seen}/${q.total} studied in this deck</span></div>
    ${deckToggle("library")}
    <div class="fc-bar">${seg("ctype", CARD_TYPES, f.type)}</div>
    ${mixHtml}
    <div class="fc-bar">
      <label class="small muted">New per day <input type="number" id="fc-n" min="0" max="500" value="${S().settings.cardsNewPerDay}" style="width:62px;padding:3px 6px"></label>
      <span class="grow"></span>
      <div class="seg"><button data-fcmode="study" class="${fc.browse ? "" : "on"}">Study</button><button data-fcmode="browse" class="${fc.browse ? "on" : ""}">Browse</button></div></div>
    ${body}</div>`;
  if (fc.browse) {
    $$("details.fc-item", el).forEach((d) => d.addEventListener("toggle", () => { if (d.open) highlight(d); }));
  } else {
    highlight(el);
  }
  $$("[data-ctype]", el).forEach((b) => (b.onclick = () => { S().settings.cardType = b.dataset.ctype; Store.save(); renderCards(); }));
  const mix = S().settings.cardMix;
  $$("[data-mixsec]", el).forEach((b) => (b.onchange = () => { const k = b.dataset.mixsec; if (b.checked) mix[k] = mix[k] || "all"; else delete mix[k]; Store.save(); renderCards(); }));
  $$("[data-mixlvl]", el).forEach((b) => (b.onchange = () => { mix[b.dataset.mixlvl] = b.value; Store.save(); renderCards(); }));
  $$("[data-mixall]", el).forEach((b) => (b.onclick = () => {
    if (b.dataset.mixall === "1") CARD_SECTIONS.forEach((k) => { if (mix[k] === undefined) mix[k] = "all"; });
    else Object.keys(mix).forEach((k) => delete mix[k]);
    Store.save(); renderCards();
  }));
  $$("[data-corder]", el).forEach((b) => (b.onclick = () => { S().settings.cardOrder = b.dataset.corder; Store.save(); renderCards(); }));
  $$("[data-fcmode]", el).forEach((b) => (b.onclick = () => { fc.browse = b.dataset.fcmode === "browse"; renderCards(); }));
  bindDeckToggle(el);
  $("#fc-n").onchange = (e) => {
    const v = Math.max(0, +e.target.value || 0);
    if (v === S().settings.cardsNewPerDay) return;
    S().settings.cardsNewPerDay = v; Store.save(); setTimeout(renderCards, 0);   // not while the input is mid-blur
  };
  const rv = $("#fc-reveal"); if (rv) rv.onclick = revealCard;
  $$("[data-rate]", el).forEach((b) => (b.onclick = () => rateCard(b.dataset.rate)));
}
function revealCard() {
  if (!fc.card || fc.shown) return;
  fc.shown = true; $("#fc-answer").hidden = false; $("#fc-rate").hidden = false; $("#fc-reveal").hidden = true;
  highlight($("#fc-answer"));
}
function rateCard(r) {
  if (!fc.card || !fc.shown) return;
  const cs = S().cards, prev = cs[fc.card.id], d = day();
  if (!prev) d.newCards = (d.newCards || 0) + 1;
  cs[fc.card.id] = schedule(prev, r);
  d.cards++; Store.save(); updateBadges(); renderCards();
}

// ---- Interview deck ------------------------------------------------------
// Day d (1-based) unlocks IV.days[d-1]'s cards; every unlocked card is due once per study day.
// A study day starts at 4 a.m. (IV_DAY_START_H), so a session after midnight still counts for the
// evening before. "Again" sends a card to the back of today's session; "Got it" closes it until
// tomorrow. Review state is timestamps (cs[id].last), so changing the boundary needs no migration.
// "Go through them again" (fc.ivFrom, session only) treats every unlocked card as fresh.
// `when` is an ISO datetime, or a plain YYYY-MM-DD when the time isn't known yet (local midnight).
const ivDateOnly = () => /^\d{4}-\d{2}-\d{2}$/.test(IV.when);
const ivWhen = () => new Date(ivDateOnly() ? IV.when + "T00:00:00" : IV.when);
const ivActive = () => !!IV && now() < ivWhen().getTime() + 2 * DAY;
function cardDeck() {
  if (!IV) return "library";
  return S().settings.cardDeck || (ivActive() ? "interview" : "library");
}
function deckToggle(cur) {
  if (!IV) return "";
  return `<div class="fc-bar"><div class="seg deck-seg"><button data-fcdeck="interview" class="${cur === "interview" ? "on" : ""}">${esc(IV.title)}</button><button data-fcdeck="library" class="${cur === "library" ? "on" : ""}">All cards</button></div></div>`;
}
function bindDeckToggle(el) {
  $$("[data-fcdeck]", el).forEach((b) => (b.onclick = () => {
    S().settings.cardDeck = b.dataset.fcdeck; Store.save(); fc.browse = false;
    history.replaceState(null, "", b.dataset.fcdeck === "interview" ? "#cards/interview" : "#cards");
    renderCards();
  }));
}
const IV_DAY_START_H = 4;
const ivStart = (t = now()) => startOfDay(t - IV_DAY_START_H * HOUR) + IV_DAY_START_H * HOUR;
const ivKey = (t = now()) => dayKey(t - IV_DAY_START_H * HOUR);
const ivT0 = () => Math.max(ivStart(), fc.ivFrom || 0);
function ivDay(key = ivKey()) {
  let d = 1;
  IV.days.forEach((x, i) => { if (key >= x.date) d = i + 1; });
  return d;
}
function ivQueue() {
  const D = ivDay(), t0 = ivT0(), cs = S().cards;
  const open = IV.cards.filter((c) => c.day <= D);
  const touched = (c) => !!cs[c.id] && cs[c.id].last >= t0;
  const todo = open.filter((c) => !(touched(c) && cs[c.id].stage > 0));
  const fresh = todo.filter((c) => !touched(c));
  const again = todo.filter(touched).sort((a, b) => cs[a.id].last - cs[b.id].last);
  return { day: D, open, done: open.length - todo.length, todo: fresh.concat(again) };
}
function ivAnswerHtml(card) {
  return `${card.code ? codeBlock(card.code, card.lang) : ""}${card.html ? `<div class="note iv-note">${card.html}</div>` : ""}`;
}
function ivBrowseHtml(D) {
  const cs = S().cards, t0 = ivT0();
  return `<div class="fc-browse"><p class="muted small">Tap a card to see its answer. Browsing doesn't count as a review.</p>${IV.days.map((d, i) => {
    const list = IV.cards.filter((c) => c.day === i + 1);
    return `<h3>${esc(d.label)}: ${esc(d.focus)} <span class="muted small">${list.length}${i + 1 > D ? " · unlocks that day" : ""}</span></h3>${list.map((c) => {
      const r = cs[c.id], done = r && r.last >= t0 && r.stage > 0;
      return `<details class="fc-item"><summary>${esc(c.front)}${c.topic ? `<span class="tag">${esc(c.topic)}</span>` : ""}${done ? `<span class="done-mark" title="done today">✓</span>` : r ? "" : `<span class="dot-new" title="not studied yet"></span>`}</summary>
        <div class="fc-item-body">${ivAnswerHtml(c)}</div></details>`;
    }).join("")}`;
  }).join("")}</div>`;
}
function renderInterview() {
  const el = $("#view-cards"), q = ivQueue(), cs = S().cards, t0 = ivT0();
  const info = IV.days[q.day - 1], when = ivWhen();
  const perDay = IV.days.map((_, i) => IV.cards.filter((c) => c.day === i + 1).length);
  const card = fc.browse ? null : q.todo[0] || null;
  fc.card = card; fc.shown = false; fc.iv = true;
  const daysTo = Math.round((startOfDay(when.getTime()) - startOfDay(ivStart())) / DAY);
  const countdown = daysTo > 1 ? `in ${daysTo} days` : daysTo === 1 ? "tomorrow" : daysTo === 0 ? "today" : "done";
  const strip = `<div class="iv-days">${IV.days.map((d, i) => `<div class="iv-day ${i + 1 < q.day ? "past" : i + 1 === q.day ? "now" : "next"}"><b>${esc(d.label)}</b><span>${esc(d.focus)}</span><small>+${perDay[i]} cards</small></div>`).join("")}</div>`;
  let body;
  if (fc.browse) {
    body = ivBrowseHtml(q.day);
  } else if (!card) {
    const next = IV.days[q.day];
    body = `<div class="fc empty"><div class="big">✓</div><h2>Done for today</h2><p>All ${q.open.length} cards unlocked so far are done. ${next
      ? `Tomorrow (${esc(next.label)}) they all come back, plus ${perDay[q.day]} new ones: ${esc(next.focus.toLowerCase())}.`
      : "That's the whole deck."}</p><button class="btn" id="iv-again">Go through them again</button>
      <p class="muted small">A new study day starts at 4 a.m., so late-night sessions count for the evening before.</p></div>`;
  } else {
    const r = cs[card.id], again = r && r.last >= t0 && r.stage === 0;
    body = `<div class="fc"><div class="kind">${card.code ? "Write it" : "Say it"}<span class="tag">${esc(IV.days[card.day - 1].label)}</span>${card.topic ? `<span class="tag">${esc(card.topic)}</span>` : ""}${!r ? `<span class="new-badge">NEW</span>` : again ? `<span class="new-badge again">AGAIN</span>` : ""}</div>
      <div class="front">${esc(card.front)}</div>
      <div class="ask">${card.code ? "Write the code in your head or on paper, then reveal." : "Say your answer out loud, then reveal."}</div>
      <div class="answer" id="fc-answer" hidden>${ivAnswerHtml(card)}</div><div class="grow"></div>
      <button class="btn primary reveal-btn" id="fc-reveal">Show answer <kbd>Space</kbd></button>
      <div class="rate iv-rate" id="fc-rate" hidden>
        <button class="again" data-ivrate="again">Again <kbd>1</kbd><small>later in this session</small></button>
        <button class="good" data-ivrate="good">Got it <kbd>2</kbd><small>back tomorrow</small></button>
      </div></div>`;
  }
  const whenTxt = when.toLocaleString(undefined, ivDateOnly() ? { weekday: "short", day: "numeric", month: "short" }
    : { weekday: "short", day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
  el.innerHTML = `<div class="fc-wrap">
    <div class="page-title"><h1>Flashcards</h1><span class="muted">${esc(IV.title)} · ${esc(whenTxt)} · ${countdown}</span></div>
    ${deckToggle("interview")}
    ${strip}
    <div class="fc-bar"><span class="muted small">Day ${q.day} of ${IV.days.length}: <b>${esc(info.focus)}</b> · ${q.done}/${q.open.length} done today${q.todo.length ? ` · ${q.todo.length} to go` : ""}</span><span class="grow"></span>
      <div class="seg"><button data-fcmode="study" class="${fc.browse ? "" : "on"}">Study</button><button data-fcmode="browse" class="${fc.browse ? "on" : ""}">Browse</button></div></div>
    ${body}</div>`;
  if (fc.browse) $$("details.fc-item", el).forEach((d) => d.addEventListener("toggle", () => { if (d.open) highlight(d); }));
  else highlight(el);
  const cur = $(".iv-day.now", el); if (cur) cur.parentElement.scrollLeft = Math.max(0, cur.offsetLeft - cur.parentElement.offsetLeft - 24);
  bindDeckToggle(el);
  $$("[data-fcmode]", el).forEach((b) => (b.onclick = () => { fc.browse = b.dataset.fcmode === "browse"; renderCards(); }));
  const rv = $("#fc-reveal"); if (rv) rv.onclick = revealCard;
  $$("[data-ivrate]", el).forEach((b) => (b.onclick = () => ivRate(b.dataset.ivrate)));
  const ag = $("#iv-again"); if (ag) ag.onclick = () => { fc.ivFrom = now(); renderCards(); };
}
function ivRate(r) {
  if (!fc.card || !fc.shown || !fc.iv) return;
  const cs = S().cards;
  cs[fc.card.id] = schedule(cs[fc.card.id], r === "again" ? "again" : "good");
  day().cards++; Store.save(); updateBadges(); renderCards();
}

// ===========================================================================
// Playground + Mock interview (share the worker's persistent namespace)
// ===========================================================================
const pg = { editor: null, prompt: null, busy: false, walk: {} };
const mk = { editor: null, attempt: null, timer: null, busy: false };

function datasetTable() {
  const rows = DATA.playground_preload.split("\n").map((l) => l.match(/^(\w+)\s*=\s*(.+)$/)).filter(Boolean);
  return `<table class="ds-table">${rows.map((m) => `<tr><td>${esc(m[1])}</td><td class="muted mono">${esc(m[2])}</td></tr>`).join("")}</table>
    <p class="muted small">Also preloaded: <code>np</code>, <code>pd</code>, <code>plt</code>, <code>sns</code>, <code>D</code> (generators). Import sklearn / scipy / statsmodels yourself. sklearn's <code>load_*</code> datasets work offline.</p>`;
}

function initPlayground() {
  pg.editor = makeEditor($("#pg-editor"), { "Ctrl-Enter": () => pgRun(pg, "#pg-out"), "Cmd-Enter": () => pgRun(pg, "#pg-out") });
  pg.editor.onChange(() => { S().pgDrafts[pg.prompt || "free"] = pg.editor.getValue(); Store.save(); });
  $("#pg-run").onclick = () => pgRun(pg, "#pg-out");
  $("#pg-stop").onclick = () => Py.stop("stopped");
  $("#pg-reset").onclick = () => pgReset("#pg-out");
  $("#pg-clear").onclick = () => ($("#pg-out").innerHTML = "");
}
function renderPlayground() {
  const side = $("#pg-side"), id = pg.prompt;
  const pr = DATA.playground.find((x) => x.id === id);
  side.innerHTML = `<h1>Playground</h1><p class="muted small">Ungraded. Every dataset is preloaded; the namespace persists until you reset it. Assemble the bricks yourself.</p>
    <ul class="pg-list"><li data-pg="" class="${!id ? "active" : ""}"><span class="n">·</span>Free play</li>
    ${DATA.playground.map((x, i) => `<li data-pg="${x.id}" class="${id === x.id ? "active" : ""}"><span class="n">${i + 1}</span>${esc(x.title)}</li>`).join("")}</ul>
    ${pr ? `<div class="card"><h2>${esc(pr.title)}</h2><div class="statement">${pr.prompt}</div>
      <p class="small muted">Suggested time: ${pr.minutes} min · datasets: ${pr.datasets.map((d) => `<code>${esc(d)}</code>`).join(" ")}</p>
      <div id="walk">${pg.walk[pr.id] ? walkthroughHtml(pr) : `<button class="btn" id="walk-btn">Reveal reference walkthrough</button>`}</div></div>` : ""}
    <h3>Datasets</h3>${datasetTable()}`;
  $$("[data-pg]", side).forEach((li) => (li.onclick = () => { pg.prompt = li.dataset.pg || null; loadPgDraft(); renderPlayground(); }));
  const wb = $("#walk-btn"); if (wb) wb.onclick = async () => {
    if (await confirmBox("Reveal the walkthrough?", "Try the prompt yourself first. The walkthrough is one reasonable answer, not the only one.", "Reveal")) { pg.walk[pr.id] = true; renderPlayground(); }
  };
  highlight(side);
  setTimeout(() => pg.editor.refresh(), 0);
}
function walkthroughHtml(pr) { return `<h3>Reference walkthrough</h3>` + pr.steps.map((s) => `<div class="walk-step">${s.md}${s.code ? codeBlock(s.code) : ""}</div>`).join(""); }
function loadPgDraft() {
  const key = pg.prompt || "free";
  const pr = DATA.playground.find((x) => x.id === pg.prompt);
  const first = pr && pr.datasets.find((d) => /^\w+$/.test(d));
  pg.editor.setValue(S().pgDrafts[key] ?? (pr ? `# ${pr.title}\n# Datasets: ${pr.datasets.join(", ")}\n\n${first ? first + ".head()" : ""}\n` :"# Everything is preloaded: orders, customers, hr, churn, prices, ...\nchurn.head()\n"));
}

async function pgRun(ctx, outSel) {
  if (ctx.busy) return;
  const sel = ctx.editor.getSelection(), code = sel && sel.trim() ? sel : ctx.editor.getValue();
  if (!code.trim()) return;
  ctx.busy = true; setPgBusy(ctx, true);
  const out = $(outSel);
  const cell = document.createElement("div"); cell.className = "cell";
  const first = code.trim().split("\n")[0];
  cell.innerHTML = `<div class="cell-head">${sel && sel.trim() ? "selection · " : ""}${esc(first.slice(0, 90))}</div><div class="cell-body muted">${Py.st.ready ? "Running…" : "Waiting for Python…"}</div>`;
  out.appendChild(cell); cell.scrollIntoView({ block: "end" });
  const r = await Py.run({ kind: "playground", code }, {
    needs: ["matplotlib", "seaborn"], timeout: 60000,
    onWaiting: (pkg) => { $(".cell-body", cell).textContent = `Loading ${pkg}…`; },
  });
  ctx.busy = false; setPgBusy(ctx, false);
  let html = "";
  if (r.stopped) html = `<div class="verdict bad">${r.stopped === "timeout" ? "Time limit exceeded (60 s)" : "Stopped"}</div><p class="muted small">Python restarted: the namespace was reset.</p>`;
  else if (r.internal_error) html = `<pre class="out err">${esc(r.internal_error)}</pre>`;
  else {
    if (r.stdout) html += `<pre class="out">${esc(r.stdout)}</pre>`;
    html += warningsHtml(r.warnings);
    if (r.error) html += `<pre class="out err">${esc(r.error)}</pre>`;
    if (r.value) html += renderPreview(r.value);
    if (r.figures) html += r.figures.map((f) => `<div class="fig"><img src="data:image/png;base64,${f}"></div>`).join("");
    if (!html) html = `<span class="muted small">✓ done (no output)</span>`;
  }
  $(".cell-body", cell).className = "cell-body"; $(".cell-body", cell).innerHTML = html;
  cell.scrollIntoView({ block: "nearest" });
}
function setPgBusy(ctx, b) {
  if (ctx === pg) { $("#pg-run").disabled = b; $("#pg-stop").hidden = !b; }
  else { const r = $("#mk-run"); if (r) r.disabled = b; const s = $("#mk-stop"); if (s) s.hidden = !b; }
}
async function pgReset(outSel) {
  const out = $(outSel);
  const cell = document.createElement("div");
  cell.className = "cell";
  cell.innerHTML = `<div class="cell-head">reset</div><div class="cell-body muted">Resetting namespace…</div>`;
  out.appendChild(cell);
  const r = await Py.run({ kind: "playground_reset" }, { needs: ["matplotlib", "seaborn"], timeout: 30000 });
  $(".cell-body", cell).innerHTML = r.ok ? `Fresh namespace with ${r.names.length} datasets reloaded.` : esc(r.internal_error || r.stopped || "failed");
}

function renderMock() {
  const el = $("#view-mock"), a = mk.attempt;
  if (!a) {
    const hist = S().mock.slice().reverse();
    el.innerHTML = `<div class="page" style="grid-column:1/-1"><div class="inner">
      <div class="page-title"><h1>Mock interview</h1><span class="muted">45 minutes, one open-ended prompt, no hints or walkthroughs until you finish.</span></div>
      <div class="card"><div class="row"><select id="mk-pick"><option value="">Random prompt</option>${DATA.playground.map((x) => `<option value="${x.id}">${esc(x.title)}</option>`).join("")}</select>
        <button class="btn primary big" id="mk-start">Start 45-minute mock ▶</button></div>
        <p class="muted small" style="margin-top:10px">The Python namespace is reset at the start (datasets reloaded). Talk through your reasoning as you would with an interviewer; at the end you'll score yourself on a 7-point rubric.</p></div>
      <div class="card"><h2>Past attempts</h2>${hist.length ? `<table class="grid"><thead><tr><th>Date</th><th>Prompt</th><th class="num">Score</th><th class="num">Time</th><th></th></tr></thead><tbody>
        ${hist.map((h, i) => `<tr><td>${new Date(h.start).toLocaleString()}</td><td>${esc((DATA.playground.find((x) => x.id === h.prompt) || {}).title || h.prompt)}</td><td class="num">${h.score}/${RUBRIC.length}</td><td class="num">${fmtDur(h.durationMs)}</td><td><a href="#" data-mh="${hist.length - 1 - i}">view code</a></td></tr>`).join("")}</tbody></table>` : `<p class="muted">No attempts yet.</p>`}</div></div></div>`;
    $("#mk-start").onclick = () => {
      const pick = $("#mk-pick").value || DATA.playground[Math.floor(Math.random() * DATA.playground.length)].id;
      mk.attempt = { prompt: pick, start: now(), phase: "work", code: "" };
      renderMock(); pgReset("#mk-out");
    };
    $$("[data-mh]", el).forEach((x) => (x.onclick = (e) => {
      e.preventDefault(); const h = S().mock[+x.dataset.mh];
      modal(`<h2>${esc((DATA.playground.find((y) => y.id === h.prompt) || {}).title || "")}</h2><p class="muted small">${new Date(h.start).toLocaleString()} · score ${h.score}/${RUBRIC.length}</p>
        <ul>${RUBRIC.map((r, i) => `<li>${h.rubric[i] ? "✓" : "✗"} ${esc(r)}</li>`).join("")}</ul>${codeBlock(h.code || "(empty)")}<div class="acts"><button class="btn" data-close>Close</button></div>`);
      highlight($("#modal-body"));
    }));
    return;
  }
  const pr = DATA.playground.find((x) => x.id === a.prompt);
  const left = a.start + 45 * MIN - now();
  el.innerHTML = `<aside class="pg-side">
      <div class="row"><span class="timer-big ${left < 5 * MIN ? "low" : ""}" id="mk-timer">${fmtClock(Math.max(0, left))}</span><span class="grow"></span>
        ${a.phase === "work" ? `<button class="btn success" id="mk-finish">Finish</button>` : ""}<button class="btn ghost" id="mk-abandon">Abandon</button></div>
      <h2 style="margin-top:12px">${esc(pr.title)}</h2><div class="statement">${pr.prompt}</div>
      <p class="small muted">Datasets: ${pr.datasets.map((d) => `<code>${esc(d)}</code>`).join(" ")}</p>
      <div id="mk-phase"></div><h3>Datasets</h3>${datasetTable()}</aside>
    <section class="pg-main"><div class="toolbar"><button class="btn primary" id="mk-run">▶ Run</button><button class="btn danger" id="mk-stop" hidden>■ Stop</button>
      <span class="grow"></span><span class="muted small">Selection runs alone · ${MOD}+Enter</span></div>
      <div class="editor-host" id="mk-editor"></div><div class="results" id="mk-out"></div></section>`;
  mk.editor = makeEditor($("#mk-editor"), { "Ctrl-Enter": () => pgRun(mk, "#mk-out"), "Cmd-Enter": () => pgRun(mk, "#mk-out") });
  mk.editor.setValue(a.code || `# ${pr.title}\n# 45 minutes. Explore, model, evaluate, interpret.\n\n`);
  mk.editor.onChange(() => { a.code = mk.editor.getValue(); });
  $("#mk-run").onclick = () => pgRun(mk, "#mk-out");
  $("#mk-stop").onclick = () => Py.stop("stopped");
  const fin = $("#mk-finish"); if (fin) fin.onclick = () => { a.phase = "rubric"; a.end = now(); renderMockPhase(); fin.remove(); };
  $("#mk-abandon").onclick = async () => { if (await confirmBox("Abandon this mock?", "Nothing will be saved.", "Abandon")) { mk.attempt = null; clearInterval(mk.timer); renderMock(); } };
  clearInterval(mk.timer);
  mk.timer = setInterval(() => {
    if (!mk.attempt) return clearInterval(mk.timer);
    const l = mk.attempt.start + 45 * MIN - now(), t = $("#mk-timer");
    if (t) { t.textContent = fmtClock(Math.max(0, l)); t.classList.toggle("low", l < 5 * MIN); }
    if (l <= 0 && mk.attempt.phase === "work") { mk.attempt.phase = "rubric"; mk.attempt.end = now(); toast("Time's up!"); renderMockPhase(); const f = $("#mk-finish"); if (f) f.remove(); }
  }, 500);
  renderMockPhase();
  setTimeout(() => { mk.editor.refresh(); mk.editor.focus(); }, 0);
}
function renderMockPhase() {
  const a = mk.attempt, box = $("#mk-phase"); if (!a || !box) return;
  const pr = DATA.playground.find((x) => x.id === a.prompt);
  if (a.phase === "work") { box.innerHTML = `<p class="muted small">Hints and walkthroughs are hidden until you finish.</p>`; return; }
  if (a.phase === "rubric") {
    box.innerHTML = `<div class="card"><h3>Self-check</h3><div class="rubric">${RUBRIC.map((r, i) => `<label><input type="checkbox" data-rb="${i}"> <span>${esc(r)}</span></label>`).join("")}</div>
      <button class="btn primary" id="mk-save" style="margin-top:10px">Save score and reveal the walkthrough</button></div>`;
    $("#mk-save").onclick = () => {
      const rub = RUBRIC.map((_, i) => $(`[data-rb="${i}"]`).checked);
      const rec = { prompt: a.prompt, start: a.start, durationMs: (a.end || now()) - a.start, code: mk.editor ? mk.editor.getValue() : a.code, rubric: rub, score: rub.filter(Boolean).length };
      S().mock.push(rec); if (S().mock.length > 50) S().mock.shift(); Store.save();
      a.phase = "done"; a.score = rec.score; renderMockPhase();
    };
    return;
  }
  box.innerHTML = `<div class="okmsg">Saved: ${a.score}/${RUBRIC.length}. <a href="#" id="mk-new">Back to mock menu</a></div>${walkthroughHtml(pr)}`;
  $("#mk-new").onclick = (e) => { e.preventDefault(); mk.attempt = null; clearInterval(mk.timer); renderMock(); };
  highlight(box);
}

// ===========================================================================
// Bricks cheat sheet
// ===========================================================================
function renderBricks() {
  const el = $("#view-bricks");
  el.innerHTML = `<div class="inner"><div class="page-title"><h1>Bricks</h1><span class="muted">every Hint 2 call shape, by section: a last-minute cheat sheet</span><span class="grow"></span>
    <input type="search" id="b-search" placeholder="Filter…" style="padding:5px 9px"></div><div id="b-body"></div></div>`;
  const draw = () => {
    const q = $("#b-search").value.trim().toLowerCase();
    $("#b-body").innerHTML = SECTIONS.map((s) => {
      const ps = PROBS.filter((p) => p.section === s.key && (!q || (p.title + " " + p.hint2 + " " + p.tags.join(" ")).toLowerCase().includes(q)));
      if (!ps.length) return "";
      return `<div class="bricks-sec card"><h2>${esc(s.title)} <span class="muted small">${ps.length}</span></h2>${ps.map((p) => `<div class="brick"><div class="bt"><a href="#problems/${p.id}">${p.num}. ${esc(p.title)}</a><span class="diff ${p.difficulty}">${p.difficulty}</span>${statusIcon(p.id)}</div>${codeBlock(p.hint2)}</div>`).join("")}</div>`;
    }).join("") || `<p class="muted">Nothing matches.</p>`;
    highlight($("#b-body"));
  };
  $("#b-search").oninput = draw; draw();
}

// ===========================================================================
// Stats
// ===========================================================================
function topicStats() {
  const rows = {};
  for (const p of PROBS) {
    for (const tag of p.tags.slice(0, 1)) {
      const key = p.section + "|" + tag;
      const r = rows[key] || (rows[key] = { key, section: p.section, tag, ids: [], attempted: 0, solved: 0, submits: 0, passes: 0, peeked: 0, times: [], due: 0 });
      const x = getP(p.id);
      r.ids.push(p.id);
      if (x.attempts || x.runs) r.attempted++;
      if (x.solvedAt) r.solved++;
      r.submits += x.attempts || 0; r.passes += x.passes || 0;
      if (x.peeks) r.peeked++;
      if (x.times && x.times.length) r.times.push(x.times[0]);
      if (isDue(p.id)) r.due++;
    }
  }
  return Object.values(rows).map((r) => ({ ...r, accuracy: r.submits ? r.passes / r.submits : null, peekRate: r.attempted ? r.peeked / r.attempted : null, medTime: median(r.times) }));
}
function weakestTopic(rows) {
  const tried = rows.filter((r) => r.attempted >= 1 && r.submits >= 1);
  if (tried.length) return tried.sort((a, b) => ((a.accuracy ?? 1) - (a.peekRate ?? 0) / 2) - ((b.accuracy ?? 1) - (b.peekRate ?? 0) / 2))[0];
  return rows.find((r) => r.solved < r.ids.length) || rows[0];
}
function renderStats() {
  const rows = topicStats(), el = $("#view-stats");
  const solved = PROBS.filter((p) => status(p.id) === "solved").length;
  const attempted = PROBS.filter((p) => status(p.id) !== "new").length;
  const due = PATH.filter((id) => isDue(id)).length;
  const cardsDue = cardQueue("all").due.length;
  const allTimes = PROBS.map((p) => (getP(p.id).times || [])[0]).filter((x) => x != null);
  const subs = PROBS.reduce((a, p) => a + (getP(p.id).attempts || 0), 0), passes = PROBS.reduce((a, p) => a + (getP(p.id).passes || 0), 0);
  const w = weakestTopic(rows);
  el.innerHTML = `<div class="inner"><div class="page-title"><h1>Stats</h1><span class="grow"></span><button class="btn" id="st-copy">Copy my stats for Claude</button>${w ? `<button class="btn primary" id="st-drill">Drill weakest topic: ${esc(w.tag)} ▶</button>` : ""}</div>
    <div class="tiles">
      <div class="tile"><div class="v">${solved}<span class="muted" style="font-size:14px">/${PROBS.length}</span></div><div class="k">solved</div></div>
      <div class="tile"><div class="v">${attempted}</div><div class="k">attempted</div></div>
      <div class="tile"><div class="v">${pct(subs ? passes / subs : null)}</div><div class="k">submit accuracy</div></div>
      <div class="tile"><div class="v">${fmtDur(median(allTimes))}</div><div class="k">median time to solve</div></div>
      <div class="tile"><div class="v">${due}</div><div class="k">reviews due</div></div>
      <div class="tile"><div class="v">${cardsDue}</div><div class="k">cards due</div></div>
      <div class="tile"><div class="v">🔥 ${streak()}</div><div class="k">day streak</div></div>
    </div>
    <div class="card"><h2>Last 30 days</h2>${historyChart()}</div>
    <div class="card"><h2>By topic</h2><div style="overflow:auto"><table class="grid"><thead><tr><th>Section</th><th>Topic</th><th class="num">Problems</th><th class="num">Solved</th><th class="num">Accuracy</th><th class="num">Median time</th><th class="num">Peek rate</th><th class="num">Due</th><th></th></tr></thead><tbody>
      ${rows.map((r) => `<tr><td>${esc(SEC_TITLE[r.section])}</td><td>${esc(r.tag)}</td><td class="num">${r.ids.length}</td>
        <td class="num"><span class="meter"><span style="width:${(r.solved / r.ids.length) * 100}%"></span></span>${r.solved}</td>
        <td class="num">${pct(r.accuracy)}</td><td class="num">${fmtDur(r.medTime)}</td><td class="num">${pct(r.peekRate)}</td><td class="num">${r.due || ""}</td>
        <td><a href="#" data-drill="${esc(r.key)}">drill</a></td></tr>`).join("")}</tbody></table></div>
      <p class="muted small">Accuracy = passed submits / all submits. Peek rate = share of attempted problems where you viewed the solution. Time = first successful solve. Topic = a problem's first tag.</p></div></div>`;
  $("#st-copy").onclick = copyStats;
  const d = $("#st-drill"); if (d) d.onclick = () => drill(w);
  $$("[data-drill]", el).forEach((a) => (a.onclick = (e) => { e.preventDefault(); drill(rows.find((r) => r.key === a.dataset.drill)); }));
}
function drill(r) {
  if (!r) return;
  const t = now();
  const score = (id) => (isDue(id, t) && status(id) !== "new" ? 0 : status(id) === "attempted" ? 1 : status(id) === "new" ? 2 : 3 + (getP(id).lastPassAt || 0) / 1e15);
  const ids = [...r.ids].sort((a, b) => score(a) - score(b)).slice(0, 5);
  const q = { name: `Drill: ${r.tag}`, ids, review: true, started: t, back: "#stats" };
  openProblem(ids[0], { review: isDue(ids[0]), queue: q });
}
function statsText() {
  const rows = topicStats(), lines = [];
  const solved = PROBS.filter((p) => status(p.id) === "solved").length;
  const attempted = PROBS.filter((p) => status(p.id) !== "new").length;
  const due = PATH.filter((id) => isDue(id)).length;
  lines.push(`LeetStats stats (${dayKey()}; app built ${DATA.built.slice(0, 10)})`);
  lines.push(`Solved ${solved}/${PROBS.length}, attempted ${attempted}, reviews due ${due}, streak ${streak()} days, flashcards reviewed ${Object.keys(S().cards).length}.`);
  const tried = rows.filter((r) => r.submits > 0 || r.peeked > 0);
  const weak = tried.map((r) => ({ ...r, score: (r.accuracy ?? 0) - (r.peekRate ?? 0) / 2 })).sort((a, b) => a.score - b.score).slice(0, 6);
  lines.push("", "Weakest topics (accuracy = passed/total submits; peek = share of attempted problems where I viewed the solution):");
  if (!weak.length) lines.push("- (not enough data yet)");
  for (const r of weak) lines.push(`- ${r.section} / ${r.tag}: accuracy ${pct(r.accuracy)} (${r.passes}/${r.submits}), peek ${pct(r.peekRate)}, solved ${r.solved}/${r.ids.length}, median time ${fmtDur(r.medTime)}`);
  const trouble = PROBS.map((p) => ({ p, x: getP(p.id) })).filter(({ x }) => (x.fails || 0) >= 2 || (x.peeks || 0) >= 1)
    .sort((a, b) => ((b.x.fails || 0) + 2 * (b.x.peeks || 0)) - ((a.x.fails || 0) + 2 * (a.x.peeks || 0))).slice(0, 12);
  lines.push("", "Problems peeked or failed repeatedly:");
  if (!trouble.length) lines.push("- none");
  for (const { p, x } of trouble) lines.push(`- ${p.id} "${p.title}" [${p.section}/${p.tags[0]}]: ${x.fails || 0} failed submits${x.peeks ? `, solution viewed ${x.peeks}x` : ""}${x.solvedAt ? "" : ", not solved yet"}`);
  const full = rows.filter((r) => r.solved === r.ids.length);
  lines.push("", `Topics with nothing left unsolved (${full.length}): ${full.map((r) => `${r.section}/${r.tag}`).join(", ") || "none"}`);
  const untouched = rows.filter((r) => r.attempted === 0);
  lines.push(`Topics not started yet (${untouched.length}): ${untouched.map((r) => `${r.section}/${r.tag}`).join(", ") || "none"}`);
  lines.push("", "Request: add problems that target the weakest topics above (new bricks, not duplicates).");
  return lines.join("\n");
}
async function copyStats() {
  const text = statsText();
  try { await navigator.clipboard.writeText(text); toast("Stats copied. Paste them into Claude with /add-problems"); }
  catch (e) {
    modal(`<h2>Copy my stats for Claude</h2><p class="muted small">Clipboard access was blocked; copy the text below.</p><textarea style="width:100%;height:280px;font:12px var(--mono)" readonly>${esc(text)}</textarea><div class="acts"><button class="btn" data-close>Close</button></div>`);
    const ta = $("#modal-body textarea"); ta.focus(); ta.select();
  }
}

// ===========================================================================
// Menu, theme, export/import, shortcuts
// ===========================================================================
function applyTheme() {
  const t = S().settings.theme;
  if (t === "system") document.documentElement.removeAttribute("data-theme"); else document.documentElement.setAttribute("data-theme", t);
  $("#theme-btn").title = "Theme: " + t + " (click to change)";
  $("#theme-btn").textContent = t === "dark" ? "☾" : t === "light" ? "☀" : "◐";
}
function initMenu() {
  $("#theme-btn").onclick = () => {
    const order = ["system", "light", "dark"], s = S().settings;
    s.theme = order[(order.indexOf(s.theme) + 1) % 3]; Store.save(); applyTheme(); toast("Theme: " + s.theme);
  };
  $("#menu-btn").onclick = (e) => { e.stopPropagation(); $("#menu").hidden = !$("#menu").hidden; };
  document.addEventListener("click", (e) => { if (!e.target.closest(".menu-wrap")) $("#menu").hidden = true; });
  $$("#menu [data-act]").forEach((b) => (b.onclick = () => { $("#menu").hidden = true; menuAct(b.dataset.act); }));
  $("#import-file").onchange = importFile;
  $("#py-pill").onclick = pyDetails;
}
function syncLabel() {
  const c = Sync.cfg, b = $("#menu-sync");
  if (!b) return;
  b.textContent = !c || !c.token ? "Sync across devices…"
    : c.state === "error" ? "Sync: error (click)" : c.state === "syncing" ? "Sync: syncing…"
    : `Sync: on · ${c.lastSync ? fmtAgo(c.lastSync) : "pending"}`;
}
function fmtAgo(t) {
  const s = Math.max(0, Math.round((Date.now() - t) / 1000));
  return s < 60 ? "just now" : s < 3600 ? `${Math.round(s / 60)} min ago` : s < 86400 ? `${Math.round(s / 3600)} h ago` : `${Math.round(s / 86400)} d ago`;
}
function syncDialog() {
  const c = Sync.cfg;
  if (c && c.token) {
    const gistUrl = c.gist ? `https://gist.github.com/${encodeURIComponent(c.login || "")}/${encodeURIComponent(c.gist)}` : null;
    modal(`<h2>Sync is on</h2>
      <p>Signed in to GitHub as <b>${esc(c.login || "?")}</b>. Last sync: ${c.lastSync ? new Date(c.lastSync).toLocaleString() : "not yet"}.</p>
      ${c.error ? `<p class="verdict bad" style="margin:6px 0">Last attempt failed: ${esc(c.error)}</p>` : ""}
      <p class="small muted">Progress syncs when the page opens, a few seconds after you solve or rate something, and when you switch tabs or apps.
        Each problem and card keeps its most recent activity across devices. ${gistUrl ? `Stored in <a href="${gistUrl}" target="_blank" rel="noopener">a private gist</a>.` : ""}</p>
      <div class="acts"><button class="btn" id="sync-off">Disconnect this device</button><span class="grow"></span>
        <button class="btn" data-close>Close</button><button class="btn primary" id="sync-now">Sync now</button></div>`, {
      onOpen: (close) => {
        $("#sync-now").onclick = async () => { $("#sync-now").disabled = true; await Sync.now("button"); close(); route(); toast(Sync.cfg && Sync.cfg.error ? "Sync failed: " + Sync.cfg.error : "Synced", 3000); };
        $("#sync-off").onclick = async () => {
          if (await confirmBox("Disconnect sync on this device?", "Your progress stays in this browser and in the gist; this device just stops syncing and forgets the token.", "Disconnect")) { Sync.disconnect(); toast("Sync disconnected on this device"); }
        };
      },
    });
    return;
  }
  modal(`<h2>Sync progress between devices</h2>
    <p>Progress is saved in this browser and survives updates to the site. To share it between your phone and computer, and keep a backup that survives clearing the browser, store a copy in a private GitHub gist:</p>
    <ol class="small">
      <li>Open <a href="https://github.com/settings/tokens/new?scopes=gist&description=LeetStats%20sync" target="_blank" rel="noopener">GitHub › new token (classic)</a>. Keep only the <b>gist</b> scope ticked, pick an expiry, then <b>Generate token</b> and copy it.</li>
      <li>Paste it below and press <b>Connect</b>. Do the same on your other devices with the same token (save it in your password manager).</li>
    </ol>
    <input type="password" id="sync-token" placeholder="ghp_…" autocomplete="off" spellcheck="false" style="width:100%;padding:7px 9px;font-family:var(--mono)">
    <p class="small muted">The token stays on this device only: it is not exported and not written to the synced file, and the gist scope only lets it read and write your gists. When two devices disagree, each problem and card keeps its most recent activity.</p>
    <div class="acts"><button class="btn" data-close>Cancel</button><button class="btn primary" id="sync-go">Connect</button></div>`, {
    onOpen: (close) => {
      const go = async () => {
        const tok = $("#sync-token").value.trim();
        if (!tok) { $("#sync-token").focus(); return; }
        $("#sync-go").disabled = true; $("#sync-go").textContent = "Connecting…";
        try {
          const changed = await Sync.connect(tok);
          close(); route(); toast(changed ? "Sync on: progress from your other device was merged in" : "Sync on", 3500);
        } catch (e) {
          $("#sync-go").disabled = false; $("#sync-go").textContent = "Connect";
          toast("Could not connect: " + e.message, 5000);
        }
      };
      $("#sync-go").onclick = go;
      $("#sync-token").addEventListener("keydown", (e) => { if (e.key === "Enter") go(); });
      setTimeout(() => $("#sync-token").focus(), 50);
    },
  });
}
function menuAct(a) {
  if (a === "sync") syncDialog();
  else if (a === "copy-stats") copyStats();
  else if (a === "export") {
    Store.save(true);
    const blob = new Blob([JSON.stringify({ app: "leetstats", exported: new Date().toISOString(), data: S() }, null, 1)], { type: "application/json" });
    const url = URL.createObjectURL(blob), link = document.createElement("a");
    link.href = url; link.download = `leetstats-progress-${dayKey()}.json`; document.body.appendChild(link); link.click(); link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 2000); toast("Progress exported");
  } else if (a === "import") $("#import-file").click();
  else if (a === "shortcuts") {
    modal(`<h2>Keyboard shortcuts</h2><table class="kbd-table">
      <tr><td><kbd>${MOD}</kbd>+<kbd>Enter</kbd></td><td>Run on the example (Playground: run selection or all)</td></tr>
      <tr><td><kbd>${MOD}</kbd>+<kbd>Shift</kbd>+<kbd>Enter</kbd></td><td>Submit to the hidden tests</td></tr>
      <tr><td><kbd>Alt</kbd>+<kbd>N</kbd></td><td>Next problem (also <kbd>N</kbd> after an accepted submit)</td></tr>
      <tr><td><kbd>${MOD}</kbd>+<kbd>/</kbd></td><td>Toggle comment</td></tr>
      <tr><td><kbd>Tab</kbd> / <kbd>Shift</kbd>+<kbd>Tab</kbd></td><td>Indent / dedent (4 spaces)</td></tr>
      <tr><td><kbd>Space</kbd>, <kbd>1</kbd>–<kbd>4</kbd></td><td>Flashcards: show answer, rate Again / Hard / Good / Easy (interview deck: <kbd>1</kbd> Again, <kbd>2</kbd> Got it)</td></tr>
      <tr><td><kbd>Esc</kbd></td><td>Close dialogs and menus</td></tr></table><div class="acts"><button class="btn" data-close>Close</button></div>`);
  } else if (a === "about") {
    const counts = SECTIONS.map((s) => `${esc(s.title)}: ${PROBS.filter((p) => p.section === s.key).length}`).join(" · ");
    modal(`<h2>About this build</h2><p>${PROBS.length} problems (${counts}); ${ALL_CARDS.length} flashcards; ${DATA.playground.length} playground prompts.</p>
      <p class="small muted">Built ${esc(DATA.built)} · Pyodide ${esc(DATA.pyodide.version)} (seaborn ${esc(DATA.pyodide.seaborn)} via micropip) · progress is stored in this browser under <code>${STORE_KEY}</code>${Store.ok ? "" : " (storage currently unavailable!)"}${Sync.cfg && Sync.cfg.token ? " and synced to a private GitHub gist" : ""}.</p>
      <div class="acts"><button class="btn" data-close>Close</button></div>`);
  }
}
function importFile(e) {
  const f = e.target.files[0]; e.target.value = "";
  if (!f) return;
  const rd = new FileReader();
  rd.onload = async () => {
    try {
      const obj = JSON.parse(rd.result), data = obj.data || obj;
      if (!data || typeof data !== "object" || !data.problems) throw new Error("not a LeetStats export");
      const n = Object.keys(data.problems).length;
      if (!(await confirmBox("Import progress?", `This replaces the progress in this browser with the file's (${n} problems with history). Export first if unsure.`, "Replace"))) return;
      Store.replace(data); location.reload();
    } catch (err) { toast("Import failed: " + err.message, 4000); }
  };
  rd.readAsText(f);
}
function pyDetails() {
  Py.start();
  const st = Py.st;
  const row = (k) => `<tr><td>${esc(k)}</td><td>${esc(st.pkgs[k] || (k === "numpy" || k === "pandas" ? (st.ready ? "loaded" : "loading") : "pending"))}</td></tr>`;
  modal(`<h2>Python runtime</h2><p class="muted small">Pyodide ${esc(DATA.pyodide.version)} in a Web Worker. NumPy and pandas load first, the rest in the background. LightGBM loads on first import. Runs are limited to 10 s (Playground 60 s); Stop restarts the interpreter.</p>
    <table class="grid">${["numpy", "pandas", ...Py.BG, "lightgbm"].map(row).join("")}</table>
    ${st.error ? `<pre class="out err">${esc(st.error)}</pre>` : ""}
    <div class="acts"><button class="btn" id="py-restart">Restart Python</button><button class="btn primary" data-close>Close</button></div>`, {
    onOpen: (close) => { $("#py-restart").onclick = () => { Py.stop("restart"); close(); toast("Restarting Python…"); }; },
  });
}

// ===========================================================================
// Badges, router, keyboard, init
// ===========================================================================
function updateBadges() {
  const t = now();
  const due = PATH.filter((id) => isDue(id, t)).length;
  $("#badge-review").textContent = due || "";
  const plan = S().today && S().today.date === dayKey() ? S().today : null;
  const left = plan ? plan.due.concat(plan.fresh).filter((id) => !doneToday(id)).length : "";
  $("#badge-today").textContent = left || "";
  const cq = cardQueue("all");
  $("#badge-cards").textContent = (cq.due.length + (ivActive() ? ivQueue().todo.length : 0)) || "";
}

const VIEWS = ["problems", "today", "review", "cards", "playground", "mock", "bricks", "stats"];
let activeView = null;
const currentView = () => activeView;
function showView(name) {
  activeView = name;
  VIEWS.forEach((v) => ($("#view-" + v).hidden = v !== name));
  $$("#tabs a").forEach((a) => a.classList.toggle("active", a.dataset.view === name));
  const act = $("#tabs a.active"), tabs = $("#tabs");
  if (act && tabs && tabs.scrollWidth > tabs.clientWidth) tabs.scrollLeft = Math.max(0, act.offsetLeft - tabs.clientWidth / 2 + act.offsetWidth / 2);
  $("#drawer-btn").style.visibility = name === "problems" ? "visible" : "hidden";
  if (name !== "problems") document.body.classList.remove("drawer-open");
  else Layout.apply();
}
function route() {
  const h = location.hash.replace(/^#/, "");
  const [name, arg, flag] = h.split("/");
  const v = VIEWS.includes(name) ? name : "problems";
  if (v !== "cards" && v !== "bricks" && v !== "stats" && v !== "review") Py.start();
  if (v === "problems") {
    const id = arg && BY_ID[arg] ? arg : view.id || S().lastProblem || PATH[0];
    const review = arg ? flag === "review" : view.review;
    if (id === view.id && review === view.review) { showView("problems"); renderList(); setTimeout(() => view.editor.refresh(), 0); }
    else openProblem(id, { review });
    return;
  }
  showView(v);
  if (v === "today") renderToday();
  else if (v === "review") renderReview();
  else if (v === "cards") { if (IV && (arg === "interview" || arg === "library")) S().settings.cardDeck = arg; renderCards(); }
  else if (v === "playground") { if (!pg.loaded) { pg.loaded = true; loadPgDraft(); } renderPlayground(); }
  else if (v === "mock") renderMock();
  else if (v === "bricks") renderBricks();
  else if (v === "stats") renderStats();
  updateBadges();
}

function typingTarget(e) {
  const t = e.target;
  return t && (t.closest && t.closest(".CodeMirror") || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName));
}
document.addEventListener("keydown", (e) => {
  const mod = e.ctrlKey || e.metaKey;
  if (e.key === "Escape") { if (!$("#modal").hidden) { $("#modal").hidden = true; } $$(".menu, .multi-pop").forEach((m) => (m.hidden = true)); document.body.classList.remove("drawer-open"); return; }
  if (!$("#modal").hidden) return;
  if (activeView === "problems") {
    if (mod && e.key === "Enter") { e.preventDefault(); doRun(e.shiftKey ? "submit" : "run"); return; }
    if (e.altKey && e.code === "KeyN") { e.preventDefault(); navigate("next"); return; }
    if (!typingTarget(e) && !mod && !e.altKey && (e.key === "n" || e.key === "N") && view.accepted) { e.preventDefault(); navigate("next"); return; }
  } else if (activeView === "cards" && !typingTarget(e) && !mod) {
    if ((e.key === " " || e.key === "Enter") && fc.card) { e.preventDefault(); if (!fc.shown) revealCard(); return; }
    const r = { 1: "again", 2: "hard", 3: "good", 4: "easy" }[e.key]; if (r && fc.shown) { e.preventDefault(); if (fc.iv) ivRate(r); else rateCard(r); }
  } else if ((activeView === "playground" || activeView === "mock") && mod && e.key === "Enter" && !typingTarget(e)) {
    e.preventDefault(); activeView === "playground" ? pgRun(pg, "#pg-out") : mk.attempt && pgRun(mk, "#mk-out");
  }
});

function trackNewProblems() {
  const s = S(), ids = PROBS.map((p) => p.id);
  if (!s.knownIds) { s.knownIds = ids; s.newIds = []; }
  else {
    const known = new Set(s.knownIds), present = new Set(ids);
    const added = ids.filter((id) => !known.has(id));
    s.newIds = [...new Set([...(s.newIds || []).filter((id) => present.has(id)), ...added])];
    s.knownIds = [...new Set([...s.knownIds, ...ids])];
  }
  s.lastVisit = now(); Store.save();
}

function init() {
  Store.load();
  Sync.on(() => { syncLabel(); const c = Sync.cfg; if (c && c.state === "error" && c.error !== init.lastErr) { init.lastErr = c.error; toast("Sync failed: " + c.error + " (menu ⋯ › Sync)", 5000); } });
  Sync.init();
  applyTheme();
  trackNewProblems();
  initMenu();
  initProblemsView();
  Layout.init();
  renderList();
  initPlayground();
  window.addEventListener("hashchange", route);
  route();
  updateBadges();
  setInterval(() => { updateBadges(); syncLabel(); }, 60e3);
  syncLabel();
  if (!window.CodeMirror) toast("Editor library could not load (offline?). Using a plain editor.", 4000);
}
init();
window.__leetstats = { Py, Store, BY_ID, schedule, Sync, mergeProgress };
})();
