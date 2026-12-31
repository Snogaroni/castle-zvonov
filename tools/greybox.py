"""Build the playable Black Ops III greybox .map files from tools/layout.py.

  py tools/greybox.py         writes map/prefabs/blocks.map
  py tools/greybox.py setup   also replaces the template test room in map/zm_zvonov.map
                              with a big sealed sky, sun/umbra volumes, starts, and blocks.map

Uses 100% stock BO3 T7 materials and _prefabs/zm/zm_core prefabs so zero custom GDTs
are required. Runs strict geometry, overlap, door-trigger line-of-sight, spawn, item,
and GSC zone checks before writing anything.
"""
import sys
from math import atan2, cos, degrees, hypot, radians, sin

import layout as L
import mapfile as M

NAME = "zm_zvonov"
BLOCKS = L.ROOT / "map" / "prefabs" / "blocks.map"
MAIN = L.ROOT / "map" / f"{NAME}.map"
SCRIPT = L.ROOT / "usermap" / "scripts" / "zm" / f"{NAME}.gsc"

# Stock BO3 materials
HIDDEN = "caulk"
CLIP = "clip"
STONE = ("t7_concrete_bare_weathered_01", 128)
BRICK = ("t7_brick_worn_dirty_red", 64)
PLASTER = ("t7_plaster_smooth_light_01", 128)
WOOD = ("t7_wood_planks_rustic", 64)
DARK_WOOD = ("t7_wood_worn_darker_brown", 64)
ROOF = ("t7_rubber_roof_granular", 128)
DIRT = ("t7_dirt_rocky_02", 128)
GRASS = ("t7_grass_lawn_medium_small_green_vibrant", 128)
IRON = ("t7_metal_bare_iron_matte", 64)
WATER = ("t7_water_pond", 128)

CORE = "_prefabs/zm/zm_core/{}.map"
REACH = 48  # trigger stick-out on both sides of a door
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

# 6 stock wall guns (name, prefab piece, zone, x, y, yaw facing into room)
WALL_GUNS = [
    ("RK5", "pistol_burst", "start_zone", -384, -240, 0),
    ("KRM-262", "shotgun_pump", "stable_zone", 1920, -1200, 180),
    ("Kuda", "smg_standard", "garden_zone", -448, 384, 180),
    ("Vesper", "smg_fastfire", "forge_zone", 224, -640, 270),
    ("KN-44", "ar_standard", "ward_zone", 224, 1920, 270),
    ("M8A7", "ar_marksman", "hall_zone", 1344, 704, 90),
]

POWER_SWITCH_POS = (224, -1656, 32, 180)  # north side of Forge waterwheel trough, facing north


def facing(x, y, to):
    return round(degrees(atan2(to[1] - y, to[0] - x))) % 360


def step(yaw):
    return round(cos(radians(yaw))), round(sin(radians(yaw)))


def zone_floor_mat(zkey):
    return {
        "start_zone": STONE,
        "stable_zone": DIRT,
        "garden_zone": GRASS,
        "forge_zone": STONE,
        "ditch_zone": DIRT,
        "ward_zone": STONE,
        "hall_zone": WOOD,
        "wall_zone": STONE,
        "chapel_zone": GRASS,
        "crypt_zone": STONE,
    }[zkey]


def _merlons_h(world, name, x1, x2, y1, y2, z_top, step_w=84, h=30, paint=STONE):
    x = x1 + 8
    while x + 36 <= x2:
        world.append(M.block(f"{name} merlon {x}", (x, y1, z_top, min(x + 42, x2), y2, z_top + h), (paint, paint, HIDDEN)))
        x += step_w


def _merlons_v(world, name, x1, x2, y1, y2, z_top, step_w=84, h=30, paint=STONE):
    y = y1 + 8
    while y + 36 <= y2:
        world.append(M.block(f"{name} merlon {y}", (x1, y, z_top, x2, min(y + 42, y2), z_top + h), (paint, paint, HIDDEN)))
        y += step_w


