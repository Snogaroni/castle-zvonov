"""Check our scripts against Treyarch's own, because a bad call only shows up when the map is linked or played.

  py tools/check_scripts.py <Mod Tools folder>

For every call it looks up the function in the stock scripts: that it exists, that its file is included with #using, and that
it isn't given more settings than it takes. Functions that are part of the game itself have to be used somewhere in the stock
scripts, or be in Treyarch's guide to them. Brackets have to match too.

It also checks that everything the scripts ask for will be there when the map loads.
"""
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OURS = ROOT / "usermap" / "scripts" / "zm"
ZONE = ROOT / "usermap" / "zone_source" / "zm_zvonov.zone"
READY = ("core_pre_gfx", "core_post_gfx", "core_gfx", "core_common", "core_patch", "core_ui", "zm_common", "zm_levelcommon", "zm_patch")
WORDS = {"if", "while", "for", "foreach", "switch", "return", "function", "wait", "waittill", "waittillmatch", "endon", "notify", "isdefined", "else", "case", "in", "thread", "vectorscale", "array", "struct"}

PIECE = re.compile(r'"(?:\\.|[^"\\\n])*"|//[^\n]*|/\*.*?\*/|/@.*?@/|/#|#/', re.S)


def clean(text):
    """The script with comments and the insides of strings taken out, so only code is left. Line numbers stay the same."""
    return PIECE.sub(lambda m: '""' if m[0][0] == '"' else "\n" * m[0].count("\n") or " ", text)


def split_args(text, at):
    """How many settings a call has. at is just after its opening bracket."""
    depth, count, seen = 1, 0, False
    while depth and at < len(text):
        c = text[at]
        depth += (c in "([{") - (c in ")]}")
        count += c == "," and depth == 1
        seen |= depth >= 1 and not c.isspace() and c != ")"
        at += 1
    return count + 1 if seen else 0


def read(paths):
    """{namespace: {function: (fewest, most, only for its own file)}} and which file each namespace is in, by kind of script."""
    functions, files = defaultdict(dict), defaultdict(set)
    for path in paths:
        text = clean(path.read_text(encoding="latin-1"))
        space = re.search(r"#namespace\s+(\w+)", text)
        space = space[1].lower() if space else path.stem.lower()
        files[space].add(path.stem.lower())
        for m in re.finditer(r"\bfunction\s+((?:autoexec\s+|private\s+)*)(\w+)\s*\(([^)]*)\)", text):
            takes = [a for a in m[3].split(",") if a.strip()]
            functions[space][m[2].lower()] = sum("=" not in a for a in takes), len(takes), "private" in m[1]
    return functions, files


def guide(tools):
    """The game's own functions, from Treyarch's guide: {name: (fewest settings, most, "Server", "Client" or "Both")}."""
    found = {}
    for part in (tools / "docs_modtools" / "bo3_scriptapifunctions.htm").read_text(encoding="latin-1").split("<HR><H1>")[1:]:
        head, _, rest = part.partition("</H1>")
        name, side = re.search(r"(\w+)\s*\(", re.sub(r"<[^>]+>|&lt;.*?&gt;", "", head)), re.search(r"CLIENT/SERVER:\s*</B>\s*(\w+)", rest)
        if name and side:
            must = rest.count("[MANDATORY]")
            found[name[1].lower()] = must, must + rest.count("[OPTIONAL]"), side[1]
    return found


def packed(tools):
    """Everything that is there when the map loads: what the game brings, and what our zone file adds. As "kind,name"."""
    ready = {line.strip().lower() for name in READY for line in (tools / "zone_source" / "all" / "assetlist" / f"{name}.csv").read_text(encoding="latin-1").splitlines()}
    return ready | {line.strip().lower() for line in ZONE.read_text(encoding="utf-8").splitlines() if "," in line and not line.startswith(("/", ">"))}


