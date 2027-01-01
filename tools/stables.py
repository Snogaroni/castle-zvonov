"""The East Stables Yard: the horses knew. They kicked their doors down and left the night before the bell rang.

Only two animals are still here. The mule stayed, because it's a mule (that's why Mule Kick is in the Brewhouse). And Turnip
came back. He's been dead for twelve years, and he wants his silver shoes, which went into the bell with everything else.
Lord Slavomil's golden carriage is packed and ready, and there's nobody to pull it.

It works like tools/gateyard.py. tools/layout.py calls make() once. Everything is measured from the wall behind it.
"""
import random
from math import cos, pi, sin

from forge import disc, horseshoe, tun
from gallery import flat, hoop
from gateyard import cart_wheel, fire_basket, on, up, words
from hall import E, W, bell_sign, little_bell, shield, spears
from rooftop import arrow, pillow, sign, slab
from tombs import rubble, turned
from village import MODELS, TORCHES, WALLS
from walks import _lantern

FLOOR = 64
made = []

# The five houses against the wall: the middle of each front, and the way it faces (building_geom in tools/layout.py)
BARN = on(1786.55, 461.85, (-.9538, -.3004), "Stables barn")
LOFT = on(1611.65, 839.95, (-.8288, -.5596), "Hayloft")
ARMORY = on(1316.65, 1163.15, (-.651, -.7591), "East armory")
FARRIER = on(1324.45, -1044.25, (-.651, .7591), "Farrier")
COACH = on(1794.15, -336.25, (-.9538, .3004), "Carriage house")
PEN = on(1440, -130, W, "Turnip's pen")              # the two things you run around
WAGON = on(1440, 290, W, "Hay wagon")
MULE = on(1334, -668, (-.6, .8), "Mule sign")
HOLE = on(1880, -543, (-.9538, .3004), "Way out")
HEAP = on(1863, 725, (-.905, -.425), "Heap")
TROUGH = on(2000, 262, W, "Trough")
BOYS = on(768, 441, E, "Stable boys")


# --- Small things -----------------------------------------------------------------------------

def goose(a, d, w, z=0, turn=0):
    """From the crate in the South Gate Yard."""
    b = turned(a, d, w, turn)
    b.loft("LIME", (-8, 7, -3.5, 3.5), (-12, 9, -5.4, 5.4), z + 5, z + 10)
    b.loft("LIME", (-12, 9, -5.4, 5.4), (-9, 5, -2.6, 2.6), z + 10, z + 15)
    b.rod("LIME", (7, 0, z + 11), (10, 0, z + 24), 1.6)
    b.round("LIME", 10.6, 0, 2.5, z + 22.6, z + 27, 1.7, 7)
    b.rod("GOLD", (12.4, 0, z + 25), (16.6, 0, z + 24.2), .9)
    for s in (-1, 1):
        b.rod("GOLD", (0, s * 2, z), (0, s * 2, z + 6), .7)


def cat(a, d, w, z, turn=0, k=1.0, stuff="SOOT"):
    """Asleep, and curled up."""
    b = turned(a, d, w, turn)
    b.round(stuff, 0, 0, 7 * k, z, z + 3.4 * k, 7.4 * k, 9)
    b.round(stuff, 0, 0, 7.4 * k, z + 3.4 * k, z + 6.4 * k, 3.6 * k, 9)
    b.round(stuff, 6.4 * k, 3 * k, 3.3 * k, z + .6, z + 5.6 * k, 2.4 * k, 7)
    for s in (-1, 1):
        b.round(stuff, 6.2 * k, (3 + s * 1.9) * k, 1.3 * k, z + 5 * k, z + 8 * k, .2, 4)
    b.rod(stuff, (-5 * k, -5 * k, z + 1.5 * k), (6 * k, -5.6 * k, z + 1.5 * k), 1.4 * k)


def straw(a, d, w, r, turn=0):
    b = turned(a, d, w, turn)
    b.loft("STRAW", (-r, r, -r * .7, r * .7), (-r * .7, r * .6, -r * .5, r * .4), 0, 1.6)


