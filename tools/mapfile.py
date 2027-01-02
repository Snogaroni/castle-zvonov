"""Read and write .map files, the text files Radiant saves.

A map is a list of entities. Entity 0 is the world itself, and every plain block belongs to it.
The rest are things like spawns, triggers and doors. Some of those have blocks of their own.
"""
import re
import uuid
from functools import lru_cache
from itertools import combinations
from math import dist

HEADER = 'iwmap 4\n"script_startingnumber" 0\n"000_Global" flags expanded  active\n"The Map" flags expanded \n'
IDS = uuid.UUID("5d0b6a5e-7c1f-4f0e-9b7e-2f6c3c1d8a41")
POINT = r"\(\s*(\S+)\s+(\S+)\s+(\S+)\s*\)"
FACE = re.compile(rf"^\s*{POINT}\s*{POINT}\s*{POINT}\s*(\S+)\s")
KEY = re.compile(r'(?m)^"([^"]+)"\s+"([^"]*)"')
SHEET = re.compile(r"toolFlags;\s+(\S+)\s+lightmap_gray\s+(\d+) (\d+) ")
SPOT = re.compile(r"(?m)^\s*v (\S+) (\S+) (\S+)(?: c \d+ \d+ \d+ \d+)? t (\S+) (\S+)")
# How many of a sheet's inches one whole copy of a picture covers, across and down. The game counts every picture like this,
# whatever its size in dots. Laying signs out by their own size is what cut them all off once
COPY = 64


def new_id(name):
    """Radiant gives everything an id. Making ours from a name keeps them the same every time."""
    return "{" + str(uuid.uuid5(IDS, name)).upper() + "}"


# --- Writing ------------------------------------------------------------------------------

def side(corners, paint):
    """One line of a block: three corners of a side, then its texture. paint is a name, or (name, inches
    one copy of the picture covers, turn). Treyarch draws 64 inches to a copy, so that is the default.
    A picture that isn't square has two sizes: (across, down)."""
    texture, size, turn = (paint, None, 0) if isinstance(paint, str) else (*paint, 0)[:3]
    size = size or (128 if texture.startswith("script_") else 64)
    across, down = size if isinstance(size, tuple) else (size, size)
    points = " ".join("( {:g} {:g} {:g} )".format(*c) for c in corners)
    return f" {points} {texture} {across:g} {down:g} 0 0 {turn:g} 0 lightmap_gray 16384 16384 0 0 0 0\n"


def block(name, box, paint, ghost=False):
    """One box: (x1, y1, z1, x2, y2, z2). paint is one texture, or three: top, sides, bottom,
    or six: top, south, east, north, west, bottom. Players walk straight through a ghost."""
    x1, y1, z1, x2, y2, z2 = box
    if x2 <= x1 or y2 <= y1 or z2 <= z1:
        raise ValueError(f"{name} is inside out: {box}")
    if isinstance(paint, str) or len(paint) == 2 or not isinstance(paint[1], (str, tuple)):
        paint = (paint,) * 6
    elif len(paint) == 3:
        paint = (paint[0], *(paint[1],) * 4, paint[2])
    top, south, east, north, west, bottom = paint
    faces = [  # three corners of each side, in the order Radiant writes them
        ((x2, y2, z1), (x1, y2, z1), (x1, y1, z1), bottom),
        ((x1, y1, z2), (x1, y2, z2), (x2, y2, z2), top),
        ((x1, y1, z2), (x2, y1, z2), (x2, y1, z1), south),
        ((x2, y1, z2), (x2, y2, z2), (x2, y2, z1), east),
        ((x2, y2, z2), (x1, y2, z2), (x1, y2, z1), north),
        ((x1, y2, z2), (x1, y1, z2), (x1, y1, z1), west),
    ]
    return shape(name, [(f[:3], f[3]) for f in faces], ghost)


def shape(name, sides, ghost=False):
    """A block of any shape without dents, from [(three corners, texture)] for each side."""
    return f'{{\n guid "{new_id(name)}"\n' + (" contents nonColliding;\n" if ghost else "") + "".join(side(*x) for x in sides) + "}\n"


