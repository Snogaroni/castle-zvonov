"""Everything about light: the sun, the sky, how much the picture may brighten, the torches, and the light probes.

  py tools/light.py        lists every torch and probe

tools/greybox.py puts all of this on the map. tools/art.py makes what it needs in the Mod Tools: our sun and sky settings,
the torch model and its flame.

Brightness counts in stops: one more is twice as bright. Three things have to fit together, or rooms turn black or white:
  - A lamp needs "stops" close to the sun's number. Without it, the game all but ignores the lamp.
  - evmin to evmax is how far the picture may brighten by itself. Treyarch's default day allows 15 stops, which made two
    spots side by side look like night and day. About 2 to 2.5 is right.
  - Every room needs a probe with a box that fills it. A probe sees what's around it, and lights its box with that. Anywhere
    without one is lit by the big probe out in the open sky, so indoors gets blue daylight from nowhere.
The guides are in the Mod Tools' docs_modtools: Lighting_Parameters, Lighting_Probe_Workflow and SunSky_Light_SetUp.
"""
from math import atan2, cos, degrees, hypot, radians, sin

import atmosphere as ATM
import belltower as B
import castle as C
import layout as L
import mapfile as M
import village as V

# --- The sun, the sky, and the cold foggy dusk --------------------------------------------
# Spooky, cold, wet, slightly foggy dusk: stormy twilight sky, cool blue-grey mist, and a 2.4-stop adaptation cap
EYES = dict(ev=8.8, evcmp=0, evmin=7.0, evmax=9.4, skyboxmodel="zvonov_skybox")
SUN = {
    "zvonov_day": ("mobile_safehouse_twilight", dict(EYES, stops=9.6, pitch=156, yaw=215, colorSRGB="0.48 0.62 0.84 1")),      # what bounces around outside
    "zvonov_day_now": ("mobile_safehouse_twilight", dict(EYES, stops=8.6, pitch=156, yaw=215, colorSRGB="0.44 0.58 0.82 1")),  # what you see
}
SKY = {"zvonov_sky": ("mtl_skybox_mobile_safehouse_twilight", dict(skyStops=8.0, colorTint="0.58 0.68 0.86 1"))}
SKYBOX = {"zvonov_skybox": ("skybox_mobile_safehouse_twilight", dict(skinOverride=r"mtl_skybox_default zvonov_sky\r\n"))}
FOG = {
    "zvonov_fog": ("mp_apartments", dict(
        basedist=320, halfdist=2400, halfheight=420,
        atmospherefogcolor="0.48 0.60 0.76 1", atmospherefogdensity=0.85,
        atmosphereinscatterstrength=8.2, atmosphereextinctionstrength=0.85,
        atmospherehazebasedist=2500, atmospherehazecolor="0.52 0.62 0.78 1", atmospherehazedensity=0.15,
        fogcolor="0.44 0.56 0.72 1", fogintensity=56, fogopacity=0.62,
        sunfogcolor="0.58 0.64 0.76 1", sunfogintensity=64, sunfogopacity=0.35,
    )),
    "zvonov_fog_crypt": ("mp_apartments", dict(
        basedist=140, halfdist=1050, halfheight=240,
        atmospherefogcolor="0.22 0.30 0.44 1", atmospherefogdensity=1.10,
        atmosphereinscatterstrength=7.0, atmosphereextinctionstrength=0.90,
        atmospherehazebasedist=1600, atmospherehazecolor="0.22 0.30 0.44 1", atmospherehazedensity=0.10,
        fogcolor="0.20 0.28 0.42 1", fogintensity=28, fogopacity=0.72,
        sunfogcolor="0.24 0.32 0.46 1", sunfogintensity=24, sunfogopacity=0.20,
    )),
}
SUN_VOLUME = {"ssi": "zvonov_day", "ssi1": "zvonov_day", "ssi1_runtime_override": "zvonov_day_now", "grid_density": 64,
              "shadowSplitCount": 3, "shadowSplitDistance": 1400, "target": "zvonov_sun_spot"}
