// Unwraps the simple model onto one picture, and paints that picture from the fully carved one: its colours, and its fine shape
const AXES = [[[1, 0, 0], [0, 1, 0]], [[-1, 0, 0], [0, -1, 0]], [[0, 1, 0], [-1, 0, 0]], [[0, -1, 0], [1, 0, 0]], [[0, 0, 1], [0, 1, 0]], [[0, 0, -1], [0, 1, 0]]];  // the side a piece faces, and the way u runs across it

function pieces({ P, T }) {  // groups of triangles that can lie flat without covering each other
  const face = T.map(t => cross(less(P[t[1]], P[t[0]]), less(P[t[2]], P[t[0]]))), by = new Map(), done = new Uint8Array(T.length), out = [];
  T.forEach((t, f) => { for (let e = 0; e < 3; e++) { const a = t[e], b = t[(e + 1) % 3], k = Math.min(a, b) * 1e6 + Math.max(a, b); by.has(k) ? by.get(k).push(f) : by.set(k, [f]); } });
  const order = T.map((_, f) => f).sort((a, b) => size(face[b]) - size(face[a]));
  for (const seed of order) {
    if (done[seed]) continue;
    const n = unit(face[seed]); let way = 0, best = -2; AXES.forEach(([a], i) => { if (dot(a, n) > best) { best = dot(a, n); way = i; } });
    const [A, U] = AXES[way], V = cross(U, A).map(v => v), flat = v => [dot(P[v], U), dot(P[v], V)], full = new Set(), mine = [], line = [seed], R = 5; done[seed] = 1;   // V runs down the picture
    for (let h = 0; h < line.length; h++) {
      const f = line[h], [a, b, c] = T[f].map(flat), on = [], D = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); let clash = false;
      if (Math.abs(D) > 1e-9) for (let y = Math.ceil(Math.min(a[1], b[1], c[1]) * R); y <= Math.max(a[1], b[1], c[1]) * R && !clash; y++) for (let x = Math.ceil(Math.min(a[0], b[0], c[0]) * R); x <= Math.max(a[0], b[0], c[0]) * R; x++) {
        const p = x / R - a[0], q = y / R - a[1], s = (p * (c[1] - a[1]) - q * (c[0] - a[0])) / D, t = (q * (b[0] - a[0]) - p * (b[1] - a[1])) / D;
        if (s > .02 && t > .02 && s + t < .98) { const k = y * 4096 + x; if (full.has(k)) { clash = true; break; } on.push(k); }
      }
      if (clash) { done[f] = 0; continue; }
      on.forEach(k => full.add(k)); mine.push(f);
      for (let e = 0; e < 3; e++) { const a = T[f][e], b = T[f][(e + 1) % 3]; for (const g of by.get(Math.min(a, b) * 1e6 + Math.max(a, b))) if (!done[g] && dot(unit(face[g]), A) > .42) { done[g] = 1; line.push(g); } }
    }
    if (!mine.length) { mine.push(seed); done[seed] = 1; }
    let x1 = 1e9, y1 = 1e9, x2 = -1e9, y2 = -1e9; for (const f of mine) for (const v of T[f]) { const [x, y] = flat(v); x1 = Math.min(x1, x); x2 = Math.max(x2, x); y1 = Math.min(y1, y); y2 = Math.max(y2, y); }
    out.push({ way, tris: mine, x: x1, y: y1, w: x2 - x1, h: y2 - y1 });
  }
  return out;
}

