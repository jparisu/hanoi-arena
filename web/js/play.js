// Hanoi Arena — the Play screen
//
// One game at a time, played by a person or by a bot, with a clock, hints, undo,
// a move log, a timeline and shareable links. Every rule, starting state, cost and
// score comes from Python through `window.HANOI`.
//
// Loaded as a plain script (not an ES module): the whole app shares one global
// namespace by design, and plain scripts keep working without a bundler.
"use strict";

const HUMAN_LABEL = "👤 Human";
const CLOCK_TICK_MS = 200;
const MAX_SEED = 1_000_000;
/* Moves per second of a bot, for each position of the speed control. */
const SPEEDS = [0.5, 1, 2, 4, 8, 20, Infinity];
/* Entries kept in the move log: a weak bot can make thousands of moves. */
const MAX_LOG = 300;

/* What Python offers, read once: levels, limits and players. */
const OPTIONS = { setup: null, players: new Map() };

/* The game on screen. */
const G = {
  phase: "idle", // idle -> ready -> playing -> over
  config: null, // {pegs, discs, start, seed, position}
  player: "", // name of a bot, or "" for a person
  limitMs: null, // time a person has for each move, or null
  states: [], // every state; states[0] is the start
  moves: [], // {move, ms}: how states[i] became states[i + 1]
  view: null, // what Python says about the last state: {state, legal, result}
  times: [], // milliseconds of every answer, the ones taken back included
  cursor: 0, // which state is shown
  since: 0, // when the clock of the current move started
  timer: null, // next tick of the clock, or next move of the bot
  selected: null, // peg a person has picked
  hint: null, // move suggested by Python
  paused: false,
  assisted: false,
  shared: false, // opened from a link: it can be watched, not continued
  outcome: null, // {result, detail, optimal, score} once the game is over
};

const now = () => performance.now();
const lastState = () => G.states[G.states.length - 1];
const isLive = () => G.cursor === G.states.length - 1;
const canPlay = () => G.phase === "playing" && !G.player && isLive();
const topDisc = (state, peg) => state.pegs[peg][state.pegs[peg].length - 1];

/* ---------------- setup ---------------- */
function fillSelect(select, options) {
  select.textContent = "";
  for (const [value, text] of options) {
    const option = el("option", null, text);
    option.value = value;
    select.appendChild(option);
  }
  select.value = options[0][0];
}

/* Fill the form with what Python offers. Runs once the engine is ready. */
function populateSetup() {
  OPTIONS.setup = window.HANOI.setup();
  const { levels, max_discs } = OPTIONS.setup;
  fillSelect($("cfg-level"), [...levels.map((l) => [l.name, l.name]), ["custom", "custom"]]);
  fillSelect($("cfg-pegs"), Object.keys(max_discs).map((n) => [n, n]));
  fillSelect($("cfg-start"), Object.entries(START_TEXT));
  $("cfg-seed").value = randomSeed();
  showConfig(levels[0]);

  const players = window.HANOI.players();
  OPTIONS.players = new Map(players.map((p) => [p.name, p]));
  fillSelect($("cfg-player"), [["", HUMAN_LABEL], ...players.map((p) => [p.name, playerText(p.name)])]);

  for (const id of ["btn-new", "btn-share-puzzle"]) $(id).disabled = false;
  renderSpeed();
  renderSetup();
}

const randomSeed = () => Math.floor(Math.random() * MAX_SEED);

function playerText(name) {
  const player = OPTIONS.players.get(name);
  return player ? `${player.icon} ${name}` : HUMAN_LABEL;
}

/* Put a puzzle in the form: as a level if it is one, as custom otherwise. */
function showConfig(config) {
  const keys = ["pegs", "discs", "start"];
  const level = OPTIONS.setup.levels.find((l) => keys.every((key) => l[key] === config[key]));
  $("cfg-level").value = level ? level.name : "custom";
  $("cfg-pegs").value = String(config.pegs);
  fillDiscs();
  $("cfg-discs").value = String(config.discs);
  $("cfg-start").value = config.start;
  if (config.start === "random" && config.seed !== undefined) $("cfg-seed").value = config.seed;
  fillPosition(config.position);
}

