"""Spooky dusk atmosphere: boardwalks, banks of earth, off-axis sightline breaks, wet puddles, dark storytelling decals,
and stock weather/mist/drip/ember FX spots.

tools/layout.py calls make(OVAL_MID_IN, OVAL_MID_OUT) once. tools/greybox.py and tools/scene.py turn SWELLS into
something to stand on, DRIFTS into banks of earth, and DECALS into flat sheets.
tools/light.py turns AMBIENT_FX into looping fx entities (all listed in usermap/zone_source/zm_zvonov.zone).
"""
import random
from math import atan2, cos, degrees, hypot, pi, radians, sin

from forge import on as forge_on
from gateyard import on
from hall import E, N, S, W
from tombs import rubble, turned
from village import FIRES, LAMPS, MODELS, PARTS, SHEETS, WALLS

made = []
SWELLS = []       # (name, poly, z1, z2, stuff) — what you stand on where loose boards lie. CLIP: it can't be seen, the boards are in PARTS
DRIFTS = []       # (name, x, y, z, long, wide, yaw, high) — smooth banks of earth against walls and kerbs. tools/hills.py shapes them
DECALS = []       # (name, material, x, y, z, wide, high, yaw) — puddles and moss. Blood, soot, and footprints are our own: see STAINS
WALL_DECALS = []  # (name, material, x, y, z, wide, high, yaw) — damp and moss on walls
GODRAYS = []      # (x0, y0, z0, x1, y1, z1, r0, r1, rgb) — subtle volumetric dusk light shafts for the browser viewer
LAIN = []         # (name, x, y, z, wide, high, yaw) — every stain on the ground, for the checks in tools/greybox.py
SPLASHED = []     # (name, x, y, z, wide, high, yaw) — and on a wall. z is its middle
IVY = []          # (name, x, y, z, yaw, size, which plant, mirrored, how far off the wall)
PUDDLES = []      # [x, y, radius] for the browser ground shader
AMBIENT_FX = []   # (name, fxdef, x, y, z, yaw, pitch: -90 is straight up) — 10 verified stock BO3 FX

FX_FILES = (
    "dlc0/factory/fx_fog_ground_light_md_factory",
    "fog/fx_fog_ground_rolling_300x300",
    "weather/fx_rain_impacts_lite_lg",
    "weather/fx_wind_ground_wet_light_sm",
    "water/fx_water_drip_edge_line_100",
    "water/fx_water_drip_ceiling",
    "fire/fx_embers_ground_blowing_sm",
    "steam/fx_steam_md_ambient_ground",
    "dlc0/factory/fx_dust_motes_150x150_factory",
    "foliage/fx_fol_leaves_tree_fall_sm",
)


def _rect_yaw(cx, cy, length, width, yaw_deg):
    a = radians(yaw_deg)
    ux, uy = cos(a), sin(a)
    vx, vy = -uy, ux
    hl, hw = length / 2, width / 2
    return [
        (round(cx - ux * hl - vx * hw, 2), round(cy - uy * hl - vy * hw, 2)),
        (round(cx + ux * hl - vx * hw, 2), round(cy + uy * hl - vy * hw, 2)),
        (round(cx + ux * hl + vx * hw, 2), round(cy + uy * hl + vy * hw, 2)),
        (round(cx - ux * hl + vx * hw, 2), round(cy - uy * hl + vy * hw, 2)),
    ]


def _boards(name, cx, cy, z, length, width, yaw, seed, stuff="PLANK", rise=3.6):
    """Loose boards laid over two long runners to keep feet dry. No two are the same, and a few have slipped."""
    rng, a = random.Random(seed), radians(yaw)
    ux, uy, vx, vy = cos(a), sin(a), -sin(a), cos(a)
    SWELLS.append((name, _rect_yaw(cx, cy, length, width - 6, yaw), z, z + rise, "CLIP"))
    for s in (-1, 1):
        o = s * (width / 2 - 13)
        PARTS.append(("prism", "BEAM", _rect_yaw(cx + vx * o, cy + vy * o, length - 5, 4.5, yaw), z - .2, z + rise - 1.5, (ux, uy)))
    at = -length / 2
    while at < length / 2 - 5:
        wide = rng.uniform(6.2, 10.5)
        if rng.random() > .07:  # one is missing here and there
            slip, turn, long = rng.uniform(-3, 3), rng.choice((0, 0, 1)) * rng.uniform(-4, 4) + rng.uniform(-1, 1), width - rng.uniform(0, 9)
            mx, my = cx + ux * (at + wide / 2) + vx * slip, cy + uy * (at + wide / 2) + vy * slip
            PARTS.append(("prism", stuff, _rect_yaw(mx, my, wide, long, yaw + turn), round(z + rise - 1.5, 2), round(z + rise + rng.uniform(-.25, .25), 2), (vx, vy)))
        at += wide + rng.uniform(.5, 1.6)


def _duckboard(name, p_in0, p_out0, p_in1, p_out1, z=208, wide_frac=0.58, len_frac=0.46):
    """Boards across a puddled stretch of the Wall Walk."""
    mid_a = ((p_in0[0] + p_out0[0]) / 2, (p_in0[1] + p_out0[1]) / 2)
    mid_b = ((p_in1[0] + p_out1[0]) / 2, (p_in1[1] + p_out1[1]) / 2)
    cx, cy = (mid_a[0] + mid_b[0]) / 2, (mid_a[1] + mid_b[1]) / 2
    yaw = degrees(atan2(mid_b[1] - mid_a[1], mid_b[0] - mid_a[0]))
    length = round(hypot(mid_b[0] - mid_a[0], mid_b[1] - mid_a[1]) * len_frac, 1)
    width = round(min(100, hypot(p_out0[0] - p_in0[0], p_out0[1] - p_in0[1]) * wide_frac), 1)
    _boards(name, cx, cy, z, length, width, yaw, name)
    return cx, cy, yaw


