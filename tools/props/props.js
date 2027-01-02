// The shapes: everything in the South Gate Yard that used to be made of boxes. In inches: x is its front, y its left, z up.
// A prop is some lumps. A lump is clay, or a skin made by hand (straw, a feather, an awning). Every shape says what it's made of: see skin.js
const lots = seed => () => { seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const X3 = [[1, 0, 0], [0, 1, 0], [0, 0, 1]], rad = Math.PI / 180;
const spin = (yaw = 0, pitch = 0, roll = 0) => {  // the three directions of something turned: pitch tips its front down, roll tips it onto its right side
  const [cy, sy, cp, sp, cr, sr] = [yaw, pitch, roll].flatMap(a => [Math.cos(a * rad), Math.sin(a * rad)]);
  return [[cy * cp, sy * cp, -sp], [cy * sp * sr - sy * cr, sy * sp * sr + cy * cr, cp * sr], [cy * sp * cr + sy * sr, sy * sp * cr - cy * sr, cp * cr]];
};

class Lump extends Clay {
  constructor(tag) { super(); this.tag = tag; }
  of(tag) { this.tag = tag; return this; }
  put(s, k = .1) { super.put(s, k); this.ops.at(-1)[8] = s.tag || this.tag; return this; }
  add(s, k) { this.fine = true; this.put(s, k); this.fine = false; return this; }        // detail, only in the picture
  nick(s, k) { this.fine = true; this.cut(s, k); this.fine = false; return this; }
  plain() { const c = new Lump(this.tag); c.ops = this.ops.filter(o => !o[7]); return c; }
}
const madeOf = (local, p, fallback = null) => { let best = 1e9, tag = null; for (const o of local.ops) if (o[0] === 0 && o[8]) { const v = o[1](...p); if (v < best) { best = v; tag = o[8]; } } return tag || fallback; };

// --- More shapes ----------------------------------------------------------------------------------
function flatShape(poly) {  // how far a flat spot is from an outline
  const n = poly.length; return (x, y) => { let d = 1e9, s = 1; for (let i = 0, j = n - 1; i < n; j = i++) { const [ax, ay] = poly[i], [bx, by] = poly[j], ex = bx - ax, ey = by - ay, wx = x - ax, wy = y - ay, t = clamp((wx * ex + wy * ey) / (ex * ex + ey * ey || 1e-9)); d = Math.min(d, (wx - ex * t) ** 2 + (wy - ey * t) ** 2); const a = y >= ay, b = y < by, c = ex * wy > ey * wx; if (a && b && c || !a && !b && !c) s = -s; } return s * Math.sqrt(d); };
}
const local = (c, F) => F ? (x, y, z) => { const v = [x - c[0], y - c[1], z - c[2]]; return [dot(v, F[0]), dot(v, F[1]), dot(v, F[2])]; } : (x, y, z) => [x - c[0], y - c[1], z - c[2]];
function lathe(c, poly, round = .1, F, wave) {  // an outline of (how far out, how high), turned on a wheel
  const f = flatShape(poly), to = local(c, F), r = Math.max(...poly.map(p => Math.hypot(...p))) + .8; return { c, r, f(x, y, z) { const [a, b, h] = to(x, y, z), q = Math.hypot(a, b); return f(q, h) - round + (wave ? wave(Math.atan2(b, a), h, q) : 0); } };
}
function wood(a, b, wide, thick, { up = [0, 0, 1], seed = 1, round = .35, worn = .16, hue } = {}) {  // a sawn plank or beam. up: the way its thin side points
  const c = plus(plus(a, b, 1), [0, 0, 0]).map(v => v / 2), A = unit(less(b, a)), S = unit(cross(up, A)), F = [A, S, cross(A, S)], h = [size(less(b, a)) / 2, wide / 2, thick / 2], q = brick(c, h, round, F), to = local(c, F);
  return { c, r: q.r + .3, tag: { stuff: 'wood', F, seed, hue }, f(x, y, z) { const [s, u, v] = to(x, y, z), chip = ramp(.25, .75, noise(s * .45 + seed, u * .8, v * .8)) * ramp(.9, .2, h[1] - Math.abs(u)) * ramp(.9, .2, h[2] - Math.abs(v)) * .35; return q.f(x, y, z) + worn * noise(s * .13 + seed * 3, u * .35, v * .35) + chip; } };
}
function pole(a, b, r1, r2 = r1, { seed = 1, hue } = {}) { const q = stick(a, b, r1, r2), A = unit(less(b, a)), F = frame(A, Math.abs(A[2]) > .9 ? [1, 0, 0] : [0, 0, 1]), to = local(a, F); return { ...q, r: q.r + .4, tag: { stuff: 'wood', F, seed, hue }, f(x, y, z) { const [s, u, v] = to(x, y, z); return q.f(x, y, z) + .14 * noise(s * .16 + seed * 5, u * .6, v * .6) * r1; } }; }
function cord(line, r, lay = 4.6) {  // rope: [the plain shape, the same with its three twisted strands]
  const S = []; let u = null, far = 0; for (let i = 0; i < line.length - 1; i++) { const a = line[i], w = less(line[i + 1], a), L = size(w), d = unit(w); u = u ? unit(plus(u, d, -dot(u, d))) : unit(cross(d, Math.abs(d[2]) < .9 ? [0, 0, 1] : [1, 0, 0])); S.push([a, d, L, u, cross(d, u), far]); far += L; }
  const mid = line.reduce((p, q) => plus(p, q), [0, 0, 0]).map(v => v / line.length), R = Math.max(...line.map(p => size(less(p, mid)))) + r * 1.4, tag = { stuff: 'rope' };
  const f = lobes => (x, y, z) => { let best = 1e9, at; for (const s of S) { const p = [x - s[0][0], y - s[0][1], z - s[0][2]], h = clamp(dot(p, s[1]), 0, s[2]), o = plus(p, s[1], -h), d = size(o); if (d < best) { best = d; at = [s, h, o]; } } if (!lobes) return best - r * .93; const [s, h, o] = at, a = Math.atan2(dot(o, s[4]), dot(o, s[3])); return (best - r * (.86 + .2 * Math.abs(Math.cos(1.5 * a - (s[5] + h) * Math.PI / (lay * r * .7))))) * .75; };
  return [{ c: mid, r: R, f: f(false), tag }, { c: mid, r: R, f: f(true), tag }];
}
const tie = (clay, line, r, lay) => { const [a, b] = cord(line, r, lay); clay.put(a, .05); clay.add(b, .05); return clay; };
const loop = (c, n, rx, ry = rx, turns = 1, rise = .9, seed = 1, N = 22) => { const F = frame(n, [1, 0, 0]), out = []; for (let i = 0; i <= N * turns; i++) { const a = i / N * 2 * Math.PI, w = .18 * noise(Math.cos(a) * 1.5, Math.sin(a) * 1.5, seed + i / N); out.push(plus(plus(plus(c, F[1], Math.cos(a) * (ry + w)), F[2], Math.sin(a) * (rx + w)), F[0], rise * (i / N - turns / 2) + w)); } return out; };
const stitches = (clay, line, long = .62, r = .085) => { for (let i = 0; i < line.length - 1; i++) { const a = line[i], b = line[i + 1], m = a.map((v, k) => (v + b[k]) / 2), d = unit(less(b, a)), n = unit(clay.slope(m, .3)), s = unit(cross(n, d)), p = clay.lay(plus(plus(m, s, long / 2), n, 1.5), n.map(v => -v)), q = clay.lay(plus(plus(m, s, -long / 2), n, 1.5), n.map(v => -v)); clay.add({ ...stick(p, q, r), tag: { stuff: 'thread' } }, .05); } return clay; };

// --- Skins made by hand: {P, T, N or none, uv: where in a swatch, both: seen from both sides, tag} ---------
// Straw is long thin spikes that share one painted swatch
function straw(tufts, seed = 1) {  // tufts: [from, way, how many, how long, how wide it spreads, how far from the middle they start]
  const rnd = lots(seed), P = [], T = [], N = [], uv = [];
  for (const [from, way, n, long, wide, r = .8] of tufts) { const F = frame(way, Math.abs(way[2]) > .9 ? [1, 0, 0] : [0, 0, 1]); for (let i = 0; i < n; i++) {
    const a = rnd() * 2 * Math.PI, q = Math.sqrt(rnd()), lean = q * wide * (.6 + .8 * rnd()), out = plus([F[1][0] * Math.cos(a), F[1][1] * Math.cos(a), F[1][2] * Math.cos(a)], F[2], Math.sin(a)), L = long * (.45 + .75 * rnd()), d = unit(plus(plus(F[0], out, lean), [rnd() - .5, rnd() - .5, rnd() - .5], .25)), p0 = plus(plus(from, out, r * q), F[0], -.6), droop = -.05 * L * rnd() * (1 - Math.abs(d[2]) * .6), p1 = plus(plus(p0, d, L * .55), [0, 0, droop]), p2 = plus(plus(p0, d, L), [rnd() - .5, rnd() - .5, droop * 3.4 + (rnd() - .5)], .8 + L * .04), w = .11 + .08 * rnd(), G = frame(d, [.3, .2, 1]), at = P.length, col = rnd() * .93;
    for (const [p, k, v] of [[p0, 1, 0], [p1, .85, .55]]) for (let j = 0; j < 3; j++) { const t = j * 2.0944, o = plus([G[1][0] * Math.cos(t), G[1][1] * Math.cos(t), G[1][2] * Math.cos(t)], G[2], Math.sin(t)); P.push(plus(p, o, w * k)); N.push(o); uv.push([col + .06 * (j / 3), v]); } P.push(p2); N.push(G[0]); uv.push([col + .03, 1]);
    for (let j = 0; j < 3; j++) { const k = (j + 1) % 3; T.push([at + j, at + k, at + 3 + k], [at + j, at + 3 + k, at + 3 + j], [at + 3 + j, at + 3 + k, at + 6]); }
  } }
  return { P, T, N, uv, swatch: 'straw' };
}
function sheet(f, nu, nv, tag) {  // cloth over f(u, v), seen from both sides
  const P = [], T = [], uv = [];
  for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { P.push(f(i / nu, j / nv)); uv.push([i / nu, j / nv]); }
  for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = j * (nu + 1) + i, b = a + 1, c = a + nu + 1, d = c + 1; (i + j) % 2 ? T.push([a, d, b], [a, c, d]) : T.push([a, c, b], [b, c, d]); }
  const N = P.map(() => [0, 0, 0]); for (const t of T) { const n = cross(less(P[t[1]], P[t[0]]), less(P[t[2]], P[t[0]])); t.forEach(v => N[v] = plus(N[v], n)); }
  let wIn = 0, hIn = 0;
  for (let i = 0; i < nu; i++) wIn += size(less(f((i + 1) / nu, .5), f(i / nu, .5)));
  for (let j = 0; j < nv; j++) hIn += size(less(f(.5, (j + 1) / nv), f(.5, j / nv)));
  return { P, T, N: N.map(unit), uv, grid: [nu, nv], f, sizeIn: [wIn, hIn], both: true, tag };
}

// --- The guards' training corner --------------------------------------------------------------------
const SACK = { stuff: 'sack' };
function gathers(z0, wide, amp, n, seed) { return (a, z) => { const q = Math.abs(z - z0), k = Math.exp(-q / wide) * ramp(0, .8, q + .25); return k * amp * (.65 * Math.sin(n * a + 2.2 * noise(Math.cos(a) * 1.3, Math.sin(a) * 1.3, seed + z * .1)) + .6 * noise(Math.cos(a) * n * .42, Math.sin(a) * n * .42, seed + z * .07)); }; }
function sackHead(c, z0, seed) {  // a stuffed sack for a head. z0: where it's tied
  const g = gathers(z0, 2.1, .75, 11, seed), q = gathers(z0 + 15.4, 1.6, .6, 9, seed + 4), rows = [[-1.6, 3.5, 3.3, 3.6, 3.5], [0, 2.3, 2.3, 2.4, 2.4], [1.4, 4.3, 3.7, 4.3, 4.1], [4, 6.1, 5.5, 5.7, 5.5], [7.6, 6.6, 6.2, 6.1, 6.3], [11, 6.2, 6.1, 5.8, 6], [13.6, 4.6, 4.8, 4.6, 4.6], [15.4, 1.9, 1.9, 1.9, 1.9], [16.8, 2.6, 2.4, 2.7, 2.5]].map(([z, ...r]) => [z0 + z, ...r, .25, 0]);
  const head = new Column(rows); c.put({ ...head.solid((a, z) => g(a, z) + q(a, z) + .34 * noise(Math.cos(a) * 2.2 + seed, Math.sin(a) * 2.2, z * .3) + .12 * noise(Math.cos(a) * 6, Math.sin(a) * 6, z * .9)), tag: { stuff: 'sack', face: z0 } }, 1.2);
  tie(c, loop([.1, 0, z0], [.06, .03, 1], 2.45, 2.55, 2, 1.1, seed), .36); tie(c, [[2.4, -.6, z0 + .2], [3.3, -.9, z0 - .9], [3.5, -1.1, z0 - 3.2], [3.3, -.9, z0 - 5]], .3); tie(c, [[2.5, -.2, z0 - .1], [3.5, .3, z0 - 1.1], [3.9, .5, z0 - 2.6]], .3); c.put({ ...ball([2.7, -.4, z0], .62), tag: { stuff: 'rope' } }, .2);
  tie(c, loop([.1, 0, z0 + 15.4], [0, 0, 1], 1.95, 1.95, 2, .6, seed + 2, 16), .24);
  const mouth = []; for (let i = 0; i <= 9; i++) { const y = -2.7 + .6 * i, z = z0 + 4.15 + .16 * (y * y - 3) * .5 + .22 * noise(i * .8, seed, 0); mouth.push(c.land([12, y, z], [-1, 0, 0])); } const mSegs = []; for (let i = 0; i < 9; i++) mSegs.push(stick(mouth[i], mouth[i + 1], .14).f); c.nick({ ...stick(mouth[0], mouth[9], .01), r: 6, f: (x, y, z) => { let d = 9; for (let i = 0; i < 9; i++) d = Math.min(d, mSegs[i](x, y, z)); return d; } }, .1); stitches(c, mouth, 1.15, .1);
  return c;
}
function stand(c) {  // what holds a dummy up: two beams crossed on the ground, a post, and four braces
  c.put(wood([0, -17, 1.6], [0, 17, 1.7], 4.2, 3.2, { seed: 3 })); c.put(wood([-15, 0, 1.5], [16, .3, 1.6], 4, 3, { seed: 4 })); c.put(pole([0, 0, 1], [.3, .2, 62], 2.05, 1.8, { seed: 5 }), .2);
  for (const [x, y, s] of [[0, 12.5, 6], [0, -12.5, 7], [11.5, 0, 8], [-11, 0, 9]]) c.put(pole([x, y, 2.6], [x * .08, y * .08, 15.5], 1.15, 1.05, { seed: s })); return c;
}
function stuffed(headless) {  // the body: a tunic of sackcloth full of straw, tied at the neck, the waist, and both wrists
  const seed = headless ? 17 : 5, c = new Lump({ stuff: 'sack', mark: headless ? 'cut' : 'bell', patch: headless ? [[9, 4, 26], 3.1, 2.6] : [[9, -6.6, 27.5], 2.7, 3.2] }), w = gathers(35, 2.7, 1.05, 15, seed), n = gathers(56, 3.2, 1.15, 12, seed + 1), h = gathers(18.2, 2.2, .9, 13, seed + 2), lean = headless ? -.5 : .5;
  const body = new Column([[15.2, 7.4, 7, 9.6, 9.4, 0, 0], [16.8, 6.6, 6.2, 8.4, 8.5, 0, 0], [18.2, 5.6, 5.4, 7.4, 7.3, 0, 0], [20.5, 8, 7.4, 10.4, 10, .3, lean], [26.5, 10, 8.6, 12.6, 12.9, .6, lean * 1.5], [31, 9, 8, 11.4, 11.6, .4, lean], [35, 6.3, 6, 9.1, 9, .1, 0], [38, 8.1, 7.2, 11, 11.2, .1, 0], [43.5, 9, 7.9, 12.2, 12.4, .2, 0], [48.5, 8, 7.2, 11.9, 11.9, 0, 0], [52, 5.6, 5.5, 9, 8.8, 0, 0], [54.4, 3.5, 3.4, 4.6, 4.5, 0, 0], [56, 2.5, 2.5, 2.7, 2.7, 0, 0], [57.6, 3.6, 3.4, 3.9, 3.8, 0, 0]]);
  c.put(body.solid((a, z) => w(a, z) + n(a, z) + h(a, z) + .62 * noise(Math.cos(a) * 1.9 + seed, Math.sin(a) * 1.9, z * .17) + .22 * noise(Math.cos(a) * 5, Math.sin(a) * 5, z * .5 + seed), .8));
  for (const s of [-1, 1]) {
    c.chain([[0, s * 7.5, 49.6], [.3, s * 13.5, 48.5], [.4, s * 18.4, 47.2], [.3, s * 21.4, 47.2], [.2, s * 22.6, 47.3], [.2, s * 24.2, 47.3]], [4.7, 4.3, 4, 2.9, 1.9, 2.7], 2.4);
    c.press((x, y, z) => { const t = Math.atan2(z - 47.6, x), q = Math.abs(Math.abs(y) - 22.5), e = ramp(25, 21, Math.abs(y)) * ramp(8.5, 11.5, Math.abs(y)); return e * (.5 * Math.exp(-q / 2.4) * Math.sin(8 * t + s + y * .3) + .34 * noise(y * .55 + seed * s, Math.cos(t) * 1.6, Math.sin(t) * 1.6) + .22 * Math.sin(y * 1.5 + 2 * Math.cos(t + 1)) * ramp(14, 9, Math.abs(y))); }, [0, s * 16.5, 48], 11);
    tie(c, loop([.2, s * 22.6, 47.3], [0, 1, 0], 2, 2, 2, 1, seed + s, 16), .32);
    const seam = []; for (let i = 0; i <= 12; i++) { const a = -1.15 + i * .2; seam.push(c.land([Math.cos(a) * 14, s * (9.9 - .25 * i * .2), 48.6 + Math.sin(a) * 14], [-Math.cos(a), 0, -Math.sin(a)])); } stitches(c, seam, .8);
  }
  tie(c, loop([.1, 0, 35], [.03, -.05, 1], 6.5, 9.4, 2, 1.5, seed), .5); tie(c, [[6.3, 2.6, 35.3], [7.9, 3, 34], [9.4, 3.3, 30.8], [9.9, 3.1, 27]], .42); tie(c, [[6.3, 2.2, 34.8], [7.9, 1.8, 33.6], [9.5, 1.3, 30], [10, 1.5, 28.2]], .42); c.put({ ...ball([6.9, 2.4, 35.1], .95), tag: { stuff: 'rope' } }, .3);
  tie(c, loop([0, 0, 18.2], [0, .04, 1], 5.7, 7.5, 1, .5, seed + 3), .4);
  const [m, a, b] = c.tag.patch, face = (y, z) => c.land([20, y, z], [-1, 0, 0]), edge = []; for (const [p, q] of [[-1, -1], [1, -1], [1, 1], [-1, 1], [-1, -1]]) edge.push([m[1] + p * a, m[2] + q * b]); const ring = []; for (let i = 0; i < 4; i++) for (let k = 0; k < 7; k++) ring.push(face(mix(edge[i][0], edge[i + 1][0], k / 7), mix(edge[i][1], edge[i + 1][1], k / 7)));
  c.fine = true; c.press((x, y, z) => x > 2 ? .13 * ramp(.12, -.05, Math.max(Math.abs(y - m[1]) - a, Math.abs(z - m[2]) - b) + .15 * noise(y * 1.3, z * 1.3, 4)) : 0, m, a + b + 3); c.fine = false; stitches(c, [...ring, ring[0]], .7, .09);
  if (headless) for (const [y, z, l, t] of [[-4, 44, 5.5, 1.1], [3.5, 40.5, 4, 1.9], [-1.5, 24, 4.5, 1.35]]) { const p = face(y - Math.cos(t) * l / 2, z - Math.sin(t) * l / 2), q = face(y + Math.cos(t) * l / 2, z + Math.sin(t) * l / 2), mid = face(y, z); c.cut({ ...egg(mid, [1.5, l / 2, .42], [X3[0], unit(less(q, p)), cross(X3[0], unit(less(q, p)))]) }, .35); }
  return c;
}
const HAT = [[0, 8.9], [2.2, 8.7], [4.4, 7.5], [5.9, 5.1], [6.5, 2.2], [6.7, .9], [7.6, .15], [9.9, -1.5], [9.7, -1.95], [7.3, -.55], [6.2, -.1], [0, .3]];
function kettle() {  // an iron hat with a brim. It has been hit a lot
  const c = new Lump({ stuff: 'steel' }); c.put(lathe([0, 0, 0], HAT, .12, null, (a, h) => .1 * noise(Math.cos(a) * 2, Math.sin(a) * 2, h * .3) + (h < 0 ? .18 * Math.sin(2 * a + 1) * .5 : 0)));
  for (const [p, r, k] of [[[5, 3.6, 5.6], 3, .5], [[6.2, -2.8, 3.4], 2.2, .36], [[-3, 5.4, 5], 3.4, .4], [[9, 2.4, -.8], 2, .16]]) c.press((x, y, z) => -k * ramp(r, 0, Math.hypot(x - p[0], y - p[1], z - p[2])), p, r);
  c.add({ c: [0, 0, 4], r: 11, f: (x, y, z) => Math.max(Math.abs(y) - .22, 1.2 - z, Math.abs(c.ops[0][1](x, y, z)) - .16) }, .15); c.add(hoop([0, 0, 1.35], [0, 0, 1], 6.72, .17), .1);
  for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6 + .2; c.add(ball([Math.cos(a) * 6.95, Math.sin(a) * 6.95, 1.35], .24), .05); } for (let i = 0; i < 9; i++) { const a = i * 2.1, h = 2.5 + (i * 1.7) % 5; c.nick(stick([Math.cos(a) * 6.8, Math.sin(a) * 6.8, h], [Math.cos(a + .3) * 6.7, Math.sin(a + .3) * 6.7, h + .7], .07), .05); }
  return c;
}
function sword() {  // origin at its tip, standing point down
  const c = new Lump({ stuff: 'steel' }), out = flatShape([[0, 0], [1.1, 2.6], [1.25, 8], [1.45, 32], [-1.45, 32], [-1.25, 8], [-1.1, 2.6]]); c.put({ c: [0, 0, 16], r: 17, f: (x, y, z) => Math.max(out(y, z), Math.abs(x) - .1 - .22 * clamp(1.45 - Math.abs(y)) + .09 * ramp(.5, .2, Math.abs(y)) * ramp(6, 10, z)) * .8 });
  c.of({ stuff: 'iron' }); c.chain([[0, -5.6, 31.4], [0, -2.5, 32.4], [0, 2.5, 32.4], [0, 5.6, 31.4]], [.62, .5, .5, .62], .2); c.put(lathe([0, 0, 42.2], [[0, 1.3], [1.5, .9], [1.5, -.9], [0, -1.3]], .15, [X3[2], X3[1], X3[0]])); c.of({ stuff: 'leather' }); c.put(egg([0, 0, 37], [.62, .74, 4.9]), .1); tie(c, Array.from({ length: 44 }, (_, i) => [Math.cos(i * .9) * .68, Math.sin(i * .9) * .76, 33.4 + i * .17]), .12, 8); return c;
}
function hungSack() {  // what swings round and hits you. It hangs from the top of its rope
  const c = new Lump({ stuff: 'sack', patch: [[7, 1.5, -24.5], 2.4, 2.1], mark: 'dust' }), g = gathers(-11.4, 2.6, 1, 12, 3), q = new Column([[-30.6, 2.6, 2.6, 2.8, 2.6, 0, 0], [-29.6, 4.9, 4.8, 5.1, 4.9, 0, .1], [-26.8, 6.7, 6.6, 7, 6.8, .2, .2], [-23.2, 7, 6.7, 7.1, 7, .2, .1], [-18.6, 5.7, 5.5, 5.9, 5.6, .1, 0], [-14.4, 3.9, 3.8, 4, 3.9, 0, 0], [-11.4, 1.7, 1.7, 1.8, 1.7, 0, 0], [-9.4, 2.9, 2.8, 3.1, 2.8, 0, 0], [-8.3, 3.3, 3, 3.5, 3.1, 0, 0]]);
  c.put(q.solid((a, z) => g(a, z) * (z > -11.4 ? .8 : 1) + .5 * noise(Math.cos(a) * 1.8, Math.sin(a) * 1.8, z * .2) + .18 * noise(Math.cos(a) * 5, Math.sin(a) * 5, z * .6), .8)); tie(c, loop([0, 0, -11.4], [0, .05, 1], 1.95, 1.95, 3, 1.6, 2, 16), .36); tie(c, [[0, 0, -8.6], [.1, .05, -5], [0, 0, 0]], .5); tie(c, [[0, 0, -9.4], [1.6, .6, -9.8], [2, .4, -11]], .42); tie(c, loop([0, 0, .6], [1, 0, 0], 2.6, 2.6, 2, 1, 4, 18), .5);
  const seam = []; for (let i = 0; i <= 20; i++) seam.push(c.land([-1.2 + .3 * Math.sin(i), 14, -14 - .78 * i], [0, -1, 0])); stitches(c, seam, .9); const [m, a, b] = c.tag.patch, face = (y, z) => c.land([20, y, z], [-1, 0, 0]), ring = []; for (let i = 0; i < 26; i++) { const t = i / 25 * 2 * Math.PI, k = 1 / Math.max(Math.abs(Math.cos(t)), Math.abs(Math.sin(t))) ** .8; ring.push(face(m[1] + Math.cos(t) * a * k, m[2] + Math.sin(t) * b * k)); } c.fine = true; c.press((x, y, z) => x > 2 ? .14 * ramp(.12, -.05, Math.max(Math.abs(y - m[1]) - a, Math.abs(z - m[2]) - b)) : 0, m, 6); c.fine = false; stitches(c, ring, .7, .09); return c;
}

