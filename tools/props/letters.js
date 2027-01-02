// Paints every sign in the castle: worn whitewash, bed sheets, parchment and brass, with words on them from a wide brush.
// The alphabet is our own. Every letter is a few strokes on a grid 4 wide and 6 high, and a stroke bends through its points.
const ABC = {
  A: [[[.2, 0], [1.1, 3], [2, 6.1]], [[1.9, 6], [2.9, 3], [3.9, -.1]], [[.7, 2], [3.3, 2.1]]], B: [[[.5, 6], [.45, 0]], [[.3, 5.9], [2.2, 5.9], [3.2, 4.7], [2.3, 3.4], [.5, 3.1]], [[.5, 3.2], [2.6, 3.1], [3.8, 1.7], [2.7, .2], [.3, .1]]],
  C: [[[3.7, 4.9], [2.5, 6], [.9, 5.1], [.2, 3], [.9, .8], [2.5, 0], [3.9, 1]]], D: [[[.5, 6], [.45, 0]], [[.2, 5.9], [2.2, 5.7], [3.8, 4.1], [3.7, 1.8], [2.2, .2], [.2, .1]]], E: [[[.5, 6], [.45, 0]], [[.3, 5.9], [3.6, 5.8]], [[.5, 3.2], [2.9, 3.1]], [[.3, .1], [3.8, .2]]],
  F: [[[.5, 6], [.45, -.1]], [[.3, 5.9], [3.7, 5.8]], [[.5, 3.1], [2.9, 3]]], G: [[[3.6, 5], [2.4, 6], [.9, 5.1], [.2, 3], [.9, .8], [2.4, 0], [3.6, .7], [3.7, 2.6]], [[2.2, 2.7], [4, 2.7]]], H: [[[.4, 6], [.4, 0]], [[3.6, 6], [3.6, -.1]], [[.4, 3], [3.6, 3.15]]],
  I: [[[2, 6], [2.05, 0]]], J: [[[3, 6], [3, 1.4], [2, 0], [.5, .8]]], K: [[[.5, 6], [.45, 0]], [[3.6, 6], [2.1, 3.9], [.6, 2.7]], [[1.4, 3.2], [2.6, 1.6], [3.9, -.1]]], L: [[[.5, 6], [.45, 0]], [[.3, .1], [3.7, .25]]],
  M: [[[.3, 0], [.5, 6]], [[.4, 6], [2, 2.1]], [[3.6, 6], [2, 2.1]], [[3.5, 6], [3.8, -.1]]], N: [[[.4, 0], [.4, 6]], [[.3, 6], [3.7, 0]], [[3.6, 6.1], [3.6, 0]]], O: [[[2.1, 6], [.6, 5.1], [.15, 3], [.7, .8], [2, 0], [3.4, .9], [3.85, 3], [3.4, 5.1], [1.8, 6]]],
  P: [[[.5, 6], [.45, -.1]], [[.3, 5.9], [2.4, 5.9], [3.6, 4.5], [2.6, 3], [.5, 2.6]]], R: [[[.5, 6], [.45, 0]], [[.3, 5.9], [2.3, 5.9], [3.5, 4.6], [2.5, 3.3], [.5, 2.9]], [[1.7, 3], [2.8, 1.5], [3.9, -.1]]], S: [[[3.5, 5.1], [2.2, 6], [.7, 5.3], [.6, 4], [2, 3.1], [3.5, 2.1], [3.4, .7], [1.9, 0], [.3, .8]]],
  T: [[[2, 5.9], [2.05, -.1]], [[.1, 5.8], [3.9, 5.95]]], U: [[[.4, 6], [.4, 1.7], [1.9, 0], [3.5, 1.6], [3.6, 6]]], V: [[[.2, 6], [2, 0]], [[3.8, 6.1], [1.95, 0]]], W: [[[.1, 6], [1.05, 0]], [[2, 4.6], [1, 0]], [[2, 4.6], [3, 0]], [[3.95, 6.1], [2.95, 0]]],
  X: [[[.3, 6], [3.8, 0]], [[3.7, 6], [.2, 0]]], Y: [[[.2, 6], [2, 3]], [[3.8, 6], [2, 3], [1.9, 0]]], Z: [[[.3, 5.9], [3.6, 5.9]], [[3.6, 5.9], [.3, .1]], [[.3, .1], [3.8, .2]]],
  0: [[[2.1, 6], [.7, 5], [.3, 3], [.8, .8], [2, 0], [3.3, .9], [3.7, 3], [3.2, 5.1], [1.8, 6]]], 1: [[[.9, 4.8], [2.1, 6]], [[2.1, 6], [2.1, 0]]], 2: [[[.5, 4.9], [1.9, 6], [3.4, 4.9], [2.8, 3], [.4, .1]], [[.4, .1], [3.8, .2]]], 3: [[[.5, 5.4], [2, 6], [3.3, 4.8], [1.5, 3.3]], [[1.5, 3.3], [3.6, 2], [2.2, 0], [.4, .7]]],
  4: [[[2.6, 6], [.3, 2], [3.9, 2.05]], [[2.8, 4], [2.75, -.1]]], 5: [[[.8, 6], [.6, 3.5]], [[.7, 5.9], [3.5, 5.9]], [[.6, 3.4], [2.3, 3.7], [3.6, 2.2], [2.4, .2], [.4, .5]]], 6: [[[3.2, 5.9], [1.2, 4.2], [.4, 1.9], [1.9, 0], [3.5, 1.5], [2.3, 3.2], [.6, 2.4]]], 7: [[[.3, 5.9], [3.7, 5.9]], [[3.7, 5.9], [1.5, 0]]],
  8: [[[2, 3.2], [.7, 4.5], [2, 6], [3.3, 4.6], [2, 3.2], [.4, 1.6], [2, 0], [3.6, 1.6], [2, 3.2]]], 9: [[[3.3, 3.9], [1.8, 2.8], [.5, 4.4], [1.9, 6], [3.4, 4.6], [3.1, 2], [1.7, 0]]], '.': [[[1.9, .1], [2.1, .2]]], '!': [[[2, 6], [2, 2]], [[2, .3], [2.1, .1]]], '?': [[[.6, 5], [2, 6], [3.4, 4.8], [2.1, 3], [2, 2]], [[2, .3], [2.1, .1]]],
};
const PAINTS = { RED: [[118, 20, 16], [72, 10, 9]], SOOT: [[38, 33, 30], [20, 18, 17]], LIME: [[206, 200, 180], [160, 152, 132]], LINEN: [[206, 196, 170], [158, 146, 120]], CUT: [[34, 24, 12], [20, 14, 8]] };
const dice = seed => () => { seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };

function bend(points, step) {  // the points along a smooth line through these, about step apart
  const p = [points[0], ...points, points.at(-1)], out = [];
  for (let i = 1; i < p.length - 2; i++) { const [a, b, c, d] = [p[i - 1], p[i], p[i + 1], p[i + 2]], n = Math.max(2, Math.ceil(Math.hypot(c[0] - b[0], c[1] - b[1]) / step)); for (let k = 0; k < n; k++) { const t = k / n, f = j => .5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t * t * t); out.push([f(0), f(1)]); } }
  out.push(points.at(-1)); return out;
}

function stroke(g, line, wide, hue, rnd, load = 1) {  // one pull of a flat brush: many bristles, some of them nearly dry
  const n = Math.max(7, Math.round(wide * 1.5)), nib = -.5, long = line.length, seed = rnd() * 1000, turn = [];
  for (let i = 0; i < long; i++) { const a = line[Math.max(0, i - 2)], b = line[Math.min(long - 1, i + 2)], t = Math.atan2(b[1] - a[1], b[0] - a[0]), thin = .62 + .38 * Math.abs(Math.sin(t - nib)); turn.push([-Math.sin(t), Math.cos(t), thin * (1 - .16 * i / long) * Math.min(1, .72 + i / 7)]); }
  g.lineCap = 'round'; g.lineJoin = 'round';
  for (let j = 0; j <= n; j++) {
    const q = j / n * 2 - 1, edge = Math.abs(q), wet = .55 + .45 * noise(q * 5 + seed, 3.3, 0), from = edge > .8 ? Math.floor(rnd() * 4) : 0, to = long - (edge > .7 ? Math.floor(rnd() * 5) : 0), c = hue[0].map((v, i) => mix(v, hue[1][i], clamp(.5 + .5 * noise(q * 7, seed, 1))) | 0);
    for (let i = from; i < to - 1; i += 2) {
      const dry = clamp((i / long - .35) * 1.3) * (1.15 - load * .5), a = clamp(1.25 * wet + .55 - dry * (.7 + noise(i * .09, q * 6, seed)) - .25 * (edge > .9)); if (a < .1) continue;
      g.strokeStyle = `rgba(${c[0]},${c[1]},${c[2]},${Math.min(.96, a).toFixed(2)})`; g.lineWidth = wide / n * 1.9; g.beginPath();
      for (let k = i; k <= Math.min(i + 2, to - 1); k++) { const s = q * wide / 2 * turn[k][2] + .3 * noise(k * .12, j, seed), x = line[k][0] + turn[k][0] * s, y = line[k][1] + turn[k][1] * s; k === i ? g.moveTo(x, y) : g.lineTo(x, y); } g.stroke();
    }
  }
}