/* Offer the numbers of discs allowed with the chosen pegs, keeping the choice. */
function fillDiscs() {
  const chosen = Number($("cfg-discs").value) || 1;
  const max = OPTIONS.setup.max_discs[$("cfg-pegs").value];
  fillSelect($("cfg-discs"), Array.from({ length: max }, (_, i) => [String(i + 1), String(i + 1)]));
  $("cfg-discs").value = String(Math.min(chosen, max));
}

/* One list per disc, to choose its peg. `position` has the peg of each disc,
   smallest first; by default, what was already chosen. */
function fillPosition(position = readPosition()) {
  const box = $("cfg-position");
  const pegs = Number($("cfg-pegs").value);
  box.textContent = "";
  for (let disc = 1; disc <= Number($("cfg-discs").value); disc++) {
    const label = el("label", null, `Disc ${disc}`);
    const select = el("select");
    fillSelect(select, Array.from({ length: pegs }, (_, i) => [String(i), `Peg ${i + 1}`]));
    const peg = position[disc - 1] ?? 0;
    select.value = String(peg < pegs ? peg : 0);
    select.onchange = guard("Setup", onPuzzleChange);
    label.appendChild(select);
    box.appendChild(label);
  }
}

const readPosition = () => [...$("cfg-position").children].map((label) => Number(label.children[0].value));

/* The puzzle of the form. Python checks that it is playable. */
function readConfig() {
  const preset = OPTIONS.setup.levels.find((l) => l.name === $("cfg-level").value);
  const { pegs, discs, start } = preset || {
    pegs: Number($("cfg-pegs").value),
    discs: Number($("cfg-discs").value),
    start: $("cfg-start").value,
  };
  if (start !== "random") {
    // The seed does not change the puzzle here, but a bot can still use one.
    const config = { pegs, discs, start, seed: randomSeed() };
    return start === "position" ? { ...config, position: readPosition() } : config;
  }
  if ($("cfg-seed").value === "") $("cfg-seed").value = randomSeed();
  return { pegs, discs, start, seed: Number($("cfg-seed").value) };
}

function readTimeLimit() {
  if ($("cfg-no-limit").checked) return null;
  const seconds = Number($("cfg-time").value);
  if (!(seconds >= 1)) throw new Error("the time for each move must be at least 1 second");
  return seconds * 1000;
}

function renderSetup() {
  const level = $("cfg-level").value;
  const custom = level === "custom";
  const preset = OPTIONS.setup.levels.find((l) => l.name === level);
  const start = custom ? $("cfg-start").value : preset.start;
  $("cfg-custom").classList.toggle("hidden", !custom);
  $("cfg-position").classList.toggle("hidden", start !== "position");
  $("cfg-seed-row").classList.toggle("hidden", start !== "random");
  $("cfg-human").classList.toggle("hidden", $("cfg-player").value !== "");
  $("cfg-time").disabled = $("cfg-no-limit").checked;
}

function renderSpeed() {
  const speed = SPEEDS[$("cfg-speed").value];
  $("speed-label").textContent = speed === Infinity ? "maximum" : `${speed} moves/s`;
}

/* The board follows the form, except during a game. */
function onPuzzleChange() {
  const preset = OPTIONS.setup.levels.find((l) => l.name === $("cfg-level").value);
  if (preset) showConfig(preset); // so that "custom" starts from the last level
  fillDiscs();
  fillPosition();
  renderSetup();
  if (G.phase !== "playing") newGame();
}

/* Another player or time limit keeps the puzzle, which may come from a link. */
function onPlayerChange() {
  renderSetup();
  if (G.phase === "ready") newGame(G.config);
}

