// Orchestrates sculpting, 2x4K atlas packing, baking, backface sealing, exporting, and studio previews for all 42 props.

function applyPlace(p, place, isNormal = false) {
  if (!place) return p;
  const [off, R, sc] = place;
  const x = p[0] * R[0][0] + p[1] * R[1][0] + p[2] * R[2][0];
  const y = p[0] * R[0][1] + p[1] * R[1][1] + p[2] * R[2][1];
  const z = p[0] * R[0][2] + p[1] * R[1][2] + p[2] * R[2][2];
  return isNormal ? unit([x, y, z]) : [off[0] + sc * x, off[1] + sc * y, off[2] + sc * z];
}

function runPool(jobs, poolSize = 10, onProgress = null) {
  return new Promise((ok, no) => {
    const out = new Array(jobs.length);
    let next = 0, done = 0, failed = false;
    const workers = [];
    const cleanup = () => workers.forEach(w => w.terminate());
    const n = Math.min(poolSize, jobs.length || 1);
    if (!jobs.length) return ok([]);
    for (let i = 0; i < n; i++) {
      const w = new Worker('worker.js?v=' + Date.now() + '_' + i);
      workers.push(w);
      const kick = () => {
        if (failed || next >= jobs.length) return;
        const idx = next++;
        w._idx = idx;
        w.postMessage(jobs[idx]);
      };
      w.onmessage = e => {
        if (failed) return;
        if (e.data && e.data.error) { failed = true; cleanup(); return no(new Error(e.data.error)); }
        out[w._idx] = e.data;
        done++;
        if (onProgress) onProgress(done, jobs.length, e.data);
        if (done === jobs.length) { cleanup(); ok(out); } else kick();
      };
      w.onerror = e => { if (!failed) { failed = true; cleanup(); no(new Error(e.message || 'Worker error')); } };
      kick();
    }
  });
}

// Skyline atlas packer across one atlas's pieces + any needed shared swatches ('straw', 'leaf')
function packPropsAtlas(sculpted, side) {
  const all = [], swatchMap = {};
  for (const item of sculpted) {
    if (item.kind === 'swatch') {
      if (!swatchMap[item.swatch]) {
        const sw = { swatch: item.swatch, w: 16, h: 16, k0: 1.0 };
        swatchMap[item.swatch] = sw;
        all.push(sw);
      }
      continue;
    }
    for (const c of item.pieces) { c.k0 = c.k0 ?? item.dense ?? 1; all.push(c); }
  }

  const lay = S => {
    for (const c of all) {
      c.k = S * c.k0;
      c.W = Math.ceil(c.w * c.k) + 2 * PAD + 1;
      c.H = Math.ceil(c.h * c.k) + 2 * PAD + 1;
    }
    all.sort((a, b) => b.H - a.H);
    const sky = [[0, 0, side]];
    for (const c of all) {
      let best = null;
      for (let i = 0; i < sky.length; i++) {
        if (sky[i][0] + c.W > side) break;
        let y = 0, j = i, w = 0;
        while (w < c.W) { y = Math.max(y, sky[j][1]); w += sky[j][2]; j++; }
        if (!best || y < best[1]) best = [sky[i][0], y];
      }
      if (!best || best[1] + c.H > side) return false;
      c.at = best;
      const [x, y] = best, next = [];
      for (const [a, b, w] of sky) {
        const e = a + w;
        if (e <= x || a >= x + c.W) { next.push([a, b, w]); continue; }
        if (a < x) next.push([a, b, x - a]);
        if (e > x + c.W) next.push([x + c.W, b, e - x - c.W]);
      }
      next.push([x, y + c.H, c.W]);
      sky.splice(0, sky.length, ...next.sort((p, q) => p[0] - q[0]));
    }
    return true;
  };
  let a = 1, b = 56;
  for (let k = 0; k < 15; k++) { const m = (a + b) / 2; lay(m) ? a = m : b = m; }
  lay(a * .999);
  const used = all.reduce((s, c) => s + c.W * c.H, 0) / (side * side);
  return { S: a * .999, swatchMap, used };
}

function parcelProp(items, side, swatchMap) {
  const out = {};
  const b64 = a => { const u = new Uint8Array(a.buffer); let s = ''; for (let i = 0; i < u.length; i += 8192) s += String.fromCharCode(...u.subarray(i, i + 8192)); return btoa(s); };
  const pushVert = (o, pos, nor, uv) => {
    for (const q of pos) if (Math.abs(q) > 130.5) throw new Error(`Coordinate ${q} exceeds Int16*250 range`);
    const idx = o.at.length / 3;
    o.at.push(Math.round(pos[0] * 250), Math.round(pos[1] * 250), Math.round(pos[2] * 250));
    o.way.push(Math.round(clamp(nor[0], -1, 1) * 127), Math.round(clamp(nor[1], -1, 1) * 127), Math.round(clamp(nor[2], -1, 1) * 127));
    o.pic.push(Math.round(clamp(uv[0], 0, 1) * 65535), Math.round(clamp(uv[1], 0, 1) * 65535));
    return idx;
  };

  for (const m of items) {
    const stuff = m.metal || 'matte';
    const o = out[stuff] ??= { at: [], way: [], pic: [], tri: [] };
    if (m.kind === 'swatch') {
      const sw = swatchMap[m.swatch], innerW = sw.W - 2 * PAD, innerH = sw.H - 2 * PAD;
      const base = o.at.length / 3;
      for (let v = 0; v < m.P.length; v++) {
        const pos = applyPlace(m.P[v], m.place, false), nor = applyPlace(m.N[v], m.place, true);
        const uv = [(sw.at[0] + PAD + m.uv[v][0] * innerW) / side, (sw.at[1] + PAD + m.uv[v][1] * innerH) / side];
        pushVert(o, pos, nor, uv);
      }
      for (const t of m.T) o.tri.push(base + t[0], base + t[1], base + t[2]);
    } else if (m.kind === 'grid') {
      const c = m.pieces[0], innerW = c.W - 2 * PAD, innerH = c.H - 2 * PAD;
      const sides = m.both ? [1, -1] : [1];
      for (const flip of sides) {
        const base = o.at.length / 3;
        for (let v = 0; v < m.P.length; v++) {
          const pos = applyPlace(m.P[v], m.place, false);
          const n0 = flip > 0 ? m.N[v] : m.N[v].map(q => -q);
          const nor = applyPlace(n0, m.place, true);
          const uv = [(c.at[0] + PAD + m.uv[v][0] * innerW) / side, (c.at[1] + PAD + m.uv[v][1] * innerH) / side];
          pushVert(o, pos, nor, uv);
        }
        for (const t of m.T) {
          if (flip > 0) o.tri.push(base + t[0], base + t[1], base + t[2]);
          else o.tri.push(base + t[0], base + t[2], base + t[1]);
        }
      }
    } else {
      for (const c of m.pieces) {
        const [A, U] = AXES[c.way], V = cross(U, A), id = new Map();
        for (const f of c.tris) for (const v of m.T[f]) {
          if (!id.has(v)) {
            const pos = applyPlace(m.P[v], m.place, false), nor = applyPlace(m.N[v], m.place, true);
            const uv = [((dot(m.P[v], U) - c.x) * c.k + PAD + c.at[0]) / side, ((dot(m.P[v], V) - c.y) * c.k + PAD + c.at[1]) / side];
            id.set(v, pushVert(o, pos, nor, uv));
          }
          o.tri.push(id.get(v));
        }
      }
    }
  }
  for (const [k, o] of Object.entries(out)) {
    if (o.at.length / 3 > 65535) throw new Error(`Too many vertices (${o.at.length / 3}) in ${k}`);
    o.at = b64(new Int16Array(o.at));
    o.way = b64(new Int8Array(o.way));
    o.pic = b64(new Uint16Array(o.pic));
    o.tri = b64(new Uint16Array(o.tri));
  }
  return out;
}

