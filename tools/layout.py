"""Castle Zvonov (zm_zvonov) — v0.6 Grand 3-Story Central Castle + Inner & Outer Wall Villages.

Single source of truth for:
  - 24-segment expanded concentric double oval outer walls (4,576 x 4,000) & 360° Wall Walk (Z 208)
  - 3-story central stone castle keep (1,536 x 1,152, Floors Z 64 / 256 / 448) with 4 corner turrets,
    2 flanking South Barbican towers, interior grand staircases, and Bell Tower spire (Z 960)
  - 14 medieval buildings clinging around the INSIDE of OVAL_IN + 14 around the OUTSIDE of OVAL_OUT
  - Spawn INSIDE the central castle (Floor 1); buy doors to get outside to the Bailey & Power Switch
  - Zero free-standing walls: every divider connects flush from the Keep to OVAL_IN with stone archways
  - Automated 3D multi-layer walkability, door isolation, staircase rise, and loop-width checks

Run:
  py tools/layout.py        check everything and write docs/castle-map.svg + docs/LAYOUT.md
  py tools/layout.py 3d     also rebuild the walkable 3D browser castle (docs/castle-3d.html)
"""
from collections import deque
from math import atan2, cos, degrees, hypot, pi, sin
from pathlib import Path
from typing import NamedTuple
import sys

ROOT = Path(__file__).resolve().parent.parent
SVG_FILE = ROOT / "docs" / "castle-map.svg"
DOC_FILE = ROOT / "docs" / "LAYOUT.md"
WALK_FILE = ROOT / "docs" / "castle-3d.html"
WALK_TEMPLATE = Path(__file__).resolve().parent / "walk.html"

# Scale: 1 unit = 1 inch (Black Ops III Radiant units)
DOORWAY = 192
STEP_UP = 18
PINCH = 112
STEP = 16
GX, GY, GW, GH = -2560, -2240, 320, 296  # X=-2560..2560, Y=-2240..2496

# --- Concentric Double 24-Segment Oval Perimeter (Half-Step Rotated, Snapped Cardinals) -----

OVAL_CX, OVAL_CY = 0, 64
N_OVAL = 24
RX_IN, RY_IN = 2016, 1728
RX_MID_IN, RY_MID_IN = 2080, 1792
RX_MID_OUT, RY_MID_OUT = 2240, 1952
RX_OUT, RY_OUT = 2304, 2016


def _oval_ring(rx, ry, card_x, card_yn, card_ys):
    pts = []
    for k in range(N_OVAL):
        a = 2 * pi * (k + 0.5) / N_OVAL
        x = round(OVAL_CX + rx * cos(a))
        y = round(OVAL_CY + ry * sin(a))
        pts.append((x, y))
    # Snap cardinal pairs so N/E/S/W Wall Walk gatehouses meet exact vertical/horizontal faces
    pts[5] = (pts[5][0], card_yn)
    pts[6] = (pts[6][0], card_yn)
    pts[17] = (pts[17][0], card_ys)
    pts[18] = (pts[18][0], card_ys)
    pts[0] = (card_x, pts[0][1])
    pts[23] = (card_x, pts[23][1])
    pts[11] = (-card_x, pts[11][1])
    pts[12] = (-card_x, pts[12][1])
    return pts


OVAL_IN = _oval_ring(RX_IN, RY_IN, 2000, 1776, -1648)
OVAL_MID_IN = _oval_ring(RX_MID_IN, RY_MID_IN, 2064, 1840, -1712)
OVAL_MID_OUT = _oval_ring(RX_MID_OUT, RY_MID_OUT, 2224, 2000, -1872)
OVAL_OUT = _oval_ring(RX_OUT, RY_OUT, 2288, 2064, -1936)
OVAL_POLY = OVAL_MID_OUT  # outer walkable boundary (360° Wall Walk outer parapet)

# Central 3-story castle footprint (centered at (0, 64))
KEEP_X1, KEEP_X2 = -768, 768       # 1,536 wide
KEEP_Y1, KEEP_Y2 = -512, 640       # 1,152 deep
KEEP_W = 32                        # exterior stone keep wall thickness
KEEP_IX1, KEEP_IX2 = KEEP_X1 + KEEP_W, KEEP_X2 - KEEP_W  # -736..736 (1,472 clear)
KEEP_IY1, KEEP_IY2 = KEEP_Y1 + KEEP_W, KEEP_Y2 - KEEP_W  # -480..608 (1,088 clear)


# --- 2D Convex Polygon Helpers --------------------------------------------------------------

def rect_poly(x1, y1, x2, y2):
    return [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]


def poly_area(poly):
    s = 0.0
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        s += x1 * y2 - x2 * y1
    return 0.5 * s


def poly_bbox(poly):
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    return min(xs), min(ys), max(xs), max(ys)


def clip_poly_halfplane(poly, a, b, c):
    """Clip polygon to a*x + b*y + c >= 0 (Sutherland-Hodgman)."""
    if not poly:
        return []
    out = []
    n = len(poly)
    for i in range(n):
        p1 = poly[i]
        p2 = poly[(i + 1) % n]
        d1 = a * p1[0] + b * p1[1] + c
        d2 = a * p2[0] + b * p2[1] + c
        in1, in2 = d1 >= -1e-6, d2 >= -1e-6
        if in1 and in2:
            out.append(p2)
        elif in1 and not in2:
            t = d1 / (d1 - d2)
            out.append((round(p1[0] + t * (p2[0] - p1[0]), 2), round(p1[1] + t * (p2[1] - p1[1]), 2)))
        elif not in1 and in2:
            t = d1 / (d1 - d2)
            out.append((round(p1[0] + t * (p2[0] - p1[0]), 2), round(p1[1] + t * (p2[1] - p1[1]), 2)))
            out.append(p2)
    cleaned = []
    for p in out:
        if not cleaned or hypot(p[0] - cleaned[-1][0], p[1] - cleaned[-1][1]) > 0.25:
            cleaned.append(p)
    if len(cleaned) >= 2 and hypot(cleaned[0][0] - cleaned[-1][0], cleaned[0][1] - cleaned[-1][1]) <= 0.25:
        cleaned.pop()
    return cleaned if len(cleaned) >= 3 and abs(poly_area(cleaned)) > 4.0 else []


def clip_poly_by_convex(poly, clipper):
    out = list(poly)
    n = len(clipper)
    for i in range(n):
        x1, y1 = clipper[i]
        x2, y2 = clipper[(i + 1) % n]
        a = -(y2 - y1)
        b = x2 - x1
        c = -(a * x1 + b * y1)
        out = clip_poly_halfplane(out, a, b, c)
        if not out:
            return []
    return out


def clip_rect_to_oval(x1, y1, x2, y2, ring=OVAL_IN):
    return clip_poly_by_convex(rect_poly(x1, y1, x2, y2), ring)


def point_in_poly(x, y, poly):
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (x2 - x1) * (y - y1) - (y2 - y1) * (x - x1) < -1e-4:
            return False
    return True


# --- Data Types -----------------------------------------------------------------------------

class Zone(NamedTuple):
    key: str
    name: str
    z: int
    z_min: int
    z_max: int
    colour: str
    note: str


class FloorSlab(NamedTuple):
    name: str
    zone: str
    poly: list
    z: int
    z_bot: int = -32
    is_stair: bool = False


class PolyWall(NamedTuple):
    name: str
    poly: list
    z1: int
    z2: int
    kind: str = "wall"  # wall | parapet | rail | arch | keep | keep_parapet


class Door(NamedTuple):
    n: int
    a: str
    b: str
    x1: int
    y1: int
    x2: int
    y2: int
    z: int
    cost: int
    label: str


class Stair(NamedTuple):
    name: str
    zone: str
    x1: int
    y1: int
    x2: int
    y2: int
    z_from: int
    z_to: int
    steps: int
    dir: str  # N | S | E | W (direction climbing from z_from -> z_to)
    solid_base: bool = True  # False for open-underside interior castle stairs


class Box(NamedTuple):
    name: str
    zone: str
    x1: int
    y1: int
    x2: int
    y2: int
    z1: int
    z2: int
    kind: str


class CastleTurret(NamedTuple):
    name: str
    x: int
    y: int
    z1: int
    z2: int
    r: int
    roof_h: int
    kind: str = "corner"  # corner | gatehouse


class WallBuilding(NamedTuple):
    name: str
    seg: int          # oval segment index (0..23)
    offset: float     # tangent offset along segment (-0.25..0.25)
    width: int        # width along wall tangent
    depth: int        # projection depth off wall
    h_wall: int       # eave height above local ground Z
    roof_style: str   # lean | gable | hip
    roof_h: int       # roof ridge height above h_wall
    wall_mat: str     # stone | moss_stone | dark_stone | plaster | wood
    roof_mat: str     # slate | dark_slate | shingle
    chimney: bool
    glow: bool
    side: str         # "out" (around OVAL_OUT) | "in" (inside OVAL_IN)
    zone: str = "wall_zone"
    base_z: int = 0


class Item(NamedTuple):
    name: str
    kind: str  # perk | box | pap | power | part
    zone: str
    x: int
    y: int
    z: int
    yaw: int
    where: str


class Spot(NamedTuple):
    name: str
    zone: str
    x: int
    y: int
    z: int
    kind: str = "spawn"
    note: str = ""


class Route(NamedTuple):
    key: str
    name: str
    zone: str
    closed: bool
    z: int
    points: list


