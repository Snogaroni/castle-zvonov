"""The shape of the central castle: every curve, corner, tower and bay, plus the balcony that wraps around it.

Change a shape in ROOMS or PROWS and the walls, floors, towers, windows and balcony all follow it.
tools/layout.py turns this into walls and floors. Everything is made of convex pieces, because a BO3 brush can't have a dent.
"""
import random
from math import atan2, cos, hypot, pi, sin, tan

CORE = (-768, -512, 768, 640)  # the original rectangle, still the heart of the castle
WALL = 32                      # castle wall thickness
BALCONY = 184                  # wall face to the outside of the stone that carries the balcony
RAIL = 24                      # how thick that stone is, from the ground up to the top of the railing
LEDGE = 32                     # how high every low wall is that you can shoot down over: two rows of stone
RAIL_TOP = 256 + LEDGE         # on floor 2
PIER_TOP = RAIL_TOP + 22       # the round piers of the balcony's arches stand up past the railing
EPS = 1e-6


# --- Convex shape tools -------------------------------------------------------------------

def rect(x1, y1, x2, y2):
    return [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]


def ngon(cx, cy, r, sides):
    """A round-ish tower with flat faces to the north, south, east and west."""
    return [(cx + r * cos(2 * pi * (k + .5) / sides), cy + r * sin(2 * pi * (k + .5) / sides)) for k in range(sides)]


def soften(poly, r):
    """Round off the corners of a convex shape, like stone worn down by hands and weather."""
    out = []
    n = len(poly)
    for k in range(n):
        a, b, c = poly[k - 1], poly[k], poly[(k + 1) % n]
        l1, l2 = hypot(b[0] - a[0], b[1] - a[1]), hypot(c[0] - b[0], c[1] - b[1])
        u, v = ((b[0] - a[0]) / l1, (b[1] - a[1]) / l1), ((c[0] - b[0]) / l2, (c[1] - b[1]) / l2)
        turn = atan2(u[0] * v[1] - u[1] * v[0], u[0] * v[0] + u[1] * v[1])
        if turn < .35:
            out.append(b)
            continue
        t = min(r * tan(turn / 2), l1 * .4, l2 * .4)
        p, q = (b[0] - u[0] * t, b[1] - u[1] * t), (b[0] + v[0] * t, b[1] + v[1] * t)
        steps = 1 if turn < 1 else 3
        for i in range(steps + 1):
            f = i / steps
            w = 1 / cos(turn / 2) if 0 < f < 1 else 1  # near enough to a true arc
            m = 2 * f * (1 - f) / w
            out.append((p[0] * (1 - f) ** 2 + b[0] * m + q[0] * f ** 2, p[1] * (1 - f) ** 2 + b[1] * m + q[1] * f ** 2))
            total = (1 - f) ** 2 + m + f ** 2
            out[-1] = (out[-1][0] / total, out[-1][1] / total)
    return out


def area(poly):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])) / 2


def inside(x, y, poly, margin=0.0):
    """Inside a counter-clockwise convex shape, at least margin from its edges."""
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if ((bx - ax) * (y - ay) - (by - ay) * (x - ax)) / hypot(bx - ax, by - ay) < margin:
            return False
    return True


