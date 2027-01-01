"""What's in the Great Chapel Hall: half chapel, half feast hall, and the rooms in the towers around it.

The nave keeps its open lanes: the benches stand in the middle, so there's a loop around them. Everything else stands against
a wall. The story is in here too. The lord wanted a bell so loud the next valley would hear it, and when the silver ran out,
grave goods went into the melt: there's a clay mould and a heap of silver in the south-east tower, and a robbed tomb by the
Crypt stairs.

Like tools/village.py, which it shares its lists and furniture with, this knows nothing about textures. tools/layout.py calls
make() once. Every piece hangs on a ruler (At): d is out from a wall, w is along it, and heights are from the floor.
"""
import random
from math import cos, radians, sin

import castle as C
from village import FIRES, LAMPS, MODELS, PARTS, TORCHES, WALLS, At, bench, candles, chair, chest, keg_rack, r2, shelf, table

FLOOR = 64
N, S, E, W = (0, 1), (0, -1), (1, 0), (-1, 0)
ALTAR = (-112, 384, 112, 464)   # the same block as "High Chapel Altar" in tools/layout.py
TAG = "Hall"


def at(x, y, out, tag=TAG, floor=FLOOR):
    return At(x, y, out, floor, tag)


# --- Small things -----------------------------------------------------------------------------

def goblet(a, d, w, z, stuff="BRASS"):
    a.round(stuff, d, w, 2.3, z, z + .9, 1.6, 6)
    a.round(stuff, d, w, .7, z + .9, z + 4, .9, 6)
    a.round(stuff, d, w, 1.5, z + 4, z + 8, 2.7, 6)


def plate(a, d, w, z, stuff="SILVER"):
    a.round(stuff, d, w, 4.6, z, z + .9, 6)


def jug(a, d, w, z):
    a.round("RIDGE", d, w, 3.4, z, z + 6, 4.7)
    a.round("RIDGE", d, w, 4.7, z + 6, z + 12, 2.3)
    a.rod("RIDGE", (d, w + 4.4, z + 5), (d, w + 2.4, z + 11), .7)


def loaf(a, d, w, z):
    a.loft("RIDGE", (d - 4, d + 4, w - 6, w + 6), (d - 2.5, d + 2.5, w - 4, w + 4), z, z + 4.5)


def little_bell(a, d, w, z, size, stuff="BRASS"):
    for (r1, z1), (r2_, z2) in zip(((10, 0), (8.2, 2.5), (6.6, 8), (5.4, 14)), ((8.2, 2.5), (6.6, 8), (5.4, 14), (2.6, 17.5))):
        a.round(stuff, d, w, r1 * size, z + z1 * size, z + z2 * size, r2_ * size, 10)
    a.rod("IRON", (d, w, z + 17 * size), (d, w, z + 21 * size), 1.1 * size)


def bell_sign(a, d, w, z, size=1.0, stuff="GOLD", thick=.7):
    """A flat bell, the sign of Zvonov, on something that hangs on a wall. z is its bottom."""
    for shape in ([(-10, 0), (10, 0), (8, 3), (-8, 3)], [(-8, 3), (8, 3), (5.6, 14), (-5.6, 14)], [(-5.6, 14), (5.6, 14), (3, 18), (-3, 18)],
                  [(-2, -3.4), (2, -3.4), (2, 0), (-2, 0)], [(-1.4, 18), (1.4, 18), (1.4, 21), (-1.4, 21)]):
        a.front(stuff, [(w + p * size, z + q * size) for p, q in shape], d, d + thick)


def cross_sign(a, d, w, z, size=1.0, stuff="GOLD", thick=.7):
    a.front(stuff, [(w - 2 * size, z), (w + 2 * size, z), (w + 2 * size, z + 22 * size), (w - 2 * size, z + 22 * size)], d, d + thick)
    for s in (-1, 1):
        lo, hi = sorted((w + s * 2 * size, w + s * 8 * size))
        a.front(stuff, [(lo, z + 12.5 * size), (hi, z + 12.5 * size), (hi, z + 16.5 * size), (lo, z + 16.5 * size)], d, d + thick)


def shield(a, d, w, z, field, sign):
    """A wooden shield on a wall. z is its point."""
    shape = [(0, 0), (8, 7), (13, 17), (13, 37), (-13, 37), (-13, 17), (-8, 7)]
    for stuff, k, d1, d2 in (("DOOR_WOOD", 1, d, d + 1.6), (field, .86, d + 1.6, d + 2.2)):
        a.front(stuff, [(w + p * k, z + 20 + (q - 20) * k) for p, q in shape], d1, d2)
    if sign == "bell":
        bell_sign(a, d + 2.2, w, z + 14, .72)
    elif sign == "cross":
        cross_sign(a, d + 2.2, w, z + 9, 1.05, "LINEN")
    else:  # a slanting band
        a.front("LINEN", [(w - 11, z + 29), (w - 11, z + 23), (w + 10, z + 13), (w + 11, z + 19)], d + 2.2, d + 2.8)