def turn_at(a, b, c):
    return (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])


def whole_pieces(outline):
    """Split an outline with a dent in it into pieces without one, as lists of corner numbers. A block can't have a dent."""
    n = len(outline)
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(outline, outline[1:] + outline[:1]))
    left, out = list(range(n)) if area > 0 else list(range(n))[::-1], []
    fine = lambda ring: all(turn_at(*(outline[ring[(k + d) % len(ring)]] for d in (0, 1, 2))) > -1e-6 for k in range(len(ring)))
    if fine(left):
        return [list(range(n))]
    while len(left) > 3:  # cut off one corner at a time
        for k in range(len(left)):
            i, j, m = left[k - 1], left[k], left[(k + 1) % len(left)]
            a, b, c = outline[i], outline[j], outline[m]
            if turn_at(a, b, c) > 1e-6 and not any(turn_at(a, b, p) > 1e-9 and turn_at(b, c, p) > 1e-9 and turn_at(c, a, p) > 1e-9 for q in left if q not in (i, j, m) for p in [outline[q]]):
                out.append([i, j, m])
                left.pop(k)
                break
        else:
            raise ValueError(f"This outline crosses itself: {outline}")
    out.append(left)
    merged = True
    while merged:  # and put neighbours back together wherever that makes no dent
        merged = False
        for a in out:
            for b in out:
                shared = [q for q in a if q in b]
                if a is not b and len(shared) == 2:
                    k = next(k for k in range(len(a)) if a[k] in shared and a[(k + 1) % len(a)] in shared)
                    r = b.index(a[(k + 1) % len(a)])
                    ring = a[k + 1:] + a[:k + 1] if k + 1 < len(a) else a[:]
                    joined = ring + [q for q in b[b.index(ring[-1]) + 1:] + b[:b.index(ring[-1])] if q not in shared]
                    if fine(joined):
                        out = [p for p in out if p is not a and p is not b] + [joined]
                        merged = True
                        break
            if merged:
                break
    return out


def prism(name, outline, axis, low, high, paint, ghost=True):
    """An outline stretched along an axis, such as a roof. For axis x the outline is (y, z) points, for y it
    is (x, z), and for z it is (x, y). paint is one texture, or a list: one for each edge, then the two ends.
    A paint can also be a function that picks the texture from the way a side faces."""
    if high <= low:  # it would still be a block, hanging down from where it should start
        raise ValueError(f"{name} is upside down: it goes from {low:g} to {high:g}")
    turns = [turn_at(a, b, c) for a, b, c in zip(outline, outline[1:] + outline[:1], outline[2:] + outline[:2])]
    if min(turns) < -1e-6 and max(turns) > 1e-6:  # its sides would cut each other away, or run off across the whole map
        raise ValueError(f"{name} has a dent in it, so it can't be one block: {outline}")
    put = {"x": lambda p, t: (t, *p), "y": lambda p, t: (p[0], t, p[1]), "z": lambda p, t: (*p, t)}[axis]
    n = len(outline)
    paints = paint if isinstance(paint, list) else [paint] * (n + 2)
    middle = put([sum(p[k] for p in outline) / n for k in (0, 1)], (low + high) / 2)
    sides = [((put(outline[k], low), put(outline[(k + 1) % n], low), put(outline[(k + 1) % n], high)), paints[k]) for k in range(n)]
    sides += [(tuple(put(p, t) for p in outline[:3]), paints[n + k]) for k, t in enumerate((low, high))]
    out = []
    for (a, b, c), look in sides:  # the corners have to go round the right way, or the side faces inwards
        out.append(facing_out(a, b, c, middle, look))
    return shape(name, out, ghost)


def facing_out(a, b, c, middle, paint):
    """(corners, texture) for one side of a shape, with its corners going round so it faces away from the middle."""
    way = cross(minus(a, b), minus(c, b))
    if dot(way, minus(a, middle)) <= 0:
        a, c, way = c, a, tuple(-k for k in way)
    return (a, b, c), paint(way) if callable(paint) else paint