# --- The middle of the yard ---------------------------------------------------------------------

def _turnip():
    """A horse who came back for his shoes, and the farrier he kicked. Both of them are dead, and both of them are working."""
    a = PEN
    legbone = lambda p, q, r: a.rod("LIME", p, q, r)
    for p, q, r in (((0, -34, 60), (0, -2, 57), 2.5), ((0, -2, 57), (0, 28, 62), 2.5), ((0, 28, 62), (0, 43, 77), 2.8), ((0, 43, 77), (0, 50, 87), 2.5), ((0, -6, 31), (0, 27, 33), 1.7)):
        legbone(p, q, r)
    for k in range(6):  # his ribs
        w, wide = -12 + 7 * k, 10 + 3 * sin(pi * (k + .5) / 6)
        for s in (-1, 1):
            bend = (0, w, 59), (s * wide, w - 1, 51), (s * wide * .95, w, 39), (s * 2, w + 3, 31.6)
            for p, q in zip(bend, bend[1:]):
                legbone(p, q, .95)
    a.loft("LIME", (-9, 9, -40, -26), (-5, 5, -37, -28), 54, 62)
    for s in (-1, 1):
        flat(a, "LIME", [(20, 60), (28, 62), (30, 48), (25, 45)], *sorted((s * 7.6, s * 9)))
        for p, q, r in (((s * 7, -31, 57), (s * 8, -23, 38), 2.3), ((s * 8, -23, 38), (s * 8, -36, 21), 1.9), ((s * 8, -36, 21), (s * 8, -33, 4), 1.6)):
            legbone(p, q, r)
        a.round("DOOR_WOOD", s * 8, -32, 4.2, 1, 5, 3, 8)
        a.round("SILVER", s * 8, -32, 4.6, 0, 1, 4.6, 8)
    for p, q, r in (((-8, 27, 47), (-7, 24, 33), 2), ((-7, 24, 33), (-7, 25, 17), 1.8), ((-7, 25, 17), (-7, 26, 4), 1.5), ((8, 27, 47), (9, 36, 35), 2), ((9, 36, 35), (14, 24, 26), 1.8), ((14, 24, 26), (19, 19, 22), 1.5)):
        legbone(p, q, r)
    a.round("DOOR_WOOD", -7, 27, 4.2, 1, 5, 3, 8)
    a.round("SILVER", -7, 27, 4.6, 0, 1, 4.6, 8)
    a.round("DOOR_WOOD", 21, 18, 3.2, 18, 22, 4, 8)   # the last one
    a.model("p7_stool_round_wood", 21, 18, 0, 0, .9)
    # His head, with the good hat
    flat(a, "LIME", [(46, 91), (54, 92), (75, 74), (74, 69), (66, 69), (48, 80)], -3.6, 3.6)
    flat(a, "LIME", [(50, 78), (57, 75), (71, 66), (68, 62.6), (54, 68)], -2.6, 2.6)
    for s in (-1, 1):
        disc(a, "SOOT", 55.5, 84.5, 2.3, *sorted((s * 3.6, s * 4.1)), 8)
        disc(a, "SOOT", 71, 73, 1.3, *sorted((s * 3.6, s * 4.3)), 6)
        a.round("LIME", s * 3, 46, 1.7, 90, 100, .3, 5)
    a.round("STRAW", 0, 50, 12, 92.4, 93.6, 11.4, 10)
    a.round("STRAW", 0, 50, 6.6, 93.6, 99, 5.2, 9)
    a.round("RED", 0, 50, 6.9, 93.6, 95.2, 6.7, 9)
    # His blanket, and his tail
    slab(a, "RED", [(-10, 59), (10, 59), (4, 63.4), (-4, 63.4)], -26, -8)
    for s in (-1, 1):
        slab(a, "RED", [(s * 10, 59), (s * 15, 40), (s * 13.6, 40), (s * 8.6, 59)], -26, -8)
        slab(a, "GOLD", [(s * 15.2, 42.5), (s * 15.8, 40), (s * 14, 40), (s * 13.6, 42.5)], -26.4, -7.6)
    a.rod("FUR", (0, -38, 60), (0, -46, 50), 1.6)
    a.rod("FUR", (0, -46, 50), (0, -48, 22), 2.6)
    # The farrier. He used to have a flatter hat
    a.model("p7_skulls_bones_skeleton", 46, 18, 42, 180)
    a.round("FUR", 46, 18, 8.4, 73.4, 74.6, 8.2, 9)
    a.round("FUR", 46, 18, 5, 74.6, 79, 4.4, 9)
    a.loft("FUR", (38, 41, 11, 25), (41, 43, 12, 24), 16, 56)
    a.rod("BEAM", (36, 30, 30), (26, 26, 34), .9)
    a.rod("IRON", (26, 23, 34), (26, 29, 34), 2.2)
    b = turned(a, 40, -10, 30)  # his tools
    b.box("DOOR_WOOD", -6, 6, -11, 11, 0, 8)
    b.rod("BEAM", (0, -11, 13), (0, 11, 13), .9)
    for s in (-1, 1):
        b.box("DOOR_WOOD", -1, 1, *sorted((s * 10, s * 11)), 8, 14)
    b.rod("IRON", (-3, -7, 8), (-4, -2, 17), .8)
    # A fence all the way round
    spot = lambda k, z: (84 * cos(pi / 4 * (k + .5)), 84 * sin(pi / 4 * (k + .5)), z)
    for k in range(8):
        a.rod("BEAM", spot(k, 0), spot(k, 53), 3)
        for z in (24, 44):
            a.rod("LOG", spot(k, z), spot(k + 1, z + (-1) ** k * 1.5), 1.9)
    a.rod("FUR", (0, 68, 66), (22, 80, 46), .7)
    sign(turned(a, 64, -64, 45), 7, 0, ("TURNIP", "DEAD 12 YEARS", "STILL BITES"), 6, 15, 41)
    a.model("p7_ven_old_wood_bucket_01", -30, 52, 0, 30)
    straw(a, -34, 20, 17, 20)
    straw(a, -20, -52, 14, 70)
    WALLS.append(("Turnip's pen", [(round(a.x + 91 * cos(pi / 6 * (k + .5)), 2), round(a.y + 91 * sin(pi / 6 * (k + .5)), 2)) for k in range(12)], FLOOR, FLOOR + 72, "unseen"))
    a.block("sign", 50, 82, -82, -50, 72)


