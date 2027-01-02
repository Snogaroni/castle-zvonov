"""The West Herbary Yard: where Brother Havel brewed the tonics, and the people he tried them on.

It started as cough syrup. Then Lord Snogomir asked for guards who don't get tired. Every perk barrel in the castle was
made here, and every one had a tester. They're still at the table. The still is on its forty-first batch, and it's hot.

It works like tools/stables.py. tools/layout.py calls make() once. His herb beds, the beehives, the outhouse and the roof
over Speed Cola are in tools/yards.py, and the inside of his house is in tools/village.py.
"""
import random
from math import cos, pi, radians, sin

from forge import bellows, board, tun
from gallery import cot, flat, hoop
from gateyard import cabbage, on, words
from hall import E, N, S, W, goblet, jug, plate
from rooftop import arrow, pillow, sign, slab
from roofs import eight, eight_sided
from tombs import turned
from village import FIRES, MODELS, PARTS, TORCHES, WALLS, bench, candles, keg_rack, table
from walks import _lantern
from yards import plant

FLOOR = 64
made = []

# The two things you run around
STILL = on(-1470, -200, E, "Still")
TESTERS = on(-1428, 470, S, "Testers")      # they sit behind the table and look at the path
RACK = on(-1480, -512, N, "Tonic rack")     # against the wall to the Forge
SPILL = on(-1898, -296, (.9538, -.3004), "Spill")
LEECHES = on(-1688, 214, (.9538, -.3004), "Leeches")
POST = on(-1392, 206, E, "Signpost")
# The three dry corners under the balcony, each measured from the castle's wall
DESK = on(-768, 442, W, "Label desk")
WAITING = on(-768, -58, W, "Waiting room")
COTS = on(-768, -296, W, "Infirmary")


# --- Small things -----------------------------------------------------------------------------

def mug(a, d, w, z, drink, turn=0):
    """A wooden tankard. What's in it says which tonic it was."""
    b = turned(a, d, w, turn)
    b.round("PLANK", 0, 0, 3.5, z, z + 8, 3.1, 8)
    for up in (1, 5.8):
        b.round("IRON", 0, 0, 3.7, z + up, z + up + .9, 3.6, 8)
    b.round(drink, 0, 0, 2.7, z + 8, z + 8.6, 2.5, 8)
    b.rod("PLANK", (0, 3, z + 6.6), (0, 6, z + 5.4), .7)
    b.rod("PLANK", (0, 6, z + 5.4), (0, 3.2, z + 2), .7)


def puddle(a, d, w, r, stuff="TONIC", seed=1):
    """Spilled, and eating into the ground."""
    rng = random.Random(seed)
    for k in range(3):
        a.round(stuff, d + rng.uniform(-.5, .5) * r, w + rng.uniform(-.5, .5) * r, r * rng.uniform(.5, .8), 0, .6 + .2 * k, None, 9)


def label(a, lines, w, z, size, d=2.0, seed=1, half=None):
    """A whitewashed board on the wall, in Brother Havel's handwriting."""
    half = half or max(sum(.7 if c in "I.! " else .9 for c in line) for line in lines) * size / 2 + 3
    high = len(lines) * size * 1.4 + 3.4
    a.box("PLANK", d, d + 1.3, w - half, w + half, z, z + high)
    board(a, d + 1.3, w - half + 1.1, w + half - 1.1, z + 1, z + high - 1)
    for k, line in enumerate(lines):
        words(a, line, w, z + high - 2.4 - size - k * size * 1.4, size, d + 1.9, "RED", seed + k)


def dead(a, d, w, seat=20, turn=0):
    """Somebody who sat down and didn't get up again."""
    a.model("p7_skulls_bones_skeleton", d, w, seat + 2, turn)


def arm(a, *spots):
    for p, q in zip(spots, spots[1:]):
        a.rod("LIME", p, q, 1.1)


