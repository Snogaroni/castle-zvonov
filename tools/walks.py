"""The Charnel Tower over the way down to the Crypt, the two covered walks that join the castle's balcony to the outer wall,
the stalls and the graveyard beside them, and the places where the wall is opened up to let the walks in.

Like tools/village.py, which it shares its lists with, this knows nothing about textures. tools/layout.py calls make() once.

The tower is round: most of it is measured as a distance from its middle and a turn in degrees (0 is east, 90 is north).
Its stair winds up around the outside, clockwise from the east, to the west covered walk. Inside, another one winds down
around a pillar to the Bone Tunnel, which comes out in the Crypt's north wall.
"""
import random
from math import cos, hypot, radians, sin, tan
from typing import NamedTuple

import castle as C
import village as V
from village import CLIPS, DECKS, LAMPS, LIT, MODELS, PARTS, ROOMS, SKINS, TORCHES, WALLS, At, r2

ARCHES = []     # stone ribs, the same as in tools/castle.py
PLAN = []       # for the map drawings: (outline, colour)
SWINGS = {}     # door number: {"leaves", "clip", "use"}. Plank doors in timber frames, where the other gates are iron

SKY = V.SKY
LOW = 24         # how far the low wall beside a stair stands above its steps
_sided = []

# --- The round tower ------------------------------------------------------------------------
TX, TY = -440, 1485
INNER, OUTER = 152, 176         # its wall
NEWEL = 40                      # the pillar the inside stair winds around
TREAD_OUT, RAIL_OUT = 290, 302  # the outside stair, and the low wall along it
FOOT, TOP = 330, 217.5          # where the outside stair starts and ends, in degrees
TURN = 7.5                      # one of the 48 flat faces the tower is made of
DOOR = (-648, TY - 64, -616, TY + 64)
TUNNEL = (TX - 64, TX + 64)     # the Bone Tunnel, from the Crypt's wall to the tower
TUNNEL_TOP, CRYPT, YARD = -4, -128, 64
DRUM = 470                      # the top of the smooth stone. A timber gallery and the roof sit on it


def polar(r, turn):
    return r2((TX + r * cos(radians(turn)), TY + r * sin(radians(turn))))


def ring(r, n=48):
    return [polar(r, 360 * k / n) for k in range(n)]


def sector(r1, r2_, a, b):
    """A slice of a ring between two turns."""
    a, b = sorted((a, b))
    return [polar(r1, a), polar(r2_, a), polar(r2_, b), polar(r1, b)]


