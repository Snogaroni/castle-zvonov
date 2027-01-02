// Sculpted High Altar, Yard Animals, Chops, Sawhorse, Still, Lantern & Fire Brazier (Atlas 11: props11).
// Loaded after clay.js, bake.js, props.js, skin.js, rooms.js, rooms2.js, doors.js. x = front, y = left, z = up.

// 1. High Altar Gothic cast-brass cross (34" tall, origin at base z = 0)
function altarCrossShape() {
  const c = new Lump({ stuff: 'brass' });
  // Stepped circular Gothic pedestal with three ball-claw feet & knopped stem
  c.put(lathe([0, 0, 0], [[0, 0], [5.8, 0], [5.5, 1.4], [4.2, 2.8], [2.4, 4.0], [1.6, 5.2], [2.6, 6.4], [1.5, 7.6], [1.2, 9.2], [0, 9.2]], .08));
  for (let k = 0; k < 3; k++) {
    const a = k * 2 * Math.PI / 3;
    c.put(ball([Math.cos(a) * 5.2, Math.sin(a) * 5.2, .9], 1.15), .12);
  }
  // Vertical beam & crossbeam with chamfered faces + quatrefoil trefoil finials
  c.put(brick([0, 0, 20.2], [1.1, 1.35, 11.4], .25), .1);
  c.put(brick([0, 0, 23.0], [1.1, 8.2, 1.35], .25), .1);
  for (const [y, z] of [[0, 32.0], [-8.6, 23.0], [8.6, 23.0]]) {
    c.put(egg([0, y, z], [1.25, 2.2, 2.2]), .12);
    for (const [dy, dz] of [[-1.2, 0], [1.2, 0], [0, -1.2], [0, 1.2]]) c.put(ball([0, y + dy, z + dz], 1.05), .12);
  }
  // Raised gilded sunburst medallion + tiny Zvonov bell emblem at the crossing
  c.put(egg([0, 0, 23.0], [1.65, 2.8, 2.8]), .12);
  c.put(belly(1.45, 0, 22.8, .62, .42), .06);
  return c;
}

// 2. High Altar turned antique-brass pricket candlestick (17" tall, origin at base z = 0)
function altarCandleShape() {
  const c = new Lump({ stuff: 'brass' });
  // Flared tripod pedestal, baluster knops, wide dished drip pan & iron pricket spike
  c.put(lathe([0, 0, 0], [
    [0, 0], [4.8, 0], [4.6, 1.1], [3.6, 2.2], [2.0, 3.4], [1.2, 5.2], [2.1, 6.8],
    [1.15, 8.4], [1.05, 11.6], [1.9, 13.0], [1.2, 14.4], [4.3, 15.6], [4.5, 16.8], [3.5, 16.9], [2.4, 15.7], [0, 15.6]
  ], .08));
  for (let k = 0; k < 3; k++) {
    const a = k * 2 * Math.PI / 3 + .5;
    c.put(egg([Math.cos(a) * 4.3, Math.sin(a) * 4.3, .75], [1.1, 1.1, .85]), .1);
  }
  // Melted wax collar pooled inside the brass drip cup
  c.put({ ...lathe([0, 0, 15.6], [[0, 0], [2.3, 0], [2.1, 1.1], [1.6, 1.6], [0, 1.6]], .12), tag: { stuff: 'wax' } }, .08);
  return c;
}