def goat(a, d, w, z, turn=0):
    """The only tester who liked it. He's eaten most of the labels, which explains a lot."""
    b = turned(a, d, w, turn)
    b.loft("LIME", (-15, 14, -6, 6), (-17, 15, -7.4, 7.4), z + 16, z + 23)
    b.loft("LIME", (-17, 15, -7.4, 7.4), (-14, 11, -3.4, 3.4), z + 23, z + 29)
    b.loft("FUR", (-8, 6, -7.9, 7.9), (-6, 4, -4.4, 4.4), z + 22.6, z + 29.6)  # his patch
    for p in (-12, 10):
        for s in (-1, 1):
            b.rod("LIME", (p, s * 4.4, z + 2), (p - 1, s * 4.6, z + 18), 1.7)
            b.round("SOOT", p, s * 4.4, 1.9, z, z + 2.6, 1.7, 6)
    b.rod("LIME", (12, 0, z + 25), (20, 0, z + 34), 3.4)
    b.loft("LIME", (17, 29, -3, 3), (17, 26, -2.6, 2.6), z + 32, z + 39)
    b.loft("LIME", (19, 25, -1, 1), (22, 23, -.4, .4), z + 25.6, z + 32)  # his beard
    for s in (-1, 1):
        b.rod("RIDGE", (20, s * 1.8, z + 38), (13, s * 3.6, z + 47), 1.1)
        b.rod("RIDGE", (13, s * 3.6, z + 47), (7, s * 4.4, z + 46), .8)
        b.rod("LIME", (18, s * 2.6, z + 37), (16, s * 8, z + 35.4), 1.1)
        b.box("SOOT", 23.4, 24.8, *sorted((s * 2.5, s * 3.3)), z + 35.6, z + 37)
    b.rod("LIME", (-16, 0, z + 27), (-20, 0, z + 32), 1.3)
    slab(b, "PLANK", [(28, z + 30.6), (39, z + 28.4), (39, z + 29.4), (28, z + 31.8)], -5, 4.5)  # half a label
    slab(b, "LINEN", [(28.6, z + 31.8), (38.6, z + 29.5), (38.6, z + 30.1), (28.6, z + 32.5)], -4.2, 3.8)


# --- The middle of the yard ---------------------------------------------------------------------