def wedge(r, a, b, n=48):
    """A slice of pie, up to half a turn."""
    step = 360 / n
    mid = [k * step for k in range(int(a // step) - 1, int(b // step) + 2) if a + 1e-6 < k * step < b - 1e-6]
    return [(TX, TY), *(polar(r, t) for t in (a, *mid, b))]


cut = C._cut_to


# Underground and through the yard's floor, the tower's outside is this rougher shape. It runs inside the thickness of the wall
# above, so the floor can meet it without 48 thin slices
BURIED = 165.5
buried = ring(BURIED, 12)


def _buried(turn):
    return BURIED * cos(radians(15)) / cos(radians((turn + 360) % 30 - 15))


class Winder(NamedTuple):
    """A curved stair. Both ends are in degrees, and z_bot is how far down it's solid."""
    name: str
    zone: str
    r1: float
    r2: float
    a_from: float
    a_to: float
    z_from: int
    z_to: int
    steps: int
    z_bot: int

    def treads(self):
        d = (self.a_to - self.a_from) / self.steps
        return [(sector(self.r1, self.r2, self.a_from + d * k, self.a_from + d * (k + 1)), round(self.z_from + (self.z_to - self.z_from) * (k + 1) / (self.steps + 1), 1))
                for k in range(self.steps)]

    def half_way(self):
        k = self.steps // 2
        poly, z = self.treads()[k]
        return (*(sum(p[i] for p in poly) / 4 for i in (0, 1)), z)


WINDERS = [
    Winder("Charnel Tower stair", "north_bailey", OUTER + 1, TREAD_OUT, FOOT, TOP, YARD, 256, 22, YARD),
    Winder("Charnel Tower crypt stair", "crypt_zone", NEWEL, INNER - .4, 157.5, -62.5, YARD, CRYPT, 23, CRYPT),
]
_up = lambda turn: YARD + 192 * (FOOT - turn) / (FOOT - TOP)          # how high each stair is at a turn
_down = lambda turn: YARD - 192 * (157.5 - turn) / 220


# --- The covered walks ----------------------------------------------------------------------

class Walk(NamedTuple):
    tag: str
    x1: int            # the outside of its floor
    x2: int
    west: int          # the inside of its railings
    east: int
    start: int         # the balcony's edge
    door: int          # where the door stands, and the steps down to the wall walk begin
    down: int          # and where they end
    posts: tuple       # how far along its posts stand
    clear: tuple       # where the ones on its east side start at the floor, to keep the way to the Crypt's gate open
    n: int             # the door's number


WEST = Walk("West Covered Walk", -856, -680, -844, -692, 979, 1544, 1624, (1000, 1150, TY - 184, TY - 25, 1598), (TY - 25,), 27)
EAST = Walk("East Covered Walk", 832, 1016, 832, 1004, 985, 1420, 1500, (1006, 1232, 1398, 1508), (), 28)
WALKS = (WEST, EAST)
EAVE, PLATE = 364, 374         # the edge of the roof, and the beam that carries it
LANDING_DOOR = (-704, TY - 169, -680, TY - 41)
LANDING_END = 187.5            # the landing at the top of the tower's stair ends here

# Where the wall opens: (stretch of the wall, from, to). The corner stair in the Forge comes up at the last one
GAPS = [(6, WEST.east, None), (7, None, WEST.west), (3, EAST.east, EAST.west), (15, -960, -832)]


def wall_gap(k, first, second):
    """What's left of one stretch of the wall's inner side, and the piece taken out of it. first and second are its inner and outer
    ring. It's cut straight north and south."""
    a, b, c, d = first[k], first[(k + 1) % len(first)], second[k], second[(k + 1) % len(second)]
    at = lambda p, q, x: r2((x, p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0])))
    _, near, far = next(g for g in GAPS if g[0] == k)
    left, near_side, far_side = [], (a, c), (b, d)
    if near is not None:
        near_side = at(a, b, near), at(c, d, near)
        left.append([a, c, near_side[1], near_side[0]])
    if far is not None:
        far_side = at(a, b, far), at(c, d, far)
        left.append([far_side[0], far_side[1], d, b])
    hole = [near_side[0], near_side[1], far_side[1], far_side[0]]
    return left, hole if C.area(hole) > 0 else hole[::-1]


def openings():
    """Where the balcony's railing is left out for a walk: just the stone it stands on."""
    return [C.rect(w.west, w.start - C.RAIL, w.east, w.start) for w in WALKS]


def over_yards():
    """What hangs over the courtyards: (outline, how high the space under it goes)."""
    return [(C.rect(w.x1, w.start, w.x2, w.door), 240) for w in WALKS] + [(C.rect(w.x1, w.door, w.x2, 2000), 60) for w in WALKS]


def cut_yard(piece):
    """A piece of the north yard's floor with room for the tower: (outline, how far down it goes)."""
    roof = C.rect(TUNNEL[0] - 16, 640, TUNNEL[1] + 16, TY)
    out = [(p, -32) for p in C.tidy(C.minus([piece], buried, roof))]
    over = cut(piece, roof)
    return out + [(p, TUNNEL_TOP) for p in C.tidy(C.minus([over], buried) if over else [])]


def floors(inner):
    """(name, zone, outline, top, bottom) for everything here that you can stand on, apart from stairs."""
    out = []
    add = lambda name, zone, polys, z, z_bot: out.extend((name, zone, p, z, z_bot) for p in C.tidy(polys) if p)
    pillar = ring(NEWEL, 24)
    add("Charnel Tower entry", "crypt_zone", C.minus([[p for p in wedge(BURIED + 20, 157.5, 202.5)]], pillar), YARD, 48)
    out[:] = [(name, zone, C.tidy([cut(p, buried)])[0], z, b) for name, zone, p, z, b in out]
    add("Charnel Tower foot", "crypt_zone", [cut(p, ring(INNER)) for p in C.minus([wedge(INNER, 225, 297.5)], pillar)], CRYPT, -160)
    add("Bone Tunnel", "crypt_zone", C.minus([C.rect(TUNNEL[0], 640, TUNNEL[1], TY - 130)], buried), CRYPT, -160)
    way = C.rect(TUNNEL[0], TY - 200, TUNNEL[1], TY - 100)
    add("Bone Tunnel", "crypt_zone", [cut(_wall_slice(k), way) for k in range(32, 40)], CRYPT, -160)

    for w in WALKS:
        add(w.tag, "keep_f2_zone", [C.rect(w.x1, w.start, w.x2, w.door)], 256, 240)
        add(f"{w.tag} sill", "keep_f2_zone", [C.rect(w.west, w.start - C.RAIL, w.east, w.start)], 256, 240)
        add(f"{w.tag} landing", "wall_zone", [cut(C.rect(w.west, w.down, w.east, 2000), inner)], 208, 192)
    steps = [LANDING_END + TURN * k for k in range(round((TOP - LANDING_END) / TURN) + 1)]
    far = lambda t: r2((WEST.x2, TY + tan(radians(t)) * (WEST.x2 - TX)))
    add("Charnel Tower landing", "north_bailey", [[polar(OUTER, a), polar(OUTER, b), far(b), far(a)][::-1] if C.area([polar(OUTER, a), polar(OUTER, b), far(b), far(a)]) < 0
                                                  else [polar(OUTER, a), polar(OUTER, b), far(b), far(a)] for a, b in zip(steps, steps[1:])], 256, 240)
    return out


def _wall_slice(k):
    """One face of the tower's wall below ground."""
    a, b = k * TURN, (k + 1) * TURN
    return [polar(INNER, a), polar(_buried(a + 1e-6), a), polar(_buried(b - 1e-6), b), polar(INNER, b)]


# --- Building it ----------------------------------------------------------------------------

def _tower(inner):
    inside = ring(INNER)

    def wall(name, polys, z1, z2):
        for p in C.tidy([p for p in polys if p]):
            what = f"Charnel Tower {name} {len(WALLS)}"
            SKINS[what] = "LIME", inside, "CRYPT"
            WALLS.append((what, p, z1, z2, "tower"))

    way, doorway = C.rect(TUNNEL[0], TY - 200, TUNNEL[1], TY - 100), C.rect(DOOR[0] - 20, DOOR[1], TX - 100, DOOR[3])
    for k in range(48):
        mid = (k + .5) * TURN
        low, high = _wall_slice(k), sector(INNER, OUTER, k * TURN, (k + 1) * TURN)
        if 157.5 < mid < 202.5:  # the door is here
            wall("wall", [low], -160, 48)
            wall("wall", C.minus([high], doorway), YARD, 212)
            wall("wall", [high], 212, 240)
        elif 240 < mid < 300:    # and the tunnel here
            wall("wall", C.minus([low], way), -160, TUNNEL_TOP)
            wall("wall", [low], TUNNEL_TOP, YARD)
            wall("wall", [high], YARD, 240)
        else:
            wall("wall", [low], -160, YARD)
            wall("wall", [high], YARD, 240)
    for k in range(4):
        wall("drum", [wedge(OUTER, 90 * k, 90 * k + 90)], 240, DRUM)
    PARTS.append(("skin", "LIME", (TX, TY), OUTER + .7, [(-157.5, 157.5)], YARD, 240))
    PARTS.append(("skin", "LIME", (TX, TY), OUTER + .7, [(0, 360)], 240, DRUM))

    # Inside: the pillar, a wall beside the door so nobody walks off the edge, and a boarded ceiling on whole beams
    pillar = ring(NEWEL, 24)
    WALLS.append(("Crypt tower pillar", pillar, -160, 240, "crypt"))
    WALLS.extend((f"Crypt tower pier {k}", p, CRYPT, 240, "crypt") for k, p in enumerate(C.tidy(C.minus([wedge(INNER - .4, 202.5, 225)], pillar))))
    PARTS.append(("prism", "FLOOR", ring(INNER + 1, 24), 238, 240, (0, 1)))
    for k in range(5):
        y = TY + (k - 2) * 56
        half = (INNER ** 2 - (abs(y - TY) + 5) ** 2) ** .5
        PARTS.append(("prism", "BEAM", C.rect(round(TX - half, 1), y - 5, round(TX + half, 1), y + 5), 224, 238, (1, 0)))
    ROOMS.append(("charnel stair", C.rect(TX - INNER, TY - INNER, TX + INNER, TY + INNER), CRYPT, 240))
    around = lambda x, y: C.rect(TX - x, TY - y, TX + x, TY + y)
    LIT["charnel stair"] = [(around(INNER, INNER), CRYPT, 52)] + [(around(x, y), 52, 240) for x, y in ((155, 82), (130, 118), (118, 130), (82, 155))]

    # The doorway: stone on its south side, and on the north side all the way back to the castle's outer wall, so there's no gap
    # to get stuck in behind the tower
    x1, y1, x2, y2 = DOOR
    for p in C.tidy(C.join(C.minus([C.rect(x1, y1 - 24, TX - 120, y1)], ring(OUTER)))):
        WALLS.append(("Charnel Tower door S", p, YARD, 240, "gate"))
    for k, p in enumerate(C.tidy(C.join(C.minus([cut(C.rect(WEST.x2, y2, TX + 104, 2000), inner)], ring(OUTER + .3))))):
        WALLS.append((f"Charnel buttress {k}", p, YARD, C.RAIL_TOP, "gate"))
        CLIPS.append((f"charnel buttress {k}", p, C.RAIL_TOP, SKY))

    # A sloping stone foot, where there's no door or stair
    for k in range(24):
        a, b = k * 15, k * 15 + 15
        if b <= 157.5 or a >= 330:
            PARTS.append(("loft", "PLINTH", sector(OUTER - 8, OUTER + 18, a, b), sector(OUTER - 8, OUTER + 3, a, b), YARD, YARD + 46))

    # The outside stair's low wall, with sloping stone along the top of it
    n = round((FOOT - TOP) / TURN)
    for k in range(n):
        a, b = FOOT - TURN * k, FOOT - TURN * (k + 1)
        WALLS.append((f"Charnel stair rail {k}", sector(TREAD_OUT + .7, RAIL_OUT, a, b), YARD, round(_up(a) + LOW), "rail"))
        PARTS.append(("rod", "PLINTH", (*polar(296, a), round(_up(a) + LOW - 1, 1)), (*polar(296, b), round(_up(b) + LOW - 1, 1)), 7.5))
    for a, low in ((FOOT, YARD), (FOOT - 37.5, YARD), (FOOT - 75, YARD)):  # piers that stand out from it
        x, y = polar(298, a)
        z = round(_up(a) + LOW + 12)
        PARTS.append(("loft", "STONE", [r2(p) for p in C.ngon(x, y, 17, 8)], [r2(p) for p in C.ngon(x, y, 13, 8)], low, z))
        PARTS.append(("loft", "PLINTH", [r2(p) for p in C.ngon(x, y, 17, 8)], [r2(p) for p in C.ngon(x, y, 4, 8)], z, z + 14))

    # The landing's far edge
    far = lambda t: r2((WEST.x2, TY + tan(radians(t)) * (WEST.x2 - TX)))
    edge = [polar(OUTER + .5, 180), polar(OUTER + .5, LANDING_END), far(LANDING_END), far(180)]
    edge = edge if C.area(edge) > 0 else edge[::-1]
    WALLS.append(("Charnel landing rail", edge, 240, C.RAIL_TOP, "rail"))
    CLIPS.append(("charnel landing", edge, C.RAIL_TOP, SKY))

    _tower_top()
    TORCHES.extend([("charnel door S", -654, y1 - 12, YARD, 70), ("charnel door N", -670, y2 - 4, YARD, 70), ("charnel foot", *polar(OUTER + 6, 348.75), YARD, 88)])
    for a in (303.75, 258.75, 228.75):
        TORCHES.append((f"charnel stair {a:g}", *polar(OUTER + 6, a), round(_up(a)), 78))
    for a in (108.75, 33.75, -33.75):
        TORCHES.append((f"charnel crypt stair {a:g}", *polar(INNER - 5, a), round(_down(a)), 78))
    PLAN.extend([(ring(OUTER), "#d8ccb0"), *((p, "#a39a88") for p, _ in WINDERS[0].treads())])


def _tower_top():
    """A timber gallery that juts out over the stone, and a steep round roof with a flare at the bottom."""
    lo, hi = DRUM - 8, DRUM + 72
    for k in range(24):
        a = 15 * k + 7.5
        beam = sector(OUTER - 6, 203, a - 1.2, a + 1.2)
        PARTS.append(("prism", "BEAM", beam, lo - 10, lo, (cos(radians(a)), sin(radians(a)))))
        PARTS.append(("rod", "BEAM", (*polar(OUTER - 1, a), lo - 44), (*polar(200, a), lo - 8), 3))
        PARTS.append(("rod", "BEAM", (*polar(200, a), lo), (*polar(200, a), hi), 4))
        for z, r in ((lo + 4, 200.5), (lo + 36, 200.5), (hi - 4, 200.5)):
            PARTS.append(("rod", "BEAM", (*polar(r, a), z), (*polar(r, a + 15), z), 3.4))
        if k % 3 == 1:  # a slit to look out of
            x, y = polar(196.2, a + 7.5)
            t = radians(a + 7.5)
            PARTS.append(("up", "LEAD", (round(x, 2), round(y, 2), round(-sin(t), 5), round(cos(t), 5)), [(-7, lo + 42), (7, lo + 42), (7, lo + 68), (-7, lo + 68)], -1.4, 1))
    PARTS.append(("prism", "LOGS", ring(197, 24), lo, hi, (1, 0)))
    PARTS.append(("loft", "SHINGLE", ring(232, 24), ring(200, 24), hi - 6, hi + 24))
    PARTS.append(("loft", "SHINGLE", ring(200, 24), ring(6, 24), hi + 24, hi + 262))
    PARTS.append(("loft", "RIDGE", ring(12, 8), ring(5, 8), hi + 246, hi + 270))
    PARTS.append(("loft", "IRON", ring(3, 6), ring(.8, 6), hi + 270, hi + 312))


def _tunnel():
    x1, x2 = TUNNEL
    for name, lo, hi in (("W", x1 - 16, x1), ("E", x2, x2 + 16)):
        for p in C.tidy(C.minus([C.rect(lo, 640, hi, TY - 130)], buried)):
            WALLS.append((f"Crypt tunnel {name}", p, -160, TUNNEL_TOP, "crypt"))
    for y in (648, 776, 904, 1032, 1160, 1288):
        ARCHES.extend(C.arch((x1, y, 1, 0), 0, x2 - x1, TUNNEL_TOP - 4, 14, 10, False, 0))
        for s, x in ((1, x1), (-1, x2)):
            lo, hi = sorted((x, x + s * 9))
            PARTS.append(("prism", "CRYPT", C.rect(lo, y, hi, y + 14), CRYPT, TUNNEL_TOP - 66, (1, 0)))
    ROOMS.append(("bone tunnel", C.rect(x1, 640, x2, TY - INNER), CRYPT, TUNNEL_TOP))

    # Shelves of bones between the ribs
    rng = random.Random(1348)
    skulls, bones = ("p7_skulls_bones_head_02",) * 2, ("p7_skulls_bones_leg_upper", "p7_skulls_bones_arm_upper")
    for k, y in enumerate((662, 790, 918, 1046, 1174)):
        for s, x in ((1, x1), (-1, x2)):
            if (k + (s > 0)) % 2 and k != 2:
                continue  # a torch hangs here instead
            face = lambda p, q: sorted((x + s * p, x + s * q))
            lo, hi = face(0, 11)
            for z in (CRYPT + 22, CRYPT + 50):
                PARTS.append(("prism", "CRYPT", C.rect(lo, y + 10, hi, y + 104), z, z + 3, (0, 1)))
                at = y + 17
                while at < y + 99:
                    if rng.random() < .62:
                        MODELS.append((rng.choice(skulls), x + s * 5, round(at, 1), z + 3, round((0 if s > 0 else 180) + rng.uniform(-35, 35)), round(rng.uniform(.9, 1.05), 2)))
                        at += rng.uniform(9, 13)
                    else:
                        MODELS.append((rng.choice(bones), x + s * 5.5, round(at + 6, 1), z + 5, (0, round(rng.uniform(-8, 8)), 90), 1))
                        at += rng.uniform(18, 22)
            WALLS.append((f"Bone shelf {k} {s}", C.rect(lo, y + 10, hi, y + 104), CRYPT, TUNNEL_TOP, "unseen"))
    for k, (x, y) in enumerate(((x1 + 6, 842), (x2 - 6, 726), (x2 - 6, 1110), (x1 + 6, 1232))):
        TORCHES.append((f"bone tunnel {k}", x, y, CRYPT, 70))


def _railing(x, y1, y2, tag, face):
    """A wooden railing along a walk. face is which side its posts stand on."""
    if y2 - y1 < 20:
        return
    lo, hi = sorted((x, x + face * 12))
    WALLS.append((f"{tag} railing {x} {y1}", C.rect(lo, y1, hi, y2), 256, C.RAIL_TOP, "unseen"))
    CLIPS.append((f"{tag} railing {x} {y1}", C.rect(lo, y1, hi, y2), C.RAIL_TOP, SKY))
    m = x + face * 6
    for z1, z2, half in ((258, 262, 2.5), (C.RAIL_TOP - 5, C.RAIL_TOP, 3.5)):
        PARTS.append(("prism", "BEAM", C.rect(m - half, y1, m + half, y2), z1, z2, (0, 1)))
    n = max(1, round((y2 - y1) / 21))
    for k in range(n):
        y = round(y1 + (y2 - y1) * (k + .5) / n, 1)
        PARTS.append(("prism", "BEAM", C.rect(m - 1.7, y - 1.7, m + 1.7, y + 1.7), 262, C.RAIL_TOP - 5, (0, 0)))


def _lantern(x, y, top, tag):
    """An iron lantern with a candle in it, on a chain."""
    z = top - 46
    PARTS.append(("rod", "IRON", (x, y, top), (x, y, z + 20), .6))
    square = lambda r: [r2((x + a * r, y + b * r)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    PARTS.append(("loft", "IRON", square(7), square(1.5), z + 15, z + 21))
    PARTS.append(("prism", "IRON", square(6.5), z - 1, z + .4, (1, 0)))
    for a, b in square(5.6):
        PARTS.append(("rod", "IRON", (a, b, z), (a, b, z + 15), .6))
    MODELS.append(("p7_candle_med_on", x, y, z + .4, 0, .9))
    LAMPS.append((f"{tag} lantern", x, y, z - 9))


def _plank_door(n, x, y, out, tag, z, angle=86, deep=24):
    """Two plank leaves, 128 wide, in a timber frame. They swing away from out, and can be bought from both sides."""
    a = At(x - out[0] * deep, y - out[1] * deep, out, z, tag)
    SWINGS[n] = {"leaves": V.door_leaves(a, deep, 128, 112, angle), "clip": (a.quad(deep - 16, deep, -64, 64), z, z + 112), "z": z,
                 "use": [(a.quad(deep, deep + 52, -64, 64), z, z + 112), (a.quad(deep - 68, deep - 16, -64, 64), z, z + 112)]}
    for s in (-1, 1):
        a.box("BEAM", deep - 18, deep - 1, *sorted((s * 64, s * 71)), 0, 112)
    a.box("BEAM", deep - 18, deep - 1, -74, 74, 112, 120)
    a.box("PLANK", deep - 12, deep - 8, -76, 76, 120, PLATE - z + 10)
    CLIPS.append((f"{tag} over the door", a.quad(deep - 16, deep, -76, 76), z + 112, SKY))
    return a


def _walk(w, inner):
    beam = lambda x1, y1, x2, y2, z1, z2: PARTS.append(("prism", "BEAM", C.rect(round(x1, 1), round(y1, 1), round(x2, 1), round(y2, 1)), round(z1, 1), round(z2, 1), (1, 0) if x2 - x1 > y2 - y1 else (0, 1)))
    west_wall = w is EAST  # its west side is the wall between the yards, which stands 64 higher than the floor
    px1, px2 = (824 if west_wall else w.x1 + 6), w.x2 - 6   # its two lines of posts
    mid, end = (px1 + px2) / 2, w.posts[-1] + 10
    half, bend, rise = (px2 - px1) / 2, PLATE + 14, 102  # the roof: two slopes that start at bend
    foot = w.door  # stone from here to the wall

    # Underneath: posts, two long beams, and joists across them in one piece
    for x in (w.x1 + 8 if west_wall else px1, px2):
        beam(x - 6, w.start, x + 6, foot, 212, 226)
    n = round((foot - w.start) / 54)
    joists = [w.start + (foot - w.start) * (k + .5) / n for k in range(n)]
    over = [y for y in w.posts if y < foot]  # the braces on the posts need one of their own to reach
    for y in over + [y for y in joists if all(abs(y - p) > 13 for p in over)]:
        beam(w.x1 + 1, y - 5, w.x2 - 1, y + 5, 226, 240)
    for y in w.posts:
        for x in (px1, px2):
            if y < foot and not (west_wall and x == px1) and not (x == px2 and y in w.clear):
                beam(x - 7, y - 7, x + 7, y + 7, YARD, 212)
                beam(x - 9, y - 9, x + 9, y + 9, YARD, YARD + 10)
                WALLS.append((f"{w.tag} post {x:g} {y}", C.rect(x - 7, y - 7, x + 7, y + 7), YARD, 212, "unseen"))
                for s in (-1, 1):
                    if w.start < y + s * 40 < foot:
                        PARTS.append(("rod", "BEAM", (x, y + s * 5, 168), (x, y + s * 42, 214), 3.4))
                PARTS.append(("rod", "BEAM", (x + (5 if x == px1 else -5), y, 172), (x + (41 if x == px1 else -41), y, 231), 3.2))
            # and above, up to the roof
            low = 320 if west_wall and x == px1 else 256 if y < foot else C.RAIL_TOP
            beam(x - 5, y - 5, x + 5, y + 5, low, PLATE)
            for s in (-1, 1):
                if w.start < y + s * 34 < end and low < 310:
                    PARTS.append(("rod", "BEAM", (x, y + s * 4, 340), (x, y + s * 34, PLATE + 2), 2.6))
        beam(px1 - 10, y - 5, px2 + 10, y + 5, PLATE + 10, PLATE + 20)
        beam(mid - 4, y - 4, mid + 4, y + 4, PLATE + 20, PLATE + 100)
        for s in (-1, 1):
            PARTS.append(("rod", "BEAM", (mid + s * 3, y, PLATE + 30), (mid + s * 40, y, round(bend + rise * (half - 48) / (half - 8), 1)), 2.6))  # up to the roof
    for x in (px1, px2):
        beam(x - 5, w.start - 4, x + 5, end, PLATE, PLATE + 10)
    beam(mid - 4, w.start - 4, mid + 4, end, PLATE + 96, PLATE + 106)

    # The roof: two slopes that bend outward at the bottom, boarded underneath, with pale caps
    y0, long = w.start - 14, end + 12 - (w.start - 14)
    for s in (-1, 1):
        x = lambda d: mid + s * (half - d)   # d is in from the line of posts
        shape = lambda pts: [(round(x(d) - mid, 2), z) for d, z in (pts if s > 0 else pts[::-1])]
        up = lambda stuff, pts: PARTS.append(("up", stuff, (mid, y0, 1, 0), shape(pts), 0, long))
        up("SHINGLE", [(-30, EAVE), (8, bend), (8, bend + 7), (-30, EAVE + 5)])
        up("SHINGLE", [(8, bend), (half, bend + rise), (half, bend + rise + 9), (8, bend + 7)])
        up("PLANK", [(8, bend - 1.6), (half, bend + rise - 1.6), (half, bend + rise), (8, bend)])
        for y in (y0, y0 + long):
            PARTS.append(("rod", "RIDGE", (round(x(-30), 1), y, EAVE + 2), (round(x(8), 1), y, bend + 4), 3.2))
            PARTS.append(("rod", "RIDGE", (round(x(8), 1), y, bend + 4), (mid, y, bend + rise + 6), 3.2))
        n = round(long / 52)
        for k in range(n):
            y = round(y0 + long * (k + .5) / n, 1)
            PARTS.append(("rod", "BEAM", (round(x(6), 1), y, bend - 5), (round(x(half - 2), 1), y, bend + rise - 6), 2.6))
    PARTS.append(("rod", "RIDGE", (mid, y0 - 3, bend + rise + 9), (mid, y0 + long + 3, bend + rise + 9), 3.8))

    # Railings, left out at the door to the tower's landing
    y1, y2 = LANDING_DOOR[1] - 8, LANDING_DOOR[3] + 8
    if west_wall:
        _railing(w.east, w.start, w.door, w.tag, 1)
    else:
        _railing(w.west, w.start, w.door, w.tag, -1)
        _railing(w.east, w.start, y1, w.tag, 1)
        _railing(w.east, y2, w.door, w.tag, 1)
    CLIPS.append((f"{w.tag} roof", C.rect(w.x1, w.start, w.x2, end), PLATE + 20, SKY))

    # The door, then stone steps down to the wall walk between two low walls
    c = (w.west + w.east) / 2
    _plank_door(w.n, c, w.door, (0, 1), w.tag, 256)
    for lo, hi in ((w.west, c - 64), (c + 64, w.east)):
        DECKS.append((f"{w.tag} door side {lo:g}", C.rect(lo, w.door - 16, hi, w.door - 8), 256, PLATE, "DOOR_WOOD"))
        WALLS.append((f"{w.tag} door side {lo:g}", C.rect(lo, w.door - 20, hi, w.door), 256, PLATE, "unseen"))
    WALLS.append((f"{w.tag} foot", C.rect(w.west, w.door, w.east, w.down), YARD, 208, "gate"))
    WALLS.extend((f"{w.tag} landing foot", p, YARD, 192, "gate") for p in C.tidy([cut(C.rect(w.west, w.down, w.east, 2000), inner)]))
    sides = [(w.x1, w.west), (w.east, w.x2)] if not west_wall else [(w.east, w.x2)]
    for lo, hi in sides:
        for p in C.tidy([cut(C.rect(lo, w.door, hi, 2000), inner)]):  # the low walls beside them
            WALLS.append((f"{w.tag} side {lo}", p, YARD, C.RAIL_TOP, "gate"))
            CLIPS.append((f"{w.tag} side {lo}", p, C.RAIL_TOP, SKY))
    if west_wall:  # the wall between the yards is only as high as your chest from up here
        CLIPS.append((f"{w.tag} yard wall", C.rect(w.x1 - 16, w.start, w.x1, 1640), 320, SKY))

    spots = [(a + b) / 2 for a, b in zip(w.posts, w.posts[1:]) if b < w.door]
    for k, y in enumerate((spots[0], spots[-1])):
        beam(px1, y - 4, px2, y + 4, PLATE, PLATE + 10)
        _lantern(c, y, PLATE, f"{w.tag} {k}")
    PLAN.append((C.rect(w.x1, w.start, w.x2, w.door), "#b98d52"))


def _landing_door():
    x1, y1, x2, y2 = LANDING_DOOR
    a = _plank_door(26, -686, TY - 105, (1, 0), "Charnel Tower", 256, 176)
    for lo, hi in ((y1 - 8, y1), (y2, y2 + 8)):
        WALLS.append((f"Charnel landing post {lo}", C.rect(x1, lo, x2, hi), 256, PLATE, "unseen"))
        CLIPS.append((f"charnel landing post {lo}", C.rect(x1, lo, x2, hi), PLATE, SKY))
    return a


def _stalls():
    """Two open-fronted stalls for the horses, under the east walk."""
    w = EAST
    y1, y2, y3 = 1239, 1318, 1391
    part = lambda stuff, a, b, c, d, z1, z2, way=(1, 0): PARTS.append(("prism", stuff, C.rect(a, b, c, d), z1, z2, way))
    z = YARD
    for y in (y1, y2, y3):
        part("BEAM", w.x1, y - 4, w.x1 + 8, y + 4, z, z + 72, (0, 0))
        for k in range(4):
            part("DOOR_WOOD", w.x1 + 2, y - 1.5, w.x2 - 14, y + 1.5, z + 4 + k * 14, z + 16.5 + k * 14)
        part("BEAM", w.x1 + 2, y - 3, w.x2 - 12, y + 3, z + 60, z + 66)
    for lo, hi in ((y1, y2), (y2, y3)):
        for up in (22, 44):  # a pole across the front
            PARTS.append(("rod", "LOG", (w.x2 - 7, lo + 3, z + up), (w.x2 - 7, hi - 3, z + up + 2), 2.4))
        part("STRAW", w.x1 + 2, lo + 4, w.x2 - 12, hi - 4, z, z + 2.2)
    WALLS.append(("Stalls", C.rect(w.x1, y1 - 4, w.x2, y3 + 4), z, 212, "unseen"))
    MODELS.extend([("p7_hay_stack", 872, 1280, z + 1, 10, .46), ("p7_hay_bale", 868, 1356, z + 2, 90, .9), ("p7_hay_bale", 868, 1356, z + 36, 98, .86),
                   ("p7_farm_feed_trough_wood", 940, 1298, z + 1, 0, .8), ("p7_vld_saddle_01", 950, y2, z + 78, (0, 0, 0), .8), ("p7_ven_old_wood_bucket_01", 966, 1352, z + 2, 40, 1),
                   ("p7_farm_tools_pitchfork", 906, 1380, z + 42, (0, 0, 78), 1), ("p7_rope_coiled_hanging", 838, 1262, z + 70, 90, .8)])
    TORCHES.append(("stalls", w.x1 + 6, 1228, z, 68))


def _graves():
    """Crosses and headstones: two rows you can run around, and a few by the outer wall."""
    rng = random.Random(1349)
    kinds = ("p7_cemetery_gravestone_01", "p7_cemetery_gravestone_02", "p7_cemetery_gravestone_03")
    spots = [(x + (8 if row % 2 else 0), y) for row, y in enumerate((1060, 1150)) for x in (-1156, -1078, -1000)]
    spots += [(-1010, 1512), (-1092, 1471), (-1172, 1432), (-236, 1706), (-172, 1716)]
    for k, (x, y) in enumerate(spots):
        x, y, turn = x + rng.uniform(-4, 4), y + rng.uniform(-5, 5), rng.uniform(-9, 9)
        lean = (round(rng.uniform(-4, 4), 1), round(270 + turn), round(rng.uniform(-5, 5), 1))
        MODELS.append((rng.choice(kinds), round(x), round(y), YARD - 1, lean, round(rng.uniform(.9, 1.06), 2)))
        WALLS.append((f"Grave {k}", C.rect(round(x) - 16, round(y) - 8, round(x) + 16, round(y) + 8), YARD, YARD + 54, "unseen"))
        ax, ay = round(x), round(y) - 46  # the mound in front of it
        long = lambda r: [(round(px, 2), round(ay + (py - ay) * 1.45, 2)) for px, py in C.ngon(ax, ay, r, 8)]
        PARTS.append(("loft", "DIRT", long(24), long(15), YARD - 2, YARD + 5))


def low_walls(st, which=(-1, 1), thick=16):
    """A low stone wall on one or both sides of a straight stair, which slopes along with its steps. which: -1 is its west or south side."""
    if (st.name, which) in _sided:
        return  # tools/scene.py loads tools/layout.py a second time
    _sided.append((st.name, which))
    along_y = st.dir in "NS"
    lo, hi, near, far = (st.y1, st.y2, st.x1, st.x2) if along_y else (st.x1, st.x2, st.y1, st.y2)
    z_lo, z_hi = (st.z_from, st.z_to) if st.dir in "NE" else (st.z_to, st.z_from)
    up = lambda s: z_lo + (z_hi - z_lo) * (s - lo) / (hi - lo) + LOW
    box = lambda s1, s2, a, b: C.rect(a, s1, b, s2) if along_y else C.rect(s1, a, s2, b)
    low = min(st.z_from, st.z_to)
    for side in which:
        a, b = (near - thick, near) if side < 0 else (far, far + thick)
        n = st.steps * 2
        for k in range(n):  # solid stone in short pieces, under one long sloping cap
            s1, s2 = lo + (hi - lo) * k / n, lo + (hi - lo) * (k + 1) / n
            WALLS.append((f"{st.name} low wall {side} {k}", box(s1, s2, a, b), low, round(min(up(s1), up(s2)) - 2, 1), "rail"))
        cap = [(lo, up(lo) - 12), (hi, up(hi) - 12), (hi, up(hi)), (lo, up(lo))]
        frame, run = ((a - 2, 0, 0, 1), cap) if along_y else ((0, a - 2, 1, 0), cap)
        PARTS.append(("up", "PLINTH", frame, run, *((-thick - 4, 0) if along_y else (0, thick + 4))))
        s = lo if z_lo < z_hi else hi  # a short pier at the bottom
        x, y = ((a + b) / 2, s) if along_y else (s, (a + b) / 2)
        for r1, r2_, z1, z2 in ((15, 13, low, low + LOW + 18), (17, 5, low + LOW + 18, low + LOW + 30)):
            PARTS.append(("loft", "STONE" if r1 == 15 else "PLINTH", [r2(p) for p in C.ngon(x, y, r1, 8)], [r2(p) for p in C.ngon(x, y, r2_, 8)], z1, z2))


def make(inner):
    if SWINGS:
        return  # tools/scene.py loads tools/layout.py a second time
    _tower(inner)
    _tunnel()
    for w in WALKS:
        _walk(w, inner)
    _landing_door()
    _stalls()
    _graves()
