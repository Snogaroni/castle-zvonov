"""What's in the gallery, the floor above the Great Chapel Hall: Lord Slavomil's own rooms.

Carved screens divide the open floor into a bedchamber, a library and a solar, and every tower has a small room. The lord
was a vain man, so his portrait hangs everywhere, even by the bath. The dead have crossed out a few. A red runner goes all
the way around the open middle, and marks the loop that has to stay clear.

It works like tools/hall.py, which most of the bigger pieces come from. tools/layout.py calls make() once.
"""
from math import cos, pi, radians, sin

import castle as C
from hall import E, N, S, W, at, bell_sign, books, castle_tapestry, fireplace, goblet, jug, lectern, little_bell, loaf, pelt, plate, shield, spears, throne, woven
from village import PARTS, bench, candle_wheel, candles, chair, chest, four_poster, r2, table

FLOOR, CEILING = 256, 176
made = []


def on(x, y, out, tag):
    return at(x, y, out, tag, FLOOR)


# --- Small things -----------------------------------------------------------------------------

def flat(a, stuff, shape, d1, d2):
    """a.front, for shapes that may have been drawn the wrong way around."""
    area = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(shape, shape[1:] + shape[:1]))
    a.front(stuff, shape if area > 0 else shape[::-1], d1, d2)


def ring(a, stuff, d, w, r1, r2_, z1, z2, n=12, skip=()):
    x, y = a.spot(d, w)
    for k in range(n):
        if k in skip:
            continue
        t, u = 2 * pi * k / n, 2 * pi * (k + 1) / n
        quad = [r2((x + cos(v) * r, y + sin(v) * r)) for v, r in ((t, r1), (t, r2_), (u, r2_), (u, r1))]
        PARTS.append(("prism", stuff, quad, a.z + z1, a.z + z2, (1, 0)))


def hoop(a, stuff, c, u, v, r, thick, n=12):
    """A ring that stands or leans. u and v are two directions across it, as (d, w, z)."""
    spot = lambda k: tuple(c[i] + r * (cos(2 * pi * k / n) * u[i] + sin(2 * pi * k / n) * v[i]) for i in range(3))
    for k in range(n):
        a.rod(stuff, spot(k), spot(k + 1), thick)


def wheel(a, d, w, z=112, r=24):
    """A wheel of candles, chained to this floor's high ceiling."""
    candle_wheel(a, d, w, z, r)
    a.rod("IRON", (d, w, 132), (d, w, CEILING), .9)


def carpet(a, d1, d2, w1, w2, field="RED", edge="LINEN"):
    for k, (stuff, k2) in enumerate(((field, 0), (edge, 4), (field, 7))):
        PARTS.append(("prism", stuff, a.quad(d1 + k2, d2 - k2, w1 + k2, w2 - k2), a.z, a.z + 1 + .5 * k, (1, 0)))


def glaze(a, w, wide=72, cloth=None):
    """Leaded panes in one of the castle's windows, and curtains beside it. a's wall is the inside of the castle wall."""
    n = round(wide / 12)
    for k in range(1, n):
        s = w - wide / 2 + wide * k / n
        a.box("BEAM" if k * 2 == n else "LEAD", -20, -18, s - (1.4 if k * 2 == n else .4), s + (1.4 if k * 2 == n else .4), 44, 140)
    for z in (60, 76, 92, 108, 124):
        a.box("BEAM" if z == 92 else "LEAD", -19.8, -18.2, w - wide / 2, w + wide / 2, z - (1.2 if z == 92 else .4), z + (1.2 if z == 92 else .4))
    if cloth:
        a.rod("BEAM", (4, w - wide / 2 - 16, 150), (4, w + wide / 2 + 16, 150), 1.3)
        for s in (-1, 1):
            for k in range(3):
                edge = w + s * (wide / 2 - 2 + 5 * k)
                a.box(cloth, 2.2 + (k % 2) * 1.5, 4.6 + (k % 2) * 1.5, *sorted((edge, edge + s * 5)), 20, 150)


def window_seat(a, w1, w2, cloth="RED"):
    a.box("DOOR_WOOD", 0, 20, w1, w2, 0, 15)
    a.box("PLANK", 0, 22, w1 - 1, w2 + 1, 15, 17)
    a.loft(cloth, (2, 20, w1 + 2, w2 - 2), (3, 19, w1 + 3, w2 - 3), 17, 20.5)
    for w, other in ((w1 + 9, "GREEN"), (w2 - 9, "GOLD")):
        a.loft(other, (1, 7, w - 7, w + 7), (1, 4, w - 6, w + 6), 20.5, 31)
    a.block("seat", 0, 22, w1, w2)


def screen(a, w1, w2, high=92):
    """A carved wooden screen: panels below, turned rails above."""
    n = max(1, round((w2 - w1) / 36))
    for k in range(n + 1):
        w = w1 + (w2 - w1 - 4) * k / n
        a.box("BEAM", -2, 2, w, w + 4, 0, high + 3)
        a.round("DOOR_WOOD", 0, w + 2, 3, high + 3, high + 9, .6, 6)
    a.box("DOOR_WOOD", -1, 1, w1 + 3, w2 - 3, 2, 46)
    for z in (0, 46, high - 5):
        a.box("BEAM", -2.5, 2.5, w1 + 2, w2 - 2, z, z + 4)
    for k in range(n):
        lo = w1 + 4 + (w2 - w1 - 4) * k / n
        hi = lo + (w2 - w1 - 4) / n - 4
        for d1, d2 in ((-1.8, -1), (1, 1.8)):
            a.front("PLANK", [(lo + 4, 8), (hi - 4, 8), (hi - 4, 32), ((lo + hi) / 2, 42), (lo + 4, 32)], d1, d2)
        for j in range(1, 4):
            w = lo + (hi - lo) * j / 4
            a.rod("RIDGE", (0, w, 50), (0, w, high - 5), 1)
    a.block("screen", -4, 4, w1, w2, 84)


