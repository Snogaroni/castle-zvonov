# Status

Every new chat reads this page first. Keep it accurate and under 60 lines. History goes in `docs/LOG.md`.

**Last changed:** 31 December 2026, evening

## What works now (Version 0.11.1: built and in the game, not playtested)

- **Central castle (`tools/castle.py`):** Twin-towered south gatehouse, 2 round and 2 eight-sided corner towers, curved north apse, east and west wings, 2 pointed prows.
  - **B1 Crypt (`crypt_zone`, Z -128):** Pack-a-Punch, 2 power-locked stairs (Doors 12 & 13).
  - **F1 Great Chapel Hall (`start_zone`, Z 64):** spawn, High Altar, twin side stairs.
  - **F2 Gallery (`keep_f2_zone`, Z 256):** open atrium inside, **wrap-around balcony outside** (160 clear, 6 archways), Juggernog in the East Wing.
  - **F3 Belfry Crown (`keep_f3_zone`, Z 448):** battlements, 6 open tower tops, Bell Tower (Z 960).
- **Outside:** 5 yards, power switch in the SW Forge, 28 wall buildings, 360° Wall Walk. 19 doors, 12 stairs, 44 spawns, 13 loops (`All checks passed.`).
- **Browser castle (`docs/castle-3d.html`):** play-tested in Chrome. Works on phones, has an overview camera, and zombies follow on every floor.
- **BO3 map source:** 6,376 brushes, 0 problems. Round arches, 19 iron gates, and timber framing under floor 2. About 1,100 of them are walk-through worn stone (`WORN_STONE` in `layout.py`).
- **Last built on PC:** `Castle Zvonov 0.11.1` (31 Dec 2026, 6:53 PM, backed up in `D:\Castle Zvonov builds\0.11.1 (2026-12-31 6.53 PM)`). Compile, Light, and Link had no errors, and it's copied into the game.

## Not tried yet

- **Playtest 0.11.1 in BO3.** It builds, but nobody has played it yet. Check:
  - frame rate on the balcony (the map has about 5 times as many brushes as 0.7)
  - zombies following around the balcony and up the stairs
  - all 19 gates opening, including the 2 Crypt gates once the power is on

## Made, not in a version yet

- None.

## Next

1. The user playtests 0.11.1 in BO3 (Zombies, `Castle Zvonov 0.11.1`) and decides what comes next.
2. For the next build, close Radiant/BO3, pull, then run in this order: `sync.ps1 from-game`, `py tools/greybox.py setup`, `sync.ps1 map-to-game`, `sync.ps1 to-game`, `sync.ps1 build`, `sync.ps1 built-to-game`. The first three send the sky and player start, which `to-game` doesn't.
3. On PC, run `py tools/find_textures.py` to list the Der Eisendrache textures in the Mod Tools (`docs/TEXTURES.md`), then choose walls, floors, and ground in `tools/textures.json`.
4. Replace the temporary Forge power switch with the waterwheel power quest, then dress one area at a time.

## Good to know

- The main folder on the PC is `C:\maps\Talmberg`, moved there 31 December 2026. It's the only one. The practice project is in `C:\maps\Talmberg-practice`.
- An unfinished, different 0.4 (props and dusk lighting) is saved on the branch `local-0.4-busier-castle`. That branch is only on the PC, not on GitHub.
- Items in `docs/IDEAS.md` wait until you say so.
- `git` and `gh` live in `C:\Program Files\Git\cmd` and `C:\Program Files\GitHub CLI` (prepend to `PATH` in PowerShell if missing).
- Build backups stay in `D:\Castle Zvonov builds` (outside OneDrive). Never delete one unless asked.