// --- Shields ---------------------------------------------------------------------------------------
// The point is at the bottom, and its back is against the wall. Bent wood with an iron rim, painted once
const HEATER = (() => { const L = [], R = [], n = 16; for (let i = 0; i <= n; i++) { const t = i / n, z = 24 * t, y = 13 * Math.sin(Math.acos(clamp(1 - t)) ) ** .82; R.push([y, z]); } for (let i = 1; i <= 3; i++) R.push([13 + .05 * i, 24 + 4.2 * i]); R.forEach(([y, z]) => L.unshift([-y, z])); return [...R, [7, 37.5], [0, 37.9], [-7, 37.5], ...L.slice(0, -1)]; })();
const BEND = y => y * y / 46;   // how far its sides bend back to the wall
function heater(field, sign, seed) {
  const c = new Lump({ stuff: 'painted', field, sign, seed }), out = flatShape(HEATER), deep = (x, y) => x - 4.9 + BEND(y); c.put({ c: [2.5, 0, 19], r: 25, f: (x, y, z) => { const e = Math.max(out(y, z), Math.abs(deep(x, y)) - .48), rough = .1 * noise(y * .3, z * .3, seed); return (e + rough) * .8; } });
  c.put({ c: [2.5, 0, 19], r: 25, tag: { stuff: 'iron' }, f: (x, y, z) => { const o = out(y, z); return Math.max(Math.abs(o + .75) - .85, Math.abs(deep(x, y)) - .72 - .1 * noise(y, z, seed)) * .8; } }, .12);
  const rnd = lots(seed * 77); for (let i = 0; i < 22; i++) { const [y, z] = HEATER[Math.floor(i / 22 * HEATER.length)]; const k = 1 - .9 / Math.hypot(y, z - 20); c.add({ ...ball([5.55 - BEND(y * k), y * k, 20 + (z - 20) * k], .32), tag: { stuff: 'iron' } }, .05); }
  for (const s of [-1, 1]) for (const z of [15, 27]) c.add({ ...ball([5.5 - BEND(5), s * 5, z], .5), tag: { stuff: 'iron' } }, .05);
  for (let i = 0; i < 11; i++) { const y = (rnd() - .5) * 19, z = 9 + rnd() * 26, t = -.5 - rnd() * 1.6, l = 1.5 + rnd() * 4.5, a = [5.45 - BEND(y), y, z], b = [5.45 - BEND(y + Math.cos(t) * l), y + Math.cos(t) * l, z + Math.sin(t) * l]; c.nick(stick(a, b, .14 + .1 * rnd(), .04), .05); } // where it was hit
  for (let i = 0; i < 2; i++) { const k = 6 + Math.floor(rnd() * 24), [y, z] = HEATER[k % HEATER.length]; c.cut(egg([5 - BEND(y), y, z], [1.6, .9 + rnd() * .8, .5 + .4 * rnd()]), .2); } return c;
}

// --- The stalls ------------------------------------------------------------------------------------
function stall() {  // posts, rails, and a counter of old planks. 0 is the wall behind it
  const c = new Lump(); let s = 11; for (const [x, h] of [[8, 107], [80, 85]]) for (const y of [-54, 54]) c.put(pole([x + (y > 0 ? .6 : 0), y, 0], [x, y * .993, h], 2.7, 2.1, { seed: s++ }));
  c.put(pole([80.4, -60, 82.6], [80, 60, 83.2], 1.9, 1.6, { seed: 21 })); c.put(pole([8, -60, 105], [8.3, 60, 104.6], 1.9, 1.7, { seed: 22 })); for (const y of [-54, 54]) c.put(pole([5, y * 1.012, 105.6], [89, y * 1.01, 82.2], 1.5, 1.3, { seed: 23 + y })); c.put(pole([4, 1, 106.4], [88, -1, 82.4], 1.3, 1.2, { seed: 25 }));
  for (const y of [-54, 54]) for (const x of [8, 80]) tie(c, loop([x, y, x < 40 ? 103.8 : 81.6], [.35, .25, 1], 3, 3, 3, 2.2, x + y, 14), .42);
  for (let i = 0; i < 5; i++) c.put(wood([53 + 6.5 * i, -52 - ((i * 7) % 4) * .6, 33.85 + .2 * (i % 2)], [53 + 6.5 * i + .2, 52 + ((i * 5) % 4) * .7, 33.75 + .25 * ((i + 1) % 2)], 6.2, 2.3, { seed: 31 + i, worn: .24 })); for (const y of [-46, 0, 46]) c.put(wood([51, y, 31.4], [83, y, 31.4], 4, 2.6, { seed: 41 + y }));
  for (const y of [-48.5, 48.5]) for (const x of [55, 78]) c.put(pole([x, y, 0], [x, y, 31], 1.9, 1.8, { seed: 51 + y + x })); for (let i = 0; i < 4; i++) c.put(wood([81.4, -52.5 + (i * 3) % 2.6, 9.3 + 7.3 * i], [81.3, 52.5 - (i * 5) % 2.2, 9.2 + 7.3 * i], 6.9, 1.5, { up: [1, 0, 0], seed: 61 + i })); return c;
}
function awning(seed) {  // 120 wide, over the poles. It sags between them, and its edge is cut in scallops
  const top = (u, y) => { const q = u * 88 + 4, z = 110.0 - 25.4 * u, span = (Math.abs(y) % 55) / 55, near = Math.sin(Math.PI * span) ** .7, side = ramp(54, 61, Math.abs(y)), sag = (5.2 + 1.1 * Math.sin(y * .05 + seed)) * near * Math.sin(Math.PI * clamp(u * 1.02)) + 3.2 * side * (.4 + .6 * Math.sin(Math.PI * u)), pull = .55 * noise(y * .13 + seed, u * 2.2, 2) + .3 * Math.sin(y * .42 + 5 * u + seed) * near; return [q, y, z - sag + pull + .5]; };
  return sheet((a, v) => { const y = a * 122 - 61; if (v <= .74) return top(v / .74, y); const h = (v - .74) / .26, [x, , z] = top(1, y), st = (y + 61) % 15.25 / 15.25, long = 7.2 + 4.6 * Math.sin(Math.PI * st) ** .55 + .8 * noise(y * .2, seed, 1); return [x + .9 * Math.sin(h * 2.2) + .9 * h * Math.sin(y * .41 + seed) + .5 * h * noise(y * .3, h * 2, seed), y + .3 * h * Math.sin(y * .8), z - h * long]; }, 64, 23, { stuff: 'stripes', seed });
}
const BELL = [[0, 17.5], [2.2, 17.3], [4.3, 16.3], [5.5, 14.3], [6.15, 11], [7, 6.6], [8.2, 3.1], [9.5, 1.3], [10, .2], [9.1, 0], [8.3, .9], [7.2, 3], [6.1, 6.6], [5.2, 10.8], [4.5, 13.6], [3.2, 15.2], [0, 15.9]];
function bell(stuff) {
  const c = new Lump({ stuff }); c.put(lathe([0, 0, 0], BELL, .06)); c.put(hoop([0, 0, 19.1], [1, 0, 0], 1.7, .55), .3); c.put(stick([0, 0, 17], [0, 0, 17.9], 1.2), .3); for (const [h, r, t] of [[3.5, 8.15, .2], [4.3, 7.85, .13], [12.4, 5.95, .17], [13.2, 5.8, .12]]) c.add(hoop([0, 0, h], [0, 0, 1], r, t), .12); c.of({ stuff: 'iron' }); c.put(stick([0, 0, 15.6], [.9, .5, 3], .38), .1); c.put(egg([1.05, .6, 1.5], [1.5, 1.5, 1.8]), .3); return c;
}
function pie(ask) {
  const c = new Lump({ stuff: 'pot' }), dome = egg([.1, 0, 2.5], [6, 6.1, 3]); c.put(lathe([0, 0, 0], [[0, 0], [4.9, 0], [5.3, .4], [6.7, 2.9], [6.5, 3.25], [5.9, 3], [0, 2.9]], .1)); c.of({ stuff: 'crust' }); c.put({ ...dome, f: (x, y, z) => Math.max(dome.f(x, y, z) + .16 * noise(x * .5, y * .5, z) + .06 * noise(x * 1.6, y * 1.6, z * 1.6), 2.6 - z) }); c.put(hoop([0, 0, 3.35], [0, 0, 1], 6.1, .6, a => .17 * Math.cos(21 * a) + .1 * noise(Math.cos(a) * 3, Math.sin(a) * 3, 1)), .25);
  for (let i = 0; i < 4; i++) { const a = i * Math.PI / 2 + .5, r = ask ? 3 : 1.1; c.cut(stick([Math.cos(a) * r, Math.sin(a) * r, 5.6], [Math.cos(a) * 3.9, Math.sin(a) * 3.9, 4.9], .32, .16), .18); } if (ask) { c.cut(egg([.4, .2, 5.4], [1.5, 1.2, 1.3]), .3); c.of({ stuff: 'bone' }); for (const [y, l, t] of [[-.35, 3.6, -.12], [.6, 2.8, .2]]) { const a = [.3, y, 4], b = [.5, y + t, 4 + l * .62], d = [1.15, y + t * 2, 4 + l]; c.put(stick(a, b, .36, .28)); c.put(ball(b, .4), .12); c.put(stick(b, d, .28, .22)); c.put(egg(d, [.3, .27, .36]), .1); } }
  else { const out = flatShape([[-1.5, -1.2], [1.5, -1.2], [1.15, -.5], [.9, 1.1], [.4, 1.7], [-.4, 1.7], [-.9, 1.1], [-1.15, -.5]]); c.add({ c: [0, 0, 5.5], r: 3, f: (x, y, z) => Math.max(out(y, x) - .1, Math.abs(z - 5.45 + .07 * (x * x + y * y)) - .24) }, .12); } return c;
}

