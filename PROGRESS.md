# Castle Zvonov — Progress

## Environment
- **Workspace:** `c:\Users\jakeb\OneDrive\Desktop\Gemini\BO3 Maps\Talmberg`
- **Game & Mod Tools:** `D:\Steam Games\steamapps\common` (game and Mod Tools in separate folders; Additional Assets installed)
- **Tools installed & working:** Python 3.13, Git, GitHub CLI (`gh` signed in as `Snogaroni`)
- **Reference repo (read-only):** `C:\maps\sunnyvale-reference` (`AlexSteveTrif/zm-dead-end-acres`)
- **Private GitHub repo:** `https://github.com/Snogaroni/castle-zvonov`

## Phases

### 1. Walkable 3D Castle in Browser
- [x] Clone `zm-dead-end-acres` to `C:\maps\sunnyvale-reference` (read-only)
- [x] Build `tools/layout.py` — 10 areas, 13 doors (all 192 wide), 8 staircases (step rise 16), 68 non-overlapping floor slabs, perks/box/PaP/power/parts, spawns, 11 training loops
- [x] Build `tools/scene.py` — original medieval castle shapes, corner bastion towers, Bell Tower spire (`Z 760`), roofs, torches, painted signs, outer forest ring
- [x] Build `tools/walk.html` — elevation-safe walking & zombies (no height cap), dynamic ground/shadow/minimap boxes, all 10 area jump keys (`1`–`9`, `0`), X/Y/Z HUD
- [x] Automated layout checks pass (`py tools/layout.py 3d` builds `docs/castle-map.svg`, `docs/LAYOUT.md`, `docs/castle-3d.html`)
- [x] Verify `docs/castle-3d.html` in browser (zero errors, all 10 areas reachable, zombies spawn)
- [x] Push clean private repo `Snogaroni/castle-zvonov` using hidden GitHub email
- [x] Open `docs/castle-3d.html` for designer walk-through

### 2. Design Iteration Loop
- [ ] Walk around, collect X/Y notes, adjust layout/landmarks, rebuild & re-verify until loved

### 3. Real BO3 Map (Greybox)
- [x] Add `tools/greybox.py` + `tools/mapfile.py` + `sync.ps1` + `tools/check_scripts.py`
- [x] Build `zm_zvonov` (`0.1`) in plain stock materials with all 10 zones, 13 doors (11 buyable + 2 power-locked iron portcullis gates), 8 smooth stairs, 40 zombie spawns, 7 perks, 5 box spots, Pack-a-Punch, 6 wall guns, and temporary power switch in the Forge (`List 7s / Compile 7s / Light 83s / Link 101s`, 0 errors)
- [x] Deploy `Castle Zvonov 0.1` to `D:\Steam Games\steamapps\common\Call of Duty Black Ops III\usermaps\zm_zvonov`
- [x] Deployed `Castle Zvonov 0.2` (centered courtyard at `X = 0`, narrow `256`-wide outer battlements with open parapets both sides, aged medieval brick/stone/cobblestone/slate textures) to `D:\Steam Games\steamapps\common\Call of Duty Black Ops III\usermaps\zm_zvonov` (`List 7s / Compile 7s / Light 50s / Link 71s`, 0 errors)
- [ ] Playtest `0.2` in Black Ops III; tweak layout/spots and replace temp power switch with waterwheel quest

### 4. Looks, Fun Parts & Release
- [ ] Dress one area at a time (stock, CC0 + `docs/CREDITS.md`, custom models)
- [ ] Lighting, torches, fog, bell toll per round, pitch trap, hoist, main quest
- [ ] Co-op playtest and Steam Workshop release
