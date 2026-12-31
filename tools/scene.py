"""What Castle Zvonov (v0.8, the curved castle and its balcony) looks like in 3D.

tools/layout.py runs this when building docs/castle-3d.html.
"""
import json
import random
import sys
from math import cos, hypot, pi, radians, sin

import castle as C
import layout as L

(FLAT, SIDING, RIBBED, PLANKS, PLANKS_Y, GROUND, GRAVEL, ROOFING, GLASS,
 LEAVES, METAL, RUSTY, GLOW, WATER, STONE, PLYWOOD, BURNT, CHECK, BLINK,
 CLOTH, TWEED) = range(21)

# Pure weathered medieval stone palette (no brick)
LIMESTONE = "#888378"
ASHLAR = "#9a958b"
STONE_DARK = "#5f5b53"
MOSS_STONE = "#626655"
CRYPT_GRANITE = "#4f5258"
PLASTER = "#b5ad9c"
OAK = "#563b26"
DARK_OAK = "#362518"
TIMBER = "#5f4732"
SHINGLE = "#42342a"
SLATE = "#363d46"
DARK_SLATE = "#2b3038"
IRON = "#2a2d32"
GATE_IRON = "#4a4e55"
RUST_IRON = "#5b4a40"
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

    def spire(self, outline, z, tip, colour, pattern=FLAT):
        self.append(["k", [list(p) for p in outline], z, list(tip), colour, pattern])
        return self

    def upright(self, frame, shape, near, far, colour, pattern=FLAT):
        self.append(["u", *frame, [list(p) for p in shape], near, far, colour, pattern])
        return self

    def loft(self, low, high, z1, z2, colour, pattern=FLAT):
        self.append(["f", [list(p) for p in low], [list(p) for p in high], z1, z2, colour, pattern])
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


def _is_axis_rect(poly, eps=0.6):
    if len(poly) != 4:
        return False
    x1, y1, x2, y2 = L.poly_bbox(poly)
    for x, y in poly:
        if (abs(x - x1) > eps and abs(x - x2) > eps) or (abs(y - y1) > eps and abs(y - y2) > eps):
            return False
    return True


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


def _make_wall_building_model(tag, b):
    """Build a detailed local-space medieval wall-hugging building (X = depth away from wall)."""
    m = model(tag)
    hw = b.width * 0.5
    d = b.depth
    h = b.h_wall
    wall_col = {
        "stone": LIMESTONE,
        "moss_stone": MOSS_STONE,
        "dark_stone": CRYPT_GRANITE,
        "plaster": PLASTER,
        "wood": OAK,
    }[b.wall_mat]
    wall_pat = PLANKS if b.wall_mat == "wood" else STONE
    roof_col = {"slate": SLATE, "dark_slate": DARK_SLATE, "shingle": SHINGLE}[b.roof_mat]
    plinth_col = CRYPT_GRANITE if b.wall_mat == "dark_stone" else MOSS_STONE

    m.box(-4, -hw, -32, d, hw, 52, plinth_col, STONE)
    m.box(-4, -hw, 52, d, hw, h, wall_col, wall_pat)

    if b.wall_mat in ("plaster", "wood"):
        beam = DARK_OAK
        m.box(d - 2, -hw - 2, 50, d + 4, hw + 2, 60, beam)
        m.box(d - 2, -hw - 2, h - 10, d + 4, hw + 2, h + 2, beam)
        for py in (-hw - 2, 0, hw - 6):
            m.box(d - 2, py, 52, d + 4, py + 8, h, beam)
        for sy in (-hw - 3, hw - 5):
            m.box(-4, sy, h - 10, d + 3, sy + 8, h, beam)

    if b.roof_style == "lean":
        m.slab(1, -hw - 10, hw + 10, [(-6, h), (d + 14, h), (-6, h + b.roof_h)], roof_col, ROOFING)
    elif b.roof_style == "gable":
        m.slab(1, -hw - 12, hw + 12, [(-6, h), (d + 14, h), (d * 0.5, h + b.roof_h)], roof_col, ROOFING)
    else:
        r_base = max(hw, d * 0.55) * 1.28
        m.tube(d * 0.5, 0, h, h + b.roof_h, r_base, 4, roof_col, ROOFING, 4)
        m.tube(d * 0.5, 0, h + b.roof_h, h + b.roof_h + 24, 3, 2, IRON, METAL, 6)

    if b.chimney:
        m.box(d * 0.22, hw * 0.35, h - 8, d * 0.48, hw * 0.65, h + b.roof_h + 44, ASHLAR, STONE)
        m.box(d * 0.20, hw * 0.32, h + b.roof_h + 40, d * 0.50, hw * 0.68, h + b.roof_h + 50, STONE_DARK, STONE)

    if b.glow:
        win_z = min(h - 36, max(84, h * 0.56))
        win_ys = (-hw * 0.42, hw * 0.42) if b.width >= 210 else (0,)
        for wy in win_ys:
            m.box(d - 1, wy - 14, win_z - 16, d + 4, wy + 14, win_z + 16, DARK_OAK)
            m.box(d + 1, wy - 9, win_z - 11, d + 5, wy + 9, win_z + 11, TORCH_GLOW, GLOW)

    if h >= 164:
        m.box(d - 1, -22, 0, d + 4, 22, 86, DARK_OAK, PLANKS)
        m.box(d - 2, -26, 84, d + 6, 26, 94, STONE_DARK, STONE)