SUN_SPOT = {"classname": "info_null", "targetname": "zvonov_sun_spot", "origin": "0 -1240 190"}  # where the yards' light is measured
WORLD = {"numOmniShadowSlices": 96, "fsi": "zvonov_fog", "skyboxmodel": "zvonov_skybox", "ssi": "zvonov_day"}  # room for the torches' shadows + cold dusk fog

# --- Torches ------------------------------------------------------------------------------
TORCH, FLAME = "zvonov_torch", "zm_zvonov/torch"
UP = 76                   # how high above the floor a torch hangs
FIRE = (13.5, 15.5)       # out from the wall and up from there: the top of the torch, where the flame starts
GLOW = (24, 26)           # the same, for the light itself
WARM = "1 0.68 0.40"
LAMP = {"classname": "light", "PRIMARY_NOSHADOWMAP": 0, "PRIMARY_TYPE": "PRIMARY_OMNI", "_color": WARM, "animmode": "loop", "animscale": 1, "bulbRadius": 1, "def": "white_light",
        "dirSpan": "100 100 100", "falloffdistance": 24, "far_edge": .5, "fov_outer": 115, "stops": 11.3, "ENABLE_FALLOFF": 1, "client_server": "ClientSide", "def_tile": "1 1", "excludeDedicated": "Off",
        "name": "light", "penumbraRadius": 3, "radius": 500, "roundness": 1, "shadowUpdate": "Never", "shadowmapScale": 1, "superellipse": "0.75 1 0.75 1", "bake_intensity_scale": 1,
        **{f"lightingstate{n}": 1 for n in range(1, 5)}, "spawnflags": 66}
FLICKER = dict(stops=10.1, radius=220)  # the part that flickers comes with the flame


def _mood(name, x, y, z):
    """(color, stops, radius) per area so each doorway shifts the mood as players cross it."""
    lo = name.lower()
    if z < 10:  # Crypt basement: deep shadows, austere dim amber against spectral Pack-a-Punch
        if "crucible" in lo:
            return "0.42 0.58 1.00", 11.5, 500
        return "0.88 0.52 0.28", 10.7, 380
    if "beacon" in lo:
        return "1.00 0.38 0.12", 12.0, 600
    if "bell room" in lo:
        return "1.00 0.74 0.32", 11.8, 520
    if "forge" in lo or "furnace" in lo or "smithy" in lo or "power switch" in lo or (x < -750 and y < -500 and z < 180):
        return "1.00 0.42 0.14", 11.9, 540
    if "still" in lo or "herb" in lo:
        return "0.58 0.96 0.28", 11.4, 440
    if x < -800 and -520 <= y <= 650 and z < 180:  # West Herbary cool dusk lanterns
        return "0.90 0.68 0.42", 10.9, 410
    if y < -1800:  # Village: warm inviting tavern & hearth glow through cold mist
        return "1.00 0.58 0.26", 11.4, 480
    if -780 <= x <= 780 and y < -500 and z >= 50:  # South Gate Yard: moodier market lanterns
        return "0.96 0.56 0.26", 11.0, 420
    if y > 680 and z >= 50:  # North Abbey & Graveyard: haunted pale vigil glow
        return "0.84 0.68 0.48", 10.6, 380
    if "balcony" in lo or "covered walk" in lo:
        return "0.96 0.64 0.34", 11.0, 390
    if "gallery" in lo or "bedchamber" in lo:
        return "1.00 0.58 0.28", 11.2, 470
    if "hall" in lo or "nave" in lo or "apse" in lo or "crown" in lo:
        return "1.00 0.66 0.34", 11.3, 520
    return WARM, 11.3, 470


def _faces():
    """Every upright side of stone, or of a house against the wall, that a torch could hang on: (name, corner, next corner, bottom, top)."""
    out = []
    stone = [(w.name, w.poly, w.z1, w.z2) for w in L.WALLS if w.kind not in ("unseen", "deck")] + [(f.name, f.poly, f.z_bot, f.z) for f in L.FLOOR_SLABS if f.name.startswith("Wall Walk 17")] + [(b.name, L.pillar_poly(b), b.z1, b.z2) for b in L.STRUCTURES if "pillar" in b.kind]
    stone += [(b.name, L.building_geom(b)["poly"], b.base_z, b.base_z + b.h_wall) for b in L.INNER_BUILDINGS]
    for name, poly, z1, z2 in stone:
        ring = poly if L.poly_area(poly) > 0 else poly[::-1]
        out += [(name, a, b, z1, z2) for a, b in zip(ring, ring[1:] + ring[:1])]
    return out


