"""What Castle Zvonov looks like in the walkable 3D browser preview.

tools/layout.py runs this when building docs/castle-3d.html. All gameplay positions,
floors, walls, stairs, doors, spawns, and items come from layout.py; this file adds
the medieval castle architecture, Bell Tower landmark, roofs, torches, props, signs,
and surrounding Bohemian hillside.

Shapes are short lists the web page turns into triangles:
  b  box         x1 y1 z1 x2 y2 z2 colour pattern
  c  tube/cone   x y z1 z2 r1 r2 colour pattern sides
  s  ball        x y z rx ry rz colour pattern
  d  wheel       axis x y z radius width colour pattern
  e  slab        axis from to outline colour pattern
  w  wire/rod    x1 y1 z1 x2 y2 z2 sag thickness colour
  h  hull        outline levels colour pattern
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

# Medieval Bohemia palette
LIMESTONE = "#9b968b"
STONE_DARK = "#6f6b63"
STONE_LIGHT = "#b5afa2"
PLASTER = "#c8bfa8"
OAK = "#5f432c"
DARK_OAK = "#3e2b1d"
SHINGLE = "#4a382c"
SLATE = "#3b424c"
IRON = "#2e3136"
RUST = "#6e432b"
BRONZE = "#9c7a3c"
STRAW = "#c5a957"
GOLD = "#e2b84a"
TORCH_GLOW = "#ff9d2e"
FORGE_GLOW = "#ff5c1a"
PAP_GLOW = "#9c5cff"
MOSS = "#4f6236"
MUD = "#5d4c3b"
DIRT = "#7a664f"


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
    """Register a reusable prop. foot is (width, depth, height) if solid."""
    MODELS[name] = Shapes()
    if foot:
        FOOT[name] = foot
    return MODELS[name]


def make_props():
    # Wooden barrel (with iron hoops)
    m = model("barrel", (28, 28, 38))
    m.tube(0, 0, 0, 19, 11, 14, OAK, PLANKS, 10)
    m.tube(0, 0, 19, 38, 14, 11, OAK, PLANKS, 10)
    m.tube(0, 0, 7, 10, 12.6, 13, IRON, METAL, 10)
    m.tube(0, 0, 28, 31, 13, 12.6, IRON, METAL, 10)

    # Supply crate
    m = model("crate", (36, 36, 34))
    m.box(-18, -18, 0, 18, 18, 34, OAK, PLANKS)
    for z in (0, 31):
        m.box(-19, -19, z, 19, 19, z + 3, DARK_OAK)
    for x in (-19, 16):
        for y in (-19, 16):
            m.box(x, y, 0, x + 3, y + 3, 34, DARK_OAK)

    # Grain sack
    m = model("sack")
    m.ball(0, 0, 11, 10, 9, 12, "#a9946e", CLOTH)
    m.tube(0, 0, 18, 25, 6, 4, "#947e58", CLOTH, 7)

    # Hay bale
    m = model("hay", (48, 32, 26))
    m.box(-24, -16, 0, 24, 16, 26, STRAW, PLANKS)
    for x in (-12, 12):
        m.box(x - 1, -16.5, 0, x + 1, 16.5, 26.5, "#6e5a36")

    # Iron brazier / fire basket on tripod
    m = model("brazier", (22, 22, 54))
    for k in range(3):
        a = k * 2 * pi / 3
        m.rod((cos(a) * 12, sin(a) * 12, 0), (cos(a) * 6, sin(a) * 6, 40), 2.5, IRON)
    m.tube(0, 0, 36, 48, 9, 13, IRON, METAL, 8)
    m.ball(0, 0, 49, 9, 9, 6, FORGE_GLOW, GLOW)
    m.tube(0, 0, 50, 62, 7, 1, TORCH_GLOW, GLOW, 6)

    # Wall torch
    m = model("torch")
    m.box(-4, -2, -2, 2, 2, 2, IRON, METAL)
    m.rod((0, 0, 0), (10, 0, 18), 2.6, DARK_OAK)
    m.tube(10, 0, 17, 25, 4, 1, TORCH_GLOW, GLOW, 6)

    # Beehive skep (for Herb Garden)
    m = model("beehive", (24, 24, 34))
    m.box(-12, -12, 0, 12, 12, 10, OAK, PLANKS)
    m.tube(0, 0, 10, 19, 11, 10, STRAW, FLAT, 10)
    m.tube(0, 0, 19, 27, 10, 7, "#b6994b", FLAT, 10)
    m.tube(0, 0, 27, 34, 7, 2, STRAW, FLAT, 8)

    # Grave headstone
    m = model("headstone", (18, 8, 36))
    m.box(-9, -4, 0, 9, 4, 28, STONE_DARK, STONE)
    m.tube(0, 0, 28, 36, 9, 5, STONE_DARK, STONE, 6)

    # Iron graveyard cross
    m = model("cross")
    m.box(-3, -3, 0, 3, 3, 52, IRON, METAL)
    m.box(-16, -2.5, 34, 16, 2.5, 40, IRON, METAL)

    # Wooden bench / broken pew
    m = model("pew", (22, 92, 34))
    m.box(-9, -46, 16, 9, 46, 19, OAK, PLANKS_Y)
    m.box(-10, -46, 16, -7, 46, 36, DARK_OAK, PLANKS_Y)
    for y in (-38, 0, 38):
        m.box(-9, y - 3, 0, 9, y + 3, 16, DARK_OAK)

    # Autumn oak tree (outside castle walls and one accent in garden edge)
    m = model("oak_tree")
    m.tube(0, 0, 0, 110, 18, 11, "#4a3828", BURNT, 8)
    m.ball(0, 0, 165, 78, 72, 62, "#8f4e22", LEAVES)
    m.ball(-42, 26, 148, 52, 48, 42, "#a86c28", LEAVES)
    m.ball(44, -22, 152, 54, 46, 44, "#6f5b28", LEAVES)
    m.ball(8, 14, 210, 56, 52, 42, "#b87a2e", LEAVES)

    # Dark Bohemian spruce / pine outside the walls
    m = model("pine")
    m.tube(0, 0, 0, 56, 12, 8, "#3e2e20", BURNT, 7)
    m.tube(0, 0, 48, 148, 66, 8, "#284028", LEAVES, 7)
    m.tube(0, 0, 108, 210, 54, 6, "#2f4a2e", LEAVES, 7)
    m.tube(0, 0, 168, 265, 38, 2, "#355332", LEAVES, 7)

    # Banner hanging on pole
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


def _corner_tower(world, cx, cy, z1, z2, r=104, roof_h=170, col=LIMESTONE, roof_col=SLATE):
    """Round masonry corner bastion tower with corbel ring and steep conical shingle roof."""
    world.tube(cx, cy, z1, z2, r * 1.08, r, col, STONE, 12)
    world.tube(cx, cy, z2, z2 + 22, r * 1.12, r * 1.14, STONE_DARK, STONE, 12)
    world.tube(cx, cy, z2 + 22, z2 + 22 + roof_h, r * 1.18, 4, roof_col, ROOFING, 12)
    world.tube(cx, cy, z2 + 22 + roof_h, z2 + 56 + roof_h, 3, 2, IRON, METAL, 6)
    # Dark arrow slits
    for k in range(4):
        a = k * pi / 2 + pi / 4
        sx, sy = cx + cos(a) * (r + 1), cy + sin(a) * (r + 1)
        world.box(sx - 5, sy - 5, z2 - 96, sx + 5, sy + 5, z2 - 36, "#181715")


def _archway(world, d, z_top=352, col=STONE_LIGHT):
    """Stone gatehouse frame above a doorway (keeps doorway fully open below z+224)."""
    clear_top = d.z + 216
    if z_top > clear_top:
        world.box(d.x1, d.y1, clear_top, d.x2, d.y2, z_top, col, STONE)
    # Slight projecting lintel moulding
    if d.x2 - d.x1 > d.y2 - d.y1:
        world.box(d.x1 - 12, d.y1 - 8, clear_top - 10, d.x2 + 12, d.y2 + 8, clear_top + 12, STONE_DARK, STONE)
    else:
        world.box(d.x1 - 8, d.y1 - 12, clear_top - 10, d.x2 + 8, d.y2 + 12, clear_top + 12, STONE_DARK, STONE)


def _gable_roof_y(world, x1, x2, y1, y2, z_base, peak_h, col=SHINGLE):
    """Pitched roof running north-south (ridge along Y)."""
    mx = (x1 + x2) / 2
    world.slab(1, y1, y2, [(x1 - 16, z_base), (x2 + 16, z_base), (mx, z_base + peak_h)], col, ROOFING)


def _gable_roof_x(world, x1, x2, y1, y2, z_base, peak_h, col=SHINGLE):
    """Pitched roof running east-west (ridge along X)."""
    my = (y1 + y2) / 2
    world.slab(0, x1, x2, [(y1 - 16, z_base), (y2 + 16, z_base), (my, z_base + peak_h)], col, ROOFING)


def _perk_barrel(world, boards, labels, name, x, y, z, yaw):
    """Brother Havel's labeled perk barrel."""
    world.tube(x, y, z, z + 28, 17, 21, OAK, PLANKS, 10)
    world.tube(x, y, z + 28, z + 56, 21, 17, OAK, PLANKS, 10)
    world.tube(x, y, z + 10, z + 14, 19.5, 20, IRON, METAL, 10)
    world.tube(x, y, z + 42, z + 46, 20, 19.5, IRON, METAL, 10)
    world.box(x - 6, y - 6, z + 56, x + 6, y + 6, z + 86, DARK_OAK)
    # Perk sign facing into the room
    a = radians(yaw)
    boards.append([f"perk:{name}", round(x + cos(a) * 22, 1), round(y + sin(a) * 22, 1), z + 68, yaw, 28, 38])
    labels.append([name, x, y, z + 110, 22, "#ffe8b0"])


