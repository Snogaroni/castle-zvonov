# Status

Every new chat reads this page first. Keep it accurate and under 60 lines. History goes in `docs/LOG.md`.

**Last changed:** 31 December 2026

## What works now (Version 0.5 — source & browser preview ready)

- **Expanded concentric fortress (`tools/layout.py`, `docs/castle-map.svg`, `docs/LAYOUT.md`):** Grew all 4 concentric 24-segment oval rings by `+256` (`4,576 × 4,000` outer footprint, 8 bastion towers), expanded to **19 doors** & **12 stairs** (all 4 cardinal N/E/S/W Wall Walk gatehouses including power-locked West Crypt Door 17, 4-way Toll Yard hub via Door 18 into Forge, and indoor Chapel↔Great Hall Door 19). All 12 loops pass (`≥ 144` wide; `L8` 360° Wall Walk `12,649u`, `R` Inner Bailey ring `10,172u`, `G` Grand lap `12,080u`).
- **Zero free-standing walls & 14 exterior buildings:** Continuous keep perimeters with overhead stone archways over every portal & doorway, overhead oak timber beams bridging the Stables barn walls, and **14 creative medieval outbuildings** clinging around `OVAL_OUT` between the bastion towers.
- **Browser 3D castle (`docs/castle-3d.html`):** Rebuilt with all 14 exterior buildings, 4 cardinal gatehouses, 10 roofed indoor areas, overhead archways, exact polygonal Wall Walk collision, double-ring minimap, and 44 spawns (`node --check` passed).
- **BO3 map source (`map/prefabs/blocks.map`, `map/zm_zvonov.map`, `zm_zvonov.gsc`):** Updated with **949 brushes (0 problems)**, expanded sealed skybox (`±2880 × -2560..2688`), 14 non-colliding exterior buildings, 10 rooftops, 12 interior lights, and Doors 1–19 linked in `zm_zvonov.gsc`.
- **Last built on PC:** `Castle Zvonov 0.3` (30 Dec 2026, 11:01 PM, backed up in `D:\Castle Zvonov builds\0.3 (2026-12-30 11.01 PM)`).

## Not tried yet

- **Browser walkthrough (`0.5`):** Run `git pull` on PC and open `docs/castle-3d.html` to walk the expanded fortress, 4 cardinal Wall Walk gates, connected archways, and 14 outer buildings.
- **Compile & playtest (`Castle Zvonov 0.5`):** On PC, close Radiant/BO3, run `sync.ps1 to-game` (runs `check_scripts.py` against Mod Tools), `sync.ps1 build`, and `sync.ps1 built-to-game`, then playtest.

## Made, not in a version yet

- None (all v0.5 geometry, docs, and multi-agent configs are committed on `master`).

## Next

1. Walk `docs/castle-3d.html` (v0.5) or inspect the mobile HTML progress viewer; note any Wall Walk choke points or tweaks to make after walking it.
2. Pull on PC, run `sync.ps1 to-game` → `sync.ps1 build` → `sync.ps1 built-to-game`, and playtest `Castle Zvonov 0.5` in BO3.
3. Replace temporary Forge power switch with the waterwheel power quest, then dress one area at a time.

## Good to know

- Items in `docs/IDEAS.md` wait until you say so.
- `git` and `gh` live in `C:\Program Files\Git\cmd` and `C:\Program Files\GitHub CLI` (prepend to `PATH` in PowerShell if missing).
- Build backups stay in `D:\Castle Zvonov builds` (outside OneDrive). Never delete one unless asked.