def _puddle(name, x, y, z, r, variant=1, yaw=0):
    tex = f"t7_decal_grunge_water_puddle_0{variant}"
    DECALS.append((name, tex, round(x, 1), round(y, 1), z, round(r * 2.1, 1), round(r * 1.75, 1), round(yaw, 1)))
    if z >= -10:
        PUDDLES.append([round(x), round(y), round(r)])


def _decal(name, tex, x, y, z, w, h, yaw=0):
    DECALS.append((name, tex, round(x, 1), round(y, 1), z, round(w, 1), round(h, 1), round(yaw, 1)))


def _wall_decal(name, tex, x, y, z, w, h, yaw=0):
    WALL_DECALS.append((name, tex, round(x, 1), round(y, 1), round(z, 1), round(w, 1), round(h, 1), round(yaw, 1)))


# Our own stains, all in one picture (tools/props/brush.js): how far across and down it is there, how many squares high, and its real width.
# The Mod Tools' blood has to be brushed on by hand in Radiant. Laid down whole, it came out as plain red squares
STAINS = {
    "pool": (0, 0, 1, 70), "spreading pool": (1, 0, 1, 70), "dragged pool": (2, 0, 1, 70), "drops": (3, 0, 1, 70),
    "drag": (0, 1, 2, 62), "crawl": (1, 1, 2, 62), "bare feet": (2, 1, 2, 62), "mud": (3, 1, 2, 62),
    "splash": (0, 3, 1, 70), "hands": (1, 3, 1, 70), "scorch": (2, 3, 1, 120), "wipe": (3, 3, 1, 70),
}


def _patch(picture, left, top, wide, high, x, y, z, right, up, across, along, step, flip, off=0.45):
    """Rows for a flat piece of a picture: right and up are the ways it lies. left, top, wide, and high are where it is in the picture."""
    nx, ny = max(1, round(across / step)), max(1, round(along / step))
    n = (right[1] * up[2] - right[2] * up[1], right[2] * up[0] - right[0] * up[2], right[0] * up[1] - right[1] * up[0])
    spot = lambda u, v: tuple(round(p + a * (u - .5) * across + b * (v - .5) * along + c * off, 2) for p, a, b, c in zip((x, y, z), right, up, n))
    return [[(*spot(i / nx, j / ny), left + wide * (1 - i / nx if flip else i / nx), top + high * (1 - j / ny)) for j in range(ny + 1)] for i in range(nx + 1)]


def _stain(name, kind, x, y, z, yaw=0, size=1.0, flip=False):
    """A stain on the ground. yaw is the way its top points, which is where the feet and the drag marks go."""
    i, j, tall, wide = STAINS[kind]
    a, across = radians(yaw), wide * size
    SHEETS.append((name, "stains", _patch("stains", i / 4, j / 4, .25, tall / 4, x, y, z, (sin(a), -cos(a), 0), (cos(a), sin(a), 0), across, across * tall, 15, flip)))
    LAIN.append((name, x, y, z, across * .8, across * tall * .8, yaw - 90))


def _splash(name, kind, x, y, z, yaw, size=1.0, flip=False):
    """The same on a wall. yaw is the way the wall faces, and z is the middle of it."""
    i, j, tall, wide = STAINS[kind]
    a, across = radians(yaw), wide * size
    SHEETS.append((name, "stains", _patch("stains", i / 4, j / 4, .25, tall / 4, x, y, z, (-sin(a), cos(a), 0), (0, 0, 1), across, across * tall, 200, flip, .5)))
    SPLASHED.append((name, x, y, z, across * .8, across * tall * .8, yaw))


# Where each of the two ivies has leaves, from the top down: 13 squares across its 130 inches, and 17 up its 170
IVY_LEAVES = (
    (".............", ".............", "........#....", ".#......#....", "###.....##...", "####..#.##.#.", ".####.###..#.", ".#######..###", "############.", "############.", "############.",
     "########.###.", ".######.####.", "#######.####.", ".######.#.##.", "..#########..", "...#######..."),
    (".............", ".......##....", ".......###...", "...##...##...", "....#...#.##.", "..#.#..##.#..", "..#.#######..", "..#.#######..", ".#########...", ".##########..", ".##########..",
     ".###########.", ".##########.#", ".############", ".############", "..###.######.", "....######..."),
)


def _ivy(x, y, z, yaw, size=1.0, kind=0, flip=False, out=0):
    """Ivy climbing a wall from its foot: stems and leaves close to the stone, and more leaves a little way off it."""
    a, name = radians(yaw), f"Ivy {len(IVY)}"
    n, t, noise = (cos(a), sin(a)), (-sin(a), cos(a)), random.Random(len(IVY) * 7 + 3)
    wave = [(noise.uniform(.03, .08), noise.uniform(.02, .06), noise.uniform(0, 6)) for _ in range(3)]
    for layer, (near, deep) in enumerate(((.45, .8), (2.1, 1.7))):
        near += out
        rows = []
        for i in range(10):
            row = []
            for j in range(13):
                w, up = (i / 9 - .5) * 130 * size, j / 12 * 170 * size
                off = near + deep * (.5 + sum(sin(w * p + up * q + o + layer) for p, q, o in wave) / 6)
                row.append((round(x + t[0] * w + n[0] * off, 2), round(y + t[1] * w + n[1] * off, 2), round(z - .5 + up, 2), (kind + (1 - i / 9 if flip else i / 9)) / 2, (layer + 1 - j / 12) / 2))
            rows.append(row)
        SHEETS.append((f"{name} {layer}", "ivy", rows))
    IVY.append((name, x, y, z, yaw, size, kind, flip, out))