def portrait(a, w, z, high, sign="bell", field="GREEN", crossed=False, d=0.0):
    """Lord Slavomil of Zvonov, by a painter who was paid well. z is the bottom of the frame."""
    k = high / 60
    put = lambda stuff, layer, *shape: flat(a, stuff, [(w + p * k, z + q * k) for p, q in shape], d + 1.6 + layer * .6, d + 2.2 + layer * .6)
    rect = lambda p1, p2, q1, q2: ((p1, q1), (p2, q1), (p2, q2), (p1, q2))
    circle = lambda p, q, r, n=8: [(p + r * cos(2 * pi * (j + .5) / n), q + r * sin(2 * pi * (j + .5) / n)) for j in range(n)]
    flat(a, "GOLD", [(w + p * k, z + q * k) for p, q in rect(-22, 22, 0, 60)], d, d + 1.6)
    put(field, 0, *rect(-18, 18, 4, 56))
    if sign == "halo":
        put("GOLD", 1, *circle(0, 37, 12))
    put("RED" if field != "RED" else "GREEN", 1, (-16, 4), (16, 4), (9, 27), (-9, 27))
    put("FUR", 2, (-10, 22), (10, 22), (6, 29), (-6, 29))
    put("GOLD", 3, *circle(0, 17, 2.6, 6))
    put("RIDGE", 3, *[(p * .82, 36 + (q - 36) * 1.1) for p, q in circle(0, 36, 7)])
    put("DOOR_WOOD", 4, (-7.5, 31), (7.5, 31), (3, 34), (-3, 34))  # the moustache he was so proud of
    for s in (-1, 1):
        put("CRYPT", 4, *rect(s * 2.6 - .9, s * 2.6 + .9, 37.2, 39))
    if sign == "crown":  # he never was a king
        for s in (-5, 0, 5):
            put("GOLD", 4, (s - 2.5, 42), (s + 2.5, 42), (s, 51))
    elif sign != "halo":
        put("DOOR_WOOD", 4, (-10, 42), (10, 42), (7, 49), (-7, 49))
        put("LINEN", 5, (3, 45), (6, 44), (13, 53), (10, 54.5))
    if sign == "bell":
        bell_sign(a, d + 4, w + 9 * k, z + 7 * k, .55 * k, thick=.8)
    elif sign == "sword":
        put("SILVER", 4, *rect(-12.5, -10.5, 6, 44))
        put("GOLD", 5, *rect(-15.5, -7.5, 14, 16))
    elif sign == "book":
        put("LINEN", 4, (-9, 8), (0, 6), (0, 15), (-9, 17))
        put("LINEN", 4, (0, 6), (9, 8), (9, 17), (0, 15))
    if crossed:
        for p, q in (((-12, 28), (12, 45)), ((-11, 46), (11, 29)), ((-13, 37), (13, 34))):
            a.rod("CRYPT", (d + 5.6, w + p[0] * k, z + p[1] * k), (d + 5.6, w + q[0] * k, z + q[1] * k), .7)


def cot(a, d1, d2, w1, w2, cloth):
    """A narrow bed. Its head is at d1."""
    for d, high in ((d1, 36), (d2 - 3, 24)):
        for w in (w1, w2 - 3):
            a.box("BEAM", d, d + 3, w, w + 3, 0, high)
            a.round("BEAM", d + 1.5, w + 1.5, 2.2, high, high + 3.5, .8, 6)
        a.box("DOOR_WOOD", d + .7, d + 2.3, w1 + 3, w2 - 3, 10, high - 4)
    a.box("PLANK", d1 + 3, d2 - 3, w1 + 1, w2 - 1, 9, 13, "d")
    a.box("LINEN", d1 + 3, d2 - 3, w1 + 2, w2 - 2, 13, 18)
    a.box(cloth, d1 + 20, d2 - 3.5, w1 + .6, w2 - .6, 11, 19.5)
    a.loft("LINEN", (d1 + 4, d1 + 16, w1 + 5, w2 - 5), (d1 + 5, d1 + 14, w1 + 7, w2 - 7), 18, 22.5)
    a.block("bed", d1, d2, w1, w2, 40)


# --- The open floor ------------------------------------------------------------------------------

def _runner():
    """All the way around the open middle, along the loop L2 in tools/layout.py."""
    a = on(0, 0, N, "Gallery")
    strip = lambda d1, d2, w1, w2, along: [PARTS.append(("prism", stuff, a.quad(*((d1 + lo, d1 + hi, w1, w2) if along else (d1, d2, w1 + lo, w1 + hi))), a.z, a.z + 1.3, (1, 0) if along else (0, 1)))
                                           for stuff, lo, hi in (("RED", 0, 4), ("GOLD", 4, 6), ("RED", 6, 30), ("GOLD", 30, 32), ("RED", 32, 36))]
    for d in (-386, 350):
        strip(d, d + 36, -430, 430, True)
        for w in (-466, 430):
            a.box("GREEN", d, d + 36, w, w + 36, 0, 1.3)
            PARTS.append(("prism", "GOLD", [a.spot(d + 18 + p, w + 18 + q) for p, q in ((-14, 0), (0, 14), (14, 0), (0, -14))], a.z + 1.3, a.z + 1.9, (1, 0)))
    for w in (-466, 430):
        strip(-350, 350, w, w + 36, False)


def _south():
    """Along the south wall: more of his face, and benches for looking down into the hall."""
    a = on(0, -480, N, "Gallery south")
    for w, sign, field, crossed in ((-606, "sword", "GREEN", False), (-378, "halo", "RED", True), (378, "crown", "GREEN", False), (606, "bell", "RED", False)):
        portrait(a, w, 46, 62, sign, field, crossed)
    for w in (-492, 492):
        glaze(a, w, cloth="GREEN")
    for s in (-1, 1):
        b = on(s * 190, -240, S, "Gallery south")
        bench(b, 3, 18, -46, 46)
        b.block(f"bench {s}", 0, 19, -46, 46)
    for x, y, out, field, sign in ((-368, -192, S, "GREEN", "band"), (368, -192, S, "RED", "bell"), (-368, 256, N, "RED", "cross"), (368, 256, N, "GREEN", "bell"), (-368, -192, W, "RED", "bell"), (368, -192, E, "GREEN", "cross")):
        shield(on(x, y, out, "Gallery column"), 32, 0, 66, field, sign)


