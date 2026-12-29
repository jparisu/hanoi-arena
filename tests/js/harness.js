// Boots the shipped scripts in a fresh global scope, as a browser tab does, and
// gives the tests a fake clock and a user that clicks and types.
//
// Python answers for real: tests/test_web_boot.py runs this under a pipe and calls
// web/webglue.py. A request is a line on stdout, its answer a line on stdin, and
// everything meant for people goes to stderr.
"use strict";

const fs = require("fs");
const path = require("path");
const vm = require("vm");
const { makeDocument } = require("./domstub.js");

const WEB = path.resolve(__dirname, "..", "..", "web");
const read = (file) => fs.readFileSync(path.join(WEB, file), "utf8");

/* ---------- Python ---------- */
let received = "";
function callPython(name, args) {
  fs.writeSync(1, JSON.stringify([name, args]) + "\n");
  const buffer = Buffer.alloc(65536);
  while (!received.includes("\n")) {
    const size = fs.readSync(0, buffer);
    if (!size) throw new Error("Python closed the pipe; run this through pytest");
    received += buffer.toString("latin1", 0, size); // the answers are plain ASCII
  }
  const end = received.indexOf("\n");
  const answer = JSON.parse(received.slice(0, end));
  received = received.slice(end + 1);
  if ("raised" in answer) throw new Error(answer.raised);
  return answer.value;
}

/* ---------- one browser tab ---------- */
/* `leaderboard` is what the server answers: an object, a text that is not JSON, or
   null for a 404. `engine: false` makes Python fail to start. */
async function openPage({ hash = "", leaderboard = null, engine = true, clipboard = true } = {}) {
  const document = makeDocument(read("index.html"));
  const windowListeners = {};
  const page = { copied: null, errors: [], calls: [], leaderboard };

  let time = 0;
  let timers = [];
  let nextTimer = 1;

  const location = {
    origin: "http://localhost", pathname: "/", search: "", hash,
    get href() { return this.origin + this.pathname + this.hash; },
  };
  const scope = {
    document, location, URLSearchParams,
    console: { ...console, error: (...args) => page.errors.push(args.map(String).join(" ")) },
    performance: { now: () => time },
    setTimeout: (run, delay = 0) => { timers.push({ id: nextTimer, at: time + delay, run }); return nextTimer++; },
    clearTimeout: (id) => { timers = timers.filter((t) => t.id !== id); },
    localStorage: { getItem: () => null, setItem: () => {} },
    history: { replaceState: (_state, _title, url) => { location.hash = url.includes("#") ? url.slice(url.indexOf("#")) : ""; } },
    navigator: clipboard ? { clipboard: { writeText: async (text) => { page.copied = text; } } } : {},
    fetch: async (url) => {
      if (url === "leaderboard.json") {
        if (page.leaderboard === null) return { ok: false, status: 404 };
        const body = page.leaderboard;
        return { ok: true, status: 200, json: async () => (typeof body === "string" ? JSON.parse(body) : body) };
      }
      return { ok: true, status: 200, text: async () => read(url) };
    },
    addEventListener: (type, handler) => { (windowListeners[type] ||= []).push(handler); },
  };
  scope.window = scope;
  vm.createContext(scope);

  // The script of index.html adds the others; run them in its order, in one scope.
  for (const script of document.querySelectorAll("script")) vm.runInContext(script.textContent, scope);
  for (const { src } of document.querySelectorAll("script")) {
    if (!src) continue;
    const [file] = src.split("?");
    vm.runInContext(read(file), scope, { filename: file });
  }
  // Only the download of Pyodide is replaced: the bridge is the shipped one.
  const python = new Proxy({}, {
    get: (_, name) => (...args) => { page.calls.push(name); return callPython(name, args); },
  });
  scope.bootHanoi = async () => {
    if (!engine) throw new Error("no network");
    scope.python = python;
    vm.runInContext("window.HANOI = makeBridge(python); window.HANOI.init('.')", scope);
  };

  const settle = () => new Promise((resolve) => setImmediate(resolve));
  Object.assign(page, {
    document,
    location,
    settle,
    $: (id) => document.getElementById(id),
    text: (id) => document.getElementById(id).textContent,
    eval: (code) => vm.runInContext(code, scope),
    emit: (type) => (windowListeners[type] || []).forEach((handler) => handler({})),
    /* Click like a person: what is hidden or disabled cannot be clicked. */
    click(target) {
      const node = typeof target === "string" ? document.getElementById(target) : target;
      if (!node.visible) throw new Error(`${node.id || node.className} is hidden`);
      if (!node.disabled) node.dispatch("click");
    },
    choose(id, value) {
      const node = document.getElementById(id);
      if (!node.visible) throw new Error(`${id} is hidden`);
      if (typeof value === "boolean") node.checked = value;
      else node.value = value;
      if (typeof value !== "boolean" && node.value !== String(value)) throw new Error(`${id} has no option ${value}`);
      node.dispatch("change");
    },
    /* Click a link to another address of the same page. */
    follow(link) {
      link.dispatch("click");
      if (location.hash === link.href) return; // a browser reports only changes
      location.hash = link.href;
      page.emit("hashchange");
    },
    /* Drag a slider. */
    slide(id, value) {
      const node = document.getElementById(id);
      if (!node.visible) throw new Error(`${id} is hidden`);
      node.value = value;
      node.dispatch("input");
    },
    key(key, target = document.root) {
      const event = { type: "keydown", key, target };
      for (const handler of document.root.listeners.keydown) handler(event);
    },
    peg: (index) => document.getElementById("board").children[index],
    /* Let time pass, running every timer when it is due. */
    advance(ms) {
      const end = time + ms;
      for (;;) {
        const due = timers.filter((t) => t.at <= end).sort((a, b) => a.at - b.at)[0];
        if (!due) break;
        timers = timers.filter((t) => t !== due);
        time = Math.max(time, due.at);
        due.run();
      }
      time = end;
    },
  });
  for (const handler of windowListeners.DOMContentLoaded) await handler();
  await settle();
  return page;
}

/* ---------- checks ---------- */
let failures = 0;
function check(label, ok, detail = "") {
  if (!ok) failures++;
  console.error(`  ${ok ? "ok  " : "FAIL"} ${label}${!ok && detail !== "" ? ` — ${detail}` : ""}`);
}
const failed = () => failures;

module.exports = { openPage, check, failed };
