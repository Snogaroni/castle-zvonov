// Remaining second-floor props + Gothic lectern (Atlas 9: props9).
// Loaded after clay.js, bake.js, props.js, skin.js, and rooms.js. x = front, y = left, z = up.

// --- Star Room: Armillary Sphere (Orrery) & Gilded Celestial Chart ---------------------------------
function orreryStand() {
  const c = new Lump(), t = [.76, .58, .44];
  c.put({ ...lathe([0, 0, 0], [[0, 0], [17, 0], [17, 2.2], [14.5, 4.2], [10.5, 5.2], [7, 6.4], [5.4, 8], [4.2, 12], [5.6, 17], [4, 21.5], [3.2, 26], [5.2, 29], [5.6, 31], [0, 31]], .12), tag: grain(3, UP3, t) });
  for (let k = 0; k < 4; k++) {
    const a = Math.PI / 4 + k * Math.PI / 2, ca = Math.cos(a), sa = Math.sin(a);
    const pts = curve([[ca * 3.8, sa * 3.8, 28], [ca * 14, sa * 14, 34], [ca * 23, sa * 23, 45], [ca * 25.5, sa * 25.5, 56]], 10);
    c.of(grain(5 + k, UP3, t));
    c.chain(pts, [1.9, 1.8, 1.65, 1.5, 1.4, 1.35, 1.35, 1.4, 1.5, 1.6, 1.7], .35);
    c.put({ ...ball([ca * 25.5, sa * 25.5, 58.6], 1.5), tag: { stuff: 'brass' } }, .15);
  }
  c.put({ c: [0, 0, 56.5], r: 30, tag: grain(8, X3, t), f: (x, y, z) => Math.max(Math.abs(Math.hypot(x, y) - 25.6) - 2.3, Math.abs(z - 56.5) - 1.45) * .9 }, .15);
  return c;
}
function orreryBrass() {
  const c = new Lump({ stuff: 'brass' }), C0 = [0, 0, 60], tilt = 38 * Math.PI / 180, ct = Math.cos(tilt), st = Math.sin(tilt);
  // Meridian ring, colure ring, tilted wide zodiac ecliptic band, tilted polar axis & finials
  c.put(hoop(C0, [0, 1, 0], 22.2, .95));
  c.put(hoop(C0, [1, 0, 0], 21.0, .82), .1);
  c.put({ c: C0, r: 23, f: (x, y, z) => { const d = [x, y, z - 60], u = d[0] * ct + d[2] * st, w = -d[0] * st + d[2] * ct; return Math.max(Math.abs(Math.hypot(u, d[1]) - 19.8) - .55, Math.abs(w) - 2.2) * .8; } }, .1);
  c.put({ ...hoop(C0, [st, 0, ct], 16.5, .58), tag: { stuff: 'steel' } }, .1);
  c.put({ ...hoop(C0, [-st, 0, ct], 14.2, .48), tag: { stuff: 'steel' } }, .1);
  c.put(stick([-st * 24.5, 0, 60 + ct * 24.5], [st * 24.5, 0, 60 - ct * 24.5], .55, .55), .1);
  for (const s of [-1, 1]) {
    c.put(ball([s * st * 25.2, 0, 60 - s * ct * 25.2], 1.25), .1);
    c.put(stick([s * st * 25.8, 0, 60 - s * ct * 25.8], [s * st * 28.4, 0, 60 - s * ct * 28.4], .7, .15), .1);
  }
  c.put({ ...ball(C0, 4.7), tag: { stuff: 'globe' } }, .1);
  c.put(hoop(C0, [st, 0, ct], 5.1, .36), .06);
  // Small orbiting brass sun & silver moon spheres
  c.put(ball([13.2, 5.2, 65.5], 1.65), .08);
  c.put({ ...ball([-10.4, -7.8, 56.2], 1.2), tag: { stuff: 'steel' } }, .08);
  return c;
}
function starChartDisk() {
  const c = new Lump(), t = [.76, .58, .44];
  // Flush circular dark-oak frame (x = 0..2.1, r = 21.6), raised midnight-blue painted chart (x = 2.55), brass rim (x = 2.85)
  c.put({ c: [1.1, 0, 0], r: 24, tag: grain(6, UP3, t), f: (x, y, z) => Math.max(Math.hypot(y, z) - 21.8, Math.abs(x - 1.05) - 1.05) * .9 });
  c.put({ c: [2.2, 0, 0], r: 20.5, tag: { stuff: 'starchart' }, f: (x, y, z) => Math.max(Math.hypot(y, z) - 19.6, Math.abs(x - 2.15) - .42) * .9 }, .03);
  c.put({ c: [2.4, 0, 0], r: 24, tag: { stuff: 'brass' }, f: (x, y, z) => Math.max(Math.abs(Math.hypot(y, z) - 20.6) - 1.25, Math.abs(x - 2.35) - .65) * .85 }, .08);
  // Raised gilded astrolabe pointers & center sun boss sitting cleanly in front of x = 2.57
  c.of({ stuff: 'brass' });
  c.put(egg([2.75, 0, 0], [.55, 2.7, 2.7]), .08);
  for (let i = 0; i < 8; i++) {
    const a = i * Math.PI / 4;
    c.put(stick([2.75, Math.cos(a) * 2.4, Math.sin(a) * 2.4], [2.75, Math.cos(a) * 5.0, Math.sin(a) * 5.0], .48, .14), .05);
  }
  c.put(stick([2.85, -16.5, -6.2], [2.85, 16.5, 6.2], .36, .36), .05);
  return c;
}

