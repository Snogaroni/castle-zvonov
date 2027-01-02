# Plan & Designer Notes

**Castle Zvonov (`zm_zvonov`)** — original haunted medieval castle Zombies map set in Bohemia, autumn 1388.
Core layout rules: `1 unit = 1 inch`, keep `start_zone` name, no stacked floors (at most one walkable floor slab per `(x, y)`), staircase step rise ≤ 18, ≥ 2 exits and a training loop per area (except power-locked Crypt), main paths ≥ 96 wide, doorways 160–192 wide.

## Phases

### Phase 0: Setup & GitHub
- [x] Verify Python 3.13, Git, and GitHub CLI (`gh` signed in as `Snogaroni`)
- [x] Confirm BO3, Mod Tools, and Additional Assets on `D:`
- [x] Clone read-only reference repo to `C:\maps\sunnyvale-reference`
- [x] Create private repo `Snogaroni/castle-zvonov` using noreply GitHub email
- [x] Set up self-tracking docs (`GEMINI.md`, `docs/STATUS.md`, `docs/LOG.md`, `docs/PLAN.md`, `docs/LESSONS.md`, `CHANGELOG.md`), `/wrap-up` skill, external build backups, and GitHub releases

### Phase 1: Walkable 3D Castle in Browser
- [x] Build `tools/layout.py` — 10 areas, 13 doors (192 wide), 8 staircases (step rise 16), 68 non-overlapping floor slabs, perks/box/PaP/power/parts, spawns, 11 training loops
- [x] Build `tools/scene.py` — medieval castle shapes, corner bastions, Bell Tower spire (`Z 760`), roofs, torches, painted signs, outer forest ring
- [x] Build `tools/walk.html` — elevation-safe walking & zombies, dynamic ground/shadow/minimap, jump keys `1`–`9` & `0`, X/Y/Z HUD
- [x] Run automated checks and verify `docs/castle-3d.html` in browser (0 errors, all 10 areas reachable)
- [x] Generate `docs/castle-map.svg` and `docs/LAYOUT.md`

### Phase 2: Design Iteration Loop
- [ ] Walk `docs/castle-3d.html` and collect X/Y notes
- [ ] Adjust `tools/layout.py` / `tools/scene.py`, rebuild (`py tools/layout.py 3d`), bump version, and re-verify until layout feels right

### Phase 3: Real BO3 Map (Greybox)
- [x] Add `tools/greybox.py`, `tools/mapfile.py`, `tools/check_scripts.py`, and `sync.ps1`
- [x] Build and deploy `Castle Zvonov 0.1` with all 10 zones, 13 doors (11 buyable + 2 power-locked iron portcullis gates), 8 smooth stairs, 40 zombie spawns, 7 perks, 5 mystery box spots, Pack-a-Punch, 6 wall guns, and temp power switch in the Forge (`List 7s / Compile 7s / Light 83s / Link 101s`, 0 errors)
- [x] Back up `0.1` build to `D:\Castle Zvonov builds` and release `v0.1` on GitHub
- [ ] Playtest `Castle Zvonov 0.1` in Black Ops III and fix any issues
- [x] Build `Castle Zvonov 0.11.1` and copy it into the game (`List 18s / Compile 27s / Light 53s / Link 84s`, 0 errors)
- [ ] Playtest `Castle Zvonov 0.11.1`: balcony frame rate, zombies on the balcony and stairs, and all 19 gates
- [ ] Replace temporary Forge power switch with the waterwheel power quest

### Phase 4: Looks, Atmosphere, Fun Parts & Release
- [ ] Dress one area at a time (stock props, CC0 assets logged in `docs/CREDITS.md`, custom models)
- [ ] Lighting, torches, fog, and atmosphere
- [ ] Bell toll to start every round
- [ ] Burning pitch trap and crypt hoist
- [ ] Main quest (silence the bell)
- [ ] Online co-op playtest with friends
- [ ] Take out the 10,000 test points (`level.player_starting_points` in `usermap/scripts/zm/zm_zvonov.gsc`) before the Steam release
- [ ] Steam Workshop release (`1.0`)

## Layout Summary