def _stair_tapestries():
    """On the walls over the two stairs up from the hall, a torch between each pair."""
    face, rect = woven(a := on(-736, -215, E, "Tapestry"), -44, 44, 30, 142, "GREEN")  # a hunt
    face("HERB", [(-37, 40), (37, 40), (37, 52), (-37, 58)], 1)
    for w, z in ((-22, 58), (26, 54)):
        face("DOOR_WOOD", rect(w - 2, w + 2, z, z + 20), 2)
        for k in range(2):
            face("HERB", [(w - 13 + 3 * k, z + 16 + 17 * k), (w + 13 - 3 * k, z + 16 + 17 * k), (w, z + 44 + 15 * k)], 3)
    for lo, hi in ((-15, -12), (-9, -6), (7, 10), (12, 15)):
        face("RIDGE", rect(lo, hi, 55, 72), 4)
    for shape in ([(-17, 70), (15, 70), (17, 84), (-16, 83)], [(9, 80), (17, 82), (23, 98), (17, 99)], [(16, 97), (30, 95), (29, 100), (19, 104)]):
        face("RIDGE", shape, 4)
    for p, q in (((19, 103), (12, 118)), ((21, 103), (24, 120)), ((15, 111), (8, 114)), ((22.5, 112), (29, 116))):
        a.rod("GOLD", (4.6, *p), (4.6, *q), .8)

    face, rect = woven(a := on(-736, -45, E, "Tapestry"), -38, 38, 30, 142, "RED")  # the day the bell came home
    face("GREEN", [(-31, 40), (31, 40), (31, 50), (-31, 56)], 1)
    face("DOOR_WOOD", rect(-25, 14, 66, 70), 2)
    for w in (-16, 6):
        face("DOOR_WOOD", [(w + 8 * cos(pi * k / 4 + .39), 61 + 8 * sin(pi * k / 4 + .39)) for k in range(8)], 3)
        face("GOLD", [(w + 2.5 * cos(pi * k / 3), 61 + 2.5 * sin(pi * k / 3)) for k in range(6)], 4)
    bell_sign(a, 2.8, -5, 73, 1.9, thick=1)
    for w in (20, 27):  # two men pull it
        face("LINEN", [(w - 4, 54), (w + 3, 54), (w + 4, 72), (w - 1, 72)], 2)
        face("RIDGE", [(w + 2 + 3 * cos(pi * k / 3), 75 + 3 * sin(pi * k / 3)) for k in range(6)], 3)
    for w, z in ((-24, 122), (-8, 127), (9, 121), (24, 126)):
        face("GOLD", [(w, z - 3), (w + 3, z), (w, z + 3), (w - 3, z)], 1)

    castle_tapestry(on(736, -218, W, "Tapestry"), -62, 62, 38, 138)
    portrait(on(736, -45, W, "Tapestry"), 0, 34, 106, "crown", "GREEN")


def _council():
    """The valley on a table, with every village that ought to hear the bell."""
    a = on(0, 446, N, "Council table")
    table(a, -28, 28, -100, 100)
    a.box("GREEN", -25, 25, -94, 66, 31, 32)
    for d1, d2, w1, w2, high in ((-22, -4, -90, -52, 6), (6, 24, -76, -30, 8), (8, 23, 20, 60, 7), (-22, -10, 30, 62, 5)):
        k = min(d2 - d1, w2 - w1) * .36
        a.loft("HERB", (d1, d2, w1, w2), (d1 + k, d2 - k, w1 + k, w2 - k), 32, 32 + high)
    for p, q in (((-25, 8), (-9, -4)), ((-9, -4), (6, 4)), ((6, 4), (25, -12))):  # the river
        PARTS.append(("prism", "WATER", [a.spot(d, w) for d, w in ((p[0], p[1] - 2), (p[0], p[1] + 2), (q[0], q[1] + 2), (q[0], q[1] - 2))], a.z + 31.8, a.z + 32.6, (1, 0)))
    for d, w, half, high in ((-4, -28, 5, 6), (-9, -33, 1.8, 10), (-9, -23, 1.8, 10), (1, -33, 1.8, 10), (1, -23, 1.8, 10)):  # the castle
        a.box("LINEN", d - half, d + half, w - half, w + half, 32, 32 + high)
        if half < 3:
            a.round("RED", d, w, 2.7, 32 + high, 37.5 + high, .3, 6)
    for d, w in ((-16, -40), (15, -18), (-15, 20), (2, 42), (17, 12), (-3, 60)):  # the villages, a little flag on each
        a.box("DOOR_WOOD", d - 2, d + 2, w - 3, w + 3, 32, 34)
        a.loft("RIDGE", (d - 2.6, d + 2.6, w - 3.4, w + 3.4), (d - .3, d + .3, w - 3, w + 3), 34, 37)
        a.rod("IRON", (d + 3, w, 32), (d + 3, w, 43), .4)
        a.front("RED", [(w, 38.5), (w + 5, 40.5), (w, 42.5)], d + 2.7, d + 3.3)
    little_bell(a, 2, 82, 31, 1.15)
    candles(a, -18, 76, 31)
    goblet(a, -20, 90, 31)
    a.rod("LINEN", (18, 72, 32.5), (21, 94, 32.5), 1.5)
    for s, out in ((-1, E), (1, W)):
        b = on(s * 122, 446, out, "Council table")
        chair(b, 0, 0, -1)
    a.block("table", -30, 30, -102, 102)
    wheel(a, 0, 0, 112, 30)


# --- The bedchamber, in the north-west ---------------------------------------------------------------

