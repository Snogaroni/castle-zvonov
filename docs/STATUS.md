# Status

Every new chat reads this page first. Keep it accurate and under 60 lines. History goes in `docs/LOG.md`.

**Last changed:** 1 January 2027, 0.25: the sculpted statue of King Snogomir, and his crown fixed in the portraits (not built for the game yet)

## What works now (Version 0.24: built and in the game)

- **Central castle (`tools/castle.py`):** Twin-towered south gatehouse, 2 round and 2 eight-sided corner towers, curved north apse, east and west wings, 2 pointed prows.
  - **B1 Crypt (`crypt_zone`, Z -128):** Pack-a-Punch, 2 power-locked stairs (Doors 12 & 13). Door 12's winds down inside the Charnel Tower to the Bone Tunnel. Furnished (`tools/tombs.py`): ribbed vault, bell furnace around Pack-a-Punch, lords' tombs, sorting table, Dance of the Dead painting, bones, coffins.
  - **F1 Great Chapel Hall (`start_zone`, Z 64):** spawn, twin side stairs. Furnished (`tools/hall.py`): benches, altar, banners, candle wheels, fireplace, high table, the old lord's tomb, and six small rooms (guards, cloaks, study, bell founder, pantry, priest's robes).
  - **F2 Gallery (`keep_f2_zone`, Z 256):** open atrium inside, **wrap-around balcony outside** (160 clear, 6 archways) on 47 stone arches that reach the ground, Juggernog in the East Wing. Furnished (`tools/gallery.py`) as Lord Snogomir's own rooms: bedchamber, library, solar, council table, and 8 small rooms in the towers and wings.
  - **F3 Belfry Crown (`keep_f3_zone`, Z 448):** battlements, 6 open tower tops, and the bell tower (`tools/belltower.py`): two stairs inside, an open bell room, and a gallery around it. Furnished (`tools/rooftop.py`): the feast for the bell's first ringing, flags, a great crossbow, a crane, a beacon, and something in every tower top. The bell has no clapper now; it hangs in the Forge.
- **Outside:** 5 yards of dirt with curved cobblestone paths (`tools/ground.py`), 22 solid wall buildings, 360° Wall Walk. 25 doors between areas, 20 stairs, 56 spawns, 18 loops (`All checks passed.`).
- **Forge (`tools/forge.py`, `forge_zone`, Z 32):** power switch, Double Tap by the waterwheel. Furnished: the bell furnace and a real casting pit in the middle (the loop goes around them), an open smithy with the bell's clapper, the bell founder's notes, a stopped waterwheel, and a clay shed.
- **South Gate Yard (`tools/gateyard.py`, `south_bailey`, Z 64):** furnished. King Snogomir's statue (sculpted by `tools/statue`, faded paint) and a crashed cart in the middle (the loop goes around them), the toll booth with Matous in it, goods taken for toll, two loaded carts, two market stalls, a pillory, and the guards' training corner.
- **West Herbary Yard (`tools/herbary.py`, `west_bailey`, Z 64):** furnished in 0.24. Brother Havel's copper still and the testers' table in the middle (the loop goes around them), labelled barrels with a goat on top, a giant cabbage, leeches, a signpost, and a waiting room, two beds, and a desk under the balcony.
- **Ways up (`tools/walks.py`):** the Charnel Tower stair (Door 26), two covered walks from the balcony to the Wall Walk (Doors 27, 28), and the Forge corner stair (Door 29). Walls beside the stairs are low and slope with the steps.
- **Main gate and Village (`tools/village.py`, `village_zone`, Z 0):** a drawbridge (Door 20) over a curved ditch, an uneven Village behind a log palisade, a timber stair back over the wall (Door 21), and a tight stair inside the gatehouse (Door 18). 6 closed buildings; zombies climb out of the windows of 2 (Potter's House, Chandler's House).
- **4 walk-in houses (Doors 22 to 25, 750 each), all furnished:** Bell Tavern (Stamin-Up), Weaver's Cottage (mystery box), Brewhouse (Mule Kick), Herbalist's House (mystery box).
- **Browser castle (`docs/castle-3d.html`):** play-tested in Chrome. Works on phones, has an overview camera, and zombies follow on every floor.
- **BO3 map source:** 25,803 brushes, 0 problems. Round arches, 21 iron gates (the 2 Crypt gates sink into the ground), 3 plank doors, full-length joists under floors 2 and 3, and stock barrels and crates in the Crypt (`PROPS` in `layout.py`). Textures are in `TEXTURES` in `greybox.py`. The power switch is on the Forge's north wall, just inside the balcony arches. About 1,100 brushes are walk-through worn stone (`WORN_STONE` in `layout.py`).
- **Light (`tools/light.py`, `tools/art.py`):** 180 wall torches with flame, flicker, and shadows, 204 room probes, and our own sun and sky. The picture can brighten by 2.5 stops at most (it was 15).
- **Last built on PC:** `Castle Zvonov 0.24` (1 Jan 2027, 5:34 PM, backed up in `D:\Castle Zvonov builds\0.24 (2027-01-01 5.34 PM)`): West Herbary Yard (`tools/herbary.py`), Snogomir's framed portraits (3 painted versions, 15 spots) and rename, bell tower braces, open round tower entrances, stair archways, and holes fixed (`tools/holes.py`). Full build, no errors, copied into the game. `tools/paths.py`: zombies reach 97 of 97 places. It still has **10,000 starting points for testing** (`level.player_starting_points` in `zm_zvonov.gsc`; take it out before 1.0).

