# Lessons

What broke or surprised us, and how to avoid it. Every new chat reads this page first — keep it short.

## How Black Ops III works

- **Buttons / triggers:** Players can only use a trigger if they can see its center from close by (~40 units above floor, never buried inside solid geometry).
- **Zone file & packing:** Asking for a script or asset not listed in `usermap/zone_source/zm_zvonov.zone` stops the map with `Error linking script`.
- **Model names:** Two models with the same name cause the game to draw one in both places. All GDT asset names must be **all lowercase** (`a-z0-9_`): uppercase letters like `zvonov_doorleafL` fail `List` with `Invalid asset name`.
- **Mystery box:** Each spot needs its own unique name plus `<name>_zbarrier`; the box starts at the first spot with `start_chest` in its name.
- **Zones & doors:** Outside every zone volume, players die quickly. Every door needs `zm_zonemgr::add_adjacent_zone` with its door flag or zombies won't cross it.
- **Dog rounds:** `level.dog_rounds_allowed = false;` must sit ABOVE `zm_usermap::main()` in `zm_zvonov.gsc`, or the template turns dog rounds on.
- **Power-locked doors:** Set `level.local_doors_stay_open = true;` so electric/power gates stay open permanently once power is on.
- **Round shapes:** Leave a `0.2` gap between adjacent round brushes to avoid `Convex hull has too many vertices` at Compile.
- **Signs on flat sheets:** 1,024 = one full copy of any picture regardless of brush size.
- **Model walls:** Faces are single-sided; open barrels, wells, and tubs need inside faces too.
- **Normal maps:** Use DirectX orientation (OpenGL makes stones look pushed in).

## Building & tooling

