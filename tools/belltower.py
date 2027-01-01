"""The bell tower in the middle of the castle's rooftop: eight sides of stone, two stairs that wind up inside it without ever
meeting, a timber gallery around the outside, and an open room at the top where the bell hangs.

Two stairs wound into one tower is a real idea from the time: there's one from 1499 in the castle at Graz in Austria. Here it
means zombies can always come from both ways.

Like tools/village.py, which it shares its lists with, this knows nothing about textures. tools/layout.py calls make() once.
Everything is measured from the middle of the tower, where the bell has always hung: a distance, and a turn in degrees (0 is
east, 90 is north). Its eight faces look at 0, 45, 90 and so on, and its corners are halfway between them.
"""
from math import cos, radians, sin, tan
from typing import NamedTuple

import castle as C
from village import CLIPS, LIT, MODELS, PARTS, ROOMS, TORCHES, WALLS, At, r2
from walks import ARCHES, _lantern

X, Y = 0, 64
NEWEL, IN, OUT = 44, 168, 196   # the pillar both stairs wind around, and the inside and outside of the wall
EDGE, RAIL = 324, 12            # the gallery's outside edge, and how thick its railing is
ROOF, FLOOR, TOP = 448, 640, 800  # the rooftop, the bell room's floor, and its ceiling
DOORS = (270, 90)               # the two ways in from the rooftop: south and north
HALF = 64                       # half the width of every arch
BELL = (686, 752)               # the same height it has always hung at
STEPS = 11
EAVE = ((264, 778), (216, 808), (168, 866), (120, 956), (68, 1066), (7, 1190))  # the roof, from its edge to its tip
TIP = 1244


def polar(r, turn):
    return r2((X + r * cos(radians(turn)), Y + r * sin(radians(turn))))


def flat(r, turn):
    """A spot on the eight-sided ring whose faces are r away from the middle."""
    return polar(r / cos(radians((turn + 22.5) % 45 - 22.5)), turn)


def octagon(r):
    return [flat(r, 22.5 + 45 * k) for k in range(8)]


def face(turn, r1, r2_, s1=None, s2=None):
    """A piece of one side, between two distances from the middle. s1 and s2 are how far along it; left out means to the corner."""
    a = radians(turn)
    at = lambda r, s: r2((X + r * cos(a) - s * sin(a), Y + r * sin(a) + s * cos(a)))
    end = lambda r, s, way: way * r * tan(radians(22.5)) if s is None else s
    return [at(r1, end(r1, s1, -1)), at(r2_, end(r2_, s1, -1)), at(r2_, end(r2_, s2, 1)), at(r1, end(r1, s2, 1))]


def _pie(r1, r2_, a, b):
    """A slice between the pillar and the wall, with the wall's corner in it if there's one on the way."""
    bends = [t for t in (22.5 + 45 * k for k in range(-8, 24)) if a + .01 < t < b - .01]
    return [polar(r1, a), *(flat(r2_, t) for t in (a, *bends, b)), polar(r1, b)]


