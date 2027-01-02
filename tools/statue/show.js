// Takes pictures of the statue from several sides
const HUES = { body: [.62, .59, .53], head: [.64, .61, .55], hands: [.64, .61, .55], gold: [.72, .50, .17], blade: [.40, .42, .45] };
function build(fine = 1, want = {}) {
  const t0 = performance.now(), K = king();
  for (const [p, r] of pearls) K.body.put(ball(plus(p, unit(K.body.slope(p, .4)), .45), r), .12); pearls.length = 0;
  const t1 = performance.now(), box = { body: [-30, -38, -1, 24, 38, 97], head: [-10, -11, 82, 14, 11, 117], hands: [2, -38, 48, 26, 24, 80], gold: [-18, -44, 40, 26, 22, 118], blade: [10, -36, -1, 26, -20, 60] }, step = { body: .55, head: .3, hands: .32, gold: .32, blade: .4 }, out = {}, log = [];
  const all = Object.values(K);
  for (const n of Object.keys(K)) {
    const a = performance.now(); let m = mesh(K[n], box[n], step[n] * fine); const raw = m.T.length;
    m = bare(m, all.filter(c => c !== K[n]), .35); const mid = performance.now(), cut = m.T.length;
    if (want[n]) m = shrink(m, want[n]); const b = performance.now(); finish(m, K[n], all);
    out[n] = m; log.push(`${n}: ${raw} > ${cut} > ${m.T.length} triangles, ${Math.round(mid - a)} + ${Math.round(b - mid)} + ${Math.round(performance.now() - b)} ms`);
  }
  return { out, log, K, shapes: Math.round(t1 - t0) };
}
const VS = `#version 300 es
layout(location=0) in vec3 p; layout(location=1) in vec3 n; layout(location=2) in vec4 c; uniform mat4 m; out vec3 N, P; out vec4 C; void main(){ N=n; C=c; P=p; gl_Position=m*vec4(p,1.); }`;
const FS = `#version 300 es
precision highp float; in vec3 N, P; in vec4 C; uniform vec3 eye; uniform float flat_; out vec4 o;
void main(){ vec3 n=normalize(N); if(flat_>.5) n=normalize(cross(dFdx(P),dFdy(P))); vec3 e=normalize(eye-P), L=normalize(vec3(.75,-.55,.75)), R=normalize(vec3(-.2,.9,.25)); float s=max(dot(n,L),0.), r=max(dot(n,R),0.);
 vec3 c=C.rgb*(vec3(1.05,1.,.92)*s*mix(.35,1.,C.a)+vec3(.30,.36,.46)*r*.5*C.a+vec3(.34,.37,.42)*C.a*(.65+.35*n.z)); float g=C.r/C.b>1.6?1.:.12; c+=g*C.rgb*pow(max(dot(normalize(L+e),n),0.),24.)*C.a; o=vec4(pow(c,vec3(1./2.0)),1.); }`;
