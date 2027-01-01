"""Build the playable Black Ops III Castle Zvonov (v0.8, the curved castle and its balcony) .map files from tools/layout.py.

  py tools/greybox.py         writes map/prefabs/blocks.map
  py tools/greybox.py setup   also updates map/zm_zvonov.map with a sealed sky,
                              sun/umbra volumes, starts, and blocks.map (idempotent)

Uses 100% pure weathered stock BO3 stone/wood/plaster/slate materials (zero brick!) and builds:
  - 4-level central castle with the outline from tools/castle.py: towers, apse, wings, prows and the wrap-around balcony
  - Stacked non-overlapping info_volumes for all 4 castle levels + 5 exterior bailey yards + 360° Wall Walk
  - 24-segment concentric double oval walls, 360° Wall Walk, 8 outer bastions, 4 cardinal gatehouses
  - 14 solid inner-wall medieval village buildings + 14 scenic outer-wall buildings
"""
import json
import sys
import zlib
from itertools import combinations
from math import atan2, cos, degrees, hypot, radians, sin

import castle as C
import layout as L
import mapfile as M

NAME = "zm_zvonov"
BLOCKS = L.ROOT / "map" / "prefabs" / "blocks.map"
MAIN = L.ROOT / "map" / f"{NAME}.map"
SCRIPT = L.ROOT / "usermap" / "scripts" / "zm" / f"{NAME}.gsc"

# Pure stock BO3 weathered medieval stone palette (zero brick)
HIDDEN = "caulk"
CLIP = "clip"
# What each surface is made of: (material name, how many units one copy covers). To try other Mod Tools materials, put only
# the ones you want to change in tools/textures.json, such as {"CURTAIN_STONE": ["material_name", 128]}
TEXTURES = {
    "CURTAIN_STONE": ("t7_rock_wall_grouted", 128),
    "BLOCK_STONE": ("t7_cai_stone_block_wall_01", 128),
    "AGED_STONE": ("t7_cai_stone_block_wall_01_dam", 128),
    "MOSS_STONE": ("t7_stone_moss_lichen", 128),
    "DARK_STONE": ("t7_stone_granite_cracked_dark", 128),
    "COBBLE": ("t7_stone_cobblestone_01", 96),
    "FLAGSTONE": ("t7_stone_flagstone_floor", 96),
    "ROOF": ("t7_stone_slate_roof_tile_01", 96),
    "PLASTER": ("t7_plaster_smooth_light_01", 128),
    "WOOD": ("t7_wood_planks_rustic", 64),
    "DARK_WOOD": ("t7_wood_worn_darker_brown", 64),
    "DIRT": ("t7_dirt_rocky_02", 128),
    "GRASS": ("t7_grass_lawn_medium_small_green_vibrant", 128),
    "IRON": ("t7_metal_bare_iron_matte", 64),
    "WATER": ("t7_water_pond", 128),
}
SWAPS = L.ROOT / "tools" / "textures.json"
if SWAPS.exists():
    for _role, _paint in json.loads(SWAPS.read_text(encoding="utf-8")).items():
        if _role not in TEXTURES:
            sys.exit(f"tools/textures.json: there's no surface called {_role}. Pick from {', '.join(TEXTURES)}")
        TEXTURES[_role] = (str(_paint[0]), int(_paint[1]))
CURTAIN_STONE = TEXTURES["CURTAIN_STONE"]
BLOCK_STONE = TEXTURES["BLOCK_STONE"]
AGED_STONE = TEXTURES["AGED_STONE"]
MOSS_STONE = TEXTURES["MOSS_STONE"]
DARK_STONE = TEXTURES["DARK_STONE"]
COBBLE = TEXTURES["COBBLE"]
FLAGSTONE = TEXTURES["FLAGSTONE"]
ROOF = TEXTURES["ROOF"]
PLASTER = TEXTURES["PLASTER"]
WOOD = TEXTURES["WOOD"]
DARK_WOOD = TEXTURES["DARK_WOOD"]
DIRT = TEXTURES["DIRT"]
GRASS = TEXTURES["GRASS"]
IRON = TEXTURES["IRON"]
WATER = TEXTURES["WATER"]