// --- Children's Room: Carved Pull-Horse & Toy Castle with Lead Knights -----------------------------
function toyHorse() {
  const c = new Lump(), pale = [1.12, .96, .76], dark = [.58, .42, .28];
  // Wheeled wooden pull-board
  c.put(oak([-11, 0, 3.6], [11, 0, 3.6], 9.8, 1.8, { seed: 4, tint: pale, round: .45 }));
  for (const x of [-7.8, 7.8]) {
    c.put({ ...stick([x, -6.5, 2.6], [x, 6.5, 2.6], .55, .55), tag: { stuff: 'iron' } });
    for (const y of [-5.8, 5.8]) {
      c.put({ c: [x, y, 2.6], r: 3.4, tag: { stuff: 'model', hue: [.42, .07, .05] }, f: (a, b, z) => Math.max(Math.hypot(a - x, z - 2.6) - 2.65, Math.abs(b - y) - .65) * .9 }, .06);
      c.put({ ...ball([x, y + Math.sign(y) * .7, 2.6], .55), tag: { stuff: 'brass' } }, .04);
    }
  }
  // Carved legs, plump barrel torso, arched neck, sculpted horse head, ears, mane & tail
  for (const [x, y] of [[-6.8, -2.5], [-6.8, 2.5], [6.2, -2.5], [6.2, 2.5]]) {
    c.put(rod_([x, y, 4.2], [x * .9, y * .85, 13.5], 1.15, 1.35, { seed: 7, tint: pale }), .15);
  }
  c.of(grain(3, X3, pale));
  c.chain([[-8.5, 0, 14.8], [-3.5, 0, 14.6], [2.5, 0, 14.8], [7.2, 0, 15.6]], [3.2, 3.7, 3.6, 3.4], 1.0);
  c.chain([[6.6, 0, 16.5], [9.4, 0, 21.5], [10.6, 0, 26.2]], [2.9, 2.3, 1.9], .8);
  c.chain([[10.4, 0, 26.4], [13.5, 0, 25.2], [16.8, 0, 23.0]], [2.2, 1.75, 1.25], .5);
  for (const s of [-1, 1]) {
    c.put(stick([10.0, s * 1.1, 27.6], [10.4, s * 1.6, 30.4], .72, .22), .18);
    c.put({ ...ball([12.6, s * 1.65, 25.8], .36), tag: { stuff: 'char' } }, .04);
  }
  // Carved dark-oak mane & flowing tail
  c.of(grain(8, UP3, dark));
  c.chain([[4.8, 0, 18.2], [7.2, 0, 23.2], [8.6, 0, 27.6]], [1.3, 1.4, 1.1], .4);
  c.chain([[-9.4, 0, 16.2], [-11.4, 0, 13.5], [-11.8, 0, 9.2]], [1.2, 1.4, .9], .4);
  // Painted crimson leather saddle cloth + brass bridle ring
  c.put({ c: [-.5, 0, 16.5], r: 7, tag: { stuff: 'velvet', hue: [.42, .05, .05] }, f: (x, y, z) => Math.max(Math.abs(x + .5) - 3.8, Math.abs(Math.hypot(y, z - 14.8) - 3.9) - .55, 12.2 - z) * .8 }, .15);
  c.put({ ...hoop([15.2, 0, 23.4], [1, 0, .4], 1.45, .28), tag: { stuff: 'hide', hue: [.22, .12, .06] } }, .05);
  return c;
}
function toySoldiers() {
  const c = new Lump();
  // Painted wooden castle toy blocks (chamfered cubes & roofed towers)
  const blocks = [
    [[0, -6, 3.6], [3.6, 3.6, 3.6], [.64, .58, .46], 6],
    [[0, 2.2, 3.6], [3.6, 3.6, 3.6], [.42, .08, .06], -4],
    [[0, -1.9, 10.6], [3.5, 3.5, 3.5], [.12, .24, .13], 10],
    [[-8.5, -10.5, 2.8], [2.8, 2.8, 2.8], [.56, .42, .16], 24],
    [[8.8, 10.2, 3.2], [3.2, 3.2, 3.2], [.42, .08, .06], -18],
  ];
  for (const [pos, h, hue, yaw] of blocks) {
    c.put({ ...brick(pos, h, .38, spin(yaw, 0, 0)), tag: { stuff: 'model', hue } }, .06);
  }
  // Tiny pointed wooden roof cone atop the stacked green keep block
  c.put({ ...lathe([0, -1.9, 14.1], [[0, 0], [4.1, 0], [2.2, 2.8], [0, 5.2]], .1), tag: { stuff: 'model', hue: [.42, .08, .06] } }, .05);
  // Seven cast-pewter medieval toy knights in formation around the blocks
  c.of({ stuff: 'steel' });
  const knights = [[-13, -15, 25], [-10, -8, 12], [-14, -1, -8], [-11, 6, -15], [-14, 13, 18], [8, -11, 140], [11, -3, 165]];
  for (const [x, y, yaw] of knights) {
    const q = spin(yaw, 0, 0);
    c.put(lathe([x, y, 0], [[0, 0], [2.1, 0], [2.0, .6], [1.2, 1.0], [1.4, 4.4], [1.1, 5.4], [1.3, 6.6], [1.7, 7.1], [1.2, 7.9], [0, 8.6]], .08), .05);
    // Tiny heater shield & lance
    const sx = x + q[0][0] * 1.4 - q[1][0] * 1.1, sy = y + q[0][1] * 1.4 - q[1][1] * 1.1;
    c.put(brick([sx, sy, 4.2], [.35, 1.25, 1.75], .12, q), .05);
    const lx = x + q[1][0] * 1.4, ly = y + q[1][1] * 1.4;
    c.put(stick([lx, ly, .6], [lx + q[0][0] * 1.2, ly + q[0][1] * 1.2, 11.4], .22, .12), .04);
  }
  return c;
}