function words(g, [text, across, up, size, stuff, thick, seed], k, high) {  // k: dots to an inch. Across and up are inches from the bottom left corner
  const rnd = dice(seed * 7919 + text.length * 31), hue = PAINTS[stuff] || PAINTS.SOOT, s = size / 6, wide = Math.max(thick * 1.25, size * (stuff === 'CUT' ? .12 : .165)) * k;
  if (!text) { const line = bend([[across, up], [across + size * .3, up + .3], [across + size * .7, up - .25], [across + size, up + .1]].map(([x, y]) => [x * k, (high - y) * k]), 1.2); stroke(g, line, .95 * k, hue, rnd, 1.2); return; }
  let x = across; const tip = (rnd() - .5) * .02;
  [...text].forEach((c, n) => {
    const shape = ABC[c], lean = (rnd() - .5) * .07, lift = (rnd() - .5) * .07 * size, grow = .95 + rnd() * .1, wobble = () => (rnd() - .5) * .16;
    if (shape) for (const one of shape) {
      const dots = one.map(([p, q]) => { p = (p - (c === 'I' || c === '!' || c === '.' ? .6 : 0) + wobble()) * grow; q = (q + wobble()) * grow; return [(x + (p + q * lean) * s) * k, (high - up - lift - q * s - (x - across) * tip) * k]; }), line = bend(dots, 1.2);
      if (stuff === 'CUT') { g.globalCompositeOperation = 'source-over'; stroke(g, line.map(([a, b]) => [a + .09 * k, b + .1 * k]), wide, [[196, 160, 84], [150, 116, 56]], rnd, 2); stroke(g, line, wide, hue, rnd, 2); continue; }
      stroke(g, line, wide * (.9 + rnd() * .2), hue, rnd, .8 + rnd() * .5);
      if (stuff === 'RED' && rnd() < .2) {  // it ran
        const [a, b] = line[Math.floor(line.length * (.3 + rnd() * .7)) - 1] || line[0], long = (.12 + rnd() * rnd() * .55) * size * k, r = wide * (.13 + rnd() * .09); g.fillStyle = `rgb(${hue[0].map(v => v * .92 | 0)})`; g.beginPath(); g.moveTo(a - r * 1.5, b); g.quadraticCurveTo(a - r * .7, b + long * .3, a - r * .7, b + long); g.arc(a, b + long, r, Math.PI, 0, true); g.quadraticCurveTo(a + r * .7, b + long * .3, a + r * 1.5, b); g.fill();
      }
    }
    x += size * ('I.!'.includes(c) ? .7 : .9);
  });
}

