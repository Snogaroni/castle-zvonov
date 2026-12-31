"""Draw, check, and build the layout for Castle Zvonov (zm_zvonov).

Run from the project folder:
    py tools/layout.py        # check layout, draw docs/castle-map.svg and update docs/LAYOUT.md
    py tools/layout.py 3d     # also rebuild docs/castle-3d.html via tools/scene.py + tools/walk.html

Every size and position lives in this file. Sizes are Black Ops III Radiant units
(1 unit = 1 inch). X runs west to east, Y runs south to north, Z runs up.
No stacked floors: every (x, y) belongs to at most one walkable floor slab.
"""
import re
import sys
from collections import deque, namedtuple
from math import cos, hypot, pi, radians, sin
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SVG_FILE = ROOT / "docs" / "castle-map.svg"
DOC_FILE = ROOT / "docs" / "LAYOUT.md"
WALK_FILE = ROOT / "docs" / "castle-3d.html"
WALK_TEMPLATE = ROOT / "tools" / "walk.html"

Zone = namedtuple("Zone", "key name colour z ground")
Door = namedtuple("Door", "n a b cost z x1 y1 x2 y2")
Stair = namedtuple("Stair", "name zone door_n x1 y1 x2 y2 dir z_from z_to steps")
Wall = namedtuple("Wall", "name x1 y1 z1 x2 y2 z2 kind", defaults=("wall",))
Box = namedtuple("Box", "name zone x1 y1 x2 y2 z1 z2 kind", defaults=("prop",))
Spot = namedtuple("Spot", "name zone x y z how where", defaults=("ground", ""))
Item = namedtuple("Item", "name kind zone x y z yaw where")
Route = namedtuple("Route", "key name zone closed points")

# --- Constants ------------------------------------------------------------------------------

STEP_UP = 18        # max step rise players and zombies climb smoothly
WALL_T = 64         # masonry wall strip thickness between zones
DOORWAY = 160       # minimum doorway width
PINCH = 96          # minimum clear width along any training loop
MIN_PATH = 96       # minimum main path width

# Grid for layout verification and zombie pathfinding
STEP = 16
GX, GY = -2048, -1792
GW, GH = 224, 232   # covers X: -2048..1536, Y: -1792..1920

# --- 10 Zones (central courtyard surrounded on all 4 sides, narrow outer battlements) -------

ZONES = [
    Zone("start_zone", "Toll Yard", "#f0d9a8", 64, [
        (-576, -640, 576, 192),
    ]),
    Zone("stable_zone", "Stables", "#d8c49a", 64, [
        (640, -1664, 1280, -320),
        (640, -320, 960, 192),
    ]),
    Zone("garden_zone", "Herb Garden", "#b8d29c", 64, [
        (-1280, -640, -640, 192),
    ]),
    Zone("forge_zone", "Forge", "#d9a98b", 32, [
        (-576, -1664, 576, -704),
    ]),
    Zone("ditch_zone", "Dry Ditch", "#b8afa0", 0, [
        (-1280, -1664, -640, -704),
    ]),
    Zone("ward_zone", "Upper Ward", "#e6d8c3", 128, [
        (-576, 256, 576, 1216),
        (576, 256, 960, 704),
    ]),
    Zone("hall_zone", "Great Hall", "#d4a6a0", 128, [
        (32, 1280, 1280, 1792),
        (640, 768, 1280, 1280),
    ]),
    Zone("wall_zone", "Wall Walk", "#c7ced6", 192, [
        (1024, -256, 1280, 64),
        (1024, 64, 1392, 384),
        (1024, 384, 1280, 704),
    ]),
    Zone("chapel_zone", "Chapel", "#c9bfd8", 128, [
        (-1280, 256, -640, 1792),
        (-640, 1280, -32, 1792),
    ]),
    Zone("crypt_zone", "Crypt", "#9fa4ad", 0, [
        (-1856, -1152, -1344, 1024),
    ]),
]
ZONE_BY_KEY = {z.key: z for z in ZONES}

# --- 13 Doors (all 192 wide, cost 0 = opens with power) ------------------------------------