def _bedchamber():
    a = on(0, 608, S, "Bedchamber")  # w is west of the middle here, and d is out from the north wall
    b = on(-267, 608, S, "Bedchamber")
    four_poster(b, 2, 98, -40, 40, "RED")
    bell_sign(b, 4.6, 0, 33, .9)
    for d in (4, 96):
        for w in (-38, 38):
            b.round("BRASS", d, w, 3, 90, 94, 4, 6)
            b.round("BRASS", d, w, 4, 94, 100, .6, 6)
    chest(b, 102, 122, -28, 28)
    b.block("bed", 0, 124, -42, 42, 60)
    glaze(a, 345, cloth="RED")
    glaze(a, 524, cloth="RED")
    window_seat(a, 316, 380)
    # A washstand under the torch
    table(a, 1, 17, 416, 452, 29)
    a.round("SILVER", 9, 428, 4, 29, 33, 8)
    jug(a, 9, 444, 29)
    a.block("washstand", 0, 18, 415, 453)
    f = on(-528, 476, E, "Bedchamber fire")
    fireplace(f, 50, "GREEN")
    f.block("fire", 0, 46, -50, 50, 84)
    pelt(f, 82, -10, .85)
    t = on(-378, 470, W, "Bedchamber")
    throne(t, 0)
    t.block("chair", 0, 25, -19, 19, 60)
    PARTS.append(("picture", "rug", [(*p, a.z + 1.9) for p in C.rect(-398, 512, -318, 562)]))
    # Two screens make a room of it. The first thing he saw every morning was himself
    s = on(-350, 420, N, "Bedchamber screen")
    screen(s, -50, 50)
    portrait(s, 0, 34, 54, "halo", "RED", d=2.6)
    s = on(-219, 550, E, "Bedchamber screen")
    screen(s, -52, 52)
    portrait(s, 0, 32, 56, "bell", "GREEN", True, d=2.6)
    # Supper from Dorota, the cook. He never came out for it
    t = on(-318, 402, S, "Supper")
    t.box("PLANK", -8, 8, -13, 13, 0, 1.6)
    plate(t, 0, -4, 1.6)
    loaf(t, 0, -4, 2.4)
    goblet(t, 2, 8, 1.6)


def _bath():
    """In the north-west tower, next to the bedchamber. A portrait hangs here too."""
    a = on(-714, 704, S, "Bath")
    a.round("PLANK", 0, 0, 28, 0, 20, None, 12)
    a.round("WATER", 0, 0, 27.6, 20, 22, None, 12)
    ring(a, "DOOR_WOOD", 0, 0, 27, 31, 0, 28)
    for z in (5, 20):
        ring(a, "IRON", 0, 0, 31, 31.7, z, z + 2.4)
    a.block("tub", -30, 30, -30, 30)
    # A linen tent over it, open towards the room
    a.round("LINEN", 0, 0, 35, 112, 150, 4, 12)
    a.rod("IRON", (0, 0, 148), (0, 0, CEILING), .8)
    ring(a, "LINEN", 0, 0, 34, 35, 102, 112)
    ring(a, "LINEN", 0, 0, 34, 35, 6, 102, skip=(5, 6, 7, 8, 9, 10))
    a.model("p7_stool_round_wood", 48, -14)
    a.model("p7_ven_old_wood_bucket_01", 36, 34, 0, 20)
    a.model("p7_ven_old_wood_bucket_01", 50, 30, 0, 80, .9)
    portrait(on(-767, 517, N, "Bath"), 0, 56, 38, "halo", "RED")
    # Towels on a rail
    c = on(-891, 640, E, "Bath")
    for w in (-26, 22):
        c.box("BEAM", 8, 11, w, w + 4, 0, 40)
        c.box("BEAM", 3, 16, w, w + 4, 0, 3)
    c.rod("BEAM", (9.5, -25, 37), (9.5, 25, 37), 1.3)
    for w, cloth, low in ((-12, "LINEN", 12), (9, "RED", 17)):
        c.loft(cloth, (6.5, 12.5, w - 9, w + 9), (8, 11, w - 9, w + 9), low, 38.5)
    c.block("towels", 0, 16, -27, 27)
    wheel(on(-768, 640, N, "Bath"), 0, 0)


# --- The library, in the north-east --------------------------------------------------------------------

def _library():
    a = on(528, 487, W, "Library")
    for k, (w1, w2) in enumerate(((-59, -1), (1, 59))):
        books(a, w1, w2, 0, 13, 108, 11 + k, False)
    a.block("books", 0, 24, -61, 61, 84)
    for w in (10, 24):  # a ladder
        a.rod("RIDGE", (23, w, 0), (14.6, w, 104), 1.2)
    for k in range(8):
        d = 23 - 8.4 * (10 + 12 * k) / 104
        a.rod("RIDGE", (d, 10, 10 + 12 * k), (d, 24, 10 + 12 * k), .8)
    b = on(350, 433, N, "Library")  # a double bookcase stands in for a screen on this side
    books(b, -52, 52, 1, 13, 88, 21, False)
    books(on(350, 433, S, "Library"), -52, 52, 1, 13, 88, 22, False)
    b.block("bookcase", -14, 14, -54, 54, 84)
    w = on(0, 608, S, "Library")  # w is west of the middle, so this side is below 0
    glaze(w, -345, cloth="GREEN")
    glaze(w, -524, cloth="GREEN")
    window_seat(w, -380, -310, "GREEN")
    portrait(w, -266, 46, 64, "book", "RED")
    # A reading table
    t = on(318, 522, N, "Library")
    table(t, -17, 17, -48, 48)
    carpet(t, -56, 56, -70, 70, "GREEN", "GOLD")
    chair(t, -28, -12, -1)
    chair(t, 29, 16, 1)
    t.model("p7_book_vintage_open_02", -4, -14, 31, 180)
    t.model("p7_book_vintage_open_04", 5, 16, 31, 10)
    for name, d, w_, z, turn in (("01", 6, -36, 31, 10), ("04", 6, -36, 33.5, 40), ("05", 5, -35, 36, 350), ("02", -6, 38, 31, 75), ("06", -5, 38, 33.5, 100)):
        t.model(f"p7_book_vintage_{name}", d, w_, z, turn)
    candles(t, -2, 2, 31)
    t.block("table", -19, 19, -50, 50)
    lectern(on(243, 592, S, "Library stand"))
    for name, d, w_, turn in (("03", 44, -38, 30), ("open_05", 62, -56, 130), ("06", 50, -66, 200)):  # somebody was looking for something
        a.model(f"p7_book_vintage_{name}", d, w_, 0, turn)
    wheel(on(440, 490, N, "Library"), 0, 0)


