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
const madeOf = (local, p) => { let best = 1e9, tag = null; for (const o of local.ops) if (o[0] === 0 && o[8]) { const v = o[1](...p); if (v < best) { best = v; tag = o[8]; } } return tag; };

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
  const P = [], T = []; for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) P.push(f(i / nu, j / nv)); for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = j * (nu + 1) + i, b = a + 1, c = a + nu + 1, d = c + 1; (i + j) % 2 ? T.push([a, b, d], [a, d, c]) : T.push([a, b, c], [b, d, c]); }
  const N = P.map(() => [0, 0, 0]); for (const t of T) { const n = cross(less(P[t[1]], P[t[0]]), less(P[t[2]], P[t[0]])); t.forEach(v => N[v] = plus(N[v], n)); } return { P, T, N: N.map(unit), both: true, tag };
}

// --- The guards' training corner --------------------------------------------------------------------
const SACK = { stuff: 'sack' };
function gathers(z0, wide, amp, n, seed) { return (a, z) => { const q = Math.abs(z - z0), k = Math.exp(-q / wide) * ramp(0, .8, q + .25); return k * amp * (.65 * Math.sin(n * a + 2.2 * noise(Math.cos(a) * 1.3, Math.sin(a) * 1.3, seed + z * .1)) + .6 * noise(Math.cos(a) * n * .42, Math.sin(a) * n * .42, seed + z * .07)); }; }
function sackHead(c, z0, seed) {  // a stuffed sack for a head. z0: where it's tied
  const g = gathers(z0, 2.1, .75, 11, seed), q = gathers(z0 + 15.4, 1.6, .6, 9, seed + 4), rows = [[-1.6, 3.5, 3.3, 3.6, 3.5], [0, 2.3, 2.3, 2.4, 2.4], [1.4, 4.3, 3.7, 4.3, 4.1], [4, 6.1, 5.5, 5.7, 5.5], [7.6, 6.6, 6.2, 6.1, 6.3], [11, 6.2, 6.1, 5.8, 6], [13.6, 4.6, 4.8, 4.6, 4.6], [15.4, 1.9, 1.9, 1.9, 1.9], [16.8, 2.6, 2.4, 2.7, 2.5]].map(([z, ...r]) => [z0 + z, ...r, .25, 0]);
  const head = new Column(rows); c.put({ ...head.solid((a, z) => g(a, z) + q(a, z) + .34 * noise(Math.cos(a) * 2.2 + seed, Math.sin(a) * 2.2, z * .3) + .12 * noise(Math.cos(a) * 6, Math.sin(a) * 6, z * .9)), tag: { stuff: 'sack', face: z0 } }, 1.2);
  tie(c, loop([.1, 0, z0], [.06, .03, 1], 2.45, 2.55, 2, 1.1, seed), .36); tie(c, [[2.4, -.6, z0 + .2], [3.3, -.9, z0 - .9], [3.5, -1.1, z0 - 3.2], [3.3, -.9, z0 - 5]], .3); tie(c, [[2.5, -.2, z0 - .1], [3.5, .3, z0 - 1.1], [3.9, .5, z0 - 2.6]], .3); c.put({ ...ball([2.7, -.4, z0], .62), tag: { stuff: 'rope' } }, .2);
  tie(c, loop([.1, 0, z0 + 15.4], [0, 0, 1], 1.95, 1.95, 2, .6, seed + 2, 16), .24);
  const mouth = []; for (let i = 0; i <= 9; i++) { const y = -2.7 + .6 * i, z = z0 + 4.15 + .16 * (y * y - 3) * .5 + .22 * noise(i * .8, seed, 0); mouth.push(c.land([12, y, z], [-1, 0, 0])); } c.nick({ ...stick(mouth[0], mouth[9], .01), f: (x, y, z) => { let d = 9; for (let i = 0; i < 9; i++) d = Math.min(d, stick(mouth[i], mouth[i + 1], .14).f(x, y, z)); return d; } }, .1); stitches(c, mouth, 1.15, .1);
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
  for (const [p, r, k] of [[[5, 3.6, 5.6], 3, .5], [[6.2, -2.8, 3.4], 2.2, .36], [[-3, 5.4, 5], 3.4, .4], [[9, 2.4, -.8], 2, .3]]) c.press((x, y, z) => -k * ramp(r, 0, Math.hypot(x - p[0], y - p[1], z - p[2])), p, r);
  c.add({ c: [0, 0, 4], r: 11, f: (x, y, z) => { const q = Math.hypot(x, z - 2); return Math.max(Math.abs(y) - .22, Math.abs(c.ops[0][1](x, y, z)) - .16); } }, .15); c.add(hoop([0, 0, 1.35], [0, 0, 1], 6.72, .17), .1);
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
  for (let i = 0; i < 5; i++) c.put(wood([53 + 6.5 * i, -52 - ((i * 7) % 4) * .6, 33.6 + .2 * (i % 2)], [53 + 6.5 * i + .2, 52 + ((i * 5) % 4) * .7, 33.5 + .25 * ((i + 1) % 2)], 6.2, 2.3, { seed: 31 + i, worn: .24 })); for (const y of [-46, 0, 46]) c.put(wood([51, y, 31.2], [83, y, 31.2], 4, 2.6, { seed: 41 + y }));
  for (const y of [-48.5, 48.5]) for (const x of [55, 78]) c.put(pole([x, y, 0], [x, y, 31], 1.9, 1.8, { seed: 51 + y + x })); for (let i = 0; i < 4; i++) c.put(wood([81.4, -52.5 + (i * 3) % 2.6, 9.3 + 7.3 * i], [81.3, 52.5 - (i * 5) % 2.2, 9.2 + 7.3 * i], 6.9, 1.5, { up: [1, 0, 0], seed: 61 + i })); return c;
}
function awning(seed) {  // 120 wide, over the poles. It sags between them, and its edge is cut in scallops
  const top = (u, y) => { const q = u * 88 + 4, z = 108.4 - 25.6 * u, span = (Math.abs(y) % 55) / 55, near = Math.sin(Math.PI * span) ** .7, side = ramp(54, 61, Math.abs(y)), sag = (5.2 + 1.1 * Math.sin(y * .05 + seed)) * near * Math.sin(Math.PI * clamp(u * 1.02)) + 3.2 * side * (.4 + .6 * Math.sin(Math.PI * u)), pull = .55 * noise(y * .13 + seed, u * 2.2, 2) + .3 * Math.sin(y * .42 + 5 * u + seed) * near; return [q, y, z - sag + pull + .5]; };
  return sheet((a, v) => { const y = a * 122 - 61; if (v <= .74) return top(v / .74, y); const h = (v - .74) / .26, [x, , z] = top(1, y), st = (y + 61) % 15.25 / 15.25, long = 7.2 + 4.6 * Math.sin(Math.PI * st) ** .55 + .8 * noise(y * .2, seed, 1); return [x + .9 * Math.sin(h * 2.2) + .9 * h * Math.sin(y * .41 + seed) + .5 * h * noise(y * .3, h * 2, seed), y + .3 * h * Math.sin(y * .8), z - h * long]; }, 64, 23, { stuff: 'stripes', seed });
}
const BELL = [[0, 17.5], [2.2, 17.3], [4.3, 16.3], [5.5, 14.3], [6.15, 11], [7, 6.6], [8.2, 3.1], [9.5, 1.3], [10, .2], [9.1, 0], [8.3, .9], [7.2, 3], [6.1, 6.6], [5.2, 10.8], [4.5, 13.6], [3.2, 15.2], [0, 15.9]];
function bell(stuff) {
  const c = new Lump({ stuff }); c.put(lathe([0, 0, 0], BELL, .06)); c.put(hoop([0, 0, 19.1], [1, 0, 0], 1.7, .55), .3); c.put(stick([0, 0, 17], [0, 0, 17.9], 1.2), .3); for (const [h, r, t] of [[3.5, 8.15, .2], [4.3, 7.85, .13], [12.4, 5.95, .17], [13.2, 5.8, .12]]) c.add(hoop([0, 0, h], [0, 0, 1], r, t), .12); c.of({ stuff: 'iron' }); c.put(stick([0, 0, 15.6], [.9, .5, 3], .38), .1); c.put(egg([1.05, .6, 1.5], [1.5, 1.5, 1.8]), .3); return c;
}
function pie(ask) {
  const c = new Lump({ stuff: 'pot' }); c.put(lathe([0, 0, 0], [[0, 0], [4.9, 0], [5.3, .4], [6.7, 2.9], [6.5, 3.25], [5.9, 3], [0, 2.9]], .1)); c.of({ stuff: 'crust' }); c.put({ ...egg([.1, 0, 2.5], [6, 6.1, 3]), f: (x, y, z) => Math.max(egg([.1, 0, 2.5], [6, 6.1, 3]).f(x, y, z) + .16 * noise(x * .5, y * .5, z) + .06 * noise(x * 1.6, y * 1.6, z * 1.6), 2.6 - z) }); c.put(hoop([0, 0, 3.35], [0, 0, 1], 6.1, .6, a => .17 * Math.cos(21 * a) + .1 * noise(Math.cos(a) * 3, Math.sin(a) * 3, 1)), .25);
  for (let i = 0; i < 4; i++) { const a = i * Math.PI / 2 + .5, r = ask ? 3 : 1.1; c.cut(stick([Math.cos(a) * r, Math.sin(a) * r, 5.6], [Math.cos(a) * 3.9, Math.sin(a) * 3.9, 4.9], .32, .16), .18); } if (ask) { c.cut(egg([.4, .2, 5.4], [1.5, 1.2, 1.3]), .3); c.of({ stuff: 'bone' }); for (const [y, l, t] of [[-.35, 3.6, -.12], [.6, 2.8, .2]]) { const a = [.3, y, 4], b = [.5, y + t, 4 + l * .62], d = [1.15, y + t * 2, 4 + l]; c.put(stick(a, b, .36, .28)); c.put(ball(b, .4), .12); c.put(stick(b, d, .28, .22)); c.put(egg(d, [.3, .27, .36]), .1); } }
  else { const out = flatShape([[-1.5, -1.2], [1.5, -1.2], [1.15, -.5], [.9, 1.1], [.4, 1.7], [-.4, 1.7], [-.9, 1.1], [-1.15, -.5]]); c.add({ c: [0, 0, 5.5], r: 3, f: (x, y, z) => Math.max(out(y, x) - .1, Math.abs(z - 5.45 + .07 * (x * x + y * y)) - .24) }, .12); } return c;
}