def _round_tower(world, cx, cy, z1, z2, r=92, roof_h=160, col=LIMESTONE, roof_col=SLATE):
    world.tube(cx, cy, z1, z2, r * 1.06, r, col, STONE, 20)
    world.tube(cx, cy, z1, z1 + 150, r * 1.2, r * 1.05, MOSS_STONE, STONE, 20)
    world.tube(cx, cy, z2, z2 + 22, r * 1.10, r * 1.14, STONE_DARK, STONE, 20)
    world.tube(cx, cy, z2 + 22, z2 + 22 + roof_h, r * 1.18, 4, roof_col, ROOFING, 20)
    world.tube(cx, cy, z2 + 22 + roof_h, z2 + 54 + roof_h, 3, 2, IRON, METAL, 6)
    for k in range(4):
        a = k * pi / 2 + pi / 4
        sx, sy = cx + cos(a) * (r + 1), cy + sin(a) * (r + 1)
        world.box(sx - 5, sy - 5, z2 - 96, sx + 5, sy + 5, z2 - 36, "#181715")


def _gable_roof_y(world, x1, x2, y1, y2, z_base, peak_h, col=SLATE):
    mx = (x1 + x2) / 2
    world.slab(1, y1, y2, [(x1 - 12, z_base), (x2 + 12, z_base), (mx, z_base + peak_h)], col, ROOFING)


def _gable_roof_x(world, x1, x2, y1, y2, z_base, peak_h, col=SLATE):
    my = (y1 + y2) / 2
    world.slab(0, x1, x2, [(y1 - 12, z_base), (y2 + 12, z_base), (my, z_base + peak_h)], col, ROOFING)


