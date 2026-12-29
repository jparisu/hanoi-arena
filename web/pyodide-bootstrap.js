// Loads Pyodide, mounts the shared Python package, and exposes a small JS API
// (`window.HANOI`) over the Python `webglue` bridge. All game rules and AI moves
// come from Python — JavaScript never re-implements the rules.

const PYODIDE_VERSION = "0.26.2";
const PYODIDE_CDN = `https://cdn.jsdelivr.net/pyodide/v${PYODIDE_VERSION}/full/`;
const MOUNT = "/lib/hanoisite";

// Load the Pyodide loader script from the CDN.
function loadPyodideScript() {
  return new Promise((resolve, reject) => {
    const s = document.createElement("script");
    s.src = `${PYODIDE_CDN}pyodide.js`;
    s.onload = resolve;
    s.onerror = () => reject(new Error("Failed to load Pyodide from the CDN"));
    document.head.appendChild(s);
  });
}

// The API used by the page. Every call sends and receives JSON strings, and an
// answer {"error": message} becomes an exception with that message.
function makeBridge(webglue) {
  const call = (name, ...args) => {
    const answer = JSON.parse(webglue[name](...args));
    if ("error" in answer) throw new Error(answer.error);
    return answer.ok;
  };
  const json = JSON.stringify;
  return {
    init: (baseDir) => call("init", baseDir),
    players: () => call("players"), // [{name, icon, authors, description}, ...]
    setup: () => call("setup"),
    // A "view" is {state, legal: [[from, to], ...], result: null|"solved"}.
    newGame: (config) => call("new_game", json(config)),
    describe: (state) => call("describe", json(state)),
    play: (state, move) => call("play", json(state), json(move)),
    hint: (state) => call("hint", json(state)),
    grade: (start, end) => call("grade", json(start), json(end)),
    replay: (config, moves) => call("replay", json(config), moves),
    startBot: (name, seed) => call("start_bot", name, seed),
    botMove: (state) => call("bot_move", json(state)),
  };
}

// Boot Pyodide, unpack py.zip into the virtual FS, import webglue, load players.
async function bootHanoi(onStatus = () => {}) {
  onStatus("Loading…");
  await loadPyodideScript();
  const pyodide = await loadPyodide({ indexURL: PYODIDE_CDN });

  await pyodide.loadPackage("pyyaml");

  const resp = await fetch("py.zip", { cache: "no-store" });
  if (!resp.ok) {
    throw new Error(
      "Could not fetch py.zip. Run `python scripts/build_web.py` first."
    );
  }
  const buffer = await resp.arrayBuffer();

  pyodide.FS.mkdirTree(MOUNT);
  await pyodide.unpackArchive(buffer, "zip", { extractDir: MOUNT });
  pyodide.runPython(`import sys; sys.path.insert(0, "${MOUNT}")`);

  const webglue = pyodide.pyimport("webglue");
  window.HANOI = makeBridge(webglue);
  window.HANOI.init(MOUNT);
}

window.bootHanoi = bootHanoi;
