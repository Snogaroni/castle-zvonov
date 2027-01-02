# Status

Every new chat reads this page first. Keep it accurate and under 60 lines. History goes in `docs/LOG.md`.

**Last changed:** 1 January 2027, 9:00 PM: every sign repainted and the white puff fixed, for 0.26. Not built. The props are handed over to Antigravity (see Handoff)

## What works now (0.25 is in the game, and the user is playing it. 0.26 is being made)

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
- **BO3 map source:** 23,173 brushes, 0 problems (25,845 in 0.25: the letters were made of blocks). Round arches, 21 iron gates (the 2 Crypt gates sink into the ground), 3 plank doors, full-length joists under floors 2 and 3, and stock barrels and crates in the Crypt (`PROPS` in `layout.py`). Textures are in `TEXTURES` in `greybox.py`. The power switch is on the Forge's north wall, just inside the balcony arches. About 1,100 brushes are walk-through worn stone (`WORN_STONE` in `layout.py`).
- **Light (`tools/light.py`, `tools/art.py`):** 180 wall torches with flame, flicker, and shadows, 204 room probes, and our own sun and sky. The picture can brighten by 2.5 stops at most (it was 15).
- **Last built on PC:** `Castle Zvonov 0.25` (1 Jan 2027, 8:27 PM, backed up in `D:\Castle Zvonov builds\0.25 (2027-01-01 8.27 PM)`). Full build, no errors, copied into the game. `tools/paths.py`: zombies reach 97 of 97 places. It still has **10,000 starting points for testing** (`level.player_starting_points` in `zm_zvonov.gsc`; take it out before 1.0).

## Not tried yet

- **New for 0.26, in the game:** the painted signs (two new see-through materials, `zvonov_signs` and `zvonov_signs_cut`, which only a build can prove), and the rain lying flat in the puddles.
- **The statue:** the user has seen it in BO3 and says it looks good. Not heard yet: how dark his face is at dusk.
- **The rest of 0.25, and of 0.24:** User playtested 0.24 (liked the yard concepts & portraits, asked for matte oil portraits + full-body portrait + refined props + foggy dusk); still awaiting feedback on Crypt gate holes, bell tower braces, round tower entrances, stair archways, and 0.25's dusk/fog/swells/matte paintings.
- **The furnished areas and plants from 0.17 to 0.23, in the game:** the frame rate (the roof is the busiest view), zombies finding their way around the furniture, feast tables, still, statue, and wagon, rooms that are too dark, and our own brass, silver, and soot black.
- **Everything new in 0.16, in the game:**
  - zombies tearing the boards off the windows of the Potter's House and the Chandler's House, and climbing out
  - both stairs in the bell tower, the curved stairs on the Charnel Tower, and zombies following on them
  - the covered walks, the new ground, and the ditch
  - the frame rate, above all in the bigger Village (76 trees) and from the bell tower, where you see everything at once
- **The 0.14 light and torches, and everything new in 0.15:** rooms that are too dark or bright, flames that look wrong, the drawbridge swinging down, house doors, zombies following inside, and perks and boxes in their new spots.
- **Rest of the 0.13 playtest** (it "seems to run fine"): zombies coming through the balcony arches and following around it, the power switch, and all the gates opening, including the 2 Crypt gates.

## Handoff: the props in the South Gate Yard are for Antigravity (1 January 2027)

- **The user's words (playing 0.25, with pictures):** "these still look out of place", "they dont look natural. the textures, the square edges, they look unfinished". Aim for round, sagging shapes, worn edges, and textures that match what they're made of. **Show the user pictures before building the game.**
- **Still to do, none of it started in the map:** the practice dummies and hanging sack (`_dummy`, `_training` in `tools/gateyard.py`), the toll-keeper and his booth (`_toll`), the stalls, awnings, and pies (`_stall`, `_bell_stall`, `_pie_stall`), the small bells (`little_bell` in `tools/hall.py`), and the flat shields (`shield` in `tools/hall.py`). The last two are used all over the castle. Keep the invisible blocks (`a.block`) as they are, so the loops don't change.
- **Done: every sign.** `tools/props/letters.js` paints all 88 into one picture. `board()` and `write()` in `tools/forge.py` place them. **After changing any sign's words, size, or place on its board, paint them again:** `py tools/props/serve.py`, open http://127.0.0.1:8796, press the button. The map stops with a message if one is missing.
- **How our own model gets in:** copy what the statue does: `statue()` and `listing()` in `tools/art.py`, an `xmodel` line in `zm_zvonov.zone`, and `a.model("zvonov_...", d, w, z, turn, size)`. `scene.py` and `walk.html` only know how to draw the statue this way so far, and stop at any other model name they don't know.
- **A draft you can use or delete:** `tools/props/props.js` has shapes for all of these, for the clay in `tools/statue/clay.js`. It has **never been run or looked at**, nothing uses it, and the code that would colour it isn't written.

## Next

1. **Finish the props above, show pictures, then build `0.26`.** If the rest of the `0.25` playtest goes well: story, harder progression, and sound (`docs/PLAN.md`). Still waiting: the other prototype props and paintings. Small flaws to fix in `tools/atmosphere.py`: the west Abbey ruin touches the Charnel Tower's stair railing, a puddle hangs over the ditch's edge, and the footprints by the gate hang over a step.
2. Build order (Radiant & BO3 closed): `sync.ps1 from-game`, `py tools/greybox.py setup`, `sync.ps1 map-to-game`, `sync.ps1 to-game`, `sync.ps1 build`, `sync.ps1 built-to-game`, `py tools/paths.py "<Mod Tools>"`, push (`build` stamps `CHANGELOG.md` itself), and `sync.ps1 release`. Note: `from-game` + `setup` + `map-to-game` send `skyboxmodel`/`ssi`/`fsi` in `zm_zvonov.map`, which `to-game` doesn't.
3. Tune the in-game light and fog after the playtest: torches (`LAMP`/`_mood` in `tools/light.py`), exposure (`EYES` `evmin`/`evmax`), fog (`FOG` `zvonov_fog`/`zvonov_fog_crypt`), or textures (`tools/textures.json` + `docs/TEXTURES.md`).
4. Furnish the last two story yards (North Abbey and Graveyard — gardens/clutter/ruins exist, no story yet) and replace the temporary Forge power switch with the waterwheel power quest.

## Good to know

- The main folder on the PC is `C:\maps\Talmberg`, moved there 31 December 2026. It's the only one. The practice project is in `C:\maps\Talmberg-practice`.
- An unfinished, different 0.4 (props and dusk lighting) is saved on the branch `local-0.4-busier-castle`. That branch is only on the PC, not on GitHub.
- `git` and `gh` live in `C:\Program Files\Git\cmd` and `C:\Program Files\GitHub CLI` (prepend to `PATH` in PowerShell if missing). Items in `docs/IDEAS.md` wait until you say so. Build backups stay in `D:\Castle Zvonov builds` (outside OneDrive). Never delete one unless asked.