def pole(name, p, q, r, paint, ghost=True):
    """A square pole from one point to another, at any slant."""
    unit = lambda v: tuple(a / dot(v, v) ** .5 for a in v)
    way = unit(minus(q, p))
    u = unit(cross(way, (0, 0, 1) if abs(way[2]) < .9 else (1, 0, 0)))
    v = cross(way, u)
    ends = [[tuple(c[k] + r * (a * u[k] + b * v[k]) for k in range(3)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for c in (p, q)]
    middle = tuple((a + b) / 2 for a, b in zip(p, q))
    faces = [ends[0][:3], ends[1][:3], *((ends[0][k], ends[0][(k + 1) % 4], ends[1][(k + 1) % 4]) for k in range(4))]
    out = []
    for a, b, c in faces:  # the corners have to go round the right way, or the side faces inwards
        away = dot(cross(minus(a, b), minus(c, b)), minus(a, middle)) > 0
        out.append(((a, b, c) if away else (c, b, a), paint))
    return shape(name, out, ghost)


def sheet(name, texture, rows, scale=1, contents="nonColliding", smooth=False):
    """A bendy sheet for blended ground, wires, signs and water. rows are lists of points
    (x, y, z, how solid 0 to 255, across, down). Across and down are inches along the picture, which starts again after
    every 64 (COPY). For one whole picture, such as a sign, send the rows through whole() first. It faces the side
    you get by turning from the way the rows are stacked to the way each row runs, so east then north is up.
    Everything passes through it, bullets too, unless contents says otherwise: with none at all, it's ground to walk on. smooth is for round things: the light flows
    over the whole sheet and on to the next one."""
    k = 16 / scale
    out = f'{{\n guid "{new_id(name)}"\n mesh\n {{\n{f' contents {contents};' + chr(10) if contents else ''} toolFlags;\n  {texture}\n  lightmap_gray\n{'  smoothing smoothing_smooth_other' + chr(10) if smooth else ''}  {len(rows)} {len(rows[0])} 0 8\n'
    for row in rows:
        out += "  (\n"
        for x, y, z, solid, u, v, *light in row:
            shade = "" if solid >= 255 else f" c 255 255 255 {max(0, round(solid))}"
            a, b = light or (u, v)  # the light on a sheet is worked out for every 16 inches
            out += f"\tv {x:g} {y:g} {z:g}{shade} t {u * k:g} {v * k:g} {a / 16:g} {b / 16:g}\n"
        out += "  )\n"
    return out + " }\n}\n"


def whole(rows):
    """Rows for a sheet that shows one whole picture from edge to edge, such as a sign or a stain. Across and down go from
    0 to 1 here. The rows are stacked across the picture, and each one runs up or down it."""
    def inches(line, k):  # how long this line would be with the whole picture on it
        return sum(dist(p[:3], q[:3]) for p, q in zip(line, line[1:])) / max(abs(line[-1][k] - line[0][k]), 1e-6)
    wide, tall = max(inches(line, 4) for line in zip(*rows)), max(inches(row, 5) for row in rows)
    return [[(*p[:4], p[4] * COPY, p[5] * COPY, p[4] * wide, p[5] * tall) for p in row] for row in rows]


def model(name, kind, at, turn=0, scale=1, solid=False):
    """A stock prop. turn is one angle, or (pitch, yaw, roll). Players walk through it unless it is solid."""
    pitch, yaw, roll = turn if isinstance(turn, tuple) else (0, turn, 0)
    keys = {"classname": "misc_model", "angles": f"{pitch:g} {yaw % 360:g} {roll:g}", "model": kind, "origin": "{:g} {:g} {:g}".format(*at),
            **{f"lightingstate{n}": 1 for n in range(1, 5)}, "modelscale": f"{scale:g}", "static": 1}
    if not solid:
        keys["no_collmap"] = 1
    return entity(f"model {name}", keys)


def numbered(blocks):
    return "".join(f"// brush {n}\n{b}" for n, b in enumerate(blocks))


def entity(name, keys, blocks=()):
    """keys are the settings Radiant shows in its entity window."""
    settings = "".join(f'"{k}" "{v}"\n' for k, v in keys.items())
    return f'{{\nguid "{new_id(name)}"\n{settings}{numbered(blocks)}}}\n'


def document(entities, header=HEADER):
    return header + "".join(f"// entity {n}\n{e}" for n, e in enumerate(entities))


# --- Reading and changing -----------------------------------------------------------------

def split(text):
    """The header, then the text of each entity."""
    header, *entities = re.split(r"(?m)^// entity \d+ *\n", text)
    return header, entities


def settings(entity_text):
    """The part of an entity before its blocks."""
    return re.split(r"(?m)^// brush |^\}", entity_text)[0]


def keys_of(entity_text):
    return dict(KEY.findall(settings(entity_text)))


def with_keys(entity_text, changes):
    head = settings(entity_text)
    rest = entity_text[len(head):]
    for key, value in changes.items():
        line = f'"{key}" "{value}"'
        head, found = re.subn(rf'(?m)^"{re.escape(key)}"\s+"[^"]*"', lambda m: line, head)
        if not found:
            head += line + "\n"
    return head + rest


def with_blocks(entity_text, blocks):
    """The same entity, with these blocks in place of its own."""
    return settings(entity_text) + numbered(blocks) + "}\n"


@lru_cache(maxsize=None)
def sides_of(text):
    """Each block as (sides, textures). A side is the way it faces and how far out it is."""
    found = []
    for part in re.split(r"(?m)^// brush \d+ *\n", text)[1:]:
        planes, textures = [], []
        for line in part.splitlines():
            m = FACE.match(line)
            if m:
                a, b, c = (tuple(float(m[i + k]) for k in range(3)) for i in (1, 4, 7))
                out = cross(minus(a, b), minus(c, b))  # points away from the block
                planes.append((out, dot(out, a)))
                textures.append(m[10])
        if planes:  # or it's a painted sheet, not a block
            found.append((planes, textures))
    return found


@lru_cache(maxsize=None)
def blocks_of(entity_text):
    """Each block as (corners, textures). The file only stores the sides, so find where they meet."""
    found = []
    for planes, textures in sides_of(entity_text):
        corners = set()
        limits = [(*n, d + 1e-3 * dot(n, n) ** 0.5) for n, d in planes]
        for (n1, d1), (n2, d2), (n3, d3) in combinations(planes, 3):
            u = cross(n2, n3)
            size = dot(n1, u)
            if size:
                v, w = cross(n3, n1), cross(n1, n2)
                x, y, z = ((d1 * u[k] + d2 * v[k] + d3 * w[k]) / size for k in (0, 1, 2))
                for a, b, c, far in limits:
                    if a * x + b * y + c * z > far:
                        break
                else:
                    corners.add((round(x, 3) + 0.0, round(y, 3) + 0.0, round(z, 3) + 0.0))
        found.append((corners, textures))
    return found


def sheets_of(text):
    """Each sheet as (texture, rows of points). A point is (x, y, z, across, down), in whole copies of the picture."""
    found = []
    for part in re.split(r"(?m)^// brush \d+ *\n", text)[1:]:
        m = SHEET.search(part)
        if m:
            points, n = [tuple(map(float, p)) for p in SPOT.findall(part)], int(m[3])
            points = [(*p[:3], p[3] / COPY / 16, p[4] / COPY / 16) for p in points]
            found.append((m[1], [points[k:k + n] for k in range(0, len(points), n)]))
    return found


def goes_through(planes, p, way, low, high):
    """Whether the line p + t * way, from t = low to high, goes through a block."""
    for out, far in planes:
        a, b = dot(out, way), far - dot(out, p)
        if abs(a) < 1e-9:
            if b < 0:
                return False
        elif a > 0:
            high = min(high, b / a)
        else:
            low = max(low, b / a)
        if low > high:
            return False
    return True


def bounds(corners):
    """(x1, y1, z1, x2, y2, z2) around some corners."""
    return tuple(f(c[k] for c in corners) for f in (min, max) for k in range(3))


def minus(a, b):
    return a[0] - b[0], a[1] - b[1], a[2] - b[2]


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]  # written out: this runs millions of times


def cross(a, b):
    return a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]