# --- 10 Zones (3 Stacked Central Castle Floors + 5 Bailey Yards + Crypt + 360° Wall Walk) ---

ZONES = [
    Zone("start_zone",   "Castle Hall (F1)",     64,    0, 248, "#e6d8be", "Spawn inside 3-story castle · Quick Revive · 4 exit gates + 2 grand stairs"),
    Zone("keep_f2_zone", "Royal Gallery (F2)",  256,  248, 440, "#d4c0b0", "2nd story of central castle · Juggernog · Banquet gallery & panoramic windows"),
    Zone("keep_f3_zone", "Belfry Crown (F3)",   448,  440, 768, "#c7ccd6", "3rd story castle battlements & 4 corner turrets · Deadshot · Bell Tower spire (Z 960)"),
    Zone("south_bailey", "South Gate Yard",      64,  -16, 512, "#dcd4c0", "Main courtyard outside Castle South Portcullis · Guardhouse & S Wall Walk gate"),
    Zone("east_bailey",  "East Stables Yard",    64,  -16, 512, "#cfc0a2", "Inner-wall Stables, Brewery & Armory village · Mule Kick · E Wall Walk gate"),
    Zone("west_bailey",  "West Herbary Yard",    64,  -16, 512, "#b5c79e", "Herb Garden, Stone Well & Apothecary cottages · Speed Cola · W Wall Walk gate"),
    Zone("forge_zone",   "SW Forge & Mill",      32,  -16, 512, "#c7b29e", "Outside SW Blacksmith Foundry & Waterwheel POWER SWITCH · Double Tap"),
    Zone("north_bailey", "North Cloister Yard",  64,  -16, 512, "#c6c0d4", "Abbey Cloister, Scriptorium & North Garden · N Wall Walk gate"),
    Zone("crypt_zone",   "NW Crypt Vault",        0,  -16, 512, "#979ca6", "Power-locked NW Crypt & Mausoleum · Pack-a-Punch"),
    Zone("wall_zone",    "360° Wall Walk",      208,  192, 512, "#bec4cc", "Full 360° elevated walkway between inner & outer oval walls · Stamin-Up"),
]
ZONE_BY_KEY = {z.key: z for z in ZONES}


# --- 18 Doors (16 Buyable + 2 Power-Locked Crypt Gates, all 192 wide) -----------------------

DOORS = [
    # 4 Castle Ground-Floor Exit Doors (buy your way OUTSIDE the castle!)
    Door(1,  "start_zone",   "south_bailey",   -96,  -512,    96,  -480,  64,  750, "South Castle Portcullis"),
    Door(2,  "start_zone",   "east_bailey",    736,   -32,   768,   160,  64,  750, "East Castle Postern"),
    Door(3,  "start_zone",   "west_bailey",   -768,   -32,  -736,   160,  64,  750, "West Castle Archway"),
    Door(4,  "start_zone",   "north_bailey",   -96,   608,    96,   640,  64, 1000, "North Cloister Gate"),

    # 4 Interior Castle Grand Staircase Doors (F1 -> F2 -> F3)
    Door(5,  "start_zone",   "keep_f2_zone",  -672,  -352,  -480,  -288,  64, 1000, "West Grand Stair (F1→F2)"),
    Door(6,  "start_zone",   "keep_f2_zone",   480,  -352,   672,  -288,  64, 1000, "East Grand Stair (F1→F2)"),
    Door(7,  "keep_f2_zone", "keep_f3_zone",  -672,   192,  -480,   256, 256, 1250, "NW Belfry Stair (F2→F3)"),
    Door(8,  "keep_f2_zone", "keep_f3_zone",   480,   192,   672,   256, 256, 1250, "NE Belfry Stair (F2→F3)"),

    # 6 Bailey Ring Archway Doors (connecting all exterior yards around the central castle)
    Door(9,  "south_bailey", "east_bailey",    768, -1120,   832,  -928,  64, 1000, "SE Bailey Arch"),
    Door(10, "south_bailey", "forge_zone",    -832, -1120,  -768,  -928,  64, 1000, "SW Forge Arch (to Power)"),
    Door(11, "west_bailey",  "forge_zone",   -1376,  -576, -1184,  -512,  64, 1000, "West Mill Arch (to Power)"),
    Door(12, "west_bailey",  "crypt_zone",   -1376,   640, -1184,   704,  64,    0, "West Crypt Power Gate"),
    Door(13, "north_bailey", "crypt_zone",    -832,  1024,  -768,  1216,  64,    0, "North Crypt Power Gate"),
    Door(14, "north_bailey", "east_bailey",    768,  1024,   832,  1216,  64, 1000, "NE Cloister Arch"),

    # 4 Cardinal Wall Walk Gatehouse Doors (N/E/S/W up to Z 208 360° Wall Walk)
    Door(15, "north_bailey", "wall_zone",      -96,  1776,    96,  1840, 208, 1000, "North Wall Walk Gate"),
    Door(16, "east_bailey",  "wall_zone",     2000,   -32,  2064,   160, 208, 1000, "East Wall Walk Gate"),
    Door(17, "south_bailey", "wall_zone",      -96, -1712,    96, -1648, 208, 1000, "South Wall Walk Gate"),
    Door(18, "west_bailey",  "wall_zone",    -2064,   -32, -2000,   160, 208, 1000, "West Wall Walk Gate"),
]
DOOR_BY_NUM = {d.n: d for d in DOORS}


# --- 12 Smooth Staircases (all step rise <= 16u) --------------------------------------------

STAIRS = [
    # 4 Interior Castle Grand Staircases (climb 192u over 288u run = 11 steps x 16u rise!)
    Stair("Castle F1→F2 West",  "keep_f2_zone", -672,  -288,  -480,     0,  64, 256, 11, "N", solid_base=False),
    Stair("Castle F1→F2 East",  "keep_f2_zone",  480,  -288,   672,     0,  64, 256, 11, "N", solid_base=False),
    Stair("Castle F2→F3 NW",    "keep_f3_zone", -672,   256,  -480,   544, 256, 448, 11, "N", solid_base=False),
    Stair("Castle F2→F3 NE",    "keep_f3_zone",  480,   256,   672,   544, 256, 448, 11, "N", solid_base=False),

    # 4 Bailey Elevation Steps (Forge Z 32, Crypt Z 0)
    Stair("Door 10 Forge steps", "forge_zone",  -864, -1120,  -832,  -928,  64,  32,  1, "W", solid_base=True),
    Stair("Door 11 Mill steps",  "forge_zone", -1376,  -608, -1184,  -576,  64,  32,  1, "S", solid_base=True),
    Stair("Door 12 Crypt steps", "crypt_zone", -1376,   704, -1184,   800,  64,   0,  3, "N", solid_base=True),
    Stair("Door 13 Crypt steps", "crypt_zone",  -928,  1024,  -832,  1216,  64,   0,  3, "W", solid_base=True),

    # 4 Cardinal Wall Walk Ascents (Z 64 -> Z 208 = 144u rise = 8 steps x 16u over 256u!)
    Stair("North Wall Walk stairs", "north_bailey",   -96,  1520,    96,  1776,  64, 208, 8, "N", solid_base=True),
    Stair("East Wall Walk stairs",  "east_bailey",   1744,   -32,  2000,   160,  64, 208, 8, "E", solid_base=True),
    Stair("South Wall Walk stairs", "south_bailey",   -96, -1648,    96, -1392,  64, 208, 8, "S", solid_base=True),
    Stair("West Wall Walk stairs",  "west_bailey",  -2000,   -32, -1744,   160,  64, 208, 8, "W", solid_base=True),
]


# --- 6 Central Castle Turrets (4 Corner Towers + 2 South Gatehouse Flanking Towers) ---------

CASTLE_TURRETS = [
    CastleTurret("Keep SW Corner Turret", -768, -512, -32, 656, 108, 168, "corner"),
    CastleTurret("Keep SE Corner Turret",  768, -512, -32, 656, 108, 168, "corner"),
    CastleTurret("Keep NW Corner Turret", -768,  640, -32, 656, 108, 168, "corner"),
    CastleTurret("Keep NE Corner Turret",  768,  640, -32, 656, 108, 168, "corner"),
    CastleTurret("South Barbican Tower W", -176, -512, -32, 544, 60, 128, "gatehouse"),
    CastleTurret("South Barbican Tower E",  176, -512, -32, 544, 60, 128, "gatehouse"),
]


# --- 14 Exterior + 14 Interior Medieval Wall-Hugging Buildings ------------------------------

