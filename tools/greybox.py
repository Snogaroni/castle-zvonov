"""Build the playable Black Ops III greybox .map files from tools/layout.py.

  py tools/greybox.py         writes map/prefabs/blocks.map
  py tools/greybox.py setup   also updates map/zm_zvonov.map with a sealed sky,
                              sun/umbra volumes, starts, and blocks.map (idempotent)

Uses 100% stock BO3 T7 aged medieval brick/stone materials and _prefabs/zm/zm_core prefabs.
Runs strict geometry, overlap, door-trigger line-of-sight, spawn, item, and GSC checks
before writing anything.
"""
import sys
from math import atan2, cos, degrees, hypot, radians, sin

import layout as L
import mapfile as M

NAME = "zm_zvonov"
BLOCKS = L.ROOT / "map" / "prefabs" / "blocks.map"
MAIN = L.ROOT / "map" / f"{NAME}.map"
SCRIPT = L.ROOT / "usermap" / "scripts" / "zm" / f"{NAME}.gsc"

# Stock BO3 aged medieval materials (verified in texture_assets/t7_brick, t7_rock, t7_stone.gdt)
HIDDEN = "caulk"
CLIP = "clip"
STONE = ("t7_rock_wall_grouted", 128)
OLD_BRICK = ("t7_brick_irregular_worn_02", 96)
AGED_BRICK = ("t7_brick_worn_heavy_grout_brown", 96)
MOSS_STONE = ("t7_brick_rock_wall_moss_01", 128)
COBBLE = ("t7_stone_cobblestone_01", 96)
FLAGSTONE = ("t7_stone_flagstone_floor", 96)
PLASTER = ("t7_plaster_smooth_light_01", 128)
WOOD = ("t7_wood_planks_rustic", 64)
DARK_WOOD = ("t7_wood_worn_darker_brown", 64)
ROOF = ("t7_stone_slate_roof_tile_01", 96)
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

# 6 stock wall guns placed 1.5 units off flat walls
WALL_GUNS = [
    ("RK5", "pistol_burst", "start_zone", -576, -400, 0),
    ("KRM-262", "shotgun_pump", "stable_zone", 1280, -1088, 180),
    ("Kuda", "smg_standard", "garden_zone", -640, 0, 180),
    ("Vesper", "smg_fastfire", "forge_zone", 0, -704, 270),
    ("KN-44", "ar_standard", "ward_zone", 0, 1216, 270),
    ("M8A7", "ar_marksman", "hall_zone", 832, 768, 90),
]

POWER_SWITCH_POS = (0, -1528, 32, 180)  # north side of Forge waterwheel trough, facing north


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
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    world.append(M.prism(f"{name} roof ew", [(x1, z_base), (x2, z_base), (cx, z_base + peak_h)], "y", y1, y2, paint, ghost=True))
    world.append(M.prism(f"{name} roof ns", [(y1, z_base), (y2, z_base), (cy, z_base + peak_h)], "x", x1, x2, paint, ghost=True))


def _corner_tower(world, name, cx, cy, z1, z2, half=96, roof_h=170, body_mat=STONE):
    world.append(M.block(f"{name} body", (cx - half, cy - half, z1, cx + half, cy + half, z2), (body_mat, body_mat, HIDDEN), ghost=True))
    world.append(M.block(f"{name} crown", (cx - half - 8, cy - half - 8, z2, cx + half + 8, cy + half + 8, z2 + 20), (OLD_BRICK, OLD_BRICK, HIDDEN), ghost=True))
    _pyramid_roof(world, name, cx - half - 14, cy - half - 14, cx + half + 14, cy + half + 14, z2 + 20, roof_h, ROOF)


