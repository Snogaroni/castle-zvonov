# Work Log

Newest first. `docs/STATUS.md` shows where things stand right now; `docs/PLAN.md` tracks the plan and designer notes.

## 31 December 2026: v0.4 concentric double wall, inner ring & expanded rooftops

- **Asked for:** Keep center buildings inside the castle walls with a back-side walkable inner ring, add an exterior oval wall framing a full 360° narrow elevated walkway between the two walls (to tweak/block later), and add more roofed indoor buildings. Also made `Snogaroni/castle-zvonov` public, invited `AlexSteveTrif`, and added `CLAUDE.md` + `.claude/commands/wrap-up.md`.
- **Changed:** Rebuilt `tools/layout.py` around 4 concentric half-step rotated 24-segment oval rings (`OVAL_IN`, `OVAL_MID_IN`, `OVAL_MID_OUT`, `OVAL_OUT`), 16 doors (added Doors 14–16), 10 stairs, 44 spawns (8 around 360° Wall Walk), and 12 loops (`L8` Wall Walk `11,046u` / `160w`, `R` Inner Bailey ring `9,898u` / `112w`). Updated `tools/scene.py`, `tools/walk.html` (exact convex-polygon collision, 12 indoor lighting boxes, double-ring minimap), `tools/greybox.py` (794 brushes, 0 problems, grouped `info_volume` per zone, 10 expanded rooftops, 3 cardinal gatehouses, 12 interior lights), and `usermap/scripts/zm/zm_zvonov.gsc` (Doors 14–16 + fixed Door 12 argument order).
- **Version:** `0.4` (source & `docs/castle-3d.html` ready; not compiled in BO3 Mod Tools yet).
- **Left over:** Walk `docs/castle-3d.html` (or mobile HTML progress viewer), run `sync.ps1 to-game` + `build` + `built-to-game` on PC, and send notes on where to block off or tweak the Wall Walk.

## 30 December 2026, night: self-tracking project setup

- **Asked for:** Set up Alex-style self-tracking (`GEMINI.md`, `docs/STATUS.md`, `docs/LOG.md`, `docs/PLAN.md`, `docs/LESSONS.md`, `docs/IDEAS.md`, `CHANGELOG.md`, `/wrap-up` skill), versioning and GitHub release rules, and external build backups.
- **Changed:** Created `GEMINI.md`, `docs/STATUS.md`, `docs/LOG.md`, `docs/PLAN.md`, `docs/LESSONS.md`, and `.agents/skills/wrap-up/SKILL.md`; updated `CHANGELOG.md` and `docs/IDEAS.md`; enabled `sync.ps1 release`, always-on backups to `D:\Castle Zvonov builds`, and `git`/`gh` PATH fallback; backed up `0.1` build; committed, pushed, and published GitHub release `v0.1` (notes only, no map files).
- **Version:** `0.1` (released on GitHub; no map geometry changes).
- **Left over:** Ready to carry on with the castle after browser walkthrough / BO3 playtest notes or next feature choice.

## 30 December 2026, night: first playable BO3 greybox (0.1)

- **Asked for:** Turn the browser castle layout into a real playable BO3 greybox map.
- **Changed:** Added `tools/greybox.py`, `tools/mapfile.py`, `tools/check_scripts.py`, and `sync.ps1`; generated `map/prefabs/blocks.map` and `map/zm_zvonov.map`; wired all 10 zones and 13 `add_adjacent_zone` flags in `usermap/scripts/zm/zm_zvonov.gsc` (with dog rounds off and `local_doors_stay_open = true`); built with 0 errors (`List 7s / Compile 7s / Light 83s / Link 101s`); deployed `Castle Zvonov 0.1` to BO3.
- **Version:** `0.1` (in game, not playtested yet).
- **Left over:** Playtest in BO3; replace temporary Forge power switch with the waterwheel quest.

## 30 December 2026, night: walkable 3D castle prototype in browser

- **Asked for:** Build a game-scale walkable 3D castle prototype in the browser to iterate on layout fast.
- **Changed:** Built `tools/layout.py`, `tools/scene.py`, and `tools/walk.html` generating `docs/castle-3d.html`, `docs/castle-map.svg`, and `docs/LAYOUT.md` at `1 unit = 1 inch` with 10 areas, 13 doors (192 wide), 8 staircases (step rise 16), 68 non-overlapping floor slabs, corner bastion towers, Bell Tower spire (`Z 760`), zombies, and 11 training loops. Verified in browser (0 errors, all 10 areas reachable, zombies spawn). Pushed to private repo `Snogaroni/castle-zvonov`.
- **Version:** `0.1` (browser prototype).
- **Left over:** Designer walkthrough and X/Y feedback notes.

## 30 December 2026, night: initial project setup

- **Asked for:** Set up environment, reference repo, and Castle Zvonov brief.
- **Changed:** Verified Python 3.13, Git, `gh` (signed in as `Snogaroni`), and BO3 + Mod Tools + Additional Assets on `D:`. Cloned `AlexSteveTrif/zm-dead-end-acres` to `C:\maps\sunnyvale-reference` (read-only). Created `START.md`, `PROGRESS.md`, `test_python.py`, and initial commit.
- **Version:** none.
- **Left over:** Move into building the browser 3D castle.