// What they're written on. Gives [red, green, blue, how solid], all 0 to 1, for a spot u from the left and v from the top, in inches
const BACKS = {
  whitewash(u, v, w, h, s) {
    const deep = h < 13 ? h : h / Math.round(h / 7.5), row = Math.floor(v / deep + .15 * 0), q = v - row * deep, gap = Math.min(q, deep - q), grain = noise(u * .22 + row * 17 + s, v * 3.1, s), fine = noise(u * .9 + row * 9, v * 9, s + 2), big = noise(u * .09 + s, v * .13, 4), mid = noise(u * .4, v * .55 + s, 7), tiny = noise(u * 3.3, v * 3.3, s);
    const edge = Math.min(u, w - u, v, h - v), rub = .55 * grain + .5 * big + .45 * mid + .3 * tiny + .25 * fine, bare = ramp(.34, .78, rub + 1.15 * ramp(1.7, 0, edge + .5 * mid) + .6 * ramp(.42, .05, gap));
    let c = tone([.60, .555, .46], [.74, .70, .60], .5 + .5 * mid + .2 * fine); c = tone(c, [.43, .36, .26], .55 * ramp(.05, .9, noise(u * .55, v * .05, s + 9) + .35 * big)); c = tone(c, [.36, .28, .18], .5 * ramp(.3, .9, grain + .3 * fine)); c = tone(c, [.17, .13, .09], .85 * ramp(.3, .04, gap));
    for (const e of [1.3, w - 1.3]) for (const f of h < 13 ? [.5] : [.25, .75]) { const a = u - e - .2 * Math.sin(row * 5 + s), b = q - deep * f, r = Math.hypot(a, b); if (r < .3) return [.13 + .1 * (b < 0), .10 + .06 * (b < 0), .08 + .04 * (b < 0), 1]; const run = ramp(.38, 0, Math.abs(a)) * ramp(0, .2, b) * ramp(3.6, .2, b); c = tone(c, [.34, .17, .08], .6 * run + .5 * ramp(.6, .3, r)); }
    return [...c, 1 - bare];
  },
  sheet(u, v, w, h, s) {
    const ragged = .55 + .5 * noise(u * .35, v * .35, s) + .35 * noise(u * 1.6, v * 1.6, s + 3) + .5 * ramp(.35, .8, noise(u * .12, v * .12, s + 8)) * 3, edge = Math.min(u, w - u, v, h - v), on = ramp(ragged - .12, ragged + .1, edge);
    let fold = 0; for (const [x, y, a] of [[0, 0, .75], [w, 0, 2.4], [w * .5, 0, 1.57], [0, h, -.7], [w, h, -2.45]]) { const d = Math.hypot(u - x, v - y), t = Math.atan2(v - y, u - x) - a; fold += Math.sin(t * 15 + 2 * noise(d * .1, t, s)) * ramp(h * 1.1, 3, d) * ramp(1.1, .2, Math.abs(t)); }
    const weave = .5 * Math.sin(u * 21) * Math.sin(v * 21) + .5 * noise(u * 5, v * 5, s), big = noise(u * .1, v * .12, s), mid = noise(u * .45, v * .45, s), stain = ramp(.25, .5, noise(u * .11 + 9, v * .11, s)) * ramp(.75, .5, noise(u * .11 + 9, v * .11, s)) + .5 * ramp(.5, .8, big);
    let c = tone([.60, .55, .44], [.72, .67, .55], .5 + .5 * mid); c = tone(c, [.40, .31, .19], .55 * stain + .3 * ramp(3, 0, edge)); const k = .93 + .09 * fold + .035 * weave; return [...c.map(x => clamp(x * k)), on];
  },
  paper(u, v, w, h, s) {
    const edge = Math.min(u, w - u, v, h - v), ragged = .22 + .22 * noise(u * .9, v * .9, s) + .14 * noise(u * 3, v * 3, s), on = ramp(ragged - .07, ragged + .06, edge), mid = noise(u * .5, v * .5, s), big = noise(u * .14, v * .14, s + 5), fibre = noise(u * 7, v * 1.3, s);
    let c = tone([.62, .52, .34], [.74, .65, .46], .5 + .4 * mid + .2 * big); c = tone(c, [.33, .22, .11], .75 * ramp(1.5, 0, edge + .6 * mid) + .35 * ramp(.35, .8, big)); const r = Math.hypot(u - w / 2, v - Math.min(1.2, h * .1)); if (r < .32) return [.12, .09, .07, 1]; c = tone(c, [.28, .15, .07], .6 * ramp(.8, .3, r));
    const curl = 1 + .16 * ramp(h * .25, 0, h - v) * ramp(0, .5, h - v) - .1 * ramp(.6, 0, h - v) + .03 * fibre; return [...c.map(x => clamp(x * curl)), on];
  },
  brass(u, v, w, h, s) {
    const edge = Math.min(u, w - u, v, h - v), mid = noise(u * .4, v * .4, s), small = noise(u * 1.9, v * 1.9, s), line = Math.abs(edge - 1.5) < .14 || Math.abs(edge - 2) < .07, run = noise(u * 1.1, v * .06, s) * .6 + noise(u * 3, v * .1, s) * .4, scratch = ramp(.93, .99, Math.sin(u * 3.1 + v * 5.7 + 3 * small) * .5 + .5 + .1 * small);
    let c = tone([.40, .29, .12], [.58, .44, .20], .5 + .5 * mid); c = tone(c, [.20, .13, .06], .6 * ramp(0, .8, small + .4 * mid) + .7 * ramp(1, 0, edge)); c = tone(c, [.24, .33, .26], .5 * ramp(.15, .7, run)); c = tone(c, [.68, .55, .30], .35 * scratch); if (line) c = [.12, .08, .04];
    for (const a of [1, w - 1]) for (const b of [1, h - 1]) { const r = Math.hypot(u - a, v - b); if (r < .55) c = tone([.62, .48, .23], [.18, .12, .06], clamp(r / .55 + (v - b) * .9)); } return [...c, 1];
  },
};

