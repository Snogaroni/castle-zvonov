"""Build the playable Black Ops III Castle Zvonov .map files from tools/layout.py.

  py tools/greybox.py         writes map/prefabs/blocks.map
  py tools/greybox.py setup   also updates map/zm_zvonov.map with a sealed sky,
                              sun/umbra volumes, starts, and blocks.map (idempotent)

Uses 100% pure weathered stock BO3 stone/wood/plaster materials (zero brick!) and builds:
  - 4-level central castle with the outline from tools/castle.py: towers, apse, wings, prows and the wrap-around balcony
  - Stacked non-overlapping info_volumes for all 4 castle levels + 5 exterior bailey yards + 360° Wall Walk
  - 24-segment concentric double oval walls, 360° Wall Walk, 8 outer bastions, 4 cardinal gatehouses
  - Solid buildings along the wall, and everything in tools/village.py: main gate, drawbridge, village, walk-in houses
  - The Charnel Tower and covered walks (tools/walks.py), the bell tower (tools/belltower.py) and the cobbled paths (tools/ground.py)
"""
import base64
import json
import sys
from array import array
from itertools import combinations
from math import atan2, cos, degrees, hypot, radians, sin

import atmosphere as ATM
import castle as C
import ground as G
import hills as HL
import holes
import layout as L
import light
import mapfile as M
import village as V
import walks as W

NAME = "zm_zvonov"
BLOCKS = L.ROOT / "map" / "prefabs" / "blocks.map"
MAIN = L.ROOT / "map" / f"{NAME}.map"
SCRIPT = L.ROOT / "usermap" / "scripts" / "zm" / f"{NAME}.gsc"

HIDDEN = "caulk"
CLIP = "clip"
# What each surface is made of: (material name, how many units one copy covers). All of them come with the Mod Tools, and
# were picked by looking at the pictures themselves. To try others, put only the ones you want to change in
# tools/textures.json, such as {"CURTAIN_STONE": ["material_name", 128]}
TEXTURES = {
    "CURTAIN_STONE": ("t7_rock_wall_loose", 160),                     # outer walls: rubble stone
    "BLOCK_STONE": ("t7_stone_wall_blocks_01", 160),                  # castle, upper floors: pale weathered blocks
    "AGED_STONE": ("t7_stone_sandstone_block_med_01_grey", 128),      # castle, ground floor and trim: darker blocks
    "MOSS_STONE": ("t7_brick_rock_wall_moss_01", 128),
    "DARK_STONE": ("t7_stone_granite_block_med_01", 128),             # Crypt
    "HOUSE_STONE": ("t7_stone_wall_medieval", 128),
    "PLINTH": ("t7_stone_wall_cut_fieldstone", 128),                  # the stone foot under every house
    "COBBLE": ("t7_stone_cobblestone_01", 96),
    "FLAGSTONE": ("zvonov_wet_flagstone", 128),
    "HALL_FLOOR": ("t7_stone_gneiss_tile_irregular", 128),
    "SHINGLE": ("p7_vld_wood_shingles_01", 192),
    "WOOD": ("t7_wood_planks_rustic", 128),
    "WOOD_GREY": ("t7_wood_planks_weathered_teak", 128),
    "WOOD_MOSSY": ("t7_wood_worn_decaying_01", 96),
    "DOOR_WOOD": ("t7_wood_worn_dark_oak", 64),                       # warmer, so doors and shutters stand out
    "DARK_WOOD": ("t7_wood_planks_worn", 96),
    "BEAM": ("t7_wood_beam_worn_oak_bleached_dark", (32, 128)),       # a tall picture: 32 across, 128 along the grain
    "DIRT": ("zvonov_wet_dirt", 128),
    "GRASS_PATCH": ("t7_grass_crab_low_sparse_green_blend", 160),     # the same with soft edges, in the yards
    "GRASS": ("t7_grass_crab_low_sparse_green", 160),
    "IRON": ("t7_metal_worn_painted_graphite_dirty", 64),
    "PLASTER": ("t7_plaster_rough_worn_01", 128),                     # houses outside: old limewash
    "PLASTER_IN": ("t7_plaster_rough_light_01", 128),                 # and inside
    "RIDGE": ("t7_wood_beam_worn_oak_bleached", (32, 128)),           # pale caps along the steep roofs
    "LINEN": ("t7_cloth_canvas_dirty_01", 48),
    "FUR": ("t7_cloth_carpet_wool_thick", 48),
    "RED": ("zvonov_cloth_red", 48),                                  # these six are ours: tools/art.py
    "GREEN": ("zvonov_cloth_green", 48),
    "HERB": ("zvonov_cloth_herb", 24),
    "GOLD": ("zvonov_cloth_gold", 48),                                # gold thread and gold paint
    "SOOT": ("zvonov_soot", 64),
    "BRASS": ("zvonov_brass", 64),
    "SILVER": ("zvonov_silver", 64),
    "COPPER": ("zvonov_copper", 64),                                  # the still in the West Herbary Yard
    "TONIC": ("zvonov_tonic", 48),                                    # and what drips out of it
    "LIME": ("t7_plaster_rough_worn_01", 192),                        # the round Charnel Tower
    "STRAW": ("t7_mp_vld_hay_01", 96),
    "ROUND_COBBLE": ("t7_rock_cobblestone_round", 96),                # inside the main gate. The same stones as the paths
    "PATH": ("zvonov_cobble_path", 96),                               # ours: the paths, which fade out into the dirt
}
SIGN_PAINT = {"whitewash": "zvonov_signs", None: "zvonov_signs"}  # what's behind shows through the worn parts. Sheets, paper, and brass are cut out: tools/art.py
LAID = {name: f"zvonov_{name}" for name in V.LAID}
PICTURES = {"rug": "t7_cloth_cai_rug", **{name: f"zvonov_{name}" for name in V.PAINTINGS}}   # the paintings are ours: tools/art.py
SWAPS = L.ROOT / "tools" / "textures.json"
if SWAPS.exists():
    for _role, _paint in json.loads(SWAPS.read_text(encoding="utf-8")).items():
        if _role not in TEXTURES:
            sys.exit(f"tools/textures.json: there's no surface called {_role}. Pick from {', '.join(TEXTURES)}")
        TEXTURES[_role] = (str(_paint[0]), tuple(_paint[1]) if isinstance(_paint[1], list) else int(_paint[1]))


def rows(paint):
    """A roof's texture, turned on each side so its rows follow the eaves and the right way is up."""
    def pick(way):
        x, y, z = way
        if abs(z) < max(abs(x), abs(y)) or hypot(x, y) < abs(z) * .02:  # steep sides come out right already
            return paint
        return (*paint[:2], round(degrees(atan2(x, -y)) % 360, 2))
    return pick


CURTAIN_STONE = TEXTURES["CURTAIN_STONE"]
BLOCK_STONE = TEXTURES["BLOCK_STONE"]
AGED_STONE = TEXTURES["AGED_STONE"]
MOSS_STONE = TEXTURES["MOSS_STONE"]
DARK_STONE = TEXTURES["DARK_STONE"]
COBBLE = TEXTURES["COBBLE"]
FLAGSTONE = TEXTURES["FLAGSTONE"]
HALL_FLOOR = TEXTURES["HALL_FLOOR"]
HOUSE_STONE = TEXTURES["HOUSE_STONE"]
PLINTH = TEXTURES["PLINTH"]
SHINGLE = rows(TEXTURES["SHINGLE"])
WOOD = TEXTURES["WOOD"]
DARK_WOOD = TEXTURES["DARK_WOOD"]
DOOR_WOOD = TEXTURES["DOOR_WOOD"]
HOUSE_WOODS = (WOOD, TEXTURES["WOOD_GREY"], TEXTURES["WOOD_MOSSY"])
BEAM = TEXTURES["BEAM"]
BEAM_FLAT = (*BEAM, 90)  # with the grain running sideways
DIRT = TEXTURES["DIRT"]
GRASS = TEXTURES["GRASS"]
IRON = TEXTURES["IRON"]
STUFF = {k: TEXTURES[k] for k in ("PLASTER", "RIDGE", "LINEN", "FUR", "RED", "GREEN", "HERB", "GOLD", "SOOT", "BRASS", "SILVER", "COPPER", "TONIC", "IRON", "DOOR_WOOD", "PLINTH", "COBBLE", "DIRT", "GRASS", "BEAM", "LIME", "STRAW")}
STUFF["LAMP_GLOW"] = TEXTURES["GOLD"]
STUFF.update(SHINGLE=SHINGLE, PLANK=WOOD, FLOOR=WOOD, LOGS=DARK_WOOD, LOG=TEXTURES["BEAM"], STONE=HOUSE_STONE, LEAD=IRON, WATER=(TEXTURES["IRON"][0], 128), CRYPT=DARK_STONE)

CORE = "_prefabs/zm/zm_core/{}.map"
REACH = 48
CLIP_TOP = 512
MOST_SIDES = 16  # Compile stops at a block with more than about 32 corners, top and bottom together, even one you walk through

