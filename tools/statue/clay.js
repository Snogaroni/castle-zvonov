// Digital clay: solid shapes that melt into each other, and the code that turns them into triangles.
// Every shape is a function that says how far a spot is from its surface (less than 0: inside it).
const plus = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k], less = (a, b) => plus(a, b, -1);
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], size = a => Math.hypot(a[0], a[1], a[2]), unit = a => { const k = size(a) || 1; return [a[0] / k, a[1] / k, a[2] / k]; };
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], mix = (a, b, t) => a + (b - a) * t;
const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, ramp = (a, b, v) => { const t = clamp((v - a) / (b - a)); return t * t * (3 - 2 * t); };
const melt = (a, b, k) => { const h = Math.max(k - Math.abs(a - b), 0) / (k || 1); return Math.min(a, b) - h * h * k * .25; };

const hash = (x, y, z) => { let h = Math.imul(x, 374761393) ^ Math.imul(y, 668265263) ^ Math.imul(z, 1274126177); h = Math.imul(h ^ h >>> 13, 1103515245); return ((h ^ h >>> 16) >>> 0) / 4294967296; };
function noise(x, y, z) {  // -1 to 1
  const i = Math.floor(x), j = Math.floor(y), k = Math.floor(z), s = t => t * t * (3 - 2 * t), u = s(x - i), v = s(y - j), w = s(z - k);
  const at = (a, b) => mix(hash(i, j + a, k + b), hash(i + 1, j + a, k + b), u);
  return mix(mix(at(0, 0), at(1, 0), v), mix(at(0, 1), at(1, 1), v), w) * 2 - 1;
}

// --- Shapes: {f, c: middle, r: nothing of it is further from the middle} -------------------------
const ball = (c, r) => ({ c, r, f: (x, y, z) => Math.hypot(x - c[0], y - c[1], z - c[2]) - r });
function egg(c, [a, b, h], F) {  // F: which way its own three directions point
  return { c, r: Math.max(a, b, h), f(x, y, z) {
    let p = x - c[0], q = y - c[1], s = z - c[2];
    if (F) { const v = [p, q, s]; p = dot(v, F[0]); q = dot(v, F[1]); s = dot(v, F[2]); }
    const k0 = Math.hypot(p / a, q / b, s / h), k1 = Math.hypot(p / a / a, q / b / b, s / h / h);
    return k1 < 1e-9 ? -Math.min(a, b, h) : k0 * (k0 - 1) / k1;
  } };
}
function stick(a, b, r1, r2 = r1) {
  const w = less(b, a), ww = dot(w, w) || 1e-9, c = plus(a, w, .5);
  return { c, r: Math.sqrt(ww) / 2 + Math.max(r1, r2), f(x, y, z) {
    const p = x - a[0], q = y - a[1], s = z - a[2], h = clamp((p * w[0] + q * w[1] + s * w[2]) / ww);
    return Math.hypot(p - w[0] * h, q - w[1] * h, s - w[2] * h) - (r1 + (r2 - r1) * h);
  } };
}
function brick(c, h, round = .2, F) {
  return { c, r: size(h), f(x, y, z) {
    let p = x - c[0], q = y - c[1], s = z - c[2];
    if (F) { const v = [p, q, s]; p = dot(v, F[0]); q = dot(v, F[1]); s = dot(v, F[2]); }
    p = Math.abs(p) - h[0] + round; q = Math.abs(q) - h[1] + round; s = Math.abs(s) - h[2] + round;
    return Math.hypot(Math.max(p, 0), Math.max(q, 0), Math.max(s, 0)) + Math.min(Math.max(p, q, s), 0) - round;
  } };
}
function hoop(c, n, r, thick, wave) {  // wave(angle): how much thicker it gets
  n = unit(n); const u = unit(cross(n, Math.abs(n[2]) < .9 ? [0, 0, 1] : [1, 0, 0])), v = cross(n, u);
  return { c, r: r + thick + .5, f(x, y, z) {
    const p = [x - c[0], y - c[1], z - c[2]], h = dot(p, n), a = dot(p, u), b = dot(p, v);
    return Math.hypot(Math.hypot(a, b) - r, h) - thick - (wave ? wave(Math.atan2(b, a)) : 0);
  } };
}
const frame = (fwd, up = [0, 0, 1]) => { const a = unit(fwd), b = unit(cross(up, a)); return [a, b, cross(a, b)]; };

