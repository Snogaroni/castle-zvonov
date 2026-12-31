"""Draw, check, and build the layout for Castle Zvonov (zm_zvonov).

Run from the project folder:
    py tools/layout.py        # check layout, draw docs/castle-map.svg and update docs/LAYOUT.md
    py tools/layout.py 3d     # also rebuild docs/castle-3d.html via tools/scene.py + tools/walk.html

Castle Zvonov is a 24-segment oval stone castle with the courtyard and Bell Tower
centered at X = 0. All sizes are Black Ops III Radiant units (1 unit = 1 inch).
X runs west to east, Y runs south to north, Z runs up. No stacked floors.
"""
import re
import sys
from collections import deque, namedtuple
from math import cos, hypot, pi, sin
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SVG_FILE = ROOT / "docs" / "castle-map.svg"
DOC_FILE = ROOT / "docs" / "LAYOUT.md"
WALK_FILE = ROOT / "docs" / "castle-3d.html"
WALK_TEMPLATE = ROOT / "tools" / "walk.html"

Zone = namedtuple("Zone", "key name colour z ground")
Door = namedtuple("Door", "n a b cost z x1 y1 x2 y2")
Stair = namedtuple("Stair", "name zone door_n x1 y1 x2 y2 dir z_from z_to steps")
PolyWall = namedtuple("PolyWall", "name poly z1 z2 kind", defaults=("wall",))
FloorSlab = namedtuple("FloorSlab", "poly z zone is_stair")
Box = namedtuple("Box", "name zone x1 y1 x2 y2 z1 z2 kind", defaults=("prop",))
Spot = namedtuple("Spot", "name zone x y z how where", defaults=("ground", ""))
Item = namedtuple("Item", "name kind zone x y z yaw where")
Route = namedtuple("Route", "key name zone closed points")

# --- Constants & 24-Segment Oval Perimeter --------------------------------------------------

STEP_UP = 18        # max step rise players and zombies climb smoothly
WALL_T = 64         # masonry wall thickness
DOORWAY = 160       # minimum doorway width
PINCH = 96          # minimum clear width along any training loop

# 24-sided oval ring (1.20:1 ratio — unmistakably oval, centered on Toll Yard / Upper Ward)
OVAL_CX, OVAL_CY = 0, 64
RX_IN, RY_IN = 1760, 1472
RX_OUT, RY_OUT = 1824, 1536
N_OVAL = 24


def _oval_ring(rx, ry):
    return [
        (round(OVAL_CX + rx * cos(2 * pi * k / N_OVAL)),
         round(OVAL_CY + ry * sin(2 * pi * k / N_OVAL)))
        for k in range(N_OVAL)
    ]


OVAL_IN = _oval_ring(RX_IN, RY_IN)
OVAL_OUT = _oval_ring(RX_OUT, RY_OUT)

# Grid for verification and zombie pathfinding
STEP = 16
GX, GY = -1920, -1600
GW, GH = 240, 208   # covers X: -1920..1920, Y: -1600..1728


# --- Polygon Helpers ------------------------------------------------------------------------

def rect_poly(x1, y1, x2, y2):
    return [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]


def poly_area(poly):
    if len(poly) < 3:
        return 0.0
    return 0.5 * sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1]))


def poly_bbox(poly):
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    return min(xs), min(ys), max(xs), max(ys)


def point_in_poly(x, y, poly):
    """Return True if (x, y) lies inside or on the boundary of CCW convex polygon poly."""
    n = len(poly)
    for i in range(n):
        ax, ay = poly[i]
        bx, by = poly[(i + 1) % n]
        if (bx - ax) * (y - ay) - (by - ay) * (x - ax) < -1e-6:
            return False
    return True


def _clean_poly(poly, eps=0.5):
    out = []
    for p in poly:
        q = (round(p[0], 1), round(p[1], 1))
        if not out or hypot(q[0] - out[-1][0], q[1] - out[-1][1]) > eps:
            out.append(q)
    if len(out) > 1 and hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) <= eps:
        out.pop()
    return out


def clip_poly(subject, clip_ccw):
    """Sutherland-Hodgman clipper: clip polygon `subject` against CCW convex polygon `clip_ccw`."""
    output = list(subject)
    n = len(clip_ccw)
    for i in range(n):
        if not output:
            return []
        ax, ay = clip_ccw[i]
        bx, by = clip_ccw[(i + 1) % n]
        ex, ey = bx - ax, by - ay

        def side(pt):
            return ex * (pt[1] - ay) - ey * (pt[0] - ax)

        inp = output
        output = []
        s = inp[-1]
        sd_s = side(s)
        for e in inp:
            sd_e = side(e)
            if sd_e >= -1e-6:
                if sd_s < -1e-6:
                    t = sd_s / (sd_s - sd_e)
                    output.append((s[0] + t * (e[0] - s[0]), s[1] + t * (e[1] - s[1])))
                output.append(e)
            elif sd_s >= -1e-6:
                t = sd_s / (sd_s - sd_e)
                output.append((s[0] + t * (e[0] - s[0]), s[1] + t * (e[1] - s[1])))
            s, sd_s = e, sd_e
    return _clean_poly(output)


def subtract_rects(rects, cutouts):
    current = list(rects)
    for cx1, cy1, cx2, cy2 in cutouts:
        nxt = []
        for x1, y1, x2, y2 in current:
            if cx2 <= x1 or cx1 >= x2 or cy2 <= y1 or cy1 >= y2:
                nxt.append((x1, y1, x2, y2))
                continue
            if y1 < cy1:
                nxt.append((x1, y1, x2, cy1))
            if cy2 < y2:
                nxt.append((x1, cy2, x2, y2))
            ly1, ly2 = max(y1, cy1), min(y2, cy2)
            if x1 < cx1:
                nxt.append((x1, ly1, cx1, ly2))
            if cx2 < x2:
                nxt.append((cx2, ly1, x2, ly2))
        current = nxt
    return current


