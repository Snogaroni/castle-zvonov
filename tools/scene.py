"""What Castle Zvonov looks like in 3D.

tools/layout.py runs this when building docs/castle-3d.html.
"""
import base64
import json
import random
import sys
from math import atan2, cos, degrees, hypot, pi, radians, sin

import atmosphere as ATM
import belltower as B
import castle as C
import ground as G
import hills as HL
import layout as L
import light
import village as V
import walks as W

(FLAT, SIDING, RIBBED, PLANKS, PLANKS_Y, GROUND, GRAVEL, ROOFING, GLASS,
 LEAVES, METAL, RUSTY, GLOW, WATER, STONE, PLYWOOD, BURNT, CHECK, BLINK,
 CLOTH, TWEED, LIMEWASH) = range(22)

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
IRON = "#2a2d32"
GATE_IRON = "#4a4e55"
RUST_IRON = "#5b4a40"
BRONZE = "#947338"
STRAW = "#bfa150"
GOLD = "#e0b548"
TORCH_GLOW = "#ff9d2e"
FORGE_GLOW = "#ff5c1a"
PAP_GLOW = "#9c5cff"

# What the parts in tools/village.py are made of
STUFF = {
    "PLASTER": ("#b9a686", LIMEWASH), "LIME": ("#cdc3aa", LIMEWASH), "CRYPT": ("#4f5258", STONE), "STRAW": ("#a88c45", LEAVES), "GRASS": ("#4e5b34", GROUND), "RIDGE": ("#a8957a", BURNT), "LINEN": ("#b9ad90", CLOTH), "FUR": ("#8d775b", CLOTH), "RED": ("#7c2323", CLOTH),
    "GREEN": ("#3d5936", CLOTH), "SOOT": ("#0b0a0a", FLAT), "HERB": ("#66743a", LEAVES), "GOLD": ("#b5862f", CLOTH), "BRASS": ("#a8843a", METAL), "SILVER": ("#a3a8ab", METAL), "COPPER": ("#a3552c", METAL), "TONIC": ("#62a82c", FLAT), "IRON": (IRON, METAL), "LEAD": ("#3c4046", METAL),
    "DOOR_WOOD": ("#4a3321", PLANKS), "PLINTH": ("#77736a", STONE), "STONE": (LIMESTONE, STONE), "COBBLE": ("#78736a", STONE), "DIRT": ("#6a5b46", GROUND),
    "ROUND_COBBLE": ("#6b665e", STONE), "WOOD_MOSSY": ("#594a38", PLANKS),
    "BEAM": (TIMBER, BURNT), "SHINGLE": ("#665240", ROOFING), "PLANK": ("#6b5038", PLANKS), "FLOOR": ("#6b5038", PLANKS), "LOGS": ("#5a4430", PLANKS),
    "LOG": ("#66503a", BURNT), "WATER": ("#20323a", WATER), "LAMP_GLOW": (TORCH_GLOW, GLOW),
}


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

    def land(self, three, colour, pattern=GROUND):
        """One triangle of sloping ground."""
        self.append(["t", [list(p) for p in three], colour, pattern])
        return self

    def curve(self, x, y, z1, z2, r, a, b, colour, pattern=FLAT):
        """Part of a smooth round wall, seen from outside. a and b are in degrees."""
        self.append(["a", x, y, z1, z2, r, a, b, colour, pattern])
        return self

    def rod(self, a, b, thick, colour, sag=0):
        self.append(["w", *a, *b, sag, thick, colour])
        return self


MODELS, FOOT = {}, {}
STATUE = "zvonov_king_statue"  # made by tools/statue. tools/art.py makes the same one for the game


def _picture(name):
    """A small copy of one of our pictures, to go inside the page."""
    path = L.ROOT / "tools" / "pictures" / f"{name}-small.webp"
    kind = "webp" if path.exists() else "jpeg"
    return f"data:image/{kind};base64," + base64.b64encode((path if path.exists() else path.with_suffix(".jpg")).read_bytes()).decode()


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

    m = model("torch")  # the same shape and size as the one tools/art.py makes for the game
    m.box(0, -2.5, -10, 1, 2.5, 8, IRON, METAL)
    m.rod((1, 0, -5), (4, 0, -5), .7, IRON)
    m.rod((1, 0, 2.5), (9, 0, 4), .7, IRON)
    m.rod((3.9, 0, -15.5), (10.6, 0, 6.8), 1.3, DARK_OAK)
    m.rod((10.5, 0, 6.4), (13.2, 0, 15.4), 3, "#241a13")
    m.tube(13.5, 0, 14, 20, 2.6, 4, FORGE_GLOW, GLOW, 7)
    m.tube(13.5, 0, 20, 33, 4, .5, TORCH_GLOW, GLOW, 7)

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


