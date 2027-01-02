// The altar's three panels, its red cloth, the long rug, and every stain on the floors and walls.
// The figures and bells are modelled first (the two programs in SCENE), so the light on them is right. Then everything is
// painted over with thousands of brush strokes, from a wide brush down to a fine one, and aged: cracks, varnish, grime.
// Uses noise, mix, clamp, ramp from tools/statue/clay.js and dice from letters.js.

(() => {
const QUAD = `#version 300 es
in vec2 aAt; out vec2 vAt; void main() { vAt = aAt * .5 + .5; gl_Position = vec4(aAt, 0., 1.); }`;
const NOISE = `
float h1(vec3 p) { p = fract(p * vec3(.1031, .1030, .0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
float ns(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(mix(h1(i), h1(i + vec3(1,0,0)), f.x), mix(h1(i + vec3(0,1,0)), h1(i + vec3(1,1,0)), f.x), f.y), mix(mix(h1(i + vec3(0,0,1)), h1(i + vec3(1,0,1)), f.x), mix(h1(i + vec3(0,1,1)), h1(i + vec3(1,1,1)), f.x), f.y), f.z); }
float fb(vec3 p) { float s = 0., a = .5; for (int i = 0; i < 5; i++) { s += a * ns(p); p = p * 2.03 + 7.1; a *= .5; } return s; }`;

const SCENE = what => `#version 300 es
precision highp float; precision highp int;
in vec2 vAt; out vec4 o;
uniform vec2 uPx; uniform vec4 uView; uniform float uSide, uYaw; uniform vec3 uRobe, uCope, uLine, uHair; uniform int uHat, uHold; uniform sampler2D uText;
${NOISE}
float sm(float a, float b, float k) { float h = max(k - abs(a - b), 0.) / k; return min(a, b) - h * h * k * .25; }
float sx(float a, float b, float k) { return -sm(-a, -b, k); }
float ell(vec3 p, vec3 r) { float a = length(p / r), b = length(p / (r * r)); return a * (a - 1.) / max(b, 1e-5); }
float cap(vec3 p, vec3 a, vec3 b, float r, float s) { vec3 q = p - a, d = b - a; float h = clamp(dot(q, d) / dot(d, d), 0., 1.); return length(q - d * h) - mix(r, s, h); }
float box(vec3 p, vec3 b, float r) { vec3 q = abs(p) - b + r; return length(max(q, 0.)) + min(max(q.x, max(q.y, q.z)), 0.) - r; }
mat2 rot(float a) { float c = cos(a), s = sin(a); return mat2(c, s, -s, c); }
vec2 nearer(vec2 a, vec2 b) { return a.x < b.x ? a : b; }
${what === 'bell' ? `
float side(float y) { return y < 1.6 ? mix(17., 16.5, y / 1.6) : y < 5. ? mix(16.5, 14.1, (y - 1.6) / 3.4) : y < 10. ? mix(14.1, 12., (y - 5.) / 5.) : y < 17. ? mix(12., 10.7, (y - 10.) / 7.) : y < 27. ? mix(10.7, 9.7, (y - 17.) / 10.) : 9.7 * sqrt(max(0., 1. - pow((y - 27.) / 4.4, 2.))); }
vec2 map(vec3 p) {
  vec3 q = p; float r = length(q.xz), y = q.y, a = atan(q.x, q.z);
  float s = side(clamp(y, 0., 31.3)), rings = 0.;
  rings += .42 * exp(-pow((y - 1.7) * 2.6, 2.)) + .3 * exp(-pow((y - 3.) * 3.4, 2.)) + .32 * exp(-pow((y - 20.4) * 3.6, 2.)) + .32 * exp(-pow((y - 25.9) * 3.6, 2.)) + .2 * exp(-pow((y - 7.4) * 4., 2.));
  float band = y > 20.9 && y < 25.4 ? texture(uText, vec2(fract(a / 6.28318 * 1. + .5), (25.4 - y) / 4.5)).r * .3 : 0.;
  float cr = min(max(abs(q.x) - .55, abs(y - 13.9) - 3.6), max(abs(q.x) - 2.3, abs(y - 15.2) - .55));      // a cross on its front
  float orb = abs(length(vec2(q.x, y - 14.2)) - 5.1) - .22;
  if (q.z > 0.) rings += .42 * smoothstep(.25, -.15, cr) + .28 * smoothstep(.2, -.1, orb);
  float d = (r - s - rings - band) * .66;
  d = max(d, -y); d = max(d, y - 31.2);
  float hollow = (r - s + 1.7) * .66; d = max(d, -max(hollow, y - 27.));
  vec2 m = vec2(d, 11.);
  m = nearer(m, vec2(min(cap(q, vec3(0, 26, 0), vec3(.6, -1., 0), .7, .8), ell(q - vec3(.7, -2.4, 0), vec3(2.5, 2.9, 2.5))), 13.));
  vec3 c = q - vec3(0, 31.4, 0); c.x = abs(c.x);                                                            // the loops it hangs from
  float loops = length(vec2(length((c - vec3(2.1, 1.2, 0)).xy / vec2(1., 1.35)) - 1.7, c.z)) - .62;
  loops = min(loops, length(vec2(length((c - vec3(0, 1.4, 0)).zy / vec2(1., 1.35)) - 1.9, c.x)) - .66);
  m = nearer(m, vec2(loops * .7, 11.));
  if (uHold == 0) { m = nearer(m, vec2(box(q - vec3(0, 37.2, 0), vec3(13.4, 2.3, 2.4), .35) - .12 * ns(vec3(q.x * .5, q.y * 4., q.z * 4.)), 12.));
  c = q - vec3(0, 37.2, 0); c.x = abs(abs(c.x) - 3.4);
  m = nearer(m, vec2(box(c, vec3(.75, 2.75, 2.8), .15), 13.)); }
  return m;
}` : `
vec3 toHead(vec3 p) { vec3 q = p - vec3(0, 32.6, .5); q.xz = rot(-.16) * q.xz; q.xy = rot(-.1) * q.xy; q.yz = rot(.27) * q.yz; return q; }
float face(vec3 q) {
  q.x = abs(q.x);
  float d = ell(q - vec3(0, .7, -.35), vec3(2.1, 2.45, 2.5));
  d = sm(d, ell(q - vec3(0, -.85, .35), vec3(1.5, 2.25, 1.75)), .9);
  d = sm(d, length(q - vec3(0, -2.5, 1.25)) - .5, .7);
  d = sm(d, length(q - vec3(.9, -.6, 1.15)) - .74, .7);
  d = sm(d, cap(q, vec3(.25, .66, 1.98), vec3(1.2, .58, 1.5), .24, .18), .4);
  d = sx(d, -(length(q - vec3(.8, .1, 2.35)) - .46), .35);
  d = sm(d, length(q - vec3(.78, .02, 1.6)) - .5, .08);
  d = sm(d, cap(q, vec3(0, .5, 1.95), vec3(0, -.7, 2.5), .18, .27), .28);
  d = sm(d, length(q - vec3(.24, -.8, 2.2)) - .2, .18);
  d = sm(d, ell(q - vec3(0, -1.45, 1.84), vec3(.6, .15, .34)), .1);
  d = sm(d, ell(q - vec3(0, -1.75, 1.8), vec3(.48, .18, .34)), .1);
  return sm(d, cap(q, vec3(0, -1.4, -.5), vec3(0, -6., -.5), 1.12, 1.4), .5);
}
float hands(vec3 p, vec3 at) {                                    // palm to palm, pointing up
  vec3 q = p - at; q.xz = rot(.75) * q.xz; q.yz = rot(-.22) * q.yz; q.x = abs(q.x);
  float d = ell(q - vec3(.36, 0, 0), vec3(.42, 1.25, .95));
  for (int i = 0; i < 4; i++) { float z = (float(i) - 1.5) * .46, l = i == 0 || i == 3 ? 1.7 : 2.15; d = sm(d, cap(q, vec3(.3, .8, z), vec3(.2, .8 + l, z * .8), .25, .17), .14); }
  d = sm(d, cap(q, vec3(.35, -.2, .8), vec3(.22, 1.3, 1.15), .27, .2), .16);
  return sm(d, cap(q, vec3(.45, -1., -.1), vec3(1.1, -3., -.6), .58, .75), .4);
}
vec2 map(vec3 p) {
  p.xz = rot(uYaw) * p.xz;
  vec3 H = vec3(uHold == 1 ? -1.6 * uSide : 0., 24.3, 6.2), q = toHead(p), s = vec3(abs(p.x), p.yz);
  float y = p.y, a = atan(p.x, p.z), len = length(p.xz * vec2(1., 1.22));
  vec2 m = vec2(face(q), 1.);
  // the robe
  float r = y > 21. ? mix(3.1, 3.9, smoothstep(21., 25.5, y)) : mix(3.1, 7.6, pow(clamp((21. - y) / 24., 0., 1.), .75));
  float am = .12 + 1.05 * smoothstep(24., 6., y);
  float f = .75 - 1.5 * pow(abs(sin(a * 4. + .7 * sin(y * .15) + .6)), .6) + .3 * sin(a * 13. + y * .1 + 2.) + .35 * sin(a * 3. - y * .06);
  float d = (len - r - f * am) * .55; d = sx(d, y - 27., 1.6);
  d = sm(d, cap(s, vec3(1.2, 27., -.3), vec3(4.2, 25.6, -.3), 1.5, 1.7), 1.2);
  vec3 E = vec3(5.3, 20.2, 2.4), h = vec3(H.x * sign(p.x) + .9, H.y - 2.6, H.z - .9);
  float fold = .2 * (1. - 2. * abs(sin(s.y * .95 + s.z * .6 + s.x * .4))) + .12 * sin(s.y * 3.1 - s.x * 2.);
  float arm = sm(cap(s, vec3(4.2, 25.4, -.2), E, 1.6, 1.75), cap(s, E, h, 1.75, 1.25), .7) - fold * .55;
  arm = sm(arm, ell(s - vec3(4., 17.3, 3.6), vec3(1.5, 4.4, 1.5)) - fold, 1.3);                               // wide sleeves that hang down
  arm = max(arm, -(length(s - h - vec3(-.5, .9, .5)) - 1.05));
  m = nearer(m, vec2(d, 2.)); m = nearer(m, vec2(arm * .7, 2.));
  m = nearer(m, vec2(length(vec2(len - r - .35, y - 20.6)) - .5, 5.));                                        // belt
  m = nearer(m, vec2(hands(p, H), 1.));
  // the cope: open at the front, with a gold edge
  float rc = r + 1.5 + .05 * max(0., 24. - y), fc = .7 - 1.3 * pow(abs(sin(a * 3.5 + 1. + .5 * sin(y * .11))), .65) + .3 * sin(a * 11. - y * .08);
  float wide = .5 + .036 * clamp(26. - y, 0., 26.), cut = (wide - abs(a)) * max(len, 1.);
  float cope = max(abs(len - rc - fc * am * .8) - .26, cut); cope = sx(cope, y - 27.4, 1.);
  cope = sm(cope, max(cap(s, vec3(1.9, 27.5, -.5), vec3(4.7, 26., -.4), 1.6, 1.9), cut), .8);
  m = nearer(m, vec2(cope * .5, cut > -1.15 ? 5. : len < rc + fc * am * .8 - .1 ? 4. : 3.));
  vec3 n = p - vec3(0, 27.5, .2); n.yz = rot(.25) * n.yz;
  m = nearer(m, vec2(length(vec2(length(n.xz * vec2(1., 1.1)) - 2.5, n.y)) - .62, uHat == 2 ? 5. : 3.));
  m = nearer(m, vec2(ell(p - vec3(0, 25.6, 4.6), vec3(1., 1., .45)), 5.)); m = nearer(m, vec2(ell(p - vec3(0, 25.6, 5.), vec3(.5, .5, .3)), 7.));
  // hair, and what's on it
  vec3 k = vec3(abs(q.x), q.yz);
  float wave = .13 * sin(q.y * 2.6 + 3. * ns(q * .6)) + .1 * sin(atan(q.x, q.z) * 26. + q.y * 1.7) + .06 * sin(q.x * 14. + q.y * 2.);
  if (uHat != 1) {
    float hr = ell(k - vec3(0, .8, -.6), vec3(2.55, 2.85, 2.9)); hr = sx(hr, -ell(k - vec3(0, -1.15, 2.7), vec3(1.72, 3.05, 2.3)), .35);
    hr = sm(hr, cap(k, vec3(2.1, .2, .1), vec3(2.55, -3., .1), .85, .9), .6); hr = sm(hr, cap(k, vec3(2.55, -3., .1), vec3(2.5, -6.6, .9), .9, .42), .5);
    m = nearer(m, vec2((hr - wave) * .7, 6.));
  } else {
    float v = ell(k - vec3(0, .55, -.5), vec3(2.75, 3.05, 3.05)); v = sm(v, cap(k, vec3(1.6, 0, -.6), vec3(3.1, -6.3, -.3), 1.6, 1.9), 1.2);
    v = sx(v, -ell(k - vec3(0, -.75, 2.6), vec3(1.5, 2.35, 2.5)), .25); v -= .1 * sin(k.x * 5. + q.y * .7) * smoothstep(0., -3., q.y);
    m = nearer(m, vec2(v * .8, 10.));
  }
  if (uHat == 0) { vec3 c = q - vec3(0, 1.75, .1); c.yz = rot(-.18) * c.yz; m = nearer(m, vec2(length(vec2(length(c.xz * vec2(1., .93)) - 2.36, c.y)) - .17, 5.)); m = nearer(m, vec2(length(c - vec3(0, .1, 2.6)) - .33, 7.)); }
  if (uHat == 2) { vec3 c = q - vec3(0, 3.9, -.1); float w = 2.35 * (1. - pow(clamp((c.y + 1.9) / 6.1, 0., 1.), 1.9)); float mi = max(max(abs(c.x) - w, abs(c.z) - 1.75 * (1. - .16 * max(c.y, 0.))), -c.y - 1.9); m = nearer(m, vec2(mi * .7, abs(c.x) < .36 || c.y < -1.05 || abs(c.x) > w - .32 ? 5. : 10.)); }
  if (uHold == 1) { vec3 c = p - H - vec3(-.5 * uSide, 0, .5); m = nearer(m, vec2(cap(c, vec3(0, -3., 0), vec3(0, 6.2, 0), .52, .46), 8.)); m = nearer(m, vec2(length(vec2(length(c.xz) - .9, c.y + 1.)) - .28, 5.)); }
  if (uHold == 2) { vec3 c = p - H - vec3(0, -1.4, 1.1); c.yz = rot(.3) * c.yz; m = nearer(m, vec2(box(c, vec3(2.5, 3.1, .62), .15), abs(c.x) < .32 && abs(c.y) < 1.9 || abs(c.y - .5) < .32 && abs(c.x) < 1.25 || abs(c.x) > 2.2 || abs(c.y) > 2.8 ? 5. : 9.)); }
  return m;
}`}
vec3 way(vec3 p) { vec2 e = vec2(.02, -.02); return normalize(e.xyy * map(p + e.xyy).x + e.yyx * map(p + e.yyx).x + e.yxy * map(p + e.yxy).x + e.xxx * map(p + e.xxx).x); }
vec3 metal(vec3 n, vec3 v, vec3 dark, vec3 mid, vec3 hot) { vec3 r = reflect(-v, n); float t = .5 + .5 * r.y, s = smoothstep(.15, .95, dot(r, normalize(vec3(.55 * uSide, .45, .7)))); vec3 c = mix(dark, mid, smoothstep(.25, .75, t + .35 * r.x * uSide)); c = mix(c, dark * .6, smoothstep(.3, .0, abs(t - .46)) * .75); return c + hot * (pow(s, 5.) * .9 + .25 * s); }
vec4 shade(vec2 at) {
  vec3 ro = vec3(uView.xy + (at * 2. - 1.) * uView.zw, 40.), rd = vec3(0, 0, -1);
  ${what === 'bell' ? 'float tip = .24; ro.y -= 14.; rd.yz = rot(tip) * rd.yz; ro.yz = rot(tip) * ro.yz; ro.y += 14.;' : ''}
  float t = 0.; vec2 m; bool hit = false;
  for (int i = 0; i < 190; i++) { m = map(ro + rd * t); if (m.x < .008) { hit = true; break; } t += m.x * .85; if (t > 75.) break; }
  if (!hit) return vec4(0);
  vec3 p = ro + rd * t, n = way(p), v = -rd, L = normalize(vec3(.62 * uSide, .52, .68));
  float sh = 1., st = .25; for (int i = 0; i < 46; i++) { float d = map(p + n * .06 + L * st).x; sh = min(sh, 7. * d / st); st += clamp(d, .12, 1.4); if (sh < .01 || st > 30.) break; } sh = clamp(sh, 0., 1.);
  float ao = 0., w = 1.; for (int i = 1; i < 6; i++) { float d = .32 * float(i); ao += (d - map(p + n * d).x) * w; w *= .72; } ao = clamp(1. - .62 * ao, 0., 1.);
  float df = max(dot(n, L), 0.) * sh, wrap = clamp(dot(n, L) * .6 + .4, 0., 1.) * mix(.45, 1., sh), cool = .5 + .5 * dot(n, normalize(vec3(-.8 * uSide, .1, .5))), rim = pow(1. - max(dot(n, v), 0.), 3.);
  vec3 key = vec3(1.35, 1.1, .76), low = vec3(.16, .17, .24), c; float g = ns(p * 3.) * .5 + ns(p * 9.) * .5;
  ${what === 'bell' ? '' : 'vec3 b = p; b.xz = rot(uYaw) * b.xz; vec3 q = toHead(b);'}
  if (m.y == 11.) { c = metal(n, v, vec3(.10, .052, .02), vec3(.62, .36, .11), vec3(1.25, .92, .48)) * (.45 + .55 * sh); float green = smoothstep(.52, .72, fb(p * .32 + 3.)) * (1. - ao * .55); c = mix(c, vec3(.16, .30, .24) * (.3 + df), green * .55); c *= .78 + .35 * g; }
  else if (m.y == 5.) c = metal(n, v, vec3(.13, .07, .02), vec3(.72, .46, .14), vec3(1.2, .95, .5)) * (.5 + .5 * sh) * (.8 + .3 * sin(p.x * 7.) * sin(p.y * 7.));
  else if (m.y == 13.) c = metal(n, v, vec3(.03), vec3(.17, .15, .14), vec3(.6, .5, .4)) * (.4 + .6 * sh);
  else if (m.y == 12.) { float gr = ns(vec3(p.x * .35, p.y * 5., p.z * 5.)); float cr2 = smoothstep(.62, .8, ns(vec3(p.x * .2, p.y * 3.1, 4.))); c = mix(vec3(.055, .028, .014), vec3(.22, .125, .06), gr) * (low * 1.6 + key * (.2 + df)) * (1. - .6 * cr2); }
  else if (m.y == 7.) c = mix(vec3(.32, .01, .02), vec3(1., .2, .15), pow(max(dot(reflect(-L, n), v), 0.), 9.)) + .5 * pow(max(dot(reflect(-L, n), v), 0.), 60.);
  else if (m.y == 8.) c = vec3(.85, .74, .52) * (.35 + .75 * wrap);
  ${what === 'bell' ? '' : `
  else if (m.y == 1.) {
    vec3 skin = vec3(.80, .52, .37); float ax = abs(q.x);
    if (q.y > -4. && q.z > .3) {
      skin = mix(skin, vec3(.80, .30, .22), .5 * exp(-dot(vec2(ax - 1.05, q.y + .75), vec2(ax - 1.05, q.y + .75)) * 2.2));
      skin = mix(skin, vec3(.60, .20, .17), .85 * smoothstep(.16, .04, abs(q.y + 1.6) - .2) * smoothstep(.72, .5, ax));
      skin *= 1. - .6 * smoothstep(.06, .0, abs(q.y + 1.6 + .05 * cos(ax * 3.)) - .01) * smoothstep(.66, .5, ax);
      skin *= 1. - .82 * smoothstep(.09, .01, abs(q.y + .24 - .5 * (ax - .78) * (ax - .78))) * smoothstep(.56, .44, abs(ax - .78));
      skin = mix(skin, uHair * .35, .75 * smoothstep(.15, .03, abs(q.y - .86 + .32 * (ax - .7) * (ax - .7))) * smoothstep(.62, .45, abs(ax - .78)));
    }
    c = skin * (low * 1.5 * (.5 + cool) + key * mix(vec3(1., .72, .6) * wrap, vec3(df), .55)) + vec3(.35, .10, .05) * .25 * smoothstep(0., .5, df) * (1. - smoothstep(.5, 1., df));
    c += .10 * pow(max(dot(reflect(-L, n), v), 0.), 14.) * sh;
  }
  else if (m.y == 6.) { float st2 = .5 + .5 * sin(atan(q.x, q.z) * 40. + q.y * 3. + 5. * ns(q * vec3(1., .3, 1.))); c = uHair * (.35 + .75 * st2) * (low * 2. + key * wrap * 1.1) + uHair * 1.5 * pow(max(dot(reflect(-L, n), v), 0.), 7.) * sh * st2; }
  else if (m.y == 10.) c = vec3(.80, .76, .66) * (low * 1.9 * (.4 + cool) + key * wrap * .9);
  else if (m.y == 9.) c = vec3(.30, .07, .05) * (low * 2. + key * df) + .1 * pow(max(dot(reflect(-L, n), v), 0.), 20.);
  else {
    vec3 base = m.y == 2. ? uRobe : m.y == 3. ? uCope : uLine; float a = atan(b.x, b.z) * 9., pat = 0.;
    if (m.y == 3.) { vec2 k = vec2(a * .55, b.y * .36); k.x += mod(floor(k.y), 2.) * .5; k = fract(k) - .5; float l = length(k); pat = smoothstep(.05, .0, abs(l - .27 - .06 * cos(atan(k.y, k.x) * 4.)) - .02) + smoothstep(.10, .04, l); }
    if (m.y == 2. && b.y < 4. && b.y > 1.4) pat = 1.;
    float vel = pow(1. - max(dot(n, v), 0.), 2.);
    c = base * (low * 1.25 * (.3 + cool) + key * (.12 * wrap + .86 * df)) + base * vel * .22; c *= .8 + .35 * g;
    c = mix(c, vec3(.72, .48, .17) * (.14 + .95 * df), pat * .62);
  }`}
  c *= mix(.28, 1., ao); c += vec3(.20, .24, .34) * rim * .22 * (1. - df) * ao;
  return vec4(pow(c / (c + .62) * 1.52, vec3(1. / 1.9)), 1.);
}
void main() { vec4 s = vec4(0); for (int i = 0; i < 4; i++) { vec4 c = shade(vAt + (vec2(i & 1, i >> 1) * .5 - .25) / uPx); s += vec4(c.rgb * c.a, c.a); } o = s / 4.; }`;

// --- Small helpers -------------------------------------------------------------------------------------
const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = Math.round(w); c.height = Math.round(h); return c; };
const rest = () => new Promise(r => setTimeout(r, 0));
function program2(gl, vs, fs) {
  const p = gl.createProgram();
  for (const [kind, text] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) { const s = gl.createShader(kind); gl.shaderSource(s, text); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s)); gl.attachShader(p, s); }
  gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p)); return p;
}
function screen(w, h) { const c = canvas(w, h), gl = c.getContext('webgl2', { preserveDrawingBuffer: true, premultipliedAlpha: true, antialias: false }); if (!gl) throw new Error('No WebGL2'); return [c, gl]; }
function square(gl, p) { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW); const a = gl.getAttribLocation(p, 'aAt'); gl.enableVertexAttribArray(a); gl.vertexAttribPointer(a, 2, gl.FLOAT, false, 0, 0); }
function put(gl, unit, pic) { const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, pic); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); return t; }

