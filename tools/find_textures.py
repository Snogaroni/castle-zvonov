"""List the castle textures that came with YOUR copy of the Mod Tools. It only reads; it never changes or copies anything.

  py tools/find_textures.py                      look in the usual Steam folders
  py tools/find_textures.py "D:\\path\\to\\Mod Tools"

Writes docs/TEXTURES.md: names only, sorted by what they'd suit. To use one, put it in tools/textures.json and
run  py tools/greybox.py setup.  Everything listed ships with the Mod Tools, so it fits rule 1 in CLAUDE.md.
"""
import re
import sys
from pathlib import Path

import layout as L

OUT = L.ROOT / "docs" / "TEXTURES.md"
COMMON = [Path(f"{d}:/{p}/steamapps/common") for d in "CDEFG" for p in ("Steam Games", "SteamLibrary", "Steam", "Program Files (x86)/Steam", "Games/Steam")]
MATERIAL = re.compile(r'^\s*"([^"]+)"\s*(?:\(\s*"material\.gdf"\s*\)|\[\s*"([^"]+)"\s*\])', re.M)
# Der Eisendrache's own name inside the game is zm_castle. "ctl" is a likely short form of it, so both are flagged
CASTLE = re.compile(r"castle|(^|_)ctl(_|$)", re.I)
USES = {
    "Castle walls": r"stone|brick|masonry|block|wall|rock",
    "Castle floors": r"floor|flagstone|tile|paver|slab",
    "Ground outside": r"cobble|dirt|mud|gravel|ground|grass|snow",
    "Roofs": r"roof|shingle|slate",
    "Wood": r"wood|plank|beam|timber",
    "Iron and trim": r"iron|metal|trim|moss|plaster",
}


def tools_folders():
    if len(sys.argv) > 1:
        return [Path(sys.argv[1])]
    return [f for c in COMMON if c.is_dir() for f in c.iterdir() if (f / "source_data").is_dir()]


def materials(folder):
    """{material name: the asset file it's in}. A copy made from another material counts if the original does."""
    found, copies = {}, []
    for gdt in [f for d in ("source_data", "texture_assets") for f in (folder / d).rglob("*.gdt")]:
        for name, parent in MATERIAL.findall(gdt.read_text(encoding="utf-8", errors="replace")):
            if parent:
                copies.append((name, parent, gdt.name))
            else:
                found[name] = gdt.name
    more = True
    while more:
        more = False
        for name, parent, file in copies:
            if name not in found and parent in found:
                found[name] = file
                more = True
    return found


def main():
    folders = tools_folders()
    found = {}
    for folder in folders:
        print("Looking in", folder)
        found.update(materials(folder))
    if not found:
        sys.exit("No Mod Tools materials found. Run  sync.ps1 where  to see the Mod Tools folder, then give it to this script.")

    castle = {n: f for n, f in found.items() if CASTLE.search(n) or CASTLE.search(Path(f).stem)}
    lines = ["# Castle textures in the Mod Tools", "", "Made by `tools/find_textures.py` on the user's PC. Names only.", "",
             f"- {len(found):,} materials in total", f"- {len(castle):,} look like they're from Der Eisendrache (`castle` or `ctl` in the name or its file)", ""]
    for title, pool in (("Looks like Der Eisendrache", castle), ("Other matches", {n: f for n, f in found.items() if n not in castle})):
        lines += [f"## {title}", ""]
        left = dict(pool)
        for use, words in USES.items():
            names = sorted(n for n in left if re.search(words, n, re.I))
            for n in names:
                del left[n]
            shown = names if pool is castle else names[:80]
            if names:
                lines += [f"### {use} ({len(names)}{', first 80' if len(shown) < len(names) else ''})", ""] + [f"- `{n}` ({pool[n]})" for n in shown] + [""]
        if left and pool is castle:
            lines += [f"### Everything else ({len(left)})", ""] + [f"- `{n}` ({pool[n]})" for n in sorted(left)] + [""]
    import greybox
    lines += ["## What the map uses now", ""]
    for role, (name, size) in greybox.TEXTURES.items():
        lines.append(f"- {role}: `{name}`, {' x '.join(map(str, size)) if isinstance(size, tuple) else size} units" + ("" if name in found else " **(not found in the Mod Tools)**"))
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(castle)} of {len(found)} materials look like Der Eisendrache. Wrote {OUT.relative_to(L.ROOT)}")


if __name__ == "__main__":
    main()