// 3. High Altar Gothic chasse reliquary casket (12 deep x 18 wide x 15.5 tall, origin at bottom center)
function reliquaryShape() {
  const c = new Lump({ stuff: 'brass' });
  // Four tiny lion-paw brass corner feet
  for (const sx of [-1, 1]) for (const sy of [-1, 1]) c.put(ball([sx * 5.0, sy * 7.8, .9], 1.1), .1);
  // Gilded brass casket body with Gothic arched recesses on front/back
  c.put(brick([0, 0, 4.8], [5.8, 8.8, 3.9], .28), .08);
  for (const y of [-5.2, 0, 5.2]) {
    c.put({ ...brick([5.75, y, 4.8], [.35, 1.85, 2.6], .18), tag: { stuff: 'velvet', hue: [.36, .045, .04] } }, .04);
    c.put(hoop([5.85, y, 6.2], [1, 0, 0], 1.9, .32), .04);
  }
  // Steep pitched crimson-velvet shrine roof edged with brass cresting & finials
  const roofS = flatShape([[-6.4, 8.5], [6.4, 8.5], [0, 15.4]]);
  c.put({ c: [0, 0, 11.5], r: 12, tag: { stuff: 'velvet', hue: [.38, .045, .04] }, f: (x, y, z) => Math.max(roofS(x, z), Math.abs(y) - 9.2) * .88 }, .08);
  // Gilded ridge crest bar + 3 fleur-de-lis crest ornaments + gable trim
  c.put(stick([0, -9.5, 15.4], [0, 9.5, 15.4], .72, .72), .08);
  for (const y of [-6.8, 0, 6.8]) c.put(egg([0, y, 16.4], [.55, .95, 1.35]), .08);
  for (const sy of [-1, 1]) {
    c.put(stick([-6.3, sy * 9.2, 8.5], [0, sy * 9.2, 15.4], .62, .62), .08);
    c.put(stick([6.3, sy * 9.2, 8.5], [0, sy * 9.2, 15.4], .62, .62), .08);
  }
  c.put(egg([6.0, 0, 5.0], [.45, 1.0, 1.4]), .06); // front lock hasp
  return c;
}

// 4. Weathered gnarled oak chopping stump with forged iron axe wedged in the top
function choppingBlockShape() {
  const c = new Lump();
  // Flared root-buttressed stump (r = 11..13, z = 0..19) with bark flutes & split top end-grain
  c.put({ c: [0, 0, 9.5], r: 18, tag: { stuff: 'bark' }, f: (x, y, z) => {
    const a = Math.atan2(y, x), r = Math.hypot(x, y);
    const flare = 2.6 * ramp(6, 0, z) * (.65 + .35 * Math.sin(a * 5 + 1.2));
    const flute = .75 * Math.sin(a * 11 + z * .06) + .4 * noise(x * .25, y * .25, z * .12);
    const rad = 11.4 + flare + flute - .06 * z;
    const top = 19.0 + .45 * noise(x * .2, y * .2, 3) - .35 * ramp(2.5, 0, Math.abs(y) + Math.abs(x + 1));
    return Math.max(r - rad, z - top, -z) * .78;
  } });
  // End-grain cap disc slightly inside the bark rim
  c.put({ c: [0, 0, 19], r: 12, tag: grain(2, UP3, [1.05, .88, .64]), f: (x, y, z) => Math.max(Math.hypot(x, y) - 10.4, Math.abs(z - 18.8) - .6) * .9 }, .06);
  // Forged bearded iron axe head wedged deep into the top of the stump
  const blade = flatShape([[-4.5, 19.5], [2.4, 17.6], [3.6, 26.8], [-3.8, 25.4]]);
  c.put({ c: [0, 0, 22], r: 9, tag: { stuff: 'iron' }, f: (x, y, z) => Math.max(blade(x, z), Math.abs(y) - (.32 + 1.05 * ramp(2.5, -3.5, x))) * .85 }, .08);
  // Curved hickory axe handle rising diagonally from the axe eye (-3, 0, 23.5) to (-23, 3.5, 41)
  const hPts = curve([[-3.0, 0, 23.8], [-9.5, 1.2, 29.8], [-16.8, 2.6, 35.6], [-23.2, 4.0, 41.2]], 10);
  c.of(grain(6, X3, [.96, .80, .58]));
  c.chain(hPts, [1.25, 1.15, 1.05, 1.0, .95, .95, 1.0, 1.08, 1.18, 1.32, 1.12], .22);
  return c;
}

