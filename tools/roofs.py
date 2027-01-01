"""The roofs: on the castle's towers, the towers in the outer wall, the gates, and the houses against the wall.

All of them go with the Bell Tower and the Charnel Tower: the same wooden shingles, a flare at the bottom, and pale caps along the
ridges. Some stand on a boarded wooden gallery that juts out over the stone, like the Charnel Tower's. Others have eight sides,
like the Bell Tower's. tools/scene.py and tools/greybox.py both draw them from V.PARTS, so the browser castle and the game match.
Nobody can touch any of it: the walls underneath are what you bump into.
"""
from math import cos, pi, radians, sin

import castle as C
from village import PARTS, At, flared_roof, r2

made = []
# The towers in the outer wall, by which corner of it they stand on
GALLERY_BASTIONS, EIGHT_BASTIONS = (1, 10, 16, 19), (4, 7, 13, 22)
# The Bell Tower's roof: (how far out, how far up), for a roof that's 1 wide where it bends
CURVE = ((1.2, 0), (1, .1), (.76, .24), (.52, .46), (.28, .73), (.03, 1))


def ring(x, y, r, sides=16):
    return [r2(p) for p in C.ngon(x, y, r, sides)]


def eight(x, y, r):
    """Eight sides, with a flat one facing each way. r is how far it is to the middle of a side."""
    return ring(x, y, r / cos(pi / 8), 8)


def _caps(low, high, z1, z2, r):
    for (x1, y1), (x2, y2) in zip(low, high):
        PARTS.append(("rod", "RIDGE", (x1, y1, z1 + 1), (x2, y2, z2 + 1), r))


def _tip(x, y, z, k=1.0, cross=False):
    """A pale cap, a gilded ball and a spike."""
    PARTS.append(("loft", "RIDGE", ring(x, y, 9 * k, 8), ring(x, y, 5 * k, 8), z - 10 * k, z + 4 * k))
    PARTS.append(("loft", "BRASS", ring(x, y, 2.6 * k, 8), ring(x, y, 6 * k, 8), z + 4 * k, z + 9 * k))
    PARTS.append(("loft", "BRASS", ring(x, y, 6 * k, 8), ring(x, y, 2.6 * k, 8), z + 9 * k, z + 15 * k))
    PARTS.append(("loft", "IRON", ring(x, y, 1.6 * k, 6), ring(x, y, .6, 6), z + 14 * k, z + 44 * k))
    if cross:
        PARTS.append(("rod", "IRON", (x - 9 * k, y, z + 33 * k), (x + 9 * k, y, z + 33 * k), 1.2))


def eight_sided(x, y, r, z, high, levels=CURVE, cap=3.2, k=1.0, cross=False):
    """Like the Bell Tower's. r is from the middle to the wall underneath."""
    steps = [(eight(x, y, max(r * s, 2)), round(z + high * up, 1)) for s, up in levels]
    for (low, z1), (high_, z2) in zip(steps, steps[1:]):
        PARTS.append(("loft", "SHINGLE", low, high_, z1, z2))
        _caps(low, high_, z1, z2, cap)
    _tip(x, y, steps[-1][1], k, cross)


def _slit(x, y, turn, r, z):
    """A dark slot to look out of."""
    t = radians(turn)
    PARTS.append(("up", "LEAD", (round(x + r * cos(t), 2), round(y + r * sin(t), 2), round(-sin(t), 5), round(cos(t), 5)), [(-6, z), (6, z), (6, z + 24), (-6, z + 24)], -1.4, 1))


def round_gallery(x, y, r, z, high=60, rise=180, out=18):
    """Like the Charnel Tower's: a boarded gallery that juts out on brackets over a round stone wall, with a round roof.
    r is where the stone is, and z is the bottom of the boards."""
    wall, post = r + out - 4, r + out
    for k in range(16):
        t = radians(22.5 * k + 11.25)
        at = lambda d, up: (round(x + d * cos(t), 2), round(y + d * sin(t), 2), up)
        PARTS.append(("rod", "BEAM", at(r - 2, z - 35), at(post - 2, z - 5), 3))  # it starts on the stone, above any arch
        PARTS.append(("rod", "BEAM", at(post - 1, z - 3), at(post - 1, z + high), 3.4))
        if k % 3 == 1:
            _slit(x, y, 22.5 * k, wall * cos(pi / 16), z + 28)
    PARTS.append(("loft", "LOGS", ring(x, y, wall), ring(x, y, wall), z, z + high))
    for lo, hi, d in ((-8, 0, 1), (20, 25, .5), (high - 8, high - 2, 0)):  # the beams it stands on, a rail and the top plate
        PARTS.append(("loft", "BEAM", ring(x, y, post + d), ring(x, y, post + d), z + lo, z + hi))
    top = z + high
    PARTS.append(("loft", "SHINGLE", ring(x, y, post + 24), ring(x, y, post - 2), top - 6, top + 20))
    PARTS.append(("loft", "SHINGLE", ring(x, y, post - 2), ring(x, y, 5), top + 20, top + 20 + rise))
    _tip(x, y, top + 20 + rise)