def banner(a, d, w, low, high, field, sign, half=21):
    """A long banner with a split end, hanging from a pole."""
    a.rod("BEAM", (d + 2, w - half - 5, high + 1), (d + 2, w + half + 5, high + 1), 1.5)
    split = low + half * .9
    a.front(field, [(w - half, split), (w + half, split), (w + half, high), (w - half, high)], d + 1.6, d + 2.4)
    a.front(field, [(w - half, low), (w, split), (w - half, split)], d + 1.6, d + 2.4)
    a.front(field, [(w + half, low), (w + half, split), (w, split)], d + 1.6, d + 2.4)
    for s in (-1, 1):
        lo, hi = sorted((w + s * (half - 3.5), w + s * (half - 1)))
        a.front("LINEN", [(lo, split), (hi, split), (hi, high), (lo, high)], d + 2.4, d + 3)
    a.front("LINEN", [(w - half + 1, high - 9), (w + half - 1, high - 9), (w + half - 1, high - 6.5), (w - half + 1, high - 6.5)], d + 3, d + 3.6)
    middle = (split + high - 9) / 2
    if sign == "bell":
        bell_sign(a, d + 2.4, w, middle - 12, 1.25)
    else:
        cross_sign(a, d + 2.4, w, middle - 16, 1.45, "LINEN")


def tall_candle(a, d, w, high=46):
    """An iron candlestick that stands on the floor."""
    for k in range(3):
        t = radians(90 + 120 * k)
        a.rod("IRON", (d + cos(t) * 8, w + sin(t) * 8, .8), (d, w, 9), .9)
    a.rod("IRON", (d, w, 7), (d, w, high), 1)
    a.round("IRON", d, w, 2.5, high, high + 1.6, 5.5)
    a.model("p7_candle_tall_on", d, w, high + 1.6)
    a.block("candlestick", d - 8, d + 8, w - 8, w + 8)


def pegs(a, w1, w2, cloaks, high=68):
    """A board with pegs on the wall, and cloaks on some of them."""
    a.box("DOOR_WOOD", 0, 2, w1, w2, high - 3, high + 4)
    for k, cloak in enumerate(cloaks):
        w = w1 + (w2 - w1) * (k + .5) / len(cloaks)
        a.rod("BEAM", (1.5, w, high), (7, w, high + 2.5), 1)
        if cloak:
            a.loft(cloak, (2.2, 9, w - 8, w + 8), (2.2, 5, w - 3.5, w + 3.5), 24, high)


def spears(a, w1, w2, n):
    """Spears and a halberd leaning in a rack."""
    for z in (12, 56):
        a.box("BEAM", 2, 10, w1, w2, z, z + 4)
    for w in (w1, w2 - 4):
        a.box("BEAM", 2, 6, w, w + 4, 0, 62)
    for k in range(n):
        w = w1 + 8 + (w2 - w1 - 16) * k / (n - 1)
        a.rod("LOG", (12.5, w, .5), (5, w, 90), .9)
        a.round("IRON", 5, w, 1.8, 89, 101, .2, 4)
        if k % 3 == 1:
            a.side("IRON", [(5.5, 76), (14, 73), (15, 86), (5.5, 84)], w - .5, w + .5)
    a.block("spears", 0, 15, w1, w2, 84)


def pew(a, w1, w2, fallen=False):
    """A church bench with a back. Its back is at d 0, and people on it look out along d. One lies on its back."""
    turn = (lambda d, z: (-z, d + 2)) if fallen else (lambda d, z: (d, z))
    piece = lambda stuff, d1, d2, z1, z2, lo, hi: a.side(stuff, [turn(d1, z1), turn(d2, z1), turn(d2, z2), turn(d1, z2)], lo, hi)
    for w in (w1, w2 - 3):
        piece("DOOR_WOOD", 0, 17, 0, 20, w, w + 3)
        a.side("DOOR_WOOD", [turn(*p) for p in ((0, 20), (5, 20), (3, 41), (0, 41))], w, w + 3)
        a.side("DOOR_WOOD", [turn(*p) for p in ((1.5, 40.5), (4.5, 45), (1.5, 50), (-1.5, 45))], w, w + 3)
    piece("PLANK", 3, 18, 16, 18.5, w1 + 3, w2 - 3)
    piece("DOOR_WOOD", 9, 11, 6, 10, w1 + 3, w2 - 3)
    for z in (23, 32):
        piece("PLANK", .4, 2, z, z + 6.5, w1 + 3, w2 - 3)
    if fallen:
        a.block("fallen bench", -50, 2, w1, w2, 30)
    else:
        a.block("bench", 0, 18, w1, w2)


def crown(x, y, z, r, tag):
    """A great iron-bound wheel of candles on chains, high up in the nave."""
    a = at(x, y, N, tag)
    for k in range(12):
        t, u = radians(30 * k), radians(30 * (k + 1))
        quad = lambda r1, r2_: [r2((x + cos(t) * r1, y + sin(t) * r1)), r2((x + cos(t) * r2_, y + sin(t) * r2_)), r2((x + cos(u) * r2_, y + sin(u) * r2_)), r2((x + cos(u) * r1, y + sin(u) * r1))]
        PARTS.append(("prism", "BEAM", quad(r - 5, r), z, z + 6, (1, 0)))
        PARTS.append(("prism", "IRON", quad(r, r + .7), z + 1.8, z + 4.2, (1, 0)))
    for k in range(4):
        t = radians(45 + 90 * k)
        px, py = r2((x + cos(t) * (r - 2.5), y + sin(t) * (r - 2.5)))
        PARTS.append(("rod", "BEAM", (x, y, z + 3), (px, py, z + 3), 1.8))
        PARTS.append(("rod", "IRON", (px, py, z + 6), (x, y, z + 62), .6))
    for k in range(8):
        t = radians(22.5 + 45 * k)
        px, py = cos(t) * (r - 2.5), sin(t) * (r - 2.5)
        a.round("IRON", py, px, 1.8, z - FLOOR + 6, z - FLOOR + 7.2, 3.6, 6)
        a.model("p7_candle_tall_on" if k % 2 else "p7_candle_med_on", py, px, z - FLOOR + 7.2, 45 * k)
    a.round("BRASS", 0, 0, 2, z - FLOOR - 7, z - FLOOR - 1, 5)
    a.round("BRASS", 0, 0, 5, z - FLOOR - 1, z - FLOOR + 6, 3)
    PARTS.append(("rod", "IRON", (x, y, z + 60), (x, y, 428), .9))  # all the way up to the beams over the gallery
    LAMPS.append((f"{tag} candles", x, y, z - 14))


