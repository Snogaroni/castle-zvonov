"""What's in the gallery, the floor above the Great Chapel Hall: Lord Snogomir's own rooms.

Carved screens divide the open floor into a bedchamber, a library and a solar, and every tower has a small room. The lord
was a vain man, so his portrait hangs everywhere, even by the bath. The dead have crossed out a few. A red runner goes all
the way around the open middle, and marks the loop that has to stay clear.

It works like tools/hall.py, which most of the bigger pieces come from. tools/layout.py calls make() once.
"""
import random
from math import cos, pi, radians, sin

import castle as C
from hall import E, N, S, W, at, bell_sign, books, castle_tapestry, fireplace, framed_painting, goblet, jug, lectern, little_bell, loaf, pelt, plate, shield, spears, throne, woven
from village import PARTS, SHEETS, bench, candle_wheel, candles, chair, chest, four_poster, r2, table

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
    """A sculpted wheel of candles, chained to this floor's high ceiling."""
    candle_wheel(a, d, w, z, r, CEILING)


# Where each rug is in tools/pictures/gallery-rugs.png: left, top, wide, high (of 2048 by 4096). FLOORS in tools/props/brush.js paints them
RUGS = {"runner1": (0, 0, 342, 4096), "runner2": (342, 0, 342, 4096), "solar": (684, 0, 1364, 1202), "library": (684, 1202, 1364, 1091),
        "children": (684, 2293, 800, 800), "corner1": (1484, 2293, 342, 342), "corner2": (1484, 2635, 342, 342), "bed": (684, 3093, 1200, 750)}
_dice = random.Random(31)
RUCKS = [(_dice.uniform(-480, 480), _dice.uniform(-400, 400), _dice.uniform(9, 20), _dice.uniform(.5, 1.3)) for _ in range(190)]


def _lie(x, y):
    """How high a rug lies here. It's rucked up in places."""
    return round(FLOOR + .35 + min(1.5, sum(h * max(0, 1 - ((x - a) ** 2 + (y - b) ** 2) / r ** 2 / 2) ** 2 for a, b, r, h in RUCKS if abs(x - a) < 30 and abs(y - b) < 30)), 2)


def rug(tag, look, x1, y1, x2, y2, across=12, along=12, where=lambda s, t: (s, t)):
    """A painted rug. where(s, t) says which part of its picture goes s of the way east and t of the way north (right and up, 0 to 1)."""
    left, top, wide, high = RUGS[look]
    nx, ny = max(2, round((x2 - x1) / across)), max(2, round((y2 - y1) / along))
    rows = []
    for i in range(nx + 1):
        x, row = x1 + (x2 - x1) * i / nx, []
        for j in range(ny + 1):
            y = y1 + (y2 - y1) * j / ny
            u, v = where(i / nx, j / ny)
            row.append((round(x, 2), round(y, 2), _lie(x, y), (left + .7 + u * (wide - 1.4)) / 2048, (top + .7 + (1 - v) * (high - 1.4)) / 4096))
        rows.append(row)
    for i in range(0, nx, 16):
        for j in range(0, ny, 16):
            SHEETS.append((f"{tag} {i} {j}", "gallery_rugs", [row[j:j + 17] for row in rows[i:i + 17]]))


def carpet(a, d1, d2, w1, w2, look):
    (p, q), (r, s) = a.spot(d1, w1), a.spot(d2, w2)
    rug(f"{a.tag} rug", look, min(p, r), min(q, s), max(p, r), max(q, s))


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
        kind = "zvonov_curtainred" if cloth == "RED" else "zvonov_curtaingreen"
        for s in (-1, 1):
            a.model(kind, 4, w + s * (wide / 2 + 6), 150, 0 if s > 0 else 180)


