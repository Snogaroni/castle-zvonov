"""Finds holes you can see the sky through: faces that aren't drawn, but that a player could see.

Faces that lie against other stone are painted with caulk, which the game doesn't draw. That's fine until something opens up in front
of one. The gates don't count as cover, because they open. greybox.py runs this on every map it makes.
"""
from collections import defaultdict
from math import atan2, dist, floor

import castle as C
import layout as L
import mapfile as M

CELL, EYE, FAR = 96, 60, 2  # FAR: how many squares of 256 away somebody may stand
TINY = 1                    # square inches. Smaller leftovers are only rounding


def _cut(poly, n):
    """A flat shape in two: what's outside a plane, and what's inside it."""
    side = [n[0] * p[0] + n[1] * p[1] + n[2] * p[2] - n[3] - .02 for p in poly]
    if max(side) <= 0:
        return None, poly
    if min(side) >= 0:
        return poly, None
    out, kept = [], []
    for k, p in enumerate(poly):
        q, s, t = poly[(k + 1) % len(poly)], side[k], side[(k + 1) % len(poly)]
        if s >= 0:
            out.append(p)
        if s <= 0:
            kept.append(p)
        if s * t < 0:
            u = s / (s - t)
            m = tuple(p[j] + (q[j] - p[j]) * u for j in range(3))
            out.append(m)
            kept.append(m)
    return out, kept


def _area(poly):
    total = (0, 0, 0)
    for a, b in zip(poly[1:], poly[2:]):
        c = M.cross(M.minus(a, poly[0]), M.minus(b, poly[0]))
        total = tuple(t + x for t, x in zip(total, c))
    return M.dot(total, total) ** .5 / 2


def _middle(points):
    return tuple(sum(p[k] for p in points) / len(points) for k in range(3))