// --- Games Tower: Lord Snogomir's Round Pedestal Chess Table + Coins --------------------------------
function gameTableWood() {
  const c = new Lump(), t = [.82, .65, .50];
  // Heavy tripod-clawed pedestal foot + fluted turned column
  c.put({ ...lathe([0, 0, 0], [[0, 0], [15.5, 0], [15.2, 2.2], [11.5, 4.4], [6.5, 6], [5.4, 9], [6.4, 13.5], [4.5, 18], [5.8, 22], [8.5, 25.5], [10.5, 27], [0, 27]], .14), tag: grain(4, UP3, t) });
  // Thick round beveled tabletop (r = 27.2, z = 27..30.2)
  c.put({ ...lathe([0, 0, 27], [[0, 0], [26.2, 0], [27.3, 1.0], [27.3, 2.4], [26.4, 3.1], [0, 3.1]], .15), tag: grain(7, X3, t) }, .1);
  // Inlaid wooden chessboard frame + checkered surface (z = 30.1..30.9)
  c.put({ ...brick([0, 0, 30.45], [11.4, 11.4, .45], .22), tag: grain(9, X3, [.6, .44, .3]) }, .06);
  c.put({ ...brick([0, 0, 30.65], [10.1, 10.1, .35], .06), tag: { stuff: 'chess' } }, .04);
  return c;
}
function gameTablePieces() {
  const c = new Lump();
  // Turned medieval gold & silver chessmen on the board
  const men = [
    [-7.5, -7.5, 1, 4.8], [-2.5, -7.5, 1, 6.4], [2.5, -7.5, 1, 5.2], [7.5, -2.5, 1, 3.8],
    [-7.5, 2.5, 0, 5.4], [7.5, 7.5, 0, 4.2], [-2.5, 5.0, 0, 3.4], [2.5, 2.5, 1, 3.6],
  ];
  for (const [x, y, gold, h] of men) {
    c.of({ stuff: gold ? 'brass' : 'steel' });
    c.put(lathe([x, y, 31.0], [[0, 0], [1.45, 0], [1.3, .5], [.75, 1.2], [.95, h * .55], [.6, h * .72], [1.05, h * .84], [.45, h], [0, h + .4]], .08), .04);
  }
  // Snogomir's towering coin stacks on his side (y = -17..-21 -> w = +17..+21!) vs 1 lonely stack on the other side
  c.of({ stuff: 'brass' });
  for (const [x, y, h] of [[-9, -17, 6.4], [-4.5, -20.2, 8.2], [0.5, -17.2, 4.4], [4.5, -20, 6.8], [8.5, -17, 3.4], [6, 17, 1.1]]) {
    const n = Math.max(2, Math.round(h / .75));
    for (let k = 0; k < n; k++) {
      const ox = .22 * Math.sin(k * 2.1 + x), oy = .22 * Math.cos(k * 1.7 + y);
      c.put(lathe([x + ox, y + oy, 30.1 + k * .72], [[0, 0], [1.95, 0], [1.95, .62], [0, .62]], .04), .02);
    }
  }
  return c;
}

