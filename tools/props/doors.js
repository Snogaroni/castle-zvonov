// Sculpted medieval doors, shutters, and leaded windows for every house in Castle Zvonov (Atlas 10: props10).
// Loaded after clay.js, bake.js, props.js, skin.js, rooms.js, rooms2.js. x = out from wall, y = left, z = up.

// Helper: framed vertical plank leaf with chamfered gaps, cross-ledges & forged iron strap hinges
function plankLeaf(c, x0, y1, y2, z1, z2, nPlanks, hingeSide, tint, seed = 1, zBrace = false) {
  const wide = y2 - y1, pw = wide / nPlanks, thick = 2.2;
  for (let i = 0; i < nPlanks; i++) {
    const ym = y1 + pw * (i + .5);
    c.put(oak([x0, ym, z1], [x0, ym, z2], pw - .35, thick, { up: [1, 0, 0], seed: seed + i, tint, worn: .22, round: .42 }), .02);
  }
  // Horizontal oak battens & optional Z-brace on inside face (or outer ledges)
  const bx = zBrace ? x0 - 1.35 : x0 + 1.05;
  for (const hz of [z1 + (z2 - z1) * .16, z2 - (z2 - z1) * .16]) {
    c.put(oak([bx, y1 + 1.8, hz], [bx, y2 - 1.8, hz], 4.6, 1.45, { up: [1, 0, 0], seed: seed + 20, tint: shade(tint, .86), round: .38 }), .04);
  }
  if (zBrace) {
    c.put(oak([bx, y1 + 4, z1 + (z2 - z1) * .18], [bx, y2 - 4, z2 - (z2 - z1) * .18], 4.2, 1.35, { up: [1, 0, 0], seed: seed + 25, tint: shade(tint, .86), round: .35 }), .04);
  }
  // Forged iron strap hinges with spear/fleur-de-lis tips & dome rivets
  c.of({ stuff: 'iron' });
  const hx = x0 + 1.35, span = wide * .68;
  for (const hz of [z1 + (z2 - z1) * .18, z2 - (z2 - z1) * .18]) {
    const a = hingeSide < 0 ? y1 + .5 : y2 - .5, b = hingeSide < 0 ? y1 + span : y2 - span;
    c.put(stick([hx, a, hz], [hx, b, hz], 1.45, 1.15), .05);
    c.put(ball([hx, b, hz], 1.85), .08); // forged fleur tip
    for (let k = 0; k < 4; k++) c.add(ball([hx + .85, mix(a, b, (k + .5) / 4), hz], .45), .04);
  }
  // Forged iron ring pull & escutcheon near latch edge
  const ry = hingeSide < 0 ? y2 - 5.5 : y1 + 5.5, rz = z1 + (z2 - z1) * .48;
  c.put(egg([hx + .2, ry, rz], [.45, 1.8, 3.2]), .05);
  c.put(hoop([hx + 1.2, ry, rz - 2.2], [1, 0, .2], 2.2, .45), .06);
}

// 1. Wall-building oak door (44 x 86 opening, framed to 58 x 94, back flush at x = 0)
function wallDoorShape() {
  const c = new Lump(), frameT = [.66, .50, .38], leafT = [.52, .36, .24];
  // Heavy chamfered oak jambs, overhanging lintel & worn stone threshold
  for (const s of [-1, 1]) c.put(oak([2.2, s * 25.5, 0], [2.2, s * 25.5, 87], 6.8, 6.4, { up: [1, 0, 0], seed: 3 + s, tint: frameT, round: .6 }));
  c.put(oak([2.6, -30.5, 90.5], [2.6, 30.5, 90.5], 8.6, 7.6, { up: [1, 0, 0], seed: 8, tint: frameT, round: .7 }));
  c.put({ ...brick([3.0, 0, 1.1], [4.5, 29, 1.2], .3), tag: { stuff: 'stone' } }, .05);
  // Single plank medieval door recessed slightly inside the frame (x = 2.0)
  plankLeaf(c, 2.0, -22, 22, 2, 86, 5, -1, leafT, 11, false);
  return c;
}