// 5. Carpenter's timber sawhorse with notched log & iron two-man crosscut saw biting into it
function sawhorseShape() {
  const c = new Lump(), t = [.76, .58, .42];
  // Paired crossed A-frame trestle legs at y = ±22 + lower cross stretcher
  for (const y of [-22, 22]) {
    for (const s of [-1, 1]) c.put(oak([s * 13.5, y, 0], [-s * 7.8, y, 34.5], 3.8, 3.2, { seed: 3 + s, tint: t, round: .4 }), .1);
    c.put(oak([-8.5, y, 13.5], [8.5, y, 13.5], 2.8, 2.4, { seed: 9, tint: t }), .08);
  }
  c.put(oak([0, -24, 15.5], [0, 24, 15.5], 3.2, 2.8, { seed: 7, tint: t }), .08);
  // Rough bark-covered log resting in the X-notch (y = -43..+41, z = 28.5)
  c.put({ c: [0, -1, 28.5], r: 46, tag: { stuff: 'bark' }, f: (x, y, z) => {
    const a = Math.atan2(z - 28.5, x), r = Math.hypot(x, z - 28.5);
    const rad = 5.6 + .4 * Math.sin(a * 9 + y * .08) + .25 * noise(x * .3, y * .18, z * .3);
    return Math.max(r - rad, Math.abs(y + 1) - 42.5) * .82;
  } }, .08);
  // Kerf notch cut into the log at y = +7.3 + toothed iron crosscut saw blade & turned wood handles
  c.cut(brick([0, 7.3, 33.2], [6.5, .8, 4.2], .05), .04);
  c.put({ ...brick([2.0, 7.3, 33.6], [13.8, .35, 3.1], .06), tag: { stuff: 'steel' } }, .04);
  for (const x of [-12.2, 16.2]) c.put(rod_([x, 7.3, 29.2], [x, 7.3, 41.2], .95, 1.1, { seed: 4, tint: [1.0, .82, .56] }), .08);
  return c;
}

// 6. Sculpted medieval farm goose (26" tall, facing +x, origin at feet z = 0)
function gooseShape() {
  const c = new Lump({ stuff: 'feather' });
  // Plump oval feathered body with raised tail feathers & folded layered wing ridges
  c.chain([[-10.5, 0, 12.2], [-4.5, 0, 9.6], [2.5, 0, 9.8], [7.2, 0, 11.4]], [2.2, 5.4, 5.5, 3.9], 1.8);
  for (const s of [-1, 1]) {
    c.put(egg([-1.8, s * 4.4, 10.6], [6.4, 1.8, 3.3], spin(s * -8, -10, s * 14)), .5);
  }
  c.put(egg([-10.8, 0, 13.6], [3.6, 2.2, 1.4], spin(0, -24, 0)), .4); // tail fan
  // Graceful S-curved neck, smooth head & dark bead eyes
  const neck = curve([[6.2, 0, 11.8], [9.2, 0, 16.5], [8.6, 0, 21.8], [10.4, 0, 25.4]], 10);
  c.chain(neck, [2.7, 2.2, 1.9, 1.75, 1.65, 1.6, 1.6, 1.65, 1.75, 1.95, 2.25], .5);
  c.put(egg([11.2, 0, 25.6], [2.5, 1.85, 1.95]), .35);
  for (const s of [-1, 1]) c.put({ ...ball([12.1, s * 1.6, 26.1], .38), tag: { stuff: 'char' } }, .04);
  // Orange tapered bill & webbed feet
  c.of({ stuff: 'beak' });
  c.chain([[12.8, 0, 25.3], [15.4, 0, 24.8], [17.2, 0, 24.2]], [1.15, .92, .48], .18);
  for (const s of [-1, 1]) {
    c.put(stick([.4, s * 2.1, 1.0], [1.2, s * 2.1, 6.2], .58, .65), .1);
    c.put(egg([1.8, s * 2.2, .55], [2.6, 1.8, .55]), .1);
  }
  return c;
}

// 7. Curled-up sleeping medieval barn cat (origin at bottom center, z = 0..8)
function catShape() {
  const c = new Lump({ stuff: 'catfur' });
  // Curled soft sleeping body ring + tucked head resting near paws
  const body = curve([[4.5, -3.5, 3.2], [1.0, -5.8, 3.4], [-4.8, -3.2, 3.8], [-5.2, 2.8, 3.8], [0.5, 5.2, 3.4], [5.2, 2.8, 3.1]], 14);
  c.chain(body, [2.1, 2.8, 3.4, 3.7, 3.9, 4.0, 3.9, 3.8, 3.7, 3.5, 3.2, 2.9, 2.7, 2.5, 2.3], 1.2);
  c.put(egg([5.4, 2.4, 3.6], [3.3, 3.0, 2.8], spin(-22, 0, 0)), .5); // head
  c.put(egg([7.8, 1.2, 2.9], [1.3, 1.35, 1.0], spin(-22, 0, 0)), .3); // muzzle
  for (const s of [-1, 1]) {
    c.put(stick([4.8, 2.4 + s * 2.0, 5.6], [4.5, 2.4 + s * 2.5, 8.6], 1.2, .25), .2); // pointed ears
  }
  // Fluffy tail curled snugly around the front
  const tail = curve([[4.8, -3.2, 1.6], [8.2, -2.8, 1.5], [9.0, 0.2, 1.5], [8.0, 3.2, 1.6]], 10);
  c.chain(tail, [1.25, 1.2, 1.15, 1.1, 1.05, 1.0, .95, .9, .85, .8, .65], .3);
  return c;
}

