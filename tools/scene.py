"""What Castle Zvonov (v0.5 expanded concentric fortress + exterior village) looks like in 3D.

tools/layout.py runs this when building docs/castle-3d.html.
"""
import json
import random
import sys
from math import cos, hypot, pi, radians, sin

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
SHINGLE = "#42342a"
SLATE = "#363d46"
DARK_SLATE = "#2b3038"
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


def _make_outer_building_model(idx, ob):
    """Build a detailed local-space medieval building clinging to OVAL_OUT (X = outward depth)."""
    m = model(f"outer_{idx}")
    hw = ob.width * 0.5
    d = ob.depth
    h = ob.h_wall
    wall_col = {
        "stone": LIMESTONE,
        "moss_stone": MOSS_STONE,
        "dark_stone": CRYPT_GRANITE,
        "plaster": PLASTER,
        "wood": OAK,
    }[ob.wall_mat]
    wall_pat = PLANKS if ob.wall_mat == "wood" else STONE
    roof_col = {"slate": SLATE, "dark_slate": DARK_SLATE, "shingle": SHINGLE}[ob.roof_mat]
    plinth_col = CRYPT_GRANITE if ob.wall_mat == "dark_stone" else MOSS_STONE

    # Grounded stone foundation plinth + main wall volume
    m.box(-6, -hw, -32, d, hw, 56, plinth_col, STONE)
    m.box(-6, -hw, 56, d, hw, h, wall_col, wall_pat)

    # Half-timber framing beams on plaster/wood cottages
    if ob.wall_mat in ("plaster", "wood"):
        beam = DARK_OAK
        m.box(d - 2, -hw - 2, 54, d + 4, hw + 2, 64, beam)
        m.box(d - 2, -hw - 2, h - 10, d + 4, hw + 2, h + 2, beam)
        for py in (-hw - 2, 0, hw - 6):
            m.box(d - 2, py, 56, d + 4, py + 8, h, beam)
        # Side eaves beam
        for sy in (-hw - 3, hw - 5):
            m.box(-4, sy, h - 10, d + 3, sy + 8, h, beam)

    # Pitched medieval roof
    if ob.roof_style == "lean":
        m.slab(1, -hw - 10, hw + 10, [(-8, h), (d + 14, h), (-8, h + ob.roof_h)], roof_col, ROOFING)
    elif ob.roof_style == "gable":
        m.slab(1, -hw - 12, hw + 12, [(-8, h), (d + 14, h), (d * 0.5, h + ob.roof_h)], roof_col, ROOFING)
    else:  # hip / dovecote spire
        r_base = max(hw, d * 0.55) * 1.28
        m.tube(d * 0.5, 0, h, h + ob.roof_h, r_base, 4, roof_col, ROOFING, 4)
        m.tube(d * 0.5, 0, h + ob.roof_h, h + ob.roof_h + 24, 3, 2, IRON, METAL, 6)

    # Optional stone chimney rising above ridge
    if ob.chimney:
        m.box(d * 0.22, hw * 0.35, h - 8, d * 0.48, hw * 0.65, h + ob.roof_h + 44, ASHLAR, STONE)
        m.box(d * 0.20, hw * 0.32, h + ob.roof_h + 40, d * 0.50, hw * 0.68, h + ob.roof_h + 50, STONE_DARK, STONE)

    # Optional warm amber glowing windows + timber shutters on front face
    if ob.glow:
        win_z = min(h - 36, max(84, h * 0.56))
        win_ys = (-hw * 0.42, hw * 0.42) if ob.width >= 210 else (0,)
        for wy in win_ys:
            m.box(d - 1, wy - 14, win_z - 16, d + 4, wy + 14, win_z + 16, DARK_OAK)
            m.box(d + 1, wy - 9, win_z - 11, d + 5, wy + 9, win_z + 11, TORCH_GLOW, GLOW)

    # Dark oak front door on taller cottages & barbicans
    if h >= 170:
        m.box(d - 1, -22, 0, d + 4, 22, 86, DARK_OAK, PLANKS)
        m.box(d - 2, -26, 84, d + 6, 26, 94, STONE_DARK, STONE)


