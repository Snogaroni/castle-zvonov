"""Our own art: the wall torch and its flame, the King's statue, his portraits, and our sun and sky settings.

  py tools/art.py <Mod Tools folder> [folder to write in]

sync.ps1 to-game runs this. It writes new files of ours next to Treyarch's, and never touches theirs:
  source_data/zm_zvonov.gdt            the list of everything below, which is how the Mod Tools find it
  model_export/zm_zvonov/              the torch, modelled here from scratch, and the King's statue, from tools/statue
  texture_assets/zm_zvonov/            the paintings of the Mad King, every sign, and the statue's colours and shape, from tools/pictures
  share/raw/fx/zm_zvonov/torch.efx     its flame: Treyarch's barrel fire made torch-sized, with embers and a light that flickers
The flame and the settings are made from the Mod Tools' own files on this PC, so nothing of Treyarch's is in this project.
"""
import base64
import json
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib
from concurrent.futures import ProcessPoolExecutor
from math import cos, hypot, pi, sin
from pathlib import Path

import light
import village as V

NAME = "zm_zvonov"

# What the torch is made of: (the Mod Tools material it starts from, what's different about ours). None: used as it is
PAINTS = {
    "zvonov_torch_iron": ("t7_metal_worn_painted_graphite_dirty", dict(colorTint="0.62 0.60 0.58 1", usage="<not in editor>")),
    "zvonov_torch_wood": ("t7_wood_worn_dark_oak", dict(colorTint="0.60 0.54 0.48 1", usage="<not in editor>")),
    "zvonov_torch_cloth": ("t7_cloth_canvas_dirty_01", dict(colorTint="0.46 0.34 0.24 1", usage="<not in editor>")),
    "zvonov_torch_char": ("t7_cloth_canvas_dirty_01", dict(colorTint="0.17 0.14 0.12 1", usage="<not in editor>")),
}
IRON, WOOD, CLOTH, CHAR = PAINTS
# Cloth and metal for the furniture, used by tools/greybox.py. The Mod Tools' real brass and silver only show what they mirror,
# so by candlelight they'd be nearly black: ours are worn paint in those colours
CLOTHS = {
    "zvonov_cloth_red": ("t7_cloth_canvas_dirty_01", dict(colorTint="0.46 0.09 0.07 1")),
    "zvonov_cloth_green": ("t7_cloth_canvas_dirty_01", dict(colorTint="0.16 0.27 0.15 1")),
    "zvonov_cloth_herb": ("t7_cloth_canvas_dirty_01", dict(colorTint="0.30 0.38 0.16 1")),
    "zvonov_cloth_gold": ("t7_cloth_canvas_dirty_01", dict(colorTint="0.66 0.43 0.13 1")),
    "zvonov_soot": ("t7_cloth_canvas_dirty_01", dict(colorTint="0.03 0.028 0.026 1")),  # also the dark inside an open grave
    "zvonov_brass": ("t7_metal_paint_worn_white", dict(colorTint="0.60 0.41 0.15 1", specColorTint="0.80 0.62 0.34 1")),
    "zvonov_silver": ("t7_metal_paint_worn_white", dict(colorTint="0.56 0.57 0.58 1")),
    "zvonov_copper": ("t7_metal_paint_worn_white", dict(colorTint="0.52 0.22 0.10 1", specColorTint="0.80 0.46 0.30 1")),
    "zvonov_tonic": ("t7_cloth_canvas_dirty_01", dict(colorTint="0.24 0.55 0.10 1")),
}
# Wet dusk ground materials: cobbles, dirt, and outdoor flagstones pick up a cold damp sheen
GROUND = {
    "zvonov_cobble_path": ("t7_rock_cobblestone_round", dict(
        materialType="lit_decal_reveal_plus", materialCategory="Decal", layerSortDecal="Gravel",
        alphaRevealMap="i_t7_rock_cobblestone_round_r", alphaRevealRamp="0.5", alphaRevealSoftEdge="0.2", filterReveal="aniso2x (mip linear)",
        glossSurfaceType="<custom>", glossRangeMin=2, glossRangeMax=11, specColorTint="0.78 0.85 0.95 1")),
    "zvonov_wet_dirt": ("t7_dirt_grassy_forest_ground", dict(
        colorTint="0.76 0.78 0.80 1", glossSurfaceType="<custom>", glossRangeMin=1, glossRangeMax=7, specColorTint="0.72 0.78 0.88 1")),
    "zvonov_wet_flagstone": ("t7_stone_flagstone_floor_02", dict(
        colorTint="0.84 0.87 0.92 1", glossSurfaceType="<custom>", glossRangeMin=2, glossRangeMax=11, specColorTint="0.78 0.85 0.95 1")),
}
# The paintings in tools/pictures, painted for this map: ours in every way, using Treyarch's matte woven canvas settings
PAINTINGS = {f"zvonov_{name}": name.replace("_", "-") for name in V.PAINTINGS}
PAINTED = "t7_cloth_canvas_dirty_01"
PAINTED_IMG = "i_mtl_p7_picture_frame_art_modern_01_c"
# Every sign in the castle, in one picture made by tools/props: paint you can see the wood or stone through, and cloth, paper, and brass with cut-out edges
SIGNS = {
    "zvonov_signs": ("t7_decal_signage_54i_graffiti_01", dict(glossRangeMin=1, glossRangeMax=3, surfaceType="wood")),
    "zvonov_signs_cut": ("t7_decal_signage_letters_upper_stencil", dict(glossRangeMin=1, glossRangeMax=3, surfaceType="cloth")),
}
# The painted things that are laid on or hung up as bendy sheets, one picture each: the altar, the rug, the ivy, the stains, and the washing
LAID = {f"zvonov_{name}": (name.replace("_", "-"), kind) for name, kind in V.LAID.items()}
LAID_LOOK = {  # what each kind is made from. "see" is for wet stains that soak into what's under them
    "cut": ("t7_decal_signage_letters_upper_stencil", dict(glossRangeMin=1, glossRangeMax=3, surfaceType="cloth")),
    "see": ("t7_decal_signage_54i_graffiti_01", dict(glossRangeMin=6, glossRangeMax=10, surfaceType="rock")),
}
PICTURES = Path(__file__).parent / "pictures"
CUT_IMG = "i_t7_decal_signage_letters_upper_c"
# The King's statue: what each part of it shines like. Stone with faded paint, worn gold, and a rusty blade all share one picture
STATUE = "zvonov_king_statue"
STATUE_LOOK = {
    "stone": ("zvonov_statue_stone", dict(glossRangeMin=3, glossRangeMax=3)),
    "gilt": ("zvonov_statue_gilt", dict(glossRangeMin=8, glossRangeMax=8, specColorTint="0.80 0.62 0.34 1")),
    "iron": ("zvonov_statue_iron", dict(glossRangeMin=8, glossRangeMax=8)),
}
STATUE_STONE, SHAPE_IMG = "t7_brick_stone_wall_deco_01", "i_t7_cloth_canvas_dirty_01_n"
STATUE_PICTURES = {"c": "king-statue", "n": "king-statue-shape"}
# Sculpted props from tools/props across four 4K atlases: matte wood/cloth/leaf/bone/pastry, antique brass, and forged iron
PROP_ATLASES = [
    ("props", {"c": "props", "n": "props-shape"}, {
        "matte": ("zvonov_prop_matte", dict(glossRangeMin=1, glossRangeMax=3)),
        "brass": ("zvonov_prop_brass", dict(glossRangeMin=7, glossRangeMax=9, specColorTint="0.80 0.62 0.34 1")),
        "iron": ("zvonov_prop_iron", dict(glossRangeMin=6, glossRangeMax=8)),
    }),
    ("props2", {"c": "props2", "n": "props2-shape"}, {
        "matte": ("zvonov_prop2_matte", dict(glossRangeMin=1, glossRangeMax=3)),
        "brass": ("zvonov_prop2_brass", dict(glossRangeMin=7, glossRangeMax=9, specColorTint="0.80 0.62 0.34 1")),
        "iron": ("zvonov_prop2_iron", dict(glossRangeMin=6, glossRangeMax=8)),
    }),
    ("props3", {"c": "props3", "n": "props3-shape"}, {
        "matte": ("zvonov_prop3_matte", dict(glossRangeMin=1, glossRangeMax=3)),
        "brass": ("zvonov_prop3_brass", dict(glossRangeMin=7, glossRangeMax=9, specColorTint="0.80 0.62 0.34 1")),
        "iron": ("zvonov_prop3_iron", dict(glossRangeMin=6, glossRangeMax=8)),
    }),
    ("props4", {"c": "props4", "n": "props4-shape"}, {
        "matte": ("zvonov_prop4_matte", dict(glossRangeMin=1, glossRangeMax=3)),
        "brass": ("zvonov_prop4_brass", dict(glossRangeMin=7, glossRangeMax=9, specColorTint="0.80 0.62 0.34 1")),
        "iron": ("zvonov_prop4_iron", dict(glossRangeMin=6, glossRangeMax=8)),
    }),
    ("props5", {"c": "props5", "n": "props5-shape"}, {
        "matte": ("zvonov_prop5_matte", dict(glossRangeMin=1, glossRangeMax=3)),
        "brass": ("zvonov_prop5_brass", dict(glossRangeMin=7, glossRangeMax=9, specColorTint="0.80 0.62 0.34 1")),
        "iron": ("zvonov_prop5_iron", dict(glossRangeMin=6, glossRangeMax=8)),
    }),
    ("props6", {"c": "props6", "n": "props6-shape"}, {
        "matte": ("zvonov_prop6_matte", dict(glossRangeMin=1, glossRangeMax=3)),
        "iron": ("zvonov_prop6_iron", dict(glossRangeMin=6, glossRangeMax=8)),
    }),
    *[(f"props{n}", {"c": f"props{n}", "n": f"props{n}-shape"}, {
        "matte": (f"zvonov_prop{n}_matte", dict(glossRangeMin=1, glossRangeMax=3)),
        "brass": (f"zvonov_prop{n}_brass", dict(glossRangeMin=7, glossRangeMax=9, specColorTint="0.80 0.62 0.34 1")),
        "iron": (f"zvonov_prop{n}_iron", dict(glossRangeMin=6, glossRangeMax=8)),
    }) for n in (7, 8, 9, 10, 11)],
]
FOOT, NECK = (3.9, 0.0, -15.5), (10.6, 0.0, 6.8)  # the two ends of the stick: out from the wall, sideways, up