// --- The toll booth ---------------------------------------------------------------------------------
function counter() {  // two thick old boards on a front of upright planks, 128 wide. 0 is the front of the planks
  const c = new Lump(); c.put(wood([-7.5, -64, 39.5], [-7.3, 63.4, 39.8], 15, 3.3, { seed: 71, worn: .4, round: .7 })); c.put(wood([6.9, -63.2, 39.7], [7.2, 64.4, 39.4], 13.6, 3.5, { seed: 72, worn: .4, round: .8 })); for (let i = 0; i < 12; i++) c.put(wood([-.3 + .3 * (i % 2), -52.2 + 9.5 * i, (i * 5) % 3 * .5], [-.3 + .25 * ((i + 1) % 2), -52.4 + 9.5 * i, 38], 9.1, 1.7, { up: [1, 0, 0], seed: 81 + i, worn: .22 }));
  for (const z of [9, 30]) { c.put(wood([1.7, -57, z], [1.6, 57, z + .6], 4.4, 1.6, { up: [1, 0, 0], seed: 95 + z })); for (let i = 0; i < 12; i++) c.add({ ...ball([2.45, -52.3 + 9.5 * i, z + .3 + .8 * (i % 2)], .42), tag: { stuff: 'iron' } }, .05); } for (const y of [-44, 0, 44]) { c.put(wood([3, y, 24], [3, y, 37.6], 3.4, 3, { up: [0, 1, 0], seed: 99 + y })); c.put(wood([3, y, 31], [10.5, y, 37.4], 3, 2.6, { up: [0, 1, 0], seed: 103 + y })); } return c;
}
function strongbox() {
  const c = new Lump(); c.put(wood([0, -9.2, 4.7], [0, 9.2, 4.7], 12, 9.2, { seed: 5, round: .4, worn: .1 })); const lid = wood([0, -9.4, 9.4], [0, 9.4, 9.4], 12.4, 1, { seed: 6 }); c.put({ c: [0, 0, 10], r: 12, tag: { stuff: 'wood', F: [[0, 1, 0], [1, 0, 0], [0, 0, -1]], seed: 7 }, f: (x, y, z) => Math.max(Math.hypot(x * .82, z - 8.2) - 5.1, 9.5 - z, Math.abs(y) - 9.5) + .1 * noise(x * .5, y * .2, z * .5) }, .05); c.of({ stuff: 'iron' });
  for (const y of [-6.4, 0, 6.4]) { c.put({ c: [0, y, 6], r: 11, f: (x, yy, z) => Math.max(Math.abs(yy - y) - .85, Math.min(Math.max(Math.abs(x) - 6.35, Math.abs(z - 4.7) - 4.85), Math.max(Math.hypot(x * .82, z - 8.2) - 5.38, 9.4 - z))) + .05 * noise(x, yy, z) }, .05); for (const z of [2, 7.4]) c.add(ball([6.45, y, z], .36), .05); for (const t of [.5, 1.1]) c.add(ball([Math.cos(t) * 6.5, y, 8.2 + Math.sin(t) * 5.4], .34), .05); }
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
  for (const { s, elbow: E, wrist: W, way, palm, curl } of ARMS) { const H = [.5, s * 11, 52]; c.put(stick(H, E, .72, .6)); c.put(ball(E, .92), .3); const side = unit(cross(less(W, E), palm)); c.chain([plus(E, side, .45), plus(plus(E.map((v, i) => (v + W[i]) / 2), side, .75), palm, -.15), plus(W, side, .42)], [.46, .36, .42], .1); c.chain([plus(E, side, -.45), plus(E.map((v, i) => (v + W[i]) / 2), side, -.72), plus(W, side, -.42)], [.5, .38, .4], .1); handBones(c, plus(W, unit(way), .3), way, palm, curl, s * (palm[2] > 0 ? 1 : 1)); } return c;
}
function tunic() {  // wool, and far too big for him now
  const c = new Lump({ stuff: 'wool' }), col = new Column([[6, 15, 13, 17, 17, 0, 0], [16, 13.4, 11, 15.4, 15.4, .5, 0], [26, 9.6, 8.6, 12, 12, .2, 0], [30.5, 7.4, 7.2, 10.4, 10.4, 0, 0], [34, 8.2, 7.6, 11, 11, 0, 0], [42, 7.4, 7.6, 11.4, 11.4, -.3, 0], [48.5, 6, 6.6, 11.6, 11.6, -.4, 0], [52.4, 4.7, 5.2, 10.4, 10.4, -.3, 0], [54.6, 3.6, 4, 7, 7, 0, 0], [56, 3.3, 3.6, 4.4, 4.4, .2, 0]]);
  const fall = (a, z) => { const k = ramp(54, 44, z), b = Math.exp(-Math.abs(z - 30.5) / 4.5), q = noise(Math.cos(a) * 1.5, Math.sin(a) * 1.5, z * .05 + 3); return k * (.75 + .5 * ramp(34, 12, z)) * (.72 * Math.sin(8 * a + 3 * q) + .55 * noise(Math.cos(a) * 3.1, Math.sin(a) * 3.1, z * .045)) + b * .55 * Math.sin(17 * a + 4 * q) + .3 * noise(Math.cos(a) * 2.4, Math.sin(a) * 2.4, z * .3); };
  c.put(col.solid(fall, .72)); for (const { s, elbow: E, wrist: W } of ARMS) { const end = plus(E, unit(less(W, E)), 6.2), low = [0, 0, -.9]; c.chain([[-.2, s * 8.4, 51], [3.4, s * 13.2, 49.2], plus(E.map((v, i) => mix([.5, s * 11, 52][i], v, .68)), low, .7), plus(E, low, .8), plus(end, low, .9)], [4, 3.7, 3.5, 3.6, 4], 1.6); const d = unit(less(W, E)), m = plus(E, low, .5); c.cut(stick(plus(E, d, 2.6), plus(W, d, 4), 2.7, 3.5), .4); c.cut({ c: plus(end, d, 4), r: 6, f: (x, y, z) => Math.max(size(less([x, y, z], plus(end, d, 4))) - 6, -dot(less([x, y, z], end), d) + .35 * Math.sin(3 * Math.atan2(z - end[2], y - end[1]))) }, .3); c.press((x, y, z) => .46 * noise(x * .3 + s, y * .5, z * .45) + .3 * Math.sin((x - y * .4 * s) * 1.25 + 2 * noise(x * .2, y * .3, z * .3)) * ramp(8, 3, size(less([x, y, z], m))), m, 9); }
  c.cut(egg([1.9, 0, 56.6], [3.5, 3, 4.6], frame([1, 0, .45])), .5); c.cut(stick([5.4, 0, 53], [7, 0, 46.4], 1.25, .15), .5); c.put(hoop([.2, 0, 54.9], [-.42, 0, 1], 3.9, .48, a => .14 * Math.sin(5 * a)), .7); c.of({ stuff: 'leather' }); c.put({ ...hoop([0, 0, 30.5], [0, 0, 1], 9, 2), f: (x, y, z) => { const [d] = col.side(x, y, z); return Math.max(Math.abs(d - .1) - .5, Math.abs(z - 30.5 - .05 * x) - 1.15) * .8; } }, .15);
  c.of({ stuff: 'brass' }); const o = c.land([20, 3.6, 46.5], [-1, 0, 0]), B = flatShape([[-1.9, -1.6], [1.9, -1.6], [1.45, -.8], [1.1, 1], [.5, 1.8], [-.5, 1.8], [-1.1, 1], [-1.45, -.8]]); c.put({ c: plus(o, [.2, 0, 0]), r: 2.8, f: (x, y, z) => Math.max(B(y - o[1], z - o[2]) - .08, Math.abs(x - o[0] - .1) - .36) }, .06); c.put(ball(plus(o, [.2, 0, -1.9]), .42), .1); return c;
}
function hat() {  // red felt. It used to have a better shape
  const c = new Lump({ stuff: 'felt' }), droop = a => .9 * Math.sin(a * 2 + .6) + .6 * Math.sin(a + 2.3) + .3 * Math.sin(5 * a), poly = [[0, 6.1], [2.6, 6], [4.2, 5.1], [4.7, 3.2], [4.9, 1], [5.8, .35], [9.3, .1], [9.4, -.45], [5.6, -.35], [4, -.2], [0, .2]];
  c.put(lathe([0, 0, 0], poly, .1, null, (a, h, r) => droop(a) * ramp(4.8, 9.3, r) * .5 * (h < 2 ? 1 : 0) + .16 * noise(Math.cos(a) * 2.5, Math.sin(a) * 2.5, h * .5))); c.ops[0][1] = (f => (x, y, z) => { const r = Math.hypot(x, y), a = Math.atan2(y, x), k = ramp(4.8, 9.5, r), t = ramp(1, 6, z); return f(x + t * .9, y - t * .5, z - k * droop(a)) * .8; })(lathe([0, 0, 0], poly, .1).f); c.press((x, y, z) => -1.25 * ramp(3.6, .3, Math.hypot(x * .55 + .5, (y - .6) * 1.5, (z - 6.2) * 1.1)), [0, .5, 6], 5); c.press((x, y, z) => .2 * noise(x * .5, y * .5, z * .5) + .1 * noise(x * 1.3, y * 1.3, z), [0, 0, 2], 12);
  c.of({ stuff: 'leather' }); c.put({ ...hoop([0, 0, 1.5], [0, 0, 1], 5, 1), f: (x, y, z) => { const t = ramp(1, 6, z); return Math.max(Math.abs(Math.hypot(x + t * .9, y - t * .5) - 4.95 + .05 * z) - .22, Math.abs(z - 1.55) - .62) * .8; } }, .08); return c;
}
function feather() { const line = t => [-1.5 - 5.5 * t - 5 * t * t, 5 + 3.5 * t - 1.2 * t * t, 2 + 10.5 * t - 5.2 * t * t]; return sheet((u, v) => { const p = line(v), d = unit(less(line(v + .02), line(v - .02))), side = unit(cross(d, [.5, .8, .1])), w = 1.25 * Math.sin(Math.PI * clamp(v * .93 + .05)) ** .7 * ramp(-.05, .25, v), q = u * 2 - 1, n = cross(side, d); return plus(plus(p, side, q * w + .1 * noise(v * 14, q, 2)), n, -.35 * q * q * w - .2 * q * noise(v * 9, u, 1)); }, 6, 16, { stuff: 'feather', line }); }