OUTER_BUILDINGS = [
    WallBuilding("Cooper's Barrel Shed",    0,  0.04, 192, 132, 160, "lean",  58, "wood",       "shingle",    False, True,  "out"),
    WallBuilding("Lord's Granary",          2,  0.00, 232, 172, 224, "gable", 86, "plaster",    "slate",      False, True,  "out"),
    WallBuilding("North Barbican Watch",    5,  0.00, 260, 188, 240, "gable", 92, "stone",      "slate",      False, True,  "out"),
    WallBuilding("Pilgrim's Shrine",        6,  0.06, 152, 140, 184, "hip",   84, "stone",      "slate",      False, True,  "out"),
    WallBuilding("Gravedigger's Cottage",   8, -0.05, 196, 152, 176, "gable", 76, "plaster",    "shingle",    True,  True,  "out"),
    WallBuilding("Mortuary Ossuary",       10, -0.04, 210, 144, 188, "lean",  64, "dark_stone", "dark_slate", False, False, "out"),
    WallBuilding("Bell-Founder's Shed",    11,  0.00, 224, 160, 196, "lean",  68, "stone",      "slate",      True,  True,  "out"),
    WallBuilding("Alchemist's Hut",        12,  0.06, 184, 152, 208, "gable", 88, "plaster",    "slate",      True,  True,  "out"),
    WallBuilding("Tanner's Smokehouse",    14, -0.10, 180, 132, 168, "lean",  56, "wood",       "shingle",    True,  False, "out"),
    WallBuilding("Miller's Sluice House",  16,  0.05, 204, 148, 184, "lean",  64, "moss_stone", "slate",      False, True,  "out"),
    WallBuilding("King's Toll Barbican",   17,  0.00, 272, 196, 252, "gable", 98, "stone",      "slate",      False, True,  "out"),
    WallBuilding("Charcoal Burner's Shed", 18, -0.12, 168, 120, 148, "lean",  52, "wood",       "shingle",    True,  False, "out"),
    WallBuilding("Wheelwright's Workshop", 20,  0.10, 216, 156, 192, "gable", 78, "plaster",    "shingle",    True,  True,  "out"),
    WallBuilding("Guard's Dovecote Annex", 23,  0.00, 176, 160, 228, "hip",   96, "plaster",    "slate",      False, True,  "out"),
]

INNER_BUILDINGS = [
    # East Stables Yard (Z=64) — 6 inner-wall medieval buildings along East OVAL_IN
    WallBuilding("Master's Stables Barn",   0,  0.00, 224, 152, 192, "gable", 80, "wood",       "shingle",    False, True,  "in", "east_bailey",  64),
    WallBuilding("Hayloft & Tack Shed",     1,  0.00, 212, 144, 176, "lean",  56, "wood",       "shingle",    False, False, "in", "east_bailey",  64),
    WallBuilding("East Armory & Fletcher",  2,  0.00, 228, 148, 208, "gable", 84, "stone",      "slate",      True,  True,  "in", "east_bailey",  64),
    WallBuilding("Farrier's Shoeing Shed", 20,  0.00, 204, 136, 168, "lean",  54, "wood",       "shingle",    True,  True,  "in", "east_bailey",  64),
    WallBuilding("Brewmaster's Tavern",    21,  0.00, 228, 148, 208, "gable", 84, "plaster",    "slate",      True,  True,  "in", "east_bailey",  64),
    WallBuilding("Coach & Carriage House", 22,  0.00, 216, 144, 184, "lean",  62, "plaster",    "shingle",    False, True,  "in", "east_bailey",  64),

    # North Cloister Yard (Z=64) — 2 abbey buildings flanking North Gate
    WallBuilding("Abbey Cloister Chapel",   4,  0.14, 216, 148, 224, "gable", 88, "stone",      "slate",      False, True,  "in", "north_bailey", 64),
    WallBuilding("Monks' Scriptorium",      6, -0.14, 212, 144, 200, "gable", 78, "plaster",    "slate",      True,  True,  "in", "north_bailey", 64),

    # NW Crypt Vault (Z=0) — 2 dark granite crypt shrines hugging NW OVAL_IN
    WallBuilding("Crypt Reliquary Shrine",  8,  0.00, 220, 148, 204, "gable", 80, "dark_stone", "dark_slate", False, False, "in", "crypt_zone",    0),
    WallBuilding("Bell-Keeper's Mausoleum", 9, -0.04, 208, 140, 188, "lean",  62, "dark_stone", "dark_slate", False, False, "in", "crypt_zone",    0),

    # SW Forge & Waterwheel (Z=32, POWER ZONE) — 3 smithy & mill buildings
    WallBuilding("Royal Blacksmith Foundry", 13, 0.00, 232, 156, 212, "gable", 84, "stone",     "slate",      True,  True,  "in", "forge_zone",   32),
    WallBuilding("Waterwheel Millhouse",    14,  0.00, 224, 148, 196, "lean",  64, "moss_stone", "slate",      False, True,  "in", "forge_zone",   32),
    WallBuilding("Smelter & Coal Shed",     15, -0.08, 192, 132, 160, "lean",  52, "wood",       "shingle",    True,  False, "in", "forge_zone",   32),

    # South Gate Yard (Z=64) — Garrison Guardhouse east of South Gate
    WallBuilding("Garrison Guardhouse",     18, -0.14, 212, 144, 208, "gable", 84, "stone",      "slate",      True,  True,  "in", "south_bailey", 64),
]

ALL_WALL_BUILDINGS = OUTER_BUILDINGS + INNER_BUILDINGS


def building_geom(b):
    """Return CCW base polygon, corners bl/br/fr/fl, mid, tangent t, projection normal n, and yaw."""
    ring = OVAL_OUT if b.side == "out" else OVAL_IN
    k = b.seg % N_OVAL
    a = ring[k]
    c = ring[(k + 1) % N_OVAL]
    dx, dy = c[0] - a[0], c[1] - a[1]
    seg_len = hypot(dx, dy)
    tx, ty = dx / seg_len, dy / seg_len
    # CCW polygon -> outward normal is (ty, -tx); inward normal is (-ty, tx)
    if b.side == "out":
        nx, ny = ty, -tx
        d0, d1 = -4.0, float(b.depth)
    else:
        nx, ny = -ty, tx
        # Start 2u inside OVAL_IN so inner building brushes never overlap OVAL_IN in BO3 SAT checks
        d0, d1 = 2.0, float(b.depth)
    cx = (a[0] + c[0]) * 0.5 + tx * (b.offset * seg_len)
    cy = (a[1] + c[1]) * 0.5 + ty * (b.offset * seg_len)
    hw = b.width * 0.5
    bl = (round(cx - tx * hw + nx * d0, 1), round(cy - ty * hw + ny * d0, 1))
    br = (round(cx + tx * hw + nx * d0, 1), round(cy + ty * hw + ny * d0, 1))
    fr = (round(cx + tx * hw + nx * d1, 1), round(cy + ty * hw + ny * d1, 1))
    fl = (round(cx - tx * hw + nx * d1, 1), round(cy - ty * hw + ny * d1, 1))
    poly = [bl, br, fr, fl]
    if poly_area(poly) < 0:
        poly.reverse()
    mid = (round(cx + nx * ((d0 + d1) * 0.5), 1), round(cy + ny * ((d0 + d1) * 0.5), 1))
    yaw = round(degrees(atan2(ny, nx)), 1)
    return {"poly": poly, "bl": bl, "br": br, "fr": fr, "fl": fl, "mid": mid, "t": (tx, ty), "n": (nx, ny), "yaw": yaw}


# Back-compat alias for older callers
outer_building_geom = building_geom


# --- Floor Slabs (3 Stacked Central Castle Floors + 6 Bailey Quadrants + 360° Wall Walk) ----