// --- The toll booth ---------------------------------------------------------------------------------
function counter() {  // two thick old boards on a front of upright planks, 128 wide. 0 is the front of the planks
  const c = new Lump(); c.put(wood([-7.5, -64, 39.75], [-7.3, 63.4, 39.95], 15, 3.3, { seed: 71, worn: .4, round: .7 })); c.put(wood([6.9, -63.2, 39.85], [7.2, 64.4, 39.65], 13.6, 3.5, { seed: 72, worn: .4, round: .8 })); for (let i = 0; i < 12; i++) c.put(wood([-.3 + .3 * (i % 2), -52.2 + 9.5 * i, (i * 5) % 3 * .5], [-.3 + .25 * ((i + 1) % 2), -52.4 + 9.5 * i, 38], 9.1, 1.7, { up: [1, 0, 0], seed: 81 + i, worn: .22 }));
  for (const z of [9, 30]) { c.put(wood([1.7, -57, z], [1.6, 57, z + .6], 4.4, 1.6, { up: [1, 0, 0], seed: 95 + z })); for (let i = 0; i < 12; i++) c.add({ ...ball([2.45, -52.3 + 9.5 * i, z + .3 + .8 * (i % 2)], .42), tag: { stuff: 'iron' } }, .05); } for (const y of [-44, 0, 44]) { c.put(wood([3, y, 24], [3, y, 37.6], 3.4, 3, { up: [0, 1, 0], seed: 99 + y })); c.put(wood([3, y, 31], [10.5, y, 37.4], 3, 2.6, { up: [0, 1, 0], seed: 103 + y })); } return c;
}
function strongbox() {
  const c = new Lump(); c.put(wood([0, -9.2, 4.7], [0, 9.2, 4.7], 12, 9.2, { seed: 5, round: .4, worn: .1 })); const lid = wood([0, -9.4, 9.4], [0, 9.4, 9.4], 12.4, 1, { seed: 6 }); c.put({ c: [0, 0, 10], r: 12, tag: { stuff: 'wood', F: [[0, 1, 0], [1, 0, 0], [0, 0, -1]], seed: 7 }, f: (x, y, z) => Math.max(Math.hypot(x * .82, z - 8.2) - 5.1, 9.5 - z, Math.abs(y) - 9.5) + .1 * noise(x * .5, y * .2, z * .5) }, .05); c.of({ stuff: 'iron' });
  for (const y of [-6.4, 0, 6.4]) { c.put({ c: [0, y, 6], r: 11, f: (x, yy, z) => Math.max(Math.abs(yy - y) - .85, Math.min(Math.max(Math.abs(x) - 6.35, Math.abs(z - 4.7) - 4.85), Math.max(Math.hypot(x * .82, z - 8.2) - 5.38, 9.4 - z))) + .05 * noise(x, yy, z) }, .05); for (const z of [2, 7.4]) c.add(ball([6.45, y, z], .36), .05); for (const t of [.5, 1.1, Math.PI - 1.1, Math.PI - .5]) c.add(ball([Math.cos(t) * 6.5, y, 8.2 + Math.sin(t) * 5.4], .34), .05); }
  c.put(brick([6.5, 0, 7.4], [.45, 1.9, 2.3], .3), .1); c.nick(stick([7.2, 0, 7.5], [6.4, 0, 7.5], .42), .05); c.nick(brick([7, 0, 6.6], [.5, .18, .8], .05), .05); c.put(stick([6.9, -1.2, 9.7], [6.9, 1.2, 9.7], .5), .1); for (const s of [-1, 1]) c.put(hoop([0, s * 9.9, 6], [.5, s, 0], 1.8, .3), .05); return c;
}
function skull() {  // life size. 0 is the middle of his head
  const c = new Lump({ stuff: 'bone' }); c.put(egg([-.7, 0, .55], [3.75, 2.95, 3.1]), .5); c.put(egg([1.1, 0, .7], [2.25, 2.5, 2.35]), 1); c.put(egg([-.7, 0, -1.5], [2.2, 1.8, 1.1]), .9); c.chain([[2.5, -2.25, -.5], [2.95, -1.25, -.12], [3.05, 0, -.3], [2.95, 1.25, -.12], [2.5, 2.25, -.5]], [.34, .44, .36, .44, .34], .55); c.put(egg([2, 0, -2.25], [1.2, 1.3, 1.35]), .55);
  for (const s of [-1, 1]) { c.chain([[2.55, s * 1.35, -2.1], [2.35, s * 2.15, -1.75], [1.2, s * 2.85, -1.6], [-.4, s * 2.9, -1.35], [-1.1, s * 2.65, -1.2]], [.5, .48, .3, .24, .3], .45); c.chain([[2.35, s * 2.2, -1.7], [2.35, s * 2.35, -.6]], [.34, .3], .3); c.cut(egg([1.3, s * 3.35, -.3], [1.5, .85, 1.25]), .9); } c.put(stick([2.95, 0, -.3], [3.4, 0, -1.35], .36, .24), .3);
  for (const s of [-1, 1]) { c.cut(egg([3.1, s * 1.24, -1], [1.5, .84, .72], frame([1, s * .18, .08])), .22); c.cut(egg([3.3, s * .27, -2], [.9, .27, .5], frame([1, 0, 0], [0, s * .3, 1])), .1); c.cut(egg([.4, s * 2.1, -2.6], [1.1, .7, 1]), .4); }
  const arc = (i, k) => { const a = i * .245; return [1.15 + 1.75 * Math.cos(a * .92) * k, 1.62 * Math.sin(a) * k]; }; c.of({ stuff: 'tooth' }); for (let i = -5; i <= 5; i++) { const q = i - (i > 0 ? 0 : 0), [x, y] = arc(q, 1), big = Math.abs(i) < 2 ? 1.15 : 1; if (i !== 3) c.put(egg([x, y, -3.45 - .05 * (i % 2)], [.24, .2 * big, .48]), .05); if (i !== -2) { const [u, v] = arc(q, .93); c.put(egg([u - .05, v, -4.45 + .04 * (i % 2)], [.22, .17, .42]), .05); } }
  c.of({ stuff: 'bone' }); c.chain([[2.6, 0, -5.25], [2.3, -.85, -5.15], [1.2, -1.65, -4.9], [-.4, -2.2, -4.35], [-.95, -2.42, -3], [-.9, -2.5, -1.75]], [.62, .6, .52, .5, .4, .34], .35); c.chain([[2.6, 0, -5.25], [2.3, .85, -5.15], [1.2, 1.65, -4.9], [-.4, 2.2, -4.35], [-.95, 2.42, -3], [-.9, 2.5, -1.75]], [.62, .6, .52, .5, .4, .34], .35);
  for (const l of [[[-2, 1.5, 3.2], [-.6, 1.9, 2.9], [.2, 2.3, 2], [.5, 2.1, 1.3]], [[-.6, 1.9, 2.9], [0, 1.2, 3.2], [.8, 1.1, 3]]]) for (let i = 0; i < l.length - 1; i++) c.nick(stick(c.lay(plus(l[i], unit(l[i]), 2), less([0, 0, .3], l[i])), c.lay(plus(l[i + 1], unit(l[i + 1]), 2), less([0, 0, .3], l[i + 1])), .06, .05), .03); return c;
}
function handBones(c, W, way, palm, curl, thumb) {  // W: the wrist. palm: the way his palm faces. curl: how bent each finger is. thumb: 1 or -1, its side
  const A = unit(way), P = unit(plus(palm, A, -dot(palm, A))), S = cross(A, P).map(v => v * thumb), at = (a, s, p) => plus(plus(plus(W, A, a), S, s), P, p); for (let i = 0; i < 6; i++) c.put(ball(at(.2 + .5 * (i % 2), -.75 + .5 * (i >> 1) * 1.2, .05 * (i % 3)), .44), .15);
  for (let f = 0; f < 4; f++) { const s = 1.05 - .7 * f, L = [3.1, 3.3, 3.1, 2.7][f]; let p = at(.9, s * .75, 0), q = at(L, s * 1.1, -.08), t = 0; c.put(stick(p, q, .27, .25)); c.put(ball(q, .38), .1); for (const [j, l] of [1.75, 1.15, .8].entries()) { t += curl[f] * (j ? .9 : .6); const d = plus(plus(A.map(v => v * Math.cos(t)), P, Math.sin(t)), S, .1 * s), e = plus(q, unit(d), l * [1, 1.08, 1, .82][f]); c.put(stick(q, e, .23 - .02 * j, .2 - .03 * j)); if (j < 2) c.put(ball(e, .29 - .03 * j), .08); q = e; } }
  const a = at(.7, .95, .15), b = at(1.9, 1.95, .5), d = at(3, 2.3, .75), e = at(3.8, 2.35, 1); c.put(stick(a, b, .3, .26)); c.put(ball(b, .36), .1); c.put(stick(b, d, .24, .22)); c.put(ball(d, .28), .08); c.put(stick(d, e, .2, .15)); return c;
}
const ARMS = [{ s: 1, elbow: [15, 18.6, 44.6], wrist: [29, 14.6, 44.1], way: [1, -.22, -.1], palm: [0, 0, -1], curl: [.38, .3, .36, .5] }, { s: -1, elbow: [16.5, -19.2, 45], wrist: [31, -16.6, 45], way: [1, .1, .06], palm: [.1, .1, 1], curl: [.35, .28, .32, .42] }];
function bones() {  // his neck, collarbones, a few ribs, and his arms
  const c = new Lump({ stuff: 'bone' }); for (let i = 0; i < 7; i++) { const z = 53.5 + 1.38 * i, x = -.5 + .22 * i - .02 * i * i; c.put(egg([x, 0, z], [1, 1.1, .6]), .12); c.put(stick([x - .6, 0, z], [x - 2, 0, z - .6], .33, .24), .15); for (const s of [-1, 1]) c.put(stick([x, s * .7, z], [x - .3, s * 1.6, z - .1], .3, .24), .15); }
  for (const s of [-1, 1]) { c.chain([[3.4, s * .8, 52.6], [3.5, s * 3.4, 53.3], [1.4, s * 6.6, 54], [.2, s * 9.4, 54]], [.55, .4, .42, .5], .2); for (let k = 0; k < 4; k++) c.put({ ...hoop([-.2, s * .2, 51.6 - 2 * k], [.34, 0, 1], 4 + .45 * k, .34) }, .1); } c.put(egg([3.9, 0, 49], [.5, .95, 4]), .2);
  for (const { s, elbow: E, wrist: W, way, palm, curl } of ARMS) { const H = [.5, s * 11, 52]; c.put(stick(H, E, .72, .6)); c.put(ball(E, .92), .3); const side = unit(cross(less(W, E), palm)); c.chain([plus(E, side, .45), plus(plus(E.map((v, i) => (v + W[i]) / 2), side, .75), palm, -.15), plus(W, side, .42)], [.46, .36, .42], .1); c.chain([plus(E, side, -.45), plus(E.map((v, i) => (v + W[i]) / 2), side, -.72), plus(W, side, -.42)], [.5, .38, .4], .1); handBones(c, plus(W, unit(way), .3), way, palm, curl, -s); } return c;
}
function tunic() {  // wool, and far too big for him now
  const c = new Lump({ stuff: 'wool' }), col = new Column([[6, 15, 13, 17, 17, 0, 0], [16, 13.4, 11, 15.4, 15.4, .5, 0], [26, 9.6, 8.6, 12, 12, .2, 0], [30.5, 7.4, 7.2, 10.4, 10.4, 0, 0], [34, 8.2, 7.6, 11, 11, 0, 0], [42, 7.4, 7.6, 11.4, 11.4, -.3, 0], [48.5, 6, 6.6, 11.6, 11.6, -.4, 0], [52.4, 4.7, 5.2, 10.4, 10.4, -.3, 0], [54.6, 3.6, 4, 7, 7, 0, 0], [56, 3.3, 3.6, 4.4, 4.4, .2, 0]]);
  const fall = (a, z) => { const k = ramp(54, 44, z), b = Math.exp(-Math.abs(z - 30.5) / 4.5), q = noise(Math.cos(a) * 1.5, Math.sin(a) * 1.5, z * .05 + 3); return k * (.75 + .5 * ramp(34, 12, z)) * (.72 * Math.sin(8 * a + 3 * q) + .55 * noise(Math.cos(a) * 3.1, Math.sin(a) * 3.1, z * .045)) + b * .55 * Math.sin(17 * a + 4 * q) + .3 * noise(Math.cos(a) * 2.4, Math.sin(a) * 2.4, z * .3); };
  c.put(col.solid(fall, .72)); for (const { s, elbow: E, wrist: W } of ARMS) { const end = plus(E, unit(less(W, E)), 6.2), low = [0, 0, -.9]; c.chain([[-.2, s * 8.4, 51], [3.4, s * 13.2, 49.2], plus(E.map((v, i) => mix([.5, s * 11, 52][i], v, .68)), low, .7), plus(E, low, .8), plus(end, low, .9)], [4, 3.7, 3.5, 3.6, 4], 1.6); const d = unit(less(W, E)), m = plus(E, low, .5); c.cut(stick(plus(E, d, 2.8), plus(W, d, 4), 2.2, 2.9), .35); c.cut({ c: plus(end, d, 4), r: 6, f: (x, y, z) => Math.max(size(less([x, y, z], plus(end, d, 4))) - 6, -dot(less([x, y, z], end), d) + .35 * Math.sin(3 * Math.atan2(z - end[2], y - end[1]))) }, .3); c.press((x, y, z) => .46 * noise(x * .3 + s, y * .5, z * .45) + .3 * Math.sin((x - y * .4 * s) * 1.25 + 2 * noise(x * .2, y * .3, z * .3)) * ramp(8, 3, size(less([x, y, z], m))), m, 9); }
  c.cut(egg([1.9, 0, 56.6], [3.5, 3, 4.6], frame([1, 0, .45])), .5); c.cut(stick([5.4, 0, 53], [7, 0, 46.4], 1.25, .15), .5); c.put(hoop([.2, 0, 54.9], [-.42, 0, 1], 3.9, .48, a => .14 * Math.sin(5 * a)), .7); c.of({ stuff: 'leather' }); c.put({ ...hoop([0, 0, 30.5], [0, 0, 1], 9, 2), f: (x, y, z) => { const [d] = col.side(x, y, z); return Math.max(Math.abs(d - .1) - .5, Math.abs(z - 30.5 - .05 * x) - 1.15) * .8; } }, .15);
  c.of({ stuff: 'brass' }); const o = c.land([20, 3.6, 46.5], [-1, 0, 0]), B = flatShape([[-1.9, -1.6], [1.9, -1.6], [1.45, -.8], [1.1, 1], [.5, 1.8], [-.5, 1.8], [-1.1, 1], [-1.45, -.8]]); c.put({ c: plus(o, [.2, 0, 0]), r: 2.8, f: (x, y, z) => Math.max(B(y - o[1], z - o[2]) - .08, Math.abs(x - o[0] - .1) - .36) }, .06); c.put(ball(plus(o, [.2, 0, -1.9]), .42), .1); return c;
}
function hat() {  // red felt. It used to have a better shape
  const c = new Lump({ stuff: 'felt' }), droop = a => .9 * Math.sin(a * 2 + .6) + .6 * Math.sin(a + 2.3) + .3 * Math.sin(5 * a), poly = [[0, 6.1], [2.6, 6], [4.2, 5.1], [4.7, 3.2], [4.9, 1], [5.8, .35], [9.3, .1], [9.4, -.45], [5.6, -.35], [4, -.2], [0, .2]];
  c.put(lathe([0, 0, 0], poly, .1, null, (a, h, r) => droop(a) * ramp(4.8, 9.3, r) * .5 * (h < 2 ? 1 : 0) + .16 * noise(Math.cos(a) * 2.5, Math.sin(a) * 2.5, h * .5))); c.ops[0][1] = (f => (x, y, z) => { const r = Math.hypot(x, y), a = Math.atan2(y, x), k = ramp(4.8, 9.5, r), t = ramp(1, 6, z); return f(x + t * .9, y - t * .5, z - k * droop(a)) * .8; })(lathe([0, 0, 0], poly, .1).f); c.press((x, y, z) => -1.25 * ramp(3.6, .3, Math.hypot(x * .55 + .5, (y - .6) * 1.5, (z - 6.2) * 1.1)), [0, .5, 6], 5); c.press((x, y, z) => .2 * noise(x * .5, y * .5, z * .5) + .1 * noise(x * 1.3, y * 1.3, z), [0, 0, 2], 12);
  c.of({ stuff: 'leather' }); c.put({ ...hoop([0, 0, 1.5], [0, 0, 1], 5, 1), f: (x, y, z) => { const t = ramp(1, 6, z); return Math.max(Math.abs(Math.hypot(x + t * .9, y - t * .5) - 4.95 + .05 * z) - .22, Math.abs(z - 1.55) - .62) * .8; } }, .08); return c;
}
function feather() { const line = t => [-1.5 - 5.5 * t - 5 * t * t, 5 + 3.5 * t - 1.2 * t * t, 2 + 10.5 * t - 5.2 * t * t]; return sheet((u, v) => { const p = line(v), d = unit(less(line(v + .02), line(v - .02))), side = unit(cross(d, [.5, .8, .1])), w = 1.25 * Math.sin(Math.PI * clamp(v * .93 + .05)) ** .7 * ramp(-.05, .25, v), q = u * 2 - 1, n = cross(side, d); return plus(plus(p, side, q * w + .1 * noise(v * 14, q, 2)), n, -.35 * q * q * w - .2 * q * noise(v * 9, u, 1)); }, 6, 16, { stuff: 'feather', line }); }

// --- Cabbages, Banners, Flags, Herbs, Tableware & Yard Props ----------------------------------------
function cabbageCore() {  // tight crinkled inner cabbage head + short cut stem
  const c = new Lump({ stuff: 'cabbage' });
  const base = egg([0, 0, 4.45], [4.35, 4.4, 4.15]);
  c.put({ c: [0, 0, 4.45], r: 5.6, f: (x, y, z) => {
    const a = Math.atan2(y, x), h = (z - 4.45) / 4.15;
    const spiral = .24 * Math.sin(a * 3 + h * 3.5 + .8 * noise(x * .5, y * .5, z * .5)) * ramp(-.8, .6, h);
    const crinkle = .14 * noise(x * 1.35, y * 1.35, z * 1.35) + .06 * noise(x * 3.2, y * 3.2, z * 3.2);
    return base.f(x, y, z) - spiral - crinkle;
  } });
  c.of({ stuff: 'stem' }); c.put(stick([0, 0, .4], [0, 0, 1.5], 1.35, 1.75), .35);
  return c;
}
function cabbageLeaves() {  // 7 cupped, crinkled Savoy outer cabbage leaves wrapping the head, sharing one painted leaf swatch
  const P = [], T = [], N = [], uv = [];
  const nu = 12, nv = 10;
  for (let k = 0; k < 7; k++) {
    const az = k * 2.39996 + .3, outer = k >= 3 ? 1 : 0, tilt = outer ? .42 : .20, rBase = outer ? 4.55 : 4.20;
    const spread = outer ? 1.24 : 1.06, hSpan = outer ? 8.35 : 8.05;
    const pts = [];
    for (let j = 0; j <= nv; j++) {
      const v = j / nv;
      for (let i = 0; i <= nu; i++) {
        const u = i / nu, q = u * 2 - 1;
        const wAng = q * spread * Math.sin(Math.PI * clamp(v * .86 + .12)) ** .62;
        const ang = az + wAng;
        const cup = Math.sin(v * Math.PI * .90);
        const flare = outer ? (v ** 2.6) * 1.55 : (v ** 3.0) * .55;
        const ruff = (v > .5 ? .24 * Math.sin(q * 11 + k * 2.1) * ((v - .5) / .5) : 0) + .14 * noise(q * 3 + k * 5, v * 4, k);
        const rad = Math.max(.8, rBase * (0.36 + .70 * cup) + flare + ruff + .16 * (1 - q * q) * (1 - v) - tilt * q * q * v);
        const z = Math.max(.2, .65 + v * hSpan - (outer ? .95 * (v ** 3.2) : .38 * (v ** 3)) - .42 * q * q * v);
        pts.push([Math.cos(ang) * rad, Math.sin(ang) * rad, z]);
      }
    }
    const localT = [];
    for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) {
      const a = j * (nu + 1) + i, b = a + 1, c = a + nu + 1, d = c + 1;
      localT.push([a, b, d], [a, d, c]);
    }
    const localN = pts.map(() => [0, 0, 0]);
    for (const t of localT) { const n = cross(less(pts[t[1]], pts[t[0]]), less(pts[t[2]], pts[t[0]])); t.forEach(v => localN[v] = plus(localN[v], n)); }
    // Emit both sides so inner cup and outer leaf both shade properly
    for (const side of [1, -1]) {
      const off = P.length;
      for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) {
        const idx = j * (nu + 1) + i;
        P.push(pts[idx]);
        N.push(unit(localN[idx].map(v => v * side)));
        uv.push([i / nu, j / nv]);
      }
      for (const t of localT) T.push(side > 0 ? [off + t[0], off + t[1], off + t[2]] : [off + t[0], off + t[2], off + t[1]]);
    }
  }
  return { P, T, N, uv, swatch: 'leaf' };
}

function bannerPole() {  // turned oak crossbar + forged iron finials + 5 iron hanging rings
  const c = new Lump();
  c.put(pole([2.4, -26.5, 0], [2.4, 26.5, 0], 1.45, 1.45, { seed: 41 }));
  c.of({ stuff: 'iron' });
  for (const s of [-1, 1]) {
    c.put(ball([2.4, s * 27.6, 0], 1.85), .2);
    c.put(stick([2.4, s * 28.4, 0], [2.4, s * 30.2, 0], .85, .35), .15);
  }
  for (const y of [-18, -9, 0, 9, 18]) c.put(hoop([2.4, y, -.2], [0, 1, 0], 1.85, .36), .08);
  return c;
}
function bannerCloth(field, sign, seed) {  // draped swallowtail wool/linen banner hanging down from z = 0 to -104
  const zBot = u => -78 - 26 * Math.abs(u * 2 - 1) ** 1.08;
  return sheet((u, v) => {
    const y = (u - .5) * 44;
    const z = -1.2 + v * (zBot(u) + 1.2);
    const folds = 1.25 * Math.sin(u * Math.PI * 5 + .35 * seed) * ramp(0, .18, v) * ramp(1.1, .35, v);
    const wind = 3.1 * (v ** 1.45) + 1.35 * Math.sin(v * 5.2 + u * 3.1 + seed) * v + .4 * noise(u * 4 + seed, v * 4, seed);
    const pinch = -.35 * Math.sin(Math.PI * ((u * 4.8) % 1)) * ramp(.22, 0, v);
    return [2.5 + folds + wind + pinch, y * (1 - .025 * Math.sin(v * Math.PI)), z];
  }, 26, 36, { stuff: 'banner', field, sign, seed });
}
function pennantCloth(hueName, seed) {  // wind-fluttered medieval triangular pennant hanging from z = 0 to -25.5
  return sheet((u, v) => {
    const halfW = 9.4 * Math.pow(Math.max(0, 1 - v), .92);
    const y = (u * 2 - 1) * halfW;
    const z = -.4 - v * 25.2;
    const wave = 2.1 * Math.pow(v, 1.25) * Math.sin(v * 4.8 + seed * 1.7 + u * 1.4) + .6 * Math.sin(u * Math.PI * 3 + seed) * v;
    return [wave, y + .7 * v * Math.sin(v * 3.5 + seed), z];
  }, 10, 14, { stuff: 'flag', hueName, seed });
}
function herbBundle() {  // dried tied bundle of culinary/medicinal herbs hanging upside-down, z = 0..15
  const c = new Lump({ stuff: 'herbs' });
  const rows = [[.5, 4.4, 4.4, 4.8, 4.6, 0, 0], [3.5, 5.1, 4.9, 5.2, 5.0, .2, -.1], [7.5, 4.0, 4.1, 4.2, 3.9, 0, .1], [11.2, 2.2, 2.2, 2.3, 2.2, 0, 0], [13.2, 1.3, 1.3, 1.4, 1.3, 0, 0], [15.0, 1.9, 1.8, 1.9, 1.8, 0, 0]];
  const col = new Column(rows);
  c.put(col.solid((a, z) => .85 * Math.sin(9 * a + z * .32) * ramp(13.5, 2, z) + .52 * Math.sin(17 * a - z * .2) * ramp(11, 1, z) + .45 * noise(Math.cos(a) * 2.8, Math.sin(a) * 2.8, z * .55) + .22 * noise(Math.cos(a) * 6, Math.sin(a) * 6, z * 1.1), .72));
  tie(c, loop([0, 0, 13.0], [0, 0, 1], 1.55, 1.55, 3, 1.2, 11, 16), .32);
  return c;
}
function jugShape() {  // medieval stoneware pitcher, z = 0..12.6, handle on +y
  const c = new Lump({ stuff: 'glaze' });
  const poly = [[0, 0], [3.3, 0], [3.6, .6], [4.75, 4.4], [4.65, 6.8], [3.1, 9.2], [2.25, 10.6], [2.65, 12.1], [2.45, 12.6], [1.9, 12.3], [1.75, 10.4], [2.5, 9.0], [0, 8.6]];
  c.put(lathe([0, 0, 0], poly, .08, null, (a, h) => .06 * Math.sin(h * 7.5) + .05 * noise(Math.cos(a) * 2, Math.sin(a) * 2, h * .5)));
  c.chain([[0, 2.2, 10.8], [0, 4.8, 10.6], [0, 5.6, 8.2], [0, 4.8, 5.6], [0, 3.8, 4.4]], [.55, .62, .65, .62, .6], .25);
  return c;
}
function gobletShape(stuff) {  // medieval chalice with knopped stem & hollow cup, z = 0..8.6
  const c = new Lump({ stuff });
  const poly = [[0, 0], [2.55, 0], [2.55, .68], [1.95, 1.05], [1.0, 1.5], [.72, 2.15], [1.22, 2.85], [.72, 3.55], [1.08, 4.25], [2.25, 5.15], [2.8, 6.95], [2.9, 8.4], [2.5, 8.6], [2.22, 8.25], [2.05, 6.45], [1.3, 5.2], [0, 4.9]];
  c.put(lathe([0, 0, 0], poly, .06));
  return c;
}
function plateShape(stuff) {  // hammered medieval trencher plate, r = 6.2, h = 1.5
  const c = new Lump({ stuff });
  const poly = [[0, 0], [4.4, 0], [5.1, .28], [6.2, .95], [6.2, 1.48], [5.68, 1.52], [4.55, .74], [0, .68]];
  c.put(lathe([0, 0, 0], poly, .06, null, (a, h) => .025 * noise(Math.cos(a) * 3, Math.sin(a) * 3, h * 4)));
  return c;
}
function loafShape() {  // crusty rustic medieval country boule, x = ±4.5, y = ±6.2, z = 0..4.8
  const c = new Lump({ stuff: 'loaf' }), base = egg([0, 0, 1.5], [4.6, 6.2, 3.3]);
  c.put({ c: [0, 0, 2.4], r: 7, f: (x, y, z) => Math.max(base.f(x, y, z) + .18 * noise(x * .55, y * .55, z * .7) + .06 * noise(x * 1.8, y * 1.8, z * 1.8), -z) });
  c.cut(stick([-2.4, -3.2, 5.0], [2.4, 3.2, 5.0], .55, .45), .15);
  c.cut(stick([-2.4, 3.0, 5.0], [2.4, -3.0, 5.0], .52, .45), .15);
  return c;
}
function pigeonShape() {  // plump feathered rock dove facing +x, z = 0..9.2
  const c = new Lump({ stuff: 'pigeon' });
  c.put(egg([0, 0, 4.1], [4.6, 2.6, 2.7], spin(0, -14, 0)), .4);
  for (const s of [-1, 1]) c.put(egg([-.4, s * 2.15, 4.0], [3.8, 1.15, 1.85], spin(s * 6, -16, s * 12)), .35); // folded wings
  c.put(egg([-5.6, 0, 2.4], [3.3, 1.65, .55], spin(0, -24, 0)), .35);                                        // fanned tail
  c.put(stick([2.2, 0, 4.9], [3.4, 0, 7.2], 1.75, 1.35), .45);                                               // neck
  c.put(egg([3.65, 0, 7.75], [1.65, 1.25, 1.3]), .35);                                                       // head
  c.of({ stuff: 'beak' }); c.put(stick([4.9, 0, 7.55], [6.5, 0, 7.15], .45, .14), .1);                       // beak
  c.of({ stuff: 'feet' });
  for (const s of [-1, 1]) {
    c.put(stick([-.2, s * 1.1, 2.2], [.2, s * 1.1, .35], .3, .24), .1);
    c.put(stick([-.4, s * 1.1, .28], [1.3, s * 1.2, .22], .22, .16), .08);
  }
  return c;
}
function quintainShape() {  // hand-hewn oak quintain post + diagonal braces + forged iron pivot + crossbar
  const c = new Lump();
  c.put(wood([0, 0, 0], [.2, -.1, 83], 7.0, 6.8, { up: [1, 0, 0], seed: 111, worn: .26, round: .6 }));
  for (const [x, y, s] of [[18, 0, 112], [-18, 0, 113], [0, 18, 114], [0, -18, 115]]) {
    c.put(wood([x, y, 1.5], [x * .12, y * .12, 23], 3.4, 3.0, { up: [0, 0, 1], seed: s, worn: .2, round: .4 }));
  }
  c.put(wood([0, -44.5, 87.5], [.2, 44.5, 87.5], 5.2, 5.0, { up: [0, 0, 1], seed: 116, worn: .28, round: .55 }));
  c.of({ stuff: 'iron' });
  c.put(stick([0, 0, 81.2], [0, 0, 85.4], 4.35, 4.35), .15);
  c.put(hoop([0, 0, 83.3], [0, 0, 1], 4.5, .45), .1);
  c.put(stick([0, 0, 89.5], [0, 0, 91.6], 1.6, 1.3), .1);
  return c;
}
function inkwellPot() {  // small pewter/stone inkpot with dark ink well, z = 0..3.3
  const c = new Lump({ stuff: 'iron' });
  c.put(lathe([0, 0, 0], [[0, 0], [1.9, 0], [2.1, .35], [1.85, 2.3], [1.25, 2.7], [1.4, 3.25], [.8, 3.25], [.75, 2.4], [0, 2.3]], .06));
  c.of({ stuff: 'thread' }); c.put(stick([0, 0, 2.3], [0, 0, 2.6], .78, .78), .05); // dark ink
  return c;
}
function quillFeather() {
  const line = t => [-.4 - 4.2 * t - 1.5 * t * t, .3 + 2.6 * t, 2.4 + 8.2 * t - 1.2 * t * t];
  return sheet((u, v) => {
    const p = line(v), d = unit(less(line(v + .02), line(v - .02))), side = unit(cross(d, [0, 0, 1]));
    const w = 1.05 * Math.sin(Math.PI * clamp((v - .18) / .82)) ** .65 * ramp(.15, .32, v);
    const q = u * 2 - 1, n = cross(side, d);
    return plus(plus(p, side, q * w), n, -.22 * q * q * w);
  }, 6, 14, { stuff: 'feather', line });
}