DOORS = [
    Door(1, "start_zone", "stable_zone", 750, 64, 576, -288, 640, -96),
    Door(2, "start_zone", "garden_zone", 750, 64, -640, -288, -576, -96),
    Door(3, "start_zone", "ward_zone", 1250, 64, -96, 192, 96, 256),
    Door(4, "stable_zone", "forge_zone", 1000, 64, 576, -1280, 640, -1088),
    Door(5, "garden_zone", "chapel_zone", 1000, 64, -1056, 192, -864, 256),
    Door(6, "forge_zone", "ditch_zone", 1000, 32, -640, -1280, -576, -1088),
    Door(7, "ditch_zone", "crypt_zone", 0, 0, -1344, -1024, -1280, -832),
    Door(8, "garden_zone", "ditch_zone", 1000, 64, -1056, -704, -864, -640),
    Door(9, "ward_zone", "hall_zone", 1000, 128, 576, 896, 640, 1088),
    Door(10, "ward_zone", "chapel_zone", 1000, 128, -640, 896, -576, 1088),
    Door(11, "hall_zone", "wall_zone", 1000, 128, 1056, 704, 1248, 768),
    Door(12, "wall_zone", "stable_zone", 1000, 192, 1056, -320, 1248, -256),
    Door(13, "chapel_zone", "crypt_zone", 0, 128, -1344, 672, -1280, 864),
]

# --- 8 Staircases (every step 16 rise <= STEP_UP=18, 32 tread) -----------------------------

STAIRS = [
    Stair("Door 3 steps", "ward_zone", 3, -96, 256, 96, 352, "N", 64, 128, 3),
    Stair("Door 4 steps", "forge_zone", 4, 544, -1280, 576, -1088, "W", 64, 32, 1),
    Stair("Door 5 steps", "chapel_zone", 5, -1056, 256, -864, 352, "N", 64, 128, 3),
    Stair("Door 6 steps", "ditch_zone", 6, -672, -1280, -640, -1088, "W", 32, 0, 1),
    Stair("Door 8 steps", "ditch_zone", 8, -1056, -800, -864, -704, "S", 64, 0, 3),
    Stair("Door 11 steps", "wall_zone", 11, 1056, 608, 1248, 704, "S", 128, 192, 3),
    Stair("Door 12 steps", "stable_zone", 12, 1056, -544, 1248, -320, "S", 192, 64, 7),
    Stair("Door 13 steps", "crypt_zone", 13, -1568, 672, -1344, 864, "W", 128, 0, 7),
]


def stair_steps(st):
    """Return list of (x1, y1, x2, y2, z_top) intermediate tread rectangles for a staircase."""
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


def subtract_rects(rects, cutouts):
    """Subtract axis-aligned cutouts from rectangles so no two floor slabs overlap."""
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


def build_floors():
    """Return non-overlapping floor slabs: (x1, y1, x2, y2, z, zone_key, is_stair)."""
    slabs = []
    for z in ZONES:
        cuts = [(s.x1, s.y1, s.x2, s.y2) for s in STAIRS if s.zone == z.key]
        for x1, y1, x2, y2 in subtract_rects(z.ground, cuts):
            slabs.append((x1, y1, x2, y2, z.z, z.key, False))
    for st in STAIRS:
        for x1, y1, x2, y2, z in stair_steps(st):
            slabs.append((x1, y1, x2, y2, z, st.zone, True))
    for d in DOORS:
        slabs.append((d.x1, d.y1, d.x2, d.y2, d.z, d.a, False))
    return slabs


FLOOR_SLABS = build_floors()

# --- Perimeter & Zone-Divider Walls (zero overlaps, cleanly split around every door) -------

def _split_wall_h(name, x1, x2, y1, y2, z2, door_list, kind="wall"):
    cuts = sorted(
        (d.x1, d.x2) for d in door_list
        if d.y1 < y2 and d.y2 > y1 and d.x1 < x2 and d.x2 > x1
    )
    out, cur = [], x1
    for dx1, dx2 in cuts:
        if dx1 > cur:
            out.append(Wall(name, cur, y1, -32, dx1, y2, z2, kind))
        cur = max(cur, dx2)
    if cur < x2:
        out.append(Wall(name, cur, y1, -32, x2, y2, z2, kind))
    return out