async function model3(what, w, h, view, o = {}) {  // view: middle across, middle up, half as wide, half as tall. Small squares at a time, so the PC stays quick
  const [c, gl] = screen(w, h), p = program2(gl, QUAD, SCENE(what)), u = n => gl.getUniformLocation(p, n); gl.useProgram(p); square(gl, p); gl.viewport(0, 0, c.width, c.height);
  const word = canvas(2048, 96), g = word.getContext('2d'); g.fillStyle = '#000'; g.fillRect(0, 0, 2048, 96); g.fillStyle = '#fff'; g.font = '600 74px "Palatino Linotype", serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.filter = 'blur(1px)';
  g.fillText('\u2720 VOCO MORTVOS', 1024, 52); g.fillText('VIVOS PLANGO \u2720', 300, 52); g.fillText('ZVONOV \u2720', 1750, 52); put(gl, 0, word);
  gl.uniform1i(u('uText'), 0); gl.uniform2f(u('uPx'), c.width, c.height); gl.uniform4f(u('uView'), ...view); gl.uniform1f(u('uSide'), o.side ?? 1); gl.uniform1f(u('uYaw'), o.yaw ?? 0);
  for (const [n, v] of [['uRobe', o.robe || [.7, .64, .5]], ['uCope', o.cope || [.05, .09, .26]], ['uLine', o.line || [.3, .05, .04]], ['uHair', o.hair || [.32, .16, .06]]]) gl.uniform3f(u(n), ...v);
  gl.uniform1i(u('uHat'), o.hat ?? 0); gl.uniform1i(u('uHold'), o.hold ?? 0); gl.enable(gl.SCISSOR_TEST);
  for (let y = 0; y < c.height; y += 160) for (let x = 0; x < c.width; x += 160) { gl.scissor(x, y, 160, 160); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.finish(); if (x % 320 === 0) await rest(); }
  const out = canvas(w, h); out.getContext('2d').drawImage(c, 0, 0); gl.getExtension('WEBGL_lose_context')?.loseContext(); return out;
}

// --- Painting over it -----------------------------------------------------------------------------------
const BRUSH = [`#version 300 es
in vec2 aAt; in vec4 aSpot; in vec4 aHue; in vec2 aMore; uniform vec2 uPx; out vec2 vAt; out vec4 vHue; out vec2 vMore;
void main() { vAt = aAt; vHue = aHue; vMore = aMore; float c = cos(aSpot.w), s = sin(aSpot.w); vec2 q = aAt * vec2(aSpot.z * aMore.y, aSpot.z) * .5; q = vec2(q.x * c - q.y * s, q.x * s + q.y * c) + aSpot.xy; gl_Position = vec4(q.x / uPx.x * 2. - 1., 1. - q.y / uPx.y * 2., 0., 1.); }`, `#version 300 es
precision highp float; in vec2 vAt; in vec4 vHue; in vec2 vMore; uniform float uHigh; out vec4 o;
float h(float x) { return fract(sin(x * 91.7 + vMore.x * 47.3) * 43758.5); } float n(float x) { float i = floor(x), f = fract(x); return mix(h(i), h(i + 1.), f * f * (3. - 2. * f)); }
void main() { float v = vAt.y + .22 * (vAt.x * vAt.x - .4) * (fract(vMore.x * 7.1) * 2. - 1.), b = n(v * 7.) * .6 + n(v * 17.) * .4; float end = 1. - .42 * b, a = smoothstep(1., .72, abs(v)) * smoothstep(end, end - .22, abs(vAt.x)); a *= .72 + .28 * b; if (a < .02) discard;
  if (uHigh > .5) { float k = (.3 + .7 * b) * (1. - .35 * v * v) * (.75 + .25 * vAt.x); o = vec4(vec3(k) * a, a); } else { vec3 c = vHue.rgb * (.88 + .24 * b); a *= vHue.a; o = vec4(c * a, a); } }`];
const AGE = `#version 300 es
precision highp float; in vec2 vAt; out vec4 o; uniform sampler2D uOld, uNew, uHigh; uniform vec2 uPx; uniform float uK, uKeep, uCrack, uSheen; ${NOISE}
vec2 cell(vec2 p) { vec2 i = floor(p); float a = 9., b = 9.; for (int y = -1; y < 2; y++) for (int x = -1; x < 2; x++) { vec2 g = i + vec2(x, y); vec2 q = g + .5 + .46 * vec2(h1(vec3(g, 1.)) * 2. - 1., h1(vec3(g, 2.)) * 2. - 1.); float d = length(p - q); if (d < a) { b = a; a = d; } else b = min(b, d); } return vec2(a, b); }
void main() { vec2 uv = vec2(vAt.x, 1. - vAt.y), in_ = uv * uPx / uK, e = 1. / uPx; vec3 a = texture(uOld, uv).rgb, b = texture(uNew, uv).rgb, c = mix(b, a, uKeep);
  float hx = texture(uHigh, uv + vec2(e.x, 0)).r - texture(uHigh, uv - vec2(e.x, 0)).r, hy = texture(uHigh, uv + vec2(0, e.y)).r - texture(uHigh, uv - vec2(0, e.y)).r; c *= 1. + uSheen * clamp(-hx * .8 - hy, -.6, .8);
  vec2 w = in_ + .35 * vec2(ns(vec3(in_ * .9, 1.)), ns(vec3(in_ * .9, 5.))); vec2 k = cell(w * vec2(1.15, .85)), k2 = cell(w * 2.6 + 9.); float where = smoothstep(.38, .66, fb(vec3(in_ * .13, 3.)));
  c *= 1. - uCrack * where * .62 * smoothstep(.055, .0, k.y - k.x); c *= 1. - uCrack * where * .32 * smoothstep(.06, .0, k2.y - k2.x);
  c *= .93 + .1 * sin(in_.x * 40.) * sin(in_.y * 40.) * .5 + .05; float grime = fb(vec3(in_ * .22, 9.)); c *= mix(vec3(.74, .66, .5), vec3(1.05, 1., .9), smoothstep(.25, .62, grime));
  o = vec4(clamp(c, 0., 1.), 1.); }`;

async function paint(src, k, { keep = .42, crack = 1, sheen = .5, brushes = [[1.25, 1], [.62, 1], [.34, .9], [.2, .8], [.12, .75]], seed = 5 } = {}) {  // k: dots to an inch. brushes: width in inches, how much paint
  const w = src.width, h = src.height, [c, gl] = screen(w, h), rnd = dice(seed), levels = new Map();
  const small = f => { const q = canvas(w / f, h / f), g = q.getContext('2d', { willReadFrequently: true }); g.imageSmoothingQuality = 'high'; g.drawImage(src, 0, 0, q.width, q.height); return { w: q.width, h: q.height, f, d: g.getImageData(0, 0, q.width, q.height).data }; };
  const level = f => { f = Math.max(1, Math.round(f)); if (!levels.has(f)) levels.set(f, small(f)); return levels.get(f); };
  const grey = (l, x, y) => { x = clamp(x | 0, 0, l.w - 1); y = clamp(y | 0, 0, l.h - 1); const i = (y * l.w + x) * 4; return (l.d[i] * .3 + l.d[i + 1] * .59 + l.d[i + 2] * .11) / 255; };
  const spots = [], flow = level(3);
  brushes.forEach(([inch, much], n) => {
    const wide = Math.max(2, inch * k), l = level(wide * .45), fine = level(Math.max(1, wide * .22)), step = wide * (n < 2 ? .5 : .62), here = [];
    for (let y = -step; y < h + step; y += step) for (let x = -step; x < w + step; x += step) {
      const px = x + (rnd() - .5) * step * 1.5, py = y + (rnd() - .5) * step * 1.5, X = px / l.f, Y = py / l.f;
      if (n > 1) { let e = 0; const a = px / fine.f, b = py / fine.f, m = grey(fine, a, b); for (const [i, j] of [[2, 0], [-2, 0], [0, 2], [0, -2]]) e += Math.abs(grey(fine, a + i, b + j) - m); if (e < .035 + rnd() * .05) continue; }
      let xx = 0, yy = 0, xy = 0; const a = px / flow.f, b = py / flow.f, s = 1 + (n < 2 ? 2 : 0);
      for (let j = -2; j <= 2; j++) for (let i = -2; i <= 2; i++) { const u = a + i * s, v = b + j * s, gx = grey(flow, u + 1, v) - grey(flow, u - 1, v), gy = grey(flow, u, v + 1) - grey(flow, u, v - 1); xx += gx * gx; yy += gy * gy; xy += gx * gy; }
      const sure = Math.hypot(xx - yy, 2 * xy), t = sure > .0006 ? .5 * Math.atan2(2 * xy, xx - yy) + Math.PI / 2 : noise(px * .004, py * .004, 2) * 3 + .6;
      const i = (clamp(Y | 0, 0, l.h - 1) * l.w + clamp(X | 0, 0, l.w - 1)) * 4, j = (rnd() - .5) * .07, q = (rnd() - .5) * .03;
      here.push([rnd(), px, py, wide * (.8 + rnd() * .5), t + (rnd() - .5) * .28, l.d[i] / 255 * (1 + j + q), l.d[i + 1] / 255 * (1 + j), l.d[i + 2] / 255 * (1 + j - q), much, rnd(), n < 2 ? 2.6 + rnd() * 1.6 : 3 + rnd() * 2.4]);
    }
    here.sort((a, b) => a[0] - b[0]); for (const q of here) spots.push(...q.slice(1));
  });
  const p = program2(gl, ...BRUSH); gl.useProgram(p); square(gl, p); const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(spots), gl.STATIC_DRAW);
  const count = spots.length / 10, place = from => { for (const [name, n, at] of [['aSpot', 4, 0], ['aHue', 4, 4], ['aMore', 2, 8]]) { const a = gl.getAttribLocation(p, name); gl.enableVertexAttribArray(a); gl.vertexAttribPointer(a, n, gl.FLOAT, false, 40, (from * 10 + at) * 4); gl.vertexAttribDivisor(a, 1); } };
  gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.viewport(0, 0, w, h); gl.uniform2f(gl.getUniformLocation(p, 'uPx'), w, h);
  const layer = async high => { gl.clearColor(.25, .18, .12, 1); gl.clear(gl.COLOR_BUFFER_BIT); gl.uniform1f(gl.getUniformLocation(p, 'uHigh'), high); for (let i = 0; i < count; i += 20000) { place(i); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, Math.min(20000, count - i)); gl.finish(); await rest(); } const q = canvas(w, h); q.getContext('2d').drawImage(c, 0, 0); return q; };
  const fresh = await layer(0), high = await layer(1); gl.disable(gl.BLEND);
  for (const n of ['aSpot', 'aHue', 'aMore']) gl.disableVertexAttribArray(gl.getAttribLocation(p, n));
  const q = program2(gl, QUAD, AGE), u = n => gl.getUniformLocation(q, n); gl.useProgram(q); square(gl, q); gl.vertexAttribDivisor(gl.getAttribLocation(q, 'aAt'), 0);
  put(gl, 0, src); put(gl, 1, fresh); put(gl, 2, high); gl.uniform1i(u('uOld'), 0); gl.uniform1i(u('uNew'), 1); gl.uniform1i(u('uHigh'), 2); gl.uniform2f(u('uPx'), w, h);
  gl.uniform1f(u('uK'), k); gl.uniform1f(u('uKeep'), keep); gl.uniform1f(u('uCrack'), crack); gl.uniform1f(u('uSheen'), sheen); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  const out = canvas(w, h); out.getContext('2d').drawImage(c, 0, 0); gl.getExtension('WEBGL_lose_context')?.loseContext(); return out;
}

// --- Things drawn flat, in inches, with up as up ---------------------------------------------------------
function inches(c, k, high) { const g = c.getContext('2d'); g.setTransform(k, 0, 0, -k, 0, high * k); return g; }
const rgb = (a, v = 1, o = 1) => `rgba(${a.map(q => clamp(q * v, 0, 255) | 0).join(',')},${o})`;
const path = (g, pts) => { g.beginPath(); pts.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.closePath(); };

