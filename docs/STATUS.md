# Status

Every new chat reads this page first. Keep it accurate and under 60 lines. History goes in `docs/LOG.md`.

**Last changed:** 30 December 2026

## What works now (Version 0.3)

- **Browser 3D castle (`docs/castle-3d.html`):** Rebuilt as a **24-segment oval stone castle** (`3,648 × 3,072` overall, centered courtyard & Bell Tower at `X = 0`), 8 round perimeter bastion towers, curved outer battlements (`Wall Walk`), clipped polygon minimap, pure weathered stone palette (no brick). All layout checks passed (10 loops `96–288` wide; grand lap `12,448` units). Also updated `docs/castle-map.svg` and `docs/LAYOUT.md`.
- **Black Ops III map (`Castle Zvonov 0.3`):** Built 30 December 2026 at 11:01 PM (`List 7s / Compile 7s / Light 45s / Link 63s`, 0 errors, 0 warnings) and backed up in `D:\Castle Zvonov builds\0.3 (2026-12-30 11.01 PM)` (`0.1` and `0.2` preserved). *Waiting for Black Ops III to close before copying into `usermaps\zm_zvonov` (`sync.ps1 built-to-game`).*
  - Pure stone stock materials (zero brick): `t7_rock_wall_grouted`, `t7_cai_stone_block_wall_01`, `t7_cai_stone_block_wall_01_dam`, `t7_stone_moss_lichen`, `t7_stone_granite_cracked_dark`, `t7_stone_cobblestone_01`, `t7_stone_flagstone_floor`, `t7_stone_slate_roof_tile_01`.
  - All 10 zones (`info_volume` prisms clipped to oval), 11 buyable doors + 2 power-locked iron portcullis gates into Crypt, 8 smooth stairs, 40 zombie spawns, 7 perks, 5 mystery box spots, Pack-a-Punch, 6 wall guns, and Forge power switch.

## Not tried yet

- **Deploy & playtest (`Castle Zvonov 0.3`):** Close Black Ops III, copy `0.3` with `sync.ps1 built-to-game`, then check the 24-segment oval stone curtain walls, 8 bastion towers, curved Wall Walk battlements, pure stone textures, doors, stairs, perks, box, power switch, and Crypt/PaP.
- **Browser castle walkthrough:** Walk the updated oval stone `docs/castle-3d.html`.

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