let SEAL_GL = null;
function sealProp(parcel) {
  const raw = (s, Kind) => new Kind(Uint8Array.from(atob(s), c => c.charCodeAt(0)).buffer);
  const rows = [], whose = [], twice = {};
  let x1 = 1e9, y1 = 1e9, z1 = 1e9, x2 = -1e9, y2 = -1e9, z2 = -1e9;
  for (const [name, o] of Object.entries(parcel)) {
    const at = raw(o.at, Int16Array), tri = raw(o.tri, Uint16Array);
    twice[name] = new Set();
    for (let i = 0; i < tri.length; i++) {
      const v = tri[i], x = at[3 * v] / 250, y = at[3 * v + 1] / 250, z = at[3 * v + 2] / 250;
      if (i % 3 === 0) whose.push([name, i / 3]);
      rows.push(x, y, z, whose.length);
      if (x < x1) x1 = x; if (x > x2) x2 = x;
      if (y < y1) y1 = y; if (y > y2) y2 = y;
      if (z < z1) z1 = z; if (z > z2) z2 = z;
    }
  }
  if (!rows.length) return 0;
  const W = 512;
  if (!SEAL_GL) {
    const cv = document.createElement('canvas'); cv.width = cv.height = W;
    const gl = cv.getContext('webgl2', { antialias: false, preserveDrawingBuffer: true }), pr = gl.createProgram();
    for (const [t, s] of [
      [gl.VERTEX_SHADER, 'in vec4 p; uniform mat4 m; flat out int id; void main() { id = int(p.w); gl_Position = m * vec4(p.xyz, 1.); }'],
      [gl.FRAGMENT_SHADER, 'flat in int id; out vec4 o; void main() { o = vec4(float(id & 255), float(id >> 8 & 255), gl_FrontFacing ? 0. : 255., 255.) / 255.; }']
    ]) {
      const q = gl.createShader(t); gl.shaderSource(q, '#version 300 es\nprecision highp float; precision highp int;\n' + s);
      gl.compileShader(q); if (!gl.getShaderParameter(q, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(q));
      gl.attachShader(pr, q);
    }
    gl.linkProgram(pr);
    SEAL_GL = { gl, pr, vb: gl.createBuffer(), px: new Uint8Array(W * W * 4), at: gl.getAttribLocation(pr, 'p'), uM: gl.getUniformLocation(pr, 'm') };
  }
  const { gl, pr, vb, px, at, uM } = SEAL_GL;
  gl.useProgram(pr); gl.enable(gl.DEPTH_TEST); gl.disable(gl.CULL_FACE); gl.viewport(0, 0, W, W);
  gl.bindBuffer(gl.ARRAY_BUFFER, vb); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(rows), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(at); gl.vertexAttribPointer(at, 4, gl.FLOAT, false, 0, 0);

  const mid = [(x1 + x2) / 2, (y1 + y2) / 2, (z1 + z2) / 2];
  const radBox = Math.max(4, Math.hypot(x2 - x1, y2 - y1, z2 - z1) * .55);
  const far = radBox * 3.4, tall = radBox * 2.15, zn = Math.max(.5, far - radBox * 2), zf = far + radBox * 2;
  for (const up of [-35, -5, 25, 60]) for (let turn = 0; turn < 360; turn += 45) {
    const a = turn * Math.PI / 180, e = up * Math.PI / 180;
    const from = [mid[0] + far * Math.cos(a) * Math.cos(e), mid[1] + far * Math.sin(a) * Math.cos(e), mid[2] + far * Math.sin(e)];
    const f = unit(less(mid, from)), s = unit(cross(f, [0, 0, 1])), u = cross(s, f), t = 2 * far / tall;
    gl.uniformMatrix4fv(uM, false, [
      s[0] * t, u[0] * t, f[0] * (zf + zn) / (zf - zn), f[0],
      s[1] * t, u[1] * t, f[1] * (zf + zn) / (zf - zn), f[1],
      s[2] * t, u[2] * t, f[2] * (zf + zn) / (zf - zn), f[2],
      -dot(s, from) * t, -dot(u, from) * t, -dot(f, from) * (zf + zn) / (zf - zn) - 2 * zf * zn / (zf - zn), -dot(f, from)
    ]);
    gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.drawArrays(gl.TRIANGLES, 0, rows.length / 4);
    gl.readPixels(0, 0, W, W, gl.RGBA, gl.UNSIGNED_BYTE, px);
    for (let i = 0; i < px.length; i += 4) if (px[i + 2]) {
      const [n, k] = whose[px[i] + 256 * px[i + 1] - 1] || [];
      if (n) twice[n].add(k);
    }
  }
  const b64 = a => { const u = new Uint8Array(a.buffer); let s = ''; for (let i = 0; i < u.length; i += 8192) s += String.fromCharCode(...u.subarray(i, i + 8192)); return btoa(s); };
  let added = 0;
  for (const [name, o] of Object.entries(parcel)) {
    if (!twice[name].size) continue;
    added += twice[name].size;
    const tri = raw(o.tri, Uint16Array);
    o.tri = b64(new Uint16Array([...tri, ...[...twice[name]].flatMap(k => [tri[3 * k], tri[3 * k + 2], tri[3 * k + 1]])]));
  }
  return added;
}

// --- WebGL2 studio preview renderer ---------------------------------------------------------------
let PREV = null;
function initPreview(lookCanvas, bendCanvas) {
  if (!PREV) {
    const cv = document.createElement('canvas'), gl = cv.getContext('webgl2', { antialias: true, preserveDrawingBuffer: true });
    const sh = (t, s) => { const q = gl.createShader(t); gl.shaderSource(q, s); gl.compileShader(q); if (!gl.getShaderParameter(q, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(q)); return q; };
    const vs = `#version 300 es
      layout(location=0) in vec3 p; layout(location=1) in vec3 n; layout(location=2) in vec3 c;
      uniform mat4 m; out vec3 N, P, C;
      void main() { N = n; P = p; C = c; gl_Position = m * vec4(p, 1.); }`;
    const fs = `#version 300 es
      precision highp float; in vec3 N, P, C; uniform vec3 eye, key, keyc, amb; uniform sampler2D look, bend; out vec4 o;
      void main() {
        vec3 n = normalize(N), q1 = dFdx(P), q2 = dFdy(P);
        vec2 s1 = dFdx(C.xy), s2 = dFdy(C.xy);
        float D = s1.x * s2.y - s2.x * s1.y;
        if (abs(D) > 1e-14) {
          vec3 T = (q1 * s2.y - q2 * s1.y) / D, B = (q2 * s1.x - q1 * s2.x) / D;
          T = normalize(T - n * dot(n, T)); B = normalize(B - n * dot(n, B));
          vec3 m = texture(bend, C.xy).xyz * 2. - 1.;
          n = normalize(T * m.x + B * m.y + n * m.z);
        }
        vec3 c = pow(texture(look, C.xy).rgb, vec3(2.2));
        vec3 e = normalize(eye - P), L = normalize(key), R = normalize(vec3(-.45, .82, .35));
        float s = max(dot(n, L), 0.), r = max(dot(n, R), 0.);
        float g = pow(max(dot(normalize(L + e), n), 0.), mix(14., 36., C.z));
        vec3 v = c * (keyc * s + amb * (.62 + .38 * n.z) + amb * r * .55) + keyc * g * mix(vec3(.025), c * 1.4, C.z);
        o = vec4(pow(v, vec3(1. / 2.2)), 1.);
      }`;
    const pr = gl.createProgram();
    gl.attachShader(pr, sh(gl.VERTEX_SHADER, vs)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, fs));
    gl.linkProgram(pr);
    PREV = { cv, gl, pr, tex: [gl.createTexture(), gl.createTexture()], vb: gl.createBuffer(), vao: gl.createVertexArray() };
  }
  const { gl, pr, tex } = PREV;
  gl.useProgram(pr);
  [[lookCanvas, 'look'], [bendCanvas, 'bend']].forEach(([canvas, name], i) => {
    gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, tex[i]);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, canvas);
    gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.uniform1i(gl.getUniformLocation(pr, name), i);
  });
}

