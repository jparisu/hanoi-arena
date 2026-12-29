// The web app, driven as a person does. Run it with `pytest tests/test_web_boot.py`,
// which answers the calls to Python; see harness.js.
//
// Every scenario opens its own page. A scenario that throws counts as a failure
// and the others still run.
"use strict";

const { openPage, check, failed } = require("./harness.js");

const TWO_DISCS = "#pegs=3&discs=2&start=classic&seed=1";
/* The last position of the speed control. */
const FASTEST = "6";
const moveBy = (page, from, to) => { page.click(page.peg(from)); page.click(page.peg(to)); };
const state = (page) => page.eval("G.states[G.cursor].pegs.map((p) => [...p])");
const phase = (page) => page.eval("G.phase");
/* The best solution of that puzzle. */
const SOLVE_2 = [[0, 1], [0, 2], [1, 2]];
const playPage = async (options) => {
  const page = await openPage(options);
  page.click(page.document.querySelectorAll("[data-nav]").find((n) => n.dataset.nav === "game"));
  return page;
};
const chooseBot = (page, name) => { page.choose("cfg-player", name); page.click("btn-start"); };
/* Every element that a text from outside could have injected. */
const injected = (page) => page.document.querySelectorAll("body")[0].all((n) => ["IMG", "SCRIPT"].includes(n.tagName));