def _still():
    """The copper still, under a roof like the Bell Tower's. Nobody has put the fire out, because nobody will go near it."""
    a = STILL
    x, y = a.spot(0, 0)
    corner = lambda k, r: (r / cos(pi / 8) * cos(pi / 4 * (k + .5)), r / cos(pi / 8) * sin(pi / 4 * (k + .5)))
    PARTS.append(("loft", "PLINTH", eight(x, y, 92), eight(x, y, 89), a.z - 1, a.z + 4))
    WALLS.append((f"{a.tag} still", eight(x, y, 92), a.z, a.z + 118, "unseen"))
    for k in range(8):
        p, q = corner(k, 82), corner(k + 1, 82)
        a.box("PLINTH", p[0] - 6, p[0] + 6, p[1] - 6, p[1] + 6, 3, 12)
        a.box("BEAM", p[0] - 3.4, p[0] + 3.4, p[1] - 3.4, p[1] + 3.4, 12, 116)
        a.rod("BEAM", (*p, 113), (*q, 113), 4)
        for u, v in ((p, q), (q, p)):  # braces
            a.rod("BEAM", (*u, 92), (u[0] + (v[0] - u[0]) * .3, u[1] + (v[1] - u[1]) * .3, 111), 2)
    eight_sided(x, y, 84, a.z + 112, 128, k=.8)

    # The firebox, and the pot on it
    for k in range(3):
        a.round("PLINTH", 0, 0, 34 - k, 4 + 9 * k, 13 + 9 * k, 33.4 - k, 12)
    arch = [(-13, 5), (13, 5), (13, 17), (8, 24), (-8, 24), (-13, 17)]
    flat(a, "SOOT", arch, 30, 33.8)
    for s in (-1, 1):
        a.box("STONE", 31, 36, *sorted((s * 12.5, s * 18)), 4, 20)
    a.box("STONE", 31, 36.4, -18, 18, 24, 30)
    a.model("p7_log_wood_small_02", 34, -3, 5, 80, .7)
    a.model("p7_log_wood_small_01", 37, 4, 5, 110, .7)
    FIRES.append((a.tag, *a.spot(38, 0), a.z + 11, a.yaw))
    for r1, r2_, lo, hi in ((27, 32, 31, 37), (32, 32, 37, 54), (32, 23, 54, 65), (23, 10, 65, 73), (10, 7, 73, 88), (8.4, 5, 88, 94)):
        a.round("COPPER", 0, 0, r1, lo, hi, r2_, 12)
    for z, r in ((36.4, 32.7), (53, 32.7), (72.6, 10.8)):
        a.round("BRASS", 0, 0, r, z, z + 1.8, r, 12)
    for k in range(6):  # rivets
        t = pi / 3 * (k + .5)
        a.round("BRASS", 31.6 * cos(t), 31.6 * sin(t), 1.5, 44, 46.4, 1.5, 6)
    # Over and down into the cooling tub, round and round, and out at the bottom
    bend = (0, 0, 92), (0, -9, 104), (0, -26, 107), (0, -44, 98), (0, -56, 78), (8, -57, 64)
    for (p, q), r in zip(zip(bend, bend[1:]), (4.6, 4.2, 3.7, 3.1, 2.5)):
        a.rod("COPPER", p, q, r)
    tun(a, 0, -57, 16.5, 44, "WATER")
    for z in (48, 54, 60):
        hoop(a, "COPPER", (0, -57, z), (1, 0, .12), (0, 1, 0), 9.4, 1.7, 8)
    a.rod("COPPER", (14, -57, 15), (29, -54, 15), 1.7)
    a.rod("COPPER", (29, -54, 15), (30, -54, 11.4), 1.5)
    b = on(*a.spot(0, 0), E, a.tag, a.z + 4)
    tun(b, 31, -54, 5, 6.4, "TONIC")
    b.rod("TONIC", (30, -54, 6.6), (30, -54, 9), .6)
    puddle(b, 40, -52, 12, seed=3)
    # His bellows, his wood, his stool, and herbs drying in the heat
    bellows(b, -6, 57, -1, .6)
    a.model("p7_log_wood_pile_01", -58, 14, 4, 0, .62)
    a.model("p7_stool_round_wood", -46, -34, 4, 20)
    a.model("p7_book_vintage_open_02", -46, -34, 4 + 18, 30, .7)
    a.model("p7_cai_basket_reed_b", 56, 34, 4, 50, .8)
    rng = random.Random(41)
    for k in range(8):
        p, q = corner(k, 82), corner(k + 1, 82)
        for t in (.36, .64):
            d, w, low = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, rng.uniform(86, 92)
            if k not in (1, 7):  # the signs hang there
                a.round("HERB" if (k + round(t)) % 3 else "STRAW", d, w, 5, low, low + 15, 1.6, 6)
                a.rod("LINEN", (d, w, low + 14), (d, w, 111), .5)
    for out, lines, size in ((E, ("BATCH 41", "MOST LIVED"), 6), (S, ("DO NOT", "BREATHE"), 7)):  # one for each way in
        c = on(x, y, out, a.tag)
        label(c, lines, 0, 84, size, 80.6, 50 + len(lines[0]), 32)
        for w in (-26, 26):
            c.rod("IRON", (81.4, w, 102), (81.4, w, 111), .7)


SEATS = (68, 34, 0, -34, -68)  # from the left as you look at them