// 8. Brother Havel's label-eating farm goat (facing +x, origin at feet z = 0..47)
function goatShape() {
  const c = new Lump({ stuff: 'goatcoat' });
  // Shaggy torso, chest, hindquarters & upturned tail
  c.chain([[-14.5, 0, 23.5], [-6.5, 0, 22.8], [2.5, 0, 22.4], [11.5, 0, 23.8]], [5.6, 6.8, 7.0, 6.2], 2.2);
  c.put({ c: [-1, 0, 24.5], r: 10, tag: { stuff: 'fur', hue: [.24, .16, .09] }, f: (x, y, z) => Math.max(Math.hypot((x + 1) / 7.5, y / 7.2, (z - 24) / 5.5) - 1, 19 - z) * 4.5 }, .25); // brown saddle patch
  c.chain([[-15.5, 0, 25.5], [-18.5, 0, 28.8], [-20.2, 0, 31.6]], [1.5, 1.2, .7], .3); // stub tail
  // Four sturdy articulated legs + dark cloven hooves
  for (const [x, y] of [[-12.5, -4.4], [-12.5, 4.4], [10.0, -4.2], [10.0, 4.2]]) {
    c.chain([[x, y, 2.4], [x - 1.2, y, 11.5], [x + .5, y, 20.5]], [1.55, 1.65, 2.3], .4);
    c.put({ ...lathe([x, y, 0], [[0, 0], [2.0, 0], [1.8, 2.6], [0, 2.6]], .08), tag: { stuff: 'char' } }, .1);
  }
  // Arched neck, bony goat skull, goatee beard, floppy ears & dark eyes
  c.chain([[11.5, 0, 25.5], [16.5, 0, 31.5], [19.8, 0, 35.8]], [4.0, 3.3, 2.8], .9);
  c.chain([[18.8, 0, 36.2], [23.5, 0, 34.4], [28.2, 0, 32.0]], [3.1, 2.4, 1.75], .6);
  c.chain([[22.5, 0, 32.2], [22.8, 0, 28.8], [22.2, 0, 25.5]], [1.6, 1.2, .55], .35); // goatee beard
  for (const s of [-1, 1]) {
    c.chain([[18.8, s * 2.4, 37.2], [17.5, s * 5.8, 36.0], [16.2, s * 8.4, 34.6]], [1.2, 1.1, .65], .2); // floppy ears
    c.put({ ...ball([23.6, s * 2.4, 35.6], .58), tag: { stuff: 'char' } }, .04);
  }
  // Sweeping ridged keratin horns curving back over the neck
  c.of({ stuff: 'antler' });
  for (const s of [-1, 1]) {
    const horn = curve([[19.8, s * 1.7, 38.2], [16.2, s * 2.8, 44.2], [11.2, s * 4.0, 47.4], [6.4, s * 4.6, 46.2]], 10);
    c.chain(horn, [1.25, 1.18, 1.1, 1.02, .94, .86, .76, .66, .54, .4, .22], .15);
  }
  // Chewed wooden tonic label clamped jauntily in its jaws!
  const Lf = spin(0, 12, 0);
  c.put(oak([28.0, 0, 31.2], [39.2, 0, 28.8], 9.2, 1.05, { up: [0, 0, 1], seed: 5, tint: [1.05, .9, .68] }), .06);
  c.put({ ...brick([33.5, 0, 30.6], [4.8, 3.8, .3], .06, Lf), tag: { stuff: 'linen', hue: [.76, .70, .56] } }, .04);
  return c;
}

