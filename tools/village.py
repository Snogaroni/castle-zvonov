"""The main gate and its drawbridge, the village outside the wall, and every house you can walk into, with its furniture.

tools/layout.py calls make() once, then uses the lists below. tools/greybox.py draws them in the game, and tools/scene.py in
the browser castle, so nothing here knows about textures: a part only names what it's made of.

  WALLS    (name, outline, bottom, top, kind). kind: parapet, gate, rail, crypt, house or tower (see SKINS), deck, or unseen
           (only stops you, such as a fence)
  CLIPS    the same without a kind: see-through, and nothing gets past
  PARTS    what you see but walk through: ("prism", stuff, outline, bottom, top, which way the boards run),
           ("loft", stuff, low outline, high outline, bottom, top), ("up", stuff, frame, shape, near, far),
           ("rod", stuff, one end, other end, half its thickness), ("log", stuff, x, y, half its width, bottom, top),
           ("picture", name, corners), ("skin", stuff, middle, how far out, [(from, to) in degrees], bottom, top): a smooth curved
           surface over a wall made of flat pieces
  DECKS    solid timber you walk on or under that isn't a floor of its own
  MODELS   stock props: (model, x, y, z, turn, size)
"""
import hashlib
import json
import random
from math import atan2, cos, degrees, hypot, pi, radians, sin
from pathlib import Path
from typing import NamedTuple

import castle as C
import mapfile as M

WALLS, CLIPS, PARTS, DECKS, MODELS, TREES = [], [], [], [], [], []
SKINS = {}      # house wall: (what its outside is made of, the outline of the room inside it, and what it's made of in there if not plaster)
ROOMS = []      # (name, outline, floor, ceiling) of every new room, for the light
LAMPS = []      # (name, x, y, z): candle light
FIRES = []      # (name, x, y, z, which way it faces): a fire with its own light
TORCHES = []    # (name, x, y, floor, how high up)
HOUSES = {}     # key: House
HOUSE_DOORS = []
PLAN = []       # the closed houses for the map drawings: (outline, colour)
WINDOWS = []    # boarded windows that zombies climb out of: {"id", "at", "yaw", "z", "poly", "room", "spots"}
LIT = {}         # rooms that aren't square: {name: [(box, bottom, top)]}. Indoor light comes in boxes, and a box around a round tower would stick out through its wall
BACKYARD = []   # outlines inside the village that nobody can get to: the closed rooms behind those windows

# The south wall, from the courtyard out: inner face, wall walk, outer face, then the far bank of the ditch
IN, WALK_IN, WALK_OUT, OUT, BANK = -1648, -1712, -1872, -1936, -2128
GATE = 96                       # half the width of the gate
FLAT = (520, 520, 530, 540)     # half the straight stretch of each ring of the wall here
MOUTH = -1376                   # where the gatehouse starts, in the courtyard
STEPS = -1504                   # and where the steps down through it end
BRIDGE, GATE_STAIR, TIMBER_STAIR = 20, 18, 21  # door numbers
BED = -120                      # the bottom of the ditch
DITCH_WALLS = range(13, 22)     # the stretches of the outer wall that stand in the ditch
FAR = -3240                     # the far gate
# The inside of the village's palisade, from the castle's wall on the west side all the way round to the wall on the east side
PALISADE = [(-1853, -1088), (-2037, -1209), (-2140, -1420), (-2070, -1740), (-1850, -2040), (-1880, -2360), (-1720, -2760), (-1330, -2960), (-900, -3030), (-520, -3200), (-112, FAR),
            (112, FAR), (470, -3130), (860, -3190), (1290, -3150), (1610, -2890), (1700, -2480), (1580, -2150), (1960, -1890), (2210, -1620), (2170, -1350), (2037, -1209), (1853, -1088)]
ROOM_TOP = 384                  # the room over the gate, which the wall walk goes through
LEAF = 190                      # how long the bridge is
SKY = 512


def r2(p):
    return round(p[0], 2), round(p[1], 2)


SIGNS = []      # painted boards, sheets, and words. tools/props paints them all into one picture. See board() and write() in forge.py
PAINTINGS = ("king", "king_saint", "king_torn", "king_full", "castle_painting", "hunt_painting", "bell_painting")   # in tools/pictures: a big one for the game and a small one for the browser


EARTH = []      # (name, rows of points (x, y, z)): soft heaps and ridges of earth that you walk through
SHEETS = []     # (name, picture, rows of points (x, y, z, across, down)): bendy sheets with one of these pictures on them. 0 to 1 is the whole picture
# Painted by tools/props/brush.js into tools/pictures. cut: with holes and edges you can see past. see: soft edges, like a stain
LAID = {"altar_painting": "solid", "altar_cloth": "solid", "hall_rug": "cut", "gallery_rugs": "cut", "ivy": "cut", "stains": "see", "washing": "cut"}


class At:
    """A house's own ruler: d is out from its back wall towards the door, w is along it. Heights are from its floor."""

    def __init__(self, x, y, out, z, tag):
        self.x, self.y, (self.nx, self.ny), self.z, self.tag = x, y, out, z, tag
        self.tx, self.ty = self.ny, -self.nx
        self.yaw = round(degrees(atan2(self.ny, self.nx)) % 360, 2)

    def spot(self, d, w):
        return r2((self.x + self.nx * d + self.tx * w, self.y + self.ny * d + self.ty * w))

    def quad(self, d1, d2, w1, w2):
        return [self.spot(d1, w1), self.spot(d1, w2), self.spot(d2, w2), self.spot(d2, w1)]

    def box(self, stuff, d1, d2, w1, w2, z1, z2, along="w"):
        way = (self.tx, self.ty) if along == "w" else (self.nx, self.ny)
        PARTS.append(("prism", stuff, self.quad(d1, d2, w1, w2), self.z + z1, self.z + z2, way))

    def loft(self, stuff, low, high, z1, z2):
        """low and high are (d1, d2, w1, w2)."""
        PARTS.append(("loft", stuff, self.quad(*low), self.quad(*high), self.z + z1, self.z + z2))

    def side(self, stuff, shape, w1, w2):
        """A shape of (d, height) points, stretched along the wall."""
        PARTS.append(("up", stuff, (self.x, self.y, self.nx, self.ny), [(d, self.z + z) for d, z in shape], -w2, -w1))

    def front(self, stuff, shape, d1, d2):
        """A shape of (w, height) points, pushed out from the wall."""
        PARTS.append(("up", stuff, (self.x, self.y, self.tx, self.ty), [(w, self.z + z) for w, z in shape], d1, d2))

    def rod(self, stuff, a, b, r):
        PARTS.append(("rod", stuff, (*self.spot(a[0], a[1]), self.z + a[2]), (*self.spot(b[0], b[1]), self.z + b[2]), r))

    def round(self, stuff, d, w, r, z1, z2, r2_=None, sides=8):
        x, y = self.spot(d, w)
        ring = lambda k: [r2(p) for p in C.ngon(x, y, k, sides)]
        PARTS.append(("loft", stuff, ring(r), ring(r if r2_ is None else r2_), self.z + z1, self.z + z2))

    def model(self, name, d, w, z=0.0, turn=0, size=1):
        """turn 0 faces the way the house does."""
        pitch, yaw, roll = turn if isinstance(turn, tuple) else (0, turn, 0)
        yaw = (yaw + self.yaw) % 360
        MODELS.append((name, *self.spot(d, w), self.z + z, (pitch, yaw, roll) if pitch or roll else yaw, size))

    def block(self, what, d1, d2, w1, w2, high=44):
        """Players and zombies walk around this."""
        WALLS.append((f"{self.tag} {what}", self.quad(d1, d2, w1, w2), self.z, self.z + high, "unseen"))

    def picture(self, name, d1, d2, w1, w2, z):
        """A rug: a whole picture lying on the floor."""
        PARTS.append(("picture", name, [(*p, self.z + z) for p in self.quad(d1, d2, w1, w2)]))

    def hanging(self, name, d, w1, w2, z1, z2):
        """The same on a wall, facing the door. name is a rug, or a painting from tools/pictures."""
        a, b = self.spot(d, w1), self.spot(d, w2)
        PARTS.append(("picture", name, [(*b, self.z + z1), (*a, self.z + z1), (*a, self.z + z2), (*b, self.z + z2)]))


def sign_key(sign):
    """The same size, board, and words always give the same key, which is how a sign finds its picture in tools/props/signs.json."""
    return hashlib.sha1(json.dumps([sign["size"], sign["back"], sign["lines"]]).encode()).hexdigest()[:12]


def sign_picture(sign, _found={}):
    """Where a sign is in the big picture of all of them: (left, top, right, bottom), from 0 to 1."""
    if not _found:
        _found.update(json.loads((Path(__file__).parent / "props" / "signs.json").read_text()))
    key = sign_key(sign)
    if key not in _found:
        raise SystemExit(f"A sign hasn't been painted yet: {[line[0] for line in sign['lines']]}. Run py tools/props/serve.py, open http://127.0.0.1:8796 and press the button")
    return _found[key]


# --- Roofs ----------------------------------------------------------------------------------

def flared_roof(a, d1, d2, w1, w2, high, rise, over=26, back=None):
    """A steep shingle roof that bends outward at the eaves, with pale caps along every ridge. back is how far it reaches
    behind the house: 0 if that's the castle wall."""
    back = over if back is None else back
    eave = d1 - back, d2 + over, w1 - over, w2 + over
    bend = d1 + 16, d2 - 16, w1 + 16, w2 - 16
    long, deep = bend[3] - bend[2], bend[1] - bend[0]
    md, mw = (bend[0] + bend[1]) / 2, (bend[2] + bend[3]) / 2
    half = max(6, abs(long - deep) / 2 + min(long, deep) * .1)
    ridge = (md - 1.5, md + 1.5, mw - half, mw + half) if long >= deep else (md - half, md + half, mw - 1.5, mw + 1.5)
    z0, z1, z2 = high - 5, high + 21, high + 21 + rise
    a.loft("SHINGLE", eave, bend, z0, z1)
    a.loft("SHINGLE", bend, ridge, z1, z2)
    corners = lambda q: [(q[i], q[j]) for i, j in ((0, 2), (0, 3), (1, 3), (1, 2))]
    for (e, b, t) in zip(corners(eave), corners(bend), corners(ridge)):
        a.rod("RIDGE", (*e, z0 + 2), (*b, z1 + 1), 3)
        a.rod("RIDGE", (*b, z1 + 1), (*t, z2 - 1), 3)
    ends = [(md, ridge[2] - 4, z2 + 1), (md, ridge[3] + 4, z2 + 1)] if long >= deep else [(ridge[0] - 4, mw, z2 + 1), (ridge[1] + 4, mw, z2 + 1)]
    a.rod("RIDGE", *ends, 3.6)
    for e in ends:  # a little spike at each end
        a.round("IRON", e[0], e[1], 2.4, z2 + 2, z2 + 26, .8, 6)
    return z2


# --- Furniture --------------------------------------------------------------------------------