# --- The nave ---------------------------------------------------------------------------------

def _carpet():
    strip = lambda stuff, x1, x2: PARTS.append(("prism", stuff, C.rect(x1, -462, x2, 374), FLOOR, FLOOR + 1.3, (0, 1)))
    for stuff, x1, x2 in (("RED", -50, -45), ("LINEN", -45, -41), ("RED", -41, 41), ("LINEN", 41, 45), ("RED", 45, 50)):
        strip(stuff, x1, x2)
    for y in range(-408, 373, 104):
        PARTS.append(("prism", "LINEN", [(0, y - 26), (17, y), (0, y + 26), (-17, y)], FLOOR + 1.3, FLOOR + 1.9, (0, 1)))
        PARTS.append(("prism", "GREEN", [(0, y - 17), (11, y), (0, y + 17), (-11, y)], FLOOR + 1.9, FLOOR + 2.5, (0, 1)))


def _benches():
    for k, y in enumerate((-200, -132, -64, 4)):
        for s in (-1, 1):
            if (k, s) == (1, 1):  # somebody left in a hurry. It lies against the bench behind, so there's still room to pass
                pew(at(124, y + 55, (sin(radians(-9)), cos(radians(-9)))), -52, 52, True)
            else:
                pew(at(s * 120, y, N), -52, 52)


def lectern(b):
    b.round("PLINTH", 0, 0, 10, 0, 5, 8)
    b.box("DOOR_WOOD", -3, 3, -3, 3, 5, 40)
    b.side("DOOR_WOOD", [(-9, 38), (10, 46), (10, 48.4), (-9, 40.4)], -12, 12)
    b.box("DOOR_WOOD", -10, -8.4, -12, 12, 38, 43)
    b.model("p7_book_vintage_open_01", 0, 0, 44.6, (-22, 0, 0), .95)
    b.block("stand", -10, 10, -12, 12, 50)