function leaf(g, x, y, w, h, seed) {  // gold leaf: squares that don't quite match, rubbed through to the red clay in places
  const rnd = dice(seed), size = 4.3; g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip();
  for (let j = -1; j < h / size + 1; j++) for (let i = -1; i < w / size + 1; i++) {
    const X = x + i * size + (j % 2) * .5 + rnd() * .2, Y = y + j * size + rnd() * .2, v = .68 + rnd() * .34, s = g.createLinearGradient(X, Y, X + size, Y + size); s.addColorStop(0, rgb([176, 126, 44], v * 1.12)); s.addColorStop(.5, rgb([150, 101, 32], v)); s.addColorStop(1, rgb([118, 76, 23], v)); g.fillStyle = s; g.fillRect(X, Y, size + .1, size + .1);
    g.strokeStyle = rgb([70, 38, 12], 1, .35); g.lineWidth = .07; g.strokeRect(X, Y, size, size);
  }
  for (let i = 0; i < w * h * .35; i++) { const a = x + rnd() * w, b = y + rnd() * h, r = .05 + rnd() * rnd() * .55; if (noise(a * .22, b * .22, seed) < .12) continue; g.fillStyle = rgb(rnd() < .6 ? [104, 42, 20] : [60, 34, 14], 1, .28); g.beginPath(); g.ellipse(a, b, r, r * .5, rnd() * 3, 0, 7); g.fill(); }
  g.restore();
}
function beads(g, x, y, r, n, size, hue = [224, 176, 84]) { for (let i = 0; i < n; i++) { const t = i / n * 6.2832, a = x + r * Math.cos(t), b = y + r * Math.sin(t); g.fillStyle = 'rgba(40,20,5,.65)'; g.beginPath(); g.arc(a + size * .25, b - size * .3, size, 0, 7); g.fill(); g.fillStyle = rgb(hue, .8); g.beginPath(); g.arc(a, b, size, 0, 7); g.fill(); g.fillStyle = rgb(hue, 1.15); g.beginPath(); g.arc(a - size * .25, b + size * .28, size * .45, 0, 7); g.fill(); } }
function ring(g, x, y, r, wide) { const s = g.createLinearGradient(x - r, y + r, x + r, y - r); s.addColorStop(0, '#f0c668'); s.addColorStop(.45, '#a8742a'); s.addColorStop(.7, '#5d3a11'); s.addColorStop(1, '#c9953f'); g.strokeStyle = 'rgba(35,16,4,.7)'; g.lineWidth = wide * 1.7; g.beginPath(); g.arc(x, y, r, 0, 7); g.stroke(); g.strokeStyle = s; g.lineWidth = wide; g.beginPath(); g.arc(x, y, r, 0, 7); g.stroke(); }
function halo(g, x, y, r, rays = 36) {
  const s = g.createRadialGradient(x, y, 0, x, y, r); s.addColorStop(0, '#ffe39a'); s.addColorStop(.55, '#d9a546'); s.addColorStop(1, '#9a6a24'); g.fillStyle = s; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill();
  for (let i = 0; i < rays; i++) { const t = i / rays * 6.2832; g.strokeStyle = i % 2 ? 'rgba(122,34,16,.75)' : 'rgba(84,46,10,.5)'; g.lineWidth = r * .017; g.beginPath(); g.moveTo(x + r * .3 * Math.cos(t), y + r * .3 * Math.sin(t)); g.lineTo(x + r * (i % 2 ? .84 : .74) * Math.cos(t), y + r * (i % 2 ? .84 : .74) * Math.sin(t)); g.stroke(); }
  ring(g, x, y, r, r * .045); ring(g, x, y, r * .87, r * .02); beads(g, x, y, r * .935, Math.round(r * 5), r * .022);
}
function feather(g, x, y, t, long, wide, hue, rnd) {
  g.save(); g.translate(x, y); g.rotate(t); const shape = new Path2D(); shape.moveTo(0, -wide * .28); shape.bezierCurveTo(long * .4, -wide * .62, long * .86, -wide * .58, long, 0); shape.bezierCurveTo(long * .9, wide * .5, long * .4, wide * .55, 0, wide * .28); shape.closePath();
  g.save(); g.translate(.25, -.35); g.fillStyle = 'rgba(8,6,10,.5)'; g.fill(shape); g.restore();
  const s = g.createLinearGradient(0, 0, long, 0), v = .84 + rnd() * .26; s.addColorStop(0, rgb(hue[0], .42 * v)); s.addColorStop(.45, rgb(hue[0], .85 * v)); s.addColorStop(.8, rgb(hue[1], v)); s.addColorStop(1, rgb(hue[1], 1.18 * v)); g.fillStyle = s; g.fill(shape); g.clip(shape);
  for (let i = 0; i < long * 3.2; i++) { const a = i / 3.2, up = rnd() < .5 ? 1 : -1; g.strokeStyle = rnd() < .5 ? 'rgba(20,16,22,.3)' : 'rgba(255,244,218,.25)'; g.lineWidth = .07; g.beginPath(); g.moveTo(a, 0); g.quadraticCurveTo(a + wide * .35, up * wide * .2, a + wide * .6, up * wide * .6); g.stroke(); }
  const e = g.createLinearGradient(0, wide * .6, 0, -wide * .6); e.addColorStop(0, 'rgba(255,240,205,.28)'); e.addColorStop(.5, 'rgba(0,0,0,0)'); e.addColorStop(1, 'rgba(6,4,12,.42)'); g.fillStyle = e; g.fillRect(0, -wide, long, wide * 2);
  g.strokeStyle = 'rgba(250,232,190,.62)'; g.lineWidth = .13; g.beginPath(); g.moveTo(0, 0); g.lineTo(long * .94, 0); g.stroke(); g.restore();
}
function wing(g, x, y, s, size, hues, seed) {  // s: 1 for the one on the right. It rises from (x, y), turns over at the wrist, and its long feathers hang to the shins
  const rnd = dice(seed); g.save(); g.translate(x, y); g.scale(s * size, size);
  const bone = t => t < .5 ? [mix(0, 5.4, t * 2), mix(0, 11.6, Math.sin(t * Math.PI) ** .9)] : [mix(5.4, 9.6, (t - .5) * 2), mix(11.6, 7.4, ((t - .5) * 2) ** 1.5)];
  for (const [n, from, to, l0, l1, wide, a0, a1, hue, drop] of [[11, .98, .12, 27, 14, 2.9, -1.36, -1.78, hues[2], 0], [11, .97, .1, 16.5, 9, 2.5, -1.22, -1.8, hues[1], 0], [12, 1, .06, 9, 5.6, 2.1, -1.02, -1.75, hues[0], .3], [14, 1, .02, 5, 3.6, 1.6, -.8, -1.5, hues[0], .9]])
    for (let i = n - 1; i >= 0; i--) { const q = i / (n - 1), [a, b] = bone(mix(from, to, q)); feather(g, a, b + drop, mix(a0, a1, q) + (rnd() - .5) * .05, mix(l0, l1, q) * (.95 + rnd() * .1), wide, hue, rnd); }
  for (let i = 0; i < 34; i++) { const [a, b] = bone(i / 33); feather(g, a, b + 1.1, -.75 - i / 33 * .2 + (rnd() - .5) * .3, 2.3, 1.3, hues[0], rnd); } g.restore();
}
function flame(g, x, y, s) { const h = g.createRadialGradient(x, y + s, 0, x, y + s, s * 6); h.addColorStop(0, 'rgba(255,190,80,.5)'); h.addColorStop(.3, 'rgba(230,110,30,.13)'); h.addColorStop(1, 'rgba(255,120,20,0)'); g.globalCompositeOperation = 'lighter'; g.fillStyle = h; g.fillRect(x - s * 6, y - s * 6, s * 12, s * 14); g.globalCompositeOperation = 'source-over'; for (const [k, hue] of [[1, '#ff9a2e'], [.68, '#ffd36a'], [.36, '#fffbe2']]) { g.fillStyle = hue; g.beginPath(); g.moveTo(x, y); g.bezierCurveTo(x + s * .8 * k, y + s * .5 * k, x + s * .35 * k, y + s * 1.5 * k, x + .1 * s, y + s * 2.7 * k); g.bezierCurveTo(x - s * .3 * k, y + s * 1.6 * k, x - s * .8 * k, y + s * .6 * k, x, y); g.fill(); } }
function dim(g, x, y, w, h, much) { for (const [a, b, c, d] of [[x, y, x + w * .3, y], [x + w, y, x + w * .7, y], [x, y, x, y + h * .3], [x, y + h, x, y + h * .8]]) { const s = g.createLinearGradient(a, b, c, d); s.addColorStop(0, `rgba(22,8,3,${much})`); s.addColorStop(1, 'rgba(22,8,3,0)'); g.fillStyle = s; g.fillRect(x, y, w, h); } }
function stand(g, pic, x, y, w, h, dark = .55) { g.save(); g.scale(1, -1); g.shadowColor = `rgba(10,4,2,${dark})`; g.shadowBlur = 26; g.shadowOffsetX = 4; g.shadowOffsetY = 9; g.drawImage(pic, x, -y - h, w, h); g.restore(); }

// --- The altarpiece: the bell in the middle, and an angel on each side of it ------------------------------
const WIDE = 57, TALL = 71.5, WING = [25, 48];   // inches, the same as in tools/hall.py
const ANGELS = [
  { side: 1, yaw: -.5, robe: [.74, .68, .54], cope: [.045, .10, .30], line: [.42, .07, .05], hair: [.36, .17, .06], hold: 0, hat: 0, wings: [[[38, 62, 108], [64, 98, 140]], [[132, 84, 34], [206, 152, 70]], [[150, 140, 122], [232, 222, 196]]] },
  { side: -1, yaw: .5, robe: [.26, .022, .02], cope: [.03, .11, .065], line: [.60, .44, .18], hair: [.14, .075, .04], hold: 1, hat: 0, wings: [[[92, 26, 22], [150, 52, 36]], [[126, 80, 34], [204, 150, 72]], [[142, 134, 120], [226, 216, 192]]] },
];

async function bellPanel(k) {
  const c = canvas(WIDE * k, TALL * k), g = inches(c, k, TALL), rnd = dice(41); leaf(g, 0, 0, WIDE, TALL, 11);
  const X = 28.5, Y = 36; for (let i = 0; i < 48; i++) { const t = i / 48 * 6.2832, far = i % 2 ? 40 : 52, w = i % 2 ? .012 : .024, s = g.createRadialGradient(X, Y, 20, X, Y, far); s.addColorStop(0, i % 2 ? 'rgba(140,30,16,.95)' : 'rgba(255,214,118,.95)'); s.addColorStop(1, 'rgba(140,70,20,0)'); g.fillStyle = s; path(g, [[X, Y], [X + far * Math.cos(t - w), Y + far * Math.sin(t - w)], [X + far * Math.cos(t + w), Y + far * Math.sin(t + w)]]); g.fill(); }
  halo(g, X, Y, 24.5, 60);
  // night over the graveyard, and the dead getting up
  const sky = g.createLinearGradient(0, 23, 0, 0); sky.addColorStop(0, 'rgba(40,50,84,0)'); sky.addColorStop(.34, 'rgba(40,50,84,.96)'); sky.addColorStop(.62, 'rgba(92,98,122,1)'); sky.addColorStop(.74, 'rgba(176,128,84,1)'); sky.addColorStop(1, 'rgba(70,50,46,1)'); g.fillStyle = sky; g.fillRect(0, 0, WIDE, 23);
  for (let i = 0; i < 300; i++) { const y = 8 + rnd() * 11, x = rnd() * (WIDE + 10) - 5, v = noise(x * .09, y * .42, 3), r = 1.6 + rnd() * 3.4; if (v < -.05) continue; g.fillStyle = rgb(y > 13 ? [24, 30, 54] : [58, 52, 66], .7 + rnd() * .9, .2); g.beginPath(); g.ellipse(x, y, r * 2.1, r * .36, noise(x * .1, y * .1, 8) * .3, 0, 7); g.fill(); }
  for (let i = 0; i < 90; i++) { const x = rnd() * WIDE, y = 9 + rnd() * 8; if (noise(x * .09, y * .42, 3) < .1) continue; g.fillStyle = 'rgba(232,186,132,.13)'; g.beginPath(); g.ellipse(x, y + .8, 2 + rnd() * 3, .24, 0, 0, 7); g.fill(); }
  g.fillStyle = '#0c0b0f'; g.beginPath(); g.moveTo(0, 0); g.lineTo(0, 6.5); for (let x = 0; x <= WIDE; x += 1.5) g.lineTo(x, 6.6 + 1.9 * Math.sin(x * .11 + .4) + .5 * noise(x * .5, 1, 1)); g.lineTo(WIDE, 0); g.fill();
  const tower = (x, y, w, h, roof) => { g.fillRect(x, y, w, h); if (roof) { path(g, [[x - .4, y + h], [x + w + .4, y + h], [x + w / 2, y + h + roof]]); g.fill(); } else for (let i = 0; i < w; i += .9) g.fillRect(x + i, y + h, .5, .6); };
  g.fillStyle = '#131118'; tower(7, 7, 9, 3.6); tower(6, 7, 2.2, 6.4, 3); tower(10, 7, 3, 7.4, 4.4); tower(15, 7, 2, 5, 2.6); g.fillStyle = '#f2a23e'; for (const [x, y] of [[7, 11], [11.4, 12], [11.4, 9.6], [15.8, 10.2], [9, 9]]) g.fillRect(x, y, .32, .7);
  for (const [x, y, r] of [[22, 7.4, .05], [26.5, 6.8, -.12], [33, 6.2, .1], [44.5, 6.5, -.07], [50, 7.4, .14], [3, 7.6, -.1]]) { g.save(); g.translate(x, y); g.rotate(r); g.fillStyle = '#1d1a20'; g.fillRect(-.28, -1, .56, 4.4); g.fillRect(-1.2, 1.6, 2.4, .5); g.restore(); }
  const ghoul = (x, y, z, lean, reach) => {
    g.save(); g.translate(x, y); g.scale(z, z); g.rotate(lean); g.fillStyle = g.strokeStyle = rgb([22, 18, 22], 1); g.lineCap = g.lineJoin = 'round';
    path(g, [[-1.5, -4], [-1.15, .4], [-1.35, 2.2], [-.9, 2.75], [-.3, 2.95], [-.22, 3.5], [.22, 3.5], [.3, 2.95], [.95, 2.7], [1.3, 2.1], [1, .5], [1.5, -4]]); g.fill();
    g.beginPath(); g.ellipse(.06, 4.15, .52, .68, -.15, 0, 7); g.fill(); g.beginPath(); g.ellipse(.14, 3.66, .32, .34, 0, 0, 7); g.fill();
    for (const [q, t, u] of reach) { const e = [q * 1.1 + 1.5 * Math.cos(t), 2.5 + 1.5 * Math.sin(t)], f = [e[0] + 1.7 * Math.cos(u), e[1] + 1.7 * Math.sin(u)]; g.lineWidth = .42; g.beginPath(); g.moveTo(q * 1.05, 2.4); g.lineTo(...e); g.stroke(); g.lineWidth = .3; g.beginPath(); g.moveTo(...e); g.lineTo(...f); g.stroke(); path(g, [[q * .9, 2.5], e, [e[0] - .1, e[1] - 1.1 - .3 * q], [q * 1.1, 1.5]]); g.fill(); g.lineWidth = .13; for (let i = -2; i < 3; i++) { g.beginPath(); g.moveTo(...f); g.lineTo(f[0] + .62 * Math.cos(u + i * .32), f[1] + .62 * Math.sin(u + i * .32)); g.stroke(); } }
    g.restore();
  };
  for (const q of [[20.4, 7.6, .9, .08, [[-1, 2.4, 1.7], [1, .9, 1.5]]], [25.6, 7, 1.15, -.1, [[-1, 2.7, 2], [1, .5, 1.3]]], [31, 6.4, 1.3, .05, [[-1, 2.3, 1.5], [1, .8, 1.8]]], [37.4, 6.8, 1.1, .16, [[-1, 2.9, 1.9], [1, 1.1, 1.3]]], [42.2, 7.4, .95, -.14, [[1, .7, 1.7]]], [47.6, 7.6, 1.1, .1, [[-1, 2.2, 1.6], [1, .3, 1.2]]], [53.6, 8.2, .85, -.06, [[-1, 2.6, 1.8], [1, .9, 1.4]]], [3.4, 7.8, .9, .12, [[-1, 2.5, 1.9], [1, 1, 1.4]]]]) ghoul(...q);
  const mist = g.createLinearGradient(0, 0, 0, 7); mist.addColorStop(0, 'rgba(120,112,122,.42)'); mist.addColorStop(1, 'rgba(120,112,122,0)'); g.fillStyle = mist; g.fillRect(0, 0, WIDE, 7);
  const bell = await model3('bell', 42 * k, 48 * k, [0, 18, 21, 24], { side: -.8 }); stand(g, bell, X - 21, 14.5, 42, 48);
  dim(g, 0, 0, WIDE, TALL, .55); return c;
}
async function angelPanel(k, a, seed) {
  const [w, h] = WING, c = canvas(w * k, h * k), g = inches(c, k, h), X = w / 2 + a.side * .3; leaf(g, 0, 0, w, h, seed);
  const low = g.createLinearGradient(0, 17, 0, 0); low.addColorStop(0, 'rgba(20,20,34,0)'); low.addColorStop(.7, 'rgba(18,18,32,.9)'); low.addColorStop(1, 'rgba(10,8,14,1)'); g.fillStyle = low; g.fillRect(0, 0, w, 17);
  const at = [X + a.side * .9, 34.4, 8]; wing(g, X + 2, 23, 1, 1.16, a.wings, seed + 1); wing(g, X - 2, 23, -1, 1.16, a.wings, seed + 2);
  g.save(); g.shadowColor = 'rgba(10,4,2,.7)'; g.shadowBlur = 14; g.fillStyle = '#7a5218'; g.beginPath(); g.arc(...at, 0, 7); g.fill(); g.restore(); halo(g, ...at, 36);
  const body = await model3('angel', w * k, h * k, [0, 25, w / 2 * .76, h / 2 * .76], a); stand(g, body, X - w / 2, 0, w, h, .7);
  if (a.hold === 1) flame(g, X + a.tip[0], a.tip[1], .85); dim(g, 0, 0, w, h, .5); return c;
}
ANGELS[1].tip = [6.7, 31.7];

async function altarPainting(say, k = 20) {
  const all = canvas((WIDE + 2 * WING[0]) * k, TALL * k), g = all.getContext('2d'); g.fillStyle = '#2a1a0c'; g.fillRect(0, 0, all.width, all.height);
  say('The bell...'); g.drawImage(await paint(await bellPanel(k), k, { seed: 3 }), 0, 0);
  for (const [i, a] of ANGELS.entries()) { say(`Angel ${i + 1}...`); g.drawImage(await paint(await angelPanel(k, a, 60 + i * 9), k, { seed: 7 + i, brushes: [[1.1, 1], [.5, 1], [.27, .9], [.15, .8], [.1, .7]], keep: .5 }), (WIDE + i * WING[0]) * k, (TALL - WING[1]) * k); }
  const out = canvas(2048, 1024), q = out.getContext('2d'); q.imageSmoothingQuality = 'high'; q.drawImage(all, 0, 0, 2048, 1024); return { out, all };
}