// A column whose outline changes with height. rows: [z, how far it goes forward, back, to +y, to -y, middle x, middle y]
class Column {
  constructor(rows) {
    this.z1 = rows[0][0]; this.z2 = rows[rows.length - 1][0]; this.n = Math.ceil((this.z2 - this.z1) / .25) + 1; this.t = [];
    const at = z => { let k = 0; while (k < rows.length - 2 && z > rows[k + 1][0]) k++; const t = clamp((z - rows[k][0]) / (rows[k + 1][0] - rows[k][0])); return rows[k].slice(1).map((v, j) => mix(v, rows[k + 1][j + 1], t)); };
    for (let k = 0; k < this.n; k++) {  // rounded off a little, so that the rows don't show
      const z = this.z1 + k * .25, sum = [0, 0, 0, 0, 0, 0]; let all = 0;
      for (let q = -8; q <= 8; q++) { const g = Math.exp(-q * q / 18), v = at(clamp(z + q * .25, this.z1, this.z2)); all += g; v.forEach((w, j) => sum[j] += w * g); }
      this.t.push(sum.map(v => v / all));
    }
    this.big = Math.max(...rows.map(r => Math.max(r[1], r[2], r[3], r[4]) + Math.hypot(r[5], r[6])));
    this.c = [0, 0, (this.z1 + this.z2) / 2]; this.r = Math.hypot(this.big + 2, (this.z2 - this.z1) / 2);
  }
  row(z) { const q = clamp((z - this.z1) / .25, 0, this.n - 1.001), k = Math.floor(q), t = q - k, a = this.t[k], b = this.t[Math.min(k + 1, this.n - 1)]; return a.map((v, j) => v + (b[j] - v) * t); }
  rim(turn, z) { const [f, b, l, r, cx, cy] = this.row(z), c = Math.cos(turn), s = Math.sin(turn), R = 1 / Math.hypot(c / (c > 0 ? f : b), s / (s > 0 ? l : r)); return [cx + c * R, cy + s * R, z]; }
  side(x, y, z) {  // [how far out of the side, which way around, how far from the middle]
    const [f, b, l, r, cx, cy] = this.row(z), p = x - cx, q = y - cy, far = Math.hypot(p, q) || 1e-6, R = 1 / Math.hypot(p / far / (p > 0 ? f : b), q / far / (q > 0 ? l : r));
    return [far - R, Math.atan2(q, p), far];
  }
  solid(folds, slope = .85) {
    return { c: this.c, r: this.r, f: (x, y, z) => { const [d, a] = this.side(x, y, z); return Math.max((d - (folds ? folds(a, clamp(z, this.z1, this.z2)) : 0)) * slope, z - this.z2, this.z1 - z); } };
  }
}