def make_village_props():
    """Simple stand-ins for the stock props in tools/village.py."""
    basket = "#a48a58"
    model("v_stool").tube(0, 0, 17, 21, 6.5, 6.5, OAK, PLANKS, 9).tube(0, 0, 0, 17, 5.5, 3.5, DARK_OAK, FLAT, 5)
    model("v_bucket").tube(0, 0, 0, 15, 6, 7.5, OAK, PLANKS, 9).tube(0, 0, 10, 12, 7.3, 7.5, IRON, METAL, 9)
    model("v_basket").tube(0, 0, 0, 13, 7, 8.5, basket, CLOTH, 9)
    model("v_tall").tube(0, 0, 0, 26, 7, 9, basket, CLOTH, 9)
    m = model("v_frame")  # a wooden picture frame with a thin gold inner edge. It faces its own -y, like the game's
    m.box(-44, -.5, 0, 0, 0, 60.3, "#24120f")  # solid wooden back
    def _ring(ox1, oz1, ox2, oz2, ix1, iz1, ix2, iz2, y1, y2, wood, pat=FLAT):
        for x1, z1, x2, z2 in ((ox1, oz1, ox2, iz1), (ox1, iz2, ox2, oz2), (ox1, iz1, ix1, iz2), (ix2, iz1, ox2, iz2)):
            m.box(x1 - 44, y1, z1, x2 - 44, y2, z2, wood, pat)
    _ring(0, 0, 44, 60.3, 5.05, 5.25, 38.95, 55.55, -1.3, -.5, "#2b1714")        # outer frame body
    _ring(.75, .78, 43.25, 59.53, 2.5, 2.6, 41.5, 57.7, -2, -1.3, "#3d211a")     # outer raised molding
    _ring(2.5, 2.6, 41.5, 57.7, 3.9, 4.0, 40.1, 56.3, -1.65, -1.3, "#22110e")    # recessed dark groove
    _ring(3.9, 4.0, 40.1, 56.3, 5.05, 5.25, 38.95, 55.55, -2, -1.3, "#3d211a")   # inner raised molding
    _ring(5.05, 5.25, 38.95, 55.55, 6.0, 6.23, 38.0, 54.6, -1.75, -.5, "#d4a644", METAL)  # thin gold inner edge
    model("v_candle").tube(0, 0, 0, 6, 1.5, 1.5, "#e8dcc0", FLAT, 6).ball(0, 0, 8, 1.3, 1.3, 2.4, TORCH_GLOW, GLOW)
    model("v_book").box(-5, -7, 0, 5, 7, 2.5, "#5d2a22", CLOTH)
    model("v_open").box(-8, -12, 0, 8, 12, 1.5, "#d8cba6", FLAT)
    model("v_sack").ball(0, 0, 11, 11, 11, 13, "#a08a62", CLOTH)
    bone = "#b8ad92"  # the graveyard, the Bone Tunnel and the stalls
    model("v_grave").upright((0, 0, 0, 1), [(-14, 0), (14, 0), (14, 34), (8, 44), (-8, 44), (-14, 34)], -4, 4, "#77746b", STONE)
    model("v_skull").ball(0, 0, 4, 4.4, 3.4, 4, bone, CLOTH).box(1, -2, 0, 4, 2, 2.4, bone)
    model("v_bone").rod((-8, 0, 0), (8, 0, 0), 2, bone).ball(-8, 0, 0, 1.8, 1.8, 1.8, bone).ball(8, 0, 0, 1.8, 1.8, 1.8, bone)
    m = model("v_hand").box(-3, -2.4, 0, 1, 2.4, 1.6, bone)
    for k in range(4):
        m.rod((1, -2.1 + 1.4 * k, 1), (5, -3 + 2 * k, .8), .5, bone)
    m = model("v_skeleton").ball(0, 0, 27, 4, 3.6, 4.6, bone, CLOTH).rod((0, 0, -2), (0, 0, 23), 1.6, bone).box(-2, -5, -4, 2, 5, 1, bone)
    for k in range(5):
        m.box(-3, -6 + k * .5, 6 + 3 * k, 3, 6 - k * .5, 7.6 + 3 * k, bone)
    for s in (-1, 1):
        m.rod((0, s * 6, 19), (0, s * 14, 8), 1.4, bone).rod((0, s * 14, 8), (1, s * 21, -3), 1.2, bone).rod((0, s * 4, -2), (1, s * 5, -21), 1.8, bone).rod((1, s * 5, -21), (0, s * 5, -40), 1.5, bone)
    model("v_trough").box(-15, -36, 0, 15, 36, 6, OAK, PLANKS).box(-15, -36, 6, -12, 36, 22, OAK, PLANKS).box(12, -36, 6, 15, 36, 22, OAK, PLANKS).box(-15, -36, 6, 15, -33, 22, OAK, PLANKS).box(-15, 33, 6, 15, 36, 22, OAK, PLANKS)
    model("v_saddle").ball(0, 0, 4, 12, 8, 5, "#4a2c1a", CLOTH).ball(-10, 0, 8, 4, 7, 5, "#3c2315", CLOTH)
    model("v_fork").rod((0, 0, 0), (0, 0, 52), 1.8, OAK).rod((0, -4, 0), (0, -4, -14), .9, IRON).rod((0, 4, 0), (0, 4, -14), .9, IRON).rod((0, -4, 0), (0, 4, 0), 1.2, IRON)
    model("v_rope").wheel(0, 0, 0, -8, 8, 3, "#9c8a62", CLOTH)
    model("v_log").rod((-15, 0, 4), (15, 0, 4), 7, TIMBER)
    m = model("v_pile")
    for row, n in enumerate((4, 3, 2)):
        for k in range(n):
            m.rod((-16, (k - (n - 1) / 2) * 8, 4 + row * 7), (16, (k - (n - 1) / 2) * 8, 4 + row * 7), 7.6, "#765a3c")
    model("v_bale").box(-24, -17, 0, 24, 17, 26, STRAW, CLOTH)
    model("v_stack").loft([(-62, -70), (62, -70), (62, 70), (-62, 70)], [(-30, -40), (30, -40), (30, 40), (-30, 40)], 0, 34, STRAW, CLOTH)
    model("v_broom").rod((0, 0, 8), (-6, 0, 60), 2, OAK).tube(0, 0, 0, 14, 6, 2, STRAW, CLOTH, 7)
    model("v_stump").tube(0, 0, 0, 20, 16, 13, "#6b4f36", BURNT, 9)
    # Weeds and flowers (tools/yards.py)
    def blades(name, n, r, high, colour, seed):
        rng, m = random.Random(seed), model(name)
        for k in range(n):
            t, far = rng.uniform(0, 2 * pi), rng.uniform(.1, 1) * r
            x, y, lean = far * cos(t), far * sin(t), rng.uniform(.1, .45) * high
            m.rod((x, y, 0), (x + lean * cos(t), y + lean * sin(t), high * rng.uniform(.6, 1)), 1.3, colour)
        return m

    def heads(m, n, r, low, high, colour, size, seed):
        rng = random.Random(seed)
        for k in range(n):
            t, far, z = rng.uniform(0, 2 * pi), rng.uniform(0, 1) * r, rng.uniform(low, high)
            m.rod((far * cos(t) * .6, far * sin(t) * .6, 0), (far * cos(t), far * sin(t), z), .7, "#4f6a2e")
            m.ball(far * cos(t), far * sin(t), z, size, size, size * .7, colour)
    blades("v_tuft", 22, 15, 32, "#5f7a2c", 1)
    blades("v_dry", 20, 15, 32, "#94814a", 2)
    blades("v_short", 20, 18, 5, "#5c7433", 3)
    blades("v_strawgrass", 16, 11, 14, "#9c8550", 4)
    heads(blades("v_meadow", 14, 12, 12, "#5f7a2c", 5), 7, 13, 11, 18, "#d9d3c0", 1.5, 6)
    heads(blades("v_daisy", 8, 5, 5, "#56702c", 7), 4, 5, 6, 9, "#e3c23a", 1.5, 8)
    m = model("v_clover")
    rng = random.Random(9)
    for k in range(26):
        m.ball(rng.uniform(-26, 26), rng.uniform(-24, 24), 2.4, 4.4, 4.4, 1.2, "#3f6b35")
    m = blades("v_lupine", 7, 6, 8, "#4f6f31", 10).rod((0, 0, 0), (0, 0, 24), .8, "#4f6a2e")
    for k in range(5):
        m.ball(0, 0, 11 + 3 * k, 2.2 - .3 * k, 2.2 - .3 * k, 1.7, "#7462b0")
    m = blades("v_bellflower", 7, 5, 12, "#4f6f31", 11).rod((0, 0, 0), (0, 0, 32), .8, "#4f6a2e")
    for k in range(7):
        m.ball(2.4 * cos(2.1 * k), 2.4 * sin(2.1 * k), 14 + 2.6 * k, 1.7, 1.7, 2.1, "#b9a3b6")
    m = model("v_mushroom")
    for k in range(9):
        x, y = rng.uniform(-22, 22), rng.uniform(-20, 20)
        m.tube(x, y, 0, 3, 1, 1, "#c9bb98", FLAT, 5).ball(x, y, 3.6, 3, 3, 1.4, "#a5793f")
    m = model("v_leaves")
    for k in range(20):
        x, y = rng.uniform(-26, 26), rng.uniform(-15, 15)
        m.box(x - 2, y - 2, 0, x + 2, y + 2, .6, ("#8a4f22", "#a46a26", "#6d6b2c")[k % 3])
    m = blades("v_shrub", 20, 26, 46, "#6a7040", 12)
    for k in range(12):
        m.ball(rng.uniform(-28, 28), rng.uniform(-28, 28), rng.uniform(16, 44), 9, 9, 7, "#5f6a38", LEAVES)
    m = model("v_rubble")
    for k in range(9):
        m.ball(rng.uniform(-15, 15), rng.uniform(-14, 14), 6 if k > 5 else 3, 8, 7, 6, "#6f6c66", STONE)
    m = model("v_cart")
    m.box(-30, -60, 26, 30, 34, 30, OAK, PLANKS)
    for x in (-32, 29):
        m.box(x, -60, 30, x + 3, 34, 46, OAK, PLANKS)
        m.rod((x + 1, -60, 28), (x + 1, -126, 12), 4, DARK_OAK)
    for x in (-36, 36):
        m.wheel(0, x, -10, 26, 26, 4, DARK_OAK, FLAT)
    m = model("trunk")
    m.box(-18, -40, 0, 18, 40, 28, "#6b4728", PLANKS)
    m.box(-19, -41, 26, 19, 41, 33, IRON, METAL)
    m.box(-14, -32, 33, 14, 32, 36, GOLD, GLOW)