def window_seat(a, w1, w2, cloth="RED"):
    mw, sc = (w1 + w2) / 2, round((w2 - w1) / 66, 3)
    a.model("zvonov_windowseat", 0, mw, 0, 0, sc)
    a.model("zvonov_seatred" if cloth == "RED" else "zvonov_seatgreen", 0, mw, round(17 * sc, 2), 0, sc)
    a.block("seat", 0, 22, w1, w2)


def screen(a, w1, w2, high=92):
    """A carved wooden screen: linenfold panels below, turned spindles above."""
    mw, sc = (w1 + w2) / 2, round((w2 - w1) / 104, 3)
    a.model("zvonov_screen", 0, mw, 0, 0, sc)
    a.block("screen", -4, 4, w1, w2, 84)


FRAME = "p7_picture_frame_fancy_05"   # the Mod Tools' dark wooden frame. It stands 60.3 high and 44 wide, and faces its own -y


def portrait(a, w, z, high, look="king", d=0.0):
    """Snogomir, the Mad King, by a painter who was paid well: one flat picture in a wooden frame. z is the bottom of the
    frame, and d is where its back is. look is a picture from tools/pictures: king, king_saint, king_torn, or king_full."""
    k = high / 60.3
    a.model(FRAME, d, w - 22 * k, z, 90, round(k, 3))
    # Just in front of the frame's own picture, with its edges tucked into the slanting inside of the wood
    a.hanging(look, d + .82 * k, w - 16.45 * k, w + 16.45 * k, z + 5.75 * k, z + 55.05 * k)


def cot(a, d1, d2, w1, w2, cloth):
    """A narrow wooden bed with quilted blanket. Its head is at d1."""
    sc = round((d2 - d1) / 66, 3)
    a.model("zvonov_cotred" if cloth == "RED" else "zvonov_cotgreen", (d1 + d2) / 2, (w1 + w2) / 2, 0, 0, sc)
    a.block("bed", d1, d2, w1, w2, 40)


# --- The open floor ------------------------------------------------------------------------------

def _runner():
    """All the way around the open middle, along the loop L2 in tools/layout.py. Each side is two lengths that meet in the middle."""
    k = 0
    for side in (-1, 1):
        for half in (-1, 1):
            flip, look = k // 2 % 2, f"runner{1 + (k + k // 2) % 2}"
            lo, hi = sorted((0, half * 430))
            part = lambda s, t, h=half, f=flip: ((1 - t if f else t), (s if h < 0 else 1 - s))
            y1, y2 = sorted((side * 350, side * 386))
            rug(f"Runner {k}", look, lo, y1, hi, y2, 13.5, 9, part)
            lo, hi = sorted((0, half * 350))
            x1, x2 = sorted((side * 430, side * 466))
            other = f"runner{1 + (k + k // 2 + 1) % 2}"
            rug(f"Runner {k + 4}", other, x1, lo, x2, hi, 9, 11, lambda s, t, h=half, f=flip: ((1 - s if f else s), (t if h < 0 else 1 - t) * .8))
            x, y = sorted((half * 430, half * 466)), (y1, y2)
            rug(f"Runner corner {k}", "corner1" if half == side else "corner2", x[0], y[0], x[1], y[1], 9, 9, lambda s, t, h=half, v=side: ((s if h < 0 else 1 - s), (t if v < 0 else 1 - t)))
            k += 1


def _south():
    """Along the south wall: more of his face, and benches for looking down into the hall."""
    a = on(0, -480, N, "Gallery south")
    for w, look in ((-606, "king_full"), (-378, "king_torn"), (378, "king_saint"), (606, "king")):
        portrait(a, w, 46, 62, look)
    for w in (-492, 492):
        glaze(a, w, cloth="GREEN")
    for s in (-1, 1):
        b = on(s * 190, -240, S, "Gallery south")
        bench(b, 3, 18, -46, 46)
        b.block(f"bench {s}", 0, 19, -46, 46)
    for x, y, out, field, sign in ((-368, -192, S, "GREEN", "band"), (368, -192, S, "RED", "bell"), (-368, 256, N, "RED", "cross"), (368, 256, N, "GREEN", "bell"), (-368, -192, W, "RED", "bell"), (368, -192, E, "GREEN", "cross")):
        shield(on(x, y, out, "Gallery column"), 29.2, 0, 66, field, sign)