// --- The red cloth on the front of the altar: saints under gold arches, and the sacred bell in the middle -----
const CLOTH = [184, 37];
const SAINTS = [
  { side: 1, yaw: -.45, robe: [.62, .56, .44], cope: [.05, .11, .30], hair: [.40, .22, .09], hat: 0, hold: 0 },
  { side: 1, yaw: -.3, robe: [.62, .58, .50], cope: [.42, .05, .05], hair: [.30, .27, .24], hat: 2, hold: 2 },
  { side: 1, yaw: -.42, robe: [.12, .10, .11], cope: [.10, .085, .10], line: [.3, .28, .25], hair: [.1, .1, .1], hat: 1, hold: 1 },
  { side: -1, yaw: .42, robe: [.14, .10, .08], cope: [.20, .13, .08], line: [.3, .25, .2], hair: [.1, .1, .1], hat: 1, hold: 2 },
  { side: -1, yaw: .3, robe: [.60, .55, .46], cope: [.05, .19, .12], hair: [.30, .27, .24], hat: 2, hold: 0 },
  { side: -1, yaw: .45, robe: [.52, .07, .05], cope: [.48, .34, .11], hair: [.12, .06, .03], hat: 0, hold: 1 },
];
const gilt = (g, x0, y0, x1, y1) => { const s = g.createLinearGradient(x0, y0, x1, y1); s.addColorStop(0, '#f2cb70'); s.addColorStop(.35, '#b57f2e'); s.addColorStop(.6, '#6e4614'); s.addColorStop(1, '#d6a24a'); return s; };
function cord(g, pts, wide, hue) { g.lineJoin = g.lineCap = 'round'; const go = () => { g.beginPath(); pts.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.stroke(); }; g.strokeStyle = 'rgba(28,8,3,.75)'; g.lineWidth = wide * 1.9; go(); g.strokeStyle = hue || '#b07c2d'; g.lineWidth = wide; go(); g.strokeStyle = 'rgba(255,226,150,.65)'; g.lineWidth = wide * .3; g.setLineDash([wide * .7, wide * .6]); go(); g.setLineDash([]); }
const arc = (x, y, r, a, b, n = 24) => Array.from({ length: n + 1 }, (_, i) => { const t = mix(a, b, i / n); return [x + r * Math.cos(t), y + r * Math.sin(t)]; });
function gem(g, x, y, r, hue) { ring(g, x, y, r * 1.35, r * .5); const s = g.createRadialGradient(x - r * .3, y + r * .35, r * .1, x, y, r); s.addColorStop(0, rgb(hue, 1.9)); s.addColorStop(.5, rgb(hue, .9)); s.addColorStop(1, rgb(hue, .3)); g.fillStyle = s; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.fillStyle = 'rgba(255,255,240,.85)'; g.beginPath(); g.arc(x - r * .32, y + r * .36, r * .17, 0, 7); g.fill(); }
function damask(g, W, H, high, dark, light) {  // silk with a pomegranate pattern woven into it
  g.fillStyle = dark; g.fillRect(0, 0, W, H); const w = high * .72;
  for (let j = -1; j < H / high * 2 + 1; j++) for (let i = -1; i < W / w + 1; i++) {
    const x = (i + (j % 2 ? .5 : 0)) * w, y = j * high / 2; g.save(); g.translate(x, y); g.scale(high / 12, high / 12); g.strokeStyle = g.fillStyle = light; g.lineWidth = .34;
    for (const s of [-1, 1]) { g.beginPath(); g.moveTo(0, -5.6); g.bezierCurveTo(s * 4.6, -3.2, s * 3.9, 2.2, 0, 5.8); g.stroke(); g.beginPath(); g.moveTo(0, -3.4); g.bezierCurveTo(s * 2.5, -2.6, s * 2.3, .2, s * .5, 1.2); g.bezierCurveTo(s * 1.2, -.3, s * .8, -1.6, 0, -2.2); g.fill(); g.beginPath(); g.ellipse(s * 1.25, 2.3, .34, 1.2, s * -.55, 0, 7); g.fill(); g.beginPath(); g.ellipse(s * 2.3, 3.9, .26, .9, s * .7, 0, 7); g.fill(); }
    g.beginPath(); g.ellipse(0, 2.7, .42, 1.6, 0, 0, 7); g.fill(); for (let n = 0; n < 5; n++) { g.beginPath(); g.arc((n - 2) * .42, -1 + (n % 2) * .55, .17, 0, 7); g.fillStyle = dark; g.fill(); } g.restore();
  }
}
function border(g, x, y, w, h, seed) {  // a gold band with four-leaf flowers and stones
  const along = w > h, long = along ? w : h, t = along ? h : w, n = Math.round(long / (t * 1.9)); g.fillStyle = gilt(g, x, y + h, x + (along ? 0 : w), y + (along ? 0 : h)); g.fillRect(x, y, w, h); g.fillStyle = 'rgba(64,12,10,.8)'; g.fillRect(x + t * .14, y + t * .14, w - t * .28, h - t * .28);
  for (let i = 0; i < n; i++) { const q = (i + .5) * long / n, a = along ? x + q : x + w / 2, b = along ? y + h / 2 : y + q; if (i % 2 === seed % 2) { for (let k = 0; k < 4; k++) { const u = k * Math.PI / 2 + .785; g.fillStyle = gilt(g, a - t * .3, b + t * .3, a + t * .3, b - t * .3); g.beginPath(); g.ellipse(a + Math.cos(u) * t * .19, b + Math.sin(u) * t * .19, t * .2, t * .13, u, 0, 7); g.fill(); } g.fillStyle = '#3a0c08'; g.beginPath(); g.arc(a, b, t * .08, 0, 7); g.fill(); } else gem(g, a, b, t * .15, [[150, 14, 16], [20, 44, 130], [14, 96, 54]][(i >> 1) % 3]); }
  for (const e of along ? [[[x, y + .15], [x + w, y + .15]], [[x, y + h - .15], [x + w, y + h - .15]]] : [[[x + .15, y], [x + .15, y + h]], [[x + w - .15, y], [x + w - .15, y + h]]]) cord(g, e, .26);
}
async function altarCloth(say, k = 16) {
  const [W, H] = CLOTH, c = canvas(W * k, H * k), g = inches(c, k, H), M = W / 2; damask(g, W, H, 11, '#6a0d10', '#8e1c1a');
  for (let i = 0; i < 26; i++) { const x = i * 7.3 + 2, s = g.createLinearGradient(x - 3.4, 0, x + 3.4, 0); s.addColorStop(0, 'rgba(20,0,2,0)'); s.addColorStop(.45, 'rgba(20,0,2,.24)'); s.addColorStop(.7, 'rgba(255,120,90,.07)'); s.addColorStop(1, 'rgba(20,0,2,0)'); g.fillStyle = s; g.fillRect(x - 3.4, 0, 6.8, H); }
  const wide = 21, low = 5.4, spring = 20, step = 22.6;
  for (const [n, a] of SAINTS.entries()) {
    say(`Saint ${n + 1}...`); const x = n < 3 ? 17.2 + n * step : W - 17.2 - (5 - n) * step, half = wide / 2 - 1.4, point = [...arc(x - half * .28, spring, half * 1.28, 0, 1.33, 16), ...arc(x + half * .28, spring, half * 1.28, Math.PI - 1.33, Math.PI, 16)], shape = [[x + half, low], ...point, [x - half, low]];
    g.save(); path(g, shape); g.clip(); leaf(g, x - half, low, half * 2, 27, 90 + n); halo(g, x + a.side * .5, 19.3, 6.5, 28);
    const pic = await model3('angel', wide * k, 25 * k, [0, 28.4, 8.6, 10.24], a); stand(g, pic, x - wide / 2, low - .6, wide, 25, .8); if (a.hold === 1) flame(g, x - a.side * 5.8, 20, .7); dim(g, x - half, low, half * 2, 27, .5); g.restore();
    for (const s of [-1, 1]) { const X = x + s * (half + .7); g.fillStyle = gilt(g, X - .8, 0, X + .8, 0); g.fillRect(X - .6, low, 1.2, spring - low); g.fillRect(X - 1.1, low, 2.2, 1); g.fillRect(X - 1.1, spring - 1, 2.2, 1.1); }
    cord(g, point, .75); g.fillStyle = gilt(g, x - 1, 32, x + 1, 29); path(g, [[x - .5, spring + 10.2], [x - 1.4, spring + 12.4], [x, spring + 11.9], [x + 1.4, spring + 12.4], [x + .5, spring + 10.2]]); g.fill();
  }
  // the middle: four round leaves of gold around a burning bell
  say('The sacred bell...'); const Y = 18.9, four = Array.from({ length: 97 }, (_, i) => { const t = i / 96 * 6.2832, r = 11.3 + 2.5 * Math.abs(Math.cos(t * 2)) ** .6; return [M + r * 1.12 * Math.cos(t), Y + r * .98 * Math.sin(t)]; }); g.save(); path(g, four); g.clip(); leaf(g, M - 17, 3, 34, 33, 77);
  for (let i = 0; i < 40; i++) { const t = i / 40 * 6.2832, w = i % 2 ? .02 : .045; g.fillStyle = i % 2 ? 'rgba(150,26,14,.8)' : 'rgba(255,224,140,.85)'; path(g, [[M, Y], [M + 17 * Math.cos(t - w), Y + 17 * Math.sin(t - w)], [M + 17 * Math.cos(t + w), Y + 17 * Math.sin(t + w)]]); g.fill(); }
  const glow = g.createRadialGradient(M, Y, 2, M, Y, 13); glow.addColorStop(0, 'rgba(255,230,150,.95)'); glow.addColorStop(1, 'rgba(255,180,60,0)'); g.fillStyle = glow; g.fillRect(M - 15, Y - 15, 30, 30);
  for (const [x, s] of [[-3.4, 1.4], [3.5, 1.35], [-1.7, 2], [1.8, 1.9], [0, 2.5]]) flame(g, M + x, Y + 2.6, s);
  g.fillStyle = gilt(g, M - 2, Y + 14, M + 2, Y + 8); g.fillRect(M - .42, Y + 5, .84, 7.4); g.fillRect(M - 1.9, Y + 9.3, 3.8, .84); stand(g, await model3('bell', 21 * k, 21 * k, [0, 18, 21, 21], { side: -.8, hold: 1 }), M - 10.5, Y - 12.6, 21, 21, .8);
  const rnd = dice(8); for (let n = 0; n < 3; n++) cord(g, Array.from({ length: 29 }, (_, i) => [M - 5.5 + i * .4, Y - 2.9 + Math.sin(i * .62 + n * 2.1) * .5 - 1.3 * Math.sin(i / 28 * Math.PI)]), .3, '#5a3c1c');
  for (let i = 0; i < 26; i++) { const q = rnd(), x = M - 5.5 + q * 11, y = Y - 2.9 - 1.3 * Math.sin(q * Math.PI), t = rnd() * 6.3; cord(g, [[x, y], [x + 1.1 * Math.cos(t), y + 1.1 * Math.sin(t)]], .13, '#7a5630'); }
  for (const [x, l] of [[-3.3, 2.5], [.8, 3.4], [3.6, 1.9]]) { g.fillStyle = '#7d0906'; g.beginPath(); g.moveTo(M + x - .14, Y - 3.9); g.lineTo(M + x + .14, Y - 3.9); g.lineTo(M + x + .2, Y - 3.9 - l); g.arc(M + x, Y - 4 - l, .3, 0, -Math.PI, true); g.fill(); }
  g.restore(); cord(g, [...four, four[1]], .8); cord(g, four.map(([x, y]) => [M + (x - M) * 1.07, Y + (y - Y) * 1.07]), .28);
  border(g, 0, 0, W, 4.6, 0); border(g, 0, H - 4, W, 4, 1); border(g, 0, 4.6, 4.6, H - 8.6, 0); border(g, W - 4.6, 4.6, 4.6, H - 8.6, 0);
  const all = await paint(c, k, { seed: 21, brushes: [[.7, .8], [.34, .9], [.2, .85], [.12, .8]], keep: .6, crack: .55, sheen: .4 }), out = canvas(2048, 512), q = out.getContext('2d'); q.imageSmoothingQuality = 'high'; q.drawImage(all, 0, 0, 2048, 512); return { out, all };
}

// --- The long rug down the middle of the hall ------------------------------------------------------------
// Two strips side by side in one picture: the south half, then the north half, which ends at the altar
const RUG = [100, 836];
const WORN = `#version 300 es
precision highp float; in vec2 vAt; out vec4 o; uniform sampler2D uOld, uNew; uniform vec2 uSpan; uniform float uFrom, uSee; ${NOISE}
void main() { vec2 uv = vec2(vAt.x, 1. - vAt.y), p = vec2(vAt.x * uSpan.x, vAt.y * uSpan.y + uFrom); vec3 c = texture(uOld, uv).rgb, m = texture(uNew, uv).rgb;
  float big = fb(vec3(p * .045, 1.)), fine = fb(vec3(p * .4, 2.)), hair = ns(vec3(p.x * 7., p.y * 1.1, 3.)), edge = min(p.x, uSpan.x - p.x), ends = min(p.y, 836. - p.y);
  float bite = 1.1 + 5.5 * smoothstep(.52, .78, fb(vec3(p.y * .07, p.x > 50. ? 9. : 4., 0.))) + 1.3 * ns(vec3(p.y * .9, p.x > 50. ? 1. : 7., 0.));
  float hole = m.b + 1.9 * (fb(vec3(p * vec2(.3, .2), 21.)) - .5) * step(.03, m.b) + .34 * (fine - .5) + .1 * (hair - .5), gone = max(smoothstep(.46, .5, hole), step(edge, bite)); float near = max(smoothstep(.26, .46, hole), smoothstep(bite + 1.8, bite, edge));
  float warp = step(.52, fract(p.x * 2.1 + .3 * ns(vec3(p.y * .3, floor(p.x * 2.1), 5.)))), long_ = 3.2 + 3.4 * ns(vec3(floor(p.x * 2.1), 2., 8.)), fringe = step(ends, 7.5);
  float see = 1. - gone; if (gone > .5 && edge > bite) see = warp * step(.34 + .5 * smoothstep(.5, .95, hole), ns(vec3(floor(p.x * 2.1) * 1.7, p.y * .05, 2.))); if (fringe > .5) see = warp * step(7.5 - long_, ends) * step(1., edge);
  if (uSee > .5) { o = vec4(vec3(see), 1.); return; }
  vec2 k = fract(p * vec2(3.1, 3.6)) - .5; float knot = smoothstep(.62, .1, length(k * vec2(1., 1.15))), dyed = h1(vec3(floor(p * vec2(3.1, 3.6)), 1.)); c *= (.62 + .5 * knot) * (.84 + .3 * dyed);
  c *= .9 + .22 * ns(vec3(p.x * .05, p.y * 1.4, 6.));                                                          // dye lots
  float wear = clamp(m.r * .95 + .9 * (big - .5) + .55 * (fine - .5), 0., 1.); vec3 thread = mix(vec3(.25, .19, .13), vec3(.56, .46, .34), warp) * (.75 + .4 * hair) * (.8 + .3 * ns(vec3(p * 3., 1.)));
  c = mix(c, mix(c, vec3(dot(c, vec3(.35, .5, .15))), .35) * 1.08 + .03, smoothstep(.2, .6, wear)); c = mix(c, thread, smoothstep(.56, .82, wear + .16 * (knot - .5)) * .88); c = mix(c, thread, max(near * .85, fringe));
  float mud = smoothstep(.3, .62, m.g * .75 + .5 * (fine - .5) + .2 * (hair - .5)); c = mix(c, vec3(.17, .115, .07) * (.7 + .6 * fine), mud * .72);
  float grime = fb(vec3(p * .09, 12.)); c *= mix(vec3(.5, .45, .38), vec3(1.06, 1.02, .96), smoothstep(.3, .6, grime)); c *= mix(.55, 1., smoothstep(0., 7., edge - bite));
  o = vec4(clamp(c, 0., 1.), 1.); }`;
function rugPattern(g) {
  const [W, H] = RUG, M = W / 2; damask(g, W, H, 15, '#5c0d10', '#7c1c19');
  for (const [a, b, hue] of [[0, 15, '#12172c'], [0, 2.4, '#4f1410'], [2.4, 1, '#b28a45'], [13.4, 1.1, '#b28a45'], [15, 1.6, '#20371f'], [16.6, .7, '#b28a45']]) { g.fillStyle = hue; g.fillRect(a, a, W - 2 * a, b); g.fillRect(a, H - a - b, W - 2 * a, b); g.fillRect(a, a, b, H - 2 * a); g.fillRect(W - a - b, a, b, H - 2 * a); }
  const vine = (pts, flip) => { g.strokeStyle = '#a5803f'; g.lineWidth = .8; g.beginPath(); pts.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.stroke(); pts.forEach(([x, y, t], i) => { if (i % 9 !== 4) return; const s = i / 9 % 2 < 1 ? 1 : -1; for (const [d, hue, r] of [[0, '#8f2a20', 1.55], [1, '#c9a35a', .6]]) { g.fillStyle = hue; g.beginPath(); g.arc(x + Math.cos(t) * s * 2.3, y + Math.sin(t) * s * 2.3, r, 0, 7); g.fill(); } for (const e of [-1, 1]) { g.fillStyle = '#4e6a3c'; g.beginPath(); g.ellipse(x - Math.cos(t) * s * 1.7, y - Math.sin(t) * s * 1.7 + e * 1.2, 1.5, .62, t + e * .7, 0, 7); g.fill(); } }); };
  for (const x of [8, W - 8]) vine(Array.from({ length: 1560 }, (_, i) => { const y = 12 + i * .52; return [x + 2.1 * Math.sin(y * .34), y, 0]; }));
  for (const y of [8, H - 8]) vine(Array.from({ length: 150 }, (_, i) => { const x = 12 + i * .51; return [x, y + 2.1 * Math.sin(x * .34), Math.PI / 2]; }));
  const bell = (x, y, z, hue) => { g.fillStyle = hue; g.save(); g.translate(x, y); g.scale(z, z); g.beginPath(); g.moveTo(-5, -4.4); g.lineTo(5, -4.4); g.bezierCurveTo(3.4, -2.6, 3.6, 2.6, 2.1, 4); g.quadraticCurveTo(0, 5.4, -2.1, 4); g.bezierCurveTo(-3.6, 2.6, -3.4, -2.6, -5, -4.4); g.fill(); g.beginPath(); g.arc(0, -5.3, 1.05, 0, 7); g.fill(); g.beginPath(); g.arc(0, 5.7, .9, 0, 7); g.fill(); g.fillStyle = '#12172c'; g.fillRect(-3.9, -3.2, 7.8, .5); g.fillRect(-2.9, 1.9, 5.8, .45); g.fillRect(-.35, -2.2, .7, 3.5); g.fillRect(-1.3, -.2, 2.6, .7); g.restore(); };
  const four = (x, y, R) => Array.from({ length: 73 }, (_, i) => { const t = i / 72 * 6.2832, d = R * (.8 + .22 * Math.abs(Math.cos(t * 2)) ** .55); return [x + d * Math.cos(t), y + d * 1.18 * Math.sin(t)]; });
  for (let n = 0; n < 8; n++) { const y = 54 + n * 104; for (const [R, hue] of [[29, '#b28a45'], [27.8, '#20371f'], [25.4, '#b28a45'], [24.4, '#12172c']]) { path(g, four(M, y, R)); g.fillStyle = hue; g.fill(); }
    if (n % 2) { g.fillStyle = '#b28a45'; for (let q = 0; q < 4; q++) { g.save(); g.translate(M, y); g.rotate(q * Math.PI / 2); path(g, [[-1.3, 0], [-1.3, 11], [-4.4, 14.6], [-1.5, 14], [0, 18], [1.5, 14], [4.4, 14.6], [1.3, 11], [1.3, 0]]); g.fill(); g.restore(); } g.fillStyle = '#8f2a20'; g.beginPath(); g.arc(M, y, 2.6, 0, 7); g.fill(); for (let q = 0; q < 4; q++) { const t = q * Math.PI / 2 + .785; g.fillStyle = '#8f2a20'; g.beginPath(); g.arc(M + 12 * Math.cos(t), y + 12 * Math.sin(t), 2.2, 0, 7); g.fill(); g.fillStyle = '#c9a35a'; g.beginPath(); g.arc(M + 12 * Math.cos(t), y + 12 * Math.sin(t), .9, 0, 7); g.fill(); } }
    else { bell(M, y, 2.1, '#b9924b'); for (let q = 0; q < 12; q++) { const t = q / 12 * 6.2832; g.fillStyle = '#8f2a20'; g.beginPath(); g.arc(M + 19.3 * Math.cos(t), y + 22 * Math.sin(t), 1.1, 0, 7); g.fill(); } }
    if (n < 7) for (const [x, z] of [[M, 1], [M - 22, .7], [M + 22, .7]]) { const v = y + 52; for (const [R, hue] of [[6.4, '#b28a45'], [5.5, '#20371f'], [3.2, '#c9a35a'], [2, '#8f2a20']]) { g.fillStyle = hue; path(g, [[x, v - R * 1.4 * z], [x + R * z, v], [x, v + R * 1.4 * z], [x - R * z, v]]); g.fill(); } } }
}
const foot = (g, x, y, t, s, z = 1) => { g.save(); g.translate(x, y); g.rotate(t); g.scale(s * z, z); g.beginPath(); g.ellipse(.1, -3.6, 1.45, 1.8, 0, 0, 7); g.fill(); g.beginPath(); g.ellipse(.45, -.9, 1.3, 2.7, 0, 0, 7); g.fill(); g.beginPath(); g.ellipse(-.1, 2.3, 1.95, 1.75, .2, 0, 7); g.fill(); for (const [a, b, r] of [[-1.35, 5.1, .68], [-.3, 5.5, .42], [.55, 5.25, .38], [1.3, 4.75, .36], [1.95, 4.05, .34]]) { g.beginPath(); g.ellipse(a, b + .35, r * .95, r * 1.2, 0, 0, 7); g.fill(); } g.restore(); };
const boot = (g, x, y, t, s, z = 1) => { g.save(); g.translate(x, y); g.rotate(t); g.scale(s * z, z); g.beginPath(); g.moveTo(-1.7, -1.4); g.bezierCurveTo(-2.6, 2, -2.3, 5.2, -.3, 6); g.bezierCurveTo(1.9, 6, 2.5, 2.6, 1.55, -1.4); g.closePath(); g.fill(); g.beginPath(); g.roundRect(-1.55, -5.7, 3, 3.4, 1.3); g.fill(); g.save(); g.globalCompositeOperation = 'destination-out'; g.lineWidth = .42; g.beginPath(); for (let i = 0; i < 4; i++) { g.moveTo(-2.4, .3 + i * 1.35); g.lineTo(2.4, .1 + i * 1.35); } g.stroke(); g.restore(); g.restore(); };
const palm = (g, x, y, t, s, z = 1) => { g.save(); g.translate(x, y); g.rotate(t); g.scale(s * z, z); g.beginPath(); g.ellipse(0, 0, 1.75, 1.9, 0, 0, 7); g.fill(); g.lineCap = 'round'; for (const [a, l, u, w] of [[-1.2, 2.5, .18, .72], [-.42, 3.1, .04, .78], [.4, 2.9, -.07, .76], [1.15, 2.2, -.2, .66]]) { g.lineWidth = w; g.beginPath(); g.moveTo(a, 1.3); g.lineTo(a - Math.sin(u) * l, 1.3 + Math.cos(u) * l); g.stroke(); } g.lineWidth = .8; g.beginPath(); g.moveTo(-1.2, -.6); g.lineTo(-3, .9); g.stroke(); g.restore(); };
async function rug(say) {
  say('The rug...'); const [W, H] = RUG, half = H / 2, k = 9.8, col = canvas(2048, 4096), see = canvas(2048, 4096);
  for (const n of [0, 1]) {
    const c = canvas(W * k, half * k), m = canvas(W * 4, half * 4), from = n * half; const g = inches(c, k, half); g.translate(0, -from); rugPattern(g);
    const q = inches(m, 4, half), rnd = dice(91); q.translate(0, -from); q.fillStyle = '#000'; q.fillRect(0, 0, W, H); q.globalCompositeOperation = 'lighter';
    const blob = (x, y, a, b, hue, v, t = 0) => { q.save(); q.translate(x, y); q.rotate(t); q.scale(a, b); const s = q.createRadialGradient(0, 0, 0, 0, 0, 1); s.addColorStop(0, `rgba(${hue},${v})`); s.addColorStop(.55, `rgba(${hue},${v * .7})`); s.addColorStop(1, `rgba(${hue},0)`); q.fillStyle = s; q.fillRect(-1, -1, 2, 2); q.restore(); };
    for (let i = 0; i < 46; i++) blob(50 + (rnd() - .5) * 30, i * 18.6, 15 + rnd() * 16, 20 + rnd() * 22, '255,0,0', .22 + rnd() * .2, rnd());               // where everybody walks
    for (const [x, y, a, b, v] of [[24, 120, 15, 24, .8], [70, 262, 17, 30, .9], [40, 470, 20, 34, .8], [76, 640, 14, 26, .85], [50, 792, 30, 24, .75], [30, 330, 12, 20, .7]]) blob(x, y, a, b, '255,0,0', v);
    for (const [x, y, a, b, v, t] of [[30, 205, 4.4, 9, 1.5, .3], [84, 418, 6.5, 12, 1.5, -.2], [61, 560, 3.4, 5, 1.4, 1], [20, 700, 5.6, 8, 1.5, .6], [57, 112, 2.6, 3.4, 1.4, 0], [72, 748, 3, 13, 1.4, .9]]) blob(x, y, a, b, '0,0,255', v, t);   // holes and a long tear
    for (const [x, y, a, b, v] of [[64, 44, 20, 26, .7], [38, 420, 16, 22, .55], [70, 690, 18, 17, .6]]) blob(x, y, a, b, '0,255,0', v);
    q.fillStyle = 'rgba(0,255,0,.8)'; for (let i = 0; i < 24; i++) boot(q, 47 + (i % 2 ? 6 : -6) + 5 * Math.sin(i * .31), 14 + i * 26 + rnd() * 4, (rnd() - .5) * .3, i % 2 ? 1 : -1, 1.05);   // muddy boots, all the way to the altar
    const [x3, gl] = screen(1024, 4096), p = program2(gl, QUAD, WORN), u = a => gl.getUniformLocation(p, a); gl.useProgram(p); square(gl, p); gl.viewport(0, 0, 1024, 4096); put(gl, 0, c); put(gl, 1, m); gl.uniform1i(u('uOld'), 0); gl.uniform1i(u('uNew'), 1); gl.uniform2f(u('uSpan'), W, half); gl.uniform1f(u('uFrom'), from);
    for (const [to, v] of [[col, 0], [see, 1]]) { gl.uniform1f(u('uSee'), v); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.finish(); to.getContext('2d').drawImage(x3, n * 1024, 0); await rest(); } gl.getExtension('WEBGL_lose_context')?.loseContext();
  }
  return { col, see };
}