def _wagon():
    """A load of hay. There is nobody in it."""
    a = WAGON
    a.box("PLANK", -22, 22, -62, 62, 30, 32.5, "w")
    for s in (-1, 1):
        a.rod("BEAM", (s * 17, -64, 28), (s * 17, 64, 28), 2.4)
        for w, r in ((-38, 22), (40, 18)):
            cart_wheel(a, (s * 31, w, r), (0, 1, 0), (0, 0, 1), r)
        for z, d in ((42, 27), (54, 32)):
            a.rod("LOG", (s * d, -66, z), (s * d, 66, z), 1.5)
        for k in range(4):
            w = -57 + 38 * k
            a.rod("BEAM", (s * 21, w, 28), (s * 34, w, 60), 1.4)
    for w, r in ((-38, 22), (40, 18)):
        a.rod("BEAM", (-31, w, r), (31, w, r), 2)
    a.loft("STRAW", (-21, 21, -60, 60), (-33, 33, -70, 70), 32.5, 56)
    a.loft("STRAW", (-33, 33, -70, 70), (-27, 27, -62, 62), 56, 76)
    a.loft("STRAW", (-27, 27, -62, 62), (-9, 9, -42, 42), 76, 94)
    a.rod("LOG", (0, -72, 90), (0, 72, 90), 2)  # a pole and two ropes to keep it on
    for w in (-70, 70):
        a.rod("FUR", (0, w, 90), (12, w * .9, 34), .8)
    a.model("p7_farm_tools_pitchfork", 12, 30, 88, (8, 40, 0))
    # Nobody
    for s in (-1, 1):
        a.rod("GREEN", (s * 5, -60, 52), (s * 6, -78, 48), 3.3)
        a.rod("DOOR_WOOD", (s * 6, -77, 48), (s * 6.4, -87, 46.6), 3.5)
        a.rod("DOOR_WOOD", (s * 6.4, -86, 46), (s * 9, -87.6, 57), 2.7)
    a.box("PLANK", 34, 35.4, -31, 31, 32, 61)
    a.box("LINEN", 35.4, 36, -29.6, 29.6, 33.4, 59.6)
    words(a, "NOBODY", 0, 48.5, 8, 36, "RED", 31)
    words(a, "IN HERE", 0, 36.5, 8, 36, "RED", 32)
    # What's left of the horse's end of it
    a.rod("BEAM", (0, 62, 28), (0, 110, 3), 2.2)
    a.rod("BEAM", (-15, 107, 4), (15, 107, 4), 1.6)
    hoop(a, "FUR", (-20, 98, 2.4), (1, 0, 0), (0, 1, 0), 9, 2.2, 8)
    goose(up(a, 0, -22, 92, 200), 0, 0)
    a.block("load", -36, 37, -88, 74, 92)


