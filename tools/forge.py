"""The Forge: where the great bell of Zvonov was cast.

In the middle of the yard stands the bell furnace, and beside it a real pit in the ground with what's left of the mould. The
zombies' loop goes all the way around them. Against the wall are an open smithy you can walk through, the mill with its
waterwheel, and a shed for clay and metal. Zdislava the bell founder wrote what she thought of it all on the north wall.

It works like tools/hall.py, which most of the small things come from. tools/layout.py calls make() once, and cut_yard() for
the hole in the ground. Everything here is measured from four spots: the island in the middle, and the back of each building.
"""
import random
from math import cos, hypot, pi, sin

import castle as C
from gallery import flat, hoop, ring
from hall import S, W, at, goblet, jug, little_bell, plate
from tombs import rubble, turned
from village import FIRES, PARTS, ROOMS, SKINS, TORCHES, WALLS, candles, flared_roof, r2, table
from walks import _lantern

FLOOR = 32
made = []


def on(x, y, out, tag):
    long = hypot(*out)
    return at(x, y, (round(out[0] / long, 5), round(out[1] / long, 5)), tag, FLOOR)


# d is out from the wall, or from the middle of the island towards the path. w is along it
ISLAND = on(-1155, -927, (.651, .759), "Foundry")
SMITHY = on(-1731, -792.5, (.8287, .5596), "Smithy")
MILL = on(-1413, -1147.5, (.651, .759), "Mill")
SHED = on(-1121.2, -1359.2, (.4427, .8967), "Clay shed")
PIT, FURNACE = 68, -78          # where they are on the island
HOLE, DEEP = 50, 64             # how wide from the middle, and how deep, the pit is
DOUBLE_TAP = MILL.spot(36, -226)  # beside the waterwheel, with its back to the castle wall


def cut_yard(piece):
    """A piece of the yard's ground with the casting pit left out of it: (outline, how far down it goes)."""
    x, y = ISLAND.spot(0, PIT)
    hole = [(x + HOLE * cos(pi / 4 * k), y + HOLE * sin(pi / 4 * k)) for k in range(8)]
    return [(p, -32) for p in C.tidy(C.minus([piece], hole))]


# --- Small things -----------------------------------------------------------------------------

LETTERS = {  # strokes on a grid of 4 by 6
    "A": "00-26 26-40 12-32", "B": "00-06 06-35 35-03 03-41 41-00", "C": "46-06 06-00 00-40", "D": "00-06 06-44 44-42 42-00", "E": "40-00 00-06 06-46 03-33", "F": "00-06 06-46 03-33", "G": "46-06 06-00 00-40 40-43 43-23",
    "H": "00-06 40-46 03-43", "I": "20-26", "K": "00-06 03-46 03-40", "L": "06-00 00-40", "M": "00-06 06-23 23-46 46-40", "N": "00-06 06-40 40-46", "O": "00-06 06-46 46-40 40-00",
    "P": "00-06 06-46 46-43 43-03", "R": "00-06 06-46 46-43 43-03 13-40", "S": "46-06 06-03 03-43 43-40 40-00", "T": "20-26 06-46", "U": "06-00 00-40 40-46", "V": "06-20 20-46", "W": "06-10 10-23 23-30 30-46",
    "Y": "06-23 46-23 23-20", "J": "46-40 40-00 00-02", "X": "00-46 06-40", "Z": "06-46 46-00 00-40",
    "0": "00-06 06-46 46-40 40-00", "1": "20-26 26-04", "2": "06-46 46-43 43-03 03-00 00-40", "3": "06-46 46-40 40-00 13-43", "4": "06-03 03-43 46-40", "5": "46-06 06-03 03-43 43-40 40-00",
    "6": "46-06 06-00 00-40 40-43 43-03", "7": "06-46 46-10", "8": "00-06 06-46 46-40 40-00 03-43", "9": "43-03 03-06 06-46 46-40 40-00", ".": "00-01", "?": "06-46 46-43 43-23 23-22 20-21", "!": "26-22 20-21",
}


def write(a, text, w, z, size, d, stuff="RED", thick=.85, seed=1):
    """Painted by hand on a wall. w is where the first letter starts, on the left as you look at it. size is how tall it is."""
    rng, k = random.Random(seed), size / 6
    for letter in text:
        if letter != " ":
            tip, lift = rng.uniform(-.25, .25), rng.uniform(-.35, .35)
            for stroke in LETTERS[letter].split():
                (x1, z1), (x2, z2) = ((int(p[0]) - .6 * (letter in "I.!"), int(p[1])) for p in stroke.split("-"))  # narrow letters stand in the middle
                x1, x2 = x1 + tip * z1 / 6, x2 + tip * z2 / 6
                long = hypot(x2 - x1, z2 - z1)
                u, v = (x2 - x1) / long, (z2 - z1) / long
                t = thick / k / 2
                x1, z1, x2, z2 = x1 - u * t, z1 - v * t, x2 + u * t, z2 + v * t
                flat(a, stuff, [(w - (x + s * -v * t) * k, z + (q + s * u * t + lift) * k) for x, q, s in ((x1, z1, 1), (x2, z2, 1), (x2, z2, -1), (x1, z1, -1))], d, d + .5)
        w -= (5.4 if letter not in "I.!" else 4.2) * k