def _cut(poly, a, b, keep_left):
    """The part of poly on one side of the line a -> b."""
    s = 1 if keep_left else -1
    size = hypot(b[0] - a[0], b[1] - a[1])
    away = [s * ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) / size for p in poly]
    out = []
    for k, p in enumerate(poly):
        q, dp, dq = poly[(k + 1) % len(poly)], away[k], away[(k + 1) % len(poly)]
        if dp >= -EPS:
            out.append(p)
        if (dp > EPS and dq < -EPS) or (dp < -EPS and dq > EPS):
            t = dp / (dp - dq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out if len(out) >= 3 and area(out) > 1 else []


def _cut_to(poly, hole):
    """The part of one convex shape inside another, or nothing."""
    for a, b in zip(hole, hole[1:] + hole[:1]):
        poly = _cut(poly, a, b, True) if poly else poly
    return poly


def minus(polys, *holes):
    """Convex shapes with convex holes cut out of them, as convex pieces that never overlap."""
    for hole in holes:
        out = []
        for poly in polys:
            left, pieces = poly, []
            for a, b in zip(hole, hole[1:] + hole[:1]):
                piece = _cut(left, a, b, False)
                if piece:
                    pieces.append(piece)
                left = _cut(left, a, b, True)
                if not left:
                    break
            out += pieces if left else [poly]
        polys = out
    return polys


def tidy(polys):
    """Rounded for the map file, without repeated corners or slivers too thin to be a brush."""
    out = []
    for poly in polys:
        ring = []
        for p in poly:
            p = (round(p[0], 2), round(p[1], 2))
            if not ring or hypot(p[0] - ring[-1][0], p[1] - ring[-1][1]) > .5:
                ring.append(p)
        if len(ring) > 1 and hypot(ring[0][0] - ring[-1][0], ring[0][1] - ring[-1][1]) <= .5:
            ring.pop()
        if len(ring) < 3:
            continue
        around = sum(hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(ring, ring[1:] + ring[:1]))
        if 2 * area(ring) / around > .75:
            out.append(ring)
    return out


def join(polys):
    """Neighbours that share a whole edge become one piece wherever the result still has no dents."""
    polys = [list(p) for p in polys]
    same = lambda a, b: hypot(a[0] - b[0], a[1] - b[1]) < .05
    def joined(p, q):
        for i, a in enumerate(p):
            b = p[(i + 1) % len(p)]
            for j, c in enumerate(q):
                if same(a, q[(j + 1) % len(q)]) and same(b, c):
                    ring = p[i + 1:] + p[:i + 1]          # starts at b, ends at a
                    ring += [q[(j + 2 + n) % len(q)] for n in range(len(q) - 2)]  # then q's other corners
                    keep = []
                    for k, v in enumerate(ring):
                        u, w = ring[k - 1], ring[(k + 1) % len(ring)]
                        l1, l2 = hypot(v[0] - u[0], v[1] - u[1]), hypot(w[0] - v[0], w[1] - v[1])
                        if min(l1, l2) < 1e-3:
                            return None
                        turn = ((v[0] - u[0]) * (w[1] - v[1]) - (v[1] - u[1]) * (w[0] - v[0])) / (l1 * l2)
                        if turn < -1e-4:
                            return None
                        if turn > 1e-4:
                            keep.append(v)
                    return keep
        return None
    number, last, apart = list(range(len(polys))), len(polys), set()  # pairs that don't fit together, so each is only tried once
    again = True
    while again:
        again = False
        for i in range(len(polys)):
            for j in range(i + 1, len(polys)):
                pair = number[i], number[j]
                new = None if pair in apart else joined(polys[i], polys[j])
                if not new:
                    apart.add(pair)
                else:
                    polys[i], number[i], last = new, last, last + 1
                    del polys[j], number[j]
                    again = True
                    break
            if again:
                break
    return polys


def grow(poly, d):
    """A convex shape pushed out by d. Sharp points get a blunt end instead of running off for miles."""
    far = out = offset(poly, d)
    for p, q in zip(poly, far):
        reach = hypot(q[0] - p[0], q[1] - p[1])
        if reach > d * 1.45:
            ux, uy = (q[0] - p[0]) / reach, (q[1] - p[1]) / reach
            c = (p[0] + ux * d * 1.12, p[1] + uy * d * 1.12)
            out = _cut(out, c, (c[0] - uy, c[1] + ux), True)
    return out


def offset(ring, d):
    """Any counter-clockwise outline with its edges pushed out by d (in, if d is negative), corner for corner."""
    out = []
    n = len(ring)
    for k in range(n):
        (ax, ay), (bx, by), (cx, cy) = ring[k - 1], ring[k], ring[(k + 1) % n]
        l1, l2 = hypot(bx - ax, by - ay), hypot(cx - bx, cy - by)
        n1, n2 = ((by - ay) / l1, (ax - bx) / l1), ((cy - by) / l2, (bx - cx) / l2)
        f = d / (1 + n1[0] * n2[0] + n1[1] * n2[1])
        out.append((bx + (n1[0] + n2[0]) * f, by + (n1[1] + n2[1]) * f))
    return out


def outline(polys):
    """The one line around the outside of overlapping convex shapes, counter-clockwise."""
    parts = []
    for i, poly in enumerate(polys):
        for a, b in zip(poly, poly[1:] + poly[:1]):
            dx, dy = b[0] - a[0], b[1] - a[1]
            stops = [0, 1]
            for j, other in enumerate(polys):
                if j != i:
                    for c, e in zip(other, other[1:] + other[:1]):
                        ex, ey = e[0] - c[0], e[1] - c[1]
                        det = dx * ey - dy * ex
                        if abs(det) > EPS:
                            t = ((c[0] - a[0]) * ey - (c[1] - a[1]) * ex) / det
                            u = ((c[0] - a[0]) * dy - (c[1] - a[1]) * dx) / det
                            if 0 < t < 1 and -EPS <= u <= 1 + EPS:
                                stops.append(t)
            stops.sort()
            for t0, t1 in zip(stops, stops[1:]):
                m = (t0 + t1) / 2
                if t1 - t0 > 1e-7 and not any(j != i and inside(a[0] + dx * m, a[1] + dy * m, o, 1e-4) for j, o in enumerate(polys)):
                    parts.append(((a[0] + dx * t0, a[1] + dy * t0), (a[0] + dx * t1, a[1] + dy * t1)))
    ring = [parts.pop(0)]
    while parts:
        end = ring[-1][1]
        k = min(range(len(parts)), key=lambda n: hypot(parts[n][0][0] - end[0], parts[n][0][1] - end[1]))
        if hypot(parts[k][0][0] - end[0], parts[k][0][1] - end[1]) > .01:
            raise ValueError(f"The castle outline has a hole or a gap near {end}")
        ring.append(parts.pop(k))
    points = [a for a, _ in ring]
    out = []
    for k, b in enumerate(points):  # drop corners that don't turn
        a, c = points[k - 1], points[(k + 1) % len(points)]
        if abs((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])) > .5:
            out.append(b)
    return out