# --- The houses against the wall ----------------------------------------------------------------

def gallery(a, d1, d2, w1, w2, z, high, out=9):
    """The same boards round the top of a house. They leave out its back, which stands against the castle's wall."""
    box = lambda stuff, more, z1, z2: a.box(stuff, d1, d2 + more, w1 - more, w2 + more, z1, z2)
    box("LOGS", out - 3, z, z + high)
    box("BEAM", out + 1, z - 7, z)
    box("BEAM", out + .6, z + high - 7, z + high)
    sides = [(lambda s, d: (d2 + d, s), w1 - out + 3, w2 + out - 3), (lambda s, d: (s, w1 - d), d1 + 3, d2 + out - 3), (lambda s, d: (s, w2 + d), d1 + 3, d2 + out - 3)]
    for side, (at, lo, hi) in enumerate(sides):
        n = max(2, round((hi - lo) / 52))
        for k in range(n + 1):
            s = lo + (hi - lo) * k / n
            if side and k == n:  # the corner has its post already
                continue
            a.rod("BEAM", (*at(s, out - 1), z), (*at(s, out - 1), z + high - 6), 3.2)
            if 0 < k < n or side:
                a.rod("BEAM", (*at(s, 0), z - 32), (*at(s, out - 2), z - 5), 2.6)
        a.rod("BEAM", (*at(lo, out - 1.5), z + high * .44), (*at(hi, out - 1.5), z + high * .44), 2.6)
        if not side:
            for k in range(0, n, 2):
                s = lo + (hi - lo) * (k + .5) / n
                a.front("LEAD", [(s - 6, z + high * .52), (s + 6, z + high * .52), (s + 6, z + high - 9), (s - 6, z + high - 9)], d2 + out - 4, d2 + out - 2.2)


def turret(a, d, w, z, r=17, high=42, rise=84):
    """A little eight-sided one on the ridge, open at the sides, with a bell in it."""
    x, y = a.spot(d, w)
    z += a.z
    PARTS.append(("loft", "SHINGLE", eight(x, y, r + 9), eight(x, y, r), z - 26, z))
    for px, py in eight(x, y, r - 2):
        PARTS.append(("rod", "BEAM", (px, py, z - 2), (px, py, z + high), 2.4))
    for lo, hi in ((0, 5), (high - 6, high)):
        PARTS.append(("loft", "BEAM", eight(x, y, r), eight(x, y, r), z + lo, z + hi))
    for r1, r2_, z1, z2 in ((9, 7.6, 10, 15), (7.6, 5.4, 15, 24), (5.4, 1.6, 24, 29)):
        PARTS.append(("loft", "BRASS", ring(x, y, r1, 10), ring(x, y, r2_, 10), z + z1, z + z2))
    eight_sided(x, y, r + 3, z + high - 3, rise, ((1.45, 0), (1.05, .13), (.55, .5), (.08, 1)), 1.8, .5, True)


def spire(a, d1, d2, w1, w2, high, rise, over=18):
    """An eight-sided roof on a square house: a square with its corners cut at the bottom, and even sides further up."""
    md, mw = (d1 + d2) / 2, (w1 + w2) / 2

    def cut(hd, hw, c):
        return [a.spot(md + d, mw + w) for d, w in ((-hd, -hw + c), (-hd, hw - c), (-hd + c, hw), (hd - c, hw), (hd, hw - c), (hd, -hw + c), (hd - c, -hw), (-hd + c, -hw))]
    hd, hw = (d2 - d1) / 2, (w2 - w1) / 2
    levels = [(hd + over, hw + over, over * 1.6), (hd - 12, hw - 12, 20)] + [(hd * s, hw * s, min(hd, hw) * s * .586) for s in (.6, .34, .05)]
    zs = [a.z + high + z for z in (-5, 20, 20 + rise * .34, 20 + rise * .62, 20 + rise)]
    rings = [cut(*lv) for lv in levels]
    for low, top, z1, z2 in zip(rings, rings[1:], zs, zs[1:]):
        PARTS.append(("loft", "SHINGLE", low, top, round(z1, 1), round(z2, 1)))
        _caps(low, top, z1, z2, 2.8)
    _tip(*a.spot(md, mw), zs[-1], .7)