def _split_wall_v(name, x1, x2, y1, y2, z2, door_list, kind="wall"):
    cuts = sorted(
        (d.y1, d.y2) for d in door_list
        if d.x1 < x2 and d.x2 > x1 and d.y1 < y2 and d.y2 > y1
    )
    out, cur = [], y1
    for dy1, dy2 in cuts:
        if dy1 > cur:
            out.append(Wall(name, x1, cur, -32, x2, dy1, z2, kind))
        cur = max(cur, dy2)
    if cur < y2:
        out.append(Wall(name, x1, cur, -32, x2, y2, z2, kind))
    return out


def _build_walls():
    w = []
    # Outer north & south curtain walls
    w += [
        Wall("North curtain wall", -1344, 1792, -32, 1344, 1856, 416, "curtain"),
        Wall("South curtain wall", -1344, -1728, -32, 1344, -1664, 320, "curtain"),
    ]
    # Outer east walls + narrow Wall Walk outer crenellated parapets + turret bastion
    w += [
        Wall("East wall stables", 1280, -1664, -32, 1344, -256, 360, "curtain"),
        Wall("East parapet south", 1280, -256, -32, 1344, 0, 240, "parapet"),
        Wall("Bastion parapet south", 1280, 0, -32, 1392, 64, 240, "parapet"),
        Wall("Bastion parapet east", 1392, 0, -32, 1456, 448, 240, "parapet"),
        Wall("Bastion parapet north", 1280, 384, -32, 1392, 448, 240, "parapet"),
        Wall("East parapet north", 1280, 448, -32, 1344, 704, 240, "parapet"),
        Wall("East wall hall", 1280, 704, -32, 1344, 1792, 416, "curtain"),
    ]
    # Inner west parapet of Wall Walk (waist-high so you overlook the entire central courtyard & Bell Tower!)
    w += [
        Wall("Wall walk west parapet", 960, -256, -32, 1024, 704, 240, "parapet"),
    ]
    # Outer Crypt walls & flanking west curtain walls
    w += [
        Wall("Crypt west wall", -1920, -1216, -32, -1856, 1088, 288, "curtain"),
        Wall("Crypt north wall", -1856, 1024, -32, -1344, 1088, 288, "curtain"),
        Wall("Crypt south wall", -1856, -1216, -32, -1344, -1152, 288, "curtain"),
        Wall("Ditch west wall south", -1344, -1664, -32, -1280, -1152, 320, "curtain"),
        Wall("Chapel west wall north", -1344, 1024, -32, -1280, 1792, 384, "curtain"),
    ]
    # Inner vertical dividers (zero corner overlaps)
    w += _split_wall_v("West inner divider", -1344, -1280, -1152, 1024, 320, DOORS, "wall")
    w += _split_wall_v("Mid-west divider", -640, -576, -1664, 1216, 352, DOORS, "wall")
    w += _split_wall_v("Mid-east divider S", 576, 640, -1664, 256, 352, DOORS, "wall")
    w += _split_wall_v("Mid-east divider N", 576, 640, 704, 1216, 352, DOORS, "wall")
    w += [Wall("Keep north divider", -32, 1280, -32, 32, 1792, 384, "wall")]

    # Inner horizontal dividers (flush to vertical dividers, zero corner overlaps)
    w += _split_wall_h("South ditch divider", -1280, -640, -704, -640, 288, DOORS, "wall")
    w += [Wall("South forge divider", -576, -704, -32, 576, -640, 288, "wall")]
    w += _split_wall_h("North garden divider", -1280, -640, 192, 256, 352, DOORS, "wall")
    w += _split_wall_h("North toll divider", -576, 576, 192, 256, 352, DOORS, "wall")
    w += [Wall("North stables divider", 640, 192, -32, 960, 256, 320, "wall")]
    w += _split_wall_h("Hall south divider", 640, 1280, 704, 768, 352, DOORS, "wall")
    w += [Wall("Upper ward north wall", -640, 1216, -32, 640, 1280, 384, "wall")]
    w += _split_wall_h("Wall walk south wall", 960, 1280, -320, -256, 360, DOORS, "wall")

    # Stair side retaining / parapet walls
    w += [
        Wall("Door 3 rail W", -112, 256, 128, -96, 352, 176, "rail"),
        Wall("Door 3 rail E", 96, 256, 128, 112, 352, 176, "rail"),
        Wall("Door 5 rail W", -1072, 256, 128, -1056, 352, 176, "rail"),
        Wall("Door 5 rail E", -864, 256, 128, -848, 352, 176, "rail"),
        Wall("Door 8 rail W", -1072, -800, 0, -1056, -704, 112, "rail"),
        Wall("Door 8 rail E", -864, -800, 0, -848, -704, 112, "rail"),
        Wall("Door 11 rail W", 1040, 608, 192, 1056, 704, 240, "rail"),
        Wall("Door 11 rail E", 1248, 608, 192, 1264, 704, 240, "rail"),
        Wall("Door 12 rail W", 1040, -544, 64, 1056, -320, 224, "rail"),
        Wall("Door 12 rail E", 1248, -544, 64, 1264, -320, 224, "rail"),
        Wall("Door 13 rail S", -1568, 656, 0, -1344, 672, 160, "rail"),
        Wall("Door 13 rail N", -1568, 864, 0, -1344, 880, 160, "rail"),
    ]
    return w