# --- The castle's parts, all in outside-face measurements ------------------------------------

def _mirror(poly):
    return [(-x, y) for x, y in reversed(poly)]


_WING = soften([(700, 0), (864, 0), (936, 20), (976, 72), (976, 328), (936, 380), (864, 400), (700, 400)], 40)
_PROW = soften([(740, -256), (884, -176), (740, -96)], 26)

# Walk-in rooms that bulge out of the core on every floor
ROOMS = {
    "SW Round Tower":     ngon(-768, -512, 160, 16),
    "SE Round Tower":     ngon(768, -512, 160, 16),
    "NW Octagon Tower":   soften(ngon(-768, 640, 168, 8), 30),
    "NE Octagon Tower":   soften(ngon(768, 640, 168, 8), 30),
    "Gatehouse Tower W":  ngon(-248, -560, 136, 16),
    "Gatehouse Tower E":  ngon(248, -560, 136, 16),
    "Chapel Apse":        soften([(-256, 560), (256, 560), (256, 768), (216, 848), (144, 896), (-144, 896), (-216, 848), (-256, 768)], 40),
    "East Wing":          _WING,
    "West Wing":          _mirror(_WING),
}
# Solid pointed bastions, like the beaked towers on real medieval castles
PROWS = {"East Prow": _PROW, "West Prow": _mirror(_PROW)}

# Tower: (top of its walls, roof height). These rise above the rooftop, with open arches at roof level
TOWERS = {
    "SW Round Tower": (656, 236), "SE Round Tower": (656, 236),
    "NW Octagon Tower": (704, 264), "NE Octagon Tower": (704, 264),
    "Gatehouse Tower W": (608, 188), "Gatehouse Tower E": (608, 188),
}
# Archways from floor 2 onto the balcony: a point on the wall and how wide
BALCONY_DOORS = [(0, -512, 192), (976, 200, 192), (-976, 200, 192), (0, 896, 192), (878, 750, 84), (-878, 750, 84)]
# Little spires on the corners of the wings and the apse
PINNACLES = [(976, 72), (976, 328), (-976, 72), (-976, 328), (144, 896), (-144, 896)]
# Floor 2 walls that need to stay plain, for a wall gun
NO_WINDOW = [(-496, -512)]

CORE_POLY = rect(*CORE)
INHABITED = [CORE_POLY, *ROOMS.values()]
SOLID = [*INHABITED, *PROWS.values()]
# The balcony's outline would come to a dent right in front of these doors, so a porch fills each one with a flat front
# and the last one is a square corner where the East Covered Walk joins on (tools/walks.py)
PORCHES = [rect(-170, -850, 170, -520), rect(-700, 600, -300, 965), rect(300, 600, 700, 965), rect(645, 600, 1016, 985)]
GROWN = [grow(p, BALCONY) for p in SOLID] + PORCHES

OUTER = outline(INHABITED)          # outside face of the castle wall
INNER = offset(OUTER, -WALL)
FACE = outline(SOLID)               # the same, with the prows
EDGE = outline(GROWN)               # outside of the balcony
EDGE_IN = offset(EDGE, -RAIL)
BALCONY_PATH = [(round(x), round(y)) for x, y in outline([grow(p, (BALCONY - RAIL) / 2) for p in SOLID])]


def room_floors():
    """Floor pieces for the parts that stick out of the core."""
    out, done = [], [CORE_POLY]
    for name, poly in ROOMS.items():
        out += [(name, p) for p in tidy(minus([poly], *done))]
        done.append(poly)
    return out


def balcony_floors():
    """One set of pieces following the wall, so the planks run the way you walk. They stop at the back of the stone arches."""
    out = []
    decks = [offset(p, -RAIL) for p in GROWN]
    for k, deck in enumerate(decks):
        out += minus([deck], *SOLID, *decks[:k], rect(645, 941, 669, 985))  # the last one is where the stone turns a corner by the East Covered Walk
    return tidy(join(out))


def prow_solids():
    return [(name, p) for name, poly in PROWS.items() for p in tidy(minus([poly], *INHABITED))]


def outside_castle(poly):
    """Whatever is left of a courtyard shape once the castle stands on it."""
    return tidy(join(minus([poly], *INHABITED)))


def split_at_balcony(poly):
    """A shape as (pieces in the open, pieces under the balcony), both outside the castle."""
    around = minus([poly], *SOLID)
    clear = minus(around, *GROWN)
    under, left = [], around
    for grown in GROWN:
        for p in left:
            q = p
            for a, b in zip(grown, grown[1:] + grown[:1]):
                q = _cut(q, a, b, True) if q else q
            if q:
                under.append(q)
        left = minus(left, grown)
    return tidy(join(clear)), tidy(join(under))