// --- Atlas 1 (props.json): 17 Yard Structures, Dummies, Matous, Stalls, Bells & Pies ------------------
const PROPS = {
  dummy: () => ({ body: { clay: stuffed(false), box: [-14, -27, 13, 15, 27, 60], step: .5, want: 4200 }, head: { clay: sackHead(new Lump(SACK), 56.3, 2), box: [-9, -9, 50, 9, 9, 74], step: .36, want: 2200, dense: 1.25 }, stand: { clay: stand(new Lump()), box: [-18, -19, -1, 19, 19, 64], step: .5, want: 1300, dense: .75 },
    straw: { skin: straw([[[.2, 24, 47.3], [0, 1, -.06], 52, 8.5, .42, 1.5], [[.2, -24, 47.3], [0, -1, -.1], 52, 8.5, .42, 1.5], [[0, 0, 16.5], [0, 0, -1], 92, 8, .5, 5.6], [[.1, 0, 55], [.4, 0, -.9], 22, 4.5, 1, 2.3]], 3) } }),
  dummy2: () => ({ body: { clay: stuffed(true), box: [-14, -27, 13, 15, 27, 60], step: .5, want: 4400 }, stand: { clay: stand(new Lump()), box: [-18, -19, -1, 19, 19, 64], step: .5, want: 1300, dense: .75 },
    straw: { skin: straw([[[.2, 24, 47.3], [0, 1, -.35], 46, 8, .5, 1.5], [[.2, -24, 47.3], [0, -1, -.05], 56, 9, .42, 1.5], [[0, 0, 16.5], [0, 0, -1], 92, 8, .5, 5.6], [[0, 0, 56.5], [.1, .1, 1], 84, 7.5, .75, 2.2], [[8.4, -4, 44], [1, -.1, -.3], 26, 5.5, .8, 1.4], [[8.2, 3.4, 40.4], [1, .1, -.5], 18, 4.5, .8, 1.1], [[9, -1.5, 24], [1, 0, -.5], 24, 5.5, .8, 1.3]], 8) } }),
  dummyhead: () => ({ head: { clay: sackHead(new Lump(SACK), -7.5, 9), box: [-9, -9, -14, 9, 9, 10.5], step: .36, want: 2200, dense: 1.15 }, straw: { skin: straw([[[0, 0, -8.4], [0, 0, -1], 58, 6.5, .7, 2]], 4) } }),
  hat: () => ({ iron: { clay: kettle(), box: [-11, -11, -3.4, 11, 11, 10], step: .3, want: 1300, dense: 1.1, metal: 'iron' } }),
  sword: () => ({ blade: { clay: sword(), box: [-3, -8, -1, 3, 8, 45], step: .2, want: 900, dense: 1.1, metal: 'iron' } }),
  hungsack: () => ({ sack: { clay: hungSack(), box: [-9, -9, -33, 9, 9, 5], step: .36, want: 3000, dense: 1.1 } }),
  strawpile: () => ({ straw: { skin: (() => { const r = lots(5), t = []; for (let i = 0; i < 46; i++) { const a = r() * 6.283, d = Math.sqrt(r()) * 15, w = r() * 6.283; t.push([[Math.cos(a) * d, Math.sin(a) * d, .7 + 1.9 * (1 - d / 16) * r()], [Math.cos(w), Math.sin(w), .1 * r()], 4, 9, .2, 1.1]); } return straw(t, 6); })() } }),
  strongbox: () => ({ box: { clay: strongbox(), box: [-8.5, -13, -1, 8.5, 13, 15], step: .3, want: 1500, dense: 1.15 } }),
  matous: () => ({ skull: { clay: skull(), box: [-5.2, -4, -6.7, 4.6, 4, 4.5], step: .15, want: 4200, dense: 3, place: [[2.3, 0, 66.2], spin(-9, 7, 5), 1.12] }, bones: { clay: bones(), box: [-7, -24, 42, 41, 24, 64], step: .25, want: 5200, dense: 1.4 }, tunic: { clay: tunic(), box: [-16, -25, 5, 25, 25, 60], step: .5, want: 3600 }, hat: { clay: hat(), box: [-12, -12, -4, 12, 12, 8.4], step: .36, want: 1500, place: [[1.7, .3, 68.6], spin(-4, 4, 9), 1] }, feather: { skin: feather(), place: [[1.7, .3, 68.6], spin(-4, 4, 9), 1], dense: 1.4 } }),
  counter: () => ({ wood: { clay: counter(), box: [-17, -67, -1, 16, 67, 43], step: .6, want: 3200, dense: .72 } }),
  stall: () => ({ wood: { clay: stall(), box: [1, -63, -2, 92, 63, 110], step: .6, want: 4200, dense: .6 } }),
  awningred: () => ({ cloth: { skin: { ...awning(1), tag: { stuff: 'stripes', hue: [.40, .07, .05], seed: 1 } }, dense: .65 } }), awninggreen: () => ({ cloth: { skin: { ...awning(4), tag: { stuff: 'stripes', hue: [.12, .24, .11], seed: 4 } }, dense: .65 } }),
  bell: () => ({ brass: { clay: bell('brass'), box: [-11.5, -11.5, -1.5, 11.5, 11.5, 22.5], step: .38, want: 1500, dense: .75, metal: 'brass' } }), tinbell: () => ({ tin: { clay: bell('tin'), box: [-11.5, -11.5, -1.5, 11.5, 11.5, 22.5], step: .38, want: 1500, dense: .75, metal: 'iron' } }),
  pie: () => ({ pie: { clay: pie(false), box: [-8, -8, -1, 8, 8, 7], step: .26, want: 1300, dense: 1.35 } }), piefinger: () => ({ pie: { clay: pie(true), box: [-8, -8, -1, 8, 8, 9], step: .24, want: 1700, dense: 1.35 } }),
};

// --- Atlas 2 (props2.json): 25 Heraldry, Cabbages, Banners, Flags, Herbs, Tableware & Yard Props -------
const PROPS2 = {
  cabbage: () => ({ core: { clay: cabbageCore(), box: [-6, -6, -.5, 6, 6, 9], step: .26, want: 800, dense: 1.3 }, leaves: { skin: cabbageLeaves() } }),
  bannerredbell: () => ({ pole: { clay: bannerPole(), box: [-2, -31, -3, 7, 31, 4], step: .3, want: 650, dense: .8 }, cloth: { skin: bannerCloth('red', 'bell', 1), dense: .75 } }),
  bannerredcross: () => ({ pole: { clay: bannerPole(), box: [-2, -31, -3, 7, 31, 4], step: .3, want: 650, dense: .8 }, cloth: { skin: bannerCloth('red', 'cross', 2), dense: .75 } }),
  bannergreenbell: () => ({ pole: { clay: bannerPole(), box: [-2, -31, -3, 7, 31, 4], step: .3, want: 650, dense: .8 }, cloth: { skin: bannerCloth('green', 'bell', 3), dense: .75 } }),
  bannergreencross: () => ({ pole: { clay: bannerPole(), box: [-2, -31, -3, 7, 31, 4], step: .3, want: 650, dense: .8 }, cloth: { skin: bannerCloth('green', 'cross', 4), dense: .75 } }),
  flagred: () => ({ cloth: { skin: pennantCloth('red', 1), dense: .9 } }),
  flaggold: () => ({ cloth: { skin: pennantCloth('gold', 2), dense: .9 } }),
  flaggreen: () => ({ cloth: { skin: pennantCloth('green', 3), dense: .9 } }),
  flaglinen: () => ({ cloth: { skin: pennantCloth('linen', 4), dense: .9 } }),
  herbs: () => ({ bundle: { clay: herbBundle(), box: [-7, -7, -.5, 7, 7, 16], step: .26, want: 1100, dense: 1.2 } }),
  jug: () => ({ clay: { clay: jugShape(), box: [-6, -7, -.5, 6, 7, 13.5], step: .24, want: 900, dense: 1.25 } }),
  goblet: () => ({ brass: { clay: gobletShape('brass'), box: [-3.5, -3.5, -.5, 3.5, 3.5, 9.2], step: .14, want: 850, dense: 1.3, metal: 'brass' } }),
  silvergoblet: () => ({ tin: { clay: gobletShape('tin'), box: [-3.5, -3.5, -.5, 3.5, 3.5, 9.2], step: .14, want: 850, dense: 1.3, metal: 'iron' } }),
  plate: () => ({ tin: { clay: plateShape('tin'), box: [-7, -7, -.5, 7, 7, 2.4], step: .16, want: 650, dense: 1.1, metal: 'iron' } }),
  brassplate: () => ({ brass: { clay: plateShape('brass'), box: [-7, -7, -.5, 7, 7, 2.4], step: .16, want: 650, dense: 1.1, metal: 'brass' } }),
  loaf: () => ({ bread: { clay: loafShape(), box: [-5.5, -7.2, -.5, 5.5, 7.2, 5.6], step: .22, want: 700, dense: 1.3 } }),
  pigeon: () => ({ bird: { clay: pigeonShape(), box: [-10, -4, -.5, 7.5, 4, 9.8], step: .2, want: 1000, dense: 1.35 } }),
  quintain: () => ({ wood: { clay: quintainShape(), box: [-22, -46, -.5, 22, 46, 93], step: .48, want: 2200, dense: .62 } }),
  inkwell: () => ({ pot: { clay: inkwellPot(), box: [-2.8, -2.8, -.5, 2.8, 2.8, 4], step: .15, want: 400, dense: 1.6, metal: 'iron' }, quill: { skin: quillFeather(), dense: 1.5 } }),
};
let N0 = 0; for (const f of ['red', 'green']) for (const s of ['bell', 'band', 'cross']) { const n = ++N0; PROPS2[`shield${f}${s}`] = () => ({ wood: { clay: heater(f, s, n), box: [-1, -15, -2, 8, 15, 40], step: .36, want: 1100, dense: 1.0 } }); }
// --- Atlas 3 (props3.json): 8 Weathered Timber Structures, Carts, Wheels, Pillory & Signboards --------
function wheelShape(r = 22) {  // hand-carved 8-spoke weathered oak cart wheel with rusted iron tire & hub (Y-Z plane, axle +X)
  const c = new Lump(), s = r / 22;
  c.put(pole([-3.8 * s, 0, 0], [3.8 * s, 0, 0], 3.7 * s, 3.4 * s, { seed: 201 }));
  for (let k = 0; k < 8; k++) {
    const a = k * Math.PI / 4 + .06 * Math.sin(k * 2.7);
    const dy = Math.cos(a), dz = Math.sin(a), ox = .15 * Math.sin(k * 1.9) * s;
    c.put(pole([ox, dy * 3.1 * s, dz * 3.1 * s], [ox, dy * 19.6 * s, dz * 19.6 * s], 1.25 * s, 1.05 * s, { seed: 202 + k }), .15);
  }
  c.put({ c: [0, 0, 0], r: r + 2, tag: { stuff: 'wood', F: [[0, 1, 0], [0, 0, 1], [1, 0, 0]], seed: 211 }, f: (x, y, z) => {
    const rad = Math.hypot(y, z), a = Math.atan2(z, y);
    const w = .22 * s * noise(Math.cos(a) * 3, Math.sin(a) * 3, x * .5);
    return Math.max(Math.abs(rad - 19.9 * s) - 1.45 * s + w, Math.abs(x) - 1.75 * s + w * .6);
  } }, .12);
  c.of({ stuff: 'iron' });
  c.put({ c: [0, 0, 0], r: r + 2, f: (x, y, z) => Math.max(Math.abs(Math.hypot(y, z) - 21.65 * s) - .55 * s, Math.abs(x) - 1.6 * s) }, .08);
  for (const sx of [-2.4 * s, 2.4 * s]) c.put(hoop([sx, 0, 0], [1, 0, 0], 3.7 * s, .42 * s), .06);
  for (let k = 0; k < 8; k++) {
    const a = k * Math.PI / 4 + Math.PI / 8;
    c.add(ball([0, Math.cos(a) * 22.1 * s, Math.sin(a) * 22.1 * s], .42 * s), .05);
  }
  return c;
}

function tollBoothShape() {  // weathered oak toll booth shell (origin d=51, w=0, z=0 -> x=d-51, y=-w)
  const c = new Lump(), r = lots(301);
  // 9 uneven weathered floor planks
  for (let i = 0; i < 9; i++) {
    const x = -44 + i * 10.6 + (r() - .5) * .4, zt = 3.0 + (r() - .5) * .45;
    c.put(wood([x, -63, zt * .5], [x + (r() - .5) * .5, 63, zt * .5], 10.1, zt, { up: [0, 0, 1], seed: 301 + i, worn: .28, round: .4 }));
  }
  // 4 heavy hand-hewn corner posts with slight settling lean
  for (const [px, py, s] of [[-46, -60, 310], [-46, 60, 311], [46, -60, 312], [46, 60, 313]]) {
    const leanX = (r() - .5) * .9, leanY = (r() - .5) * .9;
    c.put(wood([px, py, 0], [px + leanX, py + leanY, 107], 6.4, 6.2, { up: [1, 0, 0], seed: s, worn: .34, round: .55 }), .12);
  }
  // Back wall: 12 uneven vertical weathered oak boards + 2 cross ledgers
  for (let i = 0; i < 12; i++) {
    const y = -52.5 + i * 9.55 + (r() - .5) * .35, bx = -46.8 + (r() - .5) * .4;
    c.put(wood([bx, y, 2.5 + r() * .8], [bx + (r() - .5) * .5, y + (r() - .5) * .4, 106], 9.2, 2.6, { up: [1, 0, 0], seed: 320 + i, worn: .32, round: .38 }));
  }
  for (const z of [26, 76]) c.put(wood([-44.5, -58, z], [-44.5, 58, z + .5], 4.6, 2.4, { up: [1, 0, 0], seed: 335 + z, worn: .28 }));
  // Left wall (y = +60, full height): 9 uneven vertical boards + rails
  for (let i = 0; i < 9; i++) {
    const x = -38.5 + i * 9.6 + (r() - .5) * .35, wy = 59.8 + (r() - .5) * .4;
    c.put(wood([x, wy, 2.5 + r() * .8], [x + (r() - .5) * .4, wy + (r() - .5) * .5, 106], 9.2, 2.6, { up: [0, 1, 0], seed: 340 + i, worn: .32, round: .38 }));
  }
  for (const z of [28, 76]) c.put(wood([-43, 57.6, z], [43, 57.6, z - .4], 4.4, 2.4, { up: [0, 1, 0], seed: 352 + z, worn: .28 }));
  // Right wall (y = -60, half height with chipped oak sill beam)
  for (let i = 0; i < 9; i++) {
    const x = -38.5 + i * 9.6 + (r() - .5) * .35, wy = -59.8 + (r() - .5) * .4;
    c.put(wood([x, wy, 2.5 + r() * .8], [x + (r() - .5) * .4, wy + (r() - .5) * .4, 60.5], 9.2, 2.6, { up: [0, 1, 0], seed: 360 + i, worn: .32, round: .38 }));
  }
  c.put(wood([-44, -60, 62.2], [44, -60, 62.0], 5.6, 4.4, { up: [0, 0, 1], seed: 372, worn: .36, round: .55 }));
  // Front header lintel beam + pegged knee braces
  c.put(wood([46, -58, 102], [46, 58, 102.4], 7.4, 8.2, { up: [1, 0, 0], seed: 375, worn: .38, round: .6 }));
  for (const sy of [-1, 1]) {
    c.put(wood([46, sy * 57, 83], [46, sy * 41, 99], 4.2, 3.8, { up: [1, 0, 0], seed: 377 + sy, worn: .28 }));
    c.put(wood([45, sy * 59, 84], [30, sy * 59, 101], 4.0, 3.6, { up: [0, 1, 0], seed: 380 + sy, worn: .28 }));
  }
  // Hanging TOLL sign weathered oak backing (3 horizontal planks, front face at x = 56.4 -> d = 107.4)
  for (let i = 0; i < 3; i++) {
    const z = 81.4 + i * 6.6;
    c.put(wood([55.1, -34.2, z], [55.2, 34.2, z + (r() - .5) * .4], 6.3, 2.4, { up: [1, 0, 0], seed: 385 + i, worn: .30, round: .32 }));
  }
  c.of({ stuff: 'iron' });
  for (const sy of [-1, 1]) {
    c.put(stick([55.4, sy * 30, 96], [55.4, sy * 30, 108.5], .85, .85), .1);
    for (const z of [82, 94]) c.add(ball([56.5, sy * 30, z], .5), .05);
  }
  return c;
}

function tollPoleShape() {  // weathered toll gate post, striped oak barrier arm & carved stone counterweight (sculpted at 1/1.4 scale)
  const c = new Lump(), k = 1 / 1.4;
  // Rough notched oak fork post
  c.put(wood([0, 0, 0], [.2, -.1, 48 * k], 9.8 * k, 9.6 * k, { up: [1, 0, 0], seed: 401, worn: .34, round: .7 * k }));
  c.of({ stuff: 'iron' });
  c.put(stick([-7.2 * k, 0, 44 * k], [7.2 * k, 0, 44 * k], 1.75 * k, 1.75 * k), .1);
  for (const sx of [-1, 1]) c.put(brick([sx * 5.2 * k, 0, 44 * k], [.6 * k, 3.2 * k, 4.4 * k], .25), .08);
  // Leaning red-and-cream painted oak lifting bar (angle 128 deg: +q goes to +y, +z)
  const lean = 128 * rad, cy = -Math.cos(lean), sz = Math.sin(lean);
  const p0 = [0, cy * (-28 * k), (44 + sz * -28) * k], p1 = [0, cy * (152 * k), (44 + sz * 152) * k];
  const bar = pole(p0, p1, 3.1 * k, 2.35 * k, { seed: 405 });
  bar.tag = { stuff: 'stripewood', p0, dir: [0, cy, sz], seed: 405 };
  c.put(bar, .12);
  // Chiseled mossy limestone counterweight bound onto the tail end
  const cw = [0, cy * (-22 * k), (44 + sz * -22) * k];
  c.of({ stuff: 'stone' });
  c.put({ c: cw, r: 11 * k, f: (x, y, z) => brick(cw, [6.4 * k, 7.2 * k, 6.8 * k], 1.4 * k).f(x, y, z) + .45 * noise(x * .6, y * .6, z * .6) }, .15);
  c.of({ stuff: 'iron' });
  c.put(hoop(cw, [0, cy, sz], 7.1 * k, .55 * k), .1);
  return c;
}