const PAD = 3;
function pack(parts, side, dense) {  // as big as they can be and still fit. Sets where each piece goes: at, and k: how many dots there are to an inch
  const all = Object.entries(parts).flatMap(([n, m]) => m.pieces.map(c => (c.k0 = dense[n], c)));
  const lay = S => { all.forEach(c => { c.k = S * c.k0; c.W = Math.ceil(c.w * c.k) + 2 * PAD + 1; c.H = Math.ceil(c.h * c.k) + 2 * PAD + 1; }); all.sort((a, b) => b.H - a.H); const sky = [[0, 0, side]];
    for (const c of all) {  // the lowest place along the skyline it fits in
      let best = null; for (let i = 0; i < sky.length; i++) { if (sky[i][0] + c.W > side) break; let y = 0, j = i, w = 0; while (w < c.W) { y = Math.max(y, sky[j][1]); w += sky[j][2]; j++; } if (!best || y < best[1]) best = [sky[i][0], y]; }
      if (!best || best[1] + c.H > side) return false;
      c.at = best; const [x, y] = best, next = []; for (const [a, b, w] of sky) { const e = a + w; if (e <= x || a >= x + c.W) { next.push([a, b, w]); continue; } if (a < x) next.push([a, b, x - a]); if (e > x + c.W) next.push([x + c.W, b, e - x - c.W]); } next.push([x, y + c.H, c.W]); sky.splice(0, sky.length, ...next.sort((p, q) => p[0] - q[0]));
    } return true; };
  let a = 1, b = 60; for (let k = 0; k < 14; k++) { const m = (a + b) / 2; lay(m) ? a = m : b = m; } lay(a * .999); return a;
}

