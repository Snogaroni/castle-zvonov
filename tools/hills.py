"""The rolling ground outdoors: smooth rises and hollows through the yards, the Forge, and the village.

Everything that stands on the ground keeps its feet on the flat: the ground only starts to rise a few steps away from walls, doors,
stairs, furniture, puddles, and spawn points. So puddles lie in the hollows, and nothing gets buried or left hanging.
tools/greybox.py makes it out of bendy sheets you can walk on, tools/scene.py draws the same ground in the browser castle, and the paths,
grass, and stains are laid over it with over(). There's none of it indoors.
"""
import random
from functools import lru_cache
from math import atan2, ceil, cos, degrees, floor, hypot, pi, radians, sin

import atmosphere as ATM
import castle as C
import ground as G
import layout as L
import village as V
import walks as W

FINE = 12                       # inches between the spots that are checked
CELL = 24                       # and between the corners of the sheets
HIGH = 15                       # how far the highest ground rises
FLAT, FULL = 25, 145            # this close to anything it is flat, and this far away it is as high as it likes
SUNK = 1.2                      # the edge of a sheet goes this far under the flat ground, so there's no edge to see
YARDS = {"south_bailey": 64, "east_bailey": 64, "west_bailey": 64, "north_bailey": 64, "forge_zone": 32, "village_zone": 0}
SMALL = ("p7_foliage", "p7_cai_foliage", "zvonov_scatter")   # these follow the ground instead of keeping it flat
X0, Y0, X1, Y1 = -2304, -3312, 2304, 2064
NX, NY = (X1 - X0) // FINE + 1, (Y1 - Y0) // FINE + 1
smooth = lambda t: (lambda q: q * q * q * (q * (q * 6 - 15) + 10))(max(0.0, min(1.0, t)))


def _noise(seed):
    """Smooth, slow waves with no pattern to them, from 0 to 1."""
    rng = random.Random(seed)
    table = [[rng.random() for _ in range(64)] for _ in range(64)]

    def at(x, y):
        i, j = floor(x), floor(y)
        u, v = smooth(x - i), smooth(y - j)
        get = lambda a, b: table[b & 63][a & 63]
        return (get(i, j) * (1 - u) + get(i + 1, j) * u) * (1 - v) + (get(i, j + 1) * (1 - u) + get(i + 1, j + 1) * u) * v
    return at


def _flats(part):
    """(outline, bottom, top) of one thing from V.PARTS."""
    kind, stuff, *rest = part
    if kind == "prism":
        return rest[0], rest[1], rest[2]
    if kind == "loft":
        low, high, z1, z2 = rest
        return max(low, high, key=lambda p: abs(L.poly_area(p))), z1, z2
    if kind == "up":
        (x, y, ux, uy), shape, a, b = rest
        n = (uy, -ux)
        wide = [p for p, _ in shape]
        return [(x + ux * u + n[0] * k, y + uy * u + n[1] * k) for u, k in ((min(wide), a), (max(wide), a), (max(wide), b), (min(wide), b))] + \
               [(x + ux * u - n[0] * k, y + uy * u - n[1] * k) for u, k in ((min(wide), a), (max(wide), a), (max(wide), b), (min(wide), b))], min(q for _, q in shape), max(q for _, q in shape)
    if kind == "rod":
        a, b, r = rest
        return [(a[0] - r, a[1] - r), (a[0] + r, a[1] + r), (b[0] + r, b[1] + r), (b[0] - r, b[1] - r)], min(a[2], b[2]) - r, max(a[2], b[2]) + r
    if kind == "log":
        x, y, r, z1, z2 = rest
        return C.ngon(x, y, r, 6), z1, z2
    return None