let G;
function views(out, name, list, cols, w, h, flat = 0) {
  if (!G) { const cv = document.createElement('canvas'), gl = cv.getContext('webgl2', { antialias: true, preserveDrawingBuffer: true }), sh = (t, s) => { const q = gl.createShader(t); gl.shaderSource(q, s); gl.compileShader(q); if (!gl.getShaderParameter(q, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(q)); return q; }, pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr); G = { cv, gl, pr }; }
  const { cv, gl, pr } = G; cv.width = w; cv.height = h; gl.viewport(0, 0, w, h); gl.useProgram(pr); gl.enable(gl.DEPTH_TEST); gl.disable(gl.CULL_FACE);
  const data = []; for (const [n, m] of Object.entries(out)) for (const t of m.T) for (const i of t) data.push(...m.P[i], ...m.N[i], ...HUES[n], m.A[i]);
  const vb = gl.createBuffer(); gl.bindVertexArray(gl.createVertexArray()); gl.bindBuffer(gl.ARRAY_BUFFER, vb); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(data), gl.STATIC_DRAW);
  [[3, 0], [3, 3], [4, 6]].forEach(([n, o], i) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, gl.FLOAT, false, 40, o * 4); });
  const sheet = document.createElement('canvas'); sheet.width = w * cols; sheet.height = h * Math.ceil(list.length / cols); const g = sheet.getContext('2d');
  list.forEach(([label, from, to, tall], i) => {
    const f = unit(less(to, from)), s = unit(cross(f, [0, 0, 1])), u = cross(s, f), far = size(less(to, from)), t = 2 * far / tall, asp = w / h, n = 1, z = 900;
    const m = [s[0] * t / asp, u[0] * t, f[0] * (z + n) / (z - n), f[0], s[1] * t / asp, u[1] * t, f[1] * (z + n) / (z - n), f[1], s[2] * t / asp, u[2] * t, f[2] * (z + n) / (z - n), f[2], -dot(s, from) * t / asp, -dot(u, from) * t, -dot(f, from) * (z + n) / (z - n) - 2 * z * n / (z - n), -dot(f, from)];
    gl.clearColor(.16, .18, .22, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.uniformMatrix4fv(gl.getUniformLocation(pr, 'm'), false, m); gl.uniform3fv(gl.getUniformLocation(pr, 'eye'), from); gl.uniform1f(gl.getUniformLocation(pr, 'flat_'), flat);
    gl.drawArrays(gl.TRIANGLES, 0, data.length / 10); g.drawImage(cv, i % cols * w, Math.floor(i / cols) * h); g.fillStyle = '#fff'; g.font = '14px sans-serif'; g.fillText(label, i % cols * w + 8, Math.floor(i / cols) * h + 18);
  });
  return fetch('/' + name, { method: 'POST', body: sheet.toDataURL('image/jpeg', .9) }).then(r => r.text());
}
const AROUND = [['Front', [190, 0, 62], [0, 0, 57], 124], ['From his right', [140, -130, 62], [0, 0, 57], 124], ['From his left', [120, 150, 62], [0, 0, 57], 124], ['Back', [-190, 30, 70], [0, 0, 57], 124]];
const CLOSE = [['Ear', [30, -75, 99], [0, -5, 100], 14], ['Face, from his left', [62, 70, 96], [1.5, 0, 99.5], 30], ['His left arm', [95, 75, 72], [6, 16, 64], 44], ['Looking up at him, like a player', [150, -60, -14], [0, 0, 60], 142]];
function sculpt(fine = 1, want = {}, only = ['body', 'head', 'hands', 'gold', 'blade'], smooth = false) {  // want: how many triangles, or a list of sizes
  const t0 = performance.now();
  return Promise.all(only.map(name => new Promise(ok => { const w = new Worker('worker.js?' + Math.random()); w.onmessage = e => { w.terminate(); ok(e.data); }; w.onerror = e => ok({ name, made: [{ P: [], T: [], N: [], A: [] }], log: name + ' broke: ' + e.message }); w.postMessage({ name, fine, want: want[name], smooth }); })))
    .then(list => ({ out: Object.fromEntries(list.map(r => [r.name, r.made[0]])), sizes: list, log: [...list.map(r => r.log), Math.round(performance.now() - t0) + ' ms in all'] }));
}