def _testers():
    """One for each tonic. They got what they were promised."""
    a = TESTERS
    table(a, 10, 46, -88, 88)
    a.box("LINEN", 9.4, 46.9, -88.6, 88.6, 31, 31.6)
    a.box("LINEN", 46.3, 46.9, -88.6, 88.6, 7, 31)
    bench(a, -14, 0, -53, 88)
    for w, lines in zip(SEATS, (("FELT", "NOTHING"), ("ALREADY", "DONE"), ("FINE", "FINE"), ("THREE", "HANDS"), ("STILL", "RUNNING"))):
        for k, line in enumerate(lines):
            words(a, line, w, 21.4 - 7.4 * k, 4.6, 46.9, "SOOT", 60 + k + round(w))
    a.block("table", -26, 49, -92, 92, 84)
    top, back = 31.6, -7
    for w in SEATS[:4]:
        dead(a, back, w)

    # Juggernog: very hard to hurt
    w = SEATS[0]
    for p, q in (((-5, w + 3, 40), (20, w + 12, 47)), ((-5, w - 4, 36), (22, w - 9, 39)), ((-4, w - 1, 44), (17, w - 4, 58)), ((-6, w + 5, 32.6), (16, w + 20, 37))):
        arrow(a, p, q, "RED")
    a.rod("DOOR_WOOD", (-5, w + 1, 55), (10, w + 15, 66), 1)
    flat(a, "IRON", [(w - 3, 51), (w + 3, 50), (w + 5, 58), (w - 1, 59)], -6, -4.6)
    mug(a, 26, w - 8, top, "RED", 20)

    # Speed Cola: finished before they brought the food
    w = SEATS[1]
    for k in range(15):
        plate(a, 24 + .7 * sin(2.1 * k), w - 4 + .8 * cos(1.7 * k), top + 1.05 * k, "SILVER" if k % 4 else "RIDGE")
    a.model("p7_skulls_bones_arm_upper", 34, w + 9, top + .6, (0, 70, 90), .5)
    mug(a, 27, w + 9, top, "GREEN", -30)

    # Double Tap: two of everything
    w = SEATS[2]
    a.model("p7_skulls_bones_head_02", back, w + 9.5, 43, 12)
    a.rod("LIME", (back, w + 2, 38), (back, w + 9, 43.6), 1.2)
    for s, at_ in ((-1, 0), (1, 9.5)):
        a.round("GREEN", back, w + at_, 6.4, 53 - .7 * (s > 0) * 4, 54 - .7 * (s > 0) * 4, 6.2, 9)
        a.round("GREEN", back, w + at_, 3.8, 54 - .7 * (s > 0) * 4, 57.6 - .7 * (s > 0) * 4, 3.2, 9)
    for s in (-1, 1):
        mug(a, 27, w + s * 7, top, "GOLD", 90 * s)

    # Mule Kick: he can finally carry it all
    w = SEATS[3]
    for elbow, hand, drink in (((5, w + 14, 36), (13, w + 13, 50), "RED"), ((5, w - 14, 36), (13, w - 13, 52), "GREEN"), ((6, w + 2, 44), (10, w - 1, 62), "GOLD")):
        arm(a, (back + 2, w + (elbow[1] - w) * .35, 43), elbow, hand)
        mug(a, hand[0] + 3, hand[1], hand[2] - 3, drink, 180)

    # Stamin-Up: he went to stretch his legs
    w = SEATS[4]
    a.model("p7_stool_round_wood", -14, w - 2, 7, (0, 40, 90))
    b = turned(a, 26, w, 60)
    b.rod("PLANK", (0, -4, top + 3.4), (0, 4, top + 3.4), 3.3)
    a.round("GOLD", 32, w - 6, 5, top, top + .6, 5, 9)
    rng, n = random.Random(1388), 46
    for k in range(n):
        t, s = 2 * pi * k / n, -1 if k % 2 else 1
        r = 1 + s * .035 + rng.uniform(-.01, .01)
        b = turned(a, 12 + 72 * r * sin(t), 128 * r * cos(t), 0)
        x, y = b.spot(0, 0)
        c = on(x, y, (b.nx * 72 * cos(t) - b.tx * 128 * sin(t), b.ny * 72 * cos(t) - b.ty * 128 * sin(t)), a.tag)
        c.loft("DOOR_WOOD", (-4.6, 4.8, -1.7, 1.7), (-4.2, 4.4, -1.4, 1.4), 0, .7)
    b = turned(a, 74, 74, 100)  # one of his boots gave up
    b.loft("FUR", (-4, 8, -2.4, 2.4), (-4, 3, -2, 2), .5, 5)
    b.round("FUR", -1.4, 0, 2.6, 4, 12, 3, 7)

    # Where they signed up
    for w in (-52, 52):
        a.box("BEAM", -24, -20, w - 2, w + 2, 0, 122 if w < 0 else 92)
    label(a, ("TESTERS WANTED", "FREE DRINKS"), 0, 66, 7.4, -20, 90, 56)
    a.rod("BEAM", (-22, -52, 118), (4, -52, 118), 1.6)
    a.rod("BEAM", (-22, -52, 104), (-8, -52, 117), 1.3)
    x, y = a.spot(0, -52)
    _lantern(x, y, a.z + 117, a.tag)


# --- Around the edge ----------------------------------------------------------------------------

