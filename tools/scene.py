"""What Castle Zvonov looks like in the walkable 3D browser preview.

tools/layout.py runs this when building docs/castle-3d.html. All gameplay positions,
floors, walls, stairs, doors, spawns, and items come from layout.py; this file adds
the medieval castle architecture, Bell Tower landmark, roofs, torches, props, signs,
and surrounding Bohemian hillside.
"""
import json
import random
import sys
from math import cos, pi, radians, sin

import layout as L

# Pattern IDs (match fragment shader in tools/walk.html)
(FLAT, SIDING, RIBBED, PLANKS, PLANKS_Y, GROUND, GRAVEL, ROOFING, GLASS,
 LEAVES, METAL, RUSTY, GLOW, WATER, STONE, PLYWOOD, BURNT, CHECK, BLINK,
 CLOTH, TWEED) = range(21)

# Aged medieval Bohemia brick & stone palette
LIMESTONE = "#837c70"
OLD_BRICK = "#785141"
AGED_BRICK = "#634c3c"
MOSS_STONE = "#5c5d4d"
STONE_DARK = "#59554c"
STONE_LIGHT = "#968e80"
PLASTER = "#b3a790"
OAK = "#563b26"
DARK_OAK = "#362518"
SHINGLE = "#423228"
SLATE = "#353c45"
IRON = "#2a2d32"
BRONZE = "#947338"
STRAW = "#bfa150"
GOLD = "#e0b548"
TORCH_GLOW = "#ff9d2e"
FORGE_GLOW = "#ff5c1a"
PAP_GLOW = "#9c5cff"


class Shapes(list):
    def box(self, x1, y1, z1, x2, y2, z2, colour, pattern=FLAT):
        if x2 > x1 and y2 > y1 and z2 > z1:
            self.append(["b", x1, y1, z1, x2, y2, z2, colour, pattern])
        return self

    def tube(self, x, y, z1, z2, r1, r2, colour, pattern=FLAT, sides=12):
        self.append(["c", x, y, z1, z2, r1, r2, colour, pattern, sides])
        return self

    def ball(self, x, y, z, rx, ry, rz, colour, pattern=FLAT):
        self.append(["s", x, y, z, rx, ry, rz, colour, pattern])
        return self

    def wheel(self, axis, x, y, z, r, w, colour, pattern=FLAT):
        self.append(["d", axis, x, y, z, r, w, colour, pattern])
        return self

    def slab(self, axis, a, b, outline, colour, pattern=FLAT):
        self.append(["e", axis, a, b, [list(p) for p in outline], colour, pattern])
        return self

    def hull(self, outline, levels, colour, pattern=FLAT):
        self.append(["h", [list(p) for p in outline], [list(v) for v in levels], colour, pattern])
        return self

    def rod(self, a, b, thick, colour, sag=0):
        self.append(["w", *a, *b, sag, thick, colour])
        return self


MODELS, FOOT = {}, {}


def model(name, foot=None):
    MODELS[name] = Shapes()
    if foot:
        FOOT[name] = foot
    return MODELS[name]


def make_props():
    m = model("barrel", (28, 28, 38))
    m.tube(0, 0, 0, 19, 11, 14, OAK, PLANKS, 10)
    m.tube(0, 0, 19, 38, 14, 11, OAK, PLANKS, 10)
    m.tube(0, 0, 7, 10, 12.6, 13, IRON, METAL, 10)
    m.tube(0, 0, 28, 31, 13, 12.6, IRON, METAL, 10)

    m = model("crate", (36, 36, 34))
    m.box(-18, -18, 0, 18, 18, 34, OAK, PLANKS)
    for z in (0, 31):
        m.box(-19, -19, z, 19, 19, z + 3, DARK_OAK)
    for x in (-19, 16):
        for y in (-19, 16):
            m.box(x, y, 0, x + 3, y + 3, 34, DARK_OAK)

    m = model("sack")
    m.ball(0, 0, 11, 10, 9, 12, "#9e8965", CLOTH)
    m.tube(0, 0, 18, 25, 6, 4, "#8a7552", CLOTH, 7)

    m = model("hay", (48, 32, 26))
    m.box(-24, -16, 0, 24, 16, 26, STRAW, PLANKS)
    for x in (-12, 12):
        m.box(x - 1, -16.5, 0, x + 1, 16.5, 26.5, "#6e5a36")

    m = model("brazier", (22, 22, 54))
    for k in range(3):
        a = k * 2 * pi / 3
        m.rod((cos(a) * 12, sin(a) * 12, 0), (cos(a) * 6, sin(a) * 6, 40), 2.5, IRON)
    m.tube(0, 0, 36, 48, 9, 13, IRON, METAL, 8)
    m.ball(0, 0, 49, 9, 9, 6, FORGE_GLOW, GLOW)
    m.tube(0, 0, 50, 62, 7, 1, TORCH_GLOW, GLOW, 6)

    m = model("beehive", (24, 24, 34))
    m.box(-12, -12, 0, 12, 12, 10, OAK, PLANKS)
    m.tube(0, 0, 10, 19, 11, 10, STRAW, FLAT, 10)
    m.tube(0, 0, 19, 27, 10, 7, "#b6994b", FLAT, 10)
    m.tube(0, 0, 27, 34, 7, 2, STRAW, FLAT, 8)

    m = model("headstone", (18, 8, 36))
    m.box(-9, -4, 0, 9, 4, 28, MOSS_STONE, STONE)
    m.tube(0, 0, 28, 36, 9, 5, MOSS_STONE, STONE, 6)

    m = model("cross")
    m.box(-3, -3, 0, 3, 3, 52, IRON, METAL)
    m.box(-16, -2.5, 34, 16, 2.5, 40, IRON, METAL)

    m = model("oak_tree")
    m.tube(0, 0, 0, 110, 18, 11, "#4a3828", BURNT, 8)
    m.ball(0, 0, 165, 78, 72, 62, "#8f4e22", LEAVES)
    m.ball(-42, 26, 148, 52, 48, 42, "#a86c28", LEAVES)
    m.ball(44, -22, 152, 54, 46, 44, "#6f5b28", LEAVES)
    m.ball(8, 14, 210, 56, 52, 42, "#b87a2e", LEAVES)

    m = model("pine")
    m.tube(0, 0, 0, 56, 12, 8, "#3e2e20", BURNT, 7)
    m.tube(0, 0, 48, 148, 66, 8, "#284028", LEAVES, 7)
    m.tube(0, 0, 108, 210, 54, 6, "#2f4a2e", LEAVES, 7)
    m.tube(0, 0, 168, 265, 38, 2, "#355332", LEAVES, 7)

    m = model("banner")
    m.box(-2, -16, 0, 2, 16, 4, DARK_OAK)
    m.box(-1.5, -14, -68, 1.5, 14, 0, "#7c2323", CLOTH)
    m.box(-1.8, -5, -52, 1.8, 5, -16, GOLD, FLAT)