def _mystery_trunk(world, boards, x, y, z, yaw):
    """Pedlar's mystery box trunk."""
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

    # ---- Walkable Floors & Stairs (exact match with layout.py) -----------------------------
    floor_solids = []
    zone_cols = {
        "start_zone": "#8b8170",     # cobbles & mud
        "stable_zone": "#78664e",    # straw-dusted dirt
        "garden_zone": "#607342",    # mossy grass & beds
        "forge_zone": "#665950",     # soot-darkened stone
        "ditch_zone": "#5c5346",     # muddy ditch floor
        "ward_zone": "#968c7c",      # worn courtyard flagstone
        "hall_zone": "#6e553e",      # timber hall floorboards
        "wall_zone": "#94928d",      # pale battlement stone
        "chapel_zone": "#646c52",    # mossy graveyard earth
        "crypt_zone": "#54565c",     # cold crypt slate
    }
    for x1, y1, x2, y2, z, zkey, is_stair in L.FLOOR_SLABS:
        col = "#847c70" if is_stair else zone_cols[zkey]
        pat = STONE if (is_stair or zkey in ("start_zone", "ward_zone", "wall_zone", "crypt_zone", "forge_zone")) else (
            PLANKS if zkey == "hall_zone" else GROUND
        )
        # Render slightly inset on top z avoids z-fighting; solid box covers exact floor
        world.box(x1, y1, -32, x2, y2, z, col, pat)
        fs = [x1, y1, -32, x2, y2, z]
        floor_solids.append(fs)
        solids.append(fs)

    # Chapel nave stone floor overlay (visual only, flush just above ground)
    world.box(-912, 1168, 127.6, -592, 1712, 128.4, "#807a72", STONE)

    # ---- Perimeter & Zone-Divider Walls ----------------------------------------------------
    for w in L.WALLS:
        if w.kind == "parapet":
            world.box(w.x1, w.y1, w.z1, w.x2, w.y2, w.z2, LIMESTONE, STONE)
            _merlons_v(world, w.x1, w.x2, w.y1, w.y2, w.z2, step=72, h=28, col=STONE_LIGHT)
        elif w.kind == "rail":
            world.box(w.x1, w.y1, w.z1, w.x2, w.y2, w.z2, STONE_DARK, STONE)
        elif w.kind == "bastion":
            world.box(w.x1, w.y1, w.z1, w.x2, w.y2, w.z2, PLASTER, STONE)
            _gable_roof_y(world, w.x1, w.x2, w.y1, w.y2, w.z2, 120, SHINGLE)
            # Barred zombie windows on the west face of bastion facing Toll Yard
            if w.x1 == 896:
                for wy in (160, 440):
                    world.box(890, wy - 44, 108, 898, wy + 44, 212, "#191714")
                    world.box(886, wy - 50, 102, 898, wy + 50, 112, STONE_DARK, STONE)
                    for bx in (wy - 22, wy, wy + 22):
                        world.box(891, bx - 2, 112, 895, bx + 2, 212, IRON, METAL)
        else:
            col = LIMESTONE if w.kind == "curtain" else STONE_DARK
            world.box(w.x1, w.y1, w.z1, w.x2, w.y2, w.z2, col, STONE)
            if w.kind == "curtain":
                if w.x2 - w.x1 > w.y2 - w.y1:
                    _merlons_h(world, w.x1, w.x2, w.y1, w.y2, w.z2, step=84, h=30, col=STONE_LIGHT)
                else:
                    _merlons_v(world, w.x1, w.x2, w.y1, w.y2, w.z2, step=84, h=30, col=STONE_LIGHT)
        solids.append([w.x1, w.y1, w.z1, w.x2, w.y2, w.z2])

    # ---- Corner Bastion Towers (give unmistakable medieval castle silhouette) ---------------
    _corner_tower(world, -1376, 1952, -32, 430, r=108, roof_h=180, col=LIMESTONE, roof_col=SLATE)
    _corner_tower(world, 1952, 1952, -32, 450, r=112, roof_h=185, col=LIMESTONE, roof_col=SLATE)
    _corner_tower(world, 1952, -1824, -32, 390, r=108, roof_h=170, col=LIMESTONE, roof_col=SHINGLE)
    _corner_tower(world, -1376, -1824, -32, 370, r=104, roof_h=160, col=STONE_DARK, roof_col=SHINGLE)
    # Flanking outer Crypt bastion turrets
    _corner_tower(world, -2144, 1184, -32, 340, r=84, roof_h=130, col=STONE_DARK, roof_col=SLATE)
    _corner_tower(world, -2144, -1184, -32, 340, r=84, roof_h=130, col=STONE_DARK, roof_col=SLATE)

    # ---- Doorway Archways ------------------------------------------------------------------
    for d in L.DOORS:
        z_top = 352 if d.n in (1, 2, 3, 4, 5, 9, 10, 11, 12) else (320 if d.n in (6, 7, 13) else 288)
        _archway(world, d, z_top=z_top)

    # Burning pitch cauldron trap frame above Door 3 (between Toll Yard and Upper Ward)
    world.box(104, 628, 280, 344, 642, 316, IRON, METAL)
    world.ball(224, 635, 318, 42, 12, 14, FORGE_GLOW, GLOW)
    boards.append(["castle", 224, 636, 368, 270, 196, 62])

    # Jammed Main Gatehouse arch on south wall of Toll Yard
    world.box(128, -582, 64, 320, -570, 260, DARK_OAK, PLANKS)
    for gx in range(144, 312, 28):
        world.box(gx - 3, -574, 64, gx + 3, -566, 260, IRON, METAL)
    world.box(116, -590, 260, 332, -564, 286, STONE_DARK, STONE)
    boards.append(["toll", -112, -220, 180, 90, 112, 46])

    # ---- Zone Structures & Landmarks -------------------------------------------------------
    for b in L.STRUCTURES:
        if b.kind != "hoist_pad":
            solids.append([b.x1, b.y1, b.z1, b.x2, b.y2, b.z2])

        if b.kind == "cart":
            # Loaded wooden Toll Cart in Toll Yard
            world.box(b.x1, b.y1, b.z1 + 22, b.x2, b.y2, b.z1 + 42, OAK, PLANKS_Y)
            world.box(b.x1 + 4, b.y1 + 4, b.z1 + 42, b.x2 - 4, b.y2 - 4, b.z1 + 66, DARK_OAK, PLANKS_Y)
            world.box(b.x1 + 16, b.y1 + 24, b.z1 + 66, b.x2 - 16, b.y2 - 24, b.z1 + 84, STRAW)
            for wx in (b.x1 - 4, b.x2 + 4):
                world.wheel(0, wx, (b.y1 + b.y2) / 2, b.z1 + 26, 26, 8, DARK_OAK)
            world.rod((b.x1 + 48, b.y1, b.z1 + 24), (b.x1 + 48, b.y1 - 52, b.z1 + 14), 5, OAK)
            world.rod((b.x2 - 48, b.y1, b.z1 + 24), (b.x2 - 48, b.y1 - 52, b.z1 + 14), 5, OAK)

        elif b.kind == "booth":
            # Matous's Toll Booth
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z2 - 42, PLASTER, STONE)
            world.box(b.x1 - 6, b.y1 - 6, b.z1 + 64, b.x2 + 6, b.y2 + 6, b.z1 + 78, DARK_OAK)
            _gable_roof_x(world, b.x1, b.x2, b.y1, b.y2, b.z2 - 42, 48, SHINGLE)

        elif b.kind == "bell_tower":
            # THE BELL TOWER — Castle Zvonov's iconic landmark visible from everywhere (peaks at z=760)!
            cx, cy = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
            # Battered stone plinth
            world.box(b.x1 - 8, b.y1 - 8, b.z1, b.x2 + 8, b.y2 + 8, b.z1 + 88, STONE_DARK, STONE)
            # Corner buttresses
            for bx in (b.x1 - 12, b.x2 - 12):
                for by in (b.y1 - 12, b.y2 - 12):
                    world.box(bx, by, b.z1, bx + 24, by + 24, b.z1 + 360, STONE_LIGHT, STONE)
            # Main tall stone shaft (z = 216..512)
            world.box(b.x1 + 8, b.y1 + 8, b.z1 + 88, b.x2 - 8, b.y2 - 8, 504, LIMESTONE, STONE)
            # Timber stringcourses & arrow slits
            for zs in (304, 408, 504):
                world.box(b.x1, b.y1, zs, b.x2, b.y2, zs + 10, DARK_OAK)
            for face_x, face_y in ((cx, b.y1 + 6), (cx, b.y2 - 6), (b.x1 + 6, cy), (b.x2 - 6, cy)):
                world.box(face_x - 8, face_y - 8, 336, face_x + 8, face_y + 8, 396, "#171614")
                world.box(face_x - 8, face_y - 8, 432, face_x + 8, face_y + 8, 488, "#171614")
            # Open Belfry gallery (z = 514..616) with 4 corner stone piers so the bell is silhouetted!
            for px in (b.x1 + 8, b.x2 - 48):
                for py in (b.y1 + 8, b.y2 - 48):
                    world.box(px, py, 514, px + 40, py + 40, 616, STONE_LIGHT, STONE)
            # Massive bronze bell + hanging rope inside the belfry
            world.tube(cx, cy, 536, 594, 46, 20, BRONZE, METAL, 14)
            world.ball(cx, cy, 594, 22, 22, 14, BRONZE, METAL)
            world.rod((cx, cy, 540), (cx, cy, 240), 3.5, "#bfa574")
            # Warm beacon lantern in the belfry so you can always spot it
            world.ball(cx, cy, 528, 12, 12, 12, TORCH_GLOW, GLOW)
            # Steep pointed slate spire peaking at z=760
            world.tube(cx, cy, 616, 742, 186, 6, SLATE, ROOFING, 4)
            world.tube(cx, cy, 742, 760, 4, 2, GOLD, METAL, 6)
            # Timber scaffolding wrapping lower shaft
            for sx in (b.x1 - 24, b.x2 + 24):
                for sy in (b.y1 - 24, b.y2 + 24):
                    world.rod((sx, sy, b.z1), (sx, sy, b.z1 + 210), 6, OAK)
            world.box(b.x1 - 28, b.y1 - 28, b.z1 + 112, b.x2 + 28, b.y1 - 12, b.z1 + 118, OAK, PLANKS)
            world.box(b.x1 - 28, b.y2 + 12, b.z1 + 112, b.x2 + 28, b.y2 + 28, b.z1 + 118, OAK, PLANKS)
            world.box(b.x1 - 28, b.y1 - 28, b.z1 + 196, b.x1 - 12, b.y2 + 28, b.z1 + 202, OAK, PLANKS)

        elif b.kind == "hoist_pad":
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z2, DARK_OAK, PLANKS)
            world.box(b.x1 + 8, b.y1 + 8, b.z2, b.x2 - 8, b.y2 - 8, b.z2 + 2, IRON, METAL)
            # Overhead hoist pulley frame
            mx, my = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
            for px in (b.x1 + 6, b.x2 - 6):
                world.rod((px, b.y2 - 8, b.z1), (px, b.y2 - 8, b.z1 + 148), 8, DARK_OAK)
            world.box(b.x1, b.y2 - 14, b.z1 + 144, b.x2, b.y2 - 2, b.z1 + 156, DARK_OAK)
            world.rod((mx, b.y2 - 8, b.z1 + 144), (mx, my, b.z1 + 18), 3, "#bfa574")

        elif b.kind == "stable_wall":
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z2, OAK, PLANKS_Y)
            world.box(b.x1 - 2, b.y1, b.z1, b.x2 + 2, b.y2, b.z1 + 28, STONE_DARK, STONE)

        elif b.kind == "wagon":
            world.box(b.x1, b.y1, b.z1 + 18, b.x2, b.y2, b.z1 + 48, STRAW)
            world.box(b.x1 + 6, b.y1 + 6, b.z1 + 8, b.x2 - 6, b.y2 - 6, b.z1 + 22, OAK, PLANKS)
            for wy in (b.y1 + 24, b.y2 - 24):
                world.wheel(0, b.x1 - 4, wy, b.z1 + 20, 20, 6, DARK_OAK)
                world.wheel(0, b.x2 + 4, wy, b.z1 + 20, 20, 6, DARK_OAK)

        elif b.kind == "well":
            cx, cy = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
            world.tube(cx, cy, b.z1, b.z1 + 40, 56, 54, STONE_LIGHT, STONE, 12)
            world.tube(cx, cy, b.z1 + 24, b.z1 + 26, 40, 40, "#1c3f52", WATER, 10)
            for px in (cx - 46, cx + 46):
                world.rod((px, cy, b.z1 + 36), (px, cy, b.z1 + 112), 8, DARK_OAK)
            world.tube(cx, cy, b.z1 + 110, b.z1 + 158, 72, 6, SHINGLE, ROOFING, 4)

        elif b.kind == "herb_bed":
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z1 + 20, STONE_DARK, STONE)
            world.box(b.x1 + 8, b.y1 + 8, b.z1 + 20, b.x2 - 8, b.y2 - 8, b.z1 + 24, "#4b3826", GROUND)
            for k in range(8):
                hx = b.x1 + 20 + (k % 4) * 36
                hy = b.y1 + 32 + (k // 4) * 52
                world.ball(hx, hy, b.z1 + 32, 16, 14, 11, "#3b6b32" if k % 2 else "#5c8540", LEAVES)

        elif b.kind == "smithy":
            cx, cy = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
            # Hearth & forge chimney
            world.box(b.x1 + 16, b.y1 + 16, b.z1, b.x1 + 128, b.y2 - 16, b.z1 + 64, STONE_DARK, STONE)
            world.box(b.x1 + 40, b.y1 + 48, b.z1 + 64, b.x1 + 110, b.y2 - 48, b.z1 + 92, FORGE_GLOW, GLOW)
            world.box(b.x1 + 20, b.y1 + 80, b.z1 + 92, b.x1 + 112, b.y2 - 80, b.z1 + 310, STONE_DARK, STONE)
            # Half-cast bronze bell on wooden gantry
            world.tube(cx + 64, cy, b.z1 + 12, b.z1 + 78, 52, 26, BRONZE, METAL, 14)
            # Anvil
            world.box(cx + 48, b.y1 + 24, b.z1, cx + 96, b.y1 + 52, b.z1 + 34, IRON, METAL)
            # Smithy pavilion timber roof posts & roof
            for px in (b.x1 + 12, b.x2 - 12):
                for py in (b.y1 + 12, b.y2 - 12):
                    world.rod((px, py, b.z1), (px, py, b.z1 + 168), 10, DARK_OAK)
            _gable_roof_x(world, b.x1, b.x2, b.y1, b.y2, b.z1 + 168, 72, SHINGLE)

        elif b.kind == "waterwheel":
            cx, cy = (b.x1 + b.x2) / 2, b.y1 + 64
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z1 + 16, "#2a4a5e", WATER)
            world.wheel(1, cx, cy, b.z1 + 68, 92, 34, DARK_OAK, PLANKS)
            world.wheel(1, cx, cy, b.z1 + 68, 74, 38, OAK, PLANKS)
            world.box(b.x1, b.y1, b.z1, b.x1 + 32, b.y2, b.z1 + 96, STONE_DARK, STONE)
            world.box(b.x2 - 32, b.y1, b.z1, b.x2, b.y2, b.z1 + 96, STONE_DARK, STONE)
            boards.append(["power", cx, b.y2 + 4, b.z1 + 94, 90, 96, 36])

        elif b.kind == "ruin":
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z1 + 64, STONE_DARK, STONE)
            world.box(b.x1 + 16, b.y1 + 16, b.z1 + 64, b.x2 - 48, b.y2 - 32, b.z1 + 112, LIMESTONE, STONE)
            world.box(b.x2 - 72, b.y2 - 64, b.z1 + 64, b.x2 - 12, b.y2 - 12, b.z1 + 96, STONE_LIGHT, STONE)

        elif b.kind == "table":
            world.box(b.x1, b.y1, b.z1 + 32, b.x2, b.y2, b.z2, OAK, PLANKS_Y)
            for ty in (b.y1 + 36, (b.y1 + b.y2) / 2, b.y2 - 36):
                world.box(b.x1 + 12, ty - 8, b.z1, b.x2 - 12, ty + 8, b.z1 + 32, DARK_OAK)
            # Benches tucked tightly inside collision footprint
            world.box(b.x1 + 2, b.y1 + 24, b.z1, b.x1 + 16, b.y2 - 24, b.z1 + 18, DARK_OAK)

        elif b.kind == "inner_wall":
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z2, PLASTER, STONE)

        elif b.kind == "counter":
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z2, DARK_OAK, PLANKS)
            boards.append(["menu", (b.x1 + b.x2) / 2, b.y2 + 40, b.z1 + 96, 270, 86, 108])

        elif b.kind == "turret":
            cx, cy = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z1 + 152, LIMESTONE, STONE)
            world.box(b.x1 - 8, b.y1 - 8, b.z1 + 152, b.x2 + 8, b.y2 + 8, b.z1 + 168, STONE_DARK, STONE)
            world.tube(cx, cy, b.z1 + 168, b.z2 + 52, 114, 5, SLATE, ROOFING, 4)

        elif b.kind == "chapel_wall":
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z2, PLASTER, STONE)

        elif b.kind == "altar":
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z2, STONE_LIGHT, STONE)
            world.box(b.x1 + 16, b.y1 + 16, b.z2, b.x2 - 16, b.y2 - 16, b.z2 + 4, "#7c2323", CLOTH)
            world.box((b.x1 + b.x2) / 2 - 4, (b.y1 + b.y2) / 2 - 4, b.z2 + 4,
                      (b.x1 + b.x2) / 2 + 4, (b.y1 + b.y2) / 2 + 4, b.z2 + 72, GOLD, METAL)
            world.box((b.x1 + b.x2) / 2 - 22, (b.y1 + b.y2) / 2 - 4, b.z2 + 46,
                      (b.x1 + b.x2) / 2 + 22, (b.y1 + b.y2) / 2 + 4, b.z2 + 54, GOLD, METAL)

        elif b.kind == "gravestone":
            cx, cy = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z1 + 24, STONE_DARK, STONE)
            world.box(cx - 8, cy - 8, b.z1 + 24, cx + 8, cy + 8, b.z1 + 104, STONE_LIGHT, STONE)
            world.box(cx - 28, cy - 6, b.z1 + 66, cx + 28, cy + 6, b.z1 + 80, STONE_LIGHT, STONE)

        elif b.kind == "tomb":
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z1 + 52, STONE_DARK, STONE)
            world.box(b.x1 - 6, b.y1 - 6, b.z1 + 52, b.x2 + 6, b.y2 + 6, b.z2, LIMESTONE, STONE)
            world.ball((b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2, b.z2 + 8, 22, 110, 12, STONE_LIGHT, STONE)

        elif b.kind == "pillar":
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z2, STONE_DARK, STONE)
            world.box(b.x1 - 8, b.y1 - 8, b.z2 - 20, b.x2 + 8, b.y2 + 8, b.z2, LIMESTONE, STONE)

    # Extra non-colliding roofs over Great Hall, Stables, Chapel Nave, and Crypt ribs
    _gable_roof_y(world, 1088, 1472, -1536, -896, 208, 96, SHINGLE)     # Stables Barn roof
    _gable_roof_y(world, -928, -576, 1152, 1728, 352, 128, SLATE)       # Chapel Nave roof
    world.tube(-752, 1184, 470, 520, 18, 16, STONE_LIGHT, STONE, 6)     # Chapel bellcote
    _gable_roof_y(world, 896, 1920, 704, 1920, 416, 140, SHINGLE)       # Great Hall roof
    # Crypt open overhead vault ribs (so you feel underground yet can still glimpse the Bell Tower!)
    for ry in range(-960, 1080, 320):
        world.box(-2112, ry - 20, 224, -1408, ry + 20, 248, STONE_DARK, STONE)

    # ---- Items: 7 Perks, 5 Mystery Boxes, Pack-a-Punch, Parts ------------------------------
    for it in L.ITEMS:
        if it.kind == "perk":
            _perk_barrel(world, boards, labels, it.name, it.x, it.y, it.z, it.yaw)
        elif it.kind == "box":
            _mystery_trunk(world, boards, it.x, it.y, it.z, it.yaw)
        elif it.kind == "pap":
            # Pack-a-Punch furnace in the Crypt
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

    # ---- Decorative Props & Torches (carefully placed outside loops & spawns) --------------
    for name, x, y, z, yaw in (
        # Toll Yard
        ("brazier", 96, -336, 64, 0), ("brazier", 352, -336, 64, 0),
        ("brazier", 96, 560, 64, 0), ("brazier", 352, 560, 64, 0),
        ("crate", -320, -280, 64, 15), ("barrel", -328, -228, 64, 0),
        ("sack", -300, -196, 64, 25),
        # Upper Ward
        ("brazier", 0, 1120, 128, 0), ("brazier", 448, 1120, 128, 0),
        ("brazier", 0, 1568, 128, 0), ("brazier", 448, 1568, 128, 0),
        ("banner", 224, 1206, 480, 270),
        # Herb Garden
        ("beehive", -1290, 180, 64, 0), ("beehive", -1290, 232, 64, 0),
        ("beehive", -1290, 284, 64, 0),
        ("barrel", -510, 120, 64, 0), ("sack", -510, 160, 64, 0),
        # Stables
        ("hay", 1168, -1480, 64, 0), ("hay", 1392, -1480, 64, 0),
        ("brazier", 1280, -496, 64, 0),
        # Forge
        ("brazier", -160, -1184, 32, 0), ("brazier", 608, -1184, 32, 0),
        ("barrel", -310, -900, 32, 0), ("crate", 740, -1580, 32, 0),
        # Dry Ditch
        ("brazier", -896, -1690, 0, 0), ("crate", -520, -1480, 0, 10),
        # Great Hall
        ("pew", 1040, 1200, 128, 0), ("brazier", 1344, 1088, 128, 0),
        ("brazier", 1344, 1344, 128, 0), ("barrel", 1840, 1840, 128, 0),
        # Wall Walk
        ("brazier", 1632, 464, 192, 0), ("brazier", 1632, -288, 192, 0),
        # Chapel graveyard
        ("headstone", -1248, 1184, 128, 90), ("headstone", -1184, 1184, 128, 90),
        ("headstone", -1248, 1296, 128, 90), ("headstone", -1040, 1664, 128, 90),
        ("cross", -1040, 1520, 128, 0), ("brazier", -752, 1088, 128, 0),
        # Crypt
        ("brazier", -1904, 320, 0, 0), ("brazier", -1904, -320, 0, 0),
        ("brazier", -1616, 320, 0, 0), ("brazier", -1616, -320, 0, 0),
    ):
        put(name, x, y, z, yaw, bump=False)

    # ---- Outer Bohemian forest ring & hillside props (atmosphere outside the castle walls) ---
    for i in range(64):
        a = i / 64 * 2 * pi
        dist = 2500 + (i * 197) % 1300
        tx, ty = cos(a) * dist, sin(a) * dist
        # Keep clear of the castle footprint
        if -2380 < tx < 2240 and -2120 < ty < 2260:
            continue
        put("pine" if i % 3 else "oak_tree", tx, ty, -8, yaw=i * 37, bump=False, size=1.1 + (i % 4) * 0.25)

    # ---- Area Labels (floating overhead badges, toggled with L) ----------------------------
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
            # Power-locked iron portcullis gate into the Crypt
            m.box(-a, -8, 178, a, 8, 200, IRON, METAL)
            m.box(-a, -8, 0, a, 8, 20, IRON, METAL)
            t = -a + 10
            while t < a - 4:
                m.box(t - 4, -5, 0, t + 4, 5, 208, IRON, METAL)
                t += 22
        else:
            # Heavy banded oak castle barricade / timber gate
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

    # ---- Zombie Spawns ---------------------------------------------------------------------
    spawns = [
        {"n": s.name, "x": s.x, "y": s.y, "z": s.z, "zone": zkey}
        for zkey, spots in L.SPAWNS.items()
        for s in spots
    ]

    # ---- Zone rects, ground textures, minimap, indoor shading, bounds ----------------------
    zone_rects = [[*r, z.key] for z in L.ZONES for r in z.ground]
    for st in L.STAIRS:
        zone_rects.append([st.x1, st.y1, st.x2, st.y2, st.zone])

    areas = [[z.name, *r] for z in L.ZONES for r in z.ground]
    for st in L.STAIRS:
        areas.append([zone_names[st.zone], st.x1, st.y1, st.x2, st.y2])

    plan = [[*r, z.colour] for z in L.ZONES for r in z.ground]
    plan += [[st.x1, st.y1, st.x2, st.y2, "#8f8370"] for st in L.STAIRS]
    plan += [[b.x1, b.y1, b.x2, b.y2, "#3a2d22" if b.kind == "bell_tower" else "#5c4a38"] for b in L.STRUCTURES if b.kind != "hoist_pad"]

    # Ground shader splat data: red = cobbles/worn dirt, green = mud puddles, blue = mossy grass
    gravel = [
        ["line", 220, [[224, -480], [224, 560], [224, 1080], [224, 1680]]],
        ["line", 180, [[-1280, 0], [820, 0]]],
        ["line", 160, [[-1280, -1180], [820, -1180]]],
        ["line", 160, [[1280, -1600], [1280, -480]]],
        ["line", 140, [[-384, 1312], [860, 1312]]],
    ]
    worn = [[224, -128, 220], [224, 1344, 300], [-896, 0, 180], [1280, -1180, 180]]
    puddles = [[-896, -1180, 120], [-1080, -1560, 90], [64, -1560, 100], [360, -320, 72]]
    lush = [[-1160, 320, 180], [-680, 320, 160], [-1160, 1520, 220], [-1200, -1020, 140]]

    # Grass tufts grow only on outdoor earthy zones (not inside Great Hall, Chapel Nave, Crypt, etc.)
    grass = [
        [-1344, -576, -448, 640],    # Herb Garden
        [-1344, 704, -928, 1920],    # Chapel graveyard west
        [-1344, -1792, -448, -640],  # Dry Ditch edges
    ]

    land_box = [-2600, -2300, 5100, 4800]
    shadow_box = [-2250, 2050, -1950, 2050, -40, 800]
    plan_box = [-2240, -1920, 2050, 2050]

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
        "start": [start_spot.x, start_spot.y, round(pi / 2, 4)],  # face north toward Bell Tower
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
    """Ensure placed props do not block spawns or pinch any training loop below L.PINCH."""
    grid = L.walk_grid([d.n for d in L.DOORS])
    for x1, y1, z1, x2, y2, z2 in solids:
        # Ignore floor slabs themselves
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