// --- The gallery's rugs: the red runner around the open middle, its corners, and a carpet for each room -----------------------------------
// tools/gallery.py knows where each one is in the picture. Each: [left, top, wide, high (of 2048 by 4096), inches wide, inches high, ...]
const FLOORS = {
  runner1: [0, 0, 342, 4096, 36, 430], runner2: [342, 0, 342, 4096, 36, 430], solar: [684, 0, 1364, 1202, 168, 148], library: [684, 1202, 1364, 1091, 140, 112],
  children: [684, 2293, 800, 800, 74, 74], corner1: [1484, 2293, 342, 342, 36, 36], corner2: [1484, 2635, 342, 342, 36, 36], bed: [684, 3093, 1200, 750, 80, 50],
};
const WALKED = `#version 300 es
precision highp float; in vec2 vAt; out vec4 o; uniform sampler2D uOld, uNew; uniform vec2 uSpan, uKnot; uniform vec4 uSides; uniform float uSee, uSeed, uJoin, uFringe, uRound, uTurn, uBite; ${NOISE}
void main() { vec2 uv = vec2(vAt.x, 1. - vAt.y), r = vAt * uSpan, p = uTurn > .5 ? r.yx : r, P = uTurn > .5 ? uSpan.yx : uSpan; vec3 c = texture(uOld, uv).rgb, m = texture(uNew, uv).rgb; float S = uJoin > 0. ? uSeed * max(0., 1. - p.y / uJoin) : uSeed;
  float big = fb(vec3(p * .045, 1. + S)), fine = fb(vec3(p * .4, 2. + S)), hair = ns(vec3(p.x * 7., p.y * 1.1, 3. + S));
  float L = uSides.x > .5 ? p.x : 99., R = uSides.y > .5 ? P.x - p.x : 99., B = uSides.z > .5 ? p.y : 99., T = uSides.w > .5 ? P.y - p.y : 99., side = min(L, R), ends = min(B, T), edge = side, along = p.y + (L < R ? 0. : 57.);
  if (uFringe < .1 && ends < side) { edge = ends; along = p.x + (B < T ? 111. : 173.); } if (uRound > .5) { vec2 q = p - P * .5; edge = P.x * .5 - .5 - length(q); along = atan(q.y, q.x) * P.x * .5 + 200.; }
  float bite = .3 + uBite * smoothstep(.52, .78, fb(vec3(along * .09, 4. + S, 0.))) + .28 * uBite * ns(vec3(along * 1.1, 7. + S, 0.));
  float hole = m.b + 1.9 * (fb(vec3(p * vec2(.3, .2), 21. + S)) - .5) * step(.03, m.b) + .34 * (fine - .5) + .1 * (hair - .5), gone = max(smoothstep(.46, .5, hole), step(edge, bite)), near = max(smoothstep(.26, .46, hole), smoothstep(bite + 1.3, bite, edge));
  float id = floor(p.x * 2.1), warp = step(.52, fract(p.x * 2.1 + .3 * ns(vec3(p.y * .3, id, 5.)))), fringe = uFringe > .1 ? step(ends, uFringe) : 0., see = 1. - gone;
  if (gone > .5 && edge > bite && uRound < .5) see = warp * step(.34 + .5 * smoothstep(.5, .95, hole), ns(vec3(id * 1.7, p.y * .05, 2. + S)));
  if (fringe > .5) see = warp * step(uFringe * (.05 + .55 * ns(vec3(id, 2., 8. + S))), ends) * step(.6, side);
  if (uSee > .5) { o = vec4(vec3(see), 1.); return; }
  vec2 cell = floor(r * uKnot), k = fract(r * uKnot) - .5; float knot = smoothstep(.62, .1, length(k * vec2(1., 1.15))), dyed = h1(vec3(cell, 1.)); if (uRound < .5) c *= (.62 + .5 * knot) * (.84 + .3 * dyed); else c *= .82 + .3 * ns(vec3(p * 5., 3.));
  c *= .9 + .22 * ns(vec3(p.x * .05, p.y * 1.4, 6. + S));
  float wear = clamp(m.r * .95 + .9 * (big - .5) + .55 * (fine - .5), 0., 1.); vec3 thread = mix(vec3(.25, .19, .13), vec3(.56, .46, .34), warp) * (.75 + .4 * hair) * (.8 + .3 * ns(vec3(p * 3., 1.)));
  c = mix(c, mix(c, vec3(dot(c, vec3(.35, .5, .15))), .35) * 1.08 + .03, smoothstep(.2, .6, wear)); c = mix(c, thread, smoothstep(.56, .82, wear + .16 * (knot - .5)) * .88); c = mix(c, thread, max(near * .85, fringe));
  float mud = smoothstep(.3, .62, m.g * .75 + .5 * (fine - .5) + .2 * (hair - .5)); c = mix(c, vec3(.17, .115, .07) * (.7 + .6 * fine), mud * .72);
  float grime = fb(vec3(p * .09, 12. + S)); c *= mix(vec3(.5, .45, .38), vec3(1.06, 1.02, .96), smoothstep(.3, .6, grime)); c *= mix(.55, 1., smoothstep(0., uBite * 1.6, edge - bite));
  o = vec4(clamp(c, 0., 1.), 1.); }`;