def _merlons_h(world, x1, x2, y1, y2, z_top, step=72, h=28, col=LIMESTONE):
    x = x1
    while x + 28 < x2:
        world.box(x, y1, z_top, min(x + 40, x2), y2, z_top + h, col, STONE)
        x += step


def _merlons_v(world, x1, x2, y1, y2, z_top, step=72, h=28, col=LIMESTONE):
    y = y1
    while y + 28 < y2:
        world.box(x1, y, z_top, x2, min(y + 40, y2), z_top + h, col, STONE)
        y += step


def _corner_tower(world, cx, cy, z1, z2, r=96, roof_h=168, col=LIMESTONE, roof_col=SLATE):
    world.tube(cx, cy, z1, z2, r * 1.08, r, col, STONE, 12)
    world.tube(cx, cy, z2, z2 + 22, r * 1.12, r * 1.14, OLD_BRICK, STONE, 12)
    world.tube(cx, cy, z2 + 22, z2 + 22 + roof_h, r * 1.18, 4, roof_col, ROOFING, 12)
    world.tube(cx, cy, z2 + 22 + roof_h, z2 + 56 + roof_h, 3, 2, IRON, METAL, 6)
    for k in range(4):
        a = k * pi / 2 + pi / 4
        sx, sy = cx + cos(a) * (r + 1), cy + sin(a) * (r + 1)
        world.box(sx - 5, sy - 5, z2 - 96, sx + 5, sy + 5, z2 - 36, "#181715")


def _archway(world, d, z_top=352, col=OLD_BRICK):
    clear_top = d.z + 216
    if z_top > clear_top:
        world.box(d.x1, d.y1, clear_top, d.x2, d.y2, z_top, col, STONE)
    if d.x2 - d.x1 > d.y2 - d.y1:
        world.box(d.x1 - 12, d.y1 - 8, clear_top - 10, d.x2 + 12, d.y2 + 8, clear_top + 12, AGED_BRICK, STONE)
    else:
        world.box(d.x1 - 8, d.y1 - 12, clear_top - 10, d.x2 + 8, d.y2 + 12, clear_top + 12, AGED_BRICK, STONE)


def _gable_roof_y(world, x1, x2, y1, y2, z_base, peak_h, col=SHINGLE):
    mx = (x1 + x2) / 2
    world.slab(1, y1, y2, [(x1 - 14, z_base), (x2 + 14, z_base), (mx, z_base + peak_h)], col, ROOFING)


def _gable_roof_x(world, x1, x2, y1, y2, z_base, peak_h, col=SHINGLE):
    my = (y1 + y2) / 2
    world.slab(0, x1, x2, [(y1 - 14, z_base), (y2 + 14, z_base), (my, z_base + peak_h)], col, ROOFING)