// --- A lump of clay: shapes added, cut away, and pressed into, in order ------------------------------
class Clay {
  constructor() { this.ops = []; this.fine = false; }
  // While fine is on, what's added is detail: it goes in the picture that's wrapped around him, not in the shape itself
  plain() { const c = new Clay(); c.ops = this.ops.filter(o => !o[7]); return c; }
  put(s, k = .5) { this.ops.push([0, s.f, ...s.c, s.r, k, this.fine]); return this; }
  cut(s, k = .25) { this.ops.push([1, s.f, ...s.c, s.r, k, this.fine]); return this; }
  press(f, c, r) { this.ops.push([2, f, ...c, r, 0, this.fine]); return this; }  // f says how much to add to the surface
  chain(points, rs, k = .4) { points.slice(1).forEach((p, i) => this.put(stick(points[i], p, rs[i] ?? rs.at(-1), rs[i + 1] ?? rs.at(-1)), k)); return this; }
  d(x, y, z) {
    let v = 1e3;
    for (const [kind, f, cx, cy, cz, r, k] of this.ops) {
      const q = Math.hypot(x - cx, y - cy, z - cz) - r;
      if (kind === 0) { if (q <= v + k) v = melt(v, f(x, y, z), k); }
      else if (kind === 1) { if (q <= -v + k) v = -melt(-v, f(x, y, z), k); }
      else if (q <= 0 && Math.abs(v) < 2.5) v -= f(x, y, z);
    }
    return v;
  }
  // The same clay, but only what matters within R of a spot (and a little more than `more` past that)
  around([x, y, z], R, more = 2.6) { const c = new Clay(); c.ops = this.ops.filter(([, , a, b, d, r, k]) => Math.hypot(x - a, y - b, z - d) - r - R <= k + more); return c; }
  here(p, cell = 4, more = 2.6) {
    const q = p.map(v => Math.floor(v / cell)), key = ((q[0] + 512) * 1024 + q[1] + 512) * 1024 + q[2] + 512, kept = (this.kept ??= {})[cell] ??= new Map();
    if (!kept.has(key)) kept.set(key, this.around(q.map(v => (v + .5) * cell), cell * .87, more));
    return kept.get(key);
  }
  slope(p, e = .06) { const [x, y, z] = p; return [this.d(x + e, y, z) - this.d(x - e, y, z), this.d(x, y + e, z) - this.d(x, y - e, z), this.d(x, y, z + e) - this.d(x, y, z - e)].map(v => v / (2 * e)); }
  tilt([x, y, z], e = .06) { const a = this.d(x + e, y - e, z - e), b = this.d(x - e, y - e, z + e), c = this.d(x - e, y + e, z - e), d = this.d(x + e, y + e, z + e); return [a - b - c + d, -a - b + c + d, -a + b - c + d].map(v => v / (4 * e)); }   // the same, but quicker
  land(from, way, far = 60) { way = unit(way); let t = 0; for (let k = 0; k < 200 && t < far; k++) { const d = this.d(...plus(from, way, t)); if (d < .01) break; t += Math.max(d * .7, .01); } return plus(from, way, t); }
  lay(from, way, lift = 0) { const p = this.land(from, way); return lift ? plus(p, unit(this.slope(p, .3)), lift) : p; }
}

// --- Clay into triangles ------------------------------------------------------------------------------
function mesh(clay, [x1, y1, z1, x2, y2, z2], h) {
  const B = 8, nx = Math.ceil((x2 - x1) / h / B) * B + 1, ny = Math.ceil((y2 - y1) / h / B) * B + 1, nz = Math.ceil((z2 - z1) / h / B) * B + 1;
  const g = new Float32Array(nx * ny * nz).fill(NaN), at = (i, j, k) => (k * ny + j) * nx + i, near = [];
  for (let k = 0; k < nz - 1; k += B) for (let j = 0; j < ny - 1; j += B) for (let i = 0; i < nx - 1; i += B) {
    if (Math.abs(clay.d(x1 + (i + B / 2) * h, y1 + (j + B / 2) * h, z1 + (k + B / 2) * h)) > h * B * .87 * 1.7 + .5) continue;
    const some = clay.around([x1 + (i + B / 2) * h, y1 + (j + B / 2) * h, z1 + (k + B / 2) * h], h * B * .87 + .1); if (!some.ops.length) continue;
    near.push([i, j, k, some]);
    for (let c = 0; c <= B; c++) for (let b = 0; b <= B; b++) for (let a = 0; a <= B; a++) { const n = at(i + a, j + b, k + c); if (g[n] !== g[n]) g[n] = some.d(x1 + (i + a) * h, y1 + (j + b) * h, z1 + (k + c) * h); }
  }
  const P = [], T = [], id = new Map(), E = [[0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3], [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7]];
  for (const [bi, bj, bk, some] of near) for (let c = 0; c < B; c++) for (let b = 0; b < B; b++) for (let a = 0; a < B; a++) {
    const i = bi + a, j = bj + b, k = bk + c, v = []; let low = 0;
    for (let q = 0; q < 8; q++) { const d = g[at(i + (q & 1), j + (q >> 1 & 1), k + (q >> 2))]; v.push(d); if (d < 0) low++; }
    if (!low || low === 8) continue;
    let s = [0, 0, 0], n = 0;
    for (const [p, q] of E) if (v[p] < 0 !== v[q] < 0) { const t = v[p] / (v[p] - v[q]); for (let m = 0; m < 3; m++) { const o = p >> m & 1, w = q >> m & 1; s[m] += o + (w - o) * t; } n++; }
    let p = [x1 + (i + s[0] / n) * h, y1 + (j + s[1] / n) * h, z1 + (k + s[2] / n) * h]; const home = p;
    for (let r = 0; r < 3; r++) { const d = some.d(...p); if (Math.abs(d) < .004) break; const m = some.slope(p, .04), mm = dot(m, m); if (mm < .01) break; p = plus(p, m, -d / mm); }
    if (size(less(p, home)) > h * .9) p = home;
    id.set(at(i, j, k), P.length); P.push(p);
  }
  for (const [n] of id) {
    const i = n % nx, j = Math.floor(n / nx) % ny, k = Math.floor(n / nx / ny);
    [[1, 0, 0, [0, -1, 0], [0, 0, -1]], [0, 1, 0, [0, 0, -1], [-1, 0, 0]], [0, 0, 1, [-1, 0, 0], [0, -1, 0]]].forEach(([a, b, c, u, w]) => {
      const p = g[n], q = g[at(i + a, j + b, k + c)];
      if (!(p < 0 !== q < 0)) return;
      const four = [n, at(i + u[0], j + u[1], k + u[2]), at(i + u[0] + w[0], j + u[1] + w[1], k + u[2] + w[2]), at(i + w[0], j + w[1], k + w[2])].map(m => id.get(m));
      if (four.includes(undefined)) return;
      const o = p < 0 ? four : four.reverse(), short = (s, t) => size(less(P[o[s]], P[o[t]]));
      short(0, 2) <= short(1, 3) ? T.push([o[0], o[1], o[2]], [o[0], o[2], o[3]]) : T.push([o[1], o[2], o[3]], [o[1], o[3], o[0]]);
    });
  }
  return { P, T };
}

