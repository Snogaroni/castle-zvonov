"""The top of the castle: the feast for the bell's first ringing, still laid out, and what everybody tried afterwards.

Lord Snogomir wanted the whole valley to hear his bell. So there's a feast at the north end, with strings of little flags from
the bell tower to the corners of the castle. Then the dead came. Around the edge stand all the things people used to make the
bell stop: a giant crossbow that missed, the crane that should have taken it down, and a beacon that nobody answered.

It works like tools/forge.py. tools/layout.py calls make() once. Everything is measured from the inside of the nearest wall.
"""
import random
from math import cos, hypot, pi, radians, sin

import belltower as B
import castle as C
from forge import board, disc, paper, tun, write
from gallery import cot, flat, hoop, portrait, ring
from hall import E, N, S, W, at, banner, bell_sign, goblet, jug, lectern, loaf, plate, spears, throne
from tombs import rubble, turned
from village import FIRES, PARTS, SHEETS, WALLS, bench, candles, chair, r2, table

FLOOR = 448
made = []


def on(x, y, out, tag, floor=FLOOR):
    long = hypot(*out)
    return at(x, y, (round(out[0] / long, 5), round(out[1] / long, 5)), tag, floor)


def tower(x, y, out, deep, tag):
    """A ruler for one of the tower tops. It starts on the wall across from the way in, and d goes to the middle and out."""
    long = hypot(*out)
    return on(x - out[0] / long * deep, y - out[1] / long * deep, out, tag)


FEAST = on(0, 864, S, "Feast")
LAUNDRY = on(528, 384, W, "Laundry")  # against the wall of the east stairs. By the north wall it was in the way of everybody coming up them
CRANE = on(-736, -170, E, "Crane")
BEACON = on(-944, 200, E, "Beacon")
CROSSBOW = on(944, 214, (-1, -.16), "Great crossbow")
RANGE = on(-496, -480, N, "Archery")
STORES = on(496, -480, N, "Stones")
RINGER = tower(-768, -512, (1, 1), 124, "Bell ringer")
PIGEONS = tower(768, -512, (-1, 1), 124, "Pigeon loft")
ROOFERS = tower(-768, 640, (1, -1), 123, "Roofers")
CAMP = tower(768, 640, (-1, -1), 123, "Night watch")
PITCH = tower(-248, -560, (0, 1), 101, "Pitch pot")
MUSIC = tower(248, -560, (0, 1), 101, "Musicians")


# --- Small things -----------------------------------------------------------------------------

def slab(a, stuff, shape, w1, w2):
    """a.side, for shapes that may have been drawn the wrong way around."""
    area = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(shape, shape[1:] + shape[:1]))
    a.side(stuff, shape if area > 0 else shape[::-1], w1, w2)


def stone(a, d, w, z, r):
    """A stone ball for throwing."""
    for r1, r2_, z1, z2 in ((.6, 1, 0, .6), (1, 1, .6, 1.4), (1, .5, 1.4, 2)):
        a.round("STONE", d, w, r * r1, z + r * z1, z + r * z2, r * r2_, 8)


def pillow(a, d, w, z, turn=0, k=1.0, stuff="LINEN"):
    b = turned(a, d, w, turn)
    b.loft(stuff, (-7 * k, 7 * k, -11 * k, 11 * k), (-9 * k, 9 * k, -13 * k, 13 * k), z, z + 3 * k)
    b.loft(stuff, (-9 * k, 9 * k, -13 * k, 13 * k), (-6 * k, 6 * k, -10 * k, 10 * k), z + 3 * k, z + 6.5 * k)


def arrow(a, p, q, stuff="LINEN"):
    """p is where its point is stuck, and q is its feathered end."""
    a.rod("LOG", p, q, .45)
    back = tuple(b + (c - b) * .8 for b, c in zip(p, q))
    a.rod(stuff, back, q, 1.1)


def pigeon(a, d, w, z, turn=0, stuff="LEAD"):
    a.model("zvonov_pigeon", d, w, z, turn)


def flags(p, q, sag=34, seed=0):
    """A string of little flags from one spot to another, both (x, y, z)."""
    long = hypot(q[0] - p[0], q[1] - p[1])
    u = (q[0] - p[0]) / long, (q[1] - p[1]) / long
    a = on(p[0], p[1], (-u[1], u[0]), "Flags", 0)  # its w goes along the string
    n = max(6, round(long / 44))
    hang = lambda t: p[2] + (q[2] - p[2]) * t - sag * 4 * t * (1 - t)
    for k in range(n):
        (w1, z1), (w2, z2) = ((long * t, hang(t)) for t in (k / n, (k + 1) / n))
        a.rod("LINEN", (0, w1, z1), (0, w2, z2), .5)
        m, z = (w1 + w2) / 2, (z1 + z2) / 2
        a.model(f"zvonov_flag{('red', 'gold', 'green', 'linen')[(k + seed) % 4]}", 0, m, z)


def sign(a, d, w, lines, size, z=46, half=34, stuff="RED"):
    """A board on two legs, with something written on it by hand."""
    high = len(lines) * size * 1.45 + 5
    for s in (-1, 1):
        a.box("BEAM", d - 3, d, *sorted((w + s * (half - 7), w + s * (half - 3))), 0, z + high - 3)
    a.box("PLANK", d, d + 1.4, w - half, w + half, z, z + high)
    board(a, d + 1.4, w - half + 1.5, w + half - 1.5, z + 1.2, z + high - 1.2)  # whitewash
    for k, line in enumerate(lines):
        wide = sum(.72 if c in "I.! " else .9 for c in line) * size - size * .23
        write(a, line, w + wide / 2, z + high - 3.5 - size - k * size * 1.45, size, d + 2, stuff, size * .14, 20 + k)


