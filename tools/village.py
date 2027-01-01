"""The main gate and its drawbridge, the village outside the wall, and every house you can walk into, with its furniture.

tools/layout.py calls make() once, then uses the lists below. tools/greybox.py draws them in the game, and tools/scene.py in
the browser castle, so nothing here knows about textures: a part only names what it's made of.

  WALLS    (name, outline, bottom, top, kind). kind: parapet, gate, house, deck, or unseen (only stops you, such as a fence)
  CLIPS    the same without a kind: see-through, and nothing gets past
  PARTS    what you see but walk through: ("prism", stuff, outline, bottom, top, which way the boards run),
           ("loft", stuff, low outline, high outline, bottom, top), ("up", stuff, frame, shape, near, far),
           ("rod", stuff, one end, other end, half its thickness), ("log", stuff, x, y, half its width, bottom, top),
           ("picture", name, corners)
  DECKS    solid timber you walk on or under that isn't a floor of its own
  MODELS   stock props: (model, x, y, z, turn, size)
"""
import random
from math import atan2, cos, degrees, hypot, pi, radians, sin
from typing import NamedTuple

import castle as C

WALLS, CLIPS, PARTS, DECKS, MODELS, TREES = [], [], [], [], [], []
SKINS = {}      # house wall: (what its outside is made of, the outline of the room inside it)
ROOMS = []      # (name, outline, floor, ceiling) of every new room, for the light
LAMPS = []      # (name, x, y, z): candle light
FIRES = []      # (name, x, y, z, which way it faces): a fire with its own light
TORCHES = []    # (name, x, y, floor, how high up)
HOUSES = {}     # key: House
HOUSE_DOORS = []

# The south wall, from the courtyard out: inner face, wall walk, outer face, then the far bank of the ditch
IN, WALK_IN, WALK_OUT, OUT, BANK = -1648, -1712, -1872, -1936, -2128
GATE = 96                       # half the width of the gate
FLAT = (520, 520, 530, 540)     # half the straight stretch of each ring of the wall here
MOUTH = -1376                   # where the gatehouse starts, in the courtyard
STEPS = -1504                   # and where the steps down through it end
BRIDGE, GATE_STAIR, TIMBER_STAIR = 20, 18, 21  # door numbers
BED = -120                      # the bottom of the ditch
YARD = (-864, -3008, 864, BANK)
FENCE = 880
ROOM_TOP = 384                  # the room over the gate, which the wall walk goes through
LEAF = 190                      # how long the bridge is
SKY = 512


def r2(p):
    return round(p[0], 2), round(p[1], 2)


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
        """The same on a wall, facing the door."""
        a, b = self.spot(d, w1), self.spot(d, w2)
        PARTS.append(("picture", name, [(*b, self.z + z1), (*a, self.z + z1), (*a, self.z + z2), (*b, self.z + z2)]))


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
    a.box("PLANK", d1, d2, w1, w2, high - 3.5, high, "d" if d2 - d1 > w2 - w1 else "w")
    for d in (d1 + 4, d2 - 8):
        for w in (w1 + 3, w2 - 7):
            a.box("BEAM", d, d + 4, w, w + 4, 0, high - 3.5)
    if d2 - d1 > w2 - w1:
        a.box("BEAM", d1 + 8, d2 - 8, (w1 + w2) / 2 - 2, (w1 + w2) / 2 + 2, 7, 11)
    else:
        a.box("BEAM", (d1 + d2) / 2 - 2, (d1 + d2) / 2 + 2, w1 + 7, w2 - 7, 7, 11)


def bench(a, d1, d2, w1, w2, high=18):
    along = d2 - d1 > w2 - w1
    a.box("PLANK", d1, d2, w1, w2, high - 3, high, "d" if along else "w")
    for k in (.14, .86):
        if along:
            m = d1 + (d2 - d1) * k
            a.box("BEAM", m - 2, m + 2, w1 + 1, w2 - 1, 0, high - 3)
        else:
            m = w1 + (w2 - w1) * k
            a.box("BEAM", d1 + 1, d2 - 1, m - 2, m + 2, 0, high - 3)