// --- Watch Tower: Medieval War Crossbow, Bolt Keg & Watchman's Straw Pallet ------------------------
function warCrossbow() {
  const c = new Lump(), t = [.72, .52, .36];
  // Contoured walnut tiller stock along +x (-11..+12)
  c.of(grain(5, X3, t));
  c.chain([[-11.5, 0, 1.4], [-6.5, 0, 2.0], [0, 0, 2.4], [6.5, 0, 2.5], [11.5, 0, 2.3]], [.95, 1.25, 1.45, 1.35, 1.1], .4);
  c.nick(stick([-4, 0, 3.6], [11.5, 0, 3.5], .35, .32), .05); // bolt groove
  c.put({ ...ball([-1.2, 0, 3.1], .95), tag: { stuff: 'bone' } }, .06); // bone rolling nut
  // Steel bow prod curved back from front of tiller (y = -11.5..+11.5)
  c.of({ stuff: 'steel' });
  const bow = curve([[5.4, -11.5, 2.4], [8.8, -6.5, 2.5], [10.6, 0, 2.5], [8.8, 6.5, 2.5], [5.4, 11.5, 2.4]], 14);
  c.chain(bow, [.42, .52, .62, .72, .82, .9, .95, .98, .95, .9, .82, .72, .62, .52, .42], .15);
  // Iron stirrup loop at nose + trigger tickler underneath
  c.of({ stuff: 'iron' });
  const stir = curve([[11.2, -1.6, 2.3], [14.6, -2.4, 2.3], [15.8, 0, 2.3], [14.6, 2.4, 2.3], [11.2, 1.6, 2.3]], 10);
  c.chain(stir, Array(11).fill(.38), .08);
  c.chain([[-1.8, 0, 1.4], [-4.5, 0, .55], [-8.8, 0, .65]], [.28, .25, .24], .08);
  // Hemp cord binding at prod & loaded bolt resting in groove
  tie(c, loop([10.4, 0, 2.5], [0, 1, 0], 1.7, 1.5, 2, 1.4, 2, 14), .34);
  c.put(rod_([-1.2, 0, 3.65], [11.8, 0, 3.55], .34, .32, { seed: 9, tint: [1.1, .95, .75] }), .04);
  c.put({ ...stick([11.6, 0, 3.55], [14.4, 0, 3.55], .52, .08), tag: { stuff: 'steel' } }, .04);
  return c;
}
const crossbowString = () => threads([[[5.4, -11.4, 2.5], [-1.2, 0, 3.45], 1.3], [[5.4, 11.4, 2.5], [-1.2, 0, 3.45], 1.3]], .14);