const DYE = { gold: '#b28a45', pale: '#c9a35a', navy: '#12172c', green: '#20371f', red: '#8f2a20', dark: '#4f1410', leaf: '#4e6a3c' };
const bands = (g, W, H, list) => { for (const [a, b, hue] of list) { g.fillStyle = DYE[hue] || hue; g.fillRect(a, a, W - 2 * a, b); g.fillRect(a, H - a - b, W - 2 * a, b); g.fillRect(a, a, b, H - 2 * a); g.fillRect(W - a - b, a, b, H - 2 * a); } };
const spot = (g, x, y, r, hue) => { g.fillStyle = DYE[hue] || hue; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); };
const shape4 = (x, y, R, tall = 1.18) => Array.from({ length: 73 }, (_, i) => { const t = i / 72 * 6.2832, d = R * (.8 + .22 * Math.abs(Math.cos(t * 2)) ** .55); return [x + d * Math.cos(t), y + d * tall * Math.sin(t)]; });
const nest = (g, x, y, list, tall) => { for (const [R, hue] of list) { path(g, shape4(x, y, R, tall)); g.fillStyle = DYE[hue] || hue; g.fill(); } };
function vines(g, x1, y1, x2, y2, z, stem = DYE.gold, bud = DYE.red) {  // a wavy vine from one spot to another, z times as big as the chapel rug's
  const L = Math.hypot(x2 - x1, y2 - y1), n = Math.max(2, Math.round(L / z / 18.5)); g.save(); g.translate(x1, y1); g.rotate(Math.atan2(y2 - y1, x2 - x1)); g.scale(L / n / 18.5, z);
  const pts = Array.from({ length: n * 36 + 1 }, (_, i) => [i * 18.5 / 36, 2.1 * Math.sin(i / 36 * 6.2832)]); g.strokeStyle = stem; g.lineWidth = .9; g.beginPath(); pts.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.stroke();
  for (let i = 0; i < n * 4; i++) { const [x, y] = pts[i * 9 + 4], s = i % 2 ? 1 : -1; for (const e of [-1, 1]) { g.fillStyle = DYE.leaf; g.beginPath(); g.ellipse(x + e * 1.3, y - s * 1.7, .68, 1.55, e * -.7, 0, 7); g.fill(); } spot(g, x, y + s * 2.3, 1.55, bud); spot(g, x, y + s * 2.3, .6, 'pale'); } g.restore();
}
const bellOf = (g, x, y, z, hue, line = DYE.navy) => { g.save(); g.translate(x, y); g.scale(z, z); g.fillStyle = hue; g.beginPath(); g.moveTo(-5, -4.4); g.lineTo(5, -4.4); g.bezierCurveTo(3.4, -2.6, 3.6, 2.6, 2.1, 4); g.quadraticCurveTo(0, 5.4, -2.1, 4); g.bezierCurveTo(-3.6, 2.6, -3.4, -2.6, -5, -4.4); g.fill(); spot(g, 0, -5.3, 1.05, hue); spot(g, 0, 5.7, .9, hue); g.fillStyle = line; g.fillRect(-3.9, -3.2, 7.8, .5); g.fillRect(-2.9, 1.9, 5.8, .45); g.fillRect(-.35, -2.2, .7, 3.5); g.fillRect(-1.3, -.2, 2.6, .7); g.restore(); };
const crownOf = (g, x, y, z, hue) => { g.save(); g.translate(x, y); g.scale(z, z); g.fillStyle = hue; path(g, [[-4.6, -3.6], [4.6, -3.6], [6.2, 3.2], [3.1, .4], [1.6, 3.2], [0, 5.2], [-1.6, 3.2], [-3.1, .4], [-6.2, 3.2]]); g.fill(); for (const [a, b] of [[-6.2, 3.8], [0, 5.9], [6.2, 3.8]]) spot(g, a, b, .85, hue); g.fillStyle = DYE.navy; g.fillRect(-4.6, -1.9, 9.2, .45); for (const a of [-3, 0, 3]) spot(g, a, -2.75, .55, 'red'); g.restore(); };
const crossOf = (g, x, y, z, hue) => { g.save(); g.translate(x, y); g.scale(z, z); g.fillStyle = hue; for (let q = 0; q < 4; q++) { path(g, [[-1.3, 0], [-1.3, 11], [-4.4, 14.6], [-1.5, 14], [0, 18], [1.5, 14], [4.4, 14.6], [1.3, 11], [1.3, 0]]); g.fill(); g.rotate(Math.PI / 2); } spot(g, 0, 0, 2.6, 'red'); for (let q = 0; q < 4; q++) { const t = q * Math.PI / 2 + .785; spot(g, 12 * Math.cos(t), 12 * Math.sin(t), 2.2, 'red'); spot(g, 12 * Math.cos(t), 12 * Math.sin(t), .9, 'pale'); } g.restore(); };
const lozenge = (g, x, y, z) => { for (const [R, hue] of [[6.4, 'gold'], [5.5, 'green'], [3.2, 'pale'], [2, 'red']]) { g.fillStyle = DYE[hue]; path(g, [[x, y - R * 1.4 * z], [x + R * z, y], [x, y + R * 1.4 * z], [x - R * z, y]]); g.fill(); } };
const spill = (g, rnd, x, y, r, hue, how = 'multiply') => { g.save(); g.globalCompositeOperation = how; g.filter = how === 'multiply' ? 'blur(3px)' : 'blur(.7px)'; g.fillStyle = hue; g.beginPath(); const dot_ = (a, b, s) => { g.moveTo(a + s, b); g.arc(a, b, s, 0, 7); }; for (let i = 0; i < 13; i++) { const t = rnd() * 6.3, d = rnd() * r * .62; dot_(x + d * Math.cos(t), y + d * Math.sin(t), r * (.25 + .3 * rnd())); } for (let i = 0; i < 16; i++) { const t = rnd() * 6.3, d = r * (1.05 + rnd() * .9); dot_(x + d * Math.cos(t), y + d * Math.sin(t), r * (.02 + .06 * rnd())); } g.fill(); g.restore(); };
const sewn = (g, x1, y1, x2, y2) => { const L = Math.hypot(x2 - x1, y2 - y1), a = (x2 - x1) / L, b = (y2 - y1) / L; g.strokeStyle = 'rgba(8,5,4,.8)'; g.lineWidth = .5; g.beginPath(); g.moveTo(x1, y1); g.lineTo(x2, y2); g.stroke(); g.strokeStyle = '#8d7a58'; g.lineWidth = .22; for (let s = .5; s < L; s += 1.1) { g.beginPath(); g.moveTo(x1 + a * s - b * .8 - a * .2, y1 + b * s + a * .8 - b * .2); g.lineTo(x1 + a * s + b * .8 + a * .2, y1 + b * s - a * .8 + b * .2); g.stroke(); } };
const RUNNER = [[0, 5.6, 'navy'], [0, 1.1, 'dark'], [1.1, .45, 'gold'], [5.2, .5, 'gold'], [5.7, 1, 'green'], [6.7, .35, 'gold']];
function runnerPattern(g, n) {  // every 43 inches it starts again, and its far end meets the far end of another one
  damask(g, 36, 436, 8.6, '#5c0d10', '#7c1c19'); bands(g, 36, 470, RUNNER); for (const x of [3.35, 32.65]) vines(g, x, 6, x, 430 + 1.5, .5); vines(g, 6, 3.35, 30, 3.35, .5);
  for (let i = 0; i < 10; i++) { const y = 21.5 + 43 * i, kind = (i + n) % 3; nest(g, 18, y, [[9.9, 'gold'], [9.4, 'green'], [8.5, 'gold'], [8.1, 'navy']]); if (kind === 0) bellOf(g, 18, y, .84, '#b9924b'); else if (kind === 1) crossOf(g, 18, y, .38, DYE.gold); else crownOf(g, 18, y - .5, .8, '#b9924b'); for (let q = 0; q < 12; q++) { const t = (q + .5) / 12 * 6.2832; spot(g, 18 + 6.5 * Math.cos(t), y + 7.6 * Math.sin(t), .36, 'red'); } lozenge(g, 18, y + 21.5, .62); for (const s of [-1, 1]) lozenge(g, 18 + s * 7.3, y + 21.5, .34); for (const s of [-1, 1]) for (const e of [-1, 1]) { spot(g, 18 + s * 8.4, y + e * 12.6, .9, 'gold'); spot(g, 18 + s * 8.4, y + e * 12.6, .45, 'red'); } }
  sewn(g, 0, .3, 36, .3);
}
function cornerPattern(g, n) {
  damask(g, 36, 36, 8.6, '#1a3320', '#2b4f30'); bands(g, 36, 36, RUNNER.map(([a, b, hue]) => [a, b, hue === 'green' ? 'dark' : hue])); for (const s of [3.35, 32.65]) { vines(g, s, 6, s, 30, .5); vines(g, 6, s, 30, s, .5); } nest(g, 18, 18, [[10.6, 'gold'], [10.1, '#5c0d10'], [9, 'gold'], [8.5, 'navy']], 1); if (n) crossOf(g, 18, 18, .4, DYE.gold); else crownOf(g, 18, 17.4, .9, '#b9924b');
  for (const a of [3.35, 32.65]) for (const b of [3.35, 32.65]) { spot(g, a, b, 1.7, 'gold'); spot(g, a, b, 1.1, 'red'); } for (const a of [9, 27]) for (const b of [9, 27]) lozenge(g, a, b, .26); sewn(g, 35.7, 0, 35.7, 36); sewn(g, 0, 35.7, 36, 35.7);
}
function solarPattern(g) {  // green, with a sun in the middle. The bell hangs in it
  const W = 168, H = 148, X = W / 2, Y = H / 2; damask(g, W, H, 17, '#17301d', '#27492c'); bands(g, W, H, [[0, 17, '#5c0d10'], [0, 2.6, 'navy'], [2.6, .9, 'gold'], [15, .9, 'gold'], [15.9, 2, 'navy'], [17.9, .7, 'gold']]);
  for (const y of [9.2, H - 9.2]) vines(g, 16, y, W - 16, y, 1.05, DYE.gold, '#27508a'); for (const x of [9.2, W - 9.2]) vines(g, x, 16, x, H - 16, 1.05, DYE.gold, '#27508a'); for (const x of [9.2, W - 9.2]) for (const y of [9.2, H - 9.2]) { nest(g, x, y, [[6.4, 'gold'], [5.7, 'navy']], 1); crossOf(g, x, y, .26, DYE.gold); }
  nest(g, X, Y, [[47, 'gold'], [45.8, 'navy'], [42.6, 'gold'], [41.6, '#5c0d10']], .96); for (let i = 0; i < 32; i++) { const t = i / 32 * 6.2832, long = i % 2 ? 29 : 35, w = i % 2 ? .05 : .075, out = []; for (const s of [-1, 1]) { const l = []; for (let q = 0; q <= 32; q++) { const d = mix(17, long, q / 32), a = t + s * w * (1 - q / 32) * 1.3 + (i % 2 ? .055 * Math.sin(q * .4) * Math.min(1, q / 8) : 0); l.push([X + d * Math.cos(a), Y + d * Math.sin(a)]); } out.push(...(s < 0 ? l : l.reverse())); } path(g, out); g.fillStyle = i % 2 ? '#a5602c' : DYE.pale; g.fill(); }
  for (const [r, hue] of [[19, 'gold'], [18, 'navy'], [17, 'pale'], [16.2, 'navy']]) spot(g, X, Y, r, hue); bellOf(g, X, Y, 2.05, '#b9924b'); for (let q = 0; q < 24; q++) { const t = q / 24 * 6.2832; spot(g, X + 14 * Math.cos(t), Y + 14 * Math.sin(t), .6, 'red'); }
  for (const s of [-1, 1]) for (const e of [-1, 1]) { const x = X + s * 50.5, y = Y + e * 41; nest(g, x, y, [[13, 'gold'], [12.2, 'navy'], [10.6, 'gold'], [10, '#5c0d10']], 1); crownOf(g, x, y - .7, 1.05, '#b9924b'); } for (const s of [-1, 1]) { lozenge(g, X + s * 57, Y, 1.05); lozenge(g, X, Y + s * 50.2, .5); }
}
function libraryPattern(g) {  // eight-sided stars in rows, like the carpets that came up the trade roads
  const W = 140, H = 112; damask(g, W, H, 9, '#17301d', '#21402a'); bands(g, W, H, [[0, 15, '#3c1210'], [0, 2, 'navy'], [2, .8, 'gold'], [13.2, .8, 'gold'], [14, 1.6, 'navy'], [15.6, .6, 'gold']]);
  const eight = (x, y, r, turn = Math.PI / 8) => Array.from({ length: 8 }, (_, i) => [x + r * Math.cos(turn + i * Math.PI / 4), y + r * Math.sin(turn + i * Math.PI / 4)]), box = (x, y, r, turn) => Array.from({ length: 4 }, (_, i) => [x + r * Math.cos(turn + i * Math.PI / 2), y + r * Math.sin(turn + i * Math.PI / 2)]), fill = (p, hue) => { path(g, p); g.fillStyle = DYE[hue] || hue; g.fill(); };
  const row = (x1, y1, x2, y2) => { const L = Math.hypot(x2 - x1, y2 - y1), n = Math.round(L / 10.4); for (let i = 0; i < n; i++) { const q = (i + .5) / n, x = mix(x1, x2, q), y = mix(y1, y2, q); if (i % 2) { fill(box(x, y, 4.6, 0), 'gold'); fill(box(x, y, 3.9, 0), 'green'); fill(box(x, y, 2.1, 0), 'pale'); } else { fill(eight(x, y, 4.3), 'gold'); fill(eight(x, y, 3.7), 'navy'); fill(box(x, y, 2.9, 0), 'red'); fill(box(x, y, 2.9, Math.PI / 4), 'red'); spot(g, x, y, 1.1, 'pale'); } } }; row(14, 7.6, W - 14, 7.6); row(14, H - 7.6, W - 14, H - 7.6); row(7.6, 4, 7.6, H - 4); row(W - 7.6, 4, W - 7.6, H - 4);
  for (let i = 0; i < 3; i++) for (let j = 0; j < 2; j++) { const x = 34.4 + i * 35.6, y = 36.4 + j * 39.2, hue = (i + j) % 2; fill(eight(x, y, 18.4), 'gold'); fill(eight(x, y, 17.5), hue ? '#5c0d10' : 'navy'); fill(eight(x, y, 15.2), 'gold'); fill(eight(x, y, 14.6), hue ? 'navy' : '#5c0d10'); for (const t of [0, Math.PI / 4]) fill(box(x, y, 12.6, t), 'pale'); for (const t of [0, Math.PI / 4]) fill(box(x, y, 11.3, t), 'green'); fill(eight(x, y, 6.9), 'gold'); fill(eight(x, y, 6.2), hue ? '#5c0d10' : 'navy'); if (hue) bellOf(g, x, y, .7, '#b9924b'); else crossOf(g, x, y, .3, DYE.gold); for (let q = 0; q < 8; q++) { const t = q * Math.PI / 4; spot(g, x + 9.4 * Math.cos(t), y + 9.4 * Math.sin(t), .7, 'red'); } }
  for (let i = 0; i < 4; i++) for (let j = 0; j < 3; j++) { const x = 16.6 + i * 35.6, y = 16.8 + j * 39.2; if (i % 3 && j % 2 || i % 3 && j !== 1 || j === 1) { const inside = Math.abs(y - 56) < 39 && Math.abs(x - 70) < 53; if (inside) lozenge(g, x, y, .6); } }
}
function ragPattern(g) {  // rags plaited into a rope, and the rope sewn round and round
  const rnd = dice(14), hues = ['#5d6a3c', '#a89c80', '#7d2f26', '#3d4f68', '#a07a3a', '#5b4634', '#8a8f7c', '#8b5a4c']; g.fillStyle = '#241c13'; g.fillRect(0, 0, 74, 74); let hue = hues[0], left = 0;
  for (let t = 0, r = 36; r > .8;) { const step = 1.15 / r; for (const s of [-1, 1]) { if (left-- <= 0) { hue = hues[Math.floor(rnd() * hues.length)]; left = 16 + rnd() * 46; } const x = 37 + (r + s * .46) * Math.cos(t + s * step * .25), y = 37 + (r + s * .46) * Math.sin(t + s * step * .25); g.save(); g.translate(x, y); g.rotate(t + Math.PI / 2 + s * .62); g.fillStyle = 'rgba(10,7,4,.75)'; g.beginPath(); g.ellipse(0, 0, 1.12, .66, 0, 0, 7); g.fill(); g.fillStyle = hue; g.beginPath(); g.ellipse(0, 0, .98, .53, 0, 0, 7); g.fill(); g.fillStyle = 'rgba(255,245,220,.16)'; g.beginPath(); g.ellipse(0, .15, .7, .2, 0, 0, 7); g.fill(); g.restore(); } t += step; r -= 2.05 * step / 6.2832; }
}
function bedPattern(g) {  // the first thing under his feet every morning is his own crown
  const W = 80, H = 50; damask(g, W, H, 10, '#5c0d10', '#7c1c19'); bands(g, W, H, [[0, 9, 'navy'], [0, 1.4, 'dark'], [1.4, .6, 'gold'], [8.2, .6, 'gold'], [8.8, 1.1, 'green'], [9.9, .4, 'gold']]); for (const y of [5, H - 5]) vines(g, 10, y, W - 10, y, .66); for (const x of [5, W - 5]) vines(g, x, 10, x, H - 10, .66); nest(g, 40, 25, [[14.5, 'gold'], [13.9, 'green'], [12.6, 'gold'], [12.1, 'navy']], .98); crownOf(g, 40, 24.2, 1.35, '#b9924b'); for (const s of [-1, 1]) { nest(g, 40 + s * 21.5, 25, [[7.2, 'gold'], [6.7, 'navy']], 1.2); bellOf(g, 40 + s * 21.5, 25, .7, '#b9924b'); for (const e of [-1, 1]) lozenge(g, 40 + s * 15.2, 25 + e * 10.6, .42); } for (const x of [5, W - 5]) for (const y of [5, H - 5]) { spot(g, x, y, 2.3, 'gold'); spot(g, x, y, 1.5, 'red'); }
}
async function galleryRugs(say) {
  const col = canvas(2048, 4096), see = canvas(2048, 4096); col.getContext('2d').fillStyle = '#2a1210'; col.getContext('2d').fillRect(0, 0, 2048, 4096); see.getContext('2d').fillStyle = '#000'; see.getContext('2d').fillRect(0, 0, 2048, 4096);
  const jobs = {  // how it's drawn, how it was treated, and its edges: worn on [left, right, bottom, top], how much was torn off, its fringe, whether its threads run sideways
    runner1: { n: 0, sides: [1, 1, 0, 0], bite: 1.5, join: 344 }, runner2: { n: 1, sides: [1, 1, 0, 0], bite: 1.5, join: 344 }, corner1: { sides: [1, 0, 1, 0], bite: 1.5 }, corner2: { sides: [1, 0, 1, 0], bite: 1.5 },
    solar: { sides: [1, 1, 1, 1], bite: 3.2, fringe: 5.5, turn: 1 }, library: { sides: [1, 1, 1, 1], bite: 3, fringe: 5, turn: 1 }, children: { round: 1, sides: [0, 0, 0, 0], bite: 2 }, bed: { sides: [1, 1, 1, 1], bite: 2, fringe: 3.6, turn: 1 },
  };
  let seed = 3; for (const [name, [X, Y, w, h, W, H]] of Object.entries(FLOORS)) {
    say(name + '...'); const a = jobs[name], c = canvas(w, h), m = canvas(W * 4, H * 4), g = inches(c, h / H, H), q = inches(m, 4, H), rnd = dice(seed * 31); const f = (a.fringe || 0) * .9; g.setTransform(w / W, 0, 0, -h / H, 0, h); g.fillStyle = '#3a2c1c'; g.fillRect(0, 0, W, H); g.translate(f, 0); g.scale((W - 2 * f) / W, 1); ({ runner1: () => runnerPattern(g, 0), runner2: () => runnerPattern(g, 1), corner1: () => cornerPattern(g, 0), corner2: () => cornerPattern(g, 1), solar: () => solarPattern(g), library: () => libraryPattern(g), children: () => ragPattern(g), bed: () => bedPattern(g) })[name](); g.setTransform(w / W, 0, 0, -h / H, 0, h);
    q.fillStyle = '#000'; q.fillRect(0, 0, W, H); q.globalCompositeOperation = 'lighter'; const blob = (x, y, a, b, hue, v, t = 0) => { q.save(); q.translate(x, y); q.rotate(t); q.scale(a, b); const s = q.createRadialGradient(0, 0, 0, 0, 0, 1); s.addColorStop(0, `rgba(${hue},${v})`); s.addColorStop(.55, `rgba(${hue},${v * .7})`); s.addColorStop(1, `rgba(${hue},0)`); q.fillStyle = s; q.fillRect(-1, -1, 2, 2); q.restore(); }, R = '255,0,0', G = '0,255,0', B = '0,0,255';
    if (a.join) {  // everybody walks here. Near its far end both of them look the same, so that no seam shows
      const same = dice(5); for (let y = 6; y < 440; y += 15) { const r = y > 300 ? same : rnd; blob(18 + (r() - .5) * 9, y, 7 + r() * 7, 12 + r() * 12, R, .24 + r() * .22, r()); }
      const list = a.n ? [[11, 58, 8, 17, .8], [24, 150, 9, 22, .85], [14, 236, 9, 15, .75], [22, 292, 7, 14, .8]] : [[23, 40, 8, 15, .8], [13, 112, 9, 20, .85], [21, 196, 10, 24, .9], [10, 274, 7, 13, .7]]; for (const [x, y, p, s, v] of list) blob(x, y, p, s, R, v);
      for (const [x, y, p, s, t] of a.n ? [[26, 148, 2.3, 5, .4], [12, 240, 1.7, 2.6, 0], [20, 78, 1.3, 1.9, 0]] : [[21, 199, 3.1, 6, -.3], [9, 118, 1.9, 3.4, .5], [28, 30, 1.4, 2, 0]]) blob(x, y, p, s, B, 1.5, t);
      for (const [x, y, p, s, v] of a.n ? [[20, 30, 9, 12, .6], [10, 190, 7, 12, .55]] : [[13, 72, 8, 12, .6], [25, 250, 8, 14, .6]]) blob(x, y, p, s, G, v); q.fillStyle = 'rgba(0,255,0,.75)'; for (let i = 0; i < 12; i++) boot(q, 18 + (i % 2 ? 4.6 : -4.6) + 2 * Math.sin(i * .5), (a.n ? 150 : 14) + i * 15 + rnd() * 3, (rnd() - .5) * .3, i % 2 ? 1 : -1, .92);
      if (a.n) { spill(g, rnd, 25, 112, 5.5, 'rgb(96,40,52)'); spill(g, rnd, 12, 270, 1.6, 'rgba(214,200,160,.85)', 'source-over'); } else { spill(g, rnd, 12, 158, 6.5, 'rgb(74,24,22)'); for (let i = 0; i < 9; i++) spill(g, rnd, 15 + i * 1.1 + rnd() * 2, 168 + i * 7, 1.5 - i * .1, 'rgb(74,24,22)'); }
    } else if (name.startsWith('corner')) { blob(18, 18, 15, 15, R, .42); blob(name === 'corner1' ? 24 : 12, 13, 8, 7, R, .7); blob(name === 'corner1' ? 9 : 28, 25, 5, 6, G, .6); if (name === 'corner1') blob(27, 29, 1.8, 2.6, B, 1.4, .5); else spill(g, rnd, 11, 13, 3.4, 'rgb(84,34,40)'); }
    else if (name === 'solar') { for (let i = 0; i < 34; i++) blob(W * rnd(), H * rnd(), 12 + rnd() * 16, 12 + rnd() * 16, R, .14 + rnd() * .2); for (const [x, y, p, s, v] of [[36, 50, 18, 13, .8], [120, 96, 20, 15, .75], [92, 24, 24, 9, .8], [66, 116, 12, 10, .7]]) blob(x, y, p, s, R, v); for (const [x, y, p, s, t] of [[38, 48, 6, 4, .3], [124, 99, 4.5, 3, .5], [141, 30, 3.4, 2.6, 0], [90, 22, 2.6, 2, 0]]) blob(x, y, p, s, B, 1.5, t); for (const [x, y, p, s] of [[58, 32, 14, 11], [134, 62, 11, 12]]) blob(x, y, p, s, G, .6); spill(g, rnd, 52, 92, 9, 'rgb(92,36,50)'); spill(g, rnd, 118, 47, 2.2, 'rgba(214,200,160,.85)', 'source-over'); spill(g, rnd, 112, 42, 1.3, 'rgba(214,200,160,.85)', 'source-over'); q.fillStyle = 'rgba(0,255,0,.75)'; for (let i = 0; i < 8; i++) boot(q, 60 + i * 2.4 + (i % 2 ? 5 : -5), 6 + i * 12, -.18 + (rnd() - .5) * .3, i % 2 ? 1 : -1, 1); }
    else if (name === 'library') { for (let i = 0; i < 26; i++) blob(W * rnd(), H * rnd(), 11 + rnd() * 14, 11 + rnd() * 14, R, .14 + rnd() * .2); for (const [x, y, p, s, v] of [[54, 24, 20, 9, .85], [86, 90, 20, 9, .85], [20, 74, 9, 14, .7]]) blob(x, y, p, s, R, v); for (const [x, y, p, s, t] of [[56, 23, 4.5, 2.6, .2], [22, 82, 3.4, 4.4, 0], [122, 32, 2.6, 2, 0]]) blob(x, y, p, s, B, 1.5, t); blob(112, 84, 12, 10, G, .55); spill(g, rnd, 101, 29, 8, 'rgba(8,9,26,.9)', 'source-over'); for (let i = 0; i < 9; i++) spill(g, rnd, 103 + i * 3.1, 24 - i * 1.6 + rnd() * 3, .9, 'rgba(8,9,26,.85)', 'source-over'); spill(g, rnd, 40, 88, 1.9, 'rgba(214,200,160,.85)', 'source-over'); }   // somebody knocked over the ink
    else if (name === 'children') { blob(37, 37, 22, 20, R, .35); blob(24, 46, 10, 8, R, .7); blob(52, 24, 3.6, 2.6, B, 1.5, .6); blob(17, 30, 2.4, 2, B, 1.4); blob(46, 54, 9, 8, G, .7); spill(g, rnd, 50, 40, 5, 'rgb(120,86,62)'); spill(g, rnd, 29, 20, 2.4, 'rgb(70,84,124)'); }
    else { blob(40, 25, 26, 13, R, .36); blob(27, 14, 12, 7, R, .75); blob(56, 36, 10, 7, R, .65); blob(25, 13, 3, 2, B, 1.5, .4); blob(66, 30, 2, 2.6, B, 1.4); blob(50, 12, 9, 6, G, .6); spill(g, rnd, 54, 31, 5, 'rgb(88,32,46)'); for (let i = 0; i < 5; i++) spill(g, rnd, 60 + i * 3.6, 27 - i * 2.4, 1.2 - i * .12, 'rgb(88,32,46)'); }
    const [x3, gl] = screen(w, h), p = program2(gl, QUAD, WALKED), u = s => gl.getUniformLocation(p, s); gl.useProgram(p); square(gl, p); gl.viewport(0, 0, w, h); put(gl, 0, c); put(gl, 1, m); gl.uniform1i(u('uOld'), 0); gl.uniform1i(u('uNew'), 1); gl.uniform2f(u('uSpan'), W, H); gl.uniform2f(u('uKnot'), w / W / 3.1, h / H / 2.8); gl.uniform4f(u('uSides'), ...a.sides); for (const [s, v] of [['uSeed', seed * 1.37], ['uJoin', a.join || 0], ['uFringe', a.fringe || 0], ['uRound', a.round || 0], ['uTurn', a.turn || 0], ['uBite', a.bite]]) gl.uniform1f(u(s), v);
    for (const [to, v] of [[col, 0], [see, 1]]) { gl.uniform1f(u('uSee'), v); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.finish(); to.getContext('2d').drawImage(x3, X, Y); } gl.getExtension('WEBGL_lose_context')?.loseContext(); seed++; await rest();
  }
  return { col, see };
}

