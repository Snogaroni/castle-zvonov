# Status

Every new chat reads this page first. Keep it accurate and under 60 lines. History goes in `docs/LOG.md`.

**Last changed:** 31 December 2026

## What works now (Version 0.7 — source & browser preview ready)

- **Holy Roman Great Chapel Hall + Underground Crypt B1 (`tools/layout.py`, `docs/castle-map.svg`, `docs/LAYOUT.md`):** Reshaped the central `1,536 × 1,152` castle into a 4-level vertical centerpiece:
  - **B1 `Crypt Basement` (`crypt_zone`, `Z = -128`):** Directly underneath the castle with `Pack-a-Punch` and 2 power-locked cellar staircases (`Door 12` from North Abbey, `Door 13` from inside Chapel Hall).
  - **F1 `Great Chapel Hall` (`start_zone`, `Z = 64`):** Wide-open double-height nave (`L1` narrowest `416`), player spawn inside, High Altar at north apse, colonnade aisles, and **twin side-wall staircases** on both West & East walls.
  - **F2 `Triforium Gallery` (`keep_f2_zone`, `Z = 256`):** Wrap-around balcony with a **`640 × 512` open central atrium well** overlooking the nave below (`Juggernog` + twin side stairs to F3).
  - **F3 `Belfry Crown` (`keep_f3_zone`, `Z = 448`):** Battlements, 6 turrets (`Z = 824 / 672`), and Bell Tower spire (`Z = 960`).
- **Outer Bailey & 28 wall buildings:** Buy doors out of the castle to reach the **Waterwheel Power Switch** in `SW Forge & Mill`. Keeps 14 inner-wall + 14 outer-wall buildings, 360° Wall Walk (`Z = 208`), zero free-standing walls, 19 doors, 12 stairs, 44 spawns, and 12 loops (`All checks passed.`).
- **Browser 3D castle (`docs/castle-3d.html`):** Upgraded `tools/scene.py` and `tools/walk.html` with full negative-Z physics & zombie pathfinding down into the `Z = -128` Crypt Basement (`node --check` passed).
- **BO3 map source (`map/prefabs/blocks.map`, `map/zm_zvonov.map`, `zm_zvonov.gsc`):** **1,145 brushes (0 problems)**, stacked 4-level `info_volume`s (`-160..56`, `56..248`, `248..440`, `440..768`), 19 doors in `zm_zvonov.gsc`, 15 interior lights (including 4 in B1 Crypt), and deepened skybox (`Z = -256..1568`).
- **Last built on PC:** `Castle Zvonov 0.3` (30 Dec 2026, 11:01 PM, backed up in `D:\Castle Zvonov builds\0.3 (2026-12-30 11.01 PM)`).

## Not tried yet

- **Browser walkthrough (`0.7`):** Run `git pull` on PC and open `docs/castle-3d.html` to walk the open Chapel Hall, climb the twin side staircases, overlook the nave from F2, and descend into Crypt B1.
- **Compile & playtest (`Castle Zvonov 0.7`):** On PC, close Radiant/BO3, run `sync.ps1 to-game`, `sync.ps1 build`, and `sync.ps1 built-to-game`, then playtest.

## Made, not in a version yet

- None (all v0.7 geometry, scripts, and docs are committed on `master`).

## Next

1. Inspect v0.7 in the mobile HTML viewer (including the new side cross-section & castle-only front cutaway!) or walk `docs/castle-3d.html` on PC.
2. Pull on PC, run `sync.ps1 to-game` → `sync.ps1 build` → `sync.ps1 built-to-game`, and playtest `Castle Zvonov 0.7` in BO3.
3. Replace temporary Forge power switch with the waterwheel power quest, then dress one area at a time.

## Good to know

- Items in `docs/IDEAS.md` wait until you say so.
- `git` and `gh` live in `C:\Program Files\Git\cmd` and `C:\Program Files\GitHub CLI` (prepend to `PATH` in PowerShell if missing).
- Build backups stay in `D:\Castle Zvonov builds` (outside OneDrive). Never delete one unless asked.