def _perk_barrel(world, boards, labels, name, x, y, z, yaw):
    world.tube(x, y, z, z + 28, 17, 21, OAK, PLANKS, 10)
    world.tube(x, y, z + 28, z + 56, 21, 17, OAK, PLANKS, 10)
    world.tube(x, y, z + 10, z + 14, 19.5, 20, IRON, METAL, 10)
    world.tube(x, y, z + 42, z + 46, 20, 19.5, IRON, METAL, 10)
    world.box(x - 6, y - 6, z + 56, x + 6, y + 6, z + 86, DARK_OAK)
    a = radians(yaw)
    boards.append([f"perk:{name}", round(x + cos(a) * 22, 1), round(y + sin(a) * 22, 1), z + 68, yaw, 28, 38])
    labels.append([name, x, y, z + 110, 22, "#ffe8b0"])


def _mystery_trunk(world, boards, x, y, z, yaw):
    a = radians(yaw)
    dx, dy = cos(a), sin(a)
    hx = 34 if abs(dx) < abs(dy) else 18
    hy = 18 if abs(dx) < abs(dy) else 34
    world.box(x - hx, y - hy, z, x + hx, y + hy, z + 28, "#6b4728", PLANKS)
    world.box(x - hx - 1, y - hy - 1, z + 26, x + hx + 1, y + hy + 1, z + 33, IRON, METAL)
    world.box(x - hx * 0.8, y - hy * 0.8, z + 33, x + hx * 0.8, y + hy * 0.8, z + 36, GOLD, GLOW)
    boards.append(["box", round(x + dx * (hx + 2 if abs(dx) > abs(dy) else 0), 1),
                   round(y + dy * (hy + 2 if abs(dy) >= abs(dx) else 0), 1), z + 16, yaw, 50, 20])