- **What to run:** Scripts-only change = Link only. Geometry or collision change = Compile, Light, and Link.
- **Game locks files:** Close Black Ops III before running `sync.ps1 built-to-game` or `load-build`; the game holds `.ff`/`.xpak` open while running.
- **Some stock models are broken:** `p7_basket_wicker_01` makes Link print `not a valid physpreset asset`, and still finish. Read the lines under Link, not only `done`.
- **Spaces-in-path warning:** The warning at the end of Link about spaces in the folder path is harmless. Verify Link printed `done` and updated `zm_zvonov.ff`.
- **Radiant safety:** Never edit `map/zm_zvonov.map` while Radiant is open. Run `sync.ps1 from-game` first.
- **PowerShell PATH:** `git` and `gh` live in `C:\Program Files\Git\cmd` and `C:\Program Files\GitHub CLI` and may be missing from default shell `PATH`. `sync.ps1` prepends them automatically; prepend them in manual commands too.
- **Build backups:** Every BO3 build is saved in `D:\Castle Zvonov builds` (outside OneDrive so ~2 GB builds don't sync). Never delete a saved build unless asked.
- **`to-game` doesn't send the main map:** The sky, sun volumes, and player starts are in `map/zm_zvonov.map`. After any change to them, run `from-game`, `py tools/greybox.py setup`, then `map-to-game` before `build`.
- **`setup` sets our own sun:** It writes the light settings from `tools/light.py` onto the map, and replaces walls, volumes, and starts. Anything else it finds stays. After `from-game`, check `git diff map/zm_zvonov.map` so an old or test map in the Mod Tools doesn't slip into the build.

- **Our own art is made on the PC:** `to-game` runs `tools/art.py`, which writes the torch, its flame, our paintings, wet ground materials, and our sun/fog settings into the Mod Tools as new files. They start from the Mod Tools' own files, so never copy the results into this project.
- **Map-placed FX aren't checked by `check_scripts.py`:** `check_scripts.py` only checks scripts, not `classname: fx` entities in `blocks.map`. Verify every `.efx` path exists in `share/raw/fx/` and add `fx,<path>` to `usermap/zone_source/zm_zvonov.zone`.
- **Headless Chrome previews & robot walks:** Run Chrome with hardware GPU first (no `--use-angle=swiftshader`) and only fall back to SwiftShader; software WebGL times out at 240s, while hardware finishes in ~15s.
- **Sculpted prop atlases (`tools/props/`):** Every double-sided `sheet()` prop (awnings, straw piles, cabbage leaves, banners, flags, torn drapes) must be listed in `SKIP_SEAL` in `tools/props/make.js` so edge-sealing doesn't weld opposite faces, and `unit()` in `tools/art.py` must guard zero-length quantized vertex normals (`1e-12` fallback) before exporting `.xmodel_bin`.
- **Curved shield mounting (`tools/hall.py`):** Because `heater()` curves back at `y = ±13`, offset flat-wall shields `-1.1"` inward, pull radius-32 column shields to `d=29.2`, and tilt fireplace hood shields `-12.5°` so rims never float off curved or sloped walls.

## Light

- **Lamps need `stops`:** One more is twice as bright. A lamp without it, or far below the sun's number, does nothing.
- **Limit the automatic brightness:** `evmin` to `evmax` is how far the picture may brighten or darken by itself. Treyarch's default day allows 15 stops, which made spots side by side look like night and day. Keep it at 2 to 2.5.
- **Two probes in the same spot stop Light:** It shows an "Error Report" window ("Co-positional") and waits for a click, so the build looks like it's still going. `greybox.py` checks for it, and `sync.ps1 build` gives up after 3 minutes of nothing.
- **Every room needs a probe box:** A `reflection_probe` lights only the box set by `size_min` and `size_max`. Anywhere outside one is lit by the big probe in the open sky, so indoors turns blue. `tools/light.py` fills every room with boxes by itself.
- **Flames can't cast shadows:** Light that comes with an effect either has live shadows, which are slow, or none. Each torch has a steady lamp for the shadows and a small one in the flame for the flicker.
- **Atmospheric fog needs `volume_worldfog` + EV-matched inscatter:** Setting `"fsi"` on `worldspawn` alone isn't how stock BO3 maps (`zm_giant`, `mp_combine`, `mp_sector`) activate atmospheric fog — they use `volume_worldfog` brush entities with material `"fog"` (keep `"fog"` in `UNSEEN` in `greybox.py` so checks don't treat it as solid). In `fog.gdf`, `atmosphereinscatterstrength` is in EV stops and `fogintensity` is linear (`~2^(ev-3)`): inheriting from `zm_factory_afog` (`ev ~ 3`, `inscatter=3`) on an `ev 8.8` map turns distant fog pitch-black. Base wet dusk/overcast fog on `mp_apartments` and calibrate `atmosphereinscatterstrength` near `skyStops`/`ev` (`8.2` outside, `7.0` in the Crypt).
- **Skybox `skinOverride` keys off the base model's material:** `skybox_mobile_safehouse_twilight` still has `materials: mtl_skybox_default`, so `skinOverride` must remap `mtl_skybox_default zvonov_sky` (not `mtl_skybox_mobile_safehouse_twilight`).
- **Paintings & matte oil canvas:** `mtl_p7_picture_frame_art_modern_01` has `glossSurfaceType: glass` and no bump map, making paintings look like glossy photos in-game. Use `t7_cloth_canvas_dirty_01` with `glossSurfaceType: <custom>`, `glossRangeMax: 2`, `specAmount: 0.25`, and its cloth normal + cotton detail map. When hanging art in `p7_picture_frame_fancy_05`, scale depth and margin offsets by the frame's scale `k` (`tools/gallery.py`), or small frames (`k ≈ 0.6`) poke the canvas past the wood and hide the gold bevel.

## Doors that swing

- **Hinge:** A moving brush (`script_brushmodel`) turns around a small block with the `origin` texture inside it. A sculpted `script_model` door leaf puts its model origin on the vertical hinge pin (`x=0, y=0`), and keeps a separate `script_brushmodel` clip (`script_noteworthy = "clip"`).
- **Absolute `script_angles` on `script_model` doors:** Stock `_zm_blockers.gsc` calls `self RotateTo( rot_angle, time, 0, 0 )` using **absolute world angles**. A `script_brushmodel` starts at `0 0 0` (so `script_angles` looks like a delta), but a `script_model` placed with `angles = "0 <yaw> 0"` MUST set `script_angles = "0 <(yaw + s * angle) % 360> 0"`.
- **The game does the rest:** A `zombie_door` trigger turns every part that has `script_angles`, in `script_transition_time` seconds. A part with `script_noteworthy` `clip` just stops blocking.
- **Ground under a bridge:** Zombies' paths are worked out when the map is compiled, so the drawbridge lands on a fixed timber bed that's always there.

## Round and curved shapes

- **32 corners at most on a block:** Compile stops with "convex hull has too many vertices" when a block has more, top and bottom together. That's a 16-sided pillar. It counts for walk-through blocks too. `greybox.py` makes rounder things in two halves and checks for this.
- **Smooth towers:** A curved sheet (`M.sheet`) with `smooth=True` looks round without more blocks. Plain blocks behind it stop the players.
- **Light boxes are square:** A probe box around a round room sticks out through its wall and lights the outside. `LIT` in `village.py` splits such a room into boxes that stay inside.