/* ---------------- game lifecycle ---------------- */
/* Prepare a game: a new puzzle from the form, or exactly `config`. */
function newGame(config = readConfig()) {
  const player = $("cfg-player").value;
  const limitMs = player ? null : readTimeLimit();
  const view = window.HANOI.newGame({ ...config, player });
  openGame({ phase: "ready", config, player, limitMs, view, states: [view.state] });
}

function openGame(game) {
  stopTimer();
  Object.assign(G, {
    limitMs: null, moves: [], times: [], cursor: 0, selected: null, hint: null,
    paused: false, assisted: false, shared: false, outcome: null,
  }, game);
  $("log").textContent = "";
  G.moves.forEach((_, index) => logMove(index));
  render();
}

function stopTimer() {
  clearTimeout(G.timer);
  G.timer = null;
}

function startGame() {
  if (G.phase !== "ready") return;
  G.phase = "playing";
  if (G.player) {
    const { failure } = window.HANOI.startBot(G.player, G.config.seed);
    if (failure) return endGame(failure.result, failure.detail);
    scheduleBot();
  } else {
    G.since = now();
    tick();
  }
  render();
}

/* Add a move that Python has already accepted. */
function record(move, ms, view) {
  const follow = isLive();
  G.states.push(view.state);
  G.moves.push({ move, ms });
  G.times.push(ms);
  G.view = view;
  G.selected = null;
  G.hint = null;
  if (follow) G.cursor = G.states.length - 1;
  logMove(G.moves.length - 1);
  if (view.result) endGame(view.result);
  else render();
}

function endGame(result, detail = "") {
  stopTimer();
  G.phase = "over";
  G.selected = null;
  G.hint = null;
  G.cursor = G.states.length - 1;
  G.outcome = { result, detail, ...window.HANOI.grade(G.states[0], lastState()) };
  render();
}

/* ---------------- a person plays ---------------- */
/* The clock of one move. It shows the time left, or the time spent if no limit. */
function tick() {
  const spent = now() - G.since;
  if (G.limitMs !== null && spent > G.limitMs) return timeOut();
  renderClock();
  G.timer = setTimeout(guard("Clock", tick), CLOCK_TICK_MS);
}

function timeOut() {
  G.times.push(G.limitMs);
  endGame("move_timeout", `You had ${G.limitMs / 1000} s for each move.`);
}

function pickPeg(peg) {
  if (!canPlay() || peg >= G.view.state.pegs.length) return;
  if (G.selected === null) {
    if (!G.view.state.pegs[peg].length) return toast(`Peg ${peg + 1} is empty.`);
    G.selected = peg;
  } else if (G.selected === peg) {
    G.selected = null;
  } else {
    return humanMove([G.selected, peg]);
  }
  render();
}

const isLegal = ([from, to]) => G.view.legal.some(([a, b]) => a === from && b === to);

function humanMove(move) {
  const ms = now() - G.since;
  if (G.limitMs !== null && ms > G.limitMs) return timeOut();
  if (!isLegal(move)) return toast("Illegal move: a disc cannot rest on a smaller one.");
  const view = window.HANOI.play(lastState(), move);
  G.since = now();
  record(move, ms, view);
}

/* The clock keeps running: taking a move back does not give more time. */
function undo() {
  if (!canPlay() || !G.moves.length) return;
  G.states.pop();
  G.moves.pop();
  G.view = window.HANOI.describe(lastState());
  G.cursor = G.states.length - 1;
  G.selected = null;
  G.hint = null;
  G.assisted = true;
  $("log").firstChild.remove();
  render();
}

function hint() {
  if (!canPlay()) return;
  const asked = now();
  G.hint = window.HANOI.hint(lastState());
  G.since += now() - asked; // the time Python needs is not the player's
  G.selected = null;
  G.assisted = true;
  render();
}

function onKey(event) {
  if ($("screen-game").classList.contains("hidden")) return;
  if (event.ctrlKey || event.metaKey || event.altKey || event.repeat) return;
  const { tagName, type } = event.target;
  if (tagName === "SELECT" || (tagName === "INPUT" && type !== "range")) return;
  if (event.key === "Escape" && G.selected !== null) pickPeg(G.selected);
  else if (/^[1-4]$/.test(event.key)) pickPeg(Number(event.key) - 1);
}