# --- The bell ---------------------------------------------------------------------------------

def _bell():
    """They took the clapper out, stuffed every mattress in the castle under it, tied it down and tried to saw it off."""
    a = on(B.X, B.Y, (0, 1), "Bell", B.FLOOR)
    low = B.BELL[0] - B.FLOOR
    a.round("SOOT", 0, 0, 41, low - .7, low, 41, 16)  # so that it looks hollow
    a.rod("IRON", (0, 0, low - .8), (0, 0, low - 4), 1.3)
    hoop(a, "IRON", (0, 0, low - 7.4), (1, 0, 0), (0, 0, 1), 4, .9, 8)  # an empty hook
    for k, (turn, stuff, d, w) in enumerate(((12, "LINEN", 0, 0), (-28, "RIDGE", 3, -2))):
        b = turned(a, d, w, turn)
        z = 7.5 * k
        b.loft(stuff, (-17, 17, -33, 33), (-19, 19, -35, 35), z, z + 3.5)
        b.loft(stuff, (-19, 19, -35, 35), (-17, 17, -33, 33), z + 3.5, z + 7)
    for d, w, z, turn in ((-9, 20, 15, 20), (8, -17, 15, 75), (-24, -14, 0, 130), (25, 12, 0, 65), (4, 4, 15, 110)):
        pillow(a, d, w, z, turn, .95, "LINEN" if d > -20 else "GREEN")
    # Ropes from its shoulders to the stone between the arches, well over your head
    for k in range(4):
        t = radians(22.5 + 90 * k)
        far = (B.IN - 3) / cos(radians(22.5))
        a.rod("FUR", (cos(t) * 21, sin(t) * 21, 100), (cos(t) * far, sin(t) * far, 124), 1)
        a.rod("IRON", (cos(t) * (far - 6), sin(t) * (far - 6), 124), (cos(t) * (far + 3), sin(t) * (far + 3), 124), 1.6)
    hoop(a, "FUR", (0, 0, 98), (1, 0, 0), (0, 1, 0), 22.5, 1.2, 12)
    # The saw is still in the beam, which runs along d
    a.box("SILVER", 104, 104.7, -23, 27, 141, 151)
    a.rod("DOOR_WOOD", (104.4, -25, 140), (104.4, -25, 153), 1.3)
    a.box("SOOT", 103.4, 105.6, -9.3, 9.3, 146, 152.3)
    for k in range(5):
        a.loft("RIDGE", (97 + 3 * k, 101 + 3 * k, 6 * k - 15, 6 * k - 10), (98 + 3 * k, 100 + 3 * k, 6 * k - 14, 6 * k - 11), 0, 1.2)


def _tower_wall():
    """On the west side of the bell tower's foot, somebody kept count."""
    a = on(B.X - B.OUT, B.Y, W, "Bell Tower")
    write(a, "RINGS", 63, 97, 10, .3, "LINEN", 1.7, 31)
    for row in range(4):
        for group in range(2):
            w, z = 60 - 24 * group, 82 - 15 * row
            for k in range(4):
                flat(a, "LINEN", [(w - 4 * k, z), (w - 4 * k - 1.4, z), (w - 4 * k - 1, z + 10), (w - 4 * k + .4, z + 10)], .3, .8)
            if (row, group) != (3, 1):
                flat(a, "LINEN", [(w + 2, z + 1), (w + 2, z + 2.6), (w - 15, z + 9.4), (w - 15, z + 7.8)], .8, 1.3)
    write(a, "SLEEP", -17, 97, 10, .3, "LINEN", 1.7, 32)
    write(a, "NONE", -21, 80, 10, .3, "LINEN", 1.7, 33)


# --- The feast --------------------------------------------------------------------------------

def _red_carpet(a, d1, d2, w1, w2):
    """The hall's rug has a sister up here. Both ends of its picture, joined where the pattern repeats. It has been rained on for weeks."""
    n, m = 40, 7
    for lo, hi in ((0, 10), (10, 20), (20, 30), (30, 40)):
        rows = []
        for j in range(m + 1):
            row = []
            for i in range(lo, hi + 1):
                q, t = i / n, j / m
                up = .4 + .7 * max(0, sin(i * 1.3 + j * .5)) * max(0, sin(i * .37 + 1)) + .5 * max(0, sin(j * 1.9 + i * .21)) * (q * 7 % 1)
                half, down = (0, q * 628 / 418) if i < n / 2 or hi == n / 2 else (1, 1 - (1 - q) * 628 / 418)
                row.append((*a.spot(d1 + (d2 - d1) * q, w1 + (w2 - w1) * t), round(a.z + up, 2), (half + t) / 2, 1 - down))
            rows.append(row)
        SHEETS.append((f"Roof carpet {lo}", "hall_rug", rows))