class Side:
    """One straight piece of the castle wall."""
    def __init__(self, k):
        n = len(OUTER)
        self.a, self.b = OUTER[k], OUTER[(k + 1) % n]
        self.ia, self.ib = INNER[k], INNER[(k + 1) % n]
        self.long = hypot(self.b[0] - self.a[0], self.b[1] - self.a[1])
        self.u = ((self.b[0] - self.a[0]) / self.long, (self.b[1] - self.a[1]) / self.long)
        self.out = (self.u[1], -self.u[0])
        mx, my = self.at(self.long / 2)
        self.tower = next((n for n in TOWERS if inside(mx, my, ROOMS[n], -.5)), None)

    def at(self, s, back=0):
        return self.a[0] + self.u[0] * s - self.out[0] * back, self.a[1] + self.u[1] * s - self.out[1] * back

    def where(self, x, y):
        """(distance along, distance off) of a point from this wall."""
        dx, dy = x - self.a[0], y - self.a[1]
        return dx * self.u[0] + dy * self.u[1], abs(dx * self.out[0] + dy * self.out[1])

    def piece(self, s0, s1):
        lo = (self.a, self.ia) if s0 <= 0 else (self.at(s0), self.at(s0, WALL))
        hi = (self.b, self.ib) if s1 >= self.long else (self.at(s1), self.at(s1, WALL))
        return tidy([[lo[0], hi[0], hi[1], lo[1]]])

    def around(self, gaps):
        """The wall with gaps left out of it."""
        out, cur = [], 0
        for s0, s1 in sorted(gaps):
            if s0 > cur + .5:
                out += self.piece(cur, s0)
            cur = s1
        return out + (self.piece(cur, self.long) if self.long > cur + .5 else [])


SIDES = [Side(k) for k in range(len(OUTER))]


def gap_for(side, x, y, wide):
    """Where a doorway centred on (x, y) cuts this wall, if it does."""
    s, off = side.where(x, y)
    return (s - wide / 2, s + wide / 2) if off < 6 and wide / 2 - 1 <= s <= side.long - wide / 2 + 1 else None


def windows(side, taken=()):
    if side.long < 50:
        return []
    n = max(1, round(side.long / 170))
    wide = min(72, side.long * .46)
    out = []
    for k in range(n):
        s = side.long * (k + .5) / n
        x, y = side.at(s)
        if any(s - wide / 2 - 20 < b and s + wide / 2 + 20 > a for a, b in taken):
            continue
        if any(inside(x, y, p, -40) for p in PROWS.values()) or any(hypot(x - a, y - b) < 90 for a, b in NO_WINDOW):
            continue
        out.append((s - wide / 2, s + wide / 2))
    return out


# The two towers at the top of the stairs to the rooftop. Their way in is a stone archway, where the other four have posts and a beam
STAIR_TOWERS = ("NW Octagon Tower", "NE Octagon Tower")


def stair_arches():
    """(walls, arch stones) for the way into each of those. The tower's two stone ends stop on one slanting line, so a flat wall
    across it joins them up. Each wall is (name, outline, bottom, top)."""
    walls, stones, r = [], [], 2 ** .5 / 2
    ends, crown = WALL / r, 600   # how much of the line each stone end takes up, and the top of the arch
    for name in STAIR_TOWERS:
        room, top = ROOMS[name], TOWERS[name][0]
        s = 1 if room[0][0] > 0 else -1
        near, low = min(abs(x) for x, _ in room), min(y for _, y in room)   # the corner nearest the middle of the castle
        a, b = (-CORE[2], low), (-near, CORE[3])
        ux, uy = (r, r) if s < 0 else (r, -r)
        if s > 0:
            a, b = (near, CORE[3]), (CORE[2], low)
        long = hypot(b[0] - a[0], b[1] - a[1])
        at = lambda d, back: (round(a[0] + ux * d - uy * back, 2), round(a[1] + uy * d + ux * back, 2))
        walls.append((f"{name} arch", [at(ends, 0), at(long - ends, 0), at(long - ends, WALL), at(ends, WALL)], crown, top))
        walls.append((f"{name} arch side 0", [at(ends, 0), at(ends, WALL), at(ends - WALL, WALL)], 448, top))   # fills the corner behind it
        walls.append((f"{name} arch side 1", [at(long - ends, 0), at(long - ends + WALL, WALL), at(long - ends, WALL)], 448, top))
        stones += arch((round(a[0], 3), round(a[1], 3), round(ux, 6), round(uy, 6)), ends, long - ends, crown, WALL, 12, True, 13)
    return walls, stones


def tower_posts():
    """Posts holding up the inner half of each southern tower roof, at rooftop level: (name, x, y). They stand at the sides of the
    way in, so that there's room to walk between them."""
    out = [("SW Round Tower", -722, -373), ("SW Round Tower", -629, -466), ("SE Round Tower", 629, -466), ("SE Round Tower", 722, -373)]
    x1, y1, x2, y2 = CORE
    for name in ("Gatehouse Tower W", "Gatehouse Tower E"):
        inner = offset(ROOMS[name], -20)
        spots = [(round(x), round(y)) for x, y in inner if x1 + 48 < x < x2 - 48 and y > y1 + 48]
        spots.sort()
        out += [(name, x, y) for x, y in (spots if len(spots) < 3 else (spots[0], spots[-1]))]
    return out