// 2. Wall-building closed shuttered window (24 x 30 opening, framed to 34 x 40, back at x = 0)
function shutterWinShape() {
  const c = new Lump(), frameT = [.68, .52, .38], leafT = [.54, .38, .26];
  // Molded timber window casing, projecting sill & drip lintel
  c.put(oak([2.2, -18.5, -17.5], [2.2, 18.5, -17.5], 4.6, 7.2, { seed: 2, tint: frameT, round: .5 }));
  c.put(oak([2.2, -18.5, 17.5], [2.2, 18.5, 17.5], 5.0, 6.2, { seed: 3, tint: frameT, round: .5 }));
  for (const s of [-1, 1]) c.put(oak([1.8, s * 14.5, -16], [1.8, s * 14.5, 16], 4.4, 5.2, { up: [1, 0, 0], seed: 5 + s, tint: frameT, round: .4 }));
  // Paired closed plank shutters with strap hinges & central iron latch bar
  plankLeaf(c, 2.6, -12.2, -.4, -15, 15, 2, -1, leafT, 31, false);
  plankLeaf(c, 2.6, .4, 12.2, -15, 15, 2, 1, leafT, 35, false);
  c.put({ ...stick([4.1, -3.5, 0], [4.1, 3.5, 0], .65, .65), tag: { stuff: 'iron' } }, .04);
  return c;
}

// 3. Wall-building open lit leaded window with open shutters (24 x 30 glass, shutters at ±20, back at x = 0)
function openWinShape() {
  const c = new Lump(), frameT = [.68, .52, .38], leafT = [.54, .38, .26];
  c.put(oak([2.2, -18.5, -17.5], [2.2, 18.5, -17.5], 4.6, 7.4, { seed: 2, tint: frameT, round: .5 }));
  c.put(oak([2.2, -18.5, 17.5], [2.2, 18.5, 17.5], 5.0, 6.4, { seed: 3, tint: frameT, round: .5 }));
  for (const s of [-1, 1]) c.put(oak([1.8, s * 14.5, -16], [1.8, s * 14.5, 16], 4.4, 5.2, { up: [1, 0, 0], seed: 5 + s, tint: frameT, round: .4 }));
  // Recessed warm candlelit leaded-diamond window glass + central wood mullion/transom
  c.put({ ...brick([1.1, 0, 0], [.55, 12.4, 15.2], .05), tag: { stuff: 'warmglass' } }, .02);
  c.put(oak([1.8, 0, -15], [1.8, 0, 15], 1.8, 2.0, { up: [1, 0, 0], seed: 9, tint: frameT }), .04);
  c.put(oak([1.8, -12.4, 0], [1.8, 12.4, 0], 1.8, 2.0, { up: [1, 0, 0], seed: 10, tint: frameT }), .04);
  // Open shutters folded back flat against the outer wall beside the frame
  plankLeaf(c, 2.2, -28.2, -16.8, -15, 15, 2, 1, leafT, 41, false);
  plankLeaf(c, 2.2, 16.8, 28.2, -15, 15, 2, -1, leafT, 45, false);
  return c;
}

// 4. Closed village house double oak door (72 x 112 opening, framed to 86 x 120, back at x = 0)
function houseDoorShape() {
  const c = new Lump(), frameT = [.64, .48, .35], leafT = [.50, .35, .23];
  for (const s of [-1, 1]) c.put(oak([2.2, s * 39.5, 0], [2.2, s * 39.5, 113], 7.4, 6.8, { up: [1, 0, 0], seed: 3 + s, tint: frameT, round: .65 }));
  c.put(oak([2.6, -45.5, 116.5], [2.6, 45.5, 116.5], 9.2, 8.0, { up: [1, 0, 0], seed: 8, tint: frameT, round: .75 }));
  c.put({ ...brick([3.5, 0, 1.2], [6.5, 43, 1.3], .35), tag: { stuff: 'stone' } }, .05);
  plankLeaf(c, 1.8, -35.8, -.4, 2.2, 112, 4, -1, leafT, 51, false);
  plankLeaf(c, 1.8, .4, 35.8, 2.2, 112, 4, 1, leafT, 57, false);
  return c;
}