def _feast():
    """Everybody was up here when the bell rang for the first time. Nobody has cleared the tables."""
    a = FEAST
    # His chair on a platform under a cloth roof, where the whole valley could see him
    a.box("PLANK", 2, 86, -92, 92, 0, 12)
    a.box("RED", 86, 87, -92, 92, 1, 11)
    for k in range(9):
        w = -84 + 21 * k
        flat(a, "GOLD", [(w - 4, 6), (w, 2.4), (w + 4, 6), (w, 9.6)], 87, 87.6)
    b = on(0, 864, S, "Feast", FLOOR + 12)
    throne(b, 30)
    b.box("RED", 20, 80, -26, 26, 0, .8)
    for s in (-1, 1):
        for d in (16, 76):
            b.rod("BEAM", (d, s * 56, 0), (d, s * 56, 112), 2.4)
            b.round("BRASS", d, s * 56, 3.4, 118, 124, 1, 8)
        flat(b, "RED", [(0, 140), (s * 62, 112), (s * 62, 115), (0, 144)], 8, 84)
        for k in range(4):  # a scalloped edge
            w = s * (8 + 15.5 * k)
            flat(b, ("GOLD", "RED")[k % 2], [(w - 7.5, 112), (w + 7.5, 112), (w, 102)], 83, 84)
    b.box("RED", 9, 83, -60, 60, 111, 112.5)
    for d in (9, 81.5):
        flat(b, "RED", [(-58, 112.5), (58, 112.5), (0, 139)], d, d + 1.5)
    bell_sign(b, 83, 0, 114, .8)
    banner(b, 11, 0, 52, 106, "GREEN", "bell", 24)
    for s in (-1, 1):  # two more chairs, for people who mattered less
        chair(b, 42, s * 40, -1)
    a.block("platform", 0, 90, -94, 94, 130)
    lectern(on(66, 752, S, "Speech"))
    # His picture on an easel, so that people at the back could look at him too
    e = turned(a, 112, 74, -14)
    for s in (-1, 1):
        e.rod("BEAM", (1, s * 20, 0), (-5, s * 9, 92), 1.5)
    e.rod("BEAM", (-26, 0, 0), (-5, 0, 88), 1.5)
    e.box("BEAM", -2, 4, -22, 22, 27, 30)
    portrait(e, 0, 30, 52, "king_torn")
    a.block("easel", 84, 120, 50, 98, 90)
    # Two long tables against the sides, with benches on the inside
    rng = random.Random(1388)
    for s in (-1, 1):
        lo, hi = sorted((s * 172, s * 204))
        for d1, d2 in ((92, 156), (158, 222)):
            for d in (d1 + 5, d2 - 9):
                for w in (lo + 4, hi - 8):
                    a.box("BEAM", d, d + 4, w, w + 4, 0, 28)
            a.box("PLANK", d1, d2, lo, hi, 28, 31, "d")
        a.box("LINEN", 96, 218, s * 188 - 11, s * 188 + 11, 31, 31.7)
        for k, d in enumerate((106, 130, 154, 178, 202)):
            w = s * (180 + 3 * (k % 2))
            plate(a, d, w, 31.7, ("SILVER", "BRASS")[k % 2])
            if (k + s) % 4:
                goblet(a, d + 9, w - s * 2, 31.7)
            else:  # knocked over
                x = d + 10
                a.rod("BRASS", (x, w, 33.4), (x + 6, w + 3, 33.4), 1.4)
                a.round("RED", x + 9, w + 5, 4, 31.7, 32.3, 3, 8)
            if k in (1, 3):
                candles(a, d + 12, s * 195, 31.7)
            else:
                loaf(a, d + 2, s * 196, 31.7)
        jug(a, 117, s * 194, 31.7)
        jug(a, 190, s * 175, 31.7)
        up = s > 0  # the bench on one side still stands. The other went over when they ran
        wb = s * 154
        if up:
            bench(a, 100, 216, *sorted((wb - 7, wb + 7)))
        else:
            a.box("PLANK", 100, 158, wb - 2, wb + 1, 0, 14, "d")
            for d in (106, 148):
                a.box("BEAM", d, d + 4, wb + 1, wb + 17, 2, 12)
            bench(turned(a, 190, wb + 4, 9), -26, 26, -7, 7)
        a.block("table", 90, 224, *sorted((s * 144, s * 232)))
    # A roast that got one bite, and a cheese
    t = (142, 188)
    a.box("SILVER", t[0] - 13, t[0] + 13, t[1] - 9, t[1] + 9, 31.7, 32.8)
    a.loft("DOOR_WOOD", (t[0] - 9, t[0] + 8, t[1] - 5, t[1] + 5), (t[0] - 11, t[0] + 7, t[1] - 6.5, t[1] + 6.5), 32.8, 37)
    a.loft("DOOR_WOOD", (t[0] - 11, t[0] + 7, t[1] - 6.5, t[1] + 6.5), (t[0] - 7, t[0] + 4, t[1] - 3, t[1] + 3), 37, 42)
    a.loft("DOOR_WOOD", (t[0] + 7, t[0] + 14, t[1] - 3, t[1] + 3), (t[0] + 7, t[0] + 12, t[1] - 2, t[1] + 2), 34, 39)
    a.round("RED", t[0] + 15, t[1], 1.7, 34.5, 37.8, 1.2, 6)  # an apple in its mouth
    a.round("GOLD", 166, -190, 9, 31.7, 37, 9, 12)
    # The red carpet from the bell tower to his feet
    _red_carpet(a, 90, 574, -42, 42)
    for k in range(14):  # petals, and a goblet somebody dropped
        d, w = rng.uniform(100, 560), rng.uniform(-36, 36)
        turned(a, d, w, rng.uniform(0, 90)).loft(("GOLD", "LINEN", "GREEN")[k % 3], (-1.8, 1.8, -1.3, 1.3), (-1.2, 1.2, -.9, .9), 2, 2.8)
    a.rod("BRASS", (262, 22, 3.5), (269, 25, 3.5), 1.5)
    a.round("RED", 256, 20, 7, 2, 2.7, 6, 8)


