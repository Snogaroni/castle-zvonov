# Status

Every new chat reads this page first. Keep it accurate and under 60 lines. History goes in `docs/LOG.md`.

**Last changed:** 30 December 2026

## What works now (Version 0.2)

- **Browser 3D castle (`docs/castle-3d.html`):** Rebuilt with centered courtyard (`X = 0`), narrowed outer battlements (`Wall Walk` `256` wide, `368` at turret bastion), and aged medieval brick/stone palette. 10 areas, 13 doors (192 wide), 8 staircases (step rise 16), 73 non-overlapping floor slabs. Automated layout checks passed (10 loops `96–368` wide; grand castle lap `13,600` units). Also updated `docs/castle-map.svg` and `docs/LAYOUT.md`.
- **Black Ops III map (`Castle Zvonov 0.2`):** Built 30 December 2026 at 10:45 PM (`List 7s / Compile 7s / Light 50s / Link 71s`, 0 errors, 0 warnings), deployed to BO3 `usermaps\zm_zvonov`, and backed up in `D:\Castle Zvonov builds\0.2 (2026-12-30 10.45 PM)` (0.1 preserved).
  - Older stock medieval materials: `t7_brick_irregular_worn_02`, `t7_brick_worn_heavy_grout_brown`, `t7_rock_wall_grouted`, `t7_brick_rock_wall_moss_01`, `t7_stone_cobblestone_01`, `t7_stone_flagstone_floor`, `t7_stone_slate_roof_tile_01`.
  - All 10 zones, 11 buyable doors + 2 power-locked iron portcullis gates into Crypt, 8 smooth stairs, 40 zombie spawns, 7 perks, 5 mystery box spots, Pack-a-Punch, 6 wall guns, and temporary power switch in Forge.

## Not tried yet

- **BO3 playtest (`Castle Zvonov 0.2`):**
  - Check the centered courtyard sightlines, narrowed Wall Walk battlements (open waist-high parapets on both sides), and new aged brick/cobblestone/slate textures.
  - Buying all 11 doors, climbing all 8 staircases, flipping power in Forge for Crypt gates, perks, mystery box, Pack-a-Punch, and 6 wall guns.
- **Browser castle walkthrough:** Walk the updated `docs/castle-3d.html` if you want to check spots by X/Y.

## Made, not in a version yet

Nothing. Only project tracking docs, `.agents/skills/wrap-up/SKILL.md`, and `sync.ps1` backup/release updates.

## Next

1. Walk `docs/castle-3d.html` and/or playtest `Castle Zvonov 0.1` in Black Ops III and send notes.
2. Adjust layout/spots from notes, and replace the temporary Forge power switch with the waterwheel power quest.
3. Dress one area at a time (stock props, CC0 assets logged in `docs/CREDITS.md`, custom models), then lighting, torches, fog, bell toll, traps, hoist, and main quest.

## Good to know

- Items in `docs/IDEAS.md` wait until you say so.
- `git` and `gh` live in `C:\Program Files\Git\cmd` and `C:\Program Files\GitHub CLI` (prepend to `PATH` in PowerShell if missing).
- Build backups stay in `D:\Castle Zvonov builds` (outside OneDrive). Never delete one unless asked.