/* ---------------- a bot plays ---------------- */
function scheduleBot() {
  stopTimer();
  if (G.phase !== "playing" || !G.player || G.paused) return;
  G.timer = setTimeout(guard("Bot move", botMove), 1000 / SPEEDS[$("cfg-speed").value]);
}

/* Python cannot be interrupted here, so a late answer is detected afterwards. */
function botMove() {
  const answer = window.HANOI.botMove(lastState());
  if (answer.failure) {
    G.times.push(answer.elapsed_ms);
    return endGame(answer.failure.result, answer.failure.detail);
  }
  record(answer.move, answer.elapsed_ms, answer.view);
  scheduleBot();
}

function setPaused(paused) {
  G.paused = paused;
  if (!paused) G.cursor = G.states.length - 1;
  scheduleBot();
  render();
}

function stepBot() {
  if (G.phase !== "playing" || !G.player) return;
  setPaused(true);
  G.cursor = G.states.length - 1;
  botMove();
}

/* ---------------- rendering ---------------- */
function render() {
  renderStatus();
  renderBoard();
  renderStats();
  renderControls();
  renderResult();
  renderTimeline();
}

function statusText() {
  if (G.phase === "ready") {
    return G.player
      ? `Press Start to watch ${playerText(G.player)}.`
      : "Press Start.";
  }
  if (G.shared) {
    return `Shared replay by ${playerText(G.player)}, move ${G.cursor} of ${G.moves.length}.`;
  }
  if (!isLive()) {
    return `Viewing move ${G.cursor} of ${G.moves.length}.` +
      (G.phase === "playing" ? " Go to the last one to continue." : "");
  }
  if (G.phase === "over") return "Game over.";
  if (G.player) return `${playerText(G.player)} is ${G.paused ? "paused" : "playing"}.`;
  if (G.hint) {
    const [from, to] = G.hint;
    return `Hint: move disc ${topDisc(lastState(), from)} from peg ${from + 1} to peg ${to + 1}.`;
  }
  if (G.selected === null) return "Your turn: choose the peg to take a disc from.";
  return `Disc ${topDisc(lastState(), G.selected)} taken from peg ${G.selected + 1}: choose where to put it.`;
}

function renderStatus() {
  // Written only when it changes, so a screen reader does not repeat it.
  const text = statusText();
  if ($("status").textContent !== text) $("status").textContent = text;
}

function renderBoard() {
  // The clock covers the first move, so the puzzle is hidden until it starts.
  const covered = G.phase === "ready" && !G.player && G.config.start !== "position";
  const shown = G.states[G.cursor];
  const last = G.cursor > 0 ? [G.moves[G.cursor - 1].move[1]] : [];
  const hinted = isLive() && G.hint ? G.hint : [];
  paintBoard($("board"), covered ? { ...shown, pegs: shown.pegs.map(() => []) } : shown, {
    discs: G.config.discs,
    onPick: canPlay() ? guard("Move", pickPeg) : null,
    marks: {
      selected: canPlay() && G.selected !== null ? [G.selected] : [],
      legal: canPlay() ? G.view.legal.filter(([from]) => from === G.selected).map(([, to]) => to) : [],
      hint: hinted,
      moved: last,
    },
  });
  $("btn-start").classList.toggle("hidden", G.phase !== "ready");
}

function renderStats() {
  const { cost, moves } = G.states[G.cursor];
  $("stat-cost").textContent = String(cost);
  $("stat-moves").textContent = String(moves);
  renderClock();
}

const mean = (values) => (values.length ? sum(values) / values.length : null);
const sum = (values) => values.reduce((a, b) => a + b, 0);