def scene():
    rng = random.Random(1388)
    world, solids, place, boards, labels = Shapes(), [], [], [], []
    make_props()

    def put(name, x, y, z=0, yaw=None, tilt=0, bump=True, size=1):
        yaw = rng.randrange(360) if yaw is None else yaw
        place.append([name, round(x, 1), round(y, 1), round(z, 1), yaw, tilt, size])
        if bump and name in FOOT and tilt == 0:
            w, d, h = FOOT[name]
            c, s = abs(cos(radians(yaw))), abs(sin(radians(yaw)))
            a, b = (w * c + d * s) / 2 * size, (w * s + d * c) / 2 * size
            solids.append([x - a, y - b, z, x + a, y + b, z + h * size])

    def label(text, x, y, z, size=34, colour="#ffe8b0"):
        labels.append([text, round(x, 1), round(y, 1), round(z, 1), size, colour])

    # ---- Walkable Floors & Stairs ----------------------------------------------------------
    floor_solids = []
    zone_cols = {
        "start_zone": "#787062",     # worn cobbles
        "stable_zone": "#6c5b46",    # straw dirt
        "garden_zone": "#56683c",    # mossy grass
        "forge_zone": "#5c5048",     # soot flagstone
        "ditch_zone": "#544c40",     # muddy ditch
        "ward_zone": "#827a6c",      # courtyard cobbles
        "hall_zone": "#634b36",      # timber floorboards
        "wall_zone": "#847e74",      # battlement stone
        "chapel_zone": "#5a624b",    # graveyard moss
        "crypt_zone": "#4c4e54",     # crypt slate
    }
    for x1, y1, x2, y2, z, zkey, is_stair in L.FLOOR_SLABS:
        col = "#70685e" if is_stair else zone_cols[zkey]
        pat = STONE if (is_stair or zkey in ("start_zone", "ward_zone", "wall_zone", "crypt_zone", "forge_zone")) else (
            PLANKS if zkey == "hall_zone" else GROUND
        )
        world.box(x1, y1, -32, x2, y2, z, col, pat)
        fs = [x1, y1, -32, x2, y2, z]
        floor_solids.append(fs)
        solids.append(fs)

    # Chapel nave stone floor visual overlay
    world.box(-640, 1280, 127.6, -32, 1792, 128.4, "#6f6960", STONE)

    # ---- Perimeter & Zone-Divider Walls ----------------------------------------------------
    for w in L.WALLS:
        if w.kind == "parapet":
            world.box(w.x1, w.y1, w.z1, w.x2, w.y2, w.z2, LIMESTONE, STONE)
            if w.x2 - w.x1 > w.y2 - w.y1:
                _merlons_h(world, w.x1, w.x2, w.y1, w.y2, w.z2, step=72, h=28, col=STONE_LIGHT)
            else:
                _merlons_v(world, w.x1, w.x2, w.y1, w.y2, w.z2, step=72, h=28, col=STONE_LIGHT)
        elif w.kind == "rail":
            world.box(w.x1, w.y1, w.z1, w.x2, w.y2, w.z2, AGED_BRICK, STONE)
        else:
            col = LIMESTONE if w.kind == "curtain" else OLD_BRICK
            world.box(w.x1, w.y1, w.z1, w.x2, w.y2, w.z2, col, STONE)
            if w.kind == "curtain":
                if w.x2 - w.x1 > w.y2 - w.y1:
                    _merlons_h(world, w.x1, w.x2, w.y1, w.y2, w.z2, step=84, h=30, col=STONE_LIGHT)
                else:
                    _merlons_v(world, w.x1, w.x2, w.y1, w.y2, w.z2, step=84, h=30, col=STONE_LIGHT)
        solids.append([w.x1, w.y1, w.z1, w.x2, w.y2, w.z2])

    # ---- Corner Bastion Towers -------------------------------------------------------------
    _corner_tower(world, -1312, 1824, -32, 430, r=104, roof_h=175, col=LIMESTONE, roof_col=SLATE)
    _corner_tower(world, 1312, 1824, -32, 450, r=108, roof_h=185, col=LIMESTONE, roof_col=SLATE)
    _corner_tower(world, 1312, -1696, -32, 390, r=104, roof_h=168, col=AGED_BRICK, roof_col=SHINGLE)
    _corner_tower(world, -1312, -1696, -32, 370, r=100, roof_h=160, col=MOSS_STONE, roof_col=SHINGLE)
    _corner_tower(world, -1888, 1056, -32, 340, r=82, roof_h=128, col=MOSS_STONE, roof_col=SLATE)
    _corner_tower(world, -1888, -1184, -32, 340, r=82, roof_h=128, col=MOSS_STONE, roof_col=SLATE)

    # ---- Doorway Archways ------------------------------------------------------------------
    for d in L.DOORS:
        z_top = 352 if d.n in (1, 2, 3, 4, 5, 9, 10, 11, 12) else (320 if d.n in (6, 7, 13) else 288)
        _archway(world, d, z_top=z_top)

    # Burning pitch cauldron trap frame above Door 3 (centered at X=0)
    world.box(-120, 180, 280, 120, 194, 316, IRON, METAL)
    world.ball(0, 187, 318, 42, 12, 14, FORGE_GLOW, GLOW)
    boards.append(["castle", 0, 188, 368, 270, 196, 62])

    # Jammed Main Gatehouse arch on south wall of Toll Yard
    world.box(-96, -646, 64, 96, -634, 260, DARK_OAK, PLANKS)
    for gx in range(-80, 96, 28):
        world.box(gx - 3, -638, 64, gx + 3, -630, 260, IRON, METAL)
    world.box(-108, -654, 260, 108, -628, 286, OLD_BRICK, STONE)
    boards.append(["toll", -376, -396, 180, 90, 112, 46])

    # ---- Zone Structures & Landmarks -------------------------------------------------------
    for b in L.STRUCTURES:
        if b.kind != "hoist_pad":
            solids.append([b.x1, b.y1, b.z1, b.x2, b.y2, b.z2])

        if b.kind == "cart":
            world.box(b.x1, b.y1, b.z1 + 22, b.x2, b.y2, b.z1 + 42, OAK, PLANKS_Y)
            world.box(b.x1 + 4, b.y1 + 4, b.z1 + 42, b.x2 - 4, b.y2 - 4, b.z1 + 66, DARK_OAK, PLANKS_Y)
            world.box(b.x1 + 16, b.y1 + 24, b.z1 + 66, b.x2 - 16, b.y2 - 24, b.z1 + 84, STRAW)
            for wx in (b.x1 - 4, b.x2 + 4):
                world.wheel(0, wx, (b.y1 + b.y2) / 2, b.z1 + 26, 26, 8, DARK_OAK)
            world.rod((b.x1 + 44, b.y1, b.z1 + 24), (b.x1 + 44, b.y1 - 48, b.z1 + 14), 5, OAK)
            world.rod((b.x2 - 44, b.y1, b.z1 + 24), (b.x2 - 44, b.y1 - 48, b.z1 + 14), 5, OAK)

        elif b.kind == "booth":
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z2 - 42, PLASTER, STONE)
            world.box(b.x1 - 6, b.y1 - 6, b.z1 + 64, b.x2 + 6, b.y2 + 6, b.z1 + 78, DARK_OAK)
            _gable_roof_x(world, b.x1, b.x2, b.y1, b.y2, b.z2 - 42, 48, SHINGLE)

        elif b.kind == "bell_tower":
            cx, cy = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
            world.box(b.x1 - 8, b.y1 - 8, b.z1, b.x2 + 8, b.y2 + 8, b.z1 + 88, MOSS_STONE, STONE)
            for bx in (b.x1 - 12, b.x2 - 12):
                for by in (b.y1 - 12, b.y2 - 12):
                    world.box(bx, by, b.z1, bx + 24, by + 24, b.z1 + 360, OLD_BRICK, STONE)
            world.box(b.x1 + 8, b.y1 + 8, b.z1 + 88, b.x2 - 8, b.y2 - 8, 504, LIMESTONE, STONE)
            for zs in (304, 408, 504):
                world.box(b.x1, b.y1, zs, b.x2, b.y2, zs + 10, DARK_OAK)
            for face_x, face_y in ((cx, b.y1 + 6), (cx, b.y2 - 6), (b.x1 + 6, cy), (b.x2 - 6, cy)):
                world.box(face_x - 8, face_y - 8, 336, face_x + 8, face_y + 8, 396, "#171614")
                world.box(face_x - 8, face_y - 8, 432, face_x + 8, face_y + 8, 488, "#171614")
            for px in (b.x1 + 8, b.x2 - 48):
                for py in (b.y1 + 8, b.y2 - 48):
                    world.box(px, py, 514, px + 40, py + 40, 616, OLD_BRICK, STONE)
            world.tube(cx, cy, 536, 594, 46, 20, BRONZE, METAL, 14)
            world.ball(cx, cy, 594, 22, 22, 14, BRONZE, METAL)
            world.rod((cx, cy, 540), (cx, cy, 240), 3.5, "#bfa574")
            world.ball(cx, cy, 528, 12, 12, 12, TORCH_GLOW, GLOW)
            world.tube(cx, cy, 616, 742, 186, 6, SLATE, ROOFING, 4)
            world.tube(cx, cy, 742, 760, 4, 2, GOLD, METAL, 6)
            for sx in (b.x1 - 24, b.x2 + 24):
                for sy in (b.y1 - 24, b.y2 + 24):
                    world.rod((sx, sy, b.z1), (sx, sy, b.z1 + 210), 6, OAK)
            world.box(b.x1 - 28, b.y1 - 28, b.z1 + 112, b.x2 + 28, b.y1 - 12, b.z1 + 118, OAK, PLANKS)
            world.box(b.x1 - 28, b.y2 + 12, b.z1 + 112, b.x2 + 28, b.y2 + 28, b.z1 + 118, OAK, PLANKS)

        elif b.kind == "hoist_pad":
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z2, DARK_OAK, PLANKS)
            world.box(b.x1 + 8, b.y1 + 8, b.z2, b.x2 - 8, b.y2 - 8, b.z2 + 2, IRON, METAL)
            mx, my = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
            for px in (b.x1 + 6, b.x2 - 6):
                world.rod((px, b.y2 - 8, b.z1), (px, b.y2 - 8, b.z1 + 148), 8, DARK_OAK)
            world.box(b.x1, b.y2 - 14, b.z1 + 144, b.x2, b.y2 - 2, b.z1 + 156, DARK_OAK)
            world.rod((mx, b.y2 - 8, b.z1 + 144), (mx, my, b.z1 + 18), 3, "#bfa574")

        elif b.kind == "stable_wall":
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z2, OAK, PLANKS_Y)
            world.box(b.x1 - 2, b.y1, b.z1, b.x2 + 2, b.y2, b.z1 + 28, MOSS_STONE, STONE)

        elif b.kind == "wagon":
            world.box(b.x1, b.y1, b.z1 + 18, b.x2, b.y2, b.z1 + 48, STRAW)
            world.box(b.x1 + 6, b.y1 + 6, b.z1 + 8, b.x2 - 6, b.y2 - 6, b.z1 + 22, OAK, PLANKS)
            for wy in (b.y1 + 24, b.y2 - 24):
                world.wheel(0, b.x1 - 4, wy, b.z1 + 20, 20, 6, DARK_OAK)
                world.wheel(0, b.x2 + 4, wy, b.z1 + 20, 20, 6, DARK_OAK)

        elif b.kind == "well":
            cx, cy = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
            world.tube(cx, cy, b.z1, b.z1 + 40, 56, 54, MOSS_STONE, STONE, 12)
            world.tube(cx, cy, b.z1 + 24, b.z1 + 26, 40, 40, "#1c3f52", WATER, 10)
            for px in (cx - 46, cx + 46):
                world.rod((px, cy, b.z1 + 36), (px, cy, b.z1 + 112), 8, DARK_OAK)
            world.tube(cx, cy, b.z1 + 110, b.z1 + 158, 72, 6, SHINGLE, ROOFING, 4)

        elif b.kind == "herb_bed":
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z1 + 20, MOSS_STONE, STONE)
            world.box(b.x1 + 8, b.y1 + 8, b.z1 + 20, b.x2 - 8, b.y2 - 8, b.z1 + 24, "#4b3826", GROUND)
            world.ball((b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2, b.z1 + 34, (b.x2 - b.x1) * 0.36, (b.y2 - b.y1) * 0.36, 12, "#3b6b32", LEAVES)

        elif b.kind == "smithy":
            cx, cy = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
            world.box(b.x1 + 16, b.y1 + 16, b.z1, b.x1 + 128, b.y2 - 16, b.z1 + 64, AGED_BRICK, STONE)
            world.box(b.x1 + 40, b.y1 + 48, b.z1 + 64, b.x1 + 110, b.y2 - 48, b.z1 + 92, FORGE_GLOW, GLOW)
            world.box(b.x1 + 20, b.y1 + 80, b.z1 + 92, b.x1 + 112, b.y2 - 80, b.z1 + 310, OLD_BRICK, STONE)
            world.tube(cx + 64, cy, b.z1 + 12, b.z1 + 78, 52, 26, BRONZE, METAL, 14)
            world.box(cx + 48, b.y1 + 24, b.z1, cx + 96, b.y1 + 52, b.z1 + 34, IRON, METAL)
            for px in (b.x1 + 12, b.x2 - 12):
                for py in (b.y1 + 12, b.y2 - 12):
                    world.rod((px, py, b.z1), (px, py, b.z1 + 168), 10, DARK_OAK)
            _gable_roof_x(world, b.x1, b.x2, b.y1, b.y2, b.z1 + 168, 72, SHINGLE)

        elif b.kind == "waterwheel":
            cx, cy = (b.x1 + b.x2) / 2, b.y1 + 64
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z1 + 16, "#2a4a5e", WATER)
            world.wheel(1, cx, cy, b.z1 + 68, 92, 34, DARK_OAK, PLANKS)
            world.wheel(1, cx, cy, b.z1 + 68, 74, 38, OAK, PLANKS)
            world.box(b.x1, b.y1, b.z1, b.x1 + 32, b.y2, b.z1 + 96, MOSS_STONE, STONE)
            world.box(b.x2 - 32, b.y1, b.z1, b.x2, b.y2, b.z1 + 96, MOSS_STONE, STONE)
            boards.append(["power", cx, b.y2 + 4, b.z1 + 94, 90, 96, 36])

        elif b.kind == "ruin":
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z1 + 64, MOSS_STONE, STONE)
            world.box(b.x1 + 16, b.y1 + 16, b.z1 + 64, b.x2 - 48, b.y2 - 32, b.z1 + 112, OLD_BRICK, STONE)

        elif b.kind == "table":
            world.box(b.x1, b.y1, b.z1 + 32, b.x2, b.y2, b.z2, OAK, PLANKS)
            for tx in (b.x1 + 36, (b.x1 + b.x2) / 2, b.x2 - 36):
                world.box(tx - 8, b.y1 + 12, b.z1, tx + 8, b.y2 - 12, b.z1 + 32, DARK_OAK)

        elif b.kind == "counter":
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z2, DARK_OAK, PLANKS)
            boards.append(["menu", (b.x1 + b.x2) / 2, b.y2 + 40, b.z1 + 96, 270, 86, 108])

        elif b.kind == "turret":
            cx, cy = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z1 + 152, OLD_BRICK, STONE)
            world.box(b.x1 - 8, b.y1 - 8, b.z1 + 152, b.x2 + 8, b.y2 + 8, b.z1 + 168, LIMESTONE, STONE)
            world.tube(cx, cy, b.z1 + 168, b.z2 + 56, 98, 5, SLATE, ROOFING, 4)

        elif b.kind == "altar":
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z2, OLD_BRICK, STONE)
            world.box(b.x1 + 16, b.y1 + 16, b.z2, b.x2 - 16, b.y2 - 16, b.z2 + 4, "#7c2323", CLOTH)
            cx, cy = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
            world.box(cx - 4, cy - 4, b.z2 + 4, cx + 4, cy + 4, b.z2 + 72, GOLD, METAL)
            world.box(cx - 22, cy - 4, b.z2 + 46, cx + 22, cy + 4, b.z2 + 54, GOLD, METAL)

        elif b.kind == "gravestone":
            cx, cy = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z1 + 24, MOSS_STONE, STONE)
            world.box(cx - 8, cy - 8, b.z1 + 24, cx + 8, cy + 8, b.z1 + 104, LIMESTONE, STONE)
            world.box(cx - 28, cy - 6, b.z1 + 66, cx + 28, cy + 6, b.z1 + 80, LIMESTONE, STONE)

        elif b.kind == "tomb":
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z1 + 52, MOSS_STONE, STONE)
            world.box(b.x1 - 6, b.y1 - 6, b.z1 + 52, b.x2 + 6, b.y2 + 6, b.z2, LIMESTONE, STONE)
            world.ball((b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2, b.z2 + 8, 22, 110, 12, STONE_LIGHT, STONE)

        elif b.kind == "pillar":
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z2, AGED_BRICK, STONE)
            world.box(b.x1 - 8, b.y1 - 8, b.z2 - 20, b.x2 + 8, b.y2 + 8, b.z2, LIMESTONE, STONE)

    # Roofs over Stables Barn, Chapel North Nave, Great Hall L-wings, and Crypt vault ribs
    _gable_roof_y(world, 800, 1120, -1472, -896, 208, 92, SHINGLE)
    _gable_roof_x(world, -640, -32, 1280, 1792, 384, 128, SLATE)
    _gable_roof_x(world, 32, 1280, 1280, 1792, 416, 136, SHINGLE)
    _gable_roof_y(world, 640, 1280, 768, 1280, 416, 128, SHINGLE)
    for ry in range(-960, 960, 320):
        world.box(-1856, ry - 20, 224, -1344, ry + 20, 248, MOSS_STONE, STONE)

    # ---- Items -----------------------------------------------------------------------------
    for it in L.ITEMS:
        if it.kind == "perk":
            _perk_barrel(world, boards, labels, it.name, it.x, it.y, it.z, it.yaw)
        elif it.kind == "box":
            _mystery_trunk(world, boards, it.x, it.y, it.z, it.yaw)
        elif it.kind == "pap":
            world.box(it.x - 44, it.y - 52, it.z, it.x + 28, it.y + 52, it.z + 116, "#2c2836", STONE)
            world.box(it.x + 26, it.y - 36, it.z + 24, it.x + 34, it.y + 36, it.z + 78, PAP_GLOW, GLOW)
            boards.append(["pap", it.x + 32, it.y, it.z + 96, 0, 88, 28])
            label("Pack-a-Punch", it.x + 20, it.y, it.z + 146, 26, "#d0bfff")
        elif it.kind == "power":
            world.box(it.x - 16, it.y - 16, it.z, it.x + 16, it.y + 16, it.z + 52, IRON, METAL)
            world.box(it.x - 6, it.y - 6, it.z + 52, it.x + 6, it.y + 6, it.z + 64, FORGE_GLOW, GLOW)
            label("Power", it.x, it.y, it.z + 94, 22, "#ffd43b")
        elif it.kind == "part":
            world.box(it.x - 14, it.y - 14, it.z, it.x + 14, it.y + 14, it.z + 28, "#705330", PLANKS)
            world.ball(it.x, it.y, it.z + 36, 9, 9, 9, GOLD, GLOW)

    # ---- Decorative Props & Torches --------------------------------------------------------
    for name, x, y, z, yaw in (
        ("brazier", -160, -480, 64, 0), ("brazier", 160, -480, 64, 0),
        ("brazier", -160, 120, 64, 0), ("brazier", 160, 120, 64, 0),
        ("crate", -512, -320, 64, 15), ("barrel", -512, -264, 64, 0),
        ("brazier", -224, 544, 128, 0), ("brazier", 224, 544, 128, 0),
        ("brazier", -224, 992, 128, 0), ("brazier", 224, 992, 128, 0),
        ("banner", 0, 630, 480, 270),
        ("beehive", -1220, -48, 64, 0), ("beehive", -1220, 8, 64, 0),
        ("hay", 880, -1420, 64, 0), ("hay", 1040, -1420, 64, 0),
        ("brazier", 832, -416, 64, 0),
        ("brazier", -320, -1184, 32, 0), ("brazier", 320, -1184, 32, 0),
        ("brazier", -960, -1560, 0, 0),
        ("brazier", 544, 1344, 128, 0), ("brazier", 960, 1344, 128, 0),
        ("brazier", 1152, 480, 192, 0), ("brazier", 1152, -128, 192, 0),
        ("headstone", -1200, 1088, 128, 90), ("headstone", -1120, 1088, 128, 90),
        ("cross", -1120, 1344, 128, 0), ("brazier", -752, 480, 128, 0),
        ("brazier", -1720, 288, 0, 0), ("brazier", -1720, -320, 0, 0),
        ("brazier", -1440, 288, 0, 0), ("brazier", -1440, -320, 0, 0),
    ):
        put(name, x, y, z, yaw, bump=False)

    # Outer Bohemian forest ring
    for i in range(60):
        a = i / 60 * 2 * pi
        dist = 2200 + (i * 197) % 1200
        tx, ty = cos(a) * dist, sin(a) * dist
        if -2120 < tx < 1640 and -1920 < ty < 2060:
            continue
        put("pine" if i % 3 else "oak_tree", tx, ty, -8, yaw=i * 37, bump=False, size=1.1 + (i % 4) * 0.25)

    for z in L.ZONES:
        hx, hy = L.home_of(z.key)
        label(z.name, hx, hy, z.z + 210, 48, "#ffe8b0")

    # ---- Doors -----------------------------------------------------------------------------
    doors = []
    zone_names = {z.key: z.name for z in L.ZONES}
    for d in L.DOORS:
        m = Shapes()
        long_x = (d.x2 - d.x1) > (d.y2 - d.y1)
        span = max(d.x2 - d.x1, d.y2 - d.y1)
        cx, cy = (d.x1 + d.x2) / 2, (d.y1 + d.y2) / 2
        a = span / 2
        if d.cost == 0:
            m.box(-a, -8, 178, a, 8, 200, IRON, METAL)
            m.box(-a, -8, 0, a, 8, 20, IRON, METAL)
            t = -a + 10
            while t < a - 4:
                m.box(t - 4, -5, 0, t + 4, 5, 208, IRON, METAL)
                t += 22
        else:
            m.box(-a, -10, 0, a, 10, 172, DARK_OAK, PLANKS)
            for zbar in (34, 88, 144):
                m.box(-a, -14, zbar, a, 14, zbar + 14, IRON, METAL)
            m.box(-a, -12, 168, a, 12, 184, OAK)
        yaw = 0 if long_x else 90
        doors.append({
            "n": d.n,
            "zones": [d.a, d.b],
            "to": [zone_names[d.a], zone_names[d.b]],
            "cost": d.cost,
            "z": d.z,
            "rect": [d.x1, d.y1, d.x2, d.y2],
            "at": [cx, cy, yaw],
            "shapes": m,
            "parts": [],
            "solid": [d.x1, d.y1, d.z, d.x2, d.y2, d.z + 260],
        })

    spawns = [
        {"n": s.name, "x": s.x, "y": s.y, "z": s.z, "zone": zkey}
        for zkey, spots in L.SPAWNS.items()
        for s in spots
    ]

    zone_rects = [[*r, z.key] for z in L.ZONES for r in z.ground]
    for st in L.STAIRS:
        zone_rects.append([st.x1, st.y1, st.x2, st.y2, st.zone])

    areas = [[z.name, *r] for z in L.ZONES for r in z.ground]
    for st in L.STAIRS:
        areas.append([zone_names[st.zone], st.x1, st.y1, st.x2, st.y2])

    plan = [[*r, z.colour] for z in L.ZONES for r in z.ground]
    plan += [[st.x1, st.y1, st.x2, st.y2, "#8f8370"] for st in L.STAIRS]
    plan += [[b.x1, b.y1, b.x2, b.y2, "#3a2d22" if b.kind == "bell_tower" else "#5c4a38"] for b in L.STRUCTURES if b.kind != "hoist_pad"]

    gravel = [
        ["line", 200, [[0, -560], [0, 1120]]],
        ["line", 160, [[-1200, -192], [900, -192]]],
        ["line", 150, [[-1200, -1184], [800, -1184]]],
        ["line", 150, [[960, -1560], [960, -280]]],
        ["line", 140, [[-560, 992], [760, 992]]],
    ]
    worn = [[0, -160, 220], [0, 768, 280], [-960, -224, 180], [960, -1184, 180]]
    puddles = [[-960, -1184, 120], [-1120, -1480, 90], [0, -1480, 100], [180, -320, 72]]
    lush = [[-1160, -160, 180], [-740, -160, 140], [-1120, 1200, 220], [-1160, -960, 140]]

    grass = [
        [-1280, -640, -640, 192],     # Herb Garden
        [-1280, 256, -640, 1792],     # Chapel graveyard west
        [-1280, -1664, -640, -704],   # Dry Ditch edges
    ]

    land_box = [-2300, -2100, 4200, 4400]
    shadow_box = [-1980, 1540, -1800, 1940, -40, 800]
    plan_box = [-1960, -1780, 1500, 1900]

    start_spot = L.STARTS[0]
    out = {
        "models": MODELS,
        "world": world,
        "place": place,
        "floors": floor_solids,
        "solids": [[round(v, 1) for v in s] for s in solids],
        "boards": boards,
        "labels": labels,
        "doors": doors,
        "spawns": spawns,
        "start": [start_spot.x, start_spot.y, round(pi / 2, 4)],
        "areas": areas,
        "zoneRects": zone_rects,
        "plan": plan,
        "gravel": gravel,
        "worn": worn,
        "puddles": puddles,
        "lush": lush,
        "inside": [list(r) for r in L.INDOORS],
        "grass": grass,
        "covered": [[b.x1, b.y1, b.x2, b.y2] for b in L.STRUCTURES],
        "jumps": [[z.name, *L.home_of(z.key)] for z in L.ZONES],
        "landBox": land_box,
        "shadowBox": shadow_box,
        "planBox": plan_box,
        "size": [L.GX, L.GY, L.GW * L.STEP, L.GH * L.STEP],
        "routes": [[r.key, r.name, bool(r.closed), r.points] for r in L.ROUTES],
    }
    check_junk(out["solids"])
    return out


