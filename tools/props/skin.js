// High-detail procedural medieval materials & crisp normal bump for Castle Zvonov's props.
// Uses helpers from tools/statue/clay.js and tools/statue/bake.js (noise, ramp, clamp, mix, dot, tone, flatShape).

const BELL_SIL = flatShape([
  [-5.2, -5.8], [5.2, -5.8], [4.1, -3.6], [3.0, 2.5], [1.7, 5.2], [0.8, 5.8],
  [-0.8, 5.8], [-1.7, 5.2], [-3.0, 2.5], [-4.1, -3.6]
]);
const ESCUTCHEON = flatShape([
  [0, -14.5], [7.8, -8.5], [11.8, 1.5], [12.0, 13.5], [0, 14.2], [-12.0, 13.5], [-11.8, 1.5], [-7.8, -8.5]
]);

function bellMark(y, z, cy, cz, sc) {
  const u = (y - cy) / sc, v = (z - cz) / sc;
  const body = BELL_SIL(u, v);
  const clapper = Math.hypot(u, v + 6.7) - 1.25;
  const crown = Math.max(Math.abs(u) - 0.9, Math.abs(v - 6.7) - 1.1);
  return Math.min(body, clapper, crown);
}

// Kingdom of Zvonov ornate medieval cross flory (flared trefoil ends)
function crossFlory(u, v, sc) {
  const x = u / sc, y = v / sc;
  const armV = Math.max(Math.abs(x) - (1.45 + .07 * y * y), Math.abs(y) - 9.5);
  const armH = Math.max(Math.abs(y) - (1.45 + .07 * x * x), Math.abs(x) - 8.2);
  let d = Math.min(armV, armH);
  // Trefoil tips on all 4 arms
  for (const [cx, cy, r] of [
    [0, 10.6, 1.85], [-1.9, 9.5, 1.4], [1.9, 9.5, 1.4],
    [0, -10.6, 1.85], [-1.9, -9.5, 1.4], [1.9, -9.5, 1.4],
    [9.3, 0, 1.85], [8.2, -1.9, 1.4], [8.2, 1.9, 1.4],
    [-9.3, 0, 1.85], [-8.2, -1.9, 1.4], [-8.2, 1.9, 1.4],
  ]) d = Math.min(d, Math.hypot(x - cx, y - cy) - r);
  return d;
}