// 5. Tithe Barn massive double Z-braced barn doors (148 x 126, origin at z = 64 so coords stay within ±82!)
function barnDoorShape() {
  const c = new Lump(), frameT = [.62, .46, .34], leafT = [.54, .40, .28];
  for (const s of [-1, 1]) c.put(oak([2.4, s * 78, -64], [2.4, s * 78, 63], 8.2, 7.2, { up: [1, 0, 0], seed: 2 + s, tint: frameT, round: .7 }));
  c.put(oak([2.8, -84, 67], [2.8, 84, 67], 10.2, 8.4, { up: [1, 0, 0], seed: 6, tint: frameT, round: .8 }));
  plankLeaf(c, 1.8, -73.6, -.6, -62, 62, 6, -1, leafT, 61, false);
  plankLeaf(c, 1.8, .6, 73.6, -62, 62, 6, 1, leafT, 71, false);
  // Diagonal outer barn X/Z-braces & heavy wooden drop-bar across the middle
  for (const s of [-1, 1]) {
    c.put(oak([3.2, s * 70, -44], [3.2, s * 5, 44], 5.2, 1.5, { up: [1, 0, 0], seed: 80 + s, tint: shade(leafT, .84), round: .4 }), .05);
  }
  c.put(oak([4.4, -46, -2], [4.4, 46, -2], 5.4, 2.2, { up: [1, 0, 0], seed: 84, tint: frameT, round: .45 }), .06);
  for (const s of [-1, 1]) c.put({ ...brick([4.0, s * 36, -2], [2.2, 2.0, 4.4], .25), tag: { stuff: 'iron' } }, .04);
  return c;
}

// 6. Closed village house shuttered window (40 x 42 opening, framed to 50 x 52, centered at z = 0)
function shellWinShape() {
  const c = new Lump(), frameT = [.66, .50, .36], leafT = [.52, .36, .24];
  c.put(oak([2.4, -26.5, -23.5], [2.4, 26.5, -23.5], 5.4, 7.6, { seed: 2, tint: frameT, round: .55 }));
  c.put(oak([2.4, -26.5, 23.5], [2.4, 26.5, 23.5], 6.0, 6.8, { seed: 3, tint: frameT, round: .55 }));
  for (const s of [-1, 1]) c.put(oak([2.0, s * 22.5, -21], [2.0, s * 22.5, 21], 5.2, 5.8, { up: [1, 0, 0], seed: 5 + s, tint: frameT, round: .45 }));
  plankLeaf(c, 2.6, -19.8, -.4, -20.8, 20.8, 3, -1, leafT, 91, false);
  plankLeaf(c, 2.6, .4, 19.8, -20.8, 20.8, 3, 1, leafT, 96, false);
  c.put({ ...stick([4.2, -4.5, 0], [4.2, 4.5, 0], .7, .7), tag: { stuff: 'iron' } }, .04);
  return c;
}

// 7. Wayside Chapel pointed Gothic stone-mullioned lancet window (26 x 42 opening, centered at z = 0)
function chapelWinShape() {
  const c = new Lump();
  // Molded cut-stone surround with pointed Gothic arch hood
  c.of({ stuff: 'stone' });
  c.put(brick([2.6, 0, -23.5], [4.8, 17.5, 3.0], .45));
  for (const s of [-1, 1]) c.put(brick([2.2, s * 15.2, -2], [3.6, 2.8, 21], .4));
  const arch = curve([[2.4, -15.5, 16], [2.4, -12, 23.5], [2.4, 0, 29.2], [2.4, 12, 23.5], [2.4, 15.5, 16]], 12);
  c.chain(arch, Array(13).fill(2.4), .3);
  // Recessed dark leaded diamond stained-glass pane + central stone tracery mullion
  const archIn = flatShape([[-12.6, -21], [12.6, -21], [12.6, 15], [9, 22], [0, 26.8], [-9, 22], [-12.6, 15]]);
  c.put({ c: [1.0, 0, 2], r: 28, tag: { stuff: 'chapelglass' }, f: (x, y, z) => Math.max(archIn(y, z), Math.abs(x - 1.0) - .45) * .9 }, .04);
  c.put({ ...stick([1.8, 0, -21], [1.8, 0, 25], 1.15, 1.15), tag: { stuff: 'stone' } }, .06);
  c.put({ ...hoop([1.8, 0, 17.5], [1, 0, 0], 4.2, .75), tag: { stuff: 'stone' } }, .06);
  return c;
}

