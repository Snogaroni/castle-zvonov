"""Spooky dusk atmosphere: gentle walk-over elevation swells, off-axis sightline breaks, wet puddles, dark storytelling decals,
and stock weather/mist/drip/ember FX spots.

tools/layout.py calls make(OVAL_MID_IN, OVAL_MID_OUT) once. tools/greybox.py turns SWELLS into solid walkable brushes and
DECALS into flat sheets. tools/scene.py puts SWELLS into the browser castle's walkable floors and paints PUDDLES on the dirt.
tools/light.py turns AMBIENT_FX into looping fx entities (all listed in usermap/zone_source/zm_zvonov.zone).
"""
import random
from math import atan2, cos, degrees, hypot, pi, radians, sin

from forge import on as forge_on
from gateyard import on
from hall import E, N, S, W
from tombs import rubble, turned
from village import FIRES, LAMPS, MODELS, PARTS, WALLS

made = []
SWELLS = []       # (name, poly, z1, z2, stuff) — gentle 4-9 unit walk-over rises so flat runs undulate subtly
DECALS = []       # (name, material, x, y, z, wide, high, yaw) — puddles, scorch marks, moss, muddy tracks, blood trails
WALL_DECALS = []  # (name, material, x, y, z, wide, high, yaw) — vertical blood splatters, water stains & soot streaks on walls
GODRAYS = []      # (x0, y0, z0, x1, y1, z1, r0, r1, rgb) — subtle volumetric dusk light shafts for the browser viewer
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


def _swell(name, cx, cy, z, length, width, yaw_deg, stuff="ROUND_COBBLE", high=8, two_step=True):
    """A low, smooth 2-tier walk-over mound (4u + 4u). Players and zombies glide smoothly across it."""
    h1 = 4 if two_step else high
    SWELLS.append((f"{name} low", _rect_yaw(cx, cy, length, width, yaw_deg), z, z + h1, stuff))
    if two_step and high > h1:
        SWELLS.append((f"{name} top", _rect_yaw(cx, cy, length * 0.62, width * 0.72, yaw_deg), z + h1, z + high, stuff))


