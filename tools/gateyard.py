"""The South Gate Yard: the night everybody tried to leave at once, and the toll-keeper still wanted his money.

Lord Slavomil had himself put up in stone in the middle of the yard. When the bell rang and the dead came up, people loaded
their carts and ran for the gate. Matous the toll-keeper has been dead for years. He opened his booth anyway. Nobody could
pay, so the carts are still here, and so is everything he took instead.

It works like tools/rooftop.py. tools/layout.py calls make() once. Everything is measured from the wall behind it.
"""
import random
from math import cos, hypot, pi, radians, sin

import castle as C
from forge import disc, paper, tun, write
from gallery import flat, hoop
from hall import E, N, S, W, at, banner, bell_sign, goblet, jug, little_bell, loaf, plate, shield, spears
from rooftop import pigeon, pillow, sign, slab
from tombs import turned
from village import FIRES, TORCHES, WALLS, At, bench, candles, chair, chest, flared_roof
from walks import _lantern

FLOOR = 64
made = []


def on(x, y, out, tag, floor=FLOOR):
    long = hypot(*out)
    return at(x, y, (round(out[0] / long, 5), round(out[1] / long, 5)), tag, floor)


STATUE = on(0, -1120, N, "Statue")                  # he looks at his own front door
CRASH = on(146, -1126, (.26, .966), "Crashed cart")
TOLL = on(196, -1496, N, "Toll booth")
PRICES = on(312, -1424, (-.12, .99), "Prices")
GOODS = on(250, -1648, N, "Taken for toll")
PILLORY = on(412, -1648, N, "Pillory")
GUARDS = on(580, -1461.6, (-.4195, .9077), "Guardhouse bench")
TRAIN = on(768, -1262, W, "Training yard")
QUEUE = on(-300, -1496, N, "Carts")
BELLS = on(-768, -1254, E, "Bell stall")
PIES = on(-768, -1400, E, "Pie stall")
HAY = on(-640, -1592.5, (.42, .908), "Hay")
NOTICES = on(490, -512, S, "Notices")
GUN_SIDE = on(-418, -512, S, "Barrels by the castle")


# --- Small things -----------------------------------------------------------------------------

def words(a, line, w, z, size, d, stuff="RED", seed=1):
    """Lettering with its middle at w."""
    wide = sum(.7 if c in "I.!" else .9 for c in line) * size - size * .23
    write(a, line, w + wide / 2, z, size, d, stuff, max(.7, size * .14), seed)


def up(a, d, w, z, turn=0):
    """A ruler that stands on top of something."""
    b = turned(a, d, w, turn)
    return At(b.x, b.y, (b.nx, b.ny), b.z + z, b.tag)


def cart_wheel(a, c, u, v, r):
    """A wheel with its middle at c. u and v are the two ways it's flat in."""
    hoop(a, "BEAM", c, u, v, r, 1.6, 12)
    spot = lambda t, q: tuple(m + (cos(t) * p + sin(t) * s) * q for m, p, s in zip(c, u, v))
    for k in range(4):
        a.rod("BEAM", spot(pi / 4 * k, r), spot(pi / 4 * k + pi, r), 1.1)
    n = tuple(u[i - 2] * v[i - 1] - u[i - 1] * v[i - 2] for i in range(3))
    a.rod("DOOR_WOOD", tuple(m - 3 * q for m, q in zip(c, n)), tuple(m + 3 * q for m, q in zip(c, n)), 3.4)


def cart(a, d, w, half=50, turn=0):
    """A two-wheeled cart. Its shafts point along the wall, to +w. Gives back a ruler that stands on its boards."""
    b = turned(a, d, w, turn)
    b.box("PLANK", -23, 23, -half, half, 30, 32, "w")
    for s in (-1, 1):
        b.rod("BEAM", (s * 20, -half - 3, 28), (s * 20, half, 28), 2.2)
        b.rod("BEAM", (s * 20, half, 28), (s * 15, half + 46, 3), 2)
        for k in range(5):
            m = -half + 3 + (2 * half - 6) * k / 4
            b.rod("BEAM", (s * 23, m, 27), (s * 27, m, 52), 1.2)
        b.box("PLANK", *sorted((s * 23.6, s * 25)), -half, half, 34, 41, "w")
        b.box("PLANK", *sorted((s * 25, s * 26.4)), -half, half, 44, 51, "w")
        cart_wheel(b, (s * 31, -4, 22), (0, 1, 0), (0, 0, 1), 22)
    b.rod("BEAM", (-34, -4, 22), (34, -4, 22), 2.2)
    b.box("PLANK", -22, 22, -half - 1.4, -half, 32, 44)
    b.rod("BEAM", (0, half - 8, 29), (4, half - 2, 0), 1.6)  # a prop, so that it stands level without a horse
    return At(b.x, b.y, (b.nx, b.ny), b.z + 32, b.tag)


def cabbage(a, d, w, z=0, k=1.0):
    a.round("GREEN", d, w, 3 * k, z, z + 2.4 * k, 5 * k, 7)
    a.round("HERB", d, w, 5 * k, z + 2.4 * k, z + 5.4 * k, 4.6 * k, 7)
    a.round("GREEN", d, w, 4.6 * k, z + 5.4 * k, z + 8 * k, 1.8 * k, 7)


def coins(a, d, w, z, n, stuff="BRASS"):
    for k in range(n):
        a.round(stuff, d + .3 * (k % 2), w - .3 * (k % 3), 1.7, z + .8 * k, z + .8 * k + .6, 1.7, 7)