# --- 10 Zones (clipped cleanly to the 24-segment oval, courtyard centered at X = 0) ---------

ZONES = [
    Zone("start_zone", "Toll Yard", "#e8dcc2", 64, [
        (-576, -512, 576, 192),
    ]),
    Zone("stable_zone", "Stables", "#cfc1a3", 64, [
        (640, -1472, 1760, -256),
        (640, -256, 1344, 192),
    ]),
    Zone("garden_zone", "Herb Garden", "#b5c79e", 64, [
        (-1216, -512, -640, 192),
    ]),
    Zone("forge_zone", "Forge", "#c7b29e", 32, [
        (-576, -1472, 576, -576),
    ]),
    Zone("ditch_zone", "Dry Ditch", "#b3afa2", 0, [
        (-1216, -1472, -640, -576),
    ]),
    Zone("ward_zone", "Upper Ward", "#ded8c8", 128, [
        (-576, 256, 576, 1024),
        (576, 256, 1344, 512),
    ]),
    Zone("hall_zone", "Great Hall", "#c9b5aa", 128, [
        (32, 1088, 1760, 1600),
        (640, 576, 1760, 1088),
    ]),
    Zone("wall_zone", "Wall Walk", "#c2c7cc", 192, [
        (1408, -192, 1760, 512),
    ]),
    Zone("chapel_zone", "Chapel", "#c2bdd1", 128, [
        (-1216, 256, -640, 1600),
        (-640, 1088, -32, 1600),
    ]),
    Zone("crypt_zone", "Crypt", "#999ea6", 0, [
        (-1760, -832, -1280, 960),
    ]),
]
ZONE_BY_KEY = {z.key: z for z in ZONES}

# --- 13 Doors (all 192 wide, cost 0 = opens with power) ------------------------------------

DOORS = [
    Door(1, "start_zone", "stable_zone", 750, 64, 576, -256, 640, -64),
    Door(2, "start_zone", "garden_zone", 750, 64, -640, -256, -576, -64),
    Door(3, "start_zone", "ward_zone", 1250, 64, -96, 192, 96, 256),
    Door(4, "stable_zone", "forge_zone", 1000, 64, 576, -1088, 640, -896),
    Door(5, "garden_zone", "chapel_zone", 1000, 64, -1024, 192, -832, 256),
    Door(6, "forge_zone", "ditch_zone", 1000, 32, -640, -1088, -576, -896),
    Door(7, "ditch_zone", "crypt_zone", 0, 0, -1280, -768, -1216, -576),
    Door(8, "garden_zone", "ditch_zone", 1000, 64, -1024, -576, -832, -512),
    Door(9, "ward_zone", "hall_zone", 1000, 128, 576, 736, 640, 928),
    Door(10, "ward_zone", "chapel_zone", 1000, 128, -640, 736, -576, 928),
    Door(11, "hall_zone", "wall_zone", 1000, 128, 1424, 512, 1616, 576),
    Door(12, "wall_zone", "stable_zone", 1000, 192, 1424, -256, 1616, -192),
    Door(13, "chapel_zone", "crypt_zone", 0, 128, -1280, 384, -1216, 576),
]

# --- 8 Staircases (every step 16 rise <= STEP_UP=18, 32 tread) -----------------------------

STAIRS = [
    Stair("Door 3 steps", "ward_zone", 3, -96, 256, 96, 352, "N", 64, 128, 3),
    Stair("Door 4 steps", "forge_zone", 4, 544, -1088, 576, -896, "W", 64, 32, 1),
    Stair("Door 5 steps", "chapel_zone", 5, -1024, 256, -832, 352, "N", 64, 128, 3),
    Stair("Door 6 steps", "ditch_zone", 6, -672, -1088, -640, -896, "W", 32, 0, 1),
    Stair("Door 8 steps", "ditch_zone", 8, -1024, -672, -832, -576, "S", 64, 0, 3),
    Stair("Door 11 steps", "wall_zone", 11, 1424, 416, 1616, 512, "S", 128, 192, 3),
    Stair("Door 12 steps", "stable_zone", 12, 1424, -480, 1616, -256, "S", 192, 64, 7),
    Stair("Door 13 steps", "crypt_zone", 13, -1504, 384, -1280, 576, "W", 128, 0, 7),
]


def stair_steps(st):
    out = []
    n = st.steps
    for i in range(n):
        t = (i + 1) / (n + 1)
        z = round(st.z_from + (st.z_to - st.z_from) * t)
        if st.dir == "N":
            d = (st.y2 - st.y1) / n
            out.append((st.x1, st.y1 + i * d, st.x2, st.y1 + (i + 1) * d, z))
        elif st.dir == "S":
            d = (st.y2 - st.y1) / n
            out.append((st.x1, st.y2 - (i + 1) * d, st.x2, st.y2 - i * d, z))
        elif st.dir == "E":
            d = (st.x2 - st.x1) / n
            out.append((st.x1 + i * d, st.y1, st.x1 + (i + 1) * d, st.y2, z))
        elif st.dir == "W":
            d = (st.x2 - st.x1) / n
            out.append((st.x2 - (i + 1) * d, st.y1, st.x2 - i * d, st.y2, z))
    return out


def build_floors():
    slabs = []
    for z in ZONES:
        cuts = [(s.x1, s.y1, s.x2, s.y2) for s in STAIRS if s.zone == z.key]
        for x1, y1, x2, y2 in subtract_rects(z.ground, cuts):
            poly = clip_poly(rect_poly(x1, y1, x2, y2), OVAL_IN)
            if len(poly) >= 3 and abs(poly_area(poly)) > 16:
                slabs.append(FloorSlab(poly, z.z, z.key, False))
    for st in STAIRS:
        for x1, y1, x2, y2, z in stair_steps(st):
            slabs.append(FloorSlab(rect_poly(x1, y1, x2, y2), z, st.zone, True))
    for d in DOORS:
        slabs.append(FloorSlab(rect_poly(d.x1, d.y1, d.x2, d.y2), d.z, d.a, False))
    return slabs