def _stars():
    """In the north-east tower: a model of the heavens, and a chart of the stars. The lord asked them for a good day to ring it."""
    a = on(716, 704, S, "Star room")
    a.round("DOOR_WOOD", 0, 0, 17, 0, 4, 15)
    a.round("DOOR_WOOD", 0, 0, 5, 4, 30, 3)
    for k in range(4):
        t = pi / 4 + pi * k / 2
        a.rod("DOOR_WOOD", (0, 0, 26), (cos(t) * 24, sin(t) * 24, 56), 1.5)
    ring(a, "DOOR_WOOD", 0, 0, 24, 28, 55, 57.5)
    c, tilt = (0, 0, 60), radians(40)
    hoop(a, "BRASS", c, (1, 0, 0), (0, 0, 1), 22, .8)
    hoop(a, "BRASS", c, (0, 1, 0), (0, 0, 1), 21, .8)
    hoop(a, "BRASS", c, (cos(tilt), 0, sin(tilt)), (0, 1, 0), 20, 1)
    hoop(a, "SILVER", c, (cos(tilt), 0, -sin(tilt)), (0, 1, 0), 18, .6, 10)
    a.rod("BRASS", (-sin(tilt) * 24, 0, 60 + cos(tilt) * 24), (sin(tilt) * 24, 0, 60 - cos(tilt) * 24), .6)
    a.round("GREEN", 0, 0, 2, 56, 60, 4.5)
    a.round("GREEN", 0, 0, 4.5, 60, 64, 2)
    a.block("heavens", -26, 26, -26, 26, 80)
    b = on(767, 517, N, "Star room")  # the chart
    circle = lambda r, n: [(.74 * r * cos(2 * pi * k / n), 78 + .74 * r * sin(2 * pi * k / n)) for k in range(n)]
    for k, (stuff, r) in enumerate((("GOLD", 20), ("CRYPT", 18.6), ("GOLD", 11), ("CRYPT", 10.2))):
        b.front(stuff, circle(r, 12), k * .6, .6 + k * .6)
    b.front("GOLD", circle(3, 8), 2.4, 3)
    for p, q in ((-14, 3), (-10, 11), (2, 14.5), (11, 9), (14.5, -3), (7, -13), (-6, -13.5), (-5.5, 5), (6, 3), (-3, -7)):
        p, q = .74 * p, 78 + .74 * q
        b.front("LINEN", [(p - .8, q), (p, q - 1.2), (p + .8, q), (p, q + 1.2)], 1.9, 3)
    t = on(891, 634, W, "Star room")
    table(t, 5, 31, -30, 24)
    t.box("LINEN", 9, 27, -24, 4, 31, 31.6)
    for p, q in ((13, -19), (17, -10), (22, -15), (15, -3), (24, -5)):
        t.box("RED", p - .7, p + .7, q - .7, q + .7, 31.6, 32.2)
    t.model("p7_book_vintage_open_03", 16, 14, 31, 180)
    t.model("p7_candle_med_on", 25, 20, 31)
    t.model("p7_stool_round_wood", 42, -6)
    t.block("table", 0, 33, -32, 26)
    wheel(on(768, 640, N, "Star room"), 0, 0)


# --- The solar, in the apse --------------------------------------------------------------------------