function crashedCartShape() {  // tipped-over weathered cart on its side, snapped shaft, crooked slats & broken spokes
  const c = new Lump(), r = lots(420);
  // 7 uneven weathered vertical bed planks (d=11.4..14.4, w=-54..+54 -> y=-54..+54, z=2.5..49.5)
  for (let i = 0; i < 7; i++) {
    const z = 6.2 + i * 6.6 + (r() - .5) * .35, dx = 12.9 + (r() - .5) * .45;
    c.put(wood([dx, -54, z], [dx + (r() - .5) * .6, 54, z + (r() - .5) * .8], 6.2, 2.8, { up: [1, 0, 0], seed: 421 + i, worn: .36, round: .42 }));
  }
  // Longitudinal runner beams behind bed + snapped front shafts (+y is -w -> -54..-84)
  c.put(wood([15.8, -56, 7.2], [15.8, 56, 7.5], 4.2, 4.0, { up: [1, 0, 0], seed: 430, worn: .32, round: .5 }));
  c.put(wood([15.8, -56, 45.2], [15.8, 56, 44.8], 4.2, 4.0, { up: [1, 0, 0], seed: 431, worn: .32, round: .5 }));
  c.put(wood([15.8, 53, 7.2], [17.4, 84, 3.2], 3.8, 3.6, { up: [0, 0, 1], seed: 432, worn: .38, round: .48 }));   // bent lower shaft
  c.put(wood([15.8, 53, 45.0], [18.5, 73, 39.2], 3.8, 3.5, { up: [0, 0, 1], seed: 433, worn: .45, round: .4 }));  // snapped jagged upper shaft
  c.put(wood([2, 86, 2.2], [26, 98, 2.0], 3.8, 3.6, { up: [0, 0, 1], seed: 434, worn: .42, round: .45 }));        // broken shaft piece on cobbles
  // Crushed lower side rail & crooked top side rail (with one loose plank dangling askew!)
  for (let k = 0; k < 4; k++) {
    const y = -50 + 33 * k;
    c.put(pole([14, y, 1.8], [-10, y + (r() - .5) * 1.5, 1.8], 1.45, 1.35, { seed: 440 + k }));
    c.put(pole([14, y, 50.8], [-10, y + (r() - .5) * 2.5, 53.8 + (k === 1 ? 2.2 : 0)], 1.45, 1.35, { seed: 445 + k }));
  }
  c.put(wood([1.5, -54, 3.2], [1.2, 54, 3.0], 19.5, 2.5, { up: [0, 0, 1], seed: 450, worn: .35, round: .38 }));
  c.put(wood([-3.5, -54, 52.8], [-3.0, 22, 53.4], 11.2, 2.5, { up: [0, 0, 1], seed: 451, worn: .38, round: .38 }));
  c.put(wood([-4.5, 18, 52.5], [10.5, 52, 41.0], 7.4, 2.3, { up: [1, 0, 0], seed: 452, worn: .42, round: .35 })); // hanging broken side board!
  // Vertical timber axle + iron axle straps + 3 splintered bottom wheel spokes
  c.put(pole([21, -2, 2], [21, -2, 61.5], 2.55, 2.45, { seed: 455 }));
  for (let k = 0; k < 3; k++) {
    const a = 2.1 * k + .3;
    c.put(pole([21, -2, 4.2], [21 + 21 * Math.cos(a), -2 + 21 * Math.sin(a), 2.8], 1.35, .95, { seed: 456 + k }));
  }
  c.of({ stuff: 'iron' });
  for (const z of [7.5, 45]) c.put(hoop([21, -2, z], [0, 0, 1], 3.1, .55), .08);
  for (let i = 0; i < 6; i++) c.add(ball([11.4, -46 + i * 18.5, 12 + (i % 2) * 24], .5), .05);
  return c;
}

function cartShape() {  // upright 2-wheeled weathered handcart (half = 48, shafts along -y = +w)
  const c = new Lump(), r = lots(465);
  // 6 rough sawn oak floor boards (x = -23..+23, y = -48..+48, z = 29.8..32.5)
  for (let i = 0; i < 6; i++) {
    const x = -19 + i * 7.6 + (r() - .5) * .3;
    c.put(wood([x, -48, 31.1], [x + (r() - .5) * .4, 48, 31.1 + (r() - .5) * .3], 7.3, 2.6, { up: [0, 0, 1], seed: 465 + i, worn: .32, round: .38 }));
  }
  // Undercarriage runners, front shafts (-y), slatted flared side rails
  for (const s of [-1, 1]) {
    c.put(wood([s * 20, -48, 28], [s * 20, 51, 28], 4.4, 4.2, { up: [0, 0, 1], seed: 472 + s, worn: .3, round: .48 }));
    c.put(wood([s * 20, -47, 28], [s * 15, -94, 3.2], 4.0, 3.8, { up: [0, 0, 1], seed: 475 + s, worn: .34, round: .45 }));
    for (let k = 0; k < 5; k++) {
      const y = -45 + 22.5 * k;
      c.put(pole([s * 23, y, 27], [s * 27.2, y + (r() - .5) * .8, 52.5], 1.45, 1.35, { seed: 480 + k + (s > 0 ? 5 : 0) }));
    }
    c.put(wood([s * 24.4, -48, 37.5], [s * 24.6, 48, 37.8], 7.4, 2.3, { up: [1, 0, 0], seed: 492 + s, worn: .34, round: .35 }));
    c.put(wood([s * 25.8, -48, 47.6], [s * 26.1, 48, 47.2], 7.4, 2.3, { up: [1, 0, 0], seed: 495 + s, worn: .36, round: .35 }));
  }
  // Rear tailgate (y = +48.5), axle (y = +4, z = 22), front resting prop stick (y = -40)
  c.put(wood([-22.5, 48.6, 38], [22.5, 48.6, 38.2], 12.2, 2.4, { up: [0, 1, 0], seed: 498, worn: .32, round: .36 }));
  c.put(pole([-34, 4, 22], [34, 4, 22], 2.55, 2.55, { seed: 499 }));
  c.put(pole([0, -40, 29], [4, -46, 0], 1.8, 1.6, { seed: 500 }));
  c.of({ stuff: 'iron' });
  for (const s of [-1, 1]) {
    c.put(hoop([s * 20, 4, 22], [1, 0, 0], 3.1, .55), .08);
    c.put(brick([s * 23, 49.4, 38], [2.2, .5, 1.8], .15), .06);
  }
  return c;
}

function pilloryShape() {  // weathered oak pillory with REAL carved neck & wrist holes, iron hardware & top sign board (origin d=78, w=0, z=0)
  const c = new Lump(), r = lots(510);
  // 2 sleeper timbers + 8 uneven platform planks (x=-30..+30, y=-40..+40, z=0..11.2)
  for (const [sx, s] of [[-25, 511], [25, 512]]) c.put(wood([sx, -39, 4], [sx, 39, 4], 5.6, 8.2, { up: [0, 0, 1], seed: s, worn: .34, round: .55 }));
  for (let i = 0; i < 8; i++) {
    const x = -26.5 + i * 7.6 + (r() - .5) * .3;
    c.put(wood([x, -40, 9.6], [x + (r() - .5) * .4, 40, 9.6 + (r() - .5) * .3], 7.2, 3.2, { up: [0, 0, 1], seed: 515 + i, worn: .34, round: .42 }));
  }
  // 2 heavy hand-hewn uprights + side knee braces
  for (const s of [-1, 1]) {
    c.put(wood([0, s * 33.5, 10], [.3 * s, s * 33.2, 78], 7.2, 7.2, { up: [1, 0, 0], seed: 525 + s, worn: .36, round: .6 }));
    c.put(wood([0, s * 33.5, 29], [16, s * 33.5, 11], 4.2, 4.0, { up: [0, 1, 0], seed: 528 + s, worn: .3 }));
  }
  // Lower & upper yoke beams (x=-2.6..+2.6, y=-30..+30, z=48..57.5 and 58..67.5) with REAL carved head & wrist holes!
  c.put(wood([0, -30, 52.7], [0, 30, 52.8], 9.4, 5.2, { up: [1, 0, 0], seed: 532, worn: .32, round: .48 }));
  c.put(wood([0, -30, 62.8], [0, 30, 62.6], 9.4, 5.2, { up: [1, 0, 0], seed: 533, worn: .32, round: .48 }));
  c.cut(stick([-5, 0, 57.8], [5, 0, 57.8], 5.6, 5.6), .25);          // carved neck hole
  for (const sy of [-1, 1]) c.cut(stick([-5, sy * 17, 57.8], [5, sy * 17, 57.8], 3.0, 3.0), .2);  // carved wrist holes
  // Upper weathered plank sign backing (front face x = 1.3 -> d = 79.3, right behind board(a, 79.4, ...))
  for (let i = 0; i < 3; i++) {
    const z = 81.8 + i * 7.6;
    c.put(wood([.1, -36, z], [.1, 36, z + (r() - .5) * .3], 7.3, 2.4, { up: [1, 0, 0], seed: 536 + i, worn: .30, round: .32 }));
  }
  // Forged iron hinge strap & padlock hasp
  c.of({ stuff: 'iron' });
  c.put(brick([2.7, -26.5, 58], [.7, 2.4, 6.2], .2), .08);
  c.put(brick([2.7, 26.5, 58], [.7, 2.2, 5.6], .2), .08);
  c.put(hoop([3.3, -26.5, 55.5], [1, 0, 0], 1.5, .42), .06);
  return c;
}

function priceBoardShape() {  // weathered oak posts, rough plank backing & mossy shingled gable cap for PAY HERE
  const c = new Lump(), r = lots(550);
  for (const sy of [-1, 1]) c.put(wood([-2.2, sy * 44.5, 0], [-2.0 + .3 * sy, sy * 44.2, 102], 5.4, 4.8, { up: [1, 0, 0], seed: 551 + sy, worn: .36, round: .55 }));
  for (let i = 0; i < 7; i++) {
    const z = 30.8 + i * 10.2;
    c.put(wood([.2, -50, z], [.2, 50, z + (r() - .5) * .35], 9.9, 2.5, { up: [1, 0, 0], seed: 555 + i, worn: .32, round: .35 }));
  }
  // Shingled gable rain cap (y = -56..+56, z = 95..112)
  for (const sy of [-1, 1]) {
    const p = wood([0, 0, 110.2], [0, sy * 56.5, 96.5], 17.5, 4.0, { up: [0, 0, 1], seed: 565 + sy, worn: .32, round: .4 });
    p.tag = { stuff: 'shingle', seed: 565 + sy };
    c.put(p, .15);
  }
  c.put(pole([-8.5, 0, 111.5], [8.5, 0, 111.5], 2.0, 2.0, { seed: 570 }), .12);
  c.of({ stuff: 'iron' });
  for (const sy of [-1, 1]) for (const z of [34, 62, 90]) c.add(ball([1.5, sy * 44.5, z], .45), .05);
  return c;
}

function noticeBoardShape() {  // weathered oak noticeboard frame, vertical boards & sloped shingled rain hood
  const c = new Lump(), r = lots(575);
  for (const sy of [-1, 1]) c.put(wood([3.0, sy * 44, 0], [3.0, sy * 43.8, 97], 4.6, 4.4, { up: [1, 0, 0], seed: 576 + sy, worn: .35, round: .5 }));
  for (const z of [32, 90]) c.put(wood([3.4, -45.5, z], [3.4, 45.5, z + .3], 4.4, 3.6, { up: [1, 0, 0], seed: 580 + z, worn: .30 }));
  for (let i = 0; i < 9; i++) {
    const y = -37.2 + i * 9.3 + (r() - .5) * .25;
    c.put(wood([2.6, y, 33.5], [2.6, y, 88.5], 9.0, 2.4, { up: [1, 0, 0], seed: 585 + i, worn: .32, round: .32 }));
  }
  const hood = wood([-.5, 0, 101.5], [16.5, 0, 94.8], 101, 3.2, { up: [0, 0, 1], seed: 595, worn: .30, round: .4 });
  hood.tag = { stuff: 'shingle', seed: 595 };
  c.put(hood, .15);
  return c;
}

// --- Atlas 4 (props4.json): 9 Weathered Chapel & Yard Furniture Pieces --------------------------------
function pewShape() {  // carved medieval oak chapel pew with gothic poppyhead finials (y=-52..+52, x=0..19, z=0..50)
  const c = new Lump(), r = lots(601);
  // Two carved bench ends (y = ±50.5) with sloped back & poppyhead trefoil finials
  for (const sy of [-1, 1]) {
    const y = sy * 50.2;
    c.put(wood([9.0, y, 0], [8.8, y, 20.5], 17.6, 3.4, { up: [0, 1, 0], seed: 602 + sy, worn: .30, round: .45 }));
    c.put(wood([2.5, y, 19.5], [1.6, y, 41.5], 5.2, 3.4, { up: [0, 1, 0], seed: 605 + sy, worn: .28, round: .45 }), .2);
    // Sculpted Gothic poppyhead trefoil finial on top of each bench end
    c.put(egg([1.6, y, 45.2], [2.7, 1.85, 4.6]), .35);
    c.put(egg([1.6, y, 49.4], [1.3, 1.5, 1.9]), .25);
    for (const sx of [-1, 1]) c.put(egg([1.6 + sx * 2.1, y, 44.6], [1.3, 1.55, 1.6]), .25);
    c.put(wood([-1.2, y, 1.8], [19.5, y, 1.8], 4.4, 3.6, { up: [0, 0, 1], seed: 608 + sy, worn: .32, round: .4 }));
  }
  // Slightly worn hand-planed seat plank (x = 2.6..18.6, z = 15.8..18.8) + under-stretcher
  c.put(wood([10.5, -49.5, 17.3], [10.5, 49.5, 17.2], 15.8, 3.0, { up: [0, 0, 1], seed: 612, worn: .34, round: .45 }));
  c.put(wood([10.0, -49.5, 8.2], [10.0, 49.5, 8.1], 4.2, 2.8, { up: [1, 0, 0], seed: 613, worn: .26, round: .38 }));
  // Two weathered backrest planks with iron nail studs
  c.put(wood([1.4, -49.5, 26.2], [1.3, 49.5, 26.4], 6.8, 2.2, { up: [1, 0, 0], seed: 614, worn: .32, round: .35 }));
  c.put(wood([1.2, -49.5, 35.2], [1.1, 49.5, 35.0], 6.8, 2.2, { up: [1, 0, 0], seed: 615, worn: .32, round: .35 }));
  c.of({ stuff: 'iron' });
  for (const sy of [-1, 1]) for (const z of [17.3, 26.2, 35.2]) c.add(ball([2.6, sy * 48.2, z], .42), .05);
  return c;
}

function tableShape() {  // heavy medieval 3-plank oak trestle table (x=-16..+16, y=-32..+32, z=0..31)
  const c = new Lump(), r = lots(620);
  for (let i = 0; i < 3; i++) {
    const x = -10.5 + i * 10.5;
    c.put(wood([x, -32, 29.3], [x + (r() - .5) * .3, 32, 29.3], 10.2, 3.4, { up: [0, 0, 1], seed: 621 + i, worn: .34, round: .48 }));
  }
  for (const sy of [-1, 1]) {
    const y = sy * 24.5;
    for (const sx of [-1, 1]) c.put(wood([sx * 10.5, y, 0], [sx * 9.8, y, 28], 4.6, 4.4, { up: [1, 0, 0], seed: 626 + sy * 2 + sx, worn: .32, round: .5 }));
    c.put(wood([-13.5, y, 2.2], [13.5, y, 2.2], 4.8, 4.2, { up: [0, 0, 1], seed: 632 + sy, worn: .34, round: .5 }));
    c.put(wood([-11, y, 24.5], [11, y, 24.5], 4.2, 3.6, { up: [0, 0, 1], seed: 635 + sy, worn: .28 }));
  }
  c.put(wood([0, -26.5, 9.2], [0, 26.5, 9.2], 4.4, 4.0, { up: [0, 0, 1], seed: 638, worn: .36, round: .48 }));
  return c;
}

function benchShape() {  // weathered medieval oak trestle bench (x=-7..+7, y=-29..+29, z=0..18)
  const c = new Lump();
  c.put(wood([0, -29, 16.5], [.2, 29, 16.5], 14.2, 3.2, { up: [0, 0, 1], seed: 641, worn: .38, round: .52 }));
  for (const sy of [-1, 1]) {
    c.put(wood([0, sy * 22.5, 0], [0, sy * 20.0, 15.5], 12.2, 3.8, { up: [0, 1, 0], seed: 643 + sy, worn: .34, round: .48 }));
    c.put(wood([0, sy * 20.8, 8.5], [0, sy * 12, 15.2], 3.4, 2.8, { up: [1, 0, 0], seed: 646 + sy, worn: .28 }));
  }
  c.put(wood([0, -22, 7.2], [0, 22, 7.2], 3.4, 2.8, { up: [0, 0, 1], seed: 649, worn: .30 }));
  return c;
}

function chairShape() {  // medieval oak ladder-back chair (back at x=-7, facing +x, z=0..42)
  const c = new Lump();
  for (const sy of [-1, 1]) {
    c.put(pole([-6.8, sy * 6.8, 0], [-7.6, sy * 6.9, 42.2], 1.4, 1.25, { seed: 652 + sy }));
    c.put(ball([-7.6, sy * 6.9, 42.6], 1.5), .15);
    c.put(pole([6.5, sy * 6.6, 0], [6.4, sy * 6.6, 16.5], 1.35, 1.25, { seed: 655 + sy }));
    c.put(pole([-6.8, sy * 6.7, 6.2], [6.4, sy * 6.6, 6.4], .95, .95, { seed: 658 + sy }));
  }
  c.put(pole([6.4, -6.6, 8.5], [6.4, 6.6, 8.5], .95, .95, { seed: 661 }));
  c.put(pole([-6.8, -6.8, 8.2], [-6.8, 6.8, 8.2], .95, .95, { seed: 662 }));
  // 2-plank worn seat
  c.put(wood([-3.4, -8.2, 17.2], [-3.4, 8.2, 17.2], 7.8, 2.6, { up: [0, 0, 1], seed: 663, worn: .34, round: .42 }));
  c.put(wood([4.2, -8.4, 17.2], [4.2, 8.4, 17.2], 7.8, 2.6, { up: [0, 0, 1], seed: 664, worn: .36, round: .45 }));
  // 2 weathered backrest slats
  for (const z of [26.8, 36.6]) c.put(wood([-7.2, -6.8, z], [-7.2, 6.8, z + .2], 5.4, 1.8, { up: [1, 0, 0], seed: 665 + z, worn: .30, round: .32 }));
  return c;
}

function chestShape() {  // arched weathered oak & iron-bound storage chest (x=-11..+11, y=-20..+20, z=0..20)
  const c = new Lump();
  c.put(wood([0, -19.5, 7.6], [0, 19.5, 7.6], 21.2, 14.6, { seed: 5, round: .55, worn: .24 }));
  c.put({ c: [0, 0, 15.5], r: 22, tag: { stuff: 'wood', F: [[0, 1, 0], [1, 0, 0], [0, 0, -1]], seed: 7 }, f: (x, y, z) =>
    Math.max(Math.hypot(x * .62, z - 12.2) - 7.8, 14.6 - z, Math.abs(y) - 20.0) + .14 * noise(x * .4, y * .16, z * .4) }, .08);
  c.of({ stuff: 'iron' });
  for (const y of [-14.2, 0, 14.2]) {
    c.put({ c: [0, y, 10], r: 16, f: (x, yy, z) =>
      Math.max(Math.abs(yy - y) - 1.3, Math.min(Math.max(Math.abs(x) - 11.0, Math.abs(z - 7.5) - 7.5), Math.max(Math.hypot(x * .62, z - 12.2) - 8.2, 14.4 - z))) + .06 * noise(x, yy, z) }, .06);
    for (const z of [3.2, 11.6]) c.add(ball([11.2, y, z], .5), .05);
  }
  c.put(brick([11.2, 0, 11.8], [.7, 2.8, 3.2], .3), .1);
  c.nick(stick([12.2, 0, 12.1], [11.0, 0, 12.1], .5), .05);
  for (const sy of [-1, 1]) c.put(hoop([0, sy * 20.4, 9.5], [.4, sy, 0], 2.5, .45), .06);
  return c;
}

function throneShape() {  // Lord Snogomir's carved Gothic oak throne with crimson cushion & golden bell crest (x=0..25, y=-19..+19, z=0..83)
  const c = new Lump();
  // Heavy box base & side panels
  c.put(wood([12.5, -16, 16.8], [12.5, 16, 16.8], 22.5, 4.4, { up: [0, 0, 1], seed: 670, worn: .26, round: .45 }));
  for (const sy of [-1, 1]) {
    const y = sy * 16.6;
    c.put(wood([12.0, y, 0], [12.0, y, 22.5], 24.2, 3.8, { up: [0, 1, 0], seed: 672 + sy, worn: .28, round: .45 }));
    c.put(wood([1.5, y, 32.5], [24.5, y, 32.5], 4.0, 3.6, { up: [0, 0, 1], seed: 675 + sy, worn: .30, round: .55 }));
    c.put(pole([22.2, y, 21.5], [22.2, y, 32.0], 2.1, 1.8, { seed: 678 + sy }));
    c.put(pole([1.8, y, 0], [1.8, y, 71], 2.2, 2.0, { seed: 680 + sy }));
    c.put(egg([1.8, y, 73.2], [2.3, 2.3, 3.4]), .25);
  }
  // High Gothic pointed backrest (x = 0..3.6, y = -16..+16, z = 18..83)
  const G = flatShape([[-16, 18], [16, 18], [16, 68], [0, 83], [-16, 68]]);
  c.put({ c: [1.8, 0, 50], r: 38, tag: { stuff: 'wood', F: [[0, 0, 1], [0, 1, 0], [1, 0, 0]], seed: 684 }, f: (x, y, z) =>
    Math.max(G(y, z) - .2, Math.abs(x - 1.8) - 1.9) + .16 * noise(x, y * .2, z * .2) }, .15);
  // Crimson velvet/damask seat cushion & backrest upholstery
  c.of({ stuff: 'felt' });
  c.put(brick([13.5, 0, 20.6], [9.5, 13.0, 2.2], 1.4), .2);
  c.put(brick([3.6, 0, 39.5], [1.2, 11.4, 15.2], .8), .15);
  // Golden bell crest embossed on upper backrest
  c.of({ stuff: 'brass' });
  const B = flatShape([[-6.4, -5.6], [6.4, -5.6], [5.0, -3.2], [3.6, 2.8], [2.0, 5.4], [1.0, 6.2], [-1.0, 6.2], [-2.0, 5.4], [-3.6, 2.8], [-5.0, -3.2]]);
  c.put({ c: [3.9, 0, 63], r: 8, f: (x, y, z) => Math.max(B(y, z - 63) - .1, Math.abs(x - 3.9) - .85) }, .08);
  c.put(ball([4.0, 0, 56.2], 1.3), .1);
  return c;
}