// 8. Walk-in house open through-wall carved oak window frame + leaded lattice (44 x 46 opening, depth -16..+4)
function winFrameShape() {
  const c = new Lump(), t = [.70, .54, .38];
  // Outer & inner projecting lintel and sill spanning the 16"-thick wall (x = -17..+4.5)
  c.put(oak([-6.5, -26, 25.5], [-6.5, 26, 25.5], 21.5, 6.2, { seed: 2, tint: t, round: .55 }));
  c.put(oak([-6.5, -26.5, -25.0], [-6.5, 26.5, -25.0], 23.0, 4.6, { seed: 3, tint: t, round: .5 }));
  // Deep side jamb linings + central vertical oak mullion & cross transom
  for (const s of [-1, 1]) c.put(oak([-6.8, s * 21.2, -23], [-6.8, s * 21.2, 23], 18.5, 3.6, { up: [0, 1, 0], seed: 5 + s, tint: t, round: .4 }));
  c.put(oak([-8, 0, -23], [-8, 0, 23], 3.4, 3.0, { up: [1, 0, 0], seed: 8, tint: t, round: .35 }));
  c.put(oak([-8, -20.5, 2], [-8, 20.5, 2], 3.0, 2.6, { up: [1, 0, 0], seed: 9, tint: t, round: .35 }));
  // Open dark iron leaded casement bars (transparent open panes so players see & shoot cleanly!)
  c.of({ stuff: 'iron' });
  for (const y of [-14, -7, 7, 14]) c.put(stick([-8, y, -22.5], [-8, y, 22.5], .42, .42), .03);
  for (const z of [-14, -6, 10, 17]) c.put(stick([-8, -20, z], [-8, 20, z], .42, .42), .03);
  return c;
}

// 9. Single open plank window shutter leaf (22 x 46, mounted flush against outer wall at x = 0..2.6)
function shutterLeafShape() {
  const c = new Lump(), leafT = [.52, .36, .24];
  plankLeaf(c, 1.4, -10.8, 10.8, -23, 23, 3, -1, leafT, 105, false);
  return c;
}

// 10-13. Swinging buyable door leaves (origin EXACTLY on vertical hinge pin x=0, y=0!)
function swingLeafShape(leftSide, wide = 55.2, high = 114.2) {
  const c = new Lump(), leafT = [.50, .35, .23];
  const y1 = leftSide ? .5 : -wide, y2 = leftSide ? wide : -.5;
  plankLeaf(c, 0, y1, y2, 1.2, high, wide > 60 ? 6 : 5, leftSide ? -1 : 1, leafT, leftSide ? 111 : 121, true);
  // Heavy forged iron hinge barrel sleeves right on the origin axis (x=0, y=0)
  c.of({ stuff: 'iron' });
  for (const hz of [high * .18, high * .82]) c.put(stick([.8, 0, hz - 3.6], [.8, 0, hz + 3.6], 1.15, 1.15), .06);
  return c;
}