// 9. Bound oak tavern/tonic tankard mug (8.8" tall, origin at base z = 0)
function mugShape() {
  const c = new Lump(), t = [.78, .60, .42], n = 10;
  for (let i = 0; i < n; i++) {
    const a = i * 2 * Math.PI / n, ca = Math.cos(a), sa = Math.sin(a);
    c.put(oak([ca * 3.3, sa * 3.3, 0], [ca * 2.95, sa * 2.95, 8.6], 2.15, .68, { up: [ca, sa, 0], seed: i, tint: t, round: .22 }), .04);
  }
  c.put({ ...lathe([0, 0, 0], [[0, 0], [3.3, 0], [3.3, 1.1], [0, 1.1]], .06), tag: grain(2, UP3, t) }, .04);
  // Two riveted iron hoops
  for (const [z, r] of [[1.4, 3.65], [6.2, 3.45]]) {
    c.put({ c: [0, 0, z], r: 5, tag: { stuff: 'iron' }, f: (x, y, h) => Math.max(Math.abs(Math.hypot(x, y) - r) - .18, Math.abs(h - z) - .46) * .9 }, .03);
  }
  // Curved carved wooden handle on +y
  const h = curve([[0, 3.1, 6.8], [0, 5.8, 6.5], [0, 6.2, 4.4], [0, 5.4, 2.4], [0, 3.3, 2.0]], 10);
  c.of(grain(4, UP3, t));
  c.chain(h, [.62, .65, .68, .68, .65, .65, .65, .68, .68, .65, .6], .12);
  // Frothy bright green Brother Havel tonic brimming near the top
  c.put({ ...lathe([0, 0, 7.6], [[0, 0], [2.75, 0], [2.6, .85], [1.6, 1.15], [0, 1.2]], .1), tag: { stuff: 'tonic' } }, .06);
  return c;
}

// 10. Brother Havel's hammered-copper alembic still pot + curved swan-neck condenser (origin at z = 31 on firebox)
function stillPotShape() {
  const c = new Lump({ stuff: 'copper' });
  // Riveted hammered-copper belly & bulbous onion dome (z = 0..64 above firebox top at z=31!)
  c.put(lathe([0, 0, 0], [
    [0, 0], [27.5, 0], [32.2, 6.5], [32.4, 23.0], [29.8, 29.0], [23.2, 34.5], [13.5, 40.5],
    [10.2, 43.5], [10.4, 54.0], [7.8, 59.0], [5.8, 63.0], [0, 63.0]
  ], .2));
  // Heavy riveted brass collar bands & dome studs
  c.of({ stuff: 'brass' });
  for (const [z, r] of [[5.8, 32.8], [22.5, 32.8], [42.0, 11.2], [55.5, 9.6]]) {
    c.put({ c: [0, 0, z], r: 35, f: (x, y, h) => Math.max(Math.abs(Math.hypot(x, y) - r) - .7, Math.abs(h - z) - 1.1) * .9 }, .08);
  }
  for (let k = 0; k < 12; k++) {
    const a = k * Math.PI / 6;
    c.put(ball([Math.cos(a) * 32.6, Math.sin(a) * 32.6, 14.5], 1.15), .06);
  }
  // Curved copper swan-neck condenser tube arcing cleanly over to (0, +57, 33) -> w = -57 in At!
  c.of({ stuff: 'copper' });
  const swan = curve([[0, 0, 61.0], [0, 8, 72.5], [0, 24, 76.5], [0, 42, 69.5], [0, 54, 51.0], [7.5, 57, 34.5]], 16);
  const rads = swan.map((_, i) => mix(4.6, 2.5, i / (swan.length - 1)));
  c.chain(swan, rads, .25);
  // Brass flanged elbow collars along the swan neck
  c.of({ stuff: 'brass' });
  c.put(hoop([0, 24, 76.5], [0, 1, 0], 4.2, .75), .06);
  c.put(hoop([0, 54, 51.0], [.2, .4, -.9], 3.3, .65), .06);
  return c;
}

// 11. Hanging wrought-iron medieval hexagonal lantern (origin at bottom candle cup z = 0..24)
function lanternShape() {
  const c = new Lump({ stuff: 'iron' });
  // Hexagonal base tray with turned finial drop + six riveted corner bars
  c.put(lathe([0, 0, -2.5], [[0, 0], [1.4, 1.5], [6.4, 2.4], [6.8, 3.4], [0, 3.4]], .08));
  for (let k = 0; k < 6; k++) {
    const a = k * Math.PI / 3, ca = Math.cos(a), sa = Math.sin(a);
    c.put(stick([ca * 5.6, sa * 5.6, .8], [ca * 6.4, sa * 6.4, 15.8], .55, .55), .08);
  }
  // Peaked vented pagoda iron roof hood + suspension ring at top (z = 24)
  c.put(lathe([0, 0, 15.2], [[0, 0], [7.8, 0], [6.6, 2.0], [4.2, 5.2], [2.4, 6.8], [2.0, 8.2], [0, 8.2]], .1), .1);
  c.put(hoop([0, 0, 24.4], [1, 0, 0], 1.65, .42), .08);
  // Warm subtle glass/horn inner core glow hint (recessed open iron frame)
  c.put({ ...lathe([0, 0, 1.0], [[0, 0], [2.2, 0], [2.0, 1.0], [0, 1.0]], .08), tag: { stuff: 'brass' } }, .06);
  return c;
}