def _pyramid_roof(world, name, x1, y1, x2, y2, z_base, peak_h, paint=ROOF):
    """Four non-colliding sloped roof panels meeting at a peak."""
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    peak = (cx, cy, z_base + peak_h)
    corners = [(x1, y1, z_base), (x2, y1, z_base), (x2, y2, z_base), (x1, y2, z_base)]
    # Build two crossed triangular prisms (ghost=True) for a clean 4-sided pitched roof silhouette
    world.append(M.prism(f"{name} roof ew", [(x1, z_base), (x2, z_base), (cx, z_base + peak_h)], "y", y1, y2, paint, ghost=True))
    world.append(M.prism(f"{name} roof ns", [(y1, z_base), (y2, z_base), (cy, z_base + peak_h)], "x", x1, x2, paint, ghost=True))


def _corner_tower(world, name, cx, cy, z1, z2, half=96, roof_h=170):
    """Square masonry corner bastion tower placed strictly outside curtain walls (ghost=True visual)."""
    world.append(M.block(f"{name} body", (cx - half, cy - half, z1, cx + half, cy + half, z2), (STONE, STONE, HIDDEN), ghost=True))
    world.append(M.block(f"{name} crown", (cx - half - 8, cy - half - 8, z2, cx + half + 8, cy + half + 8, z2 + 20), (STONE, STONE, HIDDEN), ghost=True))
    _pyramid_roof(world, name, cx - half - 14, cy - half - 14, cx + half + 14, cy + half + 14, z2 + 20, roof_h, ROOF)