FACES = _faces()


def hang(what, x, y, floor, up=UP):
    """A torch on the wall nearest to (x, y): (what, x, y, z, which way it faces). Give a spot a little in front of the wall."""
    z, best = floor + up, None
    for name, a, b, z1, z2 in FACES:
        long = hypot(b[0] - a[0], b[1] - a[1])
        if long < 16 or z1 > z - 14 or z2 < z + 14:
            continue
        u = (b[0] - a[0]) / long, (b[1] - a[1]) / long
        s, off = (x - a[0]) * u[0] + (y - a[1]) * u[1], (x - a[0]) * u[1] - (y - a[1]) * u[0]
        if 6 <= s <= long - 6 and -1 < off < 40 and (best is None or off < best[0]):
            best = off, a[0] + u[0] * s, a[1] + u[1] * s, degrees(atan2(-u[0], u[1])) % 360
    if best is None:
        raise ValueError(f"There's no wall for the torch '{what}' at ({x}, {y}), {z} high")
    return what, round(best[1], 2), round(best[2], 2), z, round(best[3], 2)


def _torches():
    out = []

    def add(what, *spots, floor=64, up=UP, both=True):
        """both: the same again on the other side of the castle, which is the mirror image."""
        for k, (x, y) in enumerate(spots):
            name = f"{what} {k}" if len(spots) > 1 else what
            out.append(hang(f"{name} E" if both else name, x, y, floor, up))
            if both:
                out.append(hang(f"{name} W", -x, y, floor, up))

    # Crypt
    add("crypt south", (200, -470), (560, -470), floor=-128)
    add("crypt side", (726, -200), (726, 300), floor=-128)
    add("crypt north", (640, 598), floor=-128)
    add("crypt tomb", (126, 598), floor=-128)
    add("crypt stair", (310, 330), (554, 330), floor=-128, both=False)
    add("crypt by the Bone Tunnel", (-336, 598), floor=-128, both=False)
    add("crypt pier", (250, -224), (326, -224), floor=-128, up=60)
    add("down to the crypt", (346, 262), floor=24, both=False)

    # Great Chapel Hall
    add("hall south", (566, -470), floor=64)
    add("hall south", (428, -470), floor=64, both=False)
    add("gatehouse", (248, -652))
    add("round tower", (853, -597))
    add("hall stair", (726, -250), floor=92)
    add("hall stair side", (518, -150))
    add("hall stair back", (640, 26))
    add("wing", (816, 42), (816, 358))
    add("apse", (214, 690))
    add("hall north", (434, 598), both=False)
    add("hall tapestry", (-550, 598), (-318, 598), both=False)
    add("crypt wall", (310, 224), (310, 420), both=False)
    add("nave column", (310, -192))
    add("nave column north", (-310, 224), both=False)

    # Gallery
    add("gallery south", (566, -470), (428, -470), floor=256)
    add("gallery side", (726, -130), floor=256)
    add("gallery north", (434, 598), floor=256)
    add("gallery stair", (518, 400), floor=256)
    add("up to the belfry", (726, 330), floor=300)
    add("gallery wing", (924, 72), (924, 328), floor=256)

    # The balcony, and the walk underneath it
    add("balcony south", (566, -522), (428, -522), floor=256)
    add("balcony side", (778, -50), (778, -306), floor=256)
    add("balcony wing", (962, 40), (962, 360), floor=256)
    add("balcony north", (434, 650), floor=256)
    add("south door", (105, -560))
    add("gatehouse front", (248, -703))
    add("under south", (566, -522))
    add("under round tower", (650, -630))
    add("under round tower out", (886, -630), both=False)
    add("under side", (778, -50))
    add("wing door", (962, 40), (962, 360))
    add("under north side", (778, 440))
    add("octagon", (650, 758), (886, 758))
    add("under north", (540, 650))
    add("north door", (190, 880))
    add("power switch", (-952, -586), floor=32, both=False)

    # The gates between the yards, both sides of each
    for d in L.DOORS:
        if d.n in (9, 10, 14):
            for side, x in (("W", d.x1 - 10), ("E", d.x2 + 10)):
                low = 32 if d.n == 10 and side == "W" else 64
                beside = 100 if d.n == 14 and side == "E" else 40  # a house stands close to that side
                for k, y in enumerate((d.y1 - beside, d.y2 + beside)):
                    if d.n != 14 or (side == "E") != bool(k):  # a covered walk starts beside it
                        add(f"door {d.n} {side}{k}", (x, y), floor=low, both=False)
        elif d.n in (11, 15):
            for side, y in (("S", d.y1 - 10), ("N", d.y2 + 10)):
                low = 32 if d.n == 11 and side == "S" else 64
                for k, x in enumerate((d.x1 - 40, d.x2 + 40)):
                    add(f"door {d.n} {side}{k}", (x, y), floor=low, both=False)
    for what, spots in (("north", ((-150, 1766), (150, 1766))), ("east", ((1990, -88), (1990, 216))), ("west", ((-1990, -88), (-1990, 216)))):
        add(f"wall walk {what}", *spots, up=112, both=False)
    for what, x, y, floor, up in V.TORCHES:
        add(what, (x, y), floor=floor, up=up, both=False)
    return out