def chair(a, d, w, way):
    """way: 1 if its back is away from the back wall, -1 if it's towards it."""
    a.box("PLANK", d - 8, d + 8, w - 8, w + 8, 16, 18.5)
    for i in (-7, 5):
        for j in (-7, 5):
            a.box("BEAM", d + i, d + i + 2, w + j, w + j + 2, 0, 16)
    b = d + (5.5 if way > 0 else -7.5)
    for j in (-7.5, 5.5):
        a.box("BEAM", b, b + 2, w + j, w + j + 2, 18.5, 42)
    for z in (25, 35):
        a.box("PLANK", b + .4, b + 1.6, w - 6, w + 6, z, z + 5)


def chest(a, d1, d2, w1, w2, high=20):
    a.box("DOOR_WOOD", d1, d2, w1, w2, 1, high - 5)
    a.loft("DOOR_WOOD", (d1, d2, w1, w2), (d1 + 4, d2 - 4, w1, w2), high - 5, high)
    for w in (w1 + 4, (w1 + w2) / 2 - 1.5, w2 - 7):
        a.box("IRON", d1 - .7, d2 + .7, w, w + 3, .9, high - 5)
    a.box("IRON", d2, d2 + 1.4, (w1 + w2) / 2 - 3, (w1 + w2) / 2 + 3, high - 11, high - 5)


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

    def face_of(side):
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
    leaves = []
    for s in (-1, 1):
        edge = s * DOOR_WIDE / 2
        span = lambda p, q: sorted((edge - s * p, edge - s * q))
        bits = [("DOOR_WOOD", a.quad(D - 10, D - 6, *span(.5, 55.5)), 1.8, 115)]
        bits += [("PLANK", a.quad(D - 12, D - 10, *span(4, 52)), z, z + 7) for z in (16, 58, 100)]
        bits += [("IRON", a.quad(D - 6, D - 5, *span(1, 42)), z, z + 4) for z in (17, 101)]
        bits += [("IRON", a.quad(D - 6, D - 4, *span(48, 52)), 56, 64)]
        leaves.append(([(stuff, p, h.z + z1, h.z + z2) for stuff, p, z1, z2 in bits], a.spot(D - 8, edge), -86 if s < 0 else 86))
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

    # Two long tables with benches, and a small one by the window
    table(a, 158, 258, 122, 156)
    bench(a, 160, 256, 100, 113)
    bench(a, 160, 256, 163, 175)
    a.block("long table", 156, 260, 98, W - T)
    candles(a, 200, 138, 31)
    a.model("p7_basket_wood_round_01", 236, 140, 31, 0, .7)
    table(a, 218, 262, -166, -122)
    chair(a, 207, -144, -1)
    chair(a, 240, -108, 1)
    a.block("small table", 198, D - T, -W + T, -98)
    candles(a, 240, -146, 31)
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