CORE = "_prefabs/zm/zm_core/{}.map"
REACH = 48
CLIP_TOP = 512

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
    ("M8A7",    "ar_marksman",   "keep_f3_zone",  112,   64,   0),
    ("KRM-262", "shotgun_pump",  "south_bailey", -496, -512, 270),
    ("Vesper",  "smg_fastfire",  "east_bailey",   768, -300,   0),
    ("KN-44",   "ar_standard",   "forge_zone",   -832, -736, 180),
]

POWER_SWITCH_POS = (-1440, -912, 32, 0)


def facing(x, y, to):
    return round(degrees(atan2(to[1] - y, to[0] - x))) % 360


def step(yaw):
    return round(cos(radians(yaw))), round(sin(radians(yaw)))


def zone_floor_mat(zkey):
    return {
        "start_zone":   FLAGSTONE,
        "keep_f2_zone": WOOD,
        "keep_f3_zone": COBBLE,
        "south_bailey": COBBLE,
        "east_bailey":  DIRT,
        "west_bailey":  GRASS,
        "forge_zone":   FLAGSTONE,
        "north_bailey": GRASS,
        "crypt_zone":   FLAGSTONE,
        "wall_zone":    COBBLE,
    }[zkey]


def _poly_prism(name, poly, z1, z2, top_paint, side_paint, bot_paint=HIDDEN, ghost=False):
    n = len(poly)
    if L.poly_area(poly) < 0:
        poly = list(reversed(poly))
    paints = [side_paint] * n + [bot_paint, top_paint]
    return M.prism(name, poly, "z", z1, z2, paints, ghost=ghost)


def _bastion_tower(world, name, cx, cy, z1, z2, r=92, roof_h=156, body_mat=CURTAIN_STONE):
    ring = lambda k: [(round(x, 2), round(y, 2)) for x, y in C.ngon(cx, cy, k, 16)]
    world.append(_poly_prism(f"{name} body", ring(r), z1, z2, body_mat, body_mat, ghost=True))
    world.append(_loft(f"{name} foot", ring(r + 18), ring(r + 3), z1, z1 + 150, MOSS_STONE))
    world.append(_poly_prism(f"{name} crown", ring(r + 10), z2, z2 + 20, AGED_STONE, AGED_STONE, ghost=True))
    world.append(_cone(f"{name} roof", ring(r + 18), z2 + 20, (cx, cy, z2 + 20 + roof_h), ROOF))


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
    out = []
    for a, b, c in faces:
        away = M.dot(M.cross(M.minus(a, b), M.minus(c, b)), M.minus(a, middle)) > 0
        out.append(((a, b, c) if away else (c, b, a), paint))
    return M.shape(name, out, ghost=ghost)