@lru_cache(maxsize=None)
def field():
    """(how high the ground rises at each spot, the flat ground there or None), row by row from the south."""
    level = [[None] * NX for _ in range(NY)]

    def each(poly, grow=0.0):  # every spot inside an outline, or within grow of the box around a small one
        x1, y1, x2, y2 = L.poly_bbox(poly)
        loose = grow or max(x2 - x1, y2 - y1) < FINE * 2
        for j in range(max(0, ceil((y1 - grow - Y0) / FINE - .5)), min(NY - 1, floor((y2 + grow - Y0) / FINE + .5)) + 1):
            for i in range(max(0, ceil((x1 - grow - X0) / FINE - .5)), min(NX - 1, floor((x2 + grow - X0) / FINE + .5)) + 1):
                if loose or L.point_in_poly(X0 + i * FINE, Y0 + j * FINE, poly):
                    yield i, j

    for fs in L.FLOOR_SLABS:
        if not fs.is_stair and YARDS.get(fs.zone) == fs.z and "Drawbridge" not in fs.name and "passage" not in fs.name and "threshold" not in fs.name:
            for i, j in each(fs.poly):
                level[j][i] = fs.z
    for fs in L.FLOOR_SLABS:  # steps, the gate's stone floor, and rooms
        if fs.is_stair or not YARDS.get(fs.zone) == fs.z or "passage" in fs.name or "threshold" in fs.name or "Drawbridge" in fs.name:
            if fs.z < 130:
                for i, j in each(fs.poly):
                    level[j][i] = None

    busy = [[False] * NX for _ in range(NY)]

    def keep(poly, z1, z2, grow=0.0):
        for i, j in each(poly, grow):
            g = level[j][i]
            if g is not None and z1 < g + 50 and z2 > g + .4:
                busy[j][i] = True

    spot = lambda x, y, r, z: keep(C.ngon(x, y, r, 10), z - 2, z + 30)
    for w in L.WALLS:
        keep(w.poly, w.z1, w.z2, 6)
    for b in L.INNER_BUILDINGS:
        keep(L.building_geom(b)["poly"], b.base_z, 999)
    for _, poly, low, high in V.ROOMS:
        keep(poly, low - 1, high)
    for poly in L.GATEHOUSE + C.SOLID + [L.rect_poly(s.x1, s.y1, s.x2, s.y2) for s in L.STAIRS] + [C.ngon(W.TX, W.TY, W.RAIL_OUT, 16)]:
        keep(poly, -999, 999)
    for st in L.WINDERS:
        for poly, _ in st.treads():
            keep(poly, -999, 999)
    for d in L.DOORS:
        spot((d.x1 + d.x2) / 2, (d.y1 + d.y2) / 2, 74, d.z)
    for d in V.HOUSE_DOORS:
        spot(*d["outside"], 50, level[round((d["outside"][1] - Y0) / FINE)][round((d["outside"][0] - X0) / FINE)] or 0)
    for it in L.ITEMS:
        spot(it.x, it.y, 48, it.z)
    for spots in L.SPAWNS.values():
        for s in spots:
            spot(s.x, s.y, 34, s.z)
    for part in V.PARTS:
        flat = _flats(part) if part[0] not in ("picture", "skin", "hill") else None
        if flat and flat[1] < 90:
            keep(*flat)
    for _, poly, z1, z2, _ in V.DECKS:
        keep(poly, z1, z2)
    for b in L.STRUCTURES:
        keep(L.rect_poly(b.x1, b.y1, b.x2, b.y2), b.z1, b.z2)
    for what, low, high, z1, z2 in L.WORN_STONE:
        keep(low, z1, z2)
    for name, x, y, z, _, size in V.MODELS + V.TREES:
        if not name.startswith(SMALL):
            spot(x, y, (30 if name.startswith("zvonov") else 16) * min(size, 2), z)
    for p in L.PROPS:
        spot(p.x, p.y, 26, p.z)
    for _, rows in V.EARTH:
        keep([rows[0][0][:2], rows[-1][0][:2], rows[-1][-1][:2], rows[0][-1][:2]], rows[0][0][2] - 2, rows[0][0][2] + 20)
    for x, y, r in ATM.PUDDLES:
        spot(x, y, max(12, r - 20), level[min(NY - 1, max(0, round((y - Y0) / FINE)))][min(NX - 1, max(0, round((x - X0) / FINE)))] or 0)

    # How far every spot is from the nearest thing, or from the edge of the ground
    far = [[0.0 if level[j][i] is None or busy[j][i] else 1e9 for i in range(NX)] for j in range(NY)]
    for j in range(1, NY):  # where one yard's ground is lower than the next
        for i in range(1, NX):
            if level[j][i] != level[j][i - 1] or level[j][i] != level[j - 1][i]:
                far[j][i] = 0.0
    a, b = FINE, FINE * 2 ** .5
    for rows, cols, s in ((range(1, NY), range(1, NX - 1), -1), (range(NY - 2, -1, -1), range(NX - 2, 0, -1), 1)):
        for j in rows:
            row, last = far[j], far[j + s]
            for i in cols:
                if row[i]:
                    row[i] = min(row[i], row[i + s] + a, last[i] + a, last[i - 1] + b, last[i + 1] + b)
    big, small, out = _noise("rolling"), _noise("ground"), []
    for j in range(NY):
        row = []
        for i in range(NX):
            d = far[j][i]
            if d <= FLAT:
                row.append(0.0)
                continue
            x, y = X0 + i * FINE, Y0 + j * FINE
            n = .68 * big(x / 330, y / 330 + 9) + .32 * small(x / 170 + 5, y / 170)
            row.append(HIGH * smooth((d - FLAT) / (FULL - FLAT)) * smooth((n - .1) / .5))
        out.append(row)
    for _ in range(4):  # the distance has creases in it, halfway between things. Smooth them out
        out = [[0.0 if far[j][i] <= FLAT or not (0 < i < NX - 1 and 0 < j < NY - 1) else
                (4 * out[j][i] + 2 * (out[j][i - 1] + out[j][i + 1] + out[j - 1][i] + out[j + 1][i]) + out[j - 1][i - 1] + out[j - 1][i + 1] + out[j + 1][i - 1] + out[j + 1][i + 1]) / 16
                for i in range(NX)] for j in range(NY)]
    return out, level