const scenarios = {
  "boot: the page starts and nothing is missing": async () => {
    const page = await openPage();
    check("no fatal error", page.$("fatal").classList.contains("hidden"), page.text("fatal"));
    check("the loading screen is gone", !page.$("boot").visible);
    check("the menu is shown", page.$("screen-menu").visible);
    check("every id that is looked up exists", page.document.missing.size === 0, [...page.document.missing].join());
    check("three levels and custom", page.$("cfg-level").children.map((o) => o.value).join() === "easy,medium,hard,custom");
    for (const button of page.document.querySelectorAll("button")) {
      const wired = button.onclick || button.listeners.click || button.classList.contains("peg");
      if (!wired) check(`${button.id || button.textContent} does something`, false);
    }
    for (const name of ["game", "scoreboard", "about", "menu"]) {
      page.click(page.document.querySelectorAll("[data-nav]").find((n) => n.dataset.nav === name && n.visible));
      check(`${name} opens alone`, page.document.querySelectorAll(".screen").filter((n) => n.visible).map((n) => n.id).join() === `screen-${name}`);
      await page.settle();
    }
  },

  "a person solves a game by clicking": async () => {
    const page = await playPage();
    page.choose("cfg-level", "custom");
    page.choose("cfg-start", "classic");
    page.choose("cfg-discs", "2");
    check("discs are hidden before Start", page.document.querySelectorAll(".disc").length === 0);
    check("the clock has not started", page.text("stat-clock") === "60 s");
    page.advance(600_000);
    check("waiting before Start costs nothing", phase(page) === "ready");
    page.click("btn-start");
    check("discs appear", page.document.querySelectorAll(".disc").length === 2);
    check("pegs are labelled", page.peg(0).attributes["aria-label"] === "Peg 1: discs 2, 1 from bottom to top");
    check("the goal is labelled", page.peg(2).attributes["aria-label"] === "Peg 3, the goal: empty");

    page.click(page.peg(0));
    check("the picked peg is marked", page.peg(0).classList.contains("selected") && page.peg(0).attributes["aria-pressed"] === "true");
    check("legal pegs are marked", [1, 2].every((i) => page.peg(i).classList.contains("legal")));
    page.advance(3000);
    page.click(page.peg(1));
    check("the disc moved", JSON.stringify(state(page)) === "[[2],[1],[]]");
    check("cost and moves are shown", page.text("stat-cost") === "1" && page.text("stat-moves") === "1");
    page.advance(1000);
    moveBy(page, 0, 2);
    check("the optimal cost is not shown during the game", !page.$("result").visible && page.text("result") === "" && !page.calls.includes("grade"));
    page.advance(2000);
    moveBy(page, 1, 2);
    const result = page.text("result");
    check("solved", phase(page) === "over" && /Solved/.test(result), result);
    check("score 100", /100\.0Score/.test(result), result);
    check("optimal cost at the end", /4Optimal cost/.test(result), result);
    check("average time", /2\.0 sTime per move/.test(result), result);
    check("total time", /6\.0 sTotal time/.test(result), result);
    check("not assisted", !/With help/.test(result));
    check("the log has every move", page.$("log").children.length === 3);
    page.click(page.peg(2));
    check("a finished game cannot continue", !page.peg(2).classList.contains("selected"));
    page.click("btn-new");
    check("New game starts again", phase(page) === "ready" && page.$("log").children.length === 0);
  },

  "a wasteful solution scores less": async () => {
    const page = await playPage({ hash: "#pegs=3&discs=1&start=classic&seed=1" });
    page.click("btn-start");
    moveBy(page, 0, 1);
    moveBy(page, 1, 2);
    check("half the score", /50\.0Score/.test(page.text("result")), page.text("result"));
  },

  "illegal moves are refused and the game goes on": async () => {
    const page = await playPage({ hash: TWO_DISCS });
    page.click("btn-start");
    moveBy(page, 0, 1);
    moveBy(page, 0, 1);
    check("a message says why", /smaller/.test(page.text("toast")), page.text("toast"));
    check("nothing moved", JSON.stringify(state(page)) === "[[2],[1],[]]" && page.text("stat-cost") === "1");
    check("the game goes on", phase(page) === "playing");
    page.click(page.peg(2));
    check("the disc can go to another peg", JSON.stringify(state(page)) === "[[],[1],[2]]");
    page.click(page.peg(0));
    check("an empty peg cannot be picked", /empty/.test(page.text("toast")) && page.eval("G.selected") === null);
  },

  "keys play too": async () => {
    const page = await playPage({ hash: TWO_DISCS });
    page.key("1");
    check("not before Start", page.eval("G.selected") === null);
    page.click("btn-start");
    page.key("1", page.$("cfg-time"));
    check("digits typed in a field are not moves", page.eval("G.selected") === null);
    page.key("4");
    check("peg 4 does not exist here", page.eval("G.selected") === null);
    page.key("1");
    page.key("4");
    check("and it is not a move", page.eval("G.selected") === 0 && page.eval("G.moves.length") === 0);
    page.key("Escape");
    check("Escape cancels", page.eval("G.selected") === null);
    for (const [from, to] of SOLVE_2) { page.key(String(from + 1)); page.key(String(to + 1)); }
    check("solved with the keyboard", page.eval("G.outcome.result") === "solved");
  },

  "the clock ends the game": async () => {
    const page = await playPage();
    page.choose("cfg-time", "10");
    page.click("btn-start");
    page.advance(9000);
    check("time left is shown", page.text("stat-clock") === "1 s", page.text("stat-clock"));
    moveBy(page, 0, 1);
    check("every move has its own time", page.text("stat-clock") === "10 s");
    page.advance(9900);
    check("still playing", phase(page) === "playing");
    page.advance(400);
    check("time out", phase(page) === "over" && /Too slow on a move/.test(page.text("result")), page.text("result"));
    check("score 0", /0\.0Score/.test(page.text("result")));
    check("the board is locked", page.peg(0).classList.contains("locked"));
    page.advance(60_000);
    check("the clock is stopped", page.eval("G.times.length") === 2);
  },

  "the first move is timed, and the limit can be removed": async () => {
    const page = await playPage();
    page.choose("cfg-time", "0");
    check("a limit of 0 is refused", /at least 1/.test(page.text("toast")), page.text("toast"));
    page.choose("cfg-time", "5");
    page.click("btn-start");
    page.advance(5300);
    check("the first move can time out", phase(page) === "over");
    page.choose("cfg-no-limit", true);
    page.click("btn-new");
    page.click("btn-start");
    page.advance(3_600_000);
    check("no limit", phase(page) === "playing" && page.text("stat-clock") === "3600 s", page.text("stat-clock"));
  },

  "hints and undo mark the game as assisted": async () => {
    const page = await playPage({ hash: TWO_DISCS });
    page.click("btn-start");
    check("nothing to undo yet", page.$("btn-undo").disabled);
    page.click("btn-hint");
    check("the hint is a best move", /disc 1 from peg 1 to peg 2/.test(page.text("status")), page.text("status"));
    check("the hint is marked", [0, 1].every((i) => page.peg(i).classList.contains("hint")));
    for (const [from, to] of SOLVE_2) moveBy(page, from, to);
    check("assisted by a hint", /With help/.test(page.text("result")));

    page.click("btn-new");
    page.click("btn-start");
    page.advance(20_000);
    moveBy(page, 0, 2);
    page.advance(30_000);
    page.click("btn-undo");
    check("undo gives the cost back", page.text("stat-cost") === "0" && JSON.stringify(state(page)) === "[[2,1],[],[]]");
    check("undo removes the log entry", page.$("log").children.length === 0);
    check("undo does not reset the clock", page.text("stat-clock") === "30 s", page.text("stat-clock"));
    for (const [from, to] of SOLVE_2) moveBy(page, from, to);
    check("assisted by an undo", /With help/.test(page.text("result")));
    check("the time of the move taken back counts", /50\.0 sTotal time/.test(page.text("result")), page.text("result"));
  },

  "a bot plays alone, with pause, step and speed": async () => {
    const page = await playPage();
    page.choose("cfg-player", "recursive");
    check("a bot has no clock to set", !page.$("cfg-time").visible);
    page.click("btn-start");
    check("a person cannot move for the bot", page.peg(0).classList.contains("locked"));
    page.advance(1100);
    check("two moves per second", page.eval("G.moves.length") === 2, page.eval("G.moves.length"));
    page.slide("cfg-speed", "0");
    check("the speed is shown", page.text("speed-label") === "0.5 moves/s", page.text("speed-label"));
    page.advance(1900);
    check("slower", page.eval("G.moves.length") === 2);
    page.advance(200);
    check("but it goes on", page.eval("G.moves.length") === 3);
    page.click("btn-pause");
    page.advance(5000);
    check("paused", page.eval("G.moves.length") === 3 && /paused/.test(page.text("status")));
    page.click("btn-step");
    page.advance(5000);
    check("one step", page.eval("G.moves.length") === 4);
    page.click("btn-pause");
    page.slide("cfg-speed", FASTEST);
    page.advance(10);
    check("solved perfectly", page.eval("G.outcome.result") === "solved" && page.eval("G.outcome.score") === 100);
    check("its time is shown", /ms/.test(page.text("stat-clock")));
  },

  "looking back pauses the bot": async () => {
    const page = await playPage();
    chooseBot(page, "recursive");
    page.advance(1600);
    page.click("tl-first");
    page.advance(5000);
    check("first position shown", JSON.stringify(state(page)) === "[[4,3,2,1],[],[]]" && page.eval("G.moves.length") === 3);
    page.click("tl-next");
    check("next position", page.text("tl-label") === "move 1 / 3");
    page.$("tl-slider").value = "2";
    page.$("tl-slider").dispatch("input");
    check("the slider moves", page.text("tl-label") === "move 2 / 3");
    page.click("btn-pause");
    check("resume goes back to the game", page.text("tl-label") === "move 3 / 3");
    page.advance(600);
    check("and continues it", page.eval("G.moves.length") === 4);
  },

  "every failure of a bot ends the game with a reason": async () => {
    const page = await playPage();
    const expected = {
      crash: ["Crashed", "kaboom"],
      cheat: ["Illegal move", "(0, 9)"],
      slow: ["Too slow on a move", "limit"],
      nostart: ["Crashed at the start", "no engine"],
    };
    for (const [name, [title, detail]] of Object.entries(expected)) {
      page.choose("cfg-player", name);
      page.click("btn-new");
      page.click("btn-start");
      page.slide("cfg-speed", FASTEST);
      page.advance(100);
      const result = page.text("result");
      check(`${name}: ${title}`, phase(page) === "over" && result.startsWith(title) && result.includes(detail), result);
      check(`${name}: score 0`, page.eval("G.outcome.score") === 0);
    }
    check("without an error in the page", page.errors.length === 0, page.errors.join());
  },

  "a bot that never ends can be stopped": async () => {
    const page = await playPage();
    chooseBot(page, "circles");
    page.slide("cfg-speed", "5");
    page.advance(16_010);
    check("it goes on", phase(page) === "playing" && page.eval("G.moves.length") === 320, page.eval("G.moves.length"));
    check("the log keeps the last moves", page.$("log").children.length === 300);
    page.click("btn-pause");
    page.click("btn-new");
    check("New game stops it", phase(page) === "ready");
  },

  "the seed chooses the puzzle": async () => {
    const page = await playPage();
    const puzzle = () => page.eval("JSON.stringify(G.states[0].pegs)");
    check("easy has no seed", !page.$("cfg-seed").visible);
    page.choose("cfg-level", "medium");
    check("nor medium", !page.$("cfg-seed").visible);
    page.choose("cfg-level", "hard");
    check("hard has one", page.$("cfg-seed").visible && page.$("cfg-seed").value !== "");
    page.choose("cfg-seed", "7");
    const seven = puzzle();
    page.choose("cfg-seed", "8");
    check("another seed, another puzzle", puzzle() !== seven);
    page.choose("cfg-seed", "7");
    page.click("btn-new");
    check("the same seed, the same puzzle", puzzle() === seven && page.eval("G.config.seed") === 7);
    page.click("btn-seed");
    check("the dice change it", page.eval("G.config.seed") === Number(page.$("cfg-seed").value));
    page.choose("cfg-seed", "");
    check("it is never empty", page.$("cfg-seed").value !== "" && phase(page) === "ready");
    page.choose("cfg-seed", "1.5");
    check("a bad seed is refused", /whole number/.test(page.text("toast")), page.text("toast"));
    page.choose("cfg-seed", "7");
    page.choose("cfg-level", "custom");
    check("custom has one too", page.$("cfg-seed").visible && page.eval("G.config.start") === "random");
    check("custom starts from the last level", puzzle() === seven);
  },

  "a person chooses the first position": async () => {
    const page = await playPage();
    page.choose("cfg-level", "custom");
    page.choose("cfg-start", "position");
    const place = (disc, peg) => {
      const select = page.$("cfg-position").children[disc - 1].children[0];
      select.value = String(peg);
      select.dispatch("change");
    };
    check("one choice per disc", page.$("cfg-position").visible && page.$("cfg-position").children.length === 4);
    check("no seed", !page.$("cfg-seed").visible);
    place(1, 2);
    place(4, 1);
    check("the board follows", JSON.stringify(state(page)) === "[[3,2],[4],[1]]");
    check("and shows the discs before Start", page.document.querySelectorAll(".disc").length === 4);
    page.choose("cfg-discs", "2");
    check("fewer discs keep their pegs", JSON.stringify(state(page)) === "[[2],[],[1]]");
    page.choose("cfg-pegs", "4");
    check("four pegs", page.$("cfg-position").children[0].children[0].children.length === 4);
    page.choose("cfg-pegs", "3");

    page.click("btn-share-puzzle");
    await page.settle();
    const friend = await openPage({ hash: page.copied.slice(page.copied.indexOf("#")) });
    check("the link keeps it", JSON.stringify(state(friend)) === "[[2],[],[1]]" && friend.$("cfg-start").value === "position", friend.text("toast"));

    page.click("btn-start");
    moveBy(page, 2, 1);
    moveBy(page, 0, 2);
    moveBy(page, 1, 2);
    check("it can be solved", page.eval("G.outcome.score") === 100);
    place(2, 2);
    check("a solved position is refused", /already/.test(page.text("toast")), page.text("toast"));
  },

  "a puzzle and a replay survive a round trip": async () => {
    const page = await playPage();
    page.choose("cfg-level", "hard");
    page.click("btn-share-puzzle");
    await page.settle();
    const puzzle = page.eval("JSON.stringify(G.states[0].pegs)");
    const friend = await openPage({ hash: page.copied.slice(page.copied.indexOf("#")) });
    check("the link opens the game", friend.$("screen-game").visible && phase(friend) === "ready");
    check("same puzzle", friend.eval("JSON.stringify(G.states[0].pegs)") === puzzle);
    check("the form shows its level", friend.$("cfg-level").value === "hard");
    check("a person can play it", friend.eval("G.player") === "" && friend.text("stat-moves") === "0");
    friend.choose("cfg-time", "30");
    friend.choose("cfg-player", "random");
    check("another player or time keeps the puzzle", friend.eval("JSON.stringify(G.states[0].pegs)") === puzzle);
    friend.choose("cfg-level", "easy");
    check("another level changes it", friend.eval("G.config.discs") === 4);

    chooseBot(page, "recursive");
    page.slide("cfg-speed", FASTEST);
    page.advance(1000);
    page.click("btn-share-replay");
    await page.settle();
    const watcher = await openPage({ hash: page.copied.slice(page.copied.indexOf("#")) });
    check("same moves", watcher.eval("JSON.stringify(G.states)") === page.eval("JSON.stringify(G.states)"));
    check("same score", watcher.eval("G.outcome.score") === page.eval("G.outcome.score"));
    check("it says who played", /Shared replay by .* recursive, move 0 of/.test(watcher.text("status")), watcher.text("status"));
    watcher.click("tl-first");
    watcher.click("tl-next");
    check("it can be replayed", /^move 1 /.test(watcher.text("tl-label")));
    watcher.click("btn-new");
    check("and its puzzle played", phase(watcher) === "ready" && watcher.eval("JSON.stringify(G.states[0].pegs)") === puzzle);
  },

  "an unfinished or assisted replay says so": async () => {
    const page = await openPage({ hash: `${TWO_DISCS}&assisted=1&moves=0102` });
    check("unfinished", /not finished/.test(page.text("result")), page.text("result"));
    check("the optimal cost stays secret", !page.calls.includes("grade"));
    page.location.hash = `${TWO_DISCS}&assisted=1&moves=010212`;
    page.emit("hashchange");
    check("a link pasted in an open page works", /Solved/.test(page.text("result")));
    check("assisted", /With help/.test(page.text("result")));
  },

  "sharing works without a clipboard": async () => {
    const page = await playPage({ clipboard: false });
    page.click("btn-share-puzzle");
    check("the address has the link", page.location.hash.startsWith("#pegs=3"));
    check("a message says where it is", /address bar/.test(page.text("toast")));
  },

  "a malicious or broken link is refused": async () => {
    const attack = encodeURIComponent("<img src=y onerror=alert(2)>");
    const good = { pegs: "3", discs: "2", start: "classic", seed: "1" };
    const bad = [
      { pegs: attack }, { discs: "99" }, { discs: "-1" }, { pegs: "5" }, { start: "position" },
      { start: "position", position: attack }, { start: "position", position: "05" }, { start: "position", position: "22" },
      { start: attack }, { seed: attack }, { seed: "" }, { player: attack, moves: "01" },
      { moves: attack }, { moves: "011" }, { moves: "0101" }, { moves: "01021202" }, { moves: "03" },
    ];
    for (const change of bad) {
      const hash = "#" + Object.entries({ ...good, ...change }).map(([k, v]) => `${k}=${v}`).join("&");
      const page = await openPage({ hash });
      const label = JSON.stringify(change).slice(0, 60);
      check(`refused ${label}`, /not valid/.test(page.text("toast")), page.text("toast"));
      check(`page alive ${label}`, page.$("screen-menu").visible && phase(page) === "ready" && !page.errors.length, page.errors.join());
      check(`nothing injected ${label}`, injected(page).length === 0);
    }
  },

  "a hostile bot name is only text": async () => {
    const name = "<img src=x onerror=alert(1)>";
    const page = await playPage();
    chooseBot(page, name);
    page.slide("cfg-speed", FASTEST);
    page.advance(10);
    check("its name is shown as written", page.text("status").includes(name) || page.text("cfg-player").includes(name));
    check("nothing injected", injected(page).length === 0);
  },

  "the scoreboard draws a real leaderboard": async () => {
    const page = await openPage({ leaderboard: LEADERBOARD });
    const open = async () => {
      page.click(page.document.querySelectorAll("[data-nav]").find((n) => n.dataset.nav === "scoreboard"));
      await page.settle();
    };
    const column = (index) => page.$("sb-ranking").querySelectorAll("tr").slice(1).map((tr) => tr.children[index].textContent);
    await open();
    check("results shown", page.$("sb-content").visible && !page.$("sb-message").visible, page.text("sb-message"));
    const names = LEADERBOARD.standings.map((row) => row.player);
    check("one row per player, by rank", names.every((name, i) => column(1)[i].endsWith(name)), column(1).join());
    check("ranks", column(0).join() === LEADERBOARD.standings.map((row) => row.rank).join());
    const best = LEADERBOARD.standings[0];
    const headers = page.$("sb-ranking").querySelectorAll("th").map((th) => th.textContent).join();
    check("one column per level", headers === "#,Player,easy,medium,hard,Total score ▾,Time per move", headers);
    check("total score", column(5)[0] === best.score.toFixed(2));
    const levelMeans = [2, 3, 4].map((index) => Number(column(index)[0]));
    check("it is the average of the levels", Math.abs((levelMeans[0] + levelMeans[1] + levelMeans[2]) / 3 - best.score) < 0.01);
    const crash = names.indexOf("crash");
    check("a bot that never answered has no time", column(6)[crash] === "—", column(6).join());

    page.click(page.$("sb-ranking").querySelectorAll(".sort")[1]);
    const byTime = LEADERBOARD.standings.filter((r) => r.avg_move_ms).sort((a, b) => a.avg_move_ms - b.avg_move_ms || a.rank - b.rank);
    check("sorted by time, unknown last", column(1)[0].endsWith(byTime[0].player) && column(1).at(-1).endsWith("crash"), column(1).join());
    check("the rank does not change", column(0)[0] === String(byTime[0].rank));

    const charts = () => page.$("sb-radars").children;
    const shapes = (chart) => chart.querySelectorAll(".radar-shape");
    const titles = charts().map((chart) => chart.querySelectorAll("figcaption")[0].textContent).join();
    check("three charts", titles === "Score,Time per move,Total time", titles);
    for (const chart of charts()) {
      const axes = chart.querySelectorAll(".radar-axis").map((n) => n.textContent).join();
      check("one axis per level", axes === "easy,medium,hard", axes);
      check("one shape per player", shapes(chart).length === names.length);
      check("every point is a number", shapes(chart).every((n) => /^(-?[\d.]+,-?[\d.]+ ?){3}$/.test(n.attributes.points)), shapes(chart)[0].attributes.points);
    }
    const easy = LEADERBOARD.games.filter((game) => game.player === names[0] && game.level === "easy");
    const total = page.eval("fmtTime")(easy.reduce((ms, game) => ms + game.moves * game.avg_move_ms, 0) / easy.length);
    check("the total time of a game", shapes(charts()[2])[0].textContent.includes(`easy: ${total}`), shapes(charts()[2])[0].textContent);
    const failed = shapes(charts()[2])[crash];
    check("a game not solved counts as the time limit", failed.textContent.includes("easy: 30.0 s"), failed.textContent);
    check("and goes to the centre", new Set(failed.attributes.points.split(" ")).size === 1, failed.attributes.points);
    const boxes = page.$("sb-filter").querySelectorAll("input");
    boxes[0].checked = false;
    boxes[0].dispatch("change");
    check("a player is taken out of the three charts", charts().length === 3 && charts().every((chart) =>
      shapes(chart).length === names.length - 1 && !shapes(chart).some((n) => n.textContent.startsWith(names[0]))));
    boxes[0].checked = true;
    boxes[0].dispatch("change");
    check("and put back", charts().every((chart) => shapes(chart).length === names.length));

    const cards = page.$("sb-players").children;
    check("a card for each player", cards.length === names.length);
    const [stats, ...games] = cards[0].querySelectorAll(".sb-table");
    check("statistics of each level", stats.querySelectorAll("tr").length === 7 && /MeanStdMaxMin/.test(stats.textContent), stats.textContent);
    check("one list of games per level", games.length === 3 && games.every((t) => t.querySelectorAll("tr").length === 3));
    check("and the reason of a failure", /kaboom/.test(page.text("sb-players")));

    const seeds = cards[0].querySelectorAll("a");
    check("only random puzzles have a link", seeds.length === 2);
    for (let time = 1; time <= 2; time++) {
      await open();
      page.follow(page.$("sb-players").querySelectorAll("a")[1]);
      check(`the seed opens its puzzle (${time})`, page.$("screen-game").visible && page.$("cfg-level").value === "hard" &&
        page.eval("G.config.seed") === Number(seeds[1].textContent), page.text("toast"));
    }
    check("nothing injected", injected(page).length === 0 && page.text("sb-players").includes("<img src=x"));
  },

  "no leaderboard is not the same as a broken one": async () => {
    const page = await openPage();
    const open = async (leaderboard) => {
      page.leaderboard = leaderboard;
      page.click(page.document.querySelectorAll("[data-nav]").find((n) => n.dataset.nav === "scoreboard"));
      await page.settle();
      return page.text("sb-message");
    };
    check("missing", /^There are no results yet/.test(await open(null)) && !page.$("sb-message").classList.contains("error"));
    check("not JSON", /^Could not show/.test(await open("<html>")) && page.$("sb-message").classList.contains("error"));
    check("another shape", /^Could not show/.test(await open({ standings: [] })), page.text("sb-message"));
    await open(LEADERBOARD);
    check("it recovers", page.$("sb-content").visible && !page.$("sb-message").visible);
  },

  "without Python the rest of the page works": async () => {
    const page = await openPage({ engine: false, leaderboard: LEADERBOARD });
    check("the error is shown", page.$("fatal").visible && /no network/.test(page.text("fatal")));
    check("the loading screen does not cover it", !page.$("boot").visible);
    page.click(page.document.querySelectorAll("[data-nav]").find((n) => n.dataset.nav === "scoreboard"));
    await page.settle();
    check("the scoreboard works", page.$("sb-content").visible);
    check("Play is disabled", page.$("btn-new").disabled);
  },
};

const LEADERBOARD = JSON.parse(process.env.LEADERBOARD);

(async () => {
  for (const [name, run] of Object.entries(scenarios)) {
    console.error(`\n${name}`);
    try {
      await run();
    } catch (err) {
      check(`it finishes (${err.stack})`, false);
    }
  }
  console.error(`\n${failed() ? `FAILED: ${failed()} check(s)` : "all checks passed"}`);
  process.exit(failed() ? 1 : 0);
})();