function spearRackShape() {  // weathered oak rack + 3 ash spears & 1 medieval halberd (y=-17..+17, x=0..15, z=0..101)
  const c = new Lump();
  for (const sy of [-1, 1]) c.put(wood([4.2, sy * 15.5, 0], [4.2, sy * 15.5, 62], 4.2, 4.0, { up: [1, 0, 0], seed: 691 + sy, worn: .32, round: .45 }));
  for (const z of [14, 56]) c.put(wood([6.2, -16.5, z], [6.2, 16.5, z + .2], 7.6, 4.0, { up: [0, 0, 1], seed: 694 + z, worn: .30, round: .42 }));
  // 4 tall ash shafts leaning gently into the rack
  const ys = [-11.5, -3.8, 3.8, 11.5];
  ys.forEach((y, k) => {
    c.put(pole([12.2, y, .5], [5.2, y + (k % 2 ? .4 : -.4), 90], 1.05, .95, { seed: 700 + k }));
  });
  // Forged steel spearheads + halberd axe blade on shaft #2 (y = -3.8)
  c.of({ stuff: 'steel' });
  ys.forEach((y, k) => {
    const ty = y + (k % 2 ? .4 : -.4);
    c.put(stick([5.3, ty, 88.5], [4.6, ty, 100.8], 1.65, .25), .12);
    c.put(egg([5.0, ty, 93.2], [1.9, .8, 4.2]), .12);
  });
  // Halberd axe head & back spike on shaft #2
  const H = flatShape([[5.2, 76], [14.8, 72.5], [15.8, 86.5], [5.2, 84.5]]);
  c.put({ c: [10, -3.4, 80], r: 10, f: (x, y, z) => Math.max(H(x, z), Math.abs(y + 3.4) - .65) }, .1);
  c.put(stick([4.8, -3.4, 81], [0.5, -3.4, 83.2], 1.1, .3), .1);
  return c;
}

function barrowShape() {  // weathered wooden wheelbarrow with spoked front wheel & dark garden soil (x=-44..+39, y=-16..+16, z=0..35)
  const c = new Lump();
  // Two long tapered rough oak handles + stub legs
  for (const sy of [-1, 1]) {
    c.put(pole([30, sy * 5.2, 9.5], [-44, sy * 12.2, 25], 1.8, 1.5, { seed: 711 + sy }));
    c.put(pole([-15, sy * 11, 16], [-17, sy * 11.5, 0], 1.85, 1.55, { seed: 714 + sy }));
  }
  // Flared weathered plank tray (x=-17..+20, y=-14.5..+14.5, z=14..27)
  c.put(wood([-14.5, 0, 15.2], [17.5, 0, 15.2], 23.0, 2.4, { up: [0, 0, 1], seed: 718, worn: .32, round: .4 }));
  for (const sy of [-1, 1]) {
    c.put(wood([-16, sy * 13.4, 21.4], [18.5, sy * 13.4, 21.4], 12.8, 2.4, { up: [0, sy * .96, -.28], seed: 720 + sy, worn: .36, round: .38 }));
  }
  c.put(wood([18.4, -13.5, 21.5], [18.4, 13.5, 21.5], 12.8, 2.4, { up: [.94, 0, -.34], seed: 723, worn: .34, round: .38 }));
  c.put(wood([-15.8, -13.0, 21.4], [-15.8, 13.0, 21.4], 12.4, 2.4, { up: [-.96, 0, -.28], seed: 724, worn: .34, round: .38 }));
  // Front spoked wheel in X-Z plane at (30, 0, 9.5), r = 8.8
  c.put(pole([30, -3.5, 9.5], [30, 3.5, 9.5], 2.0, 2.0, { seed: 726 }));
  for (let k = 0; k < 6; k++) {
    const a = k * Math.PI / 3;
    c.put(pole([30, 0, 9.5], [30 + Math.cos(a) * 8.0, 0, 9.5 + Math.sin(a) * 8.0], .85, .75, { seed: 728 + k }), .1);
  }
  c.put({ c: [30, 0, 9.5], r: 10, tag: { stuff: 'wood', F: [[1, 0, 0], [0, 0, 1], [0, 1, 0]], seed: 735 }, f: (x, y, z) =>
    Math.max(Math.abs(Math.hypot(x - 30, z - 9.5) - 7.8) - 1.0, Math.abs(y) - 1.35) }, .08);
  c.of({ stuff: 'iron' });
  c.put({ c: [30, 0, 9.5], r: 10, f: (x, y, z) => Math.max(Math.abs(Math.hypot(x - 30, z - 9.5) - 8.8) - .42, Math.abs(y) - 1.25) }, .06);
  // Heaped mossy dark garden soil inside tray
  c.of({ stuff: 'soil' });
  c.put({ c: [1, 0, 25], r: 22, f: (x, y, z) => Math.max(egg([1, 0, 23.5], [16.5, 12.2, 10.2]).f(x, y, z) + .7 * noise(x * .25, y * .25, z * .35), 16.5 - z) }, .2);
  return c;
}

function candlestickShape() {  // forged wrought-iron tripod floor candlestick (z = 0..47.8)
  const c = new Lump({ stuff: 'iron' });
  for (let k = 0; k < 3; k++) {
    const a = (90 + 120 * k) * rad, cx = Math.cos(a), sy = Math.sin(a);
    c.chain([[cx * 8.2, sy * 8.2, 1.0], [cx * 6.5, sy * 6.5, 3.6], [cx * 3.2, sy * 3.2, 6.2], [0, 0, 10.5]], [1.0, 1.1, 1.15, 1.25], .2);
    c.put(ball([cx * 8.4, sy * 8.4, 1.1], 1.15), .1);
  }
  c.put(stick([0, 0, 7.5], [0, 0, 46.0], 1.3, 1.15), .15);
  for (const [z, r] of [[11, 2.0], [26, 1.85], [40, 1.75]]) c.put(egg([0, 0, z], [r, r, 1.3]), .15);
  c.put(lathe([0, 0, 45.2], [[0, 0], [2.4, 0], [5.8, 1.8], [5.9, 2.5], [5.1, 2.6], [2.4, 1.1], [0, 1.0]], .08), .1);
  return c;
}

const PROPS3 = {
  wheel: () => ({ wood: { clay: wheelShape(22), box: [-4.5, -23.5, -23.5, 4.5, 23.5, 23.5], step: .42, want: 2200, dense: .9 } }),
  tollbooth: () => ({ wood: { clay: tollBoothShape(), box: [-52, -66, -1, 59, 66, 110], step: .85, want: 5600, dense: .52 } }),
  tollpole: () => ({ pole: { clay: tollPoleShape(), box: [-10, -24, -1, 10, 76, 122], step: .52, want: 2200, dense: .75 } }),
  crashedcart: () => ({ wood: { clay: crashedCartShape(), box: [-13, -60, -1, 30, 102, 64], step: .62, want: 4200, dense: .62 } }),
  cart: () => ({ wood: { clay: cartShape(), box: [-36, -98, -1, 36, 54, 56], step: .62, want: 4200, dense: .62 } }),
  pillory: () => ({ wood: { clay: pilloryShape(), box: [-33, -43, -1, 33, 43, 104], step: .62, want: 3600, dense: .68 } }),
  priceboard: () => ({ wood: { clay: priceBoardShape(), box: [-12, -59, -1, 12, 59, 116], step: .68, want: 3200, dense: .62 } }),
  noticeboard: () => ({ wood: { clay: noticeBoardShape(), box: [-3, -53, -1, 19, 53, 106], step: .65, want: 3000, dense: .65 } }),
};

const PROPS4 = {
  pew: () => ({ wood: { clay: pewShape(), box: [-2, -54, -1, 22, 54, 53], step: .52, want: 3200, dense: .78 } }),
  table: () => ({ wood: { clay: tableShape(), box: [-18, -34, -1, 18, 34, 33], step: .48, want: 2600, dense: .82 } }),
  bench: () => ({ wood: { clay: benchShape(), box: [-9, -31, -1, 9, 31, 20], step: .40, want: 1800, dense: .92 } }),
  chair: () => ({ wood: { clay: chairShape(), box: [-10, -10, -1, 10, 10, 45], step: .36, want: 1800, dense: 1.0 } }),
  chest: () => ({ wood: { clay: chestShape(), box: [-13, -23, -1, 14, 23, 22], step: .38, want: 1900, dense: .95 } }),
  throne: () => ({ wood: { clay: throneShape(), box: [-2, -21, -1, 27, 21, 86], step: .50, want: 3400, dense: .78 } }),
  spearrack: () => ({ wood: { clay: spearRackShape(), box: [-2, -19, -1, 18, 19, 103], step: .48, want: 2800, dense: .82 } }),
  barrow: () => ({ wood: { clay: barrowShape(), box: [-46, -18, -1, 41, 18, 37], step: .48, want: 2800, dense: .84 } }),
  candlestick: () => ({ iron: { clay: candlestickShape(), box: [-10, -10, -1, 10, 10, 50], step: .32, want: 1400, dense: 1.0, metal: 'iron' } }),
};

// --- Atlas 5 (props5.json): 10 Siege, Decay & Environmental Storytelling Props -----------------------
function debrisPileShape() {  // dense corner heap of splintered oak beams, jagged planks & broken limestone blocks (78x54x26)
  const c = new Lump(), r = lots(801);
  // Low irregular mound of dark dirt & mortar rubble
  c.of({ stuff: 'soil' });
  c.put({ c: [0, 0, 3], r: 42, f: (x, y, z) => Math.max(egg([0, 0, .5], [34, 24, 6.8]).f(x, y, z) + 1.5 * noise(x * .16, y * .16, z * .24), -z) }, .35);
  // Jagged broken limestone masonry blocks piled high
  c.of({ stuff: 'stone' });
  for (let i = 0; i < 16; i++) {
    const a = r() * 6.283, d = 3 + r() * 24, px = Math.cos(a) * d * 1.05, py = Math.sin(a) * d * .75, pz = 3.2 + (1 - d / 30) * 12 * r();
    const s = 3.6 + r() * 4.0, F = spin(r() * 360, (r() - .5) * 45, (r() - .5) * 45);
    c.put({ c: [px, py, pz], r: s * 1.9, f: (x, y, z) => brick([px, py, pz], [s * 1.25, s * .95, s * .75], .55, F).f(x, y, z) + .5 * noise(x * .5, y * .5, z * .5) }, .2);
  }
  // Chaotic criss-crossing splintered roof beams & broken planks jutting sharply up & out of the rubble
  for (let i = 0; i < 18; i++) {
    const a = r() * 6.283, len = 20 + r() * 28, cx = (r() - .5) * 26, cy = (r() - .5) * 18;
    const z0 = 3.5 + r() * 9, z1 = z0 + (r() - .25) * 19;
    const p0 = [cx - Math.cos(a) * len * .5, cy - Math.sin(a) * len * .5, Math.max(2.0, z0)];
    const p1 = [cx + Math.cos(a) * len * .5, cy + Math.sin(a) * len * .5, Math.max(2.4, Math.min(25, z1))];
    c.put(wood(p0, p1, 3.8 + r() * 3.4, 2.0 + r() * 1.6, { up: [0, 0, 1], seed: 805 + i, worn: .48, round: .30 }), .12);
  }
  return c;
}

function scatterFloorShape() {  // low walk-over floor clutter: splintered boards, broken shingles & cobble stones (64x48x5.5)
  const c = new Lump(), r = lots(830);
  for (let i = 0; i < 10; i++) {
    const a = r() * 6.283, len = 14 + r() * 22, cx = (r() - .5) * 38, cy = (r() - .5) * 28;
    const z0 = 1.0 + r() * 1.4, z1 = 1.0 + r() * 2.8;
    const p0 = [cx - Math.cos(a) * len * .5, cy - Math.sin(a) * len * .5, z0];
    const p1 = [cx + Math.cos(a) * len * .5, cy + Math.sin(a) * len * .5, z1];
    c.put(wood(p0, p1, 2.8 + r() * 2.6, 1.4 + r() * .8, { up: [0, 0, 1], seed: 831 + i, worn: .45, round: .26 }), .08);
  }
  c.of({ stuff: 'stone' });
  for (let i = 0; i < 14; i++) {
    const px = (r() - .5) * 54, py = (r() - .5) * 40, sx = 1.8 + r() * 2.4, sy = 1.5 + r() * 2.0, sz = 1.2 + r() * 1.4;
    c.put(egg([px, py, sz * .65], [sx, sy, sz], spin(r() * 360, 0, 0)), .1);
  }
  return c;
}

function barricadeShape() {  // desperate failed medieval barricade: overturned table, smashed planks, barrel & jammed beams (88x52x54)
  const c = new Lump(), r = lots(860);
  // Overturned heavy oak tabletop tilted diagonally as the shield core
  for (let i = 0; i < 3; i++) {
    const z = 14 + i * 10.5, x = -2 + i * 2.8;
    c.put(wood([x, -34, z], [x + 1.5, 32, z - 3.5], 9.8, 3.2, { up: [.92, 0, -.38], seed: 861 + i, worn: .40, round: .42 }), .1);
  }
  // Jutting table legs pointing forward & askew
  for (const [sy, sz] of [[-24, 14], [22, 12], [-24, 34], [22, 32]]) {
    c.put(wood([3, sy, sz], [21, sy + (r() - .5) * 4, sz - 5 + (r() - .5) * 4], 4.2, 4.0, { up: [0, 0, 1], seed: 868 + sy + sz, worn: .38 }));
  }
  // Jagged diagonal brace timbers & smashed bench boards wedged in front and behind
  for (const [p0, p1, w, t, s] of [
    [[22, -36, 1.5], [-10, -18, 48], 5.2, 3.6, 875],
    [[20, 34, 1.5], [-8, 16, 46], 5.0, 3.4, 876],
    [[-16, -40, 2], [18, 12, 32], 6.4, 2.4, 877],
    [[14, -26, 4], [-18, 36, 38], 6.0, 2.4, 878],
    [[-12, -30, 38], [16, 26, 51], 5.6, 2.5, 879],
    [[18, -8, 1.8], [-12, 38, 16], 6.8, 2.4, 880],
  ]) c.put(wood(p0, p1, w, t, { up: [0, 0, 1], seed: s, worn: .46, round: .38 }), .12);
  // Stove-in oak barrel & rubble anchoring the right flank
  const bar = lathe([-4, 24, 11], [[0, -11], [9.5, -11], [11.5, 0], [9.5, 11], [0, 11]], .3, spin(22, 82, 15));
  bar.tag = { stuff: 'wood', F: [[1, 0, 0], [0, 1, 0], [0, 0, 1]], seed: 885 };
  c.put(bar, .15);
  c.of({ stuff: 'iron' });
  for (const d of [-7, 7]) c.put(hoop([-4 + d * .9, 24 + d * .35, 11], [.92, .38, .12], 10.6, .5), .08);
  c.of({ stuff: 'stone' });
  for (let i = 0; i < 6; i++) c.put(egg([(r() - .5) * 32, (r() - .5) * 64, 3 + r() * 4], [4.5, 3.8, 3.2], spin(r() * 360, 0, 0)), .15);
  return c;
}

function scaffoldShape() {  // sagging overhanging medieval timber scaffold / covered awning frame (x=0..46, y=-54..+54, z=0..124)
  const c = new Lump(), r = lots(900);
  // 2 tall rough-hewn front uprights + 2 wall-side posts (with diagonal cross-bracing)
  for (const sy of [-1, 1]) {
    c.put(pole([40, sy * 48, 0], [41.5 + sy * .6, sy * 47.2, 122], 2.9, 2.5, { seed: 901 + sy }));
    c.put(pole([4, sy * 48, 0], [4, sy * 48, 122], 2.8, 2.5, { seed: 904 + sy }));
    c.put(pole([4, sy * 48, 92], [44, sy * 48, 88], 2.6, 2.4, { seed: 907 + sy }));           // sagging bearer beam
    c.put(pole([4, sy * 48, 56], [39, sy * 48, 89], 2.0, 1.8, { seed: 910 + sy }));           // diagonal knee brace
    c.put(pole([40, sy * 48, 28], [40, sy * 18, 88], 1.8, 1.7, { seed: 913 + sy }));          // front X-brace
  }
  c.put(pole([40, -52, 88], [41, 52, 89.5], 2.5, 2.4, { seed: 916 }));                         // front ledger
  c.put(pole([40, -52, 118], [41, 52, 117], 2.3, 2.2, { seed: 917 }));                         // upper tie rail
  // 4 uneven weathered scaffolding deck planks overhead (one broken/protruding past the post!)
  for (let i = 0; i < 4; i++) {
    const x = 9 + i * 9.8, sag = (i === 2 ? -1.4 : 0), lenR = i === 1 ? 58 : 53;
    c.put(wood([x, -53, 92.2 + sag], [x + (r() - .5) * .6, lenR, 91.4 + sag], 8.8, 2.4, { up: [0, 0, 1], seed: 920 + i, worn: .40, round: .38 }));
  }
  // Hemp lashings at joints
  for (const sy of [-1, 1]) {
    tie(c, loop([40.5, sy * 47.6, 88.5], [1, 0, 0], 3.4, 3.4, 2, 1.2, 930 + sy, 14), .55);
    tie(c, loop([40.5, sy * 47.6, 117.5], [1, 0, 0], 3.0, 3.0, 2, 1.0, 933 + sy, 14), .5);
  }
  return c;
}

function brokenFenceShape() {  // jagged defensive medieval stake barricade / broken palisade chokepoint (x=-14..+14, y=-44..+44, z=0..58)
  const c = new Lump(), r = lots(940);
  // 9 sharpened weathered oak stakes at uneven heights & leaning angles (one snapped mid-height!)
  for (let i = 0; i < 9; i++) {
    const y = -38 + i * 9.5 + (r() - .5) * 1.4, leanX = (r() - .5) * 9, leanY = (r() - .5) * 4;
    const h = i === 4 ? 29 : (i === 7 ? 38 : 48 + r() * 11);
    c.put(pole([leanX * .2, y, 0], [leanX, y + leanY, h], 2.55, .65, { seed: 941 + i }));
  }
  // 2 crooked horizontal cross-rails + diagonal rear prop stakes
  c.put(wood([2.5, -42, 18], [3.5, 42, 20.5], 5.2, 2.2, { up: [1, 0, 0], seed: 952, worn: .42, round: .35 }));
  c.put(wood([2.5, -42, 36], [3.2, 18, 34.5], 5.0, 2.2, { up: [1, 0, 0], seed: 953, worn: .46, round: .35 })); // broken half-rail
  for (const sy of [-28, 26]) c.put(pole([-13, sy, 0], [2, sy, 32], 2.0, 1.6, { seed: 955 + sy }));
  c.of({ stuff: 'iron' });
  for (const sy of [-38, -19, 0, 19, 38]) c.add(ball([4.4, sy, 19], .55), .05);
  return c;
}

function burnPileShape() {  // smoldering charred wood, glowing ember cracks & grey ash mound (66x54x20)
  const c = new Lump(), r = lots(980);
  c.of({ stuff: 'ash' });
  c.put({ c: [0, 0, 4], r: 36, f: (x, y, z) => Math.max(egg([0, 0, 1.5], [29, 23, 8.8]).f(x, y, z) + 1.2 * noise(x * .18, y * .18, z * .28), -z) }, .35);
  c.of({ stuff: 'char' });
  for (let i = 0; i < 11; i++) {
    const a = r() * 6.283, len = 14 + r() * 18, cx = (r() - .5) * 20, cy = (r() - .5) * 16;
    const z0 = 2.0 + r() * 5, z1 = z0 + (r() - .3) * 11;
    const b = wood([cx - Math.cos(a) * len * .5, cy - Math.sin(a) * len * .5, Math.max(1.5, z0)],
                   [cx + Math.cos(a) * len * .5, cy + Math.sin(a) * len * .5, Math.max(1.8, Math.min(18, z1))],
                   3.4 + r() * 2.4, 2.2 + r() * 1.4, { up: [0, 0, 1], seed: 981 + i, worn: .52, round: .4 });
    b.tag = { stuff: 'char', seed: 981 + i };
    c.put(b, .15);
  }
  return c;
}

function breachShape() {  // jagged splintered planks nailed across a damaged zombie entry breach (x=0..11, y=-44..+44, z=0..76)
  const c = new Lump(), r = lots(1000);
  // Rough dark frame timbers with jagged broken boards criss-crossing at desperate angles
  for (const sy of [-1, 1]) c.put(wood([2.5, sy * 41, 0], [2.8, sy * 40.5, 75], 5.6, 4.8, { up: [1, 0, 0], seed: 1001 + sy, worn: .42 }));
  for (const [p0, p1, w, s] of [
    [[4.8, -43, 14], [5.4, 43, 21], 7.4, 1005],
    [[5.6, -42, 34], [4.9, 43, 28], 7.0, 1006],
    [[4.8, -43, 52], [5.8, 38, 61], 7.6, 1007],
    [[6.8, -41, 44], [6.4, 42, 47], 6.4, 1008],
    [[7.4, -26, 6], [6.8, 12, 72], 6.0, 1009],
  ]) c.put(wood(p0, p1, w, 2.4, { up: [1, 0, 0], seed: s, worn: .50, round: .32 }), .1);
  // Broken stone chunks around the sill
  c.of({ stuff: 'stone' });
  for (let i = 0; i < 6; i++) c.put(egg([5 + r() * 4, -36 + i * 14, 2.4 + r() * 2], [3.6, 4.2, 2.8], spin(r() * 180, 0, 0)), .15);
  return c;
}