def _wall_building_brushes(world, solid_polys, idx, b):
    """Emit BO3 brushes for an outer (ghost) or inner (solid wall, ghost roof) medieval building."""
    g = L.building_geom(b)
    bl, br, fr, fl = g["bl"], g["br"], g["fr"], g["fl"]
    poly = g["poly"]
    plinth_mat = DARK_STONE if b.wall_mat == "dark_stone" else MOSS_STONE
    wall_mat = {
        "stone": CURTAIN_STONE,
        "moss_stone": MOSS_STONE,
        "dark_stone": DARK_STONE,
        "plaster": PLASTER,
        "wood": WOOD,
    }[b.wall_mat]
    roof_mat = ROOF if b.roof_mat in ("slate", "dark_slate") else DARK_WOOD
    zb = b.base_z
    h = zb + b.h_wall
    tag = f"{b.side} {idx} {b.name}"
    wall_ghost = (b.side == "out")

    if wall_ghost:
        world.append(_poly_prism(f"{tag} plinth", poly, zb - 32, zb + 52, plinth_mat, plinth_mat, HIDDEN, ghost=True))
        world.append(_poly_prism(f"{tag} wall", poly, zb + 52, h, wall_mat, wall_mat, HIDDEN, ghost=True))
    else:
        # Solid inner-wall building sits cleanly ON top of the bailey floor slab (z = zb..h)
        world.append(_poly_prism(f"{tag} plinth", poly, zb, zb + 52, plinth_mat, plinth_mat, HIDDEN, ghost=False))
        world.append(_poly_prism(f"{tag} wall", poly, zb + 52, h, wall_mat, wall_mat, HIDDEN, ghost=False))
        solid_polys.append((f"{tag} body", poly, zb, h))

    bl0, br0, fr0, fl0 = (*bl, h), (*br, h), (*fr, h), (*fl, h)
    if b.roof_style == "lean":
        bl1, br1 = (*bl, h + b.roof_h), (*br, h + b.roof_h)
        mid = ((bl[0] + br[0] + fr[0] + fl[0]) / 4, (bl[1] + br[1] + fr[1] + fl[1]) / 4, h + b.roof_h * 0.28)
        faces = [(bl0, br0, fr0), (bl0, br0, br1), (bl1, br1, fr0), (bl0, fl0, bl1), (br0, fr0, br1)]
        world.append(_convex_brush(f"{tag} roof", faces, mid, roof_mat, ghost=True))
    elif b.roof_style == "gable":
        rl = ((bl[0] + fl[0]) / 2, (bl[1] + fl[1]) / 2, h + b.roof_h)
        rr = ((br[0] + fr[0]) / 2, (br[1] + fr[1]) / 2, h + b.roof_h)
        mid = ((bl[0] + br[0] + fr[0] + fl[0]) / 4, (bl[1] + br[1] + fr[1] + fl[1]) / 4, h + b.roof_h * 0.35)
        faces = [(bl0, br0, fr0), (bl0, br0, rr), (fl0, fr0, rr), (bl0, fl0, rl), (br0, fr0, rr)]
        world.append(_convex_brush(f"{tag} roof", faces, mid, roof_mat, ghost=True))
    else:
        apex = (g["mid"][0], g["mid"][1], h + b.roof_h)
        mid = (g["mid"][0], g["mid"][1], h + b.roof_h * 0.28)
        faces = [(bl0, br0, fr0), (bl0, br0, apex), (br0, fr0, apex), (fr0, fl0, apex), (fl0, bl0, apex)]
        world.append(_convex_brush(f"{tag} roof", faces, mid, roof_mat, ghost=True))

    if b.chimney:
        tx, ty = g["t"]
        nx, ny = g["n"]
        ax = (bl[0] + br[0]) * 0.5 + nx * (b.depth * 0.35) + tx * (b.width * 0.22)
        ay = (bl[1] + br[1]) * 0.5 + ny * (b.depth * 0.35) + ty * (b.width * 0.22)
        world.append(M.block(f"{tag} chimney", (ax - 14, ay - 14, h - 4, ax + 14, ay + 14, h + b.roof_h + 46), AGED_STONE, ghost=True))