function lay(signs, W, H) {  // finds room for every sign, as big as they'll go. Gives dots to an inch
  const fit = k => { const b = signs.map(s => { s.W = Math.ceil(s.size[0] * k) + 6; s.H = Math.ceil(s.size[1] * k) + 6; return s; }).sort((p, q) => q.H - p.H), sky = [[0, 0, W]];
    for (const c of b) { let best = null; for (let i = 0; i < sky.length; i++) { if (sky[i][0] + c.W > W) break; let y = 0, j = i, w = 0; while (w < c.W) { y = Math.max(y, sky[j][1]); w += sky[j][2]; j++; } if (!best || y < best[1]) best = [sky[i][0], y]; } if (!best || best[1] + c.H > H) return false;
      c.at = best; const [x, y] = best, next = []; for (const [a, d, w] of sky) { const e = a + w; if (e <= x || a >= x + c.W) { next.push([a, d, w]); continue; } if (a < x) next.push([a, d, x - a]); if (e > x + c.W) next.push([x + c.W, d, e - x - c.W]); } next.push([x, y + c.H, c.W]); sky.splice(0, sky.length, ...next.sort((p, q) => p[0] - q[0])); } return true; };
  let a = 2, b = 40; for (let i = 0; i < 16; i++) { const m = (a + b) / 2; fit(m) ? a = m : b = m; } fit(a * .999); return a * .999;
}

function paintSigns(signs, W = 4096, H = 2048) {
  const k = lay(signs, W, H), sheet = document.createElement('canvas'); sheet.width = W; sheet.height = H; const out = sheet.getContext('2d', { willReadFrequently: true }), where = {}, plain = () => { const c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d'); g.fillRect(0, 0, W, H); return [c, g]; }, [solid, o1] = plain(), [see, o2] = plain();   // a see-through picture loses its colours where nothing shows, and the game would draw dark edges
  for (const s of signs) {
    const [w, h] = s.size, c = document.createElement('canvas'); c.width = s.W; c.height = s.H; const g = c.getContext('2d', { willReadFrequently: true }), seed = parseInt(s.key.slice(0, 6), 16) % 9973, back = BACKS[s.back];
    g.translate(3, 3); for (const l of s.lines) words(g, l, k, h); const ink = g.getImageData(0, 0, s.W, s.H), d = ink.data;
    for (let y = 0; y < s.H; y++) for (let x = 0; x < s.W; x++) {
      const o = (y * s.W + x) * 4, u = clamp((x - 2.5) / k, 0, w), v = clamp((y - 2.5) / k, 0, h), b = back ? back(u, v, w, h, seed) : null, flake = ramp(.5, .72, .6 * noise(u * .8, v * .8, seed) + .45 * noise(u * 2.6, v * 2.6, seed + 4) + .35 * noise(u * 7, v * 7, seed)); let a = d[o + 3] / 255 * (1 - .8 * flake);
      if (b) { const on = s.back === 'whitewash' ? Math.max(b[3], .35 * a) : b[3]; a *= s.back === 'whitewash' ? .35 + .65 * b[3] : 1; const full = Math.max(on, a * on); for (let i = 0; i < 3; i++) d[o + i] = mix(b[i] * 255, d[o + 3] ? d[o + i] * (.75 + .5 * clamp(b[i] * 1.2)) : 0, a); d[o + 3] = full * 255; }
      else { if (!d[o + 3]) { const q = PAINTS[s.lines[0]?.[4]]?.[0] || [0, 0, 0]; d[o] = q[0]; d[o + 1] = q[1]; d[o + 2] = q[2]; } d[o + 3] = a * 255; }
      for (let i = 0; i < 4; i++) d[o + i] = i === 3 && d[o + i] > 250 ? 255 : Math.min(252, Math.round(d[o + i] / 4) * 4);
    }
    const a1 = new ImageData(s.W, s.H), a2 = new ImageData(s.W, s.H); for (let i = 0; i < d.length; i += 4) { for (let j = 0; j < 3; j++) { a1.data[i + j] = d[i + j]; a2.data[i + j] = d[i + 3]; } a1.data[i + 3] = a2.data[i + 3] = 255; }
    o1.putImageData(a1, ...s.at); o2.putImageData(a2, ...s.at); out.putImageData(ink, ...s.at); where[s.key] = [(s.at[0] + 3) / W, (s.at[1] + 3) / H, (s.at[0] + 3 + w * k) / W, (s.at[1] + 3 + h * k) / H].map(q => +q.toFixed(6));
  }
  return { sheet, solid, see, where, k };
}