// Returns { c: [r, g, b], bump: [bx, by] }
function propColour(tag, p, n, sky, near, wide, edge, uv) {
  const t = tag || { stuff: 'wood' };
  const [x, y, z] = p;
  const seed = t.seed || 1;
  const big = noise(x * .08 + seed * 3.1, y * .08, z * .08);
  const mid = noise(x * .34 + 7 + seed, y * .34, z * .34);
  const small = noise(x * 1.65, y * 1.65 + seed, z * 1.65);
  const grain = noise(x * 5.8, y * 5.8, z * 5.8);
  const dark = 1 - clamp(wide * .55 + near * .45);
  const streak = noise(x * .72 + 3, y * .72, z * .038) * .6 + noise(x * 2.0, y * 2.0, z * .07 + 9) * .4;

  let c = [.5, .5, .5], bump = [0, 0], litMin = .40;

  switch (t.stuff) {
    case 'wood': {
      // High-contrast visible medieval oak wood grain: cathedral rings, fibers, knots, checks & weathered edges
      const F = (seed >= 5 && seed <= 7 && !t.dry && Math.abs(n[1]) > .7) ? [[1, 0, 0], [0, 0, 1], [0, 1, 0]] : (t.F || [[1, 0, 0], [0, 1, 0], [0, 0, 1]]);
      const s = dot(p, F[0]), u = dot(p, F[1]), v = dot(p, F[2]);
      const tint = hash(seed * 13 | 0, 7, 3);
      const darkGrain = tone([.14, .095, .06], [.21, .15, .10], tint);
      const midOak = tone([.29, .21, .135], [.39, .29, .19], hash(seed * 29 | 0, 11, 5));
      const paleSap = tone([.44, .35, .24], [.52, .43, .31], hash(seed * 43 | 0, 3, 17));
      // Cathedral grain rings + occasional wood knots
      const ks = ((s * .045 + seed * 1.37) % 1 + 1) % 1 - .5;
      const ku = ((u * .14 + seed * .71) % 1 + 1) % 1 - .5;
      const knotD = Math.hypot(ks * 2.2, ku * 1.4);
      const knotPull = Math.exp(-knotD * knotD * 14) * 2.6;
      const warp = 3.2 * noise(s * .045 + seed * 2, u * .28, v * .28) + 1.1 * noise(s * .14, u * .85, v * .85) + knotPull;
      const ringPhase = (u * 2.2 + v * .65 + warp) * 1.35;
      const rings = Math.pow(Math.sin(ringPhase) * .5 + .5, 1.35);
      const ringSlope = Math.cos(ringPhase);
      const fib = noise(s * .11 + seed * 5, u * 5.2, v * 5.2);
      const fineFib = noise(s * .28 + seed * 9, u * 13.5, v * 13.5);
      const pore = ramp(.55, .88, noise(s * .22 + seed * 13, u * 9.5, v * 9.5));
      const crack = ramp(.66, .90, noise(s * .06 + seed * 11, u * 3.4, v * 3.4));
      // Horizontal plank stave seams on strongbox (seed 5..7)
      let staveSeam = 0;
      if (seed >= 5 && seed <= 7 && !t.dry) {
        const st = ((z + 20) % 3.2);
        staveSeam = ramp(.22, .03, Math.min(st, 3.2 - st));
      }
      c = tone(darkGrain, midOak, clamp(rings * .78 + .22 * fib));
      c = tone(c, paleSap, ramp(.55, .95, rings + .25 * fib + .15 * big) * .52);
      c = tone(c, [.09, .06, .035], clamp(Math.exp(-knotD * knotD * 34) * .72 + pore * .38 + crack * .72 + staveSeam * .75));
      c = c.map(q => q * (.94 + .12 * fineFib));
      c = tone(c, [.54, .47, .37], .52 * ramp(.34, .82, edge + .24 * small)); // bleached splintered bevels
      c = tone(c, [.10, .075, .055], clamp(dark * 1.15));                     // crevices & joints
      const damp = seed >= 10 && !t.dry ? ramp(14, 0, z) * (.55 + .45 * mid) : 0;
      c = tone(c, [.13, .12, .09], damp * .62);                               // damp base on outdoor posts/counters
      c = tone(c, [.17, .23, .10], (seed >= 10 && !t.dry ? ramp(10, 0, z) : 0) * ramp(.1, .65, big + .3 * mid) * .42);
      bump = [
        fib * .22 + fineFib * .14 - pore * .18,
        ringSlope * .20 - crack * .34 - staveSeam * .28
      ];
      if (t.tint) c = c.map((q, i) => q * t.tint[i]);   // stained and waxed, for furniture that stands indoors
      break;
    }

    case 'sack': {
      const arm = Math.abs(y) > 9.5 && z > 41 && z < 54;
      const uW = arm ? y * 1.25 : Math.atan2(y, x) * 10.2 + (x * .15);
      const vW = arm ? Math.atan2(z - 47.6, x) * 4.8 : z * 1.25;
      const w1 = Math.sin(uW * 5.6 + .45 * mid);
      const w2 = Math.sin(vW * 5.6 + .45 * small);
      const weave = w1 * w2;
      c = tone([.45, .38, .27], [.61, .53, .39], .5 + .45 * big + .2 * mid);
      c = c.map(q => q * (.91 + .12 * weave + .06 * grain));
      c = tone(c, [.31, .24, .16], .44 * ramp(.05, .75, streak + .3 * mid));
      c = tone(c, [.68, .61, .48], .36 * ramp(.4, .85, edge + .2 * small));
      if (t.patch) {
        const [m, pa, pb] = t.patch;
        if (x > 2 && Math.abs(y - m[1]) < pa + .2 && Math.abs(z - m[2]) < pb + .2) {
          const pw = Math.sin((y + z * .25) * 6.8) * Math.sin((z - y * .25) * 6.8);
          c = tone([.33, .26, .18], [.45, .36, .26], .5 + .4 * small);
          c = c.map(q => q * (.92 + .12 * pw));
        }
      }
      if (t.mark === 'bell' && x > 3 && z > 27 && z < 51 && Math.abs(y) < 10) {
        const dBell = bellMark(y * .8, z, 0, 41.2, 1.08);
        const flake = ramp(.15, .72, .55 * mid + .45 * small + .3 * grain);
        const on = ramp(.3, -.3, dBell + .35 * small) * (1 - .42 * flake);
        if (on > .01) c = tone(c, [.46, .09, .07], on * .9);
      }
      if (t.mark === 'cut' && x > 3) {
        for (const [cy, cz] of [[-4, 44], [3.5, 40.5], [-1.5, 24]]) {
          const distCut = Math.hypot((y - cy) * .8, (z - cz) * .6);
          c = tone(c, [.18, .13, .09], ramp(4.5, 1.0, distCut) * .48);
        }
      }
      if (t.mark === 'dust' && x > 1 && z > -29 && z < -15) {
        const scuff = ramp(8, 1.5, Math.hypot(y * .9, z + 22.5)) * ramp(-.2, .6, mid + .4 * small);
        c = tone(c, [.68, .64, .56], scuff * .55);
      }
      if (t.face !== undefined && x > 1.8) {
        const ez = t.face + 8.7;
        for (const sy of [-1, 1]) {
          const dy = y - sy * 2.25, dz = z - ez;
          const xStroke = Math.min(
            Math.abs(dy - dz * .92) + Math.max(0, Math.abs(dy + dz) - 2.3),
            Math.abs(dy + dz * .92) + Math.max(0, Math.abs(dy - dz) - 2.3)
          );
          const smudge = ramp(.62, .18, xStroke + .18 * small);
          const hollow = ramp(2.1, .6, Math.hypot(dy, dz)) * .22;
          c = tone(c, [.09, .08, .07], clamp(smudge * .85 + hollow));
        }
      }
      c = tone(c, [.16, .13, .09], clamp(dark * 1.25));
      if (z > 12 && z < 23) c = tone(c, [.24, .19, .13], ramp(22, 15.5, z) * .5);
      bump = [w1 * .22 + small * .06, w2 * .22 + grain * .06];
      break;
    }

    case 'rope': {
      const fib = noise(x * 8.2, y * 8.2, z * 8.2);
      c = tone([.48, .41, .29], [.64, .56, .41], .5 + .4 * mid + .25 * small);
      c = c.map(q => q * (.90 + .14 * fib));
      c = tone(c, [.72, .65, .50], .32 * ramp(.4, .85, edge));
      c = tone(c, [.17, .13, .08], clamp(dark * 1.45));
      bump = [fib * .24, small * .16];
      break;
    }

    case 'thread': {
      c = tone([.14, .10, .075], [.22, .17, .125], .5 + .4 * small);
      c = tone(c, [.07, .055, .045], clamp(dark * 1.1));
      bump = [grain * .08, small * .08];
      break;
    }

    case 'steel':
    case 'iron': {
      const isSteel = t.stuff === 'steel';
      const ham = noise(x * 2.3, y * 2.3, z * 2.3);
      c = isSteel ? tone([.33, .34, .36], [.48, .49, .51], .5 + .45 * ham + .2 * small)
                  : tone([.19, .20, .21], [.31, .31, .32], .5 + .45 * ham + .2 * small);
      c = tone(c, isSteel ? [.64, .65, .67] : [.46, .46, .47], .58 * ramp(.35, .82, edge + .25 * small));
      const rust = ramp(.15, .72, .55 * mid + .45 * streak + .35 * small + .35 * dark);
      c = tone(c, tone([.32, .16, .08], [.22, .11, .06], .5 + .5 * grain), rust * (isSteel ? .65 : .78));
      c = tone(c, [.08, .07, .07], clamp(dark * 1.1));
      bump = [ham * .16 + grain * .07, small * .12];
      break;
    }

    case 'brass': {
      c = tone([.44, .32, .14], [.63, .48, .22], .5 + .45 * mid + .2 * small);
      c = tone(c, [.74, .60, .32], .48 * ramp(.4, .85, edge + .2 * small));
      c = tone(c, [.19, .13, .065], clamp(dark * 1.45 + .25 * ramp(.1, .75, small + .3 * mid)));
      const verd = ramp(.2, .68, streak + .35 * mid) * clamp(dark * .7 + .35);
      c = tone(c, [.21, .32, .24], verd * .52);
      bump = [small * .10, grain * .07];
      break;
    }

    case 'tin': {
      c = tone([.38, .40, .42], [.57, .59, .60], .5 + .45 * mid + .25 * small);
      c = tone(c, [.68, .70, .72], .44 * ramp(.4, .85, edge));
      c = tone(c, [.17, .18, .19], clamp(dark * 1.35 + .28 * ramp(.1, .8, big + .4 * small)));
      bump = [small * .11, grain * .07];
      break;
    }

    case 'leather': {
      const peb = noise(x * 9.5, y * 9.5, z * 9.5);
      c = tone([.16, .095, .06], [.29, .18, .11], .5 + .45 * mid + .22 * peb);
      c = tone(c, [.44, .30, .18], .52 * ramp(.35, .82, edge + .2 * small));
      c = tone(c, [.07, .045, .03], clamp(dark * 1.35));
      bump = [peb * .16, small * .10];
      break;
    }

    case 'bone':
    case 'tooth': {
      const isTooth = t.stuff === 'tooth';
      const pore = noise(x * 6.5, y * 6.5, z * 6.5);
      c = isTooth ? tone([.64, .58, .42], [.78, .73, .56], .5 + .4 * small)
                  : tone([.58, .52, .39], [.74, .69, .55], .5 + .45 * big + .2 * mid);
      c = c.map(q => q * (.95 + .07 * pore));
      c = tone(c, [.79, .75, .64], .35 * ramp(.4, .88, edge));
      c = tone(c, [.24, .18, .12], clamp(dark * (isTooth ? 1.3 : 1.75) + .25 * ramp(.2, .8, mid + .4 * small)));
      if (t.old) {  // he's been lying here a while
        c = tone(c.map(q => q * .8), [.36, .26, .15], clamp(.62 * ramp(-.1, .6, big + .5 * mid + .35 * small) + .4 * ramp(.1, -.7, n[2])));
        c = tone(c, [.10, .065, .04], clamp(dark * 1.5 + .6 * ramp(.07, .02, Math.abs(noise(x * .7 + 5, y * .7, z * .7)))));
      }
      litMin = t.old ? .34 : .46;
      bump = [pore * .10, small * .07];
      break;
    }

    case 'wool': {
      const tw = Math.sin((x + y + z) * 8.2) * .5 + Math.sin((x - y + z) * 8.2) * .5;
      c = tone([.16, .14, .13], [.25, .21, .19], .5 + .45 * big + .2 * mid);
      c = c.map(q => q * (.92 + .10 * tw + .05 * grain));
      c = tone(c, [.33, .29, .25], .34 * ramp(.35, .85, edge) + .2 * ramp(.3, .85, n[2]) * ramp(40, 54, z));
      c = tone(c, [.09, .08, .07], clamp(dark * 1.35 + ramp(20, 6, z) * .55));
      bump = [tw * .16, grain * .10];
      break;
    }

    case 'felt': {
      const fuzz = noise(x * 8.5, y * 8.5, z * 8.5);
      c = tone([.39, .085, .075], [.55, .14, .11], .5 + .4 * big + .25 * mid);
      c = c.map(q => q * (.92 + .10 * fuzz));
      c = tone(c, [.62, .22, .16], .32 * ramp(.4, .85, edge + .2 * n[2]));
      c = tone(c, [.20, .05, .045], clamp(dark * 1.2 + ramp(1.4, 0, Math.abs(z - 1.6)) * .38));
      bump = [fuzz * .12, small * .09];
      break;
    }

    case 'pot': {
      const ring = Math.sin(z * 9.5 + .4 * mid);
      c = tone([.30, .16, .10], [.43, .24, .15], .5 + .4 * mid + .18 * ring);
      c = tone(c, [.10, .08, .07], clamp(dark * 1.1 + ramp(1.2, 0, z) * .5 + .35 * ramp(.2, .8, big)));
      bump = [grain * .08, ring * .11];
      break;
    }

    case 'glaze': {
      // Kiln-fired medieval salt-glazed stoneware jug
      const wheel = Math.sin(z * 6.8 + .35 * mid);
      const blush = ramp(-.2, .75, n[0] * .6 + big * .6);
      c = tone([.26, .15, .095], [.43, .27, .155], clamp(blush * .65 + .35 * ramp(2, 10, z)));
      c = c.map(q => q * (.94 + .08 * wheel + .05 * small));
      c = tone(c, [.12, .08, .06], clamp(dark * 1.35 + ramp(1.5, 0, z) * .45));
      bump = [grain * .07, wheel * .12];
      break;
    }

    case 'crust': {
      const flk = noise(x * 3.8, y * 3.8, z * 3.8);
      const r = Math.hypot(x, y);
      const brown = ramp(3.6, 5.5, z) * .55 + ramp(5.1, 6.4, r) * .6 + .3 * mid;
      c = tone([.64, .44, .19], [.41, .22, .085], clamp(brown));
      c = tone(c, [.72, .53, .26], .3 * ramp(.4, .88, edge) * (1 - brown * .4));
      c = tone(c, [.15, .07, .04], clamp(dark * 1.65));
      bump = [flk * .18 + grain * .08, small * .15];
      break;
    }

    case 'loaf': {
      const crk = noise(x * 2.8, y * 2.8, z * 2.8);
      const topBake = ramp(1.8, 4.6, z);
      const score = ramp(.65, .35, near); // pale inner crumb revealed inside score cuts
      c = tone([.58, .38, .17], [.34, .18, .075], clamp(topBake * .75 + .25 * mid));
      const flour = ramp(.35, .82, n[2] * .75 + .45 * mid + .25 * small) * (1 - score);
      c = tone(c, [.78, .74, .63], flour * .48);
      c = tone(c, [.72, .58, .34], score * .78);
      c = tone(c, [.16, .09, .04], clamp(dark * 1.1));
      bump = [crk * .18 + grain * .09, small * .14];
      break;
    }

    case 'cabbage': {
      // Tight layered inner head of a Bohemian Savoy cabbage
      const a = Math.atan2(y, x);
      const leafRib = Math.abs(Math.sin(a * 4 + z * .55 + .6 * mid));
      const vein = ramp(.86, .98, Math.sin(a * 12 + z * 1.8 + 1.5 * small) * .5 + .5);
      const crink = noise(x * 2.6, y * 2.6, z * 2.6);
      c = tone([.17, .35, .11], [.36, .55, .21], .5 + .35 * big + .25 * leafRib);
      c = tone(c, [.58, .70, .37], clamp(vein * .55 + ramp(.45, .88, edge) * .45 + ramp(5.8, 8.2, z) * .28));
      c = tone(c, [.10, .20, .06], clamp(dark * 1.25));
      litMin = .46;
      bump = [crink * .20 + vein * .15, small * .16];
      break;
    }

    case 'stem': {
      c = tone([.60, .66, .42], [.74, .78, .56], .5 + .4 * small);
      c = tone(c, [.32, .35, .20], clamp(dark * 1.1));
      bump = [grain * .10, small * .08];
      break;
    }

    case 'herbs': {
      // Hanging bundle of dried sage, rosemary & lavender herbs
      const a = Math.atan2(y, x);
      const stalk = Math.sin(a * 15 + z * .35 + 1.4 * mid);
      const leaf = noise(x * 2.8, y * 2.8, z * 2.2);
      const dry = ramp(13.5, 4, z);
      c = tone([.22, .30, .14], [.36, .44, .21], .5 + .4 * leaf + .2 * stalk);
      c = tone(c, [.42, .37, .23], ramp(.2, .8, big + .3 * mid) * (1 - dry * .55) * .62); // woody dry stems near tie
      const blossom = ramp(.55, .85, noise(x * 2.1 + 19, y * 2.1, z * 2.1)) * ramp(9, 1, z);
      c = tone(c, [.36, .27, .42], blossom * .48);                                         // hints of dried lavender
      c = tone(c, [.10, .13, .06], clamp(dark * 1.35));
      bump = [stalk * .22 + small * .10, leaf * .18];
      break;
    }

    case 'pigeon': {
      // Bohemian rock dove: slate grey, charcoal wing bars, iridescent neck sheen
      const feather = Math.sin(x * 5.2 + z * 3.8 + .9 * small);
      const neck = ramp(4.6, 6.2, z) * ramp(7.4, 6.4, z) * ramp(1.2, 2.8, x);
      const wingBar = ramp(.65, .2, Math.abs(x + 1.6)) * ramp(1.4, 2.2, Math.abs(y)) * ramp(2.4, 4.8, z);
      const wingBar2 = ramp(.55, .15, Math.abs(x + 3.1)) * ramp(1.2, 2.0, Math.abs(y)) * ramp(2.2, 4.6, z);
      const tailDark = ramp(-3.5, -6.5, x);
      c = tone([.35, .38, .42], [.50, .53, .56], .5 + .4 * big + .15 * feather);
      c = tone(c, tone([.19, .36, .27], [.34, .22, .35], .5 + .5 * n[1]), neck * .78);
      c = tone(c, [.12, .13, .15], clamp(wingBar * .82 + wingBar2 * .75 + tailDark * .75));
      // Glossy dark eyes with subtle natural amber iris
      for (const sy of [-1, 1]) {
        const dEye = Math.hypot(x - 4.45, y - sy * 1.05, z - 8.05);
        if (dEye < .32) c = tone([.04, .04, .04], [.68, .40, .10], ramp(.16, .27, dEye));
      }
      c = tone(c, [.16, .17, .19], clamp(dark * 1.1));
      litMin = .46;
      bump = [feather * .12 + grain * .06, small * .08];
      break;
    }

    case 'beak': {
      c = tone([.22, .20, .19], [.36, .33, .30], ramp(5.8, 4.8, x));
      bump = [grain * .05, small * .05];
      break;
    }

    case 'feet': {
      c = tone([.44, .24, .22], [.32, .17, .16], .5 + .4 * small);
      bump = [small * .10, grain * .08];
      break;
    }

    case 'shingle': {
      // Weathered hand-split oak roof shingles with overlapping courses, grain & green moss
      const row = Math.floor((z + y * .15) / 4.2);
      const fracR = ((z + y * .15) / 4.2) - row;
      const col = Math.floor((y + (row % 2) * 2.5) / 5.2);
      const fracC = ((y + (row % 2) * 2.5) / 5.2) - col;
      const id = hash(col * 17 + row * 31, seed, 5);
      const edgeR = ramp(.14, .02, fracR);
      const edgeC = ramp(.10, .02, Math.min(fracC, 1 - fracC));
      const gr = noise(x * 3.5, y * 1.4, z * 4.5);
      c = tone([.19, .15, .11], [.33, .26, .19], .45 * id + .35 * big + .2 * gr);
      c = tone(c, [.09, .07, .05], clamp(edgeR * .75 + edgeC * .55 + dark * 1.1));
      const moss = ramp(.22, .75, big + .45 * mid) * ramp(.1, .8, n[2]);
      c = tone(c, [.18, .26, .10], moss * .58);
      bump = [edgeC * .22 + gr * .14, edgeR * .30 + small * .10];
      break;
    }

    case 'stripewood': {
      // Weathered hand-painted red & cream toll pole stripes peeling over rough dark oak grain
      const p0 = t.p0 || [0, 0, 0], dir = t.dir || [0, 1, 0];
      const along = (x - p0[0]) * dir[0] + (y - p0[1]) * dir[1] + (z - p0[2]) * dir[2];
      const band = Math.floor(along / 14.5);
      const isRed = (band & 1) === 0;
      const grainW = noise(along * .15, x * 4.5, y * 4.5);
      const peel = ramp(.48, .82, .55 * mid + .45 * small + .35 * edge);
      const rawWood = tone([.22, .15, .09], [.38, .28, .18], .5 + .4 * grainW);
      const paint = isRed ? tone([.42, .08, .065], [.55, .13, .095], .5 + .4 * big)
                          : tone([.62, .57, .46], [.74, .69, .57], .5 + .4 * big);
      c = tone(paint, rawWood, clamp(peel * .82));
      c = tone(c, [.14, .11, .08], clamp(dark * 1.2 + .22 * ramp(.1, .75, streak)));
      bump = [grainW * .20 + peel * .12, small * .12];
      break;
    }

    case 'stone': {
      // Hand-chiseled mossy castle limestone counterweight
      const grit = noise(x * 3.8, y * 3.8, z * 3.8);
      c = tone([.32, .31, .29], [.49, .47, .43], .5 + .4 * big + .25 * mid);
      c = c.map(q => q * (.92 + .12 * grit));
      c = tone(c, [.58, .56, .51], .32 * ramp(.4, .88, edge));
      c = tone(c, [.18, .25, .11], ramp(.15, .7, big + .4 * mid) * ramp(.1, .8, n[2]) * .5);
      c = tone(c, [.14, .13, .12], clamp(dark * 1.2));
      bump = [grit * .18 + small * .12, mid * .14];
      break;
    }

    case 'soil': {
      // Dark damp garden loam with pebbles & mossy flecks
      const clump = noise(x * 2.2, y * 2.2, z * 2.2);
      const peb = ramp(.72, .88, noise(x * 4.5 + 9, y * 4.5, z * 4.5));
      c = tone([.13, .10, .07], [.24, .19, .13], .5 + .4 * clump + .25 * mid);
      c = tone(c, [.44, .41, .36], peb * .65);
      c = tone(c, [.19, .27, .11], ramp(.35, .8, big + .3 * small) * .38);
      c = tone(c, [.07, .055, .04], clamp(dark * 1.2));
      bump = [clump * .25 + peb * .20, small * .20];
      break;
    }

    case 'ivy': {
      // Creeping medieval castle ivy: overlapping dark forest-green & damp autumn leaves with pale veins
      const leafU = Math.sin(y * 3.8 + 1.8 * mid) * Math.sin(z * 3.8 + 1.8 * small);
      const vein = ramp(.72, .96, Math.abs(Math.sin(y * 7.5 + z * 4.2 + 2 * small)));
      const autumn = ramp(.42, .86, big + .45 * mid);
      c = tone([.11, .21, .08], [.24, .37, .13], .5 + .35 * leafU + .2 * small);
      c = tone(c, [.36, .27, .11], autumn * .42);                                 // dying autumn ivy leaves
      c = tone(c, [.42, .52, .24], vein * .32 + ramp(.45, .88, edge) * .28);
      c = tone(c, [.05, .09, .04], clamp(dark * 1.4));
      litMin = .44;
      bump = [leafU * .26 + small * .14, vein * .18 + grain * .10];
      break;
    }

    case 'ash': {
      // Grey wood ash & soot bed with glowing hot orange-red ember cracks in crevices
      const ashN = noise(x * 2.6, y * 2.6, z * 2.6);
      const glow = ramp(.58, .88, noise(x * 1.6 + 7, y * 1.6, z * 2.4)) * ramp(18, 4, Math.hypot(x, y));
      c = tone([.09, .085, .085], [.24, .23, .22], .5 + .4 * ashN + .25 * mid);
      c = tone(c, [.88, .28, .05], glow * .85);                                   // glowing smoldering embers!
      c = tone(c, [1.0, .62, .14], ramp(.75, .94, glow) * .9);
      litMin = glow > .35 ? .95 : .42;
      bump = [ashN * .22 + small * .12, grain * .14];
      break;
    }

    case 'char': {
      // Deeply charred alligator-cracked burnt timber with ember-glowing undersides
      const crack = Math.sin(x * 5.2 + y * 5.2 + 2.5 * mid) * Math.sin(z * 6.0 + 2 * small);
      const ember = ramp(9, 1.5, z) * ramp(.45, .85, noise(x * 1.9, y * 1.9, z * 2.5)) * ramp(22, 6, Math.hypot(x, y));
      c = tone([.05, .045, .045], [.13, .11, .10], .5 + .35 * crack + .25 * small);
      c = tone(c, [.24, .21, .19], .30 * ramp(.45, .88, edge));                   // ashy white char edges
      c = tone(c, [.92, .30, .05], ember * .9);
      litMin = ember > .3 ? .9 : .36;
      bump = [crack * .30 + small * .12, grain * .18];
      break;
    }

    case 'drape': {
      // Torn, smoke-stained heavy crimson medieval castle drapery
      const [u, v] = uv || [.5, .5];
      const wU = Math.sin(u * 260), wV = Math.sin(v * 320);
      c = tone([.34, .05, .05], [.48, .09, .075], .5 + .35 * big + .2 * mid);
      c = c.map(q => q * (.92 + .08 * wU * wV + .04 * grain));
      const goldTrim = ramp(.06, .01, Math.min(u, 1 - u)) * .85;
      c = tone(c, [.64, .48, .18], goldTrim);
      const scorch = clamp(ramp(.58, 1.0, v) * (.6 + .4 * mid) + ramp(.1, .75, streak) * .45);
      c = tone(c, [.10, .085, .08], scorch * .75);                                // soot & charred tattered hem
      litMin = .42;
      bump = [wU * .15, wV * .15];
      break;
    }

    case 'painted': {
      if (n[0] < -0.25) {
        const plank = Math.abs(((y + 13) % 6.5) - 3.25) > 3.05 ? 1 : 0;
        const gWood = noise(z * .16 + seed * 3, y * 4.5, x);
        const rings = Math.sin(y * 2.8 + 2.4 * noise(z * .06 + seed, y * .4, 1)) * .5 + .5;
        c = tone([.17, .11, .07], [.36, .26, .17], clamp(rings * .7 + .3 * gWood));
        c = tone(c, [.09, .06, .04], clamp(plank * .82 + dark));
        bump = [gWood * .20, plank * .22 + (rings - .5) * .14];
        break;
      }
      const fieldA = t.field === 'red' ? [.42, .075, .06] : [.11, .23, .10];
      const fieldB = t.field === 'red' ? [.56, .12, .085] : [.18, .33, .15];
      c = tone(fieldA, fieldB, .5 + .4 * big + .2 * mid);
      const seam = ramp(.35, .05, Math.min((y + 26) % 6.5, 6.5 - ((y + 26) % 6.5)));
      c = tone(c, c.map(v => v * .70), seam * .48);
      let charge = 0, chCol = [.74, .69, .57];
      if (t.sign === 'bell') {
        const dB = bellMark(y, z, 0, 21.5, 1.45);
        charge = ramp(.35, -.35, dB);
        const outline = ramp(.5, 0, Math.abs(dB)) * .45;
        chCol = tone([.68, .50, .17], [.78, .61, .24], .5 + .4 * mid);
        if (outline > .02) c = tone(c, [.12, .09, .06], outline);
      } else if (t.sign === 'band') {
        const dBand = Math.abs((z - 21.5) + y * .55) - 3.4;
        charge = ramp(.35, -.35, dBand);
        chCol = tone([.68, .63, .51], [.78, .73, .61], .5 + .4 * mid);
      } else if (t.sign === 'cross') {
        const vBar = Math.max(Math.abs(y) - 2.25, Math.abs(z - 20.5) - 12.2);
        const hBar = Math.max(Math.abs(z - 24.0) - 2.25, Math.abs(y) - 9.4);
        charge = ramp(.35, -.35, Math.min(vBar, hBar));
        chCol = tone([.68, .63, .51], [.78, .73, .61], .5 + .4 * mid);
      }
      if (charge > .01) c = tone(c, chCol, charge * .94);
      const rawWood = tone([.44, .34, .22], [.55, .44, .30], .5 + .4 * noise(z * .25, y * 4, seed));
      const slashChip = ramp(.82, .45, near);
      const flake = ramp(.58, .85, .5 * mid + .45 * small + .35 * edge);
      c = tone(c, rawWood, clamp(slashChip * .9 + flake * .55));
      c = tone(c, [.16, .13, .10], clamp(dark * 1.15 + ramp(11, 0, z) * .35 + .25 * ramp(.1, .75, streak)));
      bump = [noise(z * .25, y * 4.5, seed) * .16 + seam * .18, small * .09];
      break;
    }

    case 'banner': {
      // Heavy woven medieval tapestry banner with embroidered Kingdom of Zvonov coat of arms
      const [u, v] = uv || [.5, .5];
      const by = (u - .5) * 44; // -22..+22 across
      const zBot = -78 - 26 * Math.abs(u * 2 - 1) ** 1.08;
      const bz = -1.2 + v * (zBot + 1.2);
      const wU = Math.sin(by * 9.5), wV = Math.sin(bz * 9.5);
      const weave = wU * wV;
      const isRed = t.field === 'red';
      const fieldA = isRed ? [.38, .055, .05] : [.09, .21, .09];
      const fieldB = isRed ? [.50, .095, .075] : [.15, .30, .135];
      const gold = tone([.66, .49, .18], [.78, .62, .26], .5 + .4 * mid);
      const cream = tone([.70, .65, .53], [.79, .75, .64], .5 + .4 * small);
      c = tone(fieldA, fieldB, .5 + .35 * big + .2 * mid);
      // Subtle damask vertical sheen woven into cloth
      const damask = Math.sin(by * 1.15) * Math.sin(bz * 1.15) * .5 + .5;
      c = c.map(q => q * (.92 + .07 * weave + .05 * damask + .04 * grain));

      // Stitched border trim following vertical edges, top header, AND swallowtail V-cut bottom
      const distSide = 22 - Math.abs(by);
      const distBot = (bz - zBot) * .82;
      const distEdge = Math.min(distSide, distBot);
      const outerBand = ramp(.35, 0, Math.abs(distEdge - 2.3) - .95);
      const innerLine = ramp(.25, 0, Math.abs(distEdge - 4.2) - .32);
      const headerBand = ramp(.35, 0, Math.abs(bz + 7.2) - 1.35) * ramp(2.8, 3.8, distSide);
      let emb = 0;
      if (outerBand > .01) { c = tone(c, cream, outerBand * .88); emb = Math.max(emb, outerBand); }
      if (innerLine > .01 || headerBand > .01) { const k = Math.max(innerLine, headerBand); c = tone(c, gold, k * .92); emb = Math.max(emb, k); }

      // Embroidered Kingdom of Zvonov coat of arms centered at (by = 0, bz = -42)
      const cy = by, cz = bz + 42;
      if (t.sign === 'bell') {
        const dEsc = ESCUTCHEON(cy, cz);
        const shieldFill = ramp(.35, -.35, dEsc);
        const shieldRim = ramp(.4, 0, Math.abs(dEsc) - .85);
        if (shieldFill > .01) {
          c = tone(c, isRed ? [.14, .18, .12] : [.36, .06, .055], shieldFill * .92); // contrasting heraldic escutcheon
        }
        if (shieldRim > .01) { c = tone(c, gold, shieldRim * .95); emb = Math.max(emb, shieldRim); }
        // Golden Great Bell inside escutcheon
        const dBell = bellMark(cy, cz, 0, -1.2, 1.32);
        const onBell = ramp(.3, -.3, dBell);
        const bellOutline = ramp(.45, 0, Math.abs(dBell)) * .65;
        if (bellOutline > .02) c = tone(c, [.10, .07, .04], bellOutline);
        if (onBell > .01) { c = tone(c, gold, onBell * .96); emb = Math.max(emb, onBell); }
        // Medieval 3-pointed golden crown atop the escutcheon (cz = 15..22)
        const crBase = Math.max(Math.abs(cy) - 7.8, Math.abs(cz - 16.5) - 1.3);
        const crP1 = Math.max(Math.abs(cy) - (2.2 - (cz - 17.5) * .38), Math.abs(cz - 19.6) - 2.4);
        const crP2 = Math.max(Math.abs(Math.abs(cy) - 5.6) - (2.0 - (cz - 17.5) * .36), Math.abs(cz - 19.2) - 2.1);
        const onCrown = ramp(.3, -.3, Math.min(crBase, crP1, crP2));
        if (onCrown > .01) { c = tone(c, gold, onCrown * .96); emb = Math.max(emb, onCrown); }
        // Three crisp golden sound-wave rays flanking the escutcheon
        for (const sr of [-1, 1]) {
          for (const [zOff, ang] of [[-5.0, -.36], [0.5, 0], [6.0, .36]]) {
            const rx = (cy - sr * 12.8) * sr, rz = cz - zOff;
            const along = rx * Math.cos(ang) + rz * Math.sin(ang);
            const perp = Math.abs(-rx * Math.sin(ang) + rz * Math.cos(ang));
            const ray = ramp(.58, .16, perp) * ramp(0.0, .45, along) * ramp(3.6, 2.8, along);
            if (ray > .01) { c = tone(c, gold, ray * .92); emb = Math.max(emb, ray); }
          }
        }
      } else {
        // Ornate Bohemian cross flory with gold outline & central medallion
        const dCr = crossFlory(cy, cz, 1.35);
        const onCr = ramp(.35, -.35, dCr);
        const crEdge = ramp(.5, 0, Math.abs(dCr) - .35);
        if (crEdge > .01) { c = tone(c, gold, crEdge * .9); emb = Math.max(emb, crEdge); }
        if (onCr > .01) { c = tone(c, cream, onCr * .95); emb = Math.max(emb, onCr); }
        const med = ramp(.3, -.3, Math.hypot(cy, cz) - 3.0);
        if (med > .01) { c = tone(c, gold, med * .95); emb = Math.max(emb, med); }
      }
      // Subtle medieval age: smoke/rain streaks & darker frayed swallowtail bottom
      const hemWear = ramp(12, 0, distBot) * (.45 + .55 * mid);
      const rainStreak = ramp(.1, .75, streak) * .28;
      c = tone(c, [.15, .13, .10], clamp(hemWear * .48 + rainStreak));
      litMin = .46;
      bump = [wU * .14 + emb * .16 * Math.sin(by * 14), wV * .14 + emb * .12];
      break;
    }

    case 'flag': {
      // Wind-fluttered medieval pennant flag with stitched border & Zvonov bell emblem
      const [u, v] = uv || [.5, .5];
      const halfW = Math.max(.2, 9.4 * Math.pow(Math.max(0, 1 - v), .92));
      const fy = (u * 2 - 1) * halfW, fz = -v * 25.2;
      const wU = Math.sin(fy * 11), wV = Math.sin(fz * 11);
      const palettes = {
        red: [[.44, .07, .055], [.58, .12, .085], [.74, .58, .22]],
        gold: [[.62, .44, .13], [.76, .58, .20], [.44, .08, .06]],
        green: [[.11, .26, .11], [.19, .36, .16], [.74, .60, .24]],
        linen: [[.64, .59, .48], [.76, .72, .60], [.44, .08, .06]],
      };
      const [pA, pB, trimC] = palettes[t.hueName] || palettes.red;
      c = tone(pA, pB, .5 + .4 * big + .2 * mid);
      c = c.map(q => q * (.93 + .08 * wU * wV + .04 * grain));
      const distSide = halfW - Math.abs(fy);
      const border = ramp(.35, 0, Math.abs(distSide - 1.1) - .35) * ramp(.94, .82, v);
      const topHem = ramp(.35, 0, Math.abs(fz + 1.3) - .45);
      const emblem = ramp(.3, -.3, bellMark(fy, fz + 8.0, 0, 0, .58));
      const dec = Math.max(border, topHem, emblem);
      if (dec > .01) c = tone(c, trimC, dec * .92);
      c = tone(c, [.20, .17, .13], clamp(ramp(.72, 1.0, v) * .45 + .22 * ramp(.1, .75, streak)));
      litMin = .48;
      bump = [wU * .13 + dec * .10, wV * .13];
      break;
    }

    case 'stripes': {
      const [u, v] = uv || [.5, .5];
      const st = u * 8;
      const idx = Math.min(7, Math.floor(st));
      const fSt = st - Math.floor(st);
      const isCol = idx % 2 === 0;
      const colA = isCol ? (t.hue || [.40, .07, .05]) : [.64, .58, .46];
      const colB = isCol ? colA.map(q => clamp(q * 1.28 + .03)) : [.74, .69, .57];
      const wU = Math.sin(u * 420), wV = Math.sin(v * 340);
      const weave = wU * wV;
      const seam = ramp(.035, .006, Math.min(fSt, 1 - fSt));
      c = tone(colA, colB, .5 + .4 * big + .2 * mid);
      c = c.map(q => q * (.93 + .07 * weave + .05 * grain));
      c = tone(c, c.map(q => q * .60), seam * .68);
      const sagValley = Math.sin(Math.PI * (Math.abs(y) % 55) / 55) * ramp(0, .35, v) * ramp(.78, .55, v);
      const hemGrime = ramp(.76, 1.0, v) * (.45 + .55 * mid);
      const sunFade = (1 - sagValley) * ramp(.74, .1, v) * .16;
      c = tone(c, [.24, .21, .16], clamp(sagValley * .42 + hemGrime * .52 + .22 * ramp(.1, .75, streak)));
      c = tone(c, [.72, .68, .58], sunFade);
      const foldLine = ramp(.025, 0, Math.abs(v - .74));
      c = tone(c, c.map(q => q * .78), foldLine * .4);
      litMin = .48;
      bump = [wU * .13 + seam * .20 * (fSt < .5 ? 1 : -1), wV * .13 + foldLine * .16];
      break;
    }

    // --- Atlas 6: the guards, the scarecrow, the tubs, and the small things ---
    case 'surcoat': {  // red wool that has lain in the wet for weeks, with a gold bell on his chest
      const wa = Math.sin(x * 9.5 + .5 * mid), wb = Math.sin(y * 9.5 + .5 * small), patchy = noise(x * .16 + seed, y * .16, 2);
      c = tone([.30, .045, .042], [.54, .105, .082], clamp(.5 + .5 * patchy + .3 * mid)); c = c.map(q => q * (.9 + .055 * wa * wb + .09 * grain) * (.8 + .3 * ramp(-.5, .5, mid + .5 * small)));
      c = tone(c, [.62, .33, .26], .42 * ramp(.1, .6, patchy + .3 * small) * ramp(0, .8, n[2]));                                                     // bleached where the light gets to it
      if (t.badge && n[2] > .1) { const b = bellMark(-y, x, .6, 10.2, .88), o = ramp(.25, -.25, b + .22 * small), worn = ramp(.3, .75, .6 * mid + .5 * small + .3 * grain); c = tone(c, tone([.63, .44, .14], [.86, .68, .30], .5 + .5 * Math.sin((x + y) * 7)), o * (1 - .6 * worn)); c = tone(c, [.14, .05, .03], ramp(.34, .08, Math.abs(b - .18)) * .75); }
      const trim = ramp(.75, .35, Math.abs(x + 14.2 + .5 * Math.sin(y * .7))); c = tone(c, tone([.50, .34, .11], [.74, .56, .24], .5 + .5 * Math.sin(y * 5.2)), trim * (.9 - .5 * ramp(.1, .6, mid + .5 * small)));
      c = tone(c, [.74, .40, .30], .5 * ramp(.3, .85, edge + .2 * small));
      for (const [at, r] of t.tears || []) { const q = Math.hypot((x - at[0]) / (r[0] + 2.6), (y - at[1]) / (r[1] + 2.6)) + .24 * mid + .12 * small; c = tone(c, [.095, .022, .018], .86 * ramp(1.22, .68, q)); c = tone(c, [.26, .03, .022], .5 * ramp(.12, .04, Math.abs(q - 1.16))); }
      c = tone(c, [.25, .19, .13], clamp(.8 * ramp(3.6, .4, z + 1.2 * mid) + .5 * ramp(.1, .6, noise(x * .23 + 11, y * .23, 3) + .3 * small)) * .82); c = tone(c, [.045, .02, .018], clamp(dark * 1.5)); litMin = .30; bump = [wa * .05 + grain * .09, wb * .05 + small * .12]; break;
    }
    case 'mail': {  // rows of rings, every other row the other way
      const a = Math.abs(n[2]) > .5 ? [x, y] : Math.abs(n[1]) > Math.abs(n[0]) ? [x, z] : [y, z], u = a[0] * 1.9, v = a[1] * 2.5, row = Math.floor(v), p = u + (row % 2 ? .5 : 0), du = p - Math.floor(p) - .5, dv = v - row - .5, q = Math.hypot(du, dv * .92), ringy = ramp(.17, .04, Math.abs(q - .36)), hole = ramp(.26, .1, q);
      c = tone([.12, .12, .125], [.55, .55, .56], ringy * (.72 + .28 * (row % 2 ? 1 : -1) * Math.sign(du || 1) * .6)); c = tone(c, [.03, .028, .028], hole * .9); const rust = ramp(-.05, .6, .6 * mid + .5 * big + .3 * small); c = tone(c, tone([.40, .17, .065], [.22, .09, .04], .5 + .5 * grain), rust * .68); c = tone(c, [.72, .72, .73], .5 * ringy * ramp(.35, .8, edge) * (1 - rust)); c = tone(c, [.035, .03, .03], clamp(dark * 1.25 + .5 * ramp(1.6, .2, z))); litMin = .32; bump = [du * ringy * 1.1, dv * ringy * 1.1]; break;
    }
    case 'hose': {
      const rib = Math.sin((y + z * .6) * 8), thread = Math.sin(x * 9); c = tone([.19, .17, .135], [.38, .34, .27], clamp(.5 + .5 * big + .35 * mid)); c = c.map(q => q * (.9 + .12 * rib * thread + .08 * grain)); c = tone(c, [.50, .45, .36], .45 * ramp(.3, .8, edge + .2 * small)); c = tone(c, [.17, .12, .075], ramp(.1, .65, mid + .4 * streak) * .55 + ramp(2.2, .2, z) * .4); c = tone(c, [.16, .035, .025], .7 * ramp(.35, .7, noise(x * .2 + 4, y * .2, 9))); c = tone(c, [.045, .035, .03], clamp(dark * 1.45)); litMin = .32; bump = [rib * .12, thread * .12 + grain * .06]; break;
    }
    case 'rag': {  // a coat that was somebody's good one, and its patches
      const tw = Math.sin((y * 1.1 + z) * 6.4) * .5 + Math.sin((z - y * 1.1) * 6.4) * .5, H = t.hue || [.25, .21, .12], patch = (t.patches || []).find(([[s, a, b], w, h]) => s * x > 1 && Math.abs(y - a) < w + .25 && Math.abs(z - b) < h + .25), h = patch ? patch[3] : H, plaid = patch ? 0 : ramp(.84, .97, Math.abs(Math.sin(y * .62))) * .4 + ramp(.84, .97, Math.abs(Math.sin(z * .62))) * .4;
      c = tone(h.map(q => q * .62), h.map(q => q * 1.5), clamp(.5 + .45 * big + .3 * mid)); c = tone(c, h.map(q => q * .4), plaid); c = c.map(q => q * (.9 + .07 * tw + .09 * grain)); c = tone(c, h.map(q => Math.min(1, q * 1.5 + .17)), .55 * ramp(.3, .82, edge + .2 * small)); c = tone(c, [.45, .42, .36], .3 * ramp(.2, .7, streak)); c = tone(c, [.20, .24, .11], .42 * ramp(.35, .8, big + .4 * mid) * ramp(-.1, .7, n[2] + .3)); c = tone(c, [.13, .10, .07], .6 * ramp(27, 16, z + 3 * mid)); c = tone(c, [.03, .025, .02], clamp(dark * 1.45)); litMin = .32; bump = [tw * .07 + grain * .09, tw * .05 + small * .12]; break;
    }
    case 'crow': { const f = Math.sin(x * 4.6 + z * 3.4 + 1.2 * small), sheen = ramp(.1, .9, n[2] + .4 * mid); c = tone([.022, .024, .03], [.075, .08, .10], .5 + .5 * f); c = tone(c, [.10, .13, .20], sheen * .6); c = tone(c, [.2, .22, .27], .45 * ramp(.4, .85, edge)); for (const s of [-1, 1]) { const d = Math.hypot(x - 4.45, y - s * 1.05, z - 8.05); if (d < .34) c = d < .16 ? [.7, .68, .6] : [.01, .01, .01]; } bump = [f * .2 + grain * .06, small * .1]; break; }
    case 'claw': { c = t.hue ? tone([.58, .40, .13], [.72, .54, .22], .5 + .4 * small) : tone([.07, .065, .06], [.18, .165, .15], .5 + .4 * small); c = tone(c, [.05, .04, .03], clamp(dark)); bump = [grain * .08, small * .08]; break; }
    case 'tubwater': {  // the sky's in it, and whatever came out of the clothes
      const q = Math.hypot(x, y), swirl = noise(x * .22 + 2.4 * noise(x * .1, y * .1, seed), y * .22, seed), deep = t.dye === 'red' ? [[.20, .012, .016], [.44, .04, .035]] : t.dye === 'green' ? [[.03, .10, .035], [.10, .24, .07]] : [[.10, .125, .12], [.25, .28, .26]]; c = tone(deep[0], deep[1], clamp(.5 + .6 * swirl)); c = tone(c, t.dye ? deep[1].map(v => Math.min(1, v * 1.35 + .12)) : [.52, .57, .58], .55 * ramp(.1, .6, noise(x * .3 + y * .12, y * .5, seed + 5)) * ramp(.4, .9, n[2])); c = tone(c, t.dye ? deep[0] : [.42, .37, .27], .6 * ramp(11.2, 13, q + .7 * mid)); c = tone(c, deep[0].map(v => v * .4), clamp((1 - near) * .6 + dark * .5)); litMin = .5; bump = [.1 * Math.sin(x * 1.3 + 2 * swirl), .1 * Math.cos(y * 1.3 + 2 * swirl)]; break;
    }
    case 'suds': { c = tone([.50, .52, .49], [.74, .75, .70], .5 + .5 * small); c = tone(c, [.36, .37, .33], clamp(dark * .9)); litMin = .55; bump = [grain * .05, small * .06]; break; }
    case 'wetcloth': {
      const wa = Math.sin((x + y) * 8.5), wb = Math.sin((x - y + z) * 8.5), h = t.dye === 'red' ? [.40, .035, .032] : t.dye === 'green' ? [.10, .22, .065] : [.55, .50, .39]; c = tone(h.map(v => v * .58), h.map(v => Math.min(1, v * 1.34)), clamp(.5 + .4 * big + .4 * mid)); c = c.map(v => v * (.92 + .1 * wa * wb + .06 * grain)); if (!t.dye) { c = tone(c, [.33, .25, .145], .62 * ramp(.1, .6, noise(x * .17, y * .17, z * .12 + seed))); c = tone(c, [.30, .05, .035], .72 * ramp(.3, .6, noise(x * .15 + 9, y * .15, z * .15))); } else c = tone(c, [.50, .45, .35], .55 * ramp(.28, .62, noise(x * .2 + 5, y * .2, z * .22)) * ramp(9, 14, x));
      c = tone(c, h.map(v => Math.min(1, v * 1.4 + .2)), .6 * ramp(.35, .85, edge + .15 * small)); c = tone(c, h.map(v => v * .16), clamp(dark * 1.5)); litMin = .36; bump = [wa * .1 + small * .07, wb * .1 + grain * .05]; break;
    }
    case 'dye': { const h = t.dye === 'red' ? [.34, .02, .022] : [.055, .15, .045]; c = tone(h.map(v => v * .6), h.map(v => v * 1.5), .5 + .5 * small); c = tone(c, h.map(v => Math.min(1, v + .22)), .4 * ramp(.4, .8, edge)); bump = [small * .08, grain * .06]; break; }
    case 'hen': {
      const f = Math.sin(x * 3.4 + Math.sin(y * 2.2 + z * 2.4) * 1.5), scale = ramp(.2, .9, f), far = ramp(-4, -8, x), pale = ramp(8.5, 12, z) * ramp(1, 4, x); c = t.white ? tone([.52, .48, .40], [.84, .80, .71], clamp(.5 + .4 * mid + .3 * scale)) : tone([.22, .095, .035], [.50, .255, .095], clamp(.45 + .4 * mid + .45 * scale)); c = tone(c, t.white ? [.90, .87, .79] : [.62, .36, .13], pale * .7); c = tone(c, t.white ? [.33, .30, .26] : [.05, .045, .04], far * .85); c = tone(c, t.white ? [.36, .31, .25] : [.10, .045, .02], .55 * ramp(.1, -.7, f)); for (const s of [-1, 1]) { const d = Math.hypot(x - 6.6, y - s * 1.1, z - 13.6); if (d < .42) c = d < .22 ? [.02, .02, .02] : [.72, .36, .07]; } if (Math.hypot(x - 6.5, z - 13.3) < 1 && Math.abs(y) > .7) c = tone(c, [.50, .08, .06], .5); c = tone(c, [.05, .03, .02], clamp(dark * 1.1)); litMin = .42; bump = [f * .24 + grain * .07, small * .12]; break;
    }
    case 'comb': { c = tone([.42, .035, .03], [.68, .09, .065], .5 + .5 * small); c = tone(c, [.16, .01, .01], clamp(dark)); bump = [grain * .1, small * .1]; break; }
    case 'coil': {  // straw rope, sewn
      const a = Math.atan2(y, x), u = (z + .16 * a / Math.PI * 1.7) / 1.7, k = Math.abs(Math.sin(Math.PI * u)), fib = noise(a * 26 + u * 3, z * 2.2, 5), fine = noise(a * 60, z * 5, 8), sewn = ramp(.86, .97, Math.sin(a * 20 + Math.floor(u) * 1.9 + .9 * Math.sin(Math.PI * u))); c = tone([.36, .26, .11], [.70, .55, .28], clamp(.5 + .5 * fib + .25 * mid)); c = c.map(v => v * (.88 + .16 * fine)); c = tone(c, [.80, .68, .42], .5 * ramp(.6, .95, k) * ramp(.2, .7, fine + .5)); c = tone(c, [.30, .19, .09], sewn * .75); c = tone(c, [.10, .065, .025], .85 * ramp(.34, .04, k)); c = tone(c, [.20, .17, .10], .5 * ramp(5, 0, z + 2 * mid)); c = tone(c, [.06, .04, .02], clamp(dark * .9)); litMin = .38; bump = [fib * .22 + sewn * .14, Math.cos(Math.PI * u) * .2]; break;
    }
    case 'hollow': { c = [.025, .018, .012]; break; }
    case 'bee': { c = Math.sin((x + y + z) * 9) > 0 ? [.60, .40, .08] : [.06, .045, .03]; break; }
    case 'clay': {
      const r = Math.hypot(x, y), ring = Math.sin(z * 9 + .5 * mid), inside = r < 4.6 && z > 2 && dot([x, y, 0], n) < 0; c = tone([.44, .26, .16], [.66, .44, .29], clamp(.5 + .4 * big + .3 * mid + .16 * ring)); c = c.map(v => v * (.94 + .08 * grain)); c = tone(c, [.28, .17, .115], .6 * ramp(.15, .7, noise(x * .28 + 3, y * .28, z * .2))); c = tone(c, [.25, .33, .20], .8 * ramp(.35, -.1, 9.9 + .9 * Math.sin(Math.atan2(y, x) * 4) + .8 * mid - z) * (z > 9 ? 1 : 0)); c = tone(c, [.78, .60, .44], .4 * ramp(.4, .85, edge)); c = tone(c, [.10, .065, .045], clamp(dark * 1.2 + (inside ? .7 : 0))); bump = [grain * .09, ring * .14]; break;
    }

    case 'feather': {
      const [u, v] = uv || [.5, .5];
      const du = Math.abs(u - .5) * 2;
      const shaft = ramp(.14 * (1 - v * .55), .03, du);
      const barbPhase = (v * 54 - du * 11) * Math.PI;
      const barb = Math.sin(barbPhase);
      const barBand = Math.sin(v * 14 + .6 * mid) * .5 + .5;
      c = tone([.74, .69, .58], [.52, .43, .31], clamp(barBand * .55 + ramp(.6, 1.0, v) * .6 + du * .22));
      c = c.map(q => q * (.92 + .1 * barb));
      c = tone(c, [.84, .80, .68], shaft);
      litMin = .50;
      bump = [shaft * .18 + barb * .16 * (u < .5 ? -1 : 1), barb * .16];
      break;
    }
  }

  if (ROOM_LOOKS[t.stuff]) [c, bump, litMin] = ROOM_LOOKS[t.stuff](t, { x, y, z, n, big, mid, small, grain, dark, streak, edge, uv, sky });   // rooms.js

  const lit = litMin + (1 - litMin) * ramp(0, .95, sky);
  return { c: c.map(v => clamp(v * lit)), bump };
}

