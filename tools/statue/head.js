// His head, measured from his bust portrait (docs/images/mad-king.jpg, laid out level in inches by ref.js). y is across, z is up, and he faces +x.
// Everything here is where it would be if he looked straight ahead. king() bows it down a little afterwards.
function turned(clay, [px, , pz], angle) {  // the same clay, leaning forward around a line across it
  const c = Math.cos(angle), s = Math.sin(angle), out = new Clay();
  out.ops = clay.ops.map(([kind, f, x, y, z, r, k, fine]) => [kind, (x, y, z) => { const a = x - px, b = z - pz; return f(px + a * c - b * s, y, pz + a * s + b * c); }, px + (x - px) * c + (z - pz) * s, y, pz - (x - px) * s + (z - pz) * c, r, k, fine]);
  return out;
}
const turn = ([x, y, z], [px, , pz], a) => [px + (x - px) * Math.cos(a) + (z - pz) * Math.sin(a), y, pz - (x - px) * Math.sin(a) + (z - pz) * Math.cos(a)];
const along = (list, v) => { let k = 0; while (k < list.length - 2 && v > list[k + 1][0]) k++; const t = clamp((v - list[k][0]) / (list[k + 1][0] - list[k][0])); return mix(list[k][1], list[k + 1][1], t); };
const GEMS = [], RUBY = [.34, .035, .04], SAPPHIRE = [.05, .09, .32], EMERALD = [.03, .22, .11];   // [where, how big, colour]: what's left of the glass
const X = 1.2, Y = -.3;                                                       // the middle of his head
const HAIRLINE = [[0, 95.95], [1.5, 95.8], [3, 95.3], [4.2, 95.15], [5, 96.1], [5.5, 97.6], [5.9, 98.7], [6.6, 99.3], [7.2, 100.3]];   // the top of his beard
const BROW = { [-1]: [[-.95, 104.02, .36], [-2.2, 104.05, .46], [-3.5, 104.38, .44], [-4.6, 104.5, .36], [-5.5, 104.0, .2]], [1]: [[.9, 104.08, .36], [2.2, 104.38, .46], [3.6, 104.84, .44], [4.6, 105.0, .36], [5.6, 104.45, .2]] };
const LIP = [[.25, 99.9, .5], [1.5, 99.82, .58], [3, 99.5, .56], [4.5, 99.08, .46], [5.6, 98.5, .32], [6.3, 97.9, .16]];   // his moustache
const TEETH = { up: [[-3.8, -3.42, 97.6, 98.3], [-3.4, -3.08, 97.6, 98.4], [-3.05, -2.78, 97.65, 98.5], [-2.76, -2.1, 97.62, 98.64], [-2.06, -1.25, 97.88, 98.8], [-1.22, -.03, 97.86, 98.93], [0, 1.18, 97.86, 98.95], [1.2, 2.02, 97.9, 98.8], [2.05, 2.72, 97.72, 98.68], [2.75, 3.15, 97.6, 98.5], [3.18, 3.5, 97.55, 98.4], [3.53, 3.9, 97.5, 98.3]],
  low: [[-3.5, -2.9, 97.2, 97.55], [-2.86, -2.5, 97.1, 97.6], [-2.47, -1.83, 96.95, 97.72], [-1.8, -1.02, 96.95, 97.86], [-.98, -.06, 96.95, 97.84], [0, .9, 96.95, 97.84], [.93, 1.74, 96.95, 97.84], [1.78, 2.46, 96.95, 97.72], [2.5, 2.9, 97.05, 97.58], [2.94, 3.5, 97.15, 97.52]] };

