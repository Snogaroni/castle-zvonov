"""Build the playable Black Ops III Castle Zvonov .map files from tools/layout.py.

  py tools/greybox.py         writes map/prefabs/blocks.map (oval stone castle)
  py tools/greybox.py setup   also updates map/zm_zvonov.map with a sealed sky,
                              sun/umbra volumes, starts, and blocks.map (idempotent)

Uses 100% pure weathered stock BO3 stone materials (zero brick!) and builds the
24-segment oval curtain wall, clipped floor slabs, angled merlons, parapet clips,
and info_volumes directly with convex M.prism brushes.
"""
import sys
from math import atan2, cos, degrees, hypot, radians, sin

import layout as L
import mapfile as M

NAME = "zm_zvonov"
BLOCKS = L.ROOT / "map" / "prefabs" / "blocks.map"
MAIN = L.ROOT / "map" / f"{NAME}.map"
SCRIPT = L.ROOT / "usermap" / "scripts" / "zm" / f"{NAME}.gsc"

# Pure stock BO3 weathered medieval stone palette (zero brick)
HIDDEN = "caulk"
CLIP = "clip"
CURTAIN_STONE = ("t7_rock_wall_grouted", 128)
BLOCK_STONE = ("t7_cai_stone_block_wall_01", 128)
AGED_STONE = ("t7_cai_stone_block_wall_01_dam", 128)
MOSS_STONE = ("t7_stone_moss_lichen", 128)
DARK_STONE = ("t7_stone_granite_cracked_dark", 128)
COBBLE = ("t7_stone_cobblestone_01", 96)
FLAGSTONE = ("t7_stone_flagstone_floor", 96)
ROOF = ("t7_stone_slate_roof_tile_01", 96)
PLASTER = ("t7_plaster_smooth_light_01", 128)
WOOD = ("t7_wood_planks_rustic", 64)
DARK_WOOD = ("t7_wood_worn_darker_brown", 64)
DIRT = ("t7_dirt_rocky_02", 128)
GRASS = ("t7_grass_lawn_medium_small_green_vibrant", 128)
IRON = ("t7_metal_bare_iron_matte", 64)
WATER = ("t7_water_pond", 128)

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

# 6 stock wall guns placed 1.5 units off flat straight inner stone walls
WALL_GUNS = [
    ("RK5", "pistol_burst", "start_zone", -576, -352, 0),
    ("KRM-262", "shotgun_pump", "stable_zone", 640, -640, 0),
    ("Kuda", "smg_standard", "garden_zone", -640, 0, 180),
    ("Vesper", "smg_fastfire", "forge_zone", 256, -576, 270),
    ("KN-44", "ar_standard", "ward_zone", 0, 928, 270),
    ("M8A7", "ar_marksman", "hall_zone", 832, 256, 90),
]

POWER_SWITCH_POS = (-352, -1308, 32, 270)


def facing(x, y, to):
    return round(degrees(atan2(to[1] - y, to[0] - x))) % 360


def step(yaw):
    return round(cos(radians(yaw))), round(sin(radians(yaw)))


def zone_floor_mat(zkey):
    return {
        "start_zone": COBBLE,
        "stable_zone": DIRT,
        "garden_zone": GRASS,
        "forge_zone": FLAGSTONE,
        "ditch_zone": DIRT,
        "ward_zone": COBBLE,
        "hall_zone": WOOD,
        "wall_zone": COBBLE,
        "chapel_zone": GRASS,
        "crypt_zone": FLAGSTONE,
    }[zkey]


def _poly_prism(name, poly, z1, z2, top_paint, side_paint, bot_paint=HIDDEN, ghost=False):
    n = len(poly)
    if L.poly_area(poly) < 0:
        poly = list(reversed(poly))
    paints = [side_paint] * n + [bot_paint, top_paint]
    return M.prism(name, poly, "z", z1, z2, paints, ghost=ghost)


