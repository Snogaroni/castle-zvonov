"""What's in the Crypt under the castle: the tombs of the lords of Zvonov, and what was done to them.

When the silver ran out halfway through the great bell, Zdislava the bell founder was ordered to melt down the grave goods.
So the furnace stands down here (it's the Pack-a-Punch machine), with a table where everything was sorted and counted, and
the tombs have been broken into. Some of the dead have gone up to ask for their things back.

It works like tools/hall.py, which most of the small things come from. tools/layout.py calls make() once.
"""
import random
from math import cos, degrees, pi, radians, sin, sqrt

import castle as C
from gallery import flat, portrait, ring, wheel
from hall import E, N, S, W, at, bell_sign, cross_sign, goblet, jug, little_bell, loaf, plate, shield, tall_candle
from village import FIRES, LAMPS, MODELS, PARTS, At, bench, candle_wheel, candles, r2, table

FLOOR, CEILING = -128, 176
SPRING, CROWN = 104, 166        # where the ribs under the ceiling start and how high they get
SKULL, HAND, ARM, LEG, SHIN = (f"p7_skulls_bones_{k}" for k in ("head_02", "hand", "arm_upper", "leg_upper", "leg_lower"))
BONE = "LIME"
made = []


def on(x, y, out, tag):
    return at(x, y, out, tag, FLOOR)


def rect(w1, w2, z1, z2):
    return [(w1, z1), (w2, z1), (w2, z2), (w1, z2)]


def turned(a, d, w, angle):
    """A ruler of its own for something that lies crooked: angle is how far it's turned from a's."""
    t = radians(angle)
    return At(*a.spot(d, w), (round(a.nx * cos(t) - a.ny * sin(t), 5), round(a.nx * sin(t) + a.ny * cos(t), 5)), a.z, a.tag)


# --- Small things -----------------------------------------------------------------------------

def bone(a, what, d, w, z, turn=0):
    """A bone lying flat. turn 0 points along the wall."""
    a.model(what, d, w, z, (0, turn, 90))


def rubble(a, d1, d2, w1, w2, n, seed, stuff="STONE"):
    rng = random.Random(seed)
    for _ in range(n):
        d, w, s, k = rng.uniform(d1, d2), rng.uniform(w1, w2), rng.uniform(2.5, 6), rng.uniform(0, 90)
        b = turned(a, d, w, k)
        b.loft(stuff, (-s, s, -s * .7, s * .7), (-s * .6, s * .5, -s * .3, s * .5), 0, s * .9)


def shroud(a, d, w1, w2, z):
    """Somebody wrapped in linen, lying along the wall with the head at w1."""
    k = (w2 - w1) / 72
    a.loft("LINEN", (d - 4.5, d + 4.5, w1, w1 + 11 * k), (d - 2.5, d + 2.5, w1 + 2, w1 + 9 * k), z, z + 8.5)
    a.loft("LINEN", (d - 9, d + 9, w1 + 11 * k, w1 + 38 * k), (d - 5, d + 5, w1 + 13 * k, w1 + 36 * k), z, z + 9.5)
    a.loft("LINEN", (d - 7.5, d + 7.5, w1 + 38 * k, w1 + 65 * k), (d - 4, d + 4, w1 + 38 * k, w1 + 64 * k), z, z + 7.5)
    a.loft("LINEN", (d - 5, d + 5, w1 + 65 * k, w2), (d - 3, d + 3, w1 + 66 * k, w2 - 1), z, z + 10)
    for m, half, high in ((12, 6, 8), (27, 9.4, 10), (44, 7.9, 8), (60, 7.5, 7.9)):
        a.loft("FUR", (d - half, d + half, w1 + m * k, w1 + (m + 2) * k), (d - half * .6, d + half * .6, w1 + m * k, w1 + (m + 2) * k), z, z + high)


def coffin(a, d, w, z, lid=True, flip=1):
    """A plank coffin along the wall, wider at the shoulders. flip -1 puts the head at the other end."""
    shape = lambda head, foot, half: [a.spot(d + p, w + flip * q) for p, q in ((-head, -half), (-foot, half), (foot, half), (head, -half))]
    PARTS.append(("prism", "DOOR_WOOD", shape(13, 9, 38), a.z + z, a.z + z + 13, (a.tx, a.ty)))
    if lid:
        PARTS.append(("loft", "PLANK", shape(14, 10, 39), shape(4, 3, 37), a.z + z + 13, a.z + z + 20))
    else:
        PARTS.append(("prism", "SOOT", shape(11.4, 7.6, 36), a.z + z + 13, a.z + z + 13.5, (a.tx, a.ty)))
    for q in (-26, 24):
        half = 13.7 - (q + 38) * 4 / 76
        a.box("IRON", d - half, d + half, *sorted((w + flip * q, w + flip * (q + 2.5))), z - .02, z + 12)


def spade(a, w, lean=12, blade=True):
    """Leaning against the wall: a spade, or a pickaxe."""
    a.rod("BEAM", (lean, w, 8 if blade else 1), (2, w + 2, 54), .9)
    if blade:
        a.loft("IRON", (lean - 1, lean + 2, w - 4.5, w + 4.5), (lean - 1.6, lean + .6, w - 4.5, w + 4.5), .5, 12)
        a.rod("BEAM", (2, w - 2, 54), (2, w + 6, 54), .9)
    else:
        a.rod("IRON", (3, w + 1, 51), (5, w - 10, 46), 1.2)
        a.rod("IRON", (3, w + 1, 51), (5, w + 13, 46), 1.2)


def bunch(a, d, w, z):
    """Herbs somebody left for the dead."""
    for k in range(4):
        a.rod("HERB", (d - 3 + 2 * k, w - 7, z + 1), (d + 1.5 - k, w + 6 + k, z + 1.6), .9)
    a.round("RED", d - 1.5, w - 7, 2.6, z + .6, z + 3, 1.2, 6)
    a.round("GOLD", d + 2, w - 8, 2.2, z + .6, z + 2.6, 1, 6)


# --- The vault --------------------------------------------------------------------------------

def _rib(x1, y1, x2, y2, slices=10):
    """A stone rib under the ceiling, a flat arch from one spot to another."""
    long = max(abs(x2 - x1), abs(y2 - y1))
    frame = (x1, y1, (x2 - x1) / long, (y2 - y1) / long)
    half, rise = long / 2, CROWN - SPRING
    radius = (half * half + rise * rise) / (2 * rise)
    curve = [(long * k / slices, FLOOR + CROWN - radius + sqrt(max(0, radius ** 2 - (long * k / slices - half) ** 2))) for k in range(slices + 1)]
    top = FLOOR + CEILING
    for (a, za), (b, zb) in zip(curve, curve[1:]):
        PARTS.append(("up", "PLINTH", frame, [(round(p, 2), round(q, 2)) for p, q in ((a, za), (b, zb), (b, top), (a, top))], -8, 8))