## Zombie windows

- **Use the stock boards:** `barricade_reciever_wood` (the Mod Tools spell it that way), with a `script_string` that matches the spawn behind it. Each of those spawns needs ground of its own, closed off from the rest.

## Checking & layout

- **Compare a loop's width with the last version:** "All checks passed" only means nothing is under 112. Filling the Forge took its loop from 432 to about 70, and the check missed it because it only measured north–south and east–west. It measures at an angle too now.
- **Check every height:** The layout's path check skipped the Village (Z 0), so three lanes ran into a barn, a tree, and a trough until a test walk in the browser castle found them. It checks the Village now.
- **Check the zombies' paths right after Compile:** `tools/paths.py` reads them in 4 seconds and lists anywhere they can't go. Compile writes them in the build's first minute, so don't wait for Light and Link. Wait for "Compile … done", though: before that it reads the old map and doesn't say so.
- **The browser castle doesn't catch everything:** An invisible wall whose top was lower than its bottom did nothing there, but in the game it hung down and shut the whole bell tower. The map builder refuses upside-down blocks now.
- **`layout.py` loads twice for the browser castle:** Once as the program, once when `scene.py` asks for it. Anything that adds to a list in another file has to stop itself the second time.
- **"It finished" isn't "it worked":** Always read tool output and exit codes.
- **Props need a game version too:** A prop that looks detailed in the browser castle is only a plain box in the game unless `greybox.py` draws it. Don't add one to `STRUCTURES` without that.
- **Look above a gate that slides up:** A 148-tall gate needs 148 of solid wall over it, or it comes out on the floor above. The Crypt gates sink into solid stone instead.
- **Undrawn faces only show in the game:** The browser castle draws every face, so a face painted `caulk` looks fine there and is a hole to the sky in the game. `tools/holes.py` finds them as part of `greybox.py`. It can't find a gap where two blocks don't meet.
- **A brace needs something to land on:** Work out what's at both ends before placing it, and run each end a little way into the wood or stone. Braces under a corner need a beam under that corner.
- **Real metal is black in the dark:** The Mod Tools' brass, gold, and silver have no colour of their own, only what they mirror. By candlelight, use worn paint in that colour instead (`CLOTHS` in `tools/art.py`).
- **Thin layers need 0.5 or more:** The map builder turns down anything thinner than about 0.4, so stack flat decorations in steps of at least 0.5.
- **A color name isn't the same in the game:** `RIDGE` looks like fired clay in the browser castle and is pale wood in the game. `DIRT` has grass on it. Look up the name in `TEXTURES` in `greybox.py` before using it for something new.
- **Stock plants:** The ones in `PLANTS` in `tools/yards.py` have all their pictures. `p7_foliage_grass_02` doesn't, so leave it out.
- **Look before saying something isn't there:** Most parts have no name in the code, so searching for a word proves nothing. The bell's clapper was an unnamed iron ball. Take a picture first.
- **Look at textures, don't trust names:** `t7_stone_granite_cracked_dark` is a flat near-black. Open the picture in the Mod Tools' `texture_assets` before using a material.
- **Real testing beats checks:** Automated checks catch broken math; only walking the browser castle or playing in BO3 shows how it feels.
- **Layout constraints:** Stacked multi-story floors (e.g. the 3-story central castle) require distinct non-overlapping Z-range `info_volume`s, floor cutouts over stairwells, and staircase step rise ≤ 18 units.
- **Gates and triggers:** A gate needs a gap at its very middle, about 72 above the floor, or the game can't see the trigger through the bars. `greybox.py` checks this.
- **Balcony over a yard:** Zone volumes must not overlap in height. The yards stop at Z 240 under the balcony, or the player would count as being in both places.
- **Rounded corners:** Move an outline in first, then round it. Moving a rounded outline in by more than its rounding folds the corners over and makes broken brushes.
- **Bulges on the castle:** Every part in `tools/castle.py` has to be convex and overlap the core rectangle. Keep new walls clear of the four castle stairs, which lean on the old rectangle.
- **Low walls:** Players can jump 39 high. Anything lower than that at an edge needs an invisible wall above it, half an inch in front of the stone, or rounding leaves a hair to stand on. Things that hang on a ledge (banners, flag strings, the name sign) have to move with it.
- **Walkable swells vs visual decks:** `V.DECKS` is visual-only in `scene.py`. Put any walkable elevation swell or boardwalk in `ATM.SWELLS` (`tools/atmosphere.py`, guarded with `made = []` because `layout.py` loads twice) so `scene.py` adds it to `poly_floors` and `greybox.py` emits solid non-caulk brushes. Always visually inspect renders after placing yard ruins or crowns — `greybox.py` catches solid overlaps (like mystery-box pedestals and F2 window sills), while non-solid props (like the Abbey cabbage garden) only show up in pictures.
- **`jump.js` false positive at `Castle F3 sill 3`:** `over: 1` at `(-321, -590, 482)` is just the test player hopping 6u onto the indoor `Pitch pot barrel` (`z=482`) behind `CLIP F3 window 3` (`480..580`), not a real ledge escape.
- **Zombies map-flow lessons (from Jason Blundell's critique):** Make every doorway shift lighting color/contrast, break up long flat straight runs with gentle 4–9u walk-over swells and subtle off-axis props (without narrowing loops under `112`), give spawn a warm clear opening sightline, and layer dark storytelling decals (scorch, moss, muddy tracks, Crypt blood trails).
- **Our own models (`tools/art.py`, `tools/statue`):** Pictures on a model run top to bottom (v = 0 is the top). In the shape picture, green points down. The game never draws the back of a triangle, so thin edges need a second side (`seal()` in `tools/statue/show.js`). Don't run the statue through `fix()`: it turned 338 good triangles the wrong way.
- **Changing the statue:** Edit `tools/statue/*.js`, run `py tools/statue/serve.py`, open the page, press the button, then run `py tools/layout.py 3d`. Never edit `king-statue.json` or the `king-statue*` pictures by hand.
- **Effects have a direction:** One that sprays out of a surface, like the rain splashes, needs pitch -90 to lie flat on the ground. With pitch 0 it stands on its edge and shows as a puff in mid-air. Check the size of an effect's box in its `.efx` file before placing it.
- **See-through pictures lose their colours:** Where nothing shows, a browser saves plain black, and the game then draws dark edges. Save the colours and the see-through part as two pictures (`signs.png` and `signs-see.png`). `tiff()` in `tools/art.py` puts them together.
- **A see-through picture needs something behind it:** In the game, soft paint (`zvonov_signs`) is drawn onto what's behind it. A sign hanging in the open, like the HELP sheet, needs the cut-out material (`zvonov_signs_cut`).
- **Changed a sign? Paint them again:** `py tools/props/serve.py`, open the page, and press the button. Each sign finds its picture by its size, board, and words. Never edit `signs.json` or `signs*.png` by hand.
- **Ground you can walk on:** A `mesh` with no `contents` line is solid ground. Stack its rows to the east so it faces up. `nonColliding` ones are only for looks.
- **Stock blood has no shape:** The stock blood pictures fill their whole square, so they show as squares. Use our own (`_stain` and `_splash` in `tools/atmosphere.py`).
- **Which see-through material:** `t7_decal_signage_letters_upper_stencil` (`lit_alphatest_nocull`) has hard edges and shows from both sides: cloth, ivy, rugs. The `graffiti` one soaks into what's behind it: stains.
- **Don't start a height test at floor height:** The browser castle's indoor light began at exactly 64, where the floor is, so rounding striped it. Leave an inch.
- **The browser pane can't open files over 20 MB:** Serve `docs` instead (`castle` in `.claude/launch.json`).
- **Draft one prop, not the whole atlas:** `&side=1024&just=boots` on the props page takes seconds. A full atlas takes about two minutes, longer while the game is running.
- **Props can't reach past 130:** A model's numbers stop at 130 inches from its origin. Put a tall one's origin in its middle, like `bathtent`.
- **One name, one file:** The scripts on the props page share their names. `rooms.js` had a second `along`, so the whole file silently didn't load. Read the console first.
- **List an atlas in `tools/art.py` only once its pictures exist:** `to-game` reads them all.
- **Hide the skybox's black bottom from upper floors:** `skybox_mobile_safehouse_twilight`'s lower hemisphere (below 0°) is solid black. From Floor 2/3 windows, sightlines over a flat meadow edge hit the sky wall below 0° and show a black horizon strip. Wrap the outer meadow with rising non-colliding `M.sheet` rolling hills (`horizon_sheets()` in `tools/hills.py`) reaching `z = +580..820` at an expanded `V.WORLD` sky wall (and remember `sync.ps1 map-to-game` after `greybox.py setup`!).
- **Keep `scene.py` wall-building front faces aligned with `greybox.py`:** `_make_wall_building_model()` is placed at `(bl + br) / 2` (which is already at `d0 = 2` inner / `-4` outer), so its front face must sit at `b.depth - d0`, matching `g["poly"]` so flush door/window models align identically in both BO3 and the browser.