def _build_floors():
    slabs = []
    zpolys = {z.key: [] for z in ZONES}

    def add_rect(name, zkey, x1, y1, x2, y2, z, z_bot=-32, clip_ring=None):
        p = clip_rect_to_oval(x1, y1, x2, y2, clip_ring) if clip_ring else rect_poly(x1, y1, x2, y2)
        if p:
            slabs.append(FloorSlab(name, zkey, p, z, z_bot))
            zpolys[zkey].append(p)

    # 1. Central 3-Story Castle — Floor 1 (start_zone, Z=64, solid foundation -32..64)
    # Cut out the two F1->F2 solid stone staircase footprints (-672..-480 & 480..672, Y=-288..0)
    add_rect("Castle F1 South Strip",  "start_zone", KEEP_X1, KEEP_Y1, KEEP_X2,   -288, 64, -32)
    add_rect("Castle F1 North Wing",   "start_zone", KEEP_X1,       0, KEEP_X2, KEEP_Y2, 64, -32)
    add_rect("Castle F1 Mid-West Rim", "start_zone", KEEP_X1,    -288,    -672,      0, 64, -32)
    add_rect("Castle F1 Center Hall",  "start_zone",    -480,    -288,     480,      0, 64, -32)
    add_rect("Castle F1 Mid-East Rim", "start_zone",     672,    -288, KEEP_X2,      0, 64, -32)

    # 2. Central 3-Story Castle — Floor 2 (keep_f2_zone, Z=256, slab 240..256)
    # Cut out F1->F2 stairwells (-288..0) AND F2->F3 solid stair bases (256..544)
    add_rect("Castle F2 South Strip",  "keep_f2_zone", KEEP_IX1, KEEP_IY1, KEEP_IX2,     -288, 256, 240)
    add_rect("Castle F2 Mid-West Rim", "keep_f2_zone", KEEP_IX1,     -288,     -672,        0, 256, 240)
    add_rect("Castle F2 Center S",     "keep_f2_zone",     -480,     -288,      480,        0, 256, 240)
    add_rect("Castle F2 Mid-East Rim", "keep_f2_zone",      672,     -288, KEEP_IX2,        0, 256, 240)
    add_rect("Castle F2 Mid Band",     "keep_f2_zone", KEEP_IX1,        0, KEEP_IX2,      256, 256, 240)
    add_rect("Castle F2 N-West Rim",   "keep_f2_zone", KEEP_IX1,      256,     -672,      544, 256, 240)
    add_rect("Castle F2 Center N",     "keep_f2_zone",     -480,      256,      480,      544, 256, 240)
    add_rect("Castle F2 N-East Rim",   "keep_f2_zone",      672,      256, KEEP_IX2,      544, 256, 240)
    add_rect("Castle F2 North Strip",  "keep_f2_zone", KEEP_IX1,      544, KEEP_IX2, KEEP_IY2, 256, 240)

    # 3. Central 3-Story Castle — Floor 3 (keep_f3_zone, Z=448, slab 432..448)
    # Cut out the 2 F2->F3 stairwells: NW (-672..-480, 256..544) & NE (480..672, 256..544)
    add_rect("Castle F3 South Deck",   "keep_f3_zone", KEEP_IX1, KEEP_IY1, KEEP_IX2,  256, 448, 432)
    add_rect("Castle F3 North Rim",    "keep_f3_zone", KEEP_IX1,      544, KEEP_IX2, KEEP_IY2, 448, 432)
    add_rect("Castle F3 Mid-West Rim", "keep_f3_zone", KEEP_IX1,      256,     -672,  544, 448, 432)
    add_rect("Castle F3 Center Deck",  "keep_f3_zone",     -480,      256,      480,  544, 448, 432)
    add_rect("Castle F3 Mid-East Rim", "keep_f3_zone",      672,      256, KEEP_IX2,  544, 448, 432)

    # 4. Exterior Bailey Yards (clipped tightly to OVAL_IN, separated by radial divider walls)
    # South Gate Yard (X=-768..768, Y=-1700..-512, Z=64)
    add_rect("South Gate Yard", "south_bailey", -768, -1700, 768, -512, 64, -32, OVAL_IN)

    # East Stables Yard (X=832..2048, Y=-1700..1850, Z=64) + SE/NE flush margins to Keep wall X=768
    add_rect("East Stables Yard Main", "east_bailey", 832, -1700, 2048, 1850, 64, -32, OVAL_IN)
    add_rect("East Stables Keep Apron", "east_bailey", 768, -512, 832, 640, 64, -32, OVAL_IN)

    # North Cloister Yard (X=-768..768, Y=640..1850, Z=64)
    add_rect("North Cloister Yard", "north_bailey", -768, 640, 768, 1850, 64, -32, OVAL_IN)

    # West Herbary Yard (X=-2048..-768, Y=-512..640, Z=64)
    add_rect("West Herbary Yard", "west_bailey", -2048, -512, -768, 640, 64, -32, OVAL_IN)

    # SW Forge & Waterwheel Mill (X=-2048..-832, Y=-1700..-576, Z=32 — POWER ZONE!)
    add_rect("SW Forge & Mill", "forge_zone", -2048, -1700, -832, -576, 32, -32, OVAL_IN)

    # NW Crypt Vault (X=-2048..-832, Y=704..1850, Z=0 — POWER-LOCKED PACK-A-PUNCH!)
    add_rect("NW Crypt Vault", "crypt_zone", -2048, 704, -832, 1850, 0, -32, OVAL_IN)

    # 5. Doorway threshold floor pads (non-overlapping with zone slabs, keeping ground sealed under doors)
    for d in DOORS:
        if d.n in (1, 2, 3, 4, 5, 6, 7, 8):
            continue  # inside/on Castle slabs already!
        z_bot = -32
        slabs.append(FloorSlab(f"Door {d.n} threshold", d.a, rect_poly(d.x1, d.y1, d.x2, d.y2), d.z, z_bot))

    # 6. Full 360° Elevated Wall Walk Annulus (24 convex trapezoids at Z=208 between OVAL_MID_IN & OVAL_MID_OUT)
    for k in range(N_OVAL):
        k2 = (k + 1) % N_OVAL
        poly = [OVAL_MID_IN[k], OVAL_MID_OUT[k], OVAL_MID_OUT[k2], OVAL_MID_IN[k2]]
        if poly_area(poly) < 0:
            poly.reverse()
        slabs.append(FloorSlab(f"Wall Walk {k}", "wall_zone", poly, 208, -32))
        zpolys["wall_zone"].append(poly)

    # 7. Subdivided stair steps for layout grid checks
    for st in STAIRS:
        for k in range(st.steps):
            zt = round(st.z_from + (st.z_to - st.z_from) * ((k + 1) / (st.steps + 1)))
            zb = -32 if st.solid_base else zt - 24
            if st.dir == "N":
                d = (st.y2 - st.y1) / st.steps
                poly = rect_poly(st.x1, round(st.y1 + k * d, 1), st.x2, round(st.y1 + (k + 1) * d, 1))
            elif st.dir == "S":
                d = (st.y2 - st.y1) / st.steps
                poly = rect_poly(st.x1, round(st.y2 - (k + 1) * d, 1), st.x2, round(st.y2 - k * d, 1))
            elif st.dir == "E":
                d = (st.x2 - st.x1) / st.steps
                poly = rect_poly(round(st.x1 + k * d, 1), st.y1, round(st.x1 + (k + 1) * d, 1), st.y2)
            else:
                d = (st.x2 - st.x1) / st.steps
                poly = rect_poly(round(st.x2 - (k + 1) * d, 1), st.y1, round(st.x2 - k * d, 1), st.y2)
            slabs.append(FloorSlab(f"{st.name} s{k}", st.zone, poly, zt, zb, is_stair=True))

    return slabs, zpolys


FLOOR_SLABS, ZONE_POLYS = _build_floors()


# --- Walls (Double Concentric Oval + 3-Story Central Castle + Radial Dividers + Archways) ---

def _clipped_wall(name, x1, y1, z1, x2, y2, z2, kind="wall", ring=OVAL_IN):
    p = clip_rect_to_oval(x1, y1, x2, y2, ring) if ring else rect_poly(x1, y1, x2, y2)
    return [PolyWall(name, p, z1, z2, kind)] if p else []


def _split_wall_v(name, x1, x2, y1, y2, z1, z2, doors, kind="wall", ring=OVAL_IN):
    gaps = sorted((d.y1, d.y2) for d in doors if d.x1 == x1 and d.x2 == x2 and d.y1 >= y1 and d.y2 <= y2)
    out, cur = [], y1
    for gy1, gy2 in gaps:
        if gy1 > cur:
            out += _clipped_wall(name, x1, cur, z1, x2, gy1, z2, kind, ring)
        cur = max(cur, gy2)
    if y2 > cur:
        out += _clipped_wall(name, x1, cur, z1, x2, y2, z2, kind, ring)
    return out


def _split_wall_h(name, x1, x2, y1, y2, z1, z2, doors, kind="wall", ring=OVAL_IN):
    gaps = sorted((d.x1, d.x2) for d in doors if d.y1 == y1 and d.y2 == y2 and d.x1 >= x1 and d.x2 <= x2)
    out, cur = [], x1
    for gx1, gx2 in gaps:
        if gx1 > cur:
            out += _clipped_wall(name, cur, y1, z1, gx1, y2, z2, kind, ring)
        cur = max(cur, gx2)
    if x2 > cur:
        out += _clipped_wall(name, cur, y1, z1, x2, y2, z2, kind, ring)
    return out


