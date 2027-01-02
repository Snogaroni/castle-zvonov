// Takes pictures of the browser castle (docs/castle-3d.html) for checking. In its console:
//   document.head.append(Object.assign(document.createElement('script'), { src: 'http://localhost:8796/look.js' }))
// await ready(); await snap('draft-x.jpg', [at('Table', x, y, floor, seen from this many degrees, how far away, eye height, aim height)], columns, wide, high, brightness)
window.ready = () => new Promise(r => { const t = performance.now(), q = setInterval(() => { if (built || performance.now() - t > 25000) { clearInterval(q); showLabels = false; r(); } }, 200); });
window.snap = async (name, views, cols = 3, W = 700, H = 445, bright = 1) => {
  const s = document.createElement('canvas'); s.width = cols * W; s.height = Math.ceil(views.length / cols) * H; const g = s.getContext('2d'); g.font = '600 17px sans-serif'; orbit.on = false; const was = sharp; sharp = 1;
  views.forEach(([label, x, y, z, yaw, pitch, up = 60], i) => { p.x = x; p.y = y; p.z = z; p.eye = z + up; p.yaw = yaw * Math.PI / 180; p.pitch = pitch * Math.PI / 180; draw(3 + i); const X = i % cols * W, Y = Math.floor(i / cols) * H; g.filter = `brightness(${bright})`; g.drawImage(view, X, Y, W, H); g.filter = 'none'; g.fillStyle = 'rgba(0,0,0,.6)'; g.fillRect(X, Y, g.measureText(label).width + 18, 26); g.fillStyle = '#fff'; g.fillText(label, X + 9, Y + 19); });
  sharp = was; await fetch('http://localhost:8796/' + name, { method: 'POST', mode: 'no-cors', body: s.toDataURL('image/jpeg', .9) }); return [s.width, s.height];
};
window.at = (label, x, y, z, from, far, up = 55, aim = 14) => { const a = from * Math.PI / 180; return [label, x + Math.cos(a) * far, y + Math.sin(a) * far, z, from + 180, -Math.atan2(up - aim, far) * 180 / Math.PI, up]; };
