// Hanoi Arena — the Scoreboard screen
//
// Draws leaderboard.json, exactly as written by hanoiarena.evaluation: the
// ranking, the charts that compare players, and the results of each one.
//
// Loaded as a plain script (not an ES module): the whole app shares one global
// namespace by design, and plain scripts keep working without a bundler.
"use strict";

const fmtScore = (score) => (score === null ? "—" : score.toFixed(2));

/* Players drawn in the charts when the page opens: the best ones. */
const RADAR_DEFAULT = 5;
/* The fastest times the charts tell apart, in milliseconds. */
const FASTEST_MOVE_MS = 0.001;
const FASTEST_GAME_MS = 0.01;

/* The results on screen, the column that orders the ranking, and the players in
   the charts. */
const SB = { data: null, sort: "score", shown: new Set() };

const SORTS = {
  score: (a, b) => a.rank - b.rank,
  time: (a, b) => (a.avg_move_ms ?? Infinity) - (b.avg_move_ms ?? Infinity) || a.rank - b.rank,
};

/* "Not evaluated yet" is normal in a new repository; anything else is an error
   and says what happened. */
async function loadScoreboard() {
  showMessage("Loading…");
  try {
    const resp = await fetch("leaderboard.json", { cache: "no-store" });
    if (resp.status === 404) {
      showMessage("There are no results yet.");
      return;
    }
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
    renderScoreboard(await resp.json());
  } catch (err) {
    console.error("Scoreboard failed", err);
    showMessage(`Could not show the leaderboard: ${err.message}`, true);
  }
}

/* Show a message instead of the results. */
function showMessage(text, isError = false) {
  $("sb-content").classList.add("hidden");
  $("sb-message").textContent = text;
  $("sb-message").classList.toggle("error", isError);
  $("sb-message").classList.remove("hidden");
}

function renderScoreboard(data) {
  SB.data = data;
  SB.shown = new Set(data.standings.slice(0, RADAR_DEFAULT).map((row) => row.player));
  renderRanking();
  renderFilter();
  renderRadars();
  renderPlayers();
  $("sb-date").textContent = `Updated ${data.generated_at.slice(0, 10).split("-").reverse().join("/")}`;
  $("sb-message").classList.add("hidden");
  $("sb-content").classList.remove("hidden");
}

/* ---------------- tables ---------------- */
const playerOf = (name) => SB.data.players.find((p) => p.name === name);

function playerLabel(name) {
  const label = el("span", "p-label");
  label.appendChild(el("span", "p-icon", playerOf(name)?.icon || "🤖"));
  label.appendChild(el("span", "p-name", name));
  return label;
}

/* Build a table. A cell is a text or an element; the first `left` columns are
   aligned to the left. */
function table(headers, rows, left = 1) {
  const cell = (tag, content, index) => {
    const node = el(tag, index < left ? null : "num");
    if (typeof content === "string") node.textContent = content;
    else node.appendChild(content);
    return node;
  };
  const line = (tag, cells) => {
    const tr = el("tr");
    cells.forEach((content, index) => tr.appendChild(cell(tag, content, index)));
    return tr;
  };
  const t = el("table", "sb-table");
  const head = el("thead");
  const body = el("tbody");
  head.appendChild(line("th", headers));
  for (const cells of rows) body.appendChild(line("td", cells));
  t.appendChild(head);
  t.appendChild(body);
  return t;
}

function sortButton(key, text) {
  const button = el("button", "sort", `${text}${SB.sort === key ? " ▾" : ""}`);
  button.type = "button";
  button.title = `Sort by ${text.toLowerCase()}`;
  button.setAttribute("aria-pressed", String(SB.sort === key));
  button.onclick = guard("Sort", () => { SB.sort = key; renderRanking(); });
  return button;
}

const resultOf = (player, level) =>
  SB.data.level_results.find((row) => row.player === player && row.level === level.name);

