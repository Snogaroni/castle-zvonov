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
GX, GY = -2240, -1920
GW, GH = 272, 256   # covers X: -2240..2112, Y: -1920..2176

# --- 10 Zones (non-overlapping, side-by-side, 64-unit masonry wall strips) ------------------

ZONES = [
    Zone("start_zone", "Toll Yard", "#f0d9a8", 64, [
        (-384, -576, 832, 640),
    ]),
    Zone("stable_zone", "Stables", "#d8c49a", 64, [
        (896, -1792, 1920, -448),
        (896, -448, 1280, 0),
    ]),
    Zone("garden_zone", "Herb Garden", "#b8d29c", 64, [
        (-1344, -576, -448, 640),
    ]),
    Zone("forge_zone", "Forge", "#d9a98b", 32, [
        (-384, -1792, 832, -640),
    ]),
    Zone("ditch_zone", "Dry Ditch", "#b8afa0", 0, [
        (-1344, -1792, -448, -640),
    ]),
    Zone("ward_zone", "Upper Ward", "#e6d8c3", 128, [
        (-384, 704, 832, 1920),
    ]),
    Zone("hall_zone", "Great Hall", "#d4a6a0", 128, [
        (896, 704, 1920, 1920),
    ]),
    Zone("wall_zone", "Wall Walk", "#c7ced6", 192, [
        (1344, -384, 1920, 640),
    ]),
    Zone("chapel_zone", "Chapel", "#c9bfd8", 128, [
        (-1344, 704, -448, 1920),
    ]),
    Zone("crypt_zone", "Crypt", "#9fa4ad", 0, [
        (-2112, -1152, -1408, 1152),
    ]),
]
ZONE_BY_KEY = {z.key: z for z in ZONES}

# --- 13 Doors (all 192 wide, cost 0 = opens with power) ------------------------------------

DOORS = [
    Door(1, "start_zone", "stable_zone", 750, 64, 832, -320, 896, -128),
    Door(2, "start_zone", "garden_zone", 750, 64, -448, -64, -384, 128),
    Door(3, "start_zone", "ward_zone", 1250, 64, 128, 640, 320, 704),
    Door(4, "stable_zone", "forge_zone", 1000, 64, 832, -1280, 896, -1088),
    Door(5, "garden_zone", "chapel_zone", 1000, 64, -992, 640, -800, 704),
    Door(6, "forge_zone", "ditch_zone", 1000, 32, -448, -1280, -384, -1088),
    Door(7, "ditch_zone", "crypt_zone", 0, 0, -1408, -1024, -1344, -832),
    Door(8, "garden_zone", "ditch_zone", 1000, 64, -992, -640, -800, -576),
    Door(9, "ward_zone", "hall_zone", 1000, 128, 832, 1216, 896, 1408),
    Door(10, "ward_zone", "chapel_zone", 1000, 128, -448, 1216, -384, 1408),
    Door(11, "hall_zone", "wall_zone", 1000, 128, 1536, 640, 1728, 704),
    Door(12, "wall_zone", "stable_zone", 1000, 192, 1536, -448, 1728, -384),
    Door(13, "chapel_zone", "crypt_zone", 0, 128, -1408, 832, -1344, 1024),
]

# --- 8 Staircases (every step 16 rise <= STEP_UP=18, 32 tread) -----------------------------
# dir is the direction going FROM z_from TO z_to ("N", "S", "E", "W").