// Shared painted swatch (W x H) for straw stalks
function paintStrawSwatch(W, H) {
  const look = new Uint8ClampedArray(W * H * 4);
  const bend = new Uint8ClampedArray(W * H * 4);
  const stalks = 28;
  for (let y = 0; y < H; y++) {
    const v = (y + .5) / H;
    for (let x = 0; x < W; x++) {
      const u = (x + .5) / W;
      const st = u * stalks, id = Math.floor(st), f = st - id;
      const r1 = hash(id * 17 + 3, 5, 11), r2 = hash(id * 31 + 7, 13, 19);
      const rootDark = ramp(0, .42, v);
      const tipPale = ramp(.65, 1.0, v);
      let c = tone([.44, .34, .16], [.68, .55, .28], r1);
      c = tone(c, [.55, .48, .32], r2 * .45);
      c = tone(c, [.76, .66, .38], tipPale * .35);
      const edgeGap = ramp(.08, .22, Math.min(f, 1 - f));
      const rib = .86 + .22 * Math.sin(f * Math.PI) + .06 * noise(u * 60, v * 16, id);
      const node = ramp(.035, 0, Math.abs(((v * 3.5 + r2) % 1) - .5));
      c = c.map(q => clamp(q * (.36 + .64 * rootDark) * (.68 + .32 * edgeGap) * rib * (1 - .18 * node)));
      const nx = Math.cos(f * Math.PI) * .35, ny = node * .18;
      const nz = Math.sqrt(Math.max(.2, 1 - nx * nx - ny * ny));
      const o = (y * W + x) * 4;
      look[o] = c[0] * 255; look[o + 1] = c[1] * 255; look[o + 2] = c[2] * 255; look[o + 3] = 255;
      bend[o] = nx * 127.5 + 127.5; bend[o + 1] = ny * 127.5 + 127.5; bend[o + 2] = nz * 127.5 + 127.5; bend[o + 3] = 255;
    }
  }
  return { look, bend };
}