# --- The model ----------------------------------------------------------------------------

def add(a, b, k=1.0):
    return tuple(p + q * k for p, q in zip(a, b))


def dot(a, b):
    return sum(p * q for p, q in zip(a, b))


def cross(a, b):
    return a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]


def unit(v):
    long = dot(v, v) ** .5
    return tuple(c / long for c in v) if long > 1e-12 else (0.0, 0.0, 1.0)


WAY = unit(add(NECK, FOOT, -1))  # along the stick
SIDE = (0.0, 1.0, 0.0)
FRONT = cross(SIDE, WAY)


def on_stick(t, turn=0.0, r=0.0):
    """A spot t inches along the stick from its foot, and r out from the middle of it."""
    return add(add(add(FOOT, WAY, t), SIDE, sin(turn) * r), FRONT, cos(turn) * r)


STICK = hypot(NECK[0] - FOOT[0], NECK[2] - FOOT[2])


class Mesh:
    def __init__(self):
        self.tris = []  # (material, three corners as (where, which way it faces, where in the picture))

    def quad(self, paint, a, b, c, d):
        """Four corners, counter-clockwise from outside. Each is (where, facing, picture)."""
        self.tris += [(paint, (a, b, c)), (paint, (a, c, d))]

    def skin(self, paint, f, n, m, size, closed=True, out=None):
        """A smooth skin over f(u, v), for u around and v along, both 0 to 1. size: inches one copy of the picture covers."""
        e = 1e-3
        grid = []
        for j in range(m + 1):
            row, v = [], j / m
            for i in range(n + 1):
                u = i / n
                du, dv = add(f(u + e, v), f(u - e, v), -1), add(f(u, min(1, v + e)), f(u, max(0, v - e)), -1)
                face = cross(du, dv)
                face = unit(face) if dot(face, face) > 1e-16 else unit(out or WAY)
                row.append([f(u, v), face])
            grid.append(row)
        across = sum(dot(d, d) ** .5 for d in (add(a[0], b[0], -1) for a, b in zip(grid[m // 2], grid[m // 2][1:])))
        copies = max(1, round(across / size)) if closed else across / size
        down = 0.0
        for j, row in enumerate(grid):
            if j:
                step = add(row[0][0], grid[j - 1][0][0], -1)
                down += dot(step, step) ** .5
            for i, p in enumerate(row):
                p.append((i / n * copies, down / size))
        for a, b in zip(grid, grid[1:]):
            for i in range(n):
                self.quad(paint, a[i], a[i + 1], b[i + 1], b[i])

    def bar(self, paint, path, wide, thick, size=16, closed=False, up=(0.0, 1.0, 0.0)):
        """A flat iron strap that follows a path. up is roughly the way its wide side runs."""
        n = len(path)
        rings = []
        for k, p in enumerate(path):
            before, after = (path[k - 1], path[(k + 1) % n]) if closed else (path[max(0, k - 1)], path[min(n - 1, k + 1)])
            way = unit(add(after, before, -1))
            flat = up(p) if callable(up) else up
            b = unit(cross(way, flat))
            a = cross(b, way)
            rings.append((p, a, b))
        down = 0.0
        pairs = list(zip(rings, rings[1:] + rings[:1])) if closed else list(zip(rings, rings[1:]))
        for (p, a, b), (q, c, d) in pairs:
            long = dot(add(q, p, -1), add(q, p, -1)) ** .5
            for s, t, far, near in ((1, 0, wide, thick), (0, 1, thick, wide), (-1, 0, wide, thick), (0, -1, thick, wide)):
                n1, n2 = add(tuple(s * v for v in a), b, t), add(tuple(s * v for v in c), d, t)
                e1, e2 = add(tuple(-t * v for v in a), b, s), add(tuple(-t * v for v in c), d, s)
                out1, out2 = add(p, n1, far / 2), add(q, n2, far / 2)
                v = near / size
                self.quad(paint, (add(out1, e1, -near / 2), n1, (0, down)), (add(out1, e1, near / 2), n1, (v, down)),
                          (add(out2, e2, near / 2), n2, (v, down + long / size)), (add(out2, e2, -near / 2), n2, (0, down + long / size)))
            down += long / size
        if not closed:
            for (p, a, b), way in ((rings[0], -1), (rings[-1], 1)):
                face = tuple(way * v for v in cross(a, b))
                c = [add(add(p, a, s * wide / 2), b, t * thick / 2) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                c = c if way > 0 else c[::-1]
                self.quad(paint, *((v, face, (v[1] / size, v[2] / size)) for v in c))

    def dome(self, paint, at, way, r, high, sides=7):
        """A rivet."""
        a = unit(cross(way, (0.0, 0.0, 1.0) if abs(way[2]) < .9 else (0.0, 1.0, 0.0)))
        b = cross(way, a)
        self.skin(paint, lambda u, v: add(add(add(at, a, cos(u * 2 * pi) * r * cos(v * pi / 2)), b, sin(u * 2 * pi) * r * cos(v * pi / 2)), way, high * sin(v * pi / 2)), sides, 2, 16, out=way)


def torch():
    """A wooden torch wrapped in pitch-soaked cloth, held off the wall by a forged iron bracket with a cage around its head."""
    m = Mesh()
    ring = lambda t, r, n=12: [on_stick(t, k / n * 2 * pi, r) for k in range(n)]
    wobble = lambda a, t: .07 * sin(3 * a + t * 1.3) + .05 * sin(5 * a - t * 2.1)

    # The stick: cut with an axe, so not quite round, and thicker at the top
    def stick(u, v):
        a, t = u * 2 * pi, v * (STICK + .6) - .1
        r = (1.02 + .030 * t) * min(1, (.35 + max(0, t) * 1.4)) + wobble(a, t) + .10 * max(0, 1 - abs(t - 9) / 1.6) * (1 + cos(a - 2))
        return on_stick(t, a, r)
    m.skin(WOOD, stick, 10, 12, 9)
    foot = [(on_stick(-.1, k / 10 * 2 * pi, .36), tuple(-v for v in WAY), (k / 10, 0)) for k in range(10)]
    for k in range(1, 9):
        m.tris.append((WOOD, (foot[0], foot[k + 1], foot[k])))

    # The head: cloth wound around and around it, burnt black at the top
    long = 9.0
    def head(u, v):
        a, t = u * 2 * pi, v * long
        fat = 1.75 + 1.25 * sin(min(1, t / 5.2) * pi / 2) - .55 * max(0, (t - 5.6) / 3.4) ** 2
        wind = ((t / 1.5 + u) % 1.0)                                 # each turn of cloth overlaps the one below
        return on_stick(STICK - .4 + t, a, fat + .30 * wind ** .7 * (wind < .92) + wobble(a, t) * 1.4)
    split = .62
    m.skin(CLOTH, lambda u, v: head(u, v * split), 14, 11, 11)
    m.skin(CHAR, lambda u, v: head(u, split + v * (1 - split)), 14, 6, 11)
    top = lambda u, v: on_stick(STICK - .4 + long + .9 * sin(v * pi / 2) + .22 * sin(u * 6 * pi) * v * (1 - v), u * 2 * pi, max(.02, cos(v * pi / 2)) * dot(add(head(u, 1), on_stick(STICK - .4 + long), -1), add(head(u, 1), on_stick(STICK - .4 + long), -1)) ** .5)
    m.skin(CHAR, top, 14, 3, 11, out=WAY)

    # The plate on the wall, with pointed ends, and three rivets
    shape = [(-2.5, -6.6), (0, -10.4), (2.5, -6.6), (2.1, -1), (2.5, 4.6), (0, 8.6), (-2.5, 4.6), (-2.1, -1)]
    lip = [(y * .82, -1 + (z + 1) * .92) for y, z in shape]
    front = [((.85, y, z), (1.0, 0.0, 0.0), (y / 16, -z / 16)) for y, z in lip]
    middle = ((.85, 0.0, -1.0), (1.0, 0.0, 0.0), (0.0, 1 / 16))
    for k in range(8):
        j = (k + 1) % 8
        m.tris.append((IRON, (middle, front[k], front[j])))
        a, b = shape[k], shape[j]
        out = unit((.9, b[1] - a[1], a[0] - b[0]))
        low = [((.25, *q), out, (q[0] / 16, -q[1] / 16)) for q in (a, b)]
        flat = [((0.0, *q), unit((0.0, b[1] - a[1], a[0] - b[0])), (q[0] / 16, -q[1] / 16)) for q in (a, b)]
        m.quad(IRON, low[0], low[1], (front[j][0], out, front[j][2]), (front[k][0], out, front[k][2]))
        m.quad(IRON, flat[0], flat[1], (low[1][0], flat[1][1], flat[1][2]), (low[0][0], flat[0][1], flat[0][2]))
    for z in (-7.6, 5.9):
        m.dome(IRON, (.8, 0.0, z), (1.0, 0.0, 0.0), .75, .5)

    # Two arms, each ending in a ring around the stick, and a curl under the top one
    for t, start, bend in ((4.6, -5.0, -1.6), (17.0, 2.6, 2.2)):
        end = on_stick(t, pi, 1.45 + .03 * t)
        path = []
        for k in range(8):
            s = k / 7
            path.append((.7 + (end[0] - .7) * s, 0.0, start + (end[2] - start) * s + bend * sin(s * pi) * (1 - .4 * s)))
        m.bar(IRON, path, 1.5, .8)
        m.bar(IRON, ring(t, 1.55 + .032 * t), 1.3, .5, closed=True, up=WAY)
    curl = []
    for k in range(15):
        a, r = -.35 * pi + k / 14 * 2.5 * pi, 2.7 - k / 14 * 2.0
        curl.append((4.3 + cos(a) * r, 0.0, -1.9 - sin(a) * r))
    m.bar(IRON, [(1.0, 0.0, .9), (3.2, 0.0, 1.3)] + curl, 1.1, .55)

    # The cage: five straps that bulge around the head, held by a hoop
    for k in range(5):
        a = (k + .5) / 5 * 2 * pi
        path = []
        for n in range(8):
            s = n / 7
            path.append(on_stick(STICK - 1.6 + s * 9.6, a, 1.9 + 2.35 * sin(min(1, s * 1.25) * pi / 2) - .55 * max(0, s - .6) / .4))
        m.bar(IRON, path, .95, .38, up=cross(WAY, unit(add(on_stick(0, a, 1), on_stick(0), -1))))
    m.bar(IRON, ring(STICK + 5.3, 4.35, 15), .9, .34, closed=True, up=WAY)
    return m.tris


def unpack_json_model(parts, look_map):
    """Unpack quantized binary model parts from tools/statue or tools/props JSON into (material, triangle) tuples."""
    tris = []
    for stuff, part in parts.items():
        get = lambda key, kind, n, size: [tuple(v / size for v in p) for p in struct.iter_unpack(f"<{n}{kind}", base64.b64decode(part[key]))]
        at, way, pic = get("at", "h", 3, 250), [unit(v) for v in get("way", "b", 3, 127)], get("pic", "H", 2, 65535)
        tris += [(look_map[stuff][0], tuple((at[k], way[k], pic[k]) for k in tri)) for tri in struct.iter_unpack("<3H", base64.b64decode(part["tri"]))]
    return tris


def statue():
    """Snogomir himself, as he was sculpted and painted by tools/statue (see serve.py there)."""
    return unpack_json_model(json.loads((Path(__file__).parent / "statue" / "king-statue.json").read_text()), STATUE_LOOK)


def sculpted_props():
    """All sculpted props from tools/props/props*.json as {xmodel_name: tris}."""
    out = {}
    for atlas, _, look_map in PROP_ATLASES:
        path = Path(__file__).parent / "props" / f"{atlas}.json"
        if path.exists():
            data = json.loads(path.read_text())
            for name, parts in data.items():
                out[f"zvonov_{name}"] = unpack_json_model(parts, look_map)
    return out


def fix(tris):
    """Turn around every triangle whose corners run the wrong way for the side it faces, and leave out the slivers."""
    out = []
    for paint, (a, b, c) in tris:
        n = cross(add(b[0], a[0], -1), add(c[0], a[0], -1))
        if dot(n, n) < 1e-7:
            continue
        faces = add(add(a[1], b[1]), c[1])
        out.append((paint, (a, b, c) if dot(n, faces) > 0 else (a, c, b)))
    return out


def export(name, tris):
    """A model as the text file the Mod Tools' converter reads."""
    points, paints, faces = {}, {}, []
    for paint, tri in tris:
        p = paints.setdefault(paint, len(paints))
        corners = [(points.setdefault(tuple(round(v, 4) for v in at), len(points)), n, uv) for at, n, uv in tri]
        if len({c[0] for c in corners}) == 3:
            faces.append((p, corners[0], corners[2], corners[1]))  # the game wants its corners clockwise
    out = ["MODEL", "VERSION 7", "", "NUMBONES 1", 'BONE 0 -1 "tag_origin"', "", "BONE 0", "OFFSET 0.000000 0.000000 0.000000",
           "X 1.000000 0.000000 0.000000", "Y 0.000000 1.000000 0.000000", "Z 0.000000 0.000000 1.000000", "", f"NUMVERTS {len(points)}"]
    for (x, y, z), n in points.items():
        out += [f"VERT {n}", f"OFFSET {x:.6f} {y:.6f} {z:.6f}", "BONES 1", "BONE 0 1.000000", ""]
    out.append(f"NUMFACES {len(faces)}")
    for p, *corners in faces:
        out.append(f"TRI 0 {p} 0 0")
        for v, n, uv in corners:
            out += [f"VERT {v}", "NORMAL {:.6f} {:.6f} {:.6f}".format(*n), "COLOR 1.000000 1.000000 1.000000 1.000000", "UV 1 {:.6f} {:.6f}".format(*uv)]
        out.append("")
    out += ["NUMOBJECTS 1", f'OBJECT 0 "{name}"', "", f"NUMMATERIALS {len(paints)}"]
    for paint, n in paints.items():
        out += [f'MATERIAL {n} "{paint}" "Phong" ""', "COLOR 0.000000 0.000000 0.000000 1.000000", "TRANSPARENCY 0.000000 0.000000 0.000000 1.000000", "AMBIENTCOLOR 0.000000 0.000000 0.000000 1.000000",
                "INCANDESCENCE 0.000000 0.000000 0.000000 1.000000", "COEFFS 0.800000 0.000000", "GLOW 0.000000 0", "REFRACTIVE 6 1.000000", "SPECULARCOLOR -1.000000 -1.000000 -1.000000 1.000000",
                "REFLECTIVECOLOR -1.000000 -1.000000 -1.000000 1.000000", "REFLECTIVE -1 -1.000000", "BLINN -1.000000 -1.000000", "PHONG -1.000000"]
    return "\n".join(out) + "\n", list(paints)


def convert_batch(tools, models, to):
    """Turn all exported text models into the game's .xmodel_bin format in one converter call."""
    with tempfile.TemporaryDirectory() as home:
        for name, text in models.items():
            Path(home, f"{name}.xmodel_export").write_text(text, newline="\n")
        subprocess.run([str(tools / "bin" / "export2bin.exe"), "*"], cwd=home, capture_output=True, timeout=300)
        for name in models:
            made = Path(home, f"{name}.xmodel_bin")
            if not made.exists() or made.stat().st_size < 400:
                sys.exit(f"The Mod Tools could not convert the model {name}")
            shutil.copyfile(made, to / made.name)


# --- The flame ----------------------------------------------------------------------------
# (Treyarch's effect, one part of it, how big ours is next to it across and up, how far away you can see it, how often one comes out)
FLAME = [
    ("fire/fx_fire_barrel_30x30", "0_fire_base_main", .44, .52, 2400, 1.0),
    ("fire/fx_fire_barrel_30x30", "0_fire_licks", .42, .50, 1100, 1.0),
    ("fire/fx_fire_barrel_30x30", "0_fire_licks_2", .42, .50, 1300, 1.0),
    ("fire/fx_fire_barrel_embers_30x30", "0_embers em", .30, .45, 500, 2.2),
]
FIRELIGHT = ("light/fx_light_zm_fire_omni_1", "zm_factory_fire_omni_1")


def parts(tools, name):
    """(the top of an effect file, {name of each part: its text})."""
    path = tools / "share" / "raw" / "fx" / f"{name}.efx"
    if not path.exists():
        sys.exit(f"The Mod Tools don't have the effect {name}, which the torch's flame is made from")
    head, *rest = re.split(r"(?m)^\{\n", path.read_text(encoding="latin-1").replace("\r\n", "\n"))
    return head, {re.search(r'(?m)^\tname "([^"]*)"', p)[1]: "{\n" + p for p in rest}


def change(text, key, f):
    """Put each number after a setting through f. Stops if Treyarch's file doesn't have it, so nothing goes wrong quietly."""
    new, n = re.subn(rf"(?m)^(\t{re.escape(key)} )([-\d. e]+?)(;?)$", lambda m: m[1] + " ".join(f"{v:g}" for v in f([float(v) for v in m[2].split()])) + m[3], text)
    if n != 1:
        sys.exit(f"The torch's flame: found {n} of '{key}', expected one")
    return new


def flame(tools):
    head, _ = parts(tools, FLAME[0][0])
    head = re.sub(r"(?m)^(\tefBoundingBoxMin) .*;", r"\1 -14 -14 -6;", head)
    head = re.sub(r"(?m)^(\tefBoundingBoxMax) .*;", r"\1 14 14 44;", head)
    out = []
    for file, name, wide, tall, far, slower in FLAME:
        p = parts(tools, file)[1][name]
        for key, k in (("spawnOrgX", wide), ("spawnOrgY", wide), ("spawnOrgZ", tall * .6), ("spawnOffsetRadius", wide), ("sizeGraph0", wide), ("sizeGraph1", tall), ("velGraph0X", wide), ("velGraph0Y", wide),
                       ("velGraph0Z", tall), ("velGraph1X", wide), ("velGraph1Y", wide), ("velGraph1Z", tall), ("gravity", tall), ("zFeather", .25)):
            p = change(p, key, lambda v, k=k: [n * k for n in v])
        p = change(p, "spawnRange", lambda v: [0, far])
        p = change(p, "fadeInRange", lambda v: [far * .85, far * .15])
        out.append(change(p, "spawnLooping", lambda v: [round(v[0] * slower), v[1]]))
    p = parts(tools, FIRELIGHT[0])[1][FIRELIGHT[1]]
    p = change(p, "lightIntensityGraph", lambda v: [2 ** light.FLICKER["stops"]])
    p = change(p, "lightRadiusGraph", lambda v: [light.FLICKER["radius"]])
    p = change(p, "spawnRange", lambda v: [0, 1000])
    p = change(p, "fadeInRange", lambda v: [800, 200])
    p = change(p, "spawnOrgZ", lambda v: [8, 0])
    for key, value in (("PRIMARY_NOSHADOWMAP", 1), ("falloffdistance", 24), ("stops", light.FLICKER["stops"]), ("radius", light.FLICKER["radius"])):
        p, n = re.subn(rf"(?m)^(\t\t\t{key} ).*$", rf"\g<1>{value}", p)
        if n != 1:
            sys.exit(f"The torch's light: found {n} of '{key}', expected one")
    warm = light.WARM
    p, n = re.subn(r"(?m)^(\t\t\t[01] )1 0\.36 0\.16$", rf"\g<1>{warm}", p)
    if n != 2:
        sys.exit(f"The torch's light: its colour wasn't where it used to be ({n})")
    return head + "".join(out) + p


# --- The paintings ------------------------------------------------------------------------

def unpacked(png):
    """A PNG (8 bits) as (wide, high, its red, green, and blue). See-through parts are left out."""
    data, at, packed = png.read_bytes(), 8, b""
    while at < len(data):
        long, kind = struct.unpack(">I4s", data[at:at + 8])
        if kind == b"IHDR":
            wide, high, bits, colour, _, _, woven = struct.unpack(">IIBBBBB", data[at + 8:at + 21])
        elif kind == b"IDAT":
            packed += data[at + 8:at + 8 + long]
        at += 12 + long
    if bits != 8 or colour not in (2, 6) or woven:
        sys.exit(f"{png.name} isn't a plain 8-bit colour PNG")
    n = 4 if colour == 6 else 3
    raw, row, out = zlib.decompress(packed), bytearray(wide * n), bytearray()
    for y in range(high):
        start = y * (wide * n + 1)
        how, line = raw[start], bytearray(raw[start + 1:start + 1 + wide * n])
        if how == 1:
            for k in range(n, len(line)):
                line[k] = line[k] + line[k - n] & 255
        elif how == 2:
            line = bytearray(p + q & 255 for p, q in zip(line, row))
        elif how == 3:
            for k in range(len(line)):
                line[k] = line[k] + ((line[k - n] if k >= n else 0) + row[k] >> 1) & 255
        elif how == 4:
            for k in range(len(line)):
                a, b, c = (line[k - n], row[k], row[k - n]) if k >= n else (0, row[k], 0)
                p, q, r = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                line[k] = line[k] + (a if p <= q and p <= r else b if q <= r else c) & 255
        row = line
        if n == 4:
            line = bytearray(line)
            del line[3::4]
        out += line
    return wide, high, out


def tiff(png):
    """A PNG as the plain kind of TIFF the Mod Tools read. If there's a second picture with -see after its name, that says how solid
    each dot is: white is solid, and black can't be seen."""
    wide, high, out = unpacked(png)
    see, n = png.with_name(f"{png.stem}-see.png"), 3
    if see.exists():
        *size, solid = unpacked(see)
        if size != [wide, high]:
            sys.exit(f"{see.name} isn't the same size as {png.name}")
        rgb, out, n = out, bytearray(wide * high * 4), 4
        for k in range(3):
            out[k::4] = rgb[k::3]
        out[3::4] = solid[::3]
    tags = [(254, 4, 1, 0), (256, 4, 1, wide), (257, 4, 1, high), (258, 3, n, 0), (259, 3, 1, 1), (262, 3, 1, 2), (273, 4, 1, 0), (277, 3, 1, n), (278, 4, 1, high), (279, 4, 1, len(out))] + [(338, 3, 1, 2)] * (n == 4)
    bits = 14 + 12 * len(tags)
    tags[3], tags[6] = (258, 3, n, bits), (273, 4, 1, bits + 2 * n)
    return b"II*\0" + struct.pack("<IH", 8, len(tags)) + b"".join(struct.pack("<HHII", *t) for t in tags) + bytes(4) + struct.pack(f"<{n}H", *[8] * n) + out


def up_to_date(file, folder):
    """Whether this picture's TIFF is already there, whole, and newer than the PNGs and this script."""
    made, png, see = folder / f"{file}.tif", PICTURES / f"{file}.png", PICTURES / f"{file}-see.png"
    if not made.exists():
        return False
    wide, high = struct.unpack(">II", png.read_bytes()[16:24])
    whole = made.stat().st_size > wide * high * (4 if see.exists() else 3)
    return whole and made.stat().st_mtime > max(p.stat().st_mtime for p in (png, see, Path(__file__)) if p.exists())


# --- The list the Mod Tools read ----------------------------------------------------------

HEAD, SETTING = re.compile(r'\s*"([^"]+)"\s*([(\[])\s*"([^"]+)"'), re.compile(r'\s*"([^"]+)"\s+"([^"]*)"')


def stock(tools):
    """Read some of the Mod Tools' own lists. Returns a function that gives an entry with all its settings filled in."""
    files = [*sorted((tools / "texture_assets").glob("*.gdt")), tools / "model_export" / "t7_techart_props.gdt", tools / "model_export" / "t6_mp_nuketown_2020_props.gdt", tools / "source_data" / "ssi.gdt",
             tools / "source_data" / "fog.gdt", tools / "model_export" / "t7_props" / "p7_picture_frame_set" / "p7_picture_frame_set.gdt"]
    found = {}
    for path in files:
        here = None
        for line in path.read_text(encoding="latin-1").splitlines():
            m = HEAD.match(line)
            if m:
                here = found.setdefault(m[1], (m[2] == "[" and m[3], {}))[1]
            elif here is not None and (m := SETTING.match(line)):
                here[m[1]] = m[2]

    def every(name):
        if name not in found:
            sys.exit(f"The Mod Tools don't have {name}, which our art is made from")
        parent, settings = found[name]
        return {**every(parent), **settings} if parent else settings
    return every


def listing(tools, wears, statue_wears, prop_wears):
    entry, out = stock(tools), []

    def entry_for(name, kind, base, changes):
        rows = {**entry(base), **changes}
        out.append(f'\t"{name}" ( "{kind}.gdf" )\n\t{{\n' + "".join(f'\t\t"{k}" "{v}"\n' for k, v in rows.items()) + "\t}\n")
    for kind, group in (("ssi", light.SUN), ("fog", light.FOG), ("material", {**light.SKY, **PAINTS, **CLOTHS, **GROUND}), ("xmodel", light.SKYBOX)):
        for name, (base, changes) in group.items():
            entry_for(name, kind, base, changes)
    for name, (file, kind) in LAID.items():
        if kind != "solid":
            entry_for(f"i_{name}", "image", CUT_IMG, dict(baseImage=rf"texture_assets\\{NAME}\\{file}.tif", clampU=1, clampV=1))
            base, changes = LAID_LOOK[kind]
            entry_for(name, "material", base, dict(colorMap=f"i_{name}", colorTint="1 1 1 1", cosinePowerMap="$white_gloss", glossSurfaceType="<custom>", **changes))
    for name, file in {**PAINTINGS, **{name: file for name, (file, kind) in LAID.items() if kind == "solid"}}.items():
        entry_for(f"i_{name}", "image", PAINTED_IMG, dict(baseImage=rf"texture_assets\\{NAME}\\{file}.tif", clampU=1, clampV=1))
        entry_for(name, "material", PAINTED, dict(
            colorMap=f"i_{name}", colorTint="1 1 1 1", glossSurfaceType="<custom>",
            glossRangeMin=0, glossRangeMax=2, specAmount=0.25, specColorTint="0.35 0.33 0.30 1",
            detailScaleX=12, detailScaleY=18, detailScaleHeight=0.8, usage="interior wall"))
    entry_for(light.TORCH, "xmodel", "nt_2020_cardboardbox", dict(
        filename=rf"{NAME}\\{light.TORCH}.xmodel_bin", materials="".join(rf"{m}\r\n" for m in wears), physicsPreset="", BulletCollisionLOD="None",
        autogenMediumLod=1, autogenMediumLodPercent=45, autogenLowLod=1, autogenLowLodPercent=18, highLodDist=380, mediumLodDist=900, lowLodDist=0))
    for kind, base in (("c", PAINTED_IMG), ("n", SHAPE_IMG)):
        entry_for(f"i_{STATUE}_{kind}", "image", base, dict(baseImage=rf"texture_assets\\{NAME}\\{STATUE_PICTURES[kind]}.tif", clampU=1, clampV=1))
        for atlas, pics, _ in PROP_ATLASES:
            entry_for(f"i_zvonov_{atlas}_{kind}", "image", base, dict(baseImage=rf"texture_assets\\{NAME}\\{pics[kind]}.tif", clampU=1, clampV=1))
    entry_for("i_zvonov_signs", "image", CUT_IMG, dict(baseImage=rf"texture_assets\\{NAME}\\signs.tif", clampU=1, clampV=1))
    for name, (base, changes) in SIGNS.items():
        entry_for(name, "material", base, dict(colorMap="i_zvonov_signs", colorTint="1 1 1 1", cosinePowerMap="$white_gloss", glossSurfaceType="<custom>", **changes))
    for name, shine in STATUE_LOOK.values():
        entry_for(name, "material", STATUE_STONE, dict(
            colorMap=f"i_{STATUE}_c", normalMap=f"i_{STATUE}_n", cosinePowerMap="$white_gloss", colorTint="1 1 1 1", glossSurfaceType="<custom>", usage="<not in editor>", **shine))
    for atlas, _, look_map in PROP_ATLASES:
        for name, shine in look_map.values():
            entry_for(name, "material", STATUE_STONE, dict(
                colorMap=f"i_zvonov_{atlas}_c", normalMap=f"i_zvonov_{atlas}_n", cosinePowerMap="$white_gloss", colorTint="1 1 1 1", glossSurfaceType="<custom>", usage="<not in editor>", **shine))
    entry_for(STATUE, "xmodel", "nt_2020_cardboardbox", dict(
        filename=rf"{NAME}\\{STATUE}.xmodel_bin", materials="".join(rf"{m}\r\n" for m in statue_wears), physicsPreset="", BulletCollisionLOD="None",
        autogenMediumLod=1, autogenMediumLodPercent=40, autogenLowLod=1, autogenLowLodPercent=12, highLodDist=650, mediumLodDist=1500, lowLodDist=0))
    for prop_name, p_wears in prop_wears.items():
        entry_for(prop_name, "xmodel", "nt_2020_cardboardbox", dict(
            filename=rf"{NAME}\\{prop_name}.xmodel_bin", materials="".join(rf"{m}\r\n" for m in p_wears), physicsPreset="", BulletCollisionLOD="None",
            autogenMediumLod=1, autogenMediumLodPercent=40, autogenLowLod=1, autogenLowLodPercent=14, highLodDist=550, mediumLodDist=1300, lowLodDist=0))
    return "{\n" + "".join(out) + "}\n"


def main():
    tools = Path(sys.argv[1])
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else tools
    shapes, lists, flames, pictures = out / "model_export" / NAME, out / "source_data", out / "share" / "raw" / "fx" / NAME, out / "texture_assets" / NAME
    for folder in (shapes, lists, flames, pictures):
        folder.mkdir(parents=True, exist_ok=True)
    batch = {}
    tris = fix(torch())
    batch[light.TORCH], wears = export(light.TORCH, tris)
    king = statue()  # not through fix(): his triangles already face the right way, and a few are there twice to be seen from both sides
    batch[STATUE], statue_wears = export(STATUE, king)
    props = sculpted_props()
    prop_wears = {}
    for prop_name, ptris in props.items():
        batch[prop_name], prop_wears[prop_name] = export(prop_name, ptris)
    convert_batch(tools, batch, shapes)
    (lists / f"{NAME}.gdt").write_text(listing(tools, wears, statue_wears, prop_wears), encoding="latin-1", newline="\r\n")
    (flames / f"{light.FLAME.split('/')[1]}.efx").write_text(flame(tools), encoding="latin-1", newline="\r\n")
    files = ["signs", *(p for _, pics, _ in PROP_ATLASES for p in pics.values()), *STATUE_PICTURES.values(), *(file for file, _ in LAID.values()), *PAINTINGS.values()]  # the big ones first
    files = [file for file in files if not up_to_date(file, pictures)]  # each one takes a while, and most of them stay the same
    with ProcessPoolExecutor(4) as hands:
        for file, data in zip(files, hands.map(tiff, [PICTURES / f"{file}.png" for file in files])):
            (pictures / f"{file}.tif").write_bytes(data)
    prop_tris = sum(len(t) for t in props.values())
    prop_mats = sum(len(look) for _, _, look in PROP_ATLASES)
    print(f"Our own art: {len(PAINTINGS)} paintings, {len(LAID)} painted sheets, the signs, the King's statue ({len(king)} tris), {len(props)} sculpted props ({prop_tris} tris), the torch ({len(tris)}), its flame, {len(PAINTS) + len(CLOTHS) + len(GROUND) + len(SIGNS) + len(STATUE_LOOK) + prop_mats + len(light.SKY)} materials and {len(light.SUN)} sun settings")


if __name__ == "__main__":
    main()