MACHINES = {
    "Quick Revive": ("vending_revive_struct", 90, 0),
    "Juggernog": ("vending_juggernaut_struct", 90, 0),
    "Speed Cola": ("vending_sleight_struct", 90, 0),
    "Double Tap": ("vending_doubletap_struct", 90, 0),
    "Stamin-Up": ("vending_marathon_struct", 90, 0),
    "Mule Kick": ("vending_additionalprimaryweapon_struct", 90, 0),
    "Deadshot": ("vending_deadshot_struct", 90, 0),
    "Pack-a-Punch": ("vending_weapon_upgrade_spawnable", 180, 0),
}

MAGIC_BOX = {
    "type": "zmcore_MagicBox",
    "barrieranimtime": 0,
    "showalternatemodel": 0,
    "showupgradedmodel": 0,
    "zbarriernumboards": 5,
    **{f"zbarrierboardmodel{n + 1}": v for n, v in enumerate((
        "p6_anim_zm_magic_box_fake", "p6_anim_zm_magic_box", "p6_anim_zm_magic_box", "tag_origin", "tag_origin"
    ))},
    **{f"zbarrierboardanim{n + 1}": f"o_zombie_magic_box_{v}" for n, v in enumerate((
        "fake_idle_twitch_a", "leave", "close", "teddy_rise", "teddy_rise"
    ))},
    **{f"zbarriertearanim{n + 1}": f"o_zombie_magic_box_{v}" for n, v in enumerate((
        "fake_idle_twitch_b", "arrive", "open", "weapon_rise", "weapon_dual_rise"
    ))},
}

# 6 stock wall guns placed 1.5 units off flat straight stone walls across the 3-story Castle & Bailey
WALL_GUNS = [
    ("RK5",     "pistol_burst",  "start_zone",    496, -480,  90),
    ("Kuda",    "smg_standard",  "keep_f2_zone", -496, -480,  90),
    ("M8A7",    "ar_marksman",   "keep_f3_zone",  196,   18,   0),
    ("KRM-262", "shotgun_pump",  "south_bailey", -496, -512, 270),
    ("Vesper",  "smg_fastfire",  "east_bailey",   768, -300,   0),
    ("KN-44",   "ar_standard",   "forge_zone",   -832, -736, 180),
]


def facing(x, y, to):
    return round(degrees(atan2(to[1] - y, to[0] - x))) % 360


def step(yaw):
    return round(cos(radians(yaw))), round(sin(radians(yaw)))


def zone_floor_mat(zkey):
    return {
        "start_zone":   HALL_FLOOR,
        "keep_f2_zone": WOOD,
        "keep_f3_zone": COBBLE,
        "south_bailey": DIRT,
        "east_bailey":  DIRT,
        "west_bailey":  DIRT,
        "forge_zone":   DIRT,
        "north_bailey": DIRT,
        "crypt_zone":   HALL_FLOOR,
        "wall_zone":    COBBLE,
        "village_zone": DIRT,
    }[zkey]


def castle_stone(z):
    """The castle's ground floor is darker, heavier stone than the floors above it."""
    return AGED_STONE if z < 253 else BLOCK_STONE


def _timber(name, poly, z1, z2):
    """A beam or a post, with the wood's grain running along it."""
    dx, dy = max(((b[0] - a[0], b[1] - a[1]) for a, b in zip(poly, poly[1:] + poly[:1])), key=lambda v: hypot(*v))
    if z2 - z1 > hypot(dx, dy):
        return _poly_prism(name, poly, z1, z2, BEAM, BEAM, BEAM, ghost=True)
    end = (*BEAM, round(degrees(atan2(dx, -dy)) % 360, 2))
    return _poly_prism(name, poly, z1, z2, end, BEAM_FLAT, end, ghost=True)


def _poly_prism(name, poly, z1, z2, top_paint, side_paint, bot_paint=HIDDEN, ghost=False):
    n = len(poly)
    if L.poly_area(poly) < 0:
        poly = list(reversed(poly))
    paints = [side_paint] * n + [bot_paint, top_paint]
    return M.prism(name, poly, "z", z1, z2, paints, ghost=ghost)


def _bastion_tower(world, name, cx, cy, z1, z2, r=92, body_mat=CURTAIN_STONE):
    ring = lambda k: [(round(x, 2), round(y, 2)) for x, y in C.ngon(cx, cy, k, 16)]
    world.append(_poly_prism(f"{name} body", ring(r), z1, z2, body_mat, body_mat, ghost=True))
    world.append(_loft(f"{name} foot", ring(r + 18), ring(r + 3), z1, z1 + 150, body_mat))
    world.append(_poly_prism(f"{name} crown", ring(r + 10), z2, z2 + 20, AGED_STONE, AGED_STONE, AGED_STONE, ghost=True))


def _upright(name, piece, paint, ghost=True):
    """A brush for an upright piece from tools/castle.py: a shape on a wall, pushed through it."""
    front, back = C.corners(piece)
    n = len(front)
    middle = tuple(sum(p[k] for p in front + back) / (2 * n) for k in range(3))
    faces = [tuple(front[:3]), tuple(back[:3])] + [(front[k], front[(k + 1) % n], back[k]) for k in range(n)]
    return _convex_brush(name, faces, middle, paint, ghost)


def _loft(name, low, high, z1, z2, paint):
    """A brush that leans in from one outline to another with the same number of corners."""
    a, b = [(*p, z1) for p in low], [(*p, z2) for p in high]
    n = len(a)
    middle = tuple(sum(p[k] for p in a + b) / (2 * n) for k in range(3))
    faces = [tuple(a[:3]), tuple(b[:3])] + [(a[k], a[(k + 1) % n], b[k]) for k in range(n)]
    return _convex_brush(name, faces, middle, paint)


def _cone(name, ring, z, tip, paint):
    base = [(*p, z) for p in ring]
    cx, cy = (sum(p[k] for p in ring) / len(ring) for k in (0, 1))
    faces = [tuple(base[:3])] + [(p, base[(k + 1) % len(base)], tip) for k, p in enumerate(base)]
    return _convex_brush(name, faces, (cx, cy, z + (tip[2] - z) * .2), paint)


def _convex_brush(name, faces, middle, paint, ghost=True):
    """paint is one texture, or a list with one for each side."""
    paints = paint if isinstance(paint, list) else [paint] * len(faces)
    return M.shape(name, [M.facing_out(*f, middle, p) for f, p in zip(faces, paints)], ghost=ghost)


def boards(paint, way):
    """A plank texture turned so the boards run that way, seen from above or below."""
    return (*paint[:2], round(degrees(atan2(way[0], -way[1])) % 360, 2)) if hypot(*way) > .1 else paint


def _halves(ring):
    """Something round with many sides is made in two halves."""
    half = len(ring) // 2
    return [ring] if len(ring) <= MOST_SIDES else [ring[:half + 1], ring[half:] + ring[:1]]


def _parts(name, part):
    """The blocks one thing from V.PARTS takes."""
    kind, stuff, *rest = part
    if kind == "skin":
        yield from _skin(name, part)
    elif kind == "prism" and len(rest[0]) > MOST_SIDES:
        for k, ring in enumerate(_halves(rest[0])):
            yield _part(f"{name} {k}", (kind, stuff, ring, *rest[1:]))
    elif kind == "loft" and len(rest[0]) > MOST_SIDES:
        for k, (low, high) in enumerate(zip(_halves(rest[0]), _halves(rest[1]))):
            yield _part(f"{name} {k}", (kind, stuff, low, high, *rest[2:]))
    else:
        yield _part(name, part)


def _part(name, part):
    """One thing from V.PARTS. Players walk through all of them."""
    kind, stuff, *rest = part
    if kind == "picture":
        a, b, c, d = rest[0]
        if stuff in V.PAINTINGS:  # the top of a picture is 0, so this way he isn't upside down
            return M.sheet(name, PICTURES[stuff], M.whole([[(*a, 255, 0, 1), (*d, 255, 0, 0)], [(*b, 255, 1, 1), (*c, 255, 1, 0)]]))
        return M.sheet(name, PICTURES[stuff], M.whole([[(*a, 255, 0, 0), (*d, 255, 0, 1)], [(*b, 255, 1, 0), (*c, 255, 1, 1)]]))
    paint = STUFF[stuff]
    if kind == "hill":  # a three-cornered piece of sloping ground
        top, z = [tuple(p) for p in rest[0]], rest[1]
        low = [(x, y, z) for x, y, _ in top]
        faces = [tuple(top), tuple(low)] + [(low[k], low[(k + 1) % 3], top[k]) for k in range(3)]
        return _convex_brush(name, faces, tuple(sum(p[k] for p in top + low) / 6 for k in range(3)), paint)
    if kind == "prism":
        poly, z1, z2, way = rest
        if stuff == "BEAM":
            return _timber(name, poly, z1, z2)
        flat = boards(paint, way) if not callable(paint) and stuff in ("PLANK", "FLOOR", "DOOR_WOOD") else paint
        return _poly_prism(name, poly, z1, z2, flat, paint, flat, ghost=True)
    if kind == "loft":
        low, high, z1, z2 = rest
        return _loft(name, low, high, z1, z2, [DARK_WOOD] + [paint] * (len(low) + 1) if stuff == "SHINGLE" else paint)
    if kind == "up":
        return _upright(name, ("up", *rest), paint)
    if kind == "rod":
        a, b, r = rest
        return M.pole(name, a, b, r, paint)
    x, y, r, z1, z2 = rest  # a log with a point on top
    ring = [(round(px, 2), round(py, 2)) for px, py in C.ngon(x, y, r, 6)]
    faces = [tuple((*q, z1) for q in ring[:3])]
    for k in range(6):
        a, b = ring[k], ring[(k + 1) % 6]
        faces += [((*a, z1), (*b, z1), (*b, z2)), ((*a, z2), (*b, z2), (x, y, z2 + r * 1.9))]
    return _convex_brush(name, faces, (x, y, (z1 + z2) / 2), paint)