// 12. Wrought-iron medieval tripod fire brazier with charred logs (r = 14, h = 48, origin at ground z = 0)
function fireBasketShape() {
  const c = new Lump({ stuff: 'iron' });
  // Three forged splay tripod legs with scrolled feet + bracing ring
  for (let k = 0; k < 3; k++) {
    const a = (90 + 120 * k) * Math.PI / 180, ca = Math.cos(a), sa = Math.sin(a);
    const leg = curve([[ca * 14.2, sa * 14.2, 0], [ca * 11.8, sa * 11.8, 14], [ca * 8.4, sa * 8.4, 28], [ca * 9.5, sa * 9.5, 36]], 8);
    c.chain(leg, [1.45, 1.25, 1.15, 1.1, 1.05, 1.05, 1.1, 1.15, 1.25], .15);
    c.put(ball([ca * 14.6, sa * 14.6, 1.1], 1.45), .1);
  }
  c.put(hoop([0, 0, 18.0], [0, 0, 1], 10.6, .8), .08);
  // Riveted iron fire-basket cage: bottom ash bowl, top collar ring & 8 flared curved basket ribs
  c.put(lathe([0, 0, 32.0], [[0, 0], [8.8, 0], [9.6, 2.5], [8.0, 3.2], [0, 2.5]], .1), .1);
  c.put(hoop([0, 0, 46.5], [0, 0, 1], 13.8, .95), .08);
  c.put(hoop([0, 0, 39.5], [0, 0, 1], 11.8, .7), .08);
  for (let k = 0; k < 8; k++) {
    const a = k * Math.PI / 4, ca = Math.cos(a), sa = Math.sin(a);
    c.put(stick([ca * 9.2, sa * 9.2, 33.5], [ca * 13.8, sa * 13.8, 46.5], .72, .72), .08);
  }
  // Charred split logs & glowing ember bed stacked inside the iron cage
  c.put({ ...egg([0, 0, 38.2], [9.2, 9.2, 3.2]), tag: { stuff: 'ember' } }, .12);
  for (const [a, b] of [[[-7, -5, 39], [8, 6, 46]], [[7, -6, 39.5], [-6, 7, 47.5]], [[-8, 3, 40], [7, -2, 44.5]]]) {
    c.put({ ...stick(a, b, 2.0, 1.7), tag: { stuff: 'char' } }, .1);
  }
  return c;
}

const PROPS11 = {
  altarcross: () => ({ cross: { clay: altarCrossShape(), box: [-7, -12, -.4, 7, 12, 35.5], step: .2, want: 3400, dense: 1.15, metal: 'brass' } }),
  altarcandle: () => ({ stick: { clay: altarCandleShape(), box: [-6.5, -6.5, -.4, 6.5, 6.5, 18.5], step: .18, want: 2400, dense: 1.2, metal: 'brass' } }),
  reliquary: () => ({ box: { clay: reliquaryShape(), box: [-7.5, -10.5, -.4, 7.5, 10.5, 18.5], step: .2, want: 3400, dense: 1.15, metal: 'brass' } }),
  choppingblock: () => ({ block: { clay: choppingBlockShape(), box: [-25, -15, -.4, 16, 15, 43], step: .34, want: 4200, dense: .92 } }),
  sawhorse: () => ({ horse: { clay: sawhorseShape(), box: [-18, -45, -.4, 19, 44, 43], step: .48, want: 4600, dense: .76 } }),
  goose: () => ({ bird: { clay: gooseShape(), box: [-15, -7, -.4, 19, 7, 29], step: .24, want: 3000, dense: 1.15 } }),
  cat: () => ({ pet: { clay: catShape(), box: [-10, -10, -.4, 11, 9, 10], step: .18, want: 2400, dense: 1.25 } }),
  goat: () => ({ animal: { clay: goatShape(), box: [-22, -10, -.4, 41, 10, 49], step: .42, want: 5400, dense: .82 } }),
  mug: () => ({ cup: { clay: mugShape(), box: [-4.5, -4.5, -.4, 4.5, 7.5, 10], step: .15, want: 1800, dense: 1.3 } }),
  stillpot: () => ({ still: { clay: stillPotShape(), box: [-35, -35, -.5, 35, 64, 83], step: .76, want: 6800, dense: .62, metal: 'brass' } }),
  lantern: () => ({ cage: { clay: lanternShape(), box: [-9, -9, -3.5, 9, 9, 27], step: .24, want: 2600, dense: 1.1, metal: 'iron' } }),
  firebasket: () => ({ brazier: { clay: fireBasketShape(), box: [-16.5, -16.5, -.4, 16.5, 16.5, 50], step: .4, want: 4800, dense: .84, metal: 'iron' } }),
};