def lean_to(a, d1, d2, w1, w2, high, rise, over=14, stuff="LOGS"):
    """A roof that leans on the castle's wall, with the same flare and pale caps."""
    bend, eave = (d2 - 18, high + 9), (d2 + 22, high - 3)
    top = d1, high + rise
    lo, hi = w1 - over, w2 + over
    a.side(stuff, [(d1, high), (d2 - 1, high), (bend[0], bend[1] - 2), (d1, bend[1] - 2)], w1, w2)
    a.side(stuff, [(d1, bend[1] - 2), (bend[0], bend[1] - 2), (d1, top[1] - 2)], w1, w2)
    for (p, q) in ((top, bend), (bend, eave)):
        a.side("SHINGLE", [(p[0], p[1]), (q[0], q[1]), (q[0], q[1] + 6), (p[0], p[1] + 6)], lo, hi)
        for w in (lo, hi):
            a.rod("RIDGE", (p[0], w, p[1] + 4), (q[0], w, q[1] + 4), 3)
    a.rod("RIDGE", (top[0] + 2, lo, top[1] + 6), (top[0] + 2, hi, top[1] + 6), 3.2)
    return top[1]


WALLS_OF = {"wood": "LOGS", "stone": "STONE", "moss_stone": "STONE", "dark_stone": "CRYPT", "plaster": "PLASTER"}


def _house(b, g):
    (nx, ny), back = g["n"], 2 if b.side == "in" else -4
    ox, oy = (g["bl"][0] + g["br"][0]) / 2, (g["bl"][1] + g["br"][1]) / 2
    a = At(ox - nx * back, oy - ny * back, (round(nx, 5), round(ny, 5)), b.base_z, b.name)
    W, h = b.width / 2, b.h_wall
    d1, d2, edge = back, b.depth, 0
    if "gallery" in b.top:
        edge = 9
        gallery(a, d1, d2, -W, W, h - 46, 46, edge)
    if b.roof_style == "lean":
        peak = lean_to(a, d1, d2, -W, W, h, b.roof_h * 1.25, stuff=WALLS_OF[b.wall_mat])
    elif b.roof_style == "spire":
        spire(a, d1, d2, -W, W, h, b.roof_h)
        peak = h + b.roof_h * .6
    else:
        peak = flared_roof(a, d1, d2 + edge, -W - edge, W + edge, h, b.roof_h, over=18, back=0)
    if "turret" in b.top:
        turret(a, (d1 + d2) / 2, 0, peak - 6)
    if b.chimney:
        d, w = b.depth * .35, b.width * .28
        a.box("STONE", d - 14, d + 14, w - 14, w + 14, h - 4, peak + 16)
        a.box("PLINTH", d - 17, d + 17, w - 17, w + 17, peak + 16, peak + 21)


# --- Everything -----------------------------------------------------------------------------------

def bastion_top(y):
    return 420 if y >= 192 else 360


def make(oval, houses, geom, gates):
    """oval is the corners of the outer wall. gates is [(door, the top of its wall)] for the arches along the wall walk."""
    if made:
        return
    made.append(1)
    for k in GALLERY_BASTIONS:
        x, y = oval[k]
        round_gallery(x, y, 97, bastion_top(y) - 2, 58, 170, 20)
    for k in EIGHT_BASTIONS:
        x, y = oval[k]
        eight_sided(x, y, 112, bastion_top(y) + 14, 250)
    for name, (top, high) in C.TOWERS.items():
        x, y = (sum(p[i] for p in C.ROOMS[name]) / len(C.ROOMS[name]) for i in (0, 1))
        if "Round" in name:
            round_gallery(round(x), round(y), 158, top + 2, 62, high + 10, 22)
        else:
            eight_sided(round(x), round(y), 168 if "Octagon" in name else 148, top + 8, high + 50)
    for x, y in C.PINNACLES:
        eight_sided(x, y, 24, 555, 104, ((1.3, 0), (.95, .14), (.45, .55), (.06, 1)), 1.6, .5)
    for b in houses:
        _house(b, geom(b))
    for d, top in gates:
        x, y = (d.x1 + d.x2) / 2, (d.y1 + d.y2) / 2
        wide, deep = (d.x2 - d.x1) / 2 + 36, (d.y2 - d.y1) / 2
        out = (0, 1) if d.x2 - d.x1 > d.y2 - d.y1 else (1, 0)
        if out == (1, 0):
            wide, deep = (d.y2 - d.y1) / 2 + 36, (d.x2 - d.x1) / 2
        a, deep = At(x, y, out, top, f"gate {d.n}"), max(deep, 24)
        flared_roof(a, -deep, deep, -wide, wide, 0, 62, over=14 if deep == 24 else 20)