def paper(a, w1, w2, z1, z2, d, lean=0.0, stuff="LIME"):
    flat(a, stuff, [(w1, z1 + lean), (w2, z1 - lean), (w2, z2 - lean), (w1, z2 + lean)], d, d + .5)


def tun(a, d, w, r, high, water=None):
    """A wooden tub with iron bands."""
    a.round("PLANK", d, w, r, 0, high, r * 1.08, 10)
    for z in (high * .18, high * .76):
        a.round("IRON", d, w, r * (1.02 + .06 * z / high), z, z + 2, r * (1.02 + .06 * z / high), 10)
    a.round(water or "SOOT", d, w, r * .94, high, high + .6, r * .94, 10)


def horseshoe(a, d, w, z, size=3.4):
    """Hanging on the wall behind a."""
    spots = [(d, w + size * cos(pi * (k / 5 * 1.5 - .25)), z + size * sin(pi * (k / 5 * 1.5 - .25))) for k in range(6)]
    for p, q in zip(spots, spots[1:]):
        a.rod("IRON", p, q, .6)


def bellows(a, d, w, way=1, k=1.0):
    """Great leather bellows on a frame. way is which way along the wall they blow."""
    place = lambda p, q: a.spot(d + p * k, w + way * q * k)
    for q in (-18, 10):
        a.box("BEAM", d - 15 * k, d + 15 * k, *sorted((w + way * q * k, w + way * (q + 4) * k)), 0, 22)
    for lo, hi in ((22, 24), (40, 42)):
        PARTS.append(("prism", "PLANK", [place(p, q) for p, q in ((-17, -28), (17, -28), (4, 30), (-4, 30))], a.z + lo, a.z + hi, (a.tx, a.ty)))
    for lo, hi, s1, s2 in ((24, 28, .8, 1.04), (28, 32, 1.04, .8), (32, 36, .8, 1.04), (36, 40, 1.04, .8)):  # the folds in the leather
        PARTS.append(("loft", "FUR", [place(p * s1, q * s1) for p, q in ((-17, -28), (17, -28), (4, 30), (-4, 30))], [place(p * s2, q * s2) for p, q in ((-17, -28), (17, -28), (4, 30), (-4, 30))], a.z + lo, a.z + hi))
    a.rod("IRON", (d, w + way * 28 * k, 32), (d, w + way * 44 * k, 28), 1.8)
    a.rod("BEAM", (d, w - way * 20 * k, 42), (d, w - way * 42 * k, 52), 1.5)


def disc(a, stuff, w, z, r, d1, d2, n=12):
    flat(a, stuff, [(w + r * cos(2 * pi * (k + .5) / n), z + r * sin(2 * pi * (k + .5) / n)) for k in range(n)], d1, d2)


BELL = ((36, 0), (32, 6), (27, 16), (23, 30), (20, 44), (16, 51), (6, 56))  # how wide the bell is, going up


def bell_shape(a, stuff, d, w, z, k=1.0, more=0.0, sides=12):
    for (r1, z1), (r2_, z2) in zip(BELL, BELL[1:]):
        a.round(stuff, d, w, r1 * k + more, z + z1 * k, z + z2 * k, r2_ * k + more, sides)


# --- The middle of the yard ---------------------------------------------------------------------