const PROPS10 = {
  walldoor: () => ({ door: { clay: wallDoorShape(), box: [-1, -33, -.5, 8.5, 33, 96], step: .52, want: 4200, dense: .75 } }),
  winshutter: () => ({ win: { clay: shutterWinShape(), box: [-1, -21, -22, 7.5, 21, 22], step: .36, want: 2600, dense: .92 } }),
  winopen: () => ({ win: { clay: openWinShape(), box: [-1, -31, -22, 7.5, 31, 22], step: .38, want: 3400, dense: .9 } }),
  housedoor: () => ({ door: { clay: houseDoorShape(), box: [-1, -48, -.5, 9, 48, 123], step: .58, want: 5200, dense: .68 } }),
  barndoor: () => ({ door: { clay: barnDoorShape(), box: [-1, -86, -66, 9, 86, 74], step: .74, want: 6200, dense: .62 } }),
  shellwin: () => ({ win: { clay: shellWinShape(), box: [-1, -29, -28, 7.5, 29, 28], step: .42, want: 3000, dense: .85 } }),
  chapelwin: () => ({ win: { clay: chapelWinShape(), box: [-1, -19, -27, 7.5, 19, 32], step: .38, want: 3000, dense: .9 } }),
  winframe: () => ({ frame: { clay: winFrameShape(), box: [-19, -28, -28, 6.5, 28, 30], step: .46, want: 3800, dense: .78 } }),
  shutter: () => ({ leaf: { clay: shutterLeafShape(), box: [-1, -13, -25, 5.5, 13, 25], step: .34, want: 1800, dense: .95 } }),
  doorleafl: () => ({ leaf: { clay: swingLeafShape(true, 55.2, 114.2), box: [-4.5, -2, -.5, 5, 57, 116], step: .54, want: 4200, dense: .72 } }),
  doorleafr: () => ({ leaf: { clay: swingLeafShape(false, 55.2, 114.2), box: [-4.5, -57, -.5, 5, 2, 116], step: .54, want: 4200, dense: .72 } }),
  walkleafl: () => ({ leaf: { clay: swingLeafShape(true, 63.2, 110.2), box: [-4.5, -2, -.5, 5, 65, 112], step: .56, want: 4400, dense: .70 } }),
  walkleafr: () => ({ leaf: { clay: swingLeafShape(false, 63.2, 110.2), box: [-4.5, -65, -.5, 5, 2, 112], step: .56, want: 4400, dense: .70 } }),
};

Object.assign(ROOM_LOOKS, {
  warmglass(t, e) {
    // Leaded diamond quarry panes lit warmly from inside a medieval house
    const a = (e.y + e.z) * .36, b = (e.y - e.z) * .36;
    const lead = Math.min(Math.abs(((a % 1) + 1) % 1 - .5), Math.abs(((b % 1) + 1) % 1 - .5));
    const cell = hash(Math.floor(a), Math.floor(b), 7);
    const glow = clamp(.68 + .25 * cell + .15 * e.mid - .015 * Math.hypot(e.y, e.z));
    let c = tone([.58, .30, .09], [.96, .70, .28], glow);
    c = tone(c, [.08, .08, .09], ramp(.09, .03, lead) * .94);
    return [c, [ramp(.1, .02, lead) * .25, e.small * .08], .85];
  },
  chapelglass(t, e) {
    // Aged leaded medieval chapel glass: muted amber, crimson, and slate-blue diamond quarries
    const a = (e.y + e.z) * .34, b = (e.y - e.z) * .34;
    const lead = Math.min(Math.abs(((a % 1) + 1) % 1 - .5), Math.abs(((b % 1) + 1) % 1 - .5));
    const k = ((Math.floor(a) * 3 + Math.floor(b) * 7) % 4 + 4) % 4;
    const hues = [[.22, .26, .34], [.44, .30, .14], [.36, .11, .10], [.18, .25, .20]];
    let c = tone(shade(hues[k], .6), lift(hues[k], .35), clamp(.5 + .35 * e.mid + .2 * e.small));
    c = tone(c, [.07, .07, .08], ramp(.09, .03, lead) * .95);
    return [c, [ramp(.1, .02, lead) * .24, e.grain * .06], .56];
  },
});
Object.assign(ATLAS_SETS, { props10: PROPS10 }); Object.assign(ALL_PROPS, PROPS10);