function renderClock() {
  const clock = $("stat-clock");
  let label = "Time per move";
  let text = fmtTime(mean(G.times));
  let urgent = false;
  if (!G.player && G.phase === "playing") {
    const spent = now() - G.since;
    const left = G.limitMs === null ? null : Math.max(0, G.limitMs - spent);
    label = left === null ? "This move" : "Time left";
    text = left === null ? `${Math.floor(spent / 1000)} s` : `${Math.ceil(left / 1000)} s`;
    urgent = left !== null && left <= 10_000;
  } else if (!G.player && G.phase === "ready") {
    label = "Time for each move";
    text = G.limitMs === null ? "no limit" : `${G.limitMs / 1000} s`;
  }
  $("stat-clock-label").textContent = label;
  clock.textContent = text;
  clock.classList.toggle("urgent", urgent);
}

function renderControls() {
  const playing = G.phase === "playing";
  $("human-controls").classList.toggle("hidden", !!G.player || G.shared);
  $("bot-controls").classList.toggle("hidden", !G.player || G.shared);
  $("btn-hint").disabled = !canPlay();
  $("btn-undo").disabled = !canPlay() || !G.moves.length;
  $("btn-pause").disabled = !playing;
  $("btn-step").disabled = !playing;
  $("btn-pause").textContent = G.paused ? "▶ Resume" : "⏸ Pause";
  $("btn-share-replay").disabled = !G.moves.length;
}

/* The optimal cost is shown only here: before the end it would be a clue. */
function renderResult() {
  const box = $("result");
  box.classList.toggle("hidden", G.phase !== "over");
  box.textContent = "";
  if (G.phase !== "over") return;
  if (!G.outcome) {
    box.appendChild(el("h3", null, "This game was not finished"));
    return;
  }
  const { result, detail, score, optimal } = G.outcome;
  box.classList.toggle("solved", result === "solved");
  box.appendChild(el("h3", null, result === "solved" ? "🏆 Solved!" : RESULT_TEXT[result]));
  if (detail) box.appendChild(el("p", "detail", detail));
  const tiles = el("div", "tiles");
  tiles.appendChild(statTile("Score", score.toFixed(1)));
  tiles.appendChild(statTile("Cost", String(lastState().cost)));
  tiles.appendChild(statTile("Optimal cost", String(optimal)));
  tiles.appendChild(statTile("Moves", String(G.moves.length)));
  tiles.appendChild(statTile("Time per move", fmtTime(mean(G.times))));
  tiles.appendChild(statTile("Total time", fmtTime(G.times.length ? sum(G.times) : null)));
  box.appendChild(tiles);
  if (G.assisted) box.appendChild(el("p", "assisted", "With help: hint or undo."));
}

function logMove(index) {
  const { move, ms } = G.moves[index];
  const [from, to] = move;
  const before = G.states[index];
  const entry = el("div", "log-entry");
  const head = el("div", "head");
  head.appendChild(el("span", null,
    `${index + 1}. disc ${topDisc(before, from)}: peg ${from + 1} → ${to + 1}`));
  head.appendChild(el("span", "muted",
    `cost ${G.states[index + 1].cost - before.cost}${ms === null ? "" : ` · ${fmtTime(ms)}`}`));
  entry.appendChild(head);
  $("log").insertBefore(entry, $("log").firstChild);
  if ($("log").children.length > MAX_LOG) $("log").lastChild.remove();
}

/* ---------------- timeline ---------------- */
function renderTimeline() {
  const last = G.states.length - 1;
  $("tl-slider").max = last;
  $("tl-slider").value = G.cursor;
  $("tl-label").textContent = `move ${G.cursor} / ${last}`;
}

function gotoCursor(index) {
  if (!G.states.length) return;
  if (G.player && G.phase === "playing" && !G.paused) setPaused(true);
  G.cursor = Math.max(0, Math.min(G.states.length - 1, index));
  G.selected = null;
  render();
}

/* ---------------- share links ---------------- */
/* A link holds the recipe of the puzzle and, for a replay, its moves: two digits
   each. It never holds costs or scores, which Python works out again. */