def _ray(x0, y0, z0, x1, y1, z1, r0, r1, rgb=(0.74, 0.84, 0.98)):
    GODRAYS.append((round(x0, 1), round(y0, 1), round(z0, 1), round(x1, 1), round(y1, 1), round(z1, 1), round(r0, 1), round(r1, 1), list(rgb)))


def _fx(name, fx, x, y, z, yaw=0, pitch=0):
    AMBIENT_FX.append((name, fx, round(x, 1), round(y, 1), round(z, 1), round(yaw, 1), pitch))


def _siege_clutter():
    """Environmental storytelling & siege decay across the castle, yards, and village — zero loop narrowing."""
    # --- A. Great Chapel Hall (F1 Z=64): Last stand inside the nave ---------------------------
    # Walk-over splintered boards & pebbles cluttering the nave edges, overturned pew & robbed tomb
    for x, y, yaw, sc in (
        (165, -115, 22, 1.05), (218, 285, -35, 1.0), (-210, -90, 68, 1.05), (215, 65, -18, .95),
        (-115, -355, 14, 1.0), (145, -325, 142, .95), (-195, 185, 80, 1.0), (-245, -370, 35, 1.1),
    ):
        MODELS.append(("zvonov_scatter", x, y, 64, yaw, sc))
    # Corner debris mounds hugging nave walls & apse corners (well clear of L1 nave loop)
    for x, y, yaw, sc in (
        (-300, -450, 35, .92), (295, -450, 145, .92), (-292, 355, -25, .88), (288, 560, 205, .90),
    ):
        MODELS.append(("zvonov_debris", x, y, 64, yaw, sc))
    # Failed furniture barricade in SW nave corner + two fallen castle guards
    MODELS.append(("zvonov_barricade", -268, -415, 64, 42, .88))
    MODELS.append(("zvonov_fallen2", 192, -118, 64, 285, 1.0))   # slumped by the overturned pew
    MODELS.append(("zvonov_fallen", -218, -365, 64, 52, 1.0))   # died defending the SW barricade
    # Torn soot-stained crimson drapes flush against solid Great Chapel Hall walls
    for x, y, z, yaw in ((-510, -479.5, 236, 90), (510, -479.5, 236, 90), (-527.5, -250, 236, 0), (527.5, -250, 236, 180)):
        MODELS.append(("zvonov_drape", x, y, z, yaw, .92))
    # Indoor puddles under the broken windows & nave arches
    for k, (x, y, r, yaw) in enumerate(((-88, -165, 42, 18), (92, 42, 46, 75), (-142, 228, 38, 125), (38, -330, 44, 45))):
        _puddle(f"hall puddle {k}", x, y, 64, r, (k % 3) + 1, yaw)
    # What happened in the Great Chapel Hall. The guard by the tipped-over pew crawled there, the one at the barricade fell where he stood,
    # and somebody barefoot got up off the old lord's tomb and walked out over the rug
    _stain("hall pew pool", "pool", 190, -114, 64, 24, .95)
    _stain("hall pew crawl", "crawl", 226, -14, 64, 258, .95)
    _stain("hall barricade pool", "spreading pool", -222, -362, 64, 200, 1.1)
    _stain("hall barricade drops", "drops", -160, -318, 64, 12, .9)
    _stain("hall tomb pool", "dragged pool", 246, 318, 64, 75, .95, True)
    _stain("hall tomb feet", "bare feet", 176, 258, 64, 200, 1.05)
    _stain("hall rug feet", "bare feet", 52, 214, 64.9, 199, .95, True)
    # And on the walls
    _splash("hall wall tomb hands", "hands", 320, 322, 122, 180, .85)
    _wall_decal("hall wall stain W", "t7_decal_grunge_moss_01", -520, -480, 140, 110, 120, 90)
    _wall_decal("hall wall stain E", "t7_decal_grunge_moss_01", 520, -480, 140, 110, 120, 90)
    # Diagonal volumetric dusk sunrays streaming down from the upper nave clerestory onto the chapel puddles!
    _ray(-285, -195, 395, -75, -145, 64, 24, 68, (0.72, 0.84, 1.0))
    _ray(-275, 15, 395, 85, 55, 64, 26, 74, (0.72, 0.84, 1.0))
    _ray(-285, 205, 395, -110, 235, 64, 24, 62, (0.76, 0.85, 1.0))

    # --- B. South Gate Yard (Z=64): Overrun medieval siege courtyard -------------------------
    # Overhanging timber scaffolding hugging the castle's SW & SE south walls (well clear of the y=-1024 yard gates!)
    sc_e = on(610, -514, S, "East scaffold")
    sc_e.model("zvonov_scaffold", 0, 0, 0)
    sc_e.block("scaffold", 0, 44, -54, 54, 118)
    sc_w = on(-610, -514, S, "West scaffold")
    sc_w.model("zvonov_scaffold", 0, 0, 0)
    sc_w.block("scaffold", 0, 44, -54, 54, 118)
    # Broken palisade chokepoint fences jutting partially from the castle wall edges (well clear of L4)
    fn_w = turned(on(-340, -892, S, "West barricade fence"), 0, 0, -28)
    fn_w.model("zvonov_fence", 0, 0, 0)
    fn_w.block("fence", -14, 14, -42, 42, 56)
    fn_e = turned(on(385, -892, S, "East barricade fence"), 0, 0, 26)
    fn_e.model("zvonov_fence", 0, 0, 0)
    fn_e.block("fence", -14, 14, -42, 42, 56)
    # Smoldering corner burn piles with live embers & scorch marks
    for tag, x, y, yaw in (("South burn E", 645, -885, 145), ("South burn W", -645, -885, 35)):
        MODELS.append(("zvonov_burnpile", x, y, 64, yaw, 1.0))
        FIRES.append((tag, x, y, 74, yaw))
        _stain(f"scorch {tag}", "scorch", x, y, 64, yaw, 1.0)
        _fx(f"embers {tag}", "fire/fx_embers_ground_blowing_sm", x, y, 74)
    # Corner timber/masonry debris piles & walk-over floor splinters
    for x, y, yaw, sc in (
        (-710, -965, 42, .95), (710, -1410, 215, .95), (-545, -1590, 22, .92), (555, -1590, 155, .92),
    ):
        MODELS.append(("zvonov_debris", x, y, 64, yaw, sc))
    for x, y, yaw, sc in (
        (112, -1052, 35, 1.05), (122, -1312, -18, .95), (-605, -1290, 62, 1.0), (-75, -945, 12, 1.05),
        (335, -1525, 110, .95), (-265, -1355, -40, 1.0),
    ):
        MODELS.append(("zvonov_scatter", x, y, 64, yaw, sc))
    # Fallen guard slumped beside the broken west palisade + blood trails across the South Gate Yard
    MODELS.append(("zvonov_fallen", -282, -922, 64, -38, 1.0))
    _stain("yard guard pool", "pool", -284, -920, 64, 15, 1.05)
    _stain("yard guard drag", "drag", -246, -996, 64, 244, .95)
    _stain("yard crash pool", "spreading pool", 120, -1052, 64, 42)
    _stain("yard crash drops", "drops", 62, -996, 64, 74, 1.05)
    _stain("yard pillory pool", "dragged pool", 412, -1546, 64, 100, .95)
    _stain("yard pillory drops", "drops", 372, -1492, 64, 60, .8, True)
    # Creeping ivy & water-stained masonry flush against solid castle & divider walls, clear of the torches, shields, and boards
    for name, tex, x, y, z, w, h, yaw in (
        ("yard stain gate W", "t7_decal_grunge_moss_01", -520, -512, 138, 110, 125, -90),
        ("yard stain gate E", "t7_decal_grunge_moss_01", 520, -512, 138, 110, 125, -90),
        ("yard stain stalls", "t7_decal_grunge_moss_01", -768, -1325, 135, 130, 140, 0),
    ):
        _wall_decal(name, tex, x, y, z, w, h, yaw)
    _splash("yard wall splash", "splash", 768, -1262, 112, 180, 1.05)   # behind the weapon rack
    # Dusk god-ray angling through the South Gatehouse arch into the yard
    _ray(-85, -820, 260, 45, -1045, 64, 34, 86, (0.74, 0.84, 0.98))

    # --- C. East Stables, West Herbary, Forge, North Abbey & Village -------------------------
    # Corner debris, failed barricades, burn piles, vines & fallen guards across the other yards
    for x, y, z, yaw, sc in (
        (1715, -180, 64, 165, .95), (1540, 760, 64, 215, .95),    # East Stables corners
        (-1680, -430, 64, 25, .95), (-1650, 480, 64, -35, .95),   # West Herbary corners
        (-1380, -640, 32, 48, .92), (-1020, -1280, 32, 125, .92), # Forge corners
        (-820, 1450, 64, -40, 1.0), (620, 1460, 64, 210, 1.0),    # North Abbey corners
        (-420, -2190, 0, 18, .95), (440, -2168, 0, 162, .95),     # Village outer gate corners
    ):
        MODELS.append(("zvonov_debris", x, y, z, yaw, sc))
    for x, y, z, yaw, sc in (
        (1340, -210, 64, 40, 1.05), (1380, 420, 64, -22, 1.0),
        (-1350, -65, 64, 75, 1.0), (-1420, 260, 64, 15, 1.0),
        (-1190, -1080, 32, 110, 1.0), (0, 1160, 64, 30, 1.05),
        (-520, -2420, 0, 28, 1.05), (140, -2440, 0, -52, 1.0),
    ):
        MODELS.append(("zvonov_scatter", x, y, z, yaw, sc))
    # Smoldering burn piles in Stables & Village
    for tag, x, y, z, yaw in (("Stables burn", 1620, -580, 64, 120), ("Village burn", 520, -2402, 0, 40)):
        MODELS.append(("zvonov_burnpile", x, y, z, yaw, 1.0))
        FIRES.append((tag, x, y, z + 10, yaw))
        _stain(f"scorch {tag}", "scorch", x, y, z, yaw, 1.0)
        _fx(f"embers {tag}", "fire/fx_embers_ground_blowing_sm", x, y, z + 10)
    # Failed barricades, fallen guards & vines in outer yards
    MODELS.append(("zvonov_barricade", 1710, 580, 64, 195, .92))
    MODELS.append(("zvonov_barricade", -660, 1490, 64, -15, .92))
    MODELS.append(("zvonov_fallen2", 1590, -520, 64, 145, 1.0))
    MODELS.append(("zvonov_fallen", -510, -2385, 0, 72, 1.0))
    _stain("tavern guard pool", "pool", -512, -2387, 0, 22, 1.05, True)
    _stain("tavern guard feet", "bare feet", -540, -2470, 0, 248, 1.1)
    _stain("stables guard pool", "spreading pool", 1588, -520, 64, 45, 1.05)
    _stain("stables guard drag", "drag", 1520, -470, 64, 140, .95, True)
    _every_ivy()
    # Boarded zombie breach visuals on key damaged yard alcoves
    MODELS.append(("zvonov_breach", 767.5, -1484, 64, 180, 1.0))
    MODELS.append(("zvonov_breach", -767.5, -1484, 64, 0, 1.0))

    # --- D. Castle-at-Night Architecture & Edge Grounding ------------------------------------
    _portcullis_teeth()
    _lamp_posts()
    _edge_drifts()