def _archway(world, d, col=ASHLAR):
    """The wall above a doorway, and a little roof over the Wall Walk gatehouses. L.ARCHES makes the opening round."""
    crown, z_top = L.door_arch(d)
    world.box(d.x1, d.y1, crown, d.x2, d.y2, z_top, col, STONE)
    if d.z == 208:
        if d.x2 - d.x1 > d.y2 - d.y1:
            world.box(d.x1 - 36, d.y1, 256, d.x1, d.y2, z_top, col, STONE)
            world.box(d.x2, d.y1, 256, d.x2 + 36, d.y2, z_top, col, STONE)
            _gable_roof_x(world, d.x1 - 40, d.x2 + 40, d.y1 - 24, d.y2 + 24, z_top, 68, SLATE)
        else:
            world.box(d.x1, d.y1 - 36, 256, d.x2, d.y1, z_top, col, STONE)
            world.box(d.x1, d.y2, 256, d.x2, d.y2 + 36, z_top, col, STONE)
            _gable_roof_y(world, d.x1 - 24, d.x2 + 24, d.y1 - 40, d.y2 + 40, z_top, 68, SLATE)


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
    poly_floors, poly_walls = [], []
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

    # ---- 1. Stacked 3-Story Castle Floors, Bailey Yards, 360° Wall Walk & Stairs -----------
    floor_solids = []
    zone_cols = {
        "start_zone":   "#837d72",
        "keep_f2_zone": "#6b5038",
        "keep_f3_zone": "#89847a",
        "south_bailey": "#7e786d",
        "east_bailey":  "#6f5f4b",
        "west_bailey":  "#586a3f",
        "forge_zone":   "#5f5852",
        "north_bailey": "#646a56",
        "crypt_zone":   "#4c4f56",
        "wall_zone":    "#868278",
    }
    for fs in L.FLOOR_SLABS:
        col = "#736e66" if fs.is_stair else zone_cols[fs.zone]
        pat = STONE if (fs.is_stair or fs.zone in ("start_zone", "keep_f3_zone", "south_bailey", "wall_zone", "crypt_zone", "forge_zone")) else (
            PLANKS if fs.zone == "keep_f2_zone" else GROUND
        )
        world.slab(2, fs.z_bot, fs.z, fs.poly, col, pat)
        x1, y1, x2, y2 = L.poly_bbox(fs.poly)
        if _is_axis_rect(fs.poly):
            floor_solids.append([x1, y1, fs.z_bot, x2, y2, fs.z])
            solids.append([x1, y1, fs.z_bot, x2, y2, fs.z])
        else:
            poly_floors.append([x1, y1, fs.z_bot, x2, y2, fs.z, fs.poly])

    # ---- 2. Concentric Curtain Walls, 4-Level Castle Keep Walls & Radial Dividers ----------
    for w in L.WALLS:
        if w.kind == "crypt" or "Crypt" in w.name:
            col = CRYPT_GRANITE
        elif w.kind in ("curtain", "parapet"):
            col = LIMESTONE
        elif w.kind in ("keep", "keep_parapet"):
            col = ASHLAR
        elif w.kind == "rail":
            col = STONE_DARK
        else:
            col = LIMESTONE
        world.slab(2, w.z1, w.z2, w.poly, col, STONE)
        if _is_axis_rect(w.poly):
            x1, y1, x2, y2 = L.poly_bbox(w.poly)
            solids.append([x1, y1, w.z1, x2, y2, w.z2])
        else:
            x1, y1, x2, y2 = L.poly_bbox(w.poly)
            poly_walls.append([x1, y1, w.z1, x2, y2, w.z2, w.poly])

    # See-through walls: windows, the balcony railing, rooftop edges, and the open Atrium balustrades
    for _, poly, z1, z2 in L.CLIPS:
        x1, y1, x2, y2 = L.poly_bbox(poly)
        poly_walls.append([x1, y1, z1, x2, y2, z2, poly])
    for x1, y1, x2, y2 in (
        (L.ATRIUM_X1 - 16, L.ATRIUM_Y1 - 16, L.ATRIUM_X2 + 16, L.ATRIUM_Y1),
        (L.ATRIUM_X1 - 16, L.ATRIUM_Y2, L.ATRIUM_X2 + 16, L.ATRIUM_Y2 + 16),
        (L.ATRIUM_X1 - 16, L.ATRIUM_Y1, L.ATRIUM_X1, L.ATRIUM_Y2),
        (L.ATRIUM_X2, L.ATRIUM_Y1, L.ATRIUM_X2 + 16, L.ATRIUM_Y2),
    ):
        solids.append([x1, y1, 304, x2, y2, 432])

    # ---- 3. 8 Outer Bastion Towers + the Castle's Tower Tops, Roofs & Trim ----------------------
    for k in (1, 4, 7, 10, 13, 16, 19, 22):
        tx, ty = L.OVAL_OUT[k]
        z_top = 420 if ty >= 192 else 360
        col = CRYPT_GRANITE if tx < -1800 else (MOSS_STONE if ty < -500 and tx < 0 else LIMESTONE)
        _round_tower(world, tx, ty, -32, z_top, r=96, roof_h=168, col=col, roof_col=SLATE)

    for _, poly, z1, z2 in C.tower_tops():
        world.slab(2, z1, z2, poly, STONE_DARK, STONE)
        x1, y1, x2, y2 = L.poly_bbox(poly)
        poly_walls.append([x1, y1, z1, x2, y2, z2, poly])
    for name, poly, z, tip in C.roofs():
        world.spire(poly, z, tip, LIMESTONE if "Prow" in name else DARK_SLATE, STONE if "Prow" in name else ROOFING)
        if "Prow" not in name:
            world.tube(tip[0], tip[1], tip[2] - 6, tip[2] + 30, 2.5, 1.5, GOLD, METAL, 6)
            world.ball(tip[0], tip[1], tip[2] + 4, 5, 5, 5, GOLD, METAL)
    trim = {"beam": DARK_OAK, "post": LIMESTONE, "pinnacle": ASHLAR}
    for kind, poly, z1, z2 in C.details():
        world.slab(2, z1, z2, poly, trim[kind], PLANKS if kind == "beam" else STONE)

    for kind, poly, z1, z2 in L.TIMBERS:
        world.slab(2, z1, z2, poly, *((TIMBER, BURNT) if kind == "timber" else (LIMESTONE, STONE)))
    for _, frame, shape, near, far in L.BRACES:
        world.upright(frame, shape, near, far, TIMBER, BURNT)

    stone = {"footing": MOSS_STONE, "merlon": ASHLAR, "cap": LIMESTONE, "rock": LIMESTONE}
    for what, low, high, z1, z2 in L.WORN_STONE:
        world.loft(low, high, z1, z2, stone[what], STONE)

    # ---- 4. 14 Exterior + 14 Interior Wall-Hugging Medieval Buildings ----------------------
    for idx, ob in enumerate(L.OUTER_BUILDINGS):
        tag = f"outer_{idx}"
        _make_wall_building_model(tag, ob)
        g = L.building_geom(ob)
        ax = (g["bl"][0] + g["br"][0]) * 0.5
        ay = (g["bl"][1] + g["br"][1]) * 0.5
        put(tag, ax, ay, 0, yaw=g["yaw"], bump=False, size=1)
        if ob.wall_mat in ("wood", "plaster"):
            nx, ny = g["n"]
            tx, ty = g["t"]
            put("barrel" if idx % 2 == 0 else "crate", ax + nx * (ob.depth + 24) + tx * (ob.width * 0.28),
                ay + ny * (ob.depth + 24) + ty * (ob.width * 0.28), -8, yaw=g["yaw"], bump=False)

    for idx, ib in enumerate(L.INNER_BUILDINGS):
        tag = f"inner_{idx}"
        _make_wall_building_model(tag, ib)
        g = L.building_geom(ib)
        ax = (g["bl"][0] + g["br"][0]) * 0.5
        ay = (g["bl"][1] + g["br"][1]) * 0.5
        put(tag, ax, ay, ib.base_z, yaw=g["yaw"], bump=False, size=1)
        # Solid collision polygon so players & zombies walk cleanly around every inner-wall building
        x1, y1, x2, y2 = L.poly_bbox(g["poly"])
        poly_walls.append([x1, y1, ib.base_z - 32, x2, y2, ib.base_z + ib.h_wall, g["poly"]])
        if ib.wall_mat in ("wood", "plaster"):
            nx, ny = g["n"]
            tx, ty = g["t"]
            put("barrel" if idx % 2 == 0 else "crate", ax + nx * (ib.depth + 24) + tx * (ib.width * 0.28),
                ay + ny * (ib.depth + 24) + ty * (ib.width * 0.28), ib.base_z, yaw=g["yaw"], bump=False)

    # ---- 5. All 19 Doorway Archways & 4 Cardinal Wall Walk Gatehouses ----------------------
    for d in L.DOORS:
        _archway(world, d, col=CRYPT_GRANITE if d.n in (12, 13) else ASHLAR)
    for what, frame, shape, near, far in L.ARCHES:
        world.upright(frame, shape, near, far, LIMESTONE if what == "ring" else ASHLAR, STONE)

    # Castle Zvonov heraldic sign above South Main Portcullis (Door 1)
    world.box(-108, -518, 416, 108, -512, 488, IRON, METAL)
    boards.append(["castle", 0, -519.5, 452, 270, 200, 64])

    # ---- 6. 4-Level Central Castle Belfry Pavilion Roof, Nave Colonnade, Altar & Crypt -----
    # Covered pitched slate roof over Floor 3 central Belfry Pavilion (-336..336, -240..368, Z=624)
    _gable_roof_x(world, -344, 344, -244, 372, 624, 116, SLATE)
    # Stone frieze beams connecting the 4 Belfry corner piers at Z=596..624
    world.box(-320, -224, 596, 320, -176, 624, ASHLAR, STONE)
    world.box(-320, 304, 596, 320, 352, 624, ASHLAR, STONE)
    world.box(-320, -176, 596, -272, 304, 624, ASHLAR, STONE)
    world.box(272, -176, 596, 320, 304, 624, ASHLAR, STONE)

    for b in L.STRUCTURES:
        if b.kind in ("pillar", "crypt_pillar"):
            poly_walls.append([b.x1, b.y1, b.z1, b.x2, b.y2, b.z2, L.pillar_poly(b)])
        else:
            solids.append([b.x1, b.y1, b.z1, b.x2, b.y2, b.z2])

        if b.kind == "bell_tower":
            cx, cy = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
            # Lower stone belfry shaft rising through pavilion roof (448..648)
            world.box(b.x1, b.y1, 448, b.x2, b.y2, 648, LIMESTONE, STONE)
            world.box(b.x1 - 10, b.y1 - 10, 640, b.x2 + 10, b.y2 + 10, 658, STONE_DARK, STONE)
            # Open 4-pier belfry lantern (658..784) housing the Great Bronze Bell
            for px in (b.x1 + 8, b.x2 - 44):
                for py in (b.y1 + 8, b.y2 - 44):
                    world.box(px, py, 658, px + 36, py + 36, 784, ASHLAR, STONE)
            world.tube(cx, cy, 686, 752, 46, 20, BRONZE, METAL, 14)
            world.ball(cx, cy, 752, 22, 22, 12, BRONZE, METAL)
            world.ball(cx, cy, 678, 14, 14, 14, TORCH_GLOW, GLOW)
            # Soaring gothic slate spire up to Z = 960!
            world.tube(cx, cy, 784, 938, 172, 6, DARK_SLATE, ROOFING, 4)
            world.tube(cx, cy, 938, 960, 4, 2, GOLD, METAL, 6)

        elif b.kind == "altar":
            cx, cy = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
            # Stepped Holy Roman limestone dais & crimson altar cloth + golden candlesticks & cross
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z1 + 14, ASHLAR, STONE)
            world.box(b.x1 + 14, b.y1 + 12, b.z1 + 14, b.x2 - 14, b.y2 - 12, b.z2 - 8, LIMESTONE, STONE)
            world.box(b.x1 + 10, b.y1 + 8, b.z2 - 8, b.x2 - 10, b.y2 - 8, b.z2, ASHLAR, STONE)
            world.box(b.x1 + 24, b.y1 + 6, b.z1 + 22, b.x2 - 24, b.y1 + 14, b.z2 - 2, "#7c2323", CLOTH)
            world.box(cx - 5, cy - 5, b.z2, cx + 5, cy + 5, b.z2 + 76, GOLD, METAL)
            world.box(cx - 24, cy - 4, b.z2 + 48, cx + 24, cy + 4, b.z2 + 58, GOLD, METAL)
            for ox in (-64, 64):
                world.tube(cx + ox, cy, b.z2, b.z2 + 24, 6, 4, GOLD, METAL, 8)
                world.ball(cx + ox, cy, b.z2 + 28, 5, 5, 7, TORCH_GLOW, GLOW)

        elif b.kind in ("crypt_pillar", "pillar"):
            cx, cy, r = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2, (b.x2 - b.x1) / 2
            col, trim_col = (CRYPT_GRANITE, STONE_DARK) if b.kind == "crypt_pillar" else (STONE_DARK, ASHLAR)
            world.tube(cx, cy, b.z1, b.z2, r * .98, r * .92, col, STONE, 16)
            world.tube(cx, cy, b.z1, b.z1 + 10, r * 1.24, r * 1.2, trim_col, STONE, 16)
            world.tube(cx, cy, b.z1 + 10, b.z1 + 20, r * 1.2, r, trim_col, STONE, 16)
            world.tube(cx, cy, b.z2 - 26, b.z2 - 8, r * .95, r * 1.28, trim_col, STONE, 16)
            world.tube(cx, cy, b.z2 - 8, b.z2, r * 1.3, r * 1.3, trim_col, STONE, 16)

        elif b.kind == "post":
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z2, DARK_OAK, PLANKS)

        elif b.kind == "table":
            world.box(b.x1, b.y1, b.z1 + 32, b.x2, b.y2, b.z2, OAK, PLANKS)
            for tx in (b.x1 + 36, (b.x1 + b.x2) / 2, b.x2 - 36):
                world.box(tx - 8, b.y1 + 12, b.z1, tx + 8, b.y2 - 12, b.z1 + 32, DARK_OAK)

        elif b.kind == "cart":
            world.box(b.x1, b.y1, b.z1 + 22, b.x2, b.y2, b.z1 + 42, OAK, PLANKS_Y)
            world.box(b.x1 + 4, b.y1 + 4, b.z1 + 42, b.x2 - 4, b.y2 - 4, b.z1 + 66, DARK_OAK, PLANKS_Y)
            world.box(b.x1 + 16, b.y1 + 24, b.z1 + 66, b.x2 - 16, b.y2 - 24, b.z1 + 84, STRAW)
            for wx in (b.x1 - 4, b.x2 + 4):
                world.wheel(0, wx, (b.y1 + b.y2) / 2, b.z1 + 26, 26, 8, DARK_OAK)

        elif b.kind == "wagon":
            world.box(b.x1, b.y1, b.z1 + 18, b.x2, b.y2, b.z1 + 48, STRAW)
            world.box(b.x1 + 6, b.y1 + 6, b.z1 + 8, b.x2 - 6, b.y2 - 6, b.z1 + 22, OAK, PLANKS)

        elif b.kind == "well":
            cx, cy = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
            world.tube(cx, cy, b.z1, b.z1 + 40, 56, 54, MOSS_STONE, STONE, 12)
            world.tube(cx, cy, b.z1 + 24, b.z1 + 26, 40, 40, "#1c3f52", WATER, 10)
            for px in (cx - 46, cx + 46):
                world.rod((px, cy, b.z1 + 36), (px, cy, b.z1 + 112), 8, DARK_OAK)
            world.tube(cx, cy, b.z1 + 110, b.z1 + 158, 72, 6, SLATE, ROOFING, 4)

        elif b.kind == "smithy":
            cx, cy = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
            world.box(b.x1 + 8, b.y1 + 8, b.z1, b.x2 - 8, b.y2 - 8, b.z1 + 56, STONE_DARK, STONE)
            world.box(b.x1 + 28, b.y1 + 28, b.z1 + 56, b.x2 - 28, b.y2 - 28, b.z1 + 84, FORGE_GLOW, GLOW)
            world.box(cx - 28, cy - 28, b.z1 + 84, cx + 28, cy + 28, b.z1 + 240, ASHLAR, STONE)
            world.wheel(1, -1480, -960, 108, 84, 28, DARK_OAK, PLANKS)
            boards.append(["power", -1440, -912, 118, 0, 96, 36])

        elif b.kind == "gravestone":
            cx, cy = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z1 + 24, MOSS_STONE, STONE)
            world.box(cx - 10, cy - 10, b.z1 + 24, cx + 10, cy + 10, b.z1 + 136, LIMESTONE, STONE)
            world.box(cx - 38, cy - 8, b.z1 + 88, cx + 38, cy + 8, b.z1 + 104, LIMESTONE, STONE)

        elif b.kind == "tomb":
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z1 + 52, CRYPT_GRANITE, STONE)
            world.box(b.x1 - 6, b.y1 - 6, b.z1 + 52, b.x2 + 6, b.y2 + 6, b.z2, LIMESTONE, STONE)

    # ---- 7. Perks, Mystery Boxes, Pack-a-Punch, Power Switch & Quest Parts -----------------
    for it in L.ITEMS:
        if it.kind == "perk":
            _perk_barrel(world, boards, labels, it.name, it.x, it.y, it.z, it.yaw)
        elif it.kind == "box":
            _mystery_trunk(world, boards, it.x, it.y, it.z, it.yaw)
        elif it.kind == "pap":
            # North-facing Pack-a-Punch shrine inside Underground Crypt Basement (B1, Z=-128)
            world.box(it.x - 52, it.y - 44, it.z, it.x + 52, it.y + 28, it.z + 116, "#2c2836", STONE)
            world.box(it.x - 36, it.y + 26, it.z + 24, it.x + 36, it.y + 34, it.z + 78, PAP_GLOW, GLOW)
            boards.append(["pap", it.x, it.y + 32, it.z + 96, 90, 88, 28])
            label("Pack-a-Punch", it.x, it.y + 20, it.z + 144, 26, "#d0bfff")
        elif it.kind == "power":
            world.box(it.x - 16, it.y - 16, it.z, it.x + 16, it.y + 16, it.z + 52, IRON, METAL)
            world.box(it.x - 6, it.y - 6, it.z + 52, it.x + 6, it.y + 6, it.z + 64, FORGE_GLOW, GLOW)
            label("Power Switch", it.x, it.y, it.z + 94, 24, "#ffd43b")
        elif it.kind == "part":
            world.box(it.x - 14, it.y - 14, it.z, it.x + 14, it.y + 14, it.z + 28, "#705330", PLANKS)
            world.ball(it.x, it.y, it.z + 36, 9, 9, 9, GOLD, GLOW)

    # ---- 8. Braziers, Banners & Exterior Forest Ring ---------------------------------------
    for name, x, y, z, yaw in (
        # Underground Crypt Basement (B1, Z=-128) braziers
        ("brazier", -288, -320, -128, 0), ("brazier", 288, -320, -128, 0),
        ("brazier", -288,  224, -128, 0), ("brazier", 288,  224, -128, 0),
        # Great Chapel Hall (F1, Z=64) warm nave braziers
        ("brazier", -256, -320, 64, 0), ("brazier", 256, -320, 64, 0),
        ("brazier", -224,  320, 64, 0), ("brazier", 224,  320, 64, 0),
        # Triforium Balcony Gallery (F2, Z=256 — placed cleanly on South & North balconies, clear of Atrium!)
        ("brazier", -192, -320, 256, 0), ("brazier", 192, -320, 256, 0),
        ("brazier", -192,  352, 256, 0), ("brazier", 192,  352, 256, 0),
        # Belfry Crown (F3, Z=448) rooftop braziers & banners
        ("brazier", -352, -256, 448, 0), ("brazier", 352, -256, 448, 0),
        ("brazier", -352,  384, 448, 0), ("brazier", 352,  384, 448, 0),
        *(("banner", x, y, 424, yaw) for x, y, yaw in (
            (980, 90, 0), (980, 310, 0), (-980, 90, 180), (-980, 310, 180), (-122, 900, 90), (122, 900, 90))),
        # Wrap-around balcony braziers, just inside the railing
        *(("brazier", x, y, 256, 0) for x, y in ((-84, -735), (84, -735), (-520, -700), (520, -700), (-1070, -175), (1070, -175),
                                                (-1120, 30), (1120, 30), (-1120, 370), (1120, 370), (-452, 790), (452, 790))),
        # Bailey courtyards & 360° Wall Walk braziers
        ("brazier", -150, -760, 64, 0), ("brazier", 150, -760, 64, 0),
        ("brazier", 1020, 60, 64, 0),  ("brazier", 1020, 340, 64, 0),
        ("brazier", -1020, 60, 64, 0), ("brazier", -1020, 340, 64, 0),
        ("brazier", -1152, -768, 32, 0), ("brazier", -1152, 864, 64, 0),
        ("brazier", 2144, 320, 208, 0), ("brazier", 0, 1920, 208, 0),
        ("brazier", -2144, 64, 208, 0), ("brazier", 0, -1792, 208, 0),
    ):
        put(name, x, y, z, yaw, bump=False)

    for i in range(60):
        a = i / 60 * 2 * pi
        rx, ry = 2900 + (i * 197) % 1000, 2600 + (i * 163) % 900
        put("pine" if i % 3 else "oak_tree", cos(a) * rx, 64 + sin(a) * ry, -8, yaw=i * 37, bump=False, size=1.1 + (i % 4) * 0.25)

    for z in L.ZONES:
        hx, hy = L.home_of(z.key)
        off_z = 120 if z.key in ("start_zone", "keep_f2_zone", "crypt_zone") else 210
        label(z.name, hx, hy, z.z + off_z, 44, "#ffe8b0")

    # ---- 9. Doors, Spawns, Zone Volumes & Minimap Data -------------------------------------
    doors = []
    zone_names = {z.key: z.name for z in L.ZONES}
    for d in L.DOORS:
        m = Shapes()
        long_x = (d.x2 - d.x1) > (d.y2 - d.y1)
        cx, cy = (d.x1 + d.x2) / 2, (d.y1 + d.y2) / 2
        bars, rim = C.gate(L.door_arch(d)[0] - d.z, close=d.cost == 0)
        for what, x1, x2, z1, z2 in bars:
            if what == "bar":
                m.tube((x1 + x2) / 2, 0, z1, z2, 3, 3, GATE_IRON, METAL, 8)
                if d.cost == 0:
                    m.tube((x1 + x2) / 2, 0, 0, z1 + 4, .5, 3.4, GATE_IRON, METAL, 6)
            else:
                m.box(x1, -5, z1, x2, 5, z2, RUST_IRON if what == "band" else GATE_IRON, METAL)
        for shape in rim:
            m.upright((0, 0, 1, 0), shape, -5, 5, GATE_IRON, METAL)
        for s in (-46, 46) if d.cost else ():
            m.ball(s, 0, 97.5, 9, 7, 9, GATE_IRON, METAL)  # a boss on the middle band, either side
        doors.append({
            "n": d.n,
            "zones": [d.a, d.b],
            "to": [zone_names[d.a], zone_names[d.b]],
            "cost": d.cost,
            "z": d.z,
            "rect": [d.x1, d.y1, d.x2, d.y2],
            "at": [cx, cy, 0 if long_x else 90],
            "shapes": m,
            "parts": [],
            "solid": [d.x1, d.y1, d.z, d.x2, d.y2, d.z + 188],
        })

    spawns = [
        {"n": s.name, "x": s.x, "y": s.y, "z": s.z, "zone": zkey}
        for zkey, spots in L.SPAWNS.items()
        for s in spots
    ]

    # Z-aware zoneRects & areas for 4-level castle + bailey yards!
    zone_rects, areas = [], []
    for z in L.ZONES:
        if z.key == "wall_zone":
            continue
        for poly, z1, z2 in L.ZONE_VOLUMES[z.key]:
            x1, y1, x2, y2 = L.poly_bbox(poly)
            zone_rects.append([x1, y1, x2, y2, z.key, z1, z2, poly])
            areas.append([z.name, x1, y1, x2, y2, z1, z2, poly])
    for st in L.STAIRS:
        zone_rects.append([st.x1, st.y1, st.x2, st.y2, st.zone, min(st.z_from, st.z_to) - 8, max(st.z_from, st.z_to) + 128])
        areas.append([zone_names[st.zone], st.x1, st.y1, st.x2, st.y2, min(st.z_from, st.z_to) - 8, max(st.z_from, st.z_to) + 128])

    plan_polys = [[L.building_geom(b)["poly"], "#6d5b49" if b.roof_mat == "shingle" else "#48525e"] for b in L.OUTER_BUILDINGS]
    plan_polys += [[poly, z.colour] for z in L.ZONES if z.key not in ("keep_f2_zone", "keep_f3_zone", "crypt_zone") for poly in L.ZONE_POLYS[z.key]]
    plan_polys += [[L.building_geom(b)["poly"], "#6d5b49" if b.roof_mat == "shingle" else "#48525e"] for b in L.INNER_BUILDINGS]
    plan_polys += [[L.rect_poly(st.x1, st.y1, st.x2, st.y2), "#8f8370"] for st in L.STAIRS]
    plan_polys += [[L.rect_poly(b.x1, b.y1, b.x2, b.y2), "#3a3834" if "bell" in b.kind else "#5c5750"] for b in L.STRUCTURES if 0 <= b.z1 < 240]
    plan_polys += [[C.ROOMS[name], "#585d66"] for name in C.TOWERS]

    gravel = [
        ["line", 180, [[0, -1600], [0, -500]]],
        ["line", 180, [[0, 880], [0, 1744]]],
        ["line", 160, [[-1960, 64], [-1060, 64], [-960, 200]]],
        ["line", 160, [[960, 200], [1060, 64], [1960, 64]]],
    ]
    worn = [[0, -960, 220], [1120, 64, 220], [-1120, 64, 220], [0, 1120, 220]]
    puddles = [[-1280, -960, 110], [-1280, 1024, 110], [1152, -700, 90]]
    lush = [[-1280, 200, 180], [-1280, -200, 160], [0, 1280, 180]]
    grass = [[-1900, -512, -768, 640], [-768, 640, 768, 1700]]

    start_spot = L.STARTS[0]
    return {
        "models": MODELS,
        "world": world,
        "place": place,
        "floors": floor_solids,
        "polyFloors": poly_floors,
        "solids": [[round(v, 1) for v in s] for s in solids],
        "polyWalls": poly_walls,
        "ovalPoly": L.OVAL_MID_OUT,
        "ovalIn": L.OVAL_IN,
        "ovalMidIn": L.OVAL_MID_IN,
        "ovalOut": L.OVAL_OUT,
        "boards": boards,
        "labels": labels,
        "doors": doors,
        "spawns": spawns,
        "start": [start_spot.x, start_spot.y, round(pi / 2, 4), start_spot.z],
        "areas": areas,
        "zoneRects": zone_rects,
        "plan": [],
        "planPolys": plan_polys,
        "gravel": gravel,
        "worn": worn,
        "puddles": puddles,
        "lush": lush,
        "inside": [list(r) for r in L.INDOORS],
        "grass": grass,
        "covered": [[b.x1, b.y1, b.x2, b.y2] for b in L.STRUCTURES if 0 <= b.z1 < 240]
                   + [list(L.poly_bbox(p)) for p in C.SOLID],
        "jumps": [[z.name, *L.home_of(z.key), z.z] for z in L.ZONES] + [["Wrap-around Balcony", 0, -620, 256]],
        "landBox": [-2900, -2600, 5800, 5300],
        "shadowBox": [-2688, 2688, -2368, 2496, -180, 1020],
        "planBox": [-2688, -2368, 2688, 2496],
        "size": [L.GX, L.GY, L.GW * L.STEP, L.GH * L.STEP],
        "routes": [[r.key, r.name, bool(r.closed), r.points] for r in L.ROUTES],
    }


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