## Not tried yet

- **The statue, in the game:** its paint, its shine, and how dark his face is at dusk. The model converts with the Mod Tools' own program and reads back right, but nobody has seen it in BO3.
- **0.25 (not built yet) & rest of 0.24:** User playtested 0.24 (liked the yard concepts & portraits, asked for matte oil portraits + full-body portrait + refined props + foggy dusk); still awaiting feedback on Crypt gate holes, bell tower braces, round tower entrances, stair archways, and 0.25's dusk/fog/swells/matte paintings once built.
- **Everything in 0.23, in the game:** the frame rate with about 1,500 plants and the new roofs, how the soft-edged grass looks on the dirt, and zombies getting around the new clutter, Turnip's pen, and the hay wagon.
- **The furnished top (0.21) and South Gate Yard (0.22), in the game:** the frame rate (the roof is the busiest view in the castle), the flags against the sky, zombies getting around the feast tables, crane, and crossbow, the new loop around the statue, and how dark the corners by the stalls and the toll booth are.
- **The furnished Crypt (0.19) and Forge (0.20), in the game:** how dark the Crypt is, our own soot black, Pack-a-Punch under its hood, zombies between the tombs, and the loop around the furnace and pit.
- **The furnished hall (0.17) and gallery (0.18), in the game:** zombies finding their way around the benches, screens, and bookcases, our own brass and silver, the light from the fires and candle wheels, the leaded windows, dark tower rooms, and the frame rate.
- **Everything new in 0.16, in the game:**
  - zombies tearing the boards off the windows of the Potter's House and the Chandler's House, and climbing out
  - both stairs in the bell tower, the curved stairs on the Charnel Tower, and zombies following on them
  - the covered walks, the new ground, and the ditch
  - the frame rate, above all in the bigger Village (76 trees) and from the bell tower, where you see everything at once
- **The 0.14 light and torches, and everything new in 0.15:** rooms that are too dark or bright, flames that look wrong, the drawbridge swinging down, house doors, zombies following inside, and perks and boxes in their new spots.
- **Rest of the 0.13 playtest.** The user said it "seems to run fine". Not heard back yet on:
  - the balcony arches, and zombies coming through them (the narrowest are 48 wide)
  - zombies following around the balcony and up the stairs
  - the power switch working in its new spot, and all the gates opening, including the 2 Crypt gates once the power is on

## Made, not built for the game yet
- **0.25, in the browser castle (ready to build):** The sculpted statue, the crown seated in all four portraits, matte oil-on-canvas portraits + `king_full` + matte BO3 canvas material, cold wet foggy dusk (`mobile_safehouse_twilight`, `zvonov_fog` + `zvonov_fog_crypt` `volume_worldfog` volumes calibrated to EV 8.8, 51 weather/mist/drip/ember FX, wet cobble/dirt/flagstone sheen, puddles & dark Crypt trails), per-area lighting moods, and gentle walk-over swells + Wall Walk duckboards + North Abbey ruins (`tools/atmosphere.py`). 25,845 brushes, 0 problems, all layout/script/art/walk/jump checks pass.

## Next

1. **Build `0.25` for the game** once the user says so (Radiant and BO3 closed), then the user playtests it. If that goes well: story, harder progression, and sound (`docs/PLAN.md`). Still waiting: refining the other prototype props and paintings.
2. Build order (Radiant & BO3 closed): `sync.ps1 from-game`, `py tools/greybox.py setup`, `sync.ps1 map-to-game`, `sync.ps1 to-game`, `sync.ps1 build`, `sync.ps1 built-to-game`, `py tools/paths.py "<Mod Tools>"`, stamp `0.25` in `CHANGELOG.md`, push, and `sync.ps1 release`. Note: `from-game` + `setup` + `map-to-game` send `skyboxmodel`/`ssi`/`fsi` in `zm_zvonov.map`, which `to-game` doesn't.
3. Tune in-game light/fog after playtesting `0.25`: torches (`LAMP`/`_mood` in `tools/light.py`), exposure (`EYES` `evmin`/`evmax`), fog (`FOG` `zvonov_fog`/`zvonov_fog_crypt`), or textures (`tools/textures.json` + `docs/TEXTURES.md`).
4. Furnish the last two story yards (North Abbey and Graveyard — gardens/clutter/ruins exist, no story yet) and replace the temporary Forge power switch with the waterwheel power quest.

## Good to know

- The main folder on the PC is `C:\maps\Talmberg`, moved there 31 December 2026. It's the only one. The practice project is in `C:\maps\Talmberg-practice`.
- An unfinished, different 0.4 (props and dusk lighting) is saved on the branch `local-0.4-busier-castle`. That branch is only on the PC, not on GitHub.
- `git` and `gh` live in `C:\Program Files\Git\cmd` and `C:\Program Files\GitHub CLI` (prepend to `PATH` in PowerShell if missing). Items in `docs/IDEAS.md` wait until you say so. Build backups stay in `D:\Castle Zvonov builds` (outside OneDrive). Never delete one unless asked.