def _altar():
    x1, y1, x2, y2 = ALTAR
    a = at(0, y1, S)  # d is towards the nave from the altar's front, so most of this is at d below 0
    deep = y2 - y1
    a.loft("PLINTH", (-deep - 7, 7, x1 - 7, x2 + 7), (-deep - 3, 3, x1 - 3, x2 + 3), 0, 9)
    a.box("PLINTH", -deep - 4, 4, x1 - 4, x2 + 4, 48, 54.5)
    for w in (-104, 104):  # a little column at each corner
        a.round("PLINTH", .5, w, 4, 9, 48, 4)
    a.box("RED", .2, 1.2, -92, 92, 11, 48)
    for k in range(9):
        w = -84 + 21 * k
        a.front("GOLD", [(w - 5, 20), (w, 15), (w + 5, 20), (w, 25)], 1.2, 1.8)
    bell_sign(a, 1.2, 0, 28, .62)
    for s in (-1, 1):
        cross_sign(a, 1.2, s * 52, 27, .62)
    a.box("LINEN", -46, 4.4, -66, 66, 54.5, 55.3)
    a.box("LINEN", 4, 5, -66, 66, 47, 55.3)
    for k in range(6):
        w = -55 + 22 * k
        a.front("LINEN", [(w - 9, 47), (w, 42.5), (w + 9, 47)], 4, 5)
    top = 55.3
    for s in (-1, 1):
        for w, high in ((54, 15), (82, 11)):
            z = top if w < 66 else 54.5
            a.round("BRASS", -14, s * w, 4.5, z, z + 2, 2)
            a.round("BRASS", -14, s * w, 1.3, z + 2, z + high, 1.3, 6)
            a.round("BRASS", -14, s * w, 1.5, z + high, z + high + 2, 4)
            a.model("p7_candle_tall_on", -14, s * w, z + high + 2, 50 * w)
    a.model("p7_book_vintage_open_01", -12, 22, top, 180)
    goblet(a, -12, -14, top)
    # A little casket shaped like a house, for a holy bone
    a.box("BRASS", -26, -14, -42, -24, top, top + 8)
    a.side("RED", [(-27, top + 8), (-13, top + 8), (-20, top + 15)], -43, -23)
    # A cross in the middle
    a.round("BRASS", -24, 0, 5, top, top + 3, 2)
    a.box("BRASS", -25, -23, -1.2, 1.2, top + 3, top + 31)
    a.box("BRASS", -25, -23, -8, 8, top + 20, top + 22.6)

    # The altarpiece: a painted panel with two wings, and the bell in the middle of it
    back = -deep + 14
    a.box("DOOR_WOOD", back - 11, back + 4, -76, 76, 54.5, 66)
    for w in (-54, -27, 0, 27, 54):
        a.front("GOLD", [(w - 9, 57), (w + 9, 57), (w + 9, 63.5), (w - 9, 63.5)], back + 4, back + 4.6)
    gable = lambda half, z1, z2, tip: [(-half, z1), (half, z1), (half, z2), (0, tip), (-half, z2)]
    a.front("DOOR_WOOD", gable(36, 66, 128, 154), back - 8, back)
    a.front("GOLD", gable(32, 70, 126.5, 149), back, back + .7)
    a.front("RED", gable(28.5, 73.5, 125, 145), back + .7, back + 1.4)
    bell_sign(a, back + 1.4, 0, 87, 1.9, thick=1.2)
    for s in (-1, 1):  # rays of sound
        for k in range(3):
            t = radians(-12 + 26 * k)
            p, q = (s * 20 * cos(t), 104 + 20 * sin(t)), (s * 25.5 * cos(t), 104 + 25.5 * sin(t))
            a.rod("GOLD", (back + 1.9, *p), (back + 1.9, *q), .6)
        wing = At(*a.spot(back - 4, s * 37), (a.nx * cos(radians(24)) - a.tx * s * sin(radians(24)), a.ny * cos(radians(24)) - a.ty * s * sin(radians(24))), FLOOR, TAG)
        side = lambda w1, w2, z1, z2, z3: [(s * w1, z1), (s * w2, z1), (s * w2, z3), (s * w1, z2)][::s]
        wing.front("DOOR_WOOD", side(0, 36, 66, 128, 112), -3, 0)
        wing.front("GOLD", side(3, 33, 69.5, 123.5, 110), 0, .7)
        wing.front("GREEN", side(5.5, 30.5, 72, 120, 108.5), .7, 1.3)
        w = s * 18  # a mourner with a halo
        wing.front("GOLD", [(w + 6.5 * cos(radians(45 * k + 22.5)), 102 + 6.5 * sin(radians(45 * k + 22.5))) for k in range(8)], 1.3, 1.8)
        wing.front(("RED", "LINEN")[s > 0], [(w - 9, 74), (w + 9, 74), (w + 4, 97), (w - 4, 97)], 1.3, 2.4)
        wing.front("RIDGE", [(w + 3.2 * cos(radians(60 * k)), 101 + 3.8 * sin(radians(60 * k))) for k in range(6)], 1.8, 2.8)
    for s in (-1, 1):
        tall_candle(a, 12, s * 136)
    # A stand for the big book, beside the altar
    lectern(at(-166, 372, N, "Lectern"))


def _tomb():
    """The old lord's tomb, by the wall of the Crypt stairs. Somebody has pushed the lid aside and taken what was in it."""
    a = at(320, 322, W, "Tomb")
    a.box("STONE", 0, 46, -56, 56, 0, 6)
    a.box("PLINTH", 2, 7, -51, 51, 6, 33)
    a.box("PLINTH", 37, 42, -51, 51, 6, 33)
    for w in (-51, 46):
        a.box("PLINTH", 7, 37, w, w + 5, 6, 33)
    a.box("CRYPT", 7, 37, -46, 46, 6, 10)
    for k in range(4):
        w = -36 + 24 * k
        a.front("STONE", [(w - 8, 9), (w + 8, 9), (w + 8, 22), (w, 29), (w - 8, 22)], 42, 43)
        a.front("CRYPT", [(w - 5.5, 11), (w + 5.5, 11), (w + 5.5, 21), (w, 25.5), (w - 5.5, 21)], 43, 43.5)
    for k, (d, w, name) in enumerate(((16, -34, "p7_skulls_bones_head_02"), (26, -14, "p7_skulls_bones_arm_upper"), (17, 2, "p7_skulls_bones_leg_upper"), (29, 20, "p7_skulls_bones_leg_upper"))):
        a.model(name, d, w, 11.5, 70 * k + 20 if k == 0 else (0, 70 * k, 90))
    # The lid, with the old lord carved on it. One end of it still lies on the wall side
    t = radians(17)
    lid = At(*a.spot(13, 9), (-cos(t), -sin(t)), FLOOR, "Tomb")
    lid.box("PLINTH", -10, 32, -50, 50, 33, 37.5)
    lid.box("STONE", 3, 19, -45, -31, 37.5, 41)
    lid.round("STONE", 11, -37, 5, 41, 46, 3.6)
    lid.loft("STONE", (2, 20, -31, 8), (6, 16, -29, 6), 37.5, 45)
    lid.loft("STONE", (3.5, 18.5, 8, 40), (7.5, 14.5, 8, 37), 37.5, 43.5)
    lid.loft("STONE", (4, 18, 40, 46), (6, 16, 41, 45), 37.5, 46)
    lid.box("STONE", 9.8, 12.2, -12, 30, 45, 46.6)  # his sword
    lid.box("STONE", 6.5, 15.5, -8, -5.6, 45, 46.6)
    a.block("chest", 0, 56, -56, 56)
    tall_candle(a, 12, -70, 40)