def _vault():
    """Ribs from pillar to pillar, and a carved stone under each end that meets a wall."""
    for x in (-288, 288):
        for y1, y2 in ((-480, -256), (-192, 192), (256, 608)):
            _rib(x, y1, x, y2)
    for y, spans in ((-224, ((-736, -320), (-256, 256), (320, 736))), (224, ((-736, -320), (-256, 256), (544, 736)))):
        for x1, x2 in spans:
            _rib(x1, y, x2, y, 8 if x2 - x1 < 200 else 10)
    for x, y, out in ((-288, -480, N), (288, -480, N), (-288, 608, S), (288, 608, S), (-736, -224, E), (-736, 224, E), (736, -224, W), (736, 224, W), (544, 224, E)):
        a = on(x, y, out, "Corbel")
        a.loft("STONE", (0, 3, -4, 4), (0, 12, -11, 11), SPRING - 20, SPRING - 4)
        a.box("PLINTH", 0, 14, -12, 12, SPRING - 4, SPRING)


def _ledger(x, y, sign, turn=0):
    """A grave slab in the floor."""
    a = At(x, y, (round(cos(radians(turn)), 5), round(sin(radians(turn)), 5)), FLOOR, "Slab")
    a.box("PLINTH", -38, 38, -19, 19, 0, .6)
    a.box("STONE", -35, 35, -16, 16, .6, 1.2)
    put = lambda d1, d2, w1, w2, stuff="CRYPT": a.box(stuff, d1, d2, w1, w2, 1.2, 1.7)
    if sign == "cross":
        put(-26, 26, -1.6, 1.6)
        put(8, 12, -9, -1.6)
        put(8, 12, 1.6, 9)
    elif sign == "sword":
        put(-28, 14, -1.3, 1.3)
        put(14, 17, -7, 7)
        put(17, 24, -1, 1)
    elif sign == "bell":
        for low, high, d1, d2 in ((9, 7, -14, -10), (7, 4.6, -10, 6), (4.6, 2, 6, 11)):
            PARTS.append(("prism", "CRYPT", [a.spot(d1, -low), a.spot(d1, low), a.spot(d2, high), a.spot(d2, -high)], FLOOR + 1.2, FLOOR + 1.7, (1, 0)))
        put(-19, -14, -1.6, 1.6)
    elif sign == "gone":  # the brass that was let into the stone has been prised out
        put(-22, 12, -7, 7)
        PARTS.append(("prism", "CRYPT", [r2(p) for p in C.ngon(*a.spot(19, 0), 6, 8)], FLOOR + 1.2, FLOOR + 1.7, (1, 0)))


def _floor():
    for x, y, sign in ((0, -250, "bell"), (0, -150, "gone"), (0, 200, "cross"), (0, 300, "sword")):
        _ledger(x, y, sign, 90)
    for x, y, sign, turn in ((-170, -250, "cross", 92), (170, -255, "gone", 89), (-70, 380, "gone", 88), (110, 380, "bell", 92), (-420, -140, "sword", 1), (-430, 60, "gone", 358), (-440, 280, "cross", 3), (420, -60, "cross", 91), (440, -250, "sword", 180), (640, 250, "gone", 90), (440, 548, "cross", 0), (-300, 430, "bell", 90)):
        _ledger(x, y, sign, turn)
    # One of them has come open from below
    a = on(-130, 250, N, "Open grave")
    for stuff, r, z1, z2 in (("DIRT", 1.25, 0, .6), ("SOOT", .86, .6, 1.2)):
        PARTS.append(("prism", stuff, [a.spot(p * r, q * r) for p, q in ((-20, -34), (-24, 2), (-16, 36), (12, 38), (22, 12), (19, -30))], FLOOR + z1, FLOOR + z2, (1, 0)))
    for d, w, k, size in ((-27, -24, 20, 15), (-31, 16, -35, 13), (27, 26, 50, 14), (29, -16, 12, 12)):
        b = turned(a, d, w, k)
        b.loft("STONE", (-size * .7, size * .7, -size, size), (-size * .6, size * .7, -size, size * .9), .4, 3.6)
    for d, w, tip, yaw in ((-4, -14, (-9, -18), 200), (5, 8, (11, 13), 20)):  # two arms reaching out of the dark
        a.rod(BONE, (d, w, 0), (*tip, 14), 1.1)
        a.rod(BONE, (d + 1.4, w + 1.4, 0), (tip[0] + .8, tip[1] + .8, 14), .8)
        a.model(HAND, tip[0], tip[1], 13.5, (-50, yaw, 0), 1.1)
    a.model(SKULL, 9, -20, 1, (-35, 60, 0))
    rubble(a, -34, 34, -44, 44, 9, 3, "DIRT")


def _bone_wheel():
    """The light over the middle: a cartwheel of candles that somebody has trimmed with the dead."""
    a, r, z = on(0, 10, N, "Bone wheel"), 36, 126
    candle_wheel(a, 0, 0, z, r)
    a.rod("IRON", (0, 0, 132), (0, 0, CEILING), .9)
    for k in range(8):
        t = radians(22.5 + 45 * k)
        a.model(SKULL, sin(t) * (r - 1), cos(t) * (r - 1), z + 4, 90 - degrees(t), .9)
    for k in range(16):  # bones on strings
        t = pi * 2 * (k + .5) / 16
        d, w = sin(t) * (r - 1.5), cos(t) * (r - 1.5)
        a.rod(BONE, (d, w, z - 1), (d, w, z - 9), .9)
        a.round(BONE, d, w, 1.3, z - 11, z - 9, 1.3, 6)
    for k in range(8):  # and swags of them up the chain
        t = pi * 2 * k / 8
        last = (0, 0, CEILING - 12)
        for f, h in ((.35, 148), (.7, 136), (.97, z + 4)):
            here = (sin(t) * r * f, cos(t) * r * f, h)
            a.rod(BONE, last, here, .8)
            last = here
    a.model(SKULL, 0, 0, z - 9, 90)


# --- The furnace ------------------------------------------------------------------------------