def check_junk(solids):
    grid = L.walk_grid([d.n for d in L.DOORS])
    for x1, y1, z1, x2, y2, z2 in solids:
        if z1 <= -30 and z2 <= 192:
            continue
        for j in range(max(0, int((y1 - L.GY) // L.STEP)), min(L.GH, int((y2 - L.GY) // L.STEP) + 1)):
            for i in range(max(0, int((x1 - L.GX) // L.STEP)), min(L.GW, int((x2 - L.GX) // L.STEP) + 1)):
                fz = grid[j][i]
                if fz >= 0 and z2 > fz + L.STEP_UP and z1 < fz + 72:
                    grid[j][i] = -1
    bad = []
    for zkey, spots in L.SPAWNS.items():
        for s in spots:
            if L.clear_width(grid, s.x, s.y) < 32:
                bad.append(f"Something blocks zombie spawn {s.name} at ({s.x}, {s.y})")
    for r in L.ROUTES:
        if r.closed:
            tight = min((L.clear_width(grid, x, y), round(x), round(y)) for x, y in L.walk_along(r))
            if tight[0] < L.PINCH:
                bad.append(f"Loop {r.key} ({r.name}) narrows to {tight[0]} near {tight[1:]}")
    if bad:
        sys.exit("Props are in the way:\n  " + "\n  ".join(bad))


def tidy(v):
    if isinstance(v, float):
        v = round(v, 1)
        return int(v) if v == int(v) else v
    if isinstance(v, (list, tuple)):
        return [tidy(x) for x in v]
    if isinstance(v, dict):
        return {k: tidy(x) for k, x in v.items()}
    return v


def page(template):
    data = json.dumps(tidy(scene()), separators=(",", ":")).replace("</", "<\\/")
    if template.count("/*LAYOUT*/null") != 1:
        sys.exit("tools/walk.html needs exactly one /*LAYOUT*/null")
    return template.replace("/*LAYOUT*/null", data)