def _furnace():
    """The bell furnace. Nobody has fed it for weeks, and it hasn't gone out."""
    a = ISLAND
    a.round("PLINTH", 0, FURNACE, 54, 0, 7, 52, 12)
    ring(a, "STONE", 0, FURNACE, 24, 50, 7, 38, 12, skip=(1,))  # the opening looks out over the path
    a.round("SOOT", 0, FURNACE, 25, 7, 8.5, 25, 12)
    a.round("SOOT", 0, FURNACE, 24, 36.5, 38, 24, 12)
    ring(a, "SOOT", 0, FURNACE, 22, 24, 8.5, 36.5, 12, skip=(1,))
    a.round("IRON", 0, FURNACE, 50.8, 38, 42, 50.4, 12)
    a.round("STONE", 0, FURNACE, 49.6, 42, 78, 42, 12)
    a.round("IRON", 0, FURNACE, 43, 78, 82, 42, 12)
    a.round("PLINTH", 0, FURNACE, 41.5, 82, 122, 17, 12)
    a.round("STONE", 0, FURNACE, 17, 122, 206, 14, 8)
    a.round("PLINTH", 0, FURNACE, 17.5, 206, 213, 17.5, 8)
    a.round("SOOT", 0, FURNACE, 11, 213, 213.6, 11, 8)
    for z in (146, 178):
        a.round("IRON", 0, FURNACE, 17.4 - (z - 122) * .036, z, z + 3, 17.3 - (z - 122) * .036, 8)
    for k, (d, w, turn) in enumerate(((10, -8, 10), (14, 6, 60), (2, 2, 110))):
        a.model("p7_log_wood_small_01", d, FURNACE + w, 8.5 + 7 * (k == 2), turn, .8)
    FIRES.append(("Bell furnace", *a.spot(20, FURNACE), FLOOR + 14, a.yaw))
    for s in (-1, 1):  # an iron lip, and the door that belongs on it
        a.box("IRON", 47, 52, *sorted((FURNACE + s * 15, FURNACE + s * 18)), 5, 38)
    b = turned(a, 50, FURNACE - 36, 24)
    b.side("IRON", [(0, 1), (2, 1), (-9, 32), (-11, 32)], -14, 14)
    # Where the metal ran out, down a stone channel to the pit. Some of it never got there
    a.box("SOOT", -6, 6, FURNACE + 47.6, FURNACE + 50.6, 22, 34)
    for lo, hi, top in ((-10, 10, 0), (-10, -4.5, 6), (4.5, 10, 6)):
        a.front("PLINTH", [(-30, 10 if not top else 24), (12, 2 if not top else 12), (12, 12 + top), (-30, 24 + top)], lo, hi)
    a.front("BRASS", [(-30, 24), (12, 12), (12, 14), (-30, 26)], -4.5, 4.5)
    for d, w, r in ((17, -14, 7), (23, -8, 4.4), (15, -3, 3.4)):
        a.round("BRASS", d, w, r, 0, 1.2, r * .7, 8)
    # A ladle as long as a man, and the tongs
    a.rod("IRON", (20, -2, 3.5), (58, 2, 3.5), 1.1)
    a.round("IRON", 16, -2.4, 4.6, 1, 7, 6.4, 8)
    a.round("SOOT", 16, -2.4, 5.4, 7, 7.5, 5.4, 8)
    a.block("furnace", -50, 50, FURNACE - 42, FURNACE + 42, 130)
    a.block("furnace side", -34, 34, FURNACE - 52, FURNACE + 52, 130)
    a.block("channel", -12, 12, -30, 12, 60)
    # Steps for the one who had to throw things in at the top
    for k in range(3):
        a.box("PLINTH", -62 + 6 * k, -40, FURNACE - 16, FURNACE + 16, 12 * k, 12 * k + 12)
    a.block("steps", -62, -44, FURNACE - 16, FURNACE + 16, 60)


def _pit():
    """The casting pit: the clay core still stands at the bottom, and the outer mould hangs over it from a timber frame."""
    a = ISLAND
    ring(a, "STONE", 0, PIT, HOLE - 4, HOLE, -DEEP, 0, 8)
    ring(a, "PLINTH", 0, PIT, HOLE - 4, HOLE + 7, 0, 9, 8)
    a.round("DIRT", 0, PIT, HOLE - 2, -DEEP, -DEEP + 2, HOLE - 2, 12)
    a.round("COBBLE", 0, PIT, 42, -DEEP + 2, -DEEP + 12, 39, 12)
    bell_shape(a, "RIDGE", 0, PIT, -DEEP + 12, 1)
    for z, r in ((20, 26.6), (40, 21)):
        a.round("IRON", 0, PIT, r, -DEEP + 12 + z, -DEEP + 15 + z, r - .8, 12)
    for k in range(7):  # broken clay around its foot
        t = 2 * pi * k / 7
        b = turned(a, cos(t) * 43, PIT + sin(t) * 43, 40 * k)
        b.loft("RIDGE", (-5, 5, -4, 4), (-3, 4, -3, 2), 2 - DEEP, 7 - DEEP)
    # The outer mould, hollow underneath
    up = 66
    bell_shape(a, "RIDGE", 0, PIT, up, 1, 6)
    a.round("SOOT", 0, PIT, 35, up - .6, up, 35, 12)
    for z, r in ((3, 41), (26, 31.4), (44, 27)):
        a.round("IRON", 0, PIT, r, up + z, up + z + 3.5, r - 1.4, 12)
    a.round("IRON", 0, PIT, 5, up + 56, up + 62, 3, 8)
    for k in range(4):
        t = pi / 2 * k + pi / 4
        a.rod("IRON", (cos(t) * 30, PIT + sin(t) * 30, up + 28), (0, PIT, up + 84), .7)
    # Four legs, a beam across, and the windlass that somebody let go of
    for s in (-1, 1):
        for q in (-1, 1):
            a.rod("LOG", (s * 66, PIT + q * 30, 0), (s * 60, PIT - q * 3, 186), 3.6)
        a.box("BEAM", s * 64.9 - 2.5, s * 64.9 + 2.5, PIT - 24, PIT + 24, 34, 39)
        a.rod("FUR", (s * 60.5, PIT - 6, 172), (s * 60.5, PIT + 6, 178), 4.4)
    a.box("BEAM", -71, 71, PIT - 5, PIT + 5, 176, 186, "d")
    a.round("IRON", 0, PIT, 7, 166, 172, 7, 8)
    a.rod("FUR", (0, PIT, 150), (0, PIT, 176), 1)
    a.rod("FUR", (0, PIT + 4, 168), (-60, PIT + 1, 172), .9)
    a.rod("FUR", (-60, PIT + 1, 172), (-72, PIT, 42), .9)
    a.rod("LOG", (-72, PIT - 30, 42), (-72, PIT + 30, 42), 4.6)
    for q in (-1, 1):
        a.box("BEAM", -75, -69, *sorted((PIT + q * 22, PIT + q * 26)), 0, 47)
        a.rod("BEAM", (-72, PIT + q * 31, 30), (-72, PIT + q * 31, 54), 1.1)
    x, y = a.spot(0, PIT)
    WALLS.append(("Foundry pit", [r2((x + (HOLE + 9) * cos(pi / 4 * k), y + (HOLE + 9) * sin(pi / 4 * k))) for k in range(8)], FLOOR - DEEP, FLOOR + 190, "unseen"))
    a.block("frame N", 54, 70, PIT - 30, PIT + 30, 190)
    a.block("frame S", -78, -54, PIT - 34, PIT + 34, 190)