TORCHES = _torches()


def out_from(torch, away, up):
    """A spot that far out from a torch's wall, and that far above it."""
    _, x, y, z, yaw = torch
    return round(x + cos(radians(yaw)) * away, 2), round(y + sin(radians(yaw)) * away, 2), round(z + up, 2)


# --- Probes -------------------------------------------------------------------------------
# A room is filled with boxes. Each one keeps to its own kind of place, so daylight doesn't get in and torchlight doesn't get out
PROBE = {"classname": "reflection_probe", "ao_power": 1, "ao_range": 8, "exploderFade": 1, "grid_density": 0, "resolution": "4x", "adaptive_quality_boost": "Off", "ao_strength": 1,
         "ao_strength_double_sided": .5, "box": 1, "client_server": "ClientSide", "debugColor": "1 1 1", "high_detail": 1, "in_play_space": 1, "inpaint_occluded_rays": 1, "name": "probe", "placement_offset": 72}
SQUARE = 16  # how finely the rooms are measured


def _cells(polys, margin=0.0, square=SQUARE):
    """The squares whose middle is in any of these shapes, at least margin from its edges."""
    out = set()
    for p in polys:
        p = p if L.poly_area(p) > 0 else p[::-1]
        xs, ys = [v[0] for v in p], [v[1] for v in p]
        grow = max(0, -margin)
        for i in range(int((min(xs) - grow) // square), int((max(xs) + grow) // square) + 1):
            for j in range(int((min(ys) - grow) // square), int((max(ys) + grow) // square) + 1):
                if (i, j) not in out and C.inside((i + .5) * square, (j + .5) * square, p, margin):
                    out.add((i, j))
    return out


def _places():
    """Each kind of place as (name, its squares, squares to stay out of, low, high, floor, widest box, settings, size of a square)."""
    indoors = dict(brightnessAdjust=1.5)
    castle = _cells(C.INHABITED, 20)
    outside = _cells(C.GROWN, -32) - _cells(C.INHABITED, -6)
    walk = _cells(C.GROWN, 8) - _cells(C.SOLID, -6)
    wells = [L.rect_poly(s.x1, s.y1, s.x2, s.y2) for s in L.STAIRS if s.name.startswith("Chapel Crypt")]
    core = _cells([L.rect_poly(L.KEEP_IX1, L.KEEP_IY1, L.KEEP_IX2, L.KEEP_IY2)])
    near_wells = _cells(wells, -16)
    yards = {y[1] for y in L.YARDS} | {"wall_zone"}  # the wall walk is in the same daylight
    ground = _cells([f.poly for f in L.FLOOR_SLABS if f.zone in yards], 0, 32)
    beyond = _cells(C.GROWN, 64) - castle - walk
    tower = _cells([B.octagon(B.OUT)])
    lit = [(f"{name} {k}" if name in V.LIT else name, *part) for name, *room in V.ROOMS for k, part in enumerate(V.LIT.get(name, [room]))]
    rooms = [(name, _cells([room]), set(), low - 6, high + 4, low, 900, {} if name.startswith("bell room") else indoors, 16) for name, room, low, high in lit]
    under_roofs = _cells([room if name[:-2] in V.LIT else C.offset(room, 16) for name, room, low, high in lit if high > 64 and low < 300], 0, 32)
    return [
        ("crypt", core - near_wells, near_wells, -140, 54, -128, 800, dict(brightnessAdjust=0.90), 16),
        ("crypt stairs", _cells(wells), set(), -140, 244, 64, 800, dict(brightnessAdjust=1.05), 16),
        ("hall", castle - near_wells, outside | near_wells, 54, 248, 64, 760, dict(brightnessAdjust=1.35), 16),
        ("gallery", castle, outside, 248, 440, 256, 760, dict(brightnessAdjust=1.25), 16),
        ("under the balcony", walk, castle | beyond, 20, 248, 64, 560, dict(brightnessAdjust=1.05), 16),
        ("balcony", walk, castle, 248, 450, 256, 640, dict(brightnessAdjust=0.95), 16),
        ("belfry", castle - tower, tower, 440, 800, 448, 1000, dict(brightnessAdjust=0.95), 16),
        ("yard", ground - _cells(C.GROWN, -8, 32) - under_roofs, _cells(C.GROWN, 24, 32) | under_roofs, -24, 460, 64, 1100, dict(brightnessAdjust=0.95, grid_dimensions="32 32 16"), 32),
        *rooms,
    ]


def _blocked(z, square):
    """The squares where something stands in the way at that height."""
    return _cells([w.poly for w in L.WALLS if w.z1 < z < w.z2] + [poly for st in L.WINDERS for poly, top in st.treads() if st.z_bot < z < top + 24] + [L.rect_poly(b.x1, b.y1, b.x2, b.y2) for b in L.STRUCTURES if b.z1 < z < b.z2] +
                  [L.building_geom(b)["poly"] for b in L.INNER_BUILDINGS if b.base_z < z < b.base_z + b.h_wall + b.roof_h], -2, square)


def _split(cells, others, widest, square, spare=.14, small=240):
    """Cut a room into boxes that hold as little as possible of anything else."""
    a0, b0 = (min(c[k] for c in cells) for k in (0, 1))
    na, nb = (max(c[k] for c in cells) - o + 1 for k, o in ((0, a0), (1, b0)))
    total = [[0] * (nb + 1) for _ in range(na + 1)]  # adds up everything to one side, so any box can be counted at once
    for i in range(na):
        row = 0
        for j in range(nb):
            row += (i + a0, j + b0) in others
            total[i + 1][j + 1] = total[i][j + 1] + row
    strange = lambda i1, i2, j1, j2: total[i2 - a0 + 1][j2 - b0 + 1] - total[i1 - a0][j2 - b0 + 1] - total[i2 - a0 + 1][j1 - b0] + total[i1 - a0][j1 - b0]

    def edges(lines):
        """For every cut: the box around what's before it, and how much that is."""
        out, lo, hi, n = [], 10 ** 6, -10 ** 6, 0
        for at, (a, b, count) in lines:
            lo, hi, n = min(lo, a), max(hi, b), n + count
            out.append((at, lo, hi, n))
        return out
    todo, done = [cells], []
    while todo:
        part = todo.pop()
        i1, i2, j1, j2 = min(c[0] for c in part), max(c[0] for c in part), min(c[1] for c in part), max(c[1] for c in part)
        size = (i2 - i1 + 1) * square, (j2 - j1 + 1) * square
        wrong = strange(i1, i2, j1, j2)
        if max(size) <= widest and (wrong <= spare * len(part) or max(size) <= small):
            done.append((part, (i1, i2, j1, j2)))
            continue
        best = None
        for axis in (0, 1):
            lines = {}
            for c in part:
                v = c[1 - axis]
                a, b, n = lines.get(c[axis], (v, v, 0))
                lines[c[axis]] = min(a, v), max(b, v), n + 1
            order = sorted(lines.items())
            before, after = edges(order), edges(order[::-1])[::-1]
            for (at1, lo1, hi1, n1), (at2, lo2, hi2, n2) in zip(before, after[1:]):
                one, two = (order[0][0], at1, lo1, hi1), (at2, order[-1][0], lo2, hi2)
                boxes = [q if axis == 0 else (q[2], q[3], q[0], q[1]) for q in (one, two)]
                bad = sum(strange(*q) for q in boxes)
                space = sum((q[1] - q[0] + 1) * (q[3] - q[2] + 1) for q in boxes)
                score = bad * 3 + space - len(part) + len(part) * (.14 * abs(n1 - n2) / len(part) + .10 * (max(size) / size[axis] - 1))
                if best is None or score < best[0]:
                    best = score, axis, at2
        _, axis, cut = best
        todo += [[c for c in part if c[axis] < cut], [c for c in part if c[axis] >= cut]]
    return done


def _clear(cells):
    """How many squares it is from each one to the nearest edge of the room."""
    far, edge, n = {}, {c for c in cells if any((c[0] + a, c[1] + b) not in cells for a in (-1, 0, 1) for b in (-1, 0, 1))}, 1
    while edge:
        far.update((c, n) for c in edge)
        edge = {(c[0] + a, c[1] + b) for c in edge for a in (-1, 0, 1) for b in (-1, 0, 1)} & cells - far.keys()
        n += 1
    return far


def _probes():
    out = []
    exact = {f"{name} {k}": room for name, parts in V.LIT.items() for k, (room, low, _) in enumerate(parts) if low > 0}  # these have to stay inside their round wall
    for name, squares, keep_out, low, high, floor, widest, more, square in _places():
        eye_up = 84 if high - low > 200 else 72
        stone = _blocked(floor + eye_up, square)
        mine = squares - stone
        others = keep_out - squares - stone  # light inside a wall can't be seen
        far = _clear(mine)
        for k, (part, (i1, i2, j1, j2)) in enumerate(_split(sorted(mine), others, widest, square)):
            middle = (i1 + i2) / 2, (j1 + j2) / 2
            taken = {(x, y) for _, (x, y, z), *_ in out if abs(z - floor - eye_up) < 16}  # Light stops if two probes sit in the same spot
            free = [c for c in part if ((c[0] + .5) * square, (c[1] + .5) * square) not in taken]
            i, j = max(free, key=lambda c: (min(far[c], 5) - .25 * hypot(c[0] - middle[0], c[1] - middle[1]), c))
            eye = (i + .5) * square, (j + .5) * square
            ground = L.floor_at(*eye, floor) if name in ("yard", "under the balcony") else None  # the Forge lies lower
            z = (floor if ground is None else ground) + eye_up
            box = [i1 * square, (i2 + 1) * square, j1 * square, (j2 + 1) * square]
            fade = []
            for n, (edge, step) in enumerate(((i1, -1), (i2, 1), (j1, -1), (j2, 1))):  # soft where the room goes on, sharp at a wall
                line = [(edge + step, b) for b in range(j1, j2 + 1)] if n < 2 else [(a, edge + step) for a in range(i1, i2 + 1)]
                goes_on = sum(c in mine for c in line) > .3 * len(line)
                box[n] += step * (40 if goes_on else 12)
                fade.append(64 if goes_on else 4)
            if name in exact:
                (x1, y1), _, (x2, y2), _ = exact[name]
                box, fade = [x1, x2, y1, y2], [4] * 4
            out.append((f"{name} {k}", (*eye, z), (box[0], box[2], low), (box[1], box[3], high), fade, more))
    return out


_found = []


def probes():
    if not _found:
        _found.extend(_probes())
    return _found


# --- On the map ---------------------------------------------------------------------------

STATUE_LAMP = (0, -1010, 200)  # cold light on the King's face, from in front and a little below


def things():
    """The torches, their flames and light, area mood accents, ambient weather FX, and probes, ready for the map."""
    say = lambda v: " ".join(f"{c:g}" for c in v)
    out = []
    for t in TORCHES:
        name, x, y, z, yaw = t
        col, stops, radius = _mood(name, x, y, z)
        out.append(M.model(f"torch {name}", TORCH, (x, y, z), yaw))
        out.append(M.entity(f"torch fire {name}", {"classname": "fx", "angles": f"0 {yaw:g} 0", "delay": -(1000 + len(out) * 137), "fxdef": FLAME, "origin": say(out_from(t, *FIRE)),
                                                   **{f"fxstate{n}": 1 for n in range(1, 5)}, "primaryLightFraction": 1, "timescale": 1}))
        out.append(M.entity(f"torch light {name}", {**LAMP, "_color": col, "stops": stops, "radius": radius, "origin": say(out_from(t, *GLOW))}))
    for name, x, y, z in V.LAMPS:  # a wheel of candles or lantern
        col, stops, radius = _mood(name, x, y, z)
        out.append(M.entity(f"candle light {name}", {**LAMP, "_color": col, "origin": say((x, y, z)), "stops": round(stops - 0.3, 2), "radius": min(radius, 430)}))
    for name, x, y, z, yaw in V.FIRES:
        col, stops, radius = _mood(name, x, y, z)
        for k, side in enumerate((-8, 8)):
            at = x + cos(radians(yaw + 90)) * side, y + sin(radians(yaw + 90)) * side, z
            out.append(M.entity(f"fire {name} {k}", {"classname": "fx", "angles": f"0 {yaw:g} 0", "delay": -(1000 + len(out) * 137), "fxdef": FLAME, "origin": say(at),
                                                     **{f"fxstate{n}": 1 for n in range(1, 5)}, "primaryLightFraction": 1, "timescale": 1}))
        out.append(M.entity(f"fire light {name}", {**LAMP, "_color": col, "stops": round(stops + 0.1, 2), "origin": say((x + cos(radians(yaw)) * 20, y + sin(radians(yaw)) * 20, z + 16)), "radius": radius}))
    # Focal landmark & mood accent lights (opening read, Crypt spectral PaP, Bell Tower, Herbary still, moonlit Graveyard & Statue)
    accents = (
        ("accent pap spectral", -142, -390, -40, "0.42 0.58 1.00", 11.5, 500),
        ("accent hall altar", 0, 480, 180, "1.00 0.72 0.36", 11.6, 540),
        ("accent bell tower", 0, 64, 700, "1.00 0.76 0.34", 11.8, 520),
        ("accent herbary still", -1500, -150, 118, "0.58 0.96 0.28", 11.4, 440),
        ("accent graveyard moon", -1050, 960, 160, "0.54 0.72 0.98", 10.8, 440),
        ("accent charnel moon", -640, 1460, 190, "0.54 0.72 0.98", 10.8, 440),
        ("accent statue dusk", *STATUE_LAMP, "0.58 0.74 0.98", 11.2, 380),
    )
    for name, x, y, z, col, stops, radius in accents:
        out.append(M.entity(name, {**LAMP, "PRIMARY_NOSHADOWMAP": 1, "_color": col, "stops": stops, "radius": radius, "origin": say((x, y, z))}))
    for name, fxdef, x, y, z, yaw, pitch in ATM.AMBIENT_FX:
        out.append(M.entity(f"fx {name}", {"classname": "fx", "angles": f"{pitch:g} {yaw:g} 0", "delay": -(1000 + len(out) * 193), "fxdef": fxdef, "origin": say((x, y, z)),
                                          **{f"fxstate{n}": 1 for n in range(1, 5)}, "primaryLightFraction": 1, "timescale": 1}))
    for name, eye, low, high, fade, more in probes():
        out.append(M.entity(f"probe {name}", {**PROBE, **more, "origin": say(eye), "size_min": say(e - c for e, c in zip(eye, low)), "size_max": say(c - e for e, c in zip(eye, high)),
                                              "blend_mins": say((fade[0], fade[2], 4)), "blend_maxs": say((fade[1], fade[3], 4))}))
    fog_common = {"classname": "volume_worldfog", "AUTO_PRIORITY": 1, "BANK_1": 1, "BANK_2": 1, "BANK_3": 1,
                  "DISABLE_FOG": 0, "ENABLE_SUN_FOG": 1, "LIGHTSTATE_1": 1, "LIGHTSTATE_2": 0, "LIGHTSTATE_3": 0, "LIGHTSTATE_4": 0, "spawnflags": 6663}
    for name, fsi, fogtime, box in (
        ("fog_dusk_world", "zvonov_fog", 1.5, (V.WORLD[0] + 128, V.WORLD[1] + 128, -200, V.WORLD[2] - 128, V.WORLD[3] - 128, 1440)),
        ("fog_crypt", "zvonov_fog_crypt", 1.8, (-820, -580, -160, 820, 720, 32)),
    ):
        out.append(M.entity(name, {**fog_common, "name": name, "fsi": fsi, **{f"fsi_{n}": fsi for n in range(1, 5)}, "fogtime": fogtime},
                            [M.block(name, box, "fog")]))
    return out


def check(blocks, busy):
    """What's wrong with the torches. blocks has everything on the map, as (box around it, sides, can you see it, what it is).
    busy has every machine, chest and wall gun, as (name, x, y, floor)."""
    problems = []
    for t in TORCHES:
        name, x, y, z, yaw = t
        ahead, across = (cos(radians(yaw)), sin(radians(yaw))), (-sin(radians(yaw)), cos(radians(yaw)))
        at = lambda d, w, up: (x + ahead[0] * d + across[0] * w, y + ahead[1] * d + across[1] * w, z + up)
        near = [(planes, seen, what, (x1, y1, z1, x2, y2, z2)) for (x1, y1, z1, x2, y2, z2), planes, seen, what in blocks if x1 - 40 < x < x2 + 40 and y1 - 40 < y < y2 + 40 and z1 - 50 < z < z2 + 50]
        holds = lambda p, k=2: [(b[1], b[k]) for b in near for planes in b[:1] if all(M.dot(n, p) < far for n, far in planes)]
        where = f"Torch '{name}' at ({x:g}, {y:g}, {z:g})"
        if not all(any(seen and what == "worldspawn" for seen, what in holds(at(-1.5, w, up))) for w in (-3, 3) for up in (-10, 0, 8)):
            problems.append(f"{where} has no stone behind it")
        stuck = {box for d, up in ((1, -11), (1, 9), (4, -16), (9, 0), (13, 14), (13, 30), (20, 24)) for w in (-3, 3) for seen, box in holds(at(d, w, up), 3) if seen}
        if stuck:
            problems.append(f"{where} is stuck in the block at {', '.join(str(tuple(round(v) for v in box)) for box in stuck)}")
        for what, bx, by, floor in busy:
            if hypot(bx - x, by - y) < 52 and -20 < z - floor < 170:
                problems.append(f"{where} hangs over {what}")
    spots = [(t[0], *out_from(t, *GLOW)) for t in TORCHES]  # so both sides of one wall are fine
    for n, a in enumerate(spots):
        for b in spots[n + 1:]:
            if sum((p - q) ** 2 for p, q in zip(a[1:], b[1:])) < 60 ** 2:
                problems.append(f"Torches '{a[0]}' and '{b[0]}' hang too close together")
    for n, a in enumerate(probes()):
        for b in probes()[n + 1:]:
            if sum((p - q) ** 2 for p, q in zip(a[1], b[1])) < 8 ** 2:
                problems.append(f"Light probes '{a[0]}' and '{b[0]}' are in the same spot, and Light stops at that")
    return problems


def main():
    for t in TORCHES:
        print("{:28} {:8.1f} {:8.1f} {:6.0f}  facing {:5.1f}".format(*t))
    print(len(TORCHES), "torches")
    for name, eye, low, high, fade, _ in probes():
        print(f"{name:22} eye {eye[0]:6.0f} {eye[1]:6.0f} {eye[2]:5.0f}   x {low[0]:6.0f}..{high[0]:5.0f}  y {low[1]:6.0f}..{high[1]:5.0f}  z {low[2]:5.0f}..{high[2]:4.0f}  fade {fade}")
    print(len(probes()), "probes")


if __name__ == "__main__":
    main()
