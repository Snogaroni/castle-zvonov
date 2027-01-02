"""The curved cobblestone paths through the dirt yards and the village.

Each path is a few points with a smooth curve drawn through them. tools/greybox.py lays them over the dirt as soft-edged sheets,
tools/scene.py paints the same ones in the browser castle, and tools/layout.py draws them on the map and checks they stay on the ground.
"""
import random
from math import cos, hypot, pi, sin
from typing import NamedTuple


class Path(NamedTuple):
    name: str
    z: int          # the ground it lies on
    wide: int
    points: tuple
    loop: bool = False


_well = tuple((round(132 * cos(k * pi / 5), 1), round(-2576 + 132 * sin(k * pi / 5), 1)) for k in range(10))
_statue = tuple((round(138 * cos(k * pi / 5), 1), round(-1120 + 138 * sin(k * pi / 5), 1)) for k in range(10))

PATHS = [
    # South Gate Yard: from the Main Gate's steps to the castle's front door, and off to both side yards. Every path that goes in
    # under the balcony uses one of its widest arches
    Path("gate to statue", 64, 160, ((0, -1380), (0, -1330), (0, -1262))),
    Path("around the statue", 64, 128, _statue, True),
    Path("statue to castle", 64, 160, ((0, -978), (14, -920), (0, -838), (0, -660), (0, -500))),
    Path("to the east gate", 64, 124, ((104, -1036), (240, -1000), (420, -1030), (640, -1024), (800, -1024), (930, -1020), (1090, -930), (1220, -740), (1240, -500), (1262, -240), (1246, 0), (1180, 170))),
    Path("to the forge gate", 64, 124, ((-104, -1036), (-240, -1004), (-430, -1040), (-640, -1024), (-834, -1024))),
    # East Stables Yard
    Path("east door to wall stair", 64, 132, ((960, 200), (1060, 200), (1150, 200), (1246, 184), (1340, 120), (1450, 66), (1610, 64), (1752, 64))),
    Path("brewhouse", 64, 96, ((1226, -610), (1310, -560), (1400, -560), (1490, -632))),
    Path("north gate to stables", 64, 124, ((1180, 205), (1260, 330), (1236, 520), (1216, 740), (1190, 930), (1080, 1070), (900, 1120), (700, 1120), (480, 1160), (230, 1142), (10, 1150))),
    # Forge
    Path("forge", 32, 124, ((-862, -1024), (-930, -964), (-1021, -846), (-1121, -738), (-1236, -674), (-1280, -604))),
    Path("forge corner stair", 32, 100, ((-950, -930), (-918, -1020), (-896, -1100), (-896, -1180))),
    Path("power switch", 32, 80, ((-1056, -806), (-1014, -776), (-999, -720), (-1006, -610))),
    # West Herbary Yard
    Path("west yard", 64, 124, ((-1280, -578), (-1280, -450), (-1244, -240), (-1266, -20), (-1180, 170))),
    Path("west door to wall stair", 64, 132, ((-960, 200), (-1060, 200), (-1150, 200), (-1246, 184), (-1340, 120), (-1450, 66), (-1610, 64), (-1752, 64))),
    Path("herbalist", 64, 96, ((-1236, 230), (-1340, 290), (-1450, 320), (-1560, 334), (-1676, 383))),
    # North Abbey Yard: round the graves, between the covered walk's posts, and past the tower
    Path("graveyard", 64, 112, ((-1180, 205), (-1262, 330), (-1280, 480), (-1280, 760), (-1274, 960), (-1232, 1150), (-1110, 1262), (-970, 1262), (-850, 1228), (-686, 1204), (-560, 1146), (-430, 1122), (-250, 1130), (0, 1180))),
    Path("crypt tower", 64, 100, ((-1020, 1268), (-936, 1336), (-850, 1386), (-766, 1446), (-690, 1485), (-630, 1485))),
    Path("castle to north stair", 64, 160, ((0, 884), (0, 1068), (22, 1200), (-22, 1340), (0, 1450), (0, 1524))),
    Path("tower stair", 64, 96, ((10, 1260), (-50, 1374), (-120, 1432), (-196, 1424), (-236, 1368))),
    # The village
    Path("bridge to well", 0, 168, ((0, -2120), (0, -2200), (-30, -2320), (0, -2450))),
    Path("around the well", 0, 124, _well, True),
    Path("tavern", 0, 108, ((-110, -2590), (-250, -2640), (-370, -2610), (-500, -2570), (-588, -2547))),
    Path("weaver", 0, 108, ((110, -2560), (250, -2510), (400, -2550), (530, -2570), (617, -2537))),
    Path("far gate", 0, 140, ((0, -2690), (24, -2810), (-20, -2960), (10, -3100), (0, -3232))),
    Path("timber stair", 0, 108, ((-16, -2330), (110, -2350), (236, -2310), (288, -2204))),
    # Lanes out to the houses on the edge of it
    Path("potter's lane", 0, 100, ((-60, -2780), (-220, -2840), (-420, -2870), (-600, -2850), (-770, -2850), (-940, -2880), (-1240, -2740), (-1420, -2560), (-1500, -2420))),
    Path("barn yard", 0, 100, ((-480, -2868), (-540, -2886), (-588, -2924), (-612, -2962))),
    Path("west lane", 0, 100, ((-30, -2256), (-240, -2260), (-470, -2266), (-760, -2290), (-1000, -2230), (-1160, -2090), (-1300, -1960), (-1480, -1870), (-1660, -1800), (-1740, -1744))),
    Path("chandler's lane", 0, 100, ((50, -2840), (240, -2880), (460, -2850), (700, -2850), (960, -2830), (1130, -2790), (1260, -2700))),
    Path("east lane", 0, 100, ((330, -2250), (520, -2240), (760, -2230), (980, -2170), (1180, -2080), (1330, -1950), (1490, -1840), (1660, -1740), (1790, -1630), (1840, -1584))),
    Path("shepherd's lane", 0, 96, ((1160, -2090), (1240, -2200), (1285, -2330), (1330, -2425), (1396, -2458))),
]