def _every_ivy():
    """Every one of these has bare wall behind all of its leaves. tools/greybox.py checks that again each time."""
    for spot in (
        # South Gate Yard. The first is the one by the weapon rack
        (768, -1385, 64, 180, 1.0), (768, -750, 64, 180, 1.0), (-768, -765, 64, 0, 1.0), (699.3, -1565.1, 64, 114.8, .95), (-555.9, -1631.4, 64, 65.2, .8, 1),
        (441.6, -1648, 64, 90, .95), (128, -1480, 64, 0, .72), (-128, -1467, 64, 180, .55, 1, True), (412, -512, 64, -90, .7, 1),
        # East Stables Yard
        (832, -1425.5, 64, 0, 1.0), (832, -1300, 64, 0, .9), (1161.9, -1339.1, 64, 116.26, 1.0), (1541.8, -1037.1, 64, 130.61, 1.0), (1745.2, -597, 64, 55.97, 1.0),
        (1977.2, -234.5, 64, 162.52, 1.0), (1897.2, 616.2, 64, -162.52, 1.0), (2000, 160, 64, -90, .8),
        # West Herbary Yard and the Forge
        (-1908.7, -452, 64, 17.48, 1.0), (-998.5, -512, 64, 90, 1.0), (-2000, 160, 64, -90, .8), (-1284.2, -1257.9, 32, 49.39, 1.0), (-832, -1234.6, 32, 180, 1.0),
        # North Abbey Yard, and the back of the castle
        (-1822.4, 785.2, 64, -34.03, 1.0), (-1541.8, 1165.1, 64, -49.39, 1.0), (-1312.8, 1361.4, 64, -49.39, 1.0), (-1489.9, 704, 64, 90, 1.0), (-993.8, 704, 64, 90, 1.0),
        (-339.1, 640, 64, 90, 1.0), (435.9, 640, 64, 90, 1.0), (768, 900.8, 64, 180, 1.0), (768, 1586.6, 64, 180, 1.0), (1284.2, 1385.9, 64, -130.61, 1.0), (1639.6, 1055.8, 64, -145.97, 1.0),
        (299.3, 1767.7, 64, -102.86, .8, 1),
    ):
        _ivy(*spot)
    for x, y, yaw, size, kind, flip in (  # up the sides of the village houses, over their beams
        (-953.2, -2440.4, 104, .85, 0, False), (-877.8, -2421.6, 104, .85, 0, True), (-860.3, -2813, -76, .85, 0, False), (-784.9, -2794.2, -76, .85, 1, False), (-922.8, -2789, -166, .7, 1, True),
        (946.6, -2548.2, 12, .85, 0, False), (905, -2352.6, 12, .7, 1, True), (842, -2325.1, 102, .85, 0, False), (869.4, -2646.5, -78, .85, 0, False),
        (-1808.9, -2483.4, -158.2, .85, 0, False), (-1753.1, -2622.6, -158.2, .85, 0, False), (-1555.9, -2624.5, -68.2, .85, 1, True), (-1598.6, -2362.7, 21.8, .7, 1, True),
        (1378.8, -3051.3, -50.9, .85, 0, False), (1466.1, -2980.3, -50.9, .85, 0, False), (1205.6, -2957.1, -140.9, .85, 1, False), (1438.4, -2767.8, 39.1, .85, 1, True), (1370.6, -2748.7, 129.1, .7, 1, False),
        (-1941, -1876, -143.7, .85, 0, False), (-1805.5, -1925.3, -53.7, .85, 0, False), (-1915.3, -1708.2, 126.3, .7, 0, False),
        (-696.7, -3098.5, -114.1, .85, 0, False), (-596.3, -3143.4, -114.1, .85, 0, False), (-639.6, -2970.7, 65.9, .85, 0, False),
        (1632.2, -2369.5, 22.4, .85, 0, False), (1589.8, -2266.5, 22.4, .85, 0, False), (1544, -2486.2, -67.6, .85, 0, False), (1452.2, -2483.9, -157.6, .7, 1, True),
        (2086.8, -1373.5, 43.5, .85, 0, False), (1922.8, -1584.2, -136.5, .7, 1, True),
    ):
        _ivy(x, y, 0, yaw, size, kind, flip, 3)