def _rack():
    """Ready to go out. The labels are honest, which is why they come off before a guard sees them."""
    a = RACK
    keg_rack(a, 5, 42, -62, 62, 3)
    for k, (w, line) in enumerate(((40, "MILD"), (0, "LOUD"), (-40, "RUN"))):
        b = turned(a, 48.5, w, (-3, 2, -4)[k])
        label(b, (line,), 0, 49, 6.4, 0, 100 + k, 15)
        b.rod("LINEN", (.6, -8, 61), (-3, 0, 66), .5)
        b.rod("LINEN", (.6, 8, 61), (-3, 0, 66), .5)
    for d in (12, 32):
        a.box("PLANK", d - 9, d + 9, -60, 60, 71, 73)
    goat(a, 24, 10, 73, 62)
    a.block("goat", 4, 46, -62, 62, 122)
    tun(a, 22, -84, 11.5, 27, "TONIC")
    a.block("open barrel", 8, 36, -98, -70)
    b = on(*a.spot(64, -20), N, a.tag)  # labels the goat didn't finish
    for d, w, turn in ((0, 0, 20), (9, -22, 130), (-8, 26, 75), (4, 44, 10)):
        c = turned(b, d, w, turn)
        c.box("PLANK", -4, 4, -7, 6, 0, .9)
        c.box("LINEN", -3.4, 3.4, -6.2, 5.2, .9, 1.5)


def _spill():
    """A barrel fell over by the garden in spring. Nobody has been brave enough to pick the cabbage."""
    a = SPILL
    cabbage(a, 4, 0, -3, 7.4)
    for k in range(7):
        t = 2 * pi * k / 7
        b = turned(a, 4, 0, 360 / 7 * k)
        b.loft("GREEN", (18, 47, -15, 15), (26, 50, -8, 8), -1, 13 + 3 * (k % 2))
        b.rod("HERB", (20, 0, 6), (48, 0, 15 + 3 * (k % 2)), 1)
    a.block("cabbage", -38, 46, -40, 40, 66)
    a.model("p7_barrel_vintage_wood", 4, 68, 11, (90, 60, 0), .9)
    puddle(a, 32, 58, 17, seed=7)
    a.block("barrel", -10, 38, 50, 84)
    for d, w, kind, size in ((46, 60, "tall daisy", 3.6), (14, 94, "lupine", 3.8), (40, 82, "tall daisy", 3), (-16, 52, "lupine", 3.2), (-26, -54, "tall daisy", 3.3)):
        plant(a, kind, d, w, 0, 40 * size, size)
    sign(a, 52, -42, ("DO NOT", "WATER"), 5, 16, 20)
    a.block("sign", 46, 56, -62, -22, 44)


def _leeches():
    """Take one from the left. Put it back on the right."""
    a = LEECHES
    for w, line in ((24, "NEW"), (-24, "USED")):
        tun(a, 0, w, 14, 21, "WATER" if line == "NEW" else "RED")
        flat(a, "PLANK", [(w - 9.6, 8), (w + 9.6, 8), (w + 9.6, 16), (w - 9.6, 16)], 13.4, 15)
        board(a, 15, w - 9.2, w + 9.2, 8.4, 15.6)
        words(a, line, w, 9.7, 4.4, 15.4, "SOOT", 120 + len(line))
        for k in range(5 if line == "NEW" else 3):
            t, fat = 1.3 * k + w, .8 if line == "NEW" else 1.8
            a.rod("SOOT", (7 * cos(t), w + 7 * sin(t), 22), (7 * cos(t) + 3.6, w + 7 * sin(t) + 2, 22.4), fat)
    a.rod("SOOT", (15, 30, 21), (16.6, 31, 14), 1)   # one is leaving
    sign(a, -20, 0, ("LEECHES",), 8, 40, 36)
    a.block("leeches", -24, 17, -42, 42, 56)


def _signpost():
    """Patients go in on the left and come out in the graveyard, which is through the arch."""
    a = POST
    a.round("PLINTH", 0, 0, 9, 0, 6, 7, 8)
    a.box("BEAM", -3, 3, -3, 3, 5, 112)
    a.round("RIDGE", 0, 0, 4.4, 112, 118, .8, 8)
    for z, line, way in ((95, "PATIENTS", -1), (78, "CURED", -1), (61, "TONICS", 1)):
        end = [(-30, z), (26, z), (37, z + 6.5), (26, z + 13), (-30, z + 13)]
        flat(a, "PLANK", [(w * way, h) for w, h in end], 3, 4.6)
        board(a, 4.6, *((-29, 27) if way > 0 else (-27, 29)), z + .8, z + 12.2)
        words(a, line, 1 * way, z + 3, 6.6, 5.2, "RED", 130 + z)
    a.block("post", -8, 8, -8, 8, 118)
    a.model("p7_sweep_broom_rustic", -7, 5, 0, 200)