FLOOR_SLABS = build_floors()

# Clipped zone ground polygons (for minimap, SVG, and BO3 info_volume)
ZONE_POLYS = {
    z.key: [p for r in z.ground if len(p := clip_poly(rect_poly(*r), OVAL_IN)) >= 3 and abs(poly_area(p)) > 16]
    for z in ZONES
}

# --- Walls: 24-Segment Oval Curtain Wall + Clipped Inner Dividers ---------------------------

def _clipped_wall(name, x1, y1, z1, x2, y2, z2, kind="wall"):
    poly = clip_poly(rect_poly(x1, y1, x2, y2), OVAL_IN)
    if len(poly) >= 3 and abs(poly_area(poly)) > 16:
        return [PolyWall(name, poly, z1, z2, kind)]
    return []


def _split_wall_h(name, x1, x2, y1, y2, z2, door_list, kind="wall"):
    cuts = sorted(
        (d.x1, d.x2) for d in door_list
        if d.y1 < y2 and d.y2 > y1 and d.x1 < x2 and d.x2 > x1
    )
    out, cur = [], x1
    for dx1, dx2 in cuts:
        if dx1 > cur:
            out += _clipped_wall(name, cur, y1, -32, dx1, y2, z2, kind)
        cur = max(cur, dx2)
    if cur < x2:
        out += _clipped_wall(name, cur, y1, -32, x2, y2, z2, kind)
    return out


def _split_wall_v(name, x1, x2, y1, y2, z2, door_list, kind="wall"):
    cuts = sorted(
        (d.y1, d.y2) for d in door_list
        if d.x1 < x2 and d.x2 > x1 and d.y1 < y2 and d.y2 > y1
    )
    out, cur = [], y1
    for dy1, dy2 in cuts:
        if dy1 > cur:
            out += _clipped_wall(name, x1, cur, -32, x2, dy1, z2, kind)
        cur = max(cur, dy2)
    if cur < y2:
        out += _clipped_wall(name, x1, cur, -32, x2, y2, z2, kind)
    return out


def _build_walls():
    w = []
    # 1. 24-segment oval outer curtain wall trapezoids
    for k in range(N_OVAL):
        k2 = (k + 1) % N_OVAL
        poly = [OVAL_IN[k], OVAL_OUT[k], OVAL_OUT[k2], OVAL_IN[k2]]
        # Ensure CCW orientation
        if poly_area(poly) < 0:
            poly.reverse()
        mx = sum(p[0] for p in poly) / 4
        my = sum(p[1] for p in poly) / 4
        if mx > 1520 and -192 <= my <= 512:
            w.append(PolyWall(f"Oval parapet {k}", poly, -32, 240, "parapet"))
        else:
            z2 = 384 if my >= 192 else 320
            w.append(PolyWall(f"Oval curtain {k}", poly, -32, z2, "curtain"))

    # 2. Inner vertical dividers (clipped cleanly to OVAL_IN, zero corner overlaps)
    w += _split_wall_v("West inner divider", -1280, -1216, -1536, 1600, 320, DOORS, "wall")
    w += _split_wall_v("Mid-west divider", -640, -576, -1536, 1024, 352, DOORS, "wall")
    w += _split_wall_v("Mid-east divider S", 576, 640, -1536, 256, 352, DOORS, "wall")
    w += _split_wall_v("Mid-east divider N", 576, 640, 512, 1024, 352, DOORS, "wall")
    w += _clipped_wall("Keep north divider", -32, 1088, -32, 32, 1600, 384, "wall")
    # Waist-high inner west parapet of Wall Walk so you overlook the whole courtyard & Bell Tower!
    w += _clipped_wall("Wall walk west parapet", 1344, -192, -32, 1408, 512, 240, "parapet")

    # 3. Inner horizontal dividers (flush to vertical dividers, clipped to OVAL_IN)
    w += _split_wall_h("South ditch divider", -1216, -640, -576, -512, 288, DOORS, "wall")
    w += _clipped_wall("South forge divider", -576, -576, -32, 576, -512, 288, "wall")
    w += _split_wall_h("North garden divider", -1216, -640, 192, 256, 352, DOORS, "wall")
    w += _split_wall_h("North toll divider", -576, 576, 192, 256, 352, DOORS, "wall")
    w += _clipped_wall("North stables divider", 640, 192, -32, 1344, 256, 320, "wall")
    w += _split_wall_h("Hall south divider", 640, 1824, 512, 576, 352, DOORS, "wall")
    w += _clipped_wall("Upper ward north wall", -640, 1024, -32, 640, 1088, 384, "wall")
    w += _split_wall_h("Wall walk south wall", 1344, 1824, -256, -192, 360, DOORS, "wall")
    # Crypt north & south end walls (seal crypt tightly against oval wall)
    w += _clipped_wall("Crypt north end", -1824, 960, -32, -1280, 1024, 288, "wall")
    w += _clipped_wall("Crypt south end", -1824, -896, -32, -1280, -832, 288, "wall")

    # 4. Stair side retaining walls (clamped to adjacent floor height so zero overlap)
    w += [
        PolyWall("Door 3 rail W", rect_poly(-112, 256, -96, 352), 128, 176, "rail"),
        PolyWall("Door 3 rail E", rect_poly(96, 256, 112, 352), 128, 176, "rail"),
        PolyWall("Door 5 rail W", rect_poly(-1040, 256, -1024, 352), 128, 176, "rail"),
        PolyWall("Door 5 rail E", rect_poly(-832, 256, -816, 352), 128, 176, "rail"),
        PolyWall("Door 8 rail W", rect_poly(-1040, -672, -1024, -576), 0, 112, "rail"),
        PolyWall("Door 8 rail E", rect_poly(-832, -672, -816, -576), 0, 112, "rail"),
        PolyWall("Door 11 rail W", rect_poly(1408, 416, 1424, 512), 192, 240, "rail"),
        PolyWall("Door 11 rail E", rect_poly(1616, 416, 1632, 512), 192, 240, "rail"),
        PolyWall("Door 12 rail W", rect_poly(1408, -480, 1424, -256), 64, 224, "rail"),
        PolyWall("Door 13 rail S", rect_poly(-1504, 368, -1280, 384), 0, 160, "rail"),
        PolyWall("Door 13 rail N", rect_poly(-1504, 576, -1280, 592), 0, 160, "rail"),
    ]
    # Seal narrow dead pocket east of Door 12 steps against the curved oval wall
    w += _clipped_wall("Door 12 east buttress", 1616, -480, 64, 1760, -256, 224, "rail")
    # Seal narrow dead sliver behind Forge waterwheel trough
    w += _clipped_wall("Forge waterwheel back", -160, -1472, 32, 160, -1392, 160, "wall")
    return w