# --- In front of the houses ---------------------------------------------------------------------

def _barn():
    """Two stalls, and two ways of saying no."""
    a = BARN
    for w, name, seed in ((70, "THUNDER", 33), (-70, "BUTTER", 34)):
        a.box("SOOT", 3, 5, w - 26, w + 26, 1, 80)
        for s in (-1, 1):
            a.box("BEAM", 3, 8, *sorted((w + s * 26, w + s * 31)), 0, 86)
        a.box("BEAM", 3, 8, w - 26, w + 26, 78, 90)
        a.box("LINEN", 8, 8.6, w - 23, w + 23, 79.5, 88.5)
        words(a, name, w, 81.2, 5.6, 8.6, "SOOT", seed)
        straw(a, 26, w, 20, 15)
    # Thunder kicked until it only hung by one hinge
    flat(a, "DOOR_WOOD", [(46, 1), (91, 9), (94, 48), (48, 40)], 8, 10.4)
    flat(a, "IRON", [(47, 32), (94, 40), (94, 43), (47, 35)], 10.4, 11)
    for w, z in ((62, 20), (78, 30)):
        disc(a, "SOOT", w, z, 5, 10.4, 11.1, 7)
    # Butter went straight through hers
    for p in ([(-95, 2), (-84, 2), (-86, 30), (-91, 22)], [(-84, 2), (-72, 2), (-76, 15)], [(-56, 2), (-45, 2), (-45, 34), (-51, 18)]):
        flat(a, "DOOR_WOOD", p, 7, 9)
    for d, w, turn, long in ((44, -84, 30, 19), (58, -62, -50, 15), (36, -56, 75, 16), (72, -92, 12, 12)):
        turned(a, d, w, turn).loft("DOOR_WOOD", (-5, 5, -long, long), (-4.6, 4.6, -long, long - 5), 0, 2.2)
    sign(a, 42, 4, ("THE HORSES", "LEFT FIRST"), 8, 28, 40)
    a.block("sign", 0, 50, -38, 46, 60)
    TORCHES.append(("stables barn", *a.spot(7, -13), FLOOR, 115))