// How much of a spot is hair, and which: used for the shape and for the colour
function hairy(x, y, z) { x -= X; y -= Y; const w = Math.abs(y), top = along(HAIRLINE, w), back = mix(.9, 2.1, ramp(91.5, 94, z)) + .4 * ramp(97, 100, z); return ramp(.45, -.45, z - top) * ramp(-.8, .6, x - back - .55 * noise(z * .8, y > 0 ? 3 : 8, 1)) * ramp(101.5, 98.5, z); }
const near = (path, y, z) => { let best = 9; for (let k = 0; k < path.length - 1; k++) { const [a, b, r] = path[k], [c, d, q] = path[k + 1], t = clamp(((y - a) * (c - a) + (z - b) * (d - b)) / ((c - a) ** 2 + (d - b) ** 2)); best = Math.min(best, Math.hypot(y - mix(a, c, t), z - mix(b, d, t)) - mix(r, q, t)); } return best; };
const browed = (x, y, z) => { x -= X; y -= Y; return x < 3 ? 0 : ramp(.22, -.05, near(BROW[y > 0 ? 1 : -1], y, z)); }, lipped = (x, y, z) => { x -= X; y = Math.abs(y - Y); return x < 3 ? 0 : ramp(.25, -.05, near(LIP, y, z)); };