def fire_basket(a, d, w, tag):
    for k in range(3):
        t = radians(90 + 120 * k)
        a.rod("IRON", (d + cos(t) * 13, w + sin(t) * 13, 0), (d + cos(t) * 7, w + sin(t) * 7, 30), 1.1)
    a.round("IRON", d, w, 9, 25, 37, 14, 8)
    a.model("p7_log_wood_small_02", d, w, 33, 20, .7)
    a.model("p7_log_wood_small_01", d, w, 37, 110, .7)
    FIRES.append((tag, *a.spot(d, w), a.z + 41, a.yaw))


# --- The middle -------------------------------------------------------------------------------

def _statue():
    """Lord Slavomil, twice as big as he was. Somebody has tied pillows over his ears."""
    a = STATUE
    a.round("PLINTH", 0, 0, 66, 0, 8, 65, 12)
    a.round("PLINTH", 0, 0, 53, 8, 16, 52, 12)
    for half, z1, z2 in ((36, 16, 22), (31, 22, 68), (36, 68, 74)):
        a.box("STONE" if half == 31 else "PLINTH", -half, half, -half, half, z1, z2)
    flat(a, "BRASS", [(-27, 44), (27, 44), (27, 66), (-27, 66)], 31, 31.8)
    words(a, "LORD", 0, 56.5, 7.5, 31.8, "SOOT", 1)
    words(a, "SLAVOMIL", 0, 46, 7.5, 31.8, "SOOT", 2)
    flat(a, "LINEN", [(-29, 21), (28, 20), (29, 42), (-28, 43)], 31, 31.6)  # an old sheet, nailed up
    words(a, "HE WOKE", 0, 33, 7.5, 31.6, "RED", 3)
    words(a, "THEM", 0, 23, 7.5, 31.6, "RED", 4)
    z = 74  # his feet
    lime = lambda low, high, z1, z2, stuff="LIME": a.loft(stuff, low, high, z + z1, z + z2)
    lime((-14, 15, -19, 19), (-10, 10, -12, 12), 0, 46)          # his robe
    for w in (-12, -4, 4, 12):                                    # its folds
        a.rod("LIME", (15.5, w * 1.3, z + 1), (9.6, w * .8, z + 46), 1.6)
    lime((-10, 10, -12, 12), (-9, 9, -16, 16), 46, 70)
    a.box("GOLD", -10.6, 10.6, -12.6, 12.6, z + 44, z + 48)      # his belt
    lime((-9, 9, -16, 16), (-4, 4, -6, 6), 70, 77)
    lime((-18, -9, -22, 22), (-12, -7, -15, 15), 0, 72)           # his cloak
    for w in (-14, -5, 5, 14):
        a.rod("LIME", (-18, w * 1.2, z + 1), (-12, w * .85, z + 71), 1.7)
    a.round("LIME", 0, 0, 4.4, z + 76, z + 81, 4.4, 8)
    for r1, r2_, z1, z2 in ((5.4, 7.6, 79, 84), (7.6, 7.6, 84, 91), (7.6, 4.6, 91, 96)):
        a.round("LIME", 0, 0, r1, z + z1, z + z2, r2_, 10)
    slab(a, "LIME", [(6.8, z + 85), (10.4, z + 84), (6.8, z + 90)], -1.3, 1.3)  # his nose
    for s in (-1, 1):  # the moustache
        a.rod("LIME", (8, s * .6, z + 83.4), (7.4, s * 7.4, z + 81.6), 1.3)
        a.box("SOOT", 7, 7.8, *sorted((s * 1.9, s * 4)), z + 87, z + 88.4)
    a.round("GOLD", 0, 0, 7.6, z + 94, z + 97, 8, 10)             # a crown he had no right to
    for k in range(6):
        t = pi / 3 * k
        a.round("GOLD", cos(t) * 6.8, sin(t) * 6.8, 1.7, z + 97, z + 103, .3, 4)
    # One hand holds up a golden bell. The other is on his hip
    a.rod("LIME", (1, 14, z + 69), (10, 26, z + 66), 3.8)
    a.rod("LIME", (10, 26, z + 66), (13, 28, z + 92), 3.2)
    a.round("LIME", 13, 28, 3.6, z + 91, z + 97, 3, 7)
    little_bell(a, 21, 28, z + 72, 1.15, "GOLD")
    a.rod("LIME", (13, 28, z + 95), (21, 28, z + 95), 2)
    a.rod("LIME", (1, -14, z + 69), (5, -26, z + 56), 3.8)
    a.rod("LIME", (5, -26, z + 56), (8, -13, z + 47), 3.2)
    # Two pillows and a rope
    for s in (-1, 1):
        lo = lambda p, q: sorted((s * p, s * q))
        a.loft("RED", (-5, 5, *lo(7, 11)), (-8, 8, *lo(6.5, 15)), z + 77, z + 86)
        a.loft("RED", (-8, 8, *lo(6.5, 15)), (-5, 5, *lo(7, 11)), z + 86, z + 96)
    hoop(a, "FUR", (0, 0, z + 86), (1, 0, 0), (0, 1, 0), 14.6, 1.1, 12)
    # What he wears round his neck now
    a.box("PLANK", 12.4, 13.6, -17, 17, z + 48, z + 69)
    a.box("LINEN", 13.6, 14.2, -15.8, 15.8, z + 49.2, z + 67.8)
    words(a, "HIS", 0, z + 59, 7, 14.2, "RED", 5)
    words(a, "IDEA", 0, z + 50.5, 7, 14.2, "RED", 6)
    for s in (-1, 1):
        a.rod("FUR", (13, s * 15, z + 69), (4, s * 5, z + 77), .7)
    # Eggs, and one cabbage
    for w, zz, r in ((-22, 61, 3), (23, 25, 2.6), (22, 62, 2.4), (-23, 26, 2.2)):
        disc(a, "LIME", w, zz, r * 1.5, 32.3, 32.8, 9)
        disc(a, "STRAW", w - .5, zz + .5, r * .7, 32.8, 33.4, 8)
    cabbage(a, 27, -24, 74)
    # Behind him, where the people who were leaving could reach: everything that came out of the graves
    b = turned(a, 0, 0, 180)
    rng = random.Random(1388)
    for k in range(5):
        goblet(b, rng.uniform(38, 48), -22 + 11 * k, 16, ("SILVER", "BRASS")[k % 2])
    for k, (d, w, zz) in enumerate(((58, -14, 8), (57, 8, 8), (59, 22, 8), (74, -4, 0))):
        plate(b, d, w, zz, ("SILVER", "BRASS")[k % 2])
        coins(b, d + 1, w + 1, zz + 1.4, 2 + k % 3)
    for k in range(16):
        coins(b, rng.uniform(67, 84), rng.uniform(-34, 34), 0, 1, ("BRASS", "SILVER")[k % 2])
    for d, w, zz in ((44, 30, 16), (58, -30, 8), (72, 26, 0)):
        candles(b, d, w, zz)
    b.round("GOLD", 72, 12, 5, 0, 2.4, 5.4, 9)  # a small crown
    for k in range(5):
        t = 2 * pi * k / 5
        b.round("GOLD", 72 + cos(t) * 4.6, 12 + sin(t) * 4.6, 1.1, 2.4, 6, .3, 4)
    b.box("PLANK", 31, 32.2, -28, 28, 24, 62)
    b.box("LINEN", 32.2, 32.8, -26.6, 26.6, 25.4, 60.6)
    words(b, "TAKE IT", 0, 49, 9, 32.8, "RED", 7)
    words(b, "BACK", 0, 38.5, 9, 32.8, "RED", 8)
    words(b, "PLEASE", 0, 28, 7, 32.8, "RED", 9)
    WALLS.append(("Statue", [(round(66 * cos(pi / 6 * (k + .5)), 2), round(-1120 + 66 * sin(pi / 6 * (k + .5)), 2)) for k in range(12)], FLOOR, FLOOR + 176, "unseen"))


