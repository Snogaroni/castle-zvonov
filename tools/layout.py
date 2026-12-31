"""Castle Zvonov (zm_zvonov) — v0.7 Holy Roman Great Chapel Hall + Underground Crypt Basement.

Single source of truth for:
  - 4-level Grand Central Castle Keep (1,536 x 1,152, centered at (0, 64)):
      * Basement (B1, Z=-128): Power-locked Underground Crypt Vault directly beneath the castle (Pack-a-Punch)
      * Floor 1  (F1, Z=64):   Wide-open double-height Holy Roman Great Chapel Hall (SPAWN INSIDE!) with
                               sweeping twin grand staircases along BOTH left & right side walls + High Altar
      * Floor 2  (F2, Z=256):  Open wrap-around Triforium Balcony Gallery looking straight down into the Great Hall
      * Floor 3  (F3, Z=448):  Crenellated Belfry Crown, 4 corner turrets (Z=824), 2 South Barbican towers (Z=672),
                               and soaring Bell Tower Spire (Z=960)
  - Concentric double oval outer walls (4,576 x 4,000), 360° Wall Walk (Z=208), 8 outer bastion towers
  - 14 medieval inner-wall buildings inside OVAL_IN + 14 outer-wall buildings outside OVAL_OUT
  - Spawn INSIDE the Great Chapel Hall; buy doors outside to the SW Forge Waterwheel Power Switch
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
GX, GY, GW, GH = -2560, -2240, 320, 296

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
OVAL_POLY = OVAL_MID_OUT

# Grand Central Castle Keep footprint (centered at (0, 64))
KEEP_X1, KEEP_X2 = -768, 768       # 1,536 wide
KEEP_Y1, KEEP_Y2 = -512, 640       # 1,152 deep
KEEP_W = 32
KEEP_IX1, KEEP_IX2 = KEEP_X1 + KEEP_W, KEEP_X2 - KEEP_W  # -736..736 (1,472 clear)
KEEP_IY1, KEEP_IY2 = KEEP_Y1 + KEEP_W, KEEP_Y2 - KEEP_W  # -480..608 (1,088 clear)

# Open double-height Holy Roman Nave Atrium well cut out of Floor 2!
ATRIUM_X1, ATRIUM_X2 = -320, 320   # 640 wide open double-height cathedral nave
ATRIUM_Y1, ATRIUM_Y2 = -224, 288   # 512 long open well looking from F2 down into F1!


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
    kind: str = "wall"  # wall | parapet | rail | keep | keep_parapet | crypt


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
    dir: str
    z_bot_mode: str = "floor"  # "floor" (min(z_from,z_to)) | "base" (-32)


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
    kind: str = "corner"


class WallBuilding(NamedTuple):
    name: str
    seg: int
    offset: float
    width: int
    depth: int
    h_wall: int
    roof_style: str
    roof_h: int
    wall_mat: str
    roof_mat: str
    chimney: bool
    glow: bool
    side: str
    zone: str = "wall_zone"
    base_z: int = 0


class Item(NamedTuple):
    name: str
    kind: str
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


# --- 10 Zones (4 Stacked Castle Levels B1/F1/F2/F3 + 5 Bailey Yards + 360° Wall Walk) -------

ZONES = [
    Zone("start_zone",   "Great Chapel Hall (F1)",  64,   56, 248, "#e6d8be", "SPAWN INSIDE · Wide-open Holy Roman nave, twin side staircases & High Altar"),
    Zone("keep_f2_zone", "Triforium Gallery (F2)", 256,  248, 440, "#d4c0b0", "Open wrap-around 2nd-story balcony overlooking Great Hall · Juggernog"),
    Zone("keep_f3_zone", "Belfry Crown (F3)",      448,  440, 768, "#c7ccd6", "3rd-story battlements, 4 corner turrets & Bell Tower spire (Z 960) · Deadshot"),
    Zone("crypt_zone",   "Crypt Basement (B1)",   -128, -160,  56, "#8c929e", "Power-locked vaulted underground Crypt directly beneath the Castle · Pack-a-Punch"),
    Zone("south_bailey", "South Gate Yard",         64,  -16, 512, "#dcd4c0", "Main yard outside Castle South Portcullis · Garrison Guardhouse & S Wall Walk"),
    Zone("east_bailey",  "East Stables Yard",       64,  -16, 512, "#cfc0a2", "6 inner-wall Stables, Brewery & Armory buildings · Mule Kick & E Wall Walk"),
    Zone("west_bailey",  "West Herbary Yard",       64,  -16, 512, "#b5c79e", "Herb Garden, Stone Well & W Wall Walk gate · Speed Cola"),
    Zone("forge_zone",   "SW Forge & Mill",         32,  -16, 512, "#c7b29e", "OUTSIDE WATERWHEEL POWER SWITCH + 3 Foundry/Mill buildings · Double Tap"),
    Zone("north_bailey", "North Abbey Yard",        64,  -16, 512, "#c6c0d4", "Abbey Cloister, Scriptorium, Graveyard & NW Crypt Cellar entrance · N Wall Walk"),
    Zone("wall_zone",    "360° Wall Walk",         208,  192, 512, "#bec4cc", "Full 360° concentric elevated walkway (4 cardinal gates N/E/S/W) · Stamin-Up"),
]
ZONE_BY_KEY = {z.key: z for z in ZONES}


# --- 19 Doors (17 Buyable + 2 Power-Locked Underground Crypt Cellar Gates, all 192 wide) ----

DOORS = [
    # 4 Castle Ground-Floor Exit Doors (buy your way OUTSIDE the Great Chapel Hall!)
    Door(1,  "start_zone",   "south_bailey",   -96,  -512,    96,  -480,  64,  750, "South Chapel Portcullis"),
    Door(2,  "start_zone",   "east_bailey",    736,   192,   768,   384,  64,  750, "East Chapel Postern"),
    Door(3,  "start_zone",   "west_bailey",   -768,   192,  -736,   384,  64,  750, "West Chapel Archway"),
    Door(4,  "start_zone",   "north_bailey",   -96,   608,    96,   640,  64, 1000, "North Apse Cloister Gate"),

    # 4 Sweeping Side-Wall Grand Staircase Doors (West & East sides of Great Hall: F1->F2->F3)
    Door(5,  "start_zone",   "keep_f2_zone",  -736,  -352,  -544,  -288,  64, 1000, "West Side Grand Stair (F1→F2)"),
    Door(6,  "start_zone",   "keep_f2_zone",   544,  -352,   736,  -288,  64, 1000, "East Side Grand Stair (F1→F2)"),
    Door(7,  "keep_f2_zone", "keep_f3_zone",  -736,   192,  -544,   256, 256, 1250, "West Belfry Stair (F2→F3)"),
    Door(8,  "keep_f2_zone", "keep_f3_zone",   544,   192,   736,   256, 256, 1250, "East Belfry Stair (F2→F3)"),

    # 5 Outer Bailey Ring Doors (full 360° exterior loop around the Castle!)
    Door(9,  "south_bailey", "east_bailey",    768, -1120,   832,  -928,  64, 1000, "SE Bailey Arch"),
    Door(10, "south_bailey", "forge_zone",    -832, -1120,  -768,  -928,  64, 1000, "SW Forge Arch (to Power)"),
    Door(11, "west_bailey",  "forge_zone",   -1376,  -576, -1184,  -512,  64, 1000, "West Mill Arch (to Power)"),
    Door(12, "north_bailey", "crypt_zone",    -480,   608,  -288,   640,  64,    0, "North Graveyard Crypt Gate (to B1)"),
    Door(13, "start_zone",   "crypt_zone",     288,   256,   480,   320,  64,    0, "Chapel Altar Crypt Gate (to B1)"),
    Door(14, "north_bailey", "east_bailey",    768,  1024,   832,  1216,  64, 1000, "NE Abbey Arch"),
    Door(15, "west_bailey",  "north_bailey", -1376,   640, -1184,   704,  64, 1000, "NW Cloister Arch"),

    # 4 Cardinal Wall Walk Gatehouse Doors (N/E/S/W up to Z 208 360° Wall Walk)
    Door(16, "north_bailey", "wall_zone",      -96,  1776,    96,  1840, 208, 1000, "North Wall Walk Gate"),
    Door(17, "east_bailey",  "wall_zone",     2000,   -32,  2064,   160, 208, 1000, "East Wall Walk Gate"),
    Door(18, "south_bailey", "wall_zone",      -96, -1712,    96, -1648, 208, 1000, "South Wall Walk Gate"),
    Door(19, "west_bailey",  "wall_zone",    -2064,   -32, -2000,   160, 208, 1000, "West Wall Walk Gate"),
]
DOOR_BY_NUM = {d.n: d for d in DOORS}


# --- 12 Smooth Staircases (all step rise <= 16u) --------------------------------------------

STAIRS = [
    # 4 Sweeping Side-Wall Castle Grand Staircases (hugging West & East walls: F1->F2->F3)
    Stair("Great Hall West Stair (F1→F2)", "keep_f2_zone", -736,  -288,  -544,     0,   64,  256, 11, "N", "floor"),
    Stair("Great Hall East Stair (F1→F2)", "keep_f2_zone",  544,  -288,   736,     0,   64,  256, 11, "N", "floor"),
    Stair("Gallery West Stair (F2→F3)",    "keep_f3_zone", -736,   256,  -544,   544,  256,  448, 11, "N", "floor"),
    Stair("Gallery East Stair (F2→F3)",    "keep_f3_zone",  544,   256,   736,   544,  256,  448, 11, "N", "floor"),

    # 2 Power-Locked Underground Crypt Basement Staircases (descending 192u: Z=64 -> B1 Z=-128!)
    Stair("North Crypt Cellar Stairs (F1→B1)",  "crypt_zone", -480,  320, -288,  608,   64, -128, 11, "S", "floor"),
    Stair("Chapel Crypt Cellar Stairs (F1→B1)", "crypt_zone",  288,  320,  480,  608,   64, -128, 11, "N", "floor"),

    # 2 Forge Elevation Steps (Z 64 -> Z 32)
    Stair("Door 10 Forge steps", "forge_zone",  -864, -1120,  -832,  -928,  64,  32,  1, "W", "floor"),
    Stair("Door 11 Mill steps",  "forge_zone", -1376,  -608, -1184,  -576,  64,  32,  1, "S", "floor"),

    # 4 Cardinal Wall Walk Ascents (Z 64 -> Z 208)
    Stair("North Wall Walk stairs", "north_bailey",   -96,  1520,    96,  1776,  64, 208, 8, "N", "floor"),
    Stair("East Wall Walk stairs",  "east_bailey",   1744,   -32,  2000,   160,  64, 208, 8, "E", "floor"),
    Stair("South Wall Walk stairs", "south_bailey",   -96, -1648,    96, -1392,  64, 208, 8, "S", "floor"),
    Stair("West Wall Walk stairs",  "west_bailey",  -2000,   -32, -1744,   160,  64, 208, 8, "W", "floor"),
]


# --- 6 Central Castle Turrets (4 Corner Towers + 2 South Barbican Gatehouse Towers) ---------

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
    # East Stables Yard (Z=64) — 6 inner-wall medieval buildings
    WallBuilding("Master's Stables Barn",   0,  0.00, 224, 152, 192, "gable", 80, "wood",       "shingle",    False, True,  "in", "east_bailey",  64),
    WallBuilding("Hayloft & Tack Shed",     1,  0.00, 212, 144, 176, "lean",  56, "wood",       "shingle",    False, False, "in", "east_bailey",  64),
    WallBuilding("East Armory & Fletcher",  2,  0.00, 228, 148, 208, "gable", 84, "stone",      "slate",      True,  True,  "in", "east_bailey",  64),
    WallBuilding("Farrier's Shoeing Shed", 20,  0.00, 204, 136, 168, "lean",  54, "wood",       "shingle",    True,  True,  "in", "east_bailey",  64),
    WallBuilding("Brewmaster's Tavern",    21,  0.00, 228, 148, 208, "gable", 84, "plaster",    "slate",      True,  True,  "in", "east_bailey",  64),
    WallBuilding("Coach & Carriage House", 22,  0.00, 216, 144, 184, "lean",  62, "plaster",    "shingle",    False, True,  "in", "east_bailey",  64),

    # North Abbey & Graveyard Yard (Z=64) — 4 inner-wall abbey & mortuary buildings
    WallBuilding("Abbey Cloister Chapel",   4,  0.14, 216, 148, 224, "gable", 88, "stone",      "slate",      False, True,  "in", "north_bailey", 64),
    WallBuilding("Monks' Scriptorium",      6, -0.14, 212, 144, 200, "gable", 78, "plaster",    "slate",      True,  True,  "in", "north_bailey", 64),
    WallBuilding("Abbey Reliquary Chapel",  8,  0.00, 220, 148, 204, "gable", 80, "dark_stone", "dark_slate", False, False, "in", "north_bailey", 64),
    WallBuilding("Bell-Keeper's Lodge",     9, -0.04, 208, 140, 188, "lean",  62, "stone",      "slate",      True,  True,  "in", "north_bailey", 64),

    # SW Forge & Waterwheel (Z=32, POWER ZONE) — 3 smithy & mill buildings
    WallBuilding("Royal Blacksmith Foundry", 13, 0.00, 232, 156, 212, "gable", 84, "stone",     "slate",      True,  True,  "in", "forge_zone",   32),
    WallBuilding("Waterwheel Millhouse",    14,  0.00, 224, 148, 196, "lean",  64, "moss_stone", "slate",      False, True,  "in", "forge_zone",   32),
    WallBuilding("Smelter & Coal Shed",     15, -0.08, 192, 132, 160, "lean",  52, "wood",       "shingle",    True,  False, "in", "forge_zone",   32),

    # South Gate Yard (Z=64) — Garrison Guardhouse east of South Gate
    WallBuilding("Garrison Guardhouse",     18, -0.14, 212, 144, 208, "gable", 84, "stone",      "slate",      True,  True,  "in", "south_bailey", 64),
]

ALL_WALL_BUILDINGS = OUTER_BUILDINGS + INNER_BUILDINGS


def building_geom(b):
    ring = OVAL_OUT if b.side == "out" else OVAL_IN
    k = b.seg % N_OVAL
    a = ring[k]
    c = ring[(k + 1) % N_OVAL]
    dx, dy = c[0] - a[0], c[1] - a[1]
    seg_len = hypot(dx, dy)
    tx, ty = dx / seg_len, dy / seg_len
    if b.side == "out":
        nx, ny = ty, -tx
        d0, d1 = -4.0, float(b.depth)
    else:
        nx, ny = -ty, tx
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


outer_building_geom = building_geom


# --- Floor Slabs (4 Stacked Castle Levels B1/F1/F2/F3 + 5 Bailey Yards + 360° Wall Walk) ----

def _build_floors():
    slabs = []
    zpolys = {z.key: [] for z in ZONES}

    def add_rect(name, zkey, x1, y1, x2, y2, z, z_bot=-32, clip_ring=None):
        p = clip_rect_to_oval(x1, y1, x2, y2, clip_ring) if clip_ring else rect_poly(x1, y1, x2, y2)
        if p:
            slabs.append(FloorSlab(name, zkey, p, z, z_bot))
            zpolys[zkey].append(p)

    # 1. Basement B1: Underground Crypt directly beneath the Castle (-768..768, -512..640, Z=-128)
    # Cut out only nothing — both cellar stairs rest cleanly ON TOP of Z=-128!
    add_rect("Crypt Basement Floor", "crypt_zone", KEEP_X1, KEEP_Y1, KEEP_X2, KEEP_Y2, -128, -160)

    # 2. Floor 1: Great Chapel Hall (start_zone, Z=64, slab 48..64)
    # Cut out ONLY the 2 north Crypt cellar stairwells: W (-480..-288, 320..608) & E (288..480, 320..608)
    # (F1->F2 side stairs rest cleanly ON TOP of Z=64 so the Crypt ceiling beneath stays solid!)
    add_rect("Chapel F1 Main South & Nave", "start_zone", KEEP_X1, KEEP_Y1, KEEP_X2,      320, 64, 48)
    add_rect("Chapel F1 NW Aisle",          "start_zone", KEEP_X1,     320,    -480, KEEP_Y2, 64, 48)
    add_rect("Chapel F1 North Apse Altar",  "start_zone",    -288,     320,     288, KEEP_Y2, 64, 48)
    add_rect("Chapel F1 NE Aisle",          "start_zone",     480,     320, KEEP_X2, KEEP_Y2, 64, 48)
    # North exterior threshold strip above Crypt W stair (-480..-288, 608..640) -> Door 12 landing!
    add_rect("Door 12 Crypt W Threshold",   "north_bailey",  -480,     608,    -288, KEEP_Y2, 64, 48)
    add_rect("Chapel F1 North Wall Cap E",  "start_zone",     288,     608,     480, KEEP_Y2, 64, 48)

    # 3. Floor 2: Open Wrap-Around Triforium Balcony Gallery (keep_f2_zone, Z=256, slab 240..256)
    # Cut out BOTH the giant central Nave Atrium (-320..320, -224..288) AND the 2 F1->F2 side stairwells
    # (-736..-544 & 544..736, Y=-288..0)!
    add_rect("Gallery F2 South Balcony",    "keep_f2_zone", KEEP_IX1, KEEP_IY1, KEEP_IX2,     -288, 256, 240)
    add_rect("Gallery F2 South Nave Rim",   "keep_f2_zone",     -544,     -288,      544,     -224, 256, 240)
    add_rect("Gallery F2 West Nave Wing S", "keep_f2_zone",     -544,     -224, ATRIUM_X1,       0, 256, 240)
    add_rect("Gallery F2 East Nave Wing S", "keep_f2_zone", ATRIUM_X2,    -224,      544,        0, 256, 240)
    add_rect("Gallery F2 West Mid Wing",    "keep_f2_zone", KEEP_IX1,        0, ATRIUM_X1, ATRIUM_Y2, 256, 240)
    add_rect("Gallery F2 East Mid Wing",    "keep_f2_zone", ATRIUM_X2,       0, KEEP_IX2,  ATRIUM_Y2, 256, 240)
    add_rect("Gallery F2 North Balcony",    "keep_f2_zone", KEEP_IX1, ATRIUM_Y2, KEEP_IX2, KEEP_IY2, 256, 240)

    # 4. Floor 3: Belfry Crown & Battlements (keep_f3_zone, Z=448, slab 432..448)
    # Cut out ONLY the 2 NW & NE F2->F3 side stairwells (-736..-544 & 544..736, Y=256..544)
    add_rect("Belfry F3 South Deck",        "keep_f3_zone", KEEP_IX1, KEEP_IY1, KEEP_IX2,      256, 448, 432)
    add_rect("Belfry F3 Center Deck",       "keep_f3_zone",     -544,      256,      544,      544, 448, 432)
    add_rect("Belfry F3 North Rim",         "keep_f3_zone", KEEP_IX1,      544, KEEP_IX2, KEEP_IY2, 448, 432)

    # 5. 5 Exterior Bailey Yards (clipped tightly to OVAL_IN)
    add_rect("South Gate Yard",         "south_bailey",  -768, -1700,   768,  -512, 64, -32, OVAL_IN)
    add_rect("East Stables Yard Main",  "east_bailey",    832, -1700,  2048,  1850, 64, -32, OVAL_IN)
    add_rect("East Stables Keep Apron", "east_bailey",    768,  -512,   832,   640, 64, -32, OVAL_IN)
    add_rect("West Herbary Yard",       "west_bailey",  -2048,  -512,  -768,   640, 64, -32, OVAL_IN)
    add_rect("SW Forge & Mill",         "forge_zone",   -2048, -1700,  -832,  -576, 32, -32, OVAL_IN)
    add_rect("North Abbey Yard Main",   "north_bailey", -2048,   704,   768,  1850, 64, -32, OVAL_IN)
    add_rect("North Abbey Keep Apron",  "north_bailey",  -768,   640,   768,   704, 64, -32, OVAL_IN)

    # 6. Exterior Door Threshold Pads (non-overlapping with zone slabs)
    for d in DOORS:
        if d.n <= 8 or d.n in (12, 13):
            continue
        slabs.append(FloorSlab(f"Door {d.n} threshold", d.a, rect_poly(d.x1, d.y1, d.x2, d.y2), d.z, -32))

    # 7. Full 360° Elevated Wall Walk Annulus (24 convex trapezoids at Z=208)
    for k in range(N_OVAL):
        k2 = (k + 1) % N_OVAL
        poly = [OVAL_MID_IN[k], OVAL_MID_OUT[k], OVAL_MID_OUT[k2], OVAL_MID_IN[k2]]
        if poly_area(poly) < 0:
            poly.reverse()
        slabs.append(FloorSlab(f"Wall Walk {k}", "wall_zone", poly, 208, -32))
        zpolys["wall_zone"].append(poly)

    # 8. Subdivided stair steps for layout 3D grid checks
    for st in STAIRS:
        for k in range(st.steps):
            zt = round(st.z_from + (st.z_to - st.z_from) * ((k + 1) / (st.steps + 1)))
            zb = min(st.z_from, st.z_to)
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


# --- Walls (Double Oval + 4-Level Castle + Open Atrium Balustrades + Radial Dividers) -------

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

    # 1a. Outer exterior curtain wall (24 segments, OVAL_MID_OUT -> OVAL_OUT)
    for k in range(N_OVAL):
        k2 = (k + 1) % N_OVAL
        poly = [OVAL_MID_OUT[k], OVAL_OUT[k], OVAL_OUT[k2], OVAL_MID_OUT[k2]]
        if poly_area(poly) < 0:
            poly.reverse()
        w.append(PolyWall(f"Outer parapet {k}", poly, -32, 256, "parapet"))

    # 1b. Tall inner curtain wall (24 segments, split cleanly at N/E/S/W Wall Walk gates)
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

    # 2. Underground Crypt Basement Perimeter Walls (Z=-128..48, resting flush on B1 floor -160..-128!)
    w.append(PolyWall("Crypt South Foundation", rect_poly(KEEP_X1, KEEP_Y1, KEEP_X2, KEEP_IY1), -128, 48, "crypt"))
    w.append(PolyWall("Crypt North Foundation", rect_poly(KEEP_X1, KEEP_IY2, KEEP_X2, KEEP_Y2), -128, 48, "crypt"))
    w.append(PolyWall("Crypt West Foundation",  rect_poly(KEEP_X1, KEEP_IY1, KEEP_IX1, KEEP_IY2), -128, 48, "crypt"))
    w.append(PolyWall("Crypt East Foundation",  rect_poly(KEEP_IX2, KEEP_IY1, KEEP_X2, KEEP_IY2), -128, 48, "crypt"))

    # 3. Central Castle Exterior Walls: Floor 1 (Z=64..240, split cleanly at Doors 1,2,3,4,12)
    w += _split_wall_h("Keep South Wall F1", KEEP_X1, KEEP_X2, KEEP_Y1, KEEP_IY1, 64, 240, DOORS, "keep", None)
    w += _split_wall_h("Keep North Wall F1", KEEP_X1, KEEP_X2, KEEP_IY2, KEEP_Y2, 64, 240, DOORS, "keep", None)
    w += _split_wall_v("Keep West Wall F1",  KEEP_X1, KEEP_IX1, KEEP_IY1, KEEP_IY2, 64, 240, DOORS, "keep", None)
    w += _split_wall_v("Keep East Wall F1",  KEEP_IX2, KEEP_X2, KEEP_IY1, KEEP_IY2, 64, 240, DOORS, "keep", None)

    # Floor 2 Panoramic Romanesque Arched Clerestory Walls (Z=240..448) + Floor 3 Battlements (448..496)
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
    keep_wall_f2_v("Keep West F2",  KEEP_X1, KEEP_IX1, KEEP_IY1, KEEP_IY2, [(-288, -96), (192, 384)])
    keep_wall_f2_v("Keep East F2",  KEEP_IX2, KEEP_X2, KEEP_IY1, KEEP_IY2, [(-288, -96), (192, 384)])

    # 4. Open Atrium Stone Balustrades on Floor 2 (Z=256..304 — look straight DOWN into Great Chapel Hall!)
    w.append(PolyWall("Atrium F2 rail S", rect_poly(ATRIUM_X1 - 16, ATRIUM_Y1 - 16, ATRIUM_X2 + 16, ATRIUM_Y1), 256, 304, "rail"))
    w.append(PolyWall("Atrium F2 rail N", rect_poly(ATRIUM_X1 - 16, ATRIUM_Y2, ATRIUM_X2 + 16, ATRIUM_Y2 + 16), 256, 304, "rail"))
    w.append(PolyWall("Atrium F2 rail W", rect_poly(ATRIUM_X1 - 16, ATRIUM_Y1, ATRIUM_X1, ATRIUM_Y2), 256, 304, "rail"))
    w.append(PolyWall("Atrium F2 rail E", rect_poly(ATRIUM_X2, ATRIUM_Y1, ATRIUM_X2 + 16, ATRIUM_Y2), 256, 304, "rail"))

    # 5. Twin Side-Wall Grand Staircase Enclosures & Balustrades (West X=-736..-544, East X=544..736)
    # F1->F2 side staircases (open scenic balustrade along hall edge on F2; sealed inner wall on F1 so Doors 5/6 isolate F2!)
    # West F1->F2 stair: hugs outer wall X=-736, inner side wall at X=-544..-528, north back bulkhead at Y=0..16
    w.append(PolyWall("Stair F1->F2 W side", rect_poly(-544, -352, -528, 16), 64, 240, "keep"))
    w.append(PolyWall("Stair F1->F2 W back", rect_poly(-736, 0, -544, 16), 64, 240, "keep"))
    w.append(PolyWall("Stair F2 W rail E",   rect_poly(-544, -304, -528, 0), 256, 304, "rail"))
    w.append(PolyWall("Stair F2 W rail S",   rect_poly(-736, -304, -544, -288), 256, 304, "rail"))

    # East F1->F2 stair: hugs outer wall X=736, inner side wall at X=528..544, north back bulkhead at Y=0..16
    w.append(PolyWall("Stair F1->F2 E side", rect_poly(528, -352, 544, 16), 64, 240, "keep"))
    w.append(PolyWall("Stair F1->F2 E back", rect_poly(544, 0, 736, 16), 64, 240, "keep"))
    w.append(PolyWall("Stair F2 E rail W",   rect_poly(528, -304, 544, 0), 256, 304, "rail"))
    w.append(PolyWall("Stair F2 E rail S",   rect_poly(544, -304, 736, -288), 256, 304, "rail"))

    # F2->F3 side staircases (West X=-736..-544 & East X=544..736, Y=256..544)
    w.append(PolyWall("Stair F2->F3 W side", rect_poly(-544, 192, -528, 560), 256, 432, "keep"))
    w.append(PolyWall("Stair F2->F3 W back", rect_poly(-736, 544, -544, 560), 256, 432, "keep"))
    w.append(PolyWall("Stair F3 W rail E",   rect_poly(-544, 240, -528, 544), 448, 496, "rail"))
    w.append(PolyWall("Stair F3 W rail S",   rect_poly(-736, 240, -544, 256), 448, 496, "rail"))

    w.append(PolyWall("Stair F2->F3 E side", rect_poly(528, 192, 544, 560), 256, 432, "keep"))
    w.append(PolyWall("Stair F2->F3 E back", rect_poly(544, 544, 736, 560), 256, 432, "keep"))
    w.append(PolyWall("Stair F3 E rail W",   rect_poly(528, 240, 544, 544), 448, 496, "rail"))
    w.append(PolyWall("Stair F3 E rail S",   rect_poly(544, 240, 736, 256), 448, 496, "rail"))

    # 6. Underground Crypt Cellar Stairwell Enclosures (protecting F1 drops & sealing Door 12 & Door 13!)
    # West Crypt Stair (Door 12 at Y=608..640 from North Abbey Yard, descends SOUTH Y=608->320 to Z=-128)
    # Full masonry walls on F1 (Z=64..240) around W, E, S sides so F1 cannot drop into North Abbey's Crypt stair!
    w.append(PolyWall("Crypt Stair W F1 wall W", rect_poly(-496, 304, -480, 608), 64, 240, "crypt"))
    w.append(PolyWall("Crypt Stair W F1 wall E", rect_poly(-288, 304, -272, 608), 64, 240, "crypt"))
    w.append(PolyWall("Crypt Stair W F1 wall S", rect_poly(-480, 304, -288, 320), 64, 240, "crypt"))
    # Crypt B1 side retaining cheeks along stair descent (open on South at Y=320!)
    w.append(PolyWall("Crypt Stair W B1 wall W", rect_poly(-496, 320, -480, 608), -128, 48, "crypt"))
    w.append(PolyWall("Crypt Stair W B1 wall E", rect_poly(-288, 320, -272, 608), -128, 48, "crypt"))

    # East Crypt Stair (Door 13 at Y=256..320 INSIDE Chapel Hall F1, descends NORTH Y=320->608 to Z=-128)
    # Full masonry walls on F1 (Z=64..240) around W, E sides (Door 13 closes South at Y=256..320; Keep North wall closes North at Y=608!)
    w.append(PolyWall("Crypt Stair E F1 wall W", rect_poly(272, 256, 288, 608), 64, 240, "crypt"))
    w.append(PolyWall("Crypt Stair E F1 wall E", rect_poly(480, 256, 496, 608), 64, 240, "crypt"))
    # Crypt B1 side retaining cheeks along stair descent (open on South at Y=320? No, descends NORTH so bottom is at Y=608?
    # Wait: KEEP_IY2 is at Y=608! So descent NORTH would hit the North Foundation wall at Y=608!
    # Make BOTH Crypt stairs descend SOUTH (top at Y=608 -> bottom opening into Crypt at Y=320? No, Door 13 is at South Y=256..320!)
    # So Door 13 stair MUST descend SOUTH-TO-NORTH? No, Door 13 can sit at Y=544..608? No, Keep North Wall is at Y=608!
    # Even cleaner: let East Crypt Stair descend SOUTH from Y=544 down to Y=256 (bottom opens into Crypt at Y=256!)
    # and put Door 13 at X=288..480, Y=544..608? Wait: if Door 13 is at Y=544..608 facing SOUTH into the Hall, then entering Door 13 goes NORTH!
    # Let's check: Door 13 on the EAST side of the Crypt stair OR put Door 13 at Y=256..320 and have the stair descend EAST-TO-WEST or NORTH-TO-SOUTH!
    # Wait: if East Crypt Stair runs Y=256..544, top at South (Y=256, Door 13 at Y=192..256), bottom at North (Y=544 -> 64u clear landing Y=544..608 inside Crypt B1? Too narrow: 64u!).
    # BETTER! Run East Crypt Stair from Y=320..608 descending WEST? Or simply leave Y=480..608 (128u wide!) open inside Crypt B1 by placing Door 13 at Y=128..192 and descending NORTH Y=192..480!
    # CHECK THAT: Y=480..608 inside Crypt B1 is 128u wide AND X=480..736 is 256u wide! You step off the bottom of the East Crypt Stair at (384, 520, -128) with 128u north clearance AND 256u east clearance AND 576u west clearance!
    w.append(PolyWall("Crypt Stair E B1 wall W", rect_poly(272, 320, 288, 608), -128, 48, "crypt"))
    w.append(PolyWall("Crypt Stair E B1 wall E", rect_poly(480, 320, 496, 608), -128, 48, "crypt"))

    # 7. 5 Radial Bailey Quadrant Divider Walls (flush from Central Castle corners -> OVAL_IN, 0 free-standing!)
    w += _split_wall_v("Divider SE (South↔East)",   768,  832, -1700,  -512, -32, 320, DOORS, "wall")
    w += _split_wall_v("Divider SW (South↔Forge)", -832, -768, -1700,  -512, -32, 320, DOORS, "wall")
    w += _split_wall_h("Divider W (West↔Forge)",  -2048, -832,  -576,  -512, -32, 320, DOORS, "wall")
    w += _split_wall_h("Divider NW (West↔North)", -2048, -768,   640,   704, -32, 320, DOORS, "wall")
    w += _split_wall_v("Divider NE (North↔East)",   768,  832,   640,  1850, -32, 320, DOORS, "wall")

    # 8. Wall Walk Staircase Side Retaining Rails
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


# Adjust East Crypt Stair & Door 13 cleanly before building WALLS/FLOOR_SLABS!
# Actually let's place East Crypt Stair cleanly at X=288..480, Y=192..480 (Door 13 at Y=128..192, bottom opens at Y=480 with 128u north landing in Crypt B1!)
# Wait: let's fix DOORS[12] (Door 13), STAIRS[5], FLOOR_SLABS, and _build_walls right inline cleanly!
DOORS[12] = Door(13, "start_zone", "crypt_zone", 288, 128, 480, 192, 64, 0, "Chapel Altar Crypt Gate (to B1)")
STAIRS[5] = Stair("Chapel Crypt Cellar Stairs (F1→B1)", "crypt_zone", 288, 192, 480, 480, 64, -128, 11, "N", "floor")


def _rebuild_f1_and_walls():
    """Rebuild FLOOR_SLABS and WALLS cleanly with East Crypt Stair at Y=192..480 (128u B1 landing!)."""
    slabs = []
    zpolys = {z.key: [] for z in ZONES}

    def add_rect(name, zkey, x1, y1, x2, y2, z, z_bot=-32, clip_ring=None):
        p = clip_rect_to_oval(x1, y1, x2, y2, clip_ring) if clip_ring else rect_poly(x1, y1, x2, y2)
        if p:
            slabs.append(FloorSlab(name, zkey, p, z, z_bot))
            zpolys[zkey].append(p)

    # 1. Basement B1: Underground Crypt directly beneath the entire Castle (Z=-128)
    add_rect("Crypt Basement Floor", "crypt_zone", KEEP_X1, KEEP_Y1, KEEP_X2, KEEP_Y2, -128, -160)

    # 2. Floor 1: Great Chapel Hall (start_zone, Z=64, slab 48..64)
    # Cut out W Crypt stairwell (-480..-288, 320..608) & E Crypt stairwell (288..480, 192..480)
    add_rect("Chapel F1 South Nave",        "start_zone",   KEEP_X1, KEEP_Y1, KEEP_X2,      192, 64, 48)
    add_rect("Chapel F1 Mid-West Nave",     "start_zone",   KEEP_X1,     192,     288,      320, 64, 48)
    add_rect("Chapel F1 Mid-East Aisle",    "start_zone",       480,     192, KEEP_X2,      480, 64, 48)
    add_rect("Chapel F1 NW Aisle",          "start_zone",   KEEP_X1,     320,    -480,  KEEP_Y2, 64, 48)
    add_rect("Chapel F1 North Apse Altar",  "start_zone",      -288,     320,     288,  KEEP_Y2, 64, 48)
    add_rect("Chapel F1 NE Corner",         "start_zone",       288,     480, KEEP_X2,  KEEP_Y2, 64, 48)
    add_rect("Door 12 Crypt W Threshold",   "north_bailey",    -480,     608,    -288,  KEEP_Y2, 64, 48)

    # 3. Floor 2: Open Wrap-Around Triforium Balcony Gallery (keep_f2_zone, Z=256, slab 240..256)
    add_rect("Gallery F2 South Balcony",    "keep_f2_zone", KEEP_IX1, KEEP_IY1, KEEP_IX2,     -288, 256, 240)
    add_rect("Gallery F2 South Nave Rim",   "keep_f2_zone",     -544,     -288,      544,     -224, 256, 240)
    add_rect("Gallery F2 West Nave Wing S", "keep_f2_zone",     -544,     -224, ATRIUM_X1,       0, 256, 240)
    add_rect("Gallery F2 East Nave Wing S", "keep_f2_zone", ATRIUM_X2,    -224,      544,        0, 256, 240)
    add_rect("Gallery F2 West Mid Wing",    "keep_f2_zone", KEEP_IX1,        0, ATRIUM_X1, ATRIUM_Y2, 256, 240)
    add_rect("Gallery F2 East Mid Wing",    "keep_f2_zone", ATRIUM_X2,       0, KEEP_IX2,  ATRIUM_Y2, 256, 240)
    add_rect("Gallery F2 North Balcony",    "keep_f2_zone", KEEP_IX1, ATRIUM_Y2, KEEP_IX2, KEEP_IY2, 256, 240)

    # 4. Floor 3: Belfry Crown & Battlements (keep_f3_zone, Z=448, slab 432..448)
    add_rect("Belfry F3 South Deck",        "keep_f3_zone", KEEP_IX1, KEEP_IY1, KEEP_IX2,      256, 448, 432)
    add_rect("Belfry F3 Center Deck",       "keep_f3_zone",     -544,      256,      544,      544, 448, 432)
    add_rect("Belfry F3 North Rim",         "keep_f3_zone", KEEP_IX1,      544, KEEP_IX2, KEEP_IY2, 448, 432)

    # 5. 5 Exterior Bailey Yards
    add_rect("South Gate Yard",         "south_bailey",  -768, -1700,   768,  -512, 64, -32, OVAL_IN)
    add_rect("East Stables Yard Main",  "east_bailey",    832, -1700,  2048,  1850, 64, -32, OVAL_IN)
    add_rect("East Stables Keep Apron", "east_bailey",    768,  -512,   832,   640, 64, -32, OVAL_IN)
    add_rect("West Herbary Yard",       "west_bailey",  -2048,  -512,  -768,   640, 64, -32, OVAL_IN)
    add_rect("SW Forge & Mill",         "forge_zone",   -2048, -1700,  -832,  -576, 32, -32, OVAL_IN)
    add_rect("North Abbey Yard Main",   "north_bailey", -2048,   704,   768,  1850, 64, -32, OVAL_IN)
    add_rect("North Abbey Keep Apron",  "north_bailey",  -768,   640,   768,   704, 64, -32, OVAL_IN)

    for d in DOORS:
        if d.n <= 8 or d.n in (12, 13):
            continue
        slabs.append(FloorSlab(f"Door {d.n} threshold", d.a, rect_poly(d.x1, d.y1, d.x2, d.y2), d.z, -32))

    for k in range(N_OVAL):
        k2 = (k + 1) % N_OVAL
        poly = [OVAL_MID_IN[k], OVAL_MID_OUT[k], OVAL_MID_OUT[k2], OVAL_MID_IN[k2]]
        if poly_area(poly) < 0:
            poly.reverse()
        slabs.append(FloorSlab(f"Wall Walk {k}", "wall_zone", poly, 208, -32))
        zpolys["wall_zone"].append(poly)

    for st in STAIRS:
        for k in range(st.steps):
            zt = round(st.z_from + (st.z_to - st.z_from) * ((k + 1) / (st.steps + 1)))
            zb = min(st.z_from, st.z_to)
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

    # Build walls cleanly with updated East Crypt Stair (Y=192..480)
    w = _build_walls()
    # Replace the two placeholder Crypt Stair E wall chunks with exact Y=128..496 enclosures!
    w = [x for x in w if not x.name.startswith("Crypt Stair E")]
    w.append(PolyWall("Crypt Stair E F1 wall W", rect_poly(272, 128, 288, 496), 64, 240, "crypt"))
    w.append(PolyWall("Crypt Stair E F1 wall E", rect_poly(480, 128, 496, 496), 64, 240, "crypt"))
    w.append(PolyWall("Crypt Stair E F1 wall N", rect_poly(288, 480, 480, 496), 64, 240, "crypt"))
    w.append(PolyWall("Crypt Stair E B1 wall W", rect_poly(272, 192, 288, 480), -128, 48, "crypt"))
    w.append(PolyWall("Crypt Stair E B1 wall E", rect_poly(480, 192, 496, 480), -128, 48, "crypt"))
    return slabs, zpolys, w


FLOOR_SLABS, ZONE_POLYS, WALLS = _rebuild_f1_and_walls()


# --- Playable Landmarks, Holy Roman Nave Colonnade, High Altar, Crypt & Courtyard Props -----

STRUCTURES = [
    # Floor 1: Holy Roman Great Chapel Hall — WIDE OPEN NAVE!
    # 4 Romanesque colonnade pillars framing the open central nave (X=±352 -> 640u clear nave!)
    Box("Nave Colonnade SW",   "start_zone",   -384, -224, -320, -160,   64, 240, "pillar"),
    Box("Nave Colonnade SE",   "start_zone",    320, -224,  384, -160,   64, 240, "pillar"),
    Box("Nave Colonnade NW",   "start_zone",   -384,  192, -320,  256,   64, 240, "pillar"),
    Box("Nave Colonnade NE",   "start_zone",    160,  192,  224,  256,   64, 240, "pillar"),
    # Raised Holy Roman High Altar at the north apse center (clear of North Cloister Door 4!)
    Box("High Chapel Altar",   "start_zone",   -112,  384,  112,  464,   64, 118, "altar"),

    # Floor 2: Triforium Balcony Columns (offset 16u outside Atrium balustrade -> 0 overlap!)
    Box("Gallery Column SW",   "keep_f2_zone", -400, -224, -336, -160,  256, 432, "pillar"),
    Box("Gallery Column SE",   "keep_f2_zone",  336, -224,  400, -160,  256, 432, "pillar"),
    Box("Gallery Column NW",   "keep_f2_zone", -400,  224, -336,  288,  256, 432, "pillar"),
    Box("Gallery Column NE",   "keep_f2_zone",  336,  224,  400,  288,  256, 432, "pillar"),
    Box("Royal Banquet Table", "keep_f2_zone", -176,  416,  176,  480,  256, 296, "table"),

    # Floor 3: Belfry Crown Pavilion Piers + Soaring Bell Tower Spire (Z=448 -> Z=960!)
    Box("Bell Tower Spire",    "keep_f3_zone", -112,  -48,  112,  176,  448, 960, "bell_tower"),
    Box("Belfry Pier SW",      "keep_f3_zone", -320, -224, -272, -176,  448, 624, "pillar"),
    Box("Belfry Pier SE",      "keep_f3_zone",  272, -224,  320, -176,  448, 624, "pillar"),
    Box("Belfry Pier NW",      "keep_f3_zone", -320,  304, -272,  352,  448, 624, "pillar"),
    Box("Belfry Pier NE",      "keep_f3_zone",  272,  304,  320,  352,  448, 624, "pillar"),

    # Basement B1: Underground Crypt Vault Pillars & Royal Sarcophagi (Z=-128..48)
    Box("Crypt Vault Pier SW", "crypt_zone",   -320, -256, -256, -192, -128,  48, "crypt_pillar"),
    Box("Crypt Vault Pier SE", "crypt_zone",    256, -256,  320, -192, -128,  48, "crypt_pillar"),
    Box("Crypt Sarcophagus W", "crypt_zone",   -160,  -48,  -48,  128, -128, -40, "tomb"),
    Box("Crypt Sarcophagus E", "crypt_zone",     48,  -48,  160,  128, -128, -40, "tomb"),

    # Exterior Courtyard Centerpiece Landmarks
    Box("Toll Cart",           "south_bailey",  -80, -1040,   80,  -848,  64, 136, "cart"),
    Box("Hay Wagon",           "east_bailey",  1216,   -80, 1376,   144,  64, 128, "wagon"),
    Box("Stone Well",          "west_bailey", -1376,   -32, -1216,  128,  64, 160, "well"),
    Box("Smithy Hearth & Bell","forge_zone",  -1248,  -960, -1088,  -816,  32, 160, "smithy"),
    Box("Abbey Stone Cross",   "north_bailey",  -80,  1040,   80,  1200,  64, 208, "gravestone"),
]

# Indoor lighting volumes for walk.html
INDOORS = [
    (KEEP_IX1, KEEP_IY1, KEEP_IX2, KEEP_IY2, -128,  48),  # Underground Crypt Basement B1
    (KEEP_IX1, KEEP_IY1, KEEP_IX2, KEEP_IY2,   64, 240),  # Great Chapel Hall F1
    (KEEP_IX1, KEEP_IY1, KEEP_IX2, KEEP_IY2,  256, 432),  # Triforium Gallery F2
    (-320, -224, 320, 352, 448, 624),                      # Belfry Crown Pavilion F3
]


# --- Player Start (INSIDE GREAT CHAPEL HALL!), Perks, Mystery Boxes, Power & Spawns ---------

STARTS = [
    Spot("spawn_1", "start_zone", 0, -352, 64, "player", "Inside Holy Roman Great Chapel Hall (F1) facing the High Altar"),
]

ITEMS = [
    # 7 Perks
    Item("Quick Revive",     "perk",  "start_zone",   -448,  -416,   64,  90, "Great Chapel Hall F1 south wall"),
    Item("Juggernog",        "perk",  "keep_f2_zone",  688,    64,  256, 180, "Triforium Gallery F2 east balcony"),
    Item("Deadshot",         "perk",  "keep_f3_zone",    0,  -416,  448,  90, "Belfry Crown F3 south battlement"),
    Item("Mule Kick",        "perk",  "east_bailey",  1504,  -576,   64, 180, "East Stables Yard by Brewmaster's Tavern"),
    Item("Speed Cola",       "perk",  "west_bailey", -1536,   384,   64,   0, "West Herbary Yard north garden"),
    Item("Double Tap",       "perk",  "forge_zone",  -1152, -1152,   32,  90, "SW Forge beside Waterwheel Millhouse"),
    Item("Stamin-Up",        "perk",  "wall_zone",    2144,   224,  208, 180, "East 360° Wall Walk outer battlement"),

    # 5 Mystery Box Spots
    Item("chest_f2",         "box",   "keep_f2_zone",    0,   544,  256, 270, "Triforium Gallery F2 north balcony"),
    Item("chest_f3",         "box",   "keep_f3_zone",  656,    64,  448, 180, "Belfry Crown F3 east overlook"),
    Item("chest_east",       "box",   "east_bailey",   864,  -448,   64,   0, "East Stables Yard beside Castle wall"),
    Item("chest_west",       "box",   "west_bailey",  -864,   320,   64, 180, "West Herbary Yard beside Castle wall"),
    Item("chest_north",      "box",   "north_bailey",  448,  1120,   64, 270, "North Abbey Yard lawn"),

    # Key Objectives (POWER SWITCH OUTSIDE IN SW FORGE; PACK-A-PUNCH UNDERGROUND IN CRYPT B1!)
    Item("Pack-a-Punch",     "pap",   "crypt_zone",      0,  -400, -128,  90, "Underground Crypt Basement (B1) south shrine"),
    Item("Waterwheel Power", "power", "forge_zone",  -1440,  -912,   32,   0, "Outside SW Forge beside Royal Blacksmith Foundry"),

    # 3 Waterwheel Quest Parts
    Item("Sluice Crank",     "part",  "west_bailey", -1152,  -352,   64,  90, "West Herbary Yard stone bench"),
    Item("Drive Belt",       "part",  "east_bailey",  1472,   576,   64, 180, "East Stables Yard barn rack"),
    Item("Pot of Tallow",    "part",  "north_bailey", -448,  1280,   64, 270, "North Abbey Yard scriptorium bench"),
]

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
        Spot("S1",   "start_zone",   -160,  -384,   64),
        Spot("S2",   "start_zone",    160,  -384,   64),
        Spot("S3",   "start_zone",   -608,   480,   64),
        Spot("S4",   "start_zone",    608,   480,   64),
    ],
    "keep_f2_zone": [
        Spot("F2_1", "keep_f2_zone", -384,  -384,  256),
        Spot("F2_2", "keep_f2_zone",  384,  -384,  256),
        Spot("F2_3", "keep_f2_zone", -384,   480,  256),
        Spot("F2_4", "keep_f2_zone",  384,   480,  256),
    ],
    "keep_f3_zone": [
        Spot("F3_1", "keep_f3_zone", -512,  -352,  448),
        Spot("F3_2", "keep_f3_zone",  512,  -352,  448),
        Spot("F3_3", "keep_f3_zone", -384,   480,  448),
        Spot("F3_4", "keep_f3_zone",  384,   480,  448),
    ],
    "crypt_zone": [
        Spot("CR1",  "crypt_zone",   -544,  -352, -128),
        Spot("CR2",  "crypt_zone",    544,  -352, -128),
        Spot("CR3",  "crypt_zone",   -576,   384, -128),
        Spot("CR4",  "crypt_zone",    576,   384, -128),
    ],
    "south_bailey": [
        Spot("SB1",  "south_bailey", -480,  -736,   64),
        Spot("SB2",  "south_bailey",  480,  -736,   64),
        Spot("SB3",  "south_bailey", -480, -1248,   64),
        Spot("SB4",  "south_bailey",  480, -1248,   64),
    ],
    "east_bailey": [
        Spot("EB1",  "east_bailey",  1152,  -896,   64),
        Spot("EB2",  "east_bailey",  1472,  -256,   64),
        Spot("EB3",  "east_bailey",  1472,   448,   64),
        Spot("EB4",  "east_bailey",  1152,   960,   64),
    ],
    "west_bailey": [
        Spot("WB1",  "west_bailey", -1152,  -320,   64),
        Spot("WB2",  "west_bailey", -1536,  -256,   64),
        Spot("WB3",  "west_bailey", -1536,   384,   64),
        Spot("WB4",  "west_bailey", -1152,   448,   64),
    ],
    "forge_zone": [
        Spot("FG1",  "forge_zone",  -1024,  -768,   32),
        Spot("FG2",  "forge_zone",  -1024, -1216,   32),
        Spot("FG3",  "forge_zone",  -1504,  -768,   32),
        Spot("FG4",  "forge_zone",  -1280, -1200,   32),
    ],
    "north_bailey": [
        Spot("NB1",  "north_bailey", -480,   864,   64),
        Spot("NB2",  "north_bailey",  480,   864,   64),
        Spot("NB3",  "north_bailey", -960,  1120,   64),
        Spot("NB4",  "north_bailey",  480,  1344,   64),
    ],
    "wall_zone": _WALL_SPAWNS,
}

HOMES = {
    "start_zone":   (0, -352),
    "keep_f2_zone": (0, -352),
    "keep_f3_zone": (0, -352),
    "crypt_zone":   (0, -256),
    "south_bailey": (0, -688),
    "east_bailey":  (1024, 64),
    "west_bailey":  (-1024, 64),
    "forge_zone":   (-1056, -1024),
    "north_bailey": (0, 848),
    "wall_zone":    (2144, 64),
}

WALL_LOOP_PTS = [
    (round(OVAL_CX + 2144 * cos(2 * pi * (k + 0.5) / N_OVAL)),
     round(OVAL_CY + 1856 * sin(2 * pi * (k + 0.5) / N_OVAL)))
    for k in range(N_OVAL)
]
WALL_LOOP_PTS.append(WALL_LOOP_PTS[0])

BAILEY_RING_PTS = [
    (-480, 1120), (-320, 1280), (320, 1280), (480, 1120), (1120, 1120),
    (1120, 64), (1120, -1024), (480, -1024), (320, -1184), (-320, -1184),
    (-480, -1024), (-1024, -1024), (-1024, -768), (-1280, -768),
    (-1280, -352), (-1024, -352), (-1024, 448), (-1280, 448), (-1280, 928),
    (-1024, 928), (-1024, 1120), (-480, 1120),
]

ROUTES = [
    Route("L1",  "Great Chapel Hall (F1) open nave loop", "start_zone",   True,   64, [
        (-224, -352), (224, -352), (224, 128), (-224, 128), (-224, -352),
    ]),
    Route("L2",  "Triforium Gallery (F2) balcony loop",   "keep_f2_zone", True,  256, [
        (-448, -368), (448, -368), (448, 368), (-448, 368), (-448, -368),
    ]),
    Route("L3",  "Belfry Crown (F3) rooftop loop",        "keep_f3_zone", True,  448, [
        (-416, -352), (416, -352), (416, 448), (-416, 448), (-416, -352),
    ]),
    Route("L4",  "South Gate Yard cart loop",             "south_bailey", True,   64, [
        (-384, -1216), (384, -1216), (384, -704), (-384, -704), (-384, -1216),
    ]),
    Route("L5",  "East Stables wagon loop",               "east_bailey",  True,   64, [
        (1024, -448), (1536, -448), (1536, 448), (1024, 448), (1024, -448),
    ]),
    Route("L6",  "West Herbary well loop",                "west_bailey",  True,   64, [
        (-1536, -288), (-1024, -288), (-1024, 384), (-1536, 384), (-1536, -288),
    ]),
    Route("L7",  "SW Forge & Power foundry loop",         "forge_zone",   True,   32, [
        (-1360, -928), (-1200, -1088), (-976, -1088), (-976, -704), (-1360, -704), (-1360, -928),
    ]),
    Route("L8",  "360° Wall Walk battlement loop",        "wall_zone",    True,  208, WALL_LOOP_PTS),
    Route("L9",  "North Abbey & Graveyard loop",          "north_bailey", True,   64, [
        (-1024, 832), (384, 832), (384, 1344), (-1024, 1344), (-1024, 832),
    ]),
    Route("L10", "Crypt Basement (B1) underground loop",  "crypt_zone",   True, -128, [
        (-544, -352), (544, -352), (544, 160), (192, 160), (192, 224), (-192, 224), (-192, 160), (-544, 160), (-544, -352),
    ]),
    Route("R",   "Outer Bailey 360° ring around Castle",  "south_bailey", True,   64, BAILEY_RING_PTS),
    Route("G",   "Grand Chapel + Bailey full lap",        "start_zone",   True,   64, [
        (0, -352), (0, -704), (384, -704), (384, -1024), (1120, -1024),
        (1120, 64), (1120, 1120), (384, 1120), (384, 832), (0, 832),
        (0, 528), (-192, 528), (-192, -352), (0, -352),
    ]),
]


def home_of(key):
    return HOMES[key]


def home3_of(key):
    x, y = HOMES[key]
    return x, y, ZONE_BY_KEY[key].z


# --- 3D Multi-Layer Walkability Grid & Automated Checks -------------------------------------

def floor_at(x, y, near_z=None):
    cand = [fs.z for fs in FLOOR_SLABS if point_in_poly(x, y, fs.poly)]
    if not cand:
        return None
    return max(cand) if near_z is None else min(cand, key=lambda fz: abs(fz - near_z))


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
    # Block solid masonry under each stair step so players can't walk inside stair foundations
    for st in STAIRS:
        if abs(st.z_to - st.z_from) >= 128:
            lo = min(st.z_from, st.z_to)
            for k in range(st.steps):
                zt = round(st.z_from + (st.z_to - st.z_from) * ((k + 1) / (st.steps + 1)))
                if zt - lo > STEP_UP:
                    if st.dir == "N":
                        d = (st.y2 - st.y1) / st.steps
                        sp = rect_poly(st.x1, round(st.y1 + k * d, 1), st.x2, round(st.y1 + (k + 1) * d, 1))
                    elif st.dir == "S":
                        d = (st.y2 - st.y1) / st.steps
                        sp = rect_poly(st.x1, round(st.y2 - (k + 1) * d, 1), st.x2, round(st.y2 - k * d, 1))
                    elif st.dir == "E":
                        d = (st.x2 - st.x1) / st.steps
                        sp = rect_poly(round(st.x1 + k * d, 1), st.y1, round(st.x1 + (k + 1) * d, 1), st.y2)
                    else:
                        d = (st.x2 - st.x1) / st.steps
                        sp = rect_poly(round(st.x2 - (k + 1) * d, 1), st.y1, round(st.x2 - k * d, 1), st.y2)
                    _block_poly_3d(grid, sp, lo, zt - 1)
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
            mask = [
                (g["bl"][0] - nx * 24.0, g["bl"][1] - ny * 24.0),
                (g["br"][0] - nx * 24.0, g["br"][1] - ny * 24.0),
                g["fr"], g["fl"],
            ]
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
        problems.append(f"{lost} walkable 3D floor cells cannot be reached from Great Chapel Hall (F1)")

    for s in STARTS:
        if not at3d(reach["start_zone"], s.x, s.y, s.z):
            problems.append(f"Player start {s.name} is not reachable in Great Chapel Hall (F1)")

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
        if z.key in ("keep_f2_zone", "keep_f3_zone", "crypt_zone"):
            continue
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
        if wall.z1 >= 240 or wall.z2 <= 48:
            continue
        col = "#737a82" if wall.kind == "parapet" else "#3e4248" if wall.kind == "keep" else "#4a4e54"
        parts.append(f'<polygon points="{pts_str(wall.poly)}" fill="{col}"/>')
    for ct in CASTLE_TURRETS:
        parts.append(f'<circle cx="{sx(ct.x):.1f}" cy="{sy(ct.y):.1f}" r="{ct.r * scale:.1f}" fill="#585d66" stroke="#111" stroke-width="1.2"/>')
    for b in STRUCTURES:
        if b.z1 >= 240 or b.z2 <= 48:
            continue
        col = "#8c3333" if b.kind == "altar" else "#69645d"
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
        if z.key in ("keep_f2_zone", "keep_f3_zone", "crypt_zone"):
            continue
        hx, hy = home_of(z.key)
        lbl = "Great Chapel Hall (B1/F1/F2/F3)" if z.key == "start_zone" else f"{z.name} (z={z.z})"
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
- **4-Level Holy Roman Central Castle (`1,536 × 1,152`):** Centered at `(0, 64)`:
  - **Basement (`crypt_zone`, `B1`, `Z=-128`):** Power-locked vaulted underground Crypt directly beneath the castle (`Pack-a-Punch`), entered via two cellar staircases (from inside Great Chapel Hall & from North Abbey Graveyard)
  - **Floor 1 (`start_zone`, `F1`, `Z=64`):** Wide-open double-height **Holy Roman Great Chapel Hall** (SPAWN INSIDE!) with colonnaded nave, High Altar, and twin sweeping staircases hugging BOTH the West & East side walls
  - **Floor 2 (`keep_f2_zone`, `F2`, `Z=256`):** Open wrap-around **Triforium Balcony Gallery** (`640 × 512` open central atrium overlooking the Great Chapel Hall below!)
  - **Floor 3 (`keep_f3_zone`, `F3`, `Z=448`):** Crenellated **Belfry Crown** with 4 corner turrets (`Z=824`), 2 South Barbican towers (`Z=672`), and soaring **Bell Tower Spire (`Z=960`)**
- **Spawn INSIDE → Buy Outside to Power:** Buy castle exit gates (`Doors 1–4`) into the outer Bailey yards to reach the **Waterwheel Power Switch** in `SW Forge & Mill`
- **Inner & Outer Wall Villages:** 14 solid inner-wall buildings inside `OVAL_IN` + 14 scenic outer-wall buildings outside `OVAL_OUT` + full 360° elevated `Wall Walk` (`Z=208`)

## Zones (10 — 4 Stacked Castle Levels + 5 Exterior Bailey Yards + 360° Wall Walk)

| Area | Script key | Floor Z | Spawns | Perk |
|---|---|---:|---:|---|
{zone_rows}

## Doors (19, all 192 wide)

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
        f"Castle Zvonov (v0.7 Holy Roman Chapel + Crypt B1): {len(ZONES)} zones, {len(DOORS)} doors, "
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
