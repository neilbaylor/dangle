# Dangle

A first-person hockey penalty-shot game for a phone held upright. Two rinks in one page: a present-day arena and an old barn.

## Running it

```
npm start
```

That starts `server.js` (no dependencies, Node 18 or newer), which serves the built game in `public/` on `$PORT` (8080 if unset). Railway runs exactly this from `main`.

Served from its own address the game keeps a whole copy on the device after one visit, so it starts with no network. On each start it asks the server which build is current: the same build, or no answer, starts the kept copy; a newer build is fetched whole behind the loading screen and the page reloads into it once. `public/sw.js` and `public/version.json` do this, and the server sends every file with `Cache-Control: no-cache` and an ETag so neither is ever served stale.

## What is where

- `public/` the built game: the page, the shell, both rinks' code and meshes, music and sounds, the 3D library (three.js r160, MIT). Generated; do not edit by hand.
- `server.js`, `package.json` the static server.
- `src/hockey/` the present-day rink and the source of truth for all game code (`index.html`), sculpted meshes (`gloves.js`, `legs.js`, `goalie.js`, `body.js`) and the Python scripts that sculpt them and test the game.
- `src/classic/` the old barn: `build_classic.py` makes it from `src/hockey/index.html` by exact-text replacements; its own art comes from `old_*.py` and `ads.py`.
- `src/duo/` joins the two rinks into one page (`build.py`, `shell.js`, music, sounds, the device report `prof.js`) and holds the page-level tests.

The build scripts use absolute paths from the workspace they are developed in (`/home/claude/hockey`, `/home/claude/classic`, `/home/claude/duo`), and the tests need Python with Playwright. `public/` is always committed built, so hosting needs none of that.

Every sponsor, team and mark in the game is invented.
