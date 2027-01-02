importScripts('clay.js', 'head.js', 'king.js', 'bake.js');
const BOX = { body: [-30, -38, -1, 24, 38, 97], head: [-10, -11, 82, 15, 11, 117], hands: [2, -38, 48, 26, 24, 80], gold: [-18, -44, 40, 26, 22, 118], blade: [10, -36, -1, 26, -20, 60] }, STEP = { body: .55, head: .3, hands: .32, gold: .27, blade: .4 };
onmessage = ({ data: { name, fine, want, smooth, bake, m, pic, paint: painted } }) => {
  if (bake) { PIC = pic; PAINT.on = painted; const K = king(), t = performance.now(), got = paint(name, K[name], m, bake); return postMessage({ got, ms: Math.round(performance.now() - t) }); }
  try {
    const t = [performance.now()], lap = () => t.push(performance.now()), K = king();
    const all = Object.values(K).map(c => smooth ? c.plain() : c), own = all[Object.keys(K).indexOf(name)]; lap();
    let m = smooth && name === 'blade' ? SWORD.make() : mesh(own, BOX[name], STEP[name] * fine); const raw = m.T.length; lap();
    m = bare(m, all.filter(c => c !== own), .35); const cut = m.T.length; lap();
    const made = (want || [0]).map(w => { const q = finish(w && w < m.T.length ? shrink(m, w) : m, own, all); if (smooth) q.pieces = pieces(q); return q; }); lap();
    postMessage({ name, made, log: `${name}: ${raw} > ${cut} > ${made.map(q => q.T.length)} triangles${smooth ? ', ' + made[0].pieces.length + ' pieces' : ''}; ${t.slice(1).map((v, i) => Math.round(v - t[i]))} ms` });
  } catch (e) { postMessage({ name, made: [{ P: [], T: [], N: [], A: [] }], log: name + ' FAILED ' + e.stack }); }
};