/* The rank always comes from the score, whatever the order of the rows. */
function renderRanking() {
  const { levels, standings } = SB.data;
  const rows = [...standings].sort(SORTS[SB.sort]).map((row) => [
    String(row.rank),
    playerLabel(row.player),
    ...levels.map((level) => fmtScore(resultOf(row.player, level).score.mean)),
    el("strong", null, fmtScore(row.score)),
    fmtTime(row.avg_move_ms),
  ]);
  const headers = [
    "#", "Player", ...levels.map((level) => level.name),
    sortButton("score", "Total score"), sortButton("time", "Time per move"),
  ];
  $("sb-ranking").textContent = "";
  $("sb-ranking").appendChild(table(headers, rows, 2));
}

/* ---------------- radar charts ---------------- */
/* A colour belongs to a player, whoever else is in the charts. The golden angle
   keeps players that are close in the ranking far apart in colour. */
const colorOf = (name) =>
  `hsl(${Math.round(170 + 137.5 * SB.data.standings.findIndex((row) => row.player === name)) % 360} 70% 50%)`;

/* The time limit of a whole game, in milliseconds. */
const gameLimit = () => SB.data.config.total_time_ms ?? 30_000;

/* Mean time of a whole game: its moves by the time of each one. A game that was
   not solved counts as the time limit, so that failing early is never fast. */
function totalTime(player, level) {
  const games = SB.data.games.filter((game) => game.player === player && game.level === level.name);
  return mean(games.map((game) =>
    (game.result === "solved" ? game.moves * game.avg_move_ms : gameLimit())));
}

/* Where a time goes, from 0 (centre, `slowest`) to 1 (`fastest`). Times go from
   microseconds to seconds, so the scale is logarithmic. */
const timeRadius = (ms, fastest, slowest) =>
  Math.min(1, Math.max(0, Math.log(slowest / Math.max(ms, fastest)) / Math.log(slowest / fastest)));

/* The three charts. Each has one axis per level, and further out is better. */
const RADARS = [
  {
    title: "Score",
    value: (player, level) => resultOf(player, level).score.mean,
    radius: (score) => score / 100,
    format: fmtScore,
  },
  {
    title: "Time per move",
    value: (player, level) => resultOf(player, level).move_ms.mean,
    radius: (ms) => timeRadius(ms, FASTEST_MOVE_MS, SB.data.config.move_time_ms ?? 1000),
    format: fmtTime,
  },
  {
    title: "Total time",
    value: totalTime,
    radius: (ms) => timeRadius(ms, FASTEST_GAME_MS, gameLimit()),
    format: fmtTime,
  },
];

function svg(tag, attributes, text) {
  const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [name, value] of Object.entries(attributes)) node.setAttribute(name, value);
  if (text) node.textContent = text;
  return node;
}

function renderRadars() {
  const players = SB.data.standings.map((row) => row.player).filter((name) => SB.shown.has(name));
  const box = $("sb-radars");
  box.textContent = "";
  for (const radar of RADARS) {
    const figure = el("figure", "radar-box");
    figure.appendChild(el("figcaption", null, radar.title));
    figure.appendChild(radarChart(radar, players));
    box.appendChild(figure);
  }
}

function radarChart({ title, value, radius, format }, players) {
  const { levels } = SB.data;
  const [size, center, top] = [90, 150, 115];
  const point = (index, r) => {
    const angle = (2 * Math.PI * index) / levels.length - Math.PI / 2;
    return [center + Math.cos(angle) * size * r, top + Math.sin(angle) * size * r];
  };
  const polygon = (radii) =>
    radii.map((r, index) => point(index, r).map((n) => n.toFixed(1)).join(",")).join(" ");
  const labels = levels.map((_, index) => point(index, 1.15));

  const chart = svg("svg", {
    viewBox: `0 0 ${2 * center} ${Math.ceil(Math.max(...labels.map(([, y]) => y))) + 12}`,
    class: "radar", role: "img",
    "aria-label": `${title} on each level of ${players.join(", ") || "nobody"}`,
  });
  for (const ring of [0.25, 0.5, 0.75, 1]) {
    chart.appendChild(svg("polygon", { class: "radar-grid", points: polygon(levels.map(() => ring)) }));
  }
  levels.forEach((level, index) => {
    const [x, y] = point(index, 1);
    chart.appendChild(svg("line", { class: "radar-grid", x1: center, y1: top, x2: x, y2: y }));
    const [tx, ty] = labels[index];
    const anchor = Math.abs(tx - center) < 5 ? "middle" : tx > center ? "start" : "end";
    chart.appendChild(svg("text", { class: "radar-axis", x: tx, y: ty, "text-anchor": anchor }, level.name));
  });
  for (const name of players) {
    const values = levels.map((level) => value(name, level));
    const shape = svg("polygon", {
      class: "radar-shape", style: `stroke:${colorOf(name)};fill:${colorOf(name)}`,
      points: polygon(values.map((v) => (v === null ? 0 : radius(v)))),
    });
    const lines = levels.map((level, index) => `${level.name}: ${format(values[index])}`);
    shape.appendChild(svg("title", {}, [name, ...lines].join("\n")));
    chart.appendChild(shape);
  }
  return chart;
}