def table(a, d1, d2, w1, w2, high=31):
    along_d = (d2 - d1) > (w2 - w1)
    lo, hi = (d1, d2) if along_d else (w1, w2)
    sc = round(high / 31, 3)
    span, seg = hi - lo, 64 * sc
    n = max(1, int((span + seg - 10) // seg))
    for k in range(n):
        m = (lo + hi) / 2 if n == 1 else lo + seg / 2 + (span - seg) * k / (n - 1)
        md, mw = (m, (w1 + w2) / 2) if along_d else ((d1 + d2) / 2, m)
        a.model("zvonov_table", md, mw, 0, 90 if along_d else 0, sc)


def bench(a, d1, d2, w1, w2, high=18):
    along_d = (d2 - d1) > (w2 - w1)
    lo, hi = (d1, d2) if along_d else (w1, w2)
    sc = round(high / 18, 3)
    span, seg = hi - lo, 58 * sc
    n = max(1, int((span + seg - 10) // seg))
    for k in range(n):
        m = (lo + hi) / 2 if n == 1 else lo + seg / 2 + (span - seg) * k / (n - 1)
        md, mw = (m, (w1 + w2) / 2) if along_d else ((d1 + d2) / 2, m)
        a.model("zvonov_bench", md, mw, 0, 90 if along_d else 0, sc)


def chair(a, d, w, way):
    """way: 1 if its back is away from the back wall, -1 if it's towards it."""
    a.model("zvonov_chair", d, w, 0, 180 if way > 0 else 0)


def chest(a, d1, d2, w1, w2, high=20):
    sc = round(min((d2 - d1) / 22, (w2 - w1) / 40, high / 20), 3)
    a.model("zvonov_chest", (d1 + d2) / 2, (w1 + w2) / 2, 0, 0, sc)


def coat_rack(a, wall, d1, d2, cloaks):
    """A pegged board on a side wall, with cloaks on some of the pegs. wall is where that wall is: below 0 is the left one."""
    way = 1 if wall < 0 else -1
    face = lambda w1, w2: sorted((wall + way * w1, wall + way * w2))
    a.box("DOOR_WOOD", d1, d2, *face(0, 2), 66, 73, "d")
    n = max(3, round((d2 - d1) / 13))
    for k in range(n):
        d = d1 + (d2 - d1) * (k + .5) / n
        a.rod("BEAM", (d, wall + way * 1.5, 69), (d, wall + way * 7, 71.5), 1)
        if k < len(cloaks) and cloaks[k]:
            a.loft(cloaks[k], (d - 8, d + 8, *face(2.2, 9)), (d - 3.5, d + 3.5, *face(2.2, 5)), 26, 69)


def shelf(a, d, w1, w2, z, way=1, deep=11):
    """A board on a wall, on two brackets."""
    lo, hi = sorted((d, d + way * deep))
    a.box("PLANK", lo, hi, w1, w2, z, z + 2)
    for w in (w1 + 6, w2 - 8):
        shape = [(d, z), (d + way * (deep - 2), z), (d, z - 9)]
        a.side("BEAM", shape, w, w + 2)


def four_poster(a, d1, d2, w1, w2, cloth):
    """A bed with a roof and curtains. Its head is at d1."""
    for d in (d1, d2 - 4):
        for w in (w1, w2 - 4):
            a.box("BEAM", d, d + 4, w, w + 4, 0, 88)
    a.box("PLANK", d1 + 1, d2 - 1, w1 + 1, w2 - 1, 10, 18, "d")
    a.box("LINEN", d1 + 4, d2 - 4, w1 + 3, w2 - 3, 18, 25)
    a.box(cloth, d1 + 26, d2 - 3, w1 + 2, w2 - 2, 20, 27.5)
    a.box("FUR", d2 - 34, d2 - 3.5, w1 + 1.5, w2 - 1.5, 21, 28.5)
    a.loft("LINEN", (d1 + 5, d1 + 21, w1 + 8, w2 - 8), (d1 + 7, d1 + 19, w1 + 11, w2 - 11), 25, 32)
    a.box("DOOR_WOOD", d1 + .5, d1 + 2.5, w1 + 4, w2 - 4, 18, 54)
    a.box("DOOR_WOOD", d2 - 2.5, d2 - .5, w1 + 4, w2 - 4, 12, 32)
    a.box(cloth, d1 - 1, d2 + 1, w1 - 1, w2 + 1, 88, 90)
    for lo, hi in ((w1 - 1, w1), (w2, w2 + 1)):  # a short curtain all round the top, and long ones tied at the head
        a.box(cloth, d1, d2, lo, hi, 78, 88)
        a.loft(cloth, (d1 + 1, d1 + 15, lo - .6, hi + .6), (d1, d1 + 26, lo - .1, hi + .1), 16, 78)
    a.box(cloth, d2, d2 + 1, w1, w2, 78, 88)


def curtains(a, face, c, wide, z0, z1, cloth):
    """Two curtains on a pole, beside a window. face draws on that wall: see house()."""
    face("BEAM", c - wide / 2 - 14, c + wide / 2 + 14, -20, -18, z1 + 5, z1 + 7)
    for s in (-1, 1):
        edge = c + s * (wide / 2 + 3)
        face(cloth, *sorted((edge - s * 5, edge + s * 9)), -19.4, -17, z0 - 16, z1 + 5)


def candles(a, d, w, z):
    a.model("p7_candle_med_on", d, w, z)
    a.model("p7_candle_med_on", d + 4, w - 3, z, 40, .8)


def candle_wheel(a, d, w, z=104, r=24):
    """A cartwheel of candles hanging from the beams. It lights the room."""
    x, y = a.spot(d, w)
    inner, outer = C.ngon(x, y, r - 3, 10), C.ngon(x, y, r, 10)
    for k in range(10):
        n = (k + 1) % 10
        PARTS.append(("prism", "BEAM", [r2(p) for p in (inner[k], outer[k], outer[n], inner[n])], a.z + z, a.z + z + 4, (1, 0)))
    for k in range(4):
        t = radians(45 + 90 * k)
        px, py = x + cos(t) * (r - 1.5), y + sin(t) * (r - 1.5)
        PARTS.append(("rod", "BEAM", (round(x, 2), round(y, 2), a.z + z + 2), (round(px, 2), round(py, 2), a.z + z + 2), 1.2))
        PARTS.append(("rod", "IRON", (round(px, 2), round(py, 2), a.z + z + 4), (round(x, 2), round(y, 2), a.z + 133), .5))
        MODELS.append(("p7_candle_med_on", round(px, 2), round(py, 2), a.z + z + 4, 90 * k, .9))
    LAMPS.append((f"{a.tag} candles", x, y, a.z + z - 8))


def hearth(a, W, d1, d2, side, roof):
    """A stone fireplace against the left (-1) or right (1) wall, and its chimney."""
    wall = side * (W - 16)
    face = lambda e1, e2: sorted((wall - side * e1, wall - side * e2))
    m = (d1 + d2) / 2
    for lo, hi in ((d1, d1 + 15), (d2 - 15, d2)):
        a.box("STONE", lo, hi, *face(0, 34), 0, 56)
    a.box("STONE", d1, d2, *face(0, 5), 0, 56)
    a.box("STONE", d1 - 3, d2 + 3, *face(0, 38), 0, 7)
    a.box("BEAM", d1 - 4, d2 + 4, *face(0, 38), 56, 64, "d")
    a.loft("PLASTER", (d1, d2, *face(0, 34)), (m - 20, m + 20, *face(0, 16)), 64, 148)
    a.box("STONE", m - 17, m + 17, *sorted((side * (W - 2), side * (W - 32))), 152, roof + 26)
    a.box("STONE", m - 20, m + 20, *sorted((side * (W + 1), side * (W - 35))), roof + 26, roof + 33)
    a.model("p7_log_wood_small_01", m - 5, wall - side * 16, 7, 12)
    a.model("p7_log_wood_small_01", m + 7, wall - side * 20, 7, 348)
    a.model("p7_log_wood_small_01", m + 1, wall - side * 18, 18, 70, .9)
    yaw = a.yaw + (90 if side > 0 else -90)
    x, y = a.spot(m, wall - side * 18)
    FIRES.append((f"{a.tag} hearth", x, y, a.z + 16, round(yaw % 360, 2)))
    a.block("hearth", d1 - 3, d2 + 3, *face(0, 38), 64)


def keg_rack(a, d1, d2, w1, w2, n):
    """Barrels lying on their sides on a low frame, two rows high."""
    for d in (d1 + 5, d2 - 9):
        a.box("BEAM", d, d + 4, w1, w2, 0, 7)
        a.box("BEAM", d, d + 4, w1, w2, 35, 41)
    for w in (w1, w2 - 4):
        for d in (d1 + 5, d2 - 9):
            a.box("BEAM", d, d + 4, w, w + 4, 7, 68)
    for row, up in enumerate((20, 54)):
        for k in range(n):
            w = w1 + 4 + (w2 - w1 - 8) * (k + .5) / n
            a.model("p7_barrel_vintage_wood_curvy" if (k + row) % 2 else "p7_barrel_vintage_wood", d1, w, up, (90, 0, 0), .98)
            a.rod("BEAM", (d2 - 1, w, up - 8), (d2 + 5, w, up - 9), .9)  # a tap
    a.block("barrels", d1, d2 + 2, w1, w2, 70)


# --- Houses -----------------------------------------------------------------------------------

class House(NamedTuple):
    key: str
    name: str
    zone: str
    x: float           # the middle of its back wall, outside
    y: float
    out: tuple         # which way the door faces
    wide: int
    deep: int
    z: int
    look: str          # frame, plank or stone
    door: int
    cost: int
    windows: dict      # {side: [(middle, width)]}
    rise: int
    stands_alone: bool


T, HIGH, LINE = 16, 160, 44     # how thick and high the walls are, and where the stone foot ends
DOOR_WIDE, DOOR_HIGH = 112, 116
SILL, HEAD = 58, 104            # a window's bottom and top


def door_leaves(a, D, wide, high, angle=86):
    """Two plank leaves for a doorway whose front is D out, and how they open: (parts, hinge, how far each one turns)."""
    leaves, half = [], wide / 2
    for s in (-1, 1):
        edge = s * half
        span = lambda p, q: sorted((edge - s * p, edge - s * q))
        bits = [("DOOR_WOOD", a.quad(D - 10, D - 6, *span(.5, half - .5)), 1.8, high - 1)]
        bits += [("PLANK", a.quad(D - 12, D - 10, *span(4, half - 4)), z, z + 7) for z in (16, 58, high - 16)]
        bits += [("IRON", a.quad(D - 6, D - 5, *span(1, half - 14)), z, z + 4) for z in (17, high - 15)]
        bits += [("IRON", a.quad(D - 6, D - 4, *span(half - 8, half - 4)), 56, 64)]
        leaves.append(([(stuff, p, a.z + z1, a.z + z2) for stuff, p, z1, z2 in bits], a.spot(D - 8, edge), s * angle))
    return leaves


def _face(a, W, D, side):
    """Draws on the outside of a wall: along it, then out from it (below -16 is inside the room), then up."""
    def draw(stuff, s1, s2, e1, e2, z1, z2):
        if side == "front":
            a.box(stuff, D + e1, D + e2, s1, s2, z1, z2)
        elif side == "back":
            a.box(stuff, -e2, -e1, s1, s2, z1, z2)
        elif side == "left":
            a.box(stuff, s1, s2, -W - e2, -W - e1, z1, z2, "d")
        else:
            a.box(stuff, s1, s2, W + e1, W + e2, z1, z2, "d")
    return draw


def house(h):
    a = At(h.x, h.y, h.out, h.z, h.name)
    W, D = h.wide / 2, h.deep
    room = a.quad(T, D - T, -W + T, W - T)
    low = "PLINTH"
    high = {"frame": "PLASTER", "plank": "LOGS", "stone": "STONE"}[h.look]
    wood = h.look != "stone"

    def piece(side, s1, s2, z1, z2, stuff):
        poly = {"front": lambda: a.quad(D - T, D, s1, s2), "back": lambda: a.quad(0, T, s1, s2),
                "left": lambda: a.quad(s1, s2, -W, -W + T), "right": lambda: a.quad(s1, s2, W - T, W)}[side]()
        name = f"{h.name} {side} {len(WALLS)}"
        SKINS[name] = stuff, room
        WALLS.append((name, poly, h.z + z1, h.z + z2, "house"))

    face_of = lambda side: _face(a, W, D, side)

    for side in ("front", "back", "left", "right"):
        s0, s1 = (-W, W) if side in ("front", "back") else (T, D - T)
        holes = sorted([(c - w / 2, c + w / 2, SILL, HEAD) for c, w in h.windows.get(side, [])] + ([(-DOOR_WIDE / 2, DOOR_WIDE / 2, 0, DOOR_HIGH)] if side == "front" else []))
        for z1, z2, stuff in ((0, LINE, low), (LINE, HIGH, high)):
            cur = s0
            for left, right, bottom, top in holes:
                if bottom >= z2:
                    continue
                piece(side, cur, left, z1, z2, stuff)
                if bottom > z1:
                    piece(side, left, right, z1, bottom, stuff)
                if top < z2:
                    piece(side, left, right, max(top, z1), z2, stuff)
                cur = right
            piece(side, cur, s1, z1, z2, stuff)

        # Trim outside: a sill beam, a top beam, posts and braces
        draw = face_of(side)
        seen = h.stands_alone or side != "back"
        o0, o1 = (-W - 3, W + 3) if side in ("front", "back") else (-3 if h.stands_alone else 2, D + 3)
        if seen:
            draw("BEAM", o0, o1, -2, 3, HIGH - 10, HIGH)
        if seen and wood:
            for lo, hi in ((o0, -DOOR_WIDE / 2 - 8), (DOOR_WIDE / 2 + 8, o1)) if side == "front" else ((o0, o1),):
                draw("BEAM", lo, hi, -2, 3, LINE - 3, LINE + 6)
            posts = [o0 + 5, o1 - 5] + [e for left, right, *_ in holes for e in (left - 4, right + 4)]
            n = max(2, round((o1 - o0) / 74))
            posts += [p for p in (o0 + (o1 - o0) * k / n for k in range(1, n)) if all(p < left - 20 or p > right + 20 for left, right, *_ in holes)] if h.look == "frame" else []
            for p in posts:
                if side == "front" and abs(p) < DOOR_WIDE / 2 + 8:
                    continue
                draw("BEAM", p - 4, p + 4, -2, 2.6, LINE + 6, HIGH - 10)
            if h.look == "frame" and side != "back":
                for end, way in ((o0 + 10, 1), (o1 - 10, -1)):
                    if any(min(end, end + way * 34) < right + 8 and max(end, end + way * 34) > left - 8 for left, right, *_ in holes):
                        continue  # it would cross a window
                    e = {"front": lambda s, z: (D + 1, s, z), "left": lambda s, z: (s, -W - 1, z), "right": lambda s, z: (s, W + 1, z)}[side]
                    a.rod("BEAM", e(end, LINE + 8), e(end + way * 34, HIGH - 13), 3)
        for left, right, bottom, top in holes:
            if bottom:  # a window: frame, leaded panes, sill, and shutters standing open
                mid = (left + right) / 2
                CLIPS.append((f"{h.name} window", a.quad(D - T, D, left, right) if side == "front" else a.quad(0, T, left, right) if side == "back" else
                              a.quad(left, right, -W, -W + T) if side == "left" else a.quad(left, right, W - T, W), h.z + bottom, h.z + top))
                for lo, hi in ((left, left + 3), (right - 3, right), (mid - 1.5, mid + 1.5)):
                    draw("BEAM", lo, hi, -11, -6, bottom, top)
                for lo, hi in ((bottom, bottom + 3), (top - 3, top)):
                    draw("BEAM", left, right, -11, -6, lo, hi)
                n = max(1, round((mid - left) / 9))
                for half in (left + 1, mid + 1):
                    for k in range(1, n):
                        s = half + (mid - left - 1) * k / n
                        draw("LEAD", s - .4, s + .4, -9, -8, bottom + 3, top - 3)
                for k in range(1, 5):
                    z = bottom + (top - bottom) * k / 5
                    draw("LEAD", left + 3, right - 3, -9, -8, z - .4, z + .4)
                draw("BEAM", left - 5, right + 5, -16.6, 3.4, top, top + 7)
                draw("PLANK", left - 5, right + 5, -19, 5, bottom - 4, bottom)
                if seen:
                    half = (right - left) / 2
                    for lo, hi in ((left - half - 1, left - 1), (right + 1, right + half + 1)):
                        if side == "front" and min(abs(lo), abs(hi)) < abs(mid) - half:
                            continue  # the torches hang between the door and its windows
                        draw("DOOR_WOOD", lo, hi, 2.7, 4.6, bottom, top)
                        for z in (bottom + 7, top - 11):
                            draw("IRON", lo + 1, hi - 1, 4.6, 5.4, z, z + 3)

    # Doorway posts and lintel
    draw = face_of("front")
    for s in (-1, 1):
        draw("BEAM", *sorted((s * DOOR_WIDE / 2, s * (DOOR_WIDE / 2 + 8))), -16.8, 3.6, 0, DOOR_HIGH)
    draw("BEAM", -DOOR_WIDE / 2 - 12, DOOR_WIDE / 2 + 12, -17, 4.4, DOOR_HIGH, DOOR_HIGH + 10)
    draw("PLINTH", -DOOR_WIDE / 2 - 8, DOOR_WIDE / 2 + 8, 0, 20, 0, 1.6)

    # Floorboards run along the house. The ceiling beams cross them, in one piece from the back wall to the front wall
    PARTS.append(("prism", "FLOOR", room, h.z, h.z + 1.5, (a.tx, a.ty)))
    PARTS.append(("prism", "FLOOR", room, h.z + 148, h.z + 152, (a.tx, a.ty)))
    n = round((h.wide - 2 * T) / 44)
    for k in range(n):
        w = -W + T + (h.wide - 2 * T) * (k + .5) / n
        a.box("BEAM", T, D - T, w - 4.5, w + 4.5, 134, 148, "d")
    a.box("BEAM", T, T + 4, -W + T, W - T, 124, 134)
    a.box("BEAM", D - T - 4, D - T, -W + T, W - T, 126, 134)
    top = flared_roof(a, 0, D, -W, W, HIGH, h.rise, back=None if h.stands_alone else 0)
    ROOMS.append((h.name, room, h.z, h.z + 148))

    # Two door leaves that swing in
    leaves = door_leaves(a, D, DOOR_WIDE, DOOR_HIGH)
    HOUSE_DOORS.append({"n": h.door, "cost": h.cost, "zone": h.zone, "name": h.name, "z": h.z, "poly": a.quad(D - T, D, -DOOR_WIDE / 2, DOOR_WIDE / 2),
                        "leaves": leaves, "use": a.quad(D, D + 56, -DOOR_WIDE / 2, DOOR_WIDE / 2), "middle": a.spot(D + 28, 0),
                        "outside": a.spot(D + 60, 0), "inside": a.spot(D - T - 34, 0), "high": DOOR_HIGH})
    beside = min(c - w / 2 for c, w in h.windows["front"] if c > 0)
    TORCHES.append((f"{h.name} door", *a.spot(D + 6, (DOOR_WIDE / 2 + beside) / 2), h.z, 84))
    FURNISH[h.key](a, W, D, top, face_of)
    return a


def furnish_tavern(a, W, D, roof, face_of):
    # The bar: kegs on a rack behind a counter
    keg_rack(a, 18, 50, -96, 44, 4)
    a.box("PLANK", 84, 106, -104, 52, 39, 42)
    a.box("DOOR_WOOD", 88, 102, -100, 48, 0, 39)
    for w in (-100, -52, -4, 44):
        a.box("BEAM", 101, 104, w, w + 4, 0, 39)
    a.block("bar", 50, 106, -104, 52)
    candles(a, 95, -70, 42)
    a.model("p7_barrel_vintage_wood_sml", 95, 26, 42, 20, .8)
    for k, w in enumerate((-78, -30, 18)):
        a.model("p7_stool_round_wood", 122, w, 0, 30 * k)
    shelf(a, T, -96, 44, 82)
    for k, w in enumerate((-84, -58, -20, 10, 32)):
        a.model(("p7_cai_basket_reed_c", "p7_ven_old_wood_bucket_01", "p7_barrel_vintage_wood_sml")[k % 3], 22, w, 84, 25 * k, .62)

    # Two long tables with benches (one bench kicked onto its side in the panic), and a sacked table by the window
    table(a, 158, 258, 122, 156)
    a.model("zvonov_bench", 206, 106, 8, (0, 82, 86), 1.0)  # tipped over bench
    bench(a, 160, 256, 163, 175)
    a.block("long table", 156, 260, 98, W - T)
    candles(a, 200, 138, 31)
    a.model("zvonov_jug", 184, 146, 31, 40)
    a.model("zvonov_goblet", 214, 130, 31, 20)
    a.model("zvonov_loaf", 224, 144, 31, 15)
    a.model("p7_basket_wood_round_01", 236, 140, 31, 0, .7)
    table(a, 218, 262, -166, -122)
    a.model("zvonov_chair", 204, -142, 8, (0, 24, 88), 1.0)  # knocked-over chair
    chair(a, 240, -108, 1)
    a.block("small table", 198, D - T, -W + T, -98)
    candles(a, 240, -146, 31)
    a.model("zvonov_jug", 230, -132, 31, 110)
    a.model("zvonov_scatter", 172, 18, 1.5, 35, .95)         # splintered planks & tavern floor clutter
    a.model("zvonov_scatter", 136, -68, 1.5, -24, .88)
    a.model("zvonov_barricade", 56, 128, 1.5, -125, .72)     # failed barricade shoved into the back corner
    hearth(a, W, 104, 178, -1, roof)

    coat_rack(a, W - T, 72, 144, ["RED", None, "LINEN", None, "GREEN"])
    a.picture("rug", 150, 250, -46, 6, 1.9)
    for d, w in ((28, 90), (30, 62)):
        a.model("p7_food_sack_tall_fabric", d, w, 1.5, 40 * w)
    a.block("sacks", T, 46, 48, 76, 30)
    candle_wheel(a, 164, 22)
    TORCHES.append((f"{a.tag} back", *a.spot(T + 4, 70), a.z, 70))
    for c, _ in HOUSES["tavern"].windows["front"]:
        curtains(a, face_of("front"), c, 44, SILL, HEAD, "GREEN")

    # The sign: a bell
    a.rod("BEAM", (D, -74, 142), (D + 46, -74, 142), 2.5)
    a.rod("BEAM", (D, -74, 118), (D + 24, -74, 141), 1.8)
    for d in (D + 18, D + 40):
        a.rod("IRON", (d, -74, 140), (d, -74, 132), .6)
    a.box("DOOR_WOOD", D + 10, D + 48, -75.2, -72.8, 102, 132)
    a.round("BRASS", D + 29, -74, 9, 107, 112, 7)
    a.round("BRASS", D + 29, -74, 7, 112, 124, 3)


def furnish_cottage(a, W, D, roof, face_of):
    four_poster(a, 20, 106, W - T - 66, W - T - 4, "RED")
    a.block("bed", T, 108, W - T - 68, W - T, 60)
    chest(a, 114, 136, W - T - 58, W - T - 14)
    a.block("chest", 108, 138, W - T - 68, W - T, 24)
    a.picture("rug", 106, 218, -30, 26, 1.9)
    a.hanging("rug", T + .8, -52, 4, 72, 126)

    # The weaver's loom, with cloth half made
    L = -W + T
    for d in (64, 138):
        a.box("BEAM", d, d + 5, L + 4, L + 9, 0, 78)
        a.box("BEAM", d, d + 5, L + 34, L + 39, 0, 52)
        a.box("BEAM", d, d + 5, L + 4, L + 39, 28, 33)
        a.rod("BEAM", (d + 2.5, L + 6, 76), (d + 2.5, L + 37, 51), 2)
    for w, z in ((L + 6, 76), (L + 37, 30), (L + 22, 64)):
        a.rod("DOOR_WOOD", (62, w, z), (145, w, z), 2)
    for k in range(13):
        d = 72 + k * 5.2
        a.rod("LINEN", (d, L + 7, 74), (d, L + 36, 32), .4)
    a.side("RED", [(71, 31.5), (136, 31.5), (136, 33.5), (71, 33.5)], L + 24, L + 36)
    a.block("loom", 60, 146, L, L + 42, 80)
    bench(a, 78, 128, L + 46, L + 57)
    for k, (d, w) in enumerate(((36, L + 16), (30, L + 42), (44, L + 36))):
        a.model(("p7_cai_basket_reed_b", "p7_basket_wood_round_tall_01", "p7_cai_basket_reed_c")[k], d, w, 1.5, 50 * k)
        a.round(("RED", "LINEN", "GREEN")[k], d, w, 7, (10, 17, 8)[k], (15, 23, 13)[k], 4)
    a.block("wool", T, 60, L, L + 52, 24)

    # A table under the window, with a chair
    table(a, D - T - 40, D - T - 4, L + 22, L + 66)
    chair(a, D - T - 52, L + 44, -1)
    a.block("table", D - T - 64, D - T, L, L + 70)
    candles(a, D - T - 18, L + 34, 31)
    a.model("p7_book_vintage_open_01", D - T - 22, L + 50, 31, 100, .8)
    a.model("p7_book_vintage_01", D - T - 14, L + 60, 31, 20, .7)
    coat_rack(a, W - T, 110, 162, ["LINEN", "GREEN", None, "RED"])
    shelf(a, D - T, 72, 132, 113, -1)
    for k, w in enumerate((80, 100, 120)):
        a.model(("p7_cai_basket_reed_c", "p7_book_vintage_03", "p7_ven_old_wood_bucket_01")[k], D - T - 6, w, 115, 30 * k, .6)
    for c, _ in HOUSES["cottage"].windows["front"][:1]:
        curtains(a, face_of("front"), c, 44, SILL, HEAD, "RED")
    candle_wheel(a, 150, 20)
    TORCHES.append((f"{a.tag} back", *a.spot(T + 4, 40), a.z, 70))


def furnish_brewhouse(a, W, D, roof, face_of):
    # Two vats, a big one and a smaller one, with iron hoops and a step to reach them
    for d, w, r, high in ((58, W - T - 42, 36, 66), (132, W - T - 32, 26, 50)):
        a.round("DOOR_WOOD", d, w, r, 6, high, r - 3, 14)
        a.round("LINEN", d, w, r - 5, high - 3, high + .8, r - 5, 14)
        for z in (14, high / 2, high - 10):
            k = (z - 6) / (high - 6) * 3
            a.round("IRON", d, w, r - k + .9, z, z + 3.5, r - k + .8, 14)
        for s in (-1, 1):
            a.box("BEAM", d - r + 6, d + r - 6, w + s * r * .5 - 4, w + s * r * .5 + 4, 0, 6, "d")
    a.rod("BEAM", (52, W - T - 30, 50), (76, W - T - 58, 108), 1.6)  # the stirring paddle
    a.block("vats", T, 166, W - T - 82, W - T, 66)
    for k, high in enumerate((12, 24)):
        a.box("PLANK", 100 + k * 0, 114, W - T - 100 + k * 12, W - T - 88 + k * 12, high - 3, high, "d")

    hearth(a, W, 88, 156, -1, roof)
    keg_rack(a, 18, 50, -34, 36, 2)
    table(a, D - T - 42, D - T - 6, -W + T + 6, -W + T + 76)
    a.block("table", D - T - 44, D - T, -W + T, -W + T + 78)
    a.model("p7_ven_old_wood_bucket_01", D - T - 24, -W + T + 22, 31, 20, .8)
    a.model("p7_cai_basket_reed_b", D - T - 22, -W + T + 52, 31, 70, .8)
    for k, (d, w) in enumerate(((D - T - 18, W - T - 18), (D - T - 20, W - T - 46), (D - T - 42, W - T - 20))):
        a.model(("p7_food_sack_short_burlap", "p7_food_sack_tall_fabric", "p7_food_sack_short_burlap")[k], d, w, 1.5, 70 * k)
    a.block("grain", D - T - 56, D - T, W - T - 62, W - T, 30)
    coat_rack(a, -W + T, 26, 80, ["LINEN", None, "GREEN"])
    candle_wheel(a, 128, -14)
    TORCHES.append((f"{a.tag} back", *a.spot(T + 4, -W + T + 20), a.z, 70))


def furnish_herbalist(a, W, D, roof, face_of):
    L = -W + T
    # Shelves of jars and baskets along one side
    for d in (30, 76, 122):
        a.box("BEAM", d, d + 3, L, L + 14, 0, 96)
    for z in (20, 46, 72, 94):
        a.box("PLANK", 30, 125, L, L + 14, z, z + 2, "d")
    kinds = ("p7_cai_basket_reed_c", "p7_ven_old_wood_bucket_01", "p7_basket_wood_round_01", "p7_book_vintage_02", "p7_candle_03")
    for row, z in enumerate((22, 48, 74)):
        for k in range(5):
            kind = kinds[(k * 2 + row) % 5]
            a.model(kind, 42 + k * 17.5, L + 7, z, 37 * k + 20 * row, .58 if "book" not in kind else .8)
    a.block("shelves", 28, 127, L, L + 16, 98)

    # Herbs drying on a line under the beams
    for d in (74, 128):
        a.rod("LINEN", (d, L + 22, 128), (d, W - T, 128), .5)
        for k in range(7):
            w = L + 40 + k * 29
            a.round("HERB", d, w, 5.5, 103 - 3 * (k % 3), 120, 2.5, 6)
            a.rod("LINEN", (d, w, 119), (d, w, 128), .5)

    table(a, 92, 146, W - T - 44, W - T - 6)
    chair(a, 118, W - T - 58, 1)
    a.block("table", 90, 148, W - T - 68, W - T)
    candles(a, 104, W - T - 18, 31)
    a.model("p7_book_vintage_open_02", 120, W - T - 28, 31, 200, .8)
    a.model("p7_book_vintage_04", 136, W - T - 16, 31, 30, .8)
    a.model("p7_cai_basket_reed_c", 136, W - T - 34, 31, 10, .7)

    # A cot in the corner, a fleece in front of it
    a.box("PLANK", 20, 84, W - T - 36, W - T - 2, 9, 14, "d")
    for d in (20, 80):
        for w in (W - T - 36, W - T - 6):
            a.box("BEAM", d, d + 4, w, w + 4, 0, 26)
    a.box("LINEN", 22, 82, W - T - 34, W - T - 4, 14, 19)
    a.box("GREEN", 42, 82.5, W - T - 35, W - T - 3, 15, 20.5)
    a.loft("LINEN", (24, 38, W - T - 30, W - T - 8), (26, 36, W - T - 27, W - T - 11), 19, 24)
    a.block("cot", T, 88, W - T - 40, W - T)
    a.box("FUR", 112, 172, -44, 2, 1.5, 2.3, "d")
    coat_rack(a, W - T, 152, 192, ["GREEN", None, "RED"])
    a.model("p7_sweep_broom_rustic", D - T - 6, W - T - 10, 1.5, 0)
    for k, (d, w) in enumerate(((D - T - 16, L + 16), (D - T - 18, L + 42))):
        a.model(("p7_basket_wood_round_tall_01", "p7_cai_basket_reed_b")[k], d, w, 1.5, 60 * k)
    a.block("baskets", D - T - 34, D - T, L, L + 60, 24)
    candle_wheel(a, 104, -18, r=20)
    TORCHES.append((f"{a.tag} back", *a.spot(T + 4, -W + T + 46), a.z, 70))


FURNISH = {"tavern": furnish_tavern, "cottage": furnish_cottage, "brewhouse": furnish_brewhouse, "herbalist": furnish_herbalist}


def on_ring(ring, k, along, back=0):
    """The middle of stretch k of the wall, moved along it, and which way is in."""
    a, b = ring[k], ring[(k + 1) % len(ring)]
    long = hypot(b[0] - a[0], b[1] - a[1])
    tx, ty = (b[0] - a[0]) / long, (b[1] - a[1]) / long
    nx, ny = -ty, tx
    return (a[0] + b[0]) / 2 + tx * along + nx * back, (a[1] + b[1]) / 2 + ty * along + ny * back, (nx, ny)


# --- Houses you can't go into --------------------------------------------------------------------

class Shell(NamedTuple):
    """A house with a shut door and shut shutters. Zombies live in the ones with a boarded window."""
    name: str
    x: float           # the middle of its back wall
    y: float
    turn: float        # which way its front faces, in degrees: 0 is east, 90 is north
    wide: int
    deep: int
    look: str          # frame, plank or stone
    high: int
    rise: int
    door: int          # how far along the front its door is
    wide_door: int
    windows: dict      # {side: [(middle, width)]}
    boarded: int = None  # how far along the front the boarded window is
    chimney: int = 0   # -1 on the left, 1 on the right, 0 for none


GAP = (-48, 48, 40, 118)  # a boarded window: the stock boards reach from side to side, and zombies climb over 40 high


def shell(h):
    a = At(h.x, h.y, (round(cos(radians(h.turn)), 5), round(sin(radians(h.turn)), 5)), 0, h.name)
    W, D, top = h.wide / 2, h.deep, h.high
    high = {"frame": "PLASTER", "plank": "LOGS", "stone": "STONE"}[h.look]
    wood = h.look != "stone"
    room = a.quad(T, D - T, -W + T, W - T) if h.boarded is not None else None

    def piece(poly, z1, z2, stuff):
        name = f"{h.name} {len(WALLS)}"
        SKINS[name] = stuff, room
        WALLS.append((name, poly, z1, z2, "house"))
    for z1, z2, stuff in ((0, LINE, "PLINTH"), (LINE, top, high)):
        if room is None:  # solid all through
            piece(a.quad(0, D, -W, W), z1, z2, stuff)
            continue
        for d1, d2, w1, w2 in ((0, T, -W, W), (T, D - T, -W, -W + T), (T, D - T, W - T, W), (D - T, D, -W, h.boarded + GAP[0]), (D - T, D, h.boarded + GAP[1], W)):
            piece(a.quad(d1, d2, w1, w2), z1, z2, stuff)
        lo, hi = h.boarded + GAP[0], h.boarded + GAP[1]
        if z1 < GAP[2]:
            piece(a.quad(D - T, D, lo, hi), z1, GAP[2], stuff)
        else:
            piece(a.quad(D - T, D, lo, hi), GAP[3], z2, stuff)

    for side in ("front", "back", "left", "right"):
        draw = _face(a, W, D, side)
        o0, o1 = (-W - 3, W + 3) if side in ("front", "back") else (-3, D + 3)
        draw("BEAM", o0, o1, -2, 3, top - 10, top)
        holes = [(c - w / 2, c + w / 2, 58, 100) for c, w in h.windows.get(side, [])]
        taken = holes + ([(h.door - h.wide_door / 2 - 6, h.door + h.wide_door / 2 + 6, 0, 0)] if side == "front" else []) + ([(h.boarded - 56, h.boarded + 56, 0, 0)] if side == "front" and room else [])
        if wood:
            cuts = sorted((lo, hi) for lo, hi, bottom, _ in taken if not bottom)
            at = o0
            for lo, hi in cuts + [(o1, o1)]:
                if lo - at > 4:
                    draw("BEAM", at, lo, -2, 3, LINE - 3, LINE + 6)
                at = hi
            n = max(2, round((o1 - o0) / 70))
            posts = [o0 + 5, o1 - 5] + [o0 + (o1 - o0) * k / n for k in range(1, n) if h.look == "frame" and all(not lo - 9 < o0 + (o1 - o0) * k / n < hi + 9 for lo, hi, *_ in taken)]
            for q in posts:
                draw("BEAM", q - 4, q + 4, -2, 2.6, LINE + 6, top - 10)
            if h.look == "frame" and side != "back":
                for end, way in ((o0 + 10, 1), (o1 - 10, -1)):
                    if all(max(end, end + way * 36) < lo - 4 or min(end, end + way * 36) > hi + 4 for lo, hi, *_ in taken):
                        e = {"front": lambda q, z: (D + 1, q, z), "left": lambda q, z: (q, -W - 1, z), "right": lambda q, z: (q, W + 1, z)}[side]
                        a.rod("BEAM", e(end, LINE + 8), e(end + way * 36, top - 13), 3)
        for lo, hi, bottom, above in holes:  # shutters, shut
            frame = "BEAM" if wood else "PLINTH"
            draw(frame, lo - 6, hi + 6, -2, 3.4, above, above + 7)
            draw(frame, lo - 6, hi + 6, -2, 5, bottom - 5, bottom)
            for q1, q2 in ((lo - 5, lo), (hi, hi + 5)):
                draw(frame, q1, q2, -2, 3, bottom, above)
            mid = (lo + hi) / 2
            for q1, q2 in ((lo, mid - .6), (mid + .6, hi)):
                draw("DOOR_WOOD", q1, q2, -1, 1.8, bottom, above)
                for z in (bottom + 6, above - 9):
                    draw("IRON", q1 + 1, q2 - 1, 1.8, 2.6, z, z + 3)

    # The door: planks, straps and a ring
    draw, half = _face(a, W, D, "front"), h.wide_door / 2
    tall = min(112, top - 30) if h.wide_door < 100 else min(126, top - 26)
    draw("DOOR_WOOD", h.door - half, h.door - .6, -1, 2, 1, tall)
    draw("DOOR_WOOD", h.door + .6, h.door + half, -1, 2, 1, tall)
    for z in (18, tall - 22):
        draw("IRON", h.door - half + 2, h.door - 4, 2, 3, z, z + 4)
        draw("IRON", h.door + 4, h.door + half - 2, 2, 3, z, z + 4)
    draw("IRON", h.door + 4, h.door + 8, 2, 3.6, 50, 58)
    for q in (-half - 7, half):
        draw("BEAM", h.door + q, h.door + q + 7, -2, 4, 0, tall)
    draw("BEAM", h.door - half - 11, h.door + half + 11, -2, 5, tall, tall + 9)
    draw("PLINTH", h.door - half - 6, h.door + half + 6, 0, 16, -2, 2)

    if room:  # a beam round the boarded window, and what's behind it
        c = h.boarded
        for q in (c + GAP[0] - 7, c + GAP[1]):
            draw("BEAM", q, q + 7, -16.6, 3.4, GAP[2], GAP[3])
        draw("BEAM", c + GAP[0] - 11, c + GAP[1] + 11, -16.8, 4.4, GAP[3], GAP[3] + 9)
        draw("BEAM", c + GAP[0] - 9, c + GAP[1] + 9, 0, 4, GAP[2] - 6, GAP[2] - .4)
        PARTS.append(("prism", "FLOOR", room, top - 12, top - 8, (a.tx, a.ty)))
        ROOMS.append((h.name, room, 0, top - 12))
        BACKYARD.append(room)
        key = "window_" + h.name.split("'")[0].lower().replace(" ", "_")
        back = (a.yaw + 90) % 360  # the stock window's own front is its south side
        WINDOWS.append({"id": key, "at": a.spot(D - 2, c), "yaw": round(back, 2), "z": 0, "poly": a.quad(D - T, D, c + GAP[0], c + GAP[1]), "room": room,
                        "spots": [(*a.spot(T + 46, c + w), a.yaw) for w in (-34, 34)], "front": a.spot(D + 40, c)})
    a.block("behind", -24, 0, -W, W, SKY)  # too narrow to walk through
    PLAN.append((a.quad(0, D, -W, W), {"frame": "#7a5c38", "plank": "#5e452b", "stone": "#62666c"}[h.look]))
    ridge = flared_roof(a, 0, D, -W, W, top, h.rise)
    if h.chimney:
        w = h.chimney * (W - 34)
        a.box("STONE", D * .3 - 17, D * .3 + 17, w - 17, w + 17, top, ridge + 10)
        a.box("STONE", D * .3 - 20, D * .3 + 20, w - 20, w + 20, ridge + 10, ridge + 17)
    return a


SHELLS = [
    Shell("Potter's House", -1781, -2553, 21.8, 300, 240, "frame", 160, 128, -88, 72, {"left": [(120, 40)], "right": [(120, 40)]}, 62, -1),
    Shell("Chandler's House", 1437, -3004, 129.1, 300, 240, "stone", 160, 132, 88, 72, {"left": [(120, 40)], "right": [(120, 40)]}, -60, 1),
    Shell("Woodcutter's Hut", -1941, -1876, 36.3, 240, 200, "plank", 148, 112, 40, 68, {"front": [(-62, 40)], "left": [(100, 36)]}, None, -1),
    Shell("Tithe Barn", -680, -3106, 65.9, 330, 140, "plank", 184, 150, 0, 148, {"front": [(-132, 34), (132, 34)]}),
    Shell("Shepherd's Cottage", 1611, -2318, 202.4, 260, 210, "frame", 152, 120, -50, 68, {"front": [(56, 44)], "right": [(105, 40)]}, None, 1),
    Shell("Wayside Chapel", 2073, -1359, 223.5, 200, 264, "stone", 176, 190, 0, 84, {"left": [(70, 26), (180, 26)], "right": [(70, 26), (180, 26)]}),
]


def _details(a, h):
    """What makes each of those houses its own."""
    W, D = h.wide / 2, h.deep
    face = _face(a, W, D, "front")
    if h.name.startswith("Potter"):  # a bench of pots by the door
        bench(a, D + 4, D + 20, -28, 8, 20)
        for k, w in enumerate((-22, -9, 3)):
            a.round("BRASS" if k == 1 else "PLASTER", D + 12, w, 3.4, 20, 26, 5, 8)
            a.round("BRASS" if k == 1 else "PLASTER", D + 12, w, 5, 26, 31, 3, 8)
        a.block("bench", D, D + 22, -30, 10, 30)
    elif h.name.startswith("Tithe"):  # a hatch to the hayloft, with a hoist over it
        face("BEAM", -32, 32, -2, 3, 138, 142)
        face("DOOR_WOOD", -28, 28, -1, 1.8, 142, 172)
        a.rod("BEAM", (D - 10, 0, 180), (D + 44, 0, 180), 4)
        a.rod("LINEN", (D + 38, 0, 178), (D + 38, 0, 96), .7)
        a.round("IRON", D + 38, 0, 3, 90, 97, 1.5, 6)
        a.model("p7_hay_bale", D + 30, 126, 0, 14)
        a.model("p7_hay_bale", D + 64, 118, 0, 80, .94)
        a.model("p7_hay_bale", D + 34, 124, 34, 40, .9)
        a.block("bales", D, D + 82, 96, 156, 60)
    elif h.name.startswith("Woodcutter"):
        a.model("p7_log_wood_pile_01", D + 24, -76, 0, 90)
        a.model("p7_log_wood_pile_01", D + 24, -40, 0, 90)
        a.model("p7_log_wood_pile_01", D + 24, -58, 21, 90)
        a.block("logs", D, D + 44, -98, -18, 42)
        a.model("p7_foliage_tree_ponderosa_pine_stump", D + 70, -130, 0, 50, .8)
        a.block("stump", D + 54, D + 86, -146, -114, 24)
    elif h.name.startswith("Shepherd"):
        for w in (62, 88):
            a.model("p7_cai_basket_reed_b" if w == 62 else "p7_basket_wood_round_tall_01", D + 16, w, 0, w * 3)
        a.model("p7_farm_feed_trough_wood", D + 24, 20, 0, 90, .8)
        a.block("trough", D, D + 40, -10, 100, 28)
    elif h.name.startswith("Wayside"):  # a cross over the door and one on the roof, and a small bell in its own arch
        for w1, w2, z1, z2 in ((-3, 3, 132, 168), (-12, 12, 150, 156)):
            face("IRON", w1, w2, 0, 2, z1, z2)
        ridge = h.high + 21 + h.rise
        d = D - 40
        a.rod("IRON", (d, 0, ridge + 4), (d, 0, ridge + 58), 2)
        a.rod("IRON", (d, -15, ridge + 40), (d, 15, ridge + 40), 2)
        for s in (-1, 1):  # stepped buttresses
            for at in (30, 125, 230):
                lo, hi = sorted((s * W, s * (W + 20)))
                a.box("STONE", at - 9, at + 9, lo, hi, -2, 96, "d")
                a.loft("PLINTH", (at - 10, at + 10, lo, hi + 1), (at - 10, at + 10, *sorted((s * W, s * (W + 3)))), 96, 124)
            a.block(f"buttresses {s}", 18, 242, *sorted((s * W, s * (W + 21))), 124)
        a.block("bank side", 0, 250, W, W + 50)  # too narrow to walk through


def _houses(inner):
    bx, by, bout = on_ring(inner, 21, 0)
    hx, hy, hout = on_ring(inner, 10, 42)
    return [
        House("tavern", "Bell Tavern", "village_zone", -960, -2640, (.9703, .2419), 384, 304, 0, "frame", 22, 750,
              {"front": [(-124, 44), (124, 44)], "right": [(214, 44)], "left": [(232, 44)]}, 150, True),
        House("cottage", "Weaver's Cottage", "village_zone", 930, -2470, (-.97815, -.20791), 320, 272, 0, "plank", 23, 750,
              {"front": [(-104, 44), (104, 44)], "left": [(190, 44)], "right": [(190, 44)]}, 138, True),
        House("brewhouse", "Brewhouse", "east_bailey", bx, by, bout, 340, 236, 64, "stone", 24, 750,
              {"front": [(-112, 44), (112, 44)]}, 128, False),
        House("herbalist", "Herbalist's House", "west_bailey", hx, hy, hout, 296, 224, 64, "frame", 25, 750,
              {"front": [(-105, 40), (105, 40)]}, 124, False),
    ]


def spot(key, d, w):
    """Where something in a house goes on the map, and which way it faces: (x, y, yaw)."""
    h = HOUSES[key]
    a = At(h.x, h.y, h.out, h.z, h.name)
    return (*a.spot(d, w), a.yaw)


# --- The gatehouse ------------------------------------------------------------------------------

def _gatehouse():
    wall = lambda name, x1, y1, x2, y2, z1, z2, kind="gate": WALLS.append((name, C.rect(x1, y1, x2, y2), z1, z2, kind))
    inner = lambda n, x1, x2: WALLS.append((f"Inner parapet 17 {n}", [(x1, IN), (x1, WALK_IN), (x2, WALK_IN), (x2, IN)], -32, 208 + C.LEDGE, "parapet"))

    def outer(n, x1, x2, x1b=None, x2b=None):
        WALLS.append((f"Outer parapet 17 {n}", [(x1b or x1, WALK_OUT), (x1, OUT), (x2, OUT), (x2b or x2, WALK_OUT)], -32, 208 + C.LEDGE, "parapet"))

    # The wall itself, with gaps for the gate, the door to the gate stair, and the door to the timber stair
    inner("W", -FLAT[0], -480)
    inner("mid", -352, -128)
    inner("E", 128, FLAT[0])
    outer("W", -FLAT[3], -128, -FLAT[2])
    outer("mid", 128, 224)
    outer("E", 352, FLAT[3], None, FLAT[2])
    for s in (-1, 1):
        side = lambda p, q: sorted((s * p, s * q))
        (x1, x2), (w1, w2) = side(GATE, 128), side(112, 128)
        wall(f"Gatehouse inner pier {s}", x1, WALK_IN, x2, IN, -32, ROOM_TOP)
        wall(f"Gatehouse outer pier {s}", x1, OUT, x2, WALK_OUT, -32, ROOM_TOP)
        wall(f"Gate room header {s}", w1, WALK_OUT, w2, WALK_IN, 352, ROOM_TOP)
    wall("Gatehouse over the passage", -GATE, WALK_IN, GATE, IN, 192, ROOM_TOP)
    wall("Gatehouse over the gate", -GATE, OUT, GATE, WALK_OUT, 192, 208 + C.LEDGE)
    wall("Gatehouse window W", -GATE, OUT, -40, WALK_OUT, 208 + C.LEDGE, 340)
    wall("Gatehouse window E", 40, OUT, GATE, WALK_OUT, 208 + C.LEDGE, 340)
    wall("Gatehouse window top", -GATE, OUT, GATE, WALK_OUT, 340, ROOM_TOP)
    CLIPS.append(("gate room window", C.rect(-40, OUT, 40, WALK_OUT), 208 + C.LEDGE, 340))

    # Its back half, in the courtyard, with the tight stair up to the wall walk on the west side
    wall("Gatehouse side E", GATE, IN, 128, MOUTH, -32, ROOM_TOP)
    wall("Gatehouse side W", -128, -1512, -GATE, MOUTH, -32, ROOM_TOP)
    wall("Gatehouse over the stair", -128, IN, -GATE, -1512, 184, ROOM_TOP)
    wall("Gatehouse front", -GATE, MOUTH - 16, GATE, MOUTH, 216, ROOM_TOP)
    wall("Gatehouse ceiling", -GATE, IN, GATE, MOUTH - 16, 240, 256, "deck")
    wall("Gate stair side", -512, -1512, -128, -1496, -32, 208 + C.LEDGE)
    wall("Gate stair end", -512, IN, -496, -1512, -32, 208 + C.LEDGE)
    CLIPS.extend([("gate stair side", C.rect(-512, -1512, -128, -1496), 208 + C.LEDGE, 432), ("gate stair end", C.rect(-512, IN, -496, -1512), 208 + C.LEDGE, 432)])
    ROOMS.append(("gate passage", C.rect(-GATE, OUT, GATE, MOUTH), 0, 192))
    ROOMS.append(("gate room", C.rect(-128, WALK_OUT, 128, WALK_IN), 208, ROOM_TOP))

    beam = lambda x1, y1, x2, y2, z1, z2: PARTS.append(("prism", "BEAM", C.rect(x1, y1, x2, y2), z1, z2, (1, 0) if x2 - x1 > y2 - y1 else (0, 1)))
    for k in range(5):  # beams from wall to wall, over the passage and in the room above it
        y = IN + (MOUTH - 16 - IN) * (k + .5) / 5
        beam(-GATE, y - 5, GATE, y + 5, 226, 240)
    for k in range(5):
        x = -112 + 224 * (k + .5) / 5
        beam(x - 5, WALK_OUT, x + 5, WALK_IN, 370, 384)
    PARTS.append(("prism", "FLOOR", C.rect(-128, OUT, 128, MOUTH), ROOM_TOP, ROOM_TOP + 8, (1, 0)))
    flared_roof(At(0, MOUTH, (0, -1), 0, "gatehouse"), 0, MOUTH - OUT, -128, 128, ROOM_TOP + 8, 172, over=30)
    for s in (-1, 1):  # the chains' slots, and a sculpted Kingdom of Zvonov banner on each side of the gate
        PARTS.append(("prism", "IRON", C.rect(s * 90 - 5, OUT - 2, s * 90 + 5, OUT), 196, 214, (1, 0)))
        MODELS.append(("zvonov_bannerredbell", s * 150, OUT, 215, 270, .96))
    chest(At(-60, WALK_IN - 2, (0, -1), 208, "gate room"), 2, 24, -22, 22)
    WALLS.append(("gate room chest", C.rect(-84, WALK_IN - 28, -36, WALK_IN), 208, 230, "unseen"))
    MODELS.extend([("p7_barrel_vintage_wood", 62, WALK_IN - 15, 208, 30, 1), ("p7_barrel_vintage_wood_curvy", 88, WALK_IN - 17, 208, 100, 1)])
    WALLS.append(("gate room barrels", C.rect(48, WALK_IN - 32, 102, WALK_IN), 208, 242, "unseen"))
    TORCHES.extend([("gate W", -114, OUT - 6, 0, 84), ("gate E", 114, OUT - 6, 0, 84), ("gate passage W", -90, -1800, 0, 84), ("gate passage E", 90, -1800, 0, 84),
                    ("gate passage steps", 90, -1560, 0, 92), ("gatehouse W", -112, MOUTH + 6, 64, 76), ("gatehouse E", 112, MOUTH + 6, 64, 76),
                    ("gate stair", -260, -1518, 96, 76), ("gate room", 0, WALK_IN - 6, 208, 80)])


# --- The ditch and the bridge --------------------------------------------------------------------

def bridge_leaf():
    """The bridge as it stands shut, against the gate: (stuff, outline, bottom, top). It turns on its foot."""
    out = []
    n = 9
    for k in range(n):
        x1 = -94 + 188 * k / n
        out.append(("PLANK", C.rect(round(x1 + .4, 2), OUT - 8, round(x1 + 188 / n - .4, 2), OUT - .5), .5, LEAF))
    for z in (14, 70, 126, 176):
        out.append(("BEAM", C.rect(-94, OUT - 12, 94, OUT - 8), z, z + 9))
    for x in (-80, 72):
        out.append(("IRON", C.rect(x, OUT - .5, x + 8, OUT), .5, LEAF))
    for x in (-94, 85):  # a low kerb along both sides
        out.append(("BEAM", C.rect(x, OUT - .5, x + 9, OUT + 7), 8, LEAF - 4))
    return out


def chains():
    """Both chains, once the bridge is down: (one end, other end, half the thickness) for each link."""
    out = []
    for x in (-90, 90):
        a, b = (x, BANK + 12, 2), (x, OUT - 2, 205)
        n = 20
        at = lambda t: tuple(round(p + (q - p) * t, 2) for p, q in zip(a, b))
        out += [(at(k / n), at((k + .9) / n), 1.1 if k % 2 else 1.9) for k in range(n)]
    return out


def _between(a, b, t):
    return tuple(p + (q - p) * t for p, q in zip(a, b))


def _ditch_line(outer):
    """The ditch as pairs of spots, one at the foot of the wall and one at the top of the bank, from west to east. It follows the
    wall all along the Village. The middle part is the one inside the fence. Beyond it, the ditch rises and ends."""
    def off(k, t, wide):
        a, b = outer[k], outer[k + 1]
        long = hypot(b[0] - a[0], b[1] - a[1])
        n = ((b[1] - a[1]) / long, -(b[0] - a[0]) / long)
        if t == 0:  # on a corner: halfway between both stretches
            z = outer[k - 1]
            long = hypot(a[0] - z[0], a[1] - z[1])
            n = (n[0] + (a[1] - z[1]) / long, n[1] - (a[0] - z[0]) / long)
            n = tuple(v / hypot(*n) for v in n)
        w = _between(a, b, t)
        return r2(w), r2((w[0] + n[0] * wide, w[1] + n[1] * wide))
    west = [off(13, .86, 175), off(14, 0, 170), off(14, .5, 196), off(15, 0, 182), off(15, .5, 208), off(16, 0, 196)]
    east = [off(19, 0, 204), off(19, .5, 190), off(20, 0, 202), off(20, .5, 178), off(21, 0, 168), off(21, .14, 175)]
    middle = [((-540, OUT), (-584, -2150)), ((-170, OUT), (-170, BANK)), ((420, OUT), (420, BANK)), ((540, OUT), (610, -2146))]
    tails = [off(13, t, w) for t, w in ((.1, 50), (.36, 112), (.62, 158), (.86, 175))], [off(21, t, w) for t, w in ((.14, 175), (.38, 158), (.64, 112), (.9, 50))]
    return tails[0], west + middle + east, tails[1]


def _quads(line):
    return [[a[0], b[0], b[1], a[1]] if C.area([a[0], b[0], b[1], a[1]]) > 0 else [a[1], b[1], b[0], a[0]] for a, b in zip(line, line[1:])]


def _earth(line, level, deep, rng):
    """The ditch's sides and bottom, as land made of triangles. level is how high the bank is, and deep how deep the ditch is at each spot."""
    rows, flats = [], []
    for k, (a, b) in enumerate(zip(line, line[1:])):
        n = max(1, round(hypot(b[1][0] - a[1][0], b[1][1] - a[1][1]) / 150))
        for i in range(n + (k == len(line) - 2)):
            t = i / n
            w, top = _between(a[0], b[0], t), _between(a[1], b[1], t)
            bed = level + (BED - level) * (deep[k] + (deep[k + 1] - deep[k]) * t)
            wide = hypot(top[0] - w[0], top[1] - w[1])
            at = lambda d: r2(_between(w, top, d / wide))
            share = min(1, wide / 180)
            row = [(-8, level + (bed - level) * rng.uniform(.3, .46)), (rng.uniform(38, 58) * share, bed + rng.uniform(-3, 5)), (wide - rng.uniform(84, 102) * share, bed + rng.uniform(-4, 6)),
                   (wide - rng.uniform(34, 50) * share, level + (bed - level) * rng.uniform(.4, .56)), (wide, level)]
            rows.append([(*at(d), round(z, 1)) for d, z in row])
    for a, b in zip(rows, rows[1:]):
        for c in range(4):
            four = a[c], b[c], b[c + 1], a[c + 1]
            for three in ((four[0], four[1], four[2]), (four[0], four[2], four[3])):
                three = three if C.area([q[:2] for q in three]) > 0 else three[::-1]
                PARTS.append(("hill", "GRASS" if c == 3 else "DIRT", three, BED - 24))
    return rows


def _ditch(outer):
    rng = random.Random(1404)
    part = lambda stuff, x1, y1, x2, y2, z1, z2, way=(0, 1): PARTS.append(("prism", stuff, C.rect(x1, y1, x2, y2), z1, z2, way))
    west, line, east = _ditch_line(outer)
    rows = _earth(line, 0, [1] * len(line), rng)
    _earth(west, -8, [0, .5, .85, 1], rng)
    _earth(east, -8, [1, .85, .5, 0], rng)
    for k, row in enumerate(rows):  # stones that rolled down
        if k % 2 == 0 and not any(abs(row[2][0] - x) < 130 for x in (0, 288)):
            x, y = _between(row[1][:2], row[2][:2], rng.uniform(.1, .9))
            _, low, high, z1, z2 = C.rock(x, y, BED + 2, rng.uniform(9, 19), rng)
            PARTS.append(("loft", "STONE", low, high, z1 - 5, z2))

    # A fence along the bank, so nobody falls in. It's left out at the bridge and the timber stair
    bank = [b for _, b in line]
    runs = [(a, b) for a, b in zip(bank, bank[1:]) if (a, b) != (bank[7], bank[8])] + [((-170, BANK), (-112, BANK)), ((112, BANK), (208, BANK)), ((368, BANK), (420, BANK))]
    for k, (a, b) in enumerate(runs):
        long = hypot(b[0] - a[0], b[1] - a[1])
        u = ((b[0] - a[0]) / long, (b[1] - a[1]) / long)
        at = lambda s, d: r2((a[0] + u[0] * s + u[1] * d, a[1] + u[1] * s - u[0] * d))  # d is back from the edge, on to the grass
        quad = [at(0, 0), at(long, 0), at(long, 16), at(0, 16)]
        quad = quad if C.area(quad) > 0 else quad[::-1]
        WALLS.append((f"Ditch fence {k}", quad, 0, 48, "unseen"))
        CLIPS.append((f"ditch fence {k}", quad, 48, SKY))
        n = max(1, round(long / 78))
        for i in range(n + 1):
            PARTS.append(("log", "LOG", *at(5 + (long - 10) * i / n, 8), 4, -6, 50))
        for z in (18, 38):
            PARTS.append(("rod", "LOG", (*at(0, 8), z), (*at(long, 8), z + 1.5), 2.3))
        low = [at(0, -2), at(long, -2), at(long, 30), at(0, 30)]  # a lip of earth under it, from digging
        high = [at(0, 2), at(long, 2), at(long, 14), at(0, 14)]
        PARTS.append(("loft", "GRASS", *((q if C.area(q) > 0 else q[::-1]) for q in (low, high)), -1, 5))

    # What the bridge lands on: a stone pier in the bank, with walls that hold the earth back. Under the bridge there's nothing but air
    part("STONE", -124, BANK, 124, BANK + 15, BED - 16, -13, (1, 0))
    for s in (-1, 1):
        x1, x2 = sorted((s * 99, s * 124))
        part("STONE", x1, BANK, x2, BANK + 15, -13, -1, (1, 0))
        part("PLINTH", x1 - 2, BANK - 12, x2 + 2, BANK + 18, -1, 7, (1, 0))
        PARTS.append(("up", "STONE", (min(s * 108, s * 124), BANK + 15, 0, 1), [(0, BED - 16), (92, BED - 16), (92, BED + 26), (0, -2)], -16, 0))
        part("STONE", *sorted((s * 64, s * 88))[:1], OUT - 14, sorted((s * 64, s * 88))[1], OUT, -44, -13)  # and blocks under its hinge
    DECKS.append(("bridge bed", C.rect(-GATE, BANK, GATE, OUT), -24, -12.5, "CLIP"))  # can't be seen: zombies need a floor to find their way over
    for s in (-1, 1):
        x1, x2 = sorted((s * GATE, s * 112))
        WALLS.append((f"Bridge side {s}", C.rect(x1, BANK, x2, OUT), -12, 48, "unseen"))
        CLIPS.append((f"bridge side {s}", C.rect(x1, BANK, x2, OUT), 48, SKY))

    # The timber stair from the village up to the wall walk, over the ditch
    x1, x2, y1, y2 = 224, 352, -2208, OUT
    up = lambda y: 208 * (y - y1) / (y2 - y1)
    for x in (x1, x2 + 6):
        PARTS.append(("up", "BEAM", (x, y1, 0, 1), [(0, 2), (y2 - y1, 210), (y2 - y1, 190), (26, 0), (0, 0)], 0, 6))
    for y in (-2178, -2110, -2040, -1950):
        foot = 0 if y < BANK else BED
        for x in (x1 - 8, x2):
            part("BEAM", x, y - 4, x + 8, y + 4, foot, round(up(y) + C.LEDGE + 3, 1))
        if y > BANK:
            part("BEAM", x1, y - 4, x2, y + 4, round(up(y) - 26, 1), round(up(y) - 16, 1), (1, 0))
    for x in (x1 - 4, x2 + 4):
        for z in (15, C.LEDGE - 2):
            PARTS.append(("rod", "BEAM", (x, y1 + 4, round(up(y1 + 4) + z, 1)), (x, y2 - 2, round(up(y2 - 2) + z, 1)), 2))
    n = 4
    for k in range(n):
        a, b = round(y1 + (y2 - y1) * k / n), round(y1 + (y2 - y1) * (k + 1) / n)
        for lo in (x1 - 16, x2):
            WALLS.append((f"Timber stair rail {lo} {k}", C.rect(lo, a, lo + 16, b), 0, round(up(b) + C.LEDGE), "unseen"))
            CLIPS.append((f"timber stair rail {lo} {k}", C.rect(lo, a, lo + 16, b), round(up(b) + C.LEDGE), SKY))


# --- The village ----------------------------------------------------------------------------------

def _whole(ring):
    return [[ring[k] for k in piece] for piece in M.whole_pieces(ring)]


def ground(outer, ditch=True):
    """The village as shapes without dents, up to the castle's wall. ditch: leave the ditch out."""
    holes = [outer] + (_quads(_ditch_line(outer)[1]) if ditch else [])
    return C.tidy(C.join(C.minus(_whole(PALISADE), *holes)))


def near_village(x, y, far=0):
    return any(C.inside(x, y, p, -far) for p in _whole(PALISADE))


def _palisade(outer):
    rng = random.Random(1402)
    y1 = FAR
    ditch = [q for line in _ditch_line(outer) for q in _quads(line)]
    outside, middle, rails = C.offset(PALISADE, 16), C.offset(PALISADE, 8), C.offset(PALISADE, -3)
    for k in range(len(PALISADE) - 1):
        quad = [r2(p) for p in (PALISADE[k], outside[k], outside[k + 1], PALISADE[k + 1])]
        WALLS.append((f"Palisade {k}", quad, -32, 150, "unseen"))
        CLIPS.append((f"palisade {k}", quad, 150, SKY))
        (ax, ay), (bx, by) = middle[k], middle[k + 1]
        if PALISADE[k][1] == PALISADE[k + 1][1] == FAR:
            continue  # the gate
        n = round(hypot(bx - ax, by - ay) / 19.5)
        for i in range(n + (k == len(PALISADE) - 2)):
            x, y = ax + (bx - ax) * i / n, ay + (by - ay) * i / n
            if C.inside(x, y, outer, 6):
                continue
            deep = -24 if not any(C.inside(x, y, q) for q in ditch) else BED - 10  # where the fence crosses the ditch, its stakes are longer
            PARTS.append(("log", "LOG", round(x + rng.uniform(-1, 1), 2), round(y + rng.uniform(-1, 1), 2), round(rng.uniform(9.4, 10.6), 2), deep, round(rng.uniform(128, 158), 1)))
        for z in (38, 98):  # rails that hold the stakes together, on the inside
            PARTS.append(("rod", "LOG", (*r2(rails[k]), z), (*r2(rails[k + 1]), z), 3.4))
    for k, poly in enumerate(([(-900, -3032), (-524, -3200), (-530, -3165), (-874, -3012)], [(1060, -1712), (1100, -1760), (1230, -1660), (1180, -1640)])[:1]):
        # Dead corners between a house and the fence or the wall
        WALLS.append((f"Dead corner {k}", poly, 0, SKY, "unseen"))

    # The far gate, barred shut
    part = lambda stuff, a, b, c, d, z1, z2, way=(1, 0): PARTS.append(("prism", stuff, C.rect(a, b, c, d), z1, z2, way))
    for s in (-1, 1):
        part("BEAM", s * 92 - 9, y1 - 17, s * 92 + 9, y1 + 1, -24, 190, (0, 0))
        lo, hi = sorted((s * 1, s * 83))
        part("DOOR_WOOD", lo, y1 - 11, hi, y1 - 5, 2, 138)
        for z in (20, 106):
            part("IRON", lo + 2, y1 - 5, hi - 2, y1 - 3.8, z, z + 5)
    part("BEAM", -96, y1 - 4, 96, y1 + 4, 62, 72)
    part("BEAM", -112, y1 - 15, 112, y1 - 1, 190, 204)
    flared_roof(At(0, y1 + 12, (0, -1), 0, "far gate"), 0, 40, -112, 112, 204, 34, over=12)


def _around_the_well():
    part = lambda stuff, a, b, c, d, z1, z2, way=(1, 0): PARTS.append(("prism", stuff, C.rect(a, b, c, d), z1, z2, way))
    wx, wy = 0, -2576
    low, out = C.ngon(wx, wy, 33, 8), C.ngon(wx, wy, 46, 8)
    for k in range(8):
        n = (k + 1) % 8
        PARTS.append(("prism", "STONE", [r2(p) for p in (low[k], out[k], out[n], low[n])], 0, 34, (1, 0)))
    PARTS.append(("prism", "WATER", [r2(p) for p in low], .8, 5, (1, 0)))
    for s in (-1, 1):
        part("BEAM", wx + s * 40 - 4, wy - 4, wx + s * 40 + 4, wy + 4, 30, 108, (0, 0))
    PARTS.append(("rod", "BEAM", (wx - 44, wy, 84), (wx + 44, wy, 84), 3.4))
    PARTS.append(("rod", "LINEN", (wx + 6, wy, 82), (wx + 6, wy, 50), .7))
    MODELS.append(("p7_ven_old_wood_bucket_01", wx + 6, wy, 33, 20, 1))
    flared_roof(At(wx, wy + 30, (0, -1), 0, "well"), 0, 60, -44, 44, 108, 34, over=12)
    WALLS.append(("Well", [r2(p) for p in C.ngon(wx, wy, 48, 8)], 0, 110, "unseen"))

    # A shed by the far fence, with the hay and a cart
    sx1, sy1, sx2, sy2 = 172, -3118, 444, -3004
    for x in (sx1 + 5, (sx1 + sx2) / 2, sx2 - 5):
        part("BEAM", x - 5, sy2 - 10, x + 5, sy2, 0, 92, (0, 0))
        part("BEAM", x - 5, sy1, x + 5, sy1 + 10, 0, 122, (0, 0))
        PARTS.append(("rod", "BEAM", (x, sy1 - 4, 126), (x, sy2 + 12, 90), 3.5))
    part("BEAM", sx1, sy2 - 9, sx2, sy2 - 1, 84, 92)
    PARTS.append(("up", "SHINGLE", (sx1 - 12, sy1 - 8, 0, 1), [(0, 131), (sy2 - sy1 + 26, 89), (sy2 - sy1 + 26, 95), (0, 137)], -(sx2 - sx1 + 24), 0))
    MODELS.extend([("p7_hay_stack", sx1 + 74, sy1 + 56, 0, 90, .8), ("p7_hay_bale", sx1 + 188, sy1 + 38, 1, 90, 1), ("p7_hay_bale", sx1 + 188, sy1 + 76, 1, 94, 1), ("p7_hay_bale", sx1 + 192, sy1 + 56, 40, 84, .96),
                   ("p7_farm_hay_sack", sx1 + 246, sy1 + 78, 0, 15, 1)])
    WALLS.append(("Hay shed", C.rect(sx1, sy1, sx2, sy2), 0, 84, "unseen"))
    MODELS.append(("p7_wooden_cart_heavy", 560, -3034, 0, 90, 1))
    WALLS.append(("Cart", C.rect(520, -3074, 692, -2994), 0, 64, "unseen"))

    # Firewood, barrels and sacks by the houses. d and w are on each house's own ruler
    at = {k: At(h.x, h.y, h.out, h.z, h.name) for k, h in HOUSES.items()}
    a = at["cottage"]
    for d, w, z, turn in ((226, 184, 0, 180), (190, 186, 0, 270), (208, 184, 21, 225)):
        a.model("p7_log_wood_pile_01", d, w, z, turn)
    a.model("p7_foliage_tree_ponderosa_pine_stump", 290, 188, 0, 30, .8)
    a.model("p7_log_wood_small_01", 316, 174, 0, 70)
    a.model("p7_log_wood_small_02", 298, 162, 0, 10)
    a.block("firewood", 170, 246, 164, 206, 42)
    a = at["tavern"]
    for name, d, w, z, turn in (("p7_barrel_vintage_wood", 324, -168, 0, 10), ("p7_barrel_vintage_wood_curvy", 322, -140, 0, 80), ("p7_barrel_vintage_wood_sml", 324, -168, 32.8, 0), ("p7_food_sack_short_burlap", 346, -154, 0, 130),
                                ("p7_basket_wood_round_tall_01", 326, 160, 0, 20), ("p7_cai_basket_reed_b", 330, 138, 0, 120)):
        a.model(name, d, w, z, turn)
    a.block("barrels outside", 304, 340, -184, -122, 40)
    bench(a, 308, 321, 68, 156)
    a.block("bench outside", 304, 340, 68, 174, 24)

    for s in (-1, 1):  # a fire basket each side of the bridge
        x, y = s * 150, -2192
        for k in range(3):
            t = radians(90 + 120 * k)
            PARTS.append(("rod", "IRON", (round(x + cos(t) * 13, 2), round(y + sin(t) * 13, 2), 0), (round(x + cos(t) * 7, 2), round(y + sin(t) * 7, 2), 40), 1.1))
        PARTS.append(("loft", "IRON", [r2(p) for p in C.ngon(x, y, 9, 8)], [r2(p) for p in C.ngon(x, y, 14, 8)], 34, 46))
        MODELS.extend([("p7_log_wood_small_02", x, y, 42, 20, .7), ("p7_log_wood_small_01", x, y, 46, 110, .7)])
        FIRES.append((f"fire basket {s}", x, y, 50, 270))
        WALLS.append((f"Fire basket {s}", [r2(p) for p in C.ngon(x, y, 17, 8)], 0, 56, "unseen"))


def _gardens():
    """Two fenced plots with rows of greens, and the trees between the houses."""
    for name, x, y, turn, wide, deep in (("west", -1500, -2130, 24, 250, 180), ("east", 1624, -1939, 137.1, 220, 140)):
        a = At(x, y, (round(cos(radians(turn)), 5), round(sin(radians(turn)), 5)), 0, f"{name} garden")
        d2, w2 = deep / 2, wide / 2
        n = round(deep / 34)
        for k in range(n):
            d = -d2 + deep * (k + .5) / n
            rng = random.Random(f"{name} {k}")
            ridge, long = [], wide - 18
            for i in range(round(long / 9) + 1):  # earth hoed up into a ridge, with clods in it
                w = -long / 2 + i * long / round(long / 9)
                end = min(1, (long / 2 - abs(w)) / 12)
                ridge.append([(*a.spot(d + u * 17, w), round(-1 if abs(u) == 1 or end <= 0 else end * (7 * (1 - u * u) ** 1.3 + rng.uniform(-.9, 1.1)), 2)) for u in (-1, -.72, -.45, -.2, 0, .2, .45, .72, 1)])
            EARTH.append((f"{name} garden row {k}", ridge))
            m = round((wide - 40) / 23)
            for i in range(m):
                w = -w2 + 22 + (wide - 44) * (i + .5) / m + rng.uniform(-2, 2)
                if rng.random() < .1:  # something got this one
                    a.model("p7_foliage_grass_dry_03", d, w, 4, rng.randrange(360), .5)
                    continue
                a.model("zvonov_cabbage", d + rng.uniform(-2, 2), w, 4.6, (rng.uniform(-9, 9), rng.randrange(360), rng.uniform(-9, 9)), round(rng.uniform(1.15, 1.75), 2))
        corners = [(-d2, -w2), (-d2, w2), (d2, w2), (d2, -w2)]
        for (da, wa), (db, wb) in zip(corners, corners[1:] + corners[:1]):
            n = round(hypot(db - da, wb - wa) / 60)
            for k in range(n):
                x1, y1 = a.spot(da + (db - da) * k / n, wa + (wb - wa) * k / n)
                PARTS.append(("log", "LOG", x1, y1, 2.6, -4, 32))
            for z in (12, 25):
                a.rod("LOG", (da, wa, z), (db, wb, z + 1), 1.5)
        a.block("fence", -d2 - 3, d2 + 3, -w2 - 3, w2 + 3, 36)
    for kind, x, y, turn, size in (("p7_foliage_tree_elm_english_autumn_medium", -1210, -2300, 40, 1.1), ("p7_foliage_tree_ponderosa_pine_tall", -1120, -2926, 100, .8), ("p7_foliage_tree_birch_sml_green", -1920, -1440, 10, .9),
                                   ("p7_foliage_tree_birch_sml_green", 1010, -2050, 200, .95), ("p7_foliage_tree_elm_english_autumn_medium", 1400, -2590, 300, 1.05), ("p7_foliage_tree_ponderosa_pine_tall", 980, -3090, 15, .85)):
        TREES.append((kind, x, y, -4, turn, size))
        WALLS.append((f"Tree {x}", [r2(p) for p in C.ngon(x, y, 15, 8)], 0, SKY, "unseen"))


def _outside(outer):
    """Fields outside the walls, and the forest around them. You only see these from the wall walk."""
    rng = random.Random(1403)
    x1, y1, x2, y2 = WORLD
    for p in C.tidy(C.join(C.minus([C.rect(x1, y1, x2, y2)], outer, *_whole([r2(p) for p in C.offset(PALISADE, 16)]), *_quads(_ditch_line(outer)[0]), *_quads(_ditch_line(outer)[2])))):
        PARTS.append(("prism", "GRASS", p, -40, -8, (1, 0)))
    kinds = [("p7_foliage_tree_ponderosa_pine_tall", 1), ("p7_foliage_tree_elm_english_autumn_tall", 1), ("p7_foliage_tree_birch_sml_green", .9), ("p7_foliage_tree_elm_english_autumn_medium", 1.2)]
    tries = 0
    while len(TREES) < 76 and tries < 5000:
        tries += 1
        x, y = rng.uniform(x1 + 130, x2 - 130), rng.uniform(y1 + 130, y2 - 130)
        if C.inside(x, y, outer, -330) or near_village(x, y, 150) or any(hypot(x - t[1], y - t[2]) < 190 for t in TREES):
            continue
        kind, size = kinds[rng.choice((0, 0, 1, 2, 3))]
        TREES.append((kind, round(x), round(y), -10, rng.randrange(360), round(size * rng.uniform(.85, 1.15), 2)))


WORLD = (-2880, -3840, 2880, 2688)  # the inside of the sky


def make(inner, outer):
    """Build everything. inner and outer are the wall's first and last ring."""
    if HOUSES:
        return  # tools/scene.py loads tools/layout.py a second time
    _gatehouse()
    _ditch(outer)
    _palisade(outer)
    for h in _houses(inner):
        HOUSES[h.key] = h
        house(h)
    for h in SHELLS:
        a = shell(h)
        _details(a, h)
        if h.door is not None:
            s = -1 if h.door > 0 else 1
            TORCHES.append((f"{h.name} door", *a.spot(h.deep + 6, h.door + s * (h.wide_door / 2 + (32 if h.look == "frame" else 20))), 0, 84))
    _around_the_well()
    _gardens()
    _outside(outer)


def turned(poly, hinge, angle):
    """An outline swung round a hinge."""
    c, s = cos(radians(angle)), sin(radians(angle))
    return [r2((hinge[0] + (x - hinge[0]) * c - (y - hinge[1]) * s, hinge[1] + (x - hinge[0]) * s + (y - hinge[1]) * c)) for x, y in poly]