WALLS = _build_walls()

# --- Landmarks, Buildings & Playable Obstacles ---------------------------------------------

STRUCTURES = [
    # Toll Yard (start_zone, z=64) — central entry courtyard
    Box("Toll Cart", "start_zone", -80, -256, 80, -64, 64, 136, "cart"),
    Box("Matous's Toll Booth", "start_zone", -448, -544, -304, -400, 64, 224, "booth"),

    # Upper Ward (ward_zone, z=128) — central courtyard around THE BELL TOWER!
    Box("Bell Tower", "ward_zone", -128, 640, 128, 896, 128, 760, "bell_tower"),
    Box("Hoist Pad Upper", "ward_zone", -528, 1040, -384, 1184, 128, 138, "hoist_pad"),
    Box("Terrace Planter", "ward_zone", 704, 416, 832, 544, 128, 164, "herb_bed"),

    # Stables (stable_zone, z=64) — open-ended timber barn + paddock
    Box("Stable wall W", "stable_zone", 800, -1472, 832, -896, 64, 208, "stable_wall"),
    Box("Stable wall E", "stable_zone", 1088, -1472, 1120, -896, 64, 208, "stable_wall"),
    Box("Hay wagon", "stable_zone", 752, 16, 848, 128, 64, 116, "wagon"),

    # Herb Garden (garden_zone, z=64) — central stone well + 2 herb beds
    Box("Stone Well", "garden_zone", -1024, -288, -896, -160, 64, 160, "well"),
    Box("Herb bed S", "garden_zone", -1152, -480, -1024, -400, 64, 96, "herb_bed"),
    Box("Herb bed N", "garden_zone", -1152, -48, -1024, 32, 64, 96, "herb_bed"),

    # Forge (forge_zone, z=32) — smithy pavilion + waterwheel trough
    Box("Smithy Hearth & Bell", "forge_zone", -160, -1344, 160, -1024, 32, 160, "smithy"),
    Box("Waterwheel trough", "forge_zone", -160, -1664, 160, -1536, 32, 160, "waterwheel"),

    # Dry Ditch (ditch_zone, z=0) — ruined masonry pier
    Box("Ruined Pier", "ditch_zone", -1056, -1312, -864, -1056, 0, 112, "ruin"),

    # Great Hall (hall_zone, z=128) — L-shaped north & east keep wing
    Box("Kitchen counter", "hall_zone", 64, 1472, 160, 1664, 128, 168, "counter"),
    Box("Banquet Table W", "hall_zone", 256, 1472, 704, 1568, 128, 168, "table"),
    Box("Banquet Table E", "hall_zone", 832, 1472, 1120, 1568, 128, 168, "table"),
    Box("East Hall Pillar", "hall_zone", 912, 976, 1008, 1072, 128, 352, "pillar"),

    # Wall Walk (wall_zone, z=192) — narrow outer battlement with central watch turret
    Box("Watch Turret", "wall_zone", 1152, 160, 1264, 288, 192, 408, "turret"),

    # Chapel (chapel_zone, z=128) — graveyard south/west + Gothic Chapel Nave north
    Box("Grave monument", "chapel_zone", -1024, 672, -896, 864, 128, 196, "gravestone"),
    Box("Chapel Altar Island", "chapel_zone", -448, 1472, -224, 1600, 128, 176, "altar"),

    # Crypt (crypt_zone, z=0) — sunken hall on west flank
    Box("Sarcophagus N", "crypt_zone", -1648, 96, -1552, 416, 0, 88, "tomb"),
    Box("Sarcophagus S", "crypt_zone", -1648, -480, -1552, -160, 0, 88, "tomb"),
    Box("Crypt Pillar S", "crypt_zone", -1648, -736, -1552, -640, 0, 224, "pillar"),
    Box("Hoist Pad Crypt", "crypt_zone", -1488, 160, -1360, 288, 0, 10, "hoist_pad"),
]