def _portcullis_teeth():
    """Raised forged-iron portcullis crossbeams & downward spikes tucked inside the upper crowns of the main stone archways."""
    for tag, x, y, z_bot, wide in (
        ("Main Gate inner portcullis", 0, -1646, 148, 178),
        ("Main Gate outer portcullis", 0, -1933, 120, 178),
        ("Castle South portcullis", 0, -510, 176, 180),
        ("Castle North portcullis", 0, 894, 176, 180),   # Door 4, at the far end of the round apse
    ):
        a = on(x, y, S, tag, z_bot)
        hw = wide / 2
        a.box("IRON", -3.2, 3.2, -hw, hw, 15, 23)      # heavy forged horizontal beam
        a.box("IRON", -2.4, 2.4, -hw, hw, 30, 36)      # upper bracing bar inside arch
        n = 9
        for k in range(n):
            w = -hw + 12 + (wide - 24) * k / (n - 1)
            a.box("IRON", -2.2, 2.2, w - 2.2, w + 2.2, 12, 38)
            a.round("IRON", 0, w, 0.35, 0, 12, 2.5, 6)  # forged downward spike tooth


def _lamp_posts():
    """Warm wrought-iron medieval courtyard & road lamp posts casting amber pools against the cold moonlit twilight."""
    for tag, x, y, z in (
        ("Gatehouse lamp W", -136, -1355, 64),
        ("Gatehouse lamp E", 136, -1355, 64),
        ("Portcullis lamp W", -142, -885, 64),
        ("Portcullis lamp E", 142, -885, 64),
        ("Bridge lamp W", -144, -2175, 0),
        ("Bridge lamp E", 144, -2175, 0),
        ("Village road lamp W", -210, -2580, 0),
        ("Village road lamp E", 210, -2580, 0),
        ("Abbey gate lamp W", -144, 1110, 64),
        ("Abbey gate lamp E", 144, 1110, 64),
    ):
        a = on(x, y, N, tag, z)
        a.box("PLINTH", -11, 11, -11, 11, 0, 28)       # cut fieldstone base
        a.box("STONE", -13, 13, -13, 13, 28, 32)       # overhanging stone cap
        a.round("IRON", 0, 0, 3.6, 32, 42, 2.4, 8)     # flared cast-iron collar
        a.round("IRON", 0, 0, 2.2, 42, 134, 1.5, 8)    # tall slender iron shaft
        a.round("IRON", 0, 0, 3.2, 132, 136, 5.2, 6)   # lantern pan
        a.round("LAMP_GLOW", 0, 0, 4.1, 136, 150, 4.8, 6)  # warm amber glass/glow core
        a.model("p7_candle_med_on", 0, 0, 137)
        for k in range(6):
            t = 2 * pi * k / 6
            a.rod("IRON", (cos(t) * 4.6, sin(t) * 4.6, 136), (cos(t) * 5.2, sin(t) * 5.2, 151), 0.45)
        a.round("IRON", 0, 0, 6.8, 150, 158, 1.2, 6)   # sloped iron hood
        a.round("IRON", 0, 0, 1.2, 158, 165, 0.3, 6)   # finial spike
        for s in (-1, 1):
            a.rod("IRON", (0, s * 2.2, 118), (0, s * 10, 133), 0.55)
        LAMPS.append((tag, x, y, z + 144))
        a.block("lamp post", -12, 12, -12, 12, 156)