function boltKeg() {
  const c = new Lump(), t = [.88, .76, .60], n = 16;
  const R = z => 8.4 + 1.5 * Math.sin(z / 21 * Math.PI);
  for (let i = 0; i < n; i++) {
    const a = i * 2 * Math.PI / n, ca = Math.cos(a), sa = Math.sin(a);
    c.put(oak([ca * 8.4, sa * 8.4, 0], [ca * 8.5, sa * 8.5, 21.5 + .25 * Math.sin(i * 3)], 3.4, 1.35, { up: [ca, sa, 0], seed: i % 9, tint: t, round: .35 }), .04);
  }
  for (const z of [3.5, 17.5]) {
    c.put({ c: [0, 0, z], r: 12, tag: { stuff: 'iron' }, f: (x, y, h) => Math.max(Math.abs(Math.hypot(x, y) - R(h) - .55) - .26, Math.abs(h - z) - .95) * .9 }, .04);
  }
  c.put({ c: [0, 0, 12], r: 9.5, tag: grain(2, X3, [.35, .28, .2]), f: (x, y, z) => Math.max(Math.hypot(x, y) - 7.8, Math.abs(z - 12) - 1.5) }, .04);
  // 11 ash crossbow bolts bristling out at varied angles with linen fletching
  for (let k = 0; k < 11; k++) {
    const a = k * 2.39996 + .4, rad = 1.6 + (k % 4) * 1.45, lean = 1.8 + (k % 3) * .85, top = 28.5 + (k % 4) * 1.8;
    const x0 = Math.cos(a) * rad, y0 = Math.sin(a) * rad, x1 = x0 + Math.cos(a) * lean, y1 = y0 + Math.sin(a) * lean;
    c.put(rod_([x0, y0, 12], [x1, y1, top], .42, .38, { seed: k + 1, tint: [1.1, .96, .76] }), .04);
    for (const f of [0, 1]) {
      const fa = a + f * Math.PI / 2, fx = Math.cos(fa) * 1.45, fy = Math.sin(fa) * 1.45;
      c.put({ ...brick([(x0 * .2 + x1 * .8), (y0 * .2 + y1 * .8), top - 2.6], [1.45, .22, 2.2], .08, spin(fa * 57.3, 0, 0)), tag: { stuff: 'linen', hue: [.76, .72, .62] } }, .04);
    }
  }
  return c;
}
function strawPallet() {
  const c = new Lump({ stuff: 'strawbed' });
  // Lumpy sagging woven-straw mattress (-15..+15 × -32..+32 × z = 0..7.5)
  c.put({ c: [0, 0, 4], r: 38, f: (x, y, z) => {
    const h = 6.8 + 1.2 * noise(x * .14, y * .12, 2) + .65 * noise(x * .42, y * .36, 5) - .0025 * y * y - .012 * x * x;
    const ex = Math.abs(x) - 14.5 + 1.1 * noise(y * .28, z * .5, 1);
    const ey = Math.abs(y) - 31.0 + 1.4 * noise(x * .3, z * .5, 3);
    return Math.max(ex, ey, (z - h) * .8, -.2 - z) * .72;
  } });
  // Rumpled heavy fur blanket tossed across the foot (y = -30..+14 -> w = -14..+30)
  c.put({ c: [0, -8, 8], r: 30, tag: { stuff: 'fur', hue: [.25, .17, .10] }, f: (x, y, z) => {
    const top = 10.6 + 1.1 * noise(x * .16, y * .14, 7) + .55 * Math.sin(x * .45 + y * .25) - .012 * x * x;
    const edgeY = Math.max(y - 13.5 - 2.2 * Math.sin(x * .24), -31.5 - y);
    return Math.max(Math.abs(x) - 15.2 - .8 * noise(y * .3, 2, 1), edgeY, (z - top) * .75, 4.5 - z) * .68 - .2 * noise(x * 1.3, y * 1.3, z * 1.3);
  } }, .35);
  // Plump creased linen bolster pillow at the head (y = +20..+30 -> w = -30..-20)
  c.put(puff([0, 24, 9.6], [10.5, 6.2, 3.6], spin(6, 0, -5)), .35);
  c.ops.at(-1)[8] = { stuff: 'linen', hue: [.68, .63, .52] };
  return c;
}

// --- West Wing Armoury: Full 14th-Century Plate & Surcoat Suits of Armour (with Skull in Helm!) ---
function armourStand(clothHue, hasBell) {
  const c = new Lump(), t = [.76, .58, .44];
  // Turned oak cross-foot stand & vertical support post
  c.put({ ...lathe([0, 0, 0], [[0, 0], [11.5, 0], [11, 2.2], [7, 3.4], [2.6, 5], [2.1, 28], [0, 28]], .12), tag: grain(4, UP3, t) });
  // Fluted steel breastplate, waist fauld, articulated leg tassets, gorget & backplate
  c.of({ stuff: 'steel' });
  const torso = new Column([
    [25, 7.6, 7.2, 11.4, 11.4, 0, 0], [32, 6.4, 6.2, 9.6, 9.6, 0, 0],
    [38, 6.6, 6.0, 9.4, 9.4, .2, 0], [46, 8.2, 6.6, 11.8, 11.8, .6, 0],
    [54, 7.2, 6.2, 11.5, 11.5, .4, 0], [58.5, 4.4, 4.4, 5.6, 5.6, 0, 0],
  ]);
  c.put(torso.solid((a, z) => .28 * Math.sin(z * 1.4) * ramp(38, 26, z) + .12 * noise(Math.cos(a) * 3, Math.sin(a) * 3, z * .2), .75), .25);
  // Draped cloth surcoat tabard front & back + leather waist belt
  c.of({ stuff: 'velvet', hue: clothHue });
  c.put({ c: [0, 0, 41], r: 22, f: (x, y, z) => Math.max(Math.abs(y) - 8.4 - .05 * (55 - z), Math.abs(torso.side(x, y, clamp(z, 25, 56))[0] - .55) - .65, 25.5 - z, z - 55.5) * .75 }, .15);
  if (hasBell) c.put({ ...belly(9.35, 0, 44, .92, .75), tag: { stuff: 'brass' } }, .06);
  c.put({ ...hoop([0, 0, 36.8], [0, 0, 1], 9.8, 1.05), tag: { stuff: 'hide', hue: [.18, .10, .055] } }, .1);
  // Steel pauldrons (laminated shoulders), articulated arms & gauntlets
  c.of({ stuff: 'steel' });
  for (const s of [-1, 1]) {
    c.put(egg([0, s * 12.6, 54.5], [5.4, 5.0, 5.8], spin(0, 0, s * 18)), .3);
    c.chain([[0, s * 13.8, 52], [2.4, s * 15.6, 42.5], [8.8, s * 12.2, 33.5]], [3.3, 2.9, 2.4], .4);
    c.put(ball([2.8, s * 16.0, 42.2], 3.3), .2); // elbow couter
    c.put(egg([10.5, s * 11.0, 31.8], [2.8, 2.1, 2.2], spin(s * -24, 18, 0)), .2); // gauntlet
  }
  // Open-faced medieval steel sallet/bascinet helmet carved hollow first, THEN real skull placed inside!
  c.of({ stuff: 'steel' });
  c.put(egg([-.4, 0, 67.5], [6.8, 5.9, 7.6]), .25);
  c.cut(egg([4.8, 0, 63.8], [6.2, 4.4, 4.6]), .2); // open visor cavity carved before inserting skull!
  c.put(hoop([-.4, 0, 66.8], [-.18, 0, 1], 6.4, .75), .15); // brow band
  c.put({ ...lathe([-.4, 0, 74.5], [[0, 0], [1.4, 0], [.9, 1.4], [0, 3.4]], .08), tag: { stuff: 'brass' } }, .06);
  const sk = skull();
  for (const op of sk.ops) {
    const f0 = op[1], c0 = op[2];
    c.ops.push([op[0], (x, y, z) => f0(x - 1.8, y, z - 64.5), [c0[0] + 1.8, c0[1], c0[2] + 64.5], op[3], op[4], op[5], op[6], op[7], op[8]]);
  }
  return c;
}