def build():
    world, things = [], []
    solid_boxes = []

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
        side_mat = MOSS_STONE if zkey in ("ditch_zone", "crypt_zone") else STONE
        add_solid(f"floor {zkey} {x1} {y1}", (x1, y1, -32, x2, y2, z), (mat, side_mat, HIDDEN))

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
            add_solid(f"stair {st.name} {k}", box, (FLAGSTONE, STONE, HIDDEN))

    # --- 2. Walls, Crenellations & Parapet Clip (both sides of narrow Wall Walk!) ----------
    for w in L.WALLS:
        if "Crypt" in w.name or "Ditch" in w.name:
            paint = MOSS_STONE
        elif w.kind in ("curtain", "parapet"):
            paint = STONE
        elif w.kind == "rail":
            paint = AGED_BRICK
        else:
            paint = OLD_BRICK
        z1 = w.z1
        if w.kind == "rail":
            fz = L.floor_at((w.x1 + w.x2) / 2, (w.y1 + w.y2) / 2)
            if fz is not None:
                z1 = max(z1, fz)
        add_solid(f"wall {w.name} {w.x1} {w.y1}", (w.x1, w.y1, z1, w.x2, w.y2, w.z2), (paint, paint, HIDDEN))
        if w.kind == "parapet":
            # Clip above waist-high parapet so players see out both ways but cannot fall/jump out
            world.append(M.block(f"parapet clip {w.name} {w.x1} {w.y1}", (w.x1, w.y1, w.z2, w.x2, w.y2, CLIP_TOP), CLIP))
            if w.x2 - w.x1 > w.y2 - w.y1:
                _merlons_h(world, f"{w.name} {w.x1}", w.x1, w.x2, w.y1, w.y2, w.z2, step_w=72, h=28, paint=STONE)
            else:
                _merlons_v(world, f"{w.name} {w.y1}", w.x1, w.x2, w.y1, w.y2, w.z2, step_w=72, h=28, paint=STONE)
        elif w.kind == "curtain":
            if w.x2 - w.x1 > w.y2 - w.y1:
                _merlons_h(world, f"{w.name} {w.x1}", w.x1, w.x2, w.y1, w.y2, w.z2, step_w=96, h=30, paint=STONE)
            else:
                _merlons_v(world, f"{w.name} {w.y1}", w.x1, w.x2, w.y1, w.y2, w.z2, step_w=96, h=30, paint=STONE)

    # --- 3. Door Archways ------------------------------------------------------------------
    for d in L.DOORS:
        z_top = 352 if d.n in (1, 2, 3, 4, 5, 9, 10, 11, 12) else (320 if d.n in (6, 7, 13) else 288)
        clear_top = d.z + 216
        if z_top > clear_top:
            add_solid(f"arch {d.n}", (d.x1, d.y1, clear_top, d.x2, d.y2, z_top), (OLD_BRICK, OLD_BRICK, OLD_BRICK))

    # Jammed Main Gatehouse decoration on south Toll Yard wall
    add_ghost("main gate wood", (-96, -642, 64, 96, -632, 256), DARK_WOOD)
    add_ghost("main gate lintel", (-108, -650, 256, 108, -626, 282), OLD_BRICK)

    # --- 4. Corner Bastion Towers ----------------------------------------------------------
    _corner_tower(world, "NW tower", -1376, 1888, -32, 430, half=96, roof_h=175, body_mat=STONE)
    _corner_tower(world, "NE tower", 1376, 1888, -32, 450, half=100, roof_h=185, body_mat=STONE)
    _corner_tower(world, "SE tower", 1376, -1760, -32, 390, half=96, roof_h=165, body_mat=AGED_BRICK)
    _corner_tower(world, "SW tower", -1376, -1760, -32, 370, half=92, roof_h=155, body_mat=MOSS_STONE)
    _corner_tower(world, "Crypt NW turret", -1952, 1120, -32, 340, half=76, roof_h=130, body_mat=MOSS_STONE)
    _corner_tower(world, "Crypt SW turret", -1952, -1248, -32, 340, half=76, roof_h=130, body_mat=MOSS_STONE)

    # --- 5. Landmarks & Playable Structures ------------------------------------------------
    for b in L.STRUCTURES:
        if b.kind == "hoist_pad":
            add_ghost(b.name, (b.x1, b.y1, b.z1, b.x2, b.y2, b.z2), DARK_WOOD)
            continue

        if b.kind == "bell_tower":
            add_solid("bell tower plinth", (b.x1, b.y1, b.z1, b.x2, b.y2, b.z1 + 88), (MOSS_STONE, MOSS_STONE, HIDDEN))
            add_solid("bell tower shaft", (b.x1, b.y1, b.z1 + 88, b.x2, b.y2, 504), (STONE, STONE, HIDDEN))
            for px in (b.x1 + 8, b.x2 - 48):
                for py in (b.y1 + 8, b.y2 - 48):
                    add_ghost(f"belfry pier {px} {py}", (px, py, 504, px + 40, py + 40, 616), OLD_BRICK)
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
            "well": MOSS_STONE,
            "herb_bed": GRASS,
            "smithy": OLD_BRICK,
            "waterwheel": DARK_WOOD,
            "ruin": MOSS_STONE,
            "table": WOOD,
            "inner_wall": PLASTER,
            "counter": DARK_WOOD,
            "turret": OLD_BRICK,
            "chapel_wall": OLD_BRICK,
            "altar": OLD_BRICK,
            "gravestone": MOSS_STONE,
            "tomb": MOSS_STONE,
            "pillar": AGED_BRICK,
        }.get(b.kind, STONE)
        add_solid(b.name, (b.x1, b.y1, b.z1, b.x2, b.y2, b.z2), (paint, paint, HIDDEN))

        if b.kind == "booth":
            world.append(M.prism("booth roof", [(b.y1 - 12, b.z2), (b.y2 + 12, b.z2), ((b.y1 + b.y2) / 2, b.z2 + 52)], "x", b.x1 - 8, b.x2 + 8, ROOF, ghost=True))
        elif b.kind == "smithy":
            add_ghost("smithy chimney", (b.x1 + 24, b.y1 + 88, b.z2, b.x1 + 112, b.y2 - 88, b.z2 + 152), AGED_BRICK)
            world.append(M.prism("smithy roof", [(b.y1 - 16, b.z2 + 32), (b.y2 + 16, b.z2 + 32), ((b.y1 + b.y2) / 2, b.z2 + 104)], "x", b.x1 - 12, b.x2 + 12, ROOF, ghost=True))
        elif b.kind == "waterwheel":
            cx = (b.x1 + b.x2) / 2
            add_ghost("water channel", (b.x1 + 32, b.y1 + 16, b.z2, b.x2 - 32, b.y2 - 16, b.z2 + 4), WATER)
            add_ghost("wheel rim", (cx - 16, b.y1 + 18, b.z1 + 128, cx + 16, b.y2 - 18, b.z2 + 76), DARK_WOOD)
        elif b.kind == "turret":
            _pyramid_roof(world, "turret roof", b.x1 - 12, b.y1 - 12, b.x2 + 12, b.y2 + 12, b.z2, 92, ROOF)

    # Non-colliding slate roofs over Stables Barn, Chapel North Nave, Great Hall L-wings & Crypt vault ribs
    world.append(M.prism("stables roof", [(784, 208), (1136, 208), (960, 300)], "y", -1488, -880, ROOF, ghost=True))
    world.append(M.prism("chapel roof", [(1264, 384), (1808, 384), (1536, 512)], "x", -656, -16, ROOF, ghost=True))
    world.append(M.prism("hall north roof", [(1264, 416), (1808, 416), (1536, 552)], "x", 16, 1296, ROOF, ghost=True))
    world.append(M.prism("hall east roof", [(624, 416), (1296, 416), (960, 544)], "y", 752, 1296, ROOF, ghost=True))
    for ry in range(-960, 960, 320):
        add_ghost(f"crypt rib {ry}", (-1856, ry - 20, 224, -1344, ry + 20, 248), MOSS_STONE)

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
            add_solid(f"{chest} pedestal", ped, (DARK_WOOD, DARK_WOOD, HIDDEN))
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
        ("hall N", 640, 1536, 260, 8, 600),
        ("hall E", 960, 1024, 260, 8, 520),
        ("chapel nave", -336, 1536, 260, 7, 520),
        ("stables barn", 960, -1184, 160, 6, 480),
        ("forge smithy", 0, -1440, 150, 7, 520),
        ("crypt N", -1600, 600, 140, 6, 520),
        ("crypt mid", -1600, 0, 140, 7, 560),
        ("crypt S", -1600, -640, 140, 6, 520),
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


# --- Automated Checks ----------------------------------------------------------------------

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

    for i, (na, a) in enumerate(solid_boxes):
        for nb, b in solid_boxes[i + 1:]:
            if all(a[k] < b[k + 3] - 0.01 and b[k] < a[k + 3] - 0.01 for k in range(3)):
                problems.append(f"Overlapping solid brushes: {na} {a} and {nb} {b}")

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
    x1, y1, x2, y2 = -2080, -1888, 1600, 2016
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
            e = M.with_keys(e, {"origin": "0 -560 260", "angles": "0 90 0"})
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