def _village_prop(name):
    """(which stand-in, how much to scale it)"""
    if "barrel" in name:
        return "barrel", .55 if name.endswith("_sml") else .87
    for plant, model_name in L.YD.PLANTS.items():
        if name == model_name:
            return {"straw": "v_strawgrass", "tall daisy": "v_daisy"}.get(plant, "v_" + plant), 1.35 if plant == "tall daisy" else 1
    for word, what in (("picture_frame", "v_frame"), ("rubble_pile", "v_rubble"), ("gravestone", "v_grave"), ("bones_head", "v_skull"), ("bones_hand", "v_hand"), ("bones_skeleton", "v_skeleton"), ("bones_", "v_bone"), ("trough", "v_trough"), ("saddle", "v_saddle"), ("pitchfork", "v_fork"), ("rope", "v_rope")):
        if word in name:
            return what, 1
    for word, what in (("stool", "v_stool"), ("bucket", "v_bucket"), ("round_tall", "v_tall"), ("basket", "v_basket"), ("candle", "v_candle"), ("book_vintage_open", "v_open"), ("book", "v_book"),
                       ("sack", "v_sack"), ("wood_pile", "v_pile"), ("log_wood", "v_log"), ("hay_bale", "v_bale"), ("hay_stack", "v_stack"), ("broom", "v_broom"), ("stump", "v_stump"), ("cart", "v_cart")):
        if word in name:
            return what, 1
    raise ValueError(f"tools/scene.py has no stand-in for {name}")


def _village_part(world, part):
    """One thing from V.PARTS, the way tools/greybox.py builds it."""
    kind, stuff, *rest = part
    ccw = lambda poly: poly if L.poly_area(poly) > 0 else poly[::-1]
    if kind == "picture":  # a rug
        corners = rest[0]
        mid = [sum(c[k] for c in corners) / 4 for k in range(3)]
        for size, lift, colour in ((1, 0, "#6e2620"), (.86, .15, "#a07a42"), (.76, .3, "#70302a")):
            pts = [[m + (v - m) * size for v, m in zip(c, mid)] for c in corners]
            if abs(corners[0][2] - corners[2][2]) < .1:
                world.slab(2, mid[2] - .3 + lift, mid[2] + lift, [q[:2] for q in pts], colour, CLOTH)
            else:  # hanging on a wall, facing the door
                (ax, ay, _), (bx, by, _) = pts[0], pts[1]
                long = hypot(bx - ax, by - ay)
                frame = ax, ay, (bx - ax) / long, (by - ay) / long
                world.upright(frame, [(0, pts[0][2]), (long, pts[0][2]), (long, pts[2][2]), (0, pts[2][2])], -lift - .3, .3, colour, CLOTH)
        return
    colour, pattern = STUFF[stuff]
    if kind == "hill":
        world.land(rest[0], colour, pattern)
    elif kind == "skin":
        (x, y), r, turns, z1, z2 = rest
        for a, b in turns:
            world.curve(x, y, z1, z2, r, a, b, colour, pattern)
    elif kind == "prism":
        poly, z1, z2, way = rest
        if pattern == PLANKS and abs(way[1]) > abs(way[0]):
            pattern = PLANKS_Y
        world.slab(2, z1, z2, poly, colour, pattern)
    elif kind == "loft":
        low, high, z1, z2 = rest
        world.loft(ccw(low), ccw(high), z1, z2, colour, pattern)
        if stuff == "SHINGLE":
            world.slab(2, z1 - .4, z1, low, DARK_OAK, PLANKS)
    elif kind == "up":
        world.upright(*rest, colour, pattern)
    elif kind == "rod":
        a, b, r = rest
        world.rod(a, b, r * 2, colour)
    else:
        x, y, r, z1, z2 = rest
        world.tube(x, y, z1, z2, r, r, colour, pattern, 6)
        world.tube(x, y, z2, z2 + r * 1.9, r, .3, "#8a7050", pattern, 6)