function kingsHead() {
  const V = (...v) => v, head = new Clay(), gold = new Clay(), both = f => { f(1); f(-1); }, IN = V(-1, 0, 0);
  const H = (x, y, z) => V(x + X, y + Y, z), on = (c, y, z, o = 0) => { const p = c.land(H(40, y, z), IN); return o ? plus(p, unit(c.slope(p, .35)), o) : p; };
  const seed = n => hash(n, 77, 5);

  // Skin: narrow at the crown, and as wide as a barrel at the jaw
  const skin = new Column([[87.6, 3.2, 6, 2, 2, X + 1.4, Y], [89, 5.2, 6.1, 4, 4, X + 1, Y], [91, 6.9, 6.3, 5.8, 5.8, X + .6, Y], [93, 7.9, 6.6, 6.7, 6.7, X + .2, Y], [95, 8.4, 6.9, 6.95, 6.95, X, Y], [97.5, 8.6, 7.3, 7, 7, X, Y], [100, 8.3, 7.7, 7.15, 7.15, X, Y], [102, 7.9, 7.9, 7.1, 7.1, X, Y], [104, 7.6, 7.9, 6.7, 6.7, X, Y], [106, 7.1, 7.6, 6.1, 6.1, X, Y], [109, 5.6, 6.2, 4.8, 4.8, X, Y], [111, 3.4, 4, 3, 3, X, Y]]);
  head.put(skin.solid(null, .9), 0).put(stick(H(-2.2, 0, 82), H(-1.6, 0, 95), 5.7, 5.6), 1);
  const flat = new Clay(); flat.ops = head.ops.slice();   // before the features go on
  both(s => {
    head.put(egg(on(flat, s * 4.5, 101.15, -1.05), [1.9, 2.35, 1.75]), 1.3);                                     // cheeks, pushed up by the grin
    head.chain(BROW[s].map(([y, z, r]) => on(flat, y, z - .12, -.35)), [.85, .95, .9, .8, .6], .8);            // the ridge his brows sit on
  });
  head.put(egg(on(flat, 0, 97.4, -2.6), [3.3, 6, 3.2]), 1.6);                                                     // his whole jaw comes forward to smile
  head.put(egg(H(2.7, 0, 91.6), [6.3, 6.7, 4.5]), 1.3);                                                             // and his beard hangs down in a big round U
  const big = new Clay(); big.ops = head.ops.slice();
  both(s => {  // eyes, half shut. [outer corner, inner corner, how far the lids open]
    const [a, b, up, low, iy, iz] = s < 0 ? [V(-5.05, 102.55), V(-2.05, 102.84), .72, .34, -3.45, 102.88] : [V(5.05, 102.57), V(2.0, 102.86), .78, .32, 3.3, 102.97], yc = (a[0] + b[0]) / 2, w = Math.abs(a[0] - b[0]) / 2, zc = y => mix(b[1], a[1], clamp((y - b[0]) / (a[0] - b[0])));
    const f = on(big, yc, 102.9), c = V(f[0] - 2, f[1] - s * .15, 102.75), r = 1.6, gap = y => Math.max(0, 1 - ((y - yc) / w) ** 2);
    head.cut(egg(V(f[0] + .55, f[1], 102.95), [1.35, 1.75, 1]), .8);
    head.put(ball(c, r), .05);
    head.put({ c, r: r + .6, f(x, y, z) { const q = y - Y, d = Math.hypot(x - c[0], (y - c[1]) * .86, z - c[2]) - r - .27, g = gap(q), open = Math.min(zc(q) + up * g ** .8 - z, z - zc(q) + low * g); return Math.max(d, open * .8, c[0] - x); } }, .1);
    head.chain([[b[0], b[1] + .25], [yc - s * .6, 103.72], [yc + s * .5, 103.68], [a[0], a[1] + .42]].map(([y, z]) => on(head, y, z, -.05)), [.16, .24, .24, .16], .25);   // the fold over the lid
    head.chain([[b[0] - s * .1, 102.45], [yc - s * .5, 102.02], [yc + s * .5, 101.95], [a[0] - s * .1, 102.2]].map(([y, z]) => on(head, y, z, -.12)), [.22, .34, .34, .2], .3);   // bags
    head.chain([[b[0] - s * .1, 102.1], [yc - s * .4, 101.68], [yc + s * .7, 101.62]].map(([y, z]) => on(head, y, z, .1)).map((p, k, l) => p), [.01], .01);
    const i = on(head, iy, iz); head.cut(hoop(V(i[0], i[1], iz), V(1, 0, 0), .5, .06), .04).cut(ball(V(i[0] + .06, i[1], iz), .25), .04);
  });
  // Nose: short, wide, and turned up
  const n0 = on(big, 0, 102.4)[0], tip = V(n0 + 1.65, Y, 101.95);
  head.chain([V(n0 - .5, Y, 103.95), V(n0 + .15, Y, 103), V(n0 + .75, Y, 102.1)], [.62, .92, 1.2], .8).put(egg(V(n0 + 1.5, Y, 101.92), [1.02, 1.2, .95]), .7);
  both(s => head.put(egg(V(n0 + .55, Y + s * 1.38, 101.28), [1.2, .74, .74], frame(V(1, -s * .25, 0))), .55));
  both(s => head.cut(egg(V(n0 + 1.45, Y + s * .98, 100.86), [.9, .4, .3], frame(V(1, s * .3, -.35))), .14));
  both(s => head.cut(stick(V(n0 + .9, Y + s * 2.1, 101.75), V(n0 + .2, Y + s * 2.2, 100.9), .1), .3));

  // The lines a grin like that makes
  const crease = (path, r, k, o = .05) => head.ops.push(...new Clay().chain(path.map(([y, z]) => on(head, y, z, o)), r, k).ops.map(q => [1, ...q.slice(1, 6), k, head.fine]));
  both(s => {
    crease([[s * 2.15, 101.7], [s * 2.75, 101.05], [s * 3.7, 100.5], [s * 4.9, 100.15], [s * 6, 99.8]], [.16, .2, .2, .16, .08], .55);
    crease([[s * 5.5, 102.3], [s * 6.2, 102.15]], [.07, .03], .25, .12); crease([[s * 5.4, 101.95], [s * 6, 101.5]], [.07, .03], .25, .12);
    crease([[s * 6.1, 101.9], [s * 6.7, 101.1], [s * 6.8, 100.2]], [.08, .1, .05], .35);
  });
  crease([[-.3, 103.95], [-.28, 104.6], [-.6, 105.25]], [.13, .14, .05], .4); crease([[.35, 104], [.3, 104.7], [.55, 105.4]], [.13, .14, .05], .4); crease([[-.7, 103.5], [0, 103.72], [.7, 103.5]], [.07, .1, .07], .3);
  head.fine = true;
  for (const [a, b] of [[[-3.9, 105.55], [-.9, 105.3]], [[1, 105.45], [3.3, 105.7]]]) crease([a, [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + .1], b], [.03, .07, .03], .3);
  crease([[-5.2, 105.5], [-5.6, 104.6], [-5.9, 103.4]], [.05, .09, .04], .15);                                   // his scar
  head.fine = false;

  // The grin: ten inches of it
  const front = y => on(big, y, 97.9)[0], top = y => 99.05 - .012 * y * y - .0011 * y ** 4, low = y => 96.85 + .0019 * y ** 4, lips = new Clay();
  const F0 = front(0);
  head.cut({ c: V(F0, Y, 98), r: 6.2, f(x, y, z) { y -= Y; return Math.max((z - top(y)) * .9, (low(y) - z) * .75, F0 - 2.6 - .1 * y * y - x, Math.abs(y) - 5.1); } }, .25);
  for (const [row, back] of [["up", .28], ["low", .42]]) TEETH[row].forEach(([a, b, z1, z2], k) => {
    const y = (a + b) / 2, p = V(front(y) - back - .55 - .03 * y * y, y + Y, 0), q = row === "up" ? z2 + .1 : z2, l = row === "up" ? z1 : z1 - .15;
    (row === "up" && k === 3 ? gold : head).put(brick(V(p[0], p[1], (l + q) / 2), [.55, (b - a) / 2 + .012, (q - l) / 2 + .01], Math.min(.24, (b - a) * .32), frame(V(1, .15 * y, 0))), .03);
  });
  head.put({ c: V(F0 - 1, Y, 98.7), r: 5, f(x, y, z) { y -= Y; const g = front; return Math.max(Math.abs(z - 98.95 + .012 * y * y + .0011 * y ** 4) - .22, x - (F0 - .55 - .1 * y * y), F0 - 2.4 - .1 * y * y - x, Math.abs(y) - 4.6); } }, .15);   // gums
  lips.chain([[-4.95, 98], [-4.3, 97.25], [-3.4, 96.78], [-2, 96.55], [0, 96.5], [2, 96.55], [3.4, 96.78], [4.3, 97.25], [4.95, 98]].map(([y, z]) => on(big, y, z, -.12)), [.2, .3, .38, .44, .46, .44, .38, .3, .2], .3); head.ops.push(...lips.ops.map(q => [...q.slice(0, 6), .3, false]));
  crease([[-3, 96.02], [-1.2, 95.95], [0, 95.95], [1.2, 95.95], [3, 96.02]], [.1, .16, .18, .16, .1], .45);
  both(s => crease([[s * 5.15, 98.1], [s * 5.25, 97.2], [s * 4.7, 96.3]], [.1, .14, .05], .4));

  // Ears, and the rings in them
  const drops = [];
  both(s => {
    // A proper ear: a rolled rim, the fold inside it, a hollow, the little flap in front, and a lobe. u is towards his face, v is up, o is out
    const c = H(-.55, s * 7.55, 100.8), F = frame(unit(V(.5, s, 0))), at = (u, v, o) => plus(plus(plus(c, F[1], -s * (u - .16 * v)), F[2], v), F[0], o), E = [F[0], F[1], unit(plus(F[2], F[1], s * .16))];
    head.put(egg(at(-.1, .25, .1), [.5, 1.5, 2.15], E), .35).put(egg(at(.25, -1.95, .3), [.42, .78, .85], E), .35).put(egg(at(.5, -.2, -.5), [.9, 1, 1.9], E), .6);
    head.cut(egg(at(-.1, .15, .95), [.75, 1.2, 1.75], E), .2);
    head.chain([at(.55, .1, .3), at(.95, .75, .45), at(.95, 1.55, .6), at(.35, 2.25, .68), at(-.5, 2.35, .7), at(-1.2, 1.8, .7), at(-1.5, .9, .68), at(-1.45, -.1, .62), at(-1.15, -1, .55), at(-.65, -1.7, .45)], [.2, .3, .34, .35, .36, .37, .36, .34, .3, .22], .18);
    head.chain([at(.1, 1.45, .35), at(-.45, .95, .5), at(-.78, .3, .58), at(-.8, -.45, .58), at(-.5, -1.05, .52), at(0, -1.25, .5)], [.16, .25, .28, .28, .26, .2], .2).chain([at(-.35, 1.65, .36), at(-.6, .85, .5)], [.15, .22], .2);
    head.cut(egg(at(.1, -.3, .7), [.72, .62, .72], E), .2).put(egg(at(.72, -.4, .5), [.34, .32, .5], E), .2).cut(ball(at(.3, -.3, .05), .28), .15);
    const r = plus(at(.25, -2.55, .45), V(0, s * .35, -.75)); gold.put(hoop(r, V(1, s * .25, 0), 1.0, .25), .05).put(ball(plus(r, V(0, 0, -1.3)), .38), .1).put(egg(plus(r, V(0, 0, -2.3)), [.4, .4, .75]), .08); drops.push([plus(r, V(0, 0, -2.3)), .85, RUBY]);
  });

  // --- Hair: a soft lump first, and then lock by lock ----------------------------------------------------
  head.press((x, y, z) => { const m = hairy(x, y, z); return m ? m * (.4 + .35 * ramp(98, 93, z)) : 0; }, H(1, 0, 94), 13);
  both(s => head.chain(LIP.map(([y, z, r]) => on(big, s * y, z, .12)), LIP.map(l => l[2] * .95), .22));
  both(s => head.chain(BROW[s].map(([y, z, r]) => on(big, y, z - .06, .3)), BROW[s].map(l => l[2] * .9), .2));
  const coat = new Clay(); coat.ops = head.ops.slice();
  const lock = (c, p, way, long, r, bend, fine) => {  // one lock: fat in the middle, thin at the end, lying on the surface
    let q = p; const pts = [], was = head.fine, N = 5;
    for (let k = 0; k <= N; k++) { const n = unit(c.slope(q, .3)), g = c.d(...q), t = unit(plus(way, n, -dot(way, n))), b = cross(n, t); q = plus(q, n, -g); pts.push(plus(plus(q, n, .12 * Math.sin(Math.PI * (k + .4) / (N + 1)) - .03), b, bend * Math.sin(k / N * 4.2) * long * .16)); q = plus(q, t, long / N); }
    head.fine = fine; head.chain(pts, [r * .7, r * .95, r, r * .88, r * .62, r * .2], .05); head.fine = was;
  };
  let id = 0;
  for (let row = 0; row < 14; row++) {  // his beard, from the bottom up, so that each row lies over the one below it
    const z = 87.4 + row * .97;
    for (let k = -28; k <= 28; k++) {
      const a = (k + (row % 2) * .5 + .5 * (seed(++id) - .5)) * 4.3 * Math.PI / 180, h = z + .8 * (seed(++id) - .5), d = V(Math.cos(a), Math.sin(a), 0), p = coat.land(plus(H(1, 0, h), d, 30), V(-d[0], -d[1], 0));
      if (hairy(...p) < .55 || size(less(p, H(1, 0, h))) > 13 || h < 92 && p[0] - X < 1) { id += 3; continue; }
      const y = p[1] - Y, way = unit(V(-.12, (z > 95 ? .03 : .075) * y + .34 * (seed(++id) - .5), -1)), edge = z < 88.9;
      lock(coat, p, way, 3 + 1.2 * seed(++id), .25 + .12 * seed(id + 9), 1.1 * (seed(++id) - .5), !edge);
    }
  }
  for (let k = 0; k < 9; k++) { const y = (k - 4) * .8 + .3 * (seed(k) - .5), p = coat.land(H(4.6 + .8 * seed(k + 20), y, 70), V(0, 0, 1)); head.chain([plus(p, V(0, 0, .7)), plus(p, V(.1, -.04 * y, -.2)), plus(p, V(.2, -.1 * y, -1 - .5 * seed(k + 50)))], [.75, .5, .12], .4); }   // the tufts at the end of it
  both(s => {  // his moustache, sweeping out from under his nose
    for (let layer = 0; layer < 4; layer++) for (let k = 0; k < 9; k++) {
      const t = (k + .5 * (layer % 2) + .3 * (seed(++id) - .5)) / 9, y = .15 + 5.2 * t, z = along(LIP.map(l => [l[0], l[1]]), y), r = along(LIP.map(l => [l[0], l[2]]), y), up = [-.75, .7, -.3, .25][layer] * r, p = on(coat, s * y, z + up);
      lock(coat, p, unit(V(-.1, s, [-.45, -.08, -.32, -.2][layer] - .5 * t)), 2.3 - .5 * t, .2, .25 * s, true);
    }
    const B = BROW[s], m = B.map(l => [Math.abs(l[0]), l[1]]), R = B.map(l => [Math.abs(l[0]), l[2]]);
    for (let layer = 0; layer < 2; layer++) for (let k = 0; k < 10; k++) { const y = .85 + 4.5 * (k + .5 * layer) / 10, z = along(m, y), r = along(R, y), p = on(coat, s * y, z + (layer ? .35 : -.4) * r); lock(coat, p, unit(V(0, s, (layer ? .1 : .5) - .12 * k)), 1.15, .17, 0, true); }
  });
  for (let k = -1; k <= 1; k++) lock(coat, on(coat, k * .35, 95.9), V(0, k * .15, -1), 1.3, .26, 0, true);

  // --- His crown, which he had no right to. It sits low at the back ------------------------------------------
  const gems = [], crown = new Clay(), cap = new Clay(), M = H(-.25, 0, 0), deg = Math.PI / 180, band = new Column([[105.5, 7.7, 7.7, 6.75, 6.75, M[0], M[1]], [108, 8.35, 8.35, 7.4, 7.4, M[0], M[1]]]), Z = 106.75;
  crown.put({ c: V(M[0], M[1], Z), r: 9.8, f(x, y, z) { const [d] = band.side(x, y, z); return Math.max(Math.abs(d) - .34, 105.6 - z, z - 107.9); } }, .05);
  const ring = (z, R) => { const N = 76, at = i => { const a = i / N * 2 * Math.PI, [x, y] = band.rim(a, z); return V(x + Math.cos(a) * .3, y + Math.sin(a) * .3, z); }; for (let i = 0; i < N; i++) { const p = at(i), q = at(i + 1), w = unit(less(q, p)); crown.put(egg(plus(p, less(q, p), .5), [.46, R, R], frame(unit(plus(w, V(0, 0, 1), .75)), V(Math.cos(i / N * 2 * Math.PI), Math.sin(i / N * 2 * Math.PI), 0))), .06); } };
  ring(105.75, .27); ring(107.8, .24);
  for (let k = 0; k < 12; k++) {
    const a = k * 30 * deg, [x, y, z] = band.rim(a, Z), n = unit(V(Math.cos(a), Math.sin(a), -.1)), p = plus(V(x, y, z), n, .32), F = frame(n); gems.push([plus(p, n, .25), k % 2 ? .5 : k % 3 ? .55 : .72, k % 2 ? EMERALD : k % 4 ? SAPPHIRE : RUBY]);
    if (k % 2) crown.put(brick(p, [.2, .58, .58], .08, [F[0], unit(plus(F[1], F[2])), unit(less(F[2], F[1]))]), .05).put(brick(plus(p, n, .15), [.28, .36, .36], .1, [F[0], unit(plus(F[1], F[2])), unit(less(F[2], F[1]))]), .03);
    else crown.put(egg(p, [.28, k % 3 ? .66 : .9, .64], F), .05).put(egg(plus(p, n, .12), [.38, k % 3 ? .46 : .68, .44], F), .03);
  }
  for (let k = 0; k < 16; k++) {
    const a = k * 22.5 * deg, n = V(Math.cos(a), Math.sin(a), 0), s = V(-n[1], n[0], 0), base = band.rim(a, 107.8), at = (h, w = 0) => plus(plus(plus(base, n, .05 + .16 * h), s, w), [0, 0, 1], h), F = [n, s, V(0, 0, 1)];
    if (k % 2) crown.chain([at(0), at(1.5)], [.75, .28], .1).put(ball(at(1.95), .34), .05);
    else {
      gems.push([plus(at(2.5), n, .42), .5, RUBY]);
      crown.chain([at(0), at(1)], [.62, .36], .15).put(egg(at(2.5), [.34, .78, 1.75], F), .15).put(egg(at(2.5), [.5, .25, .6], F), .05).put(ball(at(4.55), .42), .06);
      both(q => crown.chain([at(.95), at(1.35, q * .75), at(1.25, q * 1.25)], [.34, .36, .42], .12));
    }
  }
  cap.put({ c: V(M[0], M[1], 107.6), r: 8.4, f(x, y, z) { const a = Math.atan2(y - M[1], x - M[0]), e = egg(V(M[0], M[1], 107.6), [7.7, 6.9, 4.9]).f(x, y, z); return (e - .5 * Math.abs(Math.cos(a * 4.5)) ** .5 + .3) * .8; } }, .1).put(ball(V(M[0], M[1], 112.3), .5), .3);
  const lean = -4 * deg, pin = V(M[0], 0, 106); head.ops.push(...turned(cap, pin, lean).ops); gold.ops.push(...turned(crown, pin, lean).ops);
  return { head, gold, cap: pin, gems: [...gems.map(([p, r, c]) => [turn(p, pin, lean), r, c]), ...drops] };
}
