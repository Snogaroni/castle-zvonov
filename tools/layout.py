"""Castle Zvonov (zm_zvonov) — v0.16 the Charnel Tower, covered walks and cobblestone paths.

Single source of truth for the whole map. The outline of the central castle itself lives in tools/castle.py.
  - Central castle around (0, 64), four levels: Crypt B1 (Z=-128), Great Chapel Hall F1 (Z=64, spawn),
    Triforium Gallery F2 (Z=256, atrium inside, wrap-around balcony outside), Belfry Crown F3 (Z=448)
  - Concentric double oval outer walls (4,576 x 4,000), 360° Wall Walk (Z=208), 8 outer bastion towers
  - Solid buildings along the inside and outside of the wall
  - tools/village.py: the main gate, the drawbridge, the village outside, and the houses you can walk into
  - tools/walks.py: the round Charnel Tower over the way down to the Crypt, and the covered walks from the balcony to the outer wall
  - Automated 3D multi-layer walkability, door isolation, staircase rise, and loop-width checks

Run:
  py tools/layout.py        check everything and write docs/castle-map.svg + docs/LAYOUT.md
  py tools/layout.py 3d     also rebuild the walkable 3D browser castle (docs/castle-3d.html)
"""
import random
from collections import deque
from html import escape
from math import atan2, cos, degrees, hypot, pi, sin
from pathlib import Path
from typing import NamedTuple
import sys

import castle as C
import village as V
import walks as W
import atmosphere as ATM
import belltower as B
import gallery as GA
import hall as H
import tombs as TB
import forge as FO
import rooftop as RT
import gateyard as SG
import stables as ST
import herbary as HB
import roofs as RF
import yards as YD
import ground as G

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
GX, GY, GW, GH = -2560, -3328, 320, 364

# --- Concentric Double 24-Segment Oval Perimeter (Half-Step Rotated, Snapped Cardinals) -----

OVAL_CX, OVAL_CY = 0, 64
N_OVAL = 24
RX_IN, RY_IN = 2016, 1728
RX_MID_IN, RY_MID_IN = 2080, 1792
RX_MID_OUT, RY_MID_OUT = 2240, 1952
RX_OUT, RY_OUT = 2304, 2016


def _oval_ring(rx, ry, card_x, card_yn, card_ys, south):
    """south: half the length of the straight stretch at the main gate."""
    pts = []
    for k in range(N_OVAL):
        a = 2 * pi * (k + 0.5) / N_OVAL
        x = round(OVAL_CX + rx * cos(a))
        y = round(OVAL_CY + ry * sin(a))
        pts.append((x, y))
    pts[5] = (pts[5][0], card_yn)
    pts[6] = (pts[6][0], card_yn)
    pts[17] = (-south, card_ys)
    pts[18] = (south, card_ys)
    pts[0] = (card_x, pts[0][1])
    pts[23] = (card_x, pts[23][1])
    pts[11] = (-card_x, pts[11][1])
    pts[12] = (-card_x, pts[12][1])
    return pts


OVAL_IN = _oval_ring(RX_IN, RY_IN, 2000, 1776, V.IN, V.FLAT[0])
OVAL_MID_IN = _oval_ring(RX_MID_IN, RY_MID_IN, 2064, 1840, V.WALK_IN, V.FLAT[1])
OVAL_MID_OUT = _oval_ring(RX_MID_OUT, RY_MID_OUT, 2224, 2000, V.WALK_OUT, V.FLAT[2])
OVAL_OUT = _oval_ring(RX_OUT, RY_OUT, 2288, 2064, V.OUT, V.FLAT[3])
OVAL_POLY = OVAL_MID_OUT
V.make(OVAL_IN, OVAL_OUT)
W.make(OVAL_IN)
B.make()
H.make()
GA.make()
TB.make()
FO.make()
RT.make()
SG.make()
ST.make()
HB.make()
YD.make()
ATM.make(OVAL_MID_IN, OVAL_MID_OUT)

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
    kind: str = "wall"  # wall | parapet | rail | keep | keep_parapet | crypt, and the ones in tools/village.py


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
    z_bot_mode: str = "floor"  # "floor" (min(z_from,z_to)) | "open" (timber treads with nothing under them)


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


class WallBuilding(NamedTuple):
    name: str
    seg: int
    offset: float
    width: int
    depth: int
    h_wall: int
    roof_style: str    # hip, lean or spire: see tools/roofs.py
    roof_h: int
    wall_mat: str
    top: str           # gallery, turret or nothing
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


# --- 11 Zones (4 Stacked Castle Levels B1/F1/F2/F3 + 5 Bailey Yards + 360° Wall Walk + the Village) -------

ZONES = [
    Zone("start_zone",   "Great Chapel Hall (F1)",  64,   56, 248, "#e6d8be", "SPAWN INSIDE · Wide-open Holy Roman nave, twin side staircases & High Altar"),
    Zone("keep_f2_zone", "Triforium Gallery (F2)", 256,  248, 440, "#d4c0b0", "Open wrap-around 2nd-story balcony overlooking Great Hall · Juggernog"),
    Zone("keep_f3_zone", "Belfry Crown (F3)",      448,  440, 864, "#c7ccd6", "3rd-story battlements, 4 corner turrets & the Bell Tower, with twin winding stairs up to the bell (Z 640) · Deadshot"),
    Zone("crypt_zone",   "Crypt Basement (B1)",   -128, -160,  56, "#8c929e", "Power-locked vaulted underground Crypt directly beneath the Castle · Pack-a-Punch"),
    Zone("south_bailey", "South Gate Yard",         64,  -16, 512, "#dcd4c0", "Main yard outside Castle South Portcullis · Main Gate & the tight Gate Stair"),
    Zone("east_bailey",  "East Stables Yard",       64,  -16, 512, "#cfc0a2", "Stables & Armory buildings · walk-in Brewhouse with Mule Kick & E Wall Walk"),
    Zone("west_bailey",  "West Herbary Yard",       64,  -16, 512, "#b5c79e", "Herb Garden, walk-in Herbalist's House & W Wall Walk gate · Speed Cola"),
    Zone("forge_zone",   "SW Forge & Mill",         32,  -16, 512, "#c7b29e", "OUTSIDE POWER SWITCH + bell furnace, casting pit, smithy & mill · Double Tap"),
    Zone("north_bailey", "North Abbey Yard",        64,  -16, 512, "#c6c0d4", "Abbey Cloister, Scriptorium, Graveyard & the round Charnel Tower over the Crypt · N Wall Walk"),
    Zone("wall_zone",    "360° Wall Walk",         208,  192, 512, "#bec4cc", "Full 360° concentric elevated walkway, through the room over the Main Gate"),
    Zone("village_zone", "Village",                   0, -136, 512, "#b9a888", "Outside the wall, behind its own wooden palisade · walk-in Bell Tavern with Stamin-Up & Weaver's Cottage"),
]
ZONE_BY_KEY = {z.key: z for z in ZONES}


# --- 25 Doors between areas (23 Buyable + 2 Power-Locked Crypt Gates). House doors (22 to 25) are in tools/village.py ----

DOORS = [
    # 4 Castle Ground-Floor Exit Doors (buy your way OUTSIDE the Great Chapel Hall!)
    Door(1,  "start_zone",   "south_bailey",   -96,  -512,    96,  -480,  64,  750, "South Chapel Portcullis"),
    Door(2,  "start_zone",   "east_bailey",    944,   104,   976,   296,  64,  750, "East Wing Postern"),
    Door(3,  "start_zone",   "west_bailey",   -976,   104,  -944,   296,  64,  750, "West Wing Archway"),
    Door(4,  "start_zone",   "north_bailey",   -96,   864,    96,   896,  64, 1000, "North Apse Cloister Gate"),

    # 4 Sweeping Side-Wall Grand Staircase Doors (West & East sides of Great Hall: F1->F2->F3)
    Door(5,  "start_zone",   "keep_f2_zone",  -736,  -352,  -544,  -288,  64, 1000, "West Side Grand Stair (F1→F2)"),
    Door(6,  "start_zone",   "keep_f2_zone",   544,  -352,   736,  -288,  64, 1000, "East Side Grand Stair (F1→F2)"),
    Door(7,  "keep_f2_zone", "keep_f3_zone",  -736,   192,  -544,   256, 256, 1250, "West Belfry Stair (F2→F3)"),
    Door(8,  "keep_f2_zone", "keep_f3_zone",   544,   192,   736,   256, 256, 1250, "East Belfry Stair (F2→F3)"),

    # 5 Outer Bailey Ring Doors (full 360° exterior loop around the Castle!)
    Door(9,  "south_bailey", "east_bailey",    768, -1120,   832,  -928,  64, 1000, "SE Bailey Arch"),
    Door(10, "south_bailey", "forge_zone",    -832, -1120,  -768,  -928,  64, 1000, "SW Forge Arch (to Power)"),
    Door(11, "west_bailey",  "forge_zone",   -1376,  -576, -1184,  -512,  64, 1000, "West Mill Arch (to Power)"),
    Door(12, "north_bailey", "crypt_zone",   *W.DOOR,  64,    0, "Charnel Tower Crypt Gate (to B1)"),
    Door(13, "start_zone",   "crypt_zone",     336,   128,   528,   192,  64,    0, "Chapel Altar Crypt Gate (to B1)"),
    Door(14, "north_bailey", "east_bailey",    768,  1024,   832,  1216,  64, 1000, "NE Abbey Arch"),
    Door(15, "west_bailey",  "north_bailey", -1376,   640, -1184,   704,  64, 1000, "NW Cloister Arch"),

    # 4 Cardinal Wall Walk Gatehouse Doors (N/E/S/W up to Z 208 360° Wall Walk)
    Door(16, "north_bailey", "wall_zone",      -96,  1776,    96,  1840, 208, 1000, "North Wall Walk Gate"),
    Door(17, "east_bailey",  "wall_zone",     2000,   -32,  2064,   160, 208, 1000, "East Wall Walk Gate"),
    Door(18, "south_bailey", "wall_zone",     -480, -1712,  -352, -1648, 208, 1000, "Gate Stair (tight)"),
    Door(19, "west_bailey",  "wall_zone",    -2064,   -32, -2000,   160, 208, 1000, "West Wall Walk Gate"),

    # The way out to the village, and the way back in over the wall
    Door(20, "south_bailey", "village_zone",   -96, -1936,    96, -1904,   0, 1250, "Main Gate Drawbridge"),
    Door(21, "village_zone", "wall_zone",      224, -1936,   352, -1872, 208, 1000, "Timber Stair (tight)"),

    # The covered walks between the balcony and the outer wall, the stair around the Charnel Tower, and the Forge's corner stair
    Door(26, "north_bailey", "keep_f2_zone", *W.LANDING_DOOR, 256, 1000, "Charnel Tower Stair (tight)"),
    *(Door(w.n, "keep_f2_zone", "wall_zone", round((w.west + w.east) / 2) - 64, w.door - 16, round((w.west + w.east) / 2) + 64, w.door, 256, 1000, w.tag) for w in W.WALKS),
    Door(29, "forge_zone",   "wall_zone",     -960, -1436,  -832, -1412, 208, 1000, "Forge Corner Stair (tight)"),
]
TIGHT = {12, 18, 21, 26, 27, 28, 29}  # narrow on purpose: choke points
DOOR_BY_NUM = {d.n: d for d in DOORS}