def _skin(name, part, turn=7.5, most=9):
    """A smooth round wall, as curved sheets just in front of the flat blocks."""
    _, stuff, (x, y), r, spans, z1, z2 = part
    texture, size = TEXTURES[stuff]
    for a, b in spans:
        n = round((b - a) / turn)
        rows = []
        for k in range(n + 1):
            t = radians(a + (b - a) * k / n)
            along = r * t
            rows.append([(round(x + r * cos(t), 3), round(y + r * sin(t), 3), z, 255, along * M.COPY / size, -z * M.COPY / size, along, z) for z in (z1, z2)])
        for k in range(0, n, most):
            yield M.sheet(f"{name} {a:g} {k}", texture, rows[k:k + most + 1], smooth=True)


def _path(path):
    """A curved path of cobbles. The stones lie still while the edges curve, so the picture is laid flat from above."""
    texture, size = TEXTURES["PATH"]
    hilly = any(HL.lift(x, y, path.z) for x, y, *_ in G.centre(path, 20))
    for k, rows in enumerate(HL.over(rows) for rows in (G.sheets(path, 16, 24, fine=True) if hilly else G.sheets(path))):
        yield M.sheet(f"path {path.name} {k}", texture, [[(x, y, z, solid, x * M.COPY / size, y * M.COPY / size, x, y) for x, y, z, solid in row] for row in rows])


def _house_wall(name, w):
    """A piece of a house's wall: plaster inside, whatever the house is built of outside. The round tower has stone inside."""
    stuff, room, *inside = V.SKINS[w.name]
    inside = STUFF[inside[0]] if inside else TEXTURES["PLASTER_IN"]
    outside, ends = (STUFF[stuff],) * 2 if w.kind == "tower" else (STUFF[stuff], BEAM_FLAT)
    if w.kind == "tower" and w.z2 <= W.YARD:  # underground it's all the inside's stone. The sides of the tunnel's opening show too
        outside = ends = inside
    poly = w.poly if L.poly_area(w.poly) > 0 else w.poly[::-1]
    paints = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        long = hypot(b[0] - a[0], b[1] - a[1])
        x, y = (a[0] + b[0]) / 2 + (b[1] - a[1]) / long, (a[1] + b[1]) / 2 - (b[0] - a[0]) / long
        paints.append(inside if room and C.inside(x, y, room) else outside)
    return M.prism(name, poly, "z", w.z1, w.z2, paints + [ends, ends], ghost=False)


PIVOT = ("origin", 64)  # a little block of this inside a moving part is the point it turns on


def _hinge(name, x, y, z):
    return M.block(f"{name} hinge", (x - 4, y - 4, z - 4, x + 4, y + 4, z + 4), PIVOT)


def _swinging_doors(world, thing):
    """The drawbridge and the house doors. The game's own door script turns each part to its script_angles when it's bought."""
    def door(n, cost, parts, clip, triggers, seconds):
        name = f"door_{n}"
        for k, (blocks, angles) in enumerate(parts):
            thing("script_brushmodel", f"{name} leaf {k}", blocks, DYNAMICPATH=1, targetname=name, shadow_casting=1, spawnflags=1, script_angles=angles, script_transition_time=seconds)
        thing("script_brushmodel", f"{name} clip", [_poly_prism(f"{name} clip", *clip, CLIP, CLIP, CLIP)], script_noteworthy="clip", DYNAMICPATH=1, targetname=name, shadow_casting=1, spawnflags=1)
        for k, shape in enumerate(triggers):
            thing("trigger_use", f"{name} {k}", [_poly_prism(f"{name} trigger {k}", *shape, "trigger", "trigger", "trigger")], script_flag=f"{name}_open", target=name, targetname="zombie_door",
                  zombie_cost=cost, cursorhint="HINT_ACTIVATE")

    planks = [(h["n"], h["cost"], h["z"], h["leaves"], (h["poly"], h["z"], h["z"] + h["high"]), [(h["use"], h["z"], h["z"] + 116)]) for h in V.HOUSE_DOORS]
    planks += [(n, L.DOOR_BY_NUM[n].cost, h["z"], h["leaves"], h["clip"], h["use"]) for n, h in W.SWINGS.items()]
    for n, cost, z, both, clip, use in planks:
        leaves = []
        for k, (bits, hinge, angle) in enumerate(both):
            what = f"door_{n} leaf {k}"
            blocks = [_poly_prism(f"{what} {j}", poly, z1, z2, STUFF[stuff], STUFF[stuff], STUFF[stuff], ghost=True) for j, (stuff, poly, z1, z2) in enumerate(bits)]
            leaves.append((blocks + [_hinge(what, *hinge, z + 58)], f"0 {angle} 0"))
        door(n, cost, leaves, clip, use, .9)

    d = L.DOOR_BY_NUM[V.BRIDGE]
    leaf = [_timber(f"bridge {k}", poly, z1, z2).replace(" contents nonColliding;\n", "") if stuff == "BEAM" else _poly_prism(f"bridge {k}", poly, z1, z2, STUFF[stuff], STUFF[stuff], STUFF[stuff])
            for k, (stuff, poly, z1, z2) in enumerate(V.bridge_leaf())]
    span = lambda y1, y2: (L.rect_poly(d.x1, y1, d.x2, y2), 0, 144)
    door(d.n, d.cost, [(leaf + [_hinge("bridge", 0, V.OUT, 0)], "0 0 90")], (L.rect_poly(d.x1, V.BANK, d.x2, d.y2), 0, V.LEAF),
         [span(d.y2, d.y2 + REACH + 8), span(V.BANK - REACH - 8, V.BANK)], 2.2)
    links = [M.pole(f"chain {k}", a, b, r, IRON) for k, (a, b, r) in enumerate(V.chains())]
    thing("script_brushmodel", "drawbridge chains", links, targetname="drawbridge_chains", shadow_casting=1)  # our script shows these once it's down


def _wall_building_brushes(world, solid_polys, idx, b):
    """One house against the wall: a stone foot, plank or stone walls, oak framing, a door and shutters. Its roof is in tools/roofs.py.
    Inner houses are solid up to the roof. Players walk through the trim, so nobody snags on it."""
    g = L.building_geom(b)
    bl, br, poly = g["bl"], g["br"], g["poly"]
    (nx, ny), (tx, ty) = g["n"], g["t"]
    wood = b.wall_mat == "wood"
    wall_mat = HOUSE_WOODS[idx % len(HOUSE_WOODS)] if wood else DARK_STONE if b.wall_mat == "dark_stone" else HOUSE_STONE
    inner = b.side == "in"
    back, front, hw = (2 if inner else -4), b.depth, b.width / 2
    zb = b.base_z
    h = zb + b.h_wall
    tag = f"{b.side} {idx} {b.name}"
    ox, oy = (bl[0] + br[0]) / 2, (bl[1] + br[1]) / 2

    def at(d, w):
        """A spot d out from the castle wall and w along it."""
        return round(ox + nx * (d - back) + tx * w, 2), round(oy + ny * (d - back) + ty * w, 2)

    def box(what, d1, d2, w1, w2, z1, z2, paint):
        world.append(_poly_prism(f"{tag} {what}", [at(d1, w1), at(d2, w1), at(d2, w2), at(d1, w2)], z1, z2, paint, paint, paint, ghost=True))

    world.append(_poly_prism(f"{tag} plinth", poly, zb if inner else zb - 32, zb + 52, PLINTH, PLINTH, HIDDEN, ghost=not inner))
    world.append(_poly_prism(f"{tag} wall", poly, zb + 52, h, wall_mat, wall_mat, HIDDEN, ghost=not inner))
    if inner:
        solid_polys.append((f"{tag} body", poly, zb, h))

    # Oak framing
    box("plate", back, front + 4, -hw - 4, hw + 4, h - 10, h, BEAM_FLAT)
    if wood:
        box("sill", back, front + 4, -hw - 4, hw + 4, zb + 48, zb + 58, BEAM_FLAT)
        for side in (-1, 1):
            box(f"corner {side}", front - 8, front + 4, *sorted((side * (hw - 8), side * (hw + 4))), zb + 58, h - 10, BEAM)
            world.append(M.pole(f"{tag} brace {side}", (*at(12, side * (hw + 1)), zb + 62), (*at(front - 14, side * (hw + 1)), h - 14), 3.5, BEAM))

    # A door in the middle of the front, and shuttered windows beside it
    if b.h_wall >= 164:
        box("door", front - 1, front + 5, -22, 22, zb, zb + 86, DOOR_WOOD)
        for side in (-1, 1):
            box(f"jamb {side}", front - 1, front + 6, *sorted((side * 22, side * 29)), zb, zb + 86, BEAM)
            if wood:
                box(f"stud {side}", front - 1, front + 4, *sorted((side * 23, side * 29)), zb + 95, h - 10, BEAM)
        box("lintel", front - 1, front + 7, -33, 33, zb + 86, zb + 95, BEAM_FLAT)
    wz = min(h - 42, zb + 112)
    for side in (-1, 1) if b.width >= 210 else (1,):
        mid = round(side * hw * .6)
        box(f"window {side}", front - 1, front + 5, mid - 16, mid + 16, wz - 19, wz + 19, BEAM)
        for leaf, (w1, w2) in enumerate(((-12, -.75), (.75, 12))):
            box(f"shutter {side} {leaf}", front - 1, front + 6.5, mid + w1, mid + w2, wz - 15, wz + 15, DOOR_WOOD)


