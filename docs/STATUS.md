# Status

Every new chat reads this page first. Keep it accurate and under 60 lines. History goes in `docs/LOG.md`.

**Last changed:** 1 January 2027

## What works now (Version 0.11.1: source & browser preview ready)

- **Central castle (`tools/castle.py`):** Twin-towered south gatehouse, 2 round and 2 eight-sided corner towers, curved north apse, east and west wings, 2 pointed prows.
  - **B1 Crypt (`crypt_zone`, Z -128):** Pack-a-Punch, 2 power-locked stairs (Doors 12 & 13).
  - **F1 Great Chapel Hall (`start_zone`, Z 64):** spawn, High Altar, twin side stairs.
  - **F2 Gallery (`keep_f2_zone`, Z 256):** open atrium inside, **wrap-around balcony outside** (160 clear, 6 archways), Juggernog in the East Wing.
  - **F3 Belfry Crown (`keep_f3_zone`, Z 448):** battlements, 6 open tower tops, Bell Tower (Z 960).
- **Outside:** 5 yards, power switch in the SW Forge, 28 wall buildings, 360° Wall Walk. 19 doors, 12 stairs, 44 spawns, 13 loops (`All checks passed.`).
- **Browser castle (`docs/castle-3d.html`):** play-tested in Chrome. Works on phones, has an overview camera, and zombies follow on every floor.
- **BO3 map source:** 6,376 brushes, 0 problems. Round arches, 19 iron gates, and timber framing under floor 2. About 1,100 of them are walk-through worn stone (`WORN_STONE` in `layout.py`).
- **Last built on PC:** `Castle Zvonov 0.3` (30 Dec 2026, 11:01 PM, backed up in `D:\Castle Zvonov builds\0.3 (2026-12-30 11.01 PM)`).

## Not tried yet

- **Compile & playtest 0.11.1 in BO3.** Nothing since 0.3 has been compiled, and the map has about 5 times as many brushes as 0.7. Check zombie pathing and frame rate on the balcony first.

## Made, not in a version yet

- None.

## Next

1. The user walks 0.11.1 on PC and decides what comes next.
2. On PC, close Radiant/BO3, pull, then run in this order: `sync.ps1 from-game`, `py tools/greybox.py setup`, `sync.ps1 map-to-game`, `sync.ps1 to-game`, `sync.ps1 build`, `sync.ps1 built-to-game`. The first three send the new sky and player start, which `to-game` doesn't. Then playtest.
3. On PC, run `py tools/find_textures.py` to list the Der Eisendrache textures in the Mod Tools (`docs/TEXTURES.md`), then choose walls, floors, and ground in `tools/textures.json`.
4. Replace the temporary Forge power switch with the waterwheel power quest, then dress one area at a time.

## Good to know

- The main folder on the PC is `C:\maps\Talmberg` (chosen 1 January 2027). It still has to be moved there: the practice project is in that spot, and the castle is in a OneDrive folder.
- Items in `docs/IDEAS.md` wait until you say so.
- `git` and `gh` live in `C:\Program Files\Git\cmd` and `C:\Program Files\GitHub CLI` (prepend to `PATH` in PowerShell if missing).
- Build backups stay in `D:\Castle Zvonov builds` (outside OneDrive). Never delete one unless asked.