def _loft():
    """The cat is the only one here with a job to do."""
    a = LOFT
    a.box("BEAM", 2, 46, -3.4, 3.4, 144, 151, "d")  # the hoist
    a.rod("BEAM", (-1, 0, 113), (31, 0, 146), 2.2)
    a.rod("DOOR_WOOD", (40, -3, 139), (40, 3, 139), 4.4)
    a.rod("FUR", (44, 0, 139), (44, 0, 104), .8)
    a.rod("FUR", (36, 0, 139), (6, 20, 62), .8)
    a.model("p7_hay_bale", 44, 0, 70, 90, .9)
    for s in (-1, 1):
        a.rod("FUR", (44, 0, 110), (44, s * 22, 92), .8)
    for w in (-74, -56):  # a ladder to the shutters
        a.rod("BEAM", (30, w, 0), (5, w, 122), 1.7)
    for k in range(8):
        t = (k + .8) / 8.6
        a.rod("BEAM", (30 - 25 * t, -74, 122 * t), (30 - 25 * t, -56, 122 * t), 1)
    b = turned(a, 48, -88, -8)
    b.box("DOOR_WOOD", -13, 13, -23, 23, 0, 19)
    b.loft("STRAW", (-13, 13, -23, 23), (-11, 11, -21, 21), 19, 22)
    cat(b, 1, 6, 21.6, 20)
    for d, w, turn in ((4, -9, 80), (-4, -12, 200), (3, -16, 10)):
        cat(b, d, w, 21.6, turn, .5, ("FUR", "SOOT", "LIME")[abs(w) % 3])
    b.box("LINEN", 13, 13.6, -22, 22, 2, 17.4)
    words(b, "SHE WORKS", 0, 10.4, 5, 13.6, "RED", 35)
    words(b, "NIGHTS", 0, 3.6, 5, 13.6, "RED", 36)
    for w in (40, 98):  # saddles nobody needs
        a.box("BEAM", 14, 18, w, w + 4, 0, 42)
        a.rod("BEAM", (8, w + 2, 2), (26, w + 2, 2), 2)
    a.rod("LOG", (16, 38, 42), (16, 104, 42), 2.6)
    for w in (56, 84):
        a.model("p7_vld_saddle_01", 16, w, 54, 0, .8)
    a.model("p7_rope_coiled_hanging", 7, 78, 78, 0, .8)
    a.block("ladder", 0, 66, -116, -50, 60)
    a.block("under the bale", 26, 62, -26, 26, 110)
    a.block("saddles", 0, 28, 34, 106, 60)
    TORCHES.append(("hayloft", *a.spot(7, 38), FLOOR, 106))


def _armory():
    """It was going to be a present for Thunder."""
    a = ARMORY
    spears(a, -104, -44, 5)
    tun(a, 40, -62, 9, 24)
    for k in range(5):
        t = 2 * pi * k / 5
        arrow(a, (40 + cos(t) * 2, -62 + sin(t) * 2, 20), (40 + cos(t) * 7, -62 + sin(t) * 7, 46), ("LINEN", "RED")[k % 2])
    a.block("arrows", 0, 52, -76, -40, 60)
    b = turned(a, 54, 66, 0)  # a horse made of planks, to try it on
    for s in (-1, 1):
        for w in (-26, 24):
            b.rod("BEAM", (s * 12, w, 0), (s * 5, w, 46), 2.2)
    slab(b, "RED", [(-17, 12), (17, 12), (11, 52), (5, 58), (-5, 58), (-11, 52)], -33, 30)
    slab(b, "GOLD", [(-17.8, 12), (17.8, 12), (17.2, 16), (-17.2, 16)], -33.6, 30.6)
    b.loft("SILVER", (-13, 13, -35, -10), (-7, 7, -34, -12), 44, 61)
    b.loft("SILVER", (-14, 14, 22, 35), (-7, 7, 22, 32), 26, 60)
    bell_sign(b, 16.4, -2, 20, .9)
    b.rod("SILVER", (0, 28, 56), (0, 44, 78), 5.4)
    flat(b, "SILVER", [(40, 86), (50, 88), (69, 70), (67, 64), (59, 64), (42, 74)], -4.4, 4.4)
    for s in (-1, 1):
        disc(b, "SOOT", 50, 79.5, 2.2, *sorted((s * 4.4, s * 5)), 8)
        b.round("SILVER", s * 3, 43, 1.9, 86, 95, .3, 5)
    b.round("GOLD", 0, 49, 2, 86, 90, 1.2, 6)
    b.round("RED", 0, 49, 1.6, 90, 104, 4.4, 7)
    sign(a, 50, -2, ("FOR SALE", "HORSE ARMOUR", "NEVER WORN"), 6.6, 22, 42)
    a.block("horse", 0, 76, 24, 142, 90)
    a.block("sign", 0, 58, -40, 38, 62)
    for w in (44, 78):
        shield(a, 1, w, 8, ("GREEN", "RED")[w > 60], ("band", "bell")[w > 60])
    TORCHES.append(("east armory", *a.spot(7, -13), FLOOR, 115))