def _water():
    """A stone basin of holy water by the south door."""
    a = at(-124, -456, N, "Basin")
    a.round("PLINTH", 0, 0, 15, 0, 6, 12)
    a.round("PLINTH", 0, 0, 6, 6, 24, 6)
    a.round("PLINTH", 0, 0, 7, 24, 34, 17)
    a.round("PLINTH", 0, 0, 17, 34, 38, 17.5)
    a.round("WATER", 0, 0, 14, 37.6, 38.3, 14)
    a.block("basin", -15, 15, -15, 15)


def _banners():
    for s in (-1, 1):
        a = at(s * 320, 0, E if s < 0 else W)  # on the gallery's stone rail, over the nave. For a wall that faces west, w is north
        for k, y in enumerate((-116, 32, 158)):
            banner(a, 0, -y if s < 0 else y, 102, 218, ("RED", "GREEN", "RED")[k], ("bell", "cross", "bell")[k])
    a = at(0, 288, S)
    for s in (-1, 1):
        banner(a, 0, s * 168, 130, 218, "RED", "bell")
    for x, y, out, field, sign in ((-352, -192, S, "RED", "bell"), (352, -192, S, "GREEN", "cross"), (-352, 224, S, "GREEN", "band"), (-352, -192, W, "GREEN", "band"), (352, -192, E, "RED", "bell"), (-352, 224, W, "RED", "bell")):
        shield(at(x, y, out), 32, 0, 72, field, sign)  # on the columns
    for k, w in enumerate((-96, -48, 48, 96)):
        shield(at(434, 608, S), 0, w, 74, ("RED", "GREEN")[k % 2], ("bell", "band", "cross", "bell")[k])


# --- The feast hall, in the north-west -----------------------------------------------------------

def fireplace(a, h=60, crest="RED"):
    """A stone fireplace with a tapering hood, against the wall behind a. h is half its width."""
    for s in (-1, 1):
        a.box("STONE", 0, 34, *sorted((s * (h - 20), s * (h - 4))), 0, 62)
        a.round("PLINTH", 34, s * (h - 12), 6, 0, 8, 5)
        a.round("PLINTH", 34, s * (h - 12), 4.4, 8, 52, 4.4)
        a.round("PLINTH", 34, s * (h - 12), 4.4, 52, 62, 8)
    a.box("CRYPT", 0, 4, 20 - h, h - 20, 0, 62)  # black with soot
    a.box("STONE", 0, 46, -h, h, 0, 5)
    a.box("PLINTH", 0, 42, -h, h, 62, 72)
    a.loft("LIME", (0, 36, 4 - h, h - 4), (0, 15, -h / 2, h / 2), 72, 166)
    a.loft("PLINTH", (0, 38, 2 - h, h - 2), (0, 36, 4 - h, h - 4), 72, 75)
    shield(a, 30, 0, 88, crest, "bell")
    for w in (-22, 22):
        a.rod("IRON", (9, w, 9), (28, w, 9), 1.2)
        a.rod("IRON", (28, w, 5), (28, w, 19), 1.2)
    for d, w, z, yaw in ((16, -9, 10.5, 12), (20, 9, 10.5, 348), (18, 1, 18, 70)):
        a.model("p7_log_wood_small_01", d, w, z, yaw + 90)
    FIRES.append((a.tag, *a.spot(18, 0), a.z + 17, a.yaw))
    for w in (14 - h, h - 14):
        a.model("p7_candle_med_on", 36, w, 72, w)
    jug(a, 36, 36 - h, 72)


def pelt(a, d, w, size=1.0):
    """A bear's skin on the floor."""
    PARTS.append(("prism", "FUR", [a.spot(d + p * size, w + q * size) for p, q in ((-33, -30), (-11, -40), (23, -26), (33, 0), (21, 30), (-15, 38), (-35, 24))], a.z, a.z + 1.6, (1, 0)))


def _fireplace():
    a = at(-736, 442, E, "Hall fireplace")
    fireplace(a)
    a.block("fire", 0, 46, -60, 76, 84)
    for k, (d, z) in enumerate(((7, 4), (17, 4), (12, 12))):  # firewood
        a.model("p7_log_wood_small_01", d, 70, z, 90 + 4 * k)
    pelt(a, 95, 0)


def throne(a, d, w=0):
    """The lord's chair: a high back with a pointed top, and arms. Its back is at d."""
    a.box("DOOR_WOOD", d + 2, d + 24, w - 15, w + 15, 15, 19)
    a.box("RED", d + 4, d + 23, w - 12, w + 12, 19, 21.5)
    a.front("DOOR_WOOD", [(w - 15, 19), (w + 15, 19), (w + 15, 68), (w, 82), (w - 15, 68)], d, d + 3)
    a.front("RED", [(w - 11, 24), (w + 11, 24), (w + 11, 54), (w - 11, 54)], d + 3, d + 3.8)
    bell_sign(a, d + 3, w, 56, .7)
    for s in (-1, 1):
        a.box("DOOR_WOOD", d, d + 24, *sorted((w + s * 15, w + s * 18)), 0, 22)
        a.box("DOOR_WOOD", d + 3, d + 24, *sorted((w + s * 15, w + s * 18.5)), 31, 34)
        a.box("DOOR_WOOD", d + 21, d + 24, *sorted((w + s * 15, w + s * 18)), 22, 31)