def _crash():
    """One of them took the corner too fast, and hit him."""
    a = CRASH
    a.box("PLANK", 12, 14, -54, 54, 3, 49, "w")  # the cart's floor, on its side
    for z in (7, 45):
        a.rod("BEAM", (15.5, -56, z), (15.5, 56, z), 2)
    a.rod("BEAM", (15.5, -54, 7), (17, -84, 3), 1.9)   # one shaft snapped off against the steps
    a.rod("BEAM", (15.5, -54, 45), (18, -72, 40), 1.9)
    a.rod("BEAM", (2, -86, 1.9), (26, -98, 1.9), 1.9)
    for k in range(4):
        w = -50 + 33 * k
        a.rod("BEAM", (14, w, 1.4), (-10, w, 1.4), 1.3)
        a.rod("BEAM", (14, w, 51), (-10, w, 54), 1.3)
    a.box("PLANK", -9, 11, -54, 54, 2.4, 3.8, "w")
    a.box("PLANK", -9, 2, -54, 22, 52, 53.4, "w")
    a.rod("BEAM", (21, 2, 2), (21, 2, 62), 2.2)
    cart_wheel(a, (21, 2, 59), (1, 0, 0), (0, 1, 0), 22)  # the top one is still in the air
    for k in range(3):
        a.rod("BEAM", (21, 2, 4), (21 + 21 * cos(2.1 * k), 2 + 21 * sin(2.1 * k), 3), 1.2)
    b = turned(a, 74, 96, 20)
    cart_wheel(b, (0, 0, 3.4), (1, 0, 0), (0, 1, 0), 22)  # and the other one rolled away
    for k, (d, w, z) in enumerate(((-14, -30, 0), (-22, -18, 0), (-16, -4, 0), (-26, 8, 0), (-18, 20, 0), (-20, -7, 7), (-34, -6, 0), (-44, 26, 0), (-40, -34, 0), (-62, 4, 0), (40, 40, 0), (52, -8, 0))):
        cabbage(a, d, w, z, 1 - .06 * (k % 3))
    a.model("p7_food_sack_short_burlap", -18, 40, 0, 30)
    a.model("p7_cai_basket_reed_b", -34, 44, 0, 70)
    a.block("crash", -34, 44, -88, 58, 64)


# --- The gate ---------------------------------------------------------------------------------