def build():
    HL.settle()
    world, things = [], []
    solid_polys = []

    def add_solid_box(name, box, paint):
        x1, y1, z1, x2, y2, z2 = box
        world.append(M.block(name, box, paint))
        if CLIP not in (paint if isinstance(paint, (list, tuple)) else (paint,)):
            solid_polys.append((name, L.rect_poly(x1, y1, x2, y2), z1, z2))

    def add_solid_poly(name, poly, z1, z2, top_paint, side_paint, bot_paint=HIDDEN):
        if L.poly_area(poly) < 0:
            poly = list(reversed(poly))
        for k, part in enumerate(_halves(poly)):
            world.append(_poly_prism(name if k == 0 else f"{name} half", part, z1, z2, top_paint, side_paint, bot_paint, ghost=False))
        solid_polys.append((name, poly, z1, z2))

    def add_ghost(name, box, paint):
        world.append(M.block(name, box, paint, ghost=True))

    def thing(kind, _name, blocks=(), **keys):
        things.append(M.entity(f"{kind} {_name}", {"classname": kind, **keys}, blocks))

    def piece(name, file, x, y, z, turn, **keys):
        thing("misc_prefab", name, angles=f"0 {turn % 360:g} 0", model=CORE.format(file), origin=f"{x:g} {y:g} {z:g}", **keys)

    # --- 1. Stacked 4-Level Castle Floors, Clipped Bailey Floors & Smooth Stairs -----------
    for idx, fs in enumerate(L.FLOOR_SLABS):
        if fs.is_stair or fs.name == "Drawbridge":  # the bridge is a door that comes down
            continue
        mat = zone_floor_mat(fs.zone)
        side_mat = DARK_STONE if fs.zone == "crypt_zone" else (BLOCK_STONE if fs.zone in ("keep_f2_zone", "keep_f3_zone") else CURTAIN_STONE)
        bot_mat = BLOCK_STONE if fs.z_bot > 0 else HIDDEN
        if fs.zone == "keep_f2_zone":  # planks from underneath too, and along the balcony's edge
            side_mat, bot_mat = WOOD, WOOD
            if L.boards_across(fs):
                mat = bot_mat = boards(WOOD, (1, 0))
        elif fs.name.startswith("Belfry"):  # the gallery's ceiling
            bot_mat = WOOD
        elif fs.name.startswith("Bell Gallery"):  # boards along each of its eight sides
            turn = radians(45 * int(fs.name.split()[-1]))
            mat = bot_mat = boards(WOOD, (-sin(turn), cos(turn)))
            side_mat = WOOD
        elif fs.name == "Bell Room":
            mat = bot_mat = boards(WOOD, (1, 0))
            side_mat = WOOD
        elif fs.name.startswith("Bell Room arch") or fs.name == "Charnel Tower landing":
            mat = FLAGSTONE
        elif fs.name in ("Main Gate passage", "Gate Stair landing"):
            mat = TEXTURES["ROUND_COBBLE"]
        elif fs.z_bot == W.TUNNEL_TOP:  # the Bone Tunnel's ceiling
            bot_mat = DARK_STONE
        add_solid_poly(f"floor {fs.zone} {idx}", fs.poly, fs.z_bot, fs.z, mat, side_mat, bot_mat)

    for st in L.STAIRS:
        sub_n = st.steps * 2
        z_bot = min(st.z_from, st.z_to)
        for k in range(sub_n):
            z_top = round(st.z_from + (st.z_to - st.z_from) * ((k + 1) / (sub_n + 1)))
            if st.dir == "N":
                d = (st.y2 - st.y1) / sub_n
                box = (st.x1, st.y1 + k * d, z_bot, st.x2, st.y1 + (k + 1) * d, z_top)
            elif st.dir == "S":
                d = (st.y2 - st.y1) / sub_n
                box = (st.x1, st.y2 - (k + 1) * d, z_bot, st.x2, st.y2 - k * d, z_top)
            elif st.dir == "E":
                d = (st.x2 - st.x1) / sub_n
                box = (st.x1 + k * d, st.y1, z_bot, st.x1 + (k + 1) * d, st.y2, z_top)
            else:
                d = (st.x2 - st.x1) / sub_n
                box = (st.x2 - (k + 1) * d, st.y1, z_bot, st.x2 - k * d, st.y2, z_top)
            if st.z_bot_mode == "open":  # timber treads, with the space under them closed off
                x1, y1, _, x2, y2, _ = box
                add_solid_box(f"stair {st.name} {k}", (x1, y1, z_top - 5, x2, y2, z_top), (BEAM_FLAT, WOOD, WOOD))
                if z_top - 5 > z_bot:
                    world.append(M.block(f"stair {st.name} under {k}", (x1, y1, z_bot, x2, y2, z_top - 5), CLIP))
                continue
            add_solid_box(f"stair {st.name} {k}", box, (FLAGSTONE, DARK_STONE if st.zone == "crypt_zone" else AGED_STONE, BLOCK_STONE if z_bot > 0 else HIDDEN))

    for st in L.WINDERS:  # the curved ones
        side = DARK_STONE if st.zone == "crypt_zone" else AGED_STONE
        for k, (poly, z) in enumerate(st.treads()):
            add_solid_poly(f"stair {st.name} {k}", poly, st.z_bot, z, FLAGSTONE, side, HIDDEN)
    texture, size = TEXTURES["GRASS_PATCH"]
    for n, rows in enumerate(L.YD.grass(L.floor_at, 18)):
        rows = HL.over([list(line) for line in zip(*rows)])  # stacked to the east. The other way up, the game never showed them
        if any(spot[3] for row in rows for spot in row):
            world.append(M.sheet(f"grass {n}", texture, [[(x, y, z, solid, x * M.COPY / size, y * M.COPY / size, x, y) for x, y, z, solid in row] for row in rows]))
    for path in G.PATHS:
        world.extend(_path(path))
    texture, size = TEXTURES["DIRT"]  # the rises and hollows, which you walk on
    dirt = lambda rows: [[(x, y, z, 255, x * M.COPY / size, -y * M.COPY / size, x, y) for x, y, z in row] for row in rows]
    for k, (_, rows) in enumerate(HL.sheets()):
        world.append(M.sheet(f"rolling ground {k}", texture, dirt(rows), contents="", smooth=True))
    for k, (name, *drift) in enumerate(ATM.DRIFTS):
        world.append(M.sheet(name, texture, dirt(HL.drift(*drift, 40 + k)), contents="", smooth=True))
    for name, poly, z1, z2, _ in ATM.SWELLS:  # under loose boards
        world.append(_poly_prism(name, poly, z1, z2, CLIP, CLIP, CLIP))
    for name, rows in V.EARTH:
        world.append(M.sheet(name, texture, dirt(rows), smooth=True))
    for name, picture, rows in HL.laid():
        world.append(M.sheet(name, LAID[picture], M.whole([[(x, y, z, 255, u, v) for x, y, z, u, v in row] for row in rows]), smooth=picture in ("ivy", "washing")))
    for name, tex, x, y, z, w, h, yaw in ATM.DECALS:
        world.append(M.sheet(name, tex, M.whole([[(*p[:3], 255, *p[3:]) for p in row] for row in HL.flat_stain(x, y, z, w, h, yaw)])))
    for name, tex, x, y, z, w, h, yaw in ATM.WALL_DECALS:
        a = radians(yaw)
        nx, ny = cos(a), sin(a)
        tx, ty = -ny * w / 2, nx * w / 2
        ox, oy = x + nx * 0.65, y + ny * 0.65
        p00 = (round(ox - tx, 2), round(oy - ty, 2), round(z - h / 2, 2))
        p10 = (round(ox + tx, 2), round(oy + ty, 2), round(z - h / 2, 2))
        p01 = (round(ox - tx, 2), round(oy - ty, 2), round(z + h / 2, 2))
        p11 = (round(ox + tx, 2), round(oy + ty, 2), round(z + h / 2, 2))
        world.append(M.sheet(name, tex, M.whole([[(*p00, 255, 0, 1), (*p01, 255, 0, 0)], [(*p10, 255, 1, 1), (*p11, 255, 1, 0)]])))

    # --- 2. Concentric Curtain Walls, 4-Level Castle Keep Walls, Parapets & Clips ----------
    for idx, w in enumerate(L.WALLS):
        if w.kind == "unseen":
            world.append(_poly_prism(f"wall {w.name} {idx}", w.poly, w.z1, w.z2, CLIP, CLIP, CLIP))
            continue
        if w.kind in ("house", "tower"):
            world.append(_house_wall(f"wall {w.name} {idx}", w))
            solid_polys.append((w.name, w.poly, w.z1, w.z2))
            continue
        if w.kind == "deck":
            add_solid_poly(f"wall {w.name} {idx}", w.poly, w.z1, w.z2, WOOD, WOOD, WOOD)
            continue
        if w.kind == "crypt" or "Crypt" in w.name:
            paint = DARK_STONE
        elif w.kind in ("curtain", "parapet"):
            paint = CURTAIN_STONE
        elif w.kind == "rail":
            paint = AGED_STONE
        elif w.kind == "gate":
            paint = BLOCK_STONE
        else:
            paint = castle_stone(w.z1)
        add_solid_poly(f"wall {w.name} {idx}", w.poly, w.z1, w.z2, paint, paint, HIDDEN if w.z1 <= -32 or w.z1 == W.YARD else paint)  # the underside shows, unless it's on the ground
        if w.kind == "parapet":
            world.append(_poly_prism(f"parapet clip {w.name} {idx}", w.poly, w.z2, CLIP_TOP, CLIP, CLIP, CLIP, ghost=False))

    # Clip in the windows, above the balcony railing, along the rooftop edges, and above the open Atrium balustrades
    for idx, (tag, poly, z1, z2) in enumerate(L.CLIPS):
        world.append(_poly_prism(f"clip {tag} {idx}", poly, z1, z2, CLIP, CLIP, CLIP, ghost=False))
    for tag, box in (
        ("f2 atrium clip S", (L.ATRIUM_X1 - 16, L.ATRIUM_Y1 - 16, C.RAIL_TOP, L.ATRIUM_X2 + 16, L.ATRIUM_Y1, 432)),
        ("f2 atrium clip N", (L.ATRIUM_X1 - 16, L.ATRIUM_Y2, C.RAIL_TOP, L.ATRIUM_X2 + 16, L.ATRIUM_Y2 + 16, 432)),
        ("f2 atrium clip W", (L.ATRIUM_X1 - 16, L.ATRIUM_Y1, C.RAIL_TOP, L.ATRIUM_X1, L.ATRIUM_Y2, 432)),
        ("f2 atrium clip E", (L.ATRIUM_X2, L.ATRIUM_Y1, C.RAIL_TOP, L.ATRIUM_X2 + 16, L.ATRIUM_Y2, 432)),
    ):
        world.append(M.block(tag, box, CLIP))

    # --- 3. All 19 Door Archways & 4 Cardinal Wall Walk Gatehouse Roofs --------------------
    for d in L.DOORS:
        clear_top, z_top = L.door_arch(d)
        arch_mat = DARK_STONE if d.n == 13 else BLOCK_STONE if d.n == 12 else castle_stone(d.z)
        if z_top > clear_top:
            add_solid_box(f"arch {d.n}", (d.x1, d.y1, clear_top, d.x2, d.y2, z_top), (arch_mat, arch_mat, arch_mat))
        if d.z == 208:
            across = (d.x2 - d.x1) > (d.y2 - d.y1)
            if across:
                add_ghost(f"gate {d.n} pier W", (d.x1 - 36, d.y1, L.WALK_TOP, d.x1, d.y2, z_top), BLOCK_STONE)
                add_ghost(f"gate {d.n} pier E", (d.x2, d.y1, L.WALK_TOP, d.x2 + 36, d.y2, z_top), BLOCK_STONE)
            else:
                add_ghost(f"gate {d.n} pier S", (d.x1, d.y1 - 36, L.WALK_TOP, d.x2, d.y1, z_top), BLOCK_STONE)
                add_ghost(f"gate {d.n} pier N", (d.x1, d.y2, L.WALK_TOP, d.x2, d.y2 + 36, z_top), BLOCK_STONE)

    for idx, stone in enumerate(L.ARCHES):
        what = stone[0]
        low = min(p[2] for side in C.corners(stone) for p in side)
        paint = castle_stone(low)
        if what == "ring":  # the ring of stones round an arch stands out from its wall
            paint = BLOCK_STONE if paint == AGED_STONE else AGED_STONE
        world.append(_upright(f"arch {what} {idx}", stone, paint, ghost=what != "fill"))

    # --- 4. 8 Outer Bastions, Castle Tower Tops, Roofs & Trim, and 28 Inner/Outer Wall Buildings -----
    for k in (1, 4, 7, 10, 13, 16, 19, 22):
        tx, ty = L.OVAL_OUT[k]
        z_top = L.RF.bastion_top(ty)
        _bastion_tower(world, f"oval tower {k}", tx, ty, V.BED if k in (13, 16, 19, 22) else -32, z_top, r=96)

    for name, poly, z1, z2 in C.tower_tops():
        add_solid_poly(f"{name} top", poly, z1, z2, AGED_STONE, AGED_STONE, DARK_WOOD)
    for idx, (name, poly, z, tip) in enumerate(C.roofs()):
        world.append(_cone(f"{name} roof {idx}", poly, z, tip, BLOCK_STONE))
    trim = {"pinnacle": BLOCK_STONE}
    for idx, (x, y, ground) in enumerate(L.ARCADE[2]):  # a round pier between the balcony's arches, up past the railing
        world.append(_poly_prism(f"balcony pier {idx}", [(round(a, 2), round(b, 2)) for a, b in C.ngon(x, y, 17, 8)], ground, C.PIER_TOP, AGED_STONE, AGED_STONE, AGED_STONE, ghost=True))
    for idx, (kind, poly, z1, z2) in enumerate(C.details()):
        world.append(_timber(f"{kind} {idx}", poly, z1, z2) if kind == "beam" else
                     _poly_prism(f"{kind} {idx}", poly, z1, z2, trim[kind], trim[kind], trim[kind], ghost=True))

    # Timber framing under the plank floors
    for idx, (kind, poly, z1, z2) in enumerate(L.TIMBERS):
        world.append(_timber(f"{kind} {idx}", poly, z1, z2))

    # Worn stone: sloping wall feet, chipped battlements, cap stones and rubble. Only small cap stones and rubble get moss
    for idx, (what, low, high, z1, z2) in enumerate(L.WORN_STONE):
        if what == "footing":  # the same stone as the wall: in moss, these looked like stray blocks
            paint = AGED_STONE
        else:
            paint = MOSS_STONE if what != "merlon" and idx % 3 == 0 else AGED_STONE if idx % 2 else BLOCK_STONE
        world.append(_loft(f"worn {what} {idx}", low, high, z1, z2, paint))

    for idx, b in enumerate(L.ALL_WALL_BUILDINGS):
        _wall_building_brushes(world, solid_polys, idx, b)

    # The main gate, the village and the walk-in houses
    for idx, part in enumerate(V.PARTS):
        world += _parts(f"village {idx}", part)
    for idx, sign in enumerate(V.SIGNS):
        left, top, right, bottom = V.sign_picture(sign)
        a, b, c, d = sign["at"]
        world.append(M.sheet(f"sign {idx}", SIGN_PAINT.get(sign["back"], "zvonov_signs_cut"), M.whole([[(*a, 255, left, bottom), (*d, 255, left, top)], [(*b, 255, right, bottom), (*c, 255, right, top)]])))
    for name, poly, z1, z2, stuff in V.DECKS:
        if stuff == "CLIP":  # only there for the zombies' path finding, and so nobody falls in the ditch
            world.append(_poly_prism(name, poly, z1, z2, CLIP, CLIP, CLIP))
            continue
        add_solid_poly(name, poly, z1, z2, boards(STUFF[stuff], (1, 0)), STUFF[stuff], STUFF[stuff])
    for k in V.DITCH_WALLS:  # the wall goes on down into the ditch
        poly = [L.OVAL_MID_OUT[k], L.OVAL_OUT[k], L.OVAL_OUT[k + 1], L.OVAL_MID_OUT[k + 1]]
        world.append(_poly_prism(f"ditch wall {k}", poly, V.BED - 16, -32, CURTAIN_STONE, CURTAIN_STONE, ghost=True))

    # --- 5. Columns, the altar & props --------------------------------------------------------
    for b in L.STRUCTURES:
        paint = {
            "altar": BLOCK_STONE,
            "crypt_pillar": DARK_STONE,
            "pillar": AGED_STONE,
            "post": BEAM,
        }.get(b.kind, CURTAIN_STONE)
        if b.kind in ("pillar", "crypt_pillar"):
            add_solid_poly(b.name, L.pillar_poly(b), b.z1, b.z2, paint, paint)
            cx, cy, r = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2, (b.x2 - b.x1) / 2
            ring = lambda k: [(round(x, 2), round(y, 2)) for x, y in C.ngon(cx, cy, r * k, 8)]
            world.append(_loft(f"{b.name} base", ring(1.34), ring(1.1), b.z1, b.z1 + 20, BLOCK_STONE))
            top = b.z1 + 104 if b.kind == "crypt_pillar" else b.z2  # the ribs of the Crypt's vault start from here
            world.append(_loft(f"{b.name} head", ring(1.1), ring(1.38), top - 24, top, BLOCK_STONE))
            continue
        if b.kind == "clutter":  # only what you bump into. What you see is in L.PROPS
            world.append(M.block(b.name, (b.x1, b.y1, b.z1, b.x2, b.y2, b.z2), CLIP))
            continue
        add_solid_box(b.name, (b.x1, b.y1, b.z1, b.x2, b.y2, b.z2), (paint, paint, HIDDEN))

    for k, p in enumerate(L.PROPS):
        things.append(M.model(f"prop {k}", p.model, (p.x, p.y, p.z), p.turn, p.scale))
    for k, (kind, x, y, z, turn, size) in enumerate(V.MODELS + V.TREES):
        things.append(M.model(f"village prop {k}", kind, (x, y, z), turn, size))

    # --- 6. Every gate between areas (zombie_debris you buy + 2 power electric_door Crypt gates), then the doors that swing ----
    _swinging_doors(world, thing)
    for w in V.WINDOWS:  # boarded windows that zombies tear open and climb through
        piece(w["id"], "barricade_reciever_wood", *w["at"], w["z"], w["yaw"], script_string=w["id"])
    for d in L.DOORS:
        if d.n == V.BRIDGE or d.n in W.SWINGS:
            continue
        name = f"door_{d.n}"
        across = (d.x2 - d.x1) > (d.y2 - d.y1)
        span = (d.x2 - d.x1) if across else (d.y2 - d.y1)
        mid = ((d.y1 + d.y2) / 2) if across else ((d.x1 + d.x2) / 2)
        base_z = d.z
        door_h = L.door_arch(d)[0] - d.z

        def put_bar(a0, a1, z0, z1, half):
            if across:
                return (d.x1 + a0, mid - half, base_z + z0, d.x1 + a1, mid + half, base_z + z1)
            return (mid - half, d.y1 + a0, base_z + z0, mid + half, d.y1 + a1, base_z + z1)

        bars, rim = C.gate(door_h, close=d.cost == 0, wide=span)
        half = span / 2
        vis = [M.block(f"{name} {what} {k}", put_bar(half + a0, half + a1, z0, z1, 3 if what == "bar" else 5), IRON)
               for k, (what, a0, a1, z0, z1) in enumerate(bars)]
        frame = ((d.x1 + d.x2) / 2, mid, 1, 0) if across else (mid, (d.y1 + d.y2) / 2, 0, 1)
        for k, shape in enumerate(rim):
            vis.append(_upright(f"{name} rim {k}", ("rim", frame, [(p, base_z + q) for p, q in shape], -5, 5), IRON, ghost=False))
        if d.cost > 0:
            solid_keys = {"DYNAMICPATH": 1, "targetname": name, "shadow_casting": 1, "spawnflags": 1}
            trig_keys = {
                "script_flag": f"{name}_open",
                "target": name,
                "targetname": "zombie_debris",
                "zombie_cost": d.cost,
                "cursorhint": "HINT_ACTIVATE",
            }
        else:  # down into the stone under the doorway. Going up, it came out through the floor above
            solid_keys = {"DYNAMICPATH": 1, "targetname": name, "shadow_casting": 1, "spawnflags": 1, "script_vector": f"0 0 {-door_h - 8}"}
            trig_keys = {
                "script_flag": f"{name}_open",
                "script_noteworthy": "electric_door",
                "target": name,
                "targetname": "zombie_door",
                "zombie_cost": 0,
                "cursorhint": "HINT_ACTIVATE",
            }

        thing("script_brushmodel", f"{name} visual", vis, **solid_keys)
        clip_box = (d.x1, d.y1, base_z, d.x2, d.y2, base_z + door_h)
        thing("script_brushmodel", f"{name} clip", [M.block(f"{name} clip", clip_box, CLIP)], script_noteworthy="clip", **solid_keys)

        if across:
            trig_box = (d.x1, d.y1 - REACH, base_z, d.x2, d.y2 + REACH, base_z + 144)
        else:
            trig_box = (d.x1 - REACH, d.y1, base_z, d.x2 + REACH, d.y2, base_z + 144)
        thing("trigger_use", name, [M.block(f"{name} trigger", trig_box, "trigger")], **trig_keys)

    # --- 7. Stacked 4-Level & Exterior info_volumes, 44 Zombie Risers & Co-op Respawns -----
    red = {"_color": "1 0 0"}
    windows = {w["id"]: w for w in V.WINDOWS}
    for z in L.ZONES:
        vol_blocks = [
            _poly_prism(f"{z.key} vol {idx}", poly, z1, z2, "volume", "volume", "volume", ghost=False)
            for idx, (poly, z1, z2) in enumerate(L.ZONE_VOLUMES[z.key])
        ]
        thing(
            "info_volume",
            z.key,
            vol_blocks,
            script_noteworthy="player_volume",
            target=f"{z.key}_spawners",
            targetname=z.key,
        )
        hx, hy = L.home_of(z.key)
        for s in L.SPAWNS[z.key]:
            thing(
                "script_struct",
                s.name,
                angles=f"0 {facing(s.x, s.y, windows[s.note]['at'] if s.kind == 'window' else (hx, hy))} 0",
                origin=f"{s.x} {s.y} {s.z}",
                script_noteworthy="riser_location",
                script_string=s.note if s.kind == "window" else "find_flesh",
                targetname=f"{z.key}_spawners",
                **red,
            )
        thing(
            "script_struct",
            f"{z.key} respawn",
            angles="0 90 0",
            origin=f"{hx} {hy} {z.z + 28}",
            radius=2000,
            script_int=2000,
            script_noteworthy=z.key,
            target=f"{z.key}_respawn",
            targetname="player_respawn_point",
            **red,
        )
        for k, (ox, oy) in enumerate(((-48, -48), (48, -48), (-48, 48), (48, 48))):
            thing(
                "script_struct",
                f"{z.key} respawn {k}",
                angles="0 90 0",
                origin=f"{hx + ox} {hy + oy} {z.z + 28}",
                radius=32,
                targetname=f"{z.key}_respawn",
                **red,
            )

    # --- 8. 7 Perks, Pack-a-Punch, 5 Mystery Box Spots, Power Switch & 6 Wall Guns ---------
    for it in L.ITEMS:
        if it.kind in ("perk", "pap"):
            file, turn, up = MACHINES[it.name]
            piece(it.name, file, it.x, it.y, it.z + up, it.yaw + turn, script_string="zclassic_perks_start_room")
        elif it.kind == "box":
            chest = f"start_chest_{it.zone}"
            at = V.At(it.x, it.y, (cos(radians(it.yaw)), sin(radians(it.yaw))), it.z, chest)
            ped = at.quad(-18, 18, -48, 48)
            add_solid_poly(f"{chest} pedestal", ped, it.z, it.z + 14, DARK_WOOD, DARK_WOOD)
            world.append(_poly_prism(f"{chest} clip", ped, it.z + 14, it.z + 144, CLIP, CLIP, CLIP))
            place = {"angles": f"0 {(it.yaw + 270) % 360:g} 0", "origin": f"{it.x} {it.y} {it.z + 14}"}
            thing("script_struct", chest, script_noteworthy=chest, targetname="treasure_chest_use", zombie_cost=950, **place)
            thing("zbarrier_zmcore_MagicBox", chest, script_noteworthy=f"{chest}_zbarrier", **place, **MAGIC_BOX)

    for it in L.ITEMS:
        if it.kind == "power":
            piece("power_switch", "power_switch", it.x, it.y, it.z, it.yaw)

    for gname, gpiece, gzone, gx, gy, gyaw in WALL_GUNS:
        gz = L.ZONE_BY_KEY[gzone].z
        dx, dy = step(gyaw)
        piece(f"wallgun {gname}", f"spawnable_weapon_{gpiece}", gx + 1.5 * dx, gy + 1.5 * dy, gz, gyaw + 270)

    # --- 9. Torches, their light, and the light probes (tools/light.py) ------------------------
    things += light.things()

    first = M.entity("world", {"classname": "worldspawn", "fsi": "zvonov_fog", "gravity": 800, "lutmaterial": "luts_t7_default"}, world)
    return M.document([first, *things]), solid_polys