def _merlons_along(world, name, poly, z_top, h=28, paint=CURTAIN_STONE):
    p0, q0, q1, p1 = poly
    seg_len = hypot(p1[0] - p0[0], p1[1] - p0[1])
    if seg_len < 60:
        return
    steps = max(1, int(seg_len // 110))
    lerp = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    for k in range(steps):
        t0, t1 = (k + 0.12) / steps, (k + 0.58) / steps
        mp = [lerp(p0, p1, t0), lerp(q0, q1, t0), lerp(q0, q1, t1), lerp(p0, p1, t1)]
        if L.poly_area(mp) < 0:
            mp.reverse()
        world.append(_poly_prism(f"{name} merlon {k}", mp, z_top, z_top + h, paint, paint, HIDDEN, ghost=True))


def _pyramid_roof(world, name, x1, y1, x2, y2, z_base, peak_h, paint=ROOF):
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    world.append(M.prism(f"{name} roof ew", [(x1, z_base), (x2, z_base), (cx, z_base + peak_h)], "y", y1, y2, paint, ghost=True))
    world.append(M.prism(f"{name} roof ns", [(y1, z_base), (y2, z_base), (cy, z_base + peak_h)], "x", x1, x2, paint, ghost=True))


def _bastion_tower(world, name, cx, cy, z1, z2, half=88, roof_h=156, body_mat=CURTAIN_STONE):
    world.append(M.block(f"{name} body", (cx - half, cy - half, z1, cx + half, cy + half, z2), (body_mat, body_mat, HIDDEN), ghost=True))
    world.append(M.block(f"{name} crown", (cx - half - 8, cy - half - 8, z2, cx + half + 8, cy + half + 8, z2 + 20), (AGED_STONE, AGED_STONE, HIDDEN), ghost=True))
    _pyramid_roof(world, name, cx - half - 14, cy - half - 14, cx + half + 14, cy + half + 14, z2 + 20, roof_h, ROOF)


def _convex_brush(name, faces, middle, paint, ghost=True):
    """Orient each face (a, b, c) away from interior point `middle` and emit a convex M.shape brush."""
    out = []
    for a, b, c in faces:
        away = M.dot(M.cross(M.minus(a, b), M.minus(c, b)), M.minus(a, middle)) > 0
        out.append(((a, b, c) if away else (c, b, a), paint))
    return M.shape(name, out, ghost=ghost)


def _outer_building_brushes(world, idx, ob):
    """Emit non-colliding scenic BO3 brushes for an exterior building clinging to OVAL_OUT."""
    g = L.outer_building_geom(ob)
    bl, br, fr, fl = g["bl"], g["br"], g["fr"], g["fl"]
    poly = g["poly"]
    plinth_mat = DARK_STONE if ob.wall_mat == "dark_stone" else MOSS_STONE
    wall_mat = {
        "stone": CURTAIN_STONE,
        "moss_stone": MOSS_STONE,
        "dark_stone": DARK_STONE,
        "plaster": PLASTER,
        "wood": WOOD,
    }[ob.wall_mat]
    roof_mat = ROOF if ob.roof_mat in ("slate", "dark_slate") else DARK_WOOD
    h = ob.h_wall
    tag = f"outer {idx} {ob.name}"

    world.append(_poly_prism(f"{tag} plinth", poly, -32, 56, plinth_mat, plinth_mat, HIDDEN, ghost=True))
    world.append(_poly_prism(f"{tag} wall", poly, 56, h, wall_mat, wall_mat, HIDDEN, ghost=True))

    # Oriented convex roof brush (lean-to wedge, pitched gable prism, or 4-sided pyramid)
    bl0, br0, fr0, fl0 = (*bl, h), (*br, h), (*fr, h), (*fl, h)
    if ob.roof_style == "lean":
        bl1, br1 = (*bl, h + ob.roof_h), (*br, h + ob.roof_h)
        mid = ((bl[0] + br[0] + fr[0] + fl[0]) / 4, (bl[1] + br[1] + fr[1] + fl[1]) / 4, h + ob.roof_h * 0.28)
        faces = [
            (bl0, br0, fr0),  # bottom
            (bl0, br0, br1),  # back vertical against OVAL_OUT
            (bl1, br1, fr0),  # sloped shed roof
            (bl0, fl0, bl1),  # left gable triangle
            (br0, fr0, br1),  # right gable triangle
        ]
        world.append(_convex_brush(f"{tag} roof", faces, mid, roof_mat, ghost=True))
    elif ob.roof_style == "gable":
        rl = ((bl[0] + fl[0]) / 2, (bl[1] + fl[1]) / 2, h + ob.roof_h)
        rr = ((br[0] + fr[0]) / 2, (br[1] + fr[1]) / 2, h + ob.roof_h)
        mid = ((bl[0] + br[0] + fr[0] + fl[0]) / 4, (bl[1] + br[1] + fr[1] + fl[1]) / 4, h + ob.roof_h * 0.35)
        faces = [
            (bl0, br0, fr0),  # bottom
            (bl0, br0, rr),   # back roof slope
            (fl0, fr0, rr),   # front roof slope
            (bl0, fl0, rl),   # left gable triangle
            (br0, fr0, rr),   # right gable triangle
        ]
        world.append(_convex_brush(f"{tag} roof", faces, mid, roof_mat, ghost=True))
    else:
        apex = (g["mid"][0], g["mid"][1], h + ob.roof_h)
        mid = (g["mid"][0], g["mid"][1], h + ob.roof_h * 0.28)
        faces = [
            (bl0, br0, fr0),
            (bl0, br0, apex),
            (br0, fr0, apex),
            (fr0, fl0, apex),
            (fl0, bl0, apex),
        ]
        world.append(_convex_brush(f"{tag} roof", faces, mid, roof_mat, ghost=True))

    if ob.chimney:
        tx, ty = g["t"]
        nx, ny = g["n"]
        ax = (bl[0] + br[0]) * 0.5 + nx * (ob.depth * 0.35) + tx * (ob.width * 0.22)
        ay = (bl[1] + br[1]) * 0.5 + ny * (ob.depth * 0.35) + ty * (ob.width * 0.22)
        world.append(M.block(f"{tag} chimney", (ax - 14, ay - 14, h - 4, ax + 14, ay + 14, h + ob.roof_h + 46), AGED_STONE, ghost=True))


def build():
    world, things = [], []
    solid_polys = []  # (name, poly_ccw, z1, z2)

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

    # --- 1. Clipped Oval Floors & Smooth Subdivided Stairs (8 rise x 16 tread) -------------
    for idx, fs in enumerate(L.FLOOR_SLABS):
        if fs.is_stair:
            continue
        mat = zone_floor_mat(fs.zone)
        side_mat = DARK_STONE if fs.zone == "crypt_zone" else (MOSS_STONE if fs.zone == "ditch_zone" else CURTAIN_STONE)
        add_solid_poly(f"floor {fs.zone} {idx}", fs.poly, -32, fs.z, mat, side_mat)

    for st in L.STAIRS:
        sub_n = st.steps * 2
        for k in range(sub_n):
            z_top = round(st.z_from + (st.z_to - st.z_from) * ((k + 1) / (sub_n + 1)))
            if st.dir == "N":
                d = (st.y2 - st.y1) / sub_n
                box = (st.x1, st.y1 + k * d, -32, st.x2, st.y1 + (k + 1) * d, z_top)
            elif st.dir == "S":
                d = (st.y2 - st.y1) / sub_n
                box = (st.x1, st.y2 - (k + 1) * d, -32, st.x2, st.y2 - k * d, z_top)
            elif st.dir == "E":
                d = (st.x2 - st.x1) / sub_n
                box = (st.x1 + k * d, st.y1, -32, st.x1 + (k + 1) * d, st.y2, z_top)
            else:
                d = (st.x2 - st.x1) / sub_n
                box = (st.x2 - (k + 1) * d, st.y1, -32, st.x2 - k * d, st.y2, z_top)
            add_solid_box(f"stair {st.name} {k}", box, (FLAGSTONE, CURTAIN_STONE, HIDDEN))

    # --- 2. 24-Segment Oval Curtain Wall, Clipped Stone Dividers, Merlons & Parapet Clip ---
    for idx, w in enumerate(L.WALLS):
        if "Crypt" in w.name:
            paint = DARK_STONE
        elif "Ditch" in w.name:
            paint = MOSS_STONE
        elif w.kind in ("curtain", "parapet"):
            paint = CURTAIN_STONE
        elif w.kind == "rail":
            paint = AGED_STONE
        else:
            paint = BLOCK_STONE
        add_solid_poly(f"wall {w.name} {idx}", w.poly, w.z1, w.z2, paint, paint)
        if w.kind == "parapet":
            # Clip above waist-high parapet so players see out both ways without falling/jumping out
            world.append(_poly_prism(f"parapet clip {w.name} {idx}", w.poly, w.z2, CLIP_TOP, CLIP, CLIP, CLIP, ghost=False))
        if w.name.startswith(("Outer ", "Inner ")):
            _merlons_along(world, f"{w.name} {idx}", w.poly, w.z2, h=28, paint=CURTAIN_STONE)
        elif w.kind == "parapet":
            x1, y1, x2, y2 = L.poly_bbox(w.poly)
            y = y1 + 8
            while y + 36 <= y2:
                add_ghost(f"ww merlon {y}", (x1, y, w.z2, x2, min(y + 40, y2), w.z2 + 28), CURTAIN_STONE)
                y += 84

    # --- 3. All 19 Door Archways & 4 Cardinal Gatehouse Roofs ------------------------------
    for d in L.DOORS:
        if d.n in (11, 12, 16, 17):
            z_top, clear_top = 384, 368
        elif d.n in (14, 19):
            z_top, clear_top = 352, d.z + 216
        elif d.n in (1, 2, 3, 4, 5, 6, 9, 10):
            z_top, clear_top = 336, d.z + 216
        elif d.n == 15:
            z_top, clear_top = 320, d.z + 216
        elif d.n in (7, 13):
            z_top, clear_top = 304, d.z + 216
        else:
            z_top, clear_top = 272, min(248, d.z + 216)
        if z_top > clear_top:
            add_solid_box(f"arch {d.n}", (d.x1, d.y1, clear_top, d.x2, d.y2, z_top), (BLOCK_STONE, BLOCK_STONE, BLOCK_STONE))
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

    # --- 4. 8 Perimeter Stone Bastion Towers & 14 Exterior Buildings around OVAL_OUT -------
    for k in (1, 4, 7, 10, 13, 16, 19, 22):
        tx, ty = L.OVAL_OUT[k]
        z_top = 420 if ty >= 192 else 360
        body_mat = DARK_STONE if tx < -1800 else (MOSS_STONE if ty < -500 and tx < 0 else CURTAIN_STONE)
        _bastion_tower(world, f"oval tower {k}", tx, ty, -32, z_top, half=92, roof_h=168, body_mat=body_mat)

    for idx, ob in enumerate(L.OUTER_BUILDINGS):
        _outer_building_brushes(world, idx, ob)

    # --- 5. Landmarks & Playable Structures (Pure Stone) -----------------------------------
    for b in L.STRUCTURES:
        if b.kind == "hoist_pad":
            add_ghost(b.name, (b.x1, b.y1, b.z1, b.x2, b.y2, b.z2), DARK_WOOD)
            continue

        if b.kind == "bell_tower":
            add_solid_box("bell tower plinth", (b.x1, b.y1, b.z1, b.x2, b.y2, b.z1 + 88), (MOSS_STONE, MOSS_STONE, HIDDEN))
            add_solid_box("bell tower shaft", (b.x1, b.y1, b.z1 + 88, b.x2, b.y2, 504), (CURTAIN_STONE, CURTAIN_STONE, HIDDEN))
            for px in (b.x1 + 8, b.x2 - 44):
                for py in (b.y1 + 8, b.y2 - 44):
                    add_ghost(f"belfry pier {px} {py}", (px, py, 504, px + 36, py + 36, 616), AGED_STONE)
            cx, cy = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
            add_ghost("bell body", (cx - 32, cy - 32, 536, cx + 32, cy + 32, 594), ("t7_metal_paint_rust_brown", 64))
            add_ghost("bell rope", (cx - 3, cy - 3, 280, cx + 3, cy + 3, 536), WOOD)
            _pyramid_roof(world, "bell spire", b.x1 - 24, b.y1 - 24, b.x2 + 24, b.y2 + 24, 616, 144, ROOF)
            continue

        paint = {
            "cart": WOOD,
            "booth": PLASTER,
            "stable_wall": WOOD,
            "wagon": DARK_WOOD,
            "well": MOSS_STONE,
            "herb_bed": GRASS,
            "smithy": BLOCK_STONE,
            "waterwheel": DARK_WOOD,
            "ruin": MOSS_STONE,
            "table": WOOD,
            "counter": DARK_WOOD,
            "turret": BLOCK_STONE,
            "altar": BLOCK_STONE,
            "gravestone": MOSS_STONE,
            "tomb": DARK_STONE,
            "pillar": AGED_STONE,
        }.get(b.kind, CURTAIN_STONE)
        if b.kind == "waterwheel":
            poly = L.clip_poly(L.rect_poly(b.x1, b.y1, b.x2, b.y2), L.OVAL_IN)
            add_solid_poly(b.name, poly, b.z1, b.z2, paint, paint)
            cx = (b.x1 + b.x2) / 2
            add_ghost("water channel", (b.x1 + 32, b.y1 + 16, b.z2, b.x2 - 32, b.y2 - 16, b.z2 + 4), WATER)
            add_ghost("wheel rim", (cx - 16, b.y1 + 18, b.z1 + 128, cx + 16, b.y2 - 18, b.z2 + 76), DARK_WOOD)
            continue

        add_solid_box(b.name, (b.x1, b.y1, b.z1, b.x2, b.y2, b.z2), (paint, paint, HIDDEN))

        if b.kind == "booth":
            world.append(M.prism("booth roof", [(b.y1 - 12, b.z2), (b.y2 + 12, b.z2), ((b.y1 + b.y2) / 2, b.z2 + 52)], "x", b.x1 - 8, b.x2 + 8, ROOF, ghost=True))
        elif b.kind == "smithy":
            add_ghost("smithy chimney", (b.x1 + 20, b.y1 + 60, b.z2, b.x1 + 112, b.y2 - 60, 384), AGED_STONE)
        elif b.kind == "turret":
            _pyramid_roof(world, "turret roof", b.x1 - 12, b.y1 - 12, b.x2 + 12, b.y2 + 12, b.z2, 92, ROOF)

    # Tie Stables Barn side walls together overhead at both ends (zero free-standing panels!)
    for by in (-960, -608):
        add_ghost(f"stable barn beam {by}", (800, by, 168, 1120, by + 32, 208), DARK_WOOD)

    # Non-colliding slate & shingle roofs matching INDOORS (10 connected roofed indoor areas)
    # 1. Great Hall North Banquet slate roof (continuous to East Keep at X=1184)
    world.append(M.prism("hall north roof", [(964, 352), (1324, 352), (1144, 484)], "x", -208, 1200, ROOF, ghost=True))
    # 2. Great Hall East Keep slate roof
    world.append(M.prism("hall east roof", [(612, 352), (1196, 352), (904, 464)], "y", 240, 1008, ROOF, ghost=True))
    # 3. Chapel Nave slate roof + ridge cross
    world.append(M.prism("chapel nave roof", [(964, 352), (1324, 352), (1144, 476)], "x", -656, -240, ROOF, ghost=True))
    add_ghost("chapel cross v", (-452, 1140, 476, -444, 1148, 530), IRON)
    add_ghost("chapel cross h", (-468, 1140, 502, -428, 1148, 510), IRON)
    # 4. Chapel West Cloister slate roof
    world.append(M.prism("chapel cloister roof", [(228, 336), (572, 336), (400, 432)], "x", -1296, -624, ROOF, ghost=True))
    # 5. Crypt Mausoleum dark-slate roof + vault ribs
    world.append(M.prism("crypt mausoleum roof", [(-1980, 240), (-1316, 240), (-1648, 344)], "y", -960, 1088, ROOF, ghost=True))
    for ry in range(-832, 992, 320):
        add_ghost(f"crypt rib {ry}", (-1952, ry - 20, 216, -1344, ry + 20, 238), DARK_STONE)
    # 6. Stables Main Barn shingle roof
    world.append(M.prism("stables barn roof", [(772, 208), (1148, 208), (960, 312)], "y", -992, -544, ROOF, ghost=True))
    # 7. Stables Coach House shingle roof + corner oak posts
    world.append(M.prism("stables coach roof", [(740, 208), (1180, 208), (960, 296)], "y", -224, 160, ROOF, ghost=True))
    for px, py in ((768, -216), (1152, -216), (768, 152), (1152, 152)):
        add_ghost(f"coach post {px} {py}", (px - 8, py - 8, 64, px + 8, py + 8, 208), DARK_WOOD)
    # 8. Forge Foundry Hall slate roof + corner stone piers
    world.append(M.prism("forge foundry roof", [(-1132, 208), (-756, 208), (-944, 308)], "x", -352, 352, ROOF, ghost=True))
    for px, py in ((-344, -1112), (344, -1112), (-344, -776), (344, -776)):
        add_ghost(f"forge pier {px} {py}", (px - 10, py - 10, 32, px + 10, py + 10, 208), AGED_STONE)
    # 9. Herbary Pavilion shingle roof + corner oak posts
    world.append(M.prism("herbary roof", [(-28, 224), (204, 224), (88, 308)], "x", -1280, -640, ROOF, ghost=True))
    for px, py in ((-1272, -8), (-648, -8), (-1272, 184), (-648, 184)):
        add_ghost(f"herbary post {px} {py}", (px - 8, py - 8, 64, px + 8, py + 8, 224), DARK_WOOD)
    # 10. Toll Yard South Gatehouse slate roof + corner stone piers
    world.append(M.prism("toll gatehouse roof", [(-524, 256), (-340, 256), (-432, 348)], "x", -256, 256, ROOF, ghost=True))
    for px, py in ((-248, -360), (248, -360)):
        add_ghost(f"gatehouse pier {px} {py}", (px - 10, py - 10, 64, px + 10, py + 10, 256), AGED_STONE)

    # --- 6. All 13 Doors (11 buyable zombie_debris + 2 power electric_door) -----------------
    for d in L.DOORS:
        name = f"door_{d.n}"
        across = (d.x2 - d.x1) > (d.y2 - d.y1)
        span = (d.x2 - d.x1) if across else (d.y2 - d.y1)
        mid = ((d.y1 + d.y2) / 2) if across else ((d.x1 + d.x2) / 2)
        base_z = d.z

        def put_bar(a0, a1, z0, z1, half):
            if across:
                return (d.x1 + a0, mid - half, base_z + z0, d.x1 + a1, mid + half, base_z + z1)
            return (mid - half, d.y1 + a0, base_z + z0, mid + half, d.y1 + a1, base_z + z1)

        vis = []
        if d.cost > 0:
            vis.append(M.block(f"{name} lower", put_bar(16, span - 16, 4, 60, 6), DARK_WOOD))
            vis.append(M.block(f"{name} upper", put_bar(16, span - 16, 86, 176, 6), DARK_WOOD))
            vis.append(M.block(f"{name} band low", put_bar(16, span - 16, 26, 36, 8), IRON))
            vis.append(M.block(f"{name} band hi", put_bar(16, span - 16, 128, 138, 8), IRON))
            vis.append(M.block(f"{name} post 0", put_bar(0, 16, 0, 192, 10), DARK_WOOD))
            vis.append(M.block(f"{name} post 1", put_bar(span - 16, span, 0, 192, 10), DARK_WOOD))
            solid_keys = {"DYNAMICPATH": 1, "targetname": name, "shadow_casting": 1, "spawnflags": 1}
            trig_keys = {
                "script_flag": f"{name}_open",
                "target": name,
                "targetname": "zombie_debris",
                "zombie_cost": d.cost,
                "cursorhint": "HINT_ACTIVATE",
            }
        else:
            vis.append(M.block(f"{name} bot beam", put_bar(0, span, 0, 16, 8), IRON))
            vis.append(M.block(f"{name} top beam", put_bar(0, span, 176, 200, 8), IRON))
            for off in (12, 36, 60, 128, 152, 176):
                vis.append(M.block(f"{name} bar {off}", put_bar(off - 4, off + 4, 16, 176, 5), IRON))
            solid_keys = {"DYNAMICPATH": 1, "targetname": name, "shadow_casting": 1, "spawnflags": 1, "script_vector": "0 0 224"}
            trig_keys = {
                "script_flag": f"{name}_open",
                "script_noteworthy": "electric_door",
                "target": name,
                "targetname": "zombie_door",
                "zombie_cost": 0,
                "cursorhint": "HINT_ACTIVATE",
            }

        thing("script_brushmodel", f"{name} visual", vis, **solid_keys)
        clip_box = (d.x1, d.y1, base_z, d.x2, d.y2, base_z + 260)
        thing("script_brushmodel", f"{name} clip", [M.block(f"{name} clip", clip_box, CLIP)], script_noteworthy="clip", **solid_keys)

        if across:
            trig_box = (d.x1, d.y1 - REACH, base_z, d.x2, d.y2 + REACH, base_z + 146)
        else:
            trig_box = (d.x1 - REACH, d.y1, base_z, d.x2 + REACH, d.y2, base_z + 146)
        thing("trigger_use", name, [M.block(f"{name} trigger", trig_box, "trigger")], **trig_keys)

    # --- 7. Zones (one info_volume entity per zone), 44 Zombie Risers & Co-op Respawns -----
    red = {"_color": "1 0 0"}
    for z in L.ZONES:
        vol_polys = list(L.ZONE_POLYS[z.key]) + [L.rect_poly(d.x1, d.y1, d.x2, d.y2) for d in L.DOORS if d.a == z.key]
        vol_blocks = [
            _poly_prism(f"{z.key} vol {idx}", poly, -64, 600, "volume", "volume", "volume", ghost=False)
            for idx, poly in enumerate(vol_polys)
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

    # --- 9. Reflection Probes & Warm Interior Lights ---------------------------------------
    for z in L.ZONES:
        hx, hy = L.home_of(z.key)
        thing(
            "reflection_probe",
            f"probe {z.key}",
            origin=f"{hx} {hy} {z.z + 128}",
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
        ("hall N", 496, 1136, 260, 8, 580),
        ("hall E", 928, 624, 260, 8, 560),
        ("chapel nave", -448, 1136, 260, 7, 560),
        ("chapel cloister", -960, 400, 240, 6, 480),
        ("stables barn", 960, -768, 160, 6, 480),
        ("stables coach", 960, -32, 160, 6, 480),
        ("forge foundry", 0, -944, 160, 7, 540),
        ("herbary pavilion", -928, 88, 160, 6, 460),
        ("toll gatehouse", 0, -432, 180, 6, 460),
        ("crypt N", -1584, 544, 140, 6, 480),
        ("crypt mid", -1648, 0, 140, 7, 520),
        ("crypt S", -1584, -544, 140, 6, 480),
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


# --- Automated Checks (2D SAT Polygon Overlap + Door Raycast + Zone Script) ----------------

UNSEEN = {CLIP, HIDDEN, "clip_slick", "trigger", "volume"}


def polys_overlap(a, b, eps=-0.25):
    """Return True if two 2D convex polygons have overlapping interiors (SAT test)."""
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
        for corners, textures in M.blocks_of(e):
            brush_count += 1
            if not corners:
                problems.append(f"Empty brush in {k['classname']}")
                continue
            box = M.bounds(corners)
            if min(box[n + 3] - box[n] for n in range(3)) < 0.5:
                problems.append(f"Zero-thickness brush in {k['classname']}: {box}")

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
    low, high = -160, 1568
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
        elif k.get("targetname") == "intermission":
            e = M.with_keys(e, {"origin": "0 -448 260", "angles": "0 90 0"})
        elif k.get("targetname") == "intermission_b":
            e = M.with_keys(e, {"origin": "0 640 420", "angles": "0 90 0"})
        out.append(e)

    if not has_blocks:
        out.append(M.entity("castle blocks", {
            "classname": "misc_prefab",
            "angles": "0 0 0",
            "model": f"_prefabs/zm/{NAME}/blocks.map",
            "origin": "0 0 0",
        }))
    return M.document(out, header)


def main():
    l_probs, _ = L.check()
    if l_probs:
        sys.exit("layout.py checks failed:\n  " + "\n  ".join(l_probs))

    blocks_text, solid_polys = build()
    problems, brush_count = check(blocks_text, solid_polys)
    if problems:
        sys.exit("GREYBOX PROBLEMS (nothing written):\n  " + "\n  ".join(problems))

    BLOCKS.parent.mkdir(parents=True, exist_ok=True)
    BLOCKS.write_text(blocks_text, encoding="utf-8", newline="\n")
    print(f"Wrote {BLOCKS.relative_to(L.ROOT)} ({brush_count} brushes, 0 problems)")

    if "setup" in sys.argv:
        if not MAIN.exists():
            sys.exit(f"Missing {MAIN.relative_to(L.ROOT)}. Run sync.ps1 import first.")
        main_text = setup(MAIN.read_text(encoding="utf-8"))
        MAIN.write_text(main_text, encoding="utf-8", newline="\n")
        print(f"Updated {MAIN.relative_to(L.ROOT)} with sealed sky, volumes, spawns, and blocks.map")


if __name__ == "__main__":
    main()