def _stair_tapestries():
    """On the walls over the two stairs up from the hall, a torch between each pair."""
    framed_painting(on(-736, -215, E, "Tapestry"), "hunt_painting", -44, 44, 30, 142)   # the stag hunt
    framed_painting(on(-736, -45, E, "Tapestry"), "bell_painting", -38, 38, 30, 142)    # the day the bell came home
    castle_tapestry(on(736, -218, W, "Tapestry"), -62, 62, 38, 138)
    portrait(on(736, -45, W, "Tapestry"), 0, 34, 106, "king_full")


def _council():
    """The valley on a table, with every village that ought to hear the bell."""
    a = on(0, 446, N, "Council table")
    a.model("zvonov_counciltable", 0, 0, 0)
    a.model("zvonov_valley", 0, -14, 31)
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
    b.model("zvonov_fourposter", 50, 0, 0)
    chest(b, 102, 122, -28, 28)
    b.block("bed", 0, 124, -42, 42, 60)
    glaze(a, 345, cloth="RED")
    glaze(a, 524, cloth="RED")
    window_seat(a, 316, 380)
    # A washstand under the torch
    table(a, 1, 17, 416, 452, 29)
    a.model("zvonov_basin", 9, 428, 29)
    jug(a, 9, 444, 29)
    a.block("washstand", 0, 18, 415, 453)
    f = on(-528, 476, E, "Bedchamber fire")
    fireplace(f, 50, "GREEN")
    f.block("fire", 0, 46, -50, 50, 84)
    pelt(f, 82, -10, .85)
    t = on(-378, 470, W, "Bedchamber")
    throne(t, 0)
    t.block("chair", 0, 25, -19, 19, 60)
    rug("Bedside rug", "bed", -398, 512, -318, 562, 10, 10)
    # Two screens make a room of it. The first thing he saw every morning was himself
    s = on(-350, 420, N, "Bedchamber screen")
    screen(s, -50, 50)
    portrait(s, 0, 34, 54, "king_saint", 2.6)
    s = on(-219, 550, E, "Bedchamber screen")
    screen(s, -52, 52)
    portrait(s, 0, 32, 56, "king_torn", 2.6)
    # Supper from Dorota, the cook. He never came out for it
    t = on(-318, 402, S, "Supper")
    t.box("PLANK", -8, 8, -13, 13, 0, 1.6)
    plate(t, 0, -4, 1.6)
    loaf(t, 0, -4, 2.4)
    goblet(t, 2, 8, 1.6)


def _bath():
    """In the north-west tower, next to the bedchamber. A portrait hangs here too."""
    a = on(-714, 704, S, "Bath")
    a.model("zvonov_bathtub", 0, 0, 0)
    a.block("tub", -30, 30, -30, 30)
    # A linen tent over it, open towards the room (origin is 60 over the floor)
    a.model("zvonov_bathtent", 0, 0, 60, 25)
    a.rod("IRON", (0, 0, 148), (0, 0, CEILING), .8)
    a.model("zvonov_stool", 48, -14)
    a.model("p7_ven_old_wood_bucket_01", 36, 34, 0, 20)
    a.model("p7_ven_old_wood_bucket_01", 50, 30, 0, 80, .9)
    portrait(on(-767, 517, N, "Bath"), 0, 56, 38, "king_saint")
    # Towels on a rail
    c = on(-891, 640, E, "Bath")
    c.model("zvonov_towelrail", 9.5, 0, 0)
    c.block("towels", 0, 16, -27, 27)
    wheel(on(-768, 640, N, "Bath"), 0, 0)