def _high_table():
    a = at(-434, 608, S, "High table")
    table(a, 72, 106, -112, 112)
    a.box("LINEN", 71, 107, -84, 84, 31, 31.8)
    for d in (70.4, 106.6):
        a.box("LINEN", d, d + 1, -84, 84, 20, 31.8)
    a.box("RED", 71, 107.8, -9, 9, 31.8, 32.3)
    throne(a, 38)
    for w in (-84, -46, 46, 84):
        chair(a, 54, w, -1)
    for w in (-86, -46, 0, 46, 84):  # a meal nobody finished
        plate(a, 82, w, 32 if abs(w) > 9 else 32.3, "BRASS" if w == 0 else "SILVER")
        goblet(a, 91, w + 9, 32)
    loaf(a, 92, -66, 32)
    loaf(a, 86, 27, 32)
    jug(a, 98, -24, 32)
    jug(a, 97, 66, 32)
    a.model("p7_basket_wood_round_01", 92, -101, 31, 0, .7)
    for w in (-34, 34):
        candles(a, 97, w, 32)
    a.block("table", 0, 110, -114, 114)
    castle_tapestry(a, -78, 78, 56, 150)


def woven(a, w1, w2, z1, z2, field):
    """An empty tapestry on a pole. Gives back face, which draws on it in layers from 1 up, and rect, for its corners."""
    face = lambda stuff, shape, k: a.front(stuff, shape, 1 + k * .6, 1.6 + k * .6)
    rect = lambda lo, hi, low, high: [(lo, low), (hi, low), (hi, high), (lo, high)]
    a.rod("BEAM", (2, w1 - 6, z2 + 1), (2, w2 + 6, z2 + 1), 1.7)
    face(field, rect(w1, w2, z1, z2), 0)
    for s in (w1 + 3, w2 - 7):
        face("LINEN", rect(s, s + 4, z1 + 3, z2 - 3), 1)
    for z in (z1 + 3, z2 - 7):
        face("LINEN", rect(w1 + 7, w2 - 7, z, z + 4), 1)
    return face, rect


def castle_tapestry(a, w1, w2, z1, z2):
    """The castle on its hill, with the bell over it."""
    face, rect = woven(a, w1, w2, z1, z2, "RED")
    k = (w2 - w1) / 156  # everything gets narrower along with it
    low = z1 + 9
    face("GREEN", [(w1 + 9, low), (w2 - 9, low), (w2 - 9, low + 8), (22 * k, low + 24), (-22 * k, low + 24), (w1 + 9, low + 8)], 1)
    ground = low + 22
    for w, half, high in ((0, 19, 16), (-23, 6, 27), (23, 6, 27), (0, 7, 33)):
        w, wide = w * k, half * k
        face("LINEN", rect(w - wide, w + wide, ground, ground + high), 2 if half > 7 else 3)
        if half < 8:
            face("DOOR_WOOD", [(w - wide - 1.5, ground + high), (w + wide + 1.5, ground + high), (w, ground + high + 11)], 3)
    face("DOOR_WOOD", [(-4 * k, ground), (4 * k, ground), (4 * k, ground + 7), (0, ground + 11), (-4 * k, ground + 7)], 4)
    for s in (-1, 1):
        bell_sign(a, 1.6, s * 52 * k, z2 - 42, 1.05 * k)
        for n in range(3):
            w, z = s * (18 + 11 * n) * k, z2 - 15 - (n % 2) * 7
            face("LINEN", [(w, z - 2.4), (w + 2.4, z), (w, z + 2.4), (w - 2.4, z)], 1)
        tree = s * 50 * k
        face("DOOR_WOOD", rect(tree - 1, tree + 1, low + 4, low + 15), 2)
        face("HERB", [(tree - 7 * k, low + 14), (tree + 7 * k, low + 14), (tree, low + 29)], 2)


def _sideboard():
    """A cupboard across from the fire, with the good plates on show."""
    a = at(736, 442, W, "Sideboard")
    a.box("DOOR_WOOD", 0, 24, -50, 50, 3, 38)
    a.box("PLANK", 0, 26, -52, 52, 38, 41)
    for w in (-24.5, 24.5):
        a.box("BEAM", 24, 25, w - 22, w + 22, 7, 35)
        a.box("DOOR_WOOD", 25, 25.6, w - 18, w + 18, 11, 31)
        a.round("IRON", 26, w + (15 if w < 0 else -15), 1.4, 20, 23, 1.4, 6)
    for w in (-52, 48):
        a.box("DOOR_WOOD", 0, 12, w, w + 4, 41, 92)
    for z in (64, 88):
        a.box("PLANK", 0, 12, -48, 48, z, z + 2)
    for z in (41, 66):
        for k in range(5):
            w = -36 + 18 * k
            a.front(("BRASS", "SILVER")[k % 2], [(w + 7 * cos(radians(45 * n + 22.5)), z + 7.4 + 7 * sin(radians(45 * n + 22.5))) for n in range(8)], 2.5, 3.6)
    for k, w in enumerate((-40, -28, 30, 41)):
        goblet(a, 18, w, 41, ("BRASS", "SILVER")[k % 2])
    jug(a, 17, -8, 41)
    jug(a, 16, 12, 41)
    a.model("p7_cai_basket_reed_c", 6, 0, 90, 20, .6)
    a.block("cupboard", 0, 27, -52, 52, 84)


# --- The wings and the towers --------------------------------------------------------------------