def _farrier():
    """The first place anybody noticed that the silver was gone."""
    a = FARRIER
    a.box("PLANK", 4, 5.4, -94, -34, 80, 120)
    a.box("LINEN", 5.4, 6, -92.4, -35.6, 81.6, 118.4)
    words(a, "SHOES", -64, 100, 11, 6, "RED", 37)
    words(a, "NO SILVER", -64, 86, 6, 6, "SOOT", 38)
    a.box("DOOR_WOOD", 4, 6.4, -98, -34, 66, 71)
    for k in range(5):
        horseshoe(a, 7.4, -92 + 13 * k, 60, 4)
    a.box("PLANK", 4, 5.4, 35, 99, 50, 90)
    a.box("LINEN", 5.4, 6, 36.4, 97.6, 51.4, 88.6)
    words(a, "DAYS WITHOUT", 67, 80.5, 5.4, 6, "SOOT", 39)
    words(a, "A KICK", 67, 71.5, 5.4, 6, "SOOT", 40)
    words(a, "0", 67, 54, 13, 6, "RED", 41)
    # His anvil
    a.round("BEAM", 52, -50, 11, 0, 20, 10, 9)
    a.loft("IRON", (46, 58, -58, -42), (49, 55, -55, -45), 20, 26)
    a.box("IRON", 47.5, 56.5, -60, -41, 26, 32)
    a.rod("IRON", (52, -42, 29.4), (52, -31, 30.6), 2.2)
    a.rod("BEAM", (48, -58, 33), (57, -46, 33), .9)
    a.rod("IRON", (45, -55, 33.6), (49.4, -61, 33.6), 2)
    horseshoe(a, 24, -98, 7)
    fire_basket(a, 34, -84, "Farrier's fire")
    tun(a, 28, 52, 13, 25, "LEAD")
    tun(a, 24, 84, 10, 20)
    for k in range(4):
        a.rod("IRON", (20 + 3 * k, 80 + 2 * k, 20), (18 + 4 * k, 78 + 4 * k, 27), .9)
    a.block("anvil", 0, 66, -102, -30, 50)
    a.block("tubs", 0, 44, 34, 98, 44)