| Area | Script key | Floor Z | Perk | Role |
|---|---|---:|---|---|
| Great Chapel Hall (F1) | `start_zone` | 64 | Quick Revive | Spawn inside wide-open Holy Roman nave, twin side stairs & High Altar |
| Triforium Gallery (F2) | `keep_f2_zone` | 256 | Juggernog | Gallery around the `640×512` atrium, plus the outside balcony that wraps around the whole castle |
| Belfry Crown (F3) | `keep_f3_zone` | 448 | Deadshot | 3rd-story turret battlements & the Bell Tower (gallery at Z 640, tip at Z 1244) |
| Crypt Basement (B1) | `crypt_zone` | -128 | Pack-a-Punch | Power-locked vaulted underground Crypt directly beneath the Castle |
| South Gate Yard | `south_bailey` | 64 | — | Outside South Portcullis, Guardhouse & S Wall Walk gate |
| East Stables Yard | `east_bailey` | 64 | Mule Kick | 6 inner-wall Stables, Brewery & Armory buildings |
| West Herbary Yard | `west_bailey` | 64 | Speed Cola | Stone well, herb garden & W Wall Walk gate |
| SW Forge & Mill | `forge_zone` | 32 | Double Tap | Outside Waterwheel POWER SWITCH & Foundry village |
| North Abbey Yard | `north_bailey` | 64 | — | Abbey Cloister, Scriptorium, Graveyard & NW Crypt cellar entrance |
| 360° Wall Walk | `wall_zone` | 208 | Stamin-Up | Full concentric elevated walkway (4 cardinal gates N/E/S/W) |

## Designer Notes

Every note you send gets added here right away and ticked when done and verified.