def _merlons_along(world, poly, z_top, h=28, col=ASHLAR):
    """Place angled crenellated merlons along a wall trapezoid [in0, out0, out1, in1]."""
    p0, q0, q1, p1 = poly
    seg_len = hypot(p1[0] - p0[0], p1[1] - p0[1])
    if seg_len < 60:
        return
    steps = max(1, int(seg_len // 110))
    lerp = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    for k in range(steps):
        t0 = (k + 0.12) / steps
        t1 = (k + 0.58) / steps
        mp = [lerp(p0, p1, t0), lerp(q0, q1, t0), lerp(q0, q1, t1), lerp(p0, p1, t1)]
        if L.poly_area(mp) < 0:
            mp.reverse()
        world.slab(2, z_top, z_top + h, mp, col, STONE)


def _round_tower(world, cx, cy, z1, z2, r=92, roof_h=160, col=LIMESTONE, roof_col=SLATE):
    world.tube(cx, cy, z1, z2, r * 1.08, r, col, STONE, 12)
    world.tube(cx, cy, z2, z2 + 22, r * 1.12, r * 1.14, STONE_DARK, STONE, 12)
    world.tube(cx, cy, z2 + 22, z2 + 22 + roof_h, r * 1.18, 4, roof_col, ROOFING, 12)
    world.tube(cx, cy, z2 + 22 + roof_h, z2 + 54 + roof_h, 3, 2, IRON, METAL, 6)
    for k in range(4):
        a = k * pi / 2 + pi / 4
        sx, sy = cx + cos(a) * (r + 1), cy + sin(a) * (r + 1)
        world.box(sx - 5, sy - 5, z2 - 96, sx + 5, sy + 5, z2 - 36, "#181715")


def _archway(world, d, z_top=336, col=ASHLAR):
    clear_top = 368 if d.z == 208 else min(z_top - 24, d.z + 216)
    if z_top > clear_top:
        world.box(d.x1, d.y1, clear_top, d.x2, d.y2, z_top, col, STONE)
    if d.x2 - d.x1 > d.y2 - d.y1:
        world.box(d.x1 - 12, d.y1 - 8, clear_top - 10, d.x2 + 12, d.y2 + 8, clear_top + 12, STONE_DARK, STONE)
        if d.z == 208:
            world.box(d.x1 - 36, d.y1, 256, d.x1, d.y2, z_top, col, STONE)
            world.box(d.x2, d.y1, 256, d.x2 + 36, d.y2, z_top, col, STONE)
            _gable_roof_x(world, d.x1 - 40, d.x2 + 40, d.y1 - 24, d.y2 + 24, z_top, 68, SLATE)
    else:
        world.box(d.x1 - 8, d.y1 - 12, clear_top - 10, d.x2 + 8, d.y2 + 12, clear_top + 12, STONE_DARK, STONE)
        if d.z == 208:
            world.box(d.x1, d.y1 - 36, 256, d.x2, d.y1, z_top, col, STONE)
            world.box(d.x1, d.y2, 256, d.x2, d.y2 + 36, z_top, col, STONE)
            _gable_roof_y(world, d.x1 - 24, d.x2 + 24, d.y1 - 40, d.y2 + 40, z_top, 68, SLATE)


def _gable_roof_y(world, x1, x2, y1, y2, z_base, peak_h, col=SLATE):
    mx = (x1 + x2) / 2
    world.slab(1, y1, y2, [(x1 - 12, z_base), (x2 + 12, z_base), (mx, z_base + peak_h)], col, ROOFING)


def _gable_roof_x(world, x1, x2, y1, y2, z_base, peak_h, col=SLATE):
    my = (y1 + y2) / 2
    world.slab(0, x1, x2, [(y1 - 12, z_base), (y2 + 12, z_base), (my, z_base + peak_h)], col, ROOFING)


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

    def _add_post(x, y, z1, z2, r=8, col=DARK_OAK):
        world.box(x - r, y - r, z1, x + r, y + r, z2, col, PLANKS)

    # ---- Clipped Oval Floors, 360-deg Wall Walk Annulus & Stairs ---------------------------
    floor_solids = []
    zone_cols = {
        "start_zone": "#7d776b",
        "stable_zone": "#6f5f4b",
        "garden_zone": "#586a3f",
        "forge_zone": "#5f5852",
        "ditch_zone": "#555145",
        "ward_zone": "#878176",
        "hall_zone": "#634c38",
        "wall_zone": "#868278",
        "chapel_zone": "#5d644f",
        "crypt_zone": "#4c4f56",
    }
    for fs in L.FLOOR_SLABS:
        col = "#736e66" if fs.is_stair else zone_cols[fs.zone]
        pat = STONE if (fs.is_stair or fs.zone in ("start_zone", "ward_zone", "wall_zone", "crypt_zone", "forge_zone")) else (
            PLANKS if fs.zone == "hall_zone" else GROUND
        )
        world.slab(2, -32, fs.z, fs.poly, col, pat)
        x1, y1, x2, y2 = L.poly_bbox(fs.poly)
        if _is_axis_rect(fs.poly):
            floor_solids.append([x1, y1, -32, x2, y2, fs.z])
            solids.append([x1, y1, -32, x2, y2, fs.z])
        else:
            poly_floors.append([x1, y1, -32, x2, y2, fs.z, fs.poly])

    # ---- Concentric Double Curtain Walls, Connected Dividers & Overhead Archways -----------
    for w in L.WALLS:
        if "Crypt" in w.name:
            col = CRYPT_GRANITE
        elif "Ditch" in w.name:
            col = MOSS_STONE
        elif w.kind in ("curtain", "parapet"):
            col = LIMESTONE
        elif w.kind in ("rail", "arch"):
            col = STONE_DARK if w.kind == "rail" else ASHLAR
        else:
            col = ASHLAR
        world.slab(2, w.z1, w.z2, w.poly, col, STONE)
        if w.kind == "arch":
            # Decorative stone springer molding along underside of overhead archway
            x1, y1, x2, y2 = L.poly_bbox(w.poly)
            world.box(x1 - 6, y1 - 6, w.z1 - 8, x2 + 6, y2 + 6, w.z1 + 8, STONE_DARK, STONE)
        if w.name.startswith(("Outer ", "Inner ")):
            _merlons_along(world, w.poly, w.z2, h=28, col=ASHLAR)
        if _is_axis_rect(w.poly):
            x1, y1, x2, y2 = L.poly_bbox(w.poly)
            solids.append([x1, y1, w.z1, x2, y2, w.z2])
        else:
            x1, y1, x2, y2 = L.poly_bbox(w.poly)
            poly_walls.append([x1, y1, w.z1, x2, y2, w.z2, w.poly])

    # ---- 8 Round Stone Bastion Towers anchored on expanded OVAL_OUT ------------------------
    for k in (1, 4, 7, 10, 13, 16, 19, 22):
        tx, ty = L.OVAL_OUT[k]
        z_top = 420 if ty >= 192 else 360
        col = CRYPT_GRANITE if tx < -1800 else (MOSS_STONE if ty < -500 and tx < 0 else LIMESTONE)
        _round_tower(world, tx, ty, -32, z_top, r=96, roof_h=168, col=col, roof_col=SLATE)

    # ---- 14 Creative Exterior Buildings Clinging to OVAL_OUT -------------------------------
    for idx, ob in enumerate(L.OUTER_BUILDINGS):
        _make_outer_building_model(idx, ob)
        g = L.outer_building_geom(ob)
        # Anchor point is midpoint of back face on OVAL_OUT
        ax = (g["bl"][0] + g["br"][0]) * 0.5
        ay = (g["bl"][1] + g["br"][1]) * 0.5
        put(f"outer_{idx}", ax, ay, 0, yaw=g["yaw"], bump=False, size=1)
        # Scatter a few barrels/crates beside exterior workshops
        if ob.wall_mat in ("wood", "plaster"):
            nx, ny = g["n"]
            tx, ty = g["t"]
            px = ax + nx * (ob.depth + 26) + tx * (ob.width * 0.3)
            py = ay + ny * (ob.depth + 26) + ty * (ob.width * 0.3)
            put("barrel" if idx % 2 == 0 else "crate", px, py, -8, yaw=g["yaw"], bump=False)

    # ---- All 19 Doorway Archways & 4 Cardinal Wall Walk Gatehouses -------------------------
    for d in L.DOORS:
        if d.n in (11, 12, 16, 17):
            z_top = 384
        elif d.n in (14, 19):
            z_top = 352
        elif d.n in (1, 2, 3, 4, 5, 6, 9, 10):
            z_top = 336
        elif d.n == 15:
            z_top = 320
        elif d.n in (7, 13):
            z_top = 304
        else:
            z_top = 272
        _archway(world, d, z_top=z_top)

    # Burning pitch cauldron trap frame above Door 3
    world.box(-120, 180, 280, 120, 194, 316, IRON, METAL)
    world.ball(0, 187, 318, 42, 12, 14, FORGE_GLOW, GLOW)
    boards.append(["castle", 0, 188, 368, 270, 196, 62])
    boards.append(["toll", -376, -300, 180, 90, 112, 46])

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
            _gable_roof_x(world, b.x1, b.x2, b.y1, b.y2, b.z2 - 42, 48, SHINGLE)

        elif b.kind == "bell_tower":
            cx, cy = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
            world.box(b.x1 - 8, b.y1 - 8, b.z1, b.x2 + 8, b.y2 + 8, b.z1 + 88, MOSS_STONE, STONE)
            for bx in (b.x1 - 12, b.x2 - 12):
                for by in (b.y1 - 12, b.y2 - 12):
                    world.box(bx, by, b.z1, bx + 24, by + 24, b.z1 + 360, ASHLAR, STONE)
            world.box(b.x1 + 8, b.y1 + 8, b.z1 + 88, b.x2 - 8, b.y2 - 8, 504, LIMESTONE, STONE)
            for zs in (304, 408, 504):
                world.box(b.x1, b.y1, zs, b.x2, b.y2, zs + 10, DARK_OAK)
            for face_x, face_y in ((cx, b.y1 + 6), (cx, b.y2 - 6), (b.x1 + 6, cy), (b.x2 - 6, cy)):
                world.box(face_x - 8, face_y - 8, 336, face_x + 8, face_y + 8, 396, "#171614")
                world.box(face_x - 8, face_y - 8, 432, face_x + 8, face_y + 8, 488, "#171614")
            for px in (b.x1 + 8, b.x2 - 44):
                for py in (b.y1 + 8, b.y2 - 44):
                    world.box(px, py, 514, px + 36, py + 36, 616, ASHLAR, STONE)
            world.tube(cx, cy, 536, 594, 42, 18, BRONZE, METAL, 14)
            world.ball(cx, cy, 594, 20, 20, 12, BRONZE, METAL)
            world.rod((cx, cy, 540), (cx, cy, 240), 3.5, "#bfa574")
            world.ball(cx, cy, 528, 12, 12, 12, TORCH_GLOW, GLOW)
            world.tube(cx, cy, 616, 742, 168, 6, SLATE, ROOFING, 4)
            world.tube(cx, cy, 742, 760, 4, 2, GOLD, METAL, 6)

        elif b.kind == "hoist_pad":
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z2, DARK_OAK, PLANKS)
            world.box(b.x1 + 8, b.y1 + 8, b.z2, b.x2 - 8, b.y2 - 8, b.z2 + 2, IRON, METAL)

        elif b.kind == "stable_wall":
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z2, OAK, PLANKS_Y)
            world.box(b.x1 - 2, b.y1, b.z1, b.x2 + 2, b.y2, b.z1 + 28, MOSS_STONE, STONE)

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

        elif b.kind == "herb_bed":
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z1 + 20, MOSS_STONE, STONE)
            world.box(b.x1 + 8, b.y1 + 8, b.z1 + 20, b.x2 - 8, b.y2 - 8, b.z1 + 24, "#4b3826", GROUND)
            world.ball((b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2, b.z1 + 34, (b.x2 - b.x1) * 0.36, (b.y2 - b.y1) * 0.36, 12, "#3b6b32", LEAVES)

        elif b.kind == "smithy":
            cx, cy = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
            world.box(b.x1 + 16, b.y1 + 16, b.z1, b.x1 + 128, b.y2 - 16, b.z1 + 64, STONE_DARK, STONE)
            world.box(b.x1 + 40, b.y1 + 48, b.z1 + 64, b.x1 + 110, b.y2 - 48, b.z1 + 92, FORGE_GLOW, GLOW)
            world.box(b.x1 + 20, b.y1 + 60, b.z1 + 92, b.x1 + 112, b.y2 - 60, 384, ASHLAR, STONE)
            world.tube(cx + 76, cy, b.z1 + 12, b.z1 + 78, 52, 26, BRONZE, METAL, 14)

        elif b.kind == "waterwheel":
            cx, cy = (b.x1 + b.x2) / 2, b.y1 + 64
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z1 + 16, "#2a4a5e", WATER)
            world.wheel(1, cx, cy, b.z1 + 68, 92, 34, DARK_OAK, PLANKS)
            world.box(b.x1, b.y1, b.z1, b.x1 + 32, b.y2, b.z1 + 96, MOSS_STONE, STONE)
            world.box(b.x2 - 32, b.y1, b.z1, b.x2, b.y2, b.z1 + 96, MOSS_STONE, STONE)
            boards.append(["power", cx, b.y2 + 4, b.z1 + 94, 90, 96, 36])

        elif b.kind == "ruin":
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z1 + 64, MOSS_STONE, STONE)
            world.box(b.x1 + 16, b.y1 + 16, b.z1 + 64, b.x2 - 48, b.y2 - 32, b.z1 + 112, LIMESTONE, STONE)

        elif b.kind == "table":
            world.box(b.x1, b.y1, b.z1 + 32, b.x2, b.y2, b.z2, OAK, PLANKS)
            for tx in (b.x1 + 36, (b.x1 + b.x2) / 2, b.x2 - 36):
                world.box(tx - 8, b.y1 + 12, b.z1, tx + 8, b.y2 - 12, b.z1 + 32, DARK_OAK)

        elif b.kind == "counter":
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z2, DARK_OAK, PLANKS)
            boards.append(["menu", (b.x1 + b.x2) / 2, b.y2 + 40, b.z1 + 96, 270, 86, 108])

        elif b.kind == "altar":
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z2, ASHLAR, STONE)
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
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z1 + 52, CRYPT_GRANITE, STONE)
            world.box(b.x1 - 6, b.y1 - 6, b.z1 + 52, b.x2 + 6, b.y2 + 6, b.z2, LIMESTONE, STONE)

        elif b.kind == "pillar":
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z2, STONE_DARK, STONE)
            world.box(b.x1 - 8, b.y1 - 8, b.z2 - 20, b.x2 + 8, b.y2 + 8, b.z2, ASHLAR, STONE)

    # Tie Stables Barn side walls together overhead at both ends (zero free-standing panels!)
    for by in (-960, -608):
        world.box(800, by, 168, 1120, by + 32, 208, DARK_OAK, PLANKS)

    # ---- Expanded Medieval Slate & Shingle Rooftops (10 connected indoor buildings) --------
    # 1. Great Hall North Banquet slate roof (continuous to East Keep at X=1184)
    _gable_roof_x(world, -208, 1200, 976, 1312, 352, 132, SLATE)
    # 2. Great Hall East Keep slate roof
    _gable_roof_y(world, 624, 1184, 240, 1008, 352, 112, SLATE)
    # 3. Chapel Nave slate roof + golden ridge cross
    _gable_roof_x(world, -656, -240, 976, 1312, 352, 124, SLATE)
    world.box(-452, 1140, 476, -444, 1148, 530, GOLD, METAL)
    world.box(-468, 1140, 502, -428, 1148, 510, GOLD, METAL)
    # 4. Chapel West Cloister slate roof
    _gable_roof_x(world, -1296, -624, 240, 560, 336, 96, SLATE)
    # 5. Crypt Mausoleum dark-slate roof + interior vault ribs
    _gable_roof_y(world, -1968, -1328, -960, 1088, 240, 104, DARK_SLATE)
    for ry in range(-832, 992, 320):
        world.box(-1952, ry - 20, 216, -1344, ry + 20, 238, CRYPT_GRANITE, STONE)
    # 6. Stables Main Barn shingle roof
    _gable_roof_y(world, 784, 1136, -992, -544, 208, 104, SHINGLE)
    # 7. Stables Coach House shingle roof + corner oak posts
    _gable_roof_y(world, 752, 1168, -224, 160, 208, 88, SHINGLE)
    for px, py in ((768, -216), (1152, -216), (768, 152), (1152, 152)):
        _add_post(px, py, 64, 208, r=8)
    # 8. Forge Foundry Hall slate roof + corner stone piers
    _gable_roof_x(world, -352, 352, -1120, -768, 208, 100, SLATE)
    for px, py in ((-344, -1112), (344, -1112), (-344, -776), (344, -776)):
        _add_post(px, py, 32, 208, r=10, col=STONE_DARK)
    # 9. Herbary Pavilion shingle roof + corner oak posts
    _gable_roof_x(world, -1280, -640, -16, 192, 224, 84, SHINGLE)
    for px, py in ((-1272, -8), (-648, -8), (-1272, 184), (-648, 184)):
        _add_post(px, py, 64, 224, r=8)
    # 10. Toll Yard South Gatehouse slate roof + corner stone piers (over Door 18)
    _gable_roof_x(world, -256, 256, -512, -352, 256, 92, SLATE)
    for px, py in ((-248, -360), (248, -360)):
        _add_post(px, py, 64, 256, r=10, col=STONE_DARK)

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

    # ---- Decorative Props & Braziers -------------------------------------------------------
    for name, x, y, z, yaw in (
        ("brazier", -160, -384, 64, 0), ("brazier", 160, -384, 64, 0),
        ("brazier", -160, 120, 64, 0), ("brazier", 160, 120, 64, 0),
        ("crate", -512, -256, 64, 15), ("barrel", -512, -200, 64, 0),
        ("brazier", -224, 416, 128, 0), ("brazier", 224, 416, 128, 0),
        ("brazier", -224, 800, 128, 0), ("brazier", 224, 800, 128, 0),
        ("banner", 0, 486, 480, 270),
        ("beehive", -1216, -48, 64, 0), ("beehive", -1216, 8, 64, 0),
        ("hay", 880, -960, 64, 0), ("hay", 1040, -960, 64, 0),
        ("brazier", 832, -320, 64, 0),
        ("brazier", -320, -960, 32, 0), ("brazier", 320, -960, 32, 0),
        ("brazier", 2144, 320, 208, 0), ("brazier", 2144, -200, 208, 0),
        ("brazier", 0, 1920, 208, 0), ("brazier", -2144, 64, 208, 0),
        ("brazier", 0, -1792, 208, 0),
        ("headstone", -1152, 896, 128, 90), ("cross", -1088, 960, 128, 0),
        ("brazier", -1600, 192, 0, 0), ("brazier", -1600, -256, 0, 0),
    ):
        put(name, x, y, z, yaw, bump=False)

    # Outer Bohemian forest ring outside the expanded exterior wall & attached village buildings
    for i in range(60):
        a = i / 60 * 2 * pi
        rx, ry = 2900 + (i * 197) % 1000, 2600 + (i * 163) % 900
        tx, ty = cos(a) * rx, 64 + sin(a) * ry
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

    plan_polys = [[L.outer_building_geom(ob)["poly"], "#6d5b49" if ob.roof_mat == "shingle" else "#48525e"] for ob in L.OUTER_BUILDINGS]
    plan_polys += [[poly, z.colour] for z in L.ZONES for poly in L.ZONE_POLYS[z.key]]
    plan_polys += [[L.rect_poly(st.x1, st.y1, st.x2, st.y2), "#8f8370"] for st in L.STAIRS]
    plan_polys += [[L.rect_poly(b.x1, b.y1, b.x2, b.y2), "#3a3834" if b.kind == "bell_tower" else "#5c5750"] for b in L.STRUCTURES if b.kind != "hoist_pad"]

    gravel = [
        ["line", 200, [[0, -448], [0, 880]]],
        ["line", 160, [[-1180, -160], [1400, -160]]],
        ["line", 150, [[-1180, -960], [1024, -960]]],
        ["line", 140, [[-784, 1520], [1120, 1520]]],
    ]
    worn = [[0, -128, 220], [0, 608, 240], [-960, -160, 180], [960, -800, 180]]
    puddles = [[-960, -960, 110], [0, -1248, 100], [180, -288, 72]]
    lush = [[-1152, -160, 160], [-760, -160, 120], [-1088, 864, 180]]

    grass = [
        [-1280, -512, -640, 192],
        [-1280, 256, -640, 928],
    ]

    land_box = [-2900, -2600, 5800, 5300]
    shadow_box = [-2688, 2688, -2368, 2496, -40, 800]
    plan_box = [-2688, -2368, 2688, 2496]

    start_spot = L.STARTS[0]
    out = {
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
        "start": [start_spot.x, start_spot.y, round(pi / 2, 4)],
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
        "covered": [[b.x1, b.y1, b.x2, b.y2] for b in L.STRUCTURES],
        "jumps": [[z.name, *L.home_of(z.key)] for z in L.ZONES],
        "landBox": land_box,
        "shadowBox": shadow_box,
        "planBox": plan_box,
        "size": [L.GX, L.GY, L.GW * L.STEP, L.GH * L.STEP],
        "routes": [[r.key, r.name, bool(r.closed), r.points] for r in L.ROUTES],
    }
    return out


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
