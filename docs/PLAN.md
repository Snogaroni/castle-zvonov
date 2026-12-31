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
- [ ] Replace temporary Forge power switch with the waterwheel power quest

### Phase 4: Looks, Atmosphere, Fun Parts & Release
- [ ] Dress one area at a time (stock props, CC0 assets logged in `docs/CREDITS.md`, custom models)
- [ ] Lighting, torches, fog, and atmosphere
- [ ] Bell toll to start every round
- [ ] Burning pitch trap and crypt hoist
- [ ] Main quest (silence the bell)
- [ ] Online co-op playtest with friends
- [ ] Steam Workshop release (`1.0`)

## Layout Summary

| Area | Script key | Floor Z | Perk | Role |
|---|---|---:|---|---|
| Toll Yard | `start_zone` | 64 | Quick Revive | Start area, 4-way hub (N/E/S/W) |
| Stables | `stable_zone` | 64 | Mule Kick | Barn & Coach House, East Wall Walk gate |
| Herb Garden | `garden_zone` | 64 | Speed Cola | Well & Herbary Pavilion loop |
| Forge | `forge_zone` | 32 | Double Tap | Foundry Hall, South Wall Walk gate |
| Dry Ditch | `ditch_zone` | 0 | — | Pier loop, Crypt gate |
| Upper Ward | `ward_zone` | 128 | — | Bell Tower landmark loop |
| Great Hall | `hall_zone` | 128 | Juggernog | Banquet & East Keep + back inner ring |
| Wall Walk | `wall_zone` | 208 | Stamin-Up | 360° concentric walkway (4 cardinal gates) |
| Chapel | `chapel_zone` | 128 | Deadshot | Nave, Cloister & Crypt gate |
| Crypt | `crypt_zone` | 0 | — | Power-locked vault + West Wall Walk gate |

## Designer Notes

Every note you send gets added here right away and ticked when done and verified.

| | Note | Status / Fix |
|---|---|---|
| [x] | Set up Alex-style self-tracking docs, `GEMINI.md`, `/wrap-up` skill, versioning, GitHub releases (no map files), and external build backups | Done 30 Dec 2026: all files created/updated, `sync.ps1` backups & releases enabled, `0.1` backed up, committed, pushed, and released as `v0.1` |
| [x] | Keep center buildings inside the walls with a back-side inner ring, add an exterior wall framing a full 360° narrow elevated walkway (to tweak/block off later), and add more roofed indoor areas | Done 31 Dec 2026 (v0.4): concentric double 24-seg oval walls (`Wall Walk` Z 208, ~160 wide, 3 cardinal gatehouses), `R` Inner Bailey ring behind keep (Doors 14 & 15), 10 roofed indoor areas; browser 3D & BO3 `.map` source updated (0 problems). Next: walk & build on PC |
| [x] | Make everything more connected, expand the outer walls for breathing room, remove all free-standing walls with archways/beams, and scatter creative little buildings attached to the outer wall | Done 31 Dec 2026 (v0.5): expanded all 4 concentric oval rings by `+256` (`4,576 × 4,000`), expanded to 19 doors & 12 stairs (4 cardinal Wall Walk gates + Door 18 Toll↔Forge + Door 19 Chapel↔Hall), bridged every portal/door/barn wall with overhead stone archways or oak beams (zero free-standing walls), and added 14 creative exterior buildings clinging around `OVAL_OUT` (949 BO3 brushes, 0 problems) |