WALLS = _build_walls()

# --- Landmarks, Buildings & Playable Obstacles ---------------------------------------------

STRUCTURES = [
    # Toll Yard (start_zone, z=64)
    Box("Toll Cart", "start_zone", -80, -224, 80, -32, 64, 136, "cart"),
    Box("Matous's Toll Booth", "start_zone", -448, -448, -304, -304, 64, 224, "booth"),

    # Upper Ward (ward_zone, z=128) — centered courtyard around THE BELL TOWER!
    Box("Bell Tower", "ward_zone", -112, 544, 112, 768, 128, 760, "bell_tower"),
    Box("Hoist Pad Upper", "ward_zone", -528, 864, -384, 1008, 128, 138, "hoist_pad"),
    Box("East Terrace Planter", "ward_zone", 896, 336, 1024, 432, 128, 164, "herb_bed"),

    # Stables (stable_zone, z=64)
    Box("Stable wall W", "stable_zone", 800, -960, 832, -576, 64, 208, "stable_wall"),
    Box("Stable wall E", "stable_zone", 1088, -960, 1120, -576, 64, 208, "stable_wall"),
    Box("Hay wagon", "stable_zone", 896, -16, 1024, 96, 64, 116, "wagon"),

    # Herb Garden (garden_zone, z=64)
    Box("Stone Well", "garden_zone", -992, -224, -864, -96, 64, 160, "well"),
    Box("Herb bed S", "garden_zone", -1184, -464, -1088, -368, 64, 96, "herb_bed"),
    Box("Herb bed N", "garden_zone", -1184, 32, -1088, 128, 64, 96, "herb_bed"),

    # Forge (forge_zone, z=32)
    Box("Smithy Hearth & Bell", "forge_zone", -160, -1120, 160, -832, 32, 160, "smithy"),
    Box("Waterwheel trough", "forge_zone", -160, -1392, 160, -1264, 32, 160, "waterwheel"),

    # Dry Ditch (ditch_zone, z=0)
    Box("Ruined Pier", "ditch_zone", -1024, -1024, -832, -800, 0, 112, "ruin"),

    # Great Hall (hall_zone, z=128)
    Box("Kitchen counter", "hall_zone", 96, 1216, 192, 1376, 128, 168, "counter"),
    Box("Banquet Table W", "hall_zone", 352, 1184, 704, 1280, 128, 168, "table"),
    Box("East Hall Pillar", "hall_zone", 912, 768, 1008, 864, 128, 352, "pillar"),

    # Wall Walk (wall_zone, z=192) — curved narrowed outer battlements
    Box("Watch Turret", "wall_zone", 1536, 0, 1632, 112, 192, 408, "turret"),

    # Chapel (chapel_zone, z=128)
    Box("Grave monument", "chapel_zone", -1024, 608, -896, 768, 128, 196, "gravestone"),
    Box("Chapel Altar Island", "chapel_zone", -448, 1216, -224, 1344, 128, 176, "altar"),

    # Crypt (crypt_zone, z=0)
    Box("Sarcophagus N", "crypt_zone", -1536, -32, -1440, 224, 0, 88, "tomb"),
    Box("Sarcophagus S", "crypt_zone", -1536, -416, -1440, -160, 0, 88, "tomb"),
    Box("Hoist Pad Crypt", "crypt_zone", -1424, 160, -1296, 288, 0, 10, "hoist_pad"),
]

INDOORS = [
    (32, 1088, 1216, 1472, 128, 416),    # Great Hall north wing
    (640, 576, 1280, 1088, 128, 416),    # Great Hall east wing
    (-640, 1088, -32, 1472, 128, 384),   # Chapel Nave
    (800, -1024, 1120, -576, 64, 240),   # Stables Barn
    (-1760, -832, -1280, 960, 0, 288),   # Crypt
    (-160, -1120, 160, -832, 32, 200),   # Smithy Pavilion
]

# --- Player Start, Items, Perks, Mystery Box, Power & Spawns --------------------------------

STARTS = [
    Spot("spawn_1", "start_zone", 0, -384, 64, "player", "Centered in Toll Yard facing north toward Bell Tower"),
]