def _wings():
    for y, out in ((32, N), (368, S)):
        a = at(-816, y, out, "West wing")
        bench(a, 3, 17, -42, 42)
        a.block("bench", 0, 18, -42, 42)
        for s in (-1, 1):
            shield(a, 0, s * 30, 78, ("RED", "GREEN")[s > 0], ("bell", "cross")[s > 0])
    a = at(816, 368, S, "East wing")
    for w in (-46, 12):  # a torch hangs between them
        spears(a, w, w + 34, 3)
    a = at(816, 32, N, "East wing")
    chest(a, 3, 25, -44, -4)
    chest(a, 3, 23, 8, 42, 17)
    a.block("chests", 0, 26, -45, 43)
    for s in (-1, 1):
        shield(a, 0, s * 30, 78, ("GREEN", "RED")[s > 0], ("band", "bell")[s > 0])


def _guards():
    """Inside the two gate towers: a dice game on a barrel, spears, and a place for cloaks."""
    a = at(-349, -560, E, "Guard room")
    spears(a, -24, 24, 4)
    b = at(-147, -560, W, "Guard room")
    b.model("p7_barrel_vintage_wood", 26, 0, 0, 30)
    b.round("PLANK", 26, 0, 20, 33, 35, 20, 10)
    for d, w in ((22, 4), (26, 7)):
        b.box("LINEN", d, d + 2, w, w + 2, 35, 37)
    goblet(b, 34, -7, 35, "SILVER")
    goblet(b, 17, -8, 35, "SILVER")
    b.model("p7_candle_med_on", 27, -3, 35)
    b.block("barrel", 6, 46, -20, 20)
    b.model("p7_stool_round_wood", 30, 34, 0, 20)
    b.model("p7_stool_round_wood", 52, -24, 0, 70)
    a = at(349, -560, W, "Cloak room")
    pegs(a, -26, 26, ["GREEN", None, "RED", "LINEN"])
    b = at(147, -560, E, "Cloak room")
    chest(b, 3, 25, -24, 16)
    b.block("chest", 0, 26, -25, 24)
    b.model("p7_cai_basket_reed_b", 14, 34, 0, 40, .8)


def _study():
    """The scribe's corner, in the south-west tower."""
    a = at(-893, -512, E, "Study")
    table(a, 10, 42, -30, 30)
    chair(a, 54, 2, 1)
    a.model("p7_book_vintage_open_01", 27, 0, 31, 180)
    a.model("p7_book_vintage_02", 20, 20, 31, 15)
    a.model("p7_book_vintage_03", 20, 20, 33.5, 340)
    a.model("p7_candle_med_on", 18, -22, 31)
    a.round("SILVER", 30, 13, 1.8, 31, 34, 1.4, 6)
    a.rod("LINEN", (30.5, 13, 33), (34, 15.5, 42), .35)  # a quill
    for k, (d, w) in enumerate(((16, -8), (19, -6), (36, -20))):
        a.rod("LINEN", (d, w - 6, 32.3), (d + 2, w + 6, 32.3), 1.3)
    a.block("desk", 4, 66, -32, 32)
    b = at(-768, -637, N, "Study")
    books(b, -29, 29, 3, 15, 88)
    PARTS.append(("picture", "rug", [(*p, FLOOR + 1.9) for p in C.rect(-806, -545, -726, -495)]))
    c = at(-768, -387, S, "Study")
    chest(c, 4, 24, -26, 22)
    c.block("chest", 0, 25, -27, 23)
    shield(c, 0, 0, 78, "GREEN", "bell")


def books(a, w1, w2, d1, d2, high, seed=1388, block=True):
    """A full bookcase."""
    rng = random.Random(seed)
    for w in (w1, w2 - 3):
        a.box("DOOR_WOOD", d1, d2, w, w + 3, 0, high)
    a.box("DOOR_WOOD", d1, d1 + 1.5, w1 + 3, w2 - 3, 0, high)
    a.box("DOOR_WOOD", d1 - 1, d2 + 1, w1 - 1.5, w2 + 1.5, high, high + 3)
    for z in range(5, int(high) - 14, 20):
        a.box("PLANK", d1 + 1.5, d2, w1 + 3, w2 - 3, z, z + 2)
        w = w1 + 4
        while w < w2 - 9:
            if rng.random() < .22:
                w += rng.uniform(4, 9)
                continue
            thick, tall = rng.uniform(2.6, 5), rng.uniform(10, 15)
            a.box(rng.choice(("RED", "GREEN", "RIDGE", "DOOR_WOOD", "FUR")), d1 + 2, d2 - rng.uniform(1, 3), round(w, 1), round(w + thick, 1), z + 2, round(z + 2 + tall, 1))
            w += thick + .3
    if block:
        a.block("books", 0, d2 + 1, w1 - 1, w2 + 1, 84)