# --- The smithy ---------------------------------------------------------------------------------

def _smithy():
    """An open smithy with two ways in. Her clapper hangs here: she took it out of the bell, and the bell still rings."""
    a, D, W2, top = SMITHY, 150, 116, 160
    room = a.quad(0, D, 12 - W2, W2 - 12)

    def wall(d1, d2, w1, w2):
        for z1, z2, stuff in ((0, 44, "PLINTH"), (44, top, "LOGS")):
            name = f"Smithy wall {len(WALLS)}"
            SKINS[name] = stuff, None
            WALLS.append((name, a.quad(d1, d2, w1, w2), FLOOR + z1, FLOOR + z2, "house"))
    wall(0, D, -W2, 12 - W2)
    wall(0, 48, W2 - 12, W2)
    for s in (-1, 1):
        a.box("BEAM", D - 9, D + 1, *sorted((s * (W2 - 9), s * (W2 + 1))), 0, top)
        a.rod("BEAM", (D - 4, s * (W2 - 6), 112), (D - 4, s * (W2 - 44), 146), 3)
    a.box("BEAM", D - 10, D, -W2, W2, 146, top)
    a.box("BEAM", 48, D - 9, W2 - 9, W2 + 1, 146, top, "d")
    a.box("BEAM", 44, 53, W2 - 12.6, W2 + 1, 0, 146)
    a.rod("BEAM", (52, W2 - 5, 116), (80, W2 - 5, 147), 3)
    a.block("post", D - 10, D + 2, W2 - 10, W2 + 2, top)
    for k in range(5):
        w = -84 + 42 * k
        a.box("BEAM", 0, D - 4, w - 4, w + 4, 138, 150, "d")
    PARTS.append(("prism", "FLOOR", a.quad(0, D, -W2, W2), FLOOR + 150, FLOOR + 153, (a.tx, a.ty)))
    PARTS.append(("prism", "DIRT", a.quad(2, D - 2, 13 - W2, W2 - 13), FLOOR, FLOOR + .6, (1, 0)))
    ridge = flared_roof(a, 0, D, -W2, W2, top, 78, back=0, over=22)
    ROOMS.append(("Smithy", room, FLOOR, FLOOR + 150))

    # The hearth, with its hood and chimney
    for w1, w2 in ((-100, -88), (-48, -36)):
        a.box("STONE", 0, 56, w1, w2, 0, 32)
    a.box("STONE", 0, 56, -88, -48, 0, 24)
    a.box("PLINTH", 0, 58, -102, -34, 32, 36)
    a.box("SOOT", 8, 50, -92, -44, 36, 37)
    a.box("SOOT", 0, 2, -96, -40, 36, 90)
    for d1, d2, w1, w2 in ((2, 8, -94, -42), (50, 55, -94, -42), (8, 50, -96, -92), (8, 50, -44, -40)):
        a.box("PLINTH", d1, d2, w1, w2, 36, 41)
    rng = random.Random(5)
    for k in range(16):
        b = turned(a, rng.uniform(12, 46), rng.uniform(-88, -48), rng.uniform(0, 90))
        b.loft(("SOOT", "CRYPT")[k % 2], (-4, 4, -3, 3), (-2, 3, -2, 2), 37, 41)
    a.box("PLINTH", 0, 56, -102, -34, 88, 95)
    a.loft("LIME", (0, 52, -98, -38), (0, 30, -84, -52), 95, 150)
    a.box("STONE", 4, 32, -84, -52, 153, ridge + 24)
    a.box("PLINTH", 1, 35, -87, -49, ridge + 24, ridge + 31)
    for w in (-96, -40):
        a.rod("IRON", (52, w, 88), (52, w, 41), 1.2)
    FIRES.append(("Smithy", *a.spot(30, -68), FLOOR + 40, a.yaw))
    a.rod("IRON", (34, -60, 42), (70, -44, 47), .8)  # an iron that's been left in the fire
    a.block("hearth", 0, 58, -104, -34, 95)
    bellows(a, 26, 8, -1, .9)
    a.block("bellows", 0, 46, -34, 44, 56)

    # The anvil, on a tree stump
    a.round("LOG", 96, -58, 13, 0, 21, 12, 10)
    a.loft("IRON", (91, 101, -66, -50), (93.5, 98.5, -63, -53), 21, 25)
    a.loft("IRON", (93.5, 98.5, -63, -53), (91, 101, -69, -48), 25, 29)
    a.box("IRON", 91, 101, -70, -47, 29, 34)
    a.rod("IRON", (96, -48, 32), (96, -37, 33), 1.9)
    a.rod("BEAM", (94, -60, 35.4), (105, -51, 35.4), .9)
    a.box("IRON", 91, 96.4, -65, -60, 34, 38)
    a.block("anvil", 84, 108, -72, -38, 44)
    tun(a, 82, -90, 12, 25, "WATER")
    a.block("tub", 69, 95, -104, -77)
    rubble(a, 78, 124, -84, -28, 8, 9, "IRON")

    # A bench along the back, and tools over it
    table(a, 4, 34, 50, 102, 33)
    b = at(*a.spot(0, 0), (a.nx, a.ny), "Smithy", FLOOR)
    b.box("IRON", 26, 36, 56, 64, 33, 42)  # the vice
    b.rod("IRON", (32, 54, 38), (32, 66, 38), 1)
    for k, w in enumerate((72, 79, 86)):
        b.rod("BEAM", (10, w, 34), (26, w + 2, 34), .8)
        b.box("IRON", 24, 29, w - 1, w + 5, 33, 37)
    little_bell(b, 14, 95, 33, .6, "BRASS")
    a.box("DOOR_WOOD", 0, 2, 48, 102, 84, 90)
    for k in range(6):
        w = 53 + 9 * k
        if k % 2:
            a.rod("IRON", (3.5, w, 86), (4, w - 2, 60), .6)
            a.rod("IRON", (3.5, w, 86), (4, w + 2.4, 60), .6)
        else:
            a.rod("BEAM", (3.5, w, 86), (4, w, 62), .8)
            a.box("IRON", 1.5, 7, w - 4.5, w + 4.5, 84, 89)
    a.block("bench", 0, 36, 48, 104)
    # Horseshoes and blades on the side wall
    s = at(*a.spot(0, 12 - W2), (a.tx, a.ty), "Smithy", FLOOR)  # its d runs into the room, and its w back towards the castle wall
    s.box("DOOR_WOOD", 0, 1.6, -144, -66, 94, 99)
    for k in range(6):
        horseshoe(s, 2.6, -74 - 12 * k, 89)
    for k in range(4):
        w = -76 - 18 * k
        s.rod("IRON", (2, w, 74), (2, w - 3, 42), 1.1)
        s.rod("BEAM", (2, w, 74), (2, w + .8, 83), 1.1)
        s.rod("IRON", (2, w - 5, 74), (2, w + 5, 74), .9)
    # A grindstone with a sword on it
    for w in (52, 70):
        a.box("BEAM", 104, 109, w, w + 4, 0, 30)
        a.box("BEAM", 127, 132, w, w + 4, 0, 30)
        a.box("BEAM", 102, 134, w, w + 4, 27, 32, "d")
    a.side("STONE", [(118 + 17 * cos(pi / 6 * (k + .5)), 32 + 17 * sin(pi / 6 * (k + .5))) for k in range(12)], 59, 67)
    a.rod("IRON", (118, 50, 32), (118, 78, 32), 1.3)
    a.rod("IRON", (118, 78, 32), (118, 78, 44), 1)
    a.rod("SILVER", (106, 62, 53), (138, 64, 49), .9)
    a.rod("BEAM", (138, 64, 49), (146, 64.5, 48), 1.1)
    a.block("grindstone", 101, 135, 50, 80)
    # The clapper, hanging from a beam
    a.rod("IRON", (78, 0, 138), (78, 0, 112), .9)
    hoop(a, "IRON", (78, 0, 108), (0, 1, 0), (0, 0, 1), 4, 1, 8)
    a.rod("IRON", (78, 0, 104), (78, 0, 70), 2.2)
    a.round("IRON", 78, 0, 3.4, 56, 64, 8, 10)
    a.round("IRON", 78, 0, 8, 64, 72, 3, 10)
    a.rod("IRON", (78, 0, 57), (78, 0, 49), 2.6)
    # Iron bars, and a barrel of blades
    for k in range(5):
        a.rod("IRON", (128, -98 + 4 * k, 2), (60 + 4 * k, -100 + 2 * k, 2.2), 1.3)
    t = (140, -88)
    a.model("p7_barrel_vintage_wood_curvy", *t, 0, 30, .9)
    for k in range(4):
        q = 2 * pi * k / 4 + .4
        a.rod("SILVER", (t[0] + cos(q) * 2, t[1] + sin(q) * 2, 30), (t[0] + cos(q) * 7, t[1] + sin(q) * 7, 50), 1)
        a.rod("BEAM", (t[0] + cos(q) * 7, t[1] + sin(q) * 7, 50), (t[0] + cos(q) * 8.4, t[1] + sin(q) * 8.4, 57), 1)
    a.block("barrel", 128, 152, -101, -76)
    TORCHES.append(("smithy", *a.spot(6, -22), FLOOR, 84))
    _lantern(*a.spot(122, -26), FLOOR + 138, "Smithy")
    write(a, "IT STILL RINGS", 102, 106, 10, .3, "LIME", 1.3, 4)

    # Firewood fills the corner behind it, which is too narrow to walk into
    c = at(*a.spot(0, -W2), (-a.tx, -a.ty), "Woodpile", FLOOR)
    for d, w, z in ((22, -46, 0), (22, -84, 0), (22, -65, 21)):
        c.model("p7_log_wood_pile_01", d, w, z, 90)
    WALLS.append(("Woodpile", [(-1863, -597), (-1868, -577), (-1640, -577), a.spot(D + 2, -W2), a.spot(0, -W2)], FLOOR, FLOOR + 80, "unseen"))


