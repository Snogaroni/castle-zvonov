// Parallel worker for sculpting, unwrapping, and baking Castle Zvonov's props.
importScripts('/statue/clay.js', '/statue/bake.js', 'props.js', 'skin.js', 'rooms.js', 'rooms2.js', 'doors.js', 'yard2.js');

const CACHE = new Map();
function getLumps(prop) {
  if (!CACHE.has(prop)) CACHE.set(prop, ALL_PROPS[prop]());
  return CACHE.get(prop);
}

function bakeClayPieces(clay, m, list) {
  return list.map(c => {
    const { W, H, k } = c, [A, U] = AXES[c.way], V = cross(U, A);
    const look = new Uint8ClampedArray(W * H * 4), bend = new Uint8ClampedArray(W * H * 4), set = new Uint8Array(W * H);
    for (const f of c.tris) {
      const t = m.T[f];
      const q = t.map(v => [(dot(m.P[v], U) - c.x) * k + PAD, (dot(m.P[v], V) - c.y) * k + PAD]);
      const [a, b, d] = q, D = (b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0]);
      if (Math.abs(D) < 1e-9) continue;
      const y0 = Math.max(0, Math.floor(Math.min(a[1], b[1], d[1]) - .5));
      const y1 = Math.min(H - 1, Math.ceil(Math.max(a[1], b[1], d[1])));
      const x0 = Math.max(0, Math.floor(Math.min(a[0], b[0], d[0]) - .5));
      const x1 = Math.min(W - 1, Math.ceil(Math.max(a[0], b[0], d[0])));
      for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
        const p = x + .5 - a[0], r = y + .5 - a[1];
        const s = (p * (d[1] - a[1]) - r * (d[0] - a[0])) / D;
        const u = (r * (b[0] - a[0]) - p * (b[1] - a[1])) / D;
        const w = 1 - s - u;
        if (s < -1e-4 || u < -1e-4 || w < -1e-4 || set[y * W + x]) continue;
        const get = L => plus(plus(plus([0, 0, 0], L[t[0]], w), L[t[1]], s), L[t[2]], u);
        let at = get(m.P);
        const N = unit(get(m.N));
        const sky = m.A[t[0]] * w + m.A[t[1]] * s + m.A[t[2]] * u;
        const local = clay.here(at, 2, 2.6), home = at;
        for (let i = 0; i < 4; i++) {
          const e = local.d(...at);
          if (Math.abs(e) < .01) break;
          const g = local.tilt(at, .05), gg = dot(g, g);
          if (gg < .05) break;
          at = plus(at, g, -e / gg);
          if (size(less(at, home)) > 1.5) break;
        }
        if (size(less(at, home)) > 1.5 || Math.abs(local.d(...at)) > .06) {
          let was = local.d(...plus(home, N, 1.5)); at = home;
          for (let st = 1.4; st >= -1.5; st -= .1) {
            const e = local.d(...plus(home, N, st));
            if (was > 0 && e <= 0) { at = plus(home, N, st + .1 * -e / Math.max(1e-6, was - e)); break; }
            was = e;
          }
        }
        let n = unit(local.tilt(at, .05));
        if (dot(n, N) < .1) n = N;
        const T = unit(plus(U, N, -dot(U, N))), B0 = cross(N, T), B = dot(B0, V) < 0 ? B0.map(v => -v) : B0;
        const near = clamp(local.d(...plus(at, n, .32)) / .32);
        const wide = clamp(local.d(...plus(at, n, 1.3)) / 1.25);
        const edge = 1 - clamp(-local.d(...plus(at, n, -.45)) / .45);
        const tag = madeOf(local, at, clay.tag);
        const { c: h, bump } = propColour(tag, at, n, sky, near, wide, edge);
        const tn = unit([dot(n, T) + bump[0], dot(n, B) + bump[1], Math.max(.2, dot(n, N))]);
        const o = (y * W + x) * 4;
        look[o] = h[0] * 255; look[o + 1] = h[1] * 255; look[o + 2] = h[2] * 255; look[o + 3] = 255;
        bend[o] = tn[0] * 127.5 + 127.5; bend[o + 1] = tn[1] * 127.5 + 127.5; bend[o + 2] = tn[2] * 127.5 + 127.5; bend[o + 3] = 255;
        set[y * W + x] = 1;
      }
    }
    for (let r = 0; r < PAD + 2; r++) {
      const was = set.slice();
      for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
        const i = y * W + x; if (was[i]) continue;
        for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
          const X = x + a, Y = y + b, j = Y * W + X;
          if (X < 0 || Y < 0 || X >= W || Y >= H || !was[j]) continue;
          for (let q = 0; q < 4; q++) { look[i * 4 + q] = look[j * 4 + q]; bend[i * 4 + q] = bend[j * 4 + q]; }
          set[i] = 1; break;
        }
      }
    }
    return { at: c.at, W, H, look, bend };
  });
}

