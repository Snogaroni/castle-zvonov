# Status

Every new chat reads this page first. Keep it accurate and under 60 lines. History goes in `docs/LOG.md`.

**Last changed:** 2 January 2027, 12:03 PM: linked, backed up, installed, and packaged **`v0.26.2`** (starting points reset to 500 solo / 0 co-op, plus `D:\Castle Zvonov builds\CastleZvonov.zip` ready for co-op playtesting with Alex).

## What works now (`0.26.2` is in the game)

- **Central castle (`tools/castle.py`):** 4 levels (B1 Crypt with Pack-a-Punch, F1 Great Chapel Hall with 96-wide lane behind High Table & sculpted High Altar, F2 Triforium Gallery & wrap-around balcony fully furnished, F3 Belfry Crown & Bell Tower).
- **Outside:** 5 furnished yards with smooth rolling ground (`tools/hills.py`) and curved cobblestone paths, 22 wall buildings, 4 walk-in houses, 6 closed village houses, 360° Wall Walk, 25 doors (7 swinging `script_model` wooden double doors), 20 stairs, 56 spawns, 18 loops (`All checks passed.`, all `>= 112` wide).
- **158 sculpted props (11 4K atlases, 613,000 tris), 7 matte oil paintings, 7 painted sheets (`LAID`), & 88 signs (`tools/props/`, `tools/pictures/`, `tools/art.py`):** every room on Floor 2 (Wardrobe, Library, Council Table + Valley, Solar, Bedchamber & Bath, Star Room, Children's Room, Games Tower, Watch Tower, Armoury, East Wing trophies), real medieval oak doors/windows/shutters on every house, High Altar cross/candlesticks/reliquary, chopping blocks, sawhorses, geese, cats, Havel's goat, copper still, tonic mugs, hanging lanterns, and iron fire braziers.
- **Horizon & atmosphere:** expanded `V.WORLD` skybox & dusk fog wrapped in forested rolling Bohemian hills (`horizon_sheets()`) rising past Floor 2/3 window sightlines so there is zero black horizon strip, plus 64 climbing ivy patches, organic painted blood/mud stains, 180 wall torches, 204 probes, and 51 looping FX.
- **BO3 map source:** **18,365 brushes, 0 problems** (down 2,301 brushes from 20,666; `hung_wrong()` & `lying_wrong()` both 0).
- **Last built on PC:** `Castle Zvonov 0.26.2` (2 Jan 2027, 12:03 PM, script-only Link 2m09s over `0.26.1` — **0 errors**, `zm_zvonov.ff` 65.4 MB installed in BO3 and backed up in `D:\Castle Zvonov builds\`). Starting points reset: **500 solo, 0 co-op** (`zm_zvonov.gsc`). Shareable co-op zip at `D:\Castle Zvonov builds\CastleZvonov.zip` (matches installed copy byte-for-byte). `tools/paths.py` (`0.26.1` navmesh): zombies walk on **1,515 of 1,520** ground pieces and reach **98 of 98 places**.

## Not tried yet (Playtest `0.26.2` in BO3)

- **Co-op & solo starting points:** confirm 500 pts solo and 0 pts for all players in co-op with Alex.

- **All `0.26.1` additions in-game:** smooth rolling ground & zombie footing, painted sheets (`LAID` cut-out/see-through edges on altar, rugs, ivy, blood, washing), all 81 new sculpted props (Atlases 6–11: second floor, High Altar, goat/geese/cats/still/stumps/braziers), real house doors/windows, swinging `script_model` doors (all 4 walk-in houses + 3 covered walks), the lane behind the High Table, and the rolling Bohemian hills outside Floor 2/3 windows.
- **Performance & feel:** frame rate with 158 custom models + 126 trees + rolling ground, lighting contrast room by room, and zombie pathing.

## Next

1. **Playtest `0.26.2` in BO3 (solo & co-op with Alex)** and note anything that looks off, clips, or needs tuning.
2. **Optional polish:** remaining blocky yard props (Turnip, hay wagon, golden carriage) if wanted.
3. **Gameplay & audio phase:** story, harder progression (waterwheel power quest / pre-outside objectives), custom sounds, perk jingles, and voices (`docs/PLAN.md`).

## Good to know

- Main folder: `C:\maps\Talmberg` (`Snogaroni/castle-zvonov`). Build backups: `D:\Castle Zvonov builds` (never delete unless asked).
- `git` and `gh` live in `C:\Program Files\Git\cmd` and `C:\Program Files\GitHub CLI`. Items in `docs/IDEAS.md` wait until asked.