# Indoor boxes used for lighting (x1, y1, x2, y2, z1, z2)
INDOORS = [
    (32, 1280, 1280, 1792, 128, 416),    # Great Hall north wing
    (640, 768, 1280, 1280, 128, 416),    # Great Hall east wing
    (-640, 1280, -32, 1792, 128, 384),   # Chapel Nave
    (800, -1472, 1120, -896, 64, 240),   # Stables Barn
    (-1856, -1152, -1344, 1024, 0, 288), # Crypt
    (-160, -1344, 160, -1024, 32, 200),  # Smithy Pavilion
]

# --- Player Start, Items, Perks, Mystery Box, Power & Spawns --------------------------------

STARTS = [
    Spot("spawn_1", "start_zone", 0, -480, 64, "player", "Centered in Toll Yard facing north toward Bell Tower"),
]

ITEMS = [
    # 7 Perks (Brother Havel's barrels)
    Item("Quick Revive", "perk", "start_zone", -512, 64, 64, 0, "Northwest corner of Toll Yard"),
    Item("Mule Kick", "perk", "stable_zone", 1200, -1568, 64, 180, "Southeast corner of Stables"),
    Item("Speed Cola", "perk", "garden_zone", -1216, -224, 64, 0, "West garden wall"),
    Item("Double Tap", "perk", "forge_zone", -496, -1568, 32, 0, "Southwest corner of Forge"),
    Item("Juggernog", "perk", "hall_zone", 1200, 1280, 128, 180, "East wall of Great Hall"),
    Item("Stamin-Up", "perk", "wall_zone", 1224, -96, 192, 180, "South stretch of Wall Walk"),
    Item("Deadshot", "perk", "chapel_zone", -1200, 1696, 128, 0, "Northwest corner of Chapel graveyard"),

    # 5 Mystery Box spots (Pedlar's trunk)
    Item("chest_stable", "box", "stable_zone", 720, -480, 64, 0, "Stables west paddock"),
    Item("chest_garden", "box", "garden_zone", -1216, 96, 64, 0, "Herb Garden north wall"),
    Item("chest_ward", "box", "ward_zone", 496, 1136, 128, 180, "Northeast corner of Upper Ward"),
    Item("chest_hall", "box", "hall_zone", 1120, 1712, 128, 270, "Great Hall north wall"),
    Item("chest_chapel", "box", "chapel_zone", -720, 1712, 128, 270, "Chapel north wall"),

    # Key objectives
    Item("Pack-a-Punch", "pap", "crypt_zone", -1776, 0, 0, 0, "Hidden furnace in the Crypt"),
    Item("Waterwheel Power", "power", "forge_zone", 0, -1488, 32, 90, "South wall of Forge beside waterwheel"),
    Item("Sluice Crank", "part", "garden_zone", -1200, -560, 64, 0, "Herb Garden southwest corner"),
    Item("Drive Belt", "part", "stable_zone", 1200, -832, 64, 180, "Stables east rack"),
    Item("Pot of Tallow", "part", "ditch_zone", -1200, -1568, 0, 0, "Dry Ditch southwest mud"),
]