def _toll():
    """The booth. Matous is in it."""
    a = TOLL
    a.box("PLANK", 2, 100, -63, 63, 0, 3)
    for d in (2, 94):
        for w in (-63, 57):
            a.box("BEAM", d, d + 6, w, w + 6, 0, 106)
    a.box("PLANK", 3, 5, -57, 57, 3, 106)
    for s in (-1, 1):
        a.box("PLANK", 8, 94, *sorted((s * 59, s * 61)), 3, 106 if s < 0 else 60, "d")
    a.box("BEAM", 8, 94, 58, 62, 60, 64, "d")
    a.box("BEAM", 94, 100, -57, 57, 98, 106)
    a.box("PLANK", 95, 97, -57, 57, 3, 38)
    for w in (-38, 0, 38):
        a.box("BEAM", 97, 98.6, w - 2, w + 2, 3, 38)
    a.box("DOOR_WOOD", 82, 110, -64, 64, 38, 41.5)
    flared_roof(a, 0, 102, -64, 64, 108, 44, over=15, back=4)
    # His board hangs from the edge of the roof
    a.box("PLANK", 106, 107.6, -34, 34, 78, 98)
    a.box("LINEN", 107.6, 108.2, -32.4, 32.4, 79.6, 96.4)
    words(a, "TOLL", 0, 82, 12, 108.2, "SOOT", 10)
    for s in (-1, 1):
        a.rod("IRON", (107, s * 30, 98), (107, s * 30, 108), .8)
    # Matous, in his good hat
    k = (64, -8)
    a.round("PLANK", *k, 9, 3, 24, 9, 8)
    a.loft("FUR", (k[0] - 13, k[0] + 11, k[1] - 17, k[1] + 17), (k[0] - 8, k[0] + 7, k[1] - 14, k[1] + 14), 8, 54)
    a.loft("FUR", (k[0] - 8, k[0] + 7, k[1] - 14, k[1] + 14), (k[0] - 3, k[0] + 4, k[1] - 5, k[1] + 5), 54, 60)
    a.round("BRASS", k[0] + 7.5, k[1], 2.4, 47, 52, 1.6, 7)  # his badge
    a.rod("LIME", (k[0] + 1, k[1], 58), (k[0] + 2, k[1], 64), 1.5)
    for r1, r2_, z1, z2 in ((2.8, 3.6, 61.4, 64.5), (4.6, 6, 64.5, 68), (6, 5.4, 68, 73)):
        a.round("LIME", k[0] + 2, k[1], r1, z1, z2, r2_, 9)
    for s in (-1, 1):
        a.box("SOOT", k[0] + 7, k[0] + 8.2, *sorted((k[1] + s * 1.2, k[1] + s * 3.8)), 67, 70.2)
    a.box("SOOT", k[0] + 7.4, k[0] + 8.3, k[1] - .7, k[1] + .7, 65, 66.6)
    a.box("SOOT", k[0] + 5, k[0] + 6, k[1] - 2.4, k[1] + 2.4, 62.8, 63.5)
    a.round("RED", k[0] + 1.6, k[1], 9.5, 72, 74, 9.5, 10)
    a.round("RED", k[0] + 1.6, k[1], 6.6, 74, 79, 5, 10)
    a.rod("LINEN", (k[0], k[1] + 6, 75), (k[0] - 9, k[1] + 12, 84), .9)
    for p, q in (((66, -21, 52), (80, -27, 43.5)), ((80, -27, 43.5), (95, -22, 43)), ((66, 5, 52), (84, 12, 47)), ((84, 12, 47), (99, 9, 46))):
        a.rod("LIME", p, q, 1.2)
    a.loft("LIME", (98, 103, 6, 12), (98.4, 102.6, 6.4, 11.6), 45, 46.4)  # his open hand
    for w in (6.4, 8.2, 10, 11.6):
        a.rod("LIME", (102, w, 46), (107, w + .3, 46.8), .55)
    # What's on the counter
    for j, (d, w, n) in enumerate(((98, -34, 5), (102, -38, 3), (97, -40, 7), (103, -32, 2), (96, -24, 1))):
        coins(a, d, w, 41.5, n, ("BRASS", "SILVER")[j % 2])
    a.box("DOOR_WOOD", 87, 99, 30, 48, 41.5, 51)
    a.loft("DOOR_WOOD", (87, 99, 30, 48), (90, 96, 30, 48), 51, 54)
    for w in (32, 44):
        a.box("IRON", 86.4, 99.6, w, w + 2, 41.6, 51.2)
    a.box("SOOT", 99, 99.7, 38, 40, 45, 48)
    a.box("LIME", 88, 100, 15, 27, 41.5, 42.2)
    a.rod("LINEN", (92, 24, 42), (86, 29, 52), .6)
    candles(a, 90, 54, 41.5)
    # Keys to every gate, and his rolls of parchment
    a.box("DOOR_WOOD", 5, 6.6, -48, 4, 66, 71)
    for j in range(6):
        w = -44 + 9 * j
        a.rod("BEAM", (6, w, 69), (10, w, 70), .8)
        a.rod("IRON", (9, w, 69), (9, w, 60), .7)
        a.box("IRON", 8.6, 9.4, w, w + 3, 60, 61.4)
        hoop(a, "IRON", (9, w, 71), (0, 1, 0), (0, 0, 1), 2, .5, 6)
    a.box("DOOR_WOOD", 5, 17, 12, 54, 62, 64)
    for j in range(5):
        a.rod("LINEN", (6, 17 + 7 * j, 66.4), (17, 17 + 7 * j, 66.4), 2.3)
    _lantern(*a.spot(56, 34), FLOOR + 106, "Toll booth")
    a.block("booth", -4, 110, -68, 66, 130)
    # The pole he lifts when you've paid
    b = on(124, -1352, N, "Toll pole")
    b.box("BEAM", -5, 5, -5, 5, 0, 48)
    b.rod("IRON", (-6.5, 0, 44), (6.5, 0, 44), 1.6)
    lean, n = radians(128), 9
    at_ = lambda q: (0, cos(lean) * q, 44 + sin(lean) * q)
    for j in range(n):
        b.rod(("RED", "LINEN")[j % 2], at_(-26 + 21 * j), at_(-26 + 21 * (j + 1)), 2.6)
    b.loft("STONE", (-6, 6, 9, 23), (-5, 5, 10, 22), 13, 27)
    b.block("post", -7, 7, -8, 22, 60)