def _carriage():
    """Gold on the outside, and portraits on the inside. He packed for himself and for nobody else."""
    a = turned(COACH, 54, 2, 0)
    for s in (-1, 1):
        for w, r in ((-46, 24), (46, 18)):
            cart_wheel(a, (s * 30, w, r), (0, 1, 0), (0, 0, 1), r)
        a.rod("BEAM", (s * 15, -58, 25), (s * 15, 58, 23), 2.4)
    for w, r in ((-46, 24), (46, 18)):
        a.rod("BEAM", (-30, w, r), (30, w, r), 2.2)
    a.loft("RED", (-17, 17, -28, 28), (-23, 23, -36, 36), 27, 47)
    a.box("GOLD", -23.8, 23.8, -36.8, 36.8, 47, 50)
    a.box("RED", -22.6, 22.6, -35.6, 35.6, 50, 84)
    a.box("GOLD", -24.4, 24.4, -37.4, 37.4, 84, 87.5)
    for s in (-1, 1):
        for q in (-1, 1):
            a.rod("GOLD", (s * 22.6, q * 35.6, 48), (s * 22.6, q * 35.6, 86), 1.9)
            a.round("GOLD", s * 21, q * 34, 2.6, 87.5, 95, .4, 6)
    a.loft("DOOR_WOOD", (-22, 22, -35, 35), (-9, 9, -19, 19), 87.5, 97)
    little_bell(a, 0, 0, 97, .9, "GOLD")
    # A window on the yard's side, and who's in it
    a.box("SOOT", 22.6, 23.4, -15, 15, 54, 80)
    a.box("GREEN", 23.4, 23.9, -8, 8, 55, 79)
    a.round("LIME", 21.4, 0, 3.6, 65, 74, 3, 9)
    a.box("SOOT", 24, 25, -3.4, 3.4, 67.4, 68.6)  # his moustache. It's only a picture of him
    a.loft("RED", (22.8, 24.2, -7, 7), (22.8, 24.2, -3, 3), 55, 64.6)
    a.round("GOLD", 21.6, 0, 3.6, 74, 77, 4, 7)
    for s in (-1, 1):
        flat(a, "LINEN", [(s * 15, 54), (s * 9, 54), (s * 5.4, 80), (s * 15, 80)], 24, 24.7)
        a.box("GOLD", 23, 25, *sorted((s * 15, s * 17)), 52, 82)
    for z in (52, 80):
        a.box("GOLD", 23, 25, -17, 17, z, z + 2)
    bell_sign(a, 22.4, 0, 31, .55)
    # Where the driver sat, and his luggage
    a.box("DOOR_WOOD", -15, 15, 37, 54, 42, 46)
    a.box("DOOR_WOOD", -15, 15, 37, 39, 46, 64)
    a.loft("RED", (-14, 14, 40, 53), (-13, 13, 41, 52), 46, 49)
    a.rod("LOG", (10, 50, 46), (20, 66, 92), .7)
    a.box("DOOR_WOOD", -17, 17, -60, -39, 32, 52)
    for d in (-10, 7):
        a.box("IRON", d, d + 3, -60.6, -39, 32, 52.6)
    a.box("GOLD", -14, 14, -58, -55.6, 52, 80)  # one more portrait, tied on at the back
    b = turned(a, 0, -58, 90)
    b.box("GREEN", 0, .6, -12, 12, 54, 78)
    flat(b, "RED", [(-9, 54), (9, 54), (4, 64), (-4, 64)], .6, 1.2)
    disc(b, "LIME", 0, 68.5, 4.4, .6, 1.3, 9)
    b.box("SOOT", 1.3, 1.9, -4, 4, 66.4, 67.6)
    flat(b, "GOLD", [(-4, 72), (4, 72), (5, 76), (-5, 76)], .6, 1.4)
    # The servants pulled it this far, and then they left their shoes
    a.rod("BEAM", (0, 30, 25.5), (0, 132, 10), 2.3)
    for w in (82, 122):
        a.rod("BEAM", (-19, w, 17 - (w - 82) * .15), (19, w, 17 - (w - 82) * .15), 1.7)
        for s in (-1, 1):
            a.rod("FUR", (s * 16, w, 16), (s * 22, w + 12, 1), .9)
            for q in (0, 6):
                turned(a, s * 13 + q - 3, w + 9, 90 + 14 * s).loft("DOOR_WOOD", (-4.6, 4.6, -1.8, 1.8), (-4, 1, -1.4, 1.4), 0, 3.2)
    _lantern(*a.spot(28, 42), FLOOR + 88, "Carriage")
    a.rod("IRON", (22, 36, 87), (28, 42, 88), 1)
    sign(turned(a, 26, -92, 14), 0, 0, ("HORSES", "WANTED"), 8, 26, 29)
    a.block("carriage", -56, 36, -124, 66, 96)
    a.block("pole", -24, 24, 66, 136, 44)
    a.block("behind the pole", -56, -24, 66, 108, 60)


# --- The corners ------------------------------------------------------------------------------

def _mule():
    """It points at the Brewhouse, where Mule Kick is."""
    a = MULE
    sign(a, 0, 0, ("THE MULE", "STAYED"), 8, 30, 34)
    flat(a, "PLANK", [(-26, 64), (20, 64), (36, 71), (20, 78), (-26, 78)], 0, 1.4)
    flat(a, "RED", [(-20, 69), (18, 69), (18, 73), (-20, 73)], 1.4, 2)
    flat(a, "RED", [(16, 66), (30, 71), (16, 76)], 1.4, 2)
    a.model("p7_ven_old_wood_bucket_01", 10, -27, 0, 40)
    a.block("sign", -6, 7, -36, 36, 78)