def _build_walls():
    w = []

    # 1a. Outer exterior curtain wall (24 segments, OVAL_MID_OUT -> OVAL_OUT, Z=-32..256)
    for k in range(N_OVAL):
        k2 = (k + 1) % N_OVAL
        poly = [OVAL_MID_OUT[k], OVAL_OUT[k], OVAL_OUT[k2], OVAL_MID_OUT[k2]]
        if poly_area(poly) < 0:
            poly.reverse()
        w.append(PolyWall(f"Outer parapet {k}", poly, -32, 256, "parapet"))

    # 1b. Tall inner curtain wall (24 segments, split cleanly at all 4 cardinal gates N/E/S/W)
    for k in range(N_OVAL):
        k2 = (k + 1) % N_OVAL
        if k == 5:
            for nm, p in (
                ("Inner parapet N-E", [OVAL_IN[5], OVAL_MID_IN[5], (96, 1840), (96, 1776)]),
                ("Inner parapet N-W", [(-96, 1776), (-96, 1840), OVAL_MID_IN[6], OVAL_IN[6]]),
            ):
                if poly_area(p) < 0:
                    p.reverse()
                w.append(PolyWall(nm, p, -32, 256, "parapet"))
        elif k == 23:
            for nm, p in (
                ("Inner parapet E-S", [OVAL_IN[23], OVAL_MID_IN[23], (2064, -32), (2000, -32)]),
                ("Inner parapet E-N", [(2000, 160), (2064, 160), OVAL_MID_IN[0], OVAL_IN[0]]),
            ):
                if poly_area(p) < 0:
                    p.reverse()
                w.append(PolyWall(nm, p, -32, 256, "parapet"))
        elif k == 17:
            for nm, p in (
                ("Inner parapet S-W", [OVAL_IN[17], OVAL_MID_IN[17], (-96, -1712), (-96, -1648)]),
                ("Inner parapet S-E", [(96, -1648), (96, -1712), OVAL_MID_IN[18], OVAL_IN[18]]),
            ):
                if poly_area(p) < 0:
                    p.reverse()
                w.append(PolyWall(nm, p, -32, 256, "parapet"))
        elif k == 11:
            for nm, p in (
                ("Inner parapet W-N", [OVAL_IN[11], OVAL_MID_IN[11], (-2064, 160), (-2000, 160)]),
                ("Inner parapet W-S", [(-2000, -32), (-2064, -32), OVAL_MID_IN[12], OVAL_IN[12]]),
            ):
                if poly_area(p) < 0:
                    p.reverse()
                w.append(PolyWall(nm, p, -32, 256, "parapet"))
        else:
            poly = [OVAL_IN[k], OVAL_MID_IN[k], OVAL_MID_IN[k2], OVAL_IN[k2]]
            if poly_area(poly) < 0:
                poly.reverse()
            w.append(PolyWall(f"Inner parapet {k}", poly, -32, 256, "parapet"))

    # 2. Central 3-Story Castle Exterior Stone Walls (Z=64..504, zero overlap with F1 slab -32..64!)
    # Floor 1 walls (Z=64..240, split cleanly at Doors 1, 2, 3, 4)
    w += _split_wall_h("Keep South Wall F1", KEEP_X1, KEEP_X2, KEEP_Y1, KEEP_IY1, 64, 240, DOORS, "keep", None)
    w += _split_wall_h("Keep North Wall F1", KEEP_X1, KEEP_X2, KEEP_IY2, KEEP_Y2, 64, 240, DOORS, "keep", None)
    w += _split_wall_v("Keep West Wall F1",  KEEP_X1, KEEP_IX1, KEEP_IY1, KEEP_IY2, 64, 240, DOORS, "keep", None)
    w += _split_wall_v("Keep East Wall F1",  KEEP_IX2, KEEP_X2, KEEP_IY1, KEEP_IY2, 64, 240, DOORS, "keep", None)

    # Overhead stone archways over the 4 Castle exit doors (Z=240..256 flush with F2 slab!)
    # Continuous Castle Upper Walls F2 (Z=240..448) + Floor 3 Battlement Parapet (Z=448..496)
    # Build F2 walls with panoramic gothic gallery windows (sill 240..300, open 300..396, lintel 396..448)!
    def keep_wall_f2_h(label, x1, x2, y1, y2, win_spans):
        w.append(PolyWall(f"{label} sill", rect_poly(x1, y1, x2, y2), 240, 300, "keep"))
        w.append(PolyWall(f"{label} header", rect_poly(x1, y1, x2, y2), 396, 448, "keep"))
        cur = x1
        for wx1, wx2 in win_spans:
            if wx1 > cur:
                w.append(PolyWall(f"{label} pier", rect_poly(cur, y1, wx1, y2), 300, 396, "keep"))
            cur = wx2
        if x2 > cur:
            w.append(PolyWall(f"{label} pier", rect_poly(cur, y1, x2, y2), 300, 396, "keep"))
        w.append(PolyWall(f"{label} parapet", rect_poly(x1, y1, x2, y2), 448, 496, "keep_parapet"))

    def keep_wall_f2_v(label, x1, x2, y1, y2, win_spans):
        w.append(PolyWall(f"{label} sill", rect_poly(x1, y1, x2, y2), 240, 300, "keep"))
        w.append(PolyWall(f"{label} header", rect_poly(x1, y1, x2, y2), 396, 448, "keep"))
        cur = y1
        for wy1, wy2 in win_spans:
            if wy1 > cur:
                w.append(PolyWall(f"{label} pier", rect_poly(x1, cur, x2, wy1), 300, 396, "keep"))
            cur = wy2
        if y2 > cur:
            w.append(PolyWall(f"{label} pier", rect_poly(x1, cur, x2, y2), 300, 396, "keep"))
        w.append(PolyWall(f"{label} parapet", rect_poly(x1, y1, x2, y2), 448, 496, "keep_parapet"))

    keep_wall_f2_h("Keep South F2", KEEP_X1, KEEP_X2, KEEP_Y1, KEEP_IY1, [(-544, -352), (-96, 96), (352, 544)])
    keep_wall_f2_h("Keep North F2", KEEP_X1, KEEP_X2, KEEP_IY2, KEEP_Y2, [(-544, -352), (-96, 96), (352, 544)])
    keep_wall_f2_v("Keep West F2",  KEEP_X1, KEEP_IX1, KEEP_IY1, KEEP_IY2, [(-288, -96), (224, 416)])
    keep_wall_f2_v("Keep East F2",  KEEP_IX2, KEEP_X2, KEEP_IY1, KEEP_IY2, [(-288, -96), (224, 416)])

    # 3. Interior Castle Stairwell Balustrades & Safety Enclosure Walls (prevent jumping past Doors 5-8!)
    # F1->F2 stair enclosures on F1 (Z=64..240) + F2 waist-high balustrades (Z=256..304)
    for tag, sx1, sx2 in (("W", -672, -480), ("E", 480, 672)):
        # Side & back enclosure walls on F1 flanking the staircase & door jambs
        w.append(PolyWall(f"Stair F1->F2 {tag} wall L", rect_poly(sx1 - 16, -352, sx1, 16), 64, 240, "keep"))
        w.append(PolyWall(f"Stair F1->F2 {tag} wall R", rect_poly(sx2, -352, sx2 + 16, 16), 64, 240, "keep"))
        w.append(PolyWall(f"Stair F1->F2 {tag} back N", rect_poly(sx1, 0, sx2, 16), 64, 240, "keep"))
        # F2 balustrades around the stairwell cutout (W, E, S sides; open on North at Y=0!)
        w.append(PolyWall(f"Stair F2 rail {tag} L", rect_poly(sx1 - 16, -304, sx1, 0), 256, 304, "rail"))
        w.append(PolyWall(f"Stair F2 rail {tag} R", rect_poly(sx2, -304, sx2 + 16, 0), 256, 304, "rail"))
        w.append(PolyWall(f"Stair F2 rail {tag} S", rect_poly(sx1, -304, sx2, -288), 256, 304, "rail"))

    # F2->F3 stair enclosures on F2 (Z=256..432) + F3 waist-high balustrades (Z=448..496)
    for tag, sx1, sx2 in (("NW", -672, -480), ("NE", 480, 672)):
        w.append(PolyWall(f"Stair F2->F3 {tag} wall L", rect_poly(sx1 - 16, 192, sx1, 560), 256, 432, "keep"))
        w.append(PolyWall(f"Stair F2->F3 {tag} wall R", rect_poly(sx2, 192, sx2 + 16, 560), 256, 432, "keep"))
        w.append(PolyWall(f"Stair F2->F3 {tag} back N", rect_poly(sx1, 544, sx2, 560), 256, 432, "keep"))
        w.append(PolyWall(f"Stair F3 rail {tag} L", rect_poly(sx1 - 16, 240, sx1, 544), 448, 496, "rail"))
        w.append(PolyWall(f"Stair F3 rail {tag} R", rect_poly(sx2, 240, sx2 + 16, 544), 448, 496, "rail"))
        w.append(PolyWall(f"Stair F3 rail {tag} S", rect_poly(sx1, 240, sx2, 256), 448, 496, "rail"))

    # 4. 6 Radial Bailey Quadrant Divider Walls (flush from Central Castle corners -> OVAL_IN, 0 free-standing!)
    w += _split_wall_v("Divider SE (South↔East)",  768,  832, -1700,  -512, -32, 320, DOORS, "wall")
    w += _split_wall_v("Divider SW (South↔Forge)", -832, -768, -1700,  -512, -32, 320, DOORS, "wall")
    w += _split_wall_h("Divider W (West↔Forge)",  -2048, -832,  -576,  -512, -32, 320, DOORS, "wall")
    w += _split_wall_h("Divider NW (West↔Crypt)", -2048, -832,   640,   704, -32, 304, DOORS, "wall")
    w += _split_wall_v("Divider N-W (North↔Crypt)", -832, -768,  640,  1850, -32, 304, DOORS, "wall")
    w += _split_wall_v("Divider NE (North↔East)",  768,  832,   640,  1850, -32, 320, DOORS, "wall")

    # 5. Wall Walk Staircase Side Retaining Rails (flush to courtyard Z=64, anchored into gatehouse piers)
    w += [
        PolyWall("N Wall Walk rail W", rect_poly(-112, 1520, -96, 1776), 64, 256, "rail"),
        PolyWall("N Wall Walk rail E", rect_poly(96, 1520, 112, 1776), 64, 256, "rail"),
        PolyWall("E Wall Walk rail S", rect_poly(1744, -48, 2000, -32), 64, 256, "rail"),
        PolyWall("E Wall Walk rail N", rect_poly(1744, 160, 2000, 176), 64, 256, "rail"),
        PolyWall("S Wall Walk rail W", rect_poly(-112, -1648, -96, -1392), 64, 256, "rail"),
        PolyWall("S Wall Walk rail E", rect_poly(96, -1648, 112, -1392), 64, 256, "rail"),
        PolyWall("W Wall Walk rail S", rect_poly(-2000, -48, -1744, -32), 64, 256, "rail"),
        PolyWall("W Wall Walk rail N", rect_poly(-2000, 160, -1744, 176), 64, 256, "rail"),
    ]
    return w


WALLS = _build_walls()


# --- Playable Landmarks, Castle Columns, Bell Tower Core & Courtyard Props ------------------