def _furnace():
    """Where the grave goods were melted down: the Pack-a-Punch machine stands under the hood, at (0, -400) facing north."""
    a = on(0, -480, N, "Bell furnace")
    a.box("SOOT", 0, 4, -66, 66, 0, CEILING)  # black with soot
    for s in (-1, 1):
        a.box("STONE", 0, 62, *sorted((s * 66, s * 88)), 0, 126)
        a.box("PLINTH", 0, 66, *sorted((s * 64, s * 91)), 0, 12)
        a.loft("PLINTH", (0, 62, *sorted((s * 66, s * 88))), (0, 70, *sorted((s * 62, s * 92))), 126, 134)
        for z in (40, 72, 104):
            a.box("IRON", -.1, 62.8, *sorted((s * 65.2, s * 88.8)), z, z + 3)
    a.box("PLINTH", 0, 70, -92, 92, 134, 143)
    a.loft("STONE", (0, 66, -88, 88), (0, 34, -50, 50), 143, CEILING)
    bell_sign(a, 70, 0, 135, .34, "BRASS")
    a.block("west pier", 0, 64, -92, -64, 126)
    a.block("east pier", 0, 64, 64, 92, 126)
    # A small brick furnace beside it, still burning, with a crucible of melted silver
    b = on(-142, -480, N, "Crucible")
    for w1, w2 in ((-30, -13), (13, 30)):
        b.box("STONE", 0, 42, w1, w2, 0, 24)
    b.box("SOOT", 0, 8, -13, 13, 0, 24)
    b.box("PLINTH", 0, 44, -32, 32, 24, 32)
    b.box("SOOT", 8, 42, -13, 13, 0, 3)
    FIRES.append(("Crucible fire", *b.spot(26, 0), FLOOR + 9, b.yaw))
    b.round("IRON", 22, 0, 8, 32, 46, 11, 10)
    b.round("SILVER", 22, 0, 9.6, 46, 46.6, 9.6, 10)
    b.rod("IRON", (22, 11, 42), (40, 27, 46), 1)  # its tongs
    b.rod("IRON", (20, 11, 42), (38, 30, 45), 1)
    b.block("furnace", 0, 46, -32, 32, 48)
    # The bellows
    c = on(-222, -480, N, "Bellows")
    c.box("BEAM", 8, 40, -18, -14, 0, 20)
    c.box("BEAM", 8, 40, 14, 18, 0, 20)
    for lo, hi, stuff in ((20, 22, "PLANK"), (34, 36, "PLANK")):
        PARTS.append(("prism", stuff, [c.spot(d, w) for d, w in ((8, -26), (40, -26), (28, 30), (20, 30))], FLOOR + lo, FLOOR + hi, (1, 0)))
    PARTS.append(("loft", "FUR", [c.spot(d, w) for d, w in ((10, -24), (38, -24), (27, 26), (21, 26))], [c.spot(d, w) for d, w in ((11, -23), (37, -23), (27, 24), (21, 24))], FLOOR + 22, FLOOR + 34))
    c.rod("IRON", (24, 28, 27), (24, 47, 20), 1.6)
    c.rod("BEAM", (24, -24, 37), (24, -44, 43), 1.3)
    c.block("bellows", 0, 42, -36, 32)
    # Charcoal, and what was waiting to go in
    e = on(150, -480, N, "Charcoal")
    e.loft("SOOT", (0, 40, -40, 24), (4, 16, -24, 8), 0, 20)
    rng = random.Random(7)
    for k in range(34):
        d, w, size = rng.uniform(2, 46), rng.uniform(-44, 30), rng.uniform(3, 5.5)
        high = max(0, 19 * (1 - max(abs(d - 10) / 32, abs(w + 8) / 34)) - 1)
        b = turned(e, d, w, rng.uniform(0, 90))
        b.loft(("CRYPT", "LEAD", "SOOT")[k % 3], (-size, size, -size * .8, size * .8), (-size * .5, size * .6, -size * .5, size * .4), high, high + size * .9)
    spade(e, 34)
    e.block("heap", 0, 40, -42, 26)
    g = on(232, -480, N, "Grave goods")
    g.box("DOOR_WOOD", 2, 36, -28, 28, 0, 3)
    for lo, hi, w1, w2 in ((2, 4, -28, 28), (34, 36, -28, 28), (4, 34, -28, -26), (4, 34, 26, 28)):
        g.box("DOOR_WOOD", lo, hi, w1, w2, 3, 22)
    g.loft("BRASS", (4, 34, -26, 26), (12, 24, -14, 12), 15, 25)
    for d, w, stuff in ((12, -20, "BRASS"), (26, -14, "SILVER"), (16, 16, "SILVER"), (28, 10, "BRASS")):
        goblet(g, d, w, 19, stuff)
    plate(g, 19, -3, 25)
    plate(g, 29, -4, 21, "BRASS")
    h = turned(g, 20, 4, 15)
    h.rod("BRASS", (-4, 2, 18), (5, 5, 46), 1.1)
    h.rod("BRASS", (1, -5, 35), (3, 12, 37), 1.1)
    for k, (d, w) in enumerate(((46, -16), (44, -2), (49, 12))):  # silver that's ready to go upstairs
        b = turned(g, d, w, 8 * k - 8)
        b.loft("SILVER", (-4, 4, -5.5, 5.5), (-2.6, 2.6, -4, 4), 0, 4.5)
    g.block("crate", 0, 38, -30, 30)


def _sorting():
    """Zdislava's table, by the wall of the stairs, where everything was weighed and written down."""
    a = on(320, 404, W, "Sorting")
    table(a, 6, 38, -46, 46)
    for w, stuff in ((-40, "BRASS"), (-32, "BRASS"), (-24, "SILVER")):
        goblet(a, 12, w, 31, stuff)
    for k in range(4):
        plate(a, 13, -10, 31 + k, ("SILVER", "BRASS")[k % 2])
    for k, (d, w) in enumerate(((28, -39), (31, -33), (27, -28), (32, -24))):
        ring(a, "GOLD", d, w, 1.1, 1.9, 31, 31.8, 6)
    ring(a, "GOLD", 26, -12, 3.4, 4.6, 31, 34, 8)  # a crown, for a small head
    for k in range(4):
        t = pi / 2 * k
        a.round("GOLD", 26 + cos(t) * 4, -12 + sin(t) * 4, 1, 34, 37, .3, 6)
    # Her scales
    a.round("IRON", 18, 8, 4, 31, 32.5, 3, 8)
    a.rod("IRON", (18, 8, 32), (18, 8, 50), .7)
    a.rod("IRON", (18, -2, 47), (18, 18, 51), .6)
    for w, z in ((-2, 37), (18, 41)):
        for d in (-3, 3):
            a.rod("IRON", (18 + d, w, z), (18, w, z + 10), .25)
        a.round("BRASS", 18, w, 2, z - 1.2, z, 4, 8)
    a.model("p7_book_vintage_open_02", 26, 28, 31, 0)  # the list of what was taken, and from whom
    a.model("p7_candle_tall_on", 12, 24, 31)
    a.model("p7_candle_med_on", 11, 40, 31)
    a.block("table", 0, 40, -48, 48)
    # She kept count on the wall
    for row, n in enumerate((6, 6, 5, 2)):
        for k in range(n):
            w, z = 30 - 15 * k, 92 - 11 * row
            for j in range(4):
                flat(a, "LINEN", [(w + 2.4 * j, z), (w + .7 + 2.4 * j, z), (w + 1 + 2.4 * j, z + 8), (w + .3 + 2.4 * j, z + 8)], 0, .5)
            flat(a, "LINEN", [(w - 2, z + 1.2), (w - 1.6, z + .4), (w + 9.6, z + 6.6), (w + 9.2, z + 7.4)], .5, 1)
    bench(a, 48, 60, -18, 18, 17)
    a.block("bench", 47, 61, -19, 19)