def details():
    """Everything only for show, that you can walk through: (kind, outline, bottom, top)."""
    out = []
    for name, (top, _) in TOWERS.items():  # beams under the inner half of each tower roof, where posts hold them up
        if name in STAIR_TOWERS:
            continue
        ring, back = ROOMS[name], offset(ROOMS[name], -20)
        for k in range(len(ring)):
            j = (k + 1) % len(ring)
            mx, my = (ring[k][0] + ring[j][0]) / 2, (ring[k][1] + ring[j][1]) / 2
            if inside(mx, my, CORE_POLY, WALL):
                out += [("beam", p, top - 36, top) for p in tidy([[ring[k], ring[j], back[j], back[k]]])]
    out += [("pinnacle", tidy([ngon(x, y, 20, 8)])[0], 404, 560) for x, y in PINNACLES]
    return out


def roofs():
    """The pointed stone caps on the prows: (name, outline, bottom, tip). The shingle roofs are in tools/roofs.py."""
    out = []
    for name, p in prow_solids():
        x = max((v[0] for v in p), key=abs)
        out.append((name, p, 448, (round(x * .9), -176, 540)))
    return out


def tower_tops():
    """The ledge on top of each tower's walls, which is also the ceiling under its roof."""
    return [(name, tidy([grow(ROOMS[name], 10)])[0], top, top + 16) for name, (top, _) in TOWERS.items()]


# --- Worn stone. Each piece is (what, outline at the bottom, outline at the top, bottom, top) ----

def worn_block(what, poly, z, high, rng):
    """One battlement or cap stone: soft corners, a worn sloping top, and now and then a broken one."""
    # Each level is rounded off after it's moved in. Moving a rounded outline in by more than its rounding folds the corners over
    level = lambda d, r: soften(offset(poly, -d), r)
    if rng.random() < .13:
        high *= rng.uniform(.35, .55)
    else:
        high *= rng.uniform(.88, 1.14)
    mid = z + high * rng.uniform(.55, .72)
    foot, waist, top = level(0, 6), level(1.5, 5), level(rng.uniform(5, 8), 3)
    out = [(what, foot, waist, z, round(mid, 1)), (what, waist, top, round(mid, 1), round(z + high, 1))]
    return [(w, [(round(x, 2), round(y, 2)) for x, y in a], [(round(x, 2), round(y, 2)) for x, y in b], z1, z2) for w, a, b, z1, z2 in out]


def rock(x, y, z, r, rng):
    n = rng.choice((5, 6, 7))
    turn = rng.uniform(0, 6)
    ring = [(x + r * cos(turn + 2 * pi * k / n) * rng.uniform(.92, 1.08), y + r * .8 * sin(turn + 2 * pi * k / n) * rng.uniform(.92, 1.08)) for k in range(n)]
    f = rng.uniform(.5, .7)
    top = [(x + (px - x) * f, y + (py - y) * f) for px, py in ring]
    near = lambda pts: [(round(px, 2), round(py, 2)) for px, py in pts]
    return ("rock", near(ring), near(top), z - 3, round(z + r * rng.uniform(.5, .85), 1))


def merlons(poly, z, high=28):
    """Battlements along a wall given as [inside a, outside a, outside b, inside b]."""
    p0, q0, q1, p1 = poly
    long = hypot(p1[0] - p0[0], p1[1] - p0[1])
    if long < 50:
        return []
    rng = random.Random(round(p0[0] * 7 + p0[1] * 13 + z))
    n = max(1, round(long / 100))
    mix = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    out = []
    for k in range(n):
        t0, t1 = (k + rng.uniform(.17, .24)) / n, (k + rng.uniform(.68, .8)) / n
        quad = [mix(p0, p1, t0), mix(q0, q1, t0), mix(q0, q1, t1), mix(p0, p1, t1)]
        out += worn_block("merlon", quad if area(quad) > 0 else quad[::-1], z, high, rng)
    return out


def footings(doors):
    """The sloping foot of the castle wall, left out at every (x, y, width) doorway."""
    out = []
    far, near = offset(FACE, 18), offset(FACE, 2)
    n = len(FACE)
    for k in range(n):
        j = (k + 1) % n
        a, b = FACE[k], FACE[j]
        long = hypot(b[0] - a[0], b[1] - a[1])
        u = ((b[0] - a[0]) / long, (b[1] - a[1]) / long)
        cuts = []
        for x, y, wide in doors:
            s, off = (x - a[0]) * u[0] + (y - a[1]) * u[1], abs((x - a[0]) * u[1] - (y - a[1]) * u[0])
            if off < 6 and -wide / 2 < s < long + wide / 2:
                cuts.append((s - wide / 2 - 6, s + wide / 2 + 6))
        cur, runs = 0, []
        for s0, s1 in sorted(cuts):
            runs.append((cur, s0))
            cur = s1
        runs.append((cur, long))
        at = lambda s, d: (a[0] + u[0] * s + u[1] * d, a[1] + u[1] * s - u[0] * d)
        for s0, s1 in runs:
            if s1 - s0 < 6:
                continue
            lo = (a, near[k], far[k]) if s0 == 0 else (at(s0, 0), at(s0, 2), at(s0, 18))
            hi = (b, near[j], far[j]) if s1 == long else (at(s1, 0), at(s1, 2), at(s1, 18))
            low, top = [lo[2], hi[2], hi[0], lo[0]], [lo[1], hi[1], hi[0], lo[0]]
            if area(low) > 20 and area(top) > 1:
                out.append(("footing", [(round(x, 2), round(y, 2)) for x, y in low], [(round(x, 2), round(y, 2)) for x, y in top], 32, 108))
    return out