def build():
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
        world.append(_poly_prism(name, poly, z1, z2, top_paint, side_paint, bot_paint, ghost=False))
        solid_polys.append((name, poly, z1, z2))

    def add_ghost(name, box, paint):
        world.append(M.block(name, box, paint, ghost=True))

    def thing(kind, _name, blocks=(), **keys):
        things.append(M.entity(f"{kind} {_name}", {"classname": kind, **keys}, blocks))

    def piece(name, file, x, y, z, turn, **keys):
        thing("misc_prefab", name, angles=f"0 {turn % 360:g} 0", model=CORE.format(file), origin=f"{x:g} {y:g} {z:g}", **keys)

    # --- 1. Stacked 4-Level Castle Floors, Clipped Bailey Floors & Smooth Stairs -----------
    for idx, fs in enumerate(L.FLOOR_SLABS):
        if fs.is_stair:
            continue
        mat = zone_floor_mat(fs.zone)
        side_mat = DARK_STONE if fs.zone == "crypt_zone" else (BLOCK_STONE if fs.zone in ("keep_f2_zone", "keep_f3_zone") else CURTAIN_STONE)
        bot_mat = BLOCK_STONE if fs.z_bot > 0 else HIDDEN
        if fs.zone == "keep_f2_zone":  # planks from underneath too, and along the balcony's edge
            side_mat, bot_mat = WOOD, WOOD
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
            add_solid_box(f"stair {st.name} {k}", box, (FLAGSTONE, DARK_STONE if st.zone == "crypt_zone" else CURTAIN_STONE, BLOCK_STONE if z_bot > 0 else HIDDEN))

    # --- 2. Concentric Curtain Walls, 4-Level Castle Keep Walls, Parapets & Clips ----------
    for idx, w in enumerate(L.WALLS):
        if w.kind == "crypt" or "Crypt" in w.name:
            paint = DARK_STONE
        elif w.kind in ("curtain", "parapet"):
            paint = CURTAIN_STONE
        elif w.kind == "rail":
            paint = AGED_STONE
        else:
            paint = AGED_STONE if zlib.crc32(f"{w.name} {idx}".encode()) % 5 < 2 else BLOCK_STONE  # weather some of it
        add_solid_poly(f"wall {w.name} {idx}", w.poly, w.z1, w.z2, paint, paint)
        if w.kind == "parapet":
            world.append(_poly_prism(f"parapet clip {w.name} {idx}", w.poly, w.z2, CLIP_TOP, CLIP, CLIP, CLIP, ghost=False))

    # Clip in the windows, above the balcony railing, along the rooftop edges, and above the open Atrium balustrades
    for idx, (tag, poly, z1, z2) in enumerate(L.CLIPS):
        world.append(_poly_prism(f"clip {tag} {idx}", poly, z1, z2, CLIP, CLIP, CLIP, ghost=False))
    for tag, box in (
        ("f2 atrium clip S", (L.ATRIUM_X1 - 16, L.ATRIUM_Y1 - 16, 304, L.ATRIUM_X2 + 16, L.ATRIUM_Y1, 432)),
        ("f2 atrium clip N", (L.ATRIUM_X1 - 16, L.ATRIUM_Y2, 304, L.ATRIUM_X2 + 16, L.ATRIUM_Y2 + 16, 432)),
        ("f2 atrium clip W", (L.ATRIUM_X1 - 16, L.ATRIUM_Y1, 304, L.ATRIUM_X1, L.ATRIUM_Y2, 432)),
        ("f2 atrium clip E", (L.ATRIUM_X2, L.ATRIUM_Y1, 304, L.ATRIUM_X2 + 16, L.ATRIUM_Y2, 432)),
    ):
        world.append(M.block(tag, box, CLIP))

    # --- 3. All 19 Door Archways & 4 Cardinal Wall Walk Gatehouse Roofs --------------------
    for d in L.DOORS:
        clear_top, z_top = L.door_arch(d)
        arch_mat = DARK_STONE if d.n in (12, 13) else BLOCK_STONE
        if z_top > clear_top:
            add_solid_box(f"arch {d.n}", (d.x1, d.y1, clear_top, d.x2, d.y2, z_top), (arch_mat, arch_mat, arch_mat))
        if d.z == 208:
            across = (d.x2 - d.x1) > (d.y2 - d.y1)
            if across:
                add_ghost(f"gate {d.n} pier W", (d.x1 - 36, d.y1, 256, d.x1, d.y2, z_top), BLOCK_STONE)
                add_ghost(f"gate {d.n} pier E", (d.x2, d.y1, 256, d.x2 + 36, d.y2, z_top), BLOCK_STONE)
                world.append(M.prism(f"gate {d.n} roof", [(d.y1 - 24, z_top), (d.y2 + 24, z_top), ((d.y1 + d.y2) / 2, z_top + 68)], "x", d.x1 - 40, d.x2 + 40, ROOF, ghost=True))
            else:
                add_ghost(f"gate {d.n} pier S", (d.x1, d.y1 - 36, 256, d.x2, d.y1, z_top), BLOCK_STONE)
                add_ghost(f"gate {d.n} pier N", (d.x1, d.y2, 256, d.x2, d.y2 + 36, z_top), BLOCK_STONE)
                world.append(M.prism(f"gate {d.n} roof", [(d.x1 - 24, z_top), (d.x2 + 24, z_top), ((d.x1 + d.x2) / 2, z_top + 68)], "y", d.y1 - 40, d.y2 + 40, ROOF, ghost=True))

    for idx, stone in enumerate(L.ARCHES):
        what = stone[0]
        world.append(_upright(f"arch {what} {idx}", stone, AGED_STONE if what == "ring" else BLOCK_STONE, ghost=what != "fill"))

    # --- 4. 8 Outer Bastions, Castle Tower Tops, Roofs & Trim, and 28 Inner/Outer Wall Buildings -----
    for k in (1, 4, 7, 10, 13, 16, 19, 22):
        tx, ty = L.OVAL_OUT[k]
        z_top = 420 if ty >= 192 else 360
        body_mat = DARK_STONE if tx < -1800 else (MOSS_STONE if ty < -500 and tx < 0 else CURTAIN_STONE)
        _bastion_tower(world, f"oval tower {k}", tx, ty, -32, z_top, r=96, roof_h=168, body_mat=body_mat)

    for name, poly, z1, z2 in C.tower_tops():
        add_solid_poly(f"{name} top", poly, z1, z2, AGED_STONE, AGED_STONE, DARK_WOOD)
    for idx, (name, poly, z, tip) in enumerate(C.roofs()):
        world.append(_cone(f"{name} roof {idx}", poly, z, tip, BLOCK_STONE if "Prow" in name else ROOF))
    trim = {"beam": DARK_WOOD, "post": AGED_STONE, "pinnacle": BLOCK_STONE}
    for idx, (kind, poly, z1, z2) in enumerate(C.details()):
        world.append(_poly_prism(f"{kind} {idx}", poly, z1, z2, trim[kind], trim[kind], trim[kind], ghost=True))

    # Timber framing under the plank floors
    for idx, (kind, poly, z1, z2) in enumerate(L.TIMBERS):
        paint = DARK_WOOD if kind == "timber" else AGED_STONE
        world.append(_poly_prism(f"{kind} {idx}", poly, z1, z2, paint, paint, paint, ghost=True))
    for idx, brace in enumerate(L.BRACES):
        world.append(_upright(f"brace {idx}", brace, DARK_WOOD))

    # Worn stone: sloping wall feet, chipped battlements, cap stones and rubble. Mossier on the damp north and west sides
    for idx, (what, low, high, z1, z2) in enumerate(L.WORN_STONE):
        x, y = low[0]
        damp = y > 500 or x < -900
        paint = MOSS_STONE if (what == "footing" and damp) or (what in ("cap", "rock") and idx % 3 == 0) else (AGED_STONE if idx % 2 else BLOCK_STONE)
        world.append(_loft(f"worn {what} {idx}", low, high, z1, z2, paint))

    for idx, b in enumerate(L.ALL_WALL_BUILDINGS):
        _wall_building_brushes(world, solid_polys, idx, b)

    # --- 5. Central Castle Belfry Pavilion Roof, Bell Tower Spire (Z=960) & Props ----------
    world.append(M.prism("belfry pavilion roof", [(-244, 624), (372, 624), (64, 740)], "x", -344, 344, ROOF, ghost=True))
    add_ghost("belfry frieze S", (-320, -224, 596, 320, -176, 624), BLOCK_STONE)
    add_ghost("belfry frieze N", (-320, 304, 596, 320, 352, 624), BLOCK_STONE)
    add_ghost("belfry frieze W", (-320, -176, 596, -272, 304, 624), BLOCK_STONE)
    add_ghost("belfry frieze E", (272, -176, 596, 320, 304, 624), BLOCK_STONE)

    for b in L.STRUCTURES:
        if b.kind == "bell_tower":
            add_solid_box("bell tower F3 shaft", (b.x1, b.y1, 448, b.x2, b.y2, 648), (CURTAIN_STONE, CURTAIN_STONE, HIDDEN))
            for px in (b.x1 + 8, b.x2 - 44):
                for py in (b.y1 + 8, b.y2 - 44):
                    add_ghost(f"belfry pier {px} {py}", (px, py, 648, px + 36, py + 36, 784), AGED_STONE)
            cx, cy = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
            add_ghost("bell body", (cx - 34, cy - 34, 686, cx + 34, cy + 34, 752), ("t7_metal_paint_rust_brown", 64))
            world.append(_cone("bell spire", L.rect_poly(b.x1 - 28, b.y1 - 28, b.x2 + 28, b.y2 + 28), 784, (cx, cy, 960), ROOF))
            continue

        paint = {
            "altar": BLOCK_STONE,
            "crypt_pillar": DARK_STONE,
            "pillar": AGED_STONE,
            "post": DARK_WOOD,
            "table": WOOD,
            "cart": WOOD,
            "wagon": DARK_WOOD,
            "well": MOSS_STONE,
            "smithy": BLOCK_STONE,
            "gravestone": MOSS_STONE,
            "tomb": DARK_STONE,
        }.get(b.kind, CURTAIN_STONE)
        if b.kind in ("pillar", "crypt_pillar"):
            add_solid_poly(b.name, L.pillar_poly(b), b.z1, b.z2, paint, paint)
            cx, cy, r = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2, (b.x2 - b.x1) / 2
            ring = lambda k: [(round(x, 2), round(y, 2)) for x, y in C.ngon(cx, cy, r * k, 8)]
            world.append(_loft(f"{b.name} base", ring(1.34), ring(1.1), b.z1, b.z1 + 20, BLOCK_STONE))
            world.append(_loft(f"{b.name} head", ring(1.1), ring(1.38), b.z2 - 24, b.z2, BLOCK_STONE))
            continue
        add_solid_box(b.name, (b.x1, b.y1, b.z1, b.x2, b.y2, b.z2), (paint, paint, HIDDEN))
        if b.kind == "altar":
            cx, cy = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
            add_ghost("altar cross stem", (cx - 5, cy - 5, b.z2, cx + 5, cy + 5, b.z2 + 76), IRON)
            add_ghost("altar cross arm", (cx - 24, cy - 4, b.z2 + 48, cx + 24, cy + 4, b.z2 + 58), IRON)
        elif b.kind == "smithy":
            cx, cy = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
            add_ghost("smithy chimney", (cx - 28, cy - 28, b.z2, cx + 28, cy + 28, b.z1 + 240), AGED_STONE)
            add_ghost("waterwheel rim", (-1496, -1040, 48, -1464, -880, 192), DARK_WOOD)

    # --- 6. All 19 Doors (17 buyable zombie_debris + 2 power electric_door Crypt gates) ----
    for d in L.DOORS:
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

        bars, rim = C.gate(door_h, close=d.cost == 0)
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
        else:
            solid_keys = {"DYNAMICPATH": 1, "targetname": name, "shadow_casting": 1, "spawnflags": 1, "script_vector": "0 0 180"}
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
                angles=f"0 {facing(s.x, s.y, (hx, hy))} 0",
                origin=f"{s.x} {s.y} {s.z}",
                script_noteworthy="riser_location",
                script_string="find_flesh",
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
            if it.yaw in (0, 180):
                ped = (it.x - 18, it.y - 48, it.z, it.x + 18, it.y + 48, it.z + 14)
            else:
                ped = (it.x - 48, it.y - 18, it.z, it.x + 48, it.y + 18, it.z + 14)
            add_solid_box(f"{chest} pedestal", ped, (DARK_WOOD, DARK_WOOD, HIDDEN))
            world.append(M.block(f"{chest} clip", (ped[0], ped[1], it.z + 14, ped[3], ped[4], it.z + 144), CLIP))
            place = {"angles": f"0 {(it.yaw + 270) % 360} 0", "origin": f"{it.x} {it.y} {it.z + 14}"}
            thing("script_struct", chest, script_noteworthy=chest, targetname="treasure_chest_use", zombie_cost=950, **place)
            thing("zbarrier_zmcore_MagicBox", chest, script_noteworthy=f"{chest}_zbarrier", **place, **MAGIC_BOX)

    px, py, pz, pyaw = POWER_SWITCH_POS
    piece("power_switch", "power_switch", px, py, pz, pyaw)

    for gname, gpiece, gzone, gx, gy, gyaw in WALL_GUNS:
        gz = L.ZONE_BY_KEY[gzone].z
        dx, dy = step(gyaw)
        piece(f"wallgun {gname}", f"spawnable_weapon_{gpiece}", gx + 1.5 * dx, gy + 1.5 * dy, gz, gyaw + 270)

    # --- 9. Reflection Probes & Warm Interior Castle Lights (B1 Crypt + F1/F2/F3 + Forge) --
    for z in L.ZONES:
        hx, hy = L.home_of(z.key)
        thing(
            "reflection_probe",
            f"probe {z.key}",
            origin=f"{hx} {hy} {z.z + 112}",
            radius="1024",
            resolution="2x",
            grid_density="0",
            ao_power="2",
            ao_range="16",
            ao_strength="1",
            in_play_space="1",
            client_server="ClientSide",
            name=f"probe_{z.key}",
        )

    for lname, lx, ly, lz, intensity, radius in (
        # Underground Crypt Basement (B1, Z=-128) vaulted torchlight
        ("crypt B1 SW", -384, -256, -16, 7, 600),
        ("crypt B1 SE",  384, -256, -16, 7, 600),
        ("crypt B1 NW", -384,  256, -16, 7, 600),
        ("crypt B1 NE",  384,  256, -16, 7, 600),
        # Castle Floor 1 Great Chapel Hall warm torchlight
        ("keep F1 SW", -384, -352, 188, 8, 640),
        ("keep F1 SE",  384, -352, 188, 8, 640),
        ("keep F1 NW", -384,  384, 188, 8, 640),
        ("keep F1 NE",  384,  384, 188, 8, 640),
        # Castle Floor 2 Triforium Balcony chandeliers
        ("keep F2 SW", -384, -352, 380, 8, 640),
        ("keep F2 SE",  384, -352, 380, 8, 640),
        ("keep F2 NW", -384,  352, 380, 8, 640),
        ("keep F2 NE",  384,  352, 380, 8, 640),
        # The wings, the apse and the balcony outside
        ("wing E F1",  860, 200, 188, 7, 480), ("wing W F1", -860, 200, 188, 7, 480), ("apse F1", 0, 760, 188, 7, 480),
        ("wing E F2",  860, 200, 380, 7, 480), ("wing W F2", -860, 200, 380, 7, 480), ("apse F2", 0, 760, 380, 7, 480),
        ("balcony S", 0, -660, 372, 6, 480), ("balcony SW", -520, -680, 340, 6, 480), ("balcony SE", 520, -680, 340, 6, 480),
        ("balcony NW", -452, 760, 340, 6, 480), ("balcony NE", 452, 760, 340, 6, 480),
        # Castle Floor 3 Belfry Pavilion glow
        ("keep F3 belfry S", 0, -128, 560, 7, 520),
        ("keep F3 belfry N", 0,  256, 560, 7, 520),
        # Outside Forge warm hearth glow
        ("forge hearth", -1200, -900, 148, 7, 560),
    ):
        thing(
            "light",
            f"light {lname}",
            origin=f"{lx} {ly} {lz}",
            intensity=str(intensity),
            radius=str(radius),
            _color="1 0.82 0.58",
        )

    first = M.entity("world", {"classname": "worldspawn", "fsi": "default", "gravity": 800, "lutmaterial": "luts_t7_default"}, world)
    return M.document([first, *things]), solid_polys