function shareLink(withMoves) {
  const { pegs, discs, start, seed, position } = G.config;
  const link = new URLSearchParams({ pegs, discs, start, seed });
  if (position) link.set("position", position.join(""));
  if (withMoves) {
    if (G.moves.length > OPTIONS.setup.max_replay_moves) return toast("This game is too long to share.");
    if (G.player) link.set("player", G.player);
    if (G.assisted) link.set("assisted", "1");
    link.set("moves", G.moves.map(({ move }) => move.join("")).join(""));
  }
  history.replaceState(null, "", `#${link}`);
  const manual = () => toast("Copy the link from the address bar.");
  if (!navigator.clipboard) return manual();
  navigator.clipboard.writeText(location.href).then(() => toast("Link copied."), manual);
}

/* Open what the address says. Anybody can write a link, so Python validates every
   value and plays every move again. Returns whether there was a valid link. */
function loadFromHash() {
  const link = new URLSearchParams(location.hash.slice(1));
  if (!link.has("pegs")) return false;
  const whole = (key) => (/^\d{1,15}$/.test(link.get(key)) ? Number(link.get(key)) : null);
  const config = {
    pegs: whole("pegs"), discs: whole("discs"), seed: whole("seed"),
    start: link.get("start"),
  };
  if (link.has("position")) config.position = [...link.get("position")].map(Number);
  try {
    if (link.has("moves")) openReplay(config, link.get("player") || "", link);
    else newGame(config);
  } catch (err) {
    toast(`This link is not valid: ${err.message}`);
    return false;
  }
  showConfig(config);
  renderSetup();
  showScreen("game");
  return true;
}

function openReplay(config, player, link) {
  const { moves, states, view } = window.HANOI.replay({ ...config, player }, link.get("moves"));
  const outcome = view.result
    ? { result: view.result, detail: "", ...window.HANOI.grade(states[0], view.state) }
    : null;
  openGame({
    phase: "over", shared: true, config, player, view, states, outcome,
    moves: moves.map((move) => ({ move, ms: null })),
    assisted: link.has("assisted"),
  });
}

/* ---------------- wiring ---------------- */
function setupPlay() {
  $("btn-new").onclick = guard("New game", () => {
    newGame();
    history.replaceState(null, "", location.pathname + location.search);
  });
  $("btn-seed").onclick = guard("Seed", () => {
    $("cfg-seed").value = randomSeed();
    onPuzzleChange();
  });
  $("btn-start").onclick = guard("Start", startGame);
  $("btn-undo").onclick = guard("Undo", undo);
  $("btn-hint").onclick = guard("Hint", hint);
  $("btn-pause").onclick = guard("Pause", () => setPaused(!G.paused));
  $("btn-step").onclick = guard("Step", stepBot);
  $("cfg-speed").oninput = guard("Speed", () => { renderSpeed(); scheduleBot(); });
  $("btn-share-puzzle").onclick = guard("Share", () => shareLink(false));
  $("btn-share-replay").onclick = guard("Share", () => shareLink(true));

  $("tl-first").onclick = guard("Timeline", () => gotoCursor(0));
  $("tl-prev").onclick = guard("Timeline", () => gotoCursor(G.cursor - 1));
  $("tl-next").onclick = guard("Timeline", () => gotoCursor(G.cursor + 1));
  $("tl-last").onclick = guard("Timeline", () => gotoCursor(G.states.length - 1));
  $("tl-slider").oninput = guard("Timeline", (e) => gotoCursor(Number(e.target.value)));

  $("cfg-level").onchange = guard("Setup", () => {
    if ($("cfg-level").value === "custom") $("cfg-start").value = "random";
    onPuzzleChange();
  });
  for (const id of ["cfg-pegs", "cfg-discs", "cfg-start", "cfg-seed"]) {
    $(id).onchange = guard("Setup", onPuzzleChange);
  }
  for (const id of ["cfg-player", "cfg-time", "cfg-no-limit"]) {
    $(id).onchange = guard("Setup", onPlayerChange);
  }
  document.addEventListener("keydown", guard("Key", onKey));
}
