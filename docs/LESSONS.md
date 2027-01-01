# Lessons

What broke or surprised us, and how to avoid it. Every new chat reads this page first — keep it short.

## How Black Ops III works

- **Buttons / triggers:** Players can only use a trigger if they can see its center from close by (~40 units above floor, never buried inside solid geometry).
- **Zone file & packing:** Asking for a script or asset not listed in `usermap/zone_source/zm_zvonov.zone` stops the map with `Error linking script`.
- **Model names:** Two models with the same name cause the game to draw one in both places.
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

- **Our own art is made on the PC:** `to-game` runs `tools/art.py`, which writes the torch, its flame, and our sun settings into the Mod Tools as new files. They start from the Mod Tools' own files, so never copy the results into this project.

## Light

- **Lamps need `stops`:** One more is twice as bright. A lamp without it, or far below the sun's number, does nothing.
- **Limit the automatic brightness:** `evmin` to `evmax` is how far the picture may brighten or darken by itself. Treyarch's default day allows 15 stops, which made spots side by side look like night and day. Keep it at 2 to 2.5.
- **Two probes in the same spot stop Light:** It shows an "Error Report" window ("Co-positional") and waits for a click, so the build looks like it's still going. `greybox.py` checks for it, and `sync.ps1 build` gives up after 3 minutes of nothing.
- **Every room needs a probe box:** A `reflection_probe` lights only the box set by `size_min` and `size_max`. Anywhere outside one is lit by the big probe in the open sky, so indoors turns blue. `tools/light.py` fills every room with boxes by itself.
- **Flames can't cast shadows:** Light that comes with an effect either has live shadows, which are slow, or none. Each torch has a steady lamp for the shadows and a small one in the flame for the flicker.

## Doors that swing

- **Hinge:** A moving part (`script_brushmodel`) turns around a small block with the `origin` texture inside it. Every moving part we turn has one.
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