function bakeGridSkin(sk, c) {
  const { W, H } = c;
  const look = new Uint8ClampedArray(W * H * 4), bend = new Uint8ClampedArray(W * H * 4);
  const innerW = Math.max(1, W - 2 * PAD), innerH = Math.max(1, H - 2 * PAD), e = 1e-3;
  for (let y = 0; y < H; y++) {
    const v = clamp((y - PAD + .5) / innerH, 0, 1);
    for (let x = 0; x < W; x++) {
      const u = clamp((x - PAD + .5) / innerW, 0, 1);
      const at = sk.f(u, v);
      const du = less(sk.f(Math.min(1, u + e), v), sk.f(Math.max(0, u - e), v));
      const dv = less(sk.f(u, Math.min(1, v + e)), sk.f(u, Math.max(0, v - e)));
      const N = unit(cross(dv, du));
      const { c: h, bump } = propColour(sk.tag, at, N, 1, 1, 1, 0, [u, v]);
      const tn = unit([bump[0], bump[1], Math.sqrt(Math.max(.2, 1 - bump[0] * bump[0] - bump[1] * bump[1]))]);
      const o = (y * W + x) * 4;
      look[o] = h[0] * 255; look[o + 1] = h[1] * 255; look[o + 2] = h[2] * 255; look[o + 3] = 255;
      bend[o] = tn[0] * 127.5 + 127.5; bend[o + 1] = tn[1] * 127.5 + 127.5; bend[o + 2] = tn[2] * 127.5 + 127.5; bend[o + 3] = 255;
    }
  }
  return [{ at: c.at, W, H, look, bend }];
}

onmessage = ({ data }) => {
  const { action, prop, lump } = data;
  try {
    const t0 = performance.now();
    const lumps = getLumps(prop), spec = lumps[lump];
    if (action === 'sculpt') {
      if (spec.skin) {
        const sk = spec.skin;
        if (sk.swatch) {
          return postMessage({
            prop, lump, kind: 'swatch', swatch: sk.swatch, P: sk.P, T: sk.T, N: sk.N, uv: sk.uv,
            place: spec.place || null, metal: spec.metal || null,
            log: `${prop}.${lump} (swatch ${sk.swatch}): ${sk.T.length} tris`
          });
        }
        const [wIn, hIn] = sk.sizeIn;
        return postMessage({
          prop, lump, kind: 'grid', P: sk.P, T: sk.T, N: sk.N, uv: sk.uv, both: !!sk.both,
          pieces: [{ grid: true, w: wIn, h: hIn, k0: spec.dense || 1 }],
          place: spec.place || null, metal: spec.metal || null, dense: spec.dense || 1,
          log: `${prop}.${lump} (grid): ${sk.T.length}${sk.both ? 'x2' : ''} tris`
        });
      }
      const own = spec.clay.plain();
      const others = spec.place ? [] : Object.entries(lumps).filter(([k, s]) => k !== lump && s.clay && !s.place).map(([, s]) => s.clay.plain());
      let m = mesh(own, spec.box, spec.step);
      const raw = m.T.length;
      if (others.length) m = bare(m, others, .35);
      const cut = m.T.length;
      if (spec.want && spec.want < m.T.length) m = shrink(m, spec.want);
      finish(m, own, [own, ...others]);
      const pcs = pieces(m);
      return postMessage({
        prop, lump, kind: 'clay', P: m.P, T: m.T, N: m.N, A: m.A, pieces: pcs,
        place: spec.place || null, metal: spec.metal || null, dense: spec.dense || 1,
        log: `${prop}.${lump}: ${raw} > ${cut} > ${m.T.length} tris, ${pcs.length} pcs, ${Math.round(performance.now() - t0)} ms`
      });
    }
    if (action === 'bake') {
      const got = spec.skin ? bakeGridSkin(spec.skin, data.pieces[0]) : bakeClayPieces(spec.clay, data.m, data.pieces);
      return postMessage({ got, ms: Math.round(performance.now() - t0) });
    }
  } catch (e) {
    postMessage({ error: `${prop}.${lump} ${action} FAILED: ${e.stack || e}` });
  }
};