STRUCTURES = [
    # Central Bell Tower Structural Core (rises cleanly through F1, F2, F3 -> Spire at Z=960!)
    Box("Bell Tower Core F1",  "start_zone",   -112,  -48,  112,  176,  64, 240, "bell_core"),
    Box("Bell Tower Core F2",  "keep_f2_zone", -112,  -48,  112,  176, 256, 432, "bell_core"),
    Box("Bell Tower Spire",    "keep_f3_zone", -112,  -48,  112,  176, 448, 960, "bell_tower"),

    # Floor 1 Vaulted Nave Pillars (anchored floor 64 -> ceiling 240, creating wide interior loops!)
    Box("Keep Pillar SW F1",   "start_zone",   -320, -256, -256, -192,  64, 240, "pillar"),
    Box("Keep Pillar SE F1",   "start_zone",    256, -256,  320, -192,  64, 240, "pillar"),
    Box("Keep Pillar NW F1",   "start_zone",   -320,  320, -256,  384,  64, 240, "pillar"),
    Box("Keep Pillar NE F1",   "start_zone",    256,  320,  320,  384,  64, 240, "pillar"),

    # Floor 2 Royal Gallery Pillars & Grand Banquet Table
    Box("Keep Pillar SW F2",   "keep_f2_zone", -320, -256, -256, -192, 256, 432, "pillar"),
    Box("Keep Pillar SE F2",   "keep_f2_zone",  256, -256,  320, -192, 256, 432, "pillar"),
    Box("Keep Pillar NW F2",   "keep_f2_zone", -320,  320, -256,  384, 256, 432, "pillar"),
    Box("Keep Pillar NE F2",   "keep_f2_zone",  256,  320,  320,  384, 256, 432, "pillar"),
    Box("Royal Banquet Table", "keep_f2_zone", -192,  352,  192,  432, 256, 296, "table"),

    # Floor 3 Belfry Pavilion Corner Piers (supporting pitched slate belfry roof over F3 center)
    Box("Belfry Pier SW",      "keep_f3_zone", -320, -224, -272, -176, 448, 624, "pillar"),
    Box("Belfry Pier SE",      "keep_f3_zone",  272, -224,  320, -176, 448, 624, "pillar"),
    Box("Belfry Pier NW",      "keep_f3_zone", -320,  304, -272,  352, 448, 624, "pillar"),
    Box("Belfry Pier NE",      "keep_f3_zone",  272,  304,  320,  352, 448, 624, "pillar"),

    # Exterior Courtyard Centerpiece Landmarks (each creating a classic Zombies training loop!)
    Box("Toll Cart",           "south_bailey",  -80, -1040,   80,  -848,  64, 136, "cart"),
    Box("Hay Wagon",           "east_bailey",  1216,   -80, 1376,   144,  64, 128, "wagon"),
    Box("Stone Well",          "west_bailey", -1376,   -32, -1216,  128,  64, 160, "well"),
    Box("Smithy Hearth & Bell","forge_zone",  -1248,  -960, -1088,  -816,  32, 160, "smithy"),
    Box("Abbey Stone Cross",   "north_bailey",  -80,  1040,   80,  1200,  64, 208, "gravestone"),
    Box("Crypt Sarcophagus",   "crypt_zone",  -1216,   944, -1056,  1088,   0,  96, "tomb"),
]

# Indoor lighting volumes for walk.html (Castle Floor 1 & Floor 2 + Belfry Pavilion)
INDOORS = [
    (KEEP_IX1, KEEP_IY1, KEEP_IX2, KEEP_IY2,  64, 240),  # Castle Floor 1
    (KEEP_IX1, KEEP_IY1, KEEP_IX2, KEEP_IY2, 256, 432),  # Castle Floor 2
    (-320, -224, 320, 352, 448, 624),                    # Castle Floor 3 Belfry Pavilion
]


# --- Player Start (INSIDE THE CASTLE!), Perks, Mystery Box, Power & Spawns ------------------

STARTS = [
    Spot("spawn_1", "start_zone", 0, -352, 64, "player", "Inside Castle Hall (Floor 1) facing north"),
]

ITEMS = [
    # 7 Perks (Quick Revive in Castle F1, Juggernog F2, Deadshot F3, 4 outside!)
    Item("Quick Revive",     "perk",  "start_zone",   -688,  -400,  64,   0, "Castle Hall F1 southwest alcove"),
    Item("Juggernog",        "perk",  "keep_f2_zone",  688,    64, 256, 180, "Royal Gallery F2 east wall"),
    Item("Deadshot",         "perk",  "keep_f3_zone",    0,  -416, 448,  90, "Belfry Crown F3 south battlement"),
    Item("Mule Kick",        "perk",  "east_bailey",  1504,  -576,  64, 180, "East Stables Yard by Brewmaster's Tavern"),
    Item("Speed Cola",       "perk",  "west_bailey", -1536,   384,  64,   0, "West Herbary Yard north garden"),
    Item("Double Tap",       "perk",  "forge_zone",  -1152, -1152,  32,  90, "SW Forge beside Waterwheel Millhouse"),
    Item("Stamin-Up",        "perk",  "wall_zone",    2144,   224, 208, 180, "East 360° Wall Walk outer battlement"),

    # 5 Mystery Box Spots (2 inside the 3-story castle, 3 outside in the bailey!)
    Item("chest_f2",         "box",   "keep_f2_zone",    0,   544, 256, 270, "Castle Royal Gallery F2 north nave"),
    Item("chest_f3",         "box",   "keep_f3_zone",  656,    64, 448, 180, "Castle Belfry Crown F3 east overlook"),
    Item("chest_east",       "box",   "east_bailey",   864,  -448,  64,   0, "East Stables Yard beside Castle wall"),
    Item("chest_west",       "box",   "west_bailey",  -864,   320,  64, 180, "West Herbary Yard beside Castle wall"),
    Item("chest_north",      "box",   "north_bailey",  448,  1120,  64, 270, "North Cloister Yard abbey lawn"),

    # Key Objectives (POWER SWITCH OUTSIDE IN SW FORGE — 2 doors out from Castle spawn!)
    Item("Pack-a-Punch",     "pap",   "crypt_zone",  -1424,   992,   0,   0, "NW Crypt Vault reliquary furnace"),
    Item("Waterwheel Power", "power", "forge_zone",  -1440,  -912,  32,   0, "Outside SW Forge beside Royal Blacksmith Foundry"),

    # 3 Waterwheel Quest Parts
    Item("Sluice Crank",     "part",  "west_bailey", -1152,  -352,  64,  90, "West Herbary Yard stone bench"),
    Item("Drive Belt",       "part",  "east_bailey",  1472,   576,  64, 180, "East Stables Yard barn rack"),
    Item("Pot of Tallow",    "part",  "north_bailey", -448,  1280,  64, 270, "North Cloister Yard scriptorium bench"),
]

# 46 Zombie Spawns (inside all 3 castle floors + every outer bailey yard + 8 around 360° Wall Walk)
_WALL_SPAWNS = [
    Spot(
        f"W{idx + 1}",
        "wall_zone",
        round(OVAL_CX + 2144 * cos(2 * pi * (seg + 0.5) / N_OVAL)),
        round(OVAL_CY + 1856 * sin(2 * pi * (seg + 0.5) / N_OVAL)),
        208,
    )
    for idx, seg in enumerate([1, 4, 7, 10, 13, 16, 19, 22])
]

SPAWNS = {
    "start_zone": [
        Spot("S1",  "start_zone",   -448,   480,  64),
        Spot("S2",  "start_zone",    448,   480,  64),
        Spot("S3",  "start_zone",   -352,  -384,  64),
        Spot("S4",  "start_zone",    352,  -384,  64),
    ],
    "keep_f2_zone": [
        Spot("F2_1", "keep_f2_zone", -384,  -384, 256),
        Spot("F2_2", "keep_f2_zone",  384,  -384, 256),
        Spot("F2_3", "keep_f2_zone", -384,   480, 256),
        Spot("F2_4", "keep_f2_zone",  384,   480, 256),
    ],
    "keep_f3_zone": [
        Spot("F3_1", "keep_f3_zone", -512,  -352, 448),
        Spot("F3_2", "keep_f3_zone",  512,  -352, 448),
        Spot("F3_3", "keep_f3_zone", -384,   480, 448),
        Spot("F3_4", "keep_f3_zone",  384,   480, 448),
    ],
    "south_bailey": [
        Spot("SB1", "south_bailey", -480,  -736,  64),
        Spot("SB2", "south_bailey",  480,  -736,  64),
        Spot("SB3", "south_bailey", -480, -1248,  64),
        Spot("SB4", "south_bailey",  480, -1248,  64),
    ],
    "east_bailey": [
        Spot("EB1", "east_bailey",  1152,  -896,  64),
        Spot("EB2", "east_bailey",  1472,  -256,  64),
        Spot("EB3", "east_bailey",  1472,   448,  64),
        Spot("EB4", "east_bailey",  1152,   960,  64),
    ],
    "west_bailey": [
        Spot("WB1", "west_bailey", -1152,  -320,  64),
        Spot("WB2", "west_bailey", -1536,  -256,  64),
        Spot("WB3", "west_bailey", -1536,   384,  64),
        Spot("WB4", "west_bailey", -1152,   448,  64),
    ],
    "forge_zone": [
        Spot("FG1", "forge_zone",  -1024,  -768,  32),
        Spot("FG2", "forge_zone",  -1024, -1216,  32),
        Spot("FG3", "forge_zone",  -1504,  -768,  32),
        Spot("FG4", "forge_zone",  -1280, -1200,  32),
    ],
    "north_bailey": [
        Spot("NB1", "north_bailey", -480,   864,  64),
        Spot("NB2", "north_bailey",  480,   864,  64),
        Spot("NB3", "north_bailey", -480,  1344,  64),
        Spot("NB4", "north_bailey",  480,  1344,  64),
    ],
    "crypt_zone": [
        Spot("CR1", "crypt_zone",  -1056,   864,   0),
        Spot("CR2", "crypt_zone",  -1504,   864,   0),
        Spot("CR3", "crypt_zone",  -1056,  1312,   0),
        Spot("CR4", "crypt_zone",  -1280,  1296,   0),
    ],
    "wall_zone": _WALL_SPAWNS,
}