function parcelRows(modelMap, items) {
  const raw = (s, Kind) => new Kind(Uint8Array.from(atob(s), c => c.charCodeAt(0)).buffer);
  const rows = [];
  for (const [propName, off = [0, 0, 0], angles = [0, 0, 0], sc = 1] of items) {
    const [pitch, yaw, roll] = angles;
    const R = spin(yaw, pitch, roll), pl = [off, R, sc];
    for (const [stuff, o] of Object.entries(modelMap[propName])) {
      const at = raw(o.at, Int16Array), way = raw(o.way, Int8Array), pic = raw(o.pic, Uint16Array), tri = raw(o.tri, Uint16Array);
      const met = stuff === 'brass' ? 1 : stuff === 'iron' ? .65 : 0;
      for (let i = 0; i < tri.length; i++) {
        const v = tri[i];
        const pos = applyPlace([at[3 * v] / 250, at[3 * v + 1] / 250, at[3 * v + 2] / 250], pl, false);
        const nor = applyPlace([way[3 * v] / 127, way[3 * v + 1] / 127, way[3 * v + 2] / 127], pl, true);
        rows.push(pos[0], pos[1], pos[2], nor[0], nor[1], nor[2], pic[2 * v] / 65535, pic[2 * v + 1] / 65535, met);
      }
    }
  }
  return new Float32Array(rows);
}

