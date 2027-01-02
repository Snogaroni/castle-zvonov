// The bust portrait, turned level and laid out in inches: y across (his left is to the right), z up
const REF = { S: 37.3, u0: 515, v0: 640, z0: 118.2, roll: 2.8 * Math.PI / 180 };
const toPix = (y, z) => { const a = y * REF.S, b = (REF.z0 - z) * REF.S - REF.v0, c = Math.cos(REF.roll), s = Math.sin(REF.roll); return [REF.u0 + a * c + b * s, REF.v0 - a * s + b * c]; };   // where a spot on his face is in the picture
const load = s => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(Error('no ' + s)); i.src = s + '?' + Math.random(); });
async function refCanvas(k, y1, y2, z1, z2) {  // k dots to an inch
  const im = await load('pics/mad-king.jpg'), s = document.createElement('canvas'); s.width = im.width; s.height = im.height; const q = s.getContext('2d'); q.drawImage(im, 0, 0); const D = q.getImageData(0, 0, im.width, im.height).data;
  const W = Math.round((y2 - y1) * k), H = Math.round((z2 - z1) * k), c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d'), I = g.createImageData(W, H);
  for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const [u, v] = toPix(y1 + (i + .5) / k, z2 - (j + .5) / k), a = Math.floor(u), b = Math.floor(v), p = u - a, r = v - b; for (let m = 0; m < 3; m++) { const at = (x, y) => D[(clamp(y, 0, im.height - 1) * im.width + clamp(x, 0, im.width - 1)) * 4 + m]; I.data[(j * W + i) * 4 + m] = (at(a, b) * (1 - p) + at(a + 1, b) * p) * (1 - r) + (at(a, b + 1) * (1 - p) + at(a + 1, b + 1) * p) * r; } I.data[(j * W + i) * 4 + 3] = 255; }
  g.putImageData(I, 0, 0); return c;
}
function grid(c, k, y1, y2, z1, z2, step = 1) { const g = c.getContext('2d'); g.lineWidth = 1; g.font = '11px sans-serif'; for (let y = Math.ceil(y1); y <= y2; y += step) { g.strokeStyle = y % 5 ? '#fff4' : '#0ffb'; g.beginPath(); g.moveTo((y - y1) * k, 0); g.lineTo((y - y1) * k, c.height); g.stroke(); g.fillStyle = '#0ff'; g.fillText(y, (y - y1) * k + 2, 11); } for (let z = Math.ceil(z1); z <= z2; z += step) { g.strokeStyle = z % 5 ? '#fff4' : '#0ffb'; g.beginPath(); g.moveTo(0, (z2 - z) * k); g.lineTo(c.width, (z2 - z) * k); g.stroke(); g.fillStyle = '#0ff'; g.fillText(z, 2, (z2 - z) * k - 2); } return c; }
const send = (c, n) => fetch('/' + n, { method: 'POST', body: c.toDataURL('image/jpeg', .92) }).then(r => r.text());
