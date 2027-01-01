"""Everything small that makes the yards and the Village look lived in: weeds and flowers between the paths, flower beds under the
windows, herb beds, clotheslines, outhouses, beehives, woodpiles, wheelbarrows, and heaps of broken things.

tools/layout.py calls make() once for the things that stand somewhere on purpose, and plant() at the end for the weeds, because
plant() has to know where every wall, house and path is. Anything up to 10 high can be walked straight through, so the beds don't
get in the way of a loop. Everything bigger has an unseen block, and stands against a wall or behind a house.
The plants are stock models. Their textures were all traced to files in the Mod Tools before they went in.
"""
import random
from math import atan2, cos, hypot, pi, radians, sin

import ground as G
from forge import tun
from gallery import flat
from gateyard import cabbage, cart_wheel, on, up, words
from hall import E, N, S, W, bell_sign
from rooftop import sign, slab
from stables import goose
from tombs import rubble, turned
from village import MODELS, WALLS

made = []

PLANTS = {
    "tuft": "p7_foliage_grass_tall_cluster_sml", "dry": "p7_foliage_grass_tall_cluster_sml_dry", "short": "p7_foliage_grass_02_small",
    "straw": "p7_foliage_grass_dry_03", "meadow": "p7_foliage_grass_flowers", "clover": "p7_foliage_plant_clover_patch_02",
    "lupine": "p7_foliage_plant_lupine_flower_single", "daisy": "p7_foliage_plant_meskel_4_yellow", "tall daisy": "p7_foliage_plant_meskel_3_yellow",
    "bellflower": "p7_cai_foliage_flower_penstemon_single", "mushroom": "p7_foliage_plant_mushroom_patch_02", "leaves": "p7_foliage_leaves_ivy_dead_64x32",
    "shrub": "p7_aqu_foliage_shrub_02",
}


# --- Small things -----------------------------------------------------------------------------

def plant(a, kind, d, w, z=0.0, turn=0, size=1.0):
    a.model(PLANTS[kind], d, w, z, turn, round(size, 2))