def _prices():
    """What he charges. It's what the doors of this yard really cost: see DOORS in tools/layout.py."""
    a = PRICES
    for s in (-1, 1):
        a.box("BEAM", -4, 0, *sorted((s * 42, s * 47)), 0, 100)
    a.box("PLANK", 0, 1.6, -50, 50, 26, 97)
    a.box("LINEN", 1.6, 2.2, -47.5, 47.5, 28.5, 94.5)
    words(a, "PAY HERE", 0, 81, 10, 2.2, "RED", 11)
    a.box("SOOT", 2.2, 2.8, -42, 42, 76.6, 77.6)
    for j, (what, cost) in enumerate((("CASTLE", "750"), ("YARDS", "1000"), ("LEAVING", "1250"))):
        z = 65 - 11.5 * j
        write(a, what, 43, z, 7.5, 2.2, "SOOT", 1, 12 + j)
        write(a, cost, -43 + len(cost) * 6.75 - 1.7, z, 7.5, 2.2, "SOOT", 1, 15 + j)
    words(a, "THE DEAD PAY TOO", 0, 31, 6, 2.2, "RED", 18)
    flat(a, "SHINGLE", [(-56, 95), (0, 108), (0, 112), (-56, 99)], -8, 8)
    flat(a, "SHINGLE", [(56, 95), (56, 99), (0, 112), (0, 108)], -8, 8)
    a.block("board", -8, 8, -52, 52, 96)


def _goods():
    """Nobody had that much money with them, so he took other things."""
    a = GOODS
    a.block("behind the booth", 0, 150, -122, 14, 70)
    TORCHES.append(("taken for toll", 338, -1642, FLOOR, 88))
    a.block("heap", 0, 74, 14, 118, 60)
    chest(a, 20, 46, 20, 64)
    chest(up(a, 33, 42, 20, 12), -11, 11, -19, 19, 17)
    chair(a, 58, 84, 1)
    chair(up(a, 24, 86, 0, 30), 0, 0, -1)
    for j, (d, stuff) in enumerate(((8, "RED"), (17, "GREEN"), (12, "FUR"))):  # rolled-up carpets
        a.rod(stuff, (d, -20 + 4 * j, 5 + 7 * (j == 2)), (d + 2, 112 - 9 * j, 5 + 7 * (j == 2)), 4.6)
    cart_wheel(a, (11, 104, 23), (0, 1, 0), (.3, 0, .954), 22)
    for w in (-6, 9):  # a ladder
        a.rod("BEAM", (34, w, 0), (3, w, 104), 1.6)
    for j in range(8):
        t = (j + .8) / 8.6
        a.rod("BEAM", (34 - 31 * t, -6, 104 * t), (34 - 31 * t, 9, 104 * t), .9)
    a.model("p7_barrel_vintage_wood", 60, -2, 0, 40)
    b = turned(a, 100, -20, 8)  # a crate of somebody's geese. They got out
    for d in (-16, 13):
        for w in (-20, 17):
            b.box("BEAM", d, d + 3, w, w + 3, 0, 28)
    for z in (0, 26):
        b.box("PLANK", -16, 16, -20, 20, z, z + 2)
    for j in range(6):
        b.rod("LOG", (15, -14 + 5.6 * j, 2), (15, -14 + 5.6 * j, 26), .8)
    # A wooden leg, on top of everything
    b = up(a, 33, 42, 37, 65)
    b.round("PLANK", 0, -4, 4.6, 0, .1 + 4, 5, 8)
    b.rod("DOOR_WOOD", (0, -6, 4), (0, 12, 4), 3)
    b.rod("BEAM", (0, 12, 4), (0, 24, 4), 1.5)
    for w in (-5, 4):
        b.box("FUR", -3.6, 3.6, w, w + 1.6, .6, 7.6)
    paper(a, 52, 62, 34, 41, 47.6, .6)
    sign(a, 76, 62, ("TAKEN", "FOR TOLL"), 8, 22, 38)
    # His own small bed of straw, a sack of coins, and two tall wardrobes behind the booth
    for w in (-108, -62):
        a.box("DOOR_WOOD", 6, 34, w, w + 42, 3, 92)
        a.box("BEAM", 4, 36, w - 2, w + 44, 92, 96)
        a.box("BEAM", 4, 36, w - 1, w + 43, 0, 3)
        for s in (2, 22):
            a.box("PLANK", 34, 35.4, w + s, w + s + 18, 8, 88)
        a.rod("IRON", (35.4, w + 18, 46), (35.4, w + 18, 52), .8)
    a.model("p7_food_sack_tall_fabric", 62, -60, 0, 30)
    a.model("p7_food_sack_short_burlap", 66, -88, 0, 120)