# Zombie spawns (4 per zone, on open walkable ground)
SPAWNS = {
    "start_zone": [
        Spot("S1", "start_zone", -448, 80, 64),
        Spot("S2", "start_zone", 448, 80, 64),
        Spot("S3", "start_zone", 448, -512, 64),
        Spot("S4", "start_zone", -224, -512, 64),
    ],
    "stable_zone": [
        Spot("ST1", "stable_zone", 720, -1568, 64),
        Spot("ST2", "stable_zone", 1200, -1408, 64),
        Spot("ST3", "stable_zone", 1200, -704, 64),
        Spot("ST4", "stable_zone", 720, -128, 64),
    ],
    "garden_zone": [
        Spot("G1", "garden_zone", -736, 96, 64),
        Spot("G2", "garden_zone", -736, -512, 64),
        Spot("G3", "garden_zone", -1184, -320, 64),
        Spot("G4", "garden_zone", -1088, 96, 64),
    ],
    "forge_zone": [
        Spot("F1", "forge_zone", -448, -832, 32),
        Spot("F2", "forge_zone", 448, -832, 32),
        Spot("F3", "forge_zone", 448, -1568, 32),
        Spot("F4", "forge_zone", -368, -1568, 32),
    ],
    "ditch_zone": [
        Spot("D1", "ditch_zone", -1184, -832, 0),
        Spot("D2", "ditch_zone", -736, -832, 0),
        Spot("D3", "ditch_zone", -736, -1568, 0),
        Spot("D4", "ditch_zone", -1184, -1408, 0),
    ],
    "ward_zone": [
        Spot("W1", "ward_zone", -448, 384, 128),
        Spot("W2", "ward_zone", 448, 384, 128),
        Spot("W3", "ward_zone", 448, 1088, 128),
        Spot("W4", "ward_zone", -320, 1088, 128),
    ],
    "hall_zone": [
        Spot("H1", "hall_zone", 752, 864, 128),
        Spot("H2", "hall_zone", 1184, 864, 128),
        Spot("H3", "hall_zone", 1184, 1696, 128),
        Spot("H4", "hall_zone", 192, 1712, 128),
    ],
    "wall_zone": [
        Spot("WL1", "wall_zone", 1104, 512, 192),
        Spot("WL2", "wall_zone", 1328, 160, 192),
        Spot("WL3", "wall_zone", 1088, -160, 192),
        Spot("WL4", "wall_zone", 1104, 384, 192),
    ],
    "chapel_zone": [
        Spot("CH1", "chapel_zone", -1184, 384, 128),
        Spot("CH2", "chapel_zone", -736, 480, 128),
        Spot("CH3", "chapel_zone", -1184, 1520, 128),
        Spot("CH4", "chapel_zone", -160, 1712, 128),
    ],
    "crypt_zone": [
        Spot("CR1", "crypt_zone", -1760, 896, 0),
        Spot("CR2", "crypt_zone", -1440, -1024, 0),
        Spot("CR3", "crypt_zone", -1760, -1024, 0),
        Spot("CR4", "crypt_zone", -1440, 560, 0),
    ],
}

# Preferred spawn/jump landing point per zone
HOMES = {
    "start_zone": (0, -480),
    "stable_zone": (832, -640),
    "garden_zone": (-960, -400),
    "forge_zone": (0, -832),
    "ditch_zone": (-960, -912),
    "ward_zone": (0, 464),
    "hall_zone": (768, 960),
    "wall_zone": (1120, -64),
    "chapel_zone": (-960, 512),
    "crypt_zone": (-1712, 0),
}