# --- Automated Checks (3D SAT Polygon Overlap + Door Raycast + Zone Script) ----------------

UNSEEN = {CLIP, HIDDEN, "clip_slick", "trigger", "volume"}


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

    def clear(x, y, z_floor, middle):
        return all(hypot(x - middle[0], y - middle[1], z_floor + up - middle[2]) < 120 and sees((x, y, z_floor + up), middle, solid) for up in (40, 60))

    for d in L.DOORS:
        across = d.x2 - d.x1 > d.y2 - d.y1
        for side, sname in ((-1, "south" if across else "west"), (1, "north" if across else "east")):
            # Stair-foot & Crypt-cellar-top doors: skip the side that immediately rises/descends steps
            if (d.n in (5, 6, 7, 8, 13) and side == 1) or (d.n == 12 and side == -1):
                continue
            edge = (d.y1, d.y2)[side > 0] if across else (d.x1, d.x2)[side > 0]
            along = ((d.x1 + d.x2) if across else (d.y1 + d.y2)) / 2
            ok = False
            for m in middles.get(f"door_{d.n}", []):
                spots = [(along + off, edge + side * back) for off in (-24, 0, 24) for back in (20, 34)]
                if all(clear(*(s if across else s[::-1]), d.z, m) for s in spots):
                    ok = True
                    break
            if not ok:
                problems.append(f"Door {d.n} trigger center is blocked from its {sname} side")
    return problems