const tone = (a, b, t) => [mix(a[0], b[0], t), mix(a[1], b[1], t), mix(a[2], b[2], t)];
const HUE = { red: [.42, .07, .06], fur: [.74, .69, .58], rope: [.76, .72, .62], green: [.10, .22, .13], trim: [.40, .33, .15], boot: [.15, .095, .065], hose: [.13, .11, .10], skin: [.66, .42, .29], hair: [.34, .22, .14] };
let PIC = null;   // his bust portrait, level and in inches: {d, w, h, k, y1, z2}
function portraitTone(y, z) {  // how light the portrait is there, where 1 is his skin
  const u = (y - PIC.y1) * PIC.k - .5, v = (PIC.z2 - z) * PIC.k - .5, a = Math.floor(u), b = Math.floor(v); if (a < 1 || b < 1 || a > PIC.w - 3 || b > PIC.h - 3) return 1;
  const at = (i, j) => { const o = (j * PIC.w + i) * 4; return (.3 * PIC.d[o] + .59 * PIC.d[o + 1] + .11 * PIC.d[o + 2]) / 255; }, p = u - a, q = v - b; return mix(mix(at(a, b), at(a + 1, b), p), mix(at(a, b + 1), at(a + 1, b + 1), p), q) / .46;
}
function colour(part, p, n, sky, near, wide, edge) {  // sky: how open it is. near and wide: how open right here. edge: how sharp a corner
  const [x, y, z] = p, big = noise(x * .09, y * .09, z * .09), mid = noise(x * .35 + 7, y * .35, z * .35), small = noise(x * 1.7, y * 1.7, z * 1.7), grain = noise(x * 6, y * 6, z * 6), dark = 1 - clamp(wide * .55 + near * .45);
  const streak = noise(x * .75 + 3, y * .75, z * .035) * .6 + noise(x * 2.1, y * 2.1, z * .06 + 9) * .4, side = ramp(.75, .2, Math.abs(n[2]));
  let c, dim = 1, hue = null, hold = 0, grime = 1.35, glow = 0;
  if (part === 'gold') for (const [at, r, hue] of GEMS) if (Math.hypot(x - at[0], y - at[1], z - at[2]) < r) { const shine = .75 + .5 * clamp(dot(n, [.5, -.35, .8])) + .25 * mid, dirt = clamp(dark * 1.1 + .25 * ramp(.1, .7, small)); return tone(hue.map(v => v * 1.5 * shine + .02), [.09, .08, .06], dirt).map(v => clamp(v)); }
  if (part === 'gold') {
    c = tone([.60, .445, .20], [.72, .57, .30], .5 + .5 * mid); c = tone(c, [.24, .165, .085], clamp(dark * 1.5 + .35 * ramp(0, .8, small + .4 * mid)));
    const worn = ramp(.42, .75, edge * .8 + .42 * mid + .25 * small); c = tone(c, [.46, .41, .34], worn * .35);
    c = tone(c, [.25, .33, .27], .45 * ramp(.15, .6, streak) * side);
  } else if (part === 'blade') {
    c = tone([.37, .37, .37], [.49, .49, .485], .5 + .5 * small); c = tone(c, [.30, .19, .12], .8 * ramp(.2, .75, .6 * mid + .5 * streak + .3 * small + .25 * ramp(20, 0, z))); c = tone(c, [.12, .09, .07], dark * .9);
  } else {
    if (part === 'head') {  // his hair is dark, and his face has the portrait's own light and dark
      const o = turn(p, NECK, -BOW), m = less(turn(plus(p, n), NECK, -BOW), o), hair = Math.max(hairy(...o), browed(...o), lipped(...o)), front = PIC ? ramp(.15, .6, m[0]) * ramp(3, 4.5, o[0] - X) * ramp(105.2, 104.7, o[2]) * ramp(88, 89.5, o[2]) : 0;
      const t = front ? portraitTone(o[1] - Y, o[2]) : 1, strand = .36 + .2 * clamp(edge) + .06 * grain; dim = mix(mix(1, strand, hair), hair > .5 ? mix(strand, clamp(t * .8 + .1, .2, .62), .45) : clamp(t, .22, 1.2) ** .8, front * .8);
      const ear = Math.abs(o[1] - Y) > 7.2 && o[2] > 97.2 && o[2] < 104.2 && Math.abs(o[0] - X) < 4; if (ear) { edge *= .3; grime = .75; }   // thin, so all of it counts as a worn corner
      if (hair > .4) grime = .25; const bite = ramp(4.3, 3.3, Math.abs(o[1] - Y)) * ramp(96.86, 97, o[2] - .002 * (o[1] - Y) ** 4) * ramp(99.2, 98.9, o[2]) * ramp(5.5, 6, o[0] - X); if (bite) { grime = mix(grime, .35, bite); glow = ramp(.25, .8, m[0]) * bite; dim = mix(dim, Math.max(dim, mix(.55, 1.05, ramp(.25, .8, m[0]))), bite); }   // his teeth
      if (PAINT.on) { hue = o[2] > 106.2 + .07 * (o[0] - X) ? HUE.red : hair > .5 ? HUE.hair : HUE.skin; hold = hue === HUE.skin ? .6 : .8; if (front > .5 && hue === HUE.skin && o[2] < 99.1 && o[2] > 96.7 && Math.abs(o[1] - Y) < 4.6) { hue = [.72, .68, .55]; hold = .5; } }
    }
    c = tone([.575, .545, .475], [.665, .635, .565], .5 + .5 * big); c = tone(c, [.50, .44, .35], .5 * ramp(.1, .7, mid)); c = tone(c, [.74, .72, .67], .5 * ramp(.35, .8, edge + .2 * small)); c = c.map(v => v * (1 + .07 * grain + .05 * small));
    c = tone(c, [.235, .225, .195], (part === 'head' ? .3 : .72) * ramp(.05, .62, streak + .25 * mid) * side * ramp(1.02, .4, edge + .35));                    // where rain runs down
    if (PAINT.on && part === 'body') { hue = HUE[PAINT.at(x, y, z)]; hold = .8; } if (PAINT.on && part === 'hands') { hue = HUE.skin; hold = .6; }
    if (hue) { const wear = ramp(.62, .1, edge * .55 + .5 * mid * .6 + .45 * small * .6 + .35 * big + .25 * ramp(.1, .7, streak)); c = tone(c, hue.map((v, i) => v * (1 + .1 * grain) * (.75 + .5 * c[i])), hold * (.3 + .7 * wear)); }
    c = tone(c, [.15, .14, .115], clamp(dark * grime));                                                                             // dirt in the corners
    const moss = ramp(.35, .95, .62 * n[2] * ramp(104, 60, z) + .55 * ramp(26, 0, z) + .55 * mid + .35 * small + .5 * dark - .12), lichen = ramp(.52, .66, noise(x * .8 + 30, y * .8, z * .8)) * ramp(.0, .4, big + .2) * (1 - dark);
    c = tone(c, tone([.17, .21, .085], [.27, .31, .13], .5 + .5 * grain), moss * (part === 'head' ? .3 : .85)); c = tone(c, [.66, .65, .50], lichen * (part === 'head' ? .1 : .38));
    if (dim !== 1) c = c.map((v, i) => v * dim * (dim < .7 ? [1.03, .98, .9][i] : 1));
    const star = part === 'body' && STAR.at ? STAR.at(x, y, z) : 0; if (star) c = tone(c, tone([.58, .43, .19], [.26, .2, .11], clamp(dark * 1.3 + .3 * ramp(0, .7, small))), star * ramp(-.55, -.1, mid + .3 * small));
  }
  const lit = mix(.42 + .58 * ramp(0, .95, sky), .95, glow * .75); return c.map(v => clamp(v * lit));
}