def _pillory():
    """For people who said what everybody thought."""
    a = PILLORY
    a.box("PLANK", 48, 108, -40, 40, 8, 11)
    for d in (50, 101):
        a.box("BEAM", d, d + 5, -39, 39, 0, 8)
    for s in (-1, 1):
        a.box("BEAM", 74, 81, *sorted((s * 30, s * 37)), 11, 76)
    a.box("DOOR_WOOD", 75, 80, -30, 30, 48, 57.5)
    a.box("DOOR_WOOD", 75, 80, -30, 30, 58, 67)
    for w, r in ((0, 5.6), (-17, 2.8), (17, 2.8)):
        disc(a, "SOOT", w, 57.8, r, 80, 80.6, 10)
    a.box("IRON", 80, 81, 24, 29, 52, 64)
    a.box("PLANK", 78, 79.4, -36, 36, 78, 101)
    a.box("LINEN", 79.4, 80, -34.6, 34.6, 79.4, 99.6)
    words(a, "HE SAID IT", 0, 90.5, 7, 80, "RED", 19)
    words(a, "WAS LOUD", 0, 81, 7, 80, "RED", 20)
    for j, (d, w) in enumerate(((118, 20), (114, -22), (124, -4))):
        cabbage(a, d, w, 0, .9)
    for w in (-14, 16):
        a.round("LINEN", 96, w, 2.4, 11, 11.6, 3, 8)
        a.round("GOLD", 96, w, 1.4, 11.6, 12.2, 1.2, 7)
    a.block("pillory", 0, 110, -44, 62, 70)


# --- The guards -------------------------------------------------------------------------------

def _dummy(a, d, w, turn, head, chest_sign):
    """Somebody made of straw, to hit."""
    b = turned(a, d, w, turn)
    b.rod("BEAM", (0, 0, 0), (0, 0, 62), 2.2)
    b.rod("BEAM", (0, -24, 48), (0, 24, 48), 1.6)
    for s in (-1, 1):
        b.rod("BEAM", (0, s * 12, 0), (0, 0, 14), 1.4)
        b.rod("STRAW", (0, s * 22, 48), (0, s * 30, 47), 3)
    b.loft("FUR", (-7, 7, -9, 9), (-9, 9, -13, 13), 22, 36)
    b.loft("FUR", (-9, 9, -13, 13), (-5, 5, -10, 10), 36, 54)
    b.loft("STRAW", (-8, 8, -11, 11), (-7, 7, -9, 9), 17, 22)
    hoop(b, "LINEN", (0, 0, 35), (1, 0, 0), (0, 1, 0), 13, .9, 10)
    if chest_sign:
        bell_sign(b, 8, 0, 34, .6, "RED", 1.6)
    if head:
        b.round("LINEN", 0, 0, 4, 55, 59, 6, 8)
        b.round("LINEN", 0, 0, 6, 59, 66, 5, 8)
        b.round("SILVER", 0, 0, 7, 64, 68, 6.4, 9)
        b.round("SILVER", 0, 0, 6.4, 68, 73, 1, 9)
        for s in (-1, 1):
            b.box("SOOT", 5.4, 6.4, *sorted((s * 1.4, s * 3.2)), 61, 62.6)
    else:  # his head has come off
        b.round("LINEN", 26, 16, 4, 0, 4, 6, 8)
        b.round("LINEN", 26, 16, 6, 4, 10, 3.6, 8)
        b.rod("SILVER", (1, -3, 62), (-3, 3, 30), .8)
        b.rod("SILVER", (2, -5, 72), (1, -3, 62), 1)
        b.rod("GOLD", (-2, -6, 69), (4, -2, 68.4), .9)
    return b


def _training():
    a = TRAIN
    spears(a, -48, 22, 6)
    shield(a, 0, 42, 40, "RED", "bell")
    shield(a, 0, 74, 40, "GREEN", "band")
    b = _dummy(a, 78, -52, -12, True, True)
    shield(turned(b, 8, -22, 8), 0, 0, 26, "RED", "cross")
    _dummy(a, 74, 52, 14, False, False)
    # A target on an arm that swings round and hits you, if you're slow
    c = turned(a, 104, 2, 24)
    c.box("BEAM", -3.5, 3.5, -3.5, 3.5, 0, 82)
    for s in (-1, 1):
        for d, w in ((18, 0), (0, 18)):
            c.rod("BEAM", (s * d, s * w, 1), (s * d * .12, s * w * .12, 22), 1.6)
    c.round("IRON", 0, 0, 4, 82, 85, 4, 8)
    c.box("BEAM", -2.5, 2.5, -44, 44, 85, 90, "w")
    shield(turned(c, 3, -40, 0), 0, 0, 62, "GREEN", "bell")
    c.rod("FUR", (0, 41, 85), (0, 41, 74), .8)
    c.round("FUR", 0, 41, 3, 56, 60, 6.4, 8)
    c.round("FUR", 0, 41, 6.4, 60, 70, 5, 8)
    c.round("FUR", 0, 41, 5, 70, 75, 1.2, 8)
    a.block("dummies", 0, 96, -78, 78, 72)
    a.block("swinging target", 96, 122, -18, 22, 84)
    for k in range(9):
        rng = random.Random(k)
        turned(a, rng.uniform(60, 140), rng.uniform(-80, 80), rng.uniform(0, 180)).loft("STRAW", (-7, 7, -2, 2), (-5, 5, -1, 1), 0, .9)