def _make_wall_building_model(tag, b):
    """One house against the wall, without its roof: that's in tools/roofs.py (X = depth away from wall)."""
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

    if b.glow:
        win_z = min(h - 36, max(84, h * 0.56))
        win_ys = (-hw * 0.42, hw * 0.42) if b.width >= 210 else (0,)
        for wy in win_ys:
            m.box(d - 1, wy - 14, win_z - 16, d + 4, wy + 14, win_z + 16, DARK_OAK)
            m.box(d + 1, wy - 9, win_z - 11, d + 5, wy + 9, win_z + 11, TORCH_GLOW, GLOW)

    if h >= 164:
        m.box(d - 1, -22, 0, d + 4, 22, 86, DARK_OAK, PLANKS)
        m.box(d - 2, -26, 84, d + 6, 26, 94, STONE_DARK, STONE)


def _round_tower(world, cx, cy, z1, z2, r=92, col=LIMESTONE):
    world.tube(cx, cy, z1, z2, r * 1.06, r, col, STONE, 20)
    world.tube(cx, cy, z1, z1 + 150, r * 1.2, r * 1.05, MOSS_STONE, STONE, 20)
    world.tube(cx, cy, z2, z2 + 22, r * 1.10, r * 1.14, STONE_DARK, STONE, 20)
    for k in range(4):
        a = k * pi / 2 + pi / 4
        sx, sy = cx + cos(a) * (r + 1), cy + sin(a) * (r + 1)
        world.box(sx - 5, sy - 5, z2 - 96, sx + 5, sy + 5, z2 - 36, "#181715")


def _archway(world, d, col=ASHLAR):
    """The wall above a doorway. L.ARCHES makes the opening round."""
    crown, z_top = L.door_arch(d)
    world.box(d.x1, d.y1, crown, d.x2, d.y2, z_top, col, STONE)
    if d.z == 208:
        if d.x2 - d.x1 > d.y2 - d.y1:
            world.box(d.x1 - 36, d.y1, L.WALK_TOP, d.x1, d.y2, z_top, col, STONE)
            world.box(d.x2, d.y1, L.WALK_TOP, d.x2 + 36, d.y2, z_top, col, STONE)
        else:
            world.box(d.x1, d.y1 - 36, L.WALK_TOP, d.x2, d.y1, z_top, col, STONE)
            world.box(d.x1, d.y2, L.WALK_TOP, d.x2, d.y2 + 36, z_top, col, STONE)


def _perk_barrel(world, boards, labels, name, x, y, z, yaw):
    world.tube(x, y, z, z + 28, 17, 21, OAK, PLANKS, 10)
    world.tube(x, y, z + 28, z + 56, 21, 17, OAK, PLANKS, 10)
    world.tube(x, y, z + 10, z + 14, 19.5, 20, IRON, METAL, 10)
    world.tube(x, y, z + 42, z + 46, 20, 19.5, IRON, METAL, 10)
    world.box(x - 6, y - 6, z + 56, x + 6, y + 6, z + 86, DARK_OAK)
    a = radians(yaw)
    boards.append([f"perk:{name}", round(x + cos(a) * 22, 1), round(y + sin(a) * 22, 1), z + 68, yaw, 28, 38])
    labels.append([name, x, y, z + 110, 22, "#ffe8b0"])


