// Snogomir, the Mad King, in stone: his full-body portrait (docs/images/mad-king-full.jpg) in the round. In inches, standing on z = 0.
// He faces +x. His left hand is towards +y, and his right hand leans on his sword like a cane, towards -y.
const BOW = 7 * Math.PI / 180, NECK = [X - 1, 0, 92];
const SWORD = {}, PAINT = { at: null, on: 0 }, STAR = { at: null };   // how much of a spot on his coat is one of its gold stars
function king() {
  const body = new Clay(), head = new Clay(), hands = new Clay(), gold = new Clay(), blade = new Clay(), both = f => { f(1); f(-1); };
  const V = (...v) => v, deg = Math.PI / 180;

  // --- The cloak: a heavy sheet that hangs from his shoulders, open at the front ------------------------
  const cloak = new Column([[2, 15, 24, 32, 25, -3, .5], [14, 15, 23.5, 31.5, 25, -3, .5], [34, 14.5, 20, 30.5, 24.5, -3, .5], [52, 14, 16.5, 29.5, 23.5, -2.5, .5], [66, 13.5, 14, 28.5, 22, -2, .5], [76, 13, 12.5, 25, 20.5, -1, .5], [84, 11, 10.5, 18.5, 17, -.5, .3], [92, 7, 7.5, 8.5, 8.5, 0, 0]]);
  const wristR = V(13.2, -28.3, 74), wristL = V(8.2, 17, 61.6), elbowR = V(3.2, -22.6, 68.6), elbowL = V(-2.5, 24, 68);
  const soft = (list, z) => (along(list, z - 5) + 2 * along(list, z - 2.5) + 3 * along(list, z) + 2 * along(list, z + 2.5) + along(list, z + 5)) / 9;
  const openL = z => soft([[2, 57], [25, 60], [42, 67], [54, 78], [60, 84], [66, 82], [70, 66], [74, 46], [79, 29], [90, 24]], z) * deg, openR = z => soft([[2, 88], [35, 92], [55, 102], [62, 108], [80, 108], [86, 92], [90, 84]], z) * deg;
  // Cloth that lies over an arm, and hangs straight down below it
  const sleeves = [[V(-.5, 15, 82), elbowL, 6, 5.1], [elbowL, plus(elbowL, less(wristL, elbowL), .45), 5.1, 4.6], [V(-1.5, -14, 82), V(-2.5, -18.5, 72), 6, 4]].map(([a, b, r, q]) => stick(a, b, r, q));
  const over = (x, y, z) => { let v = 9; for (const s of sleeves) v = Math.min(v, z > 68 ? s.f(x, y, z) : s.f(x, y, 68) + (68 - z) * .16); return v - 1.5 + 7 * ramp(70, 76.5, z); };
  const hem = a => 4 + 8 * ramp(-.4, .75, Math.cos(a)) + .7 * Math.sin(a * 5 + 1);
  const fold = (a, z) => { const k = ramp(86, 36, z) * (.55 + .45 * ramp(50, 12, z)), s = Math.sin(a * 5.5 + .5 * Math.sin(z * .05 + a) + .9), u = Math.sin(a * 13 + .6 * Math.sin(z * .07) + 1.3); return k * (4 * Math.sqrt(s * s + .03) - 3 + .6 * u); };
  const onCloak = (x, y, z) => {
    const [d, a, far] = cloak.side(x, y, z), edge = a > 0 ? (a - openL(z)) * far / Math.hypot(1, (openL(z + .5) - openL(z - .5)) * far) : (-a - openR(z)) * far / Math.hypot(1, (openR(z + .5) - openR(z - .5)) * far), up = z - hem(a);
    return [z > 30 && z < 92 ? melt(d - fold(a, z), over(x, y, z), 5) : d - fold(a, z), edge, up, a];
  };
  body.put({ c: cloak.c, r: cloak.r + 2, f(x, y, z) {
    const [d, edge, up] = onCloak(x, y, z), trim = Math.min(edge, up), t = trim < 5.6 ? 1 : 0, thick = .75 + .75 * ramp(6.1, 5.3, trim) * (.55 + .45 * ramp(-.2, 1.2, trim));
    return Math.max(melt(-edge, -up, 0) * .8, -edge * .8, -up * .8, (Math.abs(d) - thick) * .72, z - 92) ;
  } }, .1);

  // --- Everything he wears under it ------------------------------------------------------------------
  const coat = new Column([[30.5, 15.5, 13.5, 18.5, 17.5, .6, .6], [33, 15.6, 13.5, 18.4, 17.4, .6, .6], [44, 14.2, 12.5, 16.5, 15.8, .6, .2], [54, 12.6, 11.4, 14.2, 13.9, .6, 0], [59.5, 12, 11, 13.3, 13.2, .6, 0], [64, 12.8, 11, 13.9, 13.7, .6, 0], [70, 12.9, 10.8, 14.4, 14.2, .5, 0], [78, 11.8, 10, 15.4, 15.2, 0, 0], [84, 9.5, 8.5, 14.5, 14.2, -.3, 0], [90, 6.5, 6.5, 7.5, 7.5, 0, 0]]);
  const pleat = (a, z) => {
    const low = ramp(58, 34, z), high = .28 * ramp(60.5, 63, z) * ramp(74, 64, z), s = Math.sin(a * 12 + .7 * Math.sin(z * .09)), front = ramp(.16, .42, Math.abs(a + .1));
    return front * ((low * 1.25 + .12) * (s * (1 - .2 * s)) + low * .55 * Math.sin(a * 19 + 2)) + high * Math.sin(a * 22) * front;
  };
  const skin = (x, y, z) => { const [d, a] = coat.side(x, y, z); return d - pleat(a, z); };
  body.put({ c: coat.c, r: coat.r, f(x, y, z) {
    const [d, a, far] = coat.side(x, y, z), slit = y + 2.6, strap = Math.abs(y + 2.6);
    let add = pleat(a, z);
    if (x > 0) {  // the worked border down the front, with a raised edge on each side
      const w = z > 60 ? 3.3 : 3.5, at = z > 60 ? Math.abs(y + 1.2) : Math.abs(strap - 2.7) + .6, in_ = ramp(w + .25, w - .1, at);
      add += in_ * (.42 + .2 * ramp(w - .7, w - .45, at) + .3 * Math.max(0, Math.cos(y * 1.9 + z * 1.9) * Math.cos(y * 1.9 - z * 1.9)) * ramp(w - .7, w - .9, at));
    }
    const up = z - 30.5, rim = ramp(5, 4.6, up);
    add += rim * (.4 + .22 * Math.max(ramp(4.1, 4.5, up), ramp(.7, .3, up)) + .3 * Math.max(0, Math.cos(a * 15 + up * 1.5) * Math.cos(a * 15 - up * 1.5)) * ramp(.6, 1, up) * ramp(4.2, 3.8, up));
    let v = Math.max((d - add) * .7, z - 90, 30.5 - z);
    if (x > 0 && z < 48) v = Math.max(v, (ramp(47, 31, z) * 1.6 - .1 - Math.abs(slit)) * .9);
    return v;
  } }, .3);
  body.cut(egg(V(0, 0, 29), [13, 15, 7]), .4);  // it's hollow underneath

  // Legs and boots, with wide turned-down tops
  for (const [s, hip, knee, ankle, toe] of [[-1, V(0, -7.5, 42), V(1.8, -8.8, 27), V(-.6, -9.6, 5), V(7.2, -17.6, 2)], [1, V(0, 8, 42), V(2.2, 10.6, 27), V(.2, 11.6, 5), V(12.2, 14.4, 2)]]) {
    const way = unit(less(toe, [ankle[0], ankle[1], 2])), F = frame(way);
    body.put(stick(hip, knee, 6, 5.1), .5).put(stick(knee, ankle, 4.9, 3.7), 1);
    body.put(stick(plus(ankle, way, -1.4), plus(ankle, [0, 0, 1], -2), 3.3, 3), 1.2);
    const mid = plus([ankle[0], ankle[1], 2.6], way, 5);
    body.put(egg(mid, [8.2, 3, 3], F), 1.6).put(egg(plus([ankle[0], ankle[1], 2], way, 9.6), [4.6, 3.1, 2.3], F), 1.2).put(egg(plus([ankle[0], ankle[1], 2], way, -1.6), [3.6, 2.9, 3], F), 1);
    body.put(brick(plus([ankle[0], ankle[1], .55], way, 4.4), [8.8, 2.85, .5], .45, F), .15);  // the sole
    body.put(brick(plus([ankle[0], ankle[1], .9], way, -2), [2.7, 2.9, .95], .4, F), .15);
    const leg = unit(less(knee, ankle)), cuff = plus(ankle, leg, 15.5);  // the turned-down top
    body.put({ c: cuff, r: 9, f(x, y, z) { const p = less([x, y, z], cuff), h = dot(p, leg), r = size(plus(p, leg, -h)), a = Math.atan2(p[1], p[0]); return Math.max((Math.abs(r - 5.7 - .17 * (h + 3.5) - .25 * Math.sin(a * 5 + s)) - .55) * .9, Math.abs(h) - 3.7 - .5 * Math.sin(a * 3 + s)); } }, .25);
    body.press((x, y, z) => { const a = Math.atan2(y - ankle[1], x - ankle[0]); return .24 * ramp(3.5, 5.5, z) * ramp(14, 9, z) * Math.sin(z * 1.5 + 1.2 * Math.sin(a + s) + .5 * Math.sin(2 * a)); }, V(ankle[0], ankle[1], 11), 9.5);
  }

  // His right arm reaches out to the sword. His left hand is on his hip, and its elbow pushes the cloak out
  body.put(stick(V(-.5, -14, 82), elbowR, 6, 5.1), 1.2).put(stick(elbowR, wristR, 5.1, 3.7), .9);
  body.put(stick(V(-.5, 15, 82), elbowL, 6, 5), 1.2).put(stick(elbowL, plus(elbowL, less(wristL, elbowL), .77), 5, 3.7), .9);   // it ends inside the cuff, so his bare wrist shows
  for (const [e, w, t] of [[elbowR, wristR, 0], [elbowL, wristL, 2]]) body.press((x, y, z) => { const p = less([x, y, z], e), m = size(p); return .4 * ramp(9, 3, m) * Math.sin(m * 1.5 + t + 1.5 * Math.sin(Math.atan2(p[2], p[1]))); }, e, 9);

  // The fur over his shoulders, open at the front
  const fur = new Column([[76, 14.6, 12.6, 22.4, 22, -.4, .2], [79, 15, 13.2, 23.6, 23.2, -.4, .2], [82.5, 14.2, 12.8, 22.6, 22.2, -.4, .2], [86, 12, 11, 18.4, 18, -.4, .2], [89, 9.8, 9.2, 12.8, 12.6, 0, 0], [91.5, 8.4, 8.2, 9.2, 9.2, 0, 0], [93, 7.4, 7.4, 7.8, 7.8, 0, 0]]);
  const furEnd = a => 77.2 + 1.6 * ramp(.6, 1, Math.cos(a)) + .8 * Math.sin(a * 13 + .8 * Math.sin(a * 5)) + .55 * Math.sin(a * 29 + 1);
  body.put({ c: fur.c, r: fur.r, f(x, y, z) {
    const [d, a] = fur.side(x, y, z), gap = x > 0 ? 1.4 + Math.max(0, 91.5 - z) * .33 + 3.4 * ramp(85.5, 89.5, z) - Math.abs(y + 1) : -5;
    return Math.max((d - .25 * noise(a * 9, z * .22, 3)) * .8, (furEnd(a) - z) * .8, z - 93 + 4.2 * ramp(.1, .85, Math.cos(a)), gap * .9);
  } }, .35);
  // Tufts in all the fur, running downhill
  body.fine = true;
  body.press((x, y, z) => {
    const [d, edge, up, a] = onCloak(x, y, z), on = Math.abs(d) < 2.4 && Math.min(edge, up) < 5.7 && edge > -1, [q, b] = fur.side(x, y, z), cape = z > 76 && Math.abs(q) < 1.6;
    if (!on && !cape) return 0;
    const t = cape ? b * 17 : a * 21, n = noise(t * 1.15 + .6 * Math.sin(z * .5), z * .42, cape ? 7 : 11);
    return .36 * n + .09 * noise(t * 2.2, z * .8, 5);
  }, V(0, 0, 48), 70);
  // Ermine tails: small raised drops, pointing down
  const tail = (p, n, down, k = 1) => { const q = plus(p, n, .18), w = unit(less(down, n.map(v => v * dot(down, n)))); body.put(stick(q, plus(q, w, 1.9 * k), .62 * k, .2 * k), .15); };
  const DOWN = V(0, 0, -1), drop = (from, way) => { const p = body.land(from, way); tail(p, unit(body.slope(p, .4)), DOWN); };
  const middle = V(0, 0, 0);
  for (const [z, n, off] of [[80, 17, .1], [84, 13, .3], [88, 9, 0]]) for (let k = 0; k < n; k++) { const a = (k + off) / n * 2 * Math.PI; if (Math.abs(Math.atan2(Math.sin(a), Math.cos(a))) < .25) continue; drop(V(Math.cos(a) * 40, Math.sin(a) * 40, z + (k % 2) * 1.2 + 6), V(-Math.cos(a), -Math.sin(a), -.15)); }
  for (const s of [1, -1]) for (let k = 0; k < 9; k++) { const z = 16 + k * 6.4, a = s > 0 ? openL(z) + .1 : -openR(z) - .1, p = body.land(V(Math.cos(a) * 46, Math.sin(a) * 46, z), V(-Math.cos(a), -Math.sin(a), 0)), q = onCloak(...p); if (Math.min(q[1], q[2]) < 6) tail(p, V(Math.cos(a), Math.sin(a), 0), DOWN); }
  for (let k = 0; k < 22; k++) { const a = openL(10) + .2 + k / 21 * (2 * Math.PI - openL(10) - openR(10) - .4), z = hem(a) + 3.6 + (k % 2) * .9, [x, y] = cloak.rim(a, z), r = 1.5 + fold(a, z); tail(V(x + Math.cos(a) * r, y + Math.sin(a) * r, z), V(Math.cos(a), Math.sin(a), 0), DOWN); }

  body.fine = false;

  // Three thin ropes around his neck, each one twisted
  [[91.9, 6.3, .5], [90.9, 6.9, .62], [89.7, 7.3, .7]].forEach(([z0, low, lift], k) => {
    const N = 132 + k * 6, at = i => { const a = i / N * 2 * Math.PI, z = z0 - low * Math.max(0, Math.cos(a)) ** 1.5, [x, y] = fur.rim(a, z), c = Math.cos(a), s = Math.sin(a); return V(x + c * lift, y + s * lift, z); };
    for (let i = 0; i < N; i++) { const p = at(i), q = at(i + 1), way = unit(less(q, p)), n = unit(V(Math.cos(i / N * 2 * Math.PI), Math.sin(i / N * 2 * Math.PI), .35)), u = unit(cross(way, n)), F = [unit(plus(way, u, .8)), n, unit(cross(unit(plus(way, u, .8)), n))]; body.put(egg(plus(p, less(q, p), .5), [.66, .44, .36], F), .04); }
  });

  // --- His head: bowed a little, so that he looks down at whoever is looking up at him ----------------------
  { const h = kingsHead(); head.ops.push(...turned(h.head, NECK, BOW).ops); gold.ops.push(...turned(h.gold, NECK, BOW).ops); GEMS.length = 0; GEMS.push(...h.gems.map(([p, r, c]) => [turn(p, NECK, BOW), r, c])); }

  // --- His belt, and the end of it hanging down ------------------------------------------------------
  gold.put({ c: V(0, 0, 59.5), r: 17, f(x, y, z) { const [d, a] = coat.side(x, y, 59.5), h = Math.abs(z - 59.5 - .4 * Math.sin(a + 2)); return Math.max((Math.abs(d - .55) - .62 - .2 * ramp(1.75, 1.95, h)) * .9, h - 2.4); } }, .1);
  for (let k = 0; k < 26; k++) { const a = (k + .5) / 26 * 2 * Math.PI, [x, y] = coat.rim(a, 59.5), n = V(Math.cos(a), Math.sin(a) * .95, 0), p = V(x + n[0] * 1.15, y + n[1] * 1.15, 59.5 + .4 * Math.sin(a + 2)); if (Math.abs(y + 3) < 3.4 && x > 0) continue; gold.put(egg(p, k % 2 ? [.55, .95, .95] : [.45, .55, .55], frame(n)), .1); if (k % 2) gold.put(egg(plus(p, n, .3), [.4, .62, .62], frame(n)), .03), GEMS.push([plus(p, n, .55), .62, k % 4 === 1 ? RUBY : SAPPHIRE]); }
  {
    const at = (y, z, o) => { const [d, a] = coat.side(8, y, 59.5), x = solve(y); return V(x + o, y, z); }, solve = y => { const [f, , l, r, cx, cy] = coat.row(59.5), q = (y - cy) / (y > cy ? l : r); return cx + f * Math.sqrt(Math.max(0, 1 - q * q)); };
    const c = at(-3.6, 59.3, 1.3), F = frame(V(1, -.25, 0)), q = (w, h) => plus(plus(c, F[1], w), [0, 0, 1], h);   // the buckle
    gold.chain([q(-2.1, -2.8), q(2.1, -2.8), q(2.1, 2.8), q(-2.1, 2.8), q(-2.1, -2.8)], [.55], .2).put(stick(q(2.1, 0), plus(q(-2.3, 0), F[0], .5), .4, .35), .2);
    const strap = new Column([[41.5, 1, 1, 1, 1, 0, 0], [58, 1, 1, 1, 1, 0, 0]]), sy = -1.4;
    gold.put({ c: V(15, sy, 49.5), r: 10, f(x, y, z) { const w = Math.abs(y - sy), [f] = coat.row(z), X0 = .6 + f + .85; return Math.max(Math.abs(x - X0) - .5 - .18 * ramp(1.55, 1.75, w), w - 2.15, z - 58.5, 42.5 + w * w * .55 - z) * .9; } }, .15);
    for (let k = 0; k < 4; k++) { const z = 46 + k * 3.1, [f] = coat.row(z); gold.put(egg(V(f + 1.9, sy, z), [.5, .75, .75]), .1).put(egg(V(f + 2.2, sy, z), [.4, .5, .5]), .03); GEMS.push([V(f + 2.45, sy, z), .5, k % 2 ? RUBY : SAPPHIRE]); }
  }
  // Wide cuffs
  for (const [e, w] of [[elbowR, wristR], [elbowL, wristL]]) {
    const n = unit(less(w, e)), m = plus(w, n, -1.9), u = unit(cross(n, V(0, 0, 1))), v = cross(n, u);
    gold.put({ c: m, r: 7, f(x, y, z) { const p = less([x, y, z], m), h = dot(p, n), r = size(plus(p, n, -h)), a = Math.atan2(dot(p, v), dot(p, u)); return Math.max(Math.abs(r - 4.5 + .12 * h) - .5 - .2 * ramp(2, 2.3, Math.abs(h)) - .16 * Math.max(0, Math.cos(a * 7 + h * 1.6) * Math.cos(a * 7 - h * 1.6)) * ramp(2, 1.6, Math.abs(h)), Math.abs(h) - 2.7) * .9; } }, .1);
    body.put({ c: plus(w, n, .9), r: 6, f(x, y, z) { const p = less([x, y, z], w), h = dot(p, n), r = size(plus(p, n, -h)), a = Math.atan2(dot(p, v), dot(p, u)); return Math.max(Math.abs(r - 3.5 - .25 * h - .35 * Math.sin(a * 11)) - .35, Math.abs(h - .6) - 1.3) * .8; } }, .2);  // a ruffle
  }

  // --- The sword, taller than most of the people who had to look at it ------------------------------------------
  const tip = V(18.2, -26.4, .15), pommel = V(16.6, -30.6, 74.4), S = frame(unit(less(pommel, tip)), V(1, .12, 0)), long = size(less(pommel, tip));   // S[0] up the sword, S[1] across it, S[2] towards him
  const on = (t, w = 0, o = 0) => plus(plus(plus(tip, S[0], t), S[1], w), S[2], o), sword = (p, f) => { const q = less(p, tip); return f(dot(q, S[0]), dot(q, S[1]), dot(q, S[2])); };
  const guard = 57.4;
  blade.put({ c: on(29), r: 31, f: (x, y, z) => sword([x, y, z], (t, w, o) => {
    const wide = Math.min(2.35 + .9 * ramp(4, 56, t), .05 + t * .36), fuller = .28 * ramp(.95, .35, Math.abs(w)) * ramp(20, 26, t);
    return Math.max((Math.abs(w) / wide + Math.abs(o) / .95 - 1) * .88, Math.abs(o) - .8 + fuller, t - 58, -t) * .9;
  }) }, 0);
  gold.put({ c: on(guard), r: 11.5, f: (x, y, z) => sword([x, y, z], (t, w, o) => {
    const far = Math.abs(w) / 9.9, h = .74 + .5 * far ** 3, a = Math.abs(t - guard - .9 + .03 * w * w) - h + .3, b = Math.abs(o) - .95 + .15 * far + .3, c = Math.abs(w) - 10.4 + .75 * Math.abs(t - guard - .9 + .03 * w * w) + .3;
    return (Math.hypot(Math.max(a, 0), Math.max(b, 0), Math.max(c, 0)) + Math.min(Math.max(a, b, c), 0) - .3 - .1 * ramp(.55, .35, Math.abs(Math.abs(far - .5) - .28) * 9)) * .85;
  }) }, .25);
  gold.put(brick(on(guard + .6), [1.6, 2.2, 1.4], .5, S), .4).put(egg(on(guard + .7, 0, -1.45), [1, 1, .5], S), .1).put(egg(on(guard + .7, 0, 1.45), [1, 1, .5], S), .1);
  gold.put({ c: on(51), r: 8, f: (x, y, z) => sword([x, y, z], (t, w, o) => { const q = (guard - t) / 11.5, W = along([[0, 2.5], [.1, 2], [.25, 1.5], [.36, 1.55], [.5, 1.85], [.6, 1.75], [.75, 1.1], [.9, .45], [1, .02]], clamp(q)); return Math.max((Math.abs(w) - W) * .8, Math.abs(o) - .98 - .1 * ramp(W - .25, W - .5, Math.abs(w)) * (.5 + .5 * Math.cos(w * 3.2) * Math.cos(t * 1.7)), t - guard, -q * 11.5, q * 11.5 - 11.5); }) }, .1);  // the gilded part of the blade
  body.put({ c: on(65), r: 9, f: (x, y, z) => sword([x, y, z], (t, w, o) => { const a = Math.atan2(o, w); return Math.max((Math.hypot(w, o * 1.1) - 1.3 - .1 * Math.sin(a + t * 3.1)) * .8, guard - t, t - 73); }) }, 0);  // the grip, bound with cord
  gold.put(hoop(on(guard + 3), S[0], 1.35, .4), .1).put(hoop(on(70), S[0], 1.35, .4), .1).put(egg(on(long - .6), [1.7, 2.3, 1.9], S), .2);

  // --- His hands -----------------------------------------------------------------------------------
  {   // the right one: the palm on top of the pommel, and the fingers hanging down over its front
    const c = on(long + 1.5), F = frame(unit(V(.86, -.28, -.16))), at = (f, w, u) => plus(plus(plus(c, F[0], f), F[1], w), F[2], u);
    hands.put(stick(plus(wristR, F[0], -1.5), at(-2.2, .1, -.2), 2.9, 2.5), .8).put(egg(at(.1, 0, 0), [3.5, 3.5, 1.75], F), 1.2);
    for (let k = 0; k < 4; k++) { const w = (k - 1.5) * -1.66, r = [1.02, 1.08, 1.05, .92][k], far = [3.5, 3.9, 3.7, 3][k]; hands.chain([at(.8, w * .86, .5), at(far - .2, w, .5), at(far + 1, w * 1.03, -1.5), at(far + .5, w * 1.02, -3.7), at(far - .6, w, -4.9)], [1.1, r + .12, r, r * .93, r * .84], .28).put(ball(at(far - .1, w, .75), r + .1), .5); }
    hands.chain([at(-1.6, 2.3, -.3), at(.4, 3.5, -1.3), at(2, 3.3, -2.9), at(2.7, 2.6, -4.2)], [1.5, 1.25, 1.05, .85], .45);
    gold.put(hoop(at(4.55, .86, -1.3), unit(V(0, 0, 1)), 1.2, .32), .1).put(egg(at(5.85, .86, -1.2), [.5, .7, .6], F), .1);
  }
  {   // the left one: on his belt, with its fingers spread over the front
    const spot = (y, z, o = 1.7) => { const p = V(40, y, z), w = V(-1, 0, 0); let t = 0; for (let k = 0; k < 160; k++) { const q = plus(p, w, t), d = Math.min(body.d(...q), gold.d(...q)); if (d < .02) break; t += Math.max(d * .6, .02); } return plus(plus(p, w, t), [.92, .38, 0], o); };
    const palm = spot(13.4, 59.8, 1.9), knuckle = [[10.9, 62.1], [10.5, 60.3], [10.7, 58.4], [11.4, 56.7]], end = [[4.5, 60.9], [4.1, 58.3], [4.9, 55.7], [6.9, 53.9]];
    hands.put(stick(wristL, plus(palm, [-1.2, 1.3, .6], 1), 2.7, 2.3), .8).put(egg(palm, [1.7, 3.1, 3.5], frame(unit(V(.85, .5, 0)))), 1.1);
    knuckle.forEach(([y, z], k) => { const [y2, z2] = end[k], r = [1, 1.06, 1, .86][k], m = (t, o) => spot(mix(y, y2, t), mix(z, z2, t) + .5 * Math.sin(t * 3.1), o), tendon = [plus(palm, [.9, .9, (z - 59.8) * .25]), plus(m(0, 1.8), [0, 0, 0])]; hands.put(stick(...tendon, .7, .8), .7).chain([plus(palm, [0, -.6, (z - 59.8) * .5]), m(0, 1.6), m(.45, 2), m(.75, 1.4), m(1, .7)], [1.1, r + .14, r + .05, r * .96, r * .8], .22).put(ball(m(.45, 2.05), r + .12), .35).put(ball(m(0, 1.6), r + .22), .5); });
    hands.chain([plus(palm, [-.6, .2, 2]), spot(11.6, 64.2, 1.2), spot(8.4, 64.6, .8)], [1.35, 1.1, .85], .4);
    gold.put(hoop(spot(mix(10.5, 3.8, .3), mix(60.3, 57, .3), 1.1), unit(V(.25, -.9, -.45)), 1.18, .3), .1);
  }

  // --- His chain of office, with a small bell on it ------------------------------------------------------
  {
    const over = y => { const s = (y + 2.2) / (y > -2.2 ? 15.5 : 13.3); return 80 + 8.6 * Math.abs(s) ** 1.35; }, L = []; let y = -15.2;
    while (y < 13) { L.push(y); const s = Math.abs(over(y + .2) - over(y - .2)) / .4; y += 1.55 / Math.hypot(1, s); }
    L.forEach((w, k) => { const p = body.land(V(40, w, over(w) + 3), V(-1, 0, -.085)), n = unit(body.slope(p, .5)), q = plus(p, n, .5); if (k % 4 === 2) { const F = frame(n); gold.put(egg(q, [.45, 1.35, 1.35], F), .1).put(hoop(plus(q, n, .25), n, 1.2, .2), .08).put(egg(plus(q, n, .4), [.42, .66, .66], F), .04); for (let j = 0; j < 8; j++) gold.put(ball(plus(plus(plus(q, n, .42), F[1], .9 * Math.cos(j * .785)), F[2], .9 * Math.sin(j * .785)), .13), .03); GEMS.push([plus(q, n, .6), .68, k % 8 === 2 ? RUBY : SAPPHIRE]); } else gold.put(ball(q, k % 2 ? .5 : .68), .1); });
    const p = body.land(V(40, -2.2, 76), V(-1, 0, 0)), c = V(p[0] + 2.1, -2.2, 0), bell = new Column([[73.2, 3.2, 3.2, 3.2, 3.2, c[0], c[1]], [74, 2.9, 2.9, 2.9, 2.9, c[0], c[1]], [75.6, 2.1, 2.1, 2.1, 2.1, c[0], c[1]], [77.4, 1.75, 1.75, 1.75, 1.75, c[0], c[1]], [78.5, 1.3, 1.3, 1.3, 1.3, c[0], c[1]], [79, .5, .5, .5, .5, c[0], c[1]]]);
    gold.put({ c: V(c[0], c[1], 76), r: 5, f: (x, y, z) => { const [d] = bell.side(x, y, z); return Math.max(d * .85, 73.2 - z, z - 79); } }, .15).put(ball(V(c[0], c[1], 73), .8), .1).put(hoop(V(c[0] - .4, c[1], 79.5), V(0, 1, 0), .8, .28), .1).put(hoop(V(c[0], c[1], 75.4), V(0, 0, 1), 2.15, .2), .1);
  }

  // The gold stars on his coat
  STAR.at = (x, y, z) => {
    if (z < 36 || z > 84 || Math.abs(z - 59.5) < 3.2 || x < -6) return 0;
    const [d, a] = coat.side(x, y, z); if (d > 2 || Math.abs(y + 2.2) < (z < 60 ? 6.8 : 4.2) && x > 0) return 0;
    const row = Math.round(z / 5.2), u = a * 14.5 + (row % 2) * 2.7, p = u - Math.round(u / 5.4) * 5.4, q = z - row * 5.2, r = Math.hypot(p, q), t = Math.atan2(q, p);
    return ramp(.22, -.22, r - .45 - 1.1 * Math.abs(Math.cos(t * 2)) ** 6 - .6 * Math.abs(Math.sin(t * 2)) ** 6);
  };
  body.fine = true; body.press((x, y, z) => Math.abs(skin(x, y, z)) < .8 ? .2 * STAR.at(x, y, z) : 0, V(0, 0, 60), 30); body.fine = false;

  // What each part was painted with, two hundred winters ago
  PAINT.at = (x, y, z) => {
    const [d, edge, up] = onCloak(x, y, z), trim = Math.min(edge, up), [q, b] = fur.side(x, y, z);
    if (z > 76 && q > -1.2 && q < 2.4 && z > furEnd(b) - .4) return q > .45 && z > 82.5 && z < 93 && x > 2 ? 'rope' : 'fur';
    if (Math.abs(d) < 2.2 && trim > -.5) return trim < 5.9 ? 'fur' : 'red';
    if (z < 29 || z < 42 && coat.side(x, y, z)[0] < -2.5) return z < 24.5 ? 'boot' : 'hose';
    const [e, a] = coat.side(x, y, z); if (e > 1.6 && z < 60 && x > 13) return 'boot';                                    // the cord on his sword
    return x > 0 && e < 1.6 && (Math.abs(Math.abs(y + (z > 60 ? 1.2 : 2.6)) - (z > 60 ? 0 : 2.7)) < 3.1 || z < 35.4) ? 'trim' : 'green';
  };

  // Two hundred winters
  for (const c of [body, head, hands]) c.fine = true;
  for (const [c, k] of [[body, 1], [head, .45], [hands, .5]]) c.press((x, y, z) => k * (.10 * noise(x * .4, y * .4, z * .4) + .04 * noise(x * 1.2, y * 1.2, z * 1.2)  - .13 * ramp(.35, .75, noise(x * .55 + 9, y * .55, z * .55) * .7 + noise(x * 1.1, y * 1.1 + 5, z * 1.1) * .5)), V(0, 0, 55), 90);
  SWORD.make = () => {
    const P = [], T = [], rows = [.15, 1.2, 2.6, 4.5, 7, 11, 16, 21, 26, 31, 36, 41, 46, 52, 57.5];
    rows.forEach((t, k) => { const W = Math.min(2.35 + .9 * ramp(4, 56, t), .05 + t * .36), i = Math.min(.95, W * .4), o = .95 * (1 - i / W) * ramp(0, 2.6, t) + .05, m = Math.min(o, .8 - .28 * ramp(20, 26, t)); for (const [w, h] of [[W, 0], [i, o], [0, m], [-i, o], [-W, 0], [-i, -o], [0, -m], [i, -o]]) P.push(on(t, w, h)); if (k) for (let j = 0; j < 8; j++) { const a = (k - 1) * 8 + j, b = (k - 1) * 8 + (j + 1) % 8; T.push([a, a + 8, b], [b, a + 8, b + 8]); } });
    const [a, b, c] = T[40].map(i => P[i]); if (dot(cross(less(b, a), less(c, a)), blade.slope(a, .1)) < 0) T.forEach(t => t.reverse()); return { P, T };
  };
  return { body, head, hands, gold, blade };
}