ITEMS = [
    # 7 Perks
    Item("Quick Revive", "perk", "start_zone", -512, 64, 64, 0, "Northwest corner of Toll Yard"),
    Item("Mule Kick", "perk", "stable_zone", 1152, -960, 64, 180, "Southeast Stables wall"),
    Item("Speed Cola", "perk", "garden_zone", -1152, -192, 64, 0, "West garden wall"),
    Item("Double Tap", "perk", "forge_zone", -448, -1248, 32, 0, "Southwest Forge"),
    Item("Juggernog", "perk", "hall_zone", 1064, 992, 128, 180, "Great Hall east wall"),
    Item("Stamin-Up", "perk", "wall_zone", 1632, 224, 192, 180, "Wall Walk east parapet"),
    Item("Deadshot", "perk", "chapel_zone", -928, 1152, 128, 0, "Chapel northwest graveyard"),

    # 5 Mystery Box spots
    Item("chest_stable", "box", "stable_zone", 720, -448, 64, 0, "Stables west paddock"),
    Item("chest_garden", "box", "garden_zone", -720, 112, 64, 180, "Herb Garden northeast"),
    Item("chest_ward", "box", "ward_zone", 496, 944, 128, 180, "Upper Ward northeast"),
    Item("chest_hall", "box", "hall_zone", 960, 1200, 128, 270, "Great Hall north wing"),
    Item("chest_chapel", "box", "chapel_zone", -512, 1344, 128, 270, "Chapel north wall"),

    # Key objectives
    Item("Pack-a-Punch", "pap", "crypt_zone", -1696, 0, 0, 0, "Crypt bell furnace"),
    Item("Waterwheel Power", "power", "forge_zone", 0, -1216, 32, 90, "Forge beside waterwheel"),
    Item("Sluice Crank", "part", "garden_zone", -720, -448, 64, 0, "Herb Garden southeast"),
    Item("Drive Belt", "part", "stable_zone", 1184, -672, 64, 180, "Stables east rack"),
    Item("Pot of Tallow", "part", "ditch_zone", -1088, -960, 0, 0, "Dry Ditch southwest mud"),
]

# Zombie spawns (4 per zone, safely inside OVAL_IN)
SPAWNS = {
    "start_zone": [
        Spot("S1", "start_zone", -448, 96, 64),
        Spot("S2", "start_zone", 448, 96, 64),
        Spot("S3", "start_zone", 448, -416, 64),
        Spot("S4", "start_zone", -224, -416, 64),
    ],
    "stable_zone": [
        Spot("ST1", "stable_zone", 720, -1120, 64),
        Spot("ST2", "stable_zone", 1152, -736, 64),
        Spot("ST3", "stable_zone", 1216, -448, 64),
        Spot("ST4", "stable_zone", 720, -64, 64),
    ],
    "garden_zone": [
        Spot("G1", "garden_zone", -720, 96, 64),
        Spot("G2", "garden_zone", -720, -416, 64),
        Spot("G3", "garden_zone", -1136, -288, 64),
        Spot("G4", "garden_zone", -1056, 96, 64),
    ],
    "forge_zone": [
        Spot("F1", "forge_zone", -448, -688, 32),
        Spot("F2", "forge_zone", 448, -688, 32),
        Spot("F3", "forge_zone", 448, -1248, 32),
        Spot("F4", "forge_zone", -336, -1248, 32),
    ],
    "ditch_zone": [
        Spot("D1", "ditch_zone", -1120, -704, 0),
        Spot("D2", "ditch_zone", -736, -704, 0),
        Spot("D3", "ditch_zone", -736, -1152, 0),
        Spot("D4", "ditch_zone", -1040, -1088, 0),
    ],
    "ward_zone": [
        Spot("W1", "ward_zone", -448, 384, 128),
        Spot("W2", "ward_zone", 448, 384, 128),
        Spot("W3", "ward_zone", 448, 928, 128),
        Spot("W4", "ward_zone", -320, 928, 128),
    ],
    "hall_zone": [
        Spot("H1", "hall_zone", 752, 688, 128),
        Spot("H2", "hall_zone", 1184, 688, 128),
        Spot("H3", "hall_zone", 768, 1344, 128),
        Spot("H4", "hall_zone", 224, 1360, 128),
    ],
    "wall_zone": [
        Spot("WL1", "wall_zone", 1488, 368, 192),
        Spot("WL2", "wall_zone", 1632, 336, 192),
        Spot("WL3", "wall_zone", 1488, -112, 192),
        Spot("WL4", "wall_zone", 1600, -112, 192),
    ],
    "chapel_zone": [
        Spot("CH1", "chapel_zone", -1136, 384, 128),
        Spot("CH2", "chapel_zone", -736, 416, 128),
        Spot("CH3", "chapel_zone", -1056, 1024, 128),
        Spot("CH4", "chapel_zone", -192, 1408, 128),
    ],
    "crypt_zone": [
        Spot("CR1", "crypt_zone", -1440, 816, 0),
        Spot("CR2", "crypt_zone", -1376, -688, 0),
        Spot("CR3", "crypt_zone", -1552, -576, 0),
        Spot("CR4", "crypt_zone", -1408, 688, 0),
    ],
}

HOMES = {
    "start_zone": (0, -384),
    "stable_zone": (960, -448),
    "garden_zone": (-928, -352),
    "forge_zone": (0, -704),
    "ditch_zone": (-928, -736),
    "ward_zone": (0, 416),
    "hall_zone": (768, 832),
    "wall_zone": (1488, -48),
    "chapel_zone": (-960, 464),
    "crypt_zone": (-1648, 0),
}