// --- East Wing Trophies: Carved Oak Shield Plaque + Bleached Stag Skull & Organic Antlers ----------
function stagTrophy() {
  const c = new Lump(), t = [.64, .46, .32];
  // Molded Gothic dark-oak wall shield plaque (flush at x = 0..2.2, z = -12..+14)
  const shieldOut = flatShape([[0, -13], [9.5, -5.5], [10.6, 6.5], [9.2, 13.5], [0, 15.2], [-9.2, 13.5], [-10.6, 6.5], [-9.5, -5.5]]);
  c.put({ c: [1.1, 0, 1], r: 19, tag: grain(6, UP3, t), f: (x, y, z) => { const e = shieldOut(y, z); return Math.max(e, Math.abs(x - 1.1) - 1.1 + .35 * ramp(-2.2, -.4, e)) * .85; } });
  // Bleached stag frontal skull & snout protruding cleanly from the plaque (x = 1.8..12.8)
  c.of({ stuff: 'bone' });
  c.chain([[2.6, 0, 3.2], [6.4, 0, 1.6], [10.8, 0, -2.2], [13.2, 0, -5.0]], [4.2, 3.6, 2.3, 1.45], .8);
  for (const s of [-1, 1]) {
    c.put(egg([5.4, s * 3.1, 2.4], [2.4, 1.6, 2.1]), .35);
    c.cut(egg([6.6, s * 3.8, 2.0], [1.6, 1.1, 1.5]), .2); // eye sockets
    c.put(stick([4.2, s * 2.1, 5.4], [5.2, s * 3.2, 8.2], 1.25, 1.1), .25); // pedicles
  }
  // Organic sweeping multi-tine antlers with pearled burrs and worn ivory points
  c.of({ stuff: 'antler' });
  for (const s of [-1, 1]) {
    const jitter = s > 0 ? 1 : -1;
    // Coronet burr ring at base of each beam
    c.put(hoop([5.2, s * 3.2, 8.2], [.2, s * .3, 1], 1.45, .52, a => .18 * Math.sin(a * 9)), .12);
    // Main sweeping antler beam
    const mainBeam = curve([[5.2, s * 3.2, 8.2], [8.8, s * 9.5, 15.0], [11.6, s * 16.5, 22.8], [9.2, s * 21.5, 31.8], [6.2, s * 23.0, 38.2]], 14);
    c.chain(mainBeam, [1.2, 1.12, 1.05, 1.0, .95, .9, .85, .8, .75, .7, .64, .56, .48, .35, .14], .25);
    // Brow tine (sweeping forward & up)
    c.chain(curve([[7.2, s * 6.4, 11.4], [13.2, s * 6.2, 14.0], [16.4, s * 5.4, 18.8]], 8), [.85, .76, .68, .6, .52, .44, .34, .22, .11], .2);
    // Bez / Trez mid tine
    c.chain(curve([[10.5, s * 13.4, 19.2], [15.4, s * 12.6, 24.4], [16.8, s * 11.2, 30.8]], 8), [.78, .7, .62, .54, .46, .38, .3, .2, .1], .2);
    // Royal crown fork tines (slightly asymmetric left vs right!)
    c.chain(curve([[10.2, s * 19.4, 28.4], [13.8, s * 19.6, 34.4], [14.6, s * (18.4 + jitter * .6), 40.4]], 8), [.68, .6, .52, .44, .38, .3, .24, .16, .1], .18);
    c.chain(curve([[8.6, s * 21.8, 32.8], [5.8, s * 25.8, 36.6], [4.0, s * 27.6, 40.8]], 8), [.62, .54, .46, .4, .32, .26, .2, .14, .09], .18);
  }
  return c;
}

