# Status

Every new chat reads this page first. Keep it accurate and under 60 lines. History goes in `docs/LOG.md`.

**Last changed:** 2 January 2027, 8:45 AM: built, verified, backed up, installed, pushed, and released **`v0.26.1`** (158 sculpted props across 11 4K atlases, real medieval doors/windows/swinging doors on every house, rolling Bohemian horizon hills, High Altar & yard realism, smooth rolling ground, painted sheets, and all 12 `0.26` playtest fixes). Ready to playtest in BO3.

## What works now (`0.26.1` is in the game)

- **Central castle (`tools/castle.py`):** 4 levels (B1 Crypt with Pack-a-Punch, F1 Great Chapel Hall with 96-wide lane behind High Table & sculpted High Altar, F2 Triforium Gallery & wrap-around balcony fully furnished, F3 Belfry Crown & Bell Tower).
- **Outside:** 5 furnished yards with smooth rolling ground (`tools/hills.py`) and curved cobblestone paths, 22 wall buildings, 4 walk-in houses, 6 closed village houses, 360° Wall Walk, 25 doors (7 swinging `script_model` wooden double doors), 20 stairs, 56 spawns, 18 loops (`All checks passed.`, all `>= 112` wide).
- **158 sculpted props (11 4K atlases, 613,000 tris), 7 matte oil paintings, 7 painted sheets (`LAID`), & 88 signs (`tools/props/`, `tools/pictures/`, `tools/art.py`):** every room on Floor 2 (Wardrobe, Library, Council Table + Valley, Solar, Bedchamber & Bath, Star Room, Children's Room, Games Tower, Watch Tower, Armoury, East Wing trophies), real medieval oak doors/windows/shutters on every house, High Altar cross/candlesticks/reliquary, chopping blocks, sawhorses, geese, cats, Havel's goat, copper still, tonic mugs, hanging lanterns, and iron fire braziers.
- **Horizon & atmosphere:** expanded `V.WORLD` skybox & dusk fog wrapped in forested rolling Bohemian hills (`horizon_sheets()`) rising past Floor 2/3 window sightlines so there is zero black horizon strip, plus 64 climbing ivy patches, organic painted blood/mud stains, 180 wall torches, 204 probes, and 51 looping FX.
- **BO3 map source:** **18,365 brushes, 0 problems** (down 2,301 brushes from 20,666; `hung_wrong()` & `lying_wrong()` both 0).
- **Last built on PC:** `Castle Zvonov 0.26.1` (2 Jan 2027, 8:45 AM, backed up in `D:\Castle Zvonov builds\0.26.1 (2027-01-02 8.45 AM)`). List 2s, Compile 72s, Light 488s, Link 350s — **0 errors**, `zm_zvonov.ff` (68.6 MB) copied into the game. `tools/paths.py`: zombies walk on **1,515 of 1,520** ground pieces and reach **98 of 98 places** (including rolling ground and behind the High Table). Still has **10,000 starting points for testing** (`zm_zvonov.gsc`; remove before 1.0).

## Not tried yet (Playtest `0.26.1` in BO3)

- **All `0.26.1` additions in-game:** smooth rolling ground & zombie footing, painted sheets (`LAID` cut-out/see-through edges on altar, rugs, ivy, blood, washing), all 81 new sculpted props (Atlases 6–11: second floor, High Altar, goat/geese/cats/still/stumps/braziers), real house doors/windows, swinging `script_model` doors (all 4 walk-in houses + 3 covered walks), the lane behind the High Table, and the rolling Bohemian hills outside Floor 2/3 windows.
- **Performance & feel:** frame rate with 158 custom models + 126 trees + rolling ground, lighting contrast room by room, and zombie pathing.

## Next

1. **Playtest `0.26.1` in BO3** and note anything that looks off, clips, or needs tuning.
2. **Optional polish:** remaining blocky yard props (Turnip, hay wagon, golden carriage) if wanted.
3. **Gameplay & audio phase:** story, harder progression (waterwheel power quest / pre-outside objectives), custom sounds, perk jingles, and voices (`docs/PLAN.md`).

## Good to know

- Main folder: `C:\maps\Talmberg` (`Snogaroni/castle-zvonov`). Build backups: `D:\Castle Zvonov builds` (never delete unless asked).
- `git` and `gh` live in `C:\Program Files\Git\cmd` and `C:\Program Files\GitHub CLI`. Items in `docs/IDEAS.md` wait until asked.