function tatteredDrapeShape() {  // heavy ragged crimson castle curtain shredded at bottom, hanging from rod (z=0..-92)
  const zBot = u => -68 - 22 * Math.abs(Math.sin(u * 9.5 + .6)) * (0.4 + .6 * Math.sin(u * 3.14));
  return sheet((u, v) => {
    const y = (u - .5) * 46 * (1 - .14 * Math.sin(v * Math.PI));
    const z = -1 + v * (zBot(u) + 1);
    const fold = 2.8 * Math.sin(u * Math.PI * 7 + .4) * ramp(0, .2, v) + 2.2 * (v ** 1.4) + 1.1 * Math.sin(v * 5 + u * 4) * v;
    return [2.5 + fold, y, z];
  }, 24, 30, { stuff: 'drape', seed: 1020 });
}

const PROPS5 = {
  debris: () => ({ pile: { clay: debrisPileShape(), box: [-42, -32, -1, 42, 32, 26], step: .56, want: 3600, dense: .72 } }),
  scatter: () => ({ floor: { clay: scatterFloorShape(), box: [-35, -26, -1, 35, 26, 8], step: .42, want: 2200, dense: .82 } }),
  barricade: () => ({ pile: { clay: barricadeShape(), box: [-32, -46, -1, 32, 46, 56], step: .62, want: 4200, dense: .65 } }),
  scaffold: () => ({ wood: { clay: scaffoldShape(), box: [-2, -60, -1, 48, 62, 125], step: .75, want: 4200, dense: .58 } }),
  fence: () => ({ wood: { clay: brokenFenceShape(), box: [-18, -46, -1, 16, 46, 62], step: .52, want: 2800, dense: .76 } }),
  burnpile: () => ({ ash: { clay: burnPileShape(), box: [-36, -30, -1, 36, 30, 22], step: .52, want: 2800, dense: .76 } }),
  breach: () => ({ wood: { clay: breachShape(), box: [-2, -46, -1, 14, 46, 78], step: .56, want: 3000, dense: .74 } }),
  drape: () => ({ cloth: { skin: tatteredDrapeShape(), dense: .72 } }),
};

// --- Atlas 6 (props6.json): the fallen guards, the scarecrow, the washtubs, and the small things in the yards -----------------
// The guards lie along x, with their heads at the front. Two of them: one fell on his back, the other was crawling
const along = col => ({ c: [col.c[2], 0, 2], r: col.r, f: (folds, slope) => { const q = col.solid(folds, slope).f; return (x, y, z) => q(z, y, x); } });
const facing = (up, side = [0, 0, 1]) => { const Z = unit(up), X = unit(plus(side, Z, -dot(side, Z))); return [X, cross(Z, X), Z]; };   // for place: which way its own up points, and about which way its front does
const TORSO = new Column([[-22, 1, 2, 13.4, 14, .8, 0], [-15, 2.5, 2.4, 12.8, 12.6, 1.3, 0], [-7, 4.5, 2.6, 10.6, 10.6, 1.8, 0], [-1, 4.5, 2.6, 8.4, 8.4, 1.8, 0], [1.5, 4.7, 2.6, 8.6, 8.6, 1.9, 0], [6, 6, 2.6, 10, 10, 2, 0], [11, 6.7, 2.6, 10.8, 10.8, 2, 0], [15.5, 5.8, 2.6, 10.4, 10.4, 2, 0], [18.6, 3.6, 2.4, 6.4, 6.4, 2.3, 0], [21, 2.5, 2.2, 3.8, 3.8, 2.4, 0]]);
const GUARDS = {
  back: { face: [.2, .5, .84], top: [1, -.12, 0], head: [25.6, .6, 4.9], tears: [[[9.5, 3.6, 9], [5.4, 4, 4.6]], [[-9, -5, 7], [2.6, 1.3, 2.6]]],
    arms: [{ s: 1, hang: [15, 9.2, 4.4], elbow: [11, 19.4, 2.9], wrist: [18.4, 26.6, 1.7], way: [.75, .66, .06], palm: [0, 0, 1], curl: [.55, .62, .5, .7], thumb: 1 }, { s: -1, hang: [15, -9.2, 4.4], elbow: [3.6, -15.4, 3.6], wrist: [3.2, -5.2, 8.6], way: [.12, 1, -.06], palm: [0, 0, -1], curl: [.3, .36, .32, .4], thumb: -1 }],
    legs: [{ hip: [-6, 5, 3.4], knee: [-21, 8, 4.2], ankle: [-36, 11, 3.2], toe: [-.25, .5, .83], bare: false }, { hip: [-6, -5, 3.6], knee: [-18, -14.6, 6.8], ankle: [-32.6, -12, 3], toe: [-.2, -.86, .47], bare: true }] },
  front: { face: [.34, -.93, .06], top: [.94, .34, .12], head: [25.4, -1, 3.9], tears: [[[10.5, -3.6, 9], [5.6, 1.15, 4]], [[9.5, -.4, 9.4], [6.4, 1.25, 4.3]], [[8.4, 3, 9], [5.2, 1.1, 4]], [[-10, 5, 6.6], [2.4, 1.5, 2.6]]],
    arms: [{ s: 1, hang: [15, 9.2, 4], elbow: [24.6, 15.4, 3.2], wrist: [35.4, 11.6, 1.9], way: [1, -.14, .05], palm: [0, 0, -1], curl: [.34, .42, .36, .5], thumb: -1 }, { s: -1, hang: [15, -9.2, 4], elbow: [18.4, -20.4, 2.9], wrist: [29, -18.6, 1.8], way: [.96, .2, .05], palm: [0, 0, -1], curl: [.5, .44, .5, .62], thumb: 1 }],
    legs: [{ hip: [-6, 5, 3.4], knee: [-12.4, 17, 3.6], ankle: [-26.6, 18.6, 2.8], toe: [-.42, .9, -.06], bare: true }, { hip: [-6, -5, 3.4], knee: [-21, -7, 3.6], ankle: [-36, -8, 2.8], toe: [-.5, -.86, -.04], bare: false }] },
};
function guardCloth(g, seed) {  // his red surcoat. It has fallen in over what's left of him
  const c = new Lump({ stuff: 'surcoat', badge: g === GUARDS.back, seed, tears: g.tears }), body = along(TORSO);
  const fall = (a, h) => { const k = ramp(1, -9, h), q = noise(Math.cos(a) * 1.5, Math.sin(a) * 1.5, h * .06 + seed), belt = Math.exp(-Math.abs(h - .2) / 3.4); return k * (1.05 * Math.sin(9 * a + 3.4 * q + h * .04) + .8 * noise(Math.cos(a) * 3.2, Math.sin(a) * 3.2, h * .07 + seed)) + belt * .62 * Math.sin(19 * a + 4 * q) + (1 - k) * (.85 * noise(Math.cos(a) * 2.6 + h * .09, Math.sin(a) * 2.6, h * .3 + seed) + .42 * Math.sin(h * 1.25 + 5 * noise(a * 1.3, h * .12, seed))) + .2 * noise(Math.cos(a) * 6, Math.sin(a) * 6, h * .6); };
  const f = body.f(fall, .7); c.put({ c: body.c, r: body.r, f: (x, y, z) => Math.max(f(x, y, z), -z, (-16.6 - 3.4 * noise(y * .42, 3, seed) - 1.5 * Math.sin(y * 1.45 + 2 * noise(y * .2, 1, seed)) - x) * .6) });
  c.put({ c: [-1, 0, 3], r: 6, f: () => 9 });
  for (const s of [-1, 1]) { const A = g.arms.find(q => q.s === s), d = unit(less(A.elbow, A.hang)); c.chain([[14.6, s * 7, 5], plus(A.hang, d, 2.6)], [4.2, 3.7], 1.8); c.cut({ c: plus(A.hang, d, 7), r: 5.6, f: (x, y, z) => { const v = less([x, y, z], plus(A.hang, d, 3.9)); return -(dot(v, d) + .8 * noise(x * .7, y * .7, z * .7 + s)); } }, .2); }
  for (const [at, r] of g.tears) { const e = egg(at, r); c.cut({ c: at, r: e.r + 1.4, f: (x, y, z) => e.f(x, y, z) + .95 * noise(x * .62 + seed, y * .62, z * .3) + .34 * noise(x * 1.9, y * 1.9, 4) }, .25); }
  const rnd = lots(seed * 31); for (let i = 0; i < 9; i++) { const x = -13 + rnd() * 9, y = (rnd() - .5) * 17, p = c.land([x, y, 16], [0, 0, -1]); c.cut(egg(p, [1.1 + rnd() * 1.4, .4 + rnd() * .5, .7], spin(rnd() * 60 - 30)), .15); }   // moths
  const hem = []; for (let i = 0; i <= 22; i++) hem.push(c.land([-14.2, -10.6 + i * .965, 15], [0, 0, -1])); stitches(c, hem, .7, .1); return c;
}
function guardMail(g, seed) {  // rings on his shoulders and arms, and a skirt of them under the red
  const c = new Lump({ stuff: 'mail' }); const ruck = (x, y, z) => .5 * noise(x * .35 + seed, y * .35, z * .5) + .24 * noise(x * .9, y * .9, z * .9 + seed);
  for (const A of g.arms) { const d = unit(less(A.wrist, A.elbow)), m = plus(A.hang, less(A.elbow, A.hang), .5); c.chain([plus(A.hang, [-1, -A.s, 0], 1), m, A.elbow, plus(A.elbow, d, 3.4)], [3.5, 3.1, 2.7, 3.1], .9); c.cut({ c: plus(A.elbow, d, 8), r: 6, f: (x, y, z) => { const v = less([x, y, z], plus(A.elbow, d, 3.1)); return -(dot(v, d) + .9 * noise(x * .8, y * .8, z * .8)); } }, .15); c.press(ruck, m, 11); }
  c.put({ c: [21, 0, 2.6], r: 9, f: (x, y, z) => { const q = Math.hypot(x - 20.6, y * .82); return (Math.hypot(q - 4.1, z - 2.7) - 1.55 - .5 * noise(x * .5, y * .5, z + seed)) * .85; } }, .9); c.put(egg([24.6, 0, 1], [5.4, 6.2, 1.5]), 1);
  c.put({ c: [-16, 0, 2], r: 17, f: (x, y, z) => Math.max(Math.abs(y) - 12.4 - 1.2 * Math.sin(x), Math.abs(x + 14.5) - 7.6 - .9 * noise(y * .5, 2, seed), z - 2.3 - .7 * Math.sin(y * .95 + seed) - .4 * noise(x * .5, y * .5, seed), .1 - z) * .6 }, .6); return c;
}
function guardBones(g) {
  const c = new Lump({ stuff: 'bone', old: true }); for (let i = 0; i < 6; i++) { c.put(egg([17.6 + 1.2 * i, 0, 3.2 + .1 * i], [.55, 1.05, .95]), .12); c.put(stick([17.6 + 1.2 * i, 0, 3.7], [17.2 + 1.2 * i, 0, 4.9], .3, .2), .12); }
  for (let k = 0; k < 6; k++) { const x = 15.2 - 2.15 * k, r = 4.7 + .22 * k; c.put({ c: [x, 0, 2.5], r: r + 2, f: (X, y, z) => { const a = Math.hypot(y * .74, z - 2.3) - r; return (Math.hypot(a, (X - x - .32 * Math.abs(y) * .5) * .82) - .38) * .85; } }, .08); } c.put(egg([11, 0, 7], [5, .8, .5]), .2); c.chain([[17, 0, 2.2], [6, 0, 2], [-4, 0, 2.2]], [.95, .95, 1.1], .2);
  for (const A of g.arms) { const d = unit(less(A.wrist, A.elbow)), q = unit(cross(d, [0, 0, 1])), m = plus(A.elbow, less(A.wrist, A.elbow), .5); c.put(ball(A.elbow, 1), .3); for (const s of [-1, 1]) c.chain([plus(A.elbow, q, .5 * s), plus(plus(m, q, .78 * s), [0, 0, .12 * s]), plus(A.wrist, q, .42 * s)], [.52, .38, .44], .08); handBones(c, plus(A.wrist, A.way, .2), A.way, A.palm, A.curl, A.thumb); }
  for (const L of g.legs) if (L.bare) { const q = unit(cross(less(L.ankle, L.knee), [0, 0, 1])), m = plus(L.knee, less(L.ankle, L.knee), .5); c.put(egg(L.knee, [1.5, 1.5, 1.35]), .3); c.chain([L.knee, m, L.ankle], [1.05, .68, .78], .2); c.chain([plus(L.knee, q, 1.1), plus(m, q, 1.35), plus(L.ankle, q, .9)], [.5, .34, .5], .1); } return c;
}
function guardLegs(g, seed) {  // grey hose, torn at one knee, with an iron cup on the other
  const c = new Lump({ stuff: 'hose', seed }); for (const L of g.legs) { const d = unit(less(L.ankle, L.knee)), end = plus(L.knee, d, L.bare ? 1 : 10); c.chain([L.hip, plus(L.hip, less(L.knee, L.hip), .5), L.knee, end], [3.9, 3.3, 2.7, L.bare ? 2.4 : 2.2], 1); c.press((x, y, z) => .5 * noise(x * .5 + seed, y * .5, z * .5) + .34 * Math.sin((x * .8 + y * .5 + z) * 1.3 + 3 * noise(x * .2, y * .2, seed)), L.knee, 13); if (L.bare) c.cut({ c: plus(L.knee, d, 4.6), r: 5, f: (x, y, z) => -(dot(less([x, y, z], plus(L.knee, d, .4)), d) + 1.5 * noise(x * .7, y * .7, z * .7 + seed)) }, .15); } return c;
}
function guardGear(g) {  // belt, purse, scabbard, and boots
  const c = new Lump({ stuff: 'leather' }), up = g === GUARDS.back; c.put({ c: [0, 0, 3], r: 12, f: (x, y, z) => { const [d] = TORSO.side(z, y, x); return Math.max(Math.abs(d - .5) - .42, Math.abs(x - .1 - .07 * y) - 1.25, -z) * .75; } }, .1);
  c.chain([[1.5, -10.4, 3], [-7, -17, 1.9], [-19.5, -25.5, 1.3]], [1.55, 1.4, .95], .2); c.put(egg([-2.6, 6.4, 6.4], [2.3, 2.1, 1.5]), .25); c.put(egg([-1.6, 6.3, 7.4], [1.5, 1.9, .55]), .12);
  for (const L of g.legs) { const d = unit(less(L.ankle, L.knee)), t = unit(plus(L.toe, d, -dot(L.toe, d))), q = cross(d, t), at = (a, b) => plus(plus(L.ankle, d, a), t, b); c.chain([at(-8.4, -.1), at(-4, 0), at(.4, 0)], [2.75, 2.35, 2.1], .5); c.put({ ...hoop(at(-8.6, -.1), d, 2.5, .45) }, .3); c.chain([at(1.2, -1.1), at(1.9, 2.6), at(2, 6.2), at(1.9, 8.6)], [1.95, 1.9, 1.7, 1.15], .7); c.press((x, y, z) => .26 * noise(x * .9, y * .9, z * .9) - .22 * ramp(.5, .2, Math.abs(Math.sin(dot(less([x, y, z], L.ankle), d) * .9 + .5))), L.ankle, 8); c.add({ ...brick(at(3.75, 3), [.34, 5.8, 1.9], .2, [d, t, q]) }, .15); c.put({ ...hoop(at(-.6, .3), plus(d, t, .5), 2.3, .36) }, .15); }
  c.of({ stuff: 'brass' }); const b = c.land([.2, up ? 1 : -3, 15], [0, 0, -1]); c.put({ c: b, r: 2, f: (x, y, z) => Math.max(Math.abs(Math.max(Math.abs(x - b[0]) - 1.25, Math.abs(y - b[1]) - .95)) - .26, Math.abs(z - b[2] - .1) - .3) }, .05); c.put(stick(plus(b, [-1.2, 0, .3]), plus(b, [1.3, 0, .35]), .16), .05); c.of({ stuff: 'iron' }); c.put(stick([-16.4, -23.5, 1.5], [-20.4, -26.1, 1.25], 1.35, .7), .1); c.put({ ...hoop([.6, -11.1, 2.9], [-.8, -.6, -.1], 1.55, .34) }, .1); return c;
}
function guardKnee(g) { const c = new Lump({ stuff: 'iron' }), L = g.legs.find(q => !q.bare), n = unit([.05, 0, 1]); c.put({ c: L.knee, r: 4.6, f: (x, y, z) => { const v = less([x, y, z], plus(L.knee, n, -.3)); return Math.max(Math.abs(size([v[0], v[1] * .96, v[2]]) - 3.5) - .22, .5 - v[2]); } }); c.add(stick(plus(L.knee, [-3, 0, 2.2]), plus(L.knee, [3, 0, 2.2]), .3), .2); return c; }
function snapped(tip) { const c = sword(), rough = (y, z) => 15 + .7 * Math.sin(y * 3.2) + .5 * noise(y * 3, 1, 2); c.cut({ c: [0, 0, tip ? 30 : 6], r: 20, f: (x, y, z) => tip ? rough(y) - z : z - rough(y) - 1 }, .03); return c; }
const fallen = (pose, seed) => { const g = GUARDS[pose], hat = pose === 'back' ? [[34.5, -13.5, 7.5], facing([.7, -.5, -.52], [.6, .2, 1]), 1] : [[8, -33, 1.95], spin(40, 2, -3), 1]; return {
  cloth: { clay: guardCloth(g, seed), box: [-26, -21, -.6, 24, 21, 12], step: .36, want: 3800, dense: 1.15 }, mail: { clay: guardMail(g, seed), box: [-25, -25, -.6, 33, 25, 9], step: .36, want: 2000, dense: 1.15 }, bones: { clay: guardBones(g), box: [-40, -28, -.8, 44, 36, 12], step: .24, want: 3600, dense: 1.15 },
  legs: { clay: guardLegs(g, seed), box: [-34, -20, -1, 0, 22, 12], step: .36, want: 1500 }, gear: { clay: guardGear(g), box: [-46, -30, -1, 14, 32, 14], step: .32, want: 2300, dense: 1.05 }, knee: { clay: guardKnee(g), box: [-27, -14, 0, -15, 14, 10], step: .26, want: 420, metal: 'iron' },
  skull: { clay: (() => { const c = skull(); for (const o of c.ops) if (o[8]?.stuff === 'bone') o[8] = { stuff: 'bone', old: true }; c.tag = { stuff: 'bone', old: true }; return c; })(), box: [-5.2, -4, -6.7, 4.6, 4, 4.5], step: .15, want: 2400, dense: 2.1, place: [g.head, facing(g.top, g.face), 1.12] }, hat: { clay: kettle(), box: [-11, -11, -3.4, 11, 11, 10], step: .3, want: 1200, dense: 1, metal: 'iron', place: hat },
  hilt: { clay: snapped(false), box: [-3, -8, 13, 3, 8, 45], step: .2, want: 800, dense: 1.1, metal: 'iron', place: pose === 'back' ? [[-12.2, 42.6, .9], facing([.95, -.31, .02], [0, 0, 1]), 1] : [[-10, 31, .9], facing([.86, .5, .02], [0, 0, 1]), 1] },
  tip: { clay: snapped(true), box: [-3, -3, -1, 3, 3, 17], step: .2, want: 160, dense: 1.1, metal: 'iron', place: pose === 'back' ? [[-22, 29, .5], facing([.7, .7, 0], [0, 0, 1]), 1] : [[30, 22, .5], facing([.3, .95, 0], [0, 0, 1]), 1] } }; };