// --- Blood, mud, and scorch marks: a sheet of sixteen squares, some of them two high. tools/atmosphere.py knows where each one is ---------
const STAINS = {  // name: [column, row, rows high, inches wide, what it is, how it's drawn]
  pool1: [0, 0, 1, 70, 'blood', (g, r) => { for (let i = 0; i < 15; i++) { const t = r() * 6.3, d = r() * 14; blotch(g, 35 + d * Math.cos(t) * 1.3, 35 + d * Math.sin(t), 6 + r() * 8); } for (let i = 0; i < 26; i++) { const t = r() * 6.3, d = 21 + r() * 11; blotch(g, 35 + d * Math.cos(t), 35 + d * Math.sin(t), .5 + r() * 1.3); } }],
  pool2: [1, 0, 1, 70, 'blood', (g, r) => { for (let i = 0; i < 11; i++) blotch(g, 24 + i * 2.2 + r() * 4, 40 - i * 1.1 + (r() - .5) * 12, 5 + r() * 6); for (const [x, y, l, t] of [[30, 30, 21, -1.9], [40, 28, 17, -1.35], [22, 36, 13, -2.5]]) run(g, x, y, t, l, 1.9, r); for (let i = 0; i < 18; i++) blotch(g, 10 + r() * 50, 10 + r() * 50, .4 + r() * .9); }],
  pool3: [2, 0, 1, 70, 'blood', (g, r) => { for (let i = 0; i < 9; i++) blotch(g, 25 + (r() - .5) * 16, 44 + (r() - .5) * 12, 5 + r() * 5); drag(g, [[28, 42], [38, 33], [49, 22], [57, 12]], 9, r, .8); palm(g, 52, 42, -.9, 1, 1.5); palm(g, 58, 29, -1.1, -1, 1.5); }],
  drops: [3, 0, 1, 70, 'blood', (g, r) => { for (let i = 0; i < 46; i++) { const q = r(), x = 8 + q * 54, y = 12 + q * 44 + (r() - .5) * 15, s = .5 + r() * r() * 2.9; blotch(g, x, y, s); if (s > 1.4) for (let n = 0; n < 7; n++) { const t = r() * 6.3; blotch(g, x + Math.cos(t) * s * 1.9, y + Math.sin(t) * s * 1.9, .22 + r() * .3); } } }],
  drag1: [0, 1, 2, 62, 'blood', (g, r) => { drag(g, [[31, 8], [27, 34], [36, 62], [29, 92], [33, 116]], 19, r, 1); for (let i = 0; i < 6; i++) blotch(g, 31 + (r() - .5) * 12, 12 + r() * 9, 4 + r() * 4); drag(g, [[46, 40], [51, 60], [47, 88]], 3.4, r, .8); }],
  drag2: [1, 1, 2, 62, 'blood', (g, r) => { for (const s of [-1, 1]) drag(g, [[31 + s * 7, 6], [31 + s * 9, 36], [30 + s * 6, 70], [33 + s * 8, 118]], 6.5, r, .9); for (let i = 0; i < 7; i++) palm(g, 31 + (i % 2 ? 19 : -19) + r() * 3, 22 + i * 13, (i % 2 ? -.25 : .25) + r() * .2, i % 2 ? -1 : 1, 1.35); }],
  feet: [2, 1, 2, 62, 'blood', (g, r) => { for (let i = 0; i < 8; i++) { g.globalAlpha = 1 - i * .085; foot(g, 31 + (i % 2 ? 7 : -7) + 3 * Math.sin(i * .8), 11 + i * 14.4, (r() - .5) * .22 + (i % 2 ? -.12 : .12), i % 2 ? 1 : -1, 1.42); } g.globalAlpha = 1; for (let i = 0; i < 22; i++) blotch(g, 14 + r() * 34, 8 + r() * 108, .3 + r() * .8); }],
  mud: [3, 1, 2, 62, 'mud', (g, r) => { for (let i = 0; i < 12; i++) { const s = i % 2 ? 1 : -1, back = i > 7; boot(g, back ? 14 + s * 5 + r() * 2 : 36 + s * 6 + r() * 2, back ? 108 - (i - 8) * 22 : 10 + i * 14, (back ? Math.PI : 0) + (r() - .5) * .3, s, 1.15); } for (let i = 0; i < 46; i++) blotch(g, 8 + r() * 46, 6 + r() * 112, .25 + r() * r() * 1.1); }],
  splash: [0, 3, 1, 70, 'blood', (g, r) => { for (let i = 0; i < 8; i++) blotch(g, 33 + (r() - .5) * 11, 47 + (r() - .5) * 9, 3 + r() * 4); for (let i = 0; i < 52; i++) { const t = .2 + r() * 2.9, d = 10 + r() * 20; streak(g, 33 + Math.cos(t) * d, 44 + Math.sin(t) * d * .8, t, .8 + r() * 2.6, .25 + r() * .7); } for (const [x, l] of [[25, 24], [30, 37], [34.5, 30], [39, 40], [43, 19]]) run(g, x, 44, -Math.PI / 2, l, 1.25, r); }],
  hands: [1, 3, 1, 70, 'blood', (g, r) => { for (const [x, y, t, s, l] of [[20, 50, .2, 1, 26], [36, 54, -.15, -1, 19], [52, 44, -.4, -1, 30]]) { palm(g, x, y, t, s, 1.7); drag(g, [[x, y - 1], [x + 2 * s, y - l * .5], [x + 1.4 * s, y - l]], 5.4, r, .62); run(g, x + 1, y - 2, -Math.PI / 2, l * .8, .7, r); } for (let i = 0; i < 12; i++) blotch(g, 12 + r() * 46, 14 + r() * 44, .3 + r() * .7); }],
  scorch: [2, 3, 1, 120, 'scorch', (g, r) => { const s = g.createRadialGradient(60, 60, 2, 60, 60, 47); s.addColorStop(0, 'rgba(255,255,255,1)'); s.addColorStop(.45, 'rgba(255,255,255,.78)'); s.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = s; g.fillRect(0, 0, 120, 120); g.fillStyle = '#fff'; for (let i = 0; i < 46; i++) { const t = r() * 6.3, d = 16 + r() * 25; streak(g, 60 + Math.cos(t) * d, 60 + Math.sin(t) * d, t, 4 + r() * 9, .5 + r() * 1.3); } }],
  wipe: [3, 3, 1, 70, 'blood', (g, r) => { drag(g, [[10, 24], [26, 40], [44, 44], [60, 34]], 15, r, .9); for (let i = 0; i < 20; i++) blotch(g, 46 + r() * 16, 24 + r() * 24, .3 + r() * 1.1); }],
};
function blotch(g, x, y, s) { g.beginPath(); g.ellipse(x, y, s, s * .92, 0, 0, 7); g.fill(); }
function streak(g, x, y, t, l, w) { g.beginPath(); g.ellipse(x, y, l, w * .5, t, 0, 7); g.fill(); blotch(g, x + Math.cos(t) * l * .8, y + Math.sin(t) * l * .8, w * .7); }
function run(g, x, y, t, l, w, r) { g.lineCap = 'round'; let a = x, b = y; for (let i = 0; i < 14; i++) { const c = a + Math.cos(t) * l / 14 + (r() - .5) * .35, d = b + Math.sin(t) * l / 14; g.lineWidth = w * (1 - i / 14 * .45); g.beginPath(); g.moveTo(a, b); g.lineTo(c, d); g.stroke(); a = c; b = d; } blotch(g, a, b, w * .72); }
function drag(g, pts, wide, r, much) {
  const line = bend(pts, .8), n = Math.round(wide * 3.4); g.lineCap = 'butt';
  for (let j = 0; j < n; j++) {
    const q = j / n * 2 - 1, from = r() * .12, to = 1 - r() * r() * .75 * (.4 + Math.abs(q)), seed = r() * 99; g.lineWidth = .24 + r() * .6;
    const at = i => { const [a, b] = line[Math.max(0, i - 1)], [c, d] = line[Math.min(line.length - 1, i + 1)], t = Math.atan2(d - b, c - a), o = q * wide / 2 * (.84 + .24 * noise(i * .07, 1, 3)); return [line[i][0] - Math.sin(t) * o, line[i][1] + Math.cos(t) * o]; };
    for (let i = Math.floor(from * line.length) + 1; i < to * line.length - 2; i += 3) {
      const v = much * (1.05 - i / line.length * .55) * (.62 + .6 * noise(i * .1, seed, 1)); if (v < .12) continue; g.strokeStyle = `rgba(255,255,255,${Math.min(1, v)})`; g.beginPath(); g.moveTo(...at(i - 1)); for (let h = i; h < i + 3; h++) g.lineTo(...at(Math.min(h, line.length - 1))); g.stroke();
    }
  }
  g.strokeStyle = '#fff';
}
async function stains(say) {
  const col = canvas(2048, 2048), see = canvas(2048, 2048), G = col.getContext('2d'), S = see.getContext('2d'); G.fillStyle = '#1c0503'; G.fillRect(0, 0, 2048, 2048); S.fillStyle = '#000'; S.fillRect(0, 0, 2048, 2048); let n = 0;
  for (const [name, [cx, cy, tall, wide, kind, draw]] of Object.entries(STAINS)) {
    say(name + '...'); const w = 512, h = 512 * tall, k = w / wide, sharp = canvas(w, h), g = inches(sharp, k, h / k); g.fillStyle = g.strokeStyle = '#fff'; draw(g, dice(300 + n++ * 17));
    const soft = canvas(w, h), q = soft.getContext('2d', { willReadFrequently: true }); q.fillStyle = '#000'; q.fillRect(0, 0, w, h); q.filter = `blur(${kind === 'scorch' ? 9 : /feet|hands|drag2|mud/.test(name) ? 1.5 : 2.2}px)`; q.drawImage(sharp, 0, 0); const a = q.getImageData(0, 0, w, h); const wideC = canvas(w, h), q2 = wideC.getContext('2d', { willReadFrequently: true }); q2.fillStyle = '#000'; q2.fillRect(0, 0, w, h); q2.filter = 'blur(13px)'; q2.drawImage(sharp, 0, 0); const b = q2.getImageData(0, 0, w, h).data;
    const c = new ImageData(w, h), d = new ImageData(w, h), A = a.data, X = cx * 512, Y = cy * 512;
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const wob = { pool1: 24, pool2: 22, pool3: 9, drag1: 9, splash: 6 }[name] || 4, near_ = (u, v) => Math.max(0, Math.min(h - 1, Math.round(v))) * w * 4 + Math.max(0, Math.min(w - 1, Math.round(u))) * 4, here = near_(x + wob * (noise(x * .021, y * .021, n + 30) + .5 * noise(x * .06, y * .06, n + 33) - .75), y + wob * (noise(x * .021, y * .021, n + 50) + .5 * noise(x * .06, y * .06, n + 53) - .75));
      const i = (y * w + x) * 4, f = noise(x * .045, y * .045, n) * .6 + noise(x * .13, y * .13, n + 9) * .4, e = Math.min(x, y, w - 1 - x, h - 1 - y), m = A[here] / 255, deep = b[here] / 255; let v, o;
      if (kind === 'scorch') { const t = Math.atan2(y - h / 2, x - w / 2), ray = noise(Math.cos(t) * 7, Math.sin(t) * 7, 3) * .6 + noise(Math.cos(t) * 21, Math.sin(t) * 21, 5) * .4; const out = Math.hypot(y - h / 2, x - w / 2) / w; o = ramp(.08, .8, m * mix(1.15, .3 + 1.25 * ray, ramp(.05, .27, out)) + (f - .5) * .3 * ramp(0, .25, m)) * .9; const ash = ramp(.35, .8, noise(x * .2, y * .2, 4) * .5 + .4 - m * .5); v = [mix(9, 74, ash * .5), mix(8, 64, ash * .5), mix(8, 55, ash * .5)]; }
      else if (kind === 'mud') { o = ramp(.24, .5, m + f * .22) * .92; const t = .75 + f * .45 - deep * .2; v = [66 * t, 46 * t, 29 * t]; }
      else { o = ramp(.26, .46, m + f * .17); const rim = 1 - ramp(.3, .75, m + f * .2), t = 1 - deep * .5 + f * .16; v = [mix(74, 52, rim) * t, mix(5, 9, rim) * t, mix(5, 6, rim) * t]; o *= mix(.97, .8, rim); }
      o *= ramp(2, 12, e); for (let j = 0; j < 3; j++) { c.data[i + j] = v[j]; d.data[i + j] = o * 255; } c.data[i + 3] = d.data[i + 3] = 255;
    }
    G.putImageData(c, X, Y); S.putImageData(d, X, Y); await rest();
  }
  return { col, see };
}

// --- Ivy that climbs a wall: two plants, each in two layers, so the front leaves stand off the back ones --------------------
const IVY = [130, 170];
function ivyLeaf(g, x, y, t, s, hue, r) {
  const at = (a, d) => [Math.sin(a) * d, -Math.cos(a) * d], lobes = [[0, 1.12], [.5, .5], [1.02, .84], [1.55, .46], [2.15, .62], [2.75, .3]]; g.save(); g.translate(x, y); g.rotate(t); g.scale(s * (.86 + r() * .28), s);
  const pts = [...lobes.map(([a, d]) => at(a, d)), ...lobes.slice(1).reverse().map(([a, d]) => at(-a, d))], leaf_ = new Path2D(), n = pts.length, half = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; leaf_.moveTo(...half(pts[n - 1], pts[0])); for (let i = 0; i < n; i++) leaf_.quadraticCurveTo(...(i % 2 ? pts[i].map(v => v * .86) : pts[i].map(v => v * 1.18)), ...half(pts[i], pts[(i + 1) % n])); leaf_.closePath();
  g.save(); g.shadowColor = 'rgba(0,4,0,.7)'; g.shadowBlur = 5; g.shadowOffsetX = 2; g.shadowOffsetY = 5; g.fillStyle = rgb(hue, .5); g.fill(leaf_); g.restore(); const v = .78 + r() * .5, q = g.createLinearGradient(-.7, .5, .7, -.8); q.addColorStop(0, rgb(hue, 1.28 * v)); q.addColorStop(.5, rgb(hue, .92 * v)); q.addColorStop(1, rgb(hue, .5 * v)); g.fillStyle = q; g.fill(leaf_); g.clip(leaf_);
  for (let i = 0; i < 9; i++) { g.fillStyle = rgb(hue, r() < .5 ? .5 : 1.5, .16); g.beginPath(); g.ellipse((r() - .5) * 1.5, (r() - .6) * 1.7, .1 + r() * .24, .07 + r() * .15, r() * 3, 0, 7); g.fill(); }
  g.lineCap = 'round'; for (const [a, d] of [[0, 1], [1.02, .74], [-1.02, .74], [2.15, .5], [-2.15, .5]]) { g.strokeStyle = rgb([188, 196, 142], v, .62); g.lineWidth = a ? .042 : .058; g.beginPath(); g.moveTo(0, .22); g.quadraticCurveTo(...at(a * .6, d * .4), ...at(a, d)); g.stroke(); }
  const shine = g.createRadialGradient(-.3, .02, 0, -.3, .02, .55); shine.addColorStop(0, 'rgba(226,240,206,.34)'); shine.addColorStop(1, 'rgba(226,240,206,0)'); g.fillStyle = shine; g.fillRect(-1.3, -1.4, 2.6, 2.6); g.restore();
}
function ivyPlant(seed, k) {
  const r = dice(seed), [W, H] = IVY, stems = [], leaves = []; const grow = (x, y, t, l, w, deep, lean = t) => { const line = [[x, y, w]]; for (let d = 0; d < l; d += 1.3) { t += (r() - .5) * .34 + (lean - t) * .07; if (x < 11) t -= .12; if (x > W - 11) t += .12; x += Math.cos(t) * 1.3; y += Math.sin(t) * 1.3; if (y > H - 9 || x < 7 || x > W - 7 || y < -1) break; const q = w * (1 - d / l * .75); line.push([x, y, q]); if (d > 2 && r() < (deep ? .66 : .5)) { const s = (2.3 + r() * 2.5) * (1 - .42 * d / l * (deep > 1 ? 1 : .6)); leaves.push([x + (r() - .5) * 7, y + (r() - .5) * 5, Math.PI + (r() - .5) * 1.5 + Math.cos(t) * .5, s]); } if (deep < 3 && d > 5 && r() < [.085, .06, .03][deep]) grow(x, y, t + (r() < .5 ? -1 : 1) * (.4 + r() * .6), (l - d) * (.3 + r() * .45), q * .72, deep + 1, mix(lean, 1.57, .45)); } stems.push(line); };
  for (const [x, t, l] of [[46, 1.85, 120], [58, 1.62, 165], [66, 1.5, 172], [76, 1.3, 135], [52, 2.25, 84], [84, .85, 80]]) grow(x + (r() - .5) * 6, 0, t, l * (.86 + r() * .2), 1.25, 0);
  const layers = [0, 1].map(() => { const c = canvas(W * k, H * k); return [c, inches(c, k, H)]; }), [back, front] = layers.map(q => q[1]); for (const line of stems) for (const [wide, hue] of [[1.5, '#120c07'], [1, '#4a3826'], [.35, '#7c6446']]) { back.lineCap = 'round'; back.strokeStyle = hue; for (let i = 1; i < line.length; i++) { back.lineWidth = line[i][2] * wide; back.beginPath(); back.moveTo(line[i - 1][0], line[i - 1][1]); back.lineTo(line[i][0], line[i][1]); back.stroke(); } }
  const hue = () => { const q = r(); return q < .06 ? [116, 54, 30] : q < .13 ? [124, 112, 44] : q < .5 ? [50, 78, 34] : q < .8 ? [38, 64, 32] : [66, 92, 42]; }; leaves.sort((a, b) => a[1] - b[1]); const top = []; for (const q of leaves) r() < .3 ? top.push(q) : ivyLeaf(back, ...q, hue().map(v => v * .82), r);
  back.save(); back.globalCompositeOperation = 'source-atop'; for (const [x, y, , s] of top) { const q = back.createRadialGradient(x + .6, y - 1.6, 0, x + .6, y - 1.6, s * 1.35); q.addColorStop(0, 'rgba(2,8,2,.3)'); q.addColorStop(1, 'rgba(2,8,2,0)'); back.fillStyle = q; back.fillRect(x - 9, y - 9, 18, 18); } back.restore(); for (const q of top) ivyLeaf(front, ...q, hue(), r);
  return layers.map(q => q[0]);
}
async function ivy(say) {
  const col = canvas(2048, 2048), see = canvas(2048, 2048), g = col.getContext('2d'), q = see.getContext('2d'); g.fillStyle = '#1d2a14'; g.fillRect(0, 0, 2048, 2048); q.fillStyle = '#000'; q.fillRect(0, 0, 2048, 2048); g.imageSmoothingQuality = q.imageSmoothingQuality = 'high';
  for (const n of [0, 1]) { say(`Ivy ${n + 1}...`); const two = ivyPlant(500 + n * 31, 9); for (const [j, c] of two.entries()) { g.drawImage(c, n * 1024, j * 1024, 1024, 1024); const m = canvas(c.width, c.height), x = m.getContext('2d'); x.drawImage(c, 0, 0); x.globalCompositeOperation = 'source-in'; x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); q.drawImage(m, n * 1024, j * 1024, 1024, 1024); } await rest(); }
  return { col, see };
}
// --- Clothes for the washing lines: eight of them, each in a box 45 wide and 90 high, hanging from the top ------------------------
const WASH = [45, 90];
const CLOTHES = `#version 300 es
precision highp float; in vec2 vAt; out vec4 o; uniform sampler2D uOld, uNew; uniform vec2 uSpan; uniform float uSeed, uSee; ${NOISE}
float cut(vec2 p) { vec2 uv = p / uSpan; if (uv.x < 0. || uv.x > 1. || uv.y < 0. || uv.y > 1.) return 0.; return texture(uNew, vec2(uv.x, 1. - uv.y)).r; }
float fold(vec2 p) { float fan = (p.x - 22.5) / (1. + .34 * (88. - p.y) / 88.), drop = (88. - p.y) / 88.; float slow = fb(vec3(fan * .17 + 1.3 * ns(vec3(p.y * .03, 2., uSeed)), p.y * .022, uSeed)), quick = ns(vec3(fan * .55 + .8 * ns(vec3(p.y * .05, 7., uSeed)), p.y * .03, uSeed + 4.)); return (1.9 * slow + .62 * quick * (.4 + drop)) * 3.1 + .35 * fb(vec3(p * .3, uSeed + 9.)); }
void main() { vec2 uv = vec2(vAt.x, 1. - vAt.y), p = vAt * uSpan; vec3 c = texture(uOld, uv).rgb, m = texture(uNew, uv).rgb;
  float fine = fb(vec3(p * .55, uSeed)), hair = ns(vec3(p.x * 8., p.y * 1.2, uSeed)), warp = ns(vec3(floor(p.x * 3.4), 3., uSeed)), hem = smoothstep(.0, .42, m.g);
  float edge = cut(p), ragged = edge - .5 + (.55 * (fine - .5) + .22 * (hair - .5)) * (.22 + 1.5 * hem), hole = m.b + .5 * (fine - .5) + .16 * (hair - .5);
  float in_ = step(0., ragged) * step(hole, .62), lace = step(.58, hole) * step(hole, .80) * step(.62, fract(p.x * 2.6 + .4 * hair)) * step(0., ragged), hang = step(.5, warp) * step(.5, cut(p + vec2(0., .6 + 4.2 * warp * hem))) * hem * step(.5, fract(p.x * 3.4)) * step(hole, .6);
  float see = max(max(in_, lace), hang); if (uSee > .5) { o = vec4(vec3(see), 1.); return; }
  float h = fold(p), dx = fold(p + vec2(.3, 0.)) - h, dy = fold(p + vec2(0., .3)) - h; vec3 n = normalize(vec3(-dx * 3.2, -dy * 2.2, 1.)); float lit = .30 + .86 * max(0., dot(n, normalize(vec3(-.55, .5, .72)))); lit *= .7 + .42 * smoothstep(1.6, 4.8, h);
  vec2 w = fract(p * vec2(5.5, 5.5)); float weave = .9 + .13 * (step(.5, w.x) == step(.5, w.y) ? 1. : 0.) + .1 * (hair - .5); c *= weave * (.86 + .3 * ns(vec3(p.x * .6, p.y * 2.2, uSeed + 2.)));
  float fade = fb(vec3(p * .06, uSeed + 5.)); c = mix(c, vec3(dot(c, vec3(.34, .5, .16))) * vec3(1.06, 1., .9), .18 + .42 * smoothstep(.45, .75, fade)); c *= .86 + .34 * fade;
  float worn = smoothstep(.34, .0, abs(edge - .5) - .18 * fine); c = mix(c, c * 1.3 + .035, worn * .5); c = mix(c, vec3(.42, .36, .27) * (.7 + .5 * hair), max(hang, max(lace, smoothstep(.34, .6, hole) * .75)));
  float dirt = smoothstep(.34, .8, m.g * .9 + .5 * (fb(vec3(p * .16, uSeed + 7.)) - .5) + .2 * (fine - .5)); c = mix(c, vec3(.16, .115, .07) * (.6 + .8 * fine), dirt * .66); float tide = smoothstep(.06, .0, abs(fb(vec3(p * .07, uSeed + 11.)) - .56)); c *= 1. - .22 * tide;
  o = vec4(clamp(c * lit * 1.22, 0., 1.), 1.); }`;