const ask = data => new Promise((ok, no) => { const w = new Worker('worker.js?' + Math.random()); w.onmessage = e => { w.terminate(); ok(e.data); }; w.onerror = e => no(Error(e.message)); w.postMessage(data); });
async function bakeAll(parts, side, dense, paint = 0) {  // the two pictures, as canvases
  const rc = await refCanvas(40, -9, 9, 86, 106.5), pic = { d: rc.getContext('2d').getImageData(0, 0, rc.width, rc.height).data, w: rc.width, h: rc.height, k: 40, y1: -9, z2: 106.5 };
  const t0 = performance.now(), S = pack(parts, side, dense), jobs = [], area = c => c.W * c.H, total = Object.values(parts).flatMap(m => m.pieces).reduce((a, c) => a + area(c), 0);
  for (const [name, m] of Object.entries(parts)) { let lot = [], sum = 0; const send = () => { if (lot.length) jobs.push({ name, pic, paint, bake: lot, m: { P: m.P, T: m.T, N: m.N, A: m.A } }); lot = []; sum = 0; }; for (const c of m.pieces) { lot.push(c); sum += area(c); if (sum > total / 22) send(); } send(); }
  const make = back => { const c = document.createElement('canvas'); c.width = c.height = side; const g = c.getContext('2d'); g.fillStyle = back; g.fillRect(0, 0, side, side); return [c, g]; }, [look, a] = make('#5a564c'), [bend, b] = make('#8080ff'), times = [];
  let next = 0; await Promise.all(Array.from({ length: 10 }, async () => { while (next < jobs.length) { const r = await ask(jobs[next++]); times.push(r.ms); for (const q of r.got) { a.putImageData(new ImageData(q.look, q.W, q.H), ...q.at); b.putImageData(new ImageData(q.bend, q.W, q.H), ...q.at); } } }));
  return { look, bend, S, log: `${S.toFixed(1)} dots to an inch, ${jobs.length} jobs, slowest ${Math.max(...times)} ms, ${Math.round(performance.now() - t0)} ms in all, ${Math.round(total / side / side * 100)}% used` };
}
// The simple model with its pictures on, lit the way a game does it. Every corner: where, which way, where in the picture
function dress(parts, side) {
  const rows = []; for (const [name, m] of Object.entries(parts)) for (const c of m.pieces) { const [A, U] = AXES[c.way], V = cross(U, A); for (const f of c.tris) for (const v of m.T[f]) rows.push(...m.P[v], ...m.N[v], ((dot(m.P[v], U) - c.x) * c.k + PAD + c.at[0]) / side, ((dot(m.P[v], V) - c.y) * c.k + PAD + c.at[1]) / side, name === 'gold' ? 1 : name === 'blade' ? .6 : 0); }
  return new Float32Array(rows);
}
const FS2 = `#version 300 es
precision highp float; in vec3 N, P; in vec3 C; uniform vec3 eye, key, keyc, amb; uniform sampler2D look, bend; out vec4 o;
void main(){ vec3 n=normalize(N), q1=dFdx(P), q2=dFdy(P); vec2 s1=dFdx(C.xy), s2=dFdy(C.xy); float D=s1.x*s2.y-s2.x*s1.y; vec3 T=(q1*s2.y-q2*s1.y)/D, B=(q2*s1.x-q1*s2.x)/D; T=normalize(T-n*dot(n,T)); B=normalize(B-n*dot(n,B)); vec3 m=texture(bend,C.xy).xyz*2.-1.; if(abs(D)>1e-14) n=normalize(T*m.x+B*m.y+n*m.z);
 vec3 c=pow(texture(look,C.xy).rgb,vec3(2.2)), e=normalize(eye-P), L=normalize(key), R=normalize(vec3(-.3,.9,.3)); float s=max(dot(n,L),0.), r=max(dot(n,R),0.), g=pow(max(dot(normalize(L+e),n),0.),mix(14.,34.,C.z));
 vec3 v=c*(keyc*s+amb*(.6+.4*n.z)+amb*r*.5)+keyc*g*mix(vec3(.03),c*1.5,C.z); o=vec4(pow(v,vec3(1./2.2)),1.); }`;
let D2;
function dressed(rows, b, name, list, cols, w, h, light = [[.75, -.55, .75], [2.3, 2.15, 1.95], [.5, .58, .72]]) {
  if (!D2) { const cv = document.createElement('canvas'), gl = cv.getContext('webgl2', { antialias: true, preserveDrawingBuffer: true }), sh = (t, s) => { const q = gl.createShader(t); gl.shaderSource(q, s); gl.compileShader(q); if (!gl.getShaderParameter(q, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(q)); return q; }, pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS.replace('in vec4 c', 'in vec3 c').replace('out vec4 C', 'out vec3 C'))); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS2)); gl.linkProgram(pr); D2 = { cv, gl, pr }; }
  const { cv, gl, pr } = D2; cv.width = w; cv.height = h; gl.viewport(0, 0, w, h); gl.useProgram(pr); gl.enable(gl.DEPTH_TEST);
  [[b.look, 'look'], [b.bend, 'bend']].forEach(([c, n], i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, gl.createTexture()); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, c); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.uniform1i(gl.getUniformLocation(pr, n), i); });
  gl.bindVertexArray(gl.createVertexArray()); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, rows, gl.STATIC_DRAW); [0, 3, 6].forEach((o, i) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, 3, gl.FLOAT, false, 36, o * 4); });
  const sheet = document.createElement('canvas'); sheet.width = w * cols; sheet.height = h * Math.ceil(list.length / cols); const g = sheet.getContext('2d'), U = n => gl.getUniformLocation(pr, n); ['key', 'keyc', 'amb'].forEach((n, i) => gl.uniform3fv(U(n), light[i]));
  list.forEach(([label, from, to, tall], i) => {
    const f = unit(less(to, from)), s = unit(cross(f, [0, 0, 1])), u = cross(s, f), far = size(less(to, from)), t = 2 * far / tall, asp = w / h, n = 1, z = 900;
    gl.uniformMatrix4fv(U('m'), false, [s[0] * t / asp, u[0] * t, f[0] * (z + n) / (z - n), f[0], s[1] * t / asp, u[1] * t, f[1] * (z + n) / (z - n), f[1], s[2] * t / asp, u[2] * t, f[2] * (z + n) / (z - n), f[2], -dot(s, from) * t / asp, -dot(u, from) * t, -dot(f, from) * (z + n) / (z - n) - 2 * z * n / (z - n), -dot(f, from)]);
    gl.uniform3fv(U('eye'), from); gl.clearColor(.16, .18, .22, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.drawArrays(gl.TRIANGLES, 0, rows.length / 9); g.drawImage(cv, i % cols * w, Math.floor(i / cols) * h); g.fillStyle = '#fff'; g.font = '14px sans-serif'; g.fillText(label, i % cols * w + 8, Math.floor(i / cols) * h + 18);
  });
  return fetch('/' + name, { method: 'POST', body: sheet.toDataURL('image/jpeg', .9) }).then(r => r.text());
}
const WANT = { body: [10000], head: [10000], hands: [2600], gold: [11000], blade: [400] }, DENSE = { body: 1, head: 2.3, hands: 1.5, gold: 1.35, blade: .9 };
async function whole(side, tag) {
  const r = await sculpt(1, WANT, undefined, true); window.log1 = r.log; const b = await bakeAll(r.out, side, DENSE), rows = dress(r.out, side); window.S1 = r; window.B1 = b; window.R1 = rows;
  await dressed(rows, b, tag + '1.jpg', AROUND, 4, 480, 760); await dressed(rows, b, tag + '2.jpg', CLOSE, 2, 720, 640);
  return [...r.log, b.log];
}

