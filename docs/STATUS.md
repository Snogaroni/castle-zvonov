# Status

Every new chat reads this page first. Keep it accurate and under 60 lines. History goes in `docs/LOG.md`.

**Last changed:** 31 December 2026, night

## What works now (Version 0.14: built and in the game, not played yet)

- **Central castle (`tools/castle.py`):** Twin-towered south gatehouse, 2 round and 2 eight-sided corner towers, curved north apse, east and west wings, 2 pointed prows.
  - **B1 Crypt (`crypt_zone`, Z -128):** Pack-a-Punch, 2 power-locked stairs (Doors 12 & 13).
  - **F1 Great Chapel Hall (`start_zone`, Z 64):** spawn, High Altar, twin side stairs.
  - **F2 Gallery (`keep_f2_zone`, Z 256):** open atrium inside, **wrap-around balcony outside** (160 clear, 6 archways) on 47 stone arches that reach the ground, Juggernog in the East Wing.
  - **F3 Belfry Crown (`keep_f3_zone`, Z 448):** battlements, 6 open tower tops, Bell Tower (Z 960).
- **Outside:** 5 yards, power switch in the SW Forge, 28 wall buildings, 360° Wall Walk. 19 doors, 12 stairs, 44 spawns, 13 loops (`All checks passed.`).
- **Browser castle (`docs/castle-3d.html`):** play-tested in Chrome. Works on phones, has an overview camera, and zombies follow on every floor.
- **BO3 map source:** 7,198 brushes, 0 problems. Round arches, 19 iron gates (the 2 Crypt gates sink into the ground), joists under floor 2, stock barrels and crates in the Crypt (`PROPS` in `layout.py`), and 28 houses (22 timber, 6 stone) with doors and shutters. Textures are in `TEXTURES` in `greybox.py`. The power switch is on the Forge's north wall, just inside the balcony arches. About 1,100 brushes are walk-through worn stone (`WORN_STONE` in `layout.py`).
- **Light (`tools/light.py`, `tools/art.py`):** 136 wall torches with flame, flicker, and shadows, 173 room probes, and our own sun and sky. The picture can brighten by 2.5 stops at most (it was 15).
- **Last built on PC:** `Castle Zvonov 0.14` (31 Dec 2026, 11:20 PM, backed up in `D:\Castle Zvonov builds\0.14 (2026-12-31 11.20 PM)`). Compile, Light, and Link had no errors, and it's copied into the game. Light takes about 7 minutes now (it was under 1).

## Not tried yet

- **The 0.14 light and torches in the game.** They were only checked in a home-made preview. Look for rooms that are too dark or bright, flames that look wrong, and a lower frame rate.
- **Rest of the 0.13 playtest.** The user said it "seems to run fine". Not heard back yet on:
  - the balcony arches, and zombies coming through them (the narrowest are 48 wide)
  - the barrels and crates in the Crypt
  - the power switch working in its new spot
  - zombies following around the balcony and up the stairs
  - all 19 gates opening, including the 2 Crypt gates once the power is on

## Made, not in a version yet

- None.

## Next

1. The user plays 0.14. To change the torches' brightness, edit `LAMP` in `tools/light.py`. For how dark rooms may look, edit `evmin` in `EYES` (lower is brighter).
2. For the next build, close Radiant/BO3, pull, then run in this order: `sync.ps1 from-game`, `py tools/greybox.py setup`, `sync.ps1 map-to-game`, `sync.ps1 to-game`, `sync.ps1 build`, `sync.ps1 built-to-game`. The first three send the sky and player start, which `to-game` doesn't.
3. If a texture still looks wrong, pick another from `docs/TEXTURES.md` and put it in `tools/textures.json`. The Mod Tools have no Der Eisendrache walls, floors, or ground.
4. Replace the temporary Forge power switch with the waterwheel power quest, then dress one area at a time.

## Good to know

- The main folder on the PC is `C:\maps\Talmberg`, moved there 31 December 2026. It's the only one. The practice project is in `C:\maps\Talmberg-practice`.
- An unfinished, different 0.4 (props and dusk lighting) is saved on the branch `local-0.4-busier-castle`. That branch is only on the PC, not on GitHub.
- Items in `docs/IDEAS.md` wait until you say so.
- `git` and `gh` live in `C:\Program Files\Git\cmd` and `C:\Program Files\GitHub CLI` (prepend to `PATH` in PowerShell if missing).
- Build backups stay in `D:\Castle Zvonov builds` (outside OneDrive). Never delete one unless asked.