def _solar():
    """The lady's sitting room. Her tapestry of the bell stops halfway up."""
    carpet(on(0, 720, N, "Solar"), -74, 74, -84, 84, "GREEN", "GOLD")
    for s, out in ((-1, E), (1, W)):
        a = on(s * 224, 700, out, f"Solar {'east' if s > 0 else 'west'}")
        glaze(a, 0, 55, "RED")
        window_seat(a, -32, 32, ("RED", "GREEN")[s > 0])
    a = on(-196, 634, E, "Tapestry frame")
    for w in (-38, 35):
        a.box("BEAM", -2, 2, w, w + 3, 0, 84)
        a.box("BEAM", -13, 13, w, w + 3, 0, 4)
    for z in (20, 78):
        a.rod("BEAM", (0, -40, z), (0, 40, z), 2)
    a.box("RED", -.5, .5, -32, 32, 20, 50)
    a.box("GOLD", -.8, .8, -32, 32, 22, 24)
    for shape in ([(-19, 28), (19, 28), (15, 34), (-15, 34)], [(-15, 34), (15, 34), (12, 50), (-12, 50)]):
        a.front("GOLD", shape, .5, 1.2)
    for k in range(13):
        a.rod("LINEN", (0, -30 + 5 * k, 50), (0, -30 + 5 * k, 78), .4)
    a.block("frame", -28, 13, -40, 40, 80)
    a.model("p7_stool_round_wood", 30, 4)
    a.model("p7_cai_basket_reed_c", 32, 26, 0, 30, .7)
    for p, q, stuff in ((30, 24, "RED"), (34, 28, "GREEN"), (31, 30, "GOLD")):
        a.round(stuff, p, q, 2, 6, 10, 2.6, 6)
    # A spinning wheel
    a = on(-164, 778, N, "Spinning wheel")
    hoop(a, "BEAM", (0, 6, 31), (1, 0, 0), (0, 0, 1), 17, 1.5)
    for k in range(4):
        t = pi * k / 4
        a.rod("RIDGE", (cos(t) * 16, 6, 31 + sin(t) * 16), (-cos(t) * 16, 6, 31 - sin(t) * 16), .7)
    a.side("PLANK", [(-20, 15), (16, 10), (16, 13), (-20, 18)], -4, 3)
    for d, w in ((-17, -6), (-17, 6), (13, 0)):
        a.rod("BEAM", (d, w, 0), (d * .85, w * .5, 14), 1.1)
    for w in (2.5, 9.5):
        a.rod("BEAM", (0, w, 12), (0, w, 33), 1)
    a.rod("BEAM", (-16, -2, 16), (-16, -2, 46), .8)
    a.round("LINEN", -16, -2, 2, 34, 40, 4.5, 6)
    a.round("LINEN", -16, -2, 4.5, 40, 49, 1, 6)
    a.block("wheel", -21, 20, -8, 12)
    # A harp and a cradle across from them
    a = on(170, 786, S, "Harp")
    top, foot, back = (24, 0, 56), (21, 0, 3), (-4, 0, 43)
    a.rod("DOOR_WOOD", foot, top, 1.6)
    a.rod("DOOR_WOOD", top, back, 1.8)
    a.rod("DOOR_WOOD", foot, back, 2.8)
    for k in range(1, 9):
        t = k / 9.5
        a.rod("BRASS", tuple(p + (q - p) * t for p, q in zip(top, back)), tuple(p + (q - p) * t for p, q in zip(foot, back)), .35)
    a.round("DOOR_WOOD", 21, 0, 7, 0, 3)
    a.block("harp", -8, 30, -8, 8)
    a = on(182, 640, W, "Cradle")
    for w in (-17, 15):
        a.side("DOOR_WOOD", [(-13, 4), (-6, .5), (6, .5), (13, 4), (11, 7), (-11, 7)], w, w + 2)
        a.side("DOOR_WOOD", [(-8, 7), (8, 7), (11, 26 if w < 0 else 20), (0, 31 if w < 0 else 23), (-11, 26 if w < 0 else 20)], w, w + 2)
    for s in (-1, 1):
        a.side("PLANK", [(s * 8, 8), (s * 9.5, 8), (s * 12, 19), (s * 10.5, 19)][::s], -15, 15)
    a.box("LINEN", -8, 8, -15, 15, 7, 12)
    a.loft("RED", (-9, 9, -6, 15), (-7, 7, -5, 14), 11, 15)
    a.block("cradle", -14, 14, -18, 18)
    wheel(on(0, 720, N, "Solar"), 0, 0, 118, 28)


# --- The towers and the wings -----------------------------------------------------------------------

def _children():
    """In the south-west tower. The children drew what they saw from the window."""
    a = on(-893, -512, E, "Children")
    cot(a, 5, 70, -19, 19, "GREEN")
    b = on(-768, -637, N, "Children")
    cot(b, 5, 70, -19, 19, "RED")
    c = on(-768, -512, N, "Children")
    carpet(c, -40, 34, -40, 34, "HERB", "LINEN")
    # A horse on wheels
    h = on(-742, -530, (cos(radians(35)), sin(radians(35))), "Toy horse")
    h.box("PLANK", -11, 11, -5, 5, 3, 4.4)
    for d in (-8, 8):
        for w in (-6, 5):
            h.side("RED", [(d + 2.6 * cos(pi * k / 3), 2.6 + 2.6 * sin(pi * k / 3)) for k in range(6)], w, w + 1)
        for w in (-2.4, 2.4):
            h.rod("RIDGE", (d * .8, w, 4), (d * .8, w, 12), 1)
    h.loft("RIDGE", (-9, 9, -3.6, 3.6), (-8, 8, -2.8, 2.8), 11, 18)
    h.side("RIDGE", [(4, 16), (9, 15), (12, 26), (8, 27)], -1.8, 1.8)
    h.side("RIDGE", [(8, 24), (17, 21), (17, 24), (11, 28.5)], -1.7, 1.7)
    h.side("DOOR_WOOD", [(3, 18), (5, 17), (8.4, 28), (6.5, 27)], -1, 1)
    h.box("RED", -4, 3, -4, 4, 14, 18.6)
    # Lead soldiers around a castle made of blocks
    for d, w, half, high, stuff in ((20, -8, 4, 8, "LINEN"), (20, 1, 4, 8, "RED"), (20, -3.5, 4, 15.9, "GREEN"), (11, -12, 3, 6, "GOLD"), (29, 9, 3.4, 6.8, "RED")):
        c.box(stuff, d - half, d + half, w - half, w + half, 8 if high > 15 else 2, high)
    for k in range(7):
        d, w = 4 + 3.4 * (k % 3), -22 + 6.5 * k
        c.loft("SILVER", (d - 1.3, d + 1.3, w - 1.5, w + 1.5), (d - .9, d + .9, w - 1, w + 1), 2, 6.4)
        c.round("SILVER", d, w, 1, 6.4, 8.6, .8, 6)
    # Drawings on the floor: the bell, and people coming up out of the ground
    for (d, w, turn), bell in zip(((-20, 14, 15), (-28, -8, -22), (-14, -24, 40)), (True, False, False)):
        t = radians(turn)
        s = on(*c.spot(d, w), (sin(t), cos(t)), "Drawing")
        draw = lambda stuff, shape, k=0: PARTS.append(("prism", stuff, [s.spot(q, p) for p, q in shape], s.z + 2.6 + .5 * k, s.z + 3.1 + .5 * k, (1, 0)))
        PARTS.append(("prism", "LINEN", s.quad(-7, 7, -9, 9), s.z + 2, s.z + 2.6, (1, 0)))
        if bell:
            draw("GOLD", [(-5, -4), (5, -4), (2.6, 4), (-2.6, 4)])
            for side in (-1, 1):
                draw("CRYPT", [(side * 7 - .4, -2), (side * 7 + .4, -2), (side * 7 + .4, 3), (side * 7 - .4, 3)])
        else:
            draw("GREEN", [(-8, -6), (8, -6), (8, -3.4), (-8, -3.4)])
            for p in (-5, 0, 5):
                draw("CRYPT", [(p - .9, -3.4), (p + .9, -3.4), (p + .9, 1.2), (p - .9, 1.2)])
                draw("CRYPT", [(p + 1.5 * cos(pi * k / 3), 2.6 + 1.5 * sin(pi * k / 3)) for k in range(6)])
                draw("CRYPT", [(p - 3, 0), (p + 3, 2.2), (p + 3, 3), (p - 3, .8)], 1)
    e = on(-857, -601, (cos(radians(45)), sin(radians(45))), "Children")  # a toy chest between the beds
    chest(e, 2, 20, -17, 17, 16)
    e.block("toy chest", 0, 22, -18, 18)
    wheel(c, 0, 0)