// Leave out what's buried in another lump
function bare(m, others, deep) {
  const under = m.P.map(p => others.some(c => c.here(p).d(...p) < -deep)), T = m.T.filter(t => !t.every(v => under[v])), to = new Map(), P = [];
  return { T: T.map(t => t.map(v => { if (!to.has(v)) { to.set(v, P.length); P.push(m.P[v]); } return to.get(v); })), P };
}

// Fewer triangles in nearly the same shape: join the two corners that change it least, over and over
function shrink({ P, T }, want) {
  const n = P.length, p = new Float64Array(n * 3), Q = new Float64Array(n * 10), on = Array.from({ length: n }, () => []), age = new Int32Array(n), dead = new Uint8Array(T.length);
  P.forEach((v, i) => p.set(v, i * 3)); const t = T.map(v => v.slice()), at = i => [p[i * 3], p[i * 3 + 1], p[i * 3 + 2]];
  const plane = (i, [a, b, c], d, w) => { const o = i * 10; [a * a, a * b, a * c, a * d, b * b, b * c, b * d, c * c, c * d, d * d].forEach((v, k) => Q[o + k] += v * w); };
  const sides = new Map();
  t.forEach((v, f) => {
    const [a, b, c] = v.map(at), m = cross(less(b, a), less(c, a)), k = size(m); v.forEach(i => on[i].push(f));
    if (k > 1e-12) { const u = m.map(q => q / k), d = -dot(u, a); v.forEach(i => plane(i, u, d, k / 2)); }
    for (let e = 0; e < 3; e++) { const i = v[e], j = v[(e + 1) % 3], key = Math.min(i, j) * n + Math.max(i, j); sides.set(key, sides.has(key) ? null : [i, j, m]); }
  });
  for (const s of sides.values()) if (s) { const [i, j, m] = s, e = less(at(j), at(i)), u = unit(cross(e, m)), d = -dot(u, at(i)), w = dot(e, e) * 4; plane(i, u, d, w); plane(j, u, d, w); }
  const heap = [], up = k => { const v = heap[k]; while (k) { const q = k - 1 >> 1; if (heap[q][0] <= v[0]) break; heap[k] = heap[q]; k = q; } heap[k] = v; };
  const pop = () => { const top = heap[0], v = heap.pop(); if (heap.length) { let k = 0; for (;;) { let c = k * 2 + 1; if (c >= heap.length) break; if (c + 1 < heap.length && heap[c + 1][0] < heap[c][0]) c++; if (heap[c][0] >= v[0]) break; heap[k] = heap[c]; k = c; } heap[k] = v; } return top; };
  const cost = (q, [x, y, z]) => q[0] * x * x + 2 * q[1] * x * y + 2 * q[2] * x * z + 2 * q[3] * x + q[4] * y * y + 2 * q[5] * y * z + 2 * q[6] * y + q[7] * z * z + 2 * q[8] * z + q[9];
  const offer = (i, j) => {
    const q = []; for (let k = 0; k < 10; k++) q.push(Q[i * 10 + k] + Q[j * 10 + k]);
    const a = at(i), b = at(j), m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2], e = size(less(a, b)), c = [a, b, m];
    const [A, B, C, D, F, G, H, I, J] = q, det = A * (F * I - G * G) - B * (B * I - G * C) + C * (B * G - F * C);
    if (Math.abs(det) > 1e-7) { const s = [-(D * (F * I - G * G) - B * (H * I - G * J) + C * (H * G - F * J)) / det, -(A * (H * I - J * G) - D * (B * I - G * C) + C * (B * J - H * C)) / det, -(A * (F * J - G * H) - B * (B * J - H * C) + D * (B * G - F * C)) / det]; if (size(less(s, m)) < e) c.push(s); }
    let best = null, low = Infinity; for (const s of c) { const v = Math.max(cost(q, s), 0) + e * e * e * 1e-5; if (v < low) { low = v; best = s; } }
    heap.push([low, i, j, age[i], age[j], best]); up(heap.length - 1);
  };
  const ring = i => { const s = new Set(); for (const f of on[i]) if (!dead[f]) for (const v of t[f]) if (v !== i) s.add(v); return s; };
  for (let i = 0; i < n; i++) for (const j of ring(i)) if (i < j) offer(i, j);
  let left = t.length;
  while (left > want && heap.length) {
    const [, i, j, a, b, to] = pop(); if (age[i] !== a || age[j] !== b) continue;
    const ri = ring(i), rj = ring(j), both = [...ri].filter(v => rj.has(v)), shared = on[i].filter(f => !dead[f] && t[f].includes(j));
    if (both.length !== shared.length) continue;
    const turns = (me, other) => on[me].some(f => { if (dead[f] || t[f].includes(other)) return false; const o = t[f].map(at), w = t[f].map((v, k) => v === me ? to : o[k]), u = cross(less(o[1], o[0]), less(o[2], o[0])), m = cross(less(w[1], w[0]), less(w[2], w[0])); return dot(u, m) < .25 * size(u) * size(m) || size(m) < 1e-5; });
    if (turns(i, j) || turns(j, i)) continue;
    for (const f of shared) { dead[f] = 1; left--; }
    for (const f of on[j]) if (!dead[f]) { t[f] = t[f].map(v => v === j ? i : v); on[i].push(f); }
    on[i] = on[i].filter(f => !dead[f]); on[j] = []; p.set(to, i * 3); for (let k = 0; k < 10; k++) Q[i * 10 + k] += Q[j * 10 + k];
    age[i]++; age[j] = -1; for (const v of ring(i)) offer(i, v);
  }
  const map = new Map(), R = [], U = [];
  t.forEach((v, f) => { if (!dead[f]) U.push(v.map(i => { if (!map.has(i)) { map.set(i, R.length); R.push(at(i)); } return map.get(i); })); });
  return { P: R, T: U };
}