# --- The mill -----------------------------------------------------------------------------------

def _mill():
    """The wheel stands still: the sluice over the wall is shut. The power quest will start it one day."""
    a, d, w, up, r = MILL, 72, -137, 86, 66
    for side in (-12, 12):  # two rims, their spokes, and the boards between them
        spot = lambda k, q: (d + cos(pi / 8 * k) * q, w + side, up + sin(pi / 8 * k) * q)
        for k in range(16):
            a.rod("BEAM", spot(k, r), spot(k + 1, r), 2.6)
        for k in range(0, 16, 2):
            a.rod("BEAM", spot(k, 6), spot(k, r - 1), 2)
    for k in range(16):
        t = pi / 8 * (k + .5)
        u, v = (cos(t), sin(t)), (-sin(t), cos(t))
        shape = [(d + u[0] * p + v[0] * q, up + u[1] * p + v[1] * q) for p, q in ((r - 13, -1), (r + 4, 4), (r + 4, 5.8), (r - 13, .8))]
        a.side("PLANK", shape, w - 11, w + 11)
    a.rod("LOG", (d, w - 26, up), (d, -108, up), 5)
    a.rod("IRON", (d, w - 27, up), (d, w - 21, up), 5.8)
    for s in (-9, 5):  # what the end of the axle rests on
        a.box("BEAM", d + s, d + s + 4, w - 26, w - 19, 0, up - 6)
    a.box("BEAM", d - 12, d + 12, w - 27, w - 18, up - 12, up - 5)
    a.box("BEAM", d - 9, d + 9, w - 25, w - 20, 22, 27)
    # The trough it stands in, and the drain that leads back out to the ditch
    for d1, d2, w1, w2 in ((0, 148, w - 19, w - 14), (0, 148, w + 14, w + 19), (143, 148, w - 14, w + 14)):
        a.box("PLINTH", d1, d2, w1, w2, 0, 15)
    a.box("WATER", 0, 143, w - 14, w + 14, 0, 9)
    a.box("SOOT", 0, .8, w - 12, w + 12, 9, 34)
    for k in range(5):
        a.rod("IRON", (1.5, w - 10 + 5 * k, 9), (1.5, w - 10 + 5 * k, 34), .8)
    flat(a, "PLINTH", [(w - 17, 34), (w + 17, 34), (w + 12, 42), (w - 12, 42)], 0, 3)
    # The sluice: a wooden channel that comes in over the wall, with its gate down
    for w1, w2, z1, z2 in ((w - 13, w + 13, 162, 165), (w - 13, w - 10, 165, 177), (w + 10, w + 13, 165, 177)):
        a.box("PLANK", 0, 66, w1, w2, z1, z2, "d")
    a.box("SOOT", 0, .8, w - 10, w + 10, 165, 176)
    a.box("WATER", 1, 40, w - 10, w + 10, 165, 168)
    a.box("DOOR_WOOD", 40, 42.5, w - 10, w + 10, 165, 186)
    for s in (-13, 10):
        a.box("BEAM", 38, 44, w + s, w + s + 3, 177, 192)
    a.box("BEAM", 38, 44, w - 13, w + 13, 189, 194)
    for s in (-1, 1):
        a.rod("BEAM", (1, w + s * 11, 128), (46, w + s * 11, 162), 2.6)
    a.block("wheel", 0, 150, w - 28, -112, 170)
    # In front of the door: millstones, sacks, and a hoist
    f = 96
    for q, z, lean in ((64, 21, 0), (92, 17, 0)):
        disc(a, "PLINTH", q, z, z, f + 3 + lean, f + 9 + lean)
        disc(a, "SOOT", q, z, 4.4, f + 9 + lean, f + 9.6 + lean, 6)
        for k in range(6):
            t = pi / 3 * k + .3
            a.rod("SOOT", (f + 9.4 + lean, q + cos(t) * 6, z + sin(t) * 6), (f + 9.4 + lean, q + cos(t + .3) * (z - 2), z + sin(t + .3) * (z - 2)), .5)
    a.block("millstones", f, f + 11, 42, 110)
    for d_, q, kind, turn in ((13, -50, "tall_fabric", 20), (12, -68, "short_burlap", 70), (13, -86, "tall_fabric", 120)):
        a.model(f"p7_food_sack_{kind}", f + d_, q, .3, turn)
    a.block("sacks", f, f + 25, -98, -40)
    a.rod("LOG", (f - 4, 0, 158), (f + 40, 0, 164), 3)
    a.rod("BEAM", (f + 2, 0, 132), (f + 26, 0, 161), 2)
    a.rod("FUR", (f + 36, 0, 162), (f + 36, 0, 126), .7)
    a.model("p7_food_sack_short_burlap", f + 36, 0, 100, 40)
    a.box("PLANK", f + 5.6, f + 7, -19, 19, 52, 72)  # a board on the door
    write(a, "NO", 8, 62.6, 6.4, f + 7, "LIME", .9, 2)
    write(a, "FLOUR", 15, 54.2, 6.4, f + 7, "LIME", .9, 3)
    TORCHES.append(("waterwheel", *a.spot(6, -184), FLOOR, 84))