# --- Automated Checks (3D SAT Polygon Overlap + Door Raycast + Zone Script) ----------------

UNSEEN = {CLIP, HIDDEN, "clip_slick", "trigger", "volume", "origin", "fog"}


def polys_overlap(a, b, eps=-0.25):
    for poly in (a, b):
        n = len(poly)
        for i in range(n):
            p1, p2 = poly[i], poly[(i + 1) % n]
            nx, ny = p1[1] - p2[1], p2[0] - p1[0]
            length = hypot(nx, ny)
            if length < 1e-9:
                continue
            nx /= length
            ny /= length
            pa = [p[0] * nx + p[1] * ny for p in a]
            pb = [p[0] * nx + p[1] * ny for p in b]
            if max(pa) <= min(pb) - eps or max(pb) <= min(pa) - eps:
                return False
    return True


def sees(eye, spot, plane_sets):
    way = (spot[0] - eye[0], spot[1] - eye[1], spot[2] - eye[2])
    for planes in plane_sets:
        if M.goes_through(planes, eye, way, 0.0, 1.0):
            return False
    return True


def check_buttons(entities, keys):
    solid, middles, problems = [], {}, []
    for e, k in zip(entities, keys):
        if k["classname"] in ("worldspawn", "script_brushmodel"):
            for planes, textures in M.sides_of(e):
                if set(textures) - UNSEEN:
                    solid.append(planes)
        elif k["classname"] == "trigger_use":
            b = M.bounds(M.blocks_of(e)[0][0])
            middles.setdefault(k.get("target") or k["targetname"], []).append(tuple((b[n] + b[n + 3]) / 2 for n in range(3)))

    close = {m: [planes for planes in solid if all(M.dot(out, m) - far < 120 * M.dot(out, out) ** .5 for out, far in planes)] for ms in middles.values() for m in ms}  # only these can be in the way

    def clear(x, y, z_floor, middle):
        return all(hypot(x - middle[0], y - middle[1], z_floor + up - middle[2]) < 120 and sees((x, y, z_floor + up), middle, close[middle]) for up in (40, 60))

    for d in L.DOORS:
        across = d.x2 - d.x1 > d.y2 - d.y1
        for side, sname in ((-1, "south" if across else "west"), (1, "north" if across else "east")):
            # Stair-foot & Crypt-cellar-top doors: skip the side that immediately rises/descends steps
            if d.n in (5, 6, 7, 8, 13) and side == 1:
                continue
            edge = (d.y1, d.y2)[side > 0] if across else (d.x1, d.x2)[side > 0]
            if d.n == V.BRIDGE and side < 0:  # bought from the far bank
                edge = V.BANK
            along = ((d.x1 + d.x2) if across else (d.y1 + d.y2)) / 2
            ok = False
            for m in middles.get(f"door_{d.n}", []):
                spots = [(along + off, edge + side * back) for off in (-24, 0, 24) for back in (20, 34)]
                if all(clear(*(s if across else s[::-1]), d.z, m) for s in spots):
                    ok = True
                    break
            if not ok:
                problems.append(f"Door {d.n} trigger center is blocked from its {sname} side")
    for h in V.HOUSE_DOORS:
        m = middles[f"door_{h['n']}"][0]
        if not clear(*h["outside"], h["z"], m):
            problems.append(f"Door {h['n']} ({h['name']}) can't be seen from in front of it")
    return problems