# --- Under the balcony ----------------------------------------------------------------------------

def _desk():
    """Where he wrote the labels. These ones didn't get past Lord Snogomir."""
    a = DESK
    table(a, 8, 36, -34, 34)
    a.model("p7_stool_round_wood", 50, 4, 0, 30)
    label(a, ("NOT POISON",), 0, 46, 5.6, 2, 140, 32)
    label(a, ("SORRY",), 14, 34.6, 5.2, 2, 141, 15)
    b = turned(a, 24, -6, 12)
    b.box("PLANK", -5, 5, -12, 12, 31, 32.2)
    b.box("LINEN", -4.4, 4.4, -11.4, 11.4, 32.2, 32.8)
    for k in range(4):  # a stack of blank ones
        c = turned(a, 20, 22, 9 * k - 12)
        c.box("PLANK", -5, 5, -8, 8, 31 + 1.5 * k, 32.3 + 1.5 * k)
    a.round("RIDGE", 29, -20, 2.6, 31, 35, 2.9, 7)
    a.round("RED", 29, -20, 2.3, 35, 35.6, 2.3, 7)
    a.rod("LOG", (29, -20, 33), (25, -24, 43), .5)
    jug(a, 15, -25, 31)
    candles(a, 30, 29, 31)
    a.block("desk", -2, 38, -37, 37)
    a.model("p7_cai_basket_reed_c", 22, -46, 0, 15, .8)


def _waiting():
    """He'll be with them soon."""
    a = WAITING
    bench(a, 8, 26, -46, 46)
    for w, turn in ((24, -8), (-16, 14)):
        dead(a, 16, w, 18, turn)
        a.loft("GREEN" if w > 0 else "FUR", (9, 34, w - 10, w + 10), (12, 31, w - 7, w + 7), 18, 25)   # a blanket over their knees
        a.loft("GREEN" if w > 0 else "FUR", (29, 36, w - 11, w + 11), (27, 33.6, w - 9.6, w + 9.6), 3, 21)
    label(a, ("SOON",), 4, 43, 6.6, 2, 150)
    c = turned(a, 31, -16, 14)
    c.box("PLANK", 0, 1, -5, 5, 26, 36)
    words(c, "2", 0, 28, 6, 1, "RED", 151)
    c = turned(a, 31, 24, -8)
    c.box("PLANK", 0, 1, -5, 5, 26, 36)
    words(c, "1", 0, 28, 6, 1, "RED", 152)
    a.block("bench", -2, 38, -50, 50)
    a.model("p7_basket_wood_round_tall_01", 20, 54, 0, 0, .8)


def _cots():
    """The ones who needed a lie down."""
    a = COTS
    for w, cloth, line in ((29, "RED", "RESTING"), (-29, "GREEN", "BLOOMING")):
        cot(a, 6, 78, w - 17, w + 17, cloth)
        a.model("p7_skulls_bones_head_02", 17, w, 22, (-60, 0, 0))
        a.loft(cloth, (26, 74, w - 9, w + 9), (30, 70, w - 5, w + 5), 19, 27)
        label(a, (line,), w, 46, 5, 2, 160 + len(line))
        for s in (-1, 1):  # their feet
            a.rod("LIME", (70, w + s * 4, 24), (77, w + s * 5, 27), 1.1)
    for k, (d, w) in enumerate(((36, -33), (44, -24), (51, -33), (58, -27), (65, -32), (20, -36))):  # he didn't need the soil after all
        plant(a, "lupine" if k % 2 else "tall daisy", d, w, 24 if k < 5 else 20, 70 * k, .95)
    a.model("p7_ven_old_wood_bucket_01", 66, 0, 0, 20, .8)
    a.block("cots", -2, 80, -48, 48, 44)
    TORCHES.append(("infirmary", *a.spot(0, 0), a.z, 76))


def make():
    if made:
        return  # tools/scene.py loads tools/layout.py a second time
    made.append(True)
    for part in (_still, _testers, _rack, _spill, _leeches, _signpost, _desk, _waiting, _cots):
        part()
