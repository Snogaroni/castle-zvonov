# Status

Every new chat reads this page first. Keep it accurate and under 60 lines. History goes in `docs/LOG.md`.

**Last changed:** 1 January 2027, just after midnight

## What works now (Version 0.15: built and in the game, not played yet)

- **Central castle (`tools/castle.py`):** Twin-towered south gatehouse, 2 round and 2 eight-sided corner towers, curved north apse, east and west wings, 2 pointed prows.
  - **B1 Crypt (`crypt_zone`, Z -128):** Pack-a-Punch, 2 power-locked stairs (Doors 12 & 13).
  - **F1 Great Chapel Hall (`start_zone`, Z 64):** spawn, High Altar, twin side stairs.
  - **F2 Gallery (`keep_f2_zone`, Z 256):** open atrium inside, **wrap-around balcony outside** (160 clear, 6 archways) on 47 stone arches that reach the ground, Juggernog in the East Wing.
  - **F3 Belfry Crown (`keep_f3_zone`, Z 448):** battlements, 6 open tower tops, Bell Tower (Z 960).
- **Outside:** 5 yards, power switch in the SW Forge, 24 solid wall buildings, 360° Wall Walk. 21 doors between areas, 14 stairs, 48 spawns, 15 loops (`All checks passed.`).
- **Main gate and Village (`tools/village.py`, `village_zone`, Z 0):** a drawbridge (Door 20) over a ditch, the Village behind a log palisade, a timber stair back over the wall (Door 21), and a tight stair inside the gatehouse (Door 18).
- **4 walk-in houses (Doors 22 to 25, 750 each), all furnished:** Bell Tavern (Stamin-Up), Weaver's Cottage (mystery box), Brewhouse (Mule Kick), Herbalist's House (mystery box).
- **Browser castle (`docs/castle-3d.html`):** play-tested in Chrome. Works on phones, has an overview camera, and zombies follow on every floor.
- **BO3 map source:** 8,808 brushes, 0 problems. Round arches, 20 iron gates (the 2 Crypt gates sink into the ground), full-length joists under floors 2 and 3, and stock barrels and crates in the Crypt (`PROPS` in `layout.py`). Textures are in `TEXTURES` in `greybox.py`. The power switch is on the Forge's north wall, just inside the balcony arches. About 1,100 brushes are walk-through worn stone (`WORN_STONE` in `layout.py`).
- **Light (`tools/light.py`, `tools/art.py`):** 151 wall torches with flame, flicker, and shadows, 193 room probes, and our own sun and sky. The picture can brighten by 2.5 stops at most (it was 15).
- **Last built on PC:** `Castle Zvonov 0.15` (1 Jan 2027, 12:44 AM, backed up in `D:\Castle Zvonov builds\0.15 (2027-01-01 12.44 AM)`). Compile, Light, and Link had no errors, and it's copied into the game. Light takes about 8 minutes. `tools/paths.py` says zombies can reach everywhere.

## Not tried yet

- **Everything new in 0.15, in the game:**
  - the drawbridge swinging down, its chains appearing, and zombies crossing it
  - the 4 house doors swinging inward, and zombies following inside
  - the two tight stairs, and the perks and boxes in their new spots
  - the frame rate in the Village (64 trees, and lots of furniture)
- **The 0.14 light and torches in the game.** They were only checked in a home-made preview. Look for rooms that are too dark or bright, flames that look wrong, and a lower frame rate.
- **Rest of the 0.13 playtest.** The user said it "seems to run fine". Not heard back yet on:
  - the balcony arches, and zombies coming through them (the narrowest are 48 wide)
  - the barrels and crates in the Crypt
  - the power switch working in its new spot
  - zombies following around the balcony and up the stairs
  - all the gates opening, including the 2 Crypt gates once the power is on

## Made, not in a version yet

- None.

## Next

1. The user plays 0.15. To change the torches' brightness, edit `LAMP` in `tools/light.py`. For how dark rooms may look, edit `evmin` in `EYES` (lower is brighter).
2. For the next build, close Radiant/BO3, pull, then run in this order: `sync.ps1 from-game`, `py tools/greybox.py setup`, `sync.ps1 map-to-game`, `sync.ps1 to-game`, `sync.ps1 build`, `sync.ps1 built-to-game`, `tools/paths.py`. The first three send the sky and player start, which `to-game` doesn't.
3. If a texture still looks wrong, pick another from `docs/TEXTURES.md` and put it in `tools/textures.json`. The Mod Tools have no Der Eisendrache walls, floors, or ground.
4. Version 0.16: a stair winding around a smooth round tower for the Crypt, a covered upper walkway along the courtyards, and more stair choke points (see the notes in `docs/PLAN.md`).
5. Replace the temporary Forge power switch with the waterwheel power quest, then dress one area at a time.

## Good to know

- The main folder on the PC is `C:\maps\Talmberg`, moved there 31 December 2026. It's the only one. The practice project is in `C:\maps\Talmberg-practice`.
- An unfinished, different 0.4 (props and dusk lighting) is saved on the branch `local-0.4-busier-castle`. That branch is only on the PC, not on GitHub.
- Items in `docs/IDEAS.md` wait until you say so.
- `git` and `gh` live in `C:\Program Files\Git\cmd` and `C:\Program Files\GitHub CLI` (prepend to `PATH` in PowerShell if missing).
- Build backups stay in `D:\Castle Zvonov builds` (outside OneDrive). Never delete one unless asked.