HUNG = {"zvonov_drape": (23, -88, -1), "zvonov_breach": (44, 2, 76)}  # half as wide, from, to


def hung_wrong():
    """Drapes, boards, ivy, and wall stains that hang in the air, stick into other stone, or cover a torch."""
    stone = [(w.poly, w.z1, w.z2, L.poly_bbox(w.poly)) for w in L.WALLS if w.kind != "unseen"]
    stone += [(L.rect_poly(d.x1, d.y1, d.x2, d.y2), d.z, L.door_arch(d)[1], (d.x1, d.y1, d.x2, d.y2)) for d in L.DOORS]
    hung = [(m[0], *m[1:5], *(v * m[5] for v in HUNG[m[0]])) for m in V.MODELS if m[0] in HUNG]
    hung += [(name, x, y, z, yaw, w / 2, -h / 2, h / 2) for name, _, x, y, z, w, h, yaw in ATM.WALL_DECALS] + [(name, x, y, z, yaw, w / 2, -h / 2, h / 2) for name, x, y, z, w, h, yaw in ATM.SPLASHED]
    wrong = []
    for name, x, y, z, yaw, half, low, high in hung:
        nx, ny = cos(radians(yaw)), sin(radians(yaw))
        near = [p for p in stone if p[1] <= z + high and p[2] >= z + low and p[3][0] - 90 < x < p[3][2] + 90 and p[3][1] - 90 < y < p[3][3] + 90]
        solid = lambda d, w, up: any(z1 <= up <= z2 and L.point_in_poly(x + nx * d - ny * w, y + ny * d + nx * w, poly) for poly, z1, z2, _ in near)
        spots = [(half * a, z + low + (high - low) * b) for a in (-.95, -.5, 0, .5, .95) for b in (.05, .35, .65, .95)]
        where = f"{name} at ({x:g}, {y:g})"
        if not all(solid(-1.5, *s) for s in spots):
            wrong.append(f"{where} isn't flat against a wall")
        if any(solid(d, *s) for d in (1, 5, 10) for s in spots):
            wrong.append(f"{where} sticks into other stone")
        if name in HUNG and any(abs((tx - x) * nx + (ty - y) * ny) < 16 and abs((ty - y) * nx - (tx - x) * ny) < half + 6 and z + low < tz < z + high for _, tx, ty, tz, _ in light.TORCHES):
            wrong.append(f"{where} covers a torch")
    for name, x, y, z, yaw, size, kind, flip, out in ATM.IVY:  # every patch of leaves needs bare wall behind it
        nx, ny = cos(radians(yaw)), sin(radians(yaw))
        near = [p for p in stone if p[1] <= z + 170 and p[2] >= z and p[3][0] - 90 < x < p[3][2] + 90 and p[3][1] - 90 < y < p[3][3] + 90]
        solid = lambda d, w, up: any(z1 <= up <= z2 and L.point_in_poly(x + nx * d - ny * w, y + ny * d + nx * w, poly) for poly, z1, z2, _ in near)
        bad = 0
        for r, row in enumerate(ATM.IVY_LEAVES[kind]):
            for c, leaf in enumerate(row):
                w, up = ((12.5 - c if flip else c + .5) / 13 - .5) * 130 * size, z + (16.5 - r) / 17 * 170 * size
                bad += leaf == "#" and (not solid(-1.5, w, up) or solid(out + 1.5, w, up) or solid(out + 5, w, up))
        if bad > 3:
            wrong.append(f"{name} at ({x:g}, {y:g}) has {bad} patches of leaves with no bare wall behind them")
        if any(abs((tx - x) * nx + (ty - y) * ny) < 16 and abs((ty - y) * nx - (tx - x) * ny) < 50 * size and z < tz < z + 150 * size for _, tx, ty, tz, _ in light.TORCHES):
            wrong.append(f"{name} at ({x:g}, {y:g}) covers a torch")
    return wrong


