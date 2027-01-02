# Castle Zvonov (`zm_zvonov`)

Original haunted medieval castle Zombies map for Call of Duty: Black Ops III (Mod Tools).
Public GitHub repo: `Snogaroni/castle-zvonov` (branch `master`). `sync.ps1` moves files between this folder and the game/Mod Tools.
**Main folder on the user's PC: `C:\maps\Talmberg`.** Work only there. Before changing anything, check that `git remote get-url origin` ends in `castle-zvonov`: an old practice project (`zm-zvonov`) used the same folder name.

This repo is worked on collaboratively with both **Claude** and **Antigravity** (`GEMINI.md`) as well as human collaborators. Keep shared tracking docs in sync and follow the exact rules below.

## Session habits & multi-agent handoff

- **New chat:** run `git pull` first (when working locally) so you pick up any commits from Antigravity or collaborators, then read `docs/STATUS.md` and `docs/LESSONS.md`, tell the user in 3 lines where we are (what works, what hasn't been tried, what's next), and get going.
- **Avoid conflicts:** never edit the same local working folder while Antigravity, Radiant, or a `sync.ps1` build is actively running. If splitting independent work in parallel (e.g., GSC scripts vs. Python layout tools), work on a separate git branch.
- **Write as you go:** add the user's notes to `docs/PLAN.md` as soon as they send them, and update `docs/STATUS.md` after every change the user can try.
- **Do it quietly:** never let bookkeeping slow down building. Keep answers short, explain new terms briefly the first time they appear, and verify outputs ("it finished" isn't "it worked").
- **`/wrap-up`** (`.claude/commands/wrap-up.md` / `.agents/skills/wrap-up/SKILL.md`): finish or note anything half done, update all tracking files, commit, push, release if ready, and tell the user what to try next.

## Versions, commits, releases & backups

- **Every version the user can try gets a number, starting at `0.1`.** `0.2` is something new, `0.2.1` is fixes only, `1.0` is the Steam Workshop release. Browser castle updates (`docs/castle-3d.html`) count too.
- The top entry in `CHANGELOG.md` holds the current version (marked `*Being made*` until ready, then stamped with its date/time).
- **One commit per finished thing,** in the user's name only (`Snogaroni` with their noreply GitHub email — **do NOT add `Co-Authored-By:` or AI attribution lines**). **Push to `origin/master` after every version.**
- **After every push of a version,** make a GitHub release using that version's notes from `CHANGELOG.md` (`powershell -ExecutionPolicy Bypass -File sync.ps1 release`). Never attach a built map or game files.
- **Keep a copy of every BO3 map build outside this folder** in `D:\Castle Zvonov builds` (`sync.ps1` saves automatically). Never delete a saved build unless the user asks.

## Hard rules

1. **Everything players see is our own, the Mod Tools' own, or CC0.** Poly Haven is a good CC0 source. Log every CC0 asset in `docs/CREDITS.md`.
2. **Nothing from Kingdom Come: Deliverance, either game.** No files, models, textures, sounds, music, characters, story, logos, or castle layouts, and don't rebuild them from screenshots. Same for other Call of Duty games and any other game.
3. Real history is fine to learn from: castle plans, ruins, museum pieces, and old crafts. Design our own.
4. **This is Black Ops III (T7) GSC.** Don't use syntax or functions from WaW, BO1, BO2, or later games.
5. **Before calling a stock function, verify it in the Mod Tools' `share/raw/scripts/`** (namespace and arguments). If you can't find it, tell the user; never guess.
6. Never edit, move, or delete the game's or the Mod Tools' own files. Our files only reach the game via `sync.ps1`.
7. Never put stock scripts, stock assets, or built maps on GitHub.
8. Every new script or asset needs a line in `usermap/zone_source/zm_zvonov.zone` or the map won't start.
9. Never touch `map/zm_zvonov.map` while Radiant is open. Run `sync.ps1 from-game` first and confirm Radiant is closed.
10. `C:\maps\sunnyvale-reference` is strictly **read-only**. Never change or push to it.

## Where things live

| Path | What |
|---|---|
| `docs/STATUS.md` | Current state: what works, what isn't tried yet, what's next (under 60 lines) |
| `docs/PLAN.md` | Phase plan and user notes with checkboxes |
| `docs/LOG.md` | Work log, newest first |
| `docs/LESSONS.md` | What broke and how to avoid it |
| `docs/IDEAS.md` | Ideas for later — don't build until asked |
| `docs/LAYOUT.md` | Auto-generated area/door/loop tables (`tools/layout.py`) |
| `CHANGELOG.md` | Every version in plain words |
| `START.md` | Original castle brief, story draft, and layout rules |
| `GEMINI.md` | Sibling instructions for Antigravity (keep rules in sync with `CLAUDE.md`) |
| `tools/castle.py` | The central castle's outline: towers, apse, wings, prows, balcony. Change a shape here and walls, floors, windows, and balcony follow |
| `tools/layout.py`, `tools/scene.py`, `tools/walk.html` | Browser 3D castle generator (`py tools/layout.py 3d`) |
| `tools/greybox.py`, `tools/mapfile.py`, `tools/check_scripts.py` | BO3 greybox map builder and script checker |
| `tools/village.py` | The main gate, ditch, drawbridge, village, and every house you can walk into, with its furniture. Used by both the browser castle and the game map |
| `tools/belltower.py`, `tools/walks.py` | The bell tower. The round Charnel Tower, covered walks, stalls, graves, and the low walls beside the stairs. Both use `village.py`'s lists |
| `tools/hall.py` | The furniture and decorations in the Great Chapel Hall and the small rooms around it. Uses `village.py`'s lists and furniture |
| `tools/gallery.py` | The furniture, portraits, and decorations in the gallery (floor 2) and its tower rooms. Uses the bigger pieces from `hall.py` |
| `tools/tombs.py` | The tombs, bones, bell furnace, and everything else in the Crypt, and the stone ribs under its ceiling |
| `tools/forge.py` | The Forge: the bell furnace, the casting pit (a real hole in the yard), the open smithy, the waterwheel, the clay shed, and the bell founder's notes |
| `tools/rooftop.py` | The top of the castle: the feast, flags, great crossbow, crane, beacon, what's in the six tower tops, and everything around the bell |
| `tools/gateyard.py` | The South Gate Yard: the statue, the toll booth and its prices, the carts, the market stalls, the pillory, and the guards' training corner |
| `tools/statue/` | The King's statue: our own sculptor, run in the browser with `py tools/statue/serve.py`. It writes the shape and its pictures, which `tools/art.py` and `tools/scene.py` use |
| `tools/props/` | Paints and sculpts in the browser with `py tools/props/serve.py`: every sign in one picture, the 77 props in six atlases (`props.js` is their shapes, `skin.js` their paint, `make.js` bakes them), 44 more for the second floor in atlases 7 and 8 that aren't in the map yet (`rooms.js`), and the altar, rugs, ivy, stains, and washing (`brush.js`). `look.js` takes pictures of the browser castle. Do it again after changing one |
| `tools/stables.py` | The East Stables Yard: Turnip's pen, the hay wagon, the golden carriage, what's in front of the five houses, the mule sign, and the hole in the wall |
| `tools/herbary.py` | The West Herbary Yard: Brother Havel's still, the testers' table, the barrels and the goat, the giant cabbage, and what's under the balcony there. His herb beds are in `tools/yards.py` |
| `tools/yards.py` | Grass, flowers, weeds, and yard clutter: the herb garden, outhouses, washing lines, beehives, henhouse, and the roof over Speed Cola |
| `tools/roofs.py` | Every roof on the towers and wall houses, in two styles: the Charnel Tower's boarded gallery and the Bell Tower's eight sides |
| `tools/ground.py` | The curved cobblestone paths |
| `tools/hills.py` | The smooth rolling ground outside, and lifting everything that stands on it |
| `tools/holes.py` | Finds faces the game doesn't draw that a player could see. `greybox.py` runs it on every map it makes |
| `tools/paths.py` | After a build, checks that zombies can reach every area, house, and spawn point (`py tools/paths.py "<Mod Tools folder>"`) |
| `tools/atmosphere.py` | Cold foggy dusk atmosphere: Wall Walk & balcony duckboards, North Abbey ruins, rain puddles, painted blood/mud/scorch stains, climbing ivy, fallen guards and debris, and 51 looping weather/mist FX |
| `tools/light.py`, `tools/art.py` | Light: twilight sun/sky, `volume_worldfog` dusk & Crypt fog volumes, per-area torch moods, focal accents, ambient FX, and light probes. Art: makes the torch model, flame, the King's statue, matte oil paintings, wet ground materials, and sun/fog GDTs (run by `sync.ps1 to-game`) |
| `tools/find_textures.py`, `tools/textures.json` | Lists castle textures in the Mod Tools (`docs/TEXTURES.md`), and swaps the ones the map uses |
| `usermap/` | Our GSC/CSC scripts, sound config, and zone file |
| `map/` | Copy of Radiant `.map` and generated `prefabs/blocks.map` |
| `sync.ps1` | Sync, build, backup, rollback, and GitHub release script |
| `.claude/commands/wrap-up.md` | The `/wrap-up` command for Claude (mirrors `.agents/skills/wrap-up/SKILL.md`) |

## Sync commands

Run as `powershell -ExecutionPolicy Bypass -File sync.ps1 <action>`:

- `where` — show detected Game, Mod Tools, and backup folders
- `from-game` / `map-to-game` — pull/push `zm_zvonov.map` (Radiant closed for `map-to-game`)
- `to-game` — run `check_scripts.py`, copy scripts, zone file, and prefabs to Mod Tools
- `build` — Compile (Full), Light (Low), Link, and back up to `D:\Castle Zvonov builds`
- `built-to-game` — back up replaced build and copy newest build into the game (game closed)
- `save-build` / `builds` / `load-build <ver>` — save, list, or restore a saved BO3 build
- `release` — publish the newest built `CHANGELOG.md` entry as a GitHub release (no files attached)