def centre(path, every=24):
    """The middle of a path: (x, y, which way it runs as a unit vector, how wide), a spot about every so many inches."""
    pts = list(path.points)
    n = len(pts)
    ends = (pts[-1], pts[0], pts[1]) if path.loop else None
    get = (lambda k: pts[k % n]) if ends else (lambda k: pts[k] if 0 <= k < n else tuple(2 * a - b for a, b in zip(pts[0], pts[1])) if k < 0 else tuple(2 * a - b for a, b in zip(pts[-1], pts[-2])))
    dense = []
    for k in range(n if path.loop else n - 1):  # a Catmull-Rom curve, which goes through every point without corners
        p = [get(k + d) for d in (-1, 0, 1, 2)]
        t = [0]
        for a, b in zip(p, p[1:]):
            t.append(t[-1] + max(hypot(b[0] - a[0], b[1] - a[1]), 1e-6) ** .5)
        mix = lambda a, b, ta, tb, s: tuple(u + (v - u) * (s - ta) / (tb - ta) for u, v in zip(a, b))
        for i in range(40):
            s = t[1] + (t[2] - t[1]) * i / 40
            a = [mix(p[j], p[j + 1], t[j], t[j + 1], s) for j in range(3)]
            b = [mix(a[j], a[j + 1], t[j], t[j + 2], s) for j in range(2)]
            dense.append(mix(b[0], b[1], t[1], t[2], s))
    dense.append(pts[0] if path.loop else pts[-1])
    far = [0]
    for a, b in zip(dense, dense[1:]):
        far.append(far[-1] + hypot(b[0] - a[0], b[1] - a[1]))
    steps = max(2, round(far[-1] / every))
    spots, j = [], 0
    for k in range(steps + 1):
        want = far[-1] * k / steps
        while j < len(far) - 2 and far[j + 1] < want:
            j += 1
        s = (want - far[j]) / max(far[j + 1] - far[j], 1e-9)
        spots.append(tuple(a + (b - a) * s for a, b in zip(dense[j], dense[j + 1])))
    rng = random.Random(path.name)
    wave = [(rng.uniform(.012, .03), rng.uniform(0, 6)) for _ in range(2)]
    out = []
    for k, (x, y) in enumerate(spots):
        a, b = (spots[(k - 1) % steps], spots[(k + 1) % steps]) if path.loop else (spots[max(k - 1, 0)], spots[min(k + 1, steps)])
        long = hypot(b[0] - a[0], b[1] - a[1])
        s = far[-1] * k / steps
        wide = path.wide * (1 + (0 if path.loop else .045 * sum(sin(s * f + o) for f, o in wave)))  # no path is the same width all along
        out.append((x, y, ((b[0] - a[0]) / long, (b[1] - a[1]) / long), wide))
    return out


# Across a path: how far out from its middle (1 is its edge), and how solid the cobbles are there. Dirt creeps in from both sides
ACROSS = ((-1.14, 0), (-.88, 150), (-.62, 255), (0, 255), (.62, 255), (.88, 150), (1.14, 0))


FINE = ((-1.14, 0), (-1.0, 76), (-.88, 150), (-.75, 205), (-.62, 255), (-.42, 255), (-.21, 255), (0, 255), (.21, 255), (.42, 255), (.62, 255), (.75, 205), (.88, 150), (1.0, 76), (1.14, 0))  # over rolling ground


def sheets(path, every=40, most=10, fine=False):
    """A path as rows of points (x, y, z, how solid), split into lengths of at most so many rows."""
    spots = centre(path, every)
    rows = []
    for x, y, (dx, dy), wide in spots:
        rows.append([(round(x - dy * wide / 2 * a, 2), round(y + dx * wide / 2 * a, 2), path.z + .3, solid) for a, solid in (FINE if fine else ACROSS)])
    return [rows[k:k + most] for k in range(0, len(rows) - 1, most - 1)]


def folds(path):
    """Where a path turns so sharply that its inside edge would fold over itself."""
    spots = centre(path, 24)
    out = []
    for (x1, y1, a, w), (x2, y2, b, _) in zip(spots, spots[1:]):
        turn = a[0] * b[1] - a[1] * b[0]
        if abs(turn) > 1e-6 and hypot(x2 - x1, y2 - y1) / abs(turn) < w * .58:
            out.append((round(x1), round(y1)))
    return out