function renderSheet(modelMap, fileName, cells, cols, w, h) {
  if (window.JUST) { cells = cells.map(([t, items, ...r]) => [t, items.filter(i => modelMap[i[0]]), ...r]).filter(c => c[1].length); fileName = 'draft-' + fileName; if (!cells.length) return; }
  const { cv, gl, pr, vb, vao } = PREV;
  cv.width = w; cv.height = h;
  gl.viewport(0, 0, w, h); gl.useProgram(pr); gl.enable(gl.DEPTH_TEST); gl.enable(gl.CULL_FACE);
  const sheet = document.createElement('canvas');
  sheet.width = w * cols; sheet.height = h * Math.ceil(cells.length / cols);
  const g = sheet.getContext('2d'), U = n => gl.getUniformLocation(pr, n);
  gl.uniform3fv(U('key'), [.75, -.55, .72]);
  gl.uniform3fv(U('keyc'), [2.15, 2.02, 1.85]);
  gl.uniform3fv(U('amb'), [.52, .58, .70]);

  cells.forEach(([label, items, from, to, tall], i) => {
    const rows = parcelRows(modelMap, items);
    gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, vb);
    gl.bufferData(gl.ARRAY_BUFFER, rows, gl.STATIC_DRAW);
    [0, 3, 6].forEach((o, k) => { gl.enableVertexAttribArray(k); gl.vertexAttribPointer(k, 3, gl.FLOAT, false, 36, o * 4); });
    const f = unit(less(to, from)), s = unit(cross(f, [0, 0, 1])), u = cross(s, f);
    const far = size(less(to, from)), t = 2 * far / tall, asp = w / h, zn = 1, zf = 1500;
    gl.uniformMatrix4fv(U('m'), false, [
      s[0] * t / asp, u[0] * t, f[0] * (zf + zn) / (zf - zn), f[0],
      s[1] * t / asp, u[1] * t, f[1] * (zf + zn) / (zf - zn), f[1],
      s[2] * t / asp, u[2] * t, f[2] * (zf + zn) / (zf - zn), f[2],
      -dot(s, from) * t / asp, -dot(u, from) * t, -dot(f, from) * (zf + zn) / (zf - zn) - 2 * zf * zn / (zf - zn), -dot(f, from)
    ]);
    gl.uniform3fv(U('eye'), from);
    gl.clearColor(.15, .17, .21, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.drawArrays(gl.TRIANGLES, 0, rows.length / 9);
    const cx = (i % cols) * w, cy = Math.floor(i / cols) * h;
    g.drawImage(cv, cx, cy);
    g.fillStyle = 'rgba(0,0,0,0.55)'; g.fillRect(cx + 6, cy + 6, Math.min(w - 12, label.length * 8.5 + 16), 24);
    g.fillStyle = '#fff'; g.font = 'bold 14px sans-serif'; g.fillText(label, cx + 14, cy + 23);
  });
  return fetch('/' + fileName, { method: 'POST', body: sheet.toDataURL('image/jpeg', .91) }).then(r => r.text());
}

async function buildAtlas(atlasName, propSet, side, say) {
  const t0 = performance.now();
  const propNames = Object.keys(propSet).filter(n => !window.JUST || JUST.includes(n));   // ?just=boots,mirror makes a quick draft of those
  const sculptJobs = [];
  for (const prop of propNames) {
    const lumps = propSet[prop]();
    for (const lump of Object.keys(lumps)) sculptJobs.push({ action: 'sculpt', prop, lump });
  }
  say(`[${atlasName}] Sculpting ${sculptJobs.length} lumps across ${propNames.length} props...`);
  const sculpted = await runPool(sculptJobs, 10, (d, tot, res) => say(`[${atlasName}] Sculpted ${d}/${tot}: ${res.log}`));
  const t1 = performance.now();

  const { S, swatchMap, used } = packPropsAtlas(sculpted, side);
  say(`[${atlasName}] Packed ${side}x${side}: ${S.toFixed(1)} dots/in (${Math.round(used * 100)}% used). Baking...`);

  const bakeJobs = [];
  const pieceArea = c => c.W * c.H;
  const totalPx = sculpted.flatMap(m => m.pieces || []).reduce((a, c) => a + pieceArea(c), 0);
  const targetChunk = Math.max(40000, totalPx / 36);
  for (const item of sculpted) {
    if (item.kind === 'swatch') continue;
    if (item.kind === 'grid') {
      bakeJobs.push({ action: 'bake', prop: item.prop, lump: item.lump, pieces: item.pieces });
      continue;
    }
    let lot = [], sum = 0;
    const flush = () => {
      if (lot.length) bakeJobs.push({ action: 'bake', prop: item.prop, lump: item.lump, pieces: lot, m: { P: item.P, T: item.T, N: item.N, A: item.A } });
      lot = []; sum = 0;
    };
    for (const c of item.pieces) { lot.push(c); sum += pieceArea(c); if (sum > targetChunk) flush(); }
    flush();
  }

  const makeCv = fill => { const c = document.createElement('canvas'); c.width = c.height = side; const g = c.getContext('2d'); g.fillStyle = fill; g.fillRect(0, 0, side, side); return [c, g]; };
  const [look, gLook] = makeCv('#4b4236'), [bend, gBend] = makeCv('#8080ff');

  for (const [swName, swPiece] of Object.entries(swatchMap)) {
    const sw = swName === 'leaf' ? paintLeafSwatch(swPiece.W, swPiece.H) : paintStrawSwatch(swPiece.W, swPiece.H);
    gLook.putImageData(new ImageData(sw.look, swPiece.W, swPiece.H), ...swPiece.at);
    gBend.putImageData(new ImageData(sw.bend, swPiece.W, swPiece.H), ...swPiece.at);
  }

  const baked = await runPool(bakeJobs, 10, (d, tot) => say(`[${atlasName}] Baking textures ${d}/${tot}...`));
  for (const r of baked) for (const q of r.got) {
    gLook.putImageData(new ImageData(q.look, q.W, q.H), ...q.at);
    gBend.putImageData(new ImageData(q.bend, q.W, q.H), ...q.at);
  }
  const t2 = performance.now();

  say(`[${atlasName}] Packing & sealing ${propNames.length} models...`);
  const SKIP_SEAL = new Set(['awningred', 'awninggreen', 'strawpile', 'cabbage', 'inkwell', 'bannerredbell', 'bannerredcross', 'bannergreenbell', 'bannergreencross', 'flagred', 'flaggold', 'flaggreen', 'flaglinen', 'drape', 'scarecrow']);
  const modelMap = {}, triCounts = {};
  let totalSealed = 0;
  for (const prop of propNames) {
    const items = sculpted.filter(s => s.prop === prop);
    const parcel = parcelProp(items, side, swatchMap);
    if (!SKIP_SEAL.has(prop) && !items.some(s => s.both)) totalSealed += sealProp(parcel);
    modelMap[prop] = parcel;
    const rawLen = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)).byteLength;
    triCounts[prop] = Object.values(parcel).reduce((sum, o) => sum + rawLen(o.tri) / 6, 0);
  }

  say(`[${atlasName}] Saving ${atlasName}.json & textures...`);
  const post = (n, d) => fetch('/' + n, { method: 'POST', body: d }).then(r => r.text());
  const half = c => { const s = document.createElement('canvas'); s.width = s.height = side / 2; const g = s.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(c, 0, 0, side / 2, side / 2); return s; };
  if (!window.JUST) await Promise.all([
    post(`${atlasName}.json`, 'x,' + btoa(JSON.stringify(modelMap))),
    post(`${atlasName}.png`, look.toDataURL('image/png')),
    post(`${atlasName}-shape.png`, bend.toDataURL('image/png')),
    post(`${atlasName}-small.jpg`, half(look).toDataURL('image/jpeg', .88)),
    post(`${atlasName}-shape-small.jpg`, half(bend).toDataURL('image/jpeg', .88))
  ]);

  return {
    modelMap, look, bend,
    stats: {
      props: propNames.length, dotsPerInch: +S.toFixed(1), atlasUsedPct: Math.round(used * 100),
      sealedBackTris: totalSealed, sculptMs: Math.round(t1 - t0), bakeMs: Math.round(t2 - t1),
      totalMs: Math.round(performance.now() - t0), tris: triCounts
    }
  };
}