ROUTES = [
    Route("L1", "Toll Yard cart loop", "start_zone", True, [
        (-224, -320), (224, -320), (224, 64), (-224, 64), (-224, -320),
    ]),
    Route("L2", "Stables barn loop", "stable_zone", True, [
        (960, -1024), (960, -448), (1216, -448), (1216, -864), (1120, -1024), (960, -1024),
    ]),
    Route("L3", "Herb Garden well loop", "garden_zone", True, [
        (-1040, -288), (-768, -288), (-768, -32), (-1040, -32), (-1040, -288),
    ]),
    Route("L4", "Forge smithy loop", "forge_zone", True, [
        (-320, -1200), (320, -1200), (320, -704), (-320, -704), (-320, -1200),
    ]),
    Route("L5", "Dry Ditch pier loop", "ditch_zone", True, [
        (-1088, -1088), (-736, -1088), (-736, -720), (-1088, -720), (-1088, -1088),
    ]),
    Route("L6", "Upper Ward Bell Tower loop", "ward_zone", True, [
        (-288, 400), (288, 400), (288, 896), (-288, 896), (-288, 400),
    ]),
    Route("L7", "Great Hall wing loop", "hall_zone", True, [
        (768, 672), (1120, 672), (1120, 1088), (768, 1088), (768, 672),
    ]),
    Route("L8", "Wall Walk curved turret loop", "wall_zone", True, [
        (1472, -64), (1680, -64), (1680, 192), (1472, 192), (1472, -64),
    ]),
    Route("L9", "Chapel nave loop", "chapel_zone", True, [
        (-544, 1152), (-128, 1152), (-128, 1408), (-544, 1408), (-544, 1152),
    ]),
    Route("L10", "Crypt tomb loop", "crypt_zone", True, [
        (-1600, -512), (-1392, -512), (-1392, 288), (-1600, 288), (-1600, -512),
    ]),
    Route("G", "Grand castle lap", "start_zone", True, [
        (320, -160), (960, -160), (960, -1056), (720, -1056), (720, -992),
        (320, -992), (320, -1200), (-320, -1200), (-320, -992), (-736, -992),
        (-736, -720), (-928, -720), (-928, -304), (-768, -304), (-768, -16),
        (-928, -16), (-928, 464), (-736, 464), (-736, 832), (-288, 832),
        (-288, 400), (288, 400), (288, 832), (768, 832), (768, 672),
        (1520, 672), (1520, 320), (1472, 320), (1472, -160), (1520, -160),
        (1520, -560), (1216, -560), (1216, -448), (960, -448), (960, -160),
        (320, -160),
    ]),
]


def home_of(key):
    return HOMES[key]


# --- Geometry & Grid Helpers ----------------------------------------------------------------

def floor_at(x, y):
    best = None
    for fs in FLOOR_SLABS:
        if point_in_poly(x, y, fs.poly):
            if best is None or fs.z > best:
                best = fs.z
    return best


def zone_at(x, y):
    for fs in FLOOR_SLABS:
        if point_in_poly(x, y, fs.poly):
            return fs.zone
    return None