# Closed training loops (every zone has one + 1 grand castle loop)
ROUTES = [
    Route("L1", "Toll Yard cart loop", "start_zone", True, [
        (-224, -368), (224, -368), (224, 64), (-224, 64), (-224, -368),
    ]),
    Route("L2", "Stables barn loop", "stable_zone", True, [
        (960, -1568), (960, -768), (1200, -768), (1200, -1568), (960, -1568),
    ]),
    Route("L3", "Herb Garden well loop", "garden_zone", True, [
        (-1120, -368), (-784, -368), (-784, -80), (-1120, -80), (-1120, -368),
    ]),
    Route("L4", "Forge smithy loop", "forge_zone", True, [
        (-320, -1440), (320, -1440), (320, -864), (-320, -864), (-320, -1440),
    ]),
    Route("L5", "Dry Ditch pier loop", "ditch_zone", True, [
        (-1168, -1440), (-752, -1440), (-752, -928), (-1168, -928), (-1168, -1440),
    ]),
    Route("L6", "Upper Ward Bell Tower loop", "ward_zone", True, [
        (-320, 448), (320, 448), (320, 1056), (-320, 1056), (-320, 448),
    ]),
    Route("L7", "Great Hall wing loop", "hall_zone", True, [
        (768, 864), (1136, 864), (1136, 1360), (768, 1360), (768, 864),
    ]),
    Route("L8", "Wall Walk turret loop", "wall_zone", True, [
        (1088, 96), (1328, 96), (1328, 352), (1088, 352), (1088, 96),
    ]),
    Route("L9", "Chapel choir & altar loop", "chapel_zone", True, [
        (-544, 1376), (-128, 1376), (-128, 1696), (-544, 1696), (-544, 1376),
    ]),
    Route("L10", "Crypt tomb loop", "crypt_zone", True, [
        (-1744, -560), (-1456, -560), (-1456, 512), (-1744, 512), (-1744, -560),
    ]),
    Route("G", "Grand castle lap", "start_zone", True, [
        (320, -192), (832, -192), (832, -640), (960, -640), (960, -1568),
        (720, -1568), (720, -1184), (320, -1184), (320, -1440), (-320, -1440),
        (-320, -1184), (-752, -1184), (-752, -928), (-960, -928), (-960, -368),
        (-784, -368), (-784, -80), (-960, -80), (-960, 512), (-768, 512),
        (-768, 992), (-320, 992), (-320, 448), (320, 448), (320, 992),
        (768, 992), (768, 864), (1152, 864), (1152, 480), (1088, 480),
        (1088, -192), (1152, -192), (1152, -640), (832, -640), (832, -192),
        (320, -192),
    ]),
]


def home_of(key):
    return HOMES[key]


# --- Geometry & Grid Helpers ----------------------------------------------------------------

def floor_at(x, y):
    best = None
    for x1, y1, x2, y2, z, _, _ in FLOOR_SLABS:
        if x1 <= x <= x2 and y1 <= y <= y2:
            if best is None or z > best:
                best = z
    return best


def zone_at(x, y):
    for x1, y1, x2, y2, _, zkey, _ in FLOOR_SLABS:
        if x1 <= x <= x2 and y1 <= y <= y2:
            return zkey
    return None