def grow(a, d1, d2, w1, w2, kinds, seed, every=12, z=4):
    """Plants in rough rows. kinds is [(what, how big)]: one kind for each row, over and over."""
    rng = random.Random(seed)
    rows, cols = max(1, round((d2 - d1) / every)), max(1, round((w2 - w1) / every))
    for r in range(rows):
        for c in range(cols):
            kind, size = kinds[(r + (c // 3 if len(kinds) > 2 else 0)) % len(kinds)]
            plant(a, kind, d1 + (d2 - d1) * (r + .5) / rows + rng.uniform(-2, 2), w1 + (w2 - w1) * (c + .5) / cols + rng.uniform(-2.5, 2.5), z, rng.randrange(360), size * rng.uniform(.85, 1.2))


def edging(a, d1, d2, w1, w2):
    """Soil with logs laid round it. Low enough to walk through."""
    a.loft("DIRT", (d1, d2, w1, w2), (d1 + 4, d2 - 4, w1 + 4, w2 - 4), -1, 5)
    for p, q in (((d1, w1), (d1, w2)), ((d2, w1), (d2, w2)), ((d1, w1), (d2, w1)), ((d1, w2), (d2, w2))):
        a.rod("LOG", (*p, 3), (*q, 3.4), 2.6)


def bed(a, d1, d2, w1, w2, kinds, seed, every=13):
    edging(a, d1, d2, w1, w2)
    grow(a, d1 + 5, d2 - 5, w1 + 5, w2 - 5, kinds, seed, every)


SPRING = [("lupine", 1.15), ("daisy", 1.5)]
WARM = [("tall daisy", 1.3), ("bellflower", .75)]
MIXED = [("bellflower", .8), ("daisy", 1.6), ("lupine", 1.05)]


def island(x, y, z, r, kinds, seed):
    """A round bed with field stones round it, for the bare ground between two paths."""
    a = on(x, y, N, f"Round bed {seed}", z)
    rng = random.Random(seed)
    a.round("DIRT", 0, 0, r - 2, -1, 6, r - 9, 10)
    n = round(2 * pi * r / 15)
    for k in range(n):
        t, s = 2 * pi * k / n, rng.uniform(5.4, 7.6)
        b = turned(a, r * cos(t), r * sin(t), -360 * k / n + rng.uniform(-14, 14))
        b.loft("PLINTH", (-s * .7, s * .7, -s, s), (-s * .45, s * .4, -s * .7, s * .6), -1, rng.uniform(5.5, 8.5))
    plant(a, "shrub", 0, 0, 4, seed * 40, .5)
    for k in range(round(r * .5)):
        t, far = rng.uniform(0, 2 * pi), rng.uniform(.38, .8) * r
        kind, size = kinds[k % len(kinds)]
        plant(a, kind, far * cos(t), far * sin(t), 4.5, rng.randrange(360), size * rng.uniform(.85, 1.15))


def outhouse(a, d, w, lines=(), turn=0, size=6.0):
    """A plank hut with a bell cut in its door. d is its back."""
    b, half, deep = turned(a, d, w, turn), 27, 50
    b.box("LOGS", 0, deep, -half, half, 4, 88)
    b.box("BEAM", -1.5, deep + 1.5, -half - 1.5, half + 1.5, 0, 5)
    for p in (0, deep):
        for s in (-1, 1):
            b.box("BEAM", p - 2.6, p + 2.6, *sorted((s * half - 2.6, s * half + 2.6)), 5, 88)
    b.box("BEAM", -1.5, deep + 1.5, -half - 1.5, half + 1.5, 86, 91)
    slab(b, "LOGS", [(0, 91), (deep, 91), (deep, 104), (0, 93)], -half, half)
    roof = (-9, 92), (deep + 13, 108)
    slab(b, "SHINGLE", [roof[0], roof[1], (roof[1][0], 113), (roof[0][0], 97)], -half - 8, half + 8)
    for s in (-1, 1):
        b.rod("RIDGE", (roof[0][0], s * (half + 8), 95.5), (roof[1][0], s * (half + 8), 111.5), 2.4)
    b.rod("RIDGE", (roof[1][0], -half - 8, 111), (roof[1][0], half + 8, 111), 2.2)
    b.box("DOOR_WOOD", deep, deep + 1.8, -16, 16, 6, 80)
    for z in (16, 56):
        b.box("BEAM", deep + 1.8, deep + 3, -15, 15, z, z + 5)
    b.rod("IRON", (deep + 3, 12, 44), (deep + 3, 12, 50), .8)
    bell_sign(b, deep + 1.8, 0, 65, .55, "SOOT", .6)
    b.box("PLINTH", deep + 2, deep + 20, -14, 14, -1, 3)
    if lines:
        high = len(lines) * size * 1.5 + 4
        b.box("PLANK", deep + 2, deep + 3.4, -half + 1, half - 1, 81.5, 81.5 + high)
        b.box("LINEN", deep + 3.4, deep + 4, -half + 2.2, half - 2.2, 82.5, 80.5 + high)
        for k, line in enumerate(lines):
            words(b, line, 0, 80 + high - size * 1.5 * (k + 1) + size * .3, size, deep + 4, "RED", 30 + k)
    b.block("outhouse", -2, deep + 4, -half - 3, half + 3, 110)


def clothesline(a, long, washing, high=84, d=14):
    """Posts with a rope between them. washing is [(what, where along it, what it's made of)]."""
    half, gaps = long / 2, max(1, round(long / 105))
    spots = [-half + long * k / gaps for k in range(gaps + 1)]
    for w in spots:
        a.rod("LOG", (d, w, 0), (d, w, high + 5), 2.4)
        a.rod("LOG", (d - 9, w, high), (d + 9, w, high), 1.6)
    for p, q in zip(spots, spots[1:]):
        m = (p + q) / 2
        a.rod("LINEN", (d, p, high), (d, m, high - 3.5), .5)
        a.rod("LINEN", (d, m, high - 3.5), (d, q, high), .5)
    top = high - 2
    hang = lambda stuff, shape, near=0.0: flat(a, stuff, shape, d - .5 + near, d + .5 + near)
    for what, w, stuff in washing:
        if what == "sheet":
            hang(stuff, [(w - 20, 26), (w + 20, 23.5), (w + 20, top), (w - 20, top)])
        elif what == "cloth":  # a long one, fresh from the dye
            hang(stuff, [(w - 13, 12), (w + 13, 14), (w + 13, top), (w - 13, top)])
        elif what == "robe":  # a monk's, with its hood
            hang(stuff, [(w - 15, 22), (w + 15, 22), (w + 9, top - 6), (w - 9, top - 6)])
            hang(stuff, [(w - 7, top - 6), (w + 7, top - 6), (w + 4, top + 1), (w - 4, top + 1)])
            for s in (-1, 1):
                hang(stuff, [(w + s * 9, top - 7), (w + s * 10, top - 20), (w + s * 21, top - 33), (w + s * 24, top - 25)])
            a.rod("LINEN", (d + .8, w - 11.5, 50), (d + .8, w + 11.5, 50), .9)
        elif what == "shirt":
            hang(stuff, [(w - 11, 46), (w + 11, 46), (w + 11, top), (w - 11, top)])
            for s in (-1, 1):
                hang(stuff, [(w + s * 11, 46), (w + s * 11, 55), (w + s * 21, 38), (w + s * 15, 34)])
        else:  # stockings
            for s in (-1, 1):
                hang(stuff, [(w + s * 5 - 2.4, 52), (w + s * 5 + 2.4, 52), (w + s * 5 + 2.8, top), (w + s * 5 - 2.8, top)])
                hang(stuff, [(w + s * 5 - 2.4, 48), (w + s * 5 + 7, 48), (w + s * 5 + 7, 51), (w + s * 5 - 2.4, 54)], .8)
    a.block("clothesline", d - 9, d + 9, -half - 3, half + 3, high)


def washtub(a, d, w):
    tun(a, d, w, 14, 17, "WATER")
    a.loft("LINEN", (d - 7, d + 9, w - 9, w + 6), (d - 4, d + 7, w - 5, w + 4), 16, 19.5)
    a.rod("PLANK", (d + 4, w + 2, 12), (d + 15, w + 13, 36), 1.3)
    a.block("washtub", d - 16, d + 18, w - 16, w + 16, 40)


def skep(a, d, w, z):
    """A beehive made of straw rope."""
    for r1, r2_, lo, hi in ((10.5, 12, 0, 6), (12, 11.4, 6, 12), (11.4, 9, 12, 18), (9, 4.6, 18, 22.5), (4.6, 1.5, 22.5, 25)):
        a.round("STRAW", d, w, r1, z + lo, z + hi, r2_, 10)
    for lo, r in ((5.6, 12.3), (11.7, 11.9), (17.6, 9.6)):
        a.round("FUR", d, w, r, z + lo, z + lo + 1, r, 10)
    flat(a, "SOOT", [(w - 2.6, z + .6), (w + 2.6, z + .6), (w + 1.6, z + 4.4), (w - 1.6, z + 4.4)], d + 10.4, d + 11.6)


def barrow(a, d, w, turn=0, load="DIRT"):
    b = turned(a, d, w, turn)
    b.loft("PLANK", (-13, 15, -11, 11), (-19, 21, -15, 15), 14, 27)
    b.loft(load, (-17, 19, -13.4, 13.4), (-9, 10, -7, 7), 26, 34)
    for s in (-1, 1):
        b.rod("BEAM", (30, s * 5, 9), (-44, s * 12, 25), 1.6)
        b.rod("BEAM", (-15, s * 11, 16), (-17, s * 11.5, 0), 1.6)
    cart_wheel(b, (30, 0, 9.5), (1, 0, 0), (0, 0, 1), 8.5)
    b.block("wheelbarrow", -40, 38, -17, 17, 40)


def planks(a, d, w, n, seed, long=46):
    """A heap of broken boards."""
    rng = random.Random(seed)
    for k in range(n):
        b = turned(a, d + rng.uniform(-9, 9), w + rng.uniform(-12, 12), rng.uniform(0, 180))
        half = long / 2 * rng.uniform(.6, 1.1)
        z = 1.5 + k * 1.9
        b.loft(("PLANK", "DOOR_WOOD", "LOGS")[k % 3], (-3.6, 3.6, -half, half), (-3.2, 3.4, -half + rng.uniform(0, 5), half - rng.uniform(1, 7)), z, z + 1.7)


def debris(a, seed, wheel=True, half=44):
    """Broken boards, broken stones, and something off a cart. It stands against whatever is behind a."""
    planks(a, 30, 0, 9, seed)
    rng = random.Random(seed + 1)
    for k in range(3):
        w = rng.uniform(-22, 22)
        a.rod("BEAM", (34 + 6 * k, w, 1), (-2.4, w + rng.uniform(-22, 22), 40 - 7 * k), 2.2)
    rubble(a, 8, 52, -half, half, 12, seed)
    a.model("p7_cai_rock_rubble_pile_07", 22, -half + 16, 0, 50 * seed % 360, .8)
    if wheel:
        cart_wheel(a, (14, half - 16, 20), (0, 1, 0), (.34, 0, .94), 20)
    for k, (kind, size) in enumerate((("dry", .6), ("tuft", .55), ("straw", 1.1), ("dry", .5))):
        plant(a, kind, rng.uniform(44, 58), -half + 2 * half * k / 3, 0, 80 * k, size)
    a.block("debris", 0, 50, -half, half, 44)


def woodpile(a, w, n=3):
    """Split logs under a little roof of their own."""
    half = n * 17 + 4
    for s in (-1, 1):
        for d, high in ((4, 62), (36, 52)):
            a.box("BEAM", d - 2.4, d + 2.4, *sorted((w + s * half - 2.4, w + s * half + 2.4)), 0, high)
    slab(a, "SHINGLE", [(-1, 62), (47, 46.5), (47, 51.5), (-1, 67)], w - half - 7, w + half + 7)
    for s in (-1, 1):
        a.rod("RIDGE", (-1, w + s * (half + 7), 65.5), (47, w + s * (half + 7), 50), 2.2)
    for k in range(n):
        a.model(f"p7_log_wood_pile_0{1 + k % 2}", 21, w - half + 21 + 34 * k, 0, 90, 1)
        if k < n - 1:
            a.model("p7_log_wood_pile_01", 20, w - half + 38 + 34 * k, 19, 90, .9)
    a.block("woodpile", 0, 40, w - half - 3, w + half + 3, 68)


def chopping_block(a, d, w, turn=0):
    b = turned(a, d, w, turn)
    b.round("LOG", 0, 0, 12, 0, 19, 11, 9)
    b.rod("PLANK", (-3, 0, 24), (-23, 4, 41), 1.2)
    slab(b, "IRON", [(-4, 20), (2, 18), (3.4, 26), (-3, 27)], -1, 1)
    for k, (p, q, t) in enumerate(((22, 12, 30), (-10, 26, 110), (18, -22, 75))):
        b.model("p7_log_wood_small_0" + str(1 + k % 2), p, q, 3, t, .8)
    b.block("chopping block", -13, 13, -13, 13, 40)


def sawhorse(a, d, w, turn=0):
    b = turned(a, d, w, turn)
    for q in (-22, 22):
        for s in (-1, 1):
            b.rod("BEAM", (s * 13, q, 0), (s * -8, q, 34), 2)
    b.rod("BEAM", (0, -22, 16), (0, 22, 16), 1.6)
    b.rod("LOG", (0, -44, 29), (0, 42, 29), 6)
    b.box("IRON", -11, 15, 7, 7.6, 30, 36, "d")
    for p in (-12, 16):
        b.rod("DOOR_WOOD", (p, 7.3, 29), (p, 7.3, 41), 1)
    b.block("sawhorse", -15, 15, -45, 43, 42)


def hen(a, d, w, z=0.0, turn=0, stuff="FUR"):
    b = turned(a, d, w, turn)
    b.loft(stuff, (-5, 4, -2.6, 2.6), (-8, 5, -3.8, 3.8), z + 3.4, z + 7.5)
    b.loft(stuff, (-8, 5, -3.8, 3.8), (-5, 3, -1.4, 1.4), z + 7.5, z + 10.5)
    b.rod(stuff, (4, 0, z + 9), (6, 0, z + 14), 1.3)
    b.rod("RED", (5.2, 0, z + 15), (7, 0, z + 15.6), .8)
    b.rod("GOLD", (7, 0, z + 13.6), (9.4, 0, z + 13), .6)
    b.rod(stuff, (-7, 0, z + 9), (-11, 0, z + 14), 1.3)
    for s in (-1, 1):
        b.rod("GOLD", (0, s * 1.5, z), (0, s * 1.5, z + 4), .5)


def coop(a, d, w, turn=0):
    """A henhouse on legs. d is its back."""
    b = turned(a, d, w, turn)
    for p in (3, 41):
        for s in (-27, 27):
            b.rod("LOG", (p, s, 0), (p, s, 20), 2.6)
    b.box("LOGS", 0, 44, -30, 30, 18, 50)
    b.box("BEAM", -1.5, 45.5, -31.5, 31.5, 16, 19)
    slab(b, "LOGS", [(0, 50), (44, 50), (22, 66)], -30, 30)
    for p, q in (((-7, 47), (22, 69)), ((51, 47), (22, 69))):
        slab(b, "SHINGLE", [p, q, (q[0], q[1] + 4), (p[0], p[1] + 4)], -36, 36)
        for s in (-36, 36):
            b.rod("RIDGE", (p[0], s, p[1] + 2), (q[0], s, q[1] + 3), 1.8)
    b.rod("RIDGE", (22, -38, 73), (22, 38, 73), 2)
    b.box("SOOT", 44, 44.8, -18, -4, 20, 37)
    b.box("BEAM", 44, 46, 6, 24, 27, 43)
    b.box("SOOT", 46, 46.6, 8, 22, 29, 41)
    for q in (11, 15, 19):
        b.box("BEAM", 46.6, 47.4, q - .8, q + .8, 29, 41)
    slab(b, "PLANK", [(45, 19), (88, 0), (88, 1.6), (45, 21)], -17, -5)
    for k in range(4):
        b.box("BEAM", 50 + 9 * k, 51.4 + 9 * k, -17, -5, 18.6 - 4 * k, 20 - 4 * k)
    b.block("henhouse", -4, 50, -34, 34, 76)
    for p, q, t, s in ((74, 20, 200, "FUR"), (96, -2, 120, "LIME"), (70, -40, 20, "FUR"), (64, -11, 0, "LIME")):
        hen(b, p, q, 11 if q == -11 else 0, t, s)
    b.loft("STRAW", (52, 82, 8, 40), (56, 76, 14, 34), 0, 1.4)


def scarecrow(a, d, w, turn=0):
    """He's the only one in the Village who stayed at his post."""
    b = turned(a, d, w, turn)
    b.rod("LOG", (0, 0, 0), (0, 0, 74), 2)
    b.rod("LOG", (0, -33, 54), (0, 33, 56), 1.7)
    flat(b, "FUR", [(-15, 20), (15, 23), (9, 58), (-9, 58)], -3, 3)
    for s in (-1, 1):
        flat(b, "FUR", [(s * 8, 59), (s * 8, 48), (s * 27, 46), (s * 28, 59)], -2.4, 2.4)
        b.round("STRAW", 0, s * 32, 1.6, 47, 55, 3.4, 6)
    b.rod("RED", (0, -9, 57), (0, 9, 57), 3.4)
    b.round("STRAW", 0, 0, 5, 60, 66, 6.6, 8)
    b.round("STRAW", 0, 0, 6.6, 66, 73, 4.6, 8)
    b.round("DOOR_WOOD", 0, 0, 12, 71.6, 73, 11, 10)
    b.round("DOOR_WOOD", 0, 0, 6.2, 73, 81, 3.4, 8)
    for s in (-1, 1):
        b.round("SOOT", 6.2, s * 2.4, 1, 66.6, 68.8, 1, 5)
    flat(b, "SOOT", [(-3, 62.6), (3, 63.4), (3, 64.4), (-3, 63.6)], 5.6, 6.6)


def pot(a, d, w, z, k=1.0, sides=9):
    for r1, r2_, lo, hi in ((3.4, 6.2, 0, 5), (6.2, 5.8, 5, 9), (5.8, 3.4, 9, 12), (3.4, 4.2, 12, 14)):
        a.round("PLASTER", d, w, r1 * k, z + lo * k, z + hi * k, r2_ * k, sides)
    a.round("SOOT", d, w, 3.3 * k, z + 14 * k, z + 14 * k + .7, 3.2 * k, sides)


# --- West Herbary Yard ------------------------------------------------------------------------

def _herb_garden():
    """The herbalist's four beds, and what he was sure about."""
    a = on(-1735, -232, E, "Herb garden")
    herbs = ((("lupine", 1.1), ("tuft", .42)), (("bellflower", .85), ("clover", .5)), (("tall daisy", 1.3), ("short", .8)), (("tuft", .5),))
    for k, (d, w) in enumerate(((54, -84), (54, 84), (-54, -84), (-54, 84))):
        edging(a, d - 38, d + 38, w - 66, w + 66)
        grow(a, d - 33, d + 33, w - 60, w + 60, herbs[k], 60 + k, 22 if k == 1 else 19)
        for q in range(4 if k in (1, 3) else 0):
            a.round("HERB", d + (-14, 14)[q % 2], w - 44 + 29 * q, 6, 4, 11, 8, 7)
            a.round("HERB", d + (-14, 14)[q % 2], w - 44 + 29 * q, 8, 11, 17, 3, 7)
    for d, w, line in ((98, -84, "CURES"), (98, 84, "POISON"), (-10, 84, "NOT SURE")):
        b = up(a, d, w, 0)
        b.rod("BEAM", (0, 0, 0), (0, 0, 24), 1.1)
        b.box("PLANK", 1, 2.2, -19, 19, 18, 28)
        b.box("LINEN", 2.2, 2.7, -18, 18, 19, 27)
        words(b, line, 0, 20.6, 5, 2.7, "RED", 70 + len(line))
    a = on(-1696, -512, N, "Beehives")
    for w in (-52, 0, 52):
        a.box("BEAM", 10, 32, w - 3, w + 3, 0, 18)
    a.box("PLANK", 8, 34, -64, 64, 18, 21)
    for w in (-42, 0, 42):
        skep(a, 20, w, 21)
    a.block("beehives", 0, 36, -66, 66, 60)
    grow(a, 40, 58, -60, 60, [("meadow", .8), ("lupine", 1.1)], 64, 17, 0)
    a = on(-1832, -512, N, "Herbary outhouse")
    outhouse(a, 5, 0, ("SIT",))
    a = on(-1884, -112, E, "Herbary wheelbarrow")
    barrow(a, 0, 0, 24, "HERB")


def _herbalist_front():
    h = on(-1944.12, 467.44, (.9538, -.3004), "Herbalist beds")
    bed(h, 227, 249, -138, -26, SPRING, 71)
    bed(h, 227, 249, 86, 144, WARM, 72)


def _speed_cola():
    """A little roof over Speed Cola, against the wall beside the Herbalist's House, with a bed on each side."""
    a = on(-1580, 640, S, "Speed Cola shelter")
    slab(a, "SHINGLE", [(0, 172), (58, 146), (58, 151), (0, 178)], -46, 46)
    slab(a, "PLANK", [(0, 170), (56, 145), (56, 146.4), (0, 172)], -43, 43)
    for w in (-46, 46):
        a.rod("RIDGE", (0, w, 176), (58, w, 149), 2.4)
    for w in (-38, 38):
        a.box("BEAM", 0, 4, w - 3, w + 3, 104, 168)
        a.rod("BEAM", (3, w, 112), (46, w, 148), 2.6)
        a.rod("BEAM", (3, w, 164), (54, w, 145), 2.2)
    bed(a, 3, 25, -104, -38, MIXED, 73)
    bed(a, 3, 25, 38, 104, MIXED, 74)


# --- North Abbey Yard -------------------------------------------------------------------------

CHAPEL = (382.5, 1596.9), (-.2226, -.9749)
SCRIPTORIUM = (606.9, 1549.8), (-.2226, -.9749)
RELIQUARY = (-1316.7, 1163.2), (.651, -.7591)
LODGE = (-1604.4, 857.8), (.8288, -.5596)


def _abbey():
    a = on(*CHAPEL[0], CHAPEL[1], "Chapel beds")
    bed(a, 4, 28, -102, -34, SPRING, 81)
    bed(a, 4, 28, 34, 102, SPRING, 82)
    a = on(296, 1300, N, "Abbey garden")
    for s in (-1, 1):  # cabbages in front, herbs behind
        edging(a, s * 42 - 27, s * 42 + 27, -104, 104)
    for k in range(14):
        cabbage(a, -54 + 24 * (k % 2), -90 + 30 * (k // 2), 4, .95 + .05 * (k % 3))
    grow(a, 20, 64, -98, 98, [("tuft", .45), ("bellflower", .7), ("clover", .45)], 83, 22)
    b = up(a, 0, 112, 0, 90)
    b.rod("BEAM", (0, 0, 0), (0, 0, 26), 1.1)
    b.box("PLANK", 1, 2.2, -24, 24, 16, 34)
    b.box("LINEN", 2.2, 2.7, -23, 23, 17, 33)
    words(b, "GOD IS", 0, 26, 5, 2.7, "RED", 84)
    words(b, "COUNTING", 0, 18.6, 5, 2.7, "RED", 85)
    a = on(195, 1776, S, "Monks' outhouse")
    outhouse(a, 5, 0, ("PRAY",))
    a = on(768, 1392, W, "Abbey woodpile")
    woodpile(a, 0, 3)
    chopping_block(a, 78, -34, 20)
    a = on(*SCRIPTORIUM[0], SCRIPTORIUM[1], "Scriptorium beds")
    bed(a, 4, 26, 36, 92, WARM, 86)


def _graveyard():
    a = on(-1534, 704, N, "Monks' washing")
    clothesline(a, 176, [("robe", -62, "DOOR_WOOD"), ("robe", -14, "FUR"), ("stockings", 22, "LINEN"), ("sheet", 60, "LINEN")], d=18)
    washtub(a, 62, 24)
    a = on(*LODGE[0], LODGE[1], "Lodge beds")
    bed(a, 4, 26, 36, 96, MIXED, 87)
    a = on(-960, 1566.5, (.442, -.897), "Abbey debris")
    debris(a, 88)
    rng = random.Random(1388)
    graves = [w for w in WALLS if w[0].startswith("Grave ")]
    for k, (_, poly, *_rest) in enumerate(graves):  # somebody still brings flowers
        x, y = (sum(p[i] for p in poly) / 4 for i in (0, 1))
        g = on(x, y, S, "Grave flowers")
        for _ in range(2 + k % 3):
            plant(g, ("bellflower", "lupine", "daisy")[k % 3], rng.uniform(11, 20), rng.uniform(-12, 12), 0, rng.randrange(360), rng.uniform(.6, .95) * (1.6 if k % 3 == 2 else 1))
        plant(g, ("dry", "tuft", "straw")[k % 3], -10, rng.uniform(-10, 10), 0, rng.randrange(360), rng.uniform(.45, .7))
        if k % 4 == 1:
            plant(g, "mushroom", 30, 8, 0, 70 * k, .5)


# --- The Village --------------------------------------------------------------------------------

def _tavern():
    a = on(-960, -2640, (-.9703, -.2419), "Tavern outhouses", 0)  # behind it
    outhouse(a, 10, -40, ("LORDS",), 3)
    outhouse(a, 10, 42, ("THE REST",), -4, 5.2)
    a = on(-960, -2640, (.9703, .2419), "Tavern beds", 0)
    bed(a, 307, 329, -122, -66, MIXED, 91)


def _weaver():
    """It was dyeing day. Nobody will say what the red is."""
    a = on(930, -2470, (.97815, .20791), "Weaver's line", 0)
    clothesline(a, 230, [("cloth", -94, "RED"), ("cloth", -62, "GREEN"), ("cloth", -28, "GOLD"), ("cloth", 20, "LINEN"), ("cloth", 52, "RED"), ("cloth", 88, "GREEN")], 92, 74)
    for k, (d, w, dye) in enumerate(((112, -72, "RED"), (116, -32, "GREEN"))):
        tun(a, d, w, 15, 20, dye)
        a.rod("PLANK", (d + 2, w, 14), (d + 12 - 20 * k, w + 9, 42), 1.3)
        a.block(f"dye tub {k}", d - 17, d + 17, w - 17, w + 17, 42)
    a = on(930, -2470, (-.97815, -.20791), "Weaver's beds", 0)
    bed(a, 275, 297, -150, -66, SPRING, 92)
    bed(a, 275, 297, 66, 150, WARM, 93)


def _woodcutter():
    t = radians(36.3)
    a = on(-1941 + 200 * cos(t), -1876 + 200 * sin(t), (cos(t), sin(t)), "Woodcutter", 0)
    sawhorse(a, -84, 139, 90)  # beside the hut. His logs and his stump are in tools/village.py


def _potter():
    t = radians(21.8)
    a = on(-1781 + 240 * cos(t), -2553 + 240 * sin(t), (cos(t), sin(t)), "Potter", 0)
    b = on(*a.spot(-130, -150), (-a.tx, -a.ty), "Potter's shelf", 0)  # round the corner, on its north side
    for d in (4, 24):
        for w in (-50, 0, 50):
            b.box("BEAM", d - 2, d + 2, w - 2, w + 2, 0, 58 if d == 4 else 30)
    b.box("PLANK", 2, 28, -56, 56, 28, 30)
    b.box("PLANK", 2, 14, -56, 56, 56, 58)
    for k in range(6):
        pot(b, 15, -46 + 18.5 * k, 30, .9 + .1 * (k % 3))
    for k in range(5):
        pot(b, 8, -40 + 20 * k, 58, .55 + .06 * (k % 2))
    b.block("shelf", 0, 30, -58, 58, 76)
    rng = random.Random(1389)
    for k in range(16):  # the ones that didn't work
        c = turned(b, rng.uniform(40, 62), rng.uniform(-40, 44), rng.uniform(0, 360))
        s = rng.uniform(2.4, 4.6)
        c.loft("PLASTER", (-s, s, -s, s), (-s * .3, s * .8, -s * .6, s * .2), 0, s * 1.1)
    pot(b, 50, 6, 0, 1.25)
    sign(b, 66, -34, ("HARDLY", "BROKEN"), 7, 20, 25)


def _barn():
    t = radians(65.9)
    a = on(-680 + 140 * cos(t), -3106 + 140 * sin(t), (cos(t), sin(t)), "Tithe Barn", 0)
    b = on(*a.spot(-98, -167), (-a.tx, -a.ty), "Barn debris", 0)  # round the corner
    debris(b, 94, half=40)
    barrow(on(-1312, -2178, (.5, .87), "Garden wheelbarrow", 0), 0, 0, 0, "DIRT")


def _henhouse():
    a = on(-1725, -2215, (.94, .34), "Henhouse", 0)
    coop(a, 0, 0)
    goose(a, 110, 52, 0, 150)


def _far_side():
    a = on(868, -3190, N, "Village outhouse", 0)
    outhouse(a, 14, 0, ("OCCUPIED",), 0, 5)
    a = on(-292, -3220, (.098, .995), "Gate debris", 0)  # against the palisade
    debris(a, 96)
    for garden, turn in (((1624, -1939), 137.1), ((-1500, -2130), 24)):
        t = radians(turn)
        scarecrow(on(*garden, (cos(t), sin(t)), "Scarecrow", 0), 0, 8 if turn > 90 else -10, 180 if turn > 90 else 0)


ISLANDS = ((-420, -2448, 36, SPRING), (-350, -2738, 34, WARM), (392, -2420, 36, MIXED), (420, -2700, 38, SPRING), (-880, -2110, 32, WARM), (900, -2700, 32, MIXED), (-176, -2366, 26, MIXED), (190, -2716, 26, WARM))


def make():
    if made:
        return
    made.append(1)
    for f in (_herb_garden, _herbalist_front, _speed_cola, _abbey, _graveyard, _tavern, _weaver, _woodcutter, _potter, _barn, _henhouse, _far_side):
        f()
    for k, (x, y, r, kinds) in enumerate(ISLANDS):
        island(x, y, 0, r, kinds, 101 + k)


# --- Grass ------------------------------------------------------------------------------------

# Where the dirt turns green: (x, y, how far it reaches), in the yards and in the Village
LUSH_YARDS = ((-1700, -200, 190), (-1500, 520, 130), (-1560, 900, 190), (460, 1560, 170), (-1090, 1480, 130), (1760, 620, 170), (1800, -420, 150), (300, 1310, 150), (-1080, 1110, 130),
              (-1180, -430, 90), (190, 1690, 90))
LUSH_VILLAGE = ((-1960, -1480, 190), (-1640, -2260, 170), (-1180, -2900, 150), (1250, -3050, 160), (1420, -2440, 150), (2060, -1700, 170), (-720, -2420, 120), (640, -2940, 130), (-420, -3090, 110),
                (-1090, -2530, 150), (1090, -2500, 150), (-420, -2448, 90), (420, -2700, 90), (-1400, -2110, 170), (1560, -2010, 170), (680, -2150, 110), (-620, -2170, 110))
LUSH = [(*spot, 64) for spot in LUSH_YARDS] + [(*spot, 0) for spot in LUSH_VILLAGE]


def edges():
    """A quick way to ask how far a spot is from the nearest cobbles: edge(x, y, the ground it's on)."""
    paths = [(x, y, wide / 2, p.z) for p in G.PATHS for x, y, _, wide in G.centre(p, 30)]
    return lambda x, y, z: min((hypot(x - px, y - py) - half for px, py, half, pz in paths if pz == z), default=999)


def grass(floor_at, every=7):
    """Each patch as rows of points (x, y, z, how solid), for a sheet that fades out into the dirt and stops at the cobbles,
    and at the edge of the ditch."""
    ground = lambda x, y, z: all(floor_at(x + i, y + j, z) == z for i, j in ((0, 0), (44, 0), (-44, 0), (0, 44), (0, -44)))
    edge, out = edges(), []
    for n, (x, y, r, z) in enumerate(LUSH):
        rng = random.Random(n)
        wave = [(rng.choice((2, 3, 5)), rng.uniform(0, 2 * pi), rng.uniform(.05, .13)) for _ in range(3)]
        rows = []
        for j in range(every + 1):
            row = []
            for i in range(every + 1):
                px, py = x + r * 1.15 * (2 * i / every - 1), y + r * 1.15 * (2 * j / every - 1)
                far, turn = hypot(px - x, py - y) / r, atan2(py - y, px - x)
                far *= 1 + sum(big * sin(k * turn + o) for k, o, big in wave)
                solid = max(0, min(1, (1.02 - far) * 2.1)) * max(0, min(1, (edge(px, py, z) + 6) / 30)) * (z == 64 or ground(px, py, z))
                row.append((round(px, 1), round(py, 1), z + .2, round(255 * solid)))
            rows.append(row)
        out.append(rows)
    return out


# --- Weeds --------------------------------------------------------------------------------------

# (a box around it, its ground, how many clumps, what grows there and how often)
GREEN = (("tuft", 5), ("short", 5), ("dry", 2), ("meadow", 2), ("clover", 1), ("daisy", 2), ("lupine", 4))
DULL = (("tuft", 3), ("short", 3), ("dry", 4), ("straw", 4), ("clover", 1), ("daisy", 1))
WEEDS = (
    ("west", (-2050, -512, -1040, 640), 64, 44, GREEN), ("north", (-1700, 800, 830, 1800), 64, 52, GREEN), ("south", (-770, -1640, 770, -700), 64, 24, DULL),
    ("east", (1000, -1300, 2050, 1400), 64, 34, DULL), ("forge", (-1900, -1500, -900, -580), 32, 14, DULL), ("village", (-2160, -3230, 2220, -1400), 0, 130, GREEN),
)
SIZES = {"tuft": (.45, .8), "dry": (.45, .75), "short": (.8, 1.3), "straw": (.9, 1.4), "meadow": (.8, 1.15), "clover": (.5, .9), "daisy": (1.2, 1.8), "tall daisy": (1, 1.4), "lupine": (.9, 1.3)}


def plant_weeds(free, trees):
    """free(x, y, r, z) says whether a circle on the ground there is clear of every wall, house and stair."""
    if len(made) > 1:
        return
    made.append(2)
    edge = edges()
    for x, y, r, z in LUSH:  # short grass where it's green. These are the lightest plants the Mod Tools have
        rng = random.Random(x)
        for k in range(round(r / 14)):
            t, far = rng.uniform(0, 2 * pi), r * .85 * rng.random() ** .5
            px, py = x + far * cos(t), y + far * sin(t)
            if edge(px, py, z) > 4 and free(px, py, 8, z):
                kind = "short" if k % 3 else "tuft"
                MODELS.append((PLANTS[kind], round(px, 1), round(py, 1), z, rng.randrange(360), round(rng.uniform(*SIZES[kind]), 2)))
    for name, (x1, y1, x2, y2), z, n, kinds in WEEDS:
        rng = random.Random(name)
        pick = [k for k, often in kinds for _ in range(often)]
        clumps = []
        for _ in range(n * 60):
            if len(clumps) == n:
                break
            x, y = rng.uniform(x1, x2), rng.uniform(y1, y2)
            far = edge(x, y, z)
            if far < 3 or any(hypot(x - a, y - b) < 78 for a, b in clumps) or not free(x, y, 11, z):
                continue
            if far > 26 and free(x, y, 46, z) and rng.random() > .3:  # mostly along the paths and at the foot of the walls
                continue
            clumps.append((x, y))
            first, second = rng.choice(pick), rng.choice(pick)
            for k in range(rng.choice((2, 3, 3, 4, 5))):
                px, py = x + rng.uniform(-30, 30) * (k > 0), y + rng.uniform(-30, 30) * (k > 0)
                kind = first if k % 3 != 2 else second
                if edge(px, py, z) > -5 and free(px, py, 8, z):
                    lo, hi = SIZES[kind]
                    MODELS.append((PLANTS[kind], round(px, 1), round(py, 1), z, rng.randrange(360), round(rng.uniform(lo, hi), 2)))
    rng = random.Random("leaves")
    for kind, x, y in trees:  # fallen leaves under the elms, and mushrooms under the pines
        what, size = ("leaves", (.8, 1.3)) if "elm" in kind else ("mushroom", (.35, .6)) if "pine" in kind else ("meadow", (.8, 1.1))
        for k in range(7 if what == "leaves" else 3):
            t, far = rng.uniform(0, 2 * pi), rng.uniform(24, 110 if what == "leaves" else 46)
            px, py = x + far * cos(t), y + far * sin(t)
            if free(px, py, 10, 0):
                MODELS.append((PLANTS[what], round(px, 1), round(py, 1), .6 if what == "leaves" else 0, rng.randrange(360), round(rng.uniform(*size), 2)))