STAIRS = [
    Stair("Door 3 steps", "ward_zone", 3, 128, 704, 320, 800, "N", 64, 128, 3),
    Stair("Door 4 steps", "forge_zone", 4, 800, -1280, 832, -1088, "W", 64, 32, 1),
    Stair("Door 5 steps", "chapel_zone", 5, -992, 704, -800, 800, "N", 64, 128, 3),
    Stair("Door 6 steps", "ditch_zone", 6, -480, -1280, -448, -1088, "W", 32, 0, 1),
    Stair("Door 8 steps", "ditch_zone", 8, -992, -736, -800, -640, "S", 64, 0, 3),
    Stair("Door 11 steps", "wall_zone", 11, 1536, 544, 1728, 640, "S", 128, 192, 3),
    Stair("Door 12 steps", "stable_zone", 12, 1536, -672, 1728, -448, "S", 192, 64, 7),
    Stair("Door 13 steps", "crypt_zone", 13, -1632, 832, -1408, 1024, "W", 128, 0, 7),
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

# --- Perimeter & Zone-Divider Walls (cleanly split around every door) ---------------------

def _split_wall_h(name, x1, x2, y1, y2, z2, door_list, kind="wall"):
    """Split a horizontal wall strip [x1..x2] x [y1..y2] around doors sitting inside it."""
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
    """Split a vertical wall strip [x1..x2] x [y1..y2] around doors sitting inside it."""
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
    # Outer north curtain wall (y: 1920..1984)
    w += [
        Wall("North wall west", -1408, 1920, -32, -448, 1984, 384, "curtain"),
        Wall("North wall ward", -448, 1920, -32, 896, 1984, 384, "curtain"),
        Wall("North wall hall", 896, 1920, -32, 1984, 1984, 416, "curtain"),
    ]
    # Outer south curtain wall (y: -1856..-1792)
    w += [
        Wall("South wall ditch", -1408, -1856, -32, -448, -1792, 320, "curtain"),
        Wall("South wall forge", -448, -1856, -32, 896, -1792, 320, "curtain"),
        Wall("South wall stables", 896, -1856, -32, 1984, -1792, 320, "curtain"),
    ]
    # Outer east curtain wall (x: 1920..1984)
    w += [
        Wall("East wall stables", 1920, -1792, -32, 1984, -384, 360, "curtain"),
        # Waist-high crenellated parapet on Wall Walk so player looks out over the valley!
        Wall("East parapet wall walk", 1920, -384, -32, 1984, 640, 240, "parapet"),
        Wall("East wall hall", 1920, 640, -32, 1984, 1920, 416, "curtain"),
    ]
    # Outer west wall of Crypt (x: -2176..-2112) & north/south Crypt ends
    w += [
        Wall("Crypt west wall", -2176, -1216, -32, -2112, 1216, 288, "curtain"),
        Wall("Crypt north wall", -2112, 1152, -32, -1344, 1216, 288, "curtain"),
        Wall("Crypt south wall", -2112, -1216, -32, -1344, -1152, 288, "curtain"),
    ]
    # Outer west wall south of Crypt (Ditch) and north of Crypt (Chapel)
    w += [
        Wall("Ditch west wall south", -1408, -1792, -32, -1344, -1152, 320, "curtain"),
        Wall("Chapel west wall north", -1408, 1152, -32, -1344, 1920, 384, "curtain"),
    ]
    # Divider between Crypt and Ditch/Garden/Chapel (x: -1408..-1344), split at Doors 7 & 13
    w += _split_wall_v("West inner divider", -1408, -1344, -1152, 1152, 320, DOORS, "wall")

    # Divider between (Ditch+Garden+Chapel) and (Forge+Toll+Ward) (x: -448..-384), split at Doors 2, 6, 10
    w += _split_wall_v("Mid-west divider", -448, -384, -1792, 1920, 352, DOORS, "wall")

    # Divider between (Forge+Toll+Ward) and (Stables+Bastion+Hall) (x: 832..896), split at Doors 1, 4, 9
    w += _split_wall_v("Mid-east divider", 832, 896, -1792, 1920, 352, DOORS, "wall")

    # Horizontal divider south: between (Ditch+Forge) and (Garden+Toll) (y: -640..-576), split at Door 8
    w += _split_wall_h("South inner divider", -1344, 832, -640, -576, 288, DOORS, "wall")

    # Horizontal divider north: between (Garden+Toll+Hall) and (Chapel+Ward+Hall) (y: 640..704), split at Doors 3, 5, 11
    w += _split_wall_h("North inner divider", -1344, 1920, 640, 704, 352, DOORS, "wall")

    # Horizontal divider between Stables and Wall Walk (y: -448..-384, x: 1280..1920), split at Door 12
    w += _split_wall_h("Wall walk south wall", 1280, 1920, -448, -384, 360, DOORS, "wall")

    # Solid bastion/solar wing between Toll Yard (x=832), Wall Walk (x=1344), and Stables (y=0)
    w += [
        Wall("East bastion solar", 896, 0, -32, 1280, 640, 360, "bastion"),
        Wall("East bastion neck", 1280, -384, -32, 1344, 640, 360, "bastion"),
    ]

    # Stair side retaining / parapet walls so nobody steps sideways off stairs onto higher slabs
    w += [
        Wall("Door 3 rail W", 112, 704, 64, 128, 800, 176, "rail"),
        Wall("Door 3 rail E", 320, 704, 64, 336, 800, 176, "rail"),
        Wall("Door 5 rail W", -1008, 704, 64, -992, 800, 176, "rail"),
        Wall("Door 5 rail E", -800, 704, 64, -784, 800, 176, "rail"),
        Wall("Door 8 rail W", -1008, -736, 0, -992, -640, 112, "rail"),
        Wall("Door 8 rail E", -800, -736, 0, -784, -640, 112, "rail"),
        Wall("Door 11 rail W", 1520, 544, 128, 1536, 640, 240, "rail"),
        Wall("Door 11 rail E", 1728, 544, 128, 1744, 640, 240, "rail"),
        Wall("Door 12 rail W", 1520, -672, 64, 1536, -448, 224, "rail"),
        Wall("Door 12 rail E", 1728, -672, 64, 1744, -448, 224, "rail"),
        Wall("Door 13 rail S", -1632, 816, 0, -1408, 832, 160, "rail"),
        Wall("Door 13 rail N", -1632, 1024, 0, -1408, 1040, 160, "rail"),
    ]
    return w


WALLS = _build_walls()

# --- Landmarks, Buildings & Playable Obstacles (every area has something to circle) ---------

STRUCTURES = [
    # Toll Yard (start_zone, z=64)
    Box("Toll Cart", "start_zone", 144, -112, 304, 112, 64, 136, "cart"),
    Box("Matous's Toll Booth", "start_zone", -192, -384, -32, -224, 64, 224, "booth"),

    # Upper Ward (ward_zone, z=128) — The Bell Tower landmark visible from everywhere!
    Box("Bell Tower", "ward_zone", 96, 1216, 352, 1472, 128, 760, "bell_tower"),
    Box("Hoist Pad Upper", "ward_zone", -368, 1664, -224, 1808, 128, 138, "hoist_pad"),

    # Stables (stable_zone, z=64) — open-ended timber barn with wide central lane
    Box("Stable wall W", "stable_zone", 1088, -1536, 1120, -896, 64, 208, "stable_wall"),
    Box("Stable wall E", "stable_zone", 1440, -1536, 1472, -896, 64, 208, "stable_wall"),
    Box("Hay wagon", "stable_zone", 1632, -1344, 1744, -1184, 64, 116, "wagon"),

    # Herb Garden (garden_zone, z=64) — central well + 4 low herb beds
    Box("Stone Well", "garden_zone", -960, -64, -832, 64, 64, 160, "well"),
    Box("Herb bed NW", "garden_zone", -1184, 256, -1024, 384, 64, 96, "herb_bed"),
    Box("Herb bed NE", "garden_zone", -768, 256, -608, 384, 64, 96, "herb_bed"),
    Box("Herb bed SW", "garden_zone", -1184, -320, -1024, -192, 64, 96, "herb_bed"),
    Box("Herb bed SE", "garden_zone", -768, -320, -608, -192, 64, 96, "herb_bed"),

    # Forge (forge_zone, z=32) — smithy island + waterwheel housing
    Box("Smithy Hearth & Bell", "forge_zone", 64, -1344, 384, -1024, 32, 160, "smithy"),
    Box("Waterwheel trough", "forge_zone", 64, -1792, 384, -1664, 32, 160, "waterwheel"),

    # Dry Ditch (ditch_zone, z=0) — ruined masonry pier island
    Box("Ruined Pier", "ditch_zone", -1024, -1344, -768, -1024, 0, 112, "ruin"),

    # Great Hall (hall_zone, z=128) — two banquet tables + kitchen partition with twin >=192 doors
    Box("Banquet Table W", "hall_zone", 1120, 960, 1216, 1440, 128, 168, "table"),
    Box("Banquet Table E", "hall_zone", 1472, 960, 1568, 1440, 128, 168, "table"),
    Box("Kitchen wall W", "hall_zone", 896, 1584, 960, 1616, 128, 304, "inner_wall"),
    Box("Kitchen wall M", "hall_zone", 1184, 1584, 1472, 1616, 128, 304, "inner_wall"),
    Box("Kitchen wall E", "hall_zone", 1696, 1584, 1920, 1616, 128, 304, "inner_wall"),
    Box("Kitchen counter", "hall_zone", 1216, 1776, 1472, 1872, 128, 168, "counter"),

    # Wall Walk (wall_zone, z=192) — central roofed watch turret (leaving >=192 on both sides)
    Box("Watch Turret", "wall_zone", 1568, 64, 1712, 208, 192, 424, "turret"),

    # Chapel (chapel_zone, z=128) — hollow Gothic Nave with wide south & west doorways + graveyard
    Box("Chapel E wall", "chapel_zone", -608, 1152, -576, 1728, 128, 352, "chapel_wall"),
    Box("Chapel N wall", "chapel_zone", -928, 1696, -576, 1728, 128, 352, "chapel_wall"),
    Box("Chapel S wall W", "chapel_zone", -928, 1152, -896, 1184, 128, 352, "chapel_wall"),
    Box("Chapel S wall E", "chapel_zone", -688, 1152, -576, 1184, 128, 352, "chapel_wall"),
    Box("Chapel W wall S", "chapel_zone", -928, 1152, -896, 1344, 128, 352, "chapel_wall"),
    Box("Chapel W wall N", "chapel_zone", -928, 1536, -896, 1728, 128, 352, "chapel_wall"),
    Box("Altar block", "chapel_zone", -800, 1600, -688, 1664, 128, 176, "altar"),
    Box("Grave marker W", "chapel_zone", -1184, 1392, -1104, 1488, 128, 184, "gravestone"),

    # Crypt (crypt_zone, z=0) — sunken hall with twin central sarcophagus islands
    Box("Sarcophagus N", "crypt_zone", -1824, 160, -1696, 480, 0, 88, "tomb"),
    Box("Sarcophagus S", "crypt_zone", -1824, -480, -1696, -160, 0, 88, "tomb"),
    Box("Crypt Pillar N", "crypt_zone", -1808, 656, -1712, 752, 0, 224, "pillar"),
    Box("Crypt Pillar S", "crypt_zone", -1808, -752, -1712, -656, 0, 224, "pillar"),
    Box("Hoist Pad Crypt", "crypt_zone", -1552, 160, -1424, 288, 0, 10, "hoist_pad"),
]

# Indoor boxes used for lighting (x1, y1, x2, y2, z1, z2)
INDOORS = [
    (896, 704, 1920, 1920, 128, 416),    # Great Hall
    (-928, 1152, -576, 1728, 128, 384),  # Chapel Nave
    (1088, -1536, 1472, -896, 64, 240),  # Stables Barn
    (-2112, -1152, -1408, 1152, 0, 288), # Crypt
    (64, -1344, 384, -1024, 32, 200),    # Smithy Pavilion
]

# --- Player Start, Items, Perks, Mystery Box, Power & Spawns --------------------------------

STARTS = [
    Spot("spawn_1", "start_zone", 224, -400, 64, "player", "Facing north past the Toll Cart toward the Bell Tower"),
]

ITEMS = [
    # 7 Perks (Brother Havel's barrels)
    Item("Quick Revive", "perk", "start_zone", -304, 16, 64, 0, "West wall near Door 2"),
    Item("Mule Kick", "perk", "stable_zone", 1840, -1696, 64, 180, "Southeast corner of Stables"),
    Item("Speed Cola", "perk", "garden_zone", -1264, -48, 64, 0, "West garden wall by beehives"),
    Item("Double Tap", "perk", "forge_zone", -304, -1696, 32, 0, "Southwest corner of Forge"),
    Item("Juggernog", "perk", "hall_zone", 1840, 1344, 128, 180, "East wall of Great Hall"),
    Item("Stamin-Up", "perk", "wall_zone", 1840, 136, 192, 180, "East battlement across from watch turret"),
    Item("Deadshot", "perk", "chapel_zone", -1264, 1744, 128, 0, "Northwest corner of graveyard"),

    # 5 Mystery Box spots (Pedlar's trunk)
    Item("chest_stable", "box", "stable_zone", 1040, -640, 64, 0, "North paddock of Stables"),
    Item("chest_garden", "box", "garden_zone", -1264, 480, 64, 0, "North wall of Herb Garden"),
    Item("chest_ward", "box", "ward_zone", 720, 1744, 128, 180, "Northeast corner of Upper Ward"),
    Item("chest_hall", "box", "hall_zone", 1024, 1840, 128, 270, "Dorota's kitchen"),
    Item("chest_chapel", "box", "chapel_zone", -640, 1824, 128, 270, "North wall behind Chapel"),

    # Key objectives
    Item("Pack-a-Punch", "pap", "crypt_zone", -2016, 0, 0, 0, "Hidden furnace in the Crypt"),
    Item("Waterwheel Power", "power", "forge_zone", 224, -1600, 32, 90, "South wall of Forge beside waterwheel"),
    Item("Sluice Crank", "part", "garden_zone", -1264, -464, 64, 0, "Herb Garden southwest corner"),
    Item("Drive Belt", "part", "stable_zone", 1840, -832, 64, 180, "Stables east rack"),
    Item("Pot of Tallow", "part", "ditch_zone", -1248, -1696, 0, 0, "Dry Ditch southwest mud"),
]

# Zombie spawns (3-4 per zone, on open walkable ground)
SPAWNS = {
    "start_zone": [
        Spot("S1", "start_zone", -256, 480, 64),
        Spot("S2", "start_zone", 688, 480, 64),
        Spot("S3", "start_zone", 688, -448, 64),
        Spot("S4", "start_zone", -256, -448, 64),
    ],
    "stable_zone": [
        Spot("ST1", "stable_zone", 1008, -1664, 64),
        Spot("ST2", "stable_zone", 1808, -1600, 64),
        Spot("ST3", "stable_zone", 1808, -960, 64),
        Spot("ST4", "stable_zone", 1008, -160, 64),
    ],
    "garden_zone": [
        Spot("G1", "garden_zone", -1200, 512, 64),
        Spot("G2", "garden_zone", -560, 512, 64),
        Spot("G3", "garden_zone", -1200, -448, 64),
        Spot("G4", "garden_zone", -560, -448, 64),
    ],
    "forge_zone": [
        Spot("F1", "forge_zone", -240, -768, 32),
        Spot("F2", "forge_zone", 672, -768, 32),
        Spot("F3", "forge_zone", 672, -1664, 32),
        Spot("F4", "forge_zone", -240, -1568, 32),
    ],
    "ditch_zone": [
        Spot("D1", "ditch_zone", -1216, -768, 0),
        Spot("D2", "ditch_zone", -576, -768, 0),
        Spot("D3", "ditch_zone", -576, -1664, 0),
        Spot("D4", "ditch_zone", -1216, -1568, 0),
    ],
    "ward_zone": [
        Spot("W1", "ward_zone", -256, 864, 128),
        Spot("W2", "ward_zone", 688, 864, 128),
        Spot("W3", "ward_zone", 688, 1760, 128),
        Spot("W4", "ward_zone", -160, 1760, 128),
    ],
    "hall_zone": [
        Spot("H1", "hall_zone", 1024, 832, 128),
        Spot("H2", "hall_zone", 1792, 832, 128),
        Spot("H3", "hall_zone", 1792, 1760, 128),
        Spot("H4", "hall_zone", 1024, 1760, 128),
    ],
    "wall_zone": [
        Spot("WL1", "wall_zone", 1456, 448, 192),
        Spot("WL2", "wall_zone", 1808, 448, 192),
        Spot("WL3", "wall_zone", 1456, -272, 192),
        Spot("WL4", "wall_zone", 1808, -272, 192),
    ],
    "chapel_zone": [
        Spot("CH1", "chapel_zone", -1216, 832, 128),
        Spot("CH2", "chapel_zone", -544, 832, 128),
        Spot("CH3", "chapel_zone", -1216, 1792, 128),
        Spot("CH4", "chapel_zone", -544, 1808, 128),
    ],
    "crypt_zone": [
        Spot("CR1", "crypt_zone", -1984, 960, 0),
        Spot("CR2", "crypt_zone", -1536, -992, 0),
        Spot("CR3", "crypt_zone", -1984, -992, 0),
        Spot("CR4", "crypt_zone", -1536, 624, 0),
    ],
}

# Preferred spawn/jump landing point per zone
HOMES = {
    "start_zone": (224, -400),
    "stable_zone": (1280, -640),
    "garden_zone": (-896, -240),
    "forge_zone": (224, -832),
    "ditch_zone": (-896, -864),
    "ward_zone": (224, 960),
    "hall_zone": (1344, 864),
    "wall_zone": (1632, -160),
    "chapel_zone": (-896, 960),
    "crypt_zone": (-1952, 0),
}

# Closed training loops (every zone has one + 1 grand castle loop)
ROUTES = [
    Route("L1", "Toll Yard cart loop", "start_zone", True, [
        (0, -160), (480, -160), (480, 288), (0, 288), (0, -160),
    ]),
    Route("L2", "Stables barn loop", "stable_zone", True, [
        (1280, -1664), (1280, -768), (1568, -768), (1568, -1664), (1280, -1664),
    ]),
    Route("L3", "Herb Garden well loop", "garden_zone", True, [
        (-1024, -128), (-768, -128), (-768, 128), (-1024, 128), (-1024, -128),
    ]),
    Route("L4", "Forge smithy loop", "forge_zone", True, [
        (-128, -1472), (576, -1472), (576, -896), (-128, -896), (-128, -1472),
    ]),
    Route("L5", "Dry Ditch pier loop", "ditch_zone", True, [
        (-1184, -1504), (-608, -1504), (-608, -896), (-1184, -896), (-1184, -1504),
    ]),
    Route("L6", "Upper Ward Bell Tower loop", "ward_zone", True, [
        (-128, 992), (576, 992), (576, 1696), (-128, 1696), (-128, 992),
    ]),
    Route("L7", "Great Hall table loop", "hall_zone", True, [
        (1008, 864), (1680, 864), (1680, 1504), (1008, 1504), (1008, 864),
    ]),
    Route("L8", "Wall Walk turret loop", "wall_zone", True, [
        (1456, -96), (1808, -96), (1808, 368), (1456, 368), (1456, -96),
    ]),
    Route("L9", "Chapel nave & graveyard loop", "chapel_zone", True, [
        (-768, 1024), (-768, 1440), (-1056, 1440), (-1056, 1024), (-768, 1024),
    ]),
    Route("L10", "Crypt tomb loop", "crypt_zone", True, [
        (-1968, -608), (-1552, -608), (-1552, 608), (-1968, 608), (-1968, -608),
    ]),
    Route("G", "Grand castle lap", "start_zone", True, [
        (512, -224), (1120, -224), (1120, -640), (1280, -640), (1280, -1664),
        (1008, -1664), (1008, -1184), (544, -1184), (544, -1472), (-160, -1472),
        (-160, -1184), (-576, -1184), (-576, -896), (-896, -896), (-896, -128),
        (-640, -128), (-640, 128), (-896, 128), (-896, 960), (-512, 960),
        (-512, 1312), (-160, 1312), (-160, 1024), (544, 1024), (544, 1312),
        (1008, 1312), (1008, 864), (1632, 864), (1632, 448), (1456, 448),
        (1456, -224), (1632, -224), (1632, -736), (1120, -736), (1120, -224),
        (512, -224),
    ]),
]


def home_of(key):
    return HOMES[key]


# --- Geometry & Grid Helpers ----------------------------------------------------------------

def floor_at(x, y):
    """Return highest walkable floor z at (x, y), or None if outside walkable ground."""
    best = None
    for x1, y1, x2, y2, z, _, _ in FLOOR_SLABS:
        if x1 <= x <= x2 and y1 <= y <= y2:
            if best is None or z > best:
                best = z
    return best


def zone_at(x, y):
    """Return zone key containing (x, y), or None."""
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
    """Return GH x GW grid of walkable floor height z, or -1 if blocked/void."""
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
    """Flood-fill on step-height-aware grid where neighbor |z_a - z_b| <= STEP_UP."""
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
    """Approximate clear corridor width (units) centered at (x, y) honoring step height."""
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

    # 1. No overlapping floor slabs (no stacked floors)
    for i, a in enumerate(FLOOR_SLABS):
        for b in FLOOR_SLABS[i + 1:]:
            if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                problems.append(f"Floor slabs overlap: {a[:5]} ({a[5]}) and {b[:5]} ({b[5]})")

    # 2. With all doors shut, every zone is isolated
    shut = walk_grid()
    reach = {z.key: flood(shut, *home_of(z.key)) for z in ZONES}
    for z in ZONES:
        if not at(reach[z.key], *home_of(z.key)):
            problems.append(f"Home point for {z.name} is blocked or void")
        for other in ZONES:
            if z.key != other.key and at(reach[z.key], *home_of(other.key)):
                problems.append(f"{z.name} leaks into {other.name} with all doors shut")

    # 3. Each door connects EXACTLY (d.a, d.b)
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

    # 4. With all doors open, every zone home, start, spawn, and item is reachable
    open_grid = walk_grid(all_doors)
    everywhere = flood(open_grid, *home_of("start_zone"))
    lost = 0
    for j in range(GH):
        for i in range(GW):
            if open_grid[j][i] >= 0 and not everywhere[j][i]:
                lost += 1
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

    # 5. Every zone has >= 2 ways out; with power doors shut, non-Crypt zones form one graph with >= 2 ways out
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

    # 6. Check every training loop clear width
    for r in ROUTES:
        worst = min((clear_width(open_grid, x, y), round(x), round(y)) for x, y in walk_along(r))
        narrow[r.key] = worst[0]
        if r.closed and worst[0] < PINCH:
            problems.append(f"Loop {r.key} ({r.name}) narrows to {worst[0]} near {worst[1:]}")

    # 7. Check staircase step heights <= STEP_UP
    for st in STAIRS:
        rise = abs(st.z_to - st.z_from) / (st.steps + 1)
        if rise > STEP_UP:
            problems.append(f"{st.name} step rise {rise:.1f} exceeds {STEP_UP}")

    return problems, narrow


# --- SVG Plan & LAYOUT.md Generator ---------------------------------------------------------

def picture():
    xmin, ymin, xmax, ymax = -2240, -1920, 2060, 2060
    scale = 0.22
    pad = 40
    w = int((xmax - xmin) * scale) + pad * 2
    h = int((ymax - ymin) * scale) + pad * 2
    sx = lambda x: pad + (x - xmin) * scale
    sy = lambda y: pad + (ymax - y) * scale

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="Segoe UI, system-ui, sans-serif">',
        f'<rect width="{w}" height="{h}" fill="#1b1c1e"/>',
    ]
    # Zone floors
    for z in ZONES:
        for x1, y1, x2, y2 in z.ground:
            parts.append(
                f'<rect x="{sx(x1):.1f}" y="{sy(y2):.1f}" width="{(x2 - x1) * scale:.1f}" '
                f'height="{(y2 - y1) * scale:.1f}" fill="{z.colour}" stroke="#333" stroke-width="1"/>'
            )
    # Stairs
    for st in STAIRS:
        parts.append(
            f'<rect x="{sx(st.x1):.1f}" y="{sy(st.y2):.1f}" width="{(st.x2 - st.x1) * scale:.1f}" '
            f'height="{(st.y2 - st.y1) * scale:.1f}" fill="#8f8370" stroke="#222" stroke-width="1"/>'
        )
    # Walls
    for wall in WALLS:
        col = "#4a4e54" if wall.kind != "parapet" else "#737a82"
        parts.append(
            f'<rect x="{sx(wall.x1):.1f}" y="{sy(wall.y2):.1f}" width="{max(1.5, (wall.x2 - wall.x1) * scale):.1f}" '
            f'height="{max(1.5, (wall.y2 - wall.y1) * scale):.1f}" fill="{col}"/>'
        )
    # Structures
    for b in STRUCTURES:
        col = "#a67c52" if b.kind != "bell_tower" else "#5c3d2e"
        parts.append(
            f'<rect x="{sx(b.x1):.1f}" y="{sy(b.y2):.1f}" width="{(b.x2 - b.x1) * scale:.1f}" '
            f'height="{(b.y2 - b.y1) * scale:.1f}" fill="{col}" stroke="#222" stroke-width="1"/>'
        )
    # Doors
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
    # Labels
    for z in ZONES:
        hx, hy = home_of(z.key)
        parts.append(
            f'<text x="{sx(hx):.1f}" y="{sy(hy) - 10:.1f}" font-size="14" font-weight="700" '
            f'fill="#111" stroke="#fff" stroke-width="3" paint-order="stroke" text-anchor="middle">{z.name} (z={z.z})</text>'
        )
    # Items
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
- Overall footprint: `X -2112..1920` (4,032 wide), `Y -1792..1920` (3,712 deep), Bell Tower spire `Z 760`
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
        import scene  # imported here because scene.py imports layout
        WALK_FILE.write_text(scene.page(WALK_TEMPLATE.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
        print("Wrote", WALK_FILE.relative_to(ROOT))


if __name__ == "__main__":
    main()