@lru_cache(maxsize=None)
def corner(i, j):
    """How high the ground rises at a corner of the sheets, i across and j up."""
    a, b = i * CELL // FINE, j * CELL // FINE
    high = field()[0]
    return high[b][a] if 0 <= a < NX and 0 <= b < NY else 0.0


def lift(x, y, z):
    """How far the ground has risen at (x, y), if the flat ground there is at z. The same slope the sheets have, so nothing sinks in."""
    u, v = (x - X0) / CELL, (y - Y0) / CELL
    i, j = floor(u), floor(v)
    a, b, c, d = corner(i, j), corner(i + 1, j), corner(i, j + 1), corner(i + 1, j + 1)
    if a + b + c + d < .01:
        return 0.0
    near = field()[1][max(0, min(NY - 1, round((y - Y0) / FINE)))][max(0, min(NX - 1, round((x - X0) / FINE)))]
    if near is None or abs(near - z) > 3:
        return 0.0
    u, v = u - i, v - j
    a, b, c, d = (k if k > .05 else -SUNK for k in (a, b, c, d))
    return max(0.0, a + (b - a) * u + (d - b) * v if u > v else a + (d - c) * u + (c - a) * v)


def tilt(x, y, z, yaw):
    """(pitch, yaw, roll) of something lying on the slope."""
    dx, dy = (lift(x + 20, y, z) - lift(x - 20, y, z)) / 40, (lift(x, y + 20, z) - lift(x, y - 20, z)) / 40
    c, s = cos(radians(yaw)), sin(radians(yaw))
    return round(-degrees(atan2(dx * c + dy * s, 1)), 2), yaw, round(degrees(atan2(-dx * s + dy * c, 1)), 2)


def over(rows, above=.3, pick=lambda p: p[2]):
    """Lay a grid of points (x, y, z, ...) over the ground. Where the ground bends upwards under it, it's lifted just enough to stay on top."""
    up = [[lift(p[0], p[1], pick(p)) for p in row] for row in rows]
    if not any(map(any, up)):
        return rows
    more = [[0.0] * len(row) for row in rows]
    for j, row in enumerate(rows):
        for i, p in enumerate(row):
            for dj, di in ((0, 1), (1, 0), (1, 1), (1, -1)):
                if j + dj < len(rows) and 0 <= i + di < len(row):
                    q = rows[j + dj][i + di]
                    poke = max(lift(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, pick(p)) - up[j][i] * (1 - t) - up[j + dj][i + di] * t for t in (.25, .5, .75))
                    if poke > .02:
                        more[j][i], more[j + dj][i + di] = max(more[j][i], poke), max(more[j + dj][i + di], poke)
    return [[(p[0], p[1], round(p[2] + up[j][i] + more[j][i] * 1.15, 2), *p[3:]) for i, p in enumerate(row)] for j, row in enumerate(rows)]