/* The legend. Its boxes add and remove a player in the three charts at once. */
function renderFilter() {
  const box = $("sb-filter");
  box.textContent = "";
  for (const { player } of SB.data.standings) {
    const label = el("label");
    const check = el("input");
    check.type = "checkbox";
    check.checked = SB.shown.has(player);
    check.onchange = guard("Compare", () => {
      if (check.checked) SB.shown.add(player);
      else SB.shown.delete(player);
      renderRadars();
    });
    const swatch = el("span", "swatch");
    swatch.style.setProperty("background", colorOf(player));
    label.appendChild(check);
    label.appendChild(swatch);
    label.appendChild(playerLabel(player));
    box.appendChild(label);
  }
}

/* ---------------- players ---------------- */
function renderPlayers() {
  const box = $("sb-players");
  box.textContent = "";
  for (const { player: name } of SB.data.standings) {
    const card = el("details", "sb-player");
    const summary = el("summary");
    summary.appendChild(playerLabel(name));
    card.appendChild(summary);
    const player = playerOf(name);
    if (player) {
      card.appendChild(el("p", null, player.description));
      card.appendChild(el("p", "muted small", `By ${player.authors.join(", ")}`));
    }
    card.appendChild(wrapped(statsTable(name)));
    for (const level of SB.data.levels) card.appendChild(gamesOf(name, level));
    box.appendChild(card);
  }
}

function wrapped(node) {
  const wrap = el("div", "table-wrap");
  wrap.appendChild(node);
  return wrap;
}

function statsTable(name) {
  const rows = SB.data.levels.flatMap((level) => {
    const { score, move_ms } = resultOf(name, level);
    const row = (label, stats, format) =>
      [level.name, label, ...["mean", "std", "max", "min"].map((key) => format(stats[key]))];
    return [row("Score", score, fmtScore), row("Time per move", move_ms, fmtTime)];
  });
  return table(["Level", "", "Mean", "Std", "Max", "Min"], rows, 2);
}

/* Every game with its seed. With a random start, the seed opens that puzzle. */
function gamesOf(name, level) {
  const games = SB.data.games.filter((game) => game.player === name && game.level === level.name);
  const details = el("details", "sb-games");
  details.appendChild(el("summary", null, `Games: ${level.name} (${games.length})`));
  details.appendChild(wrapped(table(
    ["Seed", "Result", "Score", "Cost", "Optimal", "Moves", "Time per move"],
    games.map((game) => {
      const result = el("span", null, RESULT_TEXT[game.result] || game.result);
      if (game.detail) result.appendChild(el("span", "muted small game-detail", game.detail));
      return [
        seedCell(game, level), result, fmtScore(game.score), String(game.cost),
        String(game.optimal ?? "—"), String(game.moves), fmtTime(game.avg_move_ms),
      ];
    }),
    2,
  )));
  return details;
}

function seedCell({ seed }, { pegs, discs, start }) {
  if (start !== "random") return String(seed);
  const link = el("a", null, String(seed));
  const hash = `#${new URLSearchParams({ pegs, discs, start, seed })}`;
  link.href = hash;
  link.title = "Play this puzzle";
  // The browser says nothing when the address does not change.
  link.onclick = guard("Open puzzle", () => { if (location.hash === hash) loadFromHash(); });
  return link;
}