// What the project keeps: the model as plain numbers, and the pictures
function parcel(parts, side) {
  const out = {}, b64 = a => { const u = new Uint8Array(a.buffer); let s = ''; for (let i = 0; i < u.length; i += 8192) s += String.fromCharCode(...u.subarray(i, i + 8192)); return btoa(s); };
  for (const [name, m] of Object.entries(parts)) {
    const stuff = name === 'gold' ? 'gilt' : name === 'blade' ? 'iron' : 'stone', o = out[stuff] ??= { at: [], way: [], pic: [], tri: [] };
    for (const c of m.pieces) { const [A, U] = AXES[c.way], V = cross(U, A), id = new Map(); for (const f of c.tris) for (const v of m.T[f]) {
      if (!id.has(v)) { id.set(v, o.at.length / 3); o.at.push(...m.P[v].map(q => Math.round(q * 250))); o.way.push(...m.N[v].map(q => Math.round(q * 127))); o.pic.push(...[[U, c.x, 0], [V, c.y, 1]].map(([w, a, i]) => Math.round(((dot(m.P[v], w) - a) * c.k + PAD + c.at[i]) / side * 65535))); }
      o.tri.push(id.get(v)); } }
  }
  for (const o of Object.values(out)) { if (o.at.length / 3 > 65535) throw Error('too many corners'); o.at = b64(new Int16Array(o.at)); o.way = b64(new Int8Array(o.way)); o.pic = b64(new Uint16Array(o.pic)); o.tri = b64(new Uint16Array(o.tri)); }
  return out;
}
// The game only draws the front of a triangle. Any that somebody could see from behind, in a fold of the cloak for example, get a second side
function seal(parcel) {
  const raw = (s, Kind) => new Kind(Uint8Array.from(atob(s), c => c.charCodeAt(0)).buffer), rows = [], whose = [], twice = {};
  for (const [name, o] of Object.entries(parcel)) { const at = raw(o.at, Int16Array), tri = raw(o.tri, Uint16Array); twice[name] = new Set(); tri.forEach((v, i) => { if (i % 3 === 0) whose.push([name, i / 3]); rows.push(at[3 * v] / 250, at[3 * v + 1] / 250, at[3 * v + 2] / 250, whose.length); }); }
  const W = 1100, cv = document.createElement('canvas'); cv.width = cv.height = W; const gl = cv.getContext('webgl2', { antialias: false, preserveDrawingBuffer: true }), pr = gl.createProgram();
  for (const [t, s] of [[gl.VERTEX_SHADER, 'in vec4 p; uniform mat4 m; flat out int id; void main() { id = int(p.w); gl_Position = m * vec4(p.xyz, 1.); }'], [gl.FRAGMENT_SHADER, 'flat in int id; out vec4 o; void main() { o = vec4(float(id & 255), float(id >> 8 & 255), gl_FrontFacing ? 0. : 255., 255.) / 255.; }']]) { const q = gl.createShader(t); gl.shaderSource(q, '#version 300 es\nprecision highp float; precision highp int;\n' + s); gl.compileShader(q); if (!gl.getShaderParameter(q, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(q)); gl.attachShader(pr, q); }
  gl.linkProgram(pr); gl.useProgram(pr); gl.enable(gl.DEPTH_TEST); gl.viewport(0, 0, W, W); const at = gl.getAttribLocation(pr, 'p'), px = new Uint8Array(W * W * 4), seen = [];
  for (let round = 0; round < 2; round++) {  // the second time, only to count what's left
    const all = round ? rows.concat(...whose.map(([n, i], k) => twice[n].has(i) ? [0, 2, 1].flatMap(c => rows.slice((3 * k + c) * 4, (3 * k + c) * 4 + 4)) : [])) : rows; let backs = 0;
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(all), gl.STATIC_DRAW); gl.enableVertexAttribArray(at); gl.vertexAttribPointer(at, 4, gl.FLOAT, false, 0, 0); if (round) { gl.enable(gl.POLYGON_OFFSET_FILL); }
    for (const up of [-35, -15, 5, 30, 60]) for (let turn = 0; turn < 360; turn += 15) for (const [mid, tall] of [[56, 124], [98, 34]]) {
      const a = turn * Math.PI / 180, e = up * Math.PI / 180, far = 200, from = [far * Math.cos(a) * Math.cos(e), far * Math.sin(a) * Math.cos(e), mid + far * Math.sin(e)], f = unit(less([0, -1, mid], from)), s = unit(cross(f, [0, 0, 1])), u = cross(s, f), t = 2 * far / tall, n = 60, z = 400;
      gl.uniformMatrix4fv(gl.getUniformLocation(pr, 'm'), false, [s[0] * t, u[0] * t, f[0] * (z + n) / (z - n), f[0], s[1] * t, u[1] * t, f[1] * (z + n) / (z - n), f[1], s[2] * t, u[2] * t, f[2] * (z + n) / (z - n), f[2], -dot(s, from) * t, -dot(u, from) * t, -dot(f, from) * (z + n) / (z - n) - 2 * z * n / (z - n), -dot(f, from)]);
      gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.disable(gl.CULL_FACE); gl.drawArrays(gl.TRIANGLES, 0, rows.length / 4); if (round) { gl.depthFunc(gl.LEQUAL); gl.enable(gl.CULL_FACE); gl.drawArrays(gl.TRIANGLES, rows.length / 4, (all.length - rows.length) / 4); gl.depthFunc(gl.LESS); }
      gl.readPixels(0, 0, W, W, gl.RGBA, gl.UNSIGNED_BYTE, px); for (let i = 0; i < px.length; i += 4) if (px[i + 2]) { backs++; if (!round) { const [n, k] = whose[px[i] + 256 * px[i + 1] - 1] || []; if (n) twice[n].add(k); } }
    }
    seen.push(backs);
  }
  const b64 = a => { const u = new Uint8Array(a.buffer); let s = ''; for (let i = 0; i < u.length; i += 8192) s += String.fromCharCode(...u.subarray(i, i + 8192)); return btoa(s); };
  for (const [name, o] of Object.entries(parcel)) { const tri = raw(o.tri, Uint16Array); o.tri = b64(new Uint16Array([...tri, ...[...twice[name]].flatMap(k => [tri[3 * k], tri[3 * k + 2], tri[3 * k + 1]])])); }
  return { backs: seen, added: Object.fromEntries(Object.entries(twice).map(([n, s]) => [n, s.size])) };
}

// Sculpts him, paints him, and saves everything tools/art.py and tools/scene.py need. About a minute and a half
async function make(side = 2048) {
  const r = await sculpt(1, WANT, undefined, true), b = await bakeAll(r.out, side, DENSE, 1), rows = dress(r.out, side), model = parcel(r.out, side), sealed = seal(model), post = (n, d) => fetch('/' + n, { method: 'POST', body: d }).then(r => r.text());
  const half = c => { const s = document.createElement('canvas'); s.width = s.height = side / 2; const g = s.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(c, 0, 0, side / 2, side / 2); return s; };
  await Promise.all([post('king-statue.json', 'x,' + btoa(JSON.stringify(model))), post('king-statue.png', b.look.toDataURL('image/png')), post('king-statue-shape.png', b.bend.toDataURL('image/png')), post('king-statue-small.jpg', half(b.look).toDataURL('image/jpeg', .86)), post('king-statue-shape-small.jpg', half(b.bend).toDataURL('image/jpeg', .88))]);
  await dressed(rows, b, 'every-side.jpg', AROUND, 4, 480, 760); await dressed(rows, b, 'close-up.jpg', CLOSE, 2, 720, 640); return [...r.log, b.log, sealed];
}
