# Work Log

Newest first. `docs/STATUS.md` shows where things stand right now; `docs/PLAN.md` tracks the plan and designer notes.

## 2 January 2027, 12:03 PM: v0.26.2 — starting points reset (500 solo, 0 co-op) & co-op zip

- **Asked for:** Reset starting points (500 solo, 0 co-op) and build a zip file so Jake and Alex can playtest co-op together.
- **Script (`usermap/scripts/zm/zm_zvonov.gsc`):** Removed the `level.player_starting_points = 10000;` test override (restoring stock BO3's 500 solo points from `_zm.gsc`) and added `coop_starting_points()`, which waits for `"initial_players_connected"` and, when `"solo_game"` is not set, zeroes `level.player_starting_points`, `player.pers["score"]`, `player.score`, and `player.score_total` for all players (verified against stock `_zm.gsc`, `_zm_stats.gsc`, and `_zm_score.gsc`).
- **Build & zip:** Ran `sync.ps1 to-game` (`check_scripts.py` clean), linked `zm_zvonov` + `en_zm_zvonov` (`2m09s`, 0 errors, `zm_zvonov.ff` 65.4 MB), installed & backed up via `sync.ps1 built-to-game`, and packaged `D:\Castle Zvonov builds\CastleZvonov.zip` + `How to install Castle Zvonov.txt` from the exact same installed `usermaps\zm_zvonov` folder so both players run identical files.
- **Left over:** Playtest `0.26.2` solo and co-op with Alex.

## 2 January 2027, 8:45 AM: v0.26.1 built & released — 158 sculpted props (Atlases 7–11), real doors & windows, rolling horizon hills, High Altar & yard realism

- **Asked for:** Carry on with `0.26.1` overnight without prompting for access — wire Atlases 7–8, sculpt & wire remaining second-floor props, replace all house doors/windows (and buyable swinging doors), fix the second-floor black horizon strip, polish remaining blocky props to blend with the rest of the game, show previews first, and then build into BO3.
- **Atlases 7 & 8 wired (44 props):** Placed all 44 `tools/props/rooms.js` models into `tools/gallery.py`, `tools/hall.py`, `tools/village.py`, and all remaining stool spots across 6 yard modules (`forge.py`, `gateyard.py`, `herbary.py`, `rooftop.py`, `stables.py`, `tombs.py`), keeping every `a.block(...)` collision box and adding all 44 `xmodel,zvonov_*` lines to `usermap/zone_source/zm_zvonov.zone`.
- **Atlas 9 sculpted & wired (`tools/props/rooms2.js` — 12 props, 94% packed at 14.3 dots/in):** Armillary `orrery`, midnight-blue gilded `starchart` (scaled `0.68` after in-scene inspection so it sits cleanly on the narrow Star Room pier), carved `toyhorse`, painted castle blocks + pewter `toysoldiers`, Lord Snogomir's `gametable` with chessboard & coin stacks, `crossbow`, `boltbarrel`, `strawbed`, `armourred` & `armourgreen` (open sallet visors with bleached skulls inside), mounted stag skull & `antlers`, and Gothic reading `lectern`.
- **Atlas 10 sculpted & wired (`tools/props/doors.js` — 13 props, 95% packed at 10.2 dots/in):** `walldoor`, `winshutter`, and warm candlelit `winopen` across all 22 wall buildings (`_wall_building_doors()` in `tools/layout.py`; fixed `scene.py` wall-building front depth `d - d0` so doors/windows sit flush in both BO3 and browser); `housedoor`, Z-braced `barndoor`, `shellwin`, and Gothic `chapelwin` across all 6 closed village houses; open through-wall `winframe` + rolled `shutter` leaves on all 4 walk-in houses; and hinged Z-braced `doorleafl/r` & `walkleafl/r` (lowercased after `List` rejected uppercase GDT asset names) wired as swinging `script_model` doors in `_swinging_doors()` (`tools/greybox.py`, absolute `script_angles = (yaw + s * angle) % 360` verified against stock `_zm_blockers.gsc`) and rendered shut/open in `tools/walk.html`.
- **Second-floor black horizon strip fixed (`tools/village.py`, `tools/hills.py`, `tools/light.py`, `tools/greybox.py`, `tools/scene.py`):** Expanded `V.WORLD` from `(-2880, -3840, 2880, 2688)` to `(-4096, -4864, 4096, 3840)` and synced `fog_dusk_world` + `map/zm_zvonov.map` sky/sun/umbra volumes. Added water-tight rolling Bohemian hillside sheets (`horizon_sheets()`) rising smoothly from `z = -12` under the meadow edge to `z = +580..820` at the sky wall plus 50 distant forested slope trees so Floor 2 and Floor 3 sightlines never hit `skybox_mobile_safehouse_twilight`'s black lower hemisphere.
- **Atlas 11 sculpted & wired (`tools/props/yard2.js` — 12 props, 92% packed at 17.5 dots/in):** High Altar Gothic `altarcross`, turned `altarcandle`, gilded crimson `reliquary`; yard `choppingblock` with wedged axe, `sawhorse` with notched log & crosscut saw; farm `goose`, curled sleeping `cat`, Brother Havel's label-eating `goat`, bound oak tonic `mug`, hammered-copper alembic `stillpot` with curved swan-neck pipe; forged-iron hanging `lantern`; and tripod iron `firebasket` braziers. Also moved West Abbey ruin (`tools/atmosphere.py`) to `(165, 1296)` so it clears the Charnel Tower stair rail while keeping all 18 loops `>= 112` wide.
- **Built & verified (`v0.26.1`):** `py tools/layout.py 3d` (18/18 loops `>= 112`), `py tools/greybox.py setup` (**18,365 brushes, 0 problems**), `sync.ps1 map-to-game`, `sync.ps1 to-game` (`158 sculpted props, 613,000 tris, 54 materials`), `sync.ps1 build` (**List 2s, Compile 72s, Light 488s, Link 350s — 0 errors**, `zm_zvonov.ff` 68.6 MB, saved in `D:\Castle Zvonov builds\0.26.1 (2027-01-02 8.45 AM)`), `sync.ps1 built-to-game` (installed in BO3). Updated `tools/paths.py` vertex filter (`abs(v) < 150`, `1e-20` epsilon for rolling-ground zero-height floats) and verified zombies walk on **1,515 of 1,520** ground pieces and reach **98 of 98 places** (including rolling ground, swinging `script_model` doors, and behind the High Table).
- **Left over:** Playtest `0.26.1` in BO3!

## 2 January 2027: handed to Antigravity, partway through 0.26.1

- **Asked for (playing 0.26, pictures):** update the second floor's props and rug, the wardrobe, the books, the council table, green rug, and chandelier, and the solar's west side. Then real doors and windows on every house. Then: wrap up for Antigravity. The user's words are in `docs/PLAN.md`.
- **Done:** the second-floor rugs (`galleryRugs()` in `tools/props/brush.js`, `RUGS` and `rug()` in `tools/gallery.py`), and the rooftop feast's rug.
- **Sculpted, not in the map:** atlas 7 (25 props) and atlas 8 (19 props), all in `tools/props/rooms.js`. `tools/art.py` and `tools/scene.py` already know both atlases.
- **To put them in:** use `a.model("zvonov_<name>", d, w, z, turn)` in `tools/gallery.py` in place of the blocks, keep every `a.block(...)`, and add an `xmodel,zvonov_<name>` line to the zone file for each. x is a prop's front and y its left, in inches.
  - **Wardrobe:** `robestand` has its rail at z 66. Hang `robeking`, `robegreen`, `robecloak`, and `nightshirt` from z 66. Face the King's robe to the front and turn the others 48 to 62 degrees. Then `boots`, `redboots`, `pointyshoes`, `kinghat`, `hoodhat`, `mirror`.
  - **Library:** `bookcase` (108 high, five shelves) and `bookcaselow` (88, four shelves). Shelves are at z 7, 27, 47, and so on. Each holds three of `books1` to `books5` at y 17, 0, and -17, x 1.6. `ladder` leans on the tall one. `books()` in `tools/hall.py` draws the old ones.
  - **Council table:** `counciltable` (200 long, top at 31), with `valley` on it at z 31.
  - **Chandelier:** `candlewheel` is 48 across, so its scale is r / 24. Hang `chain` (24 long) from the ring 30 above it. Keep the candle flames and `LAMPS` in `candle_wheel()` (`tools/village.py`).
  - **Solar and windows:** `loom`, `spinwheel`, `yarnbasket`, `harp`, `cradle`, `screen` (104 wide), `windowseat` (66 wide) with `seatred` or `seatgreen` on it at z 17, `curtainred` and `curtaingreen` (they hang 130 down from the pole), and `stool` in place of every `p7_stool_round_wood`.
  - **Bedrooms and bath:** `fourposter` (its head is at x -48), `cotred`, `cotgreen`, `pelt`, `furthrow`, `bathtub`, `bathtent` (its origin is 60 over the floor), `towelrail`, `basin`.
- **Doors and windows are drawn in three places:** `_wall_building_brushes()` in `tools/greybox.py` (44 x 86 door, 24 x 30 shutters) for the houses against the wall; `shell()` in `tools/village.py` for the shut ones (doors 68 to 84 wide and 112 high, the barn's 148 x 126, windows 26 to 44 wide and 42 high); and the walk-in houses' windows in the same file (44 x 46, or 40 x 46 at the herbalist's).
- **The doors you buy:** `door_leaves()` in `tools/village.py`, two 56 x 116 leaves per house and two 64 x 112 on the walks (`tools/walks.py`). The stock door script (`_zm_blockers.gsc`) also turns a `script_model`, so a sculpted leaf can swing. Put its origin on the hinge, and keep the separate clip brush.
- **Quick drafts:** `http://localhost:8796/?run=props&only=props8&side=1024&just=valley,pelt` sculpts only those into `draft-preview-*.jpg` in under half a minute, and doesn't touch the finished files. Leave out `side` and `just` for the real thing, about two minutes.
- **Checked:** layout (all passed), map builder (20,666 brushes, 0 problems), scripts, and a full trial run of the game art with all 121 props. The rugs and both atlases were looked at in pictures.
- **Left over:** nothing is built. Zombies on the rolling ground and behind the High Table, and every see-through edge, are unproven until Compile.

## 2 January 2027: for 0.26.1, the 12 notes from playing 0.26

- **Asked for (playing 0.26, pictures):** see the rows for 0.26.1 in `docs/PLAN.md`.
- **Ground:** new `tools/hills.py`. The slabs in `tools/atmosphere.py` are gone. Smooth sheets with no `contents` line are ground to walk on. `settle()` lifts everything that stands on them.
- **Painted in the browser (`tools/props/brush.js`):** altar painting, altar cloth, rug, ivy, stains, washing. They're hung as bendy sheets from `SHEETS` in `tools/village.py`. `tools/art.py` makes their materials.
- **Sculpted (`tools/props/`, atlas 6):** two guards, scarecrow, three tubs, two hens, beehive, clay pot. The old guard and the old vines are gone.
- **Nothing floats:** `hung_wrong()` and `lying_wrong()` in `tools/greybox.py` check what hangs and what lies. A one-time search of 16,700 pieces found the rest: portcullis bars and spikes, the brooms, signs, three bows, heaps over the ditch.
- **Also:** `tools/art.py` skips pictures that haven't changed. The browser castle's striped chapel floor was the indoor light starting at exactly floor height.
- **Checked:** layout, map builder (20,706 brushes, 0 problems), scripts, and a trial run of the game art all pass. Pictures from about 60 spots looked at.
- **Left over:** not built, and zombies on the rolling ground and behind the High Table are unproven until Compile.

## 1 January 2027, 11:25 PM: v0.26 — 69 sculpted props, 3 museum oil paintings, flush shields, siege decay & BO3 build

- **Asked for:** Sculpt the South Gate Yard handoff props so they look natural with realistic wood grain, leafy cabbages, heraldic banners/flags, and weathered imperfections; add environmental storytelling & siege decay (blood trails, floor/corner debris, barricades, scaffolds, fences, creeping vines, fallen guards, sacked tavern, wall stains, sunrays, fog); replace the 3D-layered wall painting behind the High Table throne with an aged oil painting matching the portraits; ensure shields never float off walls/columns; add castle-at-night grounding (portcullis teeth, lamp posts, wall-foot drifts/shrapnel, wind-rippling banners); then run the BO3 build.
- **69 sculpted props (`tools/props/`, `tools/art.py`, `zm_zvonov.zone`):** Built and baked five 4096×4096 color + normal atlases (`props`–`props5`, 90–93% packed, 195,870 triangles total across 69 models): toll booth/Matous/stalls/dummies/bells/pies (`props`), shields/Savoy cabbages/woven banners/flags/herbs/tableware/pigeon/quintain/inkwell (`props2`), weathered wheels/toll booth/toll pole/carts/pillory/boards (`props3`), Gothic pews/tables/benches/chairs/chest/throne/spear rack/barrow/candlestick (`props4`), and 10 siege/decay props (`props5`: debris, scatter, barricade, scaffold, fence, vines, burnpile, breach, drape, fallen guard). Guarded zero-length quantized vertex normals in `tools/art.py` `unit()`.
- **3 new aged museum oil paintings (`tools/pictures/`, `tools/village.py`, `tools/hall.py`, `tools/gallery.py`):** Replaced all 3 layered 3D wall tapestries with framed matte oil-on-canvas paintings (`castle-painting`, `hunt-painting`, `bell-painting`) using `t7_cloth_canvas_dirty_01`.
- **Flush shields & castle-at-night polish (`tools/hall.py`, `tools/gallery.py`, `tools/atmosphere.py`, `tools/village.py`, `tools/walk.html`):** Tucked flat-wall shields `-1.1"` into walls, pulled radius-32 column shields to `d=29.2`, tilted fireplace hood shields `-12.5°`; added raised iron portcullis spikes under the 4 main arches, 10 warm wrought-iron courtyard/road lamp posts, wall-foot dirt drifts and breach shrapnel, sculpted outer gatehouse banners, indoor/outdoor blood/stain/puddle decals, volumetric dusk sunrays, and live wind ripple on banners/flags/drapes in `walk.html`.
- **Built & verified:** `py tools/layout.py 3d` (`All checks passed.`, all 18 loops `>= 112`), `py tools/greybox.py setup` (`20,921 brushes, 0 problems`), `sync.ps1 to-game` (`7 paintings, 69 sculpted props, 37 materials`), `sync.ps1 build` (`List 13s, Compile 79s, Light 531s, Link 255s`, 0 errors), saved in `D:\Castle Zvonov builds\0.26 (2027-01-01 11.25 PM)`, copied to game via `built-to-game`, `py tools/paths.py` (`1499 of 1504` ground pieces, **97 of 97 places reachable**).
- **Left over:** Playtest `0.26` in BO3 and review in-game screenshots/feedback for tuning.

## 1 January 2027, 9:00 PM: for 0.26, painted signs and flat rain. The props go to Antigravity

- **Asked for (playing 0.25, pictures):** a strange particle effect in front of the statue; the practice dummies, toll booth, and stalls "look out of place ... the textures, the square edges, they look unfinished". Later: hold off on the dummies, sack, toll-keeper, bells, and stalls, because Antigravity will do those. Finish up and hand over.
- **Rain:** `fx_rain_impacts_lite_lg` sprays out of a surface, and stood on its edge. All six are tipped flat (pitch -90) and sit on puddles. `AMBIENT_FX` in `tools/atmosphere.py` has a pitch now, and `tools/light.py` writes it.
- **Signs:** New `tools/props/` (`letters.js`, `serve.py`, `index.html`, `signs.json`) paints all 88 signs into one 4096 x 2048 picture with our own alphabet. `board()`, `write()`, `rule()`, and `paper()` in `tools/forge.py` fill the list `SIGNS` in `tools/village.py`. `greybox.py` hangs them as flat pictures with two new materials from `tools/art.py`, and `scene.py` and `walk.html` draw the same picture.
- **Checked:** layout, holes, light, scripts, and art checks pass; 23,173 brushes, 0 problems; 108 of 108 robot walks; jump test from 371 spots finds only the known pitch barrel. Pictures from 16 spots looked at.
- **Left over:** Not built, so the signs' see-through edges are untested in BO3. README pictures still show the old lettering. The props: see Handoff in `docs/STATUS.md`. `tools/props/props.js` is a draft that has never been run.

## 1 January 2027, 8:27 PM: v0.25 the sculpted statue, the crown in the portraits, and the build

- **Asked for:** "Add the statue first." Then, on the drafts: it must look like him, keep his beard, ears, and earrings apart, no bell badge on the robe, bigger, higher, finished ears, and no arm through the robe. "Use faded paint." Also: the crown floats on his head in the portraits.
- **Statue:** New `tools/statue/`, a small sculptor that runs in the browser (`py tools/statue/serve.py`, about 70 seconds). It makes the shape, wears the paint off, and writes `king-statue.json` and two 2048 pictures (colour and finer shape). `tools/art.py` turns them into the model `zvonov_king_statue` with three materials (stone, gilt, iron) and smaller versions for far away. 34,231 triangles, 113 tall, on the old pedestal (`_statue()` in `tools/gateyard.py`). The same invisible block around it, 12 higher. The brush-built figure is gone.
- **Lamp:** The cold lamp in front of him is higher and a little brighter, so it reaches his face (`STATUE_LAMP` in `tools/light.py`).
- **Browser castle:** It draws the real model with its pictures, shadow, and lamp. The file went from 3.9 to 5.5 MB.
- **Portraits:** The crown sits on his head in all four (`tools/pictures/king*.png`) and in `docs/images/mad-king*.jpg`.
- **Checked:** Layout, holes, light, and script checks pass; 25,845 brushes, 0 problems. The model went through the Mod Tools' converter and read back with every triangle. 109 of 110 robot walks; the other one was a bad route of mine, straight into the crashed cart. Jump test from 371 spots: only the known pitch barrel. Pictures from every side. Retook five README pictures.
- **Built:** List 5 s, Compile 81 s, Light 482 s, Link 162 s. No errors, and only the two expected warnings. The statue converted at all three sizes (34,231, 13,692, and 4,107 triangles) with both pictures. `tools/paths.py`: zombies can walk on 1463 of 1468 pieces of ground and reach 97 of 97 places. Saved in `D:\Castle Zvonov builds\0.25 (2027-01-01 8.27 PM)` and copied into the game. It's 4.3 GB (0.24 was 4.0).
- **Left over:** Playtest. Three small flaws in `tools/atmosphere.py` are listed in `docs/STATUS.md`.

## 1 January 2027: v0.25 matte oil-on-canvas portraits, full-body Mad King, foggy dusk, lighting moods, and swells

- **Asked for (after playing 0.24 + reviewing Jason Blundell's contest map critique):** Matte oil-on-canvas portraits + proud full-body sword-as-cane portrait; spooky cold wet slightly foggy dusk; area-by-area lighting transitions; subtle elevation changes & breaking long straight flat runs without big layout changes.
- **Portraits:** Repainted `king`, `king_saint`, and `king_torn` as aged 14th-century medieval oil paintings on coarse woven linen (heavy impasto brushwork, craquelure, warm aged varnish, zero gloss). Painted `king_full` (crown-to-boots, right hand on his greatsword like a cane, left on his belt) and placed it in the 4 large gallery spots (`tools/gallery.py`: East Stair wall `106`, Armoury `78`, Library `64`, South Gallery `62`). Un-squashed `1024×1550` copies saved in `docs/images/mad-king.jpg` and `docs/images/mad-king-full.jpg`. Switched `tools/art.py` from `mtl_p7_picture_frame_art_modern_01` (`glass`) to matte woven canvas (`t7_cloth_canvas_dirty_01`, `glossRangeMax: 2`, `specAmount: 0.25`, cloth normal + cotton detail map). Retook `snogomirs-tomb.jpg`, `rooftop-feast.jpg`, and `lords-bedchamber.jpg`.
- **Atmosphere & lighting:** New `tools/atmosphere.py` hooked into `tools/layout.py`, `tools/greybox.py`, `tools/scene.py`, and `tools/light.py`. Switched to `mobile_safehouse_twilight` sky, `zvonov_fog` + `zvonov_fog_crypt` `volume_worldfog` volumes (based on `mp_apartments` so fog EV/inscatter match our dusk exposure), wet damp sheen on `zvonov_cobble_path`, `zvonov_wet_dirt`, and `zvonov_wet_flagstone`, ~35 rain puddles, scorch/moss/footprint/Crypt blood-trail decals, and 51 looping stock FX (packed in `zm_zvonov.zone`). Added `_mood()` per-area lighting colors/contrast, zone probe `brightnessAdjust`, and 7 focal accent lamps (spectral blue-violet PaP, warm altar opening read, golden Bell Tower, green Herbary still, moonlit Graveyard/Charnel, cool statue rim). Added gentle 4–9u walk-over cobbled crowns, 8 Wall Walk duckboards, 2 balcony boardwalks, 2 Crypt flagstone heaves, and 2 off-axis North Abbey cloister ruins (clear of the cabbage garden and Charnel Tower stair). Updated `tools/walk.html` shader to match the cold stormy dusk, wet reflections, low mist, and moody Crypt transition.
- **Checked:** `py tools/layout.py 3d` (`All checks passed.`, all 18 loops `>= 112`, Abbey `L9` narrowed from `432` to `208`), `py tools/greybox.py setup` (`25,901 brushes, 0 problems`, 0 holes), `py tools/check_scripts.py` (exit 0), `tools/art.py` scratch test (`zvonov_fog`, `zvonov_fog_crypt`, `zvonov_day`, `zvonov_sky`, 3 wet ground mats, 4 matte oil paintings), 108 + 6 robot walks (`0 stuck`), 371 jump-test spots (0 real ledge escapes; same indoor `Pitch pot barrel` hop at `Castle F3 sill 3`), and visually inspected `dusk_preview.jpg` and `dusk_check.jpg`.
- **Left over:** User review of the foggy dusk & oil portraits, then build 0.25 for BO3 (or continue with the 3D statue / prototype realism upgrades first).

## 1 January 2027, 5:34 PM: v0.24 the West Herbary Yard, Mad King portraits, and 0.23 fixes

- **Asked for:** "Furnish the West Herbary Yard next"
- **Changed:** `tools/herbary.py` is new. The still and the testers' table stand in the middle, so the loop (L6) goes around them: 144 at its narrowest, from 430. Zombie spawn WB2 moved from under the still to beside the beehives. The wheelbarrow went behind the herb beds. One new torch in the corner with the beds.
- **All signs:** `write()` in `tools/forge.py` puts narrow letters (I, full stop, exclamation mark) in the middle of their space. "FREE DR INKS" looked wrong.
- **Checked:** Layout checks, 25,927 brushes with 0 problems, the script check, 204 probes, every robot walk (14 new ones around the new things), the jump test from 393 spots, a search for gaps somebody could get stuck in, and pictures of everything.
- **Holes (the user's pictures from 0.23):** "Opening the door causes the door frame to become invisible." The gates were fine. Undersides of walls, and the outside of the Charnel Tower underground, were painted `caulk`, which isn't drawn, even where they were in the open: over the tunnel in the Crypt's north wall, and both sides of the opening at the tower's end. `tools/holes.py` found 204 such faces. Walls that don't stand on the ground now have a drawn underside (`greybox.py`), and so do the tops of the round wall towers. 0 left, same number of brushes.
- **Towers and braces (the user's pictures from 0.23):** The bell tower's corner braces stopped 8 short, because no beam ran out to the corners. A search through every slanted beam in the map found more of them, and the real faults are fixed. The round south towers' posts moved from the middle of the opening to its sides (`tower_posts()`). The two eight-sided towers at the top of the stairs have a flat stone wall with an arch across the opening (`stair_arches()`), and the stair's rail stops where the arch starts.
- **Checked again:** 25,978 brushes, 0 problems, all layout, script, and light checks, 119 robot walks (11 new ones through the four towers), and the jump test from 389 spots.
- **Mad King portraits and rename:** Renamed Lord Slavomil to Snogomir, the Mad King everywhere players see him (old changelog/log history untouched). Hung 3 painted versions (`king`, `king_saint`, `king_torn` in `tools/pictures/`) inside `p7_picture_frame_fancy_05` across all 15 spots (`portrait()` scales depth and margins by `k` so edges tuck cleanly into the wood; carriage window portrait tucked behind its curtains and bars). Browser `v_frame` got a solid wooden back and thin antique gold inner edge (`#d4a644`). Retook the 4 README pictures (`snogomirs-tomb.jpg`, `rooftop-feast.jpg`, `statue.jpg`, `lords-bedchamber.jpg`). Re-checked everything: 25,803 brushes with 0 problems and 0 holes, `tools/check_scripts.py` passed, `tools/art.py` scratch test produced 3 paintings and `zm_zvonov.gdt`, 108/108 `walk.js` routes + 6/6 rooftop tower-entrance walks passed with 0 stuck, and 389 jump-test spots had 0 ledge escapes (1 indoor hop onto the `Pitch pot barrel` at `Castle F3 sill 3`, behind the `480..580` window clip).
- **Built:** List 6 s, Compile 82 s, Light 486 s, Link 147 s. No errors; all 3 painting images (`i_zvonov_king`, `i_zvonov_king_saint`, `i_zvonov_king_torn`) and `p7_picture_frame_fancy_05` converted cleanly. Only the 2 expected harmless warnings (`NavVolume generation is skipped`, `SN-DBS is not installed`). `tools/paths.py`: zombies can walk on 1434 of 1439 pieces of ground and reach 97 of 97 places. Saved in `D:\Castle Zvonov builds\0.24 (2027-01-01 5.34 PM)`, copied into the game (`en_zm_zvonov.ff`, `en_zm_zvonov.xpak`, `zm_zvonov.ff`, `zm_zvonov.xpak` all match), and `usermap.info` updated to `Castle Zvonov 0.24`.
- **Left over:** Playtest 0.24 in the game (West Herbary Yard, Mad King portraits front and side, `LORD SNOGOMIR` statue, fixed Crypt gate holes, bell tower braces, open round tower entrances, stair archways, and frame rate).

## 1 January 2027, 3:03 PM: v0.23 new roofs, greener yards, and the East Stables

- **Asked for:** Redo the other roofs to match the Bell Tower and the Charnel Tower. Flowers, weeds, flower beds, debris, and yard clutter "like clotheslines, outhouses, etc." in the bare yards. Speed Cola "is in the middle of the street". Before that: "Start the East Stables".
- **Changed:** `tools/roofs.py` makes every roof on the towers and wall houses now, and the old slate roofs are gone from `scene.py`, `greybox.py`, and `castle.py`. `tools/yards.py` adds 28 grass patches, 1,467 stock plants, and 25 things you can't walk through. Speed Cola went from the street to the wall beside the Herbalist's House. `tools/stables.py` is the East Stables Yard, made earlier on its own branch.
- **Grass in the game:** The patches are sheets with the Mod Tools' soft-edged grass (`t7_grass_crab_low_sparse_green_blend`). They fade out into the dirt and stop at the cobbles and the ditch. Before this, only the browser castle had green patches.
- **Checked:** Layout checks (no loop got narrower than in the stables version), 24,725 brushes with 0 problems, 180 torches, 204 probes, the script check, 124 robot walks (16 new ones around the clutter), the jump test from 393 spots, and pictures of every new thing.
- **Seen, not changed:** In the browser castle, the low wall along the Wall Walk is speckled behind the Millhouse and across from it. It did that before 0.23 too. It's how the browser draws sunlight at a shallow angle.
- **Built:** List 5 s, Compile 72 s, Light 446 s, Link 163 s. No errors. Two harmless warnings about the far-away versions of `p7_log_wood_pile_02` and `p7_foliage_grass_dry_03`. Zombies reach 97 of 97 places. Copied into the game, and every file matches the build.
- **Left over:** The playtest, above all the frame rate with the plants.

## 1 January 2027, 2:26 PM: v0.22.2 lower ledges, and an arch by Juggernog

- **Asked for:** Ledges 2 blocks high instead of 3, "so i can shoot down at zombies on the lower floor", for all ledges. By Juggernog: extend the wall across so the beams have bearing, cover the floorboards above it, and "make an archway like the others around the map".
- **Changed:** `LEDGE = 32` in `tools/castle.py` sets every ledge now (they were 44 to 54). The wings' inner wall is 32 thick instead of 16, which covers the edge of the boarded ceiling, and it has an arch 160 wide (`WING_ARCH` in `tools/layout.py`). Both wings. A heavy beam crosses the way into each corner tower on both floors. The ground-floor joists reach their beams, and the ones over Doors 5 and 6 stop at the stone. Banners, flag strings, and the name sign came down with the ledges.
- **Left as they were:** The castle windows on floor 2. They look out onto the balcony at the same height, so there's nothing below to shoot at.
- **Found:** You can jump 39 high, so a 32-high ledge needs an invisible wall above it. The stairs and the bell tower had none, and on the balcony it sat a hair behind the stone at 8 corners. All closed.
- **Checked:** Layout checks (no loop got narrower), 20,751 brushes with 0 problems, every beam end, 108 robot walks (4 new ones through the arches), a robot that sprints and jumps at the ledges from 393 spots, the script check, and pictures.
- **Built:** List 7 s, Compile 64 s, Light 463 s, Link 104 s, no errors. `tools/paths.py`: zombies reach 97 of 97 places. In the game, and the game's copy matches the build file for file.
- **Left over:** The user's three notes from walking around in 0.22.1 (roofs, bare yards, Speed Cola). They're in `docs/PLAN.md`.

## 1 January 2027, 1:38 PM: v0.22.1 10,000 points for testing

- **Asked for:** "can you quickly change it so i start with 10000 points so i can buy all doors to test?"
- **Changed:** One line in `usermap/scripts/zm/zm_zvonov.gsc`: `level.player_starting_points = 10000`, below `zm_usermap::main()`. Stock `_zm.gsc` sets it to 500 in there, and `_zm_stats.gsc` gives it to each player once they've joined. It comes out again before 1.0.
- **Good to know:** All 25 doors together cost 23,000. 10,000 is enough for the whole test route (front door, drawbridge, Forge, Crypt, and up to the roof cost 5,250).
- **Built:** Only a script changed, so only List (7 s) and Link (29 s) ran, in a side folder, on 0.22's finished map and light. No errors. Copied into the game.
- **Version:** `0.22.1` (1 January 2027, 1:38 PM).
- **Left over:** The playtest itself.

## 1 January 2027, 1:31 PM: v0.22 the South Gate Yard

- **Asked for:** "Furnish the South Gate Yard next."
- **Changed:** New `tools/gateyard.py`. Lord Slavomil's statue in the middle with a crashed cart beside it, Matous the toll-keeper's booth and price board, a heap of goods he took, two loaded carts in the queue, a bell stall and a pie stall, hay and a trough, a pillory, the guards' bench and training corner, two banners, and a notice board. The paths in `tools/ground.py` curve around the statue, and the yard's loop and the ring around the castle go around it too. Three new torches in the dark corners. `tools/forge.py` can write numbers now.
- **Story:** From `START.md`: Matous is dead and still charges for every gate, and Slavomil is vain. New: everybody tried to leave at once, and nobody could pay.
- **Found:** The price board first said gates cost 750, but the side gates of this yard cost 1000. It shows the real prices now: castle 750, yards 1000, leaving 1250. If a door's price changes, change `_prices()` too.
- **Checked:** Layout checks (the yard's loop is 192 wide at its narrowest; it was 432 when the yard was empty), the width of the way to 11 spots compared with 0.21, 20,684 brushes with 0 problems, the same light coverage in every yard, a robot walk of 91 paths in the browser castle (10 new ones in this yard), and pictures from about 40 spots. `tools/paths.py` read the built map: zombies can reach 97 of 97 places it looks at.
- **Built:** List 8 s, Compile 66 s, Light 445 s, Link 93 s, with no errors. Copied into the game.
- **Version:** `0.22` (1 January 2027, 1:31 PM).
- **Left over:** Playtest. Next is the area the user picks.

## 1 January 2027, 1:18 PM: v0.21 the top of the castle

- **Asked for:** "Furnish the top".
- **Changed:** New `tools/rooftop.py`. The feast for the bell's first ringing at the north end, strings of flags and banners on the bell tower, a great crossbow in the east wing with six bolts stuck in the tower, a treadwheel crane, a beacon in the west wing, straw targets by Deadshot, stones and arrows, washing by the east stairs, a count of the rings on the tower's west side, and something in each of the six tower tops. In `tools/belltower.py`, the clapper is gone and the bell's rope is cut.
- **Story:** From `START.md`: Lord Slavomil's big day, and the bell that won't stop. New: what everybody tried afterwards (a crossbow, a crane, a saw, ropes, mattresses, a beacon), and who took the blame.
- **Found:** In 0.20 I told the user the bell never had a clapper, but it did: I'd only searched the code for the word, and that part has no name there. It's really gone now. The washing line first stood by the north wall, where it left about 30 between it and the corner of the east stairs, so it moved to the stairs' own wall. Red paint on dark wood was hard to read, so signs have white boards now. The first build finished, but Link said the stock basket `p7_basket_wicker_01` asks for something the Mod Tools don't have. I swapped it for `p7_cai_basket_reed_b` and built it again. The first build is still saved, but it was never in the game.
- **Checked:** Layout checks (the rooftop loop is 317 wide at its narrowest; it was 336), the width of the way to 18 spots on the roof compared with 0.20, 18,917 brushes with 0 problems, a robot walk of 81 paths in the browser castle (12 new ones on the roof), and pictures from about 35 spots. `tools/paths.py` read the built map: zombies can reach 97 of 97 places it looks at.
- **Built:** List 4 s, Compile 66 s, Light 485 s, Link 95 s, with no errors. Copied into the game.
- **Version:** `0.21` (1 January 2027, 1:18 PM).
- **Left over:** Playtest. Next is the area the user picks.

## 1 January 2027, 12:38 PM: v0.20 the Forge, where the bell was cast

- **Asked for:** "Furnish the Forge".
- **Changed:** New `tools/forge.py`. A bell furnace and a real casting pit in the middle of the yard, an open smithy, a waterwheel and trough on the mill, a clay shed, the bell founder's notes and desk, and barrels of pitch. Two of the three closed buildings (the Foundry and the Smelter) are gone: the smithy and the shed stand there now. Double Tap moved beside the waterwheel, and the three cobblestone paths and two loops go around the pit.
- **Story:** From `START.md`: Zdislava's angry notes in the forge. New: she took the clapper out of the bell, so now it hangs in her smithy, and the bell still rings. (This note first said the bell never had one. That was wrong: it did, until 0.21.)
- **For later:** The waterwheel stands still with its water shut off, ready for the power quest. The pitch doesn't burn.
- **Found:** The first layout left only about 70 between the furnace and the mill, but the loop check said 112 because it only measured straight across. It measures at an angle too now. The furnace and pit moved towards the castle, the mill got shallower, and the first build was stopped before it was saved. `tools/paths.py` reads the last compiled map, so running it before Compile was done gave 0.19's answer. Ran it again on the new map.
- **Checked:** Layout checks (the Forge's loop is 136 wide at its narrowest; it was 432 when the yard was empty), 17,241 brushes with 0 problems, light boxes in every yard compared with 0.19, a robot walk of 69 paths in the browser castle (9 new ones in the Forge), and pictures from about 25 spots. `tools/paths.py` read the built map: zombies can reach all 97 places it looks at.
- **Built:** List 6 s, Compile 53 s, Light 411 s, Link 115 s, with no errors. Copied into the game.
- **Version:** `0.20` (1 January 2027, 12:38 PM).
- **Left over:** Playtest. Next is the area the user picks.

## 1 January 2027, 12:07 PM: v0.19 the Crypt is furnished

- **Asked for:** "just move on": skip the playtest for now and furnish the next area, the Crypt.
- **Changed:** New `tools/tombs.py`. Stone ribs under the ceiling and two new pillars, the bell furnace around Pack-a-Punch, five tombs along the west wall, Lord Slavomil's own unfinished tomb, a sorting table, a Dance of the Dead painting, a bone wall, shelves of the dead, a gravedigger's corner, and 16 grave slabs. The barrels and crates stayed.
- **Story:** From `START.md`: the silver ran out, so Zdislava had to melt down the grave goods. Matous the toll-keeper has broken out of his tomb, and Dorota leaves the dead their supper.
- **New material:** `zvonov_soot`, our own black, for the open grave, the furnace, and empty coffins. The Crypt's dark stone looked the same as the floor.
- **Found:** The new pillar tops swallowed four torches, so those hang lower now. The browser castle drew rolled-over bones pointing the wrong way; fixed in `tools/scene.py`.
- **Checked:** Layout checks (the Crypt's loop is still 224 wide), 16,501 brushes with 0 problems, a robot walk of 60 paths in the browser castle (11 new ones in the Crypt), and pictures from about 35 spots. `tools/paths.py` read the built map: zombies can reach all 97 places it looks at.
- **Built:** List 4 s, Compile 53 s, Light 454 s, Link 96 s, with no errors. Copied into the game.
- **Version:** `0.19` (1 January 2027, 12:07 PM).
- **Left over:** Playtest. Next is the area the user picks.

## 1 January 2027, 11:35 AM: v0.18 the gallery is furnished

- **Asked for:** "Furnish the gallery": the second area of furnishing the castle one at a time.
- **Changed:** New `tools/gallery.py`. Carved screens and a double bookcase divide the open floor into a bedchamber, a library, and a solar, with a council table in the middle. 8 small rooms: bath, star room, children's room, games room, wardrobe, watchmen's room, armoury, and trophy room. `tools/hall.py` shares its fireplace, lord's chair, bookcase, reading stand, and tapestry with it.
- **Story:** Lord Slavomil's "vain portraits everywhere" from `START.md`. The dead have crossed out some of them, and the children drew what they saw.
- **Moved:** Spawns F2_3 and F2_4, clear of the furniture. The plain Royal Banquet Table is gone.
- **Found:** A bookcase narrowed the gallery's training loop to 96, a reading stand closed a gap, and there were two strips behind furniture that nobody could reach. All fixed: the loop is 112 wide, the same as before.
- **Checked:** Layout checks, 14,885 brushes with 0 problems, a robot walk of 49 paths in the browser castle (12 new ones in the gallery), and pictures from about 35 spots. `tools/paths.py` read the built map: zombies can reach every place it looks at.
- **Built:** List 6 s, Compile 50 s, Light 427 s, Link 132 s, with no errors. Copied into the game.
- **Version:** `0.18` (1 January 2027, 11:35 AM).
- **Left over:** Playtest. Next is the area the user picks.

## 1 January 2027, 9:01 AM: v0.17 the Great Chapel Hall is furnished

- **Asked for:** "Start with the hall": the first area of furnishing the castle one at a time.
- **Changed:** New `tools/hall.py`, a chapel and a feast hall in one, plus six small rooms around it. The bell of Zvonov is the sign on the banners, shields, and altar. Three new looks in `art.py`: brass, silver, and gold thread. The altar's old cross and candles moved there from `scene.py` and `greybox.py`.
- **Story:** The bell founder's corner has the clay mould, silver, and grave goods, and the old lord's tomb by the Crypt stairs has been robbed.
- **Moved:** The hall's north-west torches, around the tapestry. Loop G's hall leg, 48 west, clear of the benches.
- **Found:** A basin stood in the guard room's doorway, and a fallen bench left a gap too tight to walk through. Both moved.
- **Checked:** Layout checks, 13,117 brushes with 0 problems, a robot walk of 37 paths in the browser castle (9 new ones in the hall), and pictures from about 20 spots. `tools/paths.py` read the built map: zombies can reach all 97 places it looks at.
- **Built:** List 8 s, Compile 44 s, Light 534 s, Link 344 s, with no errors. Copied into the game.
- **Version:** `0.17` (1 January 2027, 9:01 AM).
- **Left over:** Playtest. Next is the area the user picks.

## 1 January 2027, 2:57 AM: v0.16 bell tower, Charnel Tower, covered walks & a bigger village

- **Asked for:** "Start on 0.16" (round stair tower for the Crypt, covered upper walkway, more choke points). Added along the way: ground that looks different from the walls, with curved cobblestone paths; low walls that slope along with the stairs; a bigger, uneven Village; a better bell tower to go into, with the bell where it was; and a ditch and drawbridge that make sense. The bell tower pictures were for inspiration only.
- **Changed:** New `tools/belltower.py`, `tools/walks.py`, and `tools/ground.py`. The land by the gate is shaped now, so the ditch has banks and ends. New limewash and straw looks in `art.py`. The script links the 4 new doors' areas.
- **Moved:** M8A7 (to the outside of the bell tower). The old bell pavilion and the plain stairs from the North Abbey Yard to the Crypt are gone.
- **Found:** Compile turned down the first build because two pillars had too many corners, and the second because walk-through round pieces count too. A test walk found three Village lanes running into a barn, a tree, and a trough, which the layout check had missed. Light boxes stuck out of the two round towers, and fixing that put two light probes in the same spot, which left the third build waiting at an error window. All fixed, and the checks look for the corners, lanes, and doubled probes now. `sync.ps1 build` also stops by itself if Light gets stuck. The fourth build finished, but `tools/paths.py` showed that an upside-down invisible wall kept everyone out of the bell tower, so it was fixed and built again. That build is saved too, as the earlier of the two 0.16 folders: don't use it.
- **Also:** One stock skull caused an error in Link, so the shelves use the other one. `tools/paths.py` can read a path file that starts at any byte.
- **Checked:** Layout checks, 12,135 brushes with 0 problems, a robot walk of 28 paths in the browser castle, including every Village lane, and pictures from about 20 spots. `tools/paths.py` read the built map: zombies can reach all 97 places it looks at.
- **Built:** List 10 s, Compile 42 s, Light 462 s, Link 116 s, with no errors. Copied into the game.
- **Version:** `0.16` (1 January 2027, 2:57 AM).
- **Left over:** Playtest. Next is furnishing the castle, one area at a time.

## 1 January 2027, just after midnight: v0.15 main gate, village & walk-in houses

- **Asked for:** With 9 screenshots of another game as inspiration only: a drawbridge, buildings to go into (with doors to buy and a perk in a couple), a wooden wall around anything outside, stairs up to the battlements, choke points, full-length ceiling beams, nicer roofs, and furniture.
- **Changed:** New `tools/village.py` holds the gate, drawbridge, village, houses, and furniture once, and both the game map and the browser castle draw from it. The flat part of the south wall is wider. Beams are laid out by room (`BAYS` in `layout.py`) instead of by floor piece. New cloth colours in `art.py`. The script shows the bridge's chains once it's down.
- **Moved:** Stamin-Up (wall walk to Bell Tavern), Mule Kick (to the Brewhouse), West Yard mystery box (to the Herbalist's House), Door 18 (into the gatehouse), one West Yard spawn. Three solid buildings outside the south wall and the old Brewmaster's Tavern are gone.
- **Faster checks:** The layout check takes 5 s instead of 12, and the map check 12 s instead of 20. Corners differ by at most 0.001 units in 4 of 8,641 blocks (rounding).
- **Checked:** Layout checks (each house is shut off until its door is bought), 8,808 brushes with 0 problems, every prop and texture packed, and a robot walk in the browser castle through the whole gate loop and into all 4 houses. New `tools/paths.py` read the built map: zombies can reach all 77 places it looks at.
- **Built:** List 8 s, Compile 32 s, Light 460 s, Link 239 s, with no errors. Copied into the game.
- **Version:** `0.15` (1 January 2027, 12:44 AM).
- **Left over:** Playtest. Next is 0.16: the Crypt's round stair tower, the covered upper walkway, and more choke points.

## 31 December 2026, night: v0.14 torches & steady light

- **Asked for (after playing 0.13):** Two screenshots taken side by side looked like different times of day. Fix the lighting, and add realistic torches on the walls.
- **Found:** Treyarch's default day lets the picture brighten by 15 stops, our lamps had no `stops` so the sun drowned them out, and the probes covered only tiny boxes, so most rooms were lit by the open sky.
- **Changed:** New `tools/light.py` (sun, sky, 136 torch spots that snap to the walls, 173 probe boxes that fill every room) and `tools/art.py` (our own torch model and flame, made in the Mod Tools by `to-game`). The 33 old lamps are gone. The browser castle has the torches in the same spots, instead of braziers.
- **Also:** The layout loads in 4 s instead of 34, and the map check takes about 20 s instead of 34, with the same results.
- **Checked:** Layout checks, 7,198 brushes with 0 problems, every torch has stone behind it and nothing in its way, a preview of the real map's light from 157 spots (no dark rooms, and under 2 stops of change when turning around), and the browser castle with no errors. All torches, flames, and probes are in the compiled map.
- **Built:** List 5 s, Compile 32 s, Light 411 s, Link 96 s, with no errors. Copied into the game.
- **Version:** `0.14` (31 December 2026, 11:20 PM).
- **Left over:** Playtest. A few hidden triangles under the torch's handle have a stretched texture.

## 31 December 2026, night: v0.13 balcony arches, Crypt entrance & clutter

- **Asked for (after playing 0.12):** Build the balcony's stone over the end of the wood and down to the ground, with archways all the way around. Fix the Crypt gate going up through floor 2 and the wall that didn't line up with the walkway. Remove the column beside it. Swap the Crypt's big cubes for clutter like barrels.
- **Changed:** `arcade()` in `castle.py` builds the arches, and `PORCHES` gives the south door and both north corners a flat front. The braces and long beam under the balcony are gone. Door 13 and its stairs moved 48 east. Doors 12 and 13 sink 156 into solid stone. `PROPS` in `layout.py` holds the stock barrels, crates, sacks, and candles.
- **Moved to make room:** Power switch 52 east, West Yard mystery box 48 east, one Crypt spawn, and 7 test routes.
- **Checked:** Layout checks, 7,198 brushes with 0 problems, no gaps in the balcony floor, both sunk gates fully inside stone, the real `.map` drawn with the real textures and models, and the browser castle with no errors.
- **Built:** List 8 s, Compile 27 s, Light 47 s, Link 91 s, with no errors. Copied into the game.
- **Version:** `0.13` (31 December 2026, 9:02 PM).
- **Playtest:** The user said it "seems to run fine".
- **Left over:** The altar and banquet table are still simple boxes.

## 31 December 2026, night: v0.12 stray blocks, power switch, textures & houses

- **Asked for (after playing 0.11.1):** Remove the mossy cubes and other random blocks, put the power switch on a wall, fix the castle's textures, and make the houses mostly wood with a couple of stone ones.
- **Found:** The blocks were `STRUCTURES` props that `greybox.py` only drew as plain boxes. The house "stone" and plaster were almost flat colours. `find_textures.py` looked in the wrong folder, so it found 4 materials instead of 5,612.
- **Changed:** Five courtyard props removed in both castles. Switch on the Forge's north wall. New `TEXTURES`, roof tiles and wood grain that follow the shape (`rows`, `_timber`), and framed houses with doors, shutters, and eaves (`_wall_building_brushes`).
- **Checked:** Layout checks, 6,820 brushes with 0 problems, the real `.map` drawn with the real textures before building, and the browser castle with no errors. All 22 textures are in the compiled map.
- **Built:** List 8 s, Compile 26 s, Light 46 s, Link 96 s, with no errors. Copied into the game.
- **Version:** `0.12` (31 December 2026, 8:22 PM).
- **Left over:** Playtest. The altar, banquet table, and Crypt tombs are still simple boxes.

## 31 December 2026, evening: folder move & v0.11.1 built in BO3

- **Asked for:** Make `C:\maps\Talmberg` the castle's only folder, then build 0.11.1.
- **Folder:** Practice project moved to `C:\maps\Talmberg-practice`. Castle copied in, all 166 files matched by hash, old folder sent to the Recycle Bin.
- **Found:** The old folder had an unfinished, different 0.4 (props and dusk lighting) that was never pushed. It's saved on the local branch `local-0.4-busier-castle`. The Mod Tools had the same 0.4 map, and `greybox.py setup` would have kept its sunset sky, so 0.11.1's own `map/zm_zvonov.map` was used instead.
- **Built:** List 18 s, Compile 27 s, Light 53 s, Link 84 s, with no errors. Saved in `D:\Castle Zvonov builds` and copied into the game, where every file matches the build.
- **Version:** `0.11.1` (31 December 2026, 6:53 PM).
- **Left over:** Playtest: balcony frame rate, zombies on the balcony and stairs, and all 19 gates.

## 1 January 2027: v0.11.1 getting ready to build in BO3

- **Asked for:** Get 0.11 ready for Black Ops III.
- **Found:** The PC steps left out `map/zm_zvonov.map`, which changed after 0.3 (bigger, deeper sky and a new start). Also 188 worn stones with folded corners, 5 of them with a side that had no area.
- **Changed:** `worn_block` in `tools/castle.py` rounds each level after moving it in. `greybox.py` checks for sides with no area and sliver corners. New build steps in `docs/STATUS.md`.
- **Checked:** Layout checks, 6,376 brushes with 0 problems, every spawn and start on a floor, clear of walls, and in its own zone. All textures and stock prefabs were already in 0.3, which compiled. Running `greybox.py setup` on the 0.3 main map gives exactly the current one. Browser castle opens with no errors.
- **Left over:** Everything in the Mod Tools: script check, compile, and playtest.

## 31 December 2026: v0.11 timber framing

- **Asked for:** Beams under the wooden planks, based on real architecture, because the floors looked unsupported from below.
- **Changed:** `tools/castle.py` got `balcony_frame`, `joists`, and `indoor_frame`. `layout.py` collects them as `TIMBERS` and `BRACES`, drawn by both `scene.py` and `greybox.py`. The old stepped stone brackets are gone.
- **Checked:** Layout checks, 6,376 brushes with 0 problems, views from below in the browser, and the browser play-test.
- **Version:** `0.11` (not compiled in BO3 Mod Tools yet).

## 31 December 2026: v0.10 round arches & iron gates

- **Asked for:** Rounded archways on every opening in the castle walls instead of square ones, and iron gates instead of wooden doors.
- **Changed:** `tools/castle.py` got `arch`, `wall_arches`, and `gate`. `layout.py` collects them as `ARCHES`, with `door_arch` setting every doorway's height, and both `scene.py` and `greybox.py` draw from them. The script and door types are unchanged.
- **Checked:** Layout checks, 5,931 brushes with 0 problems (including that every gate's trigger is visible between the bars), and the full browser play-test.
- **Version:** `0.10` (not compiled in BO3 Mod Tools yet).
- **Left over:** In BO3, check if shooting zombies through closed gates feels too strong, and check frame rate, since gates no longer block the view.

## 31 December 2026: getting ready for Der Eisendrache textures

- **Asked for:** Use Der Eisendrache textures on the castle walls, castle floors, and ground in the BO3 version.
- **Changed:** Added `tools/find_textures.py` (read-only, lists matching materials in the Mod Tools) and made every surface in `greybox.py` swappable through `tools/textures.json`. The map itself is unchanged.
- **Checked:** Default map comes out identical. A trial swap changed the walls, and the finder worked on a small made-up asset file. It hasn't run on a real Mod Tools folder yet.
- **Left over:** Run the finder on the PC. Whether the Mod Tools include Der Eisendrache textures isn't confirmed.

## 31 December 2026: v0.9 rounded & weathered stone

- **Asked for:** Round off the sharp edges on the stone, and make it look more natural and more weathered. Bigger design decisions wait until the user has walked the map on PC.
- **Changed:** `tools/castle.py` got `soften`, `merlons`, `footings`, `worn_block`, and `rock`. `layout.py` collects them as `WORN_STONE`, which both `scene.py` and `greybox.py` draw. New stone surface in `walk.html`. BO3 outer towers are 16-sided instead of square.
- **Checked:** Layout checks, 4,814 brushes with 0 problems, and the full browser play-test again.
- **Version:** `0.9` (not compiled in BO3 Mod Tools yet).
- **Left over:** Compile on PC and check frame rate. If it's low, thin out `WORN_STONE` first.

## 31 December 2026: v0.8 curved castle & wrap-around balcony

- **Asked for:** A second-floor balcony that wraps around the outside, and a more intricate castle shape with curves and corners instead of rectangles.
- **Changed:** Added `tools/castle.py`, which holds the castle's outline as overlapping convex shapes and works out walls, floors, windows, balcony, roofs, and trim from them. `layout.py`, `scene.py`, and `greybox.py` now build from it, and the old duplicate floor code is gone. Courtyard zone volumes stop at Z 240 under the balcony so it counts as floor 2. Bailey dividers are trimmed to 240 underneath it. `walk.html` got stacked-floor zombie paths, touch controls, and an overview camera.
- **Checked:** Layout checks and 3,176 brushes with 0 problems. In a real browser: a full balcony lap, all archways, stairs and castle doors, jumping at every railing, and zombies reaching the player on all levels.
- **Version:** `0.8` (source & `docs/castle-3d.html` ready; not compiled in BO3 Mod Tools yet).
- **Left over:** Compile and playtest on PC. Watch zombie pathing on the balcony and frame rate there.

## 31 December 2026: v0.7 Holy Roman Great Chapel Hall, open atrium balcony & Crypt B1 basement

- **Asked for:** Move the Crypt into a basement underneath the castle, reshape the central castle into a big open Holy Roman Great Chapel Hall with sweeping staircases on both sides, and make the mobile HTML viewer much clearer to see inside the castle.
- **Changed:** Rebuilt `tools/layout.py` around a 4-level central castle (`Crypt Basement B1 Z=-128`, `Great Chapel Hall F1 Z=64`, `Triforium Gallery F2 Z=256` with a `640 × 512` open central Atrium well looking straight down into the nave, and `Belfry Crown F3 Z=448` + `Z=960` Bell Tower spire). Removed the central core pillar from F1/F2, added a raised High Chapel Altar and 4 colonnade piers, placed twin grand staircases hugging both the West and East walls (`F1→F2→F3`), and wired two power-locked Crypt cellar staircases (`Door 12` from North Abbey Yard, `Door 13` from inside Chapel Hall F1) down to `Pack-a-Punch` in `B1`. Updated `tools/scene.py`, `tools/walk.html` (full negative-Z physics/pathfinding + hillside Crypt pit cutout), `tools/greybox.py` (**1,145 brushes, 0 problems**, 4-level stacked `info_volume`s, Atrium balustrade clips, B1 Crypt lights, skybox deepened to `Z=-256`), `usermap/scripts/zm/zm_zvonov.gsc` (19 doors), `docs/castle-map.svg`, `docs/LAYOUT.md`, and `docs/castle-3d.html` (`node --check` passed).
- **Version:** `0.7` (source & `docs/castle-3d.html` ready; not compiled in BO3 Mod Tools yet).
- **Left over:** Upgrade mobile HTML viewer with an Architectural Cross-Section & Castle-Only Front-Wall Cutaway, then pull & compile `Castle Zvonov 0.7` on PC.

## 31 December 2026: v0.6 grand 3-story central castle & inner/outer wall villages

- **Asked for:** Replace the middle clutter with a large three-story castle with turrets and towers in the center, add wall-hugging buildings around the inside of the wall just like the outside, spawn inside the castle, and require buying doors to get outside to the power switch.
- **Changed:** Rebuilt `tools/layout.py` around a `1,536 × 1,152` 3-story central stone castle (`start_zone` F1 `Z=64` spawn, `keep_f2_zone` F2 `Z=256`, `keep_f3_zone` F3 `Z=448`) with 4 corner turrets (`Z=824`), 2 South Barbican towers (`Z=672`), central Bell Tower spire (`Z=960`), 4 offset interior grand staircases, 6 exterior bailey/crypt yards connected by radial arched dividers, **14 solid inner-wall buildings** inside `OVAL_IN` + **14 scenic outer-wall buildings** outside `OVAL_OUT`, Power Switch outside in `SW Forge & Mill`, and a true 3D multi-layer walkability/flood-fill checker. Upgraded `tools/scene.py`, `tools/walk.html` (Z-aware spawn, jump keys, and HUD), `tools/greybox.py` (**1,087 brushes, 0 problems**, stacked `info_volume`s for F1/F2/F3), `usermap/scripts/zm/zm_zvonov.gsc` (18 doors), `docs/castle-map.svg`, `docs/LAYOUT.md`, and `docs/castle-3d.html` (`node --check` passed).
- **Version:** `0.6` (source & `docs/castle-3d.html` ready; not compiled in BO3 Mod Tools yet).
- **Left over:** Inspect v0.6 in the mobile viewer or walk `docs/castle-3d.html`, pull on PC, run `sync.ps1 to-game` → `sync.ps1 build` → `sync.ps1 built-to-game`, and playtest.

## 31 December 2026: v0.5 expanded fortress, connected archways & 14 exterior buildings

- **Asked for:** Make the castle feel more connected, expand the outer walls so space isn't scarce, eliminate all free-standing walls (using overhead archways above doors and between walls), and creatively scatter small buildings attached around the outside of the outer wall.
- **Changed:** Expanded all 4 concentric oval rings in `tools/layout.py` by `+256` (`4,576 × 4,000` outer footprint, `GX=-2560, GY=-2240`), grew to **19 doors** and **12 stairs** (added power-locked West Crypt Gate Door 17 for all 4 cardinal Wall Walk entries, Toll↔Forge Door 18 for a 4-way central hub, and indoor Chapel↔Great Hall Door 19), connected every keep perimeter and Stables barn wall with overhead stone archways (`kind="arch"`) or oak timber beams (zero free-standing walls), and added **14 named medieval exterior buildings** (`OUTER_BUILDINGS`) hugging `OVAL_OUT` between the 8 bastion towers. Updated `tools/scene.py`, `tools/greybox.py` (**949 brushes, 0 problems**, expanded skybox `±2880 × -2560..2688`, 12 updated interior lights), `usermap/scripts/zm/zm_zvonov.gsc` (Doors 17–19 wired), `docs/castle-map.svg`, `docs/LAYOUT.md`, and `docs/castle-3d.html` (`node --check` passed).
- **Version:** `0.5` (source & `docs/castle-3d.html` ready; not compiled in BO3 Mod Tools yet).
- **Left over:** Walk `docs/castle-3d.html` (or mobile HTML progress viewer), pull on PC, run `sync.ps1 to-game` → `sync.ps1 build` → `sync.ps1 built-to-game`, and playtest.

## 31 December 2026: v0.4 concentric double wall, inner ring & expanded rooftops

- **Asked for:** Keep center buildings inside the castle walls with a back-side walkable inner ring, add an exterior oval wall framing a full 360° narrow elevated walkway between the two walls (to tweak/block later), and add more roofed indoor buildings. Also made `Snogaroni/castle-zvonov` public, invited `AlexSteveTrif`, and added `CLAUDE.md` + `.claude/commands/wrap-up.md`.
- **Changed:** Rebuilt `tools/layout.py` around 4 concentric half-step rotated 24-segment oval rings (`OVAL_IN`, `OVAL_MID_IN`, `OVAL_MID_OUT`, `OVAL_OUT`), 16 doors (added Doors 14–16), 10 stairs, 44 spawns (8 around 360° Wall Walk), and 12 loops (`L8` Wall Walk `11,046u` / `160w`, `R` Inner Bailey ring `9,898u` / `112w`). Updated `tools/scene.py`, `tools/walk.html` (exact convex-polygon collision, 12 indoor lighting boxes, double-ring minimap), `tools/greybox.py` (794 brushes, 0 problems, grouped `info_volume` per zone, 10 expanded rooftops, 3 cardinal gatehouses, 12 interior lights), and `usermap/scripts/zm/zm_zvonov.gsc` (Doors 14–16 + fixed Door 12 argument order).
- **Version:** `0.4` (source & `docs/castle-3d.html` ready; not compiled in BO3 Mod Tools yet).
- **Left over:** Walk `docs/castle-3d.html` (or mobile HTML progress viewer), run `sync.ps1 to-game` + `build` + `built-to-game` on PC, and send notes on where to block off or tweak the Wall Walk.

## 30 December 2026, night: self-tracking project setup

- **Asked for:** Set up Alex-style self-tracking (`GEMINI.md`, `docs/STATUS.md`, `docs/LOG.md`, `docs/PLAN.md`, `docs/LESSONS.md`, `docs/IDEAS.md`, `CHANGELOG.md`, `/wrap-up` skill), versioning and GitHub release rules, and external build backups.
- **Changed:** Created `GEMINI.md`, `docs/STATUS.md`, `docs/LOG.md`, `docs/PLAN.md`, `docs/LESSONS.md`, and `.agents/skills/wrap-up/SKILL.md`; updated `CHANGELOG.md` and `docs/IDEAS.md`; enabled `sync.ps1 release`, always-on backups to `D:\Castle Zvonov builds`, and `git`/`gh` PATH fallback; backed up `0.1` build; committed, pushed, and published GitHub release `v0.1` (notes only, no map files).
- **Version:** `0.1` (released on GitHub; no map geometry changes).
- **Left over:** Ready to carry on with the castle after browser walkthrough / BO3 playtest notes or next feature choice.

## 30 December 2026, night: first playable BO3 greybox (0.1)

- **Asked for:** Turn the browser castle layout into a real playable BO3 greybox map.
- **Changed:** Added `tools/greybox.py`, `tools/mapfile.py`, `tools/check_scripts.py`, and `sync.ps1`; generated `map/prefabs/blocks.map` and `map/zm_zvonov.map`; wired all 10 zones and 13 `add_adjacent_zone` flags in `usermap/scripts/zm/zm_zvonov.gsc` (with dog rounds off and `local_doors_stay_open = true`); built with 0 errors (`List 7s / Compile 7s / Light 83s / Link 101s`); deployed `Castle Zvonov 0.1` to BO3.
- **Version:** `0.1` (in game, not playtested yet).
- **Left over:** Playtest in BO3; replace temporary Forge power switch with the waterwheel quest.

## 30 December 2026, night: walkable 3D castle prototype in browser

- **Asked for:** Build a game-scale walkable 3D castle prototype in the browser to iterate on layout fast.
- **Changed:** Built `tools/layout.py`, `tools/scene.py`, and `tools/walk.html` generating `docs/castle-3d.html`, `docs/castle-map.svg`, and `docs/LAYOUT.md` at `1 unit = 1 inch` with 10 areas, 13 doors (192 wide), 8 staircases (step rise 16), 68 non-overlapping floor slabs, corner bastion towers, Bell Tower spire (`Z 760`), zombies, and 11 training loops. Verified in browser (0 errors, all 10 areas reachable, zombies spawn). Pushed to private repo `Snogaroni/castle-zvonov`.
- **Version:** `0.1` (browser prototype).
- **Left over:** Designer walkthrough and X/Y feedback notes.

## 30 December 2026, night: initial project setup

- **Asked for:** Set up environment, reference repo, and Castle Zvonov brief.
- **Changed:** Verified Python 3.13, Git, `gh` (signed in as `Snogaroni`), and BO3 + Mod Tools + Additional Assets on `D:`. Cloned `AlexSteveTrif/zm-dead-end-acres` to `C:\maps\sunnyvale-reference` (read-only). Created `START.md`, `PROGRESS.md`, `test_python.py`, and initial commit.
- **Version:** none.
- **Left over:** Move into building the browser 3D castle.