// Which way each corner faces, and how much of the sky it can see (0 to 1)
function finish(m, clay, all) {
  const near = (x, y, z) => { let v = 1e3; const p = [x, y, z]; for (const c of all) v = Math.min(v, c.here(p, 8, 5.5).d(x, y, z)); return v; }, ways = [];
  for (let k = 0; k < 14; k++) { const z = 1 - (k + .5) / 14, r = Math.sqrt(1 - z * z), a = k * 2.39996; ways.push([Math.cos(a) * r, Math.sin(a) * r, z]); }
  m.N = m.P.map(p => unit(clay.here(p).slope(p, .12)));
  m.A = m.P.map((p, i) => {
    const n = m.N[i], F = frame(n, Math.abs(n[2]) < .9 ? [0, 0, 1] : [1, 0, 0]); let sum = 0, all_ = 0;
    for (const w of ways) { const d = plus(plus([n[0] * w[2], n[1] * w[2], n[2] * w[2]], F[1], w[0]), F[2], w[1]); let see = 1; for (const t of [.5, 1.1, 2.4, 5, 10]) see = Math.min(see, clamp(near(...plus(plus(p, n, .12), d, t)) / (t * .55))); const k = w[2] * (.75 + .25 * d[2]); sum += see * k; all_ += k; }
    return sum / all_;
  });
  return m;
}