def main():
    stock = Path(sys.argv[1]) / "share" / "raw" / "scripts"
    problems, zone, there_at_load, manual = [], ZONE.read_text(encoding="utf-8"), packed(Path(sys.argv[1])), guide(Path(sys.argv[1]))
    for kind in ("gsc", "csc"):
        ours, theirs = sorted(OURS.glob(f"*.{kind}")), sorted(stock.rglob(f"*.{kind}"))
        extra = [stock.parent / name for name in re.findall(rf"(?m)^scriptparsetree,(\S+\.{kind})", zone) if not (OURS / Path(name).name).exists()]
        for path in extra:
            if not path.exists():
                problems.append(f"The zone file lists {path.name}, which the Mod Tools don't have")
        functions, files = read([*theirs, *ours])
        usual = "\n".join(clean(p.read_text(encoding="latin-1")).lower() for p in theirs)
        known = set(re.findall(r"\b(\w+)\s*\(", usual))
        for path in ours + [p for p in extra if p.exists()]:
            raw = path.read_text(encoding="utf-8" if path in ours else "latin-1")
            text, name = clean(raw), path.name
            for a, b in ("()", "[]", "{}"):
                if text.count(a) != text.count(b):
                    problems.append(f"{name}: {text.count(a)} of {a} but {text.count(b)} of {b}")
            using = {u.replace("\\", "/").split("/")[-1].lower() for u in re.findall(r"#using\s+([\w\\/]+)", text)}
            space = re.search(r"#namespace\s+(\w+)", text)
            here = functions[space[1].lower() if space else path.stem.lower()]
            line_of = lambda at: text.count("\n", 0, at) + 1
            for m in re.finditer(r"(?:(\w+)::)?\b(\w+)\s*\(", text):
                there, call = (m[1] or "").lower(), m[2].lower()
                if call in WORDS or text[:m.start()].rstrip().endswith("function") or re.search(r"#\w+\s*$", text[:m.start()].split("\n")[-1]) or re.match(r"[A-Z_0-9]+$", m[2]):
                    continue
                where, n = f"{name} line {line_of(m.start())}: {m[0].rstrip('( ')}()", split_args(text, m.end())
                if there:
                    if call not in functions.get(there, {}):
                        problems.append(f"{where} isn't in the stock scripts")
                        continue
                    if not files[there] & using and path.stem.lower() not in files[there]:
                        problems.append(f"{where} needs a #using for {'/'.join(sorted(files[there]))}")
                    if n > functions[there][call][1]:
                        problems.append(f"{where} is given {n} settings but takes {functions[there][call][1]}")
                    if functions[there][call][2] and path.stem.lower() not in files[there]:
                        problems.append(f"{where} is private, so only its own file can use it")
                elif call in here:
                    if n > here[call][1]:
                        problems.append(f"{where} is given {n} settings but takes {here[call][1]}")
                elif call not in known:
                    low, high, side = manual.get(call, (0, 0, ""))
                    if side not in ("Both", {"gsc": "Server", "csc": "Client"}[kind]):
                        problems.append(f"{where} is never used in the stock scripts, and isn't in Treyarch's guide")
                    elif not low <= n <= high:
                        problems.append(f"{where} is given {n} settings but takes {low} to {high}")
            if path in ours and f"scriptparsetree,scripts/zm/{name}" not in zone:
                problems.append(f"{name} is not in the zone file")
            for script in re.findall(r"(?m)^\s*#using\s+([\w\\/]+)", text):
                asset = f"scriptparsetree,{script.replace(chr(92), '/').lower()}.{kind}"
                if asset not in there_at_load:
                    problems.append(f"{name} uses {asset.split(',')[1]}, which isn't in the game or the zone file. Add this line to the zone file:  {asset}")
            for model in re.findall(r'#precache\(\s*"model",\s*"([^"]+)"', raw):
                if f"xmodel,{model.lower()}" not in there_at_load:
                    problems.append(f"{name} uses the model {model}, which isn't in the game or the zone file")
            for effect in {*re.findall(r'#precache\(\s*"(?:client_)?fx",\s*"([^"]+)"', raw), *re.findall(r'level\._effect\[\s*"[^"]+"\s*\]\s*=\s*"([^"]+)"', raw)}:
                if not (stock.parent / "fx" / f"{effect}.efx").exists():
                    problems.append(f"{name} uses the effect {effect}, which the Mod Tools don't have")
                elif f"fx,{effect.lower()}" not in there_at_load:
                    problems.append(f"{name} uses the effect {effect}, which isn't in the game or the zone file. Add this line to the zone file:  fx,{effect}")
            for insert in re.findall(r"#insert\s+([\w\\/.]+);", text):
                if not (stock.parent / insert.replace("\\", "/")).exists():
                    problems.append(f"{name} inserts {insert}, which doesn't exist")
            print(f"  {name}: {len(re.findall(chr(10), raw))} lines")
    if problems:
        sys.exit("PROBLEMS:\n  " + "\n  ".join(problems))
    print("Every call in our scripts matches the stock ones, and everything they ask for is packed.")


if __name__ == "__main__":
    main()