def _edge_drifts():
    """Banked wall-foot earth & rubble drifts, loose path-edge planks, and breach shrapnel softening hard 90-degree edges."""
    # Smooth banks of earth against the yard walls and along the road (well clear of all 18 loops)
    for name, cx, cy, z, length, width, yaw in (
        ("South wall drift W", -620, -1470, 64, 120, 40, 22),
        ("South wall drift E", 405, -1555, 64, 140, 44, -8),
        ("South west wall drift", -732, -1135, 64, 175, 44, 90),
        ("South east wall drift", 732, -1380, 64, 175, 44, 90),
        ("Village road curb W", -195, -2380, 0, 210, 52, 88),
        ("Village road curb E", 195, -2420, 0, 210, 52, 92),
        ("Abbey wall drift N", 360, 1485, 64, 170, 46, -10),
        ("Stables wall drift E", 1685, 195, 64, 210, 50, 92),
        ("Herbary wall drift W", -1690, 110, 64, 210, 50, 88),
    ):
        DRIFTS.append((name, cx, cy, z, length * 1.25, width * 1.9, yaw, 8))

    # Extra loose weathered boards, pebbles & breach masonry shrapnel along approaches and damaged walls
    for x, y, z, yaw, sc in (
        (-74, -1338, 64, 19, 1.0), (82, -1336, 64, -32, .95),
        (-215, -1245, 64, 58, .95), (218, -1210, 64, -44, 1.0),
        (715, -1495, 64, 12, 1.1), (-715, -1515, 64, -18, 1.1),   # shrapnel below the 2 boarded breaches
        (-110, -2215, 0, 27, 1.05), (116, -2235, 0, -35, 1.0),    # loose planks flanking the drawbridge road
        (-168, -2690, 0, 64, .95), (175, -2710, 0, -22, 1.0),
        (-125, 975, 64, 38, 1.0), (132, 995, 64, -29, .95),
    ):
        MODELS.append(("zvonov_scatter", x, y, z, yaw, sc))

    # Small field-stone rubble clusters grounding damaged breach edges & road curbs (walk-over / edge-hugging)
    for tag, x, y, z, yaw, seed in (
        ("Breach shrapnel E", 734, -1495, 64, 180, 2101),
        ("Breach shrapnel W", -734, -1515, 64, 0, 2107),
        ("Gatehouse rubble W", -176, -1306, 64, 14, 2113),
        ("Gatehouse rubble E", 176, -1306, 64, -18, 2119),
        ("Village bridge stones W", -175, -2165, 0, 32, 2125),
        ("Village bridge stones E", 175, -2165, 0, -26, 2131),
    ):
        a = turned(on(x, y, N, tag, z), 0, 0, yaw)
        rubble(a, -18, 18, -24, 24, 5, seed)


def _cloister_ruin(name, x, y, z, yaw, seed):
    """A staggered, off-axis ruined mossy masonry cluster in the wide-open North Abbey yard — breaks sightlines and long straight runs."""
    a = turned(on(x, y, N, name, z), 0, 0, yaw)
    rng = random.Random(seed)
    a.box("PLINTH", -36, 36, -18, 18, 0, 12)
    a.box("STONE", -30, 16, -14, 14, 12, 34)
    a.box("STONE", 12, 32, -13, 13, 12, 22)
    # Angled fallen cap stone + moss rubble
    b = turned(a, 24, 10, 28)
    b.box("PLINTH", -14, 14, -9, 9, 0, 10)
    rubble(a, -52, -28, 12, 34, 5, seed)
    rubble(a, 22, 46, -32, -12, 4, seed + 7)
    a.model("p7_foliage_grass_tall_cluster_sml", -34, -22, 0, rng.randrange(360), 1.0)
    a.model("p7_foliage_grass_tall_cluster_sml_dry", 36, 18, 0, rng.randrange(360), 0.9)
    a.model("p7_candle_med_on", -10, 0, 34, rng.randrange(360), 1.1)
    a.model("p7_candle_med_on", -2, 6, 34, rng.randrange(360), 0.9)
    a.block("ruin", -40, 40, -22, 22, 42)