def _hole():
    """How they got out. The wall is four feet thick."""
    a = HOLE
    flat(a, "SOOT", [(-27, 0), (27, 0), (30, 34), (22, 60), (4, 72), (-16, 68), (-29, 46)], .4, 1.4)
    rng = random.Random(1388)
    for k in range(9):  # broken stones around its edge
        t = pi * (k / 8)
        b = turned(a, 1, cos(t) * 30, rng.uniform(-12, 12))
        b.loft("PLINTH", (-3, 4, -7, 7), (-2, 3, -5, 5), 30 + sin(t) * 40 - 6 if 0 < k < 8 else 0, 30 + sin(t) * 40 + 5 if 0 < k < 8 else 26)
    rubble(a, 8, 34, -38, 38, 9, 7)
    a.box("PLANK", 2, 3.4, -38, 38, 78, 106)
    a.box("LINEN", 3.4, 4, -36.4, 36.4, 79.4, 104.6)
    words(a, "THEY WENT", 0, 93.5, 8, 4, "RED", 42)
    words(a, "THIS WAY", 0, 82, 8, 4, "RED", 43)


def _heap():
    """Fourteen horses, and three boys who were behind with their work."""
    a = HEAP
    a.loft("DIRT", (2, 96, -58, 58), (16, 78, -40, 42), -1, 22)
    a.loft("DIRT", (16, 78, -40, 42), (34, 58, -16, 18), 22, 44)
    for d, w, r in ((84, -22, 12), (72, 30, 10), (92, 20, 9)):
        straw(up(a, d, w, 4, 20 * r), 0, 0, r)
    a.model("p7_farm_tools_pitchfork", 52, 8, 50, (6, 0, 10))
    sign(a, 100, -18, ("FREE",), 13, 26, 27)
    a.block("heap", 0, 108, -66, 66, 60)


def _trough():
    """Nobody has told the geese that they're free."""
    a = TROUGH
    a.box("STONE", 8, 44, -58, 58, 0, 21)
    a.box("LEAD", 12, 40, -54, 54, 21, 23)
    for d1, d2, w1, w2 in ((7, 12, -59, 59), (40, 45, -59, 59), (12, 40, -59, -54), (12, 40, 54, 59)):
        a.box("PLINTH", d1, d2, w1, w2, 21, 25)
    a.box("BEAM", 0, 7, -5, 5, 0, 62)
    a.rod("IRON", (6, 0, 48), (20, 0, 44), 1.8)
    a.rod("LEAD", (20, 0, 43), (20, 0, 23), .8)
    goose(up(a, 27, 30, 17, 70), 0, 0)
    goose(a, 62, -34, 0, 150)
    goose(a, 74, 12, 0, 20)
    a.model("p7_ven_old_wood_bucket_01", 56, 44, 0, 20)
    a.block("trough", 0, 48, -62, 62, 50)


def _boys():
    """Three beds under the balcony, and the sums they had to hand in."""
    a = BOYS
    for w, stuff in ((-30, "GREEN"), (0, "RED"), (30, "FUR")):
        a.loft("STRAW", (4, 64, w - 13, w + 13), (6, 62, w - 11, w + 11), 0, 7)
        a.loft(stuff, (22, 65, w - 13.6, w + 13.6), (24, 63, w - 11.6, w + 11.6), 4, 9)
        pillow(a, 13, w, 7, 0, .7)
    a.box("PLANK", 2, 3.4, -32, 32, 33, 62)  # under the torch, and over the foot of the wall
    a.box("LINEN", 3.4, 4, -30.8, 30.8, 34.2, 60.8)
    words(a, "HORSES  0", 0, 53.4, 5.2, 4, "SOOT", 44)
    words(a, "MULES  1", 2, 45.2, 5.2, 4, "SOOT", 45)
    words(a, "BOYS  3", 4, 37, 5.2, 4, "SOOT", 46)
    a.block("beds", -6, 68, -46, 46, 48)


def make():
    if made:
        return  # tools/scene.py loads tools/layout.py a second time
    made.append(True)
    for part in (_turnip, _wagon, _barn, _loft, _armory, _farrier, _carriage, _mule, _hole, _heap, _trough, _boys):
        part()