GROUNDED = ("debris", "scatter", "burnpile", "barricade", "fallen", "fallen2", "scarecrow", "washtub", "dyetubred", "dyetubgreen", "fence", "scaffold")


def feet():
    """Where the bottom of each of our own models touches the ground, out of the shapes in tools/props."""
    found = {}
    for path in sorted((L.ROOT / "tools" / "props").glob("props*.json")):
        for name, parts in json.loads(path.read_text()).items():
            spots = {(round(x / 1000) * 4, round(y / 1000) * 4) for o in parts.values() for x, y, z in zip(*[iter(array("h", base64.b64decode(o["at"])))] * 3) if z < 500}
            found[name] = sorted(spots)
    return found


def lying_wrong():
    """Stains, puddles, and heaps with no floor under them: over steps, a ditch, or a hole. They'd hang in the air."""
    floors = [(fs.poly, fs.z, L.poly_bbox(fs.poly)) for fs in L.FLOOR_SLABS if not fs.is_stair] + [(poly, z2, L.poly_bbox(poly)) for _, poly, _, z2, _ in V.DECKS]
    walls = [(w.poly, w.z1, w.z2, L.poly_bbox(w.poly)) for w in L.WALLS]
    on = lambda x, y, z: any(abs(fz - z) < 1.6 and b[0] <= x <= b[2] and b[1] <= y <= b[3] and L.point_in_poly(x, y, p) for p, fz, b in floors) or \
        any(z1 <= z + 1 < z2 and b[0] <= x <= b[2] and b[1] <= y <= b[3] and L.point_in_poly(x, y, p) for p, z1, z2, b in walls)
    wrong, soles = [], feet()
    for name, x, y, z, w, h, yaw in ATM.LAIN + [(n, x, y, z, w * .8, h * .8, yaw) for n, _, x, y, z, w, h, yaw in ATM.DECALS]:
        c, s = cos(radians(yaw)), sin(radians(yaw))
        spots = [(x + c * a * w / 2 - s * b * h / 2, y + s * a * w / 2 + c * b * h / 2) for a in (-.9, -.45, 0, .45, .9) for b in (-.9, -.45, 0, .45, .9) if abs(a) + abs(b) < 1.5]
        off = sum(not on(*p, z) for p in spots)
        if off:
            wrong.append(f"{name} at ({x:g}, {y:g}, {z:g}): {off} of {len(spots)} spots have no floor under them")
    for name, x, y, z, turn, size in V.MODELS:
        if name[7:] in GROUNDED and name.startswith("zvonov_"):
            z = next((g for g in (0, 32, 64) if 0 <= z - g < HL.HIGH + 1 and abs(z - g - HL.lift(x, y, g)) < .5), z)
            t = radians(turn[1] if isinstance(turn, tuple) else turn)
            off = sum(not on(x + (cos(t) * a - sin(t) * b) * size, y + (sin(t) * a + cos(t) * b) * size, z) for a, b in soles[name[7:]])
            if off > len(soles[name[7:]]) * .06:
                wrong.append(f"{name} at ({x:g}, {y:g}, {z:g}): {off} of {len(soles[name[7:]])} spots under it have no floor")
    return wrong