# --- Staircases (all step rise <= 16u) --------------------------------------------------------

STAIRS = [
    # 4 Sweeping Side-Wall Castle Grand Staircases (hugging West & East walls: F1->F2->F3)
    Stair("Great Hall West Stair (F1→F2)", "keep_f2_zone", -736,  -288,  -544,     0,   64,  256, 11, "N", "floor"),
    Stair("Great Hall East Stair (F1→F2)", "keep_f2_zone",  544,  -288,   736,     0,   64,  256, 11, "N", "floor"),
    Stair("Gallery West Stair (F2→F3)",    "keep_f3_zone", -736,   256,  -544,   544,  256,  448, 11, "N", "floor"),
    Stair("Gallery East Stair (F2→F3)",    "keep_f3_zone",  544,   256,   736,   544,  256,  448, 11, "N", "floor"),

    # The Crypt's cellar stair inside the hall (Z=64 -> B1 Z=-128). The other way down winds around inside the Charnel Tower
    Stair("Chapel Crypt Cellar Stairs (F1→B1)", "crypt_zone",  336,  192,  528,  480,   64, -128, 11, "N", "floor"),

    # 2 Forge Elevation Steps (Z 64 -> Z 32)
    Stair("Door 10 Forge steps", "forge_zone",  -864, -1120,  -832,  -928,  64,  32,  1, "W", "floor"),
    Stair("Door 11 Mill steps",  "forge_zone", -1376,  -608, -1184,  -576,  64,  32,  1, "S", "floor"),

    # 3 Cardinal Wall Walk Ascents (Z 64 -> Z 208)
    Stair("North Wall Walk stairs", "north_bailey",   -96,  1520,    96,  1776,  64, 208, 8, "N", "floor"),
    Stair("East Wall Walk stairs",  "east_bailey",   1744,   -32,  2000,   160,  64, 208, 8, "E", "floor"),
    Stair("West Wall Walk stairs",  "west_bailey",  -2000,   -32, -1744,   160,  64, 208, 8, "W", "floor"),

    # The Main Gate: down through the gatehouse, up the tight stair inside it, and the timber stair from the village
    Stair("Main Gate steps",        "south_bailey",   -96, -1504,    96, -1376,  64,   0,  3, "S", "floor"),
    Stair("Gate Stair",             "south_bailey",  -352, -1648,   -96, -1512,   0, 208, 12, "W", "floor"),
    Stair("Timber Stair",           "village_zone",   224, -2208,   352, -1936,   0, 208, 12, "N", "open"),

    # Up the Forge's corner to the wall, and down from the covered walks onto it
    Stair("Forge Corner Stair",     "forge_zone",    -960, -1412,  -832, -1172,  32, 208, 10, "S", "floor"),
    *(Stair(f"{w.tag} steps",       "wall_zone",   w.west, w.door, w.east, w.down, 256, 208, 3, "N", "floor") for w in W.WALKS),
]
WINDERS = W.WINDERS + B.FLIGHTS  # the curved ones
for _st in STAIRS:  # low walls that slope along with the steps, on every stone stair up to the Wall Walk
    if "Wall Walk stairs" in _st.name:
        W.low_walls(_st)
    elif _st.name == "Forge Corner Stair":  # the wall between the yards is on its other side
        W.low_walls(_st, (-1,))


# --- Solid Medieval Buildings along the outside and inside of the wall -----------------------

OUTER_BUILDINGS = [
    WallBuilding("Cooper's Barrel Shed",    0,  0.04, 192, 132, 160, "lean",  58, "wood",       "",           False, True,  "out"),
    WallBuilding("Lord's Granary",          2,  0.00, 232, 172, 224, "hip",   86, "wood",    "gallery",    False, True,  "out"),
    WallBuilding("North Barbican Watch",    5,  0.00, 260, 188, 240, "hip",   92, "stone",      "gallery",    False, True,  "out"),
    WallBuilding("Pilgrim's Shrine",        6,  0.06, 152, 140, 184, "spire", 84, "stone",      "",           False, True,  "out"),
    WallBuilding("Gravedigger's Cottage",   8, -0.05, 196, 152, 176, "hip",   76, "wood",    "",           True,  True,  "out"),
    WallBuilding("Mortuary Ossuary",       10, -0.04, 210, 144, 188, "lean",  64, "wood", "",           False, False, "out"),
    WallBuilding("Bell-Founder's Shed",    11,  0.00, 224, 160, 196, "lean",  68, "wood",      "",           True,  True,  "out"),
    WallBuilding("Alchemist's Hut",        12,  0.06, 184, 152, 208, "hip",   88, "wood",    "gallery",    True,  True,  "out"),
    WallBuilding("Tanner's Smokehouse",     3,  0.05, 180, 132, 168, "lean",  56, "wood",       "",           True,  False, "out"),
    WallBuilding("Wheelwright's Workshop",  9,  0.00, 216, 156, 192, "hip",   78, "wood",    "",           True,  True,  "out"),
    WallBuilding("Guard's Dovecote Annex", 23,  0.00, 176, 160, 228, "spire", 96, "wood",    "",           False, True,  "out"),
]