# --- The lords' tombs, along the west wall ------------------------------------------------------

def _chest(a, long, half, hollow=False, sign="RED"):
    """The stone box of a tomb. Its head is at the wall."""
    a.box("PLINTH", 0, long + 6, -half - 6, half + 6, 0, 6)
    if hollow:
        a.box("SOOT", 6, long - 6, 6 - half, half - 6, 6, 8)
        a.box("STONE", 0, 6, -half, half, 6, 32)
        a.box("STONE", long - 6, long, -half, half, 6, 32)
        for s in (-1, 1):
            a.box("STONE", 6, long - 6, *sorted((s * (half - 6), s * half)), 6, 32)
    else:
        a.box("STONE", 0, long, -half, half, 6, 32)
    for s in (-1, 1):  # a row of arches down each side
        for k in range(3):
            d = long * (k + .5) / 3
            lo, hi = sorted((s * half, s * (half + .8)))
            a.side("CRYPT", [(d - 9, 9), (d + 9, 9), (d + 9, 21), (d + 5, 27), (d, 29), (d - 5, 27), (d - 9, 21)], lo, hi)
    flat(a, sign, [(-7, 28), (-7, 19), (0, 10), (7, 19), (7, 28)], long, long + 1)


def _lid(a, d1, d2, half, z=32):
    a.box("PLINTH", d1, d2, -half - 3, half + 3, z, z + 3)
    a.loft("PLINTH", (d1, d2, -half - 3, half + 3), (d1 + 2, d2 - 2, -half, half), z + 3, z + 6)


def _sleeper(a, d, z, who="lord", k=1.0, stuff=BONE):
    """Somebody carved in stone, asleep on their back with their hands together. d is where the pillow starts."""
    p = lambda v: d + v * k
    a.loft("STONE", (p(0), p(14), -10 * k, 10 * k), (p(1), p(13), -8 * k, 8 * k), z, z + 4 * k)
    a.round(stuff, p(8.5), 0, 4.9 * k, z + 4 * k, z + 8 * k, 4.5 * k)
    a.round(stuff, p(8.5), 0, 4.5 * k, z + 8 * k, z + 10.5 * k, 2.6 * k)
    a.loft(stuff, (p(8), p(10.4), -.9 * k, .9 * k), (p(9.2), p(10.2), -.5 * k, .5 * k), z + 10 * k, z + 12 * k)  # the nose
    a.box(stuff, p(12), p(15), -2.4 * k, 2.4 * k, z + 1, z + 6 * k)
    half = 12 if who == "lady" else 7
    for lo, hi, w1, w2, top1, top2, high in ((14, 30, 9.5, 11, 6, 7, 8.5), (30, 42, 11, 8, 7, 5, 8), (42, 74, 8, half, 5, half - 3, 6.5)):
        PARTS.append(("loft", stuff, [a.spot(p(v), w * k) for v, w in ((lo, -w1), (lo, w1), (hi, w2), (hi, -w2))],
                      [a.spot(p(v), w * k) for v, w in ((lo, -top1), (lo, top1), (hi, top2), (hi, -top2))], a.z + z, a.z + z + high * k))
    for s in (-1, 1):
        a.rod(stuff, (p(18), s * 9 * k, z + 6 * k), (p(31), s * 8.6 * k, z + 7.5 * k), 2.2 * k)
        a.rod(stuff, (p(31), s * 8.6 * k, z + 7.5 * k), (p(25), s * 1.4 * k, z + 10.5 * k), 1.8 * k)
        a.rod(stuff, (p(25), s * .8 * k, z + 10 * k), (p(21), s * .5 * k, z + 15.5 * k), 1 * k)  # the hands
        a.loft(stuff, (p(73), p(78), *sorted((s * .6 * k, s * 4.6 * k))), (p(75), p(77.4), *sorted((s * 1 * k, s * 4 * k))), z, z + 9.5 * k)
        a.rod(stuff, (p(44), s * 2.6 * k, z + 6 * k), (p(72), s * (half / 2 - .5) * k, z + 6 * k), 1.1 * k)  # folds
    a.box("PLINTH", p(39), p(41), -7 * k, 7 * k, z + 7.4 * k, z + 8.4 * k)
    if who == "knight":
        a.box("PLINTH", p(34), p(76), 10 * k, 12.4 * k, z, z + 3.6 * k)
        a.box("PLINTH", p(38), p(40.5), 6.5 * k, 16 * k, z, z + 4.4 * k)
        a.round("PLINTH", p(33), 11.2 * k, 1.9 * k, z, z + 4 * k)
    if who == "lady":
        for s in (-1, 1):  # her veil
            a.loft("STONE", (p(3), p(15), *sorted((s * 4.4 * k, s * 8 * k))), (p(4), p(14), *sorted((s * 4.4 * k, s * 5.4 * k))), z + 3 * k, z + 8 * k)