def _founder():
    """The bell founder's corner, in the south-east tower. The silver ran out halfway, and these things came from the graves."""
    a = at(893, -512, W, "Founder")
    a.box("COBBLE", 6, 74, -34, 34, 0, 9)
    for (r1, z1), (r2_, z2) in zip(((30, 9), (28, 15), (22, 30), (18, 48), (16, 54)), ((28, 15), (22, 30), (18, 48), (16, 54), (7, 62))):  # the clay mould
        a.round("RIDGE", 40, 0, r1, z1, z2, r2_, 12)
    for z, r in ((18, 27.6), (40, 20.6)):
        a.round("IRON", 40, 0, r, z, z + 3, r - .8, 12)
    a.round("CRYPT", 40, 0, 4, 62, 66, 5.5)
    a.block("mould", 4, 76, -36, 36, 70)
    # A bench with his trial bells and his drawing
    b = at(768, -637, N, "Founder")
    table(b, 6, 34, -32, 32)
    for w, size in ((-24, .9), (-6, .7), (7, .5)):
        little_bell(b, 17, w, 31, size)
    b.box("LINEN", 11, 30, 13, 29, 31, 31.6)
    b.rod("LINEN", (11, 30, 32), (30, 30, 32), 1.1)
    for w, size in ((21, .34),):
        for shape in ([(-10, 0), (10, 0), (8, 3), (-8, 3)], [(-8, 3), (8, 3), (5.6, 14), (-5.6, 14)], [(-5.6, 14), (5.6, 14), (3, 18), (-3, 18)]):
            PARTS.append(("prism", "DOOR_WOOD", [b.spot(17 + q * size * 1.6, w + p * size * 1.6) for p, q in shape], FLOOR + 31.6, FLOOR + 32.2, (1, 0)))
    b.model("p7_candle_med_on", 12, 3, 31)
    b.block("bench", 0, 36, -34, 34)
    # What's left of the silver, and crates of grave goods
    c = at(768, -387, S, "Founder")
    for d, w in ((5, -26), (15, -26), (10, -26)):
        z = 7 if d == 10 else 0
        for k in range(1 if z else 2):
            c.loft("SILVER", (d, d + 8, w + 11 * k, w + 9 + 11 * k), (d + 1.5, d + 6.5, w + 1.5 + 11 * k, w + 7.5 + 11 * k), z, z + 5)
    c.box("DOOR_WOOD", 4, 28, 0, 32, 0, 3)
    for lo, hi, w1, w2 in ((4, 6, 0, 32), (26, 28, 0, 32), (6, 26, 0, 2), (6, 26, 30, 32)):
        c.box("DOOR_WOOD", lo, hi, w1, w2, 3, 19)
    c.loft("BRASS", (6, 26, 2, 30), (12, 20, 9, 22), 13, 20)
    for d, w in ((11, 10), (18, 23), (21, 12)):
        goblet(c, d, w, 16, ("BRASS", "SILVER")[w % 2])
    plate(c, 15, 17, 20, "BRASS")
    cross = At(*c.spot(24, 27), (c.nx, c.ny), FLOOR, "Founder")
    cross.rod("BRASS", (-4, -2, 14), (4, 1, 38), 1)
    cross.rod("BRASS", (.5, -7, 29), (1.5, 6, 31), 1)
    c.block("silver", 0, 30, -28, 33)


def _pantry():
    """Food and ale for the feast, in the north-west tower."""
    a = at(-891, 640, E, "Pantry")
    keg_rack(a, 0, 32, -46, 46, 3)
    b = at(-768, 763, S, "Pantry")
    b.box("DOOR_WOOD", 5, 31, -46, -14, 0, 28)
    for z in (0, 24):
        b.box("BEAM", 31, 32, -47, -13, z, z + 4)
    b.model("p7_food_sack_short_burlap", 17, -30, 28, 40)
    b.model("p7_food_sack_tall_fabric", 16, 6, 0, 80)
    b.model("p7_food_sack_short_burlap", 17, 32, 0, 200)
    b.block("sacks", 0, 33, -47, 46)
    shelf(b, 0, -44, 44, 74)
    for k, w in enumerate((-34, -20, -4)):
        jug(b, 5, w, 76)
    loaf(b, 5, 16, 76)
    b.model("p7_cai_basket_reed_c", 6, 33, 76, 20, .6)
    TORCHES.append(("pantry", *at(-891, 640, E).spot(4, 0), FLOOR, 84))


def _vestry():
    """Robes and a small altar for the priest, in the north-east tower."""
    a = at(891, 640, W, "Vestry")
    a.box("STONE", 4, 30, -26, 26, 0, 36)
    a.box("PLINTH", 2, 32, -29, 29, 36, 40)
    a.box("LINEN", 6, 33, -14, 14, 40, 40.7)
    a.box("LINEN", 32.4, 33.2, -14, 14, 22, 40.7)
    a.box("BRASS", 12, 14, -1.3, 1.3, 40.7, 66)
    a.box("BRASS", 12, 14, -7.5, 7.5, 56, 58.6)
    for w in (-20, 20):
        candles(a, 16, w, 40)
    a.box("PLANK", 52, 64, -20, 20, 7, 10)  # somewhere to kneel
    for w in (-18, 15):
        a.box("BEAM", 53, 63, w, w + 3, 0, 7)
    a.block("altar", 0, 34, -30, 30)
    b = at(768, 763, S, "Vestry")
    pegs(b, -44, 44, ["LINEN", "RED", None, "GREEN", "LINEN"])
    chest(b, 11, 31, -24, 24, 18)
    b.block("robes", 0, 32, -45, 45)
    TORCHES.append(("vestry", *at(891, 640, W).spot(4, 0), FLOOR, 92))


def make():
    if any(name.startswith("Hall ") for name, *_ in WALLS):
        return  # tools/scene.py loads tools/layout.py a second time
    for part in (_carpet, _benches, _altar, _tomb, _water, _banners, _fireplace, _high_table, _sideboard, _wings, _guards, _study, _founder, _pantry, _vestry):
        part()
    crown(0, -98, 246, 46, "South crown")
    crown(0, 150, 246, 46, "North crown")
