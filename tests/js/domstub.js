// A small DOM, enough to run the web app headlessly under Node, with no packages.
//
// It parses the real markup into a real tree. That matters: a button inside a
// hidden panel exists but nobody can click it, and a duplicated id returns the
// first element. Both have shipped as "the button does nothing".
"use strict";

const VOID = new Set(["meta", "link", "input", "br", "img", "hr"]);
const decode = (s) =>
  s.replace(/&(amp|lt|gt|quot|nbsp);/g, (_, n) => ({ amp: "&", lt: "<", gt: ">", quot: '"', nbsp: " " }[n]));

class TextNode {
  constructor(text) { this.text = text; this.parentElement = null; }
  get textContent() { return this.text; }
}

class Element {
  constructor(tag) {
    this.tagName = tag.toUpperCase();
    this.childNodes = [];
    this.parentElement = null;
    this.attributes = {};
    this.dataset = {};
    this.listeners = {};
    this.style = { setProperty: (key, value) => { this.style[key] = String(value); } };
    this.checked = false;
    this.disabled = false;
    this.ownValue = "";
  }

  /* ---------- attributes ---------- */
  setAttribute(key, value) {
    this.attributes[key] = String(value);
    if (key === "value") this.ownValue = String(value);
    if (key === "checked" || key === "disabled") this[key] = true;
    if (key.startsWith("data-")) this.dataset[key.slice(5)] = String(value);
  }
  getAttribute(key) { return this.attributes[key] ?? null; }
  get id() { return this.attributes.id || ""; }
  get type() { return this.attributes.type || ""; }
  set type(value) { this.attributes.type = value; }
  get className() { return this.attributes.class || ""; }
  set className(value) { this.attributes.class = String(value); }
  get classList() {
    const read = () => new Set(this.className.split(/\s+/).filter(Boolean));
    const write = (set) => { this.className = [...set].join(" "); };
    return {
      contains: (c) => read().has(c),
      add: (c) => write(read().add(c)),
      remove: (c) => { const set = read(); set.delete(c); write(set); },
      toggle: (c, on = !read().has(c)) => { const set = read(); if (on) set.add(c); else set.delete(c); write(set); },
    };
  }
  /* A select can only hold the value of one of its options, as in a browser. */
  get value() { return this.ownValue; }
  set value(value) {
    const text = String(value);
    const known = this.tagName !== "SELECT" || this.all((n) => n.tagName === "OPTION").some((o) => o.value === text);
    this.ownValue = known ? text : "";
  }

  /* ---------- tree ---------- */
  get children() { return this.childNodes.filter((n) => n instanceof Element); }
  get firstChild() { return this.childNodes[0] || null; }
  get lastChild() { return this.childNodes.at(-1) || null; }
  insertBefore(node, reference) {
    node.parentElement = this;
    const index = reference ? this.childNodes.indexOf(reference) : this.childNodes.length;
    this.childNodes.splice(index, 0, node);
    return node;
  }
  appendChild(node) { return this.insertBefore(node, null); }
  remove() { this.parentElement.childNodes = this.parentElement.childNodes.filter((n) => n !== this); }
  get textContent() { return this.childNodes.map((n) => n.textContent).join(""); }
  set textContent(text) {
    this.childNodes = [];
    if (String(text)) this.appendChild(new TextNode(String(text)));
  }
  set innerHTML(html) { this.childNodes = []; parseInto(this, html); }

  /* ---------- search ---------- */
  all(test) {
    return this.children.flatMap((c) => [...(test(c) ? [c] : []), ...c.all(test)]);
  }
  /* Only the forms the app and the tests use: tag, .class and [attribute]. */
  querySelectorAll(selector) {
    if (selector.startsWith(".")) return this.all((n) => n.classList.contains(selector.slice(1)));
    if (selector.startsWith("[")) return this.all((n) => selector.slice(1, -1) in n.attributes);
    return this.all((n) => n.tagName === selector.toUpperCase());
  }

  /* ---------- events ---------- */
  addEventListener(type, handler) { (this.listeners[type] ||= []).push(handler); }
  dispatch(type, extra = {}) {
    const event = { type, target: this, ...extra };
    if (this[`on${type}`]) this[`on${type}`](event);
    for (const handler of this.listeners[type] || []) handler(event);
  }
  get visible() {
    for (let n = this; n; n = n.parentElement) if (n.classList.contains("hidden")) return false;
    return true;
  }
}

function parseInto(root, html) {
  const token = /<!--[\s\S]*?-->|<!DOCTYPE[^>]*>|<\/(\w+)>|<(\w+)((?:\s+[\w-]+(?:="[^"]*")?)*)\s*\/?>|([^<]+)/g;
  let current = root;
  for (const [, closing, opening, attributes, text] of html.matchAll(token)) {
    if (closing) current = current.parentElement;
    else if (opening) {
      const node = new Element(opening);
      for (const [, key, value] of attributes.matchAll(/([\w-]+)(?:="([^"]*)")?/g)) {
        node.setAttribute(key, decode(value ?? ""));
      }
      current.appendChild(node);
      if (!VOID.has(opening)) current = node;
    } else if (text) current.appendChild(new TextNode(decode(text)));
  }
  for (const select of root.all((n) => n.tagName === "SELECT")) {
    const options = select.all((n) => n.tagName === "OPTION");
    const chosen = options.find((o) => "selected" in o.attributes) || options[0];
    if (chosen) select.value = chosen.value;
  }
}

function makeDocument(html) {
  const root = new Element("document");
  parseInto(root, html);
  const missing = new Set();
  return {
    missing, // ids that were looked up and do not exist
    root,
    documentElement: root.children[0],
    head: root.all((n) => n.tagName === "HEAD")[0],
    readyState: "loading",
    getElementById(id) {
      const node = root.all((n) => n.id === id)[0] || null;
      if (!node) missing.add(id);
      return node;
    },
    querySelectorAll: (selector) => root.querySelectorAll(selector),
    createElement: (tag) => new Element(tag),
    createElementNS: (_namespace, tag) => new Element(tag),
    addEventListener: (type, handler) => root.addEventListener(type, handler),
  };
}

module.exports = { makeDocument };