def _flags():
    """Strings of little flags from the bell tower's gallery to the towers and the two small turrets at the north end."""
    for k, (turn, to) in enumerate(((22.5, (654, 530, 682)), (67.5, (144, 884, 552)), (112.5, (-144, 884, 552)), (157.5, (-654, 530, 682)),
                                    (202.5, (-690, -396, 648)), (247.5, (-312, -464, 600)), (292.5, (312, -464, 600)), (337.5, (690, -396, 648)))):
        x, y = B.flat(B.EDGE - 4, turn)
        flags((x, y, B.FLOOR + C.LEDGE - 2), to, 26 if abs(to[0]) < 400 else 36, k)
    for k, turn in enumerate((45, 90, 135, 225, 270, 315)):  # and his banners under the gallery, high enough to walk below
        t = radians(turn)
        a = on(B.X + cos(t) * B.EDGE, B.Y + sin(t) * B.EDGE, (cos(t), sin(t)), "Banner", B.FLOOR)
        for w in (-62, 62):
            banner(a, 1, w, -74, 1, ("RED", "GREEN")[(k + (w > 0)) % 2], ("bell", "cross")[(k + (w > 0)) % 2], 19)


# --- What they tried ----------------------------------------------------------------------------

def _great_crossbow():
    """A crossbow as big as a cart, pointed at the bell. They were better at building it than at aiming it."""
    a = CROSSBOW
    for s in (-1, 1):
        a.box("BEAM", 36, 156, *sorted((s * 20, s * 27)), 4, 12, "d")
        for d in (44, 142):
            a.rod("BEAM", (d, s * 23.5, 12), (d + (10 if d < 99 else -6), s * 9, 36 if d < 99 else 50), 3.2)
    for d in (42, 92, 146):
        a.box("BEAM", d - 4, d + 4, -30, 30, 0, 5)
    up = lambda d: 34 + (d - 40) * .2  # it points up at the bell
    slab(a, "DOOR_WOOD", [(24, up(24) - 5), (160, up(160) - 5), (160, up(160) + 3), (24, up(24) + 3)], -7, 7)
    slab(a, "BEAM", [(24, up(24) + 3), (160, up(160) + 3), (160, up(160) + 6), (24, up(24) + 6)], -7, -2.6)
    slab(a, "BEAM", [(24, up(24) + 3), (160, up(160) + 3), (160, up(160) + 6), (24, up(24) + 6)], 2.6, 7)
    tip = 148
    a.box("IRON", tip - 5, tip + 5, -10, 10, up(tip) - 7, up(tip) + 7)
    for s in (-1, 1):  # its arms, and the string pulled back
        bend = ((tip, 8), (tip - 4, 30), (tip - 16, 50), (tip - 34, 64))
        for j, (p, q) in enumerate(zip(bend, bend[1:])):
            a.rod("FUR", (p[0], s * p[1], up(tip) + 1), (q[0], s * q[1], up(tip) + 1), 3.4 - .6 * j)
        a.rod("LINEN", (bend[-1][0], s * 64, up(tip) + 1), (62, s * 1.5, up(62) + 5), .8)
    a.rod("LOG", (62, 0, up(62) + 5.5), (164, 0, up(164) + 5.5), 1.4)
    a.round("IRON", 30, 0, 3, up(30) - 2, up(30) + 8, 3, 8)
    for s in (-1, 1):  # the winch
        a.rod("IRON", (34, s * 7, up(34)), (34, s * 17, up(34)), 1.6)
        hoop(a, "BEAM", (34, s * 17, up(34)), (1, 0, 0), (0, 0, 1), 13, 1.2, 8)
        for k in range(4):
            t = pi / 2 * k + .4
            a.rod("BEAM", (34, s * 17, up(34)), (34 + cos(t) * 12, s * 17, up(34) + sin(t) * 12), .9)
    a.block("frame", 18, 164, -32, 32, 76)
    a.block("arms", 110, 156, -66, 66, 76)
    for k in range(7):  # more bolts, by the wall
        a.rod("LOG", (6 + 3.4 * (k % 4), -98, 2 + 3 * (k // 4)), (7 + 3.4 * (k % 4), -46, 2 + 3 * (k // 4)), 1.3)
        a.rod("IRON", (7 + 3.4 * (k % 4), -46, 2 + 3 * (k // 4)), (7 + 3.4 * (k % 4), -38, 2 + 3 * (k // 4)), 1.9)
    a.block("bolts", 0, 22, -102, -34)
    sign(turned(a, 16, 76, 8), 0, 0, ("MISSED",), 9, 40, 34)
    a.block("sign", 6, 22, 42, 110, 60)
    # Where they went instead: into the roof, the gallery, and the floor
    far = on(0, 64, (.988, .156), "Bolts", 0)
    for d, w, z, rise in ((196, 52, 790, .16), (190, -40, 842, .2), (150, 20, 900, .24), (322, 84, 632, .1), (320, -58, 662, .12), (197, 60, 596, .12)):
        far.rod("LOG", (d - 6, w, z + 6 * rise), (d + 72, w, z - 72 * rise), 2)
        far.rod("RED", (d + 52, w, z - 52 * rise), (d + 72, w, z - 72 * rise), 4)


def _crane():
    """The treadwheel crane that brought the bell up. Two men walked inside the wheel. It broke when they tried to take it down."""
    a = CRANE
    d, up, r = 84, 64, 58
    for side in (-13, 13):
        spot = lambda k, q: (d + cos(pi / 8 * k) * q, side, up + sin(pi / 8 * k) * q)
        for k in range(16):
            a.rod("BEAM", spot(k, r), spot(k + 1, r), 2.5)
        for k in range(0, 16, 4):
            a.rod("BEAM", spot(k + 1, r), spot(k + 9, r), 2)
    for k in range(16):  # the boards they walked on
        t1, t2 = pi / 8 * k, pi / 8 * (k + 1)
        if k in (4, 5):
            continue  # two are missing
        at_ = lambda t, q: (d + cos(t) * q, up + sin(t) * q)
        slab(a, "PLANK", [at_(t1, r - 1), at_(t2, r - 1), at_(t2, r - 3.2), at_(t1, r - 3.2)], -12, 12)
    a.rod("LOG", (d, -40, up), (d, 46, up), 4.6)
    for s in (-1, 1):  # what the axle turns in
        w = s * 27
        for q in (-1, 1):
            a.rod("BEAM", (d + q * 34, w, 0), (d + q * 3, w, up + 4), 3.4)
        a.box("BEAM", d - 42, d + 42, w - 4, w + 4, 0, 6, "d")
        a.box("BEAM", d - 8, d + 8, w - 4, w + 4, up + 4, up + 10)
        # the arm that leans out over the wall
        a.rod("BEAM", (44, s * 22, 0), (-86, s * 6, 176), 4)
        a.rod("BEAM", (20, s * 27, 0), (20, s * 19, 34), 3)
        a.rod("BEAM", (d - 30, w, 4), (-40, s * 12, 112), 2.6)
    for z, q in ((60, 17), (110, 12), (150, 9)):
        a.rod("BEAM", (44 - 130 * z / 176, -q, z), (44 - 130 * z / 176, q, z), 2.4)
    a.rod("IRON", (-84, -8, 174), (-84, 8, 174), 2)
    slab(a, "DOOR_WOOD", [(-84 + 8 * cos(pi / 4 * k), 170 + 8 * sin(pi / 4 * k)) for k in range(8)], -2.5, 2.5)
    for k in range(6):  # rope on the axle, and the end that snapped
        hoop(a, "FUR", (d, 31 + 2.3 * k, up), (1, 0, 0), (0, 0, 1), 5.6, 1.1, 8)
    a.rod("FUR", (d, 36, up + 6), (-80, 2, 178), 1)
    a.rod("FUR", (-92, 0, 172), (-92.5, 0, 128), 1)
    for s in (-1, 0, 1):
        a.rod("FUR", (-92.5, 0, 129), (-92.5 + s * 2, s * 1.6, 120), .5)
    a.block("wheel", 24, 146, -34, 50, 128)
    a.block("arm", 0, 30, -34, 50, 90)
    # The rest of the rope, and the hook it came down with
    for k in range(3):
        hoop(a, "FUR", (62, -62, 1.4 + 2.4 * k), (1, 0, 0), (0, 1, 0), 15 - k, 1.3, 10)
    a.rod("FUR", (76, -60, 1.6), (118, -50, 1.4), 1.1)
    a.rod("IRON", (40, -60, 9), (50, -57, 9), 1.5)
    hoop(a, "IRON", (54, -56, 9), (1, 0, 0), (0, 1, 0), 4.6, 1.3, 7)
    a.block("rope", 40, 84, -80, -40, 20)
    sign(turned(a, 120, 74, 10), 0, 0, ("BROKEN",), 9, 38, 34)
    a.block("sign", 112, 128, 38, 110, 56)


def _beacon():
    """They lit it on the first night, and it's still burning. The whole valley could see it."""
    a = BEACON
    a.round("PLINTH", 78, 0, 42, 0, 7, 40, 12)
    a.round("STONE", 78, 0, 36, 7, 26, 32, 12)
    a.round("PLINTH", 78, 0, 35, 26, 31, 35, 12)
    for k in range(8):  # an iron basket
        t = pi / 4 * k
        u, v = cos(t), sin(t)
        a.rod("IRON", (78 + u * 14, v * 14, 31), (78 + u * 25, v * 25, 66), 1.5)
    for r, z in ((15.5, 36), (20, 50), (25, 65)):
        hoop(a, "IRON", (78, 0, z), (1, 0, 0), (0, 1, 0), r, 1.5, 8)
    a.round("SOOT", 78, 0, 14, 31, 36, 16, 8)
    for d, w, z, turn in ((70, -6, 36, 15), (84, 6, 36, 70), (78, 0, 44, 120), (74, 6, 51, 40)):
        a.model("p7_log_wood_small_01", d, w, z, turn, 1)
    for k, (d, w) in enumerate(((74, -7), (84, 6))):
        FIRES.append((f"Beacon {k}", *a.spot(d, w), FLOOR + 54, a.yaw))
    a.block("fire", 0, 120, -42, 48, 90)  # all the way to the wall: behind it is too tight to walk
    # Firewood, and an axe
    for d, w, z in ((20, -62, 0), (20, -100, 0), (20, -81, 21)):
        a.model("p7_log_wood_pile_01", d, w, z, 90)
    a.block("firewood", 0, 42, -122, -42, 44)
    a.round("LOG", 74, -92, 11, 0, 17, 10.5, 10)
    a.rod("BEAM", (74, -92, 19), (92, -84, 36), 1)
    a.loft("IRON", (70, 76, -94, -92), (72, 79, -94, -92), 15, 23)
    a.block("block", 62, 86, -104, -80)
    # A bed sheet for the next valley, painted so that it reads from up here too
    for w in (52, 138):
        a.rod("BEAM", (9, w, 0), (9, w, 118), 2)
    a.rod("BEAM", (9, 48, 114), (9, 142, 114), 1.5)
    board(a, 9.4, 54, 136, 62, 113, "sheet")
    write(a, "HELP", 132, 76, 22, 9.4, "RED", 3.2, 41)
    sign(a, 14, 95, ("NOBODY CAME",), 7, 34, 42, "SOOT")
    a.block("sheet", 0, 20, 48, 142, 116)


def _archery():
    """By Deadshot: two straw targets. Somebody has hung up his picture on one of them."""
    a = RANGE
    for w, face in ((-58, False), (58, True)):
        for s in (-1, 1):
            a.rod("BEAM", (22, w + s * 24, 0), (14, w + s * 7, 84), 2)
        a.rod("BEAM", (2, w, 0), (12, w, 82), 2)
        disc(a, "STRAW", w, 46, 27, 17, 25, 12)
        for k, (r, stuff) in enumerate(((23, "LINEN"), (16, "RED"), (9, "LINEN"), (4, "RED"))):
            if not face or k < 1:
                disc(a, stuff, w, 46, r, 25 + .6 * k, 25.6 + .6 * k, 12)
        if face:
            portrait(a, w, 27, 38, "king", 25.6)
        rng = random.Random(face + 3)
        for k in range(7 if face else 3):
            p, q = rng.uniform(-10, 10), rng.uniform(-13, 13)
            arrow(a, (25, w + p, 46 + q), (52, w + p * 1.3 + rng.uniform(-3, 3), 48 + q * 1.2), ("LINEN", "RED", "GREEN")[k % 3])
        a.block("target", 0, 32, w - 30, w + 30, 76)
    for d, w in ((66, -18), (92, 30), (48, 4)):  # and the ones that missed
        arrow(a, (d, w, .6), (d + 12, w + 5, 22))
    a.block("between", 0, 20, -30, 30, 40)
    for s, k in ((-14, 0), (2, 1), (16, 2)):  # bows against the wall
        for p, q in (((4, s, .6), (11, s + 3, 18.6)), ((11, s + 3, 18.6), (11, s + 3, 34.6)), ((11, s + 3, 34.6), (3, s, 52.6))):
            a.rod("DOOR_WOOD", p, q, .9)
        a.rod("LINEN", (4, s, .6), (3, s, 52.6), .4)


def _stones():
    """Stones to throw at whoever comes up the wall, and arrows by the barrel."""
    a = STORES
    for row, n in enumerate((4, 3, 2)):
        for j in range(n):
            for k in range(3 - row):
                stone(a, 14 + 14.6 * k + 7.3 * row, 24 + 14.6 * j + 7.3 * row, 11.4 * row, 7.6)
    a.block("heap", 0, 54, 14, 78, 34)
    for w, seed in ((-22, 1), (-50, 2)):
        tun(a, 20, w, 11.5, 30)
        rng = random.Random(seed)
        for k in range(8):
            t = 2 * pi * k / 8
            r = 7 * rng.uniform(.3, 1)
            arrow(a, (20 + cos(t) * r * .5, w + sin(t) * r * .5, 30), (20 + cos(t) * r * 1.3, w + sin(t) * r * 1.3, 52), ("LINEN", "RED", "GREEN")[k % 3])
    a.block("barrels", 0, 34, -66, -6, 54)
    for k, w in enumerate((-98, -84)):  # big shields to hide behind
        b = turned(a, 30 + 5 * k, w, 6 - 14 * k)
        b.box("DOOR_WOOD", 0, 2.4, -17, 17, 2, 62)
        flat(b, ("RED", "GREEN")[k], [(-15, 4), (15, 4), (15, 60), (-15, 60)], 2.4, 3)
        flat(b, "LINEN", [(-2.5, 4), (2.5, 4), (2.5, 60), (-2.5, 60)], 3, 3.6)
        b.rod("BEAM", (0, 0, 44), (-24, 0, 1), 1.5)
    a.block("shields", 0, 42, -116, -66, 62)


# --- Inside the tower tops ----------------------------------------------------------------------

def _ringer():
    """South-west: the bell ringer sleeps up here now, as far from the blame as possible."""
    a = RINGER
    cot(a, 40, 114, -92, -62, "GREEN")
    a.block("bed", 36, 116, -122, -60, 40)
    for k, (d, w, z, turn) in enumerate(((52, -77, 23, 10), (56, -80, 29, -14), (54, -74, 35, 30))):
        pillow(a, d, w, z, turn, .9)
    sign(a, 20, 0, ("IT WAS", "NOT ME"), 11, 44, 40)
    a.block("sign", -10, 24, -44, 44, 84)
    a.model("p7_stool_round_wood", 70, 74, 0)
    a.round("BRASS", 70, 74, 3, 17, 20, 5, 8)  # a bowl of wax, for his ears
    a.round("LIME", 70, 74, 4.4, 19.6, 20.4, 4.4, 8)
    for k in range(4):  # and the rope, which somebody cut to stop him
        hoop(a, "LINEN", (98, 84, 1.3 + 2.2 * k), (1, 0, 0), (0, 1, 0), 12 - .6 * k, 1.1, 10)
    a.rod("LINEN", (92, 74, 1.4), (78, 52, 1.2), 1)
    a.block("stool", 58, 112, 62, 120, 30)


def _pigeons():
    """South-east: the pigeons that should have carried a message for help. Dorota the cook got to them first."""
    a = PIGEONS
    a.box("PLANK", 18, 20, -62, 62, 12, 84)
    for k in range(5):
        a.box("DOOR_WOOD", 20, 38, -62, 62, 12 + 17.5 * k, 14 + 17.5 * k)
    for k in range(7):
        w = -62 + 20.4 * k
        a.box("DOOR_WOOD", 20, 37, w - .8 + (k == 0) - (k == 6), w + .8 + (k == 0) - (k == 6), 14, 82)
    for s in (-1, 1):
        a.box("BEAM", 20, 36, *sorted((s * 54, s * 58)), 0, 12)
    a.side("SHINGLE", [(12, 98), (48, 84), (48, 87), (12, 101)], -68, 68)
    rng = random.Random(9)
    for row in range(4):
        for j in range(6):
            w, z = -51.8 + 20.4 * j, 14 + 17.5 * row
            a.box("SOOT", 20, 20.6, w - 9, w + 9, z, z + 15)
            a.loft("STRAW", (23, 36, w - 8, w + 8), (25, 34, w - 6, w + 6), z, z + 2.2)
            what = rng.random()
            if what < .2:
                pigeon(a, 30, w, z + 1.6, rng.uniform(-50, 50), ("LEAD", "LIME")[j % 2])
            elif what < .4:
                for e in (-2, 2):
                    a.round("LINEN", 30, w + e, 1.4, z + 2, z + 4.6, .8, 6)
    a.block("loft", -10, 42, -84, 84, 96)
    sign(a, 76, -78, ("FOR PIE",), 9, 30, 32)
    a.block("sign", 66, 82, -116, -46, 46)
    a.model("p7_cai_basket_reed_b", 62, 78, 0, 30)
    for d, w, turn in ((98, 30, 40), (84, -26, 200)):  # two that got away, so far
        pigeon(a, d, w, 0, turn)
    for k in range(12):  # feathers
        turned(a, rng.uniform(50, 130), rng.uniform(-60, 70), rng.uniform(0, 180)).loft("LINEN", (-2.4, 2.4, -.6, .6), (-1.6, 1.6, -.4, .4), 0, .7)
    a.block("basket", 44, 80, 60, 118, 24)


def _roofers():
    """North-west: the roofers never finished either."""
    a = ROOFERS
    for w, n in ((-54, 9), (-30, 5), (-6, 7)):  # stacks of shingles
        for k in range(n):
            turned(a, 26, w, (k * 37) % 9 - 4).box("SHINGLE", -9, 9, -10, 10, 2.6 * k, 2.6 * k + 2.2)
    a.block("shingles", 0, 40, -90, 6, 30)
    for k in range(3):  # rolls of lead
        w = 24 + 13 * (k % 2) + 6.5 * (k // 2)
        a.rod("LEAD", (16, w, 6.5 + 11 * (k // 2)), (46, w, 6.5 + 11 * (k // 2)), 6)
    a.block("lead", 0, 50, 14, 90, 26)
    for d in (58, 96):  # a trestle with a beam they were cutting
        for s in (-1, 1):
            a.rod("BEAM", (d + 7 * s, 88, 0), (d, 82, 26), 1.8)
            a.rod("BEAM", (d + 7 * s, 70, 0), (d, 76, 26), 1.8)
    a.box("BEAM", 46, 112, 74, 84, 26, 35, "d")
    a.box("SILVER", 80, 80.7, 60, 92, 29, 39)
    a.rod("DOOR_WOOD", (80.4, 58, 29), (80.4, 58, 41), 1.2)
    a.block("trestle", 44, 114, 66, 118, 40)
    for s in (-8, 8):  # a ladder
        a.rod("BEAM", (74, -84 + s, 0), (48, -94 + s, 170), 1.8)
    for k in range(11):
        t = (k + .7) / 11.5
        a.rod("BEAM", (74 - 26 * t, -92 - 10 * t, 170 * t), (74 - 26 * t, -76 - 10 * t, 170 * t), 1)
    a.block("ladder", 40, 82, -122, -72, 120)
    a.model("p7_ven_old_wood_bucket_01", 98, -84, 0, 40)


def _camp():
    """North-east: the night watch. Nobody goes downstairs to bed any more."""
    a = CAMP
    ring(a, "STONE", 84, 0, 12, 18, 0, 6, 8)
    a.round("SOOT", 84, 0, 12, 0, 1.4, 12, 8)
    a.model("p7_log_wood_small_01", 82, -3, 1, 30, .7)
    a.model("p7_log_wood_small_01", 87, 3, 1, 100, .7)
    FIRES.append(("Night watch", *a.spot(84, 0), FLOOR + 8, a.yaw))
    for k in range(3):
        t = 2 * pi * k / 3 + .5
        a.rod("IRON", (84 + cos(t) * 24, sin(t) * 24, 0), (84, 0, 62), 1.1)
    a.rod("IRON", (84, 0, 60), (84, 0, 38), .6)
    a.round("IRON", 84, 0, 7, 22, 26, 10, 10)
    a.round("IRON", 84, 0, 10, 26, 35, 8.6, 10)
    a.round("RIDGE", 84, 0, 8, 34.4, 35.2, 8, 10)
    a.block("pot", 58, 110, -25, 25, 60)
    for k, (d, w, turn, stuff) in enumerate(((36, -36, 30, "RED"), (34, 34, -24, "GREEN"), (70, 82, -84, "FUR"))):  # bedrolls
        b = turned(a, d, w, turn)
        b.loft(stuff, (-13, 13, -34, 34), (-11, 11, -32, 32), 0, 3.4)
        b.loft("LINEN", (-9, 9, 19, 31), (-7, 7, 21, 29), 3.4, 7)
    a.block("beds", 0, 52, -76, 76, 12)
    a.model("p7_barrel_vintage_wood", 62, -88, 0, 10, .9)
    jug(a, 58, -92, 30)
    for d, w in ((66, -84), (68, -91)):
        a.box("LIME", d, d + 2, w, w + 2, 30, 32)
    a.block("barrel", 48, 78, -118, -74, 34)
    for k in range(3):
        a.rod("LOG", (10 + k, -24 + 22 * k, 0), (4, -20 + 21 * k, 92), 1)
        a.round("IRON", 4, -20 + 21 * k, 2, 91, 102, .3, 4)


def _pitch():
    """In the west gate tower: a pot of pitch over the gate, still hot."""
    a = PITCH
    ring(a, "STONE", 50, 0, 22, 32, 0, 15, 10)
    a.round("SOOT", 50, 0, 22, 0, 2, 22, 10)
    a.model("p7_log_wood_small_01", 47, -5, 2, 20, .8)
    a.model("p7_log_wood_small_01", 54, 5, 2, 90, .8)
    FIRES.append(("Pitch pot", *a.spot(50, 0), FLOOR + 8, a.yaw))
    for r1, r2_, z1, z2 in ((16, 26, 18, 25), (26, 29, 25, 36), (29, 27, 36, 48), (30, 30, 48, 51)):
        a.round("IRON", 50, 0, r1, z1, z2, r2_, 12)
    a.round("SOOT", 50, 0, 26, 51, 51.7, 26, 12)
    for s in (-1, 1):
        a.box("BEAM", 46, 54, *sorted((s * 36, s * 42)), 0, 62)
        a.rod("IRON", (50, s * 29, 46), (50, s * 37, 50), 2)
    a.rod("BEAM", (58, 4, 50), (82, 40, 66), 1.3)
    a.block("pot", 16, 84, -44, 44, 66)
    for k, (d, w, z) in enumerate(((20, 64, 0), (32, 74, 0), (26, 70, 11), (44, 78, 0))):
        stone(a, d, w, z, 7)
    a.block("stones", 8, 56, 54, 100, 26)
    a.model("p7_barrel_vintage_wood", 34, -72, 0, 50, .9)
    a.round("SOOT", 56, -66, 8, 0, .7, 6, 8)
    a.block("barrel", 14, 52, -100, -56, 34)


def _music():
    """In the east gate tower: the music for the big day. It stopped halfway through the first song."""
    a = MUSIC
    for w, r in ((-40, 15), (-6, 11)):  # drums
        for z1, z2, stuff in ((6, 8, "DOOR_WOOD"), (8, 26, "RED"), (26, 28, "DOOR_WOOD")):
            a.round(stuff, 46, w, r + (stuff != "RED"), z1, z2, None, 12)
        a.round("LINEN", 46, w, r - .4, 28, 28.7, r - .4, 12)
        for k in range(3):
            t = 2 * pi * k / 3
            a.rod("BEAM", (46 + cos(t) * r * .8, w + sin(t) * r * .8, 0), (46 + cos(t) * r * .8, w + sin(t) * r * .8, 7), 1.2)
    a.rod("LOG", (40, -44, 29.6), (54, -36, 29.6), .6)
    a.rod("LOG", (64, -30, .8), (76, -24, .8), .6)
    for w in (-58, 24, 58):
        a.model("p7_stool_round_wood", 66, w, 0)
    # Two long trumpets on a stand, with the bell on their flags
    for w in (10, 70):
        a.rod("BEAM", (22, w, 0), (22, w, 62), 1.8)
    a.rod("BEAM", (22, 6, 60), (22, 74, 60), 1.6)
    for k, z in enumerate((48, 63)):
        d = 20 + 4 * k
        a.rod("BRASS", (d, 72, z), (d, 8, z + 2), 1)
        a.rod("BRASS", (d, 8, z + 2), (d, 0, z + 2), 2.2)
        a.rod("BRASS", (d, 1, z + 2), (d, -3, z + 2), 3.6)
        if k:
            flat(a, "RED", [(28, z - 24), (54, z - 24), (54, z - 1), (28, z - 1)], d + 1, d + 1.7)
            flat(a, "GOLD", [(35, z - 20), (47, z - 20), (44, z - 9), (38, z - 9)], d + 1.7, d + 2.3)
    a.block("trumpets", -4, 30, -62, 92, 64)
    a.block("drums", 26, 64, -60, 8, 30)
    # A lute, face up on its stool
    for r1, r2_, z1, z2 in ((3, 7, 17.5, 20), (7, 7.6, 20, 22.4)):
        a.round("DOOR_WOOD", 66, 24, r1, z1, z2, r2_, 10)
    a.round("SOOT", 66, 24, 2, 22.4, 23, 2, 8)
    a.box("DOOR_WOOD", 65, 67, 31, 50, 20.6, 22.4, "d")


def _laundry():
    """By the east stairs. It was washing day."""
    a = LAUNDRY
    for w in (-96, 0, 96):
        a.rod("BEAM", (14, w, 0), (14, w, 92), 2)
    for w1, w2 in ((-96, 0), (0, 96)):
        a.rod("LINEN", (14, w1, 88), (14, (w1 + w2) / 2, 84), .5)
        a.rod("LINEN", (14, (w1 + w2) / 2, 84), (14, w2, 88), .5)
    sheet = lambda w1, w2, low, stuff: flat(a, stuff, [(w1, low), (w2, low + 1.5), (w2, 85), (w1, 85)], 13.6, 14.4)
    sheet(-88, -50, 24, "LINEN")
    sheet(12, 52, 20, "LINEN")
    for w, stuff in ((-26, "GREEN"), (75, "LINEN")):  # shirts, upside down
        flat(a, stuff, [(w - 11, 48), (w + 11, 48), (w + 11, 85), (w - 11, 85)], 13.6, 14.4)
        for s in (-1, 1):
            flat(a, stuff, [(w + s * 11, 48), (w + s * 11, 57), (w + s * 21, 40), (w + s * 15, 36)], 13.6, 14.4)
    for w in (-44, -6):  # the lord's stockings
        flat(a, "RED", [(w - 2.4, 54), (w + 2.4, 54), (w + 2.8, 85), (w - 2.8, 85)], 13.6, 14.4)
        flat(a, "RED", [(w - 2.4, 50), (w + 7, 50), (w + 7, 53), (w - 2.4, 56)], 14.4, 15)
    a.model("p7_cai_basket_reed_b", 15, 30, 0, 20)
    tun(a, 15, -24, 13, 16, "WATER")
    a.block("line", 0, 28, -100, 100, 88)


def make():
    if made:
        return  # tools/scene.py loads tools/layout.py a second time
    made.append(True)
    for part in (_bell, _tower_wall, _feast, _flags, _great_crossbow, _crane, _beacon, _archery, _stones, _ringer, _pigeons, _roofers, _camp, _pitch, _music, _laundry):
        part()
