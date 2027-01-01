"""Check where zombies can walk in the map that was last built, without playing it.

  python tools/paths.py "<Mod Tools folder>"

Compile writes the zombies' ground to zm_zvonov_navmesh.hkt as flat pieces joined by links. This follows the links from
the Great Chapel Hall, as if every door were open, and lists any area, house or spawn point they don't lead to.
"""
import array
import collections
import sys
from pathlib import Path

import castle as C
import layout as L
import village as V

INCH = .0254  # the file is in metres


def number(d, i):
    """A whole number takes as many bytes as it needs: (number, where the next one starts)."""
    b = d[i]
    minus, v, s = b & 1, (b >> 1) & 63, 6
    i += 1
    while b & 128 and i < len(d):
        b = d[i]
        v |= (b & 127) << s
        s += 7
        i += 1
    return (-v if minus else v), i


def longest(d, stop, fits):
    """The longest run of numbers that fit: (how many, where it starts, where it ends)."""
    best, i = (0, 0, 0), 0
    while i < stop:
        j, before, n = i, None, 0
        while j < stop:
            v, k = number(d, j)
            if not fits(v, before):
                break
            before, n, j = v, n + 1, k
        best = max(best, (n, i, j))
        i = max(i + 1, j if n > 50 else 0)
    return best


def read(path):
    """The pieces of ground, as lists of corners, and which pieces each one leads to."""
    d = path.read_bytes()
    n = len(d) // 16
    f = array.array("f")
    f.frombytes(d[:n * 16])
    runs, run = [], 0
    for i in range(n + 1):
        p = f[4 * i:4 * i + 3] if i < n else ()
        if i < n and all(v == v and abs(v) < 100 and (v == 0 or abs(v) > 1e-4) for v in p) and max(map(abs, p)) > 1:
            run += 1
        else:
            runs.append((run, i - run))
            run = 0
    count, at = max(runs)
    points = [tuple(v / INCH for v in f[4 * k:4 * k + 3]) for k in range(at, at + count)]

    # Each piece's first link, then a column of every link's corner, and one of its other end
    pieces, i, _ = longest(d, at * 16, lambda v, before: v == 0 if before is None else 3 <= v - before <= 60)
    first = []
    for _ in range(pieces):
        v, i = number(d, i)
        first.append(v)
    _, i, _ = longest(d, at * 16, lambda v, before: 0 <= v < count)
    row = []
    while i < at * 16 and len(row) < 5 * first[-1]:
        v, i = number(d, i)
        row.append(v)
    for links in range(first[-1] + 3, first[-1] + 20):
        for t in range(60):
            a, b, twin = (row[t + k * (links + 1):t + k * (links + 1) + links] for k in range(3))
            spans = list(zip(first, first[1:] + [links]))
            if len(twin) == links and all(b[q - 1] == a[p] for p, q in spans) and all(b[k] == a[k + 1] for p, q in spans for k in range(p, q - 1)):
                owner = [k for k, (p, q) in enumerate(spans) for _ in range(q - p)]
                leads = collections.defaultdict(set)
                for k, o in enumerate(twin):
                    if 0 <= o < links:
                        leads[owner[k]].add(owner[o])
                return [[points[a[k]] for k in range(p, q)] for p, q in spans], leads
    sys.exit("Couldn't make sense of the zombie path file.")


def check(pieces, leads):
    flat = []
    for q in pieces:
        ring = [p[:2] for p in q]
        flat.append((ring if L.poly_area(ring) > 0 else ring[::-1], min(p[2] for p in q), max(p[2] for p in q)))

    def under(x, y, z, near=3):
        hits = [(abs((lo + hi) / 2 - z), k) for k, (ring, lo, hi) in enumerate(flat) if lo - 24 <= z <= hi + 24 and C.inside(x, y, ring, -near)]
        return min(hits)[1] if hits else None

    spots = {z.name: L.home3_of(z.key) for z in L.ZONES}
    spots.update({h["name"]: (*h["inside"], h["z"]) for h in V.HOUSE_DOORS})
    spots.update({st.name: ((st.x1 + st.x2) / 2, (st.y1 + st.y2) / 2, (st.z_from + st.z_to) / 2) for st in L.STAIRS})
    spots.update({f"spawn {s.name}": (s.x, s.y, s.z) for some in L.SPAWNS.values() for s in some})
    todo = [under(*L.home3_of("start_zone"))]
    seen = set(todo)
    while todo:
        for o in leads[todo.pop()] - seen:
            seen.add(o)
            todo.append(o)
    lost = [name for name, at in spots.items() if under(*at, 11 if name.startswith("spawn") else 3) not in seen]
    print(f"Zombies can walk on {len(seen)} of {len(pieces)} pieces of ground, and reach {len(spots) - len(lost)} of {len(spots)} places.")
    for name in lost:
        print(f"  They can't reach {name}")
    return not lost


if __name__ == "__main__":
    sys.exit(0 if check(*read(Path(sys.argv[1]) / "share/raw/maps/zm/zm_zvonov_navmesh.hkt")) else 1)