def _lords():
    # The first lord of Zvonov, whose tomb nobody dared to open, and his wife
    a = on(-736, -404, E, "First lord")
    _chest(a, 98, 22)
    _lid(a, 0, 101, 22)
    _sleeper(a, 10, 38, "knight")
    shield(a, 0, 0, 70, "RED", "cross")
    for w in (-28, 28):
        a.rod("BEAM", (2, w * .1 - w * .5, 72), (2, w * .6, 124), .8)
    candles(a, 104, 20, 0)
    a.block("tomb", 0, 104, -28, 28)
    a = on(-736, -300, E, "His lady")
    _chest(a, 98, 22, sign="GREEN")
    _lid(a, 0, 101, 22)
    _sleeper(a, 10, 38, "lady")
    shield(a, 0, 0, 70, "GREEN", "bell")
    bunch(a, 52, 0, 51)
    bunch(a, 112, -6, 0)
    a.block("tomb", 0, 104, -28, 28)

    # His son. The lid has been levered off, and everything in it is gone
    a = on(-736, -112, E, "Robbed lord")
    _chest(a, 98, 24, hollow=True, sign="GOLD")
    for k, (d, w) in enumerate(((20, -5), (30, 6), (52, -4), (70, 5), (78, -6))):
        bone(a, (ARM, ARM, LEG, LEG, SHIN)[k], d, w, 9, 74 + 9 * k)
    a.model(SKULL, 13, 8, 8, 40)
    a.loft("LINEN", (36, 62, -14, 4), (42, 56, -9, 0), 8, 11)
    a.loft("LINEN", (48, 64, 20, 31), (50, 62, 22, 27), 30, 33.5)  # his shroud, dragged over the side
    a.box("LINEN", 50, 62, 24, 25, 9, 32)
    lid = turned(a, 52, 42, 9)
    lid.side("PLINTH", [(-50, 1), (50, 1), (50, 7), (-50, 7)], -3, 15)
    _sleeper(lid, -42, 7, "knight", .96)
    a.block("tomb", 0, 104, -30, 60)
    a.rod("IRON", (66, -25, 33), (100, -33, 20), 1)  # the crowbar
    flat(a, "PLINTH", [(w * .86, 90 + (z - 20) * .86) for w, z in ((0, 0), (8, 7), (13, 17), (13, 37), (-13, 37), (-13, 17), (-8, 7))], 0, .6)  # where his shield hung

    # Matous, the toll-keeper. He left by himself
    a = on(-736, 22, E, "Toll-keeper")
    _chest(a, 98, 22, hollow=True, sign="BRASS")
    _lid(a, 0, 44, 22)
    PARTS.append(("loft", "PLINTH", [a.spot(d, w) for d, w in ((44, -25), (44, 25), (53, 25), (60, -25))], [a.spot(d, w) for d, w in ((44, -24), (44, 24), (49, 24), (55, -24))], FLOOR + 32, FLOOR + 38))
    b = turned(a, 84, -41, 24)  # the other half flew off
    b.side("PLINTH", [(-24, 3), (22, 0), (24, 5.5), (-21, 9)], -17, 17)
    b = turned(a, 116, 12, -32)
    b.loft("PLINTH", (-9, 10, -14, 13), (-7, 9, -12, 9), 0, 5)
    rubble(a, 62, 124, -46, 36, 14, 11)
    for d, w, yaw in ((93, 17, 10), (95, -12, 345)):
        a.model(HAND, d, w, 32, yaw, 1.1)
    for k in range(4):  # scratches, from the inside
        a.rod("SOOT", (47 + 2.2 * k, -6 + 3 * k, 38.2), (58, -10 + 5 * k, 35), .3)
    a.block("tomb", 0, 104, -28, 28)
    shield(a, 0, 0, 70, "GREEN", "band")
    t = on(-736, 70, E, "Toll box")  # still open for business
    t.box("DOOR_WOOD", 4, 22, -12, 12, 0, 12)
    t.box("IRON", 3.4, 22.6, -8, -5, 0, 12.4)
    t.box("IRON", 3.4, 22.6, 5, 8, 0, 12.4)
    t.box("SOOT", 12, 14, -3.5, 3.5, 12, 12.5)
    for d, w, z in ((8, -2, 12), (17, 1, 12), (18, -3, 12), (27, 4, 0), (30, -5, 0), (26, -9, 0), (33, 6, 0)):
        t.round("SILVER", d, w, 1.3, z, z + .6, 1.3, 6)
    t.block("box", 0, 24, -13, 13)

    # The old lord's hound, which was buried with a better pillow than most people
    a = on(-736, 140, E, "Hound")
    a.box("PLINTH", 0, 62, -20, 20, 0, 5)
    a.box("STONE", 2, 58, -16, 16, 5, 22)
    a.loft("PLINTH", (0, 60, -18, 18), (2, 58, -16, 16), 22, 26)
    a.loft("RED", (8, 52, -13, 13), (11, 49, -10, 10), 26, 30)
    a.loft(BONE, (14, 32, -7.5, 7.5), (17, 32, -4, 4), 30, 39)
    a.loft(BONE, (30, 40, -5.5, 5.5), (32, 39, -3.2, 3.2), 30, 42)
    a.loft(BONE, (34, 41, -3.2, 3.2), (37, 43, -2.6, 2.6), 41, 47)
    a.loft(BONE, (36, 46, -3.7, 3.7), (36.5, 44, -2.6, 2.6), 46, 51.5)
    a.loft(BONE, (45, 52, -2, 2), (45, 51, -1.5, 1.5), 46, 49)
    a.box("SOOT", 51.5, 52.4, -.9, .9, 47.6, 49)
    a.round("GOLD", 38.5, 0, 4.2, 41.5, 43.3, 4.2)
    for s in (-1, 1):
        a.loft(BONE, (37, 41, *sorted((s * 3.4, s * 4.8))), (37.5, 40, *sorted((s * 2.8, s * 4))), 43.5, 50.5)  # ears
        a.rod(BONE, (36, s * 5, 31.4), (52, s * 5, 31.4), 1.5)
        a.round(BONE, 20, s * 6.5, 4, 30, 36, 2.6)
    a.rod(BONE, (15, -4, 31), (12, 9, 31), 1.2)
    bone(a, LEG, 56, -2, 27.5, 30)
    a.block("tomb", 0, 62, -20, 20)

    # Somebody who asked too many questions
    a = on(-736, 262, E, "Chains")
    a.model("p7_skulls_bones_skeleton", 8, 0, 42, 0)
    for s in (-1, 1):
        a.rod("IRON", (.5, s * 20, 84), (9, s * 21.5, 40), .6)
        ring(a, "IRON", 2, s * 20, 1.4, 2.8, 83, 85, 6)
    a.block("bones", 0, 14, -24, 24)


# --- The north side ----------------------------------------------------------------------------