def make(oval_mid_in, oval_mid_out):
    if made:
        return
    made.append(1)

    # --- 1. Wet boardwalks. The rises and hollows in the ground outdoors are in tools/hills.py ------------
    _boards("Balcony east boardwalk", 1048, 200, 256, 168, 76, 90, 31)
    _boards("Balcony west boardwalk", -1048, 200, 256, 168, 76, 90, 32)

    # 360° Wall Walk (Z=208): 8 weathered timber duckboards bridging wet puddles
    ww_mids = []
    for seg in (1, 4, 7, 10, 13, 16, 19, 22):
        cx, cy, yaw = _duckboard(f"Wall Walk duckboard {seg}", oval_mid_in[seg], oval_mid_out[seg], oval_mid_in[seg + 1], oval_mid_out[seg + 1])
        ww_mids.append((seg, cx, cy, yaw))

    # --- 2. Gentle off-axis sightline & flow breaks in the wide-open North Abbey yard ---------
    _cloister_ruin("Abbey ruin W", -190, 1280, 64, 24, 1411)
    _cloister_ruin("Abbey ruin E", 520, 1265, 64, -29, 1417)
    # Subtle off-axis mossy stone markers along edges (strictly walk-around clear of paths)
    for tag, x, y, z, yaw, seed in (
        ("Graveyard cairn edge", -1015, 1380, 64, 34, 1423),
        ("Abbey wall rubble", 210, 1580, 64, -18, 1429),
    ):
        a = turned(on(x, y, N, tag, z), 0, 0, yaw)
        rubble(a, -18, 18, -14, 14, 5, seed)
        a.model("p7_foliage_grass_tall_cluster_sml_dry", 14, -8, 0, seed * 7 % 360, 0.9)

    # --- 3. Wet reflective rain puddles (BO3 decals + browser ground shader) -----------------
    puddle_spots = [
        # South Gate Yard (Z=64)
        (0, -1310, 64, 58, 1, 12),
        (-180, -1100, 64, 62, 2, 48),
        (220, -1120, 64, 54, 3, 105),
        (560, -1020, 64, 58, 1, 22),
        (-560, -1020, 64, 60, 2, 138),
        # East Stables Yard (Z=64)
        (1420, -900, 64, 72, 1, 18),
        (1270, -60, 64, 56, 2, 77),
        (1340, 380, 64, 62, 3, 162),
        (780, 1130, 64, 58, 1, 44),
        # West Herbary Yard (Z=64)
        (-1310, -40, 64, 58, 2, 91),
        (-1380, 320, 64, 56, 3, 15),
        (-1240, 920, 64, 60, 1, 124),
        # Forge (Z=32)
        (-1120, -1180, 32, 62, 2, 64),
        (-1340, -760, 32, 54, 3, 19),
        # North Abbey & Graveyard (Z=64)
        (-860, 1210, 64, 64, 1, 33),
        (-120, 1090, 64, 58, 2, 146),
        (180, 1410, 64, 62, 3, 82),
        # Village (Z=0)
        (300, -2960, 0, 68, 1, 52),
        (-620, -2226, 0, 56, 2, 118),
        (1560, -2060, 0, 60, 3, 27),
        (-140, -2460, 0, 58, 1, 74),
        (-980, -2790, 0, 62, 2, 140),
        (980, -2790, 0, 62, 3, 9),
        # Rooftop & Balcony (wet dusk stone)
        (0, 310, 448, 62, 1, 36),
        (-420, -120, 448, 54, 2, 111),
        (844, 60, 256, 48, 3, 90),
        (-844, 60, 256, 48, 1, 90),
    ]
    for k, (x, y, z, r, v, yaw) in enumerate(puddle_spots):
        _puddle(f"puddle {k}", x, y, z, r, v, yaw)
    # Puddles right under/beside the Wall Walk duckboards
    for seg, cx, cy, yaw in ww_mids:
        a = radians(yaw)
        _puddle(f"ww puddle {seg}", cx + cos(a) * 68, cy + sin(a) * 68, 208, 46, (seg % 3) + 1, yaw)

    # --- 4. Scorch/soot, damp moss, muddy footprints & dark Crypt drag/blood trails ----------
    scorch_spots = [
        ("scorch bell furnace", -1170, -825, 32, 140, 140, 22),
        ("scorch smithy", -1720, -700, 32, 120, 120, 65),
        ("scorch herbary still", -1500, -150, 64, 120, 120, 14),
        ("scorch roof beacon", -865, 200, 448, 128, 128, 40),
        ("scorch crucible", -142, -454, -128, 118, 118, 18),
        ("scorch bridge basket W", -150, -2192, 0, 88, 88, 0),
        ("scorch bridge basket E", 150, -2192, 0, 88, 88, 30),
        ("scorch night watch", 795, 667, 448, 96, 96, 45),
    ]
    for name, x, y, z, w, h, yaw in scorch_spots:
        _stain(name, "scorch", x, y, z, yaw, w / 112)

    moss_spots = [
        ("moss crypt NW", -540, 360, -128, 130, 130, 15),
        ("moss crypt NE", 540, 340, -128, 130, 130, 72),
        ("moss graveyard W", -1180, 960, 64, 150, 140, 40),
        ("moss abbey E", 640, 1380, 64, 150, 140, 120),
        ("moss stables corner", 1580, 560, 64, 140, 130, 25),
        ("moss herbary corner", -1580, 520, 64, 140, 130, 88),
    ]
    for name, x, y, z, w, h, yaw in moss_spots:
        _decal(name, "t7_decal_grunge_moss_01", x, y, z, w, h, yaw)
    for name, x, y, z, yaw in (  # muddy boots, coming and going
        ("mud gate", 14, -1296, 64, 92), ("mud stables", 1330, -470, 64, 118), ("mud tavern", -520, -2572, 0, 172), ("mud village", 18, -2330, 0, 88),
    ):
        _stain(name, "mud", x, y, z, yaw, 1.05)

    # Dark Crypt storytelling: dragged blood trails from the lords' tombs toward the bell furnace (Pack-a-Punch)
    for name, kind, x, y, yaw, size, flip in (
        ("tomb 1 pool", "pool", -490, 140, 12, 1.15, False),
        ("tomb trail 1", "crawl", -424, 30, 300, 1.05, False),
        ("tomb trail 2", "drag", -345, -116, 299, 1.0, True),
        ("tomb trail 3", "crawl", -250, -262, 304, 1.0, True),
        ("crucible pool", "spreading pool", -112, -378, 30, 1.25, False),
        ("crucible drops", "drops", -176, -352, 160, .9, False),
        ("bone tunnel pool", "dragged pool", -520, 560, 40, 1.1, False),
        ("bone tunnel wipe", "wipe", -432, 590, 10, 1.05, False),
        ("monument pool", "pool", 0, 440, 5, 1.1, True),
        ("monument feet", "bare feet", 40, 352, 292, 1.05, False),
    ):
        _stain(f"crypt {name}", kind, x, y, -128, yaw, size, flip)

    # --- 5. Siege decay, floor/wall clutter, blood trails, vines, barricades & god-rays -----
    _siege_clutter()

    # --- 6. Ambient weather, mist, drip, steam, ember, dust & falling leaf FX ----------------
    fog_light = "dlc0/factory/fx_fog_ground_light_md_factory"
    fog_roll = "fog/fx_fog_ground_rolling_300x300"
    rain = "weather/fx_rain_impacts_lite_lg"
    wet_wind = "weather/fx_wind_ground_wet_light_sm"
    drip_edge = "water/fx_water_drip_edge_line_100"
    drip_ceil = "water/fx_water_drip_ceiling"
    embers = "fire/fx_embers_ground_blowing_sm"
    steam = "steam/fx_steam_md_ambient_ground"
    motes = "dlc0/factory/fx_dust_motes_150x150_factory"
    leaves = "foliage/fx_fol_leaves_tree_fall_sm"

    for k, (x, y, z) in enumerate((
        (-360, -240, -124), (360, -240, -124), (0, 260, -124), (-460, 580, -124),
        (-980, 1080, 68), (0, 1240, 68), (-320, -2100, 4), (320, -2100, 4),
        (-120, -140, 68), (140, 80, 68), (0, -340, 68), (-510, -2380, 4),
    )):
        _fx(f"mist {k}", fog_light, x, y, z)
    for k, (x, y, z) in enumerate((
        (0, -1160, 68), (-460, -1020, 68), (460, -1020, 68), (1320, 160, 68),
        (-1320, 160, 68), (-1180, -900, 36), (0, -2580, 4), (0, -2960, 4),
    )):
        _fx(f"fog roll {k}", fog_roll, x, y, z)
    for k, (x, y, z) in enumerate((
        (-180, -1100, 66), (1270, -60, 66), (-1310, -40, 66), (180, 1410, 66),
        (0, 310, 450), (-140, -2460, 2),
    )):
        _fx(f"rain {k}", rain, x, y, z, 0, -90)  # splashes in six of the puddles. This one sprays out of a wall unless it's tipped over to face the sky
    for k, (x, y, z, yaw) in enumerate((
        (0, 1910, 212, 0), (0, -1790, 212, 0), (2130, 64, 212, 90), (-2130, 64, 212, 90),
    )):
        _fx(f"wall wind {k}", wet_wind, x, y, z, yaw)
    for k, (x, y, z, yaw) in enumerate((
        (0, -560, 232, 0), (0, -1790, 196, 0), (-768, 1240, 344, 90),
        (918, 1240, 344, 90), (-960, -1020, 198, 90), (0, -2060, 168, 0),
    )):
        _fx(f"edge drip {k}", drip_edge, x, y, z, yaw)
    for k, (x, y, z) in enumerate((
        (-280, -180, 42), (280, 180, 42), (-460, 590, 24), (-640, 1460, 180),
    )):
        _fx(f"vault drip {k}", drip_ceil, x, y, z)
    for k, (x, y, z) in enumerate((
        (-1190, -850, 42), (-1730, -710, 44), (-865, 200, 470), (-142, -454, -118),
    )):
        _fx(f"embers {k}", embers, x, y, z)
    for k, (x, y, z) in enumerate((
        (-1500, -150, 74), (-1180, -960, 38), (-1620, -1060, 38),
    )):
        _fx(f"steam {k}", steam, x, y, z)
    for k, (x, y, z) in enumerate((
        (0, -80, 140), (0, 360, 148), (-360, 20, 330), (360, 20, 330),
    )):
        _fx(f"dust motes {k}", motes, x, y, z)
    for k, (x, y, z) in enumerate((
        (-360, -2500, 210), (420, -2520, 210), (-1060, 1140, 240), (240, 1340, 240),
    )):
        _fx(f"falling leaves {k}", leaves, x, y, z)