Object.assign(ROOM_LOOKS, {
  copper(t, e) {
    // Hand-hammered aged alembic copper with warm dimples & verdigris crevices
    const dimple = Math.sin(e.x * 1.4 + 2 * e.mid) * Math.sin(e.z * 1.4 + 2 * e.small);
    let c = tone([.38, .14, .06], [.72, .34, .16], clamp(.52 + .26 * dimple + .28 * e.mid + .22 * e.edge));
    c = tone(c, [.14, .34, .26], clamp(e.dark * 1.15 - .12) * .65); // subtle patina in seams
    return [c, [dimple * .18, e.small * .12], .78];
  },
  bark(t, e) {
    const a = Math.atan2(e.y, e.x);
    const furrow = Math.sin(a * 22 + 3.5 * noise(e.x * .2, e.y * .2, e.z * .18));
    let c = tone([.10, .07, .045], [.26, .19, .13], clamp(.46 + .34 * furrow + .24 * e.mid));
    c = tone(c, [.15, .20, .10], clamp(ramp(.35, .8, e.big) * .45)); // hint of mossy bark
    c = tone(c, [.05, .035, .02], clamp(e.dark * 1.35));
    return [c, [furrow * .36, e.small * .22], .34];
  },
  feather(t, e) {
    const barb = Math.sin(e.x * 2.2 + e.z * .8 + 5 * e.mid) * .35 + e.small * .65;
    let c = tone([.74, .72, .67], [.93, .91, .87], clamp(.58 + .12 * barb + .16 * e.big));
    c = tone(c, [.48, .46, .41], clamp(e.dark * 1.15));
    return [c, [barb * .09, e.grain * .08], .44];
  },
  beak(t, e) {
    let c = tone([.66, .28, .04], [.90, .48, .09], clamp(.5 + .35 * e.mid + .2 * e.edge));
    return [c, [e.small * .08, e.grain * .06], .52];
  },
  catfur(t, e) {
    const stripe = Math.sin(e.x * 2.8 + e.y * 2.2 + 3 * e.mid);
    let c = tone([.06, .05, .045], [.17, .14, .11], clamp(.42 + .35 * stripe + .25 * e.small));
    c = tone(c, [.03, .025, .022], clamp(e.dark * 1.25));
    return [c, [stripe * .22, e.small * .18], .36];
  },
  goatcoat(t, e) {
    const tuft = Math.sin(e.z * 3.4 + 4 * e.mid) * .5 + Math.sin(e.x * 2.5 + 3 * e.small) * .5;
    let c = tone([.46, .42, .35], [.76, .72, .64], clamp(.52 + .3 * tuft + .22 * e.big));
    c = tone(c, [.24, .21, .17], clamp(e.dark * 1.3));
    return [c, [tuft * .28, e.small * .2], .38];
  },
  tonic(t, e) {
    const froth = ramp(.2, .8, e.mid + .4 * e.small);
    let c = tone([.14, .46, .07], [.48, .86, .22], froth);
    return [c, [e.small * .14, e.grain * .1], .72];
  },
  ember(t, e) {
    const glow = ramp(.15, .82, e.mid + .35 * e.small);
    let c = tone([.06, .04, .035], [.92, .30, .04], glow);
    return [c, [e.small * .25, e.grain * .2], .68];
  },
});
Object.assign(ATLAS_SETS, { props11: PROPS11 }); Object.assign(ALL_PROPS, PROPS11);