const mirror = pts => [...pts, ...[...pts].reverse().map(([x, y]) => [45 - x, y])];
const GARMENTS = [  // [name, how ragged its hem is, its colour, outline, what's sewn, stained, or torn on it: (ink, tears)]
  ['gown', [102, 24, 24], () => [mirror([[17.5, 86], [14.5, 87], [12.2, 84.5], [6.2, 64], [2.6, 46], [7.6, 44], [10, 50], [14.2, 66.5], [14.6, 60], [13.4, 48], [9.5, 27], [5.4, 7], [14, 5], [22.5, 6.2]])], (g, t) => { for (const [x, d] of [[3.6, .9], [41.4, -.9]]) { g.strokeStyle = '#b08a48'; g.lineWidth = 1.2; line(g, [[x - 1.6, 46.4 + d * .6], [x + 3.4 * Math.sign(d) * 1, 45.3]]); } g.fillStyle = '#c9bda0'; path(g, [[18.6, 87], [26.4, 87], [24.4, 69], [20.6, 69]]); g.fill(); g.strokeStyle = '#3a1410'; g.lineWidth = .5; for (let i = 0; i < 6; i++) { line(g, [[20.2 - i * .02, 83 - i * 2.4], [24.9, 81.2 - i * 2.4]]); line(g, [[24.9, 83 - i * 2.4], [20.2, 81.2 - i * 2.4]]); } g.strokeStyle = '#b08a48'; g.lineWidth = 1; line(g, [[13.8, 59], [22.5, 57], [31.2, 59]]); patch(g, 26, 26, 8, 9, .2, '#4b5a34'); blobs(t, [[13, 15, 3.4, 6], [33, 33, 2.2, 2.8], [5, 52, 1.6, 2.4]]); }],
  ['habit', [72, 50, 31], () => [mirror([[18.6, 88], [17, 82], [12.6, 80], [5.4, 66], [1.6, 50], [8.8, 46.4], [13.2, 60], [13, 50], [10.4, 28], [8.2, 5], [16, 3.4], [22.5, 4.8]])], (g, t) => { g.fillStyle = '#21140b'; g.beginPath(); g.ellipse(22.5, 82.6, 3.3, 4.6, 0, 0, 7); g.fill(); g.strokeStyle = '#39240f'; g.lineWidth = 1.1; g.beginPath(); g.ellipse(22.5, 82.4, 4.2, 5.8, 0, 0, 7); g.stroke(); rope(g, [[13, 51], [22.5, 48.6], [32, 51]]); rope(g, [[20.4, 49], [19.4, 40], [20.2, 28]]); rope(g, [[21.4, 49], [22.6, 38], [21.8, 31]]); patch(g, 29, 20, 7, 8, -.15, '#5d4a35'); patch(g, 15.5, 33, 5, 6, .3, '#3a2a1c'); blobs(t, [[25, 12, 2.8, 5.4], [11, 24, 1.8, 2.6]]); }],
  ['shirt', [150, 138, 108], () => [mirror([[18.4, 86], [13.8, 87.4], [9.6, 82], [5.2, 66], [1.9, 51.5], [7.9, 49.4], [11.2, 59], [13.4, 65], [13.2, 52], [11.8, 38], [17, 36.2], [22.5, 37.4]])], (g, t) => { g.fillStyle = '#4a4232'; path(g, [[18.9, 87.5], [26.1, 87.5], [24, 80], [22.5, 73], [21, 80]]); g.fill(); g.strokeStyle = '#8d8064'; g.lineWidth = .7; line(g, [[18.6, 86.6], [21, 79.6], [22.5, 72.4], [24, 79.6], [26.4, 86.6]]); for (const y of [76, 79, 82]) { g.strokeStyle = '#6d5f45'; g.lineWidth = .4; line(g, [[20.4, y + 1], [24.4, y]]); } for (const x of [1, -1]) { g.strokeStyle = '#8d8064'; g.lineWidth = .7; line(g, [[22.5 - x * 20, 53], [22.5 - x * 14.9, 51.2]]); } stain(g, 27, 57, 6, 8, '84,20,12'); stain(g, 25, 46, 3, 6, '84,20,12'); blobs(t, [[27.4, 58, 1.3, 3.2], [16, 43, 2.6, 2.2], [37, 62, 1.5, 2]]); }],
  ['hose', [84, 74, 54], () => [[[14.4, 87], [30.6, 87], [31.4, 76], [31.2, 58], [30.2, 40], [29.6, 23], [30.4, 17], [36.6, 13.4], [36.2, 10.4], [25.2, 10.8], [24.8, 24], [24.4, 42], [23, 65], [22, 65], [20.4, 42], [20, 25], [20.4, 9.2], [9, 8.6], [8.4, 11.8], [14.8, 15.8], [15.4, 23], [14.6, 42], [13.6, 60], [13.8, 76]]], (g, t) => { g.fillStyle = '#6a2018'; path(g, [[12, 90], [22.5, 90], [22.5, 66], [20.4, 42], [20, 25], [20, 4], [4, 4], [4, 24], [12, 26]]); g.fill(); g.strokeStyle = '#2b2317'; g.lineWidth = .5; line(g, [[22.5, 86], [22.5, 66]]); g.strokeStyle = '#b3a684'; g.lineWidth = .8; line(g, [[13.6, 84.6], [31.2, 84.6]]); for (let x = 15; x < 31; x += 3) { g.fillStyle = '#1e150d'; g.beginPath(); g.arc(x, 82.8, .42, 0, 7); g.fill(); } patch(g, 28, 46, 5, 6.5, .1, '#4b5a34'); patch(g, 17.4, 44, 4.6, 5.6, -.2, '#8c7a56'); blobs(t, [[17, 30, 1.5, 3], [27.5, 30, 1.2, 2.2], [11, 10.6, 1.4, 1.2]]); }],
  ['bed sheet', [136, 124, 98], () => [[[2, 87.4], [43, 87.4], [43.2, 60], [42.6, 34], [43.4, 16], [33, 14.4], [22, 17.5], [12, 15], [2.2, 17], [2.8, 44]]], (g, t) => { for (const x of [5, 40]) { g.strokeStyle = '#6d5836'; g.lineWidth = .9; line(g, [[x, 87], [x + .6, 52], [x - .3, 16]]); } patch(g, 31, 62, 10, 9, .12, '#7b6a4c'); patch(g, 13, 38, 7, 8, -.1, '#6a2018'); stain(g, 20, 52, 9, 12, '96,70,30'); stain(g, 33, 30, 7, 7, '96,70,30'); blobs(t, [[24, 30, 3.2, 6], [36, 44, 2, 2.8], [8, 24, 2.4, 3.6], [15, 70, 1.5, 1.6], [34, 19, 3, 4]]); }],
  ['tunic', [44, 62, 34], () => [mirror([[17.6, 86], [14, 87.2], [10.6, 83.5], [6.4, 70], [4, 60], [10.6, 57.6], [13.6, 67], [13.6, 56], [11.6, 42], [9, 29], [16, 27.4], [22.5, 28.8]])], (g, t) => { g.strokeStyle = '#a5823f'; g.lineWidth = 1.7; line(g, [[9.4, 31.4], [22.5, 30.9], [35.6, 31.4]]); for (const s of [1, -1]) line(g, [[22.5 - s * 18, 61.8], [22.5 - s * 12, 59.4]]); line(g, [[17.8, 86.4], [20.4, 82.8], [22.5, 81.8], [24.6, 82.8], [27.2, 86.4]]); g.fillStyle = '#16200f'; path(g, [[18.6, 88], [26.4, 88], [24, 83.6], [22.5, 82.8], [21, 83.6]]); g.fill(); g.strokeStyle = '#2e1b0e'; g.lineWidth = 2; line(g, [[13.4, 56.4], [22.5, 55], [31.6, 56.4]]); g.fillStyle = '#a5823f'; g.fillRect(21, 53.6, 3.2, 3.2); patch(g, 16.6, 40, 5.4, 6, .2, '#5b4a2e'); stain(g, 29, 68, 5, 6, '70,16,10'); blobs(t, [[30, 68.5, .9, 2.4], [28, 36, 2, 3.2]]); }],
  ['cloak', [36, 30, 42], () => [[[17, 87.6], [28, 87.6], [31.5, 80], [35, 62], [38.6, 40], [42.6, 12], [33, 8.4], [22, 11], [12, 7.6], [2.4, 11], [6.4, 40], [10, 62], [13.5, 80]]], (g, t) => { g.strokeStyle = '#6d5836'; g.lineWidth = 1.3; line(g, [[4, 13.6], [12, 10.4], [22, 13.6], [33, 11.2], [41, 14.4]]); g.fillStyle = '#4a1712'; path(g, [[16, 89], [29, 89], [31.6, 80], [26, 77], [19, 77], [13.4, 80]]); g.fill(); g.fillStyle = '#b39250'; for (const x of [20.4, 24.6]) { g.beginPath(); g.arc(x, 79, 1.1, 0, 7); g.fill(); } g.strokeStyle = '#b39250'; g.lineWidth = .45; line(g, [[20.4, 79], [22.5, 77.8], [24.6, 79]]); patch(g, 28, 34, 8, 9, -.2, '#3f4a30'); blobs(t, [[15, 24, 3.6, 7], [33, 22, 2, 3.4], [24, 52, 1.3, 2]]); }],
  ['apron and child\'s frock', [118, 92, 44], () => [[[5.6, 86.6], [18.6, 86.6], [19.6, 70], [21.6, 52], [13, 49.6], [3.4, 51.4], [4.6, 70]], [[29, 86], [26.8, 87], [24.6, 79], [22.8, 71], [26.6, 69.4], [28.6, 74], [28.4, 66], [24.6, 47], [33.6, 45.4], [43, 47.4], [39.6, 66], [39.6, 74], [41.6, 69.8], [44.4, 71.4], [42.8, 79], [41, 87], [38.8, 86]]], (g, t) => { g.fillStyle = '#39485e'; g.fillRect(22.3, 40, 23, 50); g.strokeStyle = '#a39470'; g.lineWidth = .9; line(g, [[25.4, 49.6], [33.8, 48], [42.4, 50]]); line(g, [[28.2, 66], [34, 65], [39.8, 66]]); g.fillStyle = '#1a222f'; path(g, [[30, 88], [37.8, 88], [34, 82.4]]); g.fill(); g.strokeStyle = '#d0bd8c'; g.lineWidth = .8; line(g, [[5.4, 84.6], [18.8, 84.6]]); patch(g, 12.4, 64, 8, 7, 0, '#8d6c34'); patch(g, 36.4, 56, 4.4, 5, .3, '#6a2018'); stain(g, 10, 74, 4, 5, '60,34,12'); blobs(t, [[8, 55, 1.8, 3], [31, 52, 1.6, 2.6]]); }],
];
const line = (g, pts) => { g.lineCap = g.lineJoin = 'round'; g.beginPath(); pts.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.stroke(); };
const rope = (g, pts) => { for (const [w, hue] of [[1.5, '#4f3d22'], [.9, '#a58d5c']]) { g.strokeStyle = hue; g.lineWidth = w; line(g, pts); } };
const patch = (g, x, y, w, h, t, hue) => { g.save(); g.translate(x, y); g.rotate(t); g.fillStyle = 'rgba(0,0,0,.35)'; g.fillRect(-w / 2 + .3, -h / 2 - .5, w, h); g.fillStyle = hue; g.fillRect(-w / 2, -h / 2, w, h); g.strokeStyle = '#d3c49a'; g.lineWidth = .24; for (let i = 0; i < 44; i++) { const q = i / 44 * 2 * (w + h); const [a, b, nx, ny] = q < w ? [q - w / 2, -h / 2, 0, 1] : q < w + h ? [w / 2, q - w - h / 2, 1, 0] : q < 2 * w + h ? [w / 2 - (q - w - h), h / 2, 0, 1] : [-w / 2, h / 2 - (q - 2 * w - h), 1, 0]; line(g, [[a - nx * .5, b - ny * .5], [a + nx * .5, b + ny * .55]]); } g.restore(); };
const stain = (g, x, y, a, b, hue) => { g.save(); g.translate(x, y); g.scale(a, b); const s = g.createRadialGradient(0, 0, 0, 0, 0, 1); s.addColorStop(0, `rgba(${hue},.75)`); s.addColorStop(.7, `rgba(${hue},.5)`); s.addColorStop(1, `rgba(${hue},0)`); g.fillStyle = s; g.fillRect(-1, -1, 2, 2); g.restore(); };
const blobs = (t, list) => { for (const [x, y, a, b] of list) { t.save(); t.translate(x, y); t.scale(a * 1.7, b * 1.7); const s = t.createRadialGradient(0, 0, 0, 0, 0, 1); s.addColorStop(0, 'rgba(0,0,255,1)'); s.addColorStop(.5, 'rgba(0,0,255,.62)'); s.addColorStop(1, 'rgba(0,0,255,0)'); t.fillStyle = s; t.fillRect(-1, -1, 2, 2); t.restore(); } };
async function washing(say) {
  const col = canvas(2048, 2048), see = canvas(2048, 2048), [W, H] = WASH, k = 1024 / H; const [x3, gl] = screen(512, 1024), p = program2(gl, QUAD, CLOTHES), u = a => gl.getUniformLocation(p, a); gl.useProgram(p); square(gl, p); gl.viewport(0, 0, 512, 1024); gl.uniform1i(u('uOld'), 0); gl.uniform1i(u('uNew'), 1); gl.uniform2f(u('uSpan'), W, H);
  for (const [n, [name, hue, outline, ink]] of GARMENTS.entries()) {
    say(name + '...'); const shapes = outline(), ragged = canvas(512, 1024), flat = canvas(512, 1024), t = inches(ragged, k, H), g = inches(flat, k, H); g.fillStyle = `rgb(${hue})`; g.fillRect(0, 0, W, H); t.fillStyle = '#000'; t.fillRect(0, 0, W, H); t.globalCompositeOperation = 'lighter'; t.filter = 'blur(5px)'; t.fillStyle = '#f00'; for (const s of shapes) { path(t, s); t.fill(); } t.filter = 'none';
    for (const s of shapes) { const low = Math.min(...s.map(q => q[1])), a = Math.min(...s.map(q => q[0])) - 1, b = Math.max(...s.map(q => q[0])) + 1, d = t.createLinearGradient(0, low, 0, low + 17); d.addColorStop(0, 'rgb(0,230,0)'); d.addColorStop(1, '#000'); t.fillStyle = d; t.fillRect(a, 0, b - a, low + 17); } ink(g, t); put(gl, 0, flat); put(gl, 1, ragged); gl.uniform1f(u('uSeed'), n * 13.7 + 3);
    const X = n % 4 * 512, Y = (n >> 2) * 1024; for (const [to, v] of [[col, 0], [see, 1]]) { gl.uniform1f(u('uSee'), v); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.finish(); to.getContext('2d').drawImage(x3, X, Y); }
    for (const c of [col, see]) { const q = c.getContext('2d'); q.save(); q.translate(X, Y + 1024); q.scale(k, -k); for (const s of shapes) { const top = Math.max(...s.map(v => v[1])), xs = s.filter(v => v[1] > top - 2).map(v => v[0]), a = Math.min(...xs) + 1, b = Math.max(...xs) - 1; for (const x of b - a > 14 ? [a, (a + b) / 2, b] : [a, b]) { q.fillStyle = c === see ? '#fff' : '#6d5433'; q.fillRect(x - .55, top - 3.2, 1.1, 5); if (c === col) { q.fillStyle = '#33240f'; q.fillRect(x - .1, top - 3.2, .22, 3.4); q.fillStyle = '#93744a'; q.fillRect(x - .55, top - 3.2, .22, 5); } } } q.restore(); } await rest();
  }
  gl.getExtension('WEBGL_lose_context')?.loseContext(); return { col, see };
}

// --- All of it, into tools/pictures ------------------------------------------------------------------------------------------
async function makePaintings(say, only = null) {
  const t = performance.now(), todo = { 'altar-painting': async () => ({ col: (await altarPainting(say, 20)).out }), 'altar-cloth': async () => ({ col: (await altarCloth(say, 14)).out }), 'hall-rug': () => rug(say), 'gallery-rugs': () => galleryRugs(say), stains: () => stains(say), ivy: () => ivy(say), washing: () => washing(say) }, done = [];
  for (const [name, make] of Object.entries(todo)) {
    if (only && !only.includes(name)) continue; const { col, see } = await make(), small = canvas(col.width / 2, col.height / 2), g = small.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(see ? both({ col, see }, null) : col, 0, 0, small.width, small.height);
    await Promise.all([post(name + '.png', col.toDataURL('image/png')), see ? post(name + '-see.png', see.toDataURL('image/png')) : 0, see ? post(name + '-small.webp', small.toDataURL('image/webp', .84)) : post(name + '-small.jpg', small.toDataURL('image/jpeg', .88))]); done.push(name); await rest();
  }
  return `${done.join(', ')}: ${Math.round(performance.now() - t)} ms`;
}
const both = ({ col, see }, hue = '#8a857a') => { const c = canvas(col.width, col.height), g = c.getContext('2d'), m = canvas(col.width, col.height), x = m.getContext('2d', { willReadFrequently: true }); x.drawImage(col, 0, 0); const a = x.getImageData(0, 0, c.width, c.height), q = see.getContext('2d').getImageData(0, 0, c.width, c.height).data; for (let i = 3; i < a.data.length; i += 4) a.data[i] = q[i - 3]; x.putImageData(a, 0, 0); if (hue) { g.fillStyle = hue; g.fillRect(0, 0, c.width, c.height); } g.drawImage(m, 0, 0); return c; };
Object.assign(window, { altarPainting, altarCloth, rug, galleryRugs, stains, ivy, washing, both, makePaintings });
})();