def _monument():
    """Lord Slavomil's own tomb. He isn't dead, but he didn't trust anybody else to make it big enough."""
    a = on(0, 608, S, "Monument")
    a.box("PLINTH", 0, 142, -66, 66, 0, 4)
    a.box("STONE", 0, 132, -56, 56, 4, 9)
    a.box("PLINTH", 8, 122, -36, 36, 9, 40)
    for s in (-1, 1):
        for k in range(4):
            d = 22 + 28 * k
            if s > 0 and k > 1:
                continue  # the carver only got this far
            lo, hi = sorted((s * 36, s * 37))
            a.side("GOLD", [(d - 10, 13), (d + 10, 13), (d + 10, 28), (d, 37), (d - 10, 28)], lo, hi)
            lo, hi = sorted((s * 37, s * 37.8))
            a.side("RED", [(d - 7.5, 15), (d + 7.5, 15), (d + 7.5, 27), (d, 33.5), (d - 7.5, 27)], lo, hi)
    flat(a, "GOLD", rect(-28, 28, 13, 36), 122, 123)
    flat(a, "RED", rect(-25, 25, 15.5, 33.5), 123, 123.8)
    bell_sign(a, 123.8, 0, 18, .62)
    a.loft("STONE", (4, 126, -40, 40), (7, 123, -37, 37), 40, 46)
    _sleeper(a, 16, 46, "lord", 1.28)
    for w in (-3.6, 3.6):  # the moustache came first
        a.loft("DOOR_WOOD", (30.5, 33, *sorted((w * .1, w * 1.9))), (31, 32.6, *sorted((w * .3, w * 1.5))), 59, 61.5)
    a.round("GOLD", 30, 0, 9, 50, 52, 9.6, 10)
    # A gilded roof on four posts
    for d in (14, 118):
        for w in (-50, 50):
            a.round("STONE", d, w, 6, 9, 16, 4.4)
            a.round("LIME", d, w, 3.6, 16, 104, 3.2)
            a.round("GOLD", d, w, 3.4, 104, 112, 6.4)
    for w in (-50, 50):
        a.box("LIME", 8, 124, w - 5, w + 5, 112, 120, "d")
    for d in (14, 118):
        a.box("LIME", d - 5, d + 5, -45, 45, 112, 120)
    a.loft("RED", (8, 124, -55, 55), (30, 102, -20, 20), 120, 146)
    a.loft("GOLD", (30, 102, -20, 20), (33, 99, -17, 17), 146, 149)
    little_bell(a, 66, 0, 149, .9, "GOLD")
    for w in (-34, -17, 0, 17, 34):
        flat(a, "GOLD", [(w - 8, 113), (w, 104), (w + 8, 113)], 122, 123)
    portrait(a, 0, 58, 54, "halo", "RED")
    for w in (-27, 27):
        a.model("p7_candle_tall_on", 127, w, 9)
    a.block("monument", 0, 142, -66, 66)
    # The carver's things, where he dropped them
    b = on(96, 560, S, "Carver")
    for z in (30, 62):
        b.box("PLANK", -34, 20, 0, 14, z, z + 2, "d")
    for d in (-32, 16):
        for w in (1, 11):
            b.box("BEAM", d, d + 3, w, w + 3, 0, 84)
    b.rod("BEAM", (-30, 7, 2), (16, 7, 62), 1)
    b.model("p7_ven_old_wood_bucket_01", 2, 6, 64)
    b.rod("BEAM", (-18, 5, 65), (-9, 9, 65), .8)
    b.box("IRON", -20.5, -16.5, 2, 7, 63.8, 66.8)
    for k in range(3):
        b.rod("IRON", (-6 + 3 * k, 3, 32.6), (-6 + 3 * k, 10, 32.6), .6)
    rubble(b, 22, 50, -12, 16, 10, 5, BONE)
    b.block("scaffold", -36, 22, 0, 16, 84)


def _offerings():
    """Dorota the cook brings the dead their supper, so that they won't come up for it."""
    a = on(-222, 608, S, "Offerings")
    a.box("STONE", 4, 30, -34, 34, 16, 21)
    for w in (-28, 20):
        a.box("PLINTH", 7, 27, w, w + 8, 0, 16)
    loaf(a, 13, -22, 21)
    plate(a, 20, -4, 21)
    a.loft("FUR", (17, 23, -7, 0), (18.5, 21.5, -5, -2), 21.9, 25)
    jug(a, 12, 10, 21)
    goblet(a, 20, 20, 21)
    candles(a, 11, 28, 21)
    bunch(a, 38, -14, 0)
    bunch(a, 41, 12, 0)
    a.block("table", 0, 31, -35, 35)
    cross_sign(a, 0, 0, 70, 1.5, BONE, 1.5)


def _candles():
    """A stand of candles for the dead, by the north wall."""
    a = on(214, 608, S, "Votive")
    for k, (d, z) in enumerate(((8, 44), (17, 36), (26, 28))):
        a.box("IRON", d - 3.5, d + 3.5, -32, 32, z, z + 1.5)
        for j in range(6):
            if (j + k * 2) % 5 == 3:
                continue
            a.model(("p7_candle_med_on", "p7_candle_tall_on")[(j + k) % 2], d, -27 + 10.8 * j, z + 1.5, 50 * j, (.8, 1, .9)[(j * 2 + k) % 3])
    for w in (-30, 30):
        a.rod("IRON", (4, w, 0), (8, w, 45), 1)
        a.rod("IRON", (30, w, 0), (26, w, 29), 1)
        a.rod("IRON", (8, w, 45), (26, w, 29), .9)
    LAMPS.append(("Votive candles", *a.spot(20, 0), FLOOR + 62))
    a.block("stand", 0, 34, -34, 34)
    bench(a, 52, 64, -24, 24, 8)
    # A painted skeleton over the foot of the stairs points the way in
    b = on(432, 608, S, "Way in")
    flat(b, BONE, rect(-44, 44, 34, 118), 0, .6)
    flat(b, "RED", rect(-41, 41, 37, 115), .6, 1.2)
    _dancer(b, 0, 40, 1.2, None, hands=((-30, 64), (16, 104)), k=1.1)
    flat(b, "GOLD", [(-35, 62), (-27, 57), (-27, 67)], 1.8, 2.4)


def _ossuary():
    """A wall of bones, west of the way to the Bone Tunnel, and a heap of them in the corner."""
    a = on(-630, 608, S, "Bone wall")
    rng = random.Random(1348)
    a.box("FUR", 0, 15, -104, 100, 0, 52)
    a.box("STONE", 0, 22, -104, 100, 50, 53)
    a.box("PLINTH", 0, 22, 96, 102, 0, 50)
    w = -101
    while w < 93:  # the ends of leg bones, stacked like firewood
        for low in (2, 27):
            for k in range(3):
                a.rod(BONE, (14, w + (k % 2) * 2.6, low + 2 + 4.6 * k), (round(rng.uniform(17, 20), 1), w + (k % 2) * 2.6, low + 2 + 4.6 * k), 2)
        w += 6.4
    for z in (16, 41):
        for k in range(19):
            a.model(SKULL, 16, -95 + 10.2 * k, z, round(rng.uniform(-14, 14)), round(rng.uniform(.92, 1.04), 2))
    for k, w in enumerate((-80, -58, -50, -6, 24, 32, 70)):
        a.model(SKULL, 11, w, 53, round(rng.uniform(-30, 30)))
    candles(a, 12, 48, 53)
    a.block("wall", 0, 24, -106, 102, 60)
    b = on(-736, 480, E, "Bone heap")
    b.loft("FUR", (0, 46, -52, 46), (0, 16, -22, 18), 0, 30)
    for d, n, z in ((44, 7, 0), (34, 6, 8), (24, 5, 17), (13, 3, 28)):
        for k in range(n):
            w = (k - (n - 1) / 2) * 12.4 - 3 + rng.uniform(-2, 2)
            b.model(SKULL, d, w, z + rng.uniform(0, 2), round(rng.uniform(-50, 50)), round(rng.uniform(.9, 1.06), 2))
    for d, w, z, turn in ((50, -30, 2, 20), (52, 8, 2, 70), (40, 34, 6, 30), (29, -28, 16, 80), (18, 20, 25, 10), (54, 30, 2, -40), (30, 10, 17, 50)):
        bone(b, rng.choice((LEG, ARM, SHIN)), d, w, z, turn)
    b.block("heap", 0, 46, -52, 46)


# --- The east side -----------------------------------------------------------------------------

