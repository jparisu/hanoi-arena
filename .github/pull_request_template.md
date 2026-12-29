<!--
Default PR template: a NEW PLAYER submission — which is what nearly every pull
request here is. Not adding a player? Append ?template=other.md to the PR URL,
or just replace this with a description of your change.
-->

## New player: <!-- your bot's name -->

**Author:** <!-- your GitHub handle -->
**Strategy in one sentence:** <!-- what does your bot do? -->

### Submission checklist

- [ ] Added a single file `players/custom/<my_bot>.py`.
- [ ] Added **exactly one** entry to `players/custom/players.yaml` (`file` and `class`).
- [ ] The class subclasses `hanoiarena.player.Player`.
- [ ] `get_name`, `get_authors`, `get_description` and `get_icon` are implemented.
- [ ] The name is **unique**: no other player uses it, submitted or built-in.
- [ ] The icon is a **single** emoji.
- [ ] `choose_move(self, state) -> (from_peg, to_peg)` returns a **legal** move on every level.
- [ ] The strategy is my own: it does not import the solver or another player.
- [ ] No external dependencies beyond the standard library and `hanoiarena`.
- [ ] No network / filesystem / subprocess / `eval` / `exec`.
- [ ] `pytest tests/test_custom_players.py` is green, and I have seen its score with
      `hanoi-evaluate --player <name>`.

### Maintainer review (acceptance criteria)

- [ ] **Design** — one file in `players/custom/` + one manifest entry, minimal.
- [ ] **Correctness** — CI green, **Custom players** included.
- [ ] **No malware** — code read in full; nothing suspicious.

<!--
A player that fails or runs out of time will not be merged — robustness is the
submitter's responsibility. See CONTRIBUTING.md and
https://hanoi-arena.readthedocs.io/en/latest/en/game/upload-a-bot/submit-a-player/
-->