def _games():
    """In the south-east tower. The lord always won: he had the big chair, and nobody dared to beat him."""
    a = on(790, -535, N, "Games")
    a.round("DOOR_WOOD", 0, 0, 15, 0, 3, 12)
    a.round("DOOR_WOOD", 0, 0, 5, 3, 27)
    a.round("PLANK", 0, 0, 27, 27, 30, None, 12)
    a.box("DOOR_WOOD", -10.5, 10.5, -10.5, 10.5, 30, 30.9)
    for i in range(4):
        for j in range(4):
            if (i + j) % 2:
                a.box("LINEN", -10 + 5 * i, -5 + 5 * i, -10 + 5 * j, -5 + 5 * j, 30.9, 31.5)
    for k, (d, w) in enumerate(((-7.5, 7.5), (-2.5, 7.5), (2.5, 7.5), (7.5, 2.5), (-7.5, -2.5), (7.5, -7.5))):
        a.round("GOLD" if k < 4 else "SILVER", d, w, 1.5, 31.5, 35 + (k == 1) * 2, .6, 6)
    for d, w, high in ((-9, 17, 6), (-5, 20, 8), (0, 17, 4), (4, 20, 6.5), (8, 17, 3)):
        a.round("BRASS", d, w, 1.9, 30, 30 + high, None, 6)
    a.round("BRASS", 6, -17, 1.9, 30, 31, None, 6)  # everybody else's
    goblet(a, 13, 14, 30)
    for d, w in ((-17, -10), (16, -12)):
        goblet(a, d, w, 30, "SILVER")
    jug(a, -19, 5, 30)
    a.block("table", -26, 26, -26, 26)
    t = on(846, -535, W, "Games")
    throne(t, 0)
    t.block("chair", 0, 25, -19, 19, 60)
    for d, w in ((39, -8), (-14, -38), (-39, 6)):
        a.model("p7_stool_round_wood", d, w, 0, 40 * d)
    b = on(768, -637, N, "Games")
    b.model("p7_barrel_vintage_wood", 24, -4)
    b.round("RIDGE", 24, -4, 3.4, 33, 38, 4.7)
    b.round("RIDGE", 24, -4, 4.7, 38, 44, 2.3)
    b.model("p7_cai_basket_reed_b", 22, 24, 0, 30, .8)
    b.block("barrel", 6, 40, -20, 34)
    wheel(on(768, -512, N, "Games"), 0, 0)


def _wardrobe():
    """In the west gate tower: his robes, and a big silver mirror."""
    a = on(-349, -560, E, "Wardrobe")
    for w in (-36, 32):
        a.box("BEAM", 24, 28, w, w + 4, 0, 70)
        a.box("BEAM", 14, 38, w, w + 4, 0, 4)
    a.rod("BEAM", (26, -40, 66), (26, 40, 66), 1.5)
    for k, cloth in enumerate(("RED", "GREEN", "FUR", "RED", "LINEN", "GOLD")):
        w = -25 + 10 * k
        a.loft(cloth, (15, 37, w - 3.5, w + 3.5), (20, 32, w - 1.8, w + 1.8), 12 + 3 * (k % 3), 64)
    for k in range(3):  # boots
        w = -22 + 20 * k
        for s in (-3, 3):
            a.box("DOOR_WOOD", 40, 51, w + s - 2, w + s + 2, 0, 4)
            a.loft("DOOR_WOOD", (40, 45, w + s - 2.2, w + s + 2.2), (39.5, 45.5, w + s - 2.6, w + s + 2.6), 4, 14)
    a.block("robes", 0, 40, -38, 38, 72)
    b = on(-248, -661, N, "Wardrobe")
    chest(b, 7, 29, -28, 28)
    b.round("RED", 18, -12, 7, 20, 25, 5.5)
    b.round("FUR", 18, -12, 7.6, 20, 22.4, 7.6)
    b.round("GREEN", 19, 12, 6.4, 20, 26, 5)
    b.block("chest", 0, 30, -29, 29)
    m = on(-166, -566, W, "Mirror")
    m.box("BRASS", -3, 11, -12, 12, 0, 3)
    m.rod("BRASS", (3, 0, 3), (3, 0, 42), 1.6)
    circle = lambda r, n=12: [(r * cos(2 * pi * k / n), 56 + r * sin(2 * pi * k / n)) for k in range(n)]
    m.front("BRASS", circle(16), 2, 4)
    m.front("SILVER", circle(13.5), 4, 4.7)
    bell_sign(m, 2.4, 0, 73, .5)
    m.block("mirror", -3, 11, -14, 14, 70)
    wheel(on(-248, -560, N, "Wardrobe"), 0, 0, 112, 20)