# --- The library, in the north-east --------------------------------------------------------------------

def _library():
    a = on(528, 487, W, "Library")
    for k, (w1, w2) in enumerate(((-59, -1), (1, 59))):
        books(a, w1, w2, 0, 13, 108, 11 + k, False)
    a.block("books", 0, 24, -61, 61, 84)
    a.model("zvonov_ladder", 0, 17, 0)
    b = on(350, 433, N, "Library")  # a double bookcase stands in for a screen on this side
    books(b, -52, 52, 1, 13, 88, 21, False)
    books(on(350, 433, S, "Library"), -52, 52, 1, 13, 88, 22, False)
    b.block("bookcase", -14, 14, -54, 54, 84)
    w = on(0, 608, S, "Library")  # w is west of the middle, so this side is below 0
    glaze(w, -345, cloth="GREEN")
    glaze(w, -524, cloth="GREEN")
    window_seat(w, -380, -310, "GREEN")
    portrait(w, -266, 46, 64, "king_full")
    # A reading table
    t = on(318, 522, N, "Library")
    table(t, -17, 17, -48, 48)
    carpet(t, -56, 56, -70, 70, "library")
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
    a.model("zvonov_orrery", 0, 0, 0)
    a.block("heavens", -26, 26, -26, 26, 80)
    b = on(767, 517, N, "Star room")  # the chart
    b.model("zvonov_starchart", 0, 0, 78, 0, .68)
    t = on(891, 634, W, "Star room")
    table(t, 5, 31, -30, 24)
    t.box("LINEN", 9, 27, -24, 4, 31, 31.6)
    for p, q in ((13, -19), (17, -10), (22, -15), (15, -3), (24, -5)):
        t.box("RED", p - .7, p + .7, q - .7, q + .7, 31.6, 32.2)
    t.model("p7_book_vintage_open_03", 16, 14, 31, 180)
    t.model("p7_candle_med_on", 25, 20, 31)
    t.model("zvonov_stool", 42, -6)
    t.block("table", 0, 33, -32, 26)
    wheel(on(768, 640, N, "Star room"), 0, 0)


# --- The solar, in the apse --------------------------------------------------------------------------

def _solar():
    """The lady's sitting room. Her tapestry of the bell stops halfway up."""
    carpet(on(0, 720, N, "Solar"), -74, 74, -84, 84, "solar")
    for s, out in ((-1, E), (1, W)):
        a = on(s * 224, 700, out, f"Solar {'east' if s > 0 else 'west'}")
        glaze(a, 0, 55, "RED")
        window_seat(a, -32, 32, ("RED", "GREEN")[s > 0])
    a = on(-196, 634, E, "Tapestry frame")
    a.model("zvonov_loom", 0, 0, 0)
    a.block("frame", -28, 13, -40, 40, 80)
    a.model("zvonov_stool", 30, 4, 0, 20)
    a.model("zvonov_yarnbasket", 32, 26, 0, 30)
    # A spinning wheel
    a = on(-164, 778, N, "Spinning wheel")
    a.model("zvonov_spinwheel", 0, 0, 0)
    a.block("wheel", -21, 20, -8, 12)
    # A harp and a cradle across from them
    a = on(170, 786, S, "Harp")
    a.model("zvonov_harp", 0, 0, 0)
    a.block("harp", -8, 30, -8, 8)
    a = on(182, 640, W, "Cradle")
    a.model("zvonov_cradle", 0, 0, 0)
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
    carpet(c, -40, 34, -40, 34, "children")
    # A horse on wheels, and lead soldiers around a castle made of blocks
    h = on(-742, -530, (cos(radians(35)), sin(radians(35))), "Toy horse")
    h.model("zvonov_toyhorse", 0, 0, 1.5)
    c.model("zvonov_toysoldiers", 20, -3, 1.5)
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
    a.model("zvonov_gametable", 0, 0, 0)
    goblet(a, 13, 14, 30)
    for d, w in ((-17, -10), (16, -12)):
        goblet(a, d, w, 30, "SILVER")
    jug(a, -19, 5, 30)
    a.block("table", -26, 26, -26, 26)
    t = on(846, -535, W, "Games")
    throne(t, 0)
    t.block("chair", 0, 25, -19, 19, 60)
    for d, w in ((39, -8), (-14, -38), (-39, 6)):
        a.model("zvonov_stool", d, w, 0, 40 * d)
    b = on(768, -637, N, "Games")
    b.model("p7_barrel_vintage_wood", 24, -4)
    b.round("RIDGE", 24, -4, 3.4, 33, 38, 4.7)
    b.round("RIDGE", 24, -4, 4.7, 38, 44, 2.3)
    b.model("p7_cai_basket_reed_b", 22, 24, 0, 30, .8)
    b.block("barrel", 6, 40, -20, 34)
    wheel(on(768, -512, N, "Games"), 0, 0)