def build():
    world, things = [], []
    solid_boxes = []  # track solid worldspawn boxes for overlap checks

    def add_solid(name, box, paint):
        world.append(M.block(name, box, paint))
        if CLIP not in (paint if isinstance(paint, (list, tuple)) else (paint,)):
            solid_boxes.append((name, box))

    def add_ghost(name, box, paint):
        world.append(M.block(name, box, paint, ghost=True))

    def thing(kind, _name, blocks=(), **keys):
        things.append(M.entity(f"{kind} {_name}", {"classname": kind, **keys}, blocks))

    def piece(name, file, x, y, z, turn, **keys):
        thing("misc_prefab", name, angles=f"0 {turn % 360:g} 0", model=CORE.format(file), origin=f"{x:g} {y:g} {z:g}", **keys)

    # --- 1. Non-overlapping Floors & Smooth Subdivided Stairs (8 rise x 16 tread) ----------
    for x1, y1, x2, y2, z, zkey, is_stair in L.FLOOR_SLABS:
        if is_stair:
            continue
        mat = zone_floor_mat(zkey)
        add_solid(f"floor {zkey} {x1} {y1}", (x1, y1, -32, x2, y2, z), (mat, STONE, HIDDEN))

    for st in L.STAIRS:
        sub_n = st.steps * 2
        for k in range(sub_n):
            # Two 8-unit half-steps per 16-unit step for smooth cod2map64 navmesh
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
            else:  # W
                d = (st.x2 - st.x1) / sub_n
                box = (st.x2 - (k + 1) * d, st.y1, -32, st.x2 - k * d, st.y2, z_top)
            add_solid(f"stair {st.name} {k}", box, (STONE, STONE, HIDDEN))

    # --- 2. Perimeter & Divider Walls + Crenellations + Parapet Clip -----------------------
    for w in L.WALLS:
        paint = STONE if w.kind in ("curtain", "parapet", "rail") else (PLASTER if w.kind == "bastion" else BRICK)
        # Trim exact corner overlaps cleanly so no two solid worldspawn brushes intersect in BO3
        pieces = [(w.x1, w.y1, w.z1, w.x2, w.y2, w.z2)]
        if w.kind == "rail":
            fz = L.floor_at((w.x1 + w.x2) / 2, (w.y1 + w.y2) / 2) or w.z1
            pieces = [(w.x1, w.y1, max(w.z1, fz), w.x2, w.y2, w.z2)]
        elif w.name in ("Crypt north wall", "Crypt south wall"):
            pieces = [(w.x1, w.y1, w.z1, -1408, w.y2, w.z2)]
        elif w.name == "South inner divider" and w.x1 < -384 and w.x2 > -448:
            pieces = [
                (w.x1, w.y1, w.z1, -448, w.y2, w.z2),
                (-384, w.y1, w.z1, w.x2, w.y2, w.z2),
            ]
        elif w.name == "North inner divider":
            segs = []
            cur = w.x1
            for cx1, cx2 in ((-448, -384), (832, 896)):
                if cur < cx1 < w.x2:
                    segs.append((cur, w.y1, w.z1, cx1, w.y2, w.z2))
                    cur = max(cur, cx2)
                elif cx1 <= cur < cx2:
                    cur = cx2
            if cur < w.x2:
                segs.append((cur, w.y1, w.z1, w.x2, w.y2, w.z2))
            pieces = segs
        for idx, box in enumerate(pieces):
            add_solid(f"wall {w.name} {box[0]} {box[1]} {idx}", box, (paint, paint, HIDDEN))
        if w.kind == "parapet":
            # Clip wall above waist-high parapet so players look over the valley but cannot jump out
            world.append(M.block(f"parapet clip {w.name}", (w.x1, w.y1, w.z2, w.x2, w.y2, CLIP_TOP), CLIP))
            _merlons_v(world, w.name, w.x1, w.x2, w.y1, w.y2, w.z2, step_w=84, h=28, paint=STONE)
        elif w.kind == "curtain":
            if w.x2 - w.x1 > w.y2 - w.y1:
                _merlons_h(world, w.name, w.x1, w.x2, w.y1, w.y2, w.z2, step_w=96, h=30, paint=STONE)
            else:
                _merlons_v(world, w.name, w.x1, w.x2, w.y1, w.y2, w.z2, step_w=96, h=30, paint=STONE)
        elif w.kind == "bastion" and w.x1 == 896:
            # Pitched shingle roof over the solar/bastion wing (ghost)
            world.append(M.prism("bastion roof", [(880, w.z2), (1296, w.z2), (1088, w.z2 + 116)], "y", -16, 656, ROOF, ghost=True))

    # --- 3. Door Archways (overhead masonry lintels above z+216) ---------------------------
    for d in L.DOORS:
        z_top = 352 if d.n in (1, 2, 3, 4, 5, 9, 10, 11, 12) else (320 if d.n in (6, 7, 13) else 288)
        clear_top = d.z + 216
        if z_top > clear_top:
            add_solid(f"arch {d.n}", (d.x1, d.y1, clear_top, d.x2, d.y2, z_top), (BRICK, BRICK, BRICK))

    # Jammed Main Gatehouse decoration on south Toll Yard wall (visual ghost)
    add_ghost("main gate wood", (128, -578, 64, 320, -568, 256), DARK_WOOD)
    add_ghost("main gate lintel", (116, -586, 256, 332, -562, 282), BRICK)

    # --- 4. Corner Bastion Towers (visual silhouettes around perimeter) --------------------
    _corner_tower(world, "NW tower", -1440, 2016, -32, 430, half=96, roof_h=175)
    _corner_tower(world, "NE tower", 2016, 2016, -32, 450, half=100, roof_h=185)
    _corner_tower(world, "SE tower", 2016, -1888, -32, 390, half=96, roof_h=165)
    _corner_tower(world, "SW tower", -1440, -1888, -32, 370, half=92, roof_h=155)
    _corner_tower(world, "Crypt NW turret", -2208, 1248, -32, 340, half=76, roof_h=130)
    _corner_tower(world, "Crypt SW turret", -2208, -1248, -32, 340, half=76, roof_h=130)

    # --- 5. Landmarks & Playable Structures ------------------------------------------------
    for b in L.STRUCTURES:
        if b.kind == "hoist_pad":
            add_ghost(b.name, (b.x1, b.y1, b.z1, b.x2, b.y2, b.z2), DARK_WOOD)
            continue

        if b.kind == "bell_tower":
            # Iconic Castle Zvonov Bell Tower (solid shaft up to z=504, open belfry, spire to z=760!)
            add_solid("bell tower plinth", (b.x1, b.y1, b.z1, b.x2, b.y2, b.z1 + 88), (STONE, STONE, HIDDEN))
            add_solid("bell tower shaft", (b.x1, b.y1, b.z1 + 88, b.x2, b.y2, 504), (STONE, STONE, HIDDEN))
            # Open belfry corner piers (ghost above player reach)
            for px in (b.x1 + 8, b.x2 - 48):
                for py in (b.y1 + 8, b.y2 - 48):
                    add_ghost(f"belfry pier {px} {py}", (px, py, 504, px + 40, py + 40, 616), STONE)
            # Hanging bronze bell silhouette inside belfry
            cx, cy = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
            add_ghost("bell body", (cx - 34, cy - 34, 536, cx + 34, cy + 34, 594), ("t7_metal_paint_rust_brown", 64))
            add_ghost("bell rope", (cx - 3, cy - 3, 280, cx + 3, cy + 3, 536), WOOD)
            _pyramid_roof(world, "bell spire", b.x1 - 24, b.y1 - 24, b.x2 + 24, b.y2 + 24, 616, 144, ROOF)
            continue

        paint = {
            "cart": WOOD,
            "booth": PLASTER,
            "stable_wall": WOOD,
            "wagon": DARK_WOOD,
            "well": STONE,
            "herb_bed": GRASS,
            "smithy": BRICK,
            "waterwheel": DARK_WOOD,
            "ruin": STONE,
            "table": WOOD,
            "inner_wall": PLASTER,
            "counter": DARK_WOOD,
            "turret": STONE,
            "chapel_wall": PLASTER,
            "altar": STONE,
            "gravestone": STONE,
            "tomb": STONE,
            "pillar": STONE,
        }.get(b.kind, STONE)
        # Trim Chapel Nave corner overlaps
        bx1, by1, bz1, bx2, by2, bz2 = b.x1, b.y1, b.z1, b.x2, b.y2, b.z2
        if b.name == "Chapel N wall":
            bx1, bx2 = -896, -608
        elif b.name == "Chapel S wall E":
            bx2 = -608
        elif b.name == "Chapel W wall S":
            by1 = 1184
        add_solid(b.name, (bx1, by1, bz1, bx2, by2, bz2), (paint, paint, HIDDEN))

        # Extra non-colliding architectural caps / roofs
        if b.kind == "booth":
            world.append(M.prism("booth roof", [(b.y1 - 12, b.z2), (b.y2 + 12, b.z2), ((b.y1 + b.y2) / 2, b.z2 + 52)], "x", b.x1 - 8, b.x2 + 8, ROOF, ghost=True))
        elif b.kind == "smithy":
            add_ghost("smithy chimney", (b.x1 + 24, b.y1 + 88, b.z2, b.x1 + 112, b.y2 - 88, b.z2 + 152), BRICK)
            world.append(M.prism("smithy roof", [(b.y1 - 16, b.z2 + 32), (b.y2 + 16, b.z2 + 32), ((b.y1 + b.y2) / 2, b.z2 + 104)], "x", b.x1 - 12, b.x2 + 12, ROOF, ghost=True))
        elif b.kind == "waterwheel":
            cx = (b.x1 + b.x2) / 2
            add_ghost("water channel", (b.x1 + 32, b.y1 + 16, b.z2, b.x2 - 32, b.y2 - 16, b.z2 + 4), WATER)
            add_ghost("wheel rim", (cx - 16, b.y1 + 18, b.z1 + 128, cx + 16, b.y2 - 18, b.z2 + 76), DARK_WOOD)
        elif b.kind == "turret":
            _pyramid_roof(world, "turret roof", b.x1 - 12, b.y1 - 12, b.x2 + 12, b.y2 + 12, b.z2, 92, ROOF)

    # Extra non-colliding roofs over Great Hall, Stables Barn, Chapel Nave, and Crypt ribs
    world.append(M.prism("stables roof", [(1072, 208), (1488, 208), (1280, 304)], "y", -1552, -880, ROOF, ghost=True))
    world.append(M.prism("chapel roof", [(-944, 352), (-560, 352), (-752, 480)], "y", 1136, 1744, ROOF, ghost=True))
    world.append(M.prism("hall roof", [(880, 416), (1936, 416), (1408, 556)], "y", 688, 1936, ROOF, ghost=True))
    for ry in range(-960, 1080, 320):
        add_ghost(f"crypt rib {ry}", (-2112, ry - 20, 224, -1408, ry + 20, 248), STONE)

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
            # Heavy banded oak gate with OPEN horizontal sightline slot (60..86) so trigger center (73) is visible from BOTH sides!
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
            # Iron portcullis gate into Crypt (power-locked electric_door; raises 224 units straight up)
            vis.append(M.block(f"{name} bot beam", put_bar(0, span, 0, 16, 8), IRON))
            vis.append(M.block(f"{name} top beam", put_bar(0, span, 176, 200, 8), IRON))
            # Bars spaced asymmetrically around center (span/2 = 96) so center line-of-sight is 100% open!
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

    # --- 7. Zones (info_volume), 40 Zombie Risers & Co-op Respawns -------------------------
    red = {"_color": "1 0 0"}
    for z in L.ZONES:
        vol_rects = list(z.ground) + [(d.x1, d.y1, d.x2, d.y2) for d in L.DOORS if d.a == z.key]
        for r in vol_rects:
            thing(
                "info_volume",
                f"{z.key} {r}",
                [M.block(f"{z.key} {r}", (r[0], r[1], -64, r[2], r[3], 600), "volume")],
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
        # Co-op respawn points inside each zone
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
            # Solid 14-high pedestal under each mystery box
            if it.yaw in (0, 180):
                ped = (it.x - 18, it.y - 48, it.z, it.x + 18, it.y + 48, it.z + 14)
            else:
                ped = (it.x - 48, it.y - 18, it.z, it.x + 48, it.y + 18, it.z + 14)
            add_solid(f"{chest} pedestal", ped, (DARK_WOOD, DARK_WOOD, HIDDEN))
            world.append(M.block(f"{chest} clip", (ped[0], ped[1], it.z + 14, ped[3], ped[4], it.z + 144), CLIP))
            place = {"angles": f"0 {(it.yaw + 270) % 360} 0", "origin": f"{it.x} {it.y} {it.z + 14}"}
            thing("script_struct", chest, script_noteworthy=chest, targetname="treasure_chest_use", zombie_cost=950, **place)
            thing("zbarrier_zmcore_MagicBox", chest, script_noteworthy=f"{chest}_zbarrier", **place, **MAGIC_BOX)

    # Temporary stock power switch in the Forge
    px, py, pz, pyaw = POWER_SWITCH_POS
    piece("power_switch", "power_switch", px, py, pz, pyaw)

    # 6 stock wall guns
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
        ("hall W", 1200, 1120, 260, 8, 560),
        ("hall E", 1600, 1120, 260, 8, 560),
        ("hall kitchen", 1344, 1744, 240, 7, 480),
        ("chapel nave", -752, 1440, 260, 7, 480),
        ("stables barn", 1280, -1216, 160, 6, 480),
        ("forge smithy", 224, -1440, 150, 7, 520),
        ("crypt N", -1760, 640, 140, 6, 520),
        ("crypt mid", -1760, 0, 140, 7, 560),
        ("crypt S", -1760, -640, 140, 6, 520),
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
    return M.document([first, *things]), solid_boxes


# --- Automated Checks (run before writing any .map file) ------------------------------------

UNSEEN = {CLIP, HIDDEN, "clip_slick", "trigger", "volume"}


def sees(eye, spot, boxes):
    for b in boxes:
        near, far = 0.0, 1.0
        for k in range(3):
            way = spot[k] - eye[k]
            if abs(way) < 1e-9:
                if not b[k] < eye[k] < b[k + 3]:
                    break
                continue
            a, c = sorted(((b[k] - eye[k]) / way, (b[k + 3] - eye[k]) / way))
            near, far = max(near, a), min(far, c)
            if near >= far:
                break
        else:
            return False
    return True


def check_buttons(entities, keys):
    solid, middles, problems = [], {}, []
    for e, k in zip(entities, keys):
        if k["classname"] in ("worldspawn", "script_brushmodel"):
            solid += [M.bounds(c) for c, textures in M.blocks_of(e) if set(textures) - UNSEEN]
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
            # Check center and slight offsets on both sides
            ok = False
            for m in middles.get(f"door_{d.n}", []):
                spots = [(along + off, edge + side * back) for off in (-24, 0, 24) for back in (20, 34)]
                if all(clear(*(s if across else s[::-1]), d.z, m) for s in spots):
                    ok = True
                    break
            if not ok:
                problems.append(f"Door {d.n} trigger center is blocked from its {sname} side")
    return problems


def check(text, solid_boxes):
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

    # No two solid worldspawn boxes may overlap in 3D
    for i, (na, a) in enumerate(solid_boxes):
        for nb, b in solid_boxes[i + 1:]:
            if all(a[k] < b[k + 3] - 0.01 and b[k] < a[k + 3] - 0.01 for k in range(3)):
                problems.append(f"Overlapping solid brushes: {na} {a} and {nb} {b}")

    problems += check_buttons(entities, keys)

    # Confirm all 13 add_adjacent_zone lines exist in zm_zvonov.gsc
    script = SCRIPT.read_text(encoding="utf-8") if SCRIPT.exists() else ""
    for d in L.DOORS:
        line = f'zm_zonemgr::add_adjacent_zone( "{d.a}", "{d.b}", "door_{d.n}_open" );'
        if script and line not in script:
            problems.append(f"Missing in {SCRIPT.name}: {line}")

    return problems, brush_count


# --- Setup: wrap template main map around blocks.map --------------------------------------

def setup(text):
    header, entities = M.split(text)
    if f"{NAME}/blocks.map" in text:
        sys.exit("map/zm_zvonov.map already references blocks.map, so setup would duplicate it. Nothing was written.")

    x1, y1, x2, y2 = -2336, -2016, 2144, 2144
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
    # 8 clean open spawn points in Toll Yard (behind/beside Toll Cart, z=64)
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
    out = []
    for e in entities:
        k = M.keys_of(e)
        kind = k["classname"]
        if kind == "worldspawn":
            e = M.with_blocks(e, [M.block(f"sky {n}", box, "sky") for n, box in enumerate(sky)])
        elif kind in volumes:
            paint, inset, top = volumes[kind]
            e = M.with_blocks(e, [M.block(kind, (x1 + inset, y1 + inset, low + 32, x2 - inset, y2 - inset, top), paint)])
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
            e = M.with_keys(e, {"origin": "224 -480 260", "angles": "0 90 0"})
        elif k.get("targetname") == "intermission_b":
            e = M.with_keys(e, {"origin": "224 900 420", "angles": "0 90 0"})
        out.append(e)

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

    blocks_text, solid_boxes = build()
    problems, brush_count = check(blocks_text, solid_boxes)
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