// Shared painted swatch (W x H) for crinkled Savoy cabbage outer leaves with pale midrib & branching veins
function paintLeafSwatch(W, H) {
  const look = new Uint8ClampedArray(W * H * 4);
  const bend = new Uint8ClampedArray(W * H * 4);
  for (let y = 0; y < H; y++) {
    const v = (y + .5) / H; // 0 = base stem, 1 = curled top rim
    for (let x = 0; x < W; x++) {
      const u = (x + .5) / W, q = Math.abs(u * 2 - 1); // 0 = center midrib, 1 = leaf margin
      const midW = .13 * (1 - v * .65);
      const midrib = ramp(midW, midW * .25, q);
      // Branching lateral veins sweeping upward & outward from midrib
      const branch = Math.sin((v * 8.5 - q * 3.8 + .35 * noise(u * 6, v * 6, 3)) * Math.PI);
      const secVein = ramp(.80, .98, branch * .5 + .5) * ramp(1.0, .18, q) * ramp(.05, .25, v);
      const netVein = ramp(.72, .94, Math.sin(u * 38 + 2.5 * noise(u * 12, v * 12, 7)) * Math.sin(v * 38 + 2.5 * noise(u * 12, v * 12, 11)) * .5 + .5);
      const crink = noise(u * 11, v * 11, 5) * .6 + noise(u * 24, v * 24, 9) * .4;
      const veinMask = clamp(midrib * .92 + secVein * .62 + netVein * .22);
      // Deep Savoy green near rim, pale celadon-green near base & along veins
      let c = tone([.15, .33, .10], [.30, .49, .17], clamp(.35 + .45 * (1 - v) + .25 * crink));
      c = tone(c, [.12, .25, .07], ramp(.65, 1.0, v) * ramp(.35, .95, q) * .45); // richer outer curled edge
      c = tone(c, [.62, .74, .42], veinMask * .78);                             // pale crisp leaf ribs & veins
      c = tone(c, [.68, .76, .48], ramp(.18, 0, v) * .55);                      // pale crunchy base
      const nx = (u < .5 ? -1 : 1) * (midrib * .32 + secVein * .18) + crink * .22;
      const ny = secVein * .22 + noise(u * 18, v * 18, 13) * .18;
      const nz = Math.sqrt(Math.max(.2, 1 - nx * nx - ny * ny));
      const o = (y * W + x) * 4;
      look[o] = clamp(c[0]) * 255; look[o + 1] = clamp(c[1]) * 255; look[o + 2] = clamp(c[2]) * 255; look[o + 3] = 255;
      bend[o] = nx * 127.5 + 127.5; bend[o + 1] = ny * 127.5 + 127.5; bend[o + 2] = nz * 127.5 + 127.5; bend[o + 3] = 255;
    }
  }
  return { look, bend };
}