function paint(part, clay, m, list) {  // the pictures of some pieces: [{at, W, H, look, bend}]
  return list.map(c => {
    const { W, H, k } = c, [A, U] = AXES[c.way], V = cross(U, A), look = new Uint8ClampedArray(W * H * 4), bend = new Uint8ClampedArray(W * H * 4), set = new Uint8Array(W * H);
    for (const f of c.tris) {
      const t = m.T[f], q = t.map(v => [(dot(m.P[v], U) - c.x) * k + PAD, (dot(m.P[v], V) - c.y) * k + PAD]), [a, b, d] = q, D = (b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0]); if (Math.abs(D) < 1e-9) continue;
      for (let y = Math.max(0, Math.floor(Math.min(a[1], b[1], d[1]) - .5)); y <= Math.min(H - 1, Math.max(a[1], b[1], d[1])); y++) for (let x = Math.max(0, Math.floor(Math.min(a[0], b[0], d[0]) - .5)); x <= Math.min(W - 1, Math.max(a[0], b[0], d[0])); x++) {
        const p = x + .5 - a[0], r = y + .5 - a[1], s = (p * (d[1] - a[1]) - r * (d[0] - a[0])) / D, u = (r * (b[0] - a[0]) - p * (b[1] - a[1])) / D, w = 1 - s - u; if (s < -1e-4 || u < -1e-4 || w < -1e-4 || set[y * W + x]) continue;
        const get = L => plus(plus(plus([0, 0, 0], L[t[0]], w), L[t[1]], s), L[t[2]], u); let at = get(m.P); const N = unit(get(m.N)), sky = m.A[t[0]] * w + m.A[t[1]] * s + m.A[t[2]] * u, local = clay.here(at, 2, 2.6), home = at;
        for (let i = 0; i < 4; i++) { const e = local.d(...at); if (Math.abs(e) < .01) break; const g = local.tilt(at, .05), gg = dot(g, g); if (gg < .05) break; at = plus(at, g, -e / gg); if (size(less(at, home)) > 1.5) break; }
        if (size(less(at, home)) > 1.5 || Math.abs(local.d(...at)) > .06) { let a = 1.5, was = local.d(...plus(home, N, a)); at = home; for (let s = 1.4; s >= -1.5; s -= .1) { const e = local.d(...plus(home, N, s)); if (was > 0 && e <= 0) { at = plus(home, N, s + .1 * -e / Math.max(1e-6, was - e)); break; } was = e; } }
        let n = unit(local.tilt(at, .05)); if (dot(n, N) < .1) n = N; if (part === 'blade' && dot(n, A) < .45) n = unit(plus(N, A, .8));
        const T = unit(plus(U, N, -dot(U, N))), B0 = cross(N, T), B = dot(B0, V) < 0 ? B0.map(v => -v) : B0, o = (y * W + x) * 4;
        const near = clamp(local.d(...plus(at, n, .32)) / .32), wide = clamp(local.d(...plus(at, n, 1.3)) / 1.25), edge = 1 - clamp(-local.d(...plus(at, n, -.45)) / .45), h = colour(part, at, n, sky, near, wide, edge);
        for (let i = 0; i < 3; i++) look[o + i] = h[i] * 255; look[o + 3] = bend[o + 3] = 255; bend[o] = dot(n, T) * 127.5 + 127.5; bend[o + 1] = dot(n, B) * 127.5 + 127.5; bend[o + 2] = dot(n, N) * 127.5 + 127.5; set[y * W + x] = 1;
      }
    }
    for (let r = 0; r < PAD + 2; r++) { const was = set.slice(); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = y * W + x; if (was[i]) continue; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const X = x + a, Y = y + b, j = Y * W + X; if (X < 0 || Y < 0 || X >= W || Y >= H || !was[j]) continue; for (let q = 0; q < 4; q++) { look[i * 4 + q] = look[j * 4 + q]; bend[i * 4 + q] = bend[j * 4 + q]; } set[i] = 1; break; } } }
    return { at: c.at, W, H, look, bend };
  });
}