def _guards():
    """By the guardhouse: a warm place to sit, and a game nobody finished."""
    a = GUARDS
    bench(a, 6, 19, -92, -36)
    pillow(a, 13, -80, 18, 90, .8)
    fire_basket(a, 46, -66, "Guards' fire")
    a.model("p7_barrel_vintage_wood", 20, 48, 0, 20)
    a.model("p7_stool_round_wood", 48, 52, 0, 0)
    for d, w in ((16, 44), (22, 51)):
        a.box("LIME", d, d + 2, w, w + 2, 32.8, 34.8)
    jug(a, 24, 43, 32.8)
    coins(a, 15, 52, 32.8, 3)
    a.block("bench", 0, 62, -96, -32, 50)
    a.block("barrel", 0, 58, 34, 64, 40)


# --- The people who were leaving ------------------------------------------------------------------

def _carts():
    """The queue for the gate. Nobody has moved for weeks."""
    a = QUEUE
    b = cart(a, 42, 64, 48, -2)
    b.box("DOOR_WOOD", -17, 17, 12, 44, 0, 20)  # a chest, with a bed on top of it
    for w in (16, 36):
        b.box("IRON", -17.6, 17.6, w, w + 3, 0, 20.4)
    b.box("BEAM", -19, 19, -44, 8, 0, 9)
    b.loft("LINEN", (-20, 20, -44, 9), (-18, 18, -42, 7), 9, 16)
    b.loft("GREEN", (-20.6, 20.6, -30, 9.6), (-18.6, 18.6, -28, 7.6), 12, 17)
    pillow(b, 0, -36, 16, 0, .9)
    b.loft("LINEN", (-15, 15, 11, 45), (-12, 12, 14, 42), 20, 27)
    chair(up(b, 2, 27, 26, 150), 0, 0, 1)
    chair(up(b, -4, -10, 17, 20), 0, 0, -1)
    b.rod("RED", (21, -46, 24), (19, 44, 27), 4.4)  # a rug
    for w in (-20, 30):
        b.rod("FUR", (-25, w, 14), (0, w, 33), .7)
        b.rod("FUR", (0, w, 33), (25, w, 14), .7)
    b.model("p7_ven_old_wood_bucket_01", 31, 36, -22, 40)
    b.model("p7_cai_basket_reed_b", -8, -34, 16, 10)
    a.block("first cart", 0, 84, 6, 168, 84)
    c = cart(a, 44, -116, 48, 3)
    for name, d, w, z, turn in (("p7_food_sack_tall_fabric", -8, -32, 0, 20), ("p7_food_sack_short_burlap", 9, -30, 0, 200), ("p7_barrel_vintage_wood_sml", -9, 28, 0, 40), ("p7_barrel_vintage_wood_sml", 10, 32, 0, 90),
                                ("p7_cai_basket_reed_b", 9, 2, 0, 70), ("p7_food_sack_short_burlap", -9, 0, 0, 100)):
        c.model(name, d, w, z, turn)
    c.rod("LOG", (-20, -40, 46), (-19, 44, 40), 1)  # a washing line's worth of brooms
    c.rod("STRAW", (-19, 44, 40), (-19, 54, 39), 2.6)
    # A cradle, tied on behind
    c.loft("DOOR_WOOD", (-10, 10, -62, -51), (-12, 12, -66, -50), 2, 12)
    c.loft("LINEN", (-10, 10, -64, -52), (-8, 8, -62, -53), 12, 14)
    a.block("second cart", 0, 84, -184, 6, 74)
    for k in range(3):  # they've been here long enough for a fire
        t = 2 * pi * k / 3
        a.round("STONE", 112 + cos(t) * 11, -96 + sin(t) * 11, 4, 0, 4, 3, 6)
    a.round("SOOT", 112, -96, 8, 0, .8, 7, 8)
    a.model("p7_log_wood_small_01", 112, -96, .8, 40, .6)


def _stall(a, cloth):
    for d, high in ((8, 106), (80, 84)):
        for w in (-54, 54):
            a.rod("BEAM", (d, w, 0), (d, w, high), 2.4)
    a.rod("BEAM", (80, -58, 83), (80, 58, 83), 2)
    a.rod("BEAM", (8, -58, 105), (8, 58, 105), 2)
    for k in range(8):  # a striped awning
        w = -60 + 15 * k
        stuff = (cloth, "LINEN")[k % 2]
        slab(a, stuff, [(4, 108), (92, 83), (92, 84.4), (4, 109.4)], w, w + 15)
        flat(a, stuff, [(w, 84), (w + 15, 84), (w + 12, 75), (w + 7.5, 73), (w + 3, 75)], 91.6, 92.4)
    a.box("PLANK", 50, 82, -52, 52, 32, 35)
    a.box("PLANK", 52, 54, -50, 50, 3, 32)
    a.box("LINEN", 82, 82.8, -52, 52, 5, 35.4)
    for w in (-50, 46):
        a.box("BEAM", 76, 80, w, w + 4, 0, 32)
    a.block("stall", 0, 86, -60, 60, 88)


def _bell_stall():
    """Everybody would want one to take home."""
    a = BELLS
    TORCHES.append(("between the stalls", -762, -1327, FLOOR, 84))
    _lantern(*a.spot(46, 0), FLOOR + 97, "Bell stall")
    _stall(a, "RED")
    words(a, "BELLS", 0, 13, 14, 82.8, "RED", 21)
    for row, size in enumerate((.34, .46, .6)):
        for k in range(8 - row * 2):
            little_bell(a, 76 - 9.5 * row, -40 + (80 / (7 - row * 2)) * k, 35, size, ("BRASS", "SILVER", "BRASS")[row])
    for k in range(6):
        w = -42 + 16.8 * k
        a.rod("LINEN", (80, w, 82), (80, w, 74), .5)
        little_bell(a, 80, w, 65, .4)
    sign(on(-702, -1172, (.96, .28), "Bell stall"), 0, 0, ("NO", "REFUNDS"), 8, 26, 32)
    a.block("sign", 50, 76, -98, -60, 50)


