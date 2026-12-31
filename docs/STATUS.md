# Status

Every new chat reads this page first. Keep it accurate and under 60 lines. History goes in `docs/LOG.md`.

**Last changed:** 30 December 2026

## What works now (Version 0.1)

- **Browser 3D castle (`docs/castle-3d.html`):** Walkable at game scale (`1 unit = 1 inch`) with 10 areas, 13 doors (192 wide), 8 staircases (step rise 16), 68 non-overlapping floor slabs, corner bastion towers, Bell Tower spire (`Z 760`), zombies, X/Y/Z HUD, and area jump keys `1`–`9` and `0`. Verified in browser with 0 errors. Also generates `docs/castle-map.svg` and `docs/LAYOUT.md`.
- **Black Ops III greybox (`Castle Zvonov 0.1`):** Built 30 December 2026 at 10:26 PM (`List 7s / Compile 7s / Light 83s / Link 101s`, 0 errors), deployed to BO3 `usermaps\zm_zvonov`, backed up in `D:\Castle Zvonov builds`, and released on GitHub as `v0.1`.
  - All 10 zones (`Toll Yard`, `Stables`, `Herb Garden`, `Forge`, `Dry Ditch`, `Upper Ward`, `Great Hall`, `Wall Walk`, `Chapel`, `Crypt`), 11 buyable doors + 2 power-locked iron portcullis gates into the Crypt, 8 smooth staircases, 40 zombie spawns, 7 perk machines, 5 mystery box spots, Pack-a-Punch, 6 wall guns, and a temporary power switch in the Forge.

## Not tried yet

- **Browser castle walkthrough:** Walk `docs/castle-3d.html` to check scale, sightlines, and training loops, and note X/Y coordinates for changes.
- **BO3 playtest (`Castle Zvonov 0.1`):**
  - Buying all 11 doors and crossing every zone without dying or zombies stalling.
  - Climbing all 8 staircases smoothly.
  - Flipping the temporary power switch in the Forge to open both Crypt portcullis gates.
  - Testing all 7 perks, 5 mystery box spots, Pack-a-Punch, and 6 wall guns.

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