def _wardrobe():
    """In the west gate tower: his robes, boots, hats, and a gilded silver mirror."""
    a = on(-349, -560, E, "Wardrobe")
    a.model("zvonov_robestand", 26, 0, 0)
    for name, w, turn in (("robeking", 17, 8), ("robegreen", -5, -48), ("robecloak", -17, -58), ("nightshirt", -28, -62)):
        a.model(f"zvonov_{name}", 26, w, 66, turn)
    for name, w, turn in (("boots", -20, 10), ("redboots", 0, -6), ("pointyshoes", 20, 14)):
        a.model(f"zvonov_{name}", 42, w, 0, turn)
    a.block("robes", 0, 40, -38, 38, 72)
    b = on(-248, -661, N, "Wardrobe")
    chest(b, 7, 29, -28, 28)
    b.model("zvonov_kinghat", 18, -12, 20, 18)
    b.model("zvonov_hoodhat", 19, 12, 20, -24)
    b.block("chest", 0, 30, -29, 29)
    m = on(-166, -566, W, "Mirror")
    m.model("zvonov_mirror", 3, 0, 0)
    m.block("mirror", -3, 11, -14, 14, 70)
    wheel(on(-248, -560, N, "Wardrobe"), 0, 0, 112, 20)


def _watch():
    """In the east gate tower: crossbows for the windows over the gate, and a bed for the watchman who should be awake."""
    a = on(248, -661, N, "Watch")
    table(a, 7, 31, -30, 30)
    a.model("zvonov_crossbow", 19, -12, 31, 14)
    a.model("zvonov_crossbow", 19, 14, 31, -18)
    a.block("table", 0, 32, -31, 31)
    b = on(349, -560, W, "Watch")
    b.model("zvonov_boltbarrel", 24, 14, 0, 20)
    b.block("bolts", 12, 36, 2, 26)
    b.model("zvonov_stool", 30, -20)
    c = on(147, -560, E, "Watch")
    c.model("zvonov_strawbed", 21, -2, 0)
    c.block("straw bed", 4, 38, -35, 32)
    wheel(on(248, -560, N, "Watch"), 0, 0, 112, 20)


def _armour(a, d, w, cloth, sign):
    a.model("zvonov_armourred" if cloth == "RED" else "zvonov_armourgreen", d, w, 0)
    if sign != "bell":
        shield(a, d + 10.2, w + 2, 18, "RED", "band")
    a.block(f"armour {w}", d - 12, d + 13, w - 18, w + 18, 76)


def _wings():
    """West: the armoury. East, around Juggernog: what he shot."""
    a = on(-768, 280, W, "Armoury")
    portrait(a, 0, 44, 78, "king_full")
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
        a.model("zvonov_antlers", 0, w, 86, 0, size)
    bench(a, 3, 18, -42, 66)
    a.model("zvonov_furthrow", 0, 2, 0)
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