| | Note | Status / Fix |
|---|---|---|
| [x] | **Main gate with a drawbridge** in the outer wall | Done in 0.15. It swings down on its chains when bought |
| [x] | **Buildings inside and outside the walls you can go into**, each with a door to buy, and a perk machine in a couple of them | Done in 0.15: 4 houses. Stamin-Up is in the Bell Tavern, Mule Kick in the Brewhouse |
| [x] | If we build outside the walls, put a **smaller wooden wall** around it that joins the stone wall | Done in 0.15: a fence of pointed logs around the Village |
| [x] | **Stairs by the gate up to the battlements**, kept tight. Stairs and changes in height make good choke points | Gate stair and timber stair in 0.15. Charnel Tower stair and Forge corner stair in 0.16 |
| [x] | **Ceiling beams** should run the whole way from wall to wall, and across the floorboards. Some of ours don't | Done in 0.15 |
| [x] | **Steep roofs with flared edges**, in wooden shingles with pale ridge caps | On the gatehouse, well, and 4 houses in 0.15, and everywhere else in 0.23 |
| [x] | **Curved staircase around a smooth round tower**, for the Crypt | Done in 0.16: the Charnel Tower. One stair winds up around the outside, another winds down inside to the Crypt |
| [x] | **Covered upper walkway** along the inside of the courtyards, joining the towers and the main building | Done in 0.16: two of them, from the balcony to the Wall Walk |
| [x] | **The ground should look different from the walls.** Outside the castle, use smooth, curved cobblestone paths through dirt (sent with a picture of the Forge yard, where the floor has the same big blocks as the walls) | Done in 0.16. Waiting for the user to see it in the game |
| [x] | **Stairs up to the Wall Walk:** the wall beside them should slope along with the steps, about 2 ft higher than them, instead of going all the way up | Done in 0.16 |
| [x] | **Bigger Village, not a rectangle:** a random, uneven outline with a few more buildings. They don't all have to open: a couple can have zombie spawn windows, and some can just be for decoration. Keep the well and the paths (sent as an outline drawn on our own browser castle) | Done in 0.16: 6 more buildings, 2 of them with zombie windows |
| [x] | **The ditch and drawbridge should make sense.** Change the land around them if needed | Done in 0.16: a curved ditch with sloping banks along the wall, and a stone pier under the bridge |
| [x] | **Better bell tower in the center:** players should be able to get into it, and the bell stays where it is now. Sent with two pictures for inspiration: a real church tower with a rounded cap, and a tabletop model with an eight-sided shingled roof over an open bell room with a wooden walkway around it | Done in 0.16: two stairs inside, an open bell room, and a gallery around it |
| [x] | **Ledges 2 blocks high instead of 3,** so you can shoot down at zombies on the floor below. All ledges (sent with a picture of the gallery over the hall) | Done in 0.22.2. Floor 2's castle windows stay as they were: they look onto the balcony at the same height |
| [x] | **By Juggernog:** extend the wall all the way across so the roof beams have bearing, cover the floorboards showing above it, and make an archway like the others instead of the open gap (sent as a drawing on our own browser castle) | Done in 0.22.2, in both wings. Beams should always end on a wall or another beam |
| [x] | **Roofs:** the user really likes the bell tower's roof and the round Charnel Tower's (sent as a picture from the game). Redo the other roofs to match them: the same shingles, the wooden wall between the stone and the roof on some, and the bell tower's many-sided, flared shape on others | Done in 0.23 (`tools/roofs.py`): boards under the roof on 6 round towers and 6 houses, eight sides on 14 towers and spires and 2 houses, and the same shingles everywhere |
| [x] | **Bare yards:** the ground in front of the houses looks empty (picture from the game). A few random flowers and weeds between the paths, flower beds, debris piles, and medieval yard clutter like clotheslines and outhouses | Done in 0.23 (`tools/yards.py`), in the West Herbary, North Abbey, and Graveyard yards and the Village |
| [x] | **Speed Cola stands in the middle of the street.** Move it into the Herbalist's House, or beside it against the wall | Done in 0.23: against the wall beside the house, under a small roof |
| [x] | **Crypt door frames turn invisible when the door opens (playing 0.23, two pictures from the game):** at the bottom of the spiral staircase there's a slit of sky beside the tunnel, and in the Crypt there's a hole in the ceiling above the door frame | Fixed in 0.24, with about 200 smaller holes like them. Built in 0.24, waiting for a look in the game |
| [x] | **Bell tower walkway:** the supports are well attached at the bottom but don't connect at the top (picture from the game) | Fixed in 0.24, with the other loose braces in the castle |
| [x] | **Some 3rd floor tower entrances are blocked by their columns:** spread them apart, like on the gatehouse towers (two pictures) | Done in 0.24 on both round south towers: 97 clear between them, from about 30 |
| [x] | **The beams on the towers at the top of both stairs aren't held up by anything:** take them out and bring the stone together as an archway, just on those two (picture) | Done in 0.24 (`stair_arches()` in `tools/castle.py`) |
| [x] | **The paintings look strange from the side, because they're built in layers.** Replace them with a real portrait of the Mad King in a nice wooden frame, from the Mod Tools if possible. He has shaved sides, a big black beard, heavy angry brows, and a huge grin, and he wears kingly robes, lots of jewelry, and a crown | Done in 0.24: 3 painted versions in `tools/pictures/` (regular, haloed, ripped) hung in `p7_picture_frame_fancy_05` across all 15 spots, flat from the side with edges tucked into the wood and the gold inner line showing in the browser. Renamed the lord to Snogomir, the Mad King. The original inspiration photo stayed off this repo. Built in 0.24, waiting for a look in the game |
| [x] | **Portraits look too glossy and photo-like in the game (playing 0.24):** make them look like old matte painted canvas instead | Done in 0.25 (built, waiting for a look in the game): repainted all 3 bust portraits as aged oil on canvas and switched `tools/art.py` to matte woven canvas (`t7_cloth_canvas_dirty_01`, low gloss, cloth normal/detail map) |
| [x] | **Full-body portrait of the Mad King for the larger paintings (playing 0.24):** holding his sword like a cane and looking proud | Done in 0.25 (built, waiting for a look in the game): painted `king_full` (`tools/pictures/king-full.*`, un-squashed copy in `docs/images/mad-king-full.jpg`) and hung it in the 4 large gallery spots (East Stair wall, Armoury, Library, South Gallery) |
| [x] | **3D statue of King Snogomir in the South Gate Yard (playing 0.24):** same proud sword-as-cane stance as the full-body portrait, matching his likeness. **Notes:** must really look like him; keep his beard, ears, and earrings apart; no bell badge on the robe; bigger, higher, finished ears; his arm must not poke through the robe; hold the push until the look is approved | Done in 0.25: our own sculpted model (`tools/statue`), and the user picked faded paint over plain stone. Waiting for a look in the game |
| [x] | **Snogomir's crown floats on his head in the portraits:** seat it properly | Done in 0.25, in all four portraits. Waiting for a look in the game |
| [ ] | **Refine prototype props, furniture, and indoor paintings to match the castle's realism (playing 0.24):** cabbages, statue, goat, leeches, furniture, and other paintings inside | The statue is done (0.25). The rest isn't started. Upgrade brush-built prototypes using stock BO3 props, CC0 3D models converted to `.xmodel_bin` (logged in `docs/CREDITS.md`), and real aged textures/paintings (Dance of the Dead, tapestries, altar) |
| [x] | **Spooky, cold, wet, slightly foggy dusk atmosphere (from Blundell critique + user notes):** cold stormy twilight sky, mist/fog, wet glistening cobbles and stone, puddles, light rain/water drips/drifting embers/leaves/dust motes | Done in 0.25 (built, waiting for a look in the game): `mobile_safehouse_twilight` sky, `zvonov_fog` + `zvonov_fog_crypt` `volume_worldfog` volumes (based on `mp_apartments` and calibrated to EV 8.8), damp sheen on dirt/cobbles/flagstones, ~35 rain puddles, and 51 looping stock FX in `tools/atmosphere.py` + `zm_zvonov.zone` |
| [x] | **Area-by-area lighting transitions (from Blundell critique + user notes):** distinct mood, color, and contrast as you cross doors (warm Chapel/Gallery, cold dusk yards, fiery Forge, alchemical green Herbary, moody South Gate market, pale moonlit Graveyard, deep Crypt with spectral blue-violet Pack-a-Punch, golden Bell Tower landmark) | Done in 0.25 (`_mood()` + zone probe contrast + 7 focal accent lamps in `tools/light.py`). Built, waiting for a look in the game |
| [x] | **Small elevation changes and breaking long straight flat runs (from Blundell critique + user notes):** gentle walk-over cobbled swells, Wall Walk duckboards, Crypt flagstone heaves, and staggered off-axis rubble/barrel accents without changing the layout | Done in 0.25 (`tools/atmosphere.py`: cobbled crowns, 8 Wall Walk duckboards, 2 balcony boardwalks, 2 Crypt heaves, 2 North Abbey ruined masonry clusters; all 18 loops `>= 112` wide, 0 stuck walks). Built, waiting for a look in the game |
| [x] | **A strange particle effect in front of the statue (playing 0.25, "looks good otherwise"):** a white puff in mid-air | Fixed for 0.26, waiting for a build. It was the rain splashes: the effect has to lie flat on the ground, and ours stood on its edge, in all 6 rain spots |
| [x] | **These still look out of place (playing 0.25, pictures):** the guards' practice dummies and hanging sack, the toll booth with its keeper and price board, and the meat pie and bell stalls with their signs | Done and built in `0.26`: all 88 signs hand-painted + 69 sculpted props across 5 4K atlases (`props`–`props5`) replacing dummies, Matous, toll booth, stalls, awnings, bells, pies, shields, cabbages, banners, flags, carts, pillory, pews, and castle furniture. Ready for BO3 playtest |
| [x] | **Immersion, decay & environmental storytelling pass (sent 1 January 2027, with 9 reference mood photos):** make the abandoned castle feel lived-in and overrun rather than clean/empty — dirt, pebbles, puddles & splintered debris cluttering floors and corners, banked earth/rubble drifts against walls and path curbs, water-stained deteriorating walls, blood stains & drag trails, fallen guards & sacked tavern/houses telling what happened without relying only on text, broken/boarded zombie entry breaches with masonry shrapnel, creeping vines on masonry, overhanging timber scaffolds/fences creating dramatic corner choke points, raised spiked iron portcullis teeth under main stone archways, warm wrought-iron courtyard lamp posts, gently wind-rippling banners/flags, shafts of light (god-rays), low trails of ground fog, flush-mounted shields (no floating off walls/columns), and aged oil-on-canvas medieval paintings replacing the old 3D-layered wall tapestries | Done and built in `0.26`: 10 siege/decay props (`props5`), 3 new matte oil paintings (`castle-painting`, `hunt-painting`, `bell-painting`), flush shield mounts, raised iron portcullis spikes, 10 wrought-iron courtyard lamp posts, wall-foot drifts/shrapnel, blood/wall stains, sunrays, and wind-rippling banners/flags. Ready for BO3 playtest |
| [ ] | **Story, harder progression, and sounds (sent 1 January 2027, to start after the next playtest if it goes smoothly):** improve the map's story, and make getting through the map harder. Add new events, or something to do or find, before you can get outside and before the waterwheel power switch. Then the things that pull you in: our own perk jingles, character voices, and so on, now that the map's detail is getting close. For direction, from a real Zombies map developer: [Jason Blundell ranks custom Zombies maps](https://www.youtube.com/watch?v=OEYhPD613IE) | Waiting for the 0.25 playtest. Antigravity's map-flow notes from the same video are in `docs/LESSONS.md`. Everything has to be our own: our own music, and voices we record or make ourselves |
| [ ] | **Furnish the rooms:** tables, chairs, coat racks, beds, chests, rugs, hides, curtains, and leaded windows, so the map feels lived in | One area at a time. Done: the 4 houses (0.15), the Great Chapel Hall and its six small rooms (0.17, the user's pick), the gallery and its eight small rooms (0.18, the user's pick), the Crypt (0.19), the Forge (0.20, the user's pick), the top with the feast and the tower tops (0.21), the South Gate Yard (0.22, the user's pick). the East Stables (0.23, the user's pick). the West Herbary (0.24, the user's pick). Only the North Abbey and Graveyard yards are left: they have gardens and clutter since 0.23, but no story of their own yet. The user picks the next one |
| [ ] | The notes above came with screenshots of another game's castle, **for inspiration only**: general ideas, materials, and mood. Our layout, shapes, and textures stay our own, and the screenshots stay out of this project | Always |
| [x] | Set up Alex-style self-tracking docs, `GEMINI.md`, `/wrap-up` skill, versioning, GitHub releases (no map files), and external build backups | Done 30 Dec 2026: all files created/updated, `sync.ps1` backups & releases enabled, `0.1` backed up, committed, pushed, and released as `v0.1` |
| [x] | Keep center buildings inside the walls with a back-side inner ring, add an exterior wall framing a full 360° narrow elevated walkway (to tweak/block off later), and add more roofed indoor areas | Done 31 Dec 2026 (v0.4): concentric double 24-seg oval walls (`Wall Walk` Z 208, ~160 wide, 3 cardinal gatehouses), `R` Inner Bailey ring behind keep (Doors 14 & 15), 10 roofed indoor areas; browser 3D & BO3 `.map` source updated (0 problems). Next: walk & build on PC |
| [x] | Make everything more connected, expand the outer walls for breathing room, remove all free-standing walls with archways/beams, and scatter creative little buildings attached to the outer wall | Done 31 Dec 2026 (v0.5): expanded all 4 concentric oval rings by `+256` (`4,576 × 4,000`), expanded to 19 doors & 12 stairs (4 cardinal Wall Walk gates + Door 18 Toll↔Forge + Door 19 Chapel↔Hall), bridged every portal/door/barn wall with overhead stone archways or oak beams (zero free-standing walls), and added 14 creative exterior buildings clinging around `OVAL_OUT` (949 BO3 brushes, 0 problems) |
| [x] | Replace the center with a large 3-story castle with turrets & towers, add wall-hugging buildings around the inside of the wall like the outside, spawn inside the castle, and buy doors outside to Power | Done 31 Dec 2026 (v0.6): built `1,536 × 1,152` 3-story central castle (`F1 Z=64` spawn, `F2 Z=256`, `F3 Z=448`, 4 corner turrets `Z=824`, 2 South Barbican towers `Z=672`, Bell Tower `Z=960`), scattered 14 inner-wall buildings inside `OVAL_IN` + 14 outer buildings outside `OVAL_OUT`, placed Power Switch outside in `SW Forge & Mill` (2 doors out from spawn), upgraded 3D walkability & BO3 stacked `info_volume`s (1,087 brushes, 0 problems) |
| [x] | Give the second floor a balcony that wraps around the outside, and make the castle a more intricate shape with curves and corners, not just rectangles. "Go crazy, be creative" | Done 31 Dec 2026 (v0.8): new outline in `tools/castle.py` (gatehouse, round and eight-sided towers, apse, wings, prows) with a 160-wide balcony all the way around (3,176 brushes, 0 problems). Next: compile & playtest on PC |
| [x] | Round off the sharp edges on the stone, and make it look more natural and weathered | Done 31 Dec 2026 (v0.9): rounded towers, corners, and pillars, sloping wall feet, chipped battlements, rubble, moss and stains (4,814 brushes, 0 problems) |
| [x] | Make all openings in the castle walls rounded archways, not square, and make the doors iron gates instead of wood | Done 31 Dec 2026 (v0.10): half-round arches on every doorway, balcony arch, and window, plus 19 iron gates (5,931 brushes, 0 problems). The small house doors in the yards are still wood |
| [x] | Add beams under the wooden planks, with real architecture as a guide, so they don't look unsupported | Done 31 Dec 2026 (v0.11): joists, a long beam, and braced wall posts under the balcony, plus joists and beams under the indoor floor 2 (6,376 brushes, 0 problems) |
| [ ] | Use Der Eisendrache textures for the castle walls, castle floors, and ground when building it in Black Ops III | Not possible as asked: `tools/find_textures.py` found no Der Eisendrache wall, floor, or ground textures among the 5,612 materials in the Mod Tools, and ripping them from the game is against hard rule 1. v0.12 uses the closest stock ones instead. Leave open until the user has seen them |
| [x] | Make `C:\maps\Talmberg` the main file location | Done 31 Dec 2026: castle moved there with every file checked, old folder in the Recycle Bin, practice project kept in `C:\maps\Talmberg-practice` |
| [x] | Walk the map on PC, then decide what to do next | Done 31 Dec 2026: played `0.11.1`. Notes below |
| [x] | Remove the mossy cubes and the other random blocks | Done 31 Dec 2026 (v0.12): Stone Well, Abbey Stone Cross, Toll Cart, Hay Wagon, and Smithy were plain boxes in the game. Mossy wall footings are plain stone now |
| [x] | Mount the power switch on a wall, and remove the block it was half attached to | Done 31 Dec 2026 (v0.12): flat on the Forge's north wall, east of the Mill Arch |
| [x] | The textures on most of the castle are wrong | Done 31 Dec 2026 (v0.12): new stone, floors, ground, wood, and iron, picked by looking at the pictures. Waiting for the user to see it in the game |
| [x] | Houses along the outside should be mostly wood and a couple stone, not blank. "Feel free to get creative" | Done 31 Dec 2026 (v0.12): 22 timber and 6 stone, with framing, doors, shutters, and eaves |
| [x] | Balcony: build the stone over the end of the wood, and take it down to the ground with archways around the whole balcony | Done 31 Dec 2026 (v0.13): 47 arches, from the railing to the ground. Waiting for the user to see it in the game |
| [x] | Crypt entrance inside: the gate slips up through the second floor, and the wall doesn't line up with the walkway above | Done 31 Dec 2026 (v0.13): moved 48 east to line up. Both Crypt gates sink into solid stone instead |
| [x] | Remove the column in that corner if the Crypt entrance takes its place | Done 31 Dec 2026 (v0.13) |
| [x] | Replace the big cubes in the center of the Crypt with other clutter, like barrels | Done 31 Dec 2026 (v0.13): stock barrels, crates, sacks, and candles (`PROPS` in `layout.py`) |
| [x] | The lighting is messed up: two spots right beside each other look completely different | Done 31 Dec 2026 (v0.14): our own sun and sky settings, a light probe box for every room, and a limit on how far the picture brightens (`tools/light.py`). Waiting for the user to see it in the game |
| [x] | Add some realistic looking torches on the walls | Done 31 Dec 2026 (v0.14): our own torch model, with flame, sparks, and flickering light (`tools/art.py`), in 136 spots |
| [x] | Move the Crypt into a basement directly underneath the castle and make the central castle a big open Holy Roman Great Chapel Hall with twin staircases on both sides and an open balcony | Done 31 Dec 2026 (v0.7): moved `crypt_zone` (`Pack-a-Punch`) directly underneath the castle at `B1 Z = -128` with 2 power-locked cellar staircases (`Doors 12 & 13`), cleared the center of F1 & F2 into a wide-open double-height Romanesque Great Chapel Hall (`L1` narrowest `416`) with High Altar, colonnade aisles, twin West & East side-wall grand staircases, and a `640 × 512` open central Atrium balcony on F2; upgraded `walk.html` for negative-Z Crypt physics, `zm_zvonov.gsc` (19 doors), and `blocks.map` (**1,145 brushes, 0 problems**) |