# --- The shed -----------------------------------------------------------------------------------

def _shed():
    """Clay for the mould, and metal for the bell. Towards the end, they brought whatever there was."""
    a, D, w1, w2 = SHED, 92, -104, 80
    a.side("SHINGLE", [(0, 150), (D + 16, 108), (D + 16, 113), (0, 157)], w1 - 10, w2 + 10)
    a.side("FLOOR", [(0, 147), (D + 12, 106), (D + 12, 108.6), (0, 149.6)], w1 - 6, w2 + 6)
    for w in (w1, (w1 + w2) / 2 - 4, w2 - 8):
        a.box("BEAM", D - 8, D, w, w + 8, 0, 110)
        a.rod("BEAM", (D - 6, w + 4, 84), (D - 34, w + 4, 122), 2.6)
    a.box("BEAM", D - 9, D + 1, w1 - 4, w2 + 4, 102, 111)
    for w in (w1, w2 - 3):
        a.box("LOGS", 0, D - 8, w, w + 3, 0, 84, "d")
    PARTS.append(("prism", "FLOOR", a.quad(2, D - 2, w1 + 4, w2 - 4), FLOOR, FLOOR + .6, (1, 0)))
    # Shaping the clay: a bell-shaped core on a turntable, and the board that scrapes it into shape
    c = -62
    a.round("PLANK", 50, c, 32, 0, 5, 32, 12)
    a.round("BEAM", 50, c, 27, 5, 11, 27, 12)
    bell_shape(a, "RIDGE", 50, c, 11, .7)
    a.rod("IRON", (50, c, 50), (50, c, 108), 1.4)
    k = .7
    outline = [(50 + r * k + 1.2, 11 + z * k) for r, z in BELL[:6]]
    for (p1, q1), (p2, q2) in zip(outline, outline[1:]):
        a.side("DOOR_WOOD", [(p1, q1), (50 + 42 * k, q1), (50 + 42 * k, q2), (p2, q2)], c - .8, c + .8)
    a.box("DOOR_WOOD", 48, 50 + 42 * k, c - .8, c + .8, 11 + 51 * k, 11 + 58 * k, "d")
    a.rod("IRON", (50, c, 78), (76, c, 50), .8)
    a.loft("RIDGE", (2, 40, w1 + 4, -40), (4, 18, w1 + 4, -66), .6, 24)
    a.model("p7_ven_old_wood_bucket_01", 76, -28, .6, 40)
    a.model("p7_ven_old_wood_bucket_01", 24, -32, .6, 10)
    # Copper and tin in bars, and a crate that came up from the Crypt
    a.box("PLANK", 6, 44, -8, 30, 0, 4)
    for row in range(4):
        for j in range(4 - row % 2):
            d = 8 + 9 * j + 4 * (row % 2)
            a.loft("BRASS" if row < 3 else "SILVER", (d, d + 7.6, -6, 28), (d + 1.4, d + 6.2, -4, 26), 4 + 5 * row, 8.8 + 5 * row)
    a.box("DOOR_WOOD", 8, 42, 38, 74, 0, 3)
    for lo, hi, q1, q2 in ((8, 10, 38, 74), (40, 42, 38, 74), (10, 40, 38, 40), (10, 40, 72, 74)):
        a.box("DOOR_WOOD", lo, hi, q1, q2, 3, 24)
    a.loft("BRASS", (10, 40, 40, 72), (18, 30, 50, 64), 16, 26)
    for d, w, stuff in ((16, 46, "SILVER"), (32, 50, "BRASS"), (26, 66, "SILVER"), (14, 62, "BRASS")):
        goblet(a, d, w, 20, stuff)
    plate(a, 24, 57, 26)
    b = turned(a, 20, 58, 20)
    b.rod("BRASS", (0, 0, 20), (4, 3, 48), 1.1)
    b.rod("BRASS", (-1, -7, 37), (6, 9, 39), 1.1)
    for d, w, stuff in ((54, 44, "BRASS"), (60, 58, "SILVER")):  # and some that fell out
        goblet(a, d, w, 0, stuff)
    a.model("p7_log_wood_pile_01", 62, 20, 0, 90, .8)
    _lantern(*a.spot(66, 10), FLOOR + 118, "Clay shed")
    a.block("things", 0, 80, w1, w2, 100)
    for w in (w1, (w1 + w2) / 2 - 4, w2 - 8):
        a.block("post", 80, D, w, w + 8, 110)
    WALLS.append(("Logs by the corner stair", [a.spot(0, w2), a.spot(D, w2), (-976, -1322), (-976, -1412)], FLOOR, FLOOR + 120, "unseen"))
    for d, z in ((26, 0), (54, 0), (40, 15)):
        a.rod("LOG", (d - 12, w2 + 8, 8 + z), (d + 12, w2 + 24, 8 + z), 7.5)


