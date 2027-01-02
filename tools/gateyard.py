"""The South Gate Yard: the night everybody tried to leave at once, and the toll-keeper still wanted his money.

Lord Snogomir had himself put up in painted stone in the middle of the yard. When the bell rang and the dead came up, people loaded
their carts and ran for the gate. Matous the toll-keeper has been dead for years. He opened his booth anyway. Nobody could
pay, so the carts are still here, and so is everything he took instead.

It works like tools/rooftop.py. tools/layout.py calls make() once. Everything is measured from the wall behind it.
"""
import random
from math import asin, atan2, cos, degrees, hypot, pi, radians, sin

import castle as C
from forge import board, disc, paper, rule, tun, write
from gallery import flat, hoop
from hall import E, N, S, W, at, banner, bell_sign, goblet, jug, little_bell, loaf, plate, shield, spears
from rooftop import flags, pigeon, pillow, sign, slab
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
    """A weathered spoked oak & iron wheel with its middle at c. u and v are the two ways it's flat in."""
    n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    long = hypot(*n) or 1.0
    nx, ny, nz = n[0] / long, -n[1] / long, n[2] / long
    pitch = round(-degrees(asin(max(-1.0, min(1.0, nz)))), 1)
    yaw = round(degrees(atan2(ny, nx)), 1)
    a.model("zvonov_wheel", c[0], c[1], c[2], (pitch, yaw, 0), round(r / 22, 3))


def cart(a, d, w, half=50, turn=0):
    """A weathered two-wheeled handcart. Its shafts point along the wall, to +w. Gives back a ruler that stands on its boards."""
    b = turned(a, d, w, turn)
    sc = round(half / 48, 3)
    b.model("zvonov_cart", 0, 0, 0, 0, sc)
    for s in (-1, 1):
        cart_wheel(b, (s * 31 * sc, -4 * sc, 22 * sc), (0, 1, 0), (0, 0, 1), 22 * sc)
    return At(b.x, b.y, (b.nx, b.ny), b.z + 32 * sc, b.tag)


def cabbage(a, d, w, z=0, k=1.0):
    a.model("zvonov_cabbage", d, w, z, round((d * 29 + w * 41) % 360), round(k, 3))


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
    """Snogomir, the Mad King, half as big again as he was and very pleased about it. tools/statue sculpted him from his portrait."""
    a = STATUE
    a.round("PLINTH", 0, 0, 66, 0, 8, 65, 12)
    a.round("PLINTH", 0, 0, 53, 8, 16, 52, 12)
    for half, z1, z2 in ((36, 16, 22), (31, 22, 68), (36, 68, 74)):
        a.box("STONE" if half == 31 else "PLINTH", -half, half, -half, half, z1, z2)
    flat(a, "BRASS", [(-27, 44), (27, 44), (27, 66), (-27, 66)], 31, 31.8)
    board(a, 31.8, -26.8, 26.8, 44.2, 65.8, "brass")
    words(a, "LORD", 0, 56, 6.8, 31.8, "CUT", 1)
    words(a, "SNOGOMIR", 0, 46.6, 6.8, 31.8, "CUT", 2)
    board(a, 31, -29.5, 29.5, 19.5, 43.5, "sheet", .5)  # an old sheet, nailed up
    words(a, "HE WOKE", 0, 34.2, 7.2, 31.6, "RED", 3)
    words(a, "THEM", 0, 25, 7.2, 31.6, "RED", 4)
    a.model("zvonov_king_statue", 6, 2, 74)  # leaning on his sword. The paint was new once
    sign(up(a, 0, 0, 8, 50), 57, 0, ("HIS", "IDEA"), 6.5, 16, 17)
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
    board(b, 32.2, -26.6, 26.6, 25.4, 60.6)
    words(b, "TAKE IT", 0, 49, 9, 32.8, "RED", 7)
    words(b, "BACK", 0, 38.5, 9, 32.8, "RED", 8)
    words(b, "PLEASE", 0, 28, 7, 32.8, "RED", 9)
    WALLS.append(("Statue", [(round(66 * cos(pi / 6 * (k + .5)), 2), round(-1120 + 66 * sin(pi / 6 * (k + .5)), 2)) for k in range(12)], FLOOR, FLOOR + 188, "unseen"))


def _crash():
    """One of them took the corner too fast, and hit him."""
    a = CRASH
    a.model("zvonov_crashedcart", 0, 0, 0)
    cart_wheel(a, (21, 2, 59), (1, 0, 0), (0, 1, 0), 22)  # the top one is still in the air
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
    a.model("zvonov_tollbooth", 51, 0, 0)
    a.model("zvonov_counter", 96, 0, 0)
    flared_roof(a, 0, 102, -64, 64, 108, 44, over=15, back=4)
    # His board hangs from the edge of the roof (backed by zvonov_tollbooth's weathered planks)
    board(a, 107.6, -32.4, 32.4, 79.6, 96.4)
    words(a, "TOLL", 0, 82, 12, 108.2, "SOOT", 10)
    # Matous, in his good hat
    a.model("zvonov_matous", 64, -8, .5)
    # What's on the counter
    for j, (d, w, n) in enumerate(((98, -34, 5), (102, -38, 3), (97, -40, 7), (103, -32, 2), (96, -24, 1))):
        coins(a, d, w, 41.5, n, ("BRASS", "SILVER")[j % 2])
    a.model("zvonov_strongbox", 93, 39, 41.5, -10)
    a.model("p7_book_vintage_open_01", 94, 21, 41.5, 168, .85)
    a.model("zvonov_inkwell", 93, 9, 41.5, 35)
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
    b.model("zvonov_tollpole", 0, 0, 0, 0, 1.4)
    b.block("post", -7, 7, -8, 22, 60)