def _eyes():
    """Where a player's eyes can be: all over the floors, and on every stair."""
    for fs in L.FLOOR_SLABS:
        xs, ys = zip(*fs.poly)
        for i in range(int((max(xs) - min(xs) - 10) // 56) + 1):
            for j in range(int((max(ys) - min(ys) - 10) // 56) + 1):
                x, y = min(xs) + 10 + 56 * i, min(ys) + 10 + 56 * j
                if C.inside(x, y, fs.poly):
                    yield x, y, fs.z + EYE
    for st in L.STAIRS:
        for k in range(6):
            u = (k + .5) / 6
            z = st.z_from + (st.z_to - st.z_from) * u + EYE
            along = u if st.dir in "NE" else 1 - u
            yield ((st.x1 + st.x2) / 2, st.y1 + (st.y2 - st.y1) * along, z) if st.dir in "NS" else (st.x1 + (st.x2 - st.x1) * along, (st.y1 + st.y2) / 2, z)
    for st in L.WINDERS:
        for poly, z in st.treads():
            yield (*(sum(p[k] for p in poly) / len(poly) for k in (0, 1)), z + EYE)


def find(world, hidden, unseen):
    """[(square inches, the middle of it, its box, where it's seen from)] for the world's text."""
    blocks, grid = [], defaultdict(list)
    for (planes, paints), (corners, _) in zip(M.sides_of(world), M.blocks_of(world)):
        if set(paints) - unseen and len(corners) > 3:
            long = [M.dot(n, n) ** .5 for n, _ in planes]
            blocks.append(([(n[0] / k, n[1] / k, n[2] / k, d / k) for (n, d), k in zip(planes, long)], paints, corners, M.bounds(corners)))
    squares = lambda b: [(x, y) for x in range(floor(b[0] / CELL), floor(b[3] / CELL) + 1) for y in range(floor(b[1] / CELL), floor(b[4] / CELL) + 1)]
    for i, b in enumerate(blocks):
        for at in squares(b[3]):
            grid[at].append(i)

    def near(b):
        return {i for at in squares(b) for i in grid[at] if all(blocks[i][3][k] <= b[k + 3] + .1 and blocks[i][3][k + 3] >= b[k] - .1 for k in range(3))}

    def blocked(a, b):
        steps, way, done = int(dist(a, b) / 24) + 1, M.minus(b, a), set()
        lo, hi = [min(a[k], b[k]) for k in range(3)], [max(a[k], b[k]) for k in range(3)]
        for at in dict.fromkeys((floor((a[0] + way[0] * k / steps) / CELL), floor((a[1] + way[1] * k / steps) / CELL)) for k in range(steps + 1)):
            for i in grid[at]:
                box = blocks[i][3]
                if i in done or any(box[k] > hi[k] or box[k + 3] < lo[k] for k in range(3)):
                    continue
                done.add(i)
                t1, t2 = 1e-4, .999
                for nx, ny, nz, far in blocks[i][0]:
                    s, r = nx * way[0] + ny * way[1] + nz * way[2], far - nx * a[0] - ny * a[1] - nz * a[2]
                    if abs(s) < 1e-9:
                        if r < 0:
                            break
                    elif s > 0:
                        t2 = min(t2, r / s)
                    else:
                        t1 = max(t1, r / s)
                    if t1 >= t2:
                        break
                else:
                    return True
        return False

    eyes = defaultdict(list)
    for e in _eyes():
        if not any(all(n[0] * e[0] + n[1] * e[1] + n[2] * e[2] <= n[3] for n in blocks[i][0]) for i in near((*e, *e))):
            eyes[floor(e[0] / 256), floor(e[1] / 256)].append(e)

    def seen_from(piece, n):
        """Somewhere a player can see this from, if there is anywhere."""
        mid = _middle(piece)
        cx, cy = floor(mid[0] / 256), floor(mid[1] / 256)
        look = sorted((dist(e, mid), e) for x in range(cx - FAR, cx + FAR + 1) for y in range(cy - FAR, cy + FAR + 1) for e in eyes[x, y] if M.dot(M.minus(e, mid), n) > 1)
        corners = [tuple(mid[k] + (p[k] - mid[k]) * .7 for k in range(3)) for p in piece[:4]] if _area(piece) > 400 else []
        return next((e for spot in (mid, *corners) for _, e in look[:50] + look[50::9] if not blocked(spot, e)), None)

    found = []
    for i, (planes, paints, corners, _) in enumerate(blocks):
        for (nx, ny, nz, far), paint in zip(planes, paints):
            face = [p for p in corners if abs(p[0] * nx + p[1] * ny + p[2] * nz - far) < .05] if paint == hidden else ()
            if len(face) < 3:
                continue
            n, mid = (nx, ny, nz), _middle(face)
            u = M.minus(face[0], mid)
            v = M.cross(n, u)
            face.sort(key=lambda p: atan2(M.dot(M.minus(p, mid), v), M.dot(M.minus(p, mid), u)))
            left = [[tuple(p[k] + n[k] * .4 for k in range(3)) for p in face]]
            for j in near(M.bounds(left[0])) - {i}:  # take away what the blocks in front of it cover
                after = []
                for piece in left:
                    rest, off = piece, []
                    for plane in blocks[j][0]:
                        out, rest = _cut(rest, plane)
                        if out:
                            off.append(out)
                        if not rest:
                            break
                    after += off if rest else [piece]
                left = [p for p in after if _area(p) > TINY]
                if not left:
                    break
            spots = [(piece, seen_from(piece, n)) for piece in sorted(left, key=_area, reverse=True)[:12]]
            spots = [(piece, e) for piece, e in spots if e]
            if spots:
                found.append((sum(_area(p) for p, _ in spots), _middle(spots[0][0]), M.bounds(face), spots[0][1]))
    return sorted(found, reverse=True)


def check(world, hidden, unseen):
    spot = lambda p: "({:.0f}, {:.0f}, {:.0f})".format(*p)
    return [f"a hole: {size:.0f} square inches at {spot(mid)} isn't drawn, and you can see it from {spot(eye)}" for size, mid, _, eye in find(world, hidden, unseen)]