# --- The north wall ----------------------------------------------------------------------------

def _notes():
    """What Zdislava had to say about it."""
    a = on(-1528, -576, S, "Notes")
    for k in range(6):
        a.box("PLANK" if k % 2 else "DOOR_WOOD", 0, 2, -90, 90, 38 + 12.5 * k, 50.2 + 12.5 * k)
    for w in (-92, 86):
        a.box("BEAM", 0, 4, w, w + 6, 0, 118)
    a.box("BEAM", 0, 4, -92, 92, 113, 119)
    # Her drawing of the bell, and how she felt about its size
    paper(a, 18, 80, 44, 106, 2, .6)
    for (r1, z1), (r2_, z2) in zip(BELL, BELL[1:]):
        for s in (-1, 1):
            p, q = (49 + s * r1 * .7, 50 + z1 * .78), (49 + s * r2_ * .7, 50 + z2 * .78)
            a.rod("SOOT", (2.9, *p), (2.9, *q), .5)
    a.rod("SOOT", (2.9, 23.8, 50), (2.9, 74.2, 50), .5)
    a.rod("RED", (3.1, 23, 46.6), (3.1, 75, 47), .4)
    for w in (23, 75):
        a.rod("RED", (3.1, w, 44.8), (3.1, w, 48.8), .4)
    write(a, "TOO", 60, 76, 9, 2.6, "RED", 1.2, 7)
    write(a, "BIG", 58, 63, 9, 2.6, "RED", 1.2, 8)
    # Notes to everybody
    for n, (w, z, wide, high, lean) in enumerate(((4, 92, 17, 15, .8), (-14, 89, 15, 19, -.9), (-34, 93, 16, 14, .5), (-54, 90, 18, 17, -.6), (-76, 93, 14, 15, 1))):
        paper(a, w - wide / 2, w + wide / 2, z, z + high, 2, lean, ("LIME", "LINEN")[n % 2])
        for k in range(3):
            a.box("SOOT", 2.5, 3.1, w - wide / 2 + 2.5, w + wide / 2 - 2.5 - 3 * (k == 2), z + high - 4.4 - 3.6 * k, z + high - 3.5 - 3.6 * k)
        a.round("IRON", 2.9, w, .7, z + high - 1.6, z + high - .6, .7, 6)
    flat(a, "LINEN", [(-84, 42), (12, 44), (13, 87), (-82, 86)], 2, 2.6)  # and one for everybody, on a bed sheet
    write(a, "DO NOT", 2, 68, 14, 2.6, "RED", 2, 11)
    write(a, "RING IT", 2, 48, 14, 2.6, "RED", 2, 12)
    # A little roof over it
    a.side("SHINGLE", [(0, 142), (52, 120), (52, 125), (0, 149)], -100, 100)
    for w in (-88, 0, 88):
        a.rod("BEAM", (1, w, 106), (44, w, 124), 2.4)
    # Her desk, and a row of bells that she tuned by ear
    table(a, 8, 38, -30, 40)
    a.model("p7_book_vintage_open_03", 24, 22, 31, 8)
    a.model("p7_book_vintage_02", 17, -2, 31, 30)
    paper_at = lambda d, w, turn: turned(a, d, w, turn).box("LIME", -6, 6, -5, 5, 31, 31.5)
    paper_at(28, 2, 12)
    paper_at(26, 6, -18)
    jug(a, 14, 34, 31)
    candles(a, 15, -14, 31)
    a.rod("LINEN", (20, -26, 32.2), (34, -20, 32.2), 1.2)
    a.model("p7_stool_round_wood", 52, 8, 0)
    a.block("desk", 4, 40, -32, 42)
    for w in (-84, -40):
        a.box("BEAM", 20, 24, w, w + 4, 0, 39)
        a.box("BEAM", 12, 32, w, w + 4, 0, 4, "d")
    a.box("BEAM", 19, 25, -86, -34, 39, 44)
    for k, size in enumerate((.72, .6, .5, .4)):
        little_bell(a, 22, -74 + 11 * k, 39 - 21 * size, size)
    a.block("bells", 10, 34, -86, -34)
    _lantern(*a.spot(42, 84), FLOOR + 122, "Notes")
    # Crumpled up and thrown on the ground
    for k, (d, w) in enumerate(((58, 36), (66, 20), (60, -12), (72, -30), (54, 52))):
        turned(a, d, w, 30 * k).loft("LIME", (-2.4, 2.4, -2, 2.4), (-1.2, 1.6, -1.4, 1), 0, 3)


def _gate():
    """Pitch in barrels, by the way in from the South Gate Yard."""
    a = on(-832, -866, W, "Pitch")
    for d, w, turn in ((16, -14, 20), (18, 16, 80), (44, 0, 200)):
        a.model("p7_barrel_vintage_wood", d, w, 0, turn)
    a.model("p7_barrel_vintage_wood_sml", 20, 2, 32.8, 40)
    a.round("SOOT", 44, 0, 10, 32.6, 33.4, 10, 10)
    a.round("SOOT", 60, 14, 9, 0, .7, 7, 8)
    a.round("SOOT", 66, 2, 5, 0, .7, 4, 8)
    a.block("barrels", 2, 58, -28, 30)


def make():
    if made:
        return  # tools/scene.py loads tools/layout.py a second time
    made.append(True)
    for part in (_furnace, _pit, _smithy, _mill, _shed, _notes, _gate):
        part()
