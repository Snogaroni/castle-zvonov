# Status

Every new chat reads this page first. Keep it accurate and under 60 lines. History goes in `docs/LOG.md`.

**Last changed:** 2 January 2027: handed to Antigravity partway through `0.26.1`. The first 12 notes from playing `0.26` and the second-floor rugs are done. The second-floor furniture is sculpted but not in the rooms, and the doors and windows aren't started. Nothing is built.

## What works now (`0.26` is in the game)

- **Central castle (`tools/castle.py`):** Twin-towered south gatehouse, 2 round and 2 eight-sided corner towers, curved north apse, east and west wings, 2 pointed prows.
  - **B1 Crypt (`crypt_zone`, Z -128):** Pack-a-Punch, 2 power-locked stairs (Doors 12 & 13), ribbed vault, bell furnace, lords' tombs, bones, dragged blood trails (`tools/tombs.py`).
  - **F1 Great Chapel Hall (`start_zone`, Z 64):** spawn, twin stairs, sculpted Gothic pews/tables/chairs/throne, Castle Zvonov oil painting behind the High Table, flush column/wall/hood shields, dusk sunrays, indoor puddles, wall blood, failed barricade & fallen guards (`tools/hall.py`, `tools/atmosphere.py`).
  - **F2 Gallery (`keep_f2_zone`, Z 256):** open atrium, wrap-around balcony on 47 stone arches, Juggernog in East Wing, Mad King oil portraits + new Stag Hunt & Bell Hauling oil paintings on the West Stair (`tools/gallery.py`).
  - **F3 Belfry Crown (`keep_f3_zone`, Z 448):** battlements, 6 open tower tops, Bell Tower (`tools/belltower.py`), feast, fluttering flags, crossbow, crane, beacon (`tools/rooftop.py`).
- **Outside:** 5 yards with curved cobblestone paths (`tools/ground.py`), 22 solid wall buildings, 360° Wall Walk, 25 doors, 20 stairs, 56 spawns, 18 loops (`All checks passed.`, all `>= 112` wide).
- **Furnished yards:** SW Forge (`tools/forge.py`), South Gate Yard (`tools/gateyard.py` — sculpted King Snogomir statue, weathered toll booth & Matous, crashed cart, market stalls, pillory, training yard, scaffolds, palisades), East Stables (`tools/stables.py`), West Herbary (`tools/herbary.py`), and 4 walk-in houses (`tools/village.py`, with sacked Bell Tavern).
- **77 sculpted props & 7 matte oil paintings (`tools/props/`, `tools/pictures/`, `tools/art.py`):** six 4K color+normal atlases (`props`–`props6`, 274,371 tris across 77 models), all 88 signs painted with brushwork (`signs.json`), 4 Mad King portraits + 3 castle/hunt/bell paintings on matte woven canvas (`t7_cloth_canvas_dirty_01`), raised iron portcullis teeth under the main arches, 10 wrought-iron courtyard/road lamp posts, and wall-foot drifts/shrapnel.
- **Browser castle (`docs/castle-3d.html`):** renders all 77 props, the rolling ground, the six painted sheets, 7 paintings, 88 signs, dusk sunrays, decals, and live wind-rippling banners/flags.
- **BO3 map source:** 20,666 brushes, 0 problems (`0.26.1`, not compiled yet). All 77 custom props + 7 paintings + 51 looping FX packed in `zm_zvonov.zone`.
- **Light (`tools/light.py`, `tools/art.py`):** cold foggy dusk (`mobile_safehouse_twilight`, `zvonov_fog` + `zvonov_fog_crypt`), per-area torch moods, 180 wall torches, 204 probes, 10 warm lamp posts.
- **Last built on PC:** `Castle Zvonov 0.26` (1 Jan 2027, 11:25 PM, backed up in `D:\Castle Zvonov builds\0.26 (2027-01-01 11.25 PM)`). List 13s, Compile 79s, Light 531s, Link 255s — 0 errors, copied into the game. `tools/paths.py`: zombies walk on 1499 of 1504 ground pieces and reach **97 of 97 places**. Still has **10,000 starting points for testing** (`zm_zvonov.gsc`; remove before 1.0).

## Made for `0.26.1`, not built yet

All 12 notes from playing `0.26` are done in the code and seen in the browser castle. None of it has been compiled or seen in BO3.

- **Rolling ground (`tools/hills.py`):** smooth walkable sheets over the flat floor, outside only. Check after Compile that zombies cross it.
- **Painted sheets (`LAID` in `tools/village.py`):** altar painting, altar cloth, chapel rug, ivy, stains, and washing. Their see-through edges are untested in BO3.
- **Atlas 6:** two fallen guards, scarecrow, three tubs, two hens, beehive, and clay pot.
- **New lane behind the High Table:** 96 wide. `tools/paths.py` checks it.
- **Second-floor rugs (`RUGS`, `rug()`, `_runner()` in `tools/gallery.py`):** seen in the browser.

## Half done for `0.26.1`: start here

Every step and size is in the top entry of `docs/LOG.md`.

1. **Second-floor furniture:** 44 props are sculpted (`tools/props/rooms.js`, atlases 7 and 8), and the map doesn't use any of them yet. Swap them into `tools/gallery.py`, and add their zone lines.
2. **Still to sculpt for that floor:** the star room, toys, game table, crossbows, straw bed, two suits of armour, and antlers.
3. **Doors and windows on every house:** not started. Keep the walls.
4. **Black strip between the sky and the ground** from the second-floor windows: not looked at yet.
5. The user wants previews of all this before it goes in the game.

## Not tried yet (Playtest `0.26` in BO3)

- **All 69 sculpted props in-game:** dummies, Matous & toll booth, market stalls/awnings/bells/pies, weathered carts/pillory/pews/furniture, flush shields, woven banners/flags, cabbages, and the 10 siege/decay props (barricades, scaffolds, fences, vines, burn piles, breaches, drapes, fallen guards).
- **The 88 hand-painted signs** (`zvonov_signs` & `zvonov_signs_cut` see-through edges) and the **3 new matte oil paintings** (Castle Zvonov, Stag Hunt, Bell Hauling).
- **Castle-at-night additions & rain fix:** raised iron portcullis teeth, 10 wrought-iron lamp posts, wall-foot drifts/shrapnel, blood/stain decals, and rain lying flat on puddles (no white puff by the statue).
- **Performance & pathing in-game:** frame rate (69 custom models with auto-LODs + 76 village trees), zombies navigating around siege clutter/furniture/barricades, and dusk brightness/contrast room by room.

## Next

1. **Finish the list above, or ask the user if they'd rather build the finished part first.** Then build `0.26.1` (`sync.ps1 to-game`, then `build`), run `tools/paths.py` after Compile, commit, push, release, and play it.
2. One small thing left over: the west Abbey ruin touches the Charnel Tower's stair rail. Then the blocky props listed in `docs/PLAN.md`, if the user says yes.
3. If `0.26.1` feels solid: **story, harder progression (waterwheel power quest / pre-outside objectives), custom sounds/perk jingles/voices** (`docs/PLAN.md`), and furnish the North Abbey & Graveyard story yards.

## Good to know

- Main folder: `C:\maps\Talmberg` (`Snogaroni/castle-zvonov`). Build backups: `D:\Castle Zvonov builds` (never delete unless asked).
- `git` and `gh` live in `C:\Program Files\Git\cmd` and `C:\Program Files\GitHub CLI`. Items in `docs/IDEAS.md` wait until asked.