// --- Great Chapel Hall & Library: Carved Gothic Oak Reading Lectern --------------------------------
function gothicLectern() {
  const c = new Lump(), t = [.76, .58, .44];
  // Octagonal stepped pedestal foot + carved baluster column
  c.put({ ...lathe([0, 0, 0], [[0, 0], [11.5, 0], [11.2, 2.5], [9.2, 4.4], [7.8, 6.2], [4.2, 8], [3.6, 14], [4.8, 20], [3.2, 26], [4.4, 33], [5.8, 38], [6.4, 41], [0, 41]], .12), tag: grain(5, UP3, t) });
  // Angled lectern book desk (tilted -22 deg: low front at -x z=39, high back at +x z=47)
  const F = spin(0, -22, 0);
  c.put({ ...brick([0.5, 0, 42.5], [10.8, 13.4, 1.4], .35, F), tag: grain(7, F, t) }, .12);
  // Bottom book-rest lip ledge at the low -x edge + carved Gothic side braces
  c.put({ ...brick([-9.1, 0, 39.6], [1.2, 13.6, 2.2], .25, F), tag: grain(3, F, t) }, .1);
  for (const s of [-1, 1]) {
    c.put(oak([0, s * 4.2, 34], [5.5, s * 9.5, 43.2], 2.2, 1.6, { seed: 4 + s, tint: t }), .1);
    c.put({ ...ball([9.2, s * 12.2, 46.8], 1.15), tag: { stuff: 'brass' } }, .06);
  }
  return c;
}

const PROPS9 = {
  orrery: () => ({ wood: { clay: orreryStand(), box: [-29, -29, -.5, 29, 29, 61], step: .5, want: 3800, dense: .72 }, metal: { clay: orreryBrass(), box: [-25, -25, 34, 25, 25, 89], step: .34, want: 6200, dense: .82, metal: 'brass' } }),
  starchart: () => ({ chart: { clay: starChartDisk(), box: [-.4, -23, -23, 3.6, 23, 23], step: .32, want: 3200, dense: 1.15, metal: 'brass' } }),
  toyhorse: () => ({ toy: { clay: toyHorse(), box: [-14, -8, -.4, 19, 8, 32], step: .26, want: 3200, dense: 1.1 } }),
  toysoldiers: () => ({ toys: { clay: toySoldiers(), box: [-17, -18, -.4, 15, 16, 21], step: .26, want: 4200, dense: 1.0 } }),
  gametable: () => ({ wood: { clay: gameTableWood(), box: [-29, -29, -.5, 29, 29, 32.5], step: .48, want: 4600, dense: .76 }, pieces: { clay: gameTablePieces(), box: [-13, -23, 29.6, 13, 20, 40], step: .22, want: 3800, dense: 1.1, metal: 'brass' } }),
  crossbow: () => ({ body: { clay: warCrossbow(), box: [-13, -13, -.4, 17, 13, 5.4], step: .2, want: 3400, dense: 1.2 }, string: { skin: crossbowString() } }),
  boltbarrel: () => ({ keg: { clay: boltKeg(), box: [-12, -12, -.4, 12, 12, 37], step: .34, want: 4200, dense: .88 } }),
  strawbed: () => ({ bed: { clay: strawPallet(), box: [-18, -34, -.4, 18, 34, 16], step: .5, want: 3600, dense: .76 } }),
  armourred: () => ({ suit: { clay: armourStand([.40, .045, .045], true), box: [-14, -21, -.5, 16, 21, 79], step: .44, want: 7200, dense: .72, metal: 'iron' } }),
  armourgreen: () => ({ suit: { clay: armourStand([.085, .17, .09], false), box: [-14, -21, -.5, 16, 21, 79], step: .44, want: 7200, dense: .72, metal: 'iron' } }),
  antlers: () => ({ trophy: { clay: stagTrophy(), box: [-.4, -30, -15, 19, 30, 44], step: .36, want: 5600, dense: .85 } }),
  lectern: () => ({ wood: { clay: gothicLectern(), box: [-14, -15, -.5, 14, 15, 50], step: .38, want: 3200, dense: .85 } }),
};