# --- Round arches ---------------------------------------------------------------------------
# An upright piece is (what, (x, y, ux, uy), [(along, height), ...], near, far): a shape drawn on a wall that starts at
# (x, y) and runs along (ux, uy), then pushed through the wall from near to far.

def arch_curve(s0, s1, crown, slices):
    """Points along a half circle that fills the opening from s0 to s1, with its highest point at crown."""
    r = (s1 - s0) / 2
    return [((s0 + s1) / 2 - r * cos(pi * k / slices), crown - r + r * sin(pi * k / slices)) for k in range(slices + 1)]


def arch(frame, s0, s1, crown, thick, slices, solid, ring=0, stones=11):
    """The stone that turns the top of a square opening into a round one, and a ring of wedge stones around it."""
    out = []
    curve = arch_curve(s0, s1, crown, slices)
    for (a, za), (b, zb) in zip(curve, curve[1:]):
        shape = [(a, za), (b, zb)] + ([(b, crown)] if crown - zb > .3 else []) + ([(a, crown)] if crown - za > .3 else [])
        if len(shape) > 2:
            out.append(("fill" if solid else "show", frame, [(round(p, 2), round(q, 2)) for p, q in shape], 0, thick))
    if ring:
        c, r, n = (s0 + s1) / 2, (s1 - s0) / 2, stones
        for k in range(n):
            t0, t1 = pi * k / n, pi * (k + 1) / n
            deep = ring + (5 if k == n // 2 else 0)  # the keystone stands out
            shape = [(c - q * cos(t), crown - r + q * sin(t)) for q, t in ((r + 1.4, t0), (r + deep, t0), (r + deep, t1), (r + 1.4, t1))]
            out.append(("ring", frame, [(round(p, 2), round(q, 2)) for p, q in shape], -5, thick + 5))
    return out


def wall_arches():
    """Arches for every window, tower opening and balcony doorway in the castle wall."""
    out = []
    for side in SIDES:
        frame = (round(side.a[0], 3), round(side.a[1], 3), round(side.u[0], 6), round(side.u[1], 6))
        doors = [g for g in (gap_for(side, *d) for d in BALCONY_DOORS) if g]
        for s0, s1 in doors:
            out += arch(frame, s0, s1, 404, WALL, 12, True, 13)
        for s0, s1 in windows(side, doors):
            out += arch(frame, s0, s1, 396, WALL, 6, False)
        if side.tower:
            for s0, s1 in windows(side):
                out += arch(frame, s0, s1, 580, WALL, 6, False)
    return out


def corners(piece):
    """The two faces of an upright piece, as 3D points."""
    _, (x, y, ux, uy), shape, near, far = piece
    return [[(x + ux * s - uy * d, y + uy * s + ux * d, z) for s, z in shape] for d in (near, far)]


def gate(crown, close, wide=192):
    """An iron gate for a round arch, crown high: (what, left, right, bottom, top) around the middle, then its curved rim.
    Closer bars and more bands for the power gates. The very middle stays open, so the game can see the trigger there."""
    half, r = wide / 2 - 4, wide / 2
    top = lambda s: crown - r + (r * r - s * s) ** .5
    gap = 15 if close else 22
    spots = [k * gap + gap / 2 for k in range(int((half - 6) / gap) + 1) if k * gap + gap / 2 < half - 6]
    bars = [("bar", s * d - 2.5, s * d + 2.5, 3, round(top(s) - 5, 1)) for s in spots for d in (-1, 1)]
    bars += [("stile", d * half - 4, d * half + 4, 0, round(top(half) - 2, 1)) for d in (-1, 1)]
    for z in ((10, 46, 92, 124) if close else (12, 92)):
        wide = half if z <= crown - r else ((r - 6) ** 2 - (z - crown + r) ** 2) ** .5
        bars.append(("band", round(-wide, 1), round(wide, 1), z, z + (9 if close else 11)))
    inner, outer = arch_curve(-r + 8, r - 8, crown - 8, 10), arch_curve(-r + 1, r - 1, crown - 1, 10)
    rim = [[(round(x, 2), round(z, 2)) for x, z in (inner[k], inner[k + 1], outer[k + 1], outer[k])] for k in range(10)]
    return bars, rim


# --- The stone arcade that carries the balcony --------------------------------------------------
# A wall along the balcony's edge, from the ground to the top of the railing, with a round arch in every stretch that has
# room for one. It covers the ends of the planks and joists, which rest on it.
SPRING = 150                   # where the arches start to curve, unless they're so wide that they have to start lower
CROWN = 224                    # the highest an arch can go and stay under the joists
PIER = 36                      # stone between two arches

def _span_inside(quad, hole, a, u):
    """How far along a wall (from a, in direction u) a convex hole covers, or None."""
    piece = quad
    for p, q in zip(hole, hole[1:] + hole[:1]):
        piece = _cut(piece, p, q, True) if piece else piece
    along = [(x - a[0]) * u[0] + (y - a[1]) * u[1] for x, y in piece]
    return (min(along), max(along)) if along else None


def arcade(doors, across, ground):
    """(walls, arches, piers) around the whole balcony: walls are (outline, bottom, top) and piers are (x, y, bottom).

    doors: (x, y) in front of each castle door, which gets a full 192-wide arch. across: walls that run in under the
    balcony, which the arcade sits on top of. ground(x, y): how high the ground is there."""
    walls, arches, piers = [], [], []
    n = len(EDGE)
    for k in range(n):
        j = (k + 1) % n
        a, b, ia, ib = EDGE[k], EDGE[j], EDGE_IN[k], EDGE_IN[j]
        long = hypot(b[0] - a[0], b[1] - a[1])
        u = ((b[0] - a[0]) / long, (b[1] - a[1]) / long)
        at = lambda s, d=0: (a[0] + u[0] * s - u[1] * d, a[1] + u[1] * s + u[0] * d)
        quad = [a, b, ib, ia]
        taken = sorted(t for t in (_span_inside(quad, w, a, u) for w in across) if t)

        holes, cur = [], 0
        for t0, t1 in taken + [(long, long)]:
            free = t0 - cur
            door = next((s for s, off in (((x - a[0]) * u[0] + (y - a[1]) * u[1], abs((x - a[0]) * u[1] - (y - a[1]) * u[0])) for x, y in doors)
                         if off < 60 and cur + 100 < s < t0 - 100), None)
            if door is not None:
                holes.append((door - 96, door + 96))
            elif free >= 84:
                bays = max(1, round(free / 150))
                wide = min(free / bays - PIER, 136)
                holes += [(cur + free * (i + .5) / bays - wide / 2, cur + free * (i + .5) / bays + wide / 2) for i in range(bays)]
                piers += [(*at(cur + free * i / bays, RAIL / 2), ground(*at(cur + free * i / bays, 40))) for i in range(1, bays)]
            cur = max(cur, t1)
        # At a square corner the inside of the wall starts later than the outside, so leave stone for it to turn on
        first, last = ((p[0] - a[0]) * u[0] + (p[1] - a[1]) * u[1] for p in (ia, ib))
        holes = [(max(s0, first + 4), min(s1, last - 4)) for s0, s1 in holes]

        frame = (round(a[0], 3), round(a[1], 3), round(u[0], 6), round(u[1], 6))
        cur = 0
        for s0, s1 in holes + [(long, long)]:
            lo = (a, ia) if cur == 0 else (at(cur), at(cur, RAIL))
            hi = (b, ib) if s0 == long else (at(s0), at(s0, RAIL))
            stone = [lo[0], hi[0], hi[1], lo[1]]
            for p in tidy(minus([stone], *across)):
                x, y = (sum(v[i] for v in p) / len(p) for i in (0, 1))
                walls.append((p, ground(x + u[1] * 30, y - u[0] * 30), RAIL_TOP))
            for w in across:  # over a wall that runs in under the balcony
                piece = stone
                for p, q in zip(w, w[1:] + w[:1]):
                    piece = _cut(piece, p, q, True) if piece else piece
                walls += [(p, 240, RAIL_TOP) for p in tidy([piece] if piece else [])]
            if s0 == long:
                break
            crown = min(CROWN, SPRING + (s1 - s0) / 2)
            walls += [(p, crown, RAIL_TOP) for p in tidy([[at(s0), at(s1), at(s1, RAIL), at(s0, RAIL)]])]
            big = s1 - s0 > 150
            arches += arch(frame, s0, s1, crown, RAIL, 10 if big else 6, True, 13 if big else 10, 11 if big else 7)
            cur = s1

    for (x, y), (ox, oy) in zip(offset(EDGE, -RAIL / 2), offset(EDGE, 30)):
        if all(hypot(x - p[0], y - p[1]) > 30 for p in piers):
            piers.append((x, y, ground(ox, oy)))
    return walls, arches, piers


# --- Timber framing under the plank floors ----------------------------------------------------
# The planks lie on joists. Outside, those run from the castle wall to the stone arcade
JOIST = (226, 240)

def _strip(x, y, ux, uy, s0, s1, half):
    """A straight timber from s0 to s1 along a direction, seen from above."""
    return [(round(x + ux * s - uy * t, 2), round(y + uy * s + ux * t, 2)) for s, t in ((s0, -half), (s1, -half), (s1, half), (s0, half))]


def _first_wall(x, y, dx, dy, reach):
    """How far a line from (x, y) runs before it meets the castle, and the point where it does."""
    best = None
    for (ax, ay), (bx, by) in zip(FACE, FACE[1:] + FACE[:1]):
        ex, ey = bx - ax, by - ay
        det = dx * ey - dy * ex
        if abs(det) > EPS:
            t = ((ax - x) * ey - (ay - y) * ex) / det
            u = ((ax - x) * dy - (ay - y) * dx) / det
            if 1 < t < reach and -EPS <= u <= 1 + EPS and (best is None or t < best):
                best = t
    return best


def balcony_frame():
    """The joists under the balcony, with both ends set in stone."""
    flat = []
    for (ax, ay), (bx, by) in zip(EDGE, EDGE[1:] + EDGE[:1]):
        long = hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / long, (by - ay) / long
        n = max(1, round(long / 58))
        for k in range(n if long > 24 else 0):
            s = long * (k + .5) / n
            x, y = ax + ux * s, ay + uy * s
            d = _first_wall(x, y, -uy, ux, 420 if any(inside(x, y, p, -1) for p in PORCHES) else 300)
            if d is None:
                continue
            wx, wy = x - uy * d, y + ux * d  # where this joist goes into the wall
            out = (uy, -ux)
            flat.append(("timber", _strip(wx, wy, *out, -2, d - RAIL + 4, 4.5), *JOIST))
    return flat


def top_frame(bays):
    """Joists under the rooftop, east to west in one piece, resting on two long beams that stand on the gallery's columns."""
    out = [("timber", _strip(*b), 402, 418) for b in _corner_beams(True)]
    for poly in bays:
        out += [(kind, p, 418, 432) for kind, p, _, _ in joists(_to_corners(poly, True), True, 68)]
        y1, y2 = min(p[1] for p in poly), max(p[1] for p in poly)
        out += [("timber", rect(x - 9, y1, x + 9, y2), 402, 418) for x in (-368, 368)]
    return out


# A heavy beam across the way into each corner tower, from the end of one wall to the end of the other. Joists on both sides of
# it rest on it. Upstairs, the northern ones end on the wall behind the stairs instead
_ACROSS = {"SE": ((640, -486), (742, -380)), "NE": ((638, 614), (742, 511))}
_ACROSS_TOP = {"SE": _ACROSS["SE"], "NE": ((638, 614), (748, 556))}


def _corner_lines(top):
    """(tower, one end, other end), with the middle of the castle always on the left."""
    for key, (a, b) in (_ACROSS_TOP if top else _ACROSS).items():
        for s in (1, -1):
            p, q = (s * a[0], a[1]), (s * b[0], b[1])
            if p[0] * (q[1] - p[1]) < p[1] * (q[0] - p[0]):  # the middle is on the right, so turn it around
                p, q = q, p
            yield ("SE Round Tower" if s > 0 else "SW Round Tower") if key == "SE" else ("NE Octagon Tower" if s > 0 else "NW Octagon Tower"), p, q


def _corner_beams(top):
    for _, p, q in _corner_lines(top):
        long = hypot(q[0] - p[0], q[1] - p[1])
        yield *p, (q[0] - p[0]) / long, (q[1] - p[1]) / long, 0, long, 8


def _to_corners(poly, top, tower=None):
    """Stop a floor at the beams across the corners. With a tower's name: that tower's side of its own beam."""
    for name, p, q in _corner_lines(top):
        if tower in (None, name) and poly:
            long = hypot(q[0] - p[0], q[1] - p[1])
            n = (-(q[1] - p[1]) / long * 6, (q[0] - p[0]) / long * 6)  # both sides go 6 past the middle of the beam
            s = 1 if tower else -1
            poly = _cut(poly, *((x + s * n[0], y + s * n[1]) for x, y in (p, q)), not tower)
    return poly


def joists(poly, along_x, gap=60):
    """Timbers across the underside of a convex room, wall to wall."""
    out = []
    lo, hi = (min(p[along_x] for p in poly), max(p[along_x] for p in poly))
    n = max(1, round((hi - lo) / gap))
    for k in range(n):
        m = lo + (hi - lo) * (k + .5) / n
        box = rect(-3000, m - 5, 3000, m + 5) if along_x else rect(m - 5, -3000, m + 5, 3000)
        piece = poly
        for a, b in zip(box, box[1:] + box[:1]):
            piece = _cut(piece, a, b, True) if piece else piece
        if piece:
            out += [("timber", p, *JOIST) for p in tidy([piece])]
    return out


def indoor_frame(floors, atrium):
    """Joists under the floor 2 rooms and gallery, with a heavy beam wherever they'd otherwise end in thin air."""
    out = []
    for poly, along_x in floors:
        out += joists(_to_corners(poly, False), along_x)
    for name, room in ROOMS.items():
        if "Round" in name or "Octagon" in name:
            out += joists(_to_corners(offset(room, -WALL), False, name), False)
        else:
            for p in minus([offset(room, -WALL)], offset(CORE_POLY, -8)):  # as far as the beams below
                out += joists(p, "Wing" in name)
    x1, y1, x2, y2 = atrium
    beams = [(-528, y1 - 15, 528, y1 - 1), (-744, y2 + 1, 744, y2 + 15), (x1 - 15, y1 - 1, x1 - 1, y2 + 1), (x2 + 1, y1 - 1, x2 + 15, y2 + 1)]
    beams += [(744, 32, 762, 368), (-762, 32, -744, 368), (-224, 614, 224, 632), (-352, -506, -144, -488), (144, -506, 352, -488)]
    return out + [("timber", rect(*b), 212, 240) for b in beams] + [("timber", _strip(*b), 212, 226) for b in _corner_beams(False)]