def _dancer(a, w, z, d, who, hands, k=1.0):
    """One figure from the Dance of the Dead. who is None for a skeleton. hands are (w, height above z's zero) for each side."""
    put = lambda stuff, layer, *shape: flat(a, stuff, [(w + p * k, z + q * k) for p, q in shape], d + layer * .6, d + .6 + layer * .6)
    box = lambda p1, p2, q1, q2: ((p1, q1), (p2, q1), (p2, q2), (p1, q2))
    circle = lambda p, q, r, n=8: [(p + r * cos(2 * pi * (j + .5) / n), q + r * sin(2 * pi * (j + .5) / n)) for j in range(n)]

    def limb(stuff, p, q, thick, layer=0):
        (x1, y1), (x2, y2) = p, q
        long = sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)
        u, v = (y1 - y2) / long * thick, (x2 - x1) / long * thick
        flat(a, stuff, [(x1 + u, y1 + v), (x2 + u, y2 + v), (x2 - u, y2 - v), (x1 - u, y1 - v)], d + layer * .6, d + .6 + layer * .6)

    at_ = lambda p, q: (w + p * k, z + q * k)
    for s, hand in zip((-1, 1), hands):
        elbow = ((w + s * 5 * k + hand[0]) / 2, (z + 46 * k + hand[1]) / 2 - 3 * k)
        for p, q in ((at_(s * 5, 46), elbow), (elbow, hand)):
            limb(BONE if who is None else who[0], p, q, (.8 if who is None else 1.7) * k)
    if who is None:
        put(BONE, 1, *circle(0, 57, 5))
        put(BONE, 1, *box(-2.6, 2.6, 49.6, 53))
        for s in (-1, 1):
            put("SOOT", 2, *circle(s * 2, 57.5, 1.4, 6))
        put("SOOT", 2, *box(-2, 2, 51, 51.8))
        put(BONE, 0, *box(-.9, .9, 26, 50))
        for q, half in ((45, 6), (41, 6), (37, 5), (33.4, 3.8)):
            put(BONE, 1, (-half, q), (half, q), (half - 1, q + 1.9), (1 - half, q + 1.9))
        put(BONE, 1, (-5, 27), (-3, 22), (3, 22), (5, 27))
        for s, knee, foot in ((-1, (-7, 13), (-3, 0)), (1, (4, 12), (7, 0))):  # one knee up: it's dancing
            limb(BONE, at_(s * 3, 23), at_(*knee), 1 * k)
            limb(BONE, at_(*knee), at_(*foot), .9 * k)
            limb(BONE, at_(*foot), at_(foot[0] + s * 4, foot[1] + .6), .8 * k)
        return
    gown, trim, hat = who
    put(gown, 0, (-9, 0), (9, 0), (4, 30), (6, 48), (-6, 48), (-4, 30))
    put(trim, 1, (-8.6, 2), (8.6, 2), (8.1, 5), (-8.1, 5))
    put(trim, 1, (-4.4, 28), (4.4, 28), (4.4, 30.4), (-4.4, 30.4))
    put("RIDGE", 1, *circle(0, 54, 4.6))
    for s in (-1, 1):
        put("SOOT", 2, *box(s * 1.8 - .6, s * 1.8 + .6, 54.4, 55.6))
    if hat == "crown":
        for p in (-3, 0, 3):
            put("GOLD", 2, (p - 1.7, 57.5), (p + 1.7, 57.5), (p, 63.5))
        put("DOOR_WOOD", 2, (-4, 50.6), (4, 50.6), (1.6, 52.4), (-1.6, 52.4))
    elif hat == "veil":
        put("LINEN", 2, (-5.4, 56.5), (5.4, 56.5), (0, 66))
    elif hat == "hood":
        put(gown, 2, (-5.6, 56), (5.6, 56), (1, 63.5), (-1, 63.5))
    else:
        put("LINEN", 2, (-4, 57), (4, 57), (5.6, 63), (-5.6, 63))


def _dance():
    """The Dance of the Dead, painted on the wall of the stairs: everybody goes, whatever they paid for their tomb."""
    a = on(432, 128, S, "Dance")
    flat(a, BONE, rect(-101, 101, 30, 116), 0, .6)
    flat(a, "RED", rect(-97, 97, 34, 112), .6, 1.2)
    flat(a, "DIRT", rect(-97, 97, 34, 40), 1.2, 1.8)
    people = (None, ("GREEN", "GOLD", "crown"), None, ("LINEN", "RED", "veil"), None, ("DOOR_WOOD", "LINEN", "hood"), None, ("PLASTER", "FUR", "cap"))
    step = 24
    for k, who in enumerate(people):
        w = -84 + step * k
        ups = [(w + s * step / 2, 40 + 33 + 5 * ((k + (s > 0)) % 2)) for s in (-1, 1)]
        if k == len(people) - 1:
            ups[1] = (w + 9, 56)
        _dancer(a, w, 40, 1.8, who, ups)
    for w in (-60, 60):
        a.model("p7_candle_med_on", 6, w, 0, w)
        a.model("p7_candle_tall_on", 9, w + 6, 0)


def _niches():
    """Shelves for the dead who weren't lords, along the east wall behind the stairs."""
    k = 0
    for y, n in ((170, 1), (372, 3)):
        a = on(736, y, W, "Niches")
        for j in range(n):
            w = 88 * j
            for side in (w - 44,) + ((w + 40,) if j == n - 1 else ()):
                a.box("STONE", 0, 30, side, side + 4, 0, 146)
            a.box("CRYPT", 0, 1, w - 40, w + 44 - (4 if j == n - 1 else 0), 0, 140)
            for z in (2, 48, 94):
                a.box("PLINTH", 0, 29, w - 40, w + (40 if j == n - 1 else 44), z, z + 4)
                for s in (-1, 1):
                    flat(a, "STONE", [(w + s * 40, z + 44), (w + s * 40, z + 30), (w + s * 30, z + 44)], 25, 29.4)
                what = "swsbsewwsesb"[k]
                k += 1
                if what in "sw":
                    shroud(a, 14, *((w - 36, w + 36) if what == "s" else (w - 30, w + 34)), z + 4)
                elif what == "b":  # only bones are left of this one
                    a.model(SKULL, 14, w - 28, z + 4, 30)
                    for m, (b, p) in enumerate(((ARM, -14), (ARM, -10), (LEG, 6), (LEG, 8), (SHIN, 26), (SHIN, 27))):
                        bone(a, b, 10 + 7 * (m % 2), w + p, z + 6, (8, -6, 4, -5, 2, 7)[m])
                else:  # and this one got up
                    a.loft("LINEN", (6, 24, w - 24, w + 2), (10, 20, w - 18, w - 4), z + 4, z + 7)
                    a.box("LINEN", 29.1, 30, w - 16, w - 4, z - 14, z + 4.5)
                    a.loft("LINEN", (22, 30, w - 17, w - 3), (24, 29.5, w - 15, w - 5), z + 4, z + 6)
        a.box("PLINTH", 0, 32, -45, 88 * (n - 1) + 45, 138, 146)
        a.loft("STONE", (0, 32, -45, 88 * (n - 1) + 45), (0, 12, -45, 88 * (n - 1) + 45), 146, 156)
        a.block("shelves", 0, 31, -45, 88 * (n - 1) + 45, 146)
    tall_candle(on(736, 300, W, "Niches"), 16, 0, 40)


