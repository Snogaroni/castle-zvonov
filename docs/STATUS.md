# Status

Every new chat reads this page first. Keep it accurate and under 60 lines. History goes in `docs/LOG.md`.

**Last changed:** 31 December 2026

## What works now (Version 0.6 — source & browser preview ready)

- **Grand 3-story central castle (`tools/layout.py`, `docs/castle-map.svg`, `docs/LAYOUT.md`):** Cleared the old middle layout and built a **`1,536 × 1,152` three-story stone castle** at `(0, 64)` (`F1 Z=64`, `F2 Z=256`, `F3 Z=448`) with 4 corner turrets (`Z=824`), 2 South Barbican towers (`Z=672`), and a central Bell Tower spire (`Z=960`). Spawn is **inside Castle Hall (F1)** (`start_zone`); buy exit doors (`1–4`) to break out into the bailey and reach the **Waterwheel Power Switch** outside in `SW Forge & Mill` (unlocking `NW Crypt Vault` Pack-a-Punch).
- **Inner & outer wall villages + 360° Wall Walk:** Expanded concentric double oval (`4,576 × 4,000`, 8 outer towers, 4 cardinal Wall Walk gates) with **14 solid inner-wall buildings** inside `OVAL_IN` + **14 scenic outer-wall buildings** outside `OVAL_OUT`. Zero free-standing walls; all 18 doors, 12 stairs, 44 spawns, and 12 loops pass 3D multi-layer checks (`≥ 144` wide; `R` Outer Bailey ring `9,865u`, `L8` 360° Wall Walk `12,547u`).
- **Browser 3D castle (`docs/castle-3d.html`):** Upgraded `tools/scene.py` and `tools/walk.html` with stacked 3-story walking, Z-aware area HUD & floor jump keys (`1`–`3` for F1/F2/F3), 6 castle turrets, and all 28 wall buildings (`node --check` passed).
- **BO3 map source (`map/prefabs/blocks.map`, `map/zm_zvonov.map`, `zm_zvonov.gsc`):** Updated with **1,087 brushes (0 problems)**, stacked non-overlapping `info_volume`s for F1/F2/F3, 18 doors wired in `zm_zvonov.gsc`, 12 warm lights across all 3 stories, and sealed skybox (`±2880 × -2560..2688`).
- **Last built on PC:** `Castle Zvonov 0.3` (30 Dec 2026, 11:01 PM, backed up in `D:\Castle Zvonov builds\0.3 (2026-12-30 11.01 PM)`).

## Not tried yet

- **Browser walkthrough (`0.6`):** Run `git pull` on PC and open `docs/castle-3d.html` to spawn inside the 3-story castle, climb all 3 floors, and explore the inner & outer wall villages.
- **Compile & playtest (`Castle Zvonov 0.6`):** On PC, close Radiant/BO3, run `sync.ps1 to-game` (runs `check_scripts.py` against Mod Tools), `sync.ps1 build`, and `sync.ps1 built-to-game`, then playtest.

## Made, not in a version yet

- None (all v0.6 geometry, scripts, and docs are committed on `master`).

## Next

1. Inspect v0.6 in the mobile HTML viewer or walk `docs/castle-3d.html` on PC; note any tweaks for the 3-story castle or wall villages.
2. Pull on PC, run `sync.ps1 to-game` → `sync.ps1 build` → `sync.ps1 built-to-game`, and playtest `Castle Zvonov 0.6` in BO3.
3. Replace temporary Forge power switch with the waterwheel power quest, then dress one area at a time.

## Good to know

- Items in `docs/IDEAS.md` wait until you say so.
- `git` and `gh` live in `C:\Program Files\Git\cmd` and `C:\Program Files\GitHub CLI` (prepend to `PATH` in PowerShell if missing).
- Build backups stay in `D:\Castle Zvonov builds` (outside OneDrive). Never delete one unless asked.