INNER_BUILDINGS = [
    # East Stables Yard (Z=64) — 5 solid buildings. The Brewhouse is one you can walk into (tools/village.py)
    WallBuilding("Master's Stables Barn",   0,  0.00, 224, 152, 192, "hip",   80, "wood",       "",           False, True,  "in", "east_bailey",  64),
    WallBuilding("Hayloft & Tack Shed",     1,  0.00, 212, 144, 176, "lean",  56, "wood",       "",           False, False, "in", "east_bailey",  64),
    WallBuilding("East Armory & Fletcher",  2,  0.00, 228, 148, 208, "hip",   84, "wood",      "gallery",    True,  True,  "in", "east_bailey",  64),
    WallBuilding("Farrier's Shoeing Shed", 20,  0.00, 204, 136, 168, "lean",  54, "wood",       "",           True,  True,  "in", "east_bailey",  64),
    WallBuilding("Coach & Carriage House", 22,  0.00, 216, 144, 184, "lean",  62, "wood",    "",           False, True,  "in", "east_bailey",  64),

    # North Abbey & Graveyard Yard (Z=64) — 4 inner-wall abbey & mortuary buildings
    WallBuilding("Abbey Cloister Chapel",   4,  0.20, 212, 148, 224, "hip",   88, "stone",      "turret",     False, True,  "in", "north_bailey", 64),
    WallBuilding("Monks' Scriptorium",      4, -0.24, 196, 144, 200, "hip",   78, "wood",    "gallery",    True,  True,  "in", "north_bailey", 64),
    WallBuilding("Abbey Reliquary Chapel",  8,  0.00, 220, 148, 204, "hip",   80, "dark_stone", "turret",     False, False, "in", "north_bailey", 64),
    WallBuilding("Bell-Keeper's Lodge",     9, -0.04, 208, 140, 188, "lean",  62, "wood",      "",           True,  True,  "in", "north_bailey", 64),

    # SW Forge & Waterwheel (Z=32, POWER ZONE) — the mill. The open smithy, the bell furnace and the clay shed are in tools/forge.py
    WallBuilding("Waterwheel Millhouse",    14,  0.00, 224, 96, 196, "lean",  64, "wood", "",           False, True,  "in", "forge_zone",   32),

    # South Gate Yard (Z=64) — Garrison Guardhouse east of South Gate
    WallBuilding("Garrison Guardhouse",     18, -0.02, 212, 144, 208, "hip",   84, "stone",      "gallery",    True,  True,  "in", "south_bailey", 64),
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

YARDS = [
    ("South Gate Yard",         "south_bailey",  -768, -1700,   768,  -512, 64),
    ("East Stables Yard Main",  "east_bailey",    832, -1700,  2048,  1850, 64),
    ("East Stables Keep Apron", "east_bailey",    768,  -512,   832,   640, 64),
    ("West Herbary Yard",       "west_bailey",  -2048,  -512,  -768,   640, 64),
    ("SW Forge & Mill",         "forge_zone",   -2048, -1700,  -832,  -576, 32),
    ("North Abbey Yard Main",   "north_bailey", -2048,   704,   768,  1850, 64),
    ("North Abbey Keep Apron",  "north_bailey",  -768,   640,   768,   704, 64),
]


GATEHOUSE = [rect_poly(-128, V.IN, 128, V.MOUTH), rect_poly(-512, V.IN, -128, -1496)]  # the courtyard's floor stops here


def _build_floors():
    slabs = []
    zpolys = {z.key: [] for z in ZONES}

    def add_rect(name, zkey, x1, y1, x2, y2, z, z_bot=-32, clip_ring=None):
        p = clip_rect_to_oval(x1, y1, x2, y2, clip_ring) if clip_ring else rect_poly(x1, y1, x2, y2)
        if p:
            slabs.append(FloorSlab(name, zkey, p, z, z_bot))
            zpolys[zkey].append(p)

    def add_poly(name, zkey, p, z, z_bot):
        slabs.append(FloorSlab(name, zkey, p, z, z_bot))
        zpolys[zkey].append(p)

    # 1. Basement B1: Underground Crypt directly beneath the entire Castle (Z=-128)
    add_rect("Crypt Basement Floor", "crypt_zone", KEEP_X1, KEEP_Y1, KEEP_X2, KEEP_Y2, -128, -160)

    # 2. Floor 1: Great Chapel Hall (start_zone, Z=64, slab 48..64)
    # Cut out the Crypt stairwell (336..528, 192..480)
    add_rect("Chapel F1 South Nave",        "start_zone",   KEEP_X1, KEEP_Y1, KEEP_X2,      192, 64, 48)
    add_rect("Chapel F1 North-West Nave",   "start_zone",   KEEP_X1,     192,     336,  KEEP_Y2, 64, 48)
    add_rect("Chapel F1 Mid-East Aisle",    "start_zone",       528,     192, KEEP_X2,      480, 64, 48)
    add_rect("Chapel F1 NE Corner",         "start_zone",       336,     480, KEEP_X2,  KEEP_Y2, 64, 48)

    for name, p in C.room_floors():
        add_poly(f"{name} F1", "start_zone", p, 64, -32)

    # 3. Floor 2: gallery around the atrium, the tower and wing rooms, and the wrap-around outside balcony (slab 240..256)
    add_rect("Gallery F2 South",         "keep_f2_zone", KEEP_X1, KEEP_Y1, KEEP_X2,      -288, 256, 240)
    add_rect("Gallery F2 South Rim",     "keep_f2_zone",    -544,    -288,     544,      -224, 256, 240)
    add_rect("Gallery F2 West Wing S",   "keep_f2_zone",    -544,    -224, ATRIUM_X1,       0, 256, 240)
    add_rect("Gallery F2 East Wing S",   "keep_f2_zone", ATRIUM_X2,  -224,     544,         0, 256, 240)
    add_rect("Gallery F2 West Wall S",   "keep_f2_zone", KEEP_X1,    -288, KEEP_IX1,        0, 256, 240)
    add_rect("Gallery F2 East Wall S",   "keep_f2_zone", KEEP_IX2,   -288, KEEP_X2,         0, 256, 240)
    add_rect("Gallery F2 West Mid",      "keep_f2_zone", KEEP_X1,       0, ATRIUM_X1, ATRIUM_Y2, 256, 240)
    add_rect("Gallery F2 East Mid",      "keep_f2_zone", ATRIUM_X2,     0, KEEP_X2,  ATRIUM_Y2, 256, 240)
    add_rect("Gallery F2 North",         "keep_f2_zone", KEEP_X1, ATRIUM_Y2, KEEP_X2, KEEP_Y2, 256, 240)
    for name, p in C.room_floors():
        add_poly(f"{name} F2", "keep_f2_zone", p, 256, 240)
    for k, p in enumerate(C.balcony_floors()):
        add_poly(f"Balcony {k}", "keep_f2_zone", p, 256, 240)

    # 4. Floor 3: rooftop battlements, following the same outline (slab 432..448)
    add_rect("Belfry F3 South Deck",     "keep_f3_zone", KEEP_X1, KEEP_Y1, KEEP_X2,      256, 448, 432)
    add_rect("Belfry F3 Center Deck",    "keep_f3_zone",    -544,     256,     544,      544, 448, 432)
    add_rect("Belfry F3 West Wall",      "keep_f3_zone", KEEP_X1,     256, KEEP_IX1,     544, 448, 432)
    add_rect("Belfry F3 East Wall",      "keep_f3_zone", KEEP_IX2,    256, KEEP_X2,      544, 448, 432)
    add_rect("Belfry F3 North Rim",      "keep_f3_zone", KEEP_X1,     544, KEEP_X2,  KEEP_Y2, 448, 432)
    for name, p in C.room_floors():
        add_poly(f"{name} F3", "keep_f3_zone", p, 448, 432)

    # 5. 5 Exterior Bailey Yards, with the castle's footprint cut out of them
    for name, zkey, x1, y1, x2, y2, z in YARDS:
        for p in C.outside_castle(clip_rect_to_oval(x1, y1, x2, y2)):
            pieces = [(q, -32) for q in C.tidy(C.minus([p], *GATEHOUSE))] if zkey == "south_bailey" else W.cut_yard(p) if zkey == "north_bailey" else FO.cut_yard(p) if zkey == "forge_zone" else [(p, -32)]
            for piece, z_bot in pieces:
                add_poly(name, zkey, piece, z, z_bot)

    # The passage through the Main Gate, the landing at the top of its stair, the bridge, and the village
    add_rect("Main Gate passage", "south_bailey", -96, V.OUT, 96, V.STEPS, 0, -32)
    add_rect("Gate Stair landing", "south_bailey", -496, V.IN, -352, -1512, 208, -32)
    slabs.append(FloorSlab("Drawbridge", "village_zone", rect_poly(-96, V.BANK, 96, V.OUT), 0, -12))
    for p in V.ground(OVAL_OUT):
        add_poly("Village", "village_zone", p, 0, -32)

    for d in DOORS:
        if d.n <= 8 or d.n in (12, 13, 29, V.BRIDGE) or d.n in W.SWINGS:
            continue
        slabs.append(FloorSlab(f"Door {d.n} threshold", "wall_zone" if d.n == V.TIMBER_STAIR else d.a, rect_poly(d.x1, d.y1, d.x2, d.y2), d.z, -32))

    for k in range(N_OVAL):
        k2 = (k + 1) % N_OVAL
        poly = [OVAL_MID_IN[k], OVAL_MID_OUT[k], OVAL_MID_OUT[k2], OVAL_MID_IN[k2]]
        if poly_area(poly) < 0:
            poly.reverse()
        if k == 17:  # only a thin floor over the gate's passage
            slabs.append(FloorSlab("Wall Walk 17 W", "wall_zone", [OVAL_MID_IN[17], OVAL_MID_OUT[17], (-96, V.WALK_OUT), (-96, V.WALK_IN)], 208, -32))
            slabs.append(FloorSlab("Wall Walk 17 E", "wall_zone", [(96, V.WALK_IN), (96, V.WALK_OUT), OVAL_MID_OUT[18], OVAL_MID_IN[18]], 208, -32))
            slabs.append(FloorSlab("Wall Walk 17 over the gate", "wall_zone", rect_poly(-96, V.WALK_OUT, 96, V.WALK_IN), 208, 192))
        else:
            slabs.append(FloorSlab(f"Wall Walk {k}", "wall_zone", poly, 208, -32))
        zpolys["wall_zone"].append(poly)

    # The Charnel Tower, the covered walks, and where the wall is opened up for them
    for name, zkey, poly, z, z_bot in W.floors(OVAL_IN) + B.floors():
        add_poly(name, zkey, poly, z, z_bot)
    for k in sorted({g[0] for g in W.GAPS}):
        add_poly(f"Wall Walk gap {k}", "wall_zone", W.wall_gap(k, OVAL_IN, OVAL_MID_IN)[1], 208, -32)
    for p in C.tidy([clip_rect_to_oval(-960, -1700, -832, -1412)]):
        add_poly("Forge Corner landing", "wall_zone", p, 208, 192)
    for st in WINDERS:
        slabs.extend(FloorSlab(f"{st.name} s{k}", st.zone, p, z, st.z_bot, is_stair=True) for k, (p, z) in enumerate(st.treads()))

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


def _zone_volumes():
    """What each zone fills, as (shape, bottom, top). Courtyards stop under the balcony, so it counts as floor 2 up there."""
    core = [rect_poly(KEEP_X1, KEEP_Y1, KEEP_X2, KEEP_Y2)]
    rooms = [p for _, p in C.room_floors()]
    out = {}
    for z in ZONES:
        whole = lambda polys: [(p, z.z_min, z.z_max) for p in polys]
        if z.key == "crypt_zone":  # with the tunnel and the tower over it
            out[z.key] = whole(core) + [(rect_poly(W.TUNNEL[0] - 8, KEEP_Y2, W.TUNNEL[1] + 8, W.TY - W.INNER), z.z_min, z.z_min + 140), ([V.r2(p) for p in C.ngon(W.TX, W.TY, W.INNER + 12, 12)], z.z_min, 240)]
        elif z.key == "keep_f2_zone":
            out[z.key] = whole(core + rooms + C.balcony_floors() + [rect_poly(w.x1, w.start - C.RAIL, w.x2, w.door) for w in W.WALKS])
        elif z.key in ("start_zone", "keep_f3_zone"):
            out[z.key] = whole(core + rooms)
        elif z.key == "wall_zone":
            out[z.key] = whole(ZONE_POLYS[z.key])
        elif z.key == "village_zone":  # with the bridge and the timber stair
            out[z.key] = whole(V.ground(OVAL_OUT, ditch=False))
        else:
            out[z.key] = []
            for _, zkey, x1, y1, x2, y2, _ in YARDS:
                if zkey == z.key:
                    clear, under = C.split_at_balcony(clip_rect_to_oval(x1, y1, x2, y2))
                    out[z.key] += whole(clear) + [(p, z.z_min, 240) for p in under]
            for over, high in W.over_yards():  # under the covered walks it stops, the same as under the balcony
                out[z.key] = [q for p, lo, hi in out[z.key] for q in [(r, lo, hi) for r in C.tidy(C.minus([p], over))] + [(r, lo, min(hi, high)) for r in C.tidy([C._cut_to(p, over)])]]
            if z.key == "north_bailey":
                tower = [V.r2(p) for p in C.ngon(W.TX, W.TY, W.INNER + 13, 12)]
                out[z.key] = [(q, lo, hi) for p, lo, hi in out[z.key] for q in C.tidy(C.minus([p], tower))]
            if z.key == "south_bailey":  # the passage under the wall walk
                out[z.key].append((rect_poly(-96, V.OUT + 32, 96, V.IN), z.z_min, 192))
        out[z.key] += whole(rect_poly(d.x1, d.y1, d.x2, d.y2) for d in DOORS if d.a == z.key and d.n >= 9 and d.n not in (12, 13) and d.n not in W.SWINGS)
    return out


ZONE_VOLUMES = _zone_volumes()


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


# Walls between the yards. They run in under the balcony, up to the castle
DIVIDERS = [(768, -1700, 832, -512), (-832, -1700, -768, -512), (-2048, -576, -832, -512), (-2048, 640, -768, 704), (768, 640, 832, 1850)]


def _yard_height(x, y):
    """The Forge is the one yard that lies lower than the others."""
    return 32 if x < -768 and y < -512 else 64


# In front of Doors 1, 2, 3 and 4
_walls, _stones, _piers = C.arcade([(0, -850), (1160, 200), (-1160, 200), (0, 1080)], [rect_poly(*d) for d in DIVIDERS], _yard_height)
ARCADE = [  # lower where a covered walk starts
    *((p, z1, z2) for q, z1, z2 in _walls for p in C.tidy(C.minus([q], *W.openings()))),
    *((p, z1, 240) for q, z1, _ in _walls for hole in W.openings() for p in C.tidy([C._cut_to(q, hole)]) if z1 < 240),
], _stones, _piers


WALK_TOP, ROOF_TOP = 208 + C.LEDGE, 448 + C.LEDGE  # the low walls along the wall walk, and around the rooftop
WING_ARCH = (32, 192)  # where the gallery opens into the two wings, south to north


def _build_walls():
    w = []

    # 1a. Outer exterior curtain wall (24 segments, OVAL_MID_OUT -> OVAL_OUT)
    for k in range(N_OVAL):
        if k == 17:
            continue
        k2 = (k + 1) % N_OVAL
        poly = [OVAL_MID_OUT[k], OVAL_OUT[k], OVAL_OUT[k2], OVAL_MID_OUT[k2]]
        if poly_area(poly) < 0:
            poly.reverse()
        w.append(PolyWall(f"Outer parapet {k}", poly, -32, WALK_TOP, "parapet"))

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
                w.append(PolyWall(nm, p, -32, WALK_TOP, "parapet"))
        elif k == 23:
            for nm, p in (
                ("Inner parapet E-S", [OVAL_IN[23], OVAL_MID_IN[23], (2064, -32), (2000, -32)]),
                ("Inner parapet E-N", [(2000, 160), (2064, 160), OVAL_MID_IN[0], OVAL_IN[0]]),
            ):
                if poly_area(p) < 0:
                    p.reverse()
                w.append(PolyWall(nm, p, -32, WALK_TOP, "parapet"))
        elif k == 17:
            continue  # the Main Gate: tools/village.py
        elif k == 11:
            for nm, p in (
                ("Inner parapet W-N", [OVAL_IN[11], OVAL_MID_IN[11], (-2064, 160), (-2000, 160)]),
                ("Inner parapet W-S", [(-2000, -32), (-2064, -32), OVAL_MID_IN[12], OVAL_IN[12]]),
            ):
                if poly_area(p) < 0:
                    p.reverse()
                w.append(PolyWall(nm, p, -32, WALK_TOP, "parapet"))
        elif k in {g[0] for g in W.GAPS}:
            w += [PolyWall(f"Inner parapet {k}", p, -32, WALK_TOP, "parapet") for p in W.wall_gap(k, OVAL_IN, OVAL_MID_IN)[0]]
        else:
            poly = [OVAL_IN[k], OVAL_MID_IN[k], OVAL_MID_IN[k2], OVAL_IN[k2]]
            if poly_area(poly) < 0:
                poly.reverse()
            w.append(PolyWall(f"Inner parapet {k}", poly, -32, WALK_TOP, "parapet"))

    # 2. Underground Crypt Basement Perimeter Walls (Z=-128..48, resting flush on B1 floor -160..-128!)
    w.append(PolyWall("Crypt South Foundation", rect_poly(KEEP_X1, KEEP_Y1, KEEP_X2, KEEP_IY1), -128, 48, "crypt"))
    for x1, x2, z1 in ((KEEP_X1, W.TUNNEL[0], -128), (W.TUNNEL[1], KEEP_X2, -128), (*W.TUNNEL, W.TUNNEL_TOP)):  # with the way through to the Bone Tunnel
        w.append(PolyWall("Crypt North Foundation", rect_poly(x1, KEEP_IY2, x2, KEEP_Y2), z1, 48, "crypt"))
    w.append(PolyWall("Crypt West Foundation",  rect_poly(KEEP_X1, KEEP_IY1, KEEP_IX1, KEEP_IY2), -128, 48, "crypt"))
    w.append(PolyWall("Crypt East Foundation",  rect_poly(KEEP_IX2, KEEP_IY1, KEEP_X2, KEEP_IY2), -128, 48, "crypt"))

    # 3. Castle walls, one curve or corner at a time (tools/castle.py has the outline)
    clips = []
    ground_doors = [((d.x1 + d.x2) / 2, d.y1 if d.y1 == KEEP_Y1 else d.y2, d.x2 - d.x1) for d in DOORS if d.n in (1, 4)]
    ground_doors += [(976, 200, 192), (-976, 200, 192)]
    for k, side in enumerate(C.SIDES):
        def wall(level, gaps, z1, z2, kind="keep"):
            for p in side.around(gaps):
                w.append(PolyWall(f"Castle {level} {k}", p, z1, z2, kind))

        wall("F1", [g for g in (C.gap_for(side, *d) for d in ground_doors) if g], 64, 240)
        arches = [g for g in (C.gap_for(side, *d) for d in C.BALCONY_DOORS) if g]
        views = C.windows(side, arches)
        wall("F2 sill", arches, 256, 300)
        wall("F2 pier", arches + views, 300, 396)
        wall("F2 header", arches, 396, 432)
        for g in views:
            clips += [(f"F2 window {k}", p, 300, 396) for p in side.piece(*g)]
        for g in arches:
            w.extend(PolyWall(f"Castle F2 arch {k}", p, 404, 432, "keep") for p in side.piece(*g))
        if side.tower:  # a tower carries on up past the rooftop, with open arches to look out of
            top = C.TOWERS[side.tower][0]
            views = C.windows(side)
            wall("F3 sill", [], 448, ROOF_TOP)
            wall("F3 pier", views, ROOF_TOP, 580)
            wall("F3 crown", [], 580, top)
            for g in views:
                clips += [(f"F3 window {k}", p, ROOF_TOP, 580) for p in side.piece(*g)]
        else:
            wall("F3 parapet", [], 448, ROOF_TOP, "keep_parapet")
            clips += [(f"F3 parapet {k}", p, ROOF_TOP, 720) for p in side.piece(0, side.long)]
    for name, p in C.prow_solids():
        w.append(PolyWall(name, p, 64, 448, "keep"))
    w += [PolyWall(name, p if poly_area(p) > 0 else p[::-1], z1, z2, "keep") for name, p, z1, z2 in C.stair_arches()[0]]  # into the towers at the top of the stairs

    # The balcony's stone edge: arches from the ground up to the railing, with a see-through clip above it so nobody skips
    # a door by jumping off
    w += [PolyWall(f"Balcony arcade {k}", p, z1, z2, "keep") for k, (p, z1, z2) in enumerate(ARCADE[0])]
    n = len(C.EDGE)
    near = C.offset(C.EDGE, -C.RAIL - .5)  # a little in front of the stone, so there's nothing to get a foot on
    for k in range(n):
        clips += [(f"Balcony {k}", p, C.RAIL_TOP, 432) for p in C.tidy(C.minus([[C.EDGE[k], C.EDGE[(k + 1) % n], near[(k + 1) % n], near[k]]], *W.openings()))]

    # 4. Open Atrium Stone Balustrades on Floor 2 (two rows of stone — look straight DOWN into Great Chapel Hall!)
    w.append(PolyWall("Atrium F2 rail S", rect_poly(ATRIUM_X1 - 16, ATRIUM_Y1 - 16, ATRIUM_X2 + 16, ATRIUM_Y1), 256, C.RAIL_TOP, "rail"))
    w.append(PolyWall("Atrium F2 rail N", rect_poly(ATRIUM_X1 - 16, ATRIUM_Y2, ATRIUM_X2 + 16, ATRIUM_Y2 + 16), 256, C.RAIL_TOP, "rail"))
    w.append(PolyWall("Atrium F2 rail W", rect_poly(ATRIUM_X1 - 16, ATRIUM_Y1, ATRIUM_X1, ATRIUM_Y2), 256, C.RAIL_TOP, "rail"))
    w.append(PolyWall("Atrium F2 rail E", rect_poly(ATRIUM_X2, ATRIUM_Y1, ATRIUM_X2 + 16, ATRIUM_Y2), 256, C.RAIL_TOP, "rail"))

    # 5. Twin Side-Wall Grand Staircase Enclosures & Balustrades (West X=-736..-544, East X=544..736)
    # F1->F2 side staircases (open scenic balustrade along hall edge on F2; sealed inner wall on F1 so Doors 5/6 isolate F2!)
    # West F1->F2 stair: hugs outer wall X=-736, inner side wall at X=-544..-528, north back bulkhead at Y=0..16
    w.append(PolyWall("Stair F1->F2 W side", rect_poly(-544, -352, -528, 16), 64, 240, "keep"))
    w.append(PolyWall("Stair F1->F2 W back", rect_poly(-736, 0, -544, 16), 64, 240, "keep"))
    w.append(PolyWall("Stair F2 W rail E",   rect_poly(-544, -304, -528, 0), 256, C.RAIL_TOP, "rail"))
    w.append(PolyWall("Stair F2 W rail S",   rect_poly(-736, -304, -544, -288), 256, C.RAIL_TOP, "rail"))

    # East F1->F2 stair: hugs outer wall X=736, inner side wall at X=528..544, north back bulkhead at Y=0..16
    w.append(PolyWall("Stair F1->F2 E side", rect_poly(528, -352, 544, 16), 64, 240, "keep"))
    w.append(PolyWall("Stair F1->F2 E back", rect_poly(544, 0, 736, 16), 64, 240, "keep"))
    w.append(PolyWall("Stair F2 E rail W",   rect_poly(528, -304, 544, 0), 256, C.RAIL_TOP, "rail"))
    w.append(PolyWall("Stair F2 E rail S",   rect_poly(544, -304, 736, -288), 256, C.RAIL_TOP, "rail"))

    # F2->F3 side staircases (West X=-736..-544 & East X=544..736, Y=256..544)
    w.append(PolyWall("Stair F2->F3 W side", rect_poly(-544, 192, -528, 560), 256, 432, "keep"))
    w.append(PolyWall("Stair F2->F3 W back", rect_poly(-736, 544, -544, 560), 256, 432, "keep"))
    w.append(PolyWall("Stair F3 W rail E",   rect_poly(-544, 240, -528, 544), 448, ROOF_TOP, "rail"))
    w.append(PolyWall("Stair F3 W rail S",   rect_poly(-736, 240, -544, 256), 448, ROOF_TOP, "rail"))

    w.append(PolyWall("Stair F2->F3 E side", rect_poly(528, 192, 544, 560), 256, 432, "keep"))
    w.append(PolyWall("Stair F2->F3 E back", rect_poly(544, 544, 736, 560), 256, 432, "keep"))
    w.append(PolyWall("Stair F3 E rail W",   rect_poly(528, 240, 544, 544), 448, ROOF_TOP, "rail"))
    w.append(PolyWall("Stair F3 E rail S",   rect_poly(544, 240, 736, 256), 448, ROOF_TOP, "rail"))

    # 6. The Crypt's cellar stairwell inside the hall, which keeps Door 13 sealed
    # East Crypt Stair (Door 13 at Y=128..192 inside the hall, descends NORTH Y=192->480, 128 clear at the bottom)
    # Its west wall stands right under the edge of the gallery, and its east wall right under the stair wall on floor 2
    w.append(PolyWall("Crypt Stair E F1 wall W", rect_poly(320, 128, 336, 496), 64, 240, "crypt"))
    w.append(PolyWall("Crypt Stair E F1 wall E", rect_poly(528, 128, 544, 496), 64, 240, "crypt"))
    w.append(PolyWall("Crypt Stair E F1 wall N", rect_poly(336, 480, 528, 496), 64, 240, "crypt"))
    w.append(PolyWall("Crypt Stair E B1 wall W", rect_poly(320, 192, 336, 480), -128, 48, "crypt"))
    w.append(PolyWall("Crypt Stair E B1 wall E", rect_poly(528, 192, 544, 480), -128, 48, "crypt"))
    # Solid stone under Door 13, which its gate sinks into when the power comes on
    w.append(PolyWall("Crypt gate slot", rect_poly(320, 128, 544, 192), -128, 48, "crypt"))

    # The F2->F3 stairs used to lean on the outer wall. Where a wing or tower opened it up, close that side again
    for s in (-1, 1):
        # In the wings it's as thick as the castle wall and goes all the way across, with an arch to the gallery, so the
        # gallery's beams and boards end on stone
        side = lambda thick, y1, y2: rect_poly(min(s * 736, s * (736 + thick)), y1, max(s * 736, s * (736 + thick)), y2)
        for y1, y2, z1, z2, kind, thick in ((192, 400, 256, 432, "keep", C.WALL), (400, 560, 256, 432, "keep", 16), (240, 516, 448, ROOF_TOP, "rail", 16)):  # the rail stops at the way into the tower
            there = [x.poly for x in w if x.name.startswith("Castle F") and x.z1 < z2 and x.z2 > z1]
            for p in C.tidy(C.minus([side(thick, y1, y2)], *there)):
                w.append(PolyWall("Stair F2->F3 outer side", p, z1, z2, kind))
        w.append(PolyWall("Castle F2 arch wing", side(C.WALL, *WING_ARCH), 404, 432, "keep"))

    # Nobody can stand on the low walls around the stairs, where zombies can't reach
    clips += [(x.name, x.poly, x.z2, 432 if x.z2 < 432 else 720) for x in w if x.kind == "rail" and x.name.startswith("Stair F")]

    # 7. 5 Radial Bailey Quadrant Divider Walls (flush from Central Castle corners -> OVAL_IN, 0 free-standing!)
    w += _split_wall_v("Divider SE (South↔East)",   768,  832, -1700,  -512, -32, 320, DOORS, "wall")
    w += _split_wall_v("Divider SW (South↔Forge)", -832, -768, -1700,  -512, -32, 320, DOORS, "wall")
    w += _split_wall_h("Divider W (West↔Forge)",  -2048, -832,  -576,  -512, -32, 320, DOORS, "wall")
    w += _split_wall_h("Divider NW (West↔North)", -2048, -768,   640,   704, -32, 320, DOORS, "wall")
    w += _split_wall_v("Divider NE (North↔East)",   768,  832,   640,  1850, -32, 320, DOORS, "wall")

    # The castle's towers and balcony sit where the dividers used to end, so trim them: gone inside, low underneath
    for x in [x for x in w if x.name.startswith("Divider")]:
        w.remove(x)
        clear, under = C.split_at_balcony(x.poly)
        w += [x._replace(poly=p) for p in clear] + [x._replace(poly=p, z2=240) for p in under]

    # 8. The Forge's corner stair: the stone under its landing, and a wall beside that, so the gate is the only way through
    for p in C.tidy([clip_rect_to_oval(-960, -1700, -832, -1412)]):
        w.append(PolyWall("Forge Corner landing foot", p, 32, 192, "gate"))
    for p in C.tidy([clip_rect_to_oval(-976, -1700, -960, -1412)]):
        w.append(PolyWall("Forge Corner landing rail", p, 32, WALK_TOP, "rail"))
        clips.append(("Forge Corner landing", p, WALK_TOP, V.SKY))
    w += [PolyWall(*x) for x in V.WALLS]
    return w, clips + V.CLIPS


WALLS, CLIPS = _build_walls()


# --- Playable Landmarks, Holy Roman Nave Colonnade, High Altar, Crypt & Courtyard Props -----

STRUCTURES = [
    # Floor 1: Holy Roman Great Chapel Hall — WIDE OPEN NAVE!
    # 3 Romanesque colonnade pillars framing the open central nave. The Crypt entrance holds up the fourth (NE) corner
    Box("Nave Colonnade SW",   "start_zone",   -384, -224, -320, -160,   64, 240, "pillar"),
    Box("Nave Colonnade SE",   "start_zone",    320, -224,  384, -160,   64, 240, "pillar"),
    Box("Nave Colonnade NW",   "start_zone",   -384,  192, -320,  256,   64, 240, "pillar"),
    # Raised Holy Roman High Altar at the north apse center (clear of North Cloister Door 4!)
    Box("High Chapel Altar",   "start_zone",   -112,  384,  112,  464,   64, 118, "altar"),

    # Floor 2: Triforium Balcony Columns (offset 16u outside Atrium balustrade -> 0 overlap!)
    Box("Gallery Column SW",   "keep_f2_zone", -400, -224, -336, -160,  256, 432, "pillar"),
    Box("Gallery Column SE",   "keep_f2_zone",  336, -224,  400, -160,  256, 432, "pillar"),
    Box("Gallery Column NW",   "keep_f2_zone", -400,  224, -336,  288,  256, 432, "pillar"),
    Box("Gallery Column NE",   "keep_f2_zone",  336,  224,  400,  288,  256, 432, "pillar"),

    # Posts under the open tower tops
    *(Box(f"{name} Post {k}", "keep_f3_zone", x - 12, y - 12, x + 12, y + 12, 448, C.TOWERS[name][0], "post")
      for k, (name, x, y) in enumerate(C.tower_posts())),

    # Basement B1: Underground Crypt Vault Pillars, and what PROPS below stacks in the middle (Z=-128..48). The rest is in tools/tombs.py
    Box("Crypt Vault Pier SW", "crypt_zone",   -320, -256, -256, -192, -128,  48, "crypt_pillar"),
    Box("Crypt Vault Pier SE", "crypt_zone",    256, -256,  320, -192, -128,  48, "crypt_pillar"),
    Box("Crypt Vault Pier NW", "crypt_zone",   -320,  192, -256,  256, -128,  48, "crypt_pillar"),
    Box("Crypt Vault Pier NE", "crypt_zone",    256,  192,  320,  256, -128,  48, "crypt_pillar"),  # against the wall of the stairs
    Box("Crypt Barrels",       "crypt_zone",   -156,   -8,  -64,   82, -128, -60, "clutter"),
    Box("Crypt Crates",        "crypt_zone",     62,  -52,  160,   56, -128, -60, "clutter"),
]


class Prop(NamedTuple):
    """A stock model from the Mod Tools. turn is one angle, or (pitch, yaw, roll) for something lying down.
    The clutter box around a group is what players and zombies bump into, so nobody snags on a single barrel."""
    model: str
    x: float
    y: float
    z: float
    turn: object = 0
    scale: float = 1


_B, _CURVY, _KEG = "p7_barrel_vintage_wood", "p7_barrel_vintage_wood_curvy", "p7_barrel_vintage_wood_sml"
_SHORT, _TALL, _LONG = "p7_crate_wood_01_short", "p7_crate_wood_01_tall", "p7_crate_wood_01"
_SACK, _SACK_TALL = "p7_food_sack_short_burlap", "p7_food_sack_tall_fabric"
_CANDLE, _CANDLE_TALL = "p7_candle_med_on", "p7_candle_tall_on"
PROPS = [
    # West of the middle: barrels, one lying on its side, and kegs
    Prop(_B, -140, 66, -128, 20), Prop(_B, -112, 66, -128, 75), Prop(_CURVY, -84, 66, -128, 140), Prop(_KEG, -112, 66, -95.2, 15),
    Prop(_CURVY, -126, 38, -128, 210), Prop(_B, -98, 38, -128, 300), Prop(_KEG, -75, 36, -128, 50),
    Prop(_CURVY, -150, 10, -114.7, (90, 0, 0)), Prop(_SACK, -100, 8, -127.7, 130), Prop(_KEG, -76, 8, -128, 0),
    Prop(_CANDLE, -101, 34, -95.2), Prop(_CANDLE_TALL, -95, 41, -95.2),
    # East of the middle: crates, sacks, and a barrel
    Prop(_TALL, 80, 38, -127.7, 4), Prop(_SHORT, 117, 38, -128, 352), Prop(_SHORT, 117, 38, -96.8, 24, .8), Prop(_B, 146, 40, -128, 65),
    Prop(_LONG, 96, 3, -128, 3), Prop(_SACK, 88, 3, -96.5, 40), Prop(_KEG, 113, 3, -96.8, 30), Prop(_SACK_TALL, 143, 8, -127.7, 200),
    Prop(_SHORT, 80, -32, -128, 12, .9), Prop(_KEG, 108, -29, -128, 90), Prop(_SACK, 134, -24, -127.7, 285),
    Prop(_CANDLE_TALL, 143, 37, -95.2), Prop(_CANDLE, 150, 42, -95.2),
]


def pillar_poly(b):
    """Pillars are round: eight sides in the game, more in the browser."""
    r = (b.x2 - b.x1) / 2
    return [(round(x, 2), round(y, 2)) for x, y in C.ngon((b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2, r / cos(pi / 8), 8)]


# Indoor lighting volumes for walk.html (it uses the first 12)
INDOORS = [
    *((x1, y1, x2, y2, z1, z2) for z1, z2 in ((64, 240), (256, 432)) for x1, y1, x2, y2 in (
        (736, 32, 944, 368), (-944, 32, -736, 368), (-224, 608, 224, 864), (-376, -664, 376, -480))),
    (KEEP_IX1, KEEP_IY1, KEEP_IX2, KEEP_IY2, -128,  48),  # Underground Crypt Basement B1
    (KEEP_IX1, KEEP_IY1, KEEP_IX2, KEEP_IY2,   64, 240),  # Great Chapel Hall F1
    (KEEP_IX1, KEEP_IY1, KEEP_IX2, KEEP_IY2,  256, 432),  # Triforium Gallery F2
]


# --- Player Start (INSIDE GREAT CHAPEL HALL!), Perks, Mystery Boxes, Power & Spawns ---------

STARTS = [
    Spot("spawn_1", "start_zone", 0, -352, 64, "player", "Inside Holy Roman Great Chapel Hall (F1) facing the High Altar"),
]

ITEMS = [
    # 7 Perks
    Item("Quick Revive",     "perk",  "start_zone",   -448,  -416,   64,  90, "Great Chapel Hall F1 south wall"),
    Item("Juggernog",        "perk",  "keep_f2_zone",  832,   328,  256, 270, "Floor 2 East Wing, beside the balcony arch"),
    Item("Deadshot",         "perk",  "keep_f3_zone",    0,  -416,  448,  90, "Belfry Crown F3 south battlement"),
    Item("Mule Kick",        "perk",  "east_bailey",  *V.spot("brewhouse", 43, -84)[:2], 64, V.spot("brewhouse", 0, 0)[2], "Inside the Brewhouse, East Stables Yard"),
    Item("Speed Cola",       "perk",  "west_bailey", -1580,   614,   64, 270, "West Herbary Yard, against the wall beside the Herbalist's House"),
    Item("Double Tap",       "perk",  "forge_zone",  *FO.DOUBLE_TAP, 32, FO.MILL.yaw, "SW Forge beside the waterwheel"),
    Item("Stamin-Up",        "perk",  "village_zone", *V.spot("tavern", 36, 122)[:2], 0, 0, "Inside the Bell Tavern, in the Village"),

    # 6 Mystery Box Spots
    Item("chest_f2",         "box",   "keep_f2_zone",    0,   544,  256, 270, "Triforium Gallery F2 north balcony"),
    Item("chest_f3",         "box",   "keep_f3_zone",  656,    64,  448, 180, "Belfry Crown F3 east overlook"),
    Item("chest_east",       "box",   "east_bailey",   872,   880,   64,   0, "East Stables Yard by the NE Abbey Arch"),
    Item("chest_west",       "box",   "west_bailey",  *V.spot("herbalist", 37, 32)[:2], 64, V.spot("herbalist", 0, 0)[2], "Inside the Herbalist's House, West Herbary Yard"),
    Item("chest_north",      "box",   "north_bailey",  448,  1120,   64, 270, "North Abbey Yard lawn"),
    Item("chest_village",    "box",   "village_zone", *V.spot("cottage", 37, -24)[:2], 0, V.spot("cottage", 0, 0)[2], "Inside the Weaver's Cottage, in the Village"),

    # Key Objectives (POWER SWITCH OUTSIDE IN SW FORGE; PACK-A-PUNCH UNDERGROUND IN CRYPT B1!)
    Item("Pack-a-Punch",     "pap",   "crypt_zone",      0,  -400, -128,  90, "Underground Crypt Basement (B1) south shrine"),
    # On the south face of the Forge's north wall. The switch's back is 7 behind its middle, so it sits flat on the stone
    Item("Waterwheel Power", "power", "forge_zone",  -1008,  -583,   32,   0, "On the Forge's north wall, under the balcony arches east of the Mill Arch"),

    # 3 Waterwheel Quest Parts
    Item("Sluice Crank",     "part",  "west_bailey", -1152,  -352,   64,  90, "West Herbary Yard stone bench"),
    Item("Drive Belt",       "part",  "east_bailey",  1472,   576,   64, 180, "East Stables Yard barn rack"),
    Item("Pot of Tallow",    "part",  "north_bailey",  672,  1440,   64, 270, "North Abbey Yard, outside the Scriptorium"),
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
        Spot("F2_3", "keep_f2_zone", -446,   540,  256),
        Spot("F2_4", "keep_f2_zone",  440,   480,  256),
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
        Spot("CR4",  "crypt_zone",    640,   384, -128),
    ],
    "south_bailey": [
        Spot("SB1",  "south_bailey", -480,  -736,   64),
        Spot("SB2",  "south_bailey",  480,  -736,   64),
        Spot("SB3",  "south_bailey", -480, -1248,   64),
        Spot("SB4",  "south_bailey",  480, -1248,   64),
    ],
    "east_bailey": [
        Spot("EB1",  "east_bailey",  1152,  -896,   64),
        Spot("EB2",  "east_bailey",  1472,  -312,   64),
        Spot("EB3",  "east_bailey",  1472,   448,   64),
        Spot("EB4",  "east_bailey",  1152,   960,   64),
    ],
    "west_bailey": [
        Spot("WB1",  "west_bailey", -1152,  -320,   64),
        Spot("WB2",  "west_bailey", -1616,  -416,   64),
        Spot("WB3",  "west_bailey", -1440,   256,   64),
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
    "village_zone": [
        Spot("VG1",  "village_zone", -416, -2304,    0),
        Spot("VG2",  "village_zone",  448, -2304,    0),
        Spot("VG3",  "village_zone", -432, -2832,    0),
        Spot("VG4",  "village_zone",  432, -2832,    0),
        Spot("VG5",  "village_zone", -1950, -1560,   0),
        Spot("VG6",  "village_zone", -1340, -2330,   0),
        Spot("VG7",  "village_zone",  1940, -1740,   0),
        Spot("VG8",  "village_zone",  1380, -2240,   0),
        *(Spot(f"VGW{k}", "village_zone", round(x), round(y), 0, "window", w["id"])  # behind a boarded window: they climb out of it
          for k, (w, (x, y, _)) in enumerate([(w, at) for w in V.WINDOWS for at in w["spots"]], 1)),
    ],
}

HOMES = {
    "start_zone":   (0, -352),
    "keep_f2_zone": (0, -352),
    "keep_f3_zone": (0, -352),
    "crypt_zone":   (0, -256),
    "south_bailey": (0, -784),
    "east_bailey":  (1104, 64),
    "west_bailey":  (-1104, 64),
    "forge_zone":   (-944, -960),
    "north_bailey": (0, 968),
    "wall_zone":    (2144, 64),
    "village_zone": (0, -2272),
}

WALL_LOOP_PTS = [
    (round(OVAL_CX + 2144 * cos(2 * pi * (k + 0.5) / N_OVAL)),
     round(OVAL_CY + 1856 * sin(2 * pi * (k + 0.5) / N_OVAL)))
    for k in range(N_OVAL)
]
WALL_LOOP_PTS[17], WALL_LOOP_PTS[18] = (-525, -1792), (525, -1792)
WALL_LOOP_PTS.append(WALL_LOOP_PTS[0])

BAILEY_RING_PTS = [
    (-480, 1092), (-240, 1136), (480, 1120), (1232, 1120),
    (1232, 64), (1232, -1024), (480, -1024), (320, -1020), (150, -960), (-150, -960), (-320, -1020),
    (-480, -1024), (-900, -1018), FO.ISLAND.spot(130, 180), FO.ISLAND.spot(130, -150), (-1280, -690),
    (-1280, 985), (-917, 985), (-880, 1092), (-480, 1092),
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
    Route("L4",  "South Gate Yard loop",             "south_bailey", True,   64, [
        (-230, -1290), (350, -1290), (350, -950), (-230, -950), (-230, -1290),
    ]),
    Route("L5",  "East Stables Yard loop",               "east_bailey",  True,   64, [
        (1256, -330), (1612, -330), (1612, 440), (1256, 440), (1256, -330),  # around Turnip's pen and the hay wagon
    ]),
    Route("L6",  "West Herbary Yard loop",                "west_bailey",  True,   64, [
        (-1262, -350), (-1262, 545), (-1520, 545), (-1600, 420), (-1610, -350), (-1262, -350),  # around the still and the testers' table
    ]),
    Route("L7",  "SW Forge & Power loop",         "forge_zone",   True,   32, [
        *(FO.ISLAND.spot(d, w) for d, w in ((-130, -175), (-140, 180), (130, 180), (130, -175), (-130, -175))),
    ]),
    Route("L8",  "360° Wall Walk battlement loop",        "wall_zone",    True,  208, WALL_LOOP_PTS),
    Route("L9",  "North Abbey lawn loop",                 "north_bailey", True,   64, [
        (-48, 1184), (592, 1184), (592, 1408), (-48, 1408), (-48, 1184),
    ]),
    Route("L10", "Crypt Basement (B1) underground loop",  "crypt_zone",   True, -128, [
        (-490, -330), (490, -330), (520, 20), (208, 100), (196, 330), (-210, 330), (-420, 340), (-500, 200), (-490, -330),
    ]),
    Route("L11", "Wrap-around balcony loop (F2)",         "keep_f2_zone", True,  256, C.BALCONY_PATH + C.BALCONY_PATH[:1]),
    Route("R",   "Outer Bailey 360° ring around Castle",  "south_bailey", True,   64, BAILEY_RING_PTS),
    Route("G",   "Grand Chapel + Bailey full lap",        "start_zone",   True,   64, [
        (0, -352), (0, -944), (384, -944), (384, -1024), (1232, -1024),
        (1232, 64), (1232, 1120), (0, 1120),
        (0, 528), (-240, 528), (-240, -352), (0, -352),
    ]),
    Route("L12", "Village loop around the well",          "village_zone", True,    0, [
        (-288, -2368), (288, -2368), (288, -2784), (-288, -2784), (-288, -2368),
    ]),
    Route("L14", "Graveyard loop around the crosses",    "north_bailey", True,   64, [
        (-1236, 985), (-1236, 1120), (-1150, 1235), (-917, 1235), (-917, 985), (-1236, 985),
    ]),
    Route("L15", "Upper loop: balcony, both covered walks, and the north wall", "keep_f2_zone", True, 256, [
        (-768, 880), (-768, 1800), (-560, 1850), (-270, 1920), (270, 1920), (820, 1795), (918, 1745), (918, 900), (600, 888), (360, 888), (240, 990), (-240, 990), (-360, 888), (-600, 888), (-768, 880),
    ]),
    Route("L16", "Bell Tower loop: up one stair, around the gallery, and down the other", "keep_f3_zone", True, 448, B.LOOP),
    Route("L13", "Main Gate loop: bridge, village, timber stair, wall walk, gate stair", "south_bailey", True, 0, [
        (0, -2264), (0, -1580), (-424, -1580), (-424, -1792), (288, -1792), (288, -2264), (0, -2264),
    ]),
]


def door_arch(d):
    """(top of the round opening, top of the stone above it) for a doorway."""
    if d.n == V.BRIDGE:
        return 192, 192
    if d.n in W.SWINGS:  # a plank door in a timber frame, with no stone over it
        return d.z + 112, d.z + 112
    if d.z == 208:
        return 368, 384
    if d.n in (9, 10, 11, 14, 15):
        return 252, 320
    return (404, 432) if d.z == 256 else (212, 240)


RF.make(OVAL_OUT, INNER_BUILDINGS + OUTER_BUILDINGS, building_geom, [(d, door_arch(d)[1]) for d in DOORS if d.z == 208])


def _wall_building_doors(_done=[]):
    """Sculpted oak doors, shuttered windows, and warm candlelit leaded windows for all 22 wall buildings."""
    if _done or any(m[0] == "zvonov_walldoor" for m in V.MODELS):
        return
    _done.append(1)
    for b in ALL_WALL_BUILDINGS:
        g = building_geom(b)
        bl, br = g["bl"], g["br"]
        (nx, ny), (tx, ty) = g["n"], g["t"]
        back = 2 if b.side == "in" else -4
        front, hw, zb = b.depth, b.width / 2, b.base_z
        h, yaw = zb + b.h_wall, g["yaw"]
        ox, oy = (bl[0] + br[0]) / 2, (bl[1] + br[1]) / 2
        at = lambda w: (round(ox + nx * (front - back) + tx * w, 2), round(oy + ny * (front - back) + ty * w, 2))
        if b.h_wall >= 164:
            V.MODELS.append(("zvonov_walldoor", *at(0), zb, yaw, 1))
        wz = min(h - 42, zb + 112)
        win = "zvonov_winopen" if b.glow else "zvonov_winshutter"
        sides = (-1, 1) if b.width >= 210 else (1,)
        frac = .66 if (b.glow and b.width < 210) else .6
        for side in sides:
            V.MODELS.append((win, *at(round(side * hw * frac)), wz, yaw, 1))


_wall_building_doors()


def _arches():
    out = C.wall_arches()
    for d in DOORS:
        if d.n in W.SWINGS:
            continue
        across = d.x2 - d.x1 > d.y2 - d.y1
        frame = (d.x1, d.y1, 1, 0) if across else (d.x2, d.y1, 0, 1)
        wide, thick = (d.x2 - d.x1, d.y2 - d.y1) if across else (d.y2 - d.y1, d.x2 - d.x1)
        out += C.arch(frame, 0, wide, door_arch(d)[0], thick, 12, True, 13)
    out += C.arch((-96, V.MOUTH - 16, 1, 0), 0, 192, 216, 16, 12, True, 13)  # into the gatehouse from the courtyard
    y1, y2 = WING_ARCH
    for frame in ((736 + C.WALL, y1, 0, 1), (-736 - C.WALL, y2, 0, -1)):  # from the gallery into the two wings
        out += C.arch(frame, 0, y2 - y1, 404, C.WALL, 12, True, 13)
    return out


ARCHES = _arches() + ARCADE[1] + W.ARCHES + C.stair_arches()[1]


# Which way each ceiling's beams run on floor 1: across the floorboards, in one piece from a wall to a wall or a big beam.
# (area, True if the beams run east to west)
BAYS = [
    (rect_poly(-536, KEEP_IY1 - 8, 536, ATRIUM_Y1 - 15), False),
    (rect_poly(KEEP_IX1 - 8, KEEP_IY1 - 8, -536, -344), False), (rect_poly(536, KEEP_IY1 - 8, KEEP_IX2 + 8, -344), False),  # to the stone over Doors 5 and 6
    (rect_poly(KEEP_IX1, ATRIUM_Y2 + 15, KEEP_IX2, KEEP_IY2 + 8), False),
    (rect_poly(-528, ATRIUM_Y1 - 1, ATRIUM_X1 - 15, 16), True), (rect_poly(ATRIUM_X2 + 15, ATRIUM_Y1 - 1, 528, 16), True),
    (rect_poly(KEEP_IX1 - 8, 16, ATRIUM_X1 - 15, ATRIUM_Y2 + 1), True), (rect_poly(ATRIUM_X2 + 15, 16, KEEP_IX2 + 8, ATRIUM_Y2 + 1), True),
]
TOP_BAYS = [  # the same under the rooftop, where the two stairs come up
    rect_poly(KEEP_IX1 - 8, KEEP_IY1, KEEP_IX2 + 8, 192), rect_poly(-536, 192, 536, 560), rect_poly(KEEP_IX1 - 8, 560, KEEP_IX2 + 8, KEEP_IY2),
]


def boards_across(slab):
    """True if a floor 2 slab's boards run east to west, because the beams under it run north to south."""
    return slab.name.startswith(("Gallery F2 South", "Gallery F2 North")) or (slab.name.endswith(" F2") and "Wing" not in slab.name)


def _timbers():
    """Beams and joists holding up every plank floor. Players and zombies walk through them."""
    return C.balcony_frame() + C.indoor_frame(BAYS, (ATRIUM_X1, ATRIUM_Y1, ATRIUM_X2, ATRIUM_Y2)) + C.top_frame(TOP_BAYS)


TIMBERS = _timbers()


def _worn_stone():
    """Sloping wall feet, battlements, cap stones and rubble. All for show: players and zombies walk through it."""
    rng = random.Random(1388)
    ground = [((d.x1 + d.x2) / 2, d.y1 if d.y1 == KEEP_Y1 else d.y2, d.x2 - d.x1) for d in DOORS if d.n in (1, 4)]
    out = C.footings(ground + [(976, 200, 192), (-976, 200, 192)])
    for w in WALLS:
        if w.name.startswith(("Outer ", "Inner ")):
            out += C.merlons(w.poly, w.z2)
        elif w.kind == "keep_parapet" and len(w.poly) == 4:
            out += C.merlons(w.poly[-1:] + w.poly[:-1], w.z2)
    near = lambda ring: [(round(a, 2), round(b, 2)) for a, b in ring]
    for x, y, ground in ARCADE[2]:  # a cap and a foot for every pier of the balcony's arches
        out.append(("footing", near(C.ngon(x, y, 25, 8)), near(C.ngon(x, y, 19, 8)), ground, ground + 22))
        cap = C.ngon(x, y, 21, 8)
        out.append(("cap", [(round(a, 2), round(b, 2)) for a, b in cap], [(round(a, 2), round(b, 2)) for a, b in C.offset(cap, -9)], C.PIER_TOP, C.PIER_TOP + 11))

    # Loose cap stones along the tops of the bailey dividers
    for x1, y1, x2, y2 in DIVIDERS:
        tall = y2 - y1 > x2 - x1
        s, end = (y1, y2) if tall else (x1, x2)
        while s < end - 30:
            long = rng.uniform(36, 72)
            block = (x1 - 4, s + 1, x2 + 4, s + long - 1) if tall else (s + 1, y1 - 4, s + long - 1, y2 + 4)
            s += long
            ring = rect_poly(*block)
            if all(point_in_poly(x, y, OVAL_IN) and not any(C.inside(x, y, g, -4) for g in C.GROWN) for x, y in ring):
                out += C.worn_block("cap", ring, 320, 13, rng)

    # Rubble at the foot of the castle and the curtain wall, kept off doors, stairs, buildings, and anything you use
    busy = [((d.x1 + d.x2) / 2, (d.y1 + d.y2) / 2, 190) for d in DOORS] + [(i.x, i.y, 90) for i in ITEMS]
    busy += [(s.x, s.y, 60) for spots in SPAWNS.values() for s in spots] + [(*d["outside"], 110) for d in V.HOUSE_DOORS]
    blocked = [building_geom(b)["poly"] for b in INNER_BUILDINGS] + [p for _, p, *_ in V.ROOMS] + GATEHOUSE + [rect_poly(s.x1 - 30, s.y1 - 30, s.x2 + 30, s.y2 + 30) for s in STAIRS] + [C.ngon(W.TX, W.TY, W.RAIL_OUT + 30, 12)]
    for ring, sign, chance in ((C.FACE, 1, .5), (OVAL_IN, -1, .75)):
        for a, b in zip(ring, ring[1:] + ring[:1]):
            long = hypot(b[0] - a[0], b[1] - a[1])
            ux, uy = (b[0] - a[0]) / long, (b[1] - a[1]) / long
            for k in range(max(1, int(long // 130))):
                if rng.random() > chance:
                    continue
                s = rng.uniform(.15, .85) * long
                for _ in range(rng.choice((2, 3, 4))):
                    r, off = rng.uniform(6, 17), rng.uniform(22, 62) * sign
                    t = s + rng.uniform(-34, 34)
                    x, y = a[0] + ux * t + uy * off, a[1] + uy * t - ux * off
                    z = floor_at(x, y, 64)
                    if z not in (32, 64) or any(hypot(x - bx, y - by) < reach for bx, by, reach in busy):
                        continue
                    if any(C.inside(x, y, p, -r) for p in blocked + C.SOLID) or any(C.inside(x, y, w.poly, -r) for w in WALLS if w.z1 <= z < w.z2):
                        continue
                    out.append(C.rock(x, y, z, r, rng))
    return out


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


_base = []


def walk_grid():
    """Every spot you can stand on with all doors open: grid[j][i] is a list of heights. Worked out once."""
    if not _base:
        _base.append(_walk_grid())
    return _base[0]


def shut_by(poly, z1, z2):
    """The spots a closed door takes away."""
    grid, out = walk_grid(), set()
    x1, y1, x2, y2 = poly_bbox(poly)
    for j in range(int((y1 - GY) // STEP), int((y2 - GY) // STEP) + 1):
        for i in range(int((x1 - GX) // STEP), int((x2 - GX) // STEP) + 1):
            if point_in_poly(GX + (i + .5) * STEP, GY + (j + .5) * STEP, poly):
                out.update((i, j, fz) for fz in grid[j][i] if z2 > fz + STEP_UP and z1 < fz + 72)
    return out


def door_shape(d):
    """What a closed door blocks. The drawbridge leaves the whole ditch open."""
    return rect_poly(d.x1, V.BANK if d.n == V.BRIDGE else d.y1, d.x2, d.y2), d.z, d.z + 188


def _walk_grid():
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
    for st in WINDERS:
        for p, z in st.treads():
            if z - st.z_bot > STEP_UP:
                _block_poly_3d(grid, p, st.z_bot, z - 1)
    for w in WALLS:
        _block_poly_3d(grid, w.poly, w.z1, w.z2)
    if True:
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


def flood3d(grid, sx, sy, sz, shut=frozenset()):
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
                        if st not in seen and st not in shut:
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
    slant = min(span(1, 1) + span(-1, -1), span(1, -1) + span(-1, 1)) + 1  # a lane that runs at an angle is narrower than it looks
    return min(horiz, vert, round(slant * STEP * 1.414))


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
    grid = walk_grid()
    blocks = {d.n: shut_by(*door_shape(d)) for d in DOORS}
    houses = {d["n"]: shut_by(d["poly"], d["z"], d["z"] + d["high"]) for d in V.HOUSE_DOORS}
    shut = lambda *is_open: set().union(*(b for n, b in [*blocks.items(), *houses.items()] if n not in is_open))
    reach = {z.key: flood3d(grid, *home3_of(z.key), shut()) for z in ZONES}
    for z in ZONES:
        if not at3d(reach[z.key], *home3_of(z.key)):
            problems.append(f"Home point for {z.name} ({home3_of(z.key)}) is blocked or void")
        for other in ZONES:
            if z.key != other.key and at3d(reach[z.key], *home3_of(other.key)):
                problems.append(f"{z.name} leaks into {other.name} with all doors shut")

    for d in DOORS:
        wide = max(d.x2 - d.x1, d.y2 - d.y1)
        need = PINCH if d.n in TIGHT else DOORWAY
        if wide < need:
            problems.append(f"Door {d.n} is only {wide} wide (need >= {need})")
        got = flood3d(grid, *home3_of(d.a), shut(d.n))
        for z in ZONES:
            expected = z.key in (d.a, d.b)
            actual = at3d(got, *home3_of(z.key))
            if actual != expected:
                problems.append(
                    f"Door {d.n} should connect {names[d.a]} <-> {names[d.b]}, "
                    f"but {names[z.key]} reachable={actual}"
                )

    for d in V.HOUSE_DOORS:  # a house belongs to the area it's in, and its own door is the only way in
        for is_open in (False, True):
            got = flood3d(grid, *home3_of(d["zone"]), shut(d["n"]) if is_open else shut())
            if at3d(got, *d["inside"], d["z"]) != is_open:
                problems.append(f"{d['name']} can{'not' if is_open else ''} be walked into with Door {d['n']} {'open' if is_open else 'shut'}")
            if not at3d(got, *d["outside"], d["z"]):
                problems.append(f"The way to {d['name']}'s door is blocked")

    open_grid = grid
    everywhere = flood3d(open_grid, *home3_of("start_zone"))
    lost = [(round(GX + (i + .5) * STEP), round(GY + (j + .5) * STEP), fz) for j in range(GH) for i in range(GW) for fz in open_grid[j][i] if (i, j, fz) not in everywhere]
    lost = [q for q in lost if not any(point_in_poly(q[0], q[1], room) for room in V.BACKYARD)]  # where zombies wait behind their windows
    alone = lambda q: not any(q != o and abs(q[0] - o[0]) <= STEP + 1 and abs(q[1] - o[1]) <= STEP + 1 for o in lost)  # too small to stand in
    lost = [q for q in lost if not alone(q)]
    if lost:
        problems.append(f"{len(lost)} walkable 3D floor cells cannot be reached from Great Chapel Hall (F1), such as {lost[:12]}")

    for s in STARTS:
        if not at3d(reach["start_zone"], s.x, s.y, s.z):
            problems.append(f"Player start {s.name} is not reachable in Great Chapel Hall (F1)")

    for zkey, spots in SPAWNS.items():
        for s in spots:
            if s.kind == "window":  # they come out of a closed room
                if not any(C.inside(s.x, s.y, room, 16) for room in V.BACKYARD):
                    problems.append(f"Zombie spawn {s.name} isn't inside the room behind its window")
            elif not at3d(reach[zkey], s.x, s.y, s.z):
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
    pre_power = flood3d(grid, *home3_of("start_zone"), shut(*non_power_doors))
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

    for path in G.PATHS:
        # In the Village, anything you bump into counts, such as a tree or a stack of hay
        stone = [(w.poly if poly_area(w.poly) > 0 else w.poly[::-1]) for w in WALLS if w.z1 < path.z + 6 and w.z2 > path.z + 16 and w.kind not in (("deck", "rail") if path.z == 0 else ("unseen", "deck", "rail"))]
        # the cobbles lie on the ground, don't fold over themselves, and don't run into a wall
        if G.folds(path):
            problems.append(f"The path '{path.name}' turns too sharply near {G.folds(path)[:3]}")
        spots = G.centre(path, 32)
        for x, y, (dx, dy), wide in spots[1:-1]:
            under = floor_at(x, y, path.z)
            if under is None or abs(under - path.z) > 1:
                problems.append(f"The path '{path.name}' leaves the ground near ({x:.0f}, {y:.0f}), where the floor is {under}")
                break
            hit = [p for p in stone if any(C.inside(x - dy * wide * k, y + dx * wide * k, p) for k in (-.3, 0, .3))]
            if hit:
                problems.append(f"The path '{path.name}' runs into a wall near ({x:.0f}, {y:.0f})")
                break

    for st in STAIRS:
        rise = abs(st.z_to - st.z_from) / (st.steps + 1)
        if rise > STEP_UP:
            problems.append(f"{st.name} step rise {rise:.1f} exceeds {STEP_UP}")
    for st in WINDERS:
        if st.r2 - st.r1 < PINCH - 2:
            problems.append(f"{st.name} is only {st.r2 - st.r1:g} wide")

    return problems, narrow


WORN_STONE = _worn_stone()


def _open_ground():
    """A quick way to ask whether a circle on the ground is clear of every wall, house and stair: free(x, y, r, z)."""
    solid = [(w.poly, w.z1, w.z2) for w in WALLS] + [(building_geom(b)["poly"], b.base_z, 999) for b in INNER_BUILDINGS] + [(p, lo - 1, hi) for _, p, lo, hi in V.ROOMS]
    solid += [(p, -999, 999) for p in GATEHOUSE + C.SOLID + [rect_poly(s.x1, s.y1, s.x2, s.y2) for s in STAIRS]]
    solid += [(C.ngon(W.TX, W.TY, W.RAIL_OUT, 16), -999, 999)] + [(C.ngon((d.x1 + d.x2) / 2, (d.y1 + d.y2) / 2, 74, 8), d.z - 1, d.z + 1) for d in DOORS]
    solid += [(C.ngon(i.x, i.y, 30, 8), i.z - 1, i.z + 1) for i in ITEMS]
    cells = {}
    for p, lo, hi in solid:
        x1, y1, x2, y2 = poly_bbox(p)
        for i in range(int((x1 - 50) // 128), int((x2 + 50) // 128) + 1):
            for j in range(int((y1 - 50) // 128), int((y2 + 50) // 128) + 1):
                cells.setdefault((i, j), []).append((p, lo, hi))

    def free(x, y, r, z):
        return not any(lo <= z < hi and C.inside(x, y, p, -r) for p, lo, hi in cells.get((int(x // 128), int(y // 128)), ())) and floor_at(x, y, z) == z
    return free


YD.plant_weeds(_open_ground(), [(kind, x, y) for kind, x, y, *_ in V.TREES])


# --- SVG Plan & LAYOUT.md Generator ---------------------------------------------------------

def picture():
    xmin, ymin, xmax, ymax = -2688, -3392, 2688, 2496
    scale = 0.185
    pad = 40
    w = int((xmax - xmin) * scale) + pad * 2
    h = int((ymax - ymin) * scale) + pad * 2
    sx = lambda x: pad + (x - xmin) * scale
    sy = lambda y: pad + (ymax - y) * scale
    pts_str = lambda poly: " ".join(f"{sx(x):.1f},{sy(y):.1f}" for x, y in poly)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="Segoe UI, system-ui, sans-serif">',
        f'<rect width="{w}" height="{h}" fill="#1b1c1e"/>',
    ]
    for ob in OUTER_BUILDINGS:
        g = building_geom(ob)
        col = "#6d5b49"
        parts.append(f'<polygon points="{pts_str(g["poly"])}" fill="{col}" stroke="#222" stroke-width="1"/>')
    for z in ZONES:
        if z.key in ("keep_f2_zone", "keep_f3_zone", "crypt_zone"):
            continue
        for poly in ZONE_POLYS[z.key]:
            parts.append(f'<polygon points="{pts_str(poly)}" fill="{z.colour}" stroke="#333" stroke-width="1"/>')
    for ib in INNER_BUILDINGS:
        g = building_geom(ib)
        col = "#6d5b49"
        parts.append(f'<polygon points="{pts_str(g["poly"])}" fill="{col}" stroke="#222" stroke-width="1"/>')
    for path in G.PATHS:
        line = " ".join(f"{sx(x):.1f},{sy(y):.1f}" for x, y, *_ in G.centre(path))
        parts.append(f'<polyline points="{line}" fill="none" stroke="#8d8a82" stroke-width="{path.wide * scale:.1f}" stroke-linejoin="round"/>')
    for h, (_, room, *_) in zip(V.HOUSE_DOORS, V.ROOMS[2:]):  # houses you can walk into
        parts.append(f'<polygon points="{pts_str(C.offset(room, 16))}" fill="#8a6a3c" stroke="#222" stroke-width="1"/>')
        parts.append(f'<polygon points="{pts_str(room)}" fill="#e9c98a"/>')
    parts.append(f'<polygon points="{pts_str(rect_poly(-96, V.BANK, 96, V.OUT))}" fill="#a5793f" stroke="#222" stroke-width="1"/>')
    for st in STAIRS:
        parts.append(
            f'<rect x="{sx(st.x1):.1f}" y="{sy(st.y2):.1f}" width="{(st.x2 - st.x1) * scale:.1f}" '
            f'height="{(st.y2 - st.y1) * scale:.1f}" fill="#8f8370" stroke="#222" stroke-width="1"/>'
        )
    for poly, col in V.PLAN + W.PLAN:
        parts.append(f'<polygon points="{pts_str(poly)}" fill="{col}" stroke="#222" stroke-width="0.6"/>')
    for wall in WALLS:
        if wall.z1 >= 240 or wall.z2 <= 48:
            continue
        if wall.kind in ("house", "tower", "unseen") and not wall.name.startswith("Palisade"):
            continue
        col = "#6b4a2a" if wall.kind == "unseen" else "#737a82" if wall.kind == "parapet" else "#3e4248" if wall.kind == "keep" else "#4a4e54"
        parts.append(f'<polygon points="{pts_str(wall.poly)}" fill="{col}"/>')
    for p in C.balcony_floors():
        parts.append(f'<polygon points="{pts_str(p)}" fill="#c99a5b" fill-opacity="0.5"/>')
    parts.append(f'<polygon points="{pts_str(C.EDGE)}" fill="none" stroke="#8a5a20" stroke-width="2"/>')
    for name in C.TOWERS:
        parts.append(f'<polygon points="{pts_str(C.ROOMS[name])}" fill="none" stroke="#111" stroke-width="1.2"/>')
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
    for d in V.HOUSE_DOORS:
        cx, cy = (sum(p[k] for p in d["poly"]) / 4 for k in (0, 1))
        parts.append(f'<polygon points="{pts_str(d["poly"])}" fill="#ff7a1a"/>')
        parts.append(f'<text x="{sx(cx):.1f}" y="{sy(cy) + 4:.1f}" font-size="11" font-weight="700" fill="#fff" stroke="#000" stroke-width="2" paint-order="stroke" text-anchor="middle">{d["n"]}</text>')
    for z in ZONES:
        if z.key in ("keep_f2_zone", "keep_f3_zone", "crypt_zone"):
            continue
        hx, hy = home_of(z.key)
        lbl = "Great Chapel Hall (B1/F1/F2/F3)" if z.key == "start_zone" else f"{z.name} (z={z.z})"
        parts.append(
            f'<text x="{sx(hx):.1f}" y="{sy(hy) - 10:.1f}" font-size="13" font-weight="700" '
            f'fill="#111" stroke="#fff" stroke-width="3" paint-order="stroke" text-anchor="middle">{escape(lbl)}</text>'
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
    house_rows = "\n".join(
        f"| {d['n']} | {d['name']} | {ZONE_BY_KEY[d['zone']].name} | {d['cost']} | {', '.join(i.name if i.kind == 'perk' else 'Mystery Box' for i in ITEMS if C.inside(i.x, i.y, room)) or '—'} |"
        for d, (_, room, *_) in zip(V.HOUSE_DOORS, V.ROOMS[2:])
    )
    route_rows = "\n".join(
        f"| {r.key} | {r.name} | {r.z} | {route_length(r):.0f} | {narrow[r.key]} |"
        for r in ROUTES
    )
    in_rows = "\n".join(
        f"| {b.name} | Seg {b.seg} | {ZONE_BY_KEY[b.zone].name} | {' + '.join(filter(None, (b.roof_style, b.top)))} |"
        for b in INNER_BUILDINGS
    )
    out_rows = "\n".join(
        f"| {b.name} | Seg {b.seg} | {b.width} × {b.depth} | {' + '.join(filter(None, (b.roof_style, b.top)))} |"
        for b in OUTER_BUILDINGS
    )
    doc = f"""# Castle Zvonov Layout (`zm_zvonov`)

Generated by `tools/layout.py`. Do not edit by hand — change `tools/layout.py` and rebuild.

- Scale: 1 unit = 1 inch (Black Ops III Radiant units)
- **Central castle**, built up from a `1,536 × 1,152` heart at `(0, 64)`. Its outline ({len(C.OUTER)} wall faces) lives in `tools/castle.py`: twin-towered south gatehouse, 2 round and 2 eight-sided corner towers, a curved chapel apse to the north, many-sided east and west wings, and 2 pointed prows
  - **Basement (`crypt_zone`, `Z=-128`):** power-locked Crypt with Pack-a-Punch. One way down is a cellar stair inside the hall, the other winds down inside the round Charnel Tower in the graveyard and through the Bone Tunnel
  - **Floor 1 (`start_zone`, `Z=64`):** Great Chapel Hall. You spawn here
  - **Floor 2 (`keep_f2_zone`, `Z=256`):** gallery around the open `640 × 512` atrium, plus an **outside balcony that wraps all the way around the castle** ({C.BALCONY - C.RAIL} clear), through {len(C.BALCONY_DOORS)} archways
  - **Floor 3 (`keep_f3_zone`, `Z=448`):** rooftop battlements, 6 open tower tops, and a Bell Tower to climb (gallery at `Z=640`, tip at `Z=1244`)
- **Spawn INSIDE → Buy Outside to Power:** Buy castle exit gates (`Doors 1–4`) into the outer Bailey yards to reach the **Waterwheel Power Switch** in `SW Forge & Mill`
- **Main Gate and Village:** a gatehouse in the south wall with a drawbridge that lowers over a ditch, and a village behind its own wooden palisade (`Z=0`). Another way back in goes up a timber stair to the 360° `Wall Walk` (`Z=208`), and down the tight stair in the gatehouse
- **Charnel Tower and covered walks:** a tight stair winds up around the outside of the round tower to the West Covered Walk. That one and the East Covered Walk, over the stables, join the balcony (`Z=256`) to the `Wall Walk`. Another tight stair goes up to it from the Forge's corner

## Zones ({len(ZONES)} — 4 Stacked Castle Levels + 5 Exterior Bailey Yards + 360° Wall Walk + Village)

| Area | Script key | Floor Z | Spawns | Perk |
|---|---|---:|---:|---|
{zone_rows}

## Doors between areas ({len(DOORS)}, all 192 wide, except the tight stairs at 128)

| # | Connects | Cost | Z | Description |
|---:|---|---:|---:|---|
{door_rows}

## Houses you can walk into ({len(V.HOUSE_DOORS)})

| Door | House | Area | Cost | Inside |
|---:|---|---|---:|---|
{house_rows}

## Training Loops ({len(ROUTES)})

| Key | Route | Z | Length | Narrowest |
|---|---|---:|---:|---:|
{route_rows}

## Solid Buildings inside the wall ({len(INNER_BUILDINGS)})

| Building | Wall Seg | Yard | Roof |
|---|---:|---|---|
{in_rows}

## Solid Buildings outside the wall ({len(OUTER_BUILDINGS)})

| Building | Wall Seg | Footprint | Roof |
|---|---:|---|---|
{out_rows}
"""
    DOC_FILE.write_text(doc, encoding="utf-8", newline="\n")


def main():
    problems, narrow = check()
    print(
        f"Castle Zvonov (v0.16 Charnel Tower and covered walks): {len(ZONES)} zones, {len(DOORS)} doors, {len(V.HOUSE_DOORS)} walk-in houses, "
        f"{len(STAIRS) + len(WINDERS)} stairs, {len(FLOOR_SLABS)} floor slabs, {len(WALLS)} wall pieces, "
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