def scene():
    rng = random.Random(1388)
    world, solids, place, boards, labels, statues = Shapes(), [], [], [], [], []
    prop_atlases = []
    for atlas in ("props", "props2", "props3", "props4", "props5", "props6", "props7", "props8"):
        pfile = L.ROOT / "tools" / "props" / f"{atlas}.json"
        if pfile.exists():
            prop_atlases.append((atlas, json.loads(pfile.read_text()), []))
    poly_floors, poly_walls = [], []
    make_props()
    make_village_props()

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
        "south_bailey": "#6f5f4b",
        "east_bailey":  "#6f5f4b",
        "west_bailey":  "#675a45",
        "forge_zone":   "#655848",
        "north_bailey": "#675b48",
        "crypt_zone":   "#4c4f56",
        "wall_zone":    "#868278",
        "village_zone": "#6a5b46",
    }
    for fs in L.FLOOR_SLABS:
        col = "#736e66" if fs.is_stair else zone_cols[fs.zone]
        pat = STONE if (fs.is_stair or fs.zone in ("start_zone", "keep_f3_zone", "wall_zone", "crypt_zone")) else (
            (PLANKS if L.boards_across(fs) else PLANKS_Y) if fs.zone == "keep_f2_zone" else GROUND
        )
        if fs.name.startswith("Bell ") and "stair" not in fs.name:  # boards
            col, pat = "#6b5038", PLANKS if fs.name in ("Bell Room", "Bell Gallery 2", "Bell Gallery 6", "Bell Gallery 1", "Bell Gallery 5") else PLANKS_Y
        elif fs.name in ("Main Gate passage", "Gate Stair landing", "Charnel Tower landing"):
            col, pat = "#77736a", STONE
        if fs.name.startswith("Timber Stair"):
            world.slab(2, fs.z - 5, fs.z, fs.poly, "#6b5038", PLANKS)
        elif fs.name != "Drawbridge":  # that's a door
            if fs.name.startswith("Belfry"):  # the gallery's ceiling is boarded
                world.slab(2, fs.z_bot - .4, fs.z_bot, fs.poly, "#6b5038", PLANKS_Y)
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
        elif w.kind == "gate":
            col = "#7f796d"
        else:
            col = LIMESTONE
        if w.kind in ("house", "tower"):  # whatever it's built of outside, and plaster inside
            stuff, room, *inside = V.SKINS[w.name]
            inside = STUFF[inside[0]] if inside else ("#c9bda3", LIMEWASH)
            world.slab(2, w.z1, w.z2, w.poly, *STUFF[stuff])
            ring = w.poly if L.poly_area(w.poly) > 0 else w.poly[::-1]
            for (ax, ay), (bx, by) in zip(ring, ring[1:] + ring[:1]):
                long = hypot(bx - ax, by - ay)
                ox, oy = (by - ay) / long, -(bx - ax) / long
                if room and C.inside((ax + bx) / 2 + ox, (ay + by) / 2 + oy, room):
                    world.slab(2, w.z1, w.z2, [(ax, ay), (ax + ox * .4, ay + oy * .4), (bx + ox * .4, by + oy * .4), (bx, by)], *inside)
        elif w.kind == "deck":
            world.slab(2, w.z1, w.z2, w.poly, "#6b5038", PLANKS)
        elif w.kind != "unseen":
            world.slab(2, w.z1, w.z2, w.poly, col, STONE)
        if _is_axis_rect(w.poly):
            x1, y1, x2, y2 = L.poly_bbox(w.poly)
            solids.append([x1, y1, w.z1, x2, y2, w.z2])
        else:
            x1, y1, x2, y2 = L.poly_bbox(w.poly)
            poly_walls.append([x1, y1, w.z1, x2, y2, w.z2, w.poly])

    # See-through walls: windows, the balcony railing, rooftop edges, and the open Atrium balustrades
    for _, poly, z1, z2 in L.CLIPS + [(w.name, w.poly, w.z2, 512) for w in L.WALLS if w.kind == "parapet"]:
        x1, y1, x2, y2 = L.poly_bbox(poly)
        poly_walls.append([x1, y1, z1, x2, y2, z2, poly])
    for x1, y1, x2, y2 in (
        (L.ATRIUM_X1 - 16, L.ATRIUM_Y1 - 16, L.ATRIUM_X2 + 16, L.ATRIUM_Y1),
        (L.ATRIUM_X1 - 16, L.ATRIUM_Y2, L.ATRIUM_X2 + 16, L.ATRIUM_Y2 + 16),
        (L.ATRIUM_X1 - 16, L.ATRIUM_Y1, L.ATRIUM_X1, L.ATRIUM_Y2),
        (L.ATRIUM_X2, L.ATRIUM_Y1, L.ATRIUM_X2 + 16, L.ATRIUM_Y2),
    ):
        solids.append([x1, y1, C.RAIL_TOP, x2, y2, 432])

    # ---- 3. 8 Outer Bastion Towers + the Castle's Tower Tops, Roofs & Trim ----------------------
    for k in (1, 4, 7, 10, 13, 16, 19, 22):
        tx, ty = L.OVAL_OUT[k]
        z_top = L.RF.bastion_top(ty)
        col = CRYPT_GRANITE if tx < -1800 else (MOSS_STONE if ty < -500 and tx < 0 else LIMESTONE)
        _round_tower(world, tx, ty, V.BED if k in (13, 16, 19, 22) else -32, z_top, r=96, col=col)

    for _, poly, z1, z2 in C.tower_tops():
        world.slab(2, z1, z2, poly, STONE_DARK, STONE)
        x1, y1, x2, y2 = L.poly_bbox(poly)
        poly_walls.append([x1, y1, z1, x2, y2, z2, poly])
    for name, poly, z, tip in C.roofs():
        world.spire(poly, z, tip, LIMESTONE, STONE)
    trim = {"beam": DARK_OAK, "pinnacle": ASHLAR}
    for kind, poly, z1, z2 in C.details():
        world.slab(2, z1, z2, poly, trim[kind], PLANKS if kind == "beam" else STONE)

    for _, poly, z1, z2 in L.TIMBERS:
        world.slab(2, z1, z2, poly, TIMBER, BURNT)

    stone = {"footing": STONE_DARK, "merlon": ASHLAR, "cap": LIMESTONE, "rock": LIMESTONE}
    for what, low, high, z1, z2 in L.WORN_STONE:
        world.loft(low, high, z1, z2, stone[what], STONE)

    # ---- The main gate, the village and the walk-in houses -----------------------------------
    fields = []
    for part in V.PARTS:
        if part[:2] == ("prism", "GRASS"):  # tools/walk.html draws the fields, and more beyond them
            fields.append(part[2])
        elif part[1] in V.PAINTINGS:
            (bx, by, z1), (ax, ay, _), (_, _, z2) = part[2][:3]
            boards.append([part[1], round((ax + bx) / 2, 2), round((ay + by) / 2, 2), round((z1 + z2) / 2, 2), round(degrees(atan2(bx - ax, ay - by)), 2), round(hypot(ax - bx, ay - by), 2), round(z2 - z1, 2)])
        else:
            _village_part(world, part)
    for _, poly, z1, z2, stuff in ATM.SWELLS:
        x1, y1, x2, y2 = L.poly_bbox(poly)  # loose boards lie on it
        poly_floors.append([x1, y1, z1, x2, y2, z2, poly])
    for _, poly, z1, z2, stuff in V.DECKS:
        if stuff != "CLIP":
            world.slab(2, z1, z2, poly, *STUFF[stuff])
    for k in V.DITCH_WALLS:
        world.slab(2, V.BED - 16, -32, [L.OVAL_MID_OUT[k], L.OVAL_OUT[k], L.OVAL_OUT[k + 1], L.OVAL_MID_OUT[k + 1]], LIMESTONE, STONE)
    HL.settle()
    for name, x, y, z, turn, size in V.MODELS:
        if name == STATUE:
            statues.append([x, y, z, turn])  # the real thing, drawn with its own pictures
            continue
        if name.startswith("zvonov_"):
            key = name[7:]
            placed = False
            for _, parts, at_list in prop_atlases:
                if key in parts:
                    at_list.append([key, x, y, z, list(turn) if isinstance(turn, tuple) else turn, size])
                    placed = True
                    break
            if placed:
                continue
        what, k = _village_prop(name)
        tilt, yaw = (turn[0], turn[1]) if isinstance(turn, tuple) else (0, turn)
        if what == "v_bone" and isinstance(turn, tuple) and turn[2]:
            yaw += 90  # rolled over, the game's bones point sideways
        put(what, x, y, z, yaw, tilt, bump=False, size=round(size * k, 3))
    for _, x, y, z, _ in V.FIRES:
        world.tube(x, y, z - 4, z + 8, 9, 7, FORGE_GLOW, GLOW, 7)
        world.tube(x, y, z + 8, z + 26, 7, .6, TORCH_GLOW, GLOW, 7)

    # ---- 4. Solid Medieval Buildings along the wall -----------------------------------------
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
        if ib.wall_mat in ("wood", "plaster") and ib.zone not in ("forge_zone", "east_bailey"):  # tools/forge.py and tools/stables.py put their own things there
            nx, ny = g["n"]
            tx, ty = g["t"]
            put("barrel" if idx % 2 == 0 else "crate", ax + nx * (ib.depth + 24) + tx * (ib.width * 0.28),
                ay + ny * (ib.depth + 24) + ty * (ib.width * 0.28), ib.base_z, yaw=g["yaw"], bump=False)

    # ---- 5. All 19 Doorway Archways & 4 Cardinal Wall Walk Gatehouses ----------------------
    for d in L.DOORS:
        if d.n in W.SWINGS:
            continue  # plank doors in timber frames
        _archway(world, d, col=CRYPT_GRANITE if d.n in (12, 13) else ASHLAR)
    for what, frame, shape, near, far in L.ARCHES:
        world.upright(frame, shape, near, far, LIMESTONE if what == "ring" else ASHLAR, STONE)

    # Castle Zvonov heraldic sign above South Main Portcullis (Door 1)
    world.box(-108, -518, 407, 108, -512, 479, IRON, METAL)  # just below the top of the wall
    boards.append(["castle", 0, -519.5, 443, 270, 200, 64])

    # ---- 6. Nave Colonnade, Altar & Crypt ----------------------------------------------------
    for b in L.STRUCTURES:
        if b.kind in ("pillar", "crypt_pillar"):
            poly_walls.append([b.x1, b.y1, b.z1, b.x2, b.y2, b.z2, L.pillar_poly(b)])
        else:
            solids.append([b.x1, b.y1, b.z1, b.x2, b.y2, b.z2])

        if b.kind == "altar":
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z2, LIMESTONE, STONE)  # everything on it is in tools/hall.py

        elif b.kind in ("crypt_pillar", "pillar"):
            cx, cy, r = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2, (b.x2 - b.x1) / 2
            col, trim_col = (CRYPT_GRANITE, STONE_DARK) if b.kind == "crypt_pillar" else (STONE_DARK, ASHLAR)
            world.tube(cx, cy, b.z1, b.z2, r * .98, r * .92, col, STONE, 16)
            world.tube(cx, cy, b.z1, b.z1 + 10, r * 1.24, r * 1.2, trim_col, STONE, 16)
            world.tube(cx, cy, b.z1 + 10, b.z1 + 20, r * 1.2, r, trim_col, STONE, 16)
            top = b.z1 + 104 if b.kind == "crypt_pillar" else b.z2  # the ribs of the Crypt's vault start from here
            world.tube(cx, cy, top - 26, top - 8, r * .95, r * 1.28, trim_col, STONE, 16)
            world.tube(cx, cy, top - 8, top, r * 1.3, r * 1.3, trim_col, STONE, 16)

        elif b.kind == "post":
            world.box(b.x1, b.y1, b.z1, b.x2, b.y2, b.z2, DARK_OAK, PLANKS)

    # Piers between the balcony's arches, and the barrels and crates in the Crypt
    for x, y, ground in L.ARCADE[2]:
        world.tube(x, y, ground, C.PIER_TOP, 17, 17, LIMESTONE, STONE, 8)
    for p in L.PROPS:
        yaw = p.turn[1] if isinstance(p.turn, tuple) else p.turn
        if "sack" in p.model:
            world.ball(p.x, p.y, p.z + 8, 11, 11, 9 if "short" in p.model else 20, "#a08a62", CLOTH)
        elif "candle" in p.model:
            world.tube(p.x, p.y, p.z, p.z + 7, 1.7, 1.7, "#e8dcc0", FLAT, 6)
            world.ball(p.x, p.y, p.z + 9, 1.5, 1.5, 2.5, TORCH_GLOW, GLOW)
        elif isinstance(p.turn, tuple):  # lying down along x
            world.box(p.x, p.y - 12, p.z - 12, p.x + 32, p.y + 12, p.z + 12, OAK, PLANKS)
        elif "barrel" in p.model:
            small = p.model.endswith("_sml")
            put("barrel", p.x, p.y, p.z, yaw=yaw, bump=False, size=.55 if small else .87)
        else:
            long = {"p7_crate_wood_01": 30, "p7_crate_wood_01_tall": 15}.get(p.model, 15) * p.scale
            high = (62 if p.model.endswith("_tall") else 31) * p.scale
            world.box(p.x - long, p.y - 15 * p.scale, p.z, p.x + long, p.y + 15 * p.scale, p.z + high, OAK, PLANKS)

    # ---- 7. Perks, Mystery Boxes, Pack-a-Punch, Power Switch & Quest Parts -----------------
    for it in L.ITEMS:
        if it.kind == "perk":
            _perk_barrel(world, boards, labels, it.name, it.x, it.y, it.z, it.yaw)
        elif it.kind == "box":
            put("trunk", it.x, it.y, it.z, it.yaw, bump=False)
            boards.append(["box", round(it.x + cos(radians(it.yaw)) * 20, 1), round(it.y + sin(radians(it.yaw)) * 20, 1), it.z + 16, it.yaw, 50, 20])
        elif it.kind == "pap":
            # North-facing Pack-a-Punch shrine inside Underground Crypt Basement (B1, Z=-128)
            world.box(it.x - 52, it.y - 44, it.z, it.x + 52, it.y + 28, it.z + 116, "#2c2836", STONE)
            world.box(it.x - 36, it.y + 26, it.z + 24, it.x + 36, it.y + 34, it.z + 78, PAP_GLOW, GLOW)
            boards.append(["pap", it.x, it.y + 32, it.z + 96, 90, 88, 28])
            label("Pack-a-Punch", it.x, it.y + 20, it.z + 144, 26, "#d0bfff")
        elif it.kind == "power":
            # Flat on the wall behind it, facing south
            world.box(it.x - 20, it.y - 5, it.z, it.x + 20, it.y + 7, it.z + 95, IRON, METAL)
            world.box(it.x - 6, it.y - 9, it.z + 42, it.x + 6, it.y - 5, it.z + 58, FORGE_GLOW, GLOW)
            boards.append(["power", it.x, it.y + 5.5, it.z + 120, 270, 96, 36])
            label("Power Switch", it.x, it.y - 8, it.z + 152, 24, "#ffd43b")
        elif it.kind == "part":
            world.box(it.x - 14, it.y - 14, it.z, it.x + 14, it.y + 14, it.z + 28, "#705330", PLANKS)
            world.ball(it.x, it.y, it.z + 36, 9, 9, 9, GOLD, GLOW)

    # ---- 8. Torches, Banners & Exterior Forest Ring -----------------------------------------
    for _, x, y, z, yaw in light.TORCHES:
        put("torch", x, y, z, yaw, bump=False)
    for x, y, yaw in ((980, 90, 0), (980, 310, 0), (-980, 90, 180), (-980, 310, 180), (-122, 900, 90), (122, 900, 90)):
        put("banner", x, y, 424, yaw, bump=False)

    for i in range(60):
        a = i / 60 * 2 * pi
        rx, ry = 2900 + (i * 197) % 1000, 2600 + (i * 163) % 900
        if V.near_village(cos(a) * rx, 64 + sin(a) * ry, 220):
            continue
        put("pine" if i % 3 else "oak_tree", cos(a) * rx, 64 + sin(a) * ry, -8, yaw=i * 37, bump=False, size=1.1 + (i % 4) * 0.25)

    for kind, x, y, z, yaw, size in V.TREES:
        put("pine" if "pine" in kind else "oak_tree", x, y, z + 2, yaw=yaw, bump=False, size=round(size * (1.9 if "pine" in kind else 1.1), 2))

    for z in L.ZONES:
        hx, hy = L.home_of(z.key)
        off_z = 120 if z.key in ("start_zone", "keep_f2_zone", "crypt_zone") else 210
        label(z.name, hx, hy, z.z + off_z, 44, "#ffe8b0")

    # ---- 9. Doors, Spawns, Zone Volumes & Minimap Data -------------------------------------
    doors = []
    zone_names = {z.key: z.name for z in L.ZONES}
    for d in L.DOORS:
        if d.n == V.BRIDGE or d.n in W.SWINGS:
            continue
        m = Shapes()
        long_x = (d.x2 - d.x1) > (d.y2 - d.y1)
        cx, cy = (d.x1 + d.x2) / 2, (d.y1 + d.y2) / 2
        bars, rim = C.gate(L.door_arch(d)[0] - d.z, close=d.cost == 0, wide=max(d.x2 - d.x1, d.y2 - d.y1))
        for what, x1, x2, z1, z2 in bars:
            if what == "bar":
                m.tube((x1 + x2) / 2, 0, z1, z2, 3, 3, GATE_IRON, METAL, 8)
                if d.cost == 0:
                    m.tube((x1 + x2) / 2, 0, 0, z1 + 4, .5, 3.4, GATE_IRON, METAL, 6)
            else:
                m.box(x1, -5, z1, x2, 5, z2, RUST_IRON if what == "band" else GATE_IRON, METAL)
        for shape in rim:
            m.upright((0, 0, 1, 0), shape, -5, 5, GATE_IRON, METAL)
        for s in (-46, 46) if d.cost and d.n not in L.TIGHT else ():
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

    # The drawbridge and the house doors: these stay on the map after they open
    d = L.DOOR_BY_NUM[V.BRIDGE]
    shut, down = Shapes(), Shapes()
    for stuff, poly, z1, z2 in V.bridge_leaf():
        colour, pattern = STUFF[stuff]
        x1, y1, x2, y2 = L.poly_bbox(poly)
        shut.box(x1, y1, z1, x2, y2, z2, colour, pattern)
        down.box(x1, V.OUT - z2, y1 - V.OUT, x2, V.OUT - z1, y2 - V.OUT, colour, PLANKS_Y if pattern == PLANKS else pattern)  # turned over on its foot
    for a, b, r in V.chains():
        down.rod(a, b, r * 2, IRON)
    doors.append({"n": d.n, "zones": [d.a, d.b], "to": [zone_names[d.a], zone_names[d.b]], "cost": d.cost, "z": d.z, "rect": [d.x1, V.BANK, d.x2, d.y2], "at": [0, V.OUT - 20, 0],
                  "shapes": shut, "open": down, "solid": [d.x1, V.BANK, 0, d.x2, d.y2, V.LEAF]})
    def swing(leaves):
        shut, ajar = Shapes(), Shapes()
        for bits, hinge, angle in leaves:
            for stuff, poly, z1, z2 in bits:
                colour, pattern = STUFF[stuff]
                shut.slab(2, z1, z2, poly, colour, pattern)
                ajar.slab(2, z1, z2, V.turned(poly, hinge, angle), colour, pattern)
        return shut, ajar
    for n, h in W.SWINGS.items():
        d = L.DOOR_BY_NUM[n]
        shut, ajar = swing(h["leaves"])
        doors.append({"n": n, "zones": [d.a, d.b], "to": [zone_names[d.a], zone_names[d.b]], "cost": d.cost, "z": d.z, "rect": [d.x1, d.y1, d.x2, d.y2], "at": [(d.x1 + d.x2) / 2, (d.y1 + d.y2) / 2, 0],
                      "shapes": shut, "open": ajar, "solid": [d.x1, d.y1, d.z, d.x2, d.y2, d.z + 188]})
    for h in V.HOUSE_DOORS:
        shut, ajar = swing(h["leaves"])
        x1, y1, x2, y2 = L.poly_bbox(h["poly"])
        doors.append({"n": h["n"], "zones": [h["zone"], h["name"]], "to": [zone_names[h["zone"]], "the " + h["name"]], "cost": h["cost"], "z": h["z"], "rect": [x1, y1, x2, y2],
                      "at": [*h["middle"], 0], "shapes": shut, "open": ajar, "solid": [x1, y1, h["z"], x2, y2, h["z"] + h["high"], h["poly"]]})

    spawns = [
        {"n": s.name, "x": s.x, "y": s.y, "z": s.z, "zone": zkey}
        for zkey, spots in L.SPAWNS.items()
        for s in spots
        if s.kind != "window"  # those only climb out in the game
    ]

    # Z-aware zoneRects & areas for 4-level castle + bailey yards!
    zone_rects, areas = [], []
    called = {h["name"]: h["name"] for h in V.HOUSE_DOORS} | {"gate room": "Gate Room", "charnel stair": "Charnel Tower", "bone tunnel": "Bone Tunnel", "bell tower": "Bell Tower", "bell room": "Bell Room"}
    for name, room, z1, z2 in V.ROOMS:
        if name in called:
            areas.append([called[name], *L.poly_bbox(room), z1 - 8, z2, room if L.poly_area(room) > 0 else room[::-1]])
    areas.append(["Bell Tower Gallery", *L.poly_bbox(B.octagon(B.EDGE)), B.FLOOR - 8, B.TOP, B.octagon(B.EDGE)])
    for w in W.WALKS:
        areas.append([w.tag, w.x1, w.start, w.x2, w.down, 200, 440, L.rect_poly(w.x1, w.start, w.x2, w.down)])
    for st in L.WINDERS:
        for poly, z in st.treads():
            zone_rects.append([*L.poly_bbox(poly), st.zone, z - 24, z + 120, poly])
            areas.append([st.name.replace(" stair", "").replace(" south", "").replace(" north", "").replace(" crypt", ""), *L.poly_bbox(poly), z - 24, z + 120, poly])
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

    plan_polys = [[L.building_geom(b)["poly"], "#6d5b49"] for b in L.OUTER_BUILDINGS]
    plan_polys += [[poly, z.colour] for z in L.ZONES if z.key not in ("keep_f2_zone", "keep_f3_zone", "crypt_zone") for poly in L.ZONE_POLYS[z.key]]
    plan_polys += [[L.building_geom(b)["poly"], "#6d5b49"] for b in L.INNER_BUILDINGS]
    plan_polys += [[C.offset(room, 16), "#7a5c38"] for name, room, *_ in V.ROOMS[2:6]] + [list(p) for p in V.PLAN + W.PLAN]
    plan_polys += [[L.rect_poly(-96, V.BANK, 96, V.OUT), "#8a6a3c"]]
    plan_polys += [[L.rect_poly(st.x1, st.y1, st.x2, st.y2), "#8f8370"] for st in L.STAIRS]
    plan_polys += [[L.rect_poly(b.x1, b.y1, b.x2, b.y2), "#3a3834" if "bell" in b.kind else "#5c5750"] for b in L.STRUCTURES if 0 <= b.z1 < 240]
    plan_polys += [[C.ROOMS[name], "#585d66"] for name in C.TOWERS]

    gravel = [["line", path.wide, [[x, y] for x, y, *_ in G.centre(path)]] for path in G.PATHS]
    worn = []
    puddles = ATM.PUDDLES
    lush = [list(spot[:3]) for spot in L.YD.LUSH]
    grass = [[x - r, y - r, x + r, y + r] for x, y, r in lush]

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
        "outside": V._whole(V.PALISADE),
        "fields": fields,
        "world_": list(V.WORLD),
        "ovalMidIn": L.OVAL_MID_IN,
        "ovalOut": L.OVAL_OUT,
        "boards": boards,
        "paintings": {name: _picture(name.replace("_", "-")) for name in V.PAINTINGS},
        "statue": {"at": statues, "lamp": light.STATUE_LAMP, "parts": json.loads((L.ROOT / "tools" / "statue" / "king-statue.json").read_text()), "look": _picture("king-statue"), "shape": _picture("king-statue-shape")},
        "props": [{"at": at_list, "parts": parts, "look": _picture(atlas), "shape": _picture(f"{atlas}-shape")} for atlas, parts, at_list in prop_atlases if at_list],
        "signs": {"at": [[*[v for spot in s["at"] for v in spot], *V.sign_picture(s), int(s["back"] not in (None, "whitewash"))] for s in V.SIGNS],
                  "look": "data:image/webp;base64," + base64.b64encode((L.ROOT / "tools" / "pictures" / "signs-small.webp").read_bytes()).decode()},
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
        "hills": _hills(zone_cols),
        "sheets": [{"name": name, "cut": kind != "see", "look": _picture(name.replace("_", "-")), "at": [rows for _, picture, rows in HL.laid() if picture == name]} for name, kind in V.LAID.items()],
        "decals": [
            [1 if "puddle" in tex else 3, 0, x, y, z + HL.lift(x, y, z), w, h, yaw]
            for _, tex, x, y, z, w, h, yaw in ATM.DECALS
        ] + [
            [3, 1, x, y, z, w, h, yaw]
            for _, tex, x, y, z, w, h, yaw in ATM.WALL_DECALS
        ],
        "rays": ATM.GODRAYS,
        "lush": lush,
        "inside": [[(x1 + x2) / 2, (y1 + y2) / 2, (x2 - x1) / 2, (y2 - y1) / 2, z1, z2, 1, 0] for x1, y1, x2, y2, z1, z2 in L.INDOORS] + [_turned_room(name, *part, 0 if name in V.LIT else 3.5) for name, *room in V.ROOMS if name != "bell room" for part in V.LIT.get(name, [room])],
        "grass": grass,
        "covered": [[b.x1, b.y1, b.x2, b.y2] for b in L.STRUCTURES if 0 <= b.z1 < 240] + [list(L.poly_bbox(C.offset(r[1], 16))) for r in V.ROOMS]
                   + [list(L.poly_bbox(p)) for p in C.SOLID],
        "jumps": [[z.name, *L.home_of(z.key), z.z] for z in L.ZONES] + [["Wrap-around Balcony", 0, -620, 256]],
        "landBox": [-2900, -3500, 5800, 6100],
        "shadowBox": [-2688, 2688, -3392, 2496, -180, 1260],
        "planBox": [-2688, -3392, 2688, 2496],
        "size": [L.GX, L.GY, L.GW * L.STEP, L.GH * L.STEP],
        "routes": [[r.key, r.name, bool(r.closed), r.points] for r in L.ROUTES],
    }