def _fill_poly_floor(grid, poly, z):
    x1, y1, x2, y2 = poly_bbox(poly)
    i1 = max(0, int((x1 - GX) // STEP))
    i2 = min(GW - 1, int((x2 - GX) // STEP))
    j1 = max(0, int((y1 - GY) // STEP))
    j2 = min(GH - 1, int((y2 - GY) // STEP))
    for j in range(j1, j2 + 1):
        cy = GY + (j + 0.5) * STEP
        row = grid[j]
        for i in range(i1, i2 + 1):
            cx = GX + (i + 0.5) * STEP
            if point_in_poly(cx, cy, poly) and z > row[i]:
                row[i] = z


def _block_poly(grid, poly, z1, z2):
    x1, y1, x2, y2 = poly_bbox(poly)
    i1 = max(0, int((x1 - GX) // STEP))
    i2 = min(GW - 1, int((x2 - GX) // STEP))
    j1 = max(0, int((y1 - GY) // STEP))
    j2 = min(GH - 1, int((y2 - GY) // STEP))
    for j in range(j1, j2 + 1):
        cy = GY + (j + 0.5) * STEP
        row = grid[j]
        for i in range(i1, i2 + 1):
            fz = row[i]
            if fz >= 0 and z2 > fz + STEP_UP and z1 < fz + 72:
                cx = GX + (i + 0.5) * STEP
                if point_in_poly(cx, cy, poly):
                    row[i] = -1


def walk_grid(open_doors=(), structures=True):
    grid = [[-1] * GW for _ in range(GH)]
    for fs in FLOOR_SLABS:
        _fill_poly_floor(grid, fs.poly, fs.z)
    for w in WALLS:
        _block_poly(grid, w.poly, w.z1, w.z2)
    open_set = set(open_doors)
    for d in DOORS:
        if d.n not in open_set:
            _block_poly(grid, rect_poly(d.x1, d.y1, d.x2, d.y2), d.z, d.z + 260)
    if structures:
        for b in STRUCTURES:
            if b.kind != "hoist_pad":
                _block_poly(grid, rect_poly(b.x1, b.y1, b.x2, b.y2), b.z1, b.z2)
    return grid


def cell(x, y):
    return int((x - GX) // STEP), int((y - GY) // STEP)


def flood(grid, sx, sy):
    ci, cj = cell(sx, sy)
    seen = [[0] * GW for _ in range(GH)]
    if not (0 <= ci < GW and 0 <= cj < GH) or grid[cj][ci] < 0:
        return seen
    seen[cj][ci] = 1
    q = deque([(ci, cj)])
    while q:
        i, j = q.popleft()
        za = grid[j][i]
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ni, nj = i + di, j + dj
            if 0 <= ni < GW and 0 <= nj < GH and not seen[nj][ni]:
                zb = grid[nj][ni]
                if zb >= 0 and abs(za - zb) <= STEP_UP:
                    seen[nj][ni] = 1
                    q.append((ni, nj))
    return seen


def at(seen, x, y):
    i, j = cell(x, y)
    return 0 <= i < GW and 0 <= j < GH and bool(seen[j][i])


def clear_width(grid, x, y):
    ci, cj = cell(x, y)
    if not (0 <= ci < GW and 0 <= cj < GH) or grid[cj][ci] < 0:
        return 0
    def span(di, dj):
        count = 0
        z_prev = grid[cj][ci]
        for k in range(1, 24):
            ni, nj = ci + di * k, cj + dj * k
            if not (0 <= ni < GW and 0 <= nj < GH):
                break
            zb = grid[nj][ni]
            if zb < 0 or abs(zb - z_prev) > STEP_UP:
                break
            z_prev = zb
            count += 1
        return count
    horiz = (span(1, 0) + span(-1, 0) + 1) * STEP
    vert = (span(0, 1) + span(0, -1) + 1) * STEP
    return min(horiz, vert)


def walk_along(route, every=16):
    pts = []
    for (x1, y1), (x2, y2) in zip(route.points, route.points[1:]):
        dist = hypot(x2 - x1, y2 - y1)
        steps = max(1, int(dist // every))
        for k in range(steps):
            t = k / steps
            pts.append((x1 + (x2 - x1) * t, y1 + (y2 - y1) * t))
    return pts


def route_length(route):
    return sum(hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(route.points, route.points[1:]))


# --- Automated Checks -----------------------------------------------------------------------

def check():
    problems, narrow = [], {}
    names = {z.key: z.name for z in ZONES}
    all_doors = [d.n for d in DOORS]

    shut = walk_grid()
    reach = {z.key: flood(shut, *home_of(z.key)) for z in ZONES}
    for z in ZONES:
        if not at(reach[z.key], *home_of(z.key)):
            problems.append(f"Home point for {z.name} ({home_of(z.key)}) is blocked or void")
        for other in ZONES:
            if z.key != other.key and at(reach[z.key], *home_of(other.key)):
                problems.append(f"{z.name} leaks into {other.name} with all doors shut")

    for d in DOORS:
        wide = max(d.x2 - d.x1, d.y2 - d.y1)
        if wide < DOORWAY:
            problems.append(f"Door {d.n} is only {wide} wide (need >= {DOORWAY})")
        got = flood(walk_grid([d.n]), *home_of(d.a))
        for z in ZONES:
            expected = z.key in (d.a, d.b)
            actual = at(got, *home_of(z.key))
            if actual != expected:
                problems.append(
                    f"Door {d.n} should connect {names[d.a]} <-> {names[d.b]}, "
                    f"but {names[z.key]} reachable={actual}"
                )

    open_grid = walk_grid(all_doors)
    everywhere = flood(open_grid, *home_of("start_zone"))
    lost = sum(1 for j in range(GH) for i in range(GW) if open_grid[j][i] >= 0 and not everywhere[j][i])
    if lost:
        problems.append(f"{lost} walkable floor cells cannot be reached from Toll Yard")

    for s in STARTS:
        if not at(reach["start_zone"], s.x, s.y):
            problems.append(f"Player start {s.name} is not reachable in Toll Yard")

    for zkey, spots in SPAWNS.items():
        for s in spots:
            if not at(reach[zkey], s.x, s.y):
                problems.append(f"Zombie spawn {s.name} at ({s.x}, {s.y}) is not reachable in {names[zkey]}")
            else:
                fz = floor_at(s.x, s.y)
                if fz is None or abs(fz - s.z) > 1:
                    problems.append(f"Zombie spawn {s.name} z={s.z} does not match floor z={fz}")

    for it in ITEMS:
        if not at(everywhere, it.x, it.y):
            problems.append(f"Item {it.name} at ({it.x}, {it.y}) is not reachable")

    for z in ZONES:
        ways = sum(z.key in (d.a, d.b) for d in DOORS)
        if ways < 2:
            problems.append(f"{z.name} has only {ways} door(s) (need >= 2)")

    non_power_doors = [d.n for d in DOORS if d.cost > 0]
    pre_power = flood(walk_grid(non_power_doors), *home_of("start_zone"))
    for z in ZONES:
        if z.key == "crypt_zone":
            continue
        if not at(pre_power, *home_of(z.key)):
            problems.append(f"{z.name} is unreachable before power is turned on")
        ways = sum(z.key in (d.a, d.b) for d in DOORS if d.cost > 0)
        if ways < 2:
            problems.append(f"{z.name} has only {ways} non-power door(s) (need >= 2)")

    for r in ROUTES:
        worst = min((clear_width(open_grid, x, y), round(x), round(y)) for x, y in walk_along(r))
        narrow[r.key] = worst[0]
        if r.closed and worst[0] < PINCH:
            problems.append(f"Loop {r.key} ({r.name}) narrows to {worst[0]} near {worst[1:]}")

    for st in STAIRS:
        rise = abs(st.z_to - st.z_from) / (st.steps + 1)
        if rise > STEP_UP:
            problems.append(f"{st.name} step rise {rise:.1f} exceeds {STEP_UP}")

    return problems, narrow


# --- SVG Plan & LAYOUT.md Generator ---------------------------------------------------------

def picture():
    xmin, ymin, xmax, ymax = -1920, -1600, 1920, 1728
    scale = 0.23
    pad = 40
    w = int((xmax - xmin) * scale) + pad * 2
    h = int((ymax - ymin) * scale) + pad * 2
    sx = lambda x: pad + (x - xmin) * scale
    sy = lambda y: pad + (ymax - y) * scale
    pts_str = lambda poly: " ".join(f"{sx(x):.1f},{sy(y):.1f}" for x, y in poly)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="Segoe UI, system-ui, sans-serif">',
        f'<rect width="{w}" height="{h}" fill="#1b1c1e"/>',
    ]
    for z in ZONES:
        for poly in ZONE_POLYS[z.key]:
            parts.append(f'<polygon points="{pts_str(poly)}" fill="{z.colour}" stroke="#333" stroke-width="1"/>')
    for st in STAIRS:
        parts.append(
            f'<rect x="{sx(st.x1):.1f}" y="{sy(st.y2):.1f}" width="{(st.x2 - st.x1) * scale:.1f}" '
            f'height="{(st.y2 - st.y1) * scale:.1f}" fill="#8f8370" stroke="#222" stroke-width="1"/>'
        )
    for wall in WALLS:
        col = "#4a4e54" if wall.kind != "parapet" else "#737a82"
        parts.append(f'<polygon points="{pts_str(wall.poly)}" fill="{col}"/>')
    for b in STRUCTURES:
        col = "#69645d" if b.kind != "bell_tower" else "#4a4640"
        parts.append(
            f'<rect x="{sx(b.x1):.1f}" y="{sy(b.y2):.1f}" width="{(b.x2 - b.x1) * scale:.1f}" '
            f'height="{(b.y2 - b.y1) * scale:.1f}" fill="{col}" stroke="#222" stroke-width="1"/>'
        )
    for d in DOORS:
        col = "#ff7a1a" if d.cost > 0 else "#a855f7"
        parts.append(
            f'<rect x="{sx(d.x1):.1f}" y="{sy(d.y2):.1f}" width="{max(4, (d.x2 - d.x1) * scale):.1f}" '
            f'height="{max(4, (d.y2 - d.y1) * scale):.1f}" fill="{col}"/>'
        )
        cx, cy = (d.x1 + d.x2) / 2, (d.y1 + d.y2) / 2
        parts.append(
            f'<text x="{sx(cx):.1f}" y="{sy(cy) + 4:.1f}" font-size="11" font-weight="700" '
            f'fill="#fff" stroke="#000" stroke-width="2" paint-order="stroke" text-anchor="middle">{d.n}</text>'
        )
    for z in ZONES:
        hx, hy = home_of(z.key)
        parts.append(
            f'<text x="{sx(hx):.1f}" y="{sy(hy) - 10:.1f}" font-size="13" font-weight="700" '
            f'fill="#111" stroke="#fff" stroke-width="3" paint-order="stroke" text-anchor="middle">{z.name} (z={z.z})</text>'
        )
    for it in ITEMS:
        col = {"perk": "#1d4ed8", "box": "#92400e", "pap": "#6d28d9", "power": "#ca8a04", "part": "#15803d"}[it.kind]
        parts.append(f'<circle cx="{sx(it.x):.1f}" cy="{sy(it.y):.1f}" r="4.5" fill="{col}" stroke="#fff" stroke-width="1"/>')
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def write_doc(narrow):
    zone_rows = "\n".join(
        f"| {z.name} | `{z.key}` | {z.z} | {len(SPAWNS[z.key])} | {', '.join(i.name for i in ITEMS if i.zone == z.key and i.kind == 'perk') or '—'} |"
        for z in ZONES
    )
    door_rows = "\n".join(
        f"| {d.n} | {ZONE_BY_KEY[d.a].name} ↔ {ZONE_BY_KEY[d.b].name} | {'Power' if d.cost == 0 else d.cost} | {max(d.x2 - d.x1, d.y2 - d.y1)} |"
        for d in DOORS
    )
    route_rows = "\n".join(
        f"| {r.key} | {r.name} | {route_length(r):.0f} | {narrow[r.key]} |"
        for r in ROUTES
    )
    doc = f"""# Castle Zvonov Layout (`zm_zvonov`)

Generated by `tools/layout.py`. Do not edit by hand — change `tools/layout.py` and rebuild.

- Scale: 1 unit = 1 inch (Black Ops III Radiant units)
- Outer perimeter: **24-segment oval stone curtain wall** (`RX = 1760..1824`, `RY = 1472..1536`, centered at `(0, 64)`)
- Courtyard centered at `X = 0` (`Toll Yard` + `Upper Ward` + `Bell Tower` spire `Z 760`)
- Outer battlements (`Wall Walk`): curved eastern oval arc (`269–352` wide) with waist-high stone parapets on both sides
- Walkable preview: `docs/castle-3d.html`
- Overhead plan: `docs/castle-map.svg`

## Areas (10, side by side, no stacked floors)

| Area | Script key | Floor Z | Spawns | Perk |
|---|---|---:|---:|---|
{zone_rows}

## Doors (13, all 192 wide)

| # | Connects | Cost | Width |
|---:|---|---:|---:|
{door_rows}

## Training Loops

| Key | Route | Length | Narrowest |
|---|---|---:|---:|
{route_rows}
"""
    DOC_FILE.write_text(doc, encoding="utf-8", newline="\n")


def main():
    problems, narrow = check()
    print(f"Castle Zvonov (oval stone): {len(ZONES)} zones, {len(DOORS)} doors, {len(STAIRS)} stairs, {len(FLOOR_SLABS)} floor slabs, {len(WALLS)} wall pieces")
    for r in ROUTES:
        print(f"  {r.key:>3} {r.name}: {route_length(r):.0f} units, narrowest {narrow[r.key]}")
    if problems:
        print("PROBLEMS:")
        for p in problems:
            print("  -", p)
        sys.exit(1)
    print("All checks passed.")

    SVG_FILE.parent.mkdir(parents=True, exist_ok=True)
    SVG_FILE.write_text(picture(), encoding="utf-8", newline="\n")
    print("Wrote", SVG_FILE.relative_to(ROOT))
    write_doc(narrow)
    print("Wrote", DOC_FILE.relative_to(ROOT))

    if "3d" in sys.argv or not WALK_FILE.exists():
        import scene
        WALK_FILE.write_text(scene.page(WALK_TEMPLATE.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
        print("Wrote", WALK_FILE.relative_to(ROOT))


if __name__ == "__main__":
    main()