class Flight(NamedTuple):
    """One of the two stairs. It has the same parts as a Winder in tools/walks.py."""
    name: str
    zone: str
    door: int          # the face its foot is behind
    z_from: int = ROOF
    z_to: int = FLOOR
    steps: int = STEPS
    z_bot: int = ROOF

    @property
    def r1(self):
        return NEWEL

    @property
    def r2(self):
        return IN

    def turns(self):
        first = self.door + 22.5
        return [first + 135 * k / self.steps for k in range(self.steps + 1)]

    def treads(self):
        t = self.turns()
        return [(_pie(NEWEL, IN, a, b), round(self.z_from + (self.z_to - self.z_from) * (k + 1) / (self.steps + 1), 1)) for k, (a, b) in enumerate(zip(t, t[1:]))]

    def half_way(self):
        a, z = self.turns()[self.steps // 2], self.treads()[self.steps // 2][1]
        return (*polar(108, a + 6), z)


FLIGHTS = [Flight("Bell Tower south stair", "keep_f3_zone", 270), Flight("Bell Tower north stair", "keep_f3_zone", 90)]

# In at the south door, up, around half the gallery, and down the other stair to the north door. Then around the rooftop
LOOP = [(0, -200), (0, -44), *((round(x), round(y)) for x, y in (polar(108, t) for t in range(285, 441, 15))), (0, 250), *((round(x), round(y)) for x, y in (flat(258, t) for t in range(90, 271, 15))),
        (0, -44), *((round(x), round(y)) for x, y in (polar(108, t) for t in range(255, 89, -15))), (0, 300), (-400, 400), (-400, -250), (0, -200)]


def _pillar():
    turns = sorted({round(t % 360, 4) for f in FLIGHTS for t in f.turns()})
    return [polar(NEWEL, t) for t in turns]


def floors():
    """(name, zone, outline, top, bottom) for the bell room and the gallery."""
    out = []
    for f in FLIGHTS:  # the bell room's floor, over the foot of the other stair
        for a in (f.door - 22.5, f.door + 22.5):
            out.extend(("Bell Room", "keep_f3_zone", p, FLOOR, FLOOR - 16) for p in C.tidy(C.minus([_pie(NEWEL - 6, IN, a, a + 45)], _pillar())))
    for k in range(8):
        out.append((f"Bell Room arch {k}", "keep_f3_zone", face(45 * k, IN, OUT), FLOOR, FLOOR - 16))
        out.append((f"Bell Gallery {k}", "keep_f3_zone", face(45 * k, OUT, EDGE), FLOOR, FLOOR - 8))
    return out


def _walls():
    wall = lambda name, poly, z1, z2, kind="keep": WALLS.append((f"Bell Tower {name}", poly, z1, z2, kind))
    wall("pillar", _pillar(), ROOF, FLOOR)
    for k in range(8):
        turn = 45 * k
        n = (round(cos(radians(turn)), 6), round(sin(radians(turn)), 6))
        frame = (*r2((X + n[0] * IN, Y + n[1] * IN)), n[1], -n[0])
        if turn in DOORS:
            wall(f"wall {k}", face(turn, IN, OUT, None, -HALF), ROOF, FLOOR - 16)
            wall(f"wall {k}", face(turn, IN, OUT, HALF, None), ROOF, FLOOR - 16)
            wall(f"wall {k}", face(turn, IN, OUT, -HALF, HALF), ROOF + 148, FLOOR - 16)
            ARCHES.extend(C.arch(frame, -HALF, HALF, ROOF + 148, OUT - IN, 10, True, 14))
        else:
            wall(f"wall {k}", face(turn, IN, OUT), ROOF, FLOOR - 16)
        wall(f"pier {k}", face(turn, IN, OUT, None, -HALF), FLOOR, TOP)
        wall(f"pier {k}", face(turn, IN, OUT, HALF, None), FLOOR, TOP)
        wall(f"header {k}", face(turn, IN, OUT, -HALF, HALF), FLOOR + 132, TOP)
        ARCHES.extend(C.arch(frame, -HALF, HALF, FLOOR + 132, OUT - IN, 10, True, 12))
    # Low walls: in the arches above each stair, and where the floor stops beside it
    for f in FLIGHTS:
        for turn in (f.door + 90, f.door + 135):
            wall(f"sill {turn % 360}", face(turn % 360, IN - 1, OUT - 4, -HALF, HALF), FLOOR, FLOOR + C.LEDGE, "rail")
        a = f.door + 67.5
        n = (-sin(radians(a)), cos(radians(a)))  # back from the edge, on to the floor
        p, q = polar(NEWEL, a), flat(IN, a)
        wall(f"edge {a % 360}", [r2((p[0] - n[0] * 10, p[1] - n[1] * 10)), r2((q[0] - n[0] * 10 - .41 * 10 * cos(radians(a)), q[1] - n[1] * 10 - .41 * 10 * sin(radians(a)))), q, p], FLOOR, FLOOR + C.LEDGE, "rail")
    # Nobody can stand on them, where zombies can't reach
    CLIPS.extend((name, poly, z2, FLOOR + 132) for name, poly, _, z2, kind in WALLS if kind == "rail" and name.startswith("Bell Tower"))
    # The railing around the gallery
    for k in range(8):
        poly = face(45 * k, EDGE - RAIL, EDGE)
        WALLS.append((f"Bell Gallery railing {k}", poly, FLOOR, FLOOR + C.LEDGE, "unseen"))
        CLIPS.append((f"bell gallery railing {k}", poly, FLOOR + C.LEDGE, TOP))
    WALLS.append(("Bell Tower bell", [r2(p) for p in C.ngon(X, Y, 49, 12)], FLOOR, TOP, "unseen"))


def _outside():
    for k in range(8):
        turn = 45 * k
        t = radians(turn)
        a = At(X, Y, (round(cos(t), 5), round(sin(t), 5)), ROOF, "Bell Tower")
        side = lambda r: r * tan(radians(22.5))
        along = (round(-sin(t), 5), round(cos(t), 5))
        ring = lambda stuff, r1, r2_, z1, z2: PARTS.append(("prism", stuff, face(turn, r1, r2_), z1, z2, along))

        # A sloping foot, a band of pale stone under the gallery, and another under the roof with blocks that carry it
        if turn not in DOORS:
            PARTS.append(("loft", "PLINTH", face(turn, OUT - 4, OUT + 16), face(turn, OUT - 4, OUT + 2), ROOF, ROOF + 48))
            a.front("PLINTH", [(-12, 70), (12, 70), (12, 142), (0, 156), (-12, 142)], OUT - 1, OUT + 3)  # a narrow window
            a.front("LEAD", [(-6, 76), (6, 76), (6, 138), (0, 147), (-6, 138)], OUT + 2, OUT + 3.6)
        ring("PLINTH", OUT - 2, OUT + 7, FLOOR - 40, FLOOR - 26)
        ring("PLINTH", OUT - 2, OUT + 12, TOP - 16, TOP)
        for j in range(5):
            s = (j - 2) * 34
            a.loft("PLINTH", (OUT - 1, OUT + 2, s - 5, s + 5), (OUT - 1, OUT + 11, s - 7, s + 7), TOP - ROOF - 30, TOP - ROOF - 16)

        # Under the gallery: beams that stick out from the wall, braces, and a beam along the edge
        for s in (-96, -48, 0, 48, 96):
            far = EDGE - 4
            near = max(OUT - 2, (abs(s) + 5) / tan(radians(22.5)))  # the outer ones start where two sides meet
            a.box("BEAM", near, far, s - 4.5, s + 4.5, FLOOR - ROOF - 20, FLOOR - ROOF - 8, "d")
        ring("BEAM", EDGE - 9, EDGE, FLOOR - 21, FLOOR - 1)
        if turn not in DOORS:
            a.box("PLINTH", OUT - 1, OUT + 10, -7, 7, 98, 112)
            a.rod("BEAM", (OUT + 4, 0, 110), (EDGE - 20, 0, FLOOR - ROOF - 14), 4)  # its end is inside the beam over it
        # The railing: posts, two rails and crossed braces between them
        m, half = EDGE - 6, side(EDGE - 6)
        a.box("BEAM", m - 4, m + 4, -half, half, FLOOR - ROOF + C.LEDGE - 6, FLOOR - ROOF + C.LEDGE)
        a.box("BEAM", m - 2.5, m + 2.5, -half, half, FLOOR - ROOF + 4, FLOOR - ROOF + 9)
        posts = [-half + 2 * half * j / 3 for j in range(4)]
        for s in posts[:3]:
            a.box("BEAM", m - 4.5, m + 4.5, s - 4.5, s + 4.5, FLOOR - ROOF, FLOOR - ROOF + C.LEDGE + 4)
        for p, q in zip(posts, posts[1:]):
            a.rod("BEAM", (m, p + 4, FLOOR - ROOF + 9), (m, q - 4, FLOOR - ROOF + C.LEDGE - 5), 2)
            a.rod("BEAM", (m, q - 4, FLOOR - ROOF + 9), (m, p + 4, FLOOR - ROOF + C.LEDGE - 5), 2)
        # A little window in the roof, on every other side
        if k % 2 == 0:
            a.box("LOGS", 118, 190, -17, 17, 396, 438, "d")
            a.front("LEAD", [(-10, 402), (10, 402), (10, 426), (0, 436), (-10, 426)], 189.4, 191)
            for s in (-1, 1):
                a.front("SHINGLE", [(s * 25, 431), (0, 458), (0, 464), (s * 25, 437)][::s], 110, 198)

    for k in range(8):  # a stone rib up every corner, with a brace for the gallery standing on it
        turn = 22.5 + 45 * k
        a = At(X, Y, (round(cos(radians(turn)), 5), round(sin(radians(turn)), 5)), ROOF, f"Bell Tower rib {k}")
        a.box("STONE", 204, 232, -13, 13, 0, 104, "d")
        a.loft("PLINTH", (203, 234, -15, 15), (203, 214, -15, 15), 104, 134)
        a.block("foot", 200, 232, -13, 13, 134)
        a.box("BEAM", OUT + 4, 345, -5.5, 5.5, FLOOR - ROOF - 21.5, FLOOR - ROOF - 8, "d")  # the beam it holds up, out to the corner
        a.rod("BEAM", (216, 0, 122), (326, 0, FLOOR - ROOF - 15), 5)
        a.rod("BEAM", (OUT + 8, 0, TOP - ROOF - 44), (272, 0, EAVE[0][1] - ROOF + 4), 4)  # and one for the edge of the roof


def _inside():
    # The bell on its beam, with iron straps, and a rope that somebody has cut. Its clapper hangs in the smithy: see tools/forge.py
    for (r1, z1), (r2_, z2) in zip(((48, 686), (44, 693), (37, 702), (31, 718), (27, 736), (20, 747)), ((44, 693), (37, 702), (31, 718), (27, 736), (20, 747), (9, 752))):
        PARTS.append(("loft", "BRASS", [r2(p) for p in C.ngon(X, Y, r1, 16)], [r2(p) for p in C.ngon(X, Y, r2_, 16)], z1, z2))
    a = At(X, Y, (0, 1), FLOOR, "Bell")
    a.box("BEAM", -9, 9, -IN - 4, IN + 4, 134, 152)
    for w in (-15, 15):
        a.box("IRON", -10.2, 10.2, w - 3, w + 3, 132.6, 153.4)
        a.rod("IRON", (0, w, 134), (0, w * .5, 110), 2.2)
    a.rod("IRON", (0, 0, 134), (0, 0, 110), 3)
    a.rod("BEAM", (0, 30, 143), (-34, 30, 150), 2.6)
    x, y = polar(52, 320)
    PARTS.append(("rod", "LINEN", (x, y, FLOOR + 146), (x, y, FLOOR + 74), .9))
    for k in range(3):
        PARTS.append(("rod", "LINEN", (x, y, FLOOR + 75), (x + 2.4 * cos(2.1 * k), y + 2.4 * sin(2.1 * k), FLOOR + 66), .5))
    # The ceiling: boards on beams that run the whole way across
    PARTS.append(("prism", "FLOOR", octagon(IN + 2), TOP - 3, TOP, (1, 0)))
    for s in (-112, -56, 0, 56, 112):
        half = min(IN, (IN * 2 ** .5 - abs(s) - 5))
        PARTS.append(("prism", "BEAM", C.rect(X + s - 5, round(Y - half, 1), X + s + 5, round(Y + half, 1)), TOP - 15, TOP - 3, (0, 1)))
    # Iron bands on the pillar
    for z in (ROOF + 40, ROOF + 150):
        PARTS.append(("prism", "PLINTH", [r2(p) for p in C.ngon(X, Y, NEWEL + 3, 16)], z, z + 8, (1, 0)))
    ROOMS.append(("bell tower", octagon(IN), ROOF, FLOOR - 16))
    ROOMS.append(("bell room", octagon(IN), FLOOR, TOP))
    for name, lo, hi in (("bell tower", ROOF, FLOOR - 16), ("bell room", FLOOR, TOP)):
        LIT[name] = [(C.rect(X - x, Y - y, X + x, Y + y), lo, hi) for x, y in ((174, 102), (138, 138), (102, 174))]


def _roof():
    """Steep shingles with a flare at the bottom, pale caps up every corner, and a gilded ball with a cross."""
    for (r1, z1), (r2_, z2) in zip(EAVE, EAVE[1:]):
        PARTS.append(("loft", "SHINGLE", octagon(r1), octagon(r2_), z1, z2))
        for k in range(8):
            turn = 22.5 + 45 * k
            PARTS.append(("rod", "RIDGE", (*flat(r1, turn), z1 + 1), (*flat(r2_, turn), z2 + 1), 4 if r2_ > 20 else 3))
    z = EAVE[-1][1]
    ring = lambda r: [r2(p) for p in C.ngon(X, Y, r, 8)]
    PARTS.append(("loft", "RIDGE", ring(12), ring(7), z - 12, z + 6))
    for r1, r2_, z1, z2 in ((3, 8, 6, 12), (8, 8, 12, 17), (8, 3, 17, 23)):
        PARTS.append(("loft", "BRASS", ring(r1), ring(r2_), z + z1, z + z2))
    PARTS.append(("rod", "IRON", (X, Y, z + 22), (X, Y, TIP), 1.6))
    PARTS.append(("rod", "IRON", (X - 13, Y, TIP - 15), (X + 13, Y, TIP - 15), 1.6))


def make():
    if any(name == "bell tower" for name, *_ in ROOMS):
        return  # tools/scene.py loads tools/layout.py a second time
    _walls()
    _outside()
    _inside()
    _roof()
    for turn in DOORS:  # torches beside both doors and halfway up each stair, and lanterns in the bell room
        for s in (-1, 1):  # on the next side over: there's a stone rib right beside the doors
            t = radians(turn + 45 * s)
            TORCHES.append((f"bell tower door {turn} {s}", *At(X, Y, (round(cos(t), 5), round(sin(t), 5)), ROOF, "Bell Tower").spot(OUT + 6, -36 * s), ROOF, 84))
        TORCHES.append((f"bell tower stair {turn}", *polar(IN - 5, turn + 90), ROOF + 96, 60))
        _lantern(*polar(116, turn + 22.5), TOP - 3, f"bell room {turn}")