HOMES = {
    "start_zone":   (0, -352),
    "keep_f2_zone": (0, -352),
    "keep_f3_zone": (0, -352),
    "south_bailey": (0, -688),
    "east_bailey":  (1024, 64),
    "west_bailey":  (-1024, 64),
    "forge_zone":   (-1056, -1024),
    "north_bailey": (0, 848),
    "crypt_zone":   (-1088, 1088),
    "wall_zone":    (2144, 64),
}

# 360-degree Wall Walk centerline loop
WALL_LOOP_PTS = [
    (round(OVAL_CX + 2144 * cos(2 * pi * (k + 0.5) / N_OVAL)),
     round(OVAL_CY + 1856 * sin(2 * pi * (k + 0.5) / N_OVAL)))
    for k in range(N_OVAL)
]
WALL_LOOP_PTS.append(WALL_LOOP_PTS[0])

# Full 360° Exterior Bailey Ring looping all the way around the 3-story Central Castle!
BAILEY_RING_PTS = [
    (-480, 1120), (-320, 1280), (320, 1280), (480, 1120), (1120, 1120),
    (1120, 64), (1120, -1024), (480, -1024), (320, -1184), (-320, -1184),
    (-480, -1024), (-1024, -1024), (-1024, -768), (-1280, -768),
    (-1280, -352), (-1024, -352), (-1024, 448), (-1280, 448), (-1280, 928),
    (-1024, 928), (-1024, 1120), (-480, 1120),
]

ROUTES = [
    Route("L1",  "Castle Hall (F1) indoor loop",    "start_zone",   True,  64, [
        (-384, -352), (384, -352), (384, 448), (-384, 448), (-384, -352),
    ]),
    Route("L2",  "Royal Gallery (F2) loop",         "keep_f2_zone", True, 256, [
        (-384, -352), (384, -352), (384, 240), (-384, 240), (-384, -352),
    ]),
    Route("L3",  "Belfry Crown (F3) rooftop loop",  "keep_f3_zone", True, 448, [
        (-392, -352), (392, -352), (392, 448), (-392, 448), (-392, -352),
    ]),
    Route("L4",  "South Gate Yard cart loop",       "south_bailey", True,  64, [
        (-384, -1216), (384, -1216), (384, -704), (-384, -704), (-384, -1216),
    ]),
    Route("L5",  "East Stables wagon loop",         "east_bailey",  True,  64, [
        (1024, -448), (1536, -448), (1536, 448), (1024, 448), (1024, -448),
    ]),
    Route("L6",  "West Herbary well loop",          "west_bailey",  True,  64, [
        (-1536, -288), (-1024, -288), (-1024, 384), (-1536, 384), (-1536, -288),
    ]),
    Route("L7",  "SW Forge & Power foundry loop",   "forge_zone",   True,  32, [
        (-1360, -928), (-1200, -1088), (-976, -1088), (-976, -704), (-1360, -704), (-1360, -928),
    ]),
    Route("L8",  "360° Wall Walk battlement loop",  "wall_zone",    True, 208, WALL_LOOP_PTS),
    Route("L9",  "North Cloister abbey loop",       "north_bailey", True,  64, [
        (-384, 832), (384, 832), (384, 1344), (-384, 1344), (-384, 832),
    ]),
    Route("L10", "NW Crypt tomb loop",              "crypt_zone",   True,   0, [
        (-1344, 832), (-976, 832), (-976, 1200), (-1264, 1200), (-1344, 1104), (-1344, 832),
    ]),
    Route("R",   "Outer Bailey 360° ring around Castle", "south_bailey", True, 64, BAILEY_RING_PTS),
    Route("G",   "Grand Castle + South/East/North lap",  "start_zone",   True, 64, [
        (0, -352), (0, -704), (384, -704), (384, -1024), (1120, -1024),
        (1120, 64), (1120, 1120), (384, 1120), (384, 832), (0, 832),
        (0, 448), (384, 448), (384, -352), (0, -352),
    ]),
]


def home_of(key):
    return HOMES[key]


def home3_of(key):
    x, y = HOMES[key]
    return x, y, ZONE_BY_KEY[key].z


# --- 3D Multi-Layer Walkability Grid & Automated Checks -------------------------------------

def floor_at(x, y, near_z=None):
    """Return walkable floor Z at (x, y); if near_z is given, pick the closest layer."""
    cand = []
    for fs in FLOOR_SLABS:
        if point_in_poly(x, y, fs.poly):
            cand.append(fs.z)
    if not cand:
        return None
    if near_z is None:
        return max(cand)
    return min(cand, key=lambda fz: abs(fz - near_z))


def _add_poly_floor(grid, poly, z):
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
            if point_in_poly(cx, cy, poly):
                cell_zs = row[i]
                # Replace any existing layer within 24u (e.g. stair step rising above base slab)
                replaced = False
                for idx, oz in enumerate(cell_zs):
                    if abs(oz - z) <= 24:
                        if z > oz:
                            cell_zs[idx] = z
                        replaced = True
                        break
                if not replaced:
                    cell_zs.append(z)