// --- Every prop: which lumps, how finely they're cut, how many triangles they keep, and how much of the picture they get ------------------
const PROPS = {
  dummy: () => ({ body: { clay: stuffed(false), box: [-14, -27, 13, 15, 27, 60], step: .5, want: 4200 }, head: { clay: sackHead(new Lump(SACK), 56.3, 2), box: [-9, -9, 50, 9, 9, 74], step: .36, want: 2200, dense: 1.25 }, stand: { clay: stand(new Lump()), box: [-18, -19, -1, 19, 19, 64], step: .5, want: 1300, dense: .7 },
    straw: { skin: straw([[[.2, 24, 47.3], [0, 1, -.06], 52, 8.5, .42, 1.5], [[.2, -24, 47.3], [0, -1, -.1], 52, 8.5, .42, 1.5], [[0, 0, 16.5], [0, 0, -1], 92, 8, .5, 5.6], [[.1, 0, 55], [.4, 0, -.9], 22, 4.5, 1, 2.3], [[1, 0, 72.4], [0, 0, 1], 12, 3.4, .6, 1.2]], 3) } }),
  dummy2: () => ({ body: { clay: stuffed(true), box: [-14, -27, 13, 15, 27, 60], step: .5, want: 4400 }, stand: { clay: stand(new Lump()), box: [-18, -19, -1, 19, 19, 64], step: .5, want: 1300, dense: .7 },
    straw: { skin: straw([[[.2, 24, 47.3], [0, 1, -.35], 46, 8, .5, 1.5], [[.2, -24, 47.3], [0, -1, -.05], 56, 9, .42, 1.5], [[0, 0, 16.5], [0, 0, -1], 92, 8, .5, 5.6], [[0, 0, 56.5], [.1, .1, 1], 84, 7.5, .75, 2.2], [[8.4, -4, 44], [1, -.1, -.3], 26, 5.5, .8, 1.4], [[8.2, 3.4, 40.4], [1, .1, -.5], 18, 4.5, .8, 1.1], [[9, -1.5, 24], [1, 0, -.5], 24, 5.5, .8, 1.3]], 8) } }),
  dummyhead: () => ({ head: { clay: sackHead(new Lump(SACK), -7.5, 9), box: [-9, -9, -14, 9, 9, 10.5], step: .36, want: 2200, dense: 1.15 }, straw: { skin: straw([[[0, 0, -8.4], [0, 0, -1], 58, 6.5, .7, 2]], 4) } }),
  hat: () => ({ iron: { clay: kettle(), box: [-11, -11, -3.4, 11, 11, 10], step: .3, want: 1300, dense: 1.1, metal: 'iron' } }),
  sword: () => ({ blade: { clay: sword(), box: [-3, -8, -1, 3, 8, 45], step: .2, want: 900, dense: 1.1, metal: 'iron' } }),
  hungsack: () => ({ sack: { clay: hungSack(), box: [-9, -9, -33, 9, 9, 5], step: .36, want: 3000, dense: 1.1 } }),
  strawpile: () => ({ straw: { skin: (() => { const r = lots(5), t = []; for (let i = 0; i < 46; i++) { const a = r() * 6.283, d = Math.sqrt(r()) * 15, w = r() * 6.283; t.push([[Math.cos(a) * d, Math.sin(a) * d, .7 + 1.9 * (1 - d / 16) * r()], [Math.cos(w), Math.sin(w), .1 * r()], 4, 9, .2, 1.1]); } return straw(t, 6); })() } }),
  strongbox: () => ({ box: { clay: strongbox(), box: [-8.5, -13, -1, 8.5, 13, 15], step: .3, want: 1500, dense: 1 } }),
  matous: () => ({ skull: { clay: skull(), box: [-5.2, -4, -6.7, 4.6, 4, 4.5], step: .15, want: 4200, dense: 3, place: [[2.3, 0, 66.2], spin(-9, 7, 5), 1.12] }, bones: { clay: bones(), box: [-7, -24, 42, 41, 24, 64], step: .25, want: 5200, dense: 1.4 }, tunic: { clay: tunic(), box: [-16, -25, 5, 25, 25, 60], step: .5, want: 3600 }, hat: { clay: hat(), box: [-12, -12, -4, 12, 12, 8.4], step: .36, want: 1500, place: [[1.7, .3, 68.6], spin(-4, 4, 9), 1] }, feather: { skin: feather(), place: [[1.7, .3, 68.6], spin(-4, 4, 9), 1], dense: 1.4 } }),
  counter: () => ({ wood: { clay: counter(), box: [-17, -67, -1, 16, 67, 43], step: .6, want: 3200, dense: .62 } }),
  stall: () => ({ wood: { clay: stall(), box: [1, -63, -2, 92, 63, 110], step: .6, want: 4200, dense: .5 } }),
  awningred: () => ({ cloth: { skin: { ...awning(1), tag: { stuff: 'stripes', hue: [.40, .07, .05], seed: 1 } }, dense: .62 } }), awninggreen: () => ({ cloth: { skin: { ...awning(4), tag: { stuff: 'stripes', hue: [.12, .24, .11], seed: 4 } }, dense: .62 } }),
  bell: () => ({ brass: { clay: bell('brass'), box: [-11.5, -11.5, -1.5, 11.5, 11.5, 22.5], step: .38, want: 1500, dense: .6, metal: 'brass' } }), tinbell: () => ({ tin: { clay: bell('tin'), box: [-11.5, -11.5, -1.5, 11.5, 11.5, 22.5], step: .38, want: 1500, dense: .6, metal: 'iron' } }),
  pie: () => ({ pie: { clay: pie(false), box: [-8, -8, -1, 8, 8, 7], step: .26, want: 1300, dense: 1.3 } }), piefinger: () => ({ pie: { clay: pie(true), box: [-8, -8, -1, 8, 8, 9], step: .24, want: 1700, dense: 1.3 } }),
};
let N0 = 0; for (const f of ['red', 'green']) for (const s of ['bell', 'band', 'cross']) { const n = ++N0; PROPS[`shield${f}${s}`] = () => ({ wood: { clay: heater(f, s, n), box: [-1, -15, -2, 8, 15, 40], step: .36, want: 1100, dense: .9 } }); }