def _block_rect(grid, x1, y1, x2, y2, z1, z2):
    i1 = max(0, int((x1 - GX) // STEP))
    i2 = min(GW - 1, int((x2 - GX) // STEP))
    j1 = max(0, int((y1 - GY) // STEP))
    j2 = min(GH - 1, int((y2 - GY) // STEP))
    for j in range(j1, j2 + 1):
        row = grid[j]
        for i in range(i1, i2 + 1):
            fz = row[i]
            if fz >= 0 and z2 > fz + STEP_UP and z1 < fz + 72:
                row[i] = -1


def walk_grid(open_doors=(), structures=True):
    grid = [[-1] * GW for _ in range(GH)]
    for x1, y1, x2, y2, z, _, _ in FLOOR_SLABS:
        i1 = max(0, int((x1 - GX) // STEP))
        i2 = min(GW - 1, int(((x2 - 0.01) - GX) // STEP))
        j1 = max(0, int((y1 - GY) // STEP))
        j2 = min(GH - 1, int(((y2 - 0.01) - GY) // STEP))
        for j in range(j1, j2 + 1):
            row = grid[j]
            for i in range(i1, i2 + 1):
                if z > row[i]:
                    row[i] = z
    for w in WALLS:
        _block_rect(grid, w.x1, w.y1, w.x2, w.y2, w.z1, w.z2)
    open_set = set(open_doors)
    for d in DOORS:
        if d.n not in open_set:
            _block_rect(grid, d.x1, d.y1, d.x2, d.y2, d.z, d.z + 260)
    if structures:
        for b in STRUCTURES:
            if b.kind != "hoist_pad":
                _block_rect(grid, b.x1, b.y1, b.x2, b.y2, b.z1, b.z2)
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

    for i, a in enumerate(FLOOR_SLABS):
        for b in FLOOR_SLABS[i + 1:]:
            if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                problems.append(f"Floor slabs overlap: {a[:5]} ({a[5]}) and {b[:5]} ({b[5]})")

    shut = walk_grid()
    reach = {z.key: flood(shut, *home_of(z.key)) for z in ZONES}
    for z in ZONES:
        if not at(reach[z.key], *home_of(z.key)):
            problems.append(f"Home point for {z.name} is blocked or void")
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
                problems.append(f"Zombie spawn {s.name} is not reachable in {names[zkey]}")
            elif abs(floor_at(s.x, s.y) - s.z) > 1:
                problems.append(f"Zombie spawn {s.name} z={s.z} does not match floor z={floor_at(s.x, s.y)}")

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
    xmin, ymin, xmax, ymax = -1984, -1792, 1520, 1920
    scale = 0.24
    pad = 40
    w = int((xmax - xmin) * scale) + pad * 2
    h = int((ymax - ymin) * scale) + pad * 2
    sx = lambda x: pad + (x - xmin) * scale
    sy = lambda y: pad + (ymax - y) * scale

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="Segoe UI, system-ui, sans-serif">',
        f'<rect width="{w}" height="{h}" fill="#1b1c1e"/>',
    ]
    for z in ZONES:
        for x1, y1, x2, y2 in z.ground:
            parts.append(
                f'<rect x="{sx(x1):.1f}" y="{sy(y2):.1f}" width="{(x2 - x1) * scale:.1f}" '
                f'height="{(y2 - y1) * scale:.1f}" fill="{z.colour}" stroke="#333" stroke-width="1"/>'
            )
    for st in STAIRS:
        parts.append(
            f'<rect x="{sx(st.x1):.1f}" y="{sy(st.y2):.1f}" width="{(st.x2 - st.x1) * scale:.1f}" '
            f'height="{(st.y2 - st.y1) * scale:.1f}" fill="#8f8370" stroke="#222" stroke-width="1"/>'
        )
    for wall in WALLS:
        col = "#4a4e54" if wall.kind != "parapet" else "#737a82"
        parts.append(
            f'<rect x="{sx(wall.x1):.1f}" y="{sy(wall.y2):.1f}" width="{max(1.5, (wall.x2 - wall.x1) * scale):.1f}" '
            f'height="{max(1.5, (wall.y2 - wall.y1) * scale):.1f}" fill="{col}"/>'
        )
    for b in STRUCTURES:
        col = "#a67c52" if b.kind != "bell_tower" else "#5c3d2e"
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
            f'<text x="{sx(hx):.1f}" y="{sy(hy) - 10:.1f}" font-size="14" font-weight="700" '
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
- Overall footprint: `X -1856..1392` (3,248 wide), `Y -1664..1792` (3,456 deep), Bell Tower spire `Z 760`
- Courtyard centered at `X = 0` (`Toll Yard` + `Upper Ward` surrounded on all four sides)
- Outer battlements (`Wall Walk`): narrowed to `256` wide (`368` at central turret bastion) with open waist-high parapets overlooking both the courtyard and valley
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
    print(f"Castle Zvonov: {len(ZONES)} zones, {len(DOORS)} doors, {len(STAIRS)} stairs, {len(FLOOR_SLABS)} floor slabs")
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