def _watch():
    """In the east gate tower: crossbows for the windows over the gate, and a bed for the watchman who should be awake."""
    a = on(248, -661, N, "Watch")
    table(a, 7, 31, -30, 30)
    for w, turn in ((-12, 1), (14, -1)):
        a.rod("DOOR_WOOD", (10, w, 33), (29, w + 3 * turn, 33), 1.4)
        for s in (-1, 1):
            a.rod("IRON", (27, w + 2.6 * turn, 33), (21.5, w + 2.6 * turn + s * 10, 33), .8)
        a.rod("LINEN", (21.5, w + 2.6 * turn - 10, 33.6), (21.5, w + 2.6 * turn + 10, 33.6), .35)
    a.block("table", 0, 32, -31, 31)
    b = on(349, -560, W, "Watch")
    b.model("p7_barrel_vintage_wood_sml", 24, 14)
    for k in range(7):
        d, w = 24 + 4.5 * cos(k * 2.4), 14 + 4.5 * sin(k * 2.4)
        b.rod("RIDGE", (d, w, 14), (d + cos(k * 2.4) * 1.5, w + sin(k * 2.4) * 1.5, 31 + k % 3), .5)
        b.round("LINEN", d + cos(k * 2.4) * 1.5, w + sin(k * 2.4) * 1.5, 1.3, 28 + k % 3, 32 + k % 3, .6, 6)
    b.block("bolts", 12, 36, 2, 26)
    b.model("p7_stool_round_wood", 30, -20)
    c = on(147, -560, E, "Watch")
    c.loft("STRAW", (6, 36, -34, 30), (9, 33, -31, 27), 0, 7)
    c.loft("FUR", (6, 37, -16, 31), (11, 31, -14, 28), 5, 10)
    c.loft("LINEN", (11, 31, -32, -20), (14, 28, -30, -22), 7, 12)
    c.block("straw bed", 4, 38, -35, 32)
    wheel(on(248, -560, N, "Watch"), 0, 0, 112, 20)


def _armour(a, d, w, cloth, sign):
    a.round("DOOR_WOOD", d, w, 11, 0, 3)
    a.rod("DOOR_WOOD", (d, w, 3), (d, w, 40), 1.8)
    a.loft("SILVER", (d - 8, d + 8, w - 12, w + 12), (d - 6, d + 6, w - 9, w + 9), 26, 38)
    a.loft("SILVER", (d - 6, d + 6, w - 9, w + 9), (d - 7, d + 7, w - 12, w + 12), 38, 56)
    a.loft("SILVER", (d - 7, d + 7, w - 12, w + 12), (d - 4, d + 4, w - 5, w + 5), 56, 60)
    a.front(cloth, [(w - 8, 27), (w + 8, 27), (w + 9, 55), (w - 9, 55)], d + 6.6, d + 7.8)
    bell_sign(a, d + 7.8, w, 36, .6) if sign == "bell" else shield(a, d + 7, w + 2, 20, "RED", "band")
    for s in (-1, 1):
        a.round("SILVER", d, w + s * 13, 5.4, 52, 59, 3)
        a.rod("SILVER", (d, w + s * 14, 54), (d + 3, w + s * 16, 42), 2.7)
        a.rod("SILVER", (d + 3, w + s * 16, 42), (d + 10, w + s * 12, 33), 2.3)
    # The helmet is still in use
    a.model("p7_skulls_bones_head_02", d + 1, w, 60)
    a.round("SILVER", d - .5, w, 6.6, 66, 72, 5.4)
    a.round("SILVER", d - .5, w, 5.4, 72, 76, 1.2)
    a.loft("SILVER", (d - 7, d - 4, w - 6, w + 6), (d - 7, d - 4.5, w - 6, w + 6), 58, 68)
    a.block(f"armour {w}", d - 12, d + 13, w - 18, w + 18, 76)


def _wings():
    """West: the armoury. East, around Juggernog: what he shot."""
    a = on(-768, 280, W, "Armoury")
    portrait(a, 0, 44, 78, "sword", "RED")
    for w, field, sign in ((-50, "GREEN", "cross"), (50, "GREEN", "band")):
        shield(a, 0, w, 84, field, sign)
    spears(a, 34, 74, 3)
    chest(a, 3, 25, -66, -26)
    a.block("chest", 0, 26, -67, -25)
    b = on(-816, 368, S, "Armoury")
    _armour(b, 20, -30, "RED", "bell")
    _armour(b, 20, 30, "GREEN", "shield")
    glaze(b, 0, 44)
    c = on(-816, 32, N, "Armoury")
    bench(c, 3, 18, -34, 34)
    c.block("bench", 0, 19, -34, 34)
    glaze(c, 0, 44)

    a = on(768, 280, E, "Trophies")
    for w, size in ((-46, .9), (0, 1.15), (46, .9)):
        a.front("DOOR_WOOD", [(w, 74), (w + 10, 84), (w + 9, 100), (w - 9, 100), (w - 10, 84)], 0, 2)
        a.loft("LINEN", (2, 7, w - 2, w + 2), (2, 11, w - 4.5, w + 4.5), 78, 90)
        a.loft("LINEN", (2, 11, w - 4.5, w + 4.5), (2, 7, w - 3, w + 3), 90, 95)
        for s in (-1, 1):
            at_ = lambda d, p, q: (d, w + s * p * size, 93 + q * size)
            for p, q, r in ((at_(5, 2, 0), at_(9, 13, 12), 1.1), (at_(9, 13, 12), at_(7, 17, 30), .9), (at_(7, 6, 4), at_(14, 8, 14), .7), (at_(9, 13, 12), at_(13, 7, 25), .7), (at_(8, 16, 22), at_(11, 24, 29), .6)):
                a.rod("RIDGE", p, q, r)
    bench(a, 3, 18, -42, 66)
    a.loft("FUR", (1, 20, -20, 24), (3, 18, -17, 21), 17, 20)
    a.block("bench", 0, 19, -42, 66)
    pelt(on(840, 196, W, "Trophies"), 0, 0, 1.15)
    b = on(816, 32, N, "Trophies")
    chest(b, 3, 24, -32, 10)
    b.model("p7_cai_basket_reed_b", 14, 26, 0, 20, .9)
    b.block("chest", 0, 25, -33, 36)
    glaze(b, 0, 44)
    glaze(on(816, 368, S, "Trophies"), 0, 44)


def make():
    if made:
        return  # tools/scene.py loads tools/layout.py a second time
    made.append(True)
    for part in (_runner, _south, _stair_tapestries, _council, _bedchamber, _bath, _library, _stars, _solar, _children, _games, _wardrobe, _watch, _wings):
        part()