def _prices():
    """What he charges. It's what the doors of this yard really cost: see DOORS in tools/layout.py."""
    a = PRICES
    a.model("zvonov_priceboard", 0, 0, 0)
    board(a, 1.6, -47.5, 47.5, 28.5, 94.5)
    words(a, "PAY HERE", 0, 81, 10, 2.2, "RED", 11)
    rule(a, -42, 42, 77, 2.2)
    for j, (what, cost) in enumerate((("CASTLE", "750"), ("YARDS", "1000"), ("LEAVING", "1250"))):
        z = 65 - 11.5 * j
        write(a, what, 43, z, 7.5, 2.2, "SOOT", 1, 12 + j)
        write(a, cost, -43 + len(cost) * 6.75 - 1.7, z, 7.5, 2.2, "SOOT", 1, 15 + j)
    words(a, "THE DEAD PAY TOO", 0, 31, 6, 2.2, "RED", 18)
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
    a.model("zvonov_pillory", 78, 0, 0)
    board(a, 79.4, -34.6, 34.6, 79.4, 99.6)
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
    if head:
        b.model("zvonov_dummy", 0, 0, 0)
        b.model("zvonov_hat", .4, -.3, 66.5, (6, 12, -8), 1.08)
    else:  # his head has come off
        b.model("zvonov_dummy2", 0, 0, 0)
        b.model("zvonov_dummyhead", 26, 16, 6.2, (78, 125, -20))
        b.model("zvonov_sword", -1.5, 1.5, 31, (14, 18, -10))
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
    c.model("zvonov_quintain", 0, 0, 0)
    shield(turned(c, 3, -40, 0), 0, 0, 62, "GREEN", "bell")
    c.model("zvonov_hungsack", 0, 41, 87.5, 90)
    a.block("dummies", 0, 96, -78, 78, 72)
    a.block("swinging target", 96, 122, -18, 22, 84)
    for k in range(6):
        rng = random.Random(k + 3)
        a.model("zvonov_strawpile", rng.uniform(58, 134), rng.uniform(-76, 76), 0, round(rng.uniform(0, 360)), round(rng.uniform(.85, 1.15), 2))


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
    a.model("zvonov_stall", 0, 0, 0)
    a.model("zvonov_awningred" if cloth == "RED" else "zvonov_awninggreen", 0, 0, 0)
    board(a, 82.6, -51, 51, 6, 34.4)
    a.block("stall", 0, 86, -60, 60, 88)


def _bell_stall():
    """Everybody would want one to take home."""
    a = BELLS
    TORCHES.append(("between the stalls", -762, -1327, FLOOR, 84))
    _lantern(*a.spot(46, 0), FLOOR + 97, "Bell stall")
    _stall(a, "RED")
    words(a, "BELLS", 0, 13, 14, 83.2, "RED", 21)
    for row, size in enumerate((.34, .46, .6)):
        for k in range(8 - row * 2):
            little_bell(a, 76 - 9.5 * row, -40 + (80 / (7 - row * 2)) * k, 35, size, ("BRASS", "SILVER", "BRASS")[row])
    for k in range(6):
        w = -42 + 16.8 * k
        a.rod("LINEN", (80, w, 82), (80, w, 73.4), .5)
        little_bell(a, 80, w, 65, .4)
    sign(on(-702, -1172, (.96, .28), "Bell stall"), 0, 0, ("NO", "REFUNDS"), 8, 26, 32)
    a.block("sign", 50, 76, -98, -60, 50)


def _pie_stall():
    """Dorota the cook's. The pigeons on the roof have told these ones."""
    a = PIES
    _stall(a, "GREEN")
    words(a, "MEAT PIE", 0, 20, 12, 83.2, "RED", 22)
    words(a, "DO NOT ASK", 0, 8, 7.5, 83.2, "SOOT", 23)
    for k in range(9):
        d, w = 74 - 14 * (k % 2), -40 + 9.6 * k
        a.model("zvonov_piefinger" if k in (2, 6) else "zvonov_pie", d, w, 35, (k * 53) % 360)
    for d, w, turn in ((68, 30, 200), (40, -30, 20), (38, 6, 100), (42, 34, 60)):
        pigeon(a, d, w, 0, turn, ("LEAD", "LIME")[w > 0])
    candles(a, 60, -47, 35)
    jug(a, 62, 46, 35)
    for w in (-34, 0, 34):  # bunches of herbs, to hide the smell
        a.rod("LINEN", (44, w, 94), (44, w, 84), .5)
        a.model("zvonov_herbs", 44, w, 70, round((w + 50) * 7) % 360)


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
    """Two long banners beside the big arch, overhead pennant garlands from the feast, and a board for notices."""
    for s, field, mark in ((-1, "RED", "bell"), (1, "GREEN", "cross")):
        banner(on(s * 152, -863.5, (-s * .379, -.925), "Banner"), 4, 0, 78, 186, field, mark, 24)
    flags((-180, -860, FLOOR + 230), (-760, -1240, FLOOR + 210), 26, 1)
    flags((180, -860, FLOOR + 230), (760, -1240, FLOOR + 210), 26, 3)
    a = NOTICES
    a.model("zvonov_noticeboard", 0, 0, 0)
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