// He's the only one in the village who stayed at his post
const COAT = new Column([[15, 9.6, 8.4, 14.6, 14.2, .3, 0], [22, 9, 7.8, 13.6, 13.4, .2, .2], [31, 7.2, 6.4, 11, 11, .1, .1], [37.4, 5.1, 4.9, 8.3, 8.3, 0, 0], [43, 6.6, 6, 10.2, 10.2, .2, 0], [50, 6.5, 5.8, 10.8, 10.8, .1, 0], [55.5, 5, 4.7, 10, 10, 0, 0], [58.6, 3.6, 3.5, 6, 6, 0, 0], [61, 2.9, 2.8, 3.5, 3.5, 0, 0]]);
function coat() {
  const c = new Lump({ stuff: 'rag', hue: [.25, .21, .12], patches: [[[1, -4.6, 27], 2.9, 3.3, [.33, .09, .06]], [[1, 4.4, 47], 2.2, 2.4, [.16, .22, .27]], [[1, 6.4, 22.4], 2, 2.3, [.45, .37, .22]], [[-1, 1, 44], 3.4, 2.8, [.33, .09, .06]]] }), seed = 21;
  c.put(COAT.solid((a, z) => { const q = noise(Math.cos(a) * 1.5, Math.sin(a) * 1.5, z * .05 + 3), k = ramp(38, 26, z), b = Math.exp(-Math.abs(z - 37.4) / 3.2); return k * (1.15 * Math.sin(8 * a + 3.2 * q) + .7 * noise(Math.cos(a) * 3.2, Math.sin(a) * 3.2, z * .05)) + b * .7 * Math.sin(17 * a + 4 * q) + (1 - k) * (.8 * noise(Math.cos(a) * 2.2, Math.sin(a) * 2.2, z * .24) + .3 * noise(Math.cos(a) * 5, Math.sin(a) * 5, z * .5)); }, .7));
  for (const s of [-1, 1]) { c.chain([[0, s * 7.4, 54.4], [.2, s * 15, 54.6], [.3, s * 23, 54.4], [.3, s * 29.4, 54.3]], [4.4, 3.9, 3.7, 4.1], 2.2); for (const [y, z, w, h] of [[13.5, 50.4, 4.4, 4.2], [19.6, 49, 4.6, 5], [26.4, 48.6, 4.2, 6]]) c.put(egg([.3, s * y, z], [1.9, w, h]), 1.8); c.press((x, y, z) => ramp(7, 11, Math.abs(y)) * (.55 * Math.sin(y * 1.15 + 3 * noise(y * .2, x * .3, z * .2)) + .5 * noise(x * .5, y * .4, z * .2 + s)), [0, s * 20, 52], 15);
    c.cut({ c: [0, s * 20, 40], r: 12, f: (x, y, z) => z - 45 - 3.2 * noise(y * .5, 5, s) - 1.6 * Math.sin(y * 1.7 + 2 * noise(y * .3, 2, 2)) }, .15); c.cut({ c: [0, s * 35, 52], r: 9, f: (x, y, z) => 30.6 + .9 * noise(x, z * .8, s) - s * y }, .15); c.cut(stick([.3, s * 27, 54.6], [.3, s * 36, 54.6], 2.9, 3.2), .25); }
  c.cut({ c: [0, 0, 8], r: 20, f: (x, y, z) => { const a = Math.atan2(y, x); return z - 18.5 - 3.6 * noise(Math.cos(a) * 3.6, Math.sin(a) * 3.6, 7) - 1.7 * Math.sin(13 * a + 3 * noise(Math.cos(a) * 2, Math.sin(a) * 2, 3)); } }, .15); c.cut(stick([.2, 0, 8], [.1, 0, 27], 9.4, 4.4), .4);
  for (const [y, z, a, b] of [[3.6, 31, 1.5, 2.6], [-5.6, 44.5, 1.3, 2], [-7, 20.6, 1.6, 3]]) { const p = c.land([20, y, z], [-1, 0, 0]); c.cut({ ...egg(p, [2, a, b]), f: (X, Y, Z) => egg(p, [2, a, b]).f(X, Y, Z) + .5 * noise(Y * .9, Z * .9, y) }, .25); }
  tie(c, loop([.1, 0, 37.4], [.04, .05, 1], 5.5, 8.7, 2, 1.5, seed), .52); tie(c, [[5.3, -1.6, 37.6], [6.9, -2, 36.2], [8, -2.4, 32], [8.6, -2, 27.5]], .44); tie(c, [[5.3, -1, 37], [7, -.6, 35.4], [8.2, 0, 31.4]], .44); c.put({ ...ball([5.9, -1.4, 37.4], 1), tag: { stuff: 'rope' } }, .3);
  for (const [[s, y0, z0], a, b] of c.tag.patches) { const ring = []; for (let i = 0; i < 4; i++) for (let k = 0; k < 6; k++) { const E = [[-1, -1], [1, -1], [1, 1], [-1, 1], [-1, -1]]; ring.push(c.land([s * 20, y0 + a * mix(E[i][0], E[i + 1][0], k / 6), z0 + b * mix(E[i][1], E[i + 1][1], k / 6)], [-s, 0, 0])); } stitches(c, [...ring, ring[0]], .8, .1); } return c;
}
function scarf() { const c = new Lump({ stuff: 'rag', hue: [.40, .055, .045] }); c.put({ c: [0, 0, 60], r: 8, f: (x, y, z) => { const a = Math.atan2(y, x); return (Math.hypot(Math.hypot(x, y * .92) - 3.7, (z - 60.2 + .09 * x) * .62) - 1.35 - .3 * Math.sin(5 * a + z * 1.6) - .25 * noise(x, y, z)) * .7; } }); const f = flatShape([[-2, 0], [2, 0], [2.7, -11], [1.5, -9.6], [.9, -12.8], [-.3, -10.2], [-1.2, -13.4], [-2.6, -10.4]]); c.put({ c: [6, 2.4, 54], r: 9, f: (x, y, z) => Math.max(f(y - 2.6, z - 60), Math.abs(x - 6.5 - .07 * (60 - z) - .4 * Math.sin(y * 1.5 + z * .3)) - .42) * .7 }, .7); c.put(egg([4.9, 2.2, 60], [1.5, 1.7, 1.5]), .5); return c; }
function crossed() { const c = new Lump(); c.put(pole([0, 0, -2], [.3, .2, 74], 2.2, 1.8, { seed: 41 })); c.put(pole([-.4, -37, 54.4], [.6, 36, 55.2], 1.75, 1.5, { seed: 43 }), .2); tie(c, loop([0, 0, 54.8], [.2, .5, 1], 2.7, 2.7, 3, 2, 3, 16), .4); for (const [x, y, t] of [[5, 2, 7], [-4, 4, 6], [1, -5.4, 6.5]]) c.put(pole([x * 1.3, y * 1.3, -1], [x * .3, y * .3, t + 5], 1, .8, { seed: 44 + t })); return c; }
function crow() { const c = pigeonShape(); for (const o of c.ops) if (o[8]) o[8] = { stuff: o[8].stuff === 'pigeon' ? 'crow' : 'claw' }; c.of({ stuff: 'claw' }); c.put(stick([4.9, 0, 7.6], [7.5, 0, 7.05], .62, .16), .1); return c; }

// Tubs of staves and iron hoops. Somebody's washing is still in them
const TUB = { low: 12.6, top: 14.4, high: 17.5 }, rimAt = z => mix(TUB.low, TUB.top, z / TUB.high);
function tubWood(seed) {
  const c = new Lump(), n = 15, rnd = lots(seed); for (let i = 0; i < n; i++) { const a = i * 2 * Math.PI / n + .1, ear = i === 3 || i === 10 || i === 11 && false, o = [Math.cos(a), Math.sin(a), 0], up = [o[0], o[1], -.1]; const z = TUB.high - .3 * rnd() + (ear ? 5.4 : 0); c.put(wood([o[0] * TUB.low, o[1] * TUB.low, .2 * rnd()], [o[0] * rimAt(z), o[1] * rimAt(z), z], 2 * Math.PI * (TUB.top + .5) / n * .985, 1.5 + .2 * rnd(), { up, seed: seed * 20 + i, worn: .2, round: .4 }), .04); if (ear) c.cut(stick([o[0] * 10, o[1] * 10, z - 2.5], [o[0] * 20, o[1] * 20, z - 2.5], 1.1), .15); }
  c.put({ c: [0, 0, 1.6], r: 13, tag: { stuff: 'wood', F: X3, seed: seed * 20 + 17 }, f: (x, y, z) => Math.max(Math.hypot(x, y) - 12.4, Math.abs(z - 1.7) - .7) }, .1); c.of({ stuff: 'iron' });
  for (const [h, w] of [[3.6, 1], [12.6, 1.1]]) c.put({ c: [0, 0, h], r: 17, f: (x, y, z) => { const a = Math.atan2(y, x), o = Math.hypot(x, y) - rimAt(z) - 1.08; return Math.max(Math.abs(o) - .3, Math.abs(z - h - .22 * Math.sin(a * 2 + seed)) - w) * .85; } }, .05); for (const [h, a] of [[3.6, .8], [12.6, 2.3]]) for (const d of [-.05, .05]) c.add(ball([Math.cos(a + d) * (rimAt(h) + 1.5), Math.sin(a + d) * (rimAt(h) + 1.5), h], .38), .05); return c;
}
function tubWater(seed, dye) {  // water, suds or scum on it, and what's soaking
  const c = new Lump({ stuff: 'tubwater', dye, seed }); c.put({ c: [0, 0, 8], r: 16, f: (x, y, z) => Math.max(Math.hypot(x, y) - rimAt(z) + .3, z - 13.4 - .16 * Math.sin(Math.hypot(x - 3, y + 2) * 1.7) - .1 * noise(x * .5, y * .5, seed), 9 - z) * .8 });
  if (!dye) { const r = lots(seed), S = { stuff: 'suds' }; for (let i = 0; i < 120; i++) { const g = i % 5, a = [2.2, 2.9, 3.7, 4.5, 5][g] + (r() - .5) * .75, q = [11.6, 8.5, 11.8, 10.4, 12][g] + (r() - .5) * 3.2, k = .2 + r() * r() * .62; c.put({ ...egg([Math.cos(a) * q, Math.sin(a) * q, 13.35 + k * .2], [k * 1.25, k * 1.25, k * .85]), tag: S }, .22); } } return c;
}
function tubWash(seed, dye) {  // wrung, twisted, and hung over the edge
  const c = new Lump({ stuff: 'wetcloth', dye, seed }), edge = rimAt(TUB.high), path = [[1, 12.6], [6.5, 15.6], [edge - 1.4, 18.7], [edge + .6, 19.3], [edge + 2, 17.6], [edge + 2.1, 12], [edge + 1.3, 5.6]];
  c.put({ c: [edge - 4, 0, 13], r: 17, f: (x, y, z) => { let d = 9; const w = .55 * Math.sin(y * 1.5 + .22 * z + 2 * noise(y * .2, z * .1, seed)) + .35 * noise(y * .6, z * .3, seed), X = x + w * ramp(4, 9, x); for (let i = 0; i < path.length - 1; i++) { const [a, b] = path[i], [e, f] = path[i + 1], px = X - a, pz = z - b, ex = e - a, ez = f - b, t = clamp((px * ex + pz * ez) / (ex * ex + ez * ez)); d = Math.min(d, Math.hypot(px - ex * t, pz - ez * t)); } const half = 5.4 + .9 * noise(z * .3, 2, seed) + .12 * Math.max(0, 14 - z); return Math.max(d - .5, Math.abs(y - .6 * Math.sin(z * .3)) - half, 5.2 + 1.9 * noise(y * .7, 1, seed) + Math.sin(y * 1.9) - z) * .62; } });
  const lump = (p, r, yaw) => c.put(egg(p, r, spin(yaw, 0, 0)), 1.5); lump([-1, .6, 13.3], [6.2, 3.6, 2.5], 24); lump([-4.4, 4.6, 12.8], [4.6, 2.8, 2], -38); lump([1.6, -4.4, 12.9], [4.4, 3, 2.1], 62); lump([-5.6, -3, 12.5], [3.6, 2.5, 1.7], 8);
  c.press((x, y, z) => ramp(12, 7, x) * (.72 * Math.sin((x * .6 + y * .9) * 1.35 + 4 * noise(x * .18, y * .18, seed)) + .5 * noise(x * .6, y * .6, z * .6 + seed) + .22 * Math.sin((x * .9 - y * .5) * 2.6 + 3 * noise(x * .3, y * .3, 2))), [-1, 0, 13], 13); return c;
}
function tubStick(seed, dye) { const c = new Lump(); c.put(pole([-4, -7.4, 7], [-12.6, -16, 40], 1.15, 1, { seed: seed + 3 })); c.put(wood([-2.4, -5.8, 2], [-5.8, -9.2, 15], 4.4, 1.1, { up: [.7, -.7, .2], seed: seed + 4, round: .45 }), .5); if (dye) { c.of({ stuff: 'dye', dye }); c.put(stick([-4.6, -8, 9.4], [-6.9, -10.3, 18.4], 1.32, 1.18), .1); } return c; }
function dyeRuns(seed, dye) { const c = new Lump({ stuff: 'dye', dye }), r = lots(seed * 7); for (let i = 0; i < 13; i++) { const a = r() * 6.283, L = 3 + r() * 10, z = TUB.high - .2, at = (h, o) => [Math.cos(a + .012 * h) * (rimAt(h) + o), Math.sin(a + .012 * h) * (rimAt(h) + o), h]; c.chain([at(z + .1, -.2), at(z - .4, .74), at(z - L, .78)], [.5 + .5 * r(), .42 + .3 * r(), .42], .2); } return c; }
const tub = (seed, dye) => () => ({ wood: { clay: tubWood(seed), box: [-18, -18, -.6, 18, 18, 25], step: .36, want: 3400, dense: 1.1 }, water: { clay: tubWater(seed, dye), box: [-16, -16, 8, 16, 16, 16], step: .32, want: 1500, dense: 1.2 }, wash: { clay: tubWash(seed, dye), box: [-12, -11, 2.4, 19, 11, 22], step: .32, want: 2600, dense: 1.25 }, stick: { clay: tubStick(seed, dye), box: [-15, -19, 0, 0, -3, 42], step: .34, want: 420 }, ...(dye ? { runs: { clay: dyeRuns(seed, dye), box: [-17, -17, 2, 17, 17, 19], step: .26, want: 900 } } : {}) });

function hen() {  // facing +x, 15 high
  const c = new Lump({ stuff: 'hen' }); c.put(egg([-.6, 0, 7], [6, 3.9, 3.9], spin(0, -12, 0)), .4); c.put(egg([2.6, 0, 6.8], [3.6, 3.2, 3.5]), 1.6); c.chain([[3.4, 0, 8.6], [4.9, 0, 11.2], [5.5, 0, 13]], [2.8, 1.75, 1.4], 1.1); c.put(egg([5.9, 0, 13.3], [1.65, 1.25, 1.35]), .5);
  for (let i = -3; i <= 3; i++) c.put(egg([-7 - .2 * Math.abs(i), i * .62, 10.6 - .28 * Math.abs(i)], [3.6, .55, 1.35], spin(-i * 5, 52, 0)), .5); for (const s of [-1, 1]) { c.put(egg([-1.2, s * 3.5, 7.2], [4.5, .95, 2.6], spin(-s * 5, -14, s * 10)), .25); for (let k = 0; k < 4; k++) c.add(stick([-1.5 - k * .9, s * 4.35, 8 - k * .75], [-5.6, s * 3.7, 7.4 - k * .9], .22), .2); }
  c.press((x, y, z) => .17 * Math.abs(Math.sin(x * 1.7 + Math.sin(y * 2.2 + z * 2.4) * .8)) + .12 * noise(x * 1.4, y * 1.4, z * 1.4), [-1, 0, 7], 9); c.of({ stuff: 'comb' }); for (const [x, z, r] of [[4.9, 14.8, .62], [5.7, 15.2, .74], [6.6, 14.9, .6]]) c.put(egg([x, 0, z], [r, .26, r * 1.35]), .15); for (const s of [-1, 1]) c.put(egg([6.9, s * .42, 11.7], [.42, .3, .95]), .1);
  c.of({ stuff: 'claw', hue: 1 }); c.put(stick([7, 0, 13.2], [8.7, 0, 12.8], .5, .1), .1); for (const s of [-1, 1]) { c.put(stick([.6, s * 1.6, 4.2], [.8, s * 1.7, .5], .5, .34), .25); for (const a of [-32, 0, 32]) c.put(stick([.8, s * 1.7, .36], [.8 + 2 * Math.cos(a * rad), s * 1.7 + 2 * Math.sin(a * rad), .22], .28, .15), .1); c.put(stick([.8, s * 1.7, .36], [-.5, s * 1.7, .2], .26, .14), .1); } return c;
}
function skepShape() {  // straw rope wound round and round, sewn with bramble
  const c = new Lump({ stuff: 'coil' }), out = [[0, 24.6], [2.2, 24.3], [5.4, 22.7], [8.4, 19.3], [10.6, 14.6], [11.6, 9.4], [11.5, 4.6], [10.9, .3], [0, 0]]; c.put(lathe([0, 0, 0], out, .1, null, (a, h, r) => { const u = (h + .32 * a / Math.PI * .5 * 1.7) / 1.7; return .52 * Math.abs(Math.sin(Math.PI * u)) * ramp(25.5, 23, h) + .16 * noise(Math.cos(a) * 3, Math.sin(a) * 3, h * .5); })); c.ops[0][1] = (f => (x, y, z) => f(x, y, z) * .75)(c.ops[0][1]);
  c.put(hoop([0, 0, 24.6], [.3, 0, 1], 1.15, .5), .3); c.cut({ c: [11, 0, 2.6], r: 4.6, f: (x, y, z) => Math.max(Math.hypot(y * .9, z - 2) - 2.5, 7 - x) }, .25); c.put(stick([6, 0, 2.6], [8.4, 0, 2.6], 2.9), .1); c.ops.at(-1)[8] = { stuff: 'hollow' }; for (let k = 0; k < 9; k++) { const a = 1 + k * 2.4, h = 4 + k * 1.7, p = c.land([Math.cos(a) * 20, Math.sin(a) * 20, h], [-Math.cos(a), -Math.sin(a), 0]); c.put({ ...egg(plus(p, [Math.cos(a), Math.sin(a), 0], .12), [.5, .36, .34], spin(a * 57 + 40)), tag: { stuff: 'bee' } }, .05); } return c;
}
function potShape() {  // thrown on a wheel, and not quite straight
  const out = [[0, 1], [3.1, .7], [3.6, 0], [4.1, .2], [5.6, 2.8], [6.4, 5.8], [6.1, 8.8], [4.7, 11.2], [3.7, 12.4], [3.7, 13.2], [4.7, 14.4], [4.4, 14.9], [3.7, 14.5], [3, 13.2], [3, 12.2], [4.1, 10.8], [5.4, 8.6], [5.7, 5.8], [5, 3.2], [3, 1.8], [0, 1.7]], c = new Lump({ stuff: 'clay' }); c.put(lathe([0, 0, 0], out, .1, null, (a, h, r) => .07 * Math.sin(h * 7.5) * ramp(3.6, 5, r) + .13 * noise(Math.cos(a) * 1.4, Math.sin(a) * 1.4, h * .2))); for (const s of [-1, 1]) c.chain([[0, s * 4.3, 11.8], [0, s * 7, 12], [0, s * 7.7, 10], [0, s * 6.3, 7.8]], [.62, .6, .58, .66], .3); c.cut(egg([3.4, 3, 15.1], [1.3, 1.1, .9]), .15); const m = c.land([20, .5, 8.5], [-1, 0, 0]); c.nick({ c: m, r: 4, f: (x, y, z) => Math.max(Math.min(...[[-1.6, 2.4, -.2, .2], [-.2, .2, .6, -2], [.6, -2, 1.5, -3.2]].map(([a, b, d, e]) => stick([m[0], a + .5, 8.5 + b], [m[0], d + .5, 8.5 + e], .1).f(m[0], y, z))), 2 - x) }, .05); return c;
}
const PROPS6 = {
  fallen: () => fallen('back', 3), fallen2: () => fallen('front', 8),
  scarecrow: () => ({ coat: { clay: coat(), box: [-13, -34, 11, 14, 34, 63], step: .46, want: 5600, dense: 1.1 }, scarf: { clay: scarf(), box: [-7, -7, 44, 11, 9, 64], step: .32, want: 1200, dense: 1.1 }, cross: { clay: crossed(), box: [-9, -40, -1, 9, 39, 74], step: .46, want: 1100, dense: .85 }, head: { clay: sackHead(new Lump(SACK), 62, 12), box: [-9, -9, 56, 9, 9, 80], step: .36, want: 2300, dense: 1.35 },
    hat: { clay: hat(), box: [-12, -12, -4, 12, 12, 8.4], step: .36, want: 1400, place: [[-.4, .3, 74.6], spin(18, -4, 8), 1.16] }, crow: { clay: crow(), box: [-10, -4, -.5, 8.5, 4, 9.8], step: .2, want: 1100, dense: 1.3, place: [[.4, 25.5, 57.8], spin(28, 0, 0), 1.2] },
    straw: { skin: straw([[[.3, 30, 54.4], [.05, 1, -.12], 64, 9.5, .5, 2.4], [[.3, -30, 54.4], [.05, -1, -.2], 64, 9.5, .5, 2.4], [[.2, 0, 19.5], [0, 0, -1], 130, 12, .42, 7.4], [[1, 0, 60], [.5, 0, 1], 34, 5, 1.3, 3], [[.5, 0, 74.6], [.3, 0, -1], 70, 6.5, 1.2, 6], [[6.4, 3.6, 31], [1, .1, -.5], 22, 5, .8, 1.2], [[6, -5.6, 44.5], [1, -.2, -.5], 18, 4.5, .8, 1], [[7.4, -7, 21], [1, -.2, -.6], 22, 5, .8, 1.2]], 23), dense: 1 } }),
  washtub: tub(3, null), dyetubred: tub(5, 'red'), dyetubgreen: tub(7, 'green'),
  hen: () => ({ bird: { clay: hen(), box: [-13, -6, -.4, 10, 6, 17.4], step: .24, want: 1500, dense: 1.5 } }), whitehen: () => ({ bird: { clay: (() => { const c = hen(); for (const o of c.ops) if (o[8]?.stuff === 'hen') o[8] = { stuff: 'hen', white: 1 }; c.tag = { stuff: 'hen', white: 1 }; return c; })(), box: [-13, -6, -.4, 10, 6, 17.4], step: .24, want: 1500, dense: 1.5 } }),
  skep: () => ({ straw: { clay: skepShape(), box: [-14, -14, -.6, 14, 14, 27], step: .34, want: 2600, dense: 1.2 } }), pot: () => ({ clay: { clay: potShape(), box: [-8, -10, -.6, 8, 10, 16.6], step: .26, want: 1500, dense: 1.3 } }),
};

const ATLAS_SETS = { props: PROPS, props2: PROPS2, props3: PROPS3, props4: PROPS4, props5: PROPS5, props6: PROPS6 };
const ALL_PROPS = { ...PROPS, ...PROPS2, ...PROPS3, ...PROPS4, ...PROPS5, ...PROPS6 };