@lru_cache(maxsize=None)
def sheets(most=12):
    """The rolling ground itself, as (flat ground, rows of points (x, y, z)) with a corner every CELL inches."""
    nx, ny = (X1 - X0) // CELL, (Y1 - Y0) // CELL
    level = field()[1]
    flat = lambda i, j: level[j * CELL // FINE][i * CELL // FINE]
    todo = {}
    for j in range(ny):
        for i in range(nx):
            if max(corner(i, j), corner(i + 1, j), corner(i, j + 1), corner(i + 1, j + 1)) > .05:
                todo[i, j] = next(flat(a, b) for a, b in ((i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1)) if corner(a, b) > .05)
    out = []
    for i, j in sorted(todo, key=lambda k: (k[1], k[0])):
        z = todo.get((i, j))
        if z is None:
            continue
        wide = 1
        while wide < most and todo.get((i + wide, j)) == z:
            wide += 1
        tall = 1
        while tall < most and all(todo.get((i + k, j + tall)) == z for k in range(wide)):
            tall += 1
        for b in range(tall):
            for a in range(wide):
                del todo[i + a, j + b]
        out.append((z, [[(X0 + a * CELL, Y0 + b * CELL, round(z + (corner(a, b) if corner(a, b) > .05 else -SUNK), 2)) for a in range(i, i + wide + 1)] for b in range(j, j + tall + 1)]))
    return [(z, [list(line) for line in zip(*rows)]) for z, rows in out]  # stacked to the east, so they face up


def drift(x, y, z, long, wide, yaw, high, seed, n=14, m=8):
    """A bank of earth against a wall or a kerb: one smooth mound, with its edge under the ground."""
    noise, a = _noise(seed), radians(yaw)
    rows = []
    for j in range(m + 1):
        row = []
        for i in range(n + 1):
            u, v = 2 * i / n - 1, 2 * j / m - 1
            far = hypot(u, v) * (.86 + .3 * noise(u * 2.2 + 7, v * 2.2 + 7))
            px, py = x + cos(a) * u * long / 2 - sin(a) * v * wide / 2, y + sin(a) * u * long / 2 + cos(a) * v * wide / 2
            up = high * smooth(1 - far) * (.8 + .4 * noise(u * 5 + 3, v * 4 + 1))
            row.append((round(px, 2), round(py, 2), round(z + lift(px, py, z) + (up if up > .1 else -SUNK), 2)))
        rows.append(row)
    return [list(line) for line in zip(*rows)]


@lru_cache(maxsize=None)
def horizon_sheets():
    """Water-tight rolling Bohemian hillside patches wrapping the outer meadow up to the skybox walls."""
    wx0, wy0, wx1, wy1 = V.WORLD
    fx0, fy0, fx1, fy1 = V.HILL_FOOT
    span = lambda a, b, n: [round(a + (b - a) * k / n, 1) for k in range(n + 1)]
    xs = span(wx0, fx0, 8) + span(fx0, fx1, 28)[1:] + span(fx1, wx1, 8)[1:]
    ys = span(wy0, fy0, 8) + span(fy0, fy1, 32)[1:] + span(fy1, wy1, 8)[1:]
    # Tile the 4 outer strips on this single shared grid so corners meet with zero seams
    strips = [
        ("hill W", range(0, 8), range(0, len(ys) - 1)),
        ("hill E", range(len(xs) - 9, len(xs) - 1), range(0, len(ys) - 1)),
        ("hill S", range(8, len(xs) - 9), range(0, 8)),
        ("hill N", range(8, len(xs) - 9), range(len(ys) - 9, len(ys) - 1)),
    ]
    out, step = [], 10
    for tag, ir, jr in strips:
        i0, i1, j0, j1 = ir.start, ir.stop, jr.start, jr.stop
        for ci, a in enumerate(range(i0, i1, step)):
            b = min(i1, a + step)
            for cj, c in enumerate(range(j0, j1, step)):
                d = min(j1, c + step)
                # Outer index increasing in x, inner increasing in y -> faces UP (+z) in BO3 & walk.html
                rows = [[(xs[i], ys[j], V.horizon_z(xs[i], ys[j])) for j in range(c, d + 1)] for i in range(a, b + 1)]
                out.append((f"{tag} {ci}_{cj}", rows))
    return out


def laid():
    """Every sheet with one of our own pictures on it, with the stains laid over the ground."""
    return [(name, picture, over(rows) if picture == "stains" else rows) for name, picture, rows in V.SHEETS]


def flat_stain(x, y, z, wide, high, yaw, off=.45):
    """Rows (x, y, z, across, down) for one of the Mod Tools' own stains on the ground."""
    a, n = radians(yaw), 8 if lift(x, y, z) or lift(x + wide / 3, y, z) or lift(x - wide / 3, y, z) or lift(x, y + high / 3, z) or lift(x, y - high / 3, z) else 1
    spot = lambda u, v: (round(x + cos(a) * (u - .5) * wide - sin(a) * (v - .5) * high, 2), round(y + sin(a) * (u - .5) * wide + cos(a) * (v - .5) * high, 2), round(z + off, 2))
    return over([[(*spot(i / n, j / n), i / n, 1 - j / n) for j in range(n + 1)] for i in range(n + 1)])


def settle(_done=[]):
    """Put the plants and the loose boards and stones on top of the ground. Everything else is already on the flat."""
    if _done:
        return
    _done.append(1)
    for k, (name, x, y, z, turn, size) in enumerate(V.MODELS):
        if name.startswith(SMALL):
            up = lift(x, y, z)
            if up:
                V.MODELS[k] = (name, x, y, round(z + up - (.3 if "foliage" in name else 0), 2), tilt(x, y, z, turn) if name == "zvonov_scatter" and not isinstance(turn, tuple) else turn, size)