def _hills(colours):
    """The rolling ground: how high it is at every corner of a grid, in sixteenths of an inch, and the sheets made from them."""
    nx, ny = (HL.X1 - HL.X0) // HL.CELL + 1, (HL.Y1 - HL.Y0) // HL.CELL + 1
    high = bytes(round(min(255, 16 * HL.corner(i, j))) for j in range(ny) for i in range(nx))
    level, out = HL.field()[1], []
    for z, rows in HL.sheets():
        x, y = next((p[0], p[1]) for row in rows for p in row if p[2] > z)
        zone = next(fs.zone for fs in L.FLOOR_SLABS if fs.z == z and fs.zone in HL.YARDS and L.point_in_poly(x, y, fs.poly))
        out.append([z, (rows[0][0][0] - HL.X0) // HL.CELL, (rows[0][0][1] - HL.Y0) // HL.CELL, len(rows) - 1, len(rows[0]) - 1, colours[zone]])
    earth = [[rows, "#6a5a45"] for _, rows in V.EARTH] + [[HL.drift(*drift, 40 + k), "#6a5b46" if drift[2] == 0 else "#6f5f4b"] for k, (_, *drift) in enumerate(ATM.DRIFTS)]
    return {"at": [HL.X0, HL.Y0, HL.CELL, nx, ny], "high": base64.b64encode(high).decode(), "sunk": HL.SUNK, "sheets": out, "earth": earth}


def _turned_room(name, room, z1, z2, reach=3.5):
    """A room for the indoor light: its middle, half its size, floor, ceiling, and which way it's turned."""
    if len(room) != 4:
        room = L.rect_poly(*L.poly_bbox(room))
    (ax, ay), (bx, by), (cx, cy) = room[:3]
    long, deep = hypot(bx - ax, by - ay), hypot(cx - bx, cy - by)
    return [(ax + cx) / 2, (ay + cy) / 2, long / 2 + reach, deep / 2 + reach, z1, z2,  # reaching just into the walls, so they're lit too
            f"{(bx - ax) / long:.5f}", f"{(by - ay) / long:.5f}"]


def tidy(v):
    if isinstance(v, float):
        v = round(v, 2 if abs(v) < 10 else 1)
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