def _duckboard(name, p_in0, p_out0, p_in1, p_out1, z=208, wide_frac=0.58, len_frac=0.46, stuff="WOOD_MOSSY", rise=4):
    """A weathered timber walkway plank bed laid across a puddled stretch of the Wall Walk."""
    mid_a = ((p_in0[0] + p_out0[0]) / 2, (p_in0[1] + p_out0[1]) / 2)
    mid_b = ((p_in1[0] + p_out1[0]) / 2, (p_in1[1] + p_out1[1]) / 2)
    cx, cy = (mid_a[0] + mid_b[0]) / 2, (mid_a[1] + mid_b[1]) / 2
    yaw = degrees(atan2(mid_b[1] - mid_a[1], mid_b[0] - mid_a[0]))
    seg_len = hypot(mid_b[0] - mid_a[0], mid_b[1] - mid_a[1])
    seg_wide = hypot(p_out0[0] - p_in0[0], p_out0[1] - p_in0[1])
    length = round(seg_len * len_frac, 1)
    width = round(min(100, seg_wide * wide_frac), 1)
    SWELLS.append((name, _rect_yaw(cx, cy, length, width, yaw), z, z + rise, stuff))
    # Subtle side cleats / framing rails visually grounding the duckboard (walk-through, flush)
    a = radians(yaw)
    ux, uy = cos(a), sin(a)
    vx, vy = -uy, ux
    for s in (-1, 1):
        ox, oy = cx + vx * s * (width / 2 - 4), cy + vy * s * (width / 2 - 4)
        PARTS.append(("prism", "BEAM", _rect_yaw(ox, oy, length, 5, yaw), z, z + rise + 0.6, (ux, uy)))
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
    MODELS.append(("zvonov_fallen", 192, -118, 64, 132, 1.0))   # slumped by the overturned pew
    MODELS.append(("zvonov_fallen", -218, -365, 64, 52, 1.0))   # died defending the SW barricade
    # Torn soot-stained crimson drapes flanking the high chapel arches
    for x, y, z, yaw in ((-232, -476, 238, 90), (232, -476, 238, 90), (-314, -248, 236, 0), (314, -248, 236, 180)):
        MODELS.append(("zvonov_drape", x, y, z, yaw, .92))
    # Indoor puddles under the broken windows & nave arches
    for k, (x, y, r, yaw) in enumerate(((-88, -165, 42, 18), (92, 42, 46, 75), (-142, 228, 38, 125), (38, -330, 44, 45))):
        _puddle(f"hall puddle {k}", x, y, 64, r, (k % 3) + 1, yaw)
    # Blood pools & drag trails inside the Great Chapel Hall
    for name, tex, x, y, w, h, yaw in (
        ("hall blood pew 1", "t7_decal_blood_puddles_01", 185, -112, 74, 74, 24),
        ("hall blood pew drag", "t7_decal_blood_drips_01", 215, -62, 62, 92, -25),
        ("hall blood tomb 1", "t7_decal_blood_puddles_01", 252, 315, 76, 76, 12),
        ("hall blood tomb drag", "t7_decal_blood_drips_01", 225, 265, 58, 86, 48),
        ("hall blood barricade", "t7_decal_blood_puddles_01", -222, -368, 82, 82, -18),
        ("hall blood crypt", "t7_decal_blood_drips_01", 342, 248, 60, 88, 90),
    ):
        _decal(name, tex, x, y, 64, w, h, yaw)
    # Wall blood splatters & damp grime inside the nave
    _wall_decal("hall wall blood tomb", "t7_decal_blood_puddles_01", 318, 322, 118, 64, 72, 180)
    _wall_decal("hall wall stain W", "t7_decal_grunge_moss_01", -318, -120, 140, 120, 130, 0)
    _wall_decal("hall wall stain E", "t7_decal_grunge_moss_01", 318, 120, 140, 120, 130, 180)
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
        _decal(f"scorch {tag}", "t7_decal_grunge_scorch_01", x, y, 64, 108, 108, yaw)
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
    for name, tex, x, y, w, h, yaw in (
        ("yard blood guard", "t7_decal_blood_puddles_01", -280, -922, 78, 78, 15),
        ("yard blood crash 1", "t7_decal_blood_puddles_01", 118, -1058, 70, 70, 42),
        ("yard blood crash drag", "t7_decal_blood_drips_01", 72, -982, 58, 94, 28),
        ("yard blood pillory", "t7_decal_blood_puddles_01", 412, -1552, 66, 66, 0),
    ):
        _decal(name, tex, x, y, 64, w, h, yaw)
    # Creeping ivy & water-stained masonry flush against solid gatehouse piers & curtain walls (never inside open arches!)
    for x, y, z, yaw, sc in (
        (-468, -514, 64, -90, 1.15), (468, -514, 64, -90, 1.15),
        (-360, -514, 64, -90, 1.05), (360, -514, 64, -90, 1.05),
        (-764, -1185, 64, 0, 1.1), (-764, -1485, 64, 0, 1.0), (764, -1185, 64, 180, 1.1), (764, -1445, 64, 180, 1.0),
    ):
        MODELS.append(("zvonov_vines", x, y, z, yaw, sc))
    for name, tex, x, y, z, w, h, yaw in (
        ("yard stain gate W", "t7_decal_grunge_moss_01", -255, -862, 138, 110, 130, -90),
        ("yard stain gate E", "t7_decal_grunge_moss_01", 255, -862, 138, 110, 130, -90),
        ("yard stain stalls", "t7_decal_grunge_moss_01", -765, -1325, 135, 130, 140, 0),
        ("yard blood wall E", "t7_decal_blood_puddles_01", 765, -1262, 108, 68, 76, 180),
    ):
        _wall_decal(name, tex, x, y, z, w, h, yaw)
    # Dusk god-ray angling through the South Gatehouse arch into the yard
    _ray(-85, -820, 260, 45, -1045, 64, 34, 86, (0.74, 0.84, 0.98))

    # --- C. East Stables, West Herbary, Forge, North Abbey & Village -------------------------
    # Corner debris, failed barricades, burn piles, vines & fallen guards across the other yards
    for x, y, z, yaw, sc in (
        (1715, -180, 64, 165, .95), (1540, 760, 64, 215, .95),    # East Stables corners
        (-1680, -430, 64, 25, .95), (-1650, 480, 64, -35, .95),   # West Herbary corners
        (-1380, -640, 32, 48, .92), (-1020, -1280, 32, 125, .92), # Forge corners
        (-820, 1450, 64, -40, 1.0), (620, 1460, 64, 210, 1.0),    # North Abbey corners
        (-420, -2060, 0, 18, .95), (420, -2060, 0, 162, .95),     # Village outer gate corners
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
    for tag, x, y, z, yaw in (("Stables burn", 1620, -580, 64, 120), ("Village burn", 360, -2120, 0, 40)):
        MODELS.append(("zvonov_burnpile", x, y, z, yaw, 1.0))
        FIRES.append((tag, x, y, z + 10, yaw))
        _decal(f"scorch {tag}", "t7_decal_grunge_scorch_01", x, y, z, 104, 104, yaw)
        _fx(f"embers {tag}", "fire/fx_embers_ground_blowing_sm", x, y, z + 10)
    # Failed barricades, fallen guards & vines in outer yards
    MODELS.append(("zvonov_barricade", 1710, 580, 64, 195, .92))
    MODELS.append(("zvonov_barricade", -660, 1490, 64, -15, .92))
    MODELS.append(("zvonov_fallen", 1590, -520, 64, 145, 1.0))
    MODELS.append(("zvonov_fallen", -510, -2385, 0, 72, 1.0))
    _decal("village blood tavern 1", "t7_decal_blood_puddles_01", -510, -2385, 0, 82, 82, 22)
    _decal("village blood tavern drag", "t7_decal_blood_drips_01", -525, -2445, 0, 62, 92, 12)
    _decal("stables blood guard", "t7_decal_blood_puddles_01", 1590, -520, 64, 78, 78, 45)
    # Extra creeping vines on Herbary, Abbey & Village walls
    for x, y, z, yaw, sc in (
        (-772, 220, 64, 180, 1.15), (-772, -160, 64, 180, 1.1), (772, 220, 64, 0, 1.15),
        (-280, 654, 64, 90, 1.1), (280, 654, 64, 90, 1.1), (-1780, -340, 64, 0, 1.1),
    ):
        MODELS.append(("zvonov_vines", x, y, z, yaw, sc))
    # Boarded zombie breach visuals on key damaged yard alcoves
    MODELS.append(("zvonov_breach", 764, -1495, 64, 180, 1.0))
    MODELS.append(("zvonov_breach", -764, -1515, 64, 0, 1.0))

    # --- D. Castle-at-Night Architecture & Edge Grounding ------------------------------------
    _portcullis_teeth()
    _lamp_posts()
    _edge_drifts()


def _portcullis_teeth():
    """Raised forged-iron portcullis crossbeams & downward spikes tucked inside the upper crowns of the main stone archways."""
    for tag, x, y, z_bot, wide in (
        ("Main Gate inner portcullis", 0, -1646, 148, 178),
        ("Main Gate outer portcullis", 0, -1933, 120, 178),
        ("Castle South portcullis", 0, -510, 176, 180),
        ("Castle North portcullis", 0, 638, 176, 180),
    ):
        a = on(x, y, S, tag, z_bot)
        hw = wide / 2
        a.box("IRON", -3.2, 3.2, -hw, hw, 15, 23)      # heavy forged horizontal beam
        a.box("IRON", -2.4, 2.4, -hw, hw, 30, 36)      # upper bracing bar inside arch
        n = 9
        for k in range(n):
            w = -hw + 12 + (wide - 24) * k / (n - 1)
            a.box("IRON", -2.2, 2.2, w - 2.2, w + 2.2, 12, 38)
            a.round("IRON", 0, w, 2.5, 12, 0, 0.35, 6)  # forged downward spike tooth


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
    # Gentle walk-over banked dirt/gravel drifts hugging yard walls & road curbs (well clear of all 18 loops)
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
        _swell(name, cx, cy, z, length, width, yaw, "DIRT", 6)

    # Extra loose weathered boards, pebbles & breach masonry shrapnel along approaches and damaged walls
    for x, y, z, yaw, sc in (
        (-118, -1425, 64, 19, 1.0), (118, -1440, 64, -32, .95),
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
        ("Gatehouse rubble W", -148, -1555, 64, 14, 2113),
        ("Gatehouse rubble E", 148, -1555, 64, -18, 2119),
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

    # --- 1. Subtle walk-over elevation swells (keeping layout & loop widths intact) ------------
    # South Gate Yard (Z=64): gentle cobbled crowns on the two side roads
    _swell("South east road crown", 430, -1024, 64, 176, 104, 0, "ROUND_COBBLE", 8)
    _swell("South forge road crown", -430, -1024, 64, 176, 104, 0, "ROUND_COBBLE", 8)
    # East Stables Yard (Z=64)
    _swell("East stables south crown", 1254, -240, 64, 180, 104, 90, "ROUND_COBBLE", 8)
    _swell("East stables north crown", 1226, 620, 64, 176, 100, 96, "ROUND_COBBLE", 8)
    _swell("North gate stables crown", 700, 1132, 64, 176, 100, 4, "ROUND_COBBLE", 8)
    # West Herbary Yard (Z=64)
    _swell("West herbary lane crown", -1252, -230, 64, 176, 100, 86, "ROUND_COBBLE", 8)
    # North Abbey & Graveyard (Z=64)
    _swell("Graveyard lane crown", -1276, 690, 64, 184, 102, 90, "ROUND_COBBLE", 9)
    _swell("Abbey north road crown", -590, 1154, 64, 184, 100, -12, "ROUND_COBBLE", 9)
    _swell("Abbey stair approach crown", 0, 1210, 64, 152, 124, 90, "COBBLE", 8)
    # Village outer lanes (Z=0)
    _swell("Village potters lane crown", -600, -2852, 0, 188, 96, 4, "ROUND_COBBLE", 8)
    _swell("Village west lane crown", -760, -2288, 0, 188, 96, -5, "ROUND_COBBLE", 8)
    _swell("Village chandlers lane crown", 700, -2848, 0, 184, 96, -4, "ROUND_COBBLE", 8)
    _swell("Village east lane crown", 760, -2226, 0, 184, 96, 8, "ROUND_COBBLE", 8)
    _swell("Village far gate crown", 0, -2960, 0, 168, 112, 90, "ROUND_COBBLE", 8)
    # Crypt Basement (Z=-128): subtle cracked flagstone heaves along wide south aisles
    _swell("Crypt SW flagstone heave", -380, -340, -128, 156, 98, 12, "CRYPT", 8)
    _swell("Crypt SE flagstone heave", 380, -340, -128, 156, 98, -12, "CRYPT", 8)
    # Wrap-around Balcony (Z=256): wet plank boardwalks across long straightaways (centered, well clear of prows & rails)
    _swell("Balcony east boardwalk", 1048, 200, 256, 168, 76, 90, "PLANK", 4, False)
    _swell("Balcony west boardwalk", -1048, 200, 256, 168, 76, 90, "PLANK", 4, False)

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
        (-620, -2130, 0, 56, 2, 118),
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
        _decal(name, "t7_decal_grunge_scorch_01", x, y, z, w, h, yaw)

    moss_spots = [
        ("moss crypt NW", -540, 360, -128, 130, 130, 15),
        ("moss crypt NE", 540, 340, -128, 130, 130, 72),
        ("moss graveyard W", -1180, 960, 64, 150, 140, 40),
        ("moss abbey E", 640, 1380, 64, 150, 140, 120),
        ("moss stables corner", 1580, 560, 64, 140, 130, 25),
        ("moss herbary corner", -1580, 520, 64, 140, 130, 88),
        ("mud footprints gate", 0, -1380, 64, 110, 150, 90),
        ("mud footprints stables", 1360, -480, 64, 100, 160, 35),
        ("mud footprints tavern", -520, -2560, 0, 100, 140, 15),
        ("mud footprints village", 20, -2340, 0, 104, 150, 90),
    ]
    for name, x, y, z, w, h, yaw in moss_spots:
        tex = "t7_mud_footprints_blend" if "footprints" in name else "t7_decal_grunge_moss_01"
        _decal(name, tex, x, y, z, w, h, yaw)

    # Dark Crypt storytelling: dragged blood trails from the lords' tombs toward the bell furnace (Pack-a-Punch)
    blood_spots = [
        ("blood tomb 1", -490, 140, -128, 86, 86, 12, "t7_decal_blood_puddles_01"),
        ("blood trail 1", -410, -20, -128, 72, 110, -68, "t7_decal_blood_drips_01"),
        ("blood trail 2", -310, -180, -128, 72, 110, -58, "t7_decal_blood_drips_01"),
        ("blood trail 3", -210, -320, -128, 78, 105, -48, "t7_decal_blood_drips_01"),
        ("blood crucible", -110, -380, -128, 96, 96, 30, "t7_decal_blood_puddles_01"),
        ("blood bone tunnel 1", -520, 560, -128, 84, 84, 18, "t7_decal_blood_puddles_01"),
        ("blood bone tunnel 2", -430, 590, -128, 68, 96, 78, "t7_decal_blood_drips_01"),
        ("blood monument", 0, 440, -128, 82, 82, 5, "t7_decal_blood_puddles_01"),
    ]
    for name, x, y, z, w, h, yaw, tex in blood_spots:
        _decal(name, tex, x, y, z, w, h, yaw)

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