def _coffins():
    """The gravedigger's corner. Business has been good."""
    a = on(736, -366, W, "Coffins")
    coffin(a, 16, 0, 0)
    coffin(a, 45, 2, 0, flip=-1)
    coffin(a, 30, -1, 20)
    a.block("stack", 0, 60, -40, 42)
    # One stands against the wall, open
    b = on(736, -286, W, "Coffins")
    PARTS.append(("up", "DOOR_WOOD", (b.x, b.y, b.tx, b.ty), [(-9, FLOOR), (9, FLOOR), (13, FLOOR + 62), (11, FLOOR + 77), (-11, FLOOR + 77), (-13, FLOOR + 62)], 0, 15))
    PARTS.append(("up", "SOOT", (b.x, b.y, b.tx, b.ty), [(-7, FLOOR + 2), (7, FLOOR + 2), (11, FLOOR + 62), (9.4, FLOOR + 75), (-9.4, FLOOR + 75), (-11, FLOOR + 62)], 15, 15.6))
    b.box("LINEN", 15.6, 16.2, -6, 6, 58, 70)
    PARTS.append(("up", "PLANK", (b.x, b.y, b.tx, b.ty), [(19, FLOOR), (33, FLOOR), (38, FLOOR + 60), (35, FLOOR + 76), (19, FLOOR + 76), (14, FLOOR + 60)], 0, 2.4))
    cross_sign(b, 2.4, 26, 36, .9, "DOOR_WOOD", .8)
    b.block("open one", 0, 17, -14, 38, 77)
    # The next one, on his bench
    c = on(736, -104, W, "Coffins")
    table(c, 6, 40, -42, 42, 24)
    coffin(c, 23, 0, 24, lid=False)
    c.loft("RIDGE", (16, 30, -30, 24), (18, 28, -26, 20), 37.4, 39)
    c.box("PLANK", 2, 4, 48, 56, 0, 92)
    c.box("PLANK", 2, 4, 58, 66, 0, 84)
    c.box("IRON", 36, 36.6, 8, 30, 24.2, 30)  # his saw
    c.box("BEAM", 35.4, 37.2, 30, 36, 24, 31)
    for d, w, s in ((48, -24, 5), (54, 4, 7), (46, 22, 5), (60, -8, 4), (50, 34, 6)):
        e = turned(c, d, w, 7 * d)
        e.box("RIDGE", -s, s, -s * .7, s * .8, 0, .6)
    c.block("bench", 0, 42, -44, 68)
    # And the one it's for
    e = on(736, 24, W, "Bier")
    for w in (-34, 28):
        e.box("BEAM", 6, 34, w, w + 5, 0, 20)
    e.box("PLANK", 4, 36, -42, 42, 20, 23)
    e.box("GREEN", 3.2, 36.8, -28, 28, 22.9, 23.6)
    e.box("GREEN", 36.2, 36.9, -28, 28, 8, 23)
    shroud(e, 20, -37, 35, 23.6)
    for w in (-34, -31.5):
        e.round("SILVER", 20 + (w + 33) * 1.2, w + 1, 1.2, 32, 32.8, 1.2, 6)  # coins on the eyes, for the toll
    e.block("bier", 0, 38, -43, 43)
    for w in (-56, 56):
        tall_candle(e, 20, w, 44)


def _digger():
    """His tools, by the south wall."""
    a = on(428, -480, N, "Digger")
    spade(a, -44)
    spade(a, -28, 13)
    spade(a, -6, 12, blade=False)
    a.model("p7_ven_old_wood_bucket_01", 14, 14, 0, 20)
    a.model("p7_stool_round_wood", 20, 38, 0)
    jug(a, 20, 40, 17)
    a.model("p7_rope_coiled_hanging", 4, 58, 58, 0, .8)
    a.block("tools", 0, 26, -52, 48)
    # Fresh earth, and what he found in it
    b = on(694, -480, N, "Earth")
    b.loft("DIRT", (0, 46, -40, 42), (0, 14, -14, 42), 0, 26)
    b.loft("DIRT", (8, 54, -48, -6), (16, 36, -38, -22), 0, 11)
    b.model(SKULL, 40, 10, 6, (-20, 10, 0))
    b.model(SKULL, 50, -24, 3, (0, 50, 30))
    for d, w, z, turn in ((36, -18, 10, 30), (46, 24, 5, 75), (26, 8, 18, 15)):
        bone(b, (LEG, ARM, SHIN)[d % 3], d, w, z, turn)
    a = turned(b, 34, 22, 0)
    a.rod("BEAM", (0, 0, 8), (-6, 4, 58), .9)  # a spade stuck in the top
    a.rod("BEAM", (-6, 0, 58), (-6, 8, 58), .9)
    b.block("earth", 0, 46, -42, 42)
    # Two people who paid for a plaque instead of a tomb
    for x, sign in ((-452, "cross"), (-378, "bell"), (-648, "bell")):
        t = on(x, -480, N, "Plaque")
        flat(t, "PLINTH", [(-22, 48), (22, 48), (22, 104), (0, 120), (-22, 104)], 0, 2.5)
        flat(t, "LIME", [(-18, 52), (18, 52), (18, 102), (0, 114), (-18, 102)], 2.5, 3.5)
        (cross_sign if sign == "cross" else bell_sign)(t, 3.5, 0, 78 if sign == "cross" else 80, 1, "CRYPT")
        for k in range(4):
            flat(t, "CRYPT", rect(-13, 13 - 5 * (k == 3), 72 - 5 * k, 73.4 - 5 * k), 3.5, 4)
    t = on(-415, -480, N, "Plaque")
    t.box("STONE", 2, 20, -44, 44, 14, 18)
    for w in (-38, 28):
        t.box("PLINTH", 4, 18, w, w + 10, 0, 14)
    bunch(t, 12, -24, 18)
    candles(t, 11, 20, 18)
    t.block("seat", 0, 21, -45, 45)


def _lights():
    wheel(on(-520, -80, N, "Lords' aisle"), 0, 0, 120, 26)
    wheel(on(540, -130, N, "Coffin corner"), 0, 0, 120, 24)
    wheel(on(-470, 420, N, "Bone corner"), 0, 0, 120, 22)


def make():
    if made:
        return  # tools/scene.py loads tools/layout.py a second time
    made.append(True)
    for part in (_vault, _floor, _bone_wheel, _furnace, _sorting, _lords, _monument, _offerings, _candles, _ossuary, _dance, _niches, _coffins, _digger, _lights):
        part()