async function makeProps(side = 4096, say = () => {}, only = null) {
  const want = name => !only || only.includes(name);
  const stats = {};

  if (want('props')) {
    const a1 = await buildAtlas('props', PROPS, side, say);
    stats.props = a1.stats;
    say('Rendering Atlas 1 studio contact sheets...');
    initPreview(a1.look, a1.bend);
    await renderSheet(a1.modelMap, 'preview-training.jpg', [
      ['Dummy + kettle hat (front)', [['dummy'], ['hat', [.4, .3, 66.5], [6, 12, -8], 1.08]], [135, 0, 44], [0, 0, 40], 86],
      ['Dummy + hat (3/4 close)', [['dummy'], ['hat', [.4, .3, 66.5], [6, 12, -8], 1.08]], [70, -52, 56], [0, 0, 50], 54],
      ['Headless dummy + sword (front)', [['dummy2'], ['sword', [-1.5, -1.5, 31], [14, 18, -10], 1]], [135, 0, 44], [0, 0, 40], 86],
      ['Headless dummy + sword (3/4)', [['dummy2'], ['sword', [-1.5, -1.5, 31], [14, 18, -10], 1]], [85, 68, 48], [0, 0, 42], 78],
      ['Severed dummy head (close)', [['dummyhead']], [38, -24, 5], [0, 0, 0], 26],
      ['Kettle helmet (close)', [['hat']], [34, -22, 16], [0, 0, 3], 24],
      ['Hanging punch sack (3/4)', [['hungsack']], [54, -36, -14], [0, 0, -16], 42],
      ['Straw pile & sword hilt', [['strawpile'], ['sword', [0, 0, 2], [75, 20, 0], 1]], [62, -40, 22], [10, 0, 6], 44],
    ], 4, 480, 480);

    await renderSheet(a1.modelMap, 'preview-toll.jpg', [
      ['Matous (front)', [['matous']], [132, 0, 48], [4, 0, 45], 84],
      ['Matous (3/4 side & arms)', [['matous']], [95, -92, 52], [10, 0, 45], 82],
      ['Matous skull, hat, feather & hands', [['matous']], [68, -42, 62], [10, 0, 56], 44],
      ['Toll counter — oak wood grain', [['counter']], [120, -75, 48], [0, -10, 22], 90],
      ['Strongbox — oak staves & iron (front)', [['strongbox']], [32, -25, 16], [0, 0, 7], 24],
      ['Strongbox (back 3/4)', [['strongbox']], [-32, 25, 16], [0, 0, 7], 24],
    ], 3, 520, 520);

    await renderSheet(a1.modelMap, 'preview-stalls.jpg', [
      ['Market stall + red awning (3/4)', [['stall'], ['awningred']], [240, -160, 88], [46, 0, 56], 165],
      ['Stall wood planks & counter close-up', [['stall']], [155, -75, 58], [66, 0, 26], 82],
      ['Market stall + green awning (3/4)', [['stall'], ['awninggreen']], [240, 155, 88], [46, 0, 56], 165],
      ['Brass bell (close)', [['bell']], [38, -24, 15], [0, 0, 10], 26],
      ['Tin / silver bell (close)', [['tinbell']], [38, -24, 15], [0, 0, 10], 26],
      ['Bell interior & clapper', [['bell']], [24, -18, -14], [0, 0, 7], 24],
      ['Meat pie (bell crest)', [['pie']], [22, -16, 15], [0, 0, 3], 17],
      ['Meat pie (DO NOT ASK)', [['piefinger']], [22, -16, 16], [0, 0, 4], 18],
    ], 4, 480, 480);
  }

  if (want('props2')) {
    const a2 = await buildAtlas('props2', PROPS2, side, say);
    stats.props2 = a2.stats;
    say('Rendering Atlas 2 studio contact sheets...');
    initPreview(a2.look, a2.bend);
    await renderSheet(a2.modelMap, 'preview-shields.jpg', [
      ['Red Bell shield', [['shieldredbell']], [56, -28, 22], [2, 0, 19], 46],
      ['Red Band shield', [['shieldredband']], [56, -28, 22], [2, 0, 19], 46],
      ['Red Cross shield', [['shieldredcross']], [56, -28, 22], [2, 0, 19], 46],
      ['Green Bell shield', [['shieldgreenbell']], [56, -28, 22], [2, 0, 19], 46],
      ['Green Band shield', [['shieldgreenband']], [56, -28, 22], [2, 0, 19], 46],
      ['Green Cross shield', [['shieldgreencross']], [56, -28, 22], [2, 0, 19], 46],
    ], 3, 460, 520);

    await renderSheet(a2.modelMap, 'preview-heraldry.jpg', [
      ['Red Bell Kingdom Banner (front 3/4)', [['bannerredbell']], [128, -56, -42], [2, 0, -48], 122],
      ['Red Cross Kingdom Banner (3/4)', [['bannerredcross']], [128, -56, -42], [2, 0, -48], 122],
      ['Green Bell Kingdom Banner (3/4)', [['bannergreenbell']], [128, -56, -42], [2, 0, -48], 122],
      ['Green Cross Kingdom Banner (3/4)', [['bannergreencross']], [128, -56, -42], [2, 0, -48], 122],
      ['Banner Crest Close-Up (Zvonov Bell)', [['bannerredbell']], [68, -24, -36], [2, 0, -40], 54],
      ['Festival Pennant Flags (Red/Gold/Green/Linen)', [
        ['flagred', [0, -30, 0]], ['flaggold', [0, -10, 0]], ['flaggreen', [0, 10, 0]], ['flaglinen', [0, 30, 0]]
      ], [86, -28, -10], [0, 0, -12], 56],
    ], 3, 520, 560);

    await renderSheet(a2.modelMap, 'preview-nature-table.jpg', [
      ['Round Leafy Cabbage (3/4 top)', [['cabbage']], [18, -14, 15], [0, 0, 4.2], 14.5],
      ['Round Leafy Cabbage (side)', [['cabbage']], [20, 8, 7], [0, 0, 4.2], 14],
      ['Hanging Dried Herb Bundle', [['herbs']], [24, -14, 9], [0, 0, 7.5], 20],
      ['Glazed Stoneware Jug & Loaf', [['jug', [0, -6, 0]], ['loaf', [2, 7, 0]]], [32, -16, 15], [0, 0, 5], 22],
      ['Brass & Silver Goblets + Plates', [
        ['plate', [0, -8, 0]], ['goblet', [0, -8, .8]], ['brassplate', [0, 8, 0]], ['silvergoblet', [0, 8, .8]]
      ], [30, -16, 15], [0, 0, 4], 22],
      ['Feathered Pigeon (close)', [['pigeon']], [22, -18, 10], [-1, 0, 4.5], 16],
      ['Weathered Oak Quintain Post', [['quintain']], [140, -105, 58], [0, 0, 46], 112],
      ['Toll Inkwell & Goose Quill', [['inkwell']], [18, -14, 10], [-1, 0, 5], 15],
    ], 4, 460, 460);
  }

  if (want('props3')) {
    const a3 = await buildAtlas('props3', PROPS3, side, say);
    stats.props3 = a3.stats;
    say('Rendering Atlas 3 studio contact sheets (structures & carts)...');
    initPreview(a3.look, a3.bend);
    await renderSheet(a3.modelMap, 'preview-wood-structures.jpg', [
      ['Weathered Toll Booth Structure (3/4)', [['tollbooth']], [225, -145, 76], [8, 0, 52], 155],
      ['Tipped / Crashed Cart + Wheel (3/4)', [['crashedcart'], ['wheel', [21, -2, 59], [-90, 0, 0], 1]], [-145, -125, 68], [8, 10, 28], 138],
      ['Upright Handcart + Wheels (3/4)', [['cart'], ['wheel', [-31, 4, 22]], ['wheel', [31, 4, 22]]], [165, -135, 64], [0, -12, 28], 132],
      ['Iron-Banded Spoked Oak Wheel', [['wheel']], [66, -34, 12], [0, 0, 0], 54],
      ['Weathered Oak Pillory (carved holes)', [['pillory']], [140, -96, 66], [0, 0, 50], 122],
      ['Striped Toll Pole & Stone Counterweight', [['tollpole']], [155, -70, 58], [0, 25, 48], 135],
      ['Price Board Frame + Shingled Cap', [['priceboard']], [155, -88, 66], [0, 0, 58], 135],
      ['Noticeboard Frame + Rain Hood', [['noticeboard']], [145, -88, 60], [4, 0, 52], 125],
    ], 4, 480, 480);
  }

  if (want('props4')) {
    const a4 = await buildAtlas('props4', PROPS4, side, say);
    stats.props4 = a4.stats;
    say('Rendering Atlas 4 studio contact sheets (chapel & yard furniture)...');
    initPreview(a4.look, a4.bend);
    await renderSheet(a4.modelMap, 'preview-wood-furniture.jpg', [
      ['Chapel Pew — Gothic Finials (3/4)', [['pew']], [115, -96, 48], [8, 0, 24], 94],
      ['Chapel Pew — Wood Grain Close-Up', [['pew']], [56, -42, 34], [8, 22, 28], 48],
      ['Medieval 3-Plank Trestle Table', [['table']], [86, -68, 42], [0, 0, 16], 66],
      ['Weathered Oak Trestle Bench', [['bench']], [72, -56, 30], [0, 0, 10], 54],
      ['Ladder-Back Oak Chair', [['chair']], [54, -42, 32], [0, 0, 20], 52],
      ['Arched Oak & Iron Storage Chest', [['chest']], [56, -42, 24], [0, 0, 10], 42],
      ['Lord Snogomir Gothic Throne', [['throne']], [98, -72, 54], [8, 0, 40], 96],
      ['Oak Spear Rack, Spears & Halberd', [['spearrack']], [115, -75, 62], [6, 0, 50], 112],
      ['Weathered Wheelbarrow + Soil', [['barrow']], [95, -78, 42], [-2, 0, 18], 76],
      ['Wrought-Iron Floor Candlestick', [['candlestick']], [64, -42, 30], [0, 0, 24], 58],
    ], 5, 420, 440);
  }

  if (want('props5')) {
    const a5 = await buildAtlas('props5', PROPS5, side, say);
    stats.props5 = a5.stats;
    say('Rendering Atlas 5 studio contact sheet (siege, decay & storytelling)...');
    initPreview(a5.look, a5.bend);
    await renderSheet(a5.modelMap, 'preview-siege-decay.jpg', [
      ['Corner Timber & Masonry Debris Pile', [['debris']], [88, -62, 46], [0, 0, 9], 64],
      ['Walk-Over Floor Splinters & Pebbles', [['scatter']], [74, -46, 54], [0, 0, 2], 62],
      ['Failed Medieval Furniture Barricade', [['barricade']], [118, -76, 56], [0, 0, 24], 94],
      ['Overhanging Timber Scaffold Frame', [['scaffold']], [175, -135, 86], [20, 0, 62], 145],
      ['Broken Palisade Chokepoint Fence', [['fence']], [115, -72, 46], [0, 0, 26], 84],
      ['Smoldering Charred Burn Pile & Embers', [['burnpile']], [78, -56, 44], [0, 0, 7], 58],
      ['Splintered Boarded Zombie Breach', [['breach']], [105, -55, 42], [4, 0, 38], 92],
      ['Torn Soot-Stained Castle Drapery', [['drape']], [102, -48, -42], [2, 0, -45], 102],
    ], 5, 420, 440);
  }

  if (want('props6')) {
    const a6 = await buildAtlas('props6', PROPS6, side, say);
    stats.props6 = a6.stats;
    say('Taking pictures of atlas 6...');
    initPreview(a6.look, a6.bend);
    await renderSheet(a6.modelMap, 'preview-village.jpg', [
      ['Fallen guard', [['fallen']], [30, -78, 74], [0, 3, 3], 78],
      ['Fallen guard, close', [['fallen']], [48, 30, 34], [12, 2, 5], 40],
      ['Crawling guard', [['fallen2']], [44, -78, 66], [0, -2, 3], 84],
      ['Crawling guard, close', [['fallen2']], [60, -34, 34], [16, -2, 4], 44],
      ['Scarecrow', [['scarecrow']], [150, -62, 62], [0, 0, 42], 98],
      ['Scarecrow, close', [['scarecrow']], [66, 26, 62], [0, 2, 62], 46],
      ['Washtub', [['washtub']], [46, -36, 44], [0, -2, 15], 48],
      ['Dye tubs', [['dyetubred', [0, -20, 0]], ['dyetubgreen', [0, 20, 0], [0, 200, 0]]], [74, -40, 58], [0, 0, 13], 82],
      ['Hens', [['hen', [0, -9, 0], [0, 20, 0]], ['whitehen', [0, 10, 0], [0, -40, 0]]], [36, -20, 20], [0, 0, 8], 34],
      ['Beehive and pot', [['skep', [0, -12, 0]], ['pot', [0, 12, 0], [0, 20, 0], 1.2]], [52, -18, 30], [0, 0, 11], 46],
    ], 4, 520, 480);
  }

  if (want('props7')) {
    const a7 = await buildAtlas('props7', PROPS7, side, say);
    stats.props7 = a7.stats; say('Taking pictures of atlas 7...'); initPreview(a7.look, a7.bend);
    await renderSheet(a7.modelMap, 'preview-wardrobe.jpg', [
      ['The rail', [['robestand'], ['robeking', [0, -17, 66], [0, 8, 0]], ['robegreen', [0, 5, 66], [0, -48, 0]], ['robecloak', [0, 17, 66], [0, -58, 0]], ['nightshirt', [0, 28, 66], [0, -62, 0]]], [120, -24, 62], [0, 0, 38], 92],
      ['Robe', [['robeking']], [80, -22, -14], [0, 0, -28], 64], ['Green robe', [['robegreen']], [80, 24, -14], [0, 0, -28], 64], ['Cloak', [['robecloak']], [80, -22, -14], [0, 0, -28], 64], ['Nightshirt', [['nightshirt']], [80, 22, -10], [0, 0, -22], 54],
      ['Boots', [['boots', [0, -18, 0]], ['redboots', [0, 0, 0]], ['pointyshoes', [0, 17, 0]]], [52, -20, 30], [2, 0, 6], 44], ['Hats', [['kinghat', [0, -11, 0]], ['hoodhat', [0, 11, 0]]], [44, -12, 24], [0, 0, 3], 38], ['Mirror', [['mirror']], [95, -34, 62], [0, 0, 42], 92],
    ], 4, 520, 520);
    await renderSheet(a7.modelMap, 'preview-solar.jpg', [
      ['Tapestry frame', [['loom']], [105, -48, 60], [0, 0, 42], 100], ['Spinning wheel', [['spinwheel']], [20, 72, 44], [-1, 0, 25], 60], ['Harp', [['harp']], [16, 76, 40], [10, 0, 31], 68], ['Cradle', [['cradle']], [46, -36, 40], [0, 0, 15], 46], ['Yarn', [['yarnbasket']], [34, -18, 24], [3, 0, 7], 32], ['Stool', [['stool']], [36, -18, 26], [0, 0, 9], 30],
      ['Window seat', [['windowseat'], ['seatred', [0, 0, 17]]], [90, -34, 46], [8, 0, 16], 62], ['Curtain', [['curtainred', [0, -12, 130]], ['curtaingreen', [0, 12, 130]]], [150, -20, 80], [0, 0, 65], 145], ['Chandelier', [['candlewheel'], ['chain', [0, 0, 32]]], [70, -20, -24], [0, 0, 14], 66], ['Chandelier, above', [['candlewheel']], [44, -40, 38], [0, 0, 5], 62], ['Screen', [['screen']], [150, -50, 66], [0, 0, 50], 125],
    ], 4, 520, 520);
  }

  if (want('props8')) {
    const a8 = await buildAtlas('props8', PROPS8, side, say);
    stats.props8 = a8.stats; say('Taking pictures of atlas 8...'); initPreview(a8.look, a8.bend);
    const rows = [1, 2, 3, 4, 5, 2, 4, 1, 3, 5, 1, 4, 3, 2, 5].map((k, i) => ['books' + k, [1.6, 17 - 17 * (i % 3), 7 + 20 * Math.floor(i / 3)]]);
    await renderSheet(a8.modelMap, 'preview-library.jpg', [
      ['Bookcase', [['bookcase'], ...rows, ['ladder']], [170, -56, 74], [6, 0, 58], 136], ['Books', [['bookcase'], ...rows], [62, -18, 60], [6, 2, 52], 52], ['Low bookcase', [['bookcaselow'], ...rows.slice(0, 12)], [140, 46, 60], [6, 0, 50], 112],
      ['Council table', [['counciltable'], ['valley', [0, 14, 31]]], [170, -130, 120], [0, 0, 22], 150], ['The valley', [['valley']], [62, -30, 50], [-3, 2, 4], 64], ['The valley, castle', [['valley']], [34, 30, 24], [-4, 14, 6], 32],
    ], 3, 640, 560);
    await renderSheet(a8.modelMap, 'preview-beds.jpg', [
      ['The King\'s bed', [['fourposter']], [150, -120, 96], [0, 0, 44], 128], ['Bed, close', [['fourposter']], [60, -70, 58], [-10, 0, 32], 66], ['Cots', [['cotred', [0, -24, 0]], ['cotgreen', [0, 24, 0]]], [92, -40, 74], [0, 0, 12], 92], ['Bearskin', [['pelt']], [84, -40, 62], [2, 0, 0], 86],
      ['Bath', [['bathtub'], ['bathtent', [0, 0, 60]]], [150, -90, 100], [0, 0, 70], 165], ['Bath, close', [['bathtub']], [66, -40, 66], [0, 0, 14], 74], ['Towels', [['towelrail']], [72, -28, 44], [0, 0, 20], 58], ['Basin and fur', [['basin', [0, 0, 24]], ['furthrow', [-10, 0, 0]]], [60, -24, 50], [0, 0, 17], 54],
    ], 4, 520, 520);
  }

  if (want('props9')) {
    const a9 = await buildAtlas('props9', PROPS9, side, say);
    stats.props9 = a9.stats; say('Taking pictures of atlas 9...'); initPreview(a9.look, a9.bend);
    await renderSheet(a9.modelMap, 'preview-rooms2.jpg', [
      ['Orrery (Star Room)', [['orrery']], [120, -68, 72], [0, 0, 44], 106],
      ['Celestial Star Chart', [['starchart']], [64, -22, 8], [1, 0, 0], 52],
      ['Carved Toy Horse', [['toyhorse']], [38, -28, 22], [2, 0, 15], 34],
      ['Toy Castle & Lead Knights', [['toysoldiers']], [44, -28, 28], [-2, 0, 8], 38],
      ['Snogomir Game Table & Chess', [['gametable']], [96, -54, 62], [0, 0, 20], 80],
      ['Medieval War Crossbow', [['crossbow']], [30, -22, 22], [2, 0, 3], 32],
      ['Bolt Keg & Feathered Bolts', [['boltbarrel']], [52, -32, 34], [0, 0, 18], 44],
      ['Watchman Straw Bed & Fur', [['strawbed']], [78, -56, 48], [0, 0, 6], 74],
      ['Crimson Armour & Skull Helm', [['armourred']], [106, -42, 54], [2, 0, 40], 88],
      ['Green Armour & Skull Helm', [['armourgreen']], [106, 42, 54], [2, 0, 40], 88],
      ['Mounted Stag Skull & Antlers', [['antlers']], [78, -42, 24], [5, 0, 16], 66],
      ['Gothic Reading Lectern', [['lectern']], [68, -44, 38], [0, 0, 24], 58],
    ], 4, 520, 520);
  }

  if (want('props10')) {
    const a10 = await buildAtlas('props10', PROPS10, side, say);
    stats.props10 = a10.stats; say('Taking pictures of atlas 10...'); initPreview(a10.look, a10.bend);
    await renderSheet(a10.modelMap, 'preview-doors.jpg', [
      ['Wall-Building Oak Door', [['walldoor']], [132, -52, 54], [2, 0, 46], 108],
      ['Closed Shuttered Window', [['winshutter']], [70, -34, 14], [2, 0, 0], 56],
      ['Open Lit Leaded Window', [['winopen']], [96, -40, 18], [2, 0, 0], 72],
      ['Village Double House Door', [['housedoor']], [175, -72, 68], [2, 0, 60], 144],
      ['Tithe Barn Double Z-Doors', [['barndoor']], [235, -95, 22], [2, 0, 2], 192],
      ['Village Shuttered Window', [['shellwin']], [94, -44, 18], [2, 0, 0], 74],
      ['Wayside Chapel Lancet Window', [['chapelwin']], [88, -38, 16], [2, 0, 2], 70],
      ['Walk-In Open Window Frame', [['winframe'], ['shutter', [2.5, -34, 0]], ['shutter', [2.5, 34, 0], [0, 0, 0]]], [128, -56, 22], [-4, 0, 0], 98],
      ['Swinging Double Door (Closed)', [['doorleafl', [0, -56, 0]], ['doorleafr', [0, 56, 0]]], [185, -72, 66], [0, 0, 56], 150],
      ['Swinging Double Door (Back Z-Brace)', [['doorleafl', [0, -56, 0]], ['doorleafr', [0, 56, 0]]], [-185, -72, 66], [0, 0, 56], 150],
    ], 5, 480, 500);
  }

  if (want('props11')) {
    const a11 = await buildAtlas('props11', PROPS11, side, say);
    stats.props11 = a11.stats; say('Taking pictures of atlas 11...'); initPreview(a11.look, a11.bend);
    await renderSheet(a11.modelMap, 'preview-yard2.jpg', [
      ['High Altar Gothic Cross', [['altarcross']], [44, -22, 22], [0, 0, 17], 40],
      ['High Altar Brass Candlestick', [['altarcandle']], [26, -16, 14], [0, 0, 9], 24],
      ['High Altar Reliquary Casket', [['reliquary']], [28, -20, 14], [0, 0, 8], 26],
      ['Chopping Block & Wedged Axe', [['choppingblock']], [62, -44, 34], [-4, 0, 18], 52],
      ['Sawhorse, Log & Crosscut Saw', [['sawhorse']], [106, -68, 48], [0, 0, 20], 92],
      ['Medieval Farm Goose', [['goose']], [40, -28, 18], [2, 0, 13], 34],
      ['Curled Sleeping Barn Cat', [['cat']], [24, -18, 14], [1, 0, 4], 24],
      ['Havel\'s Label-Eating Goat', [['goat']], [78, -58, 34], [6, 0, 23], 66],
      ['Bound Oak Tonic Tankard', [['mug']], [18, -14, 10], [0, 1, 5], 16],
      ['Hammered Copper Alembic Still', [['stillpot']], [132, -88, 66], [0, 18, 40], 116],
      ['Wrought-Iron Hanging Lantern', [['lantern']], [34, -22, 16], [0, 0, 11], 32],
      ['Tripod Iron Fire Brazier', [['firebasket']], [68, -46, 36], [0, 0, 24], 58],
    ], 4, 520, 520);
  }

  return stats;
}