def check(text, solid_polys):
    problems = []
    _, entities = M.split(text)
    keys = [M.keys_of(e) for e in entities]
    brush_count = 0

    for e, k in zip(entities, keys):
        for planes, _ in M.sides_of(e):
            if any(M.dot(out, out) < 1e-9 for out, _ in planes):
                problems.append(f"Brush in {k['classname']} has a side with no area")
        for corners, textures in M.blocks_of(e):
            brush_count += 1
            if not corners:
                problems.append(f"Empty brush in {k['classname']}")
                continue
            box = M.bounds(corners)
            if min(box[n + 3] - box[n] for n in range(3)) < 0.5:
                problems.append(f"Zero-thickness brush in {k['classname']}: {box}")
            if any(M.dist(p, q) < 0.1 for p, q in combinations(corners, 2)):
                problems.append(f"Sliver corner on a brush in {k['classname']}: {box}")

    for i, (na, pa, az1, az2) in enumerate(solid_polys):
        for nb, pb, bz1, bz2 in solid_polys[i + 1:]:
            if az1 < bz2 - 0.1 and bz1 < az2 - 0.1 and polys_overlap(pa, pb):
                problems.append(f"Overlapping solid brushes: {na} and {nb}")

    problems += check_buttons(entities, keys)

    script = SCRIPT.read_text(encoding="utf-8") if SCRIPT.exists() else ""
    for d in L.DOORS:
        line = f'zm_zonemgr::add_adjacent_zone( "{d.a}", "{d.b}", "door_{d.n}_open" );'
        if script and line not in script:
            problems.append(f"Missing in {SCRIPT.name}: {line}")

    return problems, brush_count


# --- Idempotent Setup: wrap main map around blocks.map ------------------------------------

def setup(text):
    header, entities = M.split(text)
    x1, y1, x2, y2 = -2880, -2560, 2880, 2688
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
            e = M.with_blocks(e, [M.block(f"sky {n}", box, "sky") for n, box in enumerate(sky)])
        elif kind in volumes:
            paint, inset, top = volumes[kind]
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