Object.assign(ROOM_LOOKS, {
  globe(t, e) {
    const a = Math.atan2(e.y, e.x), lat = (e.z - 60) / 4.7;
    const land = noise(Math.cos(a) * 1.8 + 2, Math.sin(a) * 1.8, lat * 2.2 + 4);
    let c = land > .05 ? tone([.16, .26, .12], [.44, .38, .20], clamp(land * 2.2)) : tone([.08, .16, .22], [.16, .28, .34], clamp(.5 + .4 * e.mid));
    const grid = ramp(.06, .01, Math.min(Math.abs(((a / .5236) % 1 + 1) % 1 - .5), Math.abs(((lat * 3) % 1 + 1) % 1 - .5)));
    c = tone(c, [.62, .48, .20], grid * .6);
    return [c, [e.small * .1, e.grain * .08], .46];
  },
  starchart(t, e) {
    const r = Math.hypot(e.y, e.z), a = Math.atan2(e.z, e.y);
    let c = tone([.05, .07, .14], [.12, .16, .26], clamp(.5 + .4 * e.big + .25 * e.mid));
    const ring = Math.min(Math.abs(r - 18.2), Math.abs(r - 13.8), Math.abs(r - 8.6));
    const spoke = Math.abs(Math.sin(a * 6)) * r;
    const gold = tone([.54, .39, .14], [.78, .62, .28], clamp(.5 + .4 * e.small));
    c = tone(c, gold, clamp(ramp(.42, .12, ring) * .9 + ramp(.32, .08, spoke) * ramp(8.4, 9.2, r) * .65));
    // Scattered painted stars across the zodiac sky
    const cell = Math.hypot((((e.y + 40) % 4.6) - 2.3), (((e.z + 40) % 4.6) - 2.3));
    const star = ramp(.62, .18, cell) * ramp(.2, .6, noise(Math.floor(e.y / 4.6) * 3.1, Math.floor(e.z / 4.6) * 5.7, 2));
    c = tone(c, [.92, .86, .66], star * .9);
    c = tone(c, [.04, .04, .05], clamp(e.dark * 1.3));
    return [c, [e.grain * .08, e.small * .08], .55];
  },
  chess(t, e) {
    const ix = Math.floor((e.x + 10) / 2.5), iy = Math.floor((e.y + 10) / 2.5), light = (ix + iy) & 1;
    const seam = Math.min(Math.abs(((e.x + 10) % 2.5) - 1.25), Math.abs(((e.y + 10) % 2.5) - 1.25));
    let c = light ? tone([.58, .52, .39], [.72, .66, .52], clamp(.5 + .35 * e.mid + .2 * e.grain))
                  : tone([.13, .08, .05], [.22, .14, .085], clamp(.5 + .35 * e.mid + .2 * e.grain));
    c = tone(c, [.08, .05, .03], ramp(1.22, 1.25, seam) * .6);
    c = tone(c, [.10, .07, .05], clamp(e.dark * 1.1));
    return [c, [e.grain * .08, e.small * .08], .42];
  },
  strawbed(t, e) {
    const s1 = Math.sin(e.y * 5.4 + 3.5 * noise(e.x * .35, e.y * .15, 1));
    const s2 = Math.sin((e.x * 4.2 + e.y * 2.8) + 3 * noise(e.x * .4, e.y * .4, 4));
    let c = tone([.32, .24, .11], [.66, .55, .28], clamp(.5 + .35 * s1 + .25 * s2 + .2 * e.mid));
    c = tone(c, [.16, .12, .06], clamp(e.dark * 1.35 + .25 * ramp(.2, .8, e.big)));
    return [c, [s1 * .28, s2 * .24], .38];
  },
  antler(t, e) {
    const ridge = Math.sin(Math.atan2(e.x - 6, e.y) * 14 + e.z * .25 + 2 * e.mid);
    const tip = ramp(28, 39, e.z);
    let c = tone([.24, .18, .12], [.46, .39, .28], clamp(.48 + .35 * ridge + .25 * e.mid));
    c = tone(c, [.72, .67, .55], tip * .82 + .32 * ramp(.35, .85, e.edge));
    c = tone(c, [.10, .08, .05], clamp(e.dark * 1.35));
    return [c, [ridge * .26, e.small * .16], .42];
  },
});
Object.assign(ATLAS_SETS, { props9: PROPS9 }); Object.assign(ALL_PROPS, PROPS9);