def check(text, solid_polys):
    problems = hung_wrong() + lying_wrong()
    _, entities = M.split(text)
    keys = [M.keys_of(e) for e in entities]
    brush_count, blocks = 0, []

    for e, k in zip(entities, keys):
        for planes, _ in M.sides_of(e):
            if any(M.dot(out, out) < 1e-9 for out, _ in planes):
                problems.append(f"Brush in {k['classname']} has a side with no area")
        for (corners, textures), (planes, _) in zip(M.blocks_of(e), M.sides_of(e)):
            brush_count += 1
            if not corners:
                problems.append(f"Empty brush in {k['classname']}")
                continue
            box = M.bounds(corners)
            blocks.append((box, planes, bool(set(textures) - UNSEEN), k["classname"]))
            if len(corners) > 2 * MOST_SIDES:
                problems.append(f"Too many corners on a brush in {k['classname']}: {len(corners)} at {box}")
            if min(box[n + 3] - box[n] for n in range(3)) < 0.5:
                problems.append(f"Zero-thickness brush in {k['classname']}: {box}")
            if any(M.dist(p, q) < 0.1 for p, q in combinations(corners, 2)):
                problems.append(f"Sliver corner on a brush in {k['classname']}: {box}")

    flat = sorted(((min(p[0] for p in poly), max(p[0] for p in poly), min(p[1] for p in poly), max(p[1] for p in poly), n) for n, (_, poly, _, _) in enumerate(solid_polys)))
    for i, (_, right, low, high, n) in enumerate(flat):
        na, pa, az1, az2 = solid_polys[n]
        for left, _, low2, high2, m in flat[i + 1:]:
            if left >= right:
                break  # they're in order from west to east, so nothing after this one can touch it
            if low2 < high and low < high2:
                nb, pb, bz1, bz2 = solid_polys[m]
                if az1 < bz2 - 0.1 and bz1 < az2 - 0.1 and polys_overlap(pa, pb):
                    problems.append(f"Overlapping solid brushes: {na} and {nb}")

    problems += check_buttons(entities, keys)
    problems += holes.check(entities[0], HIDDEN, UNSEEN)
    problems += light.check(blocks, [(it.name, it.x, it.y, it.z) for it in L.ITEMS] + [(g[0], g[3], g[4], L.ZONE_BY_KEY[g[2]].z) for g in WALL_GUNS])

    script = SCRIPT.read_text(encoding="utf-8") if SCRIPT.exists() else ""
    for d in L.DOORS:
        line = f'zm_zonemgr::add_adjacent_zone( "{d.a}", "{d.b}", "door_{d.n}_open" );'
        if script and line not in script:
            problems.append(f"Missing in {SCRIPT.name}: {line}")

    return problems, brush_count


# --- Idempotent Setup: wrap main map around blocks.map ------------------------------------

def setup(text):
    header, entities = M.split(text)
    x1, y1, x2, y2 = V.WORLD
    low, high = -256, 1568
    sky = [
        (x1 - 32, y1 - 32, low - 32, x2 + 32, y2 + 32, low),
        (x1 - 32, y1 - 32, high, x2 + 32, y2 + 32, high + 32),
        (x1 - 32, y1 - 32, low, x1, y2 + 32, high),
        (x2, y1 - 32, low, x2 + 32, y2 + 32, high),
        (x1, y1 - 32, low, x2, y1, high),
        (x1, y2, low, x2, y2 + 32, high),
    ]
    volumes = {
        "volume_sun": ("sun_volume", 96, 1472),
        "umbra_volume": ("umbra_volume", 160, 1408),
        "volume_fpstool": ("volume_fpstool", 224, 1344),
    }

    start_x, start_y, start_z = L.STARTS[0].x, L.STARTS[0].y, L.STARTS[0].z
    init_spots = [
        (start_x - 96, start_y, start_z + 28),
        (start_x - 96, start_y - 64, start_z + 28),
        (start_x, start_y, start_z + 28),
        (start_x, start_y - 64, start_z + 28),
        (start_x + 96, start_y, start_z + 28),
        (start_x + 96, start_y - 64, start_z + 28),
        (start_x + 192, start_y, start_z + 28),
        (start_x + 192, start_y - 64, start_z + 28),
    ]
    init_idx = 0
    has_blocks = False
    out = []
    for e in entities:
        k = M.keys_of(e)
        kind = k["classname"]
        if kind == "worldspawn":
            e = M.with_blocks(M.with_keys(e, light.WORLD), [M.block(f"sky {n}", box, "sky") for n, box in enumerate(sky)])
        elif kind == "reflection_probe" or k.get("targetname") == light.SUN_SPOT["targetname"]:
            continue  # blocks.map has a probe for every room
        elif kind in volumes:
            paint, inset, top = volumes[kind]
            if kind == "volume_sun":
                e = M.with_keys(e, light.SUN_VOLUME)
            e = M.with_blocks(e, [M.block(kind, (x1 + inset, y1 + inset, low + 32, x2 - inset, y2 - inset, top), paint)])
        elif kind == "misc_prefab" and k.get("model", "").endswith(f"{NAME}/blocks.map"):
            has_blocks = True
        elif kind in ("info_volume", "misc_prefab") or k.get("script_noteworthy", "").startswith("riser_location"):
            continue
        elif kind == "info_player_start":
            e = M.with_keys(e, {"origin": f"{start_x} {start_y} {start_z + 40}", "angles": "0 90 0"})
        elif k.get("targetname") == "player_respawn_point":
            e = M.with_keys(e, {"origin": f"{start_x} {start_y - 32} {start_z + 28}", "angles": "0 90 0"})
        elif k.get("targetname") == "initial_spawn_points":
            sx, sy, sz = init_spots[init_idx % len(init_spots)]
            init_idx += 1
            e = M.with_keys(e, {"origin": f"{sx} {sy} {sz}", "angles": "0 90 0"})
        out.append(e)

    out.append(M.entity("sun spot", light.SUN_SPOT))
    if not has_blocks:
        out.append(M.entity("blocks prefab", {"classname": "misc_prefab", "model": f"{NAME}/blocks.map", "origin": "0 0 0"}))
    return M.document(out, header)


def main():
    text, solid_polys = build()
    problems, brush_count = check(text, solid_polys)
    if problems:
        print("GREYBOX PROBLEMS (nothing written):")
        for p in problems:
            print(" ", p)
        sys.exit(1)

    BLOCKS.parent.mkdir(parents=True, exist_ok=True)
    BLOCKS.write_text(text, encoding="utf-8", newline="\n")
    print(f"Wrote {BLOCKS.relative_to(L.ROOT)} ({brush_count} brushes, 0 problems)")

    if "setup" in sys.argv:
        MAIN.write_text(setup(MAIN.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
        print(f"Updated {MAIN.relative_to(L.ROOT)} with sealed sky, volumes, spawns, and blocks.map")


if __name__ == "__main__":
    main()