def _pie_stall():
    """Dorota the cook's. The pigeons on the roof have told these ones."""
    a = PIES
    _stall(a, "GREEN")
    words(a, "MEAT PIE", 0, 20, 12, 82.8, "RED", 22)
    words(a, "DO NOT ASK", 0, 8, 7.5, 82.8, "SOOT", 23)
    for k in range(9):
        d, w = 74 - 14 * (k % 2), -40 + 9.6 * k
        a.round("DOOR_WOOD", d, w, 5, 35, 38, 6.4, 9)
        a.round("FUR", d, w, 6, 38, 40, 3.4, 9)
        a.box("SOOT", d - 1.8, d + 1.8, w - .5, w + .5, 39.6, 40.5)
    for d, w, turn in ((68, 30, 200), (40, -30, 20), (38, 6, 100), (42, 34, 60)):
        pigeon(a, d, w, 0, turn, ("LEAD", "LIME")[w > 0])
    candles(a, 60, -47, 35)
    jug(a, 62, 46, 35)
    for w in (-34, 0, 34):  # bunches of herbs, to hide the smell
        a.rod("LINEN", (44, w, 94), (44, w, 84), .5)
        a.round("HERB", 44, w, 5, 70, 84, 1.4, 6)


def _hay():
    """Hay for the horses. The horses have left."""
    a = HAY
    TORCHES.append(("hay", *a.spot(6, -8), FLOOR, 92))
    a.model("p7_hay_stack", 46, 56, 0, 90, .8)
    for d, w, z, turn in ((30, -40, 1, 0), (30, -84, 1, 6), (32, -62, 40, 2)):
        a.model("p7_hay_bale", d, w, z, turn)
    a.model("p7_farm_feed_trough_wood", 84, 0, 0, 90)
    a.model("p7_farm_tools_pitchfork", 64, -52, 1, (0, 20, 78))
    for w in (-34, 34):
        a.box("BEAM", 102, 107, w - 2.5, w + 2.5, 0, 40)
    a.rod("LOG", (104.5, -40, 37), (104.5, 40, 37), 2.4)
    a.block("hay", 0, 76, -116, 146, 60)
    a.block("trough", 76, 108, -44, 44, 44)
    hoop(a, "LINEN", (108, 16, 33), (0, 1, 0), (0, 0, 1), 4.4, .7, 8)  # a halter, still tied
    a.rod("LINEN", (107, 16, 29), (116, 22, .8), .7)


# --- By the castle ------------------------------------------------------------------------------

def _castle_side():
    """Two long banners beside the big arch, and a board for notices."""
    for s, field, mark in ((-1, "RED", "bell"), (1, "GREEN", "cross")):
        banner(on(s * 152, -863.5, (-s * .379, -.925), "Banner"), 4, 0, 78, 186, field, mark, 24)
    a = NOTICES
    a.box("BEAM", 2, 5, -45, 45, 30, 34)
    a.box("PLANK", 2, 4, -42, 42, 34, 88)
    a.box("BEAM", 2, 5, -45, 45, 88, 92)
    for s in (-1, 1):
        a.box("BEAM", 1, 5, *sorted((s * 42, s * 46)), 0, 96)
    slab(a, "SHINGLE", [(0, 100), (16, 94), (16, 96), (0, 102)], -50, 50)
    paper(a, 4, 40, 38, 85, 4, .5, "LINEN")
    for j, line in enumerate(("WANTED", "DEAF", "BELL", "RINGER")):
        words(a, line, 22, 75 - 10.5 * j, 6.2 if len(line) > 4 else 7.4, 4.6, "RED" if j == 1 else "SOOT", 24 + j)
    paper(a, -38, -4, 64, 86, 4, -.5, "LINEN")
    words(a, "LOST", -21, 76, 6.5, 4.6, "SOOT", 28)
    words(a, "ONE ARM", -21, 67, 4.8, 4.6, "SOOT", 29)
    paper(a, -37, -5, 37, 61, 4, .6, "LINEN")
    words(a, "FOUND", -21, 52, 6, 4.6, "SOOT", 30)
    words(a, "ARM", -21, 45, 5, 4.6, "SOOT", 31)
    words(a, "NOT MINE", -21, 39, 4, 4.6, "SOOT", 32)
    bench(a, 10, 23, -40, 40)
    a.block("notices", 0, 26, -50, 50, 96)
    b = GUN_SIDE
    for name, d, w, z, turn in (("p7_barrel_vintage_wood", 18, -2, 0, 20), ("p7_barrel_vintage_wood_curvy", 46, 4, 0, 90), ("p7_barrel_vintage_wood_sml", 18, -2, 32.8, 50)):
        b.model(name, d, w, z, turn)
    b.block("barrels", 0, 64, -30, 22, 50)


def make():
    if made:
        return  # tools/scene.py loads tools/layout.py a second time
    made.append(True)
    for part in (_statue, _crash, _toll, _prices, _goods, _pillory, _training, _guards, _carts, _bell_stall, _pie_stall, _hay, _castle_side):
        part()
