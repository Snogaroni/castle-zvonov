# Status

Every new chat reads this page first. Keep it accurate and under 60 lines. History goes in `docs/LOG.md`.

**Last changed:** 31 December 2026

## What works now (Version 0.4 — source & browser preview ready)

- **Concentric double-wall layout (`tools/layout.py`, `docs/castle-map.svg`, `docs/LAYOUT.md`):** Half-step rotated 24-segment oval with **tall inner castle wall** (`RX 1760..1824`) + **exterior oval wall** (`RX 1984..2048`), framing a **full 360° narrow elevated walkway** (`Wall Walk`, `Z 208`, `~160` wide) entered via 3 cardinal gatehouses (Doors 11, 12, 16). All 12 loops pass (`L8` 360° Wall Walk `11,046u`, `R` Inner Bailey full ring behind keep `9,898u`, `G` Grand castle lap `11,273u`, all `≥ 112` wide).
- **Browser 3D castle (`docs/castle-3d.html`):** Rebuilt with exact convex-polygon collision for the curved 360° Wall Walk, double-ring minimap, **10 roofed indoor buildings** (slate & shingle rooftops), 12 indoor lighting volumes, 16 doors, 10 stairs, 8 outer bastion towers, and 44 zombie spawns (`node --check` passed).
- **BO3 map source (`map/prefabs/blocks.map`, `map/zm_zvonov.map`, `zm_zvonov.gsc`):** Updated with 794 brushes (0 overlaps, 0 blocked triggers), grouped `info_volume` per zone, 10 expanded non-colliding rooftops, 3 cardinal gatehouses, 12 interior lights, and Doors 14–16 linked (plus Door 12 argument order fixed).
- **Last built on PC:** `Castle Zvonov 0.3` (30 Dec 2026, 11:01 PM, backed up in `D:\Castle Zvonov builds\0.3 (2026-12-30 11.01 PM)`).

## Not tried yet

- **Browser walkthrough (`0.4`):** Run `git pull` on PC and open `docs/castle-3d.html` to walk the 360° Wall Walk, back inner ring behind Chapel/Great Hall, and expanded rooftops.
- **Compile & playtest (`Castle Zvonov 0.4`):** On PC, close Radiant/BO3, run `sync.ps1 to-game` (runs `check_scripts.py` against Mod Tools), `sync.ps1 build`, and `sync.ps1 built-to-game`, then playtest.

## Made, not in a version yet

- Multi-agent setup (`CLAUDE.md`, `.claude/commands/wrap-up.md`, updated `GEMINI.md`); repo `Snogaroni/castle-zvonov` is now public with `AlexSteveTrif` invited as collaborator.

## Next

1. Walk `docs/castle-3d.html` (v0.4) or inspect the mobile HTML progress viewer; note where to block off or tweak the 360° Wall Walk.
2. Pull on PC, run `sync.ps1 to-game` → `sync.ps1 build` → `sync.ps1 built-to-game`, and playtest `Castle Zvonov 0.4` in BO3.
3. Replace temporary Forge power switch with the waterwheel power quest, then dress one area at a time.

## Good to know

- Items in `docs/IDEAS.md` wait until you say so.
- `git` and `gh` live in `C:\Program Files\Git\cmd` and `C:\Program Files\GitHub CLI` (prepend to `PATH` in PowerShell if missing).
- Build backups stay in `D:\Castle Zvonov builds` (outside OneDrive). Never delete one unless asked.