def _block_poly_3d(grid, poly, z1, z2):
    x1, y1, x2, y2 = poly_bbox(poly)
    i1 = max(0, int((x1 - GX) // STEP))
    i2 = min(GW - 1, int((x2 - GX) // STEP))
    j1 = max(0, int((y1 - GY) // STEP))
    j2 = min(GH - 1, int((y2 - GY) // STEP))
    for j in range(j1, j2 + 1):
        cy = GY + (j + 0.5) * STEP
        row = grid[j]
        for i in range(i1, i2 + 1):
            cell_zs = row[i]
            if not cell_zs:
                continue
            cx = GX + (i + 0.5) * STEP
            if point_in_poly(cx, cy, poly):
                row[i] = [fz for fz in cell_zs if not (z2 > fz + STEP_UP and z1 < fz + 72)]


def walk_grid(open_doors=(), structures=True):
    grid = [[[] for _ in range(GW)] for _ in range(GH)]
    for fs in FLOOR_SLABS:
        _add_poly_floor(grid, fs.poly, fs.z)
    for w in WALLS:
        _block_poly_3d(grid, w.poly, w.z1, w.z2)
    open_set = set(open_doors)
    for d in DOORS:
        if d.n not in open_set:
            _block_poly_3d(grid, rect_poly(d.x1, d.y1, d.x2, d.y2), d.z, d.z + 188)
    if structures:
        for b in STRUCTURES:
            _block_poly_3d(grid, rect_poly(b.x1, b.y1, b.x2, b.y2), b.z1, b.z2)
        for ib in INNER_BUILDINGS:
            g = building_geom(ib)
            nx, ny = g["n"]
            bl_b = (g["bl"][0] - nx * 24.0, g["bl"][1] - ny * 24.0)
            br_b = (g["br"][0] - nx * 24.0, g["br"][1] - ny * 24.0)
            mask = [bl_b, br_b, g["fr"], g["fl"]]
            if poly_area(mask) < 0:
                mask.reverse()
            _block_poly_3d(grid, mask, ib.base_z - 32, ib.base_z + ib.h_wall)
    return grid


def cell(x, y):
    return int((x - GX) // STEP), int((y - GY) // STEP)


def _match_layer(cell_zs, target_z):
    best = None
    for z in cell_zs:
        if abs(z - target_z) <= STEP_UP and (best is None or abs(z - target_z) < abs(best - target_z)):
            best = z
    return best


def flood3d(grid, sx, sy, sz):
    ci, cj = cell(sx, sy)
    seen = set()
    if not (0 <= ci < GW and 0 <= cj < GH):
        return seen
    z0 = _match_layer(grid[cj][ci], sz)
    if z0 is None:
        return seen
    start = (ci, cj, z0)
    seen.add(start)
    q = deque([start])
    while q:
        i, j, za = q.popleft()
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ni, nj = i + di, j + dj
            if 0 <= ni < GW and 0 <= nj < GH:
                for zb in grid[nj][ni]:
                    if abs(za - zb) <= STEP_UP:
                        st = (ni, nj, zb)
                        if st not in seen:
                            seen.add(st)
                            q.append(st)
    return seen


def at3d(seen, x, y, z):
    i, j = cell(x, y)
    for dz in range(-STEP_UP, STEP_UP + 1):
        if (i, j, z + dz) in seen:
            return True
    return False


def clear_width_3d(grid, x, y, z_hint):
    ci, cj = cell(x, y)
    if not (0 <= ci < GW and 0 <= cj < GH):
        return 0
    z0 = _match_layer(grid[cj][ci], z_hint)
    if z0 is None:
        # Fallback: pick closest layer in cell if route climbs stairs (e.g. Bailey ring across Forge/Crypt)
        if not grid[cj][ci]:
            return 0
        z0 = min(grid[cj][ci], key=lambda v: abs(v - z_hint))
    def span(di, dj):
        count = 0
        z_prev = z0
        for k in range(1, 24):
            ni, nj = ci + di * k, cj + dj * k
            if not (0 <= ni < GW and 0 <= nj < GH):
                break
            zb = _match_layer(grid[nj][ni], z_prev)
            if zb is None:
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


def check():
    problems, narrow = [], {}
    names = {z.key: z.name for z in ZONES}
    all_doors = [d.n for d in DOORS]

    shut = walk_grid()
    reach = {z.key: flood3d(shut, *home3_of(z.key)) for z in ZONES}
    for z in ZONES:
        if not at3d(reach[z.key], *home3_of(z.key)):
            problems.append(f"Home point for {z.name} ({home3_of(z.key)}) is blocked or void")
        for other in ZONES:
            if z.key != other.key and at3d(reach[z.key], *home3_of(other.key)):
                problems.append(f"{z.name} leaks into {other.name} with all doors shut")

    for d in DOORS:
        wide = max(d.x2 - d.x1, d.y2 - d.y1)
        if wide < DOORWAY:
            problems.append(f"Door {d.n} is only {wide} wide (need >= {DOORWAY})")
        got = flood3d(walk_grid([d.n]), *home3_of(d.a))
        for z in ZONES:
            expected = z.key in (d.a, d.b)
            actual = at3d(got, *home3_of(z.key))
            if actual != expected:
                problems.append(
                    f"Door {d.n} should connect {names[d.a]} <-> {names[d.b]}, "
                    f"but {names[z.key]} reachable={actual}"
                )

    open_grid = walk_grid(all_doors)
    everywhere = flood3d(open_grid, *home3_of("start_zone"))
    lost = sum(
        1 for j in range(GH) for i in range(GW) for fz in open_grid[j][i]
        if (i, j, fz) not in everywhere
    )
    if lost:
        problems.append(f"{lost} walkable 3D floor cells cannot be reached from Castle Hall (F1)")

    for s in STARTS:
        if not at3d(reach["start_zone"], s.x, s.y, s.z):
            problems.append(f"Player start {s.name} is not reachable in Castle Hall (F1)")

    for zkey, spots in SPAWNS.items():
        for s in spots:
            if not at3d(reach[zkey], s.x, s.y, s.z):
                problems.append(f"Zombie spawn {s.name} at ({s.x}, {s.y}, {s.z}) is not reachable in {names[zkey]}")
            else:
                fz = floor_at(s.x, s.y, s.z)
                if fz is None or abs(fz - s.z) > 1:
                    problems.append(f"Zombie spawn {s.name} z={s.z} does not match floor z={fz}")

    for it in ITEMS:
        if not at3d(everywhere, it.x, it.y, it.z):
            problems.append(f"Item {it.name} at ({it.x}, {it.y}, {it.z}) is not reachable")
        if it.kind == "power" and at3d(reach["start_zone"], it.x, it.y, it.z):
            problems.append("Power switch must be outside the castle behind buyable doors")

    for z in ZONES:
        ways = sum(z.key in (d.a, d.b) for d in DOORS)
        if ways < 2:
            problems.append(f"{z.name} has only {ways} door(s) (need >= 2)")

    non_power_doors = [d.n for d in DOORS if d.cost > 0]
    pre_power = flood3d(walk_grid(non_power_doors), *home3_of("start_zone"))
    for z in ZONES:
        if z.key == "crypt_zone":
            continue
        if not at3d(pre_power, *home3_of(z.key)):
            problems.append(f"{z.name} is unreachable before power is turned on")
        ways = sum(z.key in (d.a, d.b) for d in DOORS if d.cost > 0)
        if ways < 2:
            problems.append(f"{z.name} has only {ways} non-power door(s) (need >= 2)")

    for r in ROUTES:
        worst = min((clear_width_3d(open_grid, x, y, r.z), round(x), round(y)) for x, y in walk_along(r))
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
    xmin, ymin, xmax, ymax = -2688, -2368, 2688, 2496
    scale = 0.185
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
    for ob in OUTER_BUILDINGS:
        g = building_geom(ob)
        col = "#6d5b49" if ob.roof_mat == "shingle" else "#48525e"
        parts.append(f'<polygon points="{pts_str(g["poly"])}" fill="{col}" stroke="#222" stroke-width="1"/>')
    for z in ZONES:
        if z.key in ("keep_f2_zone", "keep_f3_zone"):
            continue  # drawn as central 3-story castle footprint
        for poly in ZONE_POLYS[z.key]:
            parts.append(f'<polygon points="{pts_str(poly)}" fill="{z.colour}" stroke="#333" stroke-width="1"/>')
    for ib in INNER_BUILDINGS:
        g = building_geom(ib)
        col = "#6d5b49" if ib.roof_mat == "shingle" else "#48525e"
        parts.append(f'<polygon points="{pts_str(g["poly"])}" fill="{col}" stroke="#222" stroke-width="1"/>')
    for st in STAIRS:
        parts.append(
            f'<rect x="{sx(st.x1):.1f}" y="{sy(st.y2):.1f}" width="{(st.x2 - st.x1) * scale:.1f}" '
            f'height="{(st.y2 - st.y1) * scale:.1f}" fill="#8f8370" stroke="#222" stroke-width="1"/>'
        )
    for wall in WALLS:
        if wall.z1 >= 240:
            continue
        col = "#737a82" if wall.kind == "parapet" else "#3e4248" if wall.kind == "keep" else "#4a4e54"
        parts.append(f'<polygon points="{pts_str(wall.poly)}" fill="{col}"/>')
    for ct in CASTLE_TURRETS:
        parts.append(f'<circle cx="{sx(ct.x):.1f}" cy="{sy(ct.y):.1f}" r="{ct.r * scale:.1f}" fill="#585d66" stroke="#111" stroke-width="1.2"/>')
    for b in STRUCTURES:
        if b.z1 >= 240:
            continue
        col = "#4a4640" if "bell" in b.kind else "#69645d"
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
        if z.key in ("keep_f2_zone", "keep_f3_zone"):
            continue
        hx, hy = home_of(z.key)
        lbl = "3-Story Castle (F1/F2/F3)" if z.key == "start_zone" else f"{z.name} (z={z.z})"
        parts.append(
            f'<text x="{sx(hx):.1f}" y="{sy(hy) - 10:.1f}" font-size="13" font-weight="700" '
            f'fill="#111" stroke="#fff" stroke-width="3" paint-order="stroke" text-anchor="middle">{lbl}</text>'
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
        f"| {d.n} | {ZONE_BY_KEY[d.a].name} ↔ {ZONE_BY_KEY[d.b].name} | {'Power' if d.cost == 0 else d.cost} | {d.z} | {d.label} |"
        for d in DOORS
    )
    route_rows = "\n".join(
        f"| {r.key} | {r.name} | {r.z} | {route_length(r):.0f} | {narrow[r.key]} |"
        for r in ROUTES
    )
    in_rows = "\n".join(
        f"| {b.name} | Seg {b.seg} | {ZONE_BY_KEY[b.zone].name} | {b.roof_style} ({b.roof_mat}) |"
        for b in INNER_BUILDINGS
    )
    out_rows = "\n".join(
        f"| {b.name} | Seg {b.seg} | {b.width} × {b.depth} | {b.roof_style} ({b.roof_mat}) |"
        for b in OUTER_BUILDINGS
    )
    doc = f"""# Castle Zvonov Layout (`zm_zvonov`)

Generated by `tools/layout.py`. Do not edit by hand — change `tools/layout.py` and rebuild.

- Scale: 1 unit = 1 inch (Black Ops III Radiant units)
- **Grand 3-Story Central Castle (`1,536 × 1,152`):** Centered at `(0, 64)` with **3 stacked walkable floors** (`Floor 1 Z=64`, `Floor 2 Z=256`, `Floor 3 Z=448`), 4 corner turrets (`Z=824`), 2 South Barbican towers (`Z=672`), and a soaring central **Bell Tower Spire (`Z=960`)**
- **Spawn INSIDE the Castle:** Players start in `Castle Hall (F1)` (`start_zone`) and buy doors to either ascend through the 3-story keep or break out into the exterior bailey yards toward the **Waterwheel Power Switch** in `SW Forge & Mill`
- **Inner & Outer Wall Villages:** **14 medieval buildings** clinging around the inside of `OVAL_IN` + **14 exterior buildings** around `OVAL_OUT`, framed by the **360° elevated Wall Walk** (`Z=208`) with 8 outer bastion towers and 4 cardinal gatehouses
- **Zero free-standing walls:** Every radial bailey divider connects flush from the Castle corners out to `OVAL_IN` with overhead stone archways

## Zones (10 — 3 Stacked Castle Stories + 6 Exterior Yards + 360° Wall Walk)

| Area | Script key | Floor Z | Spawns | Perk |
|---|---|---:|---:|---|
{zone_rows}

## Doors (18, all 192 wide)

| # | Connects | Cost | Z | Description |
|---:|---|---:|---:|---|
{door_rows}

## Training Loops (12)

| Key | Route | Z | Length | Narrowest |
|---|---|---:|---:|---:|
{route_rows}

## Inner-Wall Village Buildings (14, hugging inside `OVAL_IN`)

| Building | Wall Seg | Yard | Roof |
|---|---:|---|---|
{in_rows}

## Exterior Wall-Hugging Buildings (14, hugging outside `OVAL_OUT`)

| Building | Wall Seg | Footprint | Roof |
|---|---:|---|---|
{out_rows}
"""
    DOC_FILE.write_text(doc, encoding="utf-8", newline="\n")


def main():
    problems, narrow = check()
    print(
        f"Castle Zvonov (v0.6 3-story central castle): {len(ZONES)} zones, {len(DOORS)} doors, "
        f"{len(STAIRS)} stairs, {len(FLOOR_SLABS)} floor slabs, {len(WALLS)} wall pieces, "
        f"{len(INNER_BUILDINGS)} inner buildings, {len(OUTER_BUILDINGS)} outer buildings"
    )
    for r in ROUTES:
        print(f"  {r.key:>3} {r.name} (Z={r.z}): {route_length(r):.0f} units, narrowest {narrow[r.key]}")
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