def _houses(inner):
    bx, by, bout = on_ring(inner, 21, 0)
    hx, hy, hout = on_ring(inner, 10, 42)
    return [
        House("tavern", "Bell Tavern", "village_zone", -846, -2600, (1, 0), 384, 304, 0, "frame", 22, 750,
              {"front": [(-124, 44), (124, 44)], "right": [(214, 44)], "left": [(232, 44)]}, 150, True),
        House("cottage", "Weaver's Cottage", "village_zone", 846, -2560, (-1, 0), 320, 272, 0, "plank", 23, 750,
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
    inner = lambda n, x1, x2: WALLS.append((f"Inner parapet 17 {n}", [(x1, IN), (x1, WALK_IN), (x2, WALK_IN), (x2, IN)], -32, 256, "parapet"))

    def outer(n, x1, x2, x1b=None, x2b=None):
        WALLS.append((f"Outer parapet 17 {n}", [(x1b or x1, WALK_OUT), (x1, OUT), (x2, OUT), (x2b or x2, WALK_OUT)], -32, 256, "parapet"))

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
    wall("Gatehouse over the gate", -GATE, OUT, GATE, WALK_OUT, 192, 262)
    wall("Gatehouse window W", -GATE, OUT, -40, WALK_OUT, 262, 340)
    wall("Gatehouse window E", 40, OUT, GATE, WALK_OUT, 262, 340)
    wall("Gatehouse window top", -GATE, OUT, GATE, WALK_OUT, 340, ROOM_TOP)
    CLIPS.append(("gate room window", C.rect(-40, OUT, 40, WALK_OUT), 262, 340))

    # Its back half, in the courtyard, with the tight stair up to the wall walk on the west side
    wall("Gatehouse side E", GATE, IN, 128, MOUTH, -32, ROOM_TOP)
    wall("Gatehouse side W", -128, -1512, -GATE, MOUTH, -32, ROOM_TOP)
    wall("Gatehouse over the stair", -128, IN, -GATE, -1512, 184, ROOM_TOP)
    wall("Gatehouse front", -GATE, MOUTH - 16, GATE, MOUTH, 216, ROOM_TOP)
    wall("Gatehouse ceiling", -GATE, IN, GATE, MOUTH - 16, 240, 256, "deck")
    wall("Gate stair side", -512, -1512, -128, -1496, -32, 256)
    wall("Gate stair end", -512, IN, -496, -1512, -32, 256)
    CLIPS.extend([("gate stair side", C.rect(-512, -1512, -128, -1496), 256, 432), ("gate stair end", C.rect(-512, IN, -496, -1512), 256, 432)])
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
    for s in (-1, 1):  # the chains' slots, and a red banner on each side of the gate
        PARTS.append(("prism", "IRON", C.rect(s * 90 - 5, OUT - 2, s * 90 + 5, OUT), 196, 214, (1, 0)))
        PARTS.append(("up", "RED", (0, OUT, 1, 0), [(s * 150 - 16, 120), (s * 150, 104), (s * 150 + 16, 120), (s * 150 + 16, 214), (s * 150 - 16, 214)], -3, -1.6))
        PARTS.append(("rod", "BEAM", (s * 150 - 20, OUT - 2.5, 215), (s * 150 + 20, OUT - 2.5, 215), 1.6))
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
    for x in (-90, 82):
        out.append(("IRON", C.rect(x, OUT - .5, x + 8, OUT), .5, LEAF))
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


def _ditch():
    part = lambda stuff, x1, y1, x2, y2, z1, z2, way=(0, 1): PARTS.append(("prism", stuff, C.rect(x1, y1, x2, y2), z1, z2, way))
    loft = lambda stuff, low, high, z1, z2: PARTS.append(("loft", stuff, C.rect(*low), C.rect(*high), z1, z2))
    E = FENCE + 2
    part("DIRT", -E, BANK - 16, E, -1790, BED - 16, BED)
    part("DIRT", -E, BANK - 16, E, BANK, BED, -32)
    loft("DIRT", (-E, BANK, E, BANK + 46), (-E, BANK, E, BANK + 5), BED, -3)
    for s in (-1, 1):
        x1, x2 = sorted((s * E, s * (E + 16)))
        part("DIRT", x1, BANK - 16, x2, -1790, BED, -8)

    # A fence along the bank, so nobody falls in
    for x1, x2 in ((YARD[0], -112), (112, 208), (368, YARD[2])):
        WALLS.append((f"Ditch fence {x1}", C.rect(x1, BANK - 16, x2, BANK), 0, 48, "unseen"))
        CLIPS.append((f"ditch fence {x1}", C.rect(x1, BANK - 16, x2, BANK), 48, SKY))
        n = max(1, round((x2 - x1) / 76))
        for k in range(n + 1):
            x = x1 + 5 + (x2 - x1 - 10) * k / n
            PARTS.append(("log", "LOG", x, BANK - 8, 4, -6, 50))
        for z in (18, 38):
            PARTS.append(("rod", "LOG", (x1 + 2, BANK - 8, z), (x2 - 2, BANK - 8, z + 1.5), 2.3))

    # What the bridge comes down on: a fixed timber bed, which zombies find their way over
    DECKS.append(("bridge bed", C.rect(-GATE, BANK, GATE, OUT), -24, -12.5, "LOGS"))
    for k in range(7):  # heavy sleepers with dark gaps, so it's plain there's no bridge yet
        y = BANK + 14 + (OUT - BANK - 28) * k / 6
        PARTS.append(("prism", "BEAM", C.rect(-GATE, round(y - 5, 1), GATE, round(y + 5, 1)), -24, -12.1, (1, 0)))
    for x in (-72, 62):
        part("BEAM", x, BANK, x + 10, OUT, -38, -24)
    for y in (-2068, -2000):
        part("BEAM", -84, y - 5, 84, y + 5, -50, -38, (1, 0))
        for x in (-72, 62):
            part("BEAM", x, y - 5, x + 10, y + 5, BED, -50)
        PARTS.append(("rod", "BEAM", (-66, y, BED + 6), (66, y, -54), 3))
    for s in (-1, 1):
        x1, x2 = sorted((s * GATE, s * 112))
        WALLS.append((f"Bridge rail {s}", C.rect(x1, BANK, x2, OUT), -12, 48, "unseen"))
        CLIPS.append((f"bridge rail {s}", C.rect(x1, BANK, x2, OUT), 48, SKY))
        for y in (BANK + 6, BANK + 66, BANK + 126, OUT - 6):
            part("BEAM", s * 103 - 4, y - 4, s * 103 + 4, y + 4, -38, 46)
        for z in (22, 42):
            part("BEAM", s * 103 - 2.5, BANK, s * 103 + 2.5, OUT, z, z + 6)

    # The timber stair from the village up to the wall walk, over the ditch
    x1, x2, y1, y2 = 224, 352, -2208, OUT
    up = lambda y: 208 * (y - y1) / (y2 - y1)
    for x in (x1, x2 + 6):
        PARTS.append(("up", "BEAM", (x, y1, 0, 1), [(0, 2), (y2 - y1, 210), (y2 - y1, 190), (26, 0), (0, 0)], 0, 6))
    for y in (-2178, -2110, -2040, -1950):
        foot = 0 if y < BANK else BED
        for x in (x1 - 8, x2):
            part("BEAM", x, y - 4, x + 8, y + 4, foot, round(up(y) + 46, 1))
        if y > BANK:
            part("BEAM", x1, y - 4, x2, y + 4, round(up(y) - 26, 1), round(up(y) - 16, 1), (1, 0))
    for x in (x1 - 4, x2 + 4):
        for z in (24, 42):
            PARTS.append(("rod", "BEAM", (x, y1 + 4, round(up(y1 + 4) + z, 1)), (x, y2 - 2, round(up(y2 - 2) + z, 1)), 2))
    n = 4
    for k in range(n):
        a, b = round(y1 + (y2 - y1) * k / n), round(y1 + (y2 - y1) * (k + 1) / n)
        for lo in (x1 - 16, x2):
            WALLS.append((f"Timber stair rail {lo} {k}", C.rect(lo, a, lo + 16, b), 0, round(up(b) + 46), "unseen"))
            CLIPS.append((f"timber stair rail {lo} {k}", C.rect(lo, a, lo + 16, b), round(up(b) + 46), SKY))


# --- The village ----------------------------------------------------------------------------------

def _palisade():
    rng = random.Random(1402)
    x1, y1, x2, y2 = YARD
    for name, box in (("W", (-FENCE, y1 - 16, x1, y2)), ("E", (x2, y1 - 16, FENCE, y2)), ("S", (x1, y1 - 16, x2, y1))):
        WALLS.append((f"Palisade {name}", C.rect(*box), -32, 150, "unseen"))
        CLIPS.append((f"palisade {name}", C.rect(*box), 150, SKY))

    def stakes(ax, ay, bx, by):
        long = hypot(bx - ax, by - ay)
        n = round(long / 19.5)
        for k in range(n + 1):
            x, y = ax + (bx - ax) * k / n, ay + (by - ay) * k / n
            if y == y1 - 8 and abs(x) < 92:
                continue  # the gate
            foot = BED if y > BANK else -24
            PARTS.append(("log", "LOG", round(x + rng.uniform(-1, 1), 2), round(y + rng.uniform(-1, 1), 2), round(rng.uniform(9.4, 10.6), 2), foot, round(rng.uniform(128, 158), 1)))
    stakes(-FENCE + 8, -1822, -FENCE + 8, y1 - 8)
    stakes(FENCE - 8, -1822, FENCE - 8, y1 - 8)
    stakes(-FENCE + 28, y1 - 8, FENCE - 28, y1 - 8)
    for z in (38, 98):  # rails that hold the stakes together, on the inside
        for x in (x1 + 3, x2 - 3):
            PARTS.append(("rod", "LOG", (x, y1 + 2, z), (x, BANK - 2, z), 3.4))
        for lo, hi in ((x1 + 2, -94), (94, x2 - 2)):
            PARTS.append(("rod", "LOG", (lo, y1 + 3, z), (hi, y1 + 3, z), 3.4))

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

    # Worn cobbles from the bridge to the well, the houses and the far gate. Each patch is a hair higher, so they don't flicker
    road = [C.rect(-88, -2330, 88, BANK), C.ngon(wx, wy, 250, 12), C.rect(-546, -2660, -200, -2540), C.rect(200, -2620, 578, -2500),
            C.rect(-70, -3004, 70, -2780), [(224, -2330), (352, -2330), (352, -2208), (224, -2208)], [(60, -2420), (200, -2420), (352, -2300), (224, -2300)]]
    for k, p in enumerate(road):
        PARTS.append(("prism", "COBBLE", [r2(q) for q in p], -1, .6 + k * .12, (1, 0)))

    # A shed by the far fence, with the hay and a cart
    sx1, sy1, sx2, sy2 = -384, -2998, -112, -2884
    for x in (sx1 + 5, (sx1 + sx2) / 2, sx2 - 5):
        part("BEAM", x - 5, sy2 - 10, x + 5, sy2, 0, 92, (0, 0))
        part("BEAM", x - 5, sy1, x + 5, sy1 + 10, 0, 122, (0, 0))
        PARTS.append(("rod", "BEAM", (x, sy1 - 4, 126), (x, sy2 + 12, 90), 3.5))
    part("BEAM", sx1, sy2 - 9, sx2, sy2 - 1, 84, 92)
    PARTS.append(("up", "SHINGLE", (sx1 - 12, sy1 - 8, 0, 1), [(0, 131), (sy2 - sy1 + 26, 89), (sy2 - sy1 + 26, 95), (0, 137)], -(sx2 - sx1 + 24), 0))
    MODELS.extend([("p7_hay_stack", -310, -2942, 0, 90, .8), ("p7_hay_bale", -196, -2960, 1, 90, 1), ("p7_hay_bale", -196, -2922, 1, 94, 1), ("p7_hay_bale", -192, -2942, 40, 84, .96),
                   ("p7_farm_hay_sack", -138, -2920, 0, 15, 1)])
    WALLS.append(("Hay shed", C.rect(sx1, sy1, sx2, sy2), 0, 84, "unseen"))
    MODELS.append(("p7_wooden_cart_heavy", 216, -2936, 0, 90, 1))
    WALLS.append(("Cart", C.rect(176, -2976, 348, -2896), 0, 64, "unseen"))

    # Firewood, barrels and sacks by the houses
    for x, y, turn in ((620, -2376, 0), (656, -2374, 90), (638, -2376, 45)):
        MODELS.append(("p7_log_wood_pile_01", x, y, 0 if turn != 45 else 21, turn, 1))
    MODELS.extend([("p7_foliage_tree_ponderosa_pine_stump", 556, -2372, 0, 30, .8), ("p7_log_wood_small_01", 530, -2386, 0, 70, 1), ("p7_log_wood_small_02", 548, -2398, 0, 10, 1)])
    WALLS.append(("Firewood", C.rect(600, -2396, 676, -2354), 0, 42, "unseen"))
    MODELS.extend([("p7_barrel_vintage_wood", -522, -2432, 0, 10, 1), ("p7_barrel_vintage_wood_curvy", -524, -2460, 0, 80, 1), ("p7_barrel_vintage_wood_sml", -522, -2432, 32.8, 0, 1),
                   ("p7_food_sack_short_burlap", -500, -2446, 0, 130, 1), ("p7_basket_wood_round_tall_01", -520, -2760, 0, 20, 1), ("p7_cai_basket_reed_b", -516, -2738, 0, 120, 1)])
    WALLS.append(("Tavern barrels", C.rect(-542, -2478, -506, -2416), 0, 40, "unseen"))
    bench(At(-540, -2712, (1, 0), 0, "tavern wall"), 2, 15, -44, 44)
    WALLS.append(("Tavern bench", C.rect(-542, -2774, -506, -2668), 0, 24, "unseen"))

    for s in (-1, 1):  # a fire basket each side of the bridge
        x, y = s * 150, -2192
        for k in range(3):
            t = radians(90 + 120 * k)
            PARTS.append(("rod", "IRON", (round(x + cos(t) * 13, 2), round(y + sin(t) * 13, 2), 0), (round(x + cos(t) * 7, 2), round(y + sin(t) * 7, 2), 40), 1.1))
        PARTS.append(("loft", "IRON", [r2(p) for p in C.ngon(x, y, 9, 8)], [r2(p) for p in C.ngon(x, y, 14, 8)], 34, 46))
        MODELS.extend([("p7_log_wood_small_02", x, y, 42, 20, .7), ("p7_log_wood_small_01", x, y, 46, 110, .7)])
        FIRES.append((f"fire basket {s}", x, y, 50, 270))
        WALLS.append((f"Fire basket {s}", [r2(p) for p in C.ngon(x, y, 17, 8)], 0, 56, "unseen"))


def _outside(outer):
    """Fields outside the walls, and the forest around them. You only see these from the wall walk."""
    rng = random.Random(1403)
    x1, y1, x2, y2 = WORLD
    hole = C.rect(-FENCE - 2, YARD[1] - 16, FENCE + 2, -1790)
    for p in C.tidy(C.minus([C.rect(x1, y1, x2, y2)], outer, hole)):
        PARTS.append(("prism", "GRASS", p, -40, -8, (1, 0)))
    kinds = [("p7_foliage_tree_ponderosa_pine_tall", 1), ("p7_foliage_tree_elm_english_autumn_tall", 1), ("p7_foliage_tree_birch_sml_green", .9), ("p7_foliage_tree_elm_english_autumn_medium", 1.2)]
    tries = 0
    while len(TREES) < 64 and tries < 4000:
        tries += 1
        x, y = rng.uniform(x1 + 130, x2 - 130), rng.uniform(y1 + 130, y2 - 130)
        if C.inside(x, y, outer, -330) or C.inside(x, y, hole, -150) or any(hypot(x - t[1], y - t[2]) < 190 for t in TREES):
            continue
        kind, size = kinds[rng.choice((0, 0, 1, 2, 3))]
        TREES.append((kind, round(x), round(y), -10, rng.randrange(360), round(size * rng.uniform(.85, 1.15), 2)))


WORLD = (-2880, -3584, 2880, 2688)  # the inside of the sky


def make(inner, outer):
    """Build everything. inner and outer are the wall's first and last ring."""
    if HOUSES:
        return  # tools/scene.py loads tools/layout.py a second time
    _gatehouse()
    _ditch()
    _palisade()
    _around_the_well()
    for h in _houses(inner):
        HOUSES[h.key] = h
        house(h)
    _outside(outer)


def turned(poly, hinge, angle):
    """An outline swung round a hinge."""
    c, s = cos(radians(angle)), sin(radians(angle))
    return [r2((hinge[0] + (x - hinge[0]) * c - (y - hinge[1]) * s, hinge[1] + (x - hinge[0]) * s + (y - hinge[1]) * c)) for x, y in poly]
