/* Zonorah · portada: mapa mundial 3D de puntos (WebGL propio). La cámara recorre capítulos con el scroll. */
(() => {
'use strict';
const CFG = window.ZCFG || {t: {}, lima: [-77.04, -12.05]}, W = (typeof WORLD !== 'undefined') ? WORLD : null;
const $ = s => document.querySelector(s), cv = $('#gl'), stage = $('#stage'), story = $('#story');
if (!W || !cv) return;
const q = new URLSearchParams(location.search), STILL = q.has('still');
const RM = matchMedia('(prefers-reduced-motion: reduce)').matches || STILL;
const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, lerp = (a, b, k) => a + (b - a) * k;
const ss = (a, b, v) => { const k = clamp((v - a) / (b - a)); return k * k * (3 - 2 * k); };
const bump = (p, a, b, c, d) => ss(a, b, p) * (1 - ss(c, d, p));
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
const fmt = n => n.toLocaleString(CFG.lang === 'en' ? 'en-US' : 'de-DE');
const PHONE = matchMedia('(max-width: 820px)').matches;

// ---- datos → plano curvo (la tierra se aleja un poco, como un planeta)
const A1 = 1.340264, A2 = -0.081106, A3 = 0.000893, A4 = 0.003796, S3 = Math.sqrt(3);
function eq(lon, lat) { const l = lon * Math.PI / 180, f = lat * Math.PI / 180, th = Math.asin(S3 / 2 * Math.sin(f)), t2 = th * th, t6 = t2 * t2 * t2;
  return [2 * S3 * l * Math.cos(th) / (3 * (9 * A4 * t6 * t2 + 7 * A3 * t6 + 3 * A2 * t2 + A1)), th * (A1 + A2 * t2 + t6 * (A3 + A4 * t2))]; }
const WX = eq(180, 0)[0], S = 1.2 / WX, CURV = .07, ZC = -(eq(0, 84)[1] + eq(0, -58)[1]) / 2 * S;
function plane(lon, lat) { const g = eq(lon, lat), x = g[0] * S, z = -g[1] * S; return [x, -(x * x + (z - ZC) * (z - ZC)) * CURV, z]; }
const C = W.countries;
const land = new Float32Array(W.land.length * 4);
W.land.forEach((p, i) => { const g = plane(p[0], p[1]); land.set([g[0], g[1], g[2], p[2]], i * 4); });
const pts = W.pts.slice().sort((a, b) => a[0] - b[0]);
const st = new Float32Array(pts.length * 4), range = [[0, 0], [0, 0], [0, 0]];
pts.forEach((p, i) => { const g = plane(p[1], p[2]); st.set([g[0], g[1], g[2], p[3]], i * 4); });
for (let k = 0, i = 0; k < 3; k++) { const n = pts.filter(p => p[0] === k).length; range[k] = [i, n]; i += n; }
const tot = {r: 0, t: 0, s: 0}; C.forEach(c => { tot.r += c.r; tot.t += c.t; tot.s += c.s; });
// flujos ilustrativos: de emisoras de todo el mundo hacia un punto de escucha (Lima)
const HUB = plane(CFG.lima[0], CFG.lima[1]), NF = 1700, flow = new Float32Array(NF * 8);
{ let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < NF; i++) { const k = Math.floor(rnd() * st.length / 4) * 4; flow.set([st[k], st[k + 1], st[k + 2], HUB[0], HUB[1], HUB[2], rnd(), .035 + rnd() * .05], i * 8); } }

// ---- matrices
const mul = (a, b) => { const o = new Float32Array(16); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { let s = 0; for (let k = 0; k < 4; k++) s += a[k * 4 + j] * b[i * 4 + k]; o[i * 4 + j] = s; } return o; };
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const norm = a => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
function viewProj(eye, tgt, fov, asp) {
  const z = norm(sub(eye, tgt)), up = Math.abs(z[1]) > .985 ? [0, 0, -1] : [0, 1, 0], x = norm(cross(up, z)), y = cross(z, x);
  const V = [x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -dot(x, eye), -dot(y, eye), -dot(z, eye), 1];
  const t = 1 / Math.tan(fov * Math.PI / 360), n = .01, f = 20, r = 1 / (n - f);
  const P = [t / asp, 0, 0, 0, 0, t, 0, 0, 0, 0, (n + f) * r, -1, 0, 0, 2 * n * f * r, 0];
  return mul(P, V);
}
// ---- trayectoria de cámara: vistas clave entre las que se desliza con curvas suaves
const at = (lon, lat, dx, h, dz) => { const T = plane(lon, lat); return {t: [T[0], 0, T[2]], e: [T[0] + dx, T[1] + h, T[2] + dz]}; };
const NARROW = () => innerWidth / innerHeight < .9;
const KEYS = [
  [0.00, {t: [0, 0, ZC + .02], e: [0, 2.45, ZC + 1.1]}, 34],
  [0.13, at(18, 22, -.42, .95, .95), 38],
  [0.31, at(92, 28, -.5, .7, .72), 42],
  [0.49, at(-92, 38, -.45, .62, .66), 40],
  [0.67, at(-62, -14, -.42, .58, .64), 40],
  [0.84, at(-76.5, -10, -.05, .2, .3), 36],
  [1.00, {t: [0, 0, ZC], e: [0, 2.7, ZC + .0001]}, 32]
];
const cr = (a, b, c, d, t) => { const t2 = t * t, t3 = t2 * t; return .5 * (2 * b + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t2 + (-a + 3 * b - 3 * c + d) * t3); };
function camAt(p) {
  let i = 0; while (i < KEYS.length - 2 && p > KEYS[i + 1][0]) i++;
  const a = KEYS[Math.max(0, i - 1)], b = KEYS[i], c = KEYS[i + 1], d = KEYS[Math.min(KEYS.length - 1, i + 2)];
  let t = clamp((p - b[0]) / (c[0] - b[0])); t = t * t * (3 - 2 * t);
  const v = k => [0, 1, 2].map(j => cr(a[1][k][j], b[1][k][j], c[1][k][j], d[1][k][j], t));
  return {e: v('e'), t: v('t'), fov: lerp(b[2], c[2], t)};
}

// ---- WebGL
const gl = cv.getContext('webgl', {antialias: false, alpha: false});
if (!gl) return;
const VS = `precision highp float; attribute vec4 a; uniform mat4 u_M; uniform float u_size,u_dpr,u_t,u_hot,u_mode,u_col,u_zc,u_vh;
varying float v_h; varying float v_tw;
void main(){ vec3 p=a.xyz; float hs=fract(sin(dot(a.xy+a.zz,vec2(12.9898,78.233)))*43758.5453);
 p=mix(p,vec3((hs-.5)*.03,(fract(hs*7.)-.5)*.02,u_zc+(fract(hs*13.)-.5)*.03),u_col);
 vec4 c=u_M*vec4(p,1.); gl_Position=c; float h=abs(a.w-u_hot)<.5?1.:0.; v_h=h; v_tw=u_mode>.5?.72+.28*sin(u_t*1.5+hs*40.):1.;
 float sz=u_size*pow(2.7/max(c.w,.06),.62); gl_PointSize=clamp(sz*(1.+h*.45),1.,24.)*u_dpr;}`;
const FS = `precision mediump float; uniform vec3 f_col; uniform float f_mode,f_a; varying float v_h; varying float v_tw;
void main(){ float d=length(gl_PointCoord-.5)*2.; if(d>1.)discard; float soft=smoothstep(1.,.3,d);
 if(f_mode>.5) gl_FragColor=vec4(mix(f_col,vec3(1.),v_h*.4),soft*v_tw*.92*f_a);
 else gl_FragColor=vec4(mix(vec3(.38,.50,.34),vec3(.62,.91,.44),v_h),soft*(.34+v_h*.5)*f_a);}`;
const VF = `precision highp float; attribute vec3 s; attribute vec3 e; attribute vec2 f; uniform mat4 u_M; uniform float u_t,u_lag,u_dpr; varying float v_a;
void main(){ float t=fract(u_t*f.y+f.x-u_lag); vec3 p=mix(s,e,t); p.y+=sin(3.14159*t)*(.05+length(e-s)*.2);
 vec4 c=u_M*vec4(p,1.); gl_Position=c; v_a=sin(3.14159*t); gl_PointSize=clamp(3.4*pow(2.7/max(c.w,.06),.55)*(1.-u_lag*14.),1.,10.)*u_dpr;}`;
const FF = `precision mediump float; uniform float f_a; varying float v_a; void main(){ float d=length(gl_PointCoord-.5)*2.; if(d>1.)discard;
 gl_FragColor=vec4(.8,1.,.7,smoothstep(1.,.2,d)*v_a*f_a);}`;
const mk = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw gl.getShaderInfoLog(o); return o; };
const prog = (v, f) => { const p = gl.createProgram(); gl.attachShader(p, mk(gl.VERTEX_SHADER, v)); gl.attachShader(p, mk(gl.FRAGMENT_SHADER, f)); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw gl.getProgramInfoLog(p); return p; };
let P1, P2; try { P1 = prog(VS, FS); P2 = prog(VF, FF); } catch (err) { console.warn(err); return; }
const loc = (p, names) => { const o = {}; names.forEach(n => o[n] = gl.getUniformLocation(p, n)); return o; };
const U1 = loc(P1, ['u_M', 'u_size', 'u_dpr', 'u_t', 'u_hot', 'u_mode', 'u_col', 'u_zc', 'f_col', 'f_mode', 'f_a']);
const U2 = loc(P2, ['u_M', 'u_t', 'u_lag', 'u_dpr', 'f_a']);
const buf = d => { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, d, gl.STATIC_DRAW); return b; };
const bL = buf(land), bS = buf(st), bF = buf(flow);
gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.clearColor(.039, .071, .031, 1);
const KCOL = [[.62, .91, .44], [.37, .78, .90], [.95, .72, .29]], KCSS = ['#9FE870', '#5EC8E5', '#F3B84B'];

// ---- estado
let Wd = 1, Hd = 1, dpr = 1, p = STILL ? clamp(parseFloat(q.get('p')) || 0) : 0, pS = p, mx = 0, my = 0, mxS = 0, myS = 0, running = true, hot = -1, appear = RM ? 1 : 0, MV = new Float32Array(16), cam = camAt(0), tPrev = 0;
function resize() { dpr = Math.min(devicePixelRatio || 1, PHONE ? 1.6 : 2); Wd = innerWidth; Hd = innerHeight; cv.width = Math.round(Wd * dpr); cv.height = Math.round(Hd * dpr); gl.viewport(0, 0, cv.width, cv.height); }
addEventListener('resize', resize); resize();
const put = (el, k, v) => { const m = el._p || (el._p = {}); if (m[k] === v) return; m[k] = v; if (k.startsWith('--')) el.style.setProperty(k, v); else el.style[k] = v; };
const chs = [...document.querySelectorAll('.ch')].map(el => ({el, a: +el.dataset.a, b: +el.dataset.b}));
const panel = $('#panel'), wire = $('#wire'), fin = $('#final'), tip = $('#tip'), ring = $('#ring'), prog_ = [...document.querySelectorAll('#prog i')];
const CH = [0, .105, .275, .435, .595, .755, .93];
const wl = wire.querySelector('line'), wc = wire.querySelectorAll('circle');

function layers(p) {
  const base = lerp(lerp(.55, .2, ss(.04, .1, p)), .62, ss(.56, .62, p));
  const boost = [.8 * bump(p, .06, .12, .26, .3), .8 * bump(p, .26, .31, .42, .46), .8 * bump(p, .42, .47, .58, .62)];
  const out = 1 - ss(.975, 1, p);
  return {land: (1 - ss(.97, 1, p)) * appear, k: boost.map(b => clamp(base + b) * out * appear), flow: bump(p, .57, .64, .9, .93) * appear, col: ss(.9, .965, p)};
}
function frame(now) {
  const dt = Math.min(.05, (now - tPrev) / 1000 || .016); tPrev = now;
  if (appear < 1) appear = Math.min(1, appear + dt * .5);
  if (!STILL) { const r = story.getBoundingClientRect(); p = clamp(-r.top / Math.max(1, r.height - innerHeight)); }
  pS = (RM || STILL) ? p : pS + (p - pS) * (1 - Math.exp(-dt * 8)); mxS += (mx - mxS) * .06; myS += (my - myS) * .06;
  ui(pS);
  if (!running) return;
  cam = camAt(pS); let fov = cam.fov; const asp = Wd / Hd; if (asp < 1.7) fov *= Math.pow(1.7 / asp, .85); fov = Math.min(fov, 95);
  const e = [cam.e[0] + mxS * .03, cam.e[1] + myS * .012, cam.e[2]];
  MV = viewProj(e, cam.t, fov, asp);
  const L = layers(pS), t = now / 1000;
  gl.clear(gl.COLOR_BUFFER_BIT);
  gl.useProgram(P1); const a1 = gl.getAttribLocation(P1, 'a');
  gl.uniformMatrix4fv(U1.u_M, false, MV); gl.uniform1f(U1.u_dpr, dpr); gl.uniform1f(U1.u_t, t); gl.uniform1f(U1.u_hot, hot); gl.uniform1f(U1.u_col, L.col); gl.uniform1f(U1.u_zc, ZC);
  gl.enableVertexAttribArray(a1);
  gl.bindBuffer(gl.ARRAY_BUFFER, bL); gl.vertexAttribPointer(a1, 4, gl.FLOAT, false, 16, 0);
  gl.uniform1f(U1.u_mode, 0); gl.uniform1f(U1.f_mode, 0); gl.uniform1f(U1.u_size, 2.3); gl.uniform1f(U1.f_a, L.land); gl.drawArrays(gl.POINTS, 0, land.length / 4);
  gl.bindBuffer(gl.ARRAY_BUFFER, bS); gl.vertexAttribPointer(a1, 4, gl.FLOAT, false, 16, 0);
  gl.uniform1f(U1.u_mode, 1); gl.uniform1f(U1.f_mode, 1); gl.uniform1f(U1.u_size, 4.4);
  for (let k = 0; k < 3; k++) { if (L.k[k] < .02) continue; gl.uniform3fv(U1.f_col, KCOL[k]); gl.uniform1f(U1.f_a, L.k[k]); gl.drawArrays(gl.POINTS, range[k][0], range[k][1]); }
  if (L.flow > .02) {
    gl.useProgram(P2); const s = gl.getAttribLocation(P2, 's'), en = gl.getAttribLocation(P2, 'e'), f = gl.getAttribLocation(P2, 'f');
    gl.bindBuffer(gl.ARRAY_BUFFER, bF); gl.enableVertexAttribArray(s); gl.enableVertexAttribArray(en); gl.enableVertexAttribArray(f);
    gl.vertexAttribPointer(s, 3, gl.FLOAT, false, 32, 0); gl.vertexAttribPointer(en, 3, gl.FLOAT, false, 32, 12); gl.vertexAttribPointer(f, 2, gl.FLOAT, false, 32, 24);
    gl.uniformMatrix4fv(U2.u_M, false, MV); gl.uniform1f(U2.u_t, t); gl.uniform1f(U2.u_dpr, dpr);
    [0, .01, .02, .03].forEach((lag, i) => { gl.uniform1f(U2.u_lag, lag); gl.uniform1f(U2.f_a, L.flow * (1 - i * .24)); gl.drawArrays(gl.POINTS, 0, NF); });
  }
}
// ---- interfaz ligada al scroll
function proj3(v, M) { const c = [M[0] * v[0] + M[4] * v[1] + M[8] * v[2] + M[12], M[1] * v[0] + M[5] * v[1] + M[9] * v[2] + M[13], M[3] * v[0] + M[7] * v[1] + M[11] * v[2] + M[15]]; return c[2] <= 0 ? null : [(c[0] / c[2] * .5 + .5) * Wd, (1 - (c[1] / c[2] * .5 + .5)) * Hd]; }
function ui(p) {
  chs.forEach(c => { const hero = c.a < 0, o = hero ? 1 - ss(.025, .085, p) : ss(c.a - .02, c.a + .02, p) * (1 - ss(c.b - .02, c.b + .02, p));
    put(c.el, '--o', o.toFixed(3)); put(c.el, 'visibility', o > .01 ? 'visible' : 'hidden'); put(c.el, '--sg', p < (c.a + c.b) / 2 ? '1' : '-1'); });
  const po = bump(p, .745, .79, .9, .935); put(panel, '--o', po.toFixed(3)); put(panel, 'visibility', po > .01 ? 'visible' : 'hidden'); put(panel, '--g', ss(.77, .85, p).toFixed(3));
  put(panel, '--tx', mxS.toFixed(3)); put(panel, '--ty', myS.toFixed(3));
  put(wire, '--o', (po * .9).toFixed(3));
  if (po > .02) { const sp = proj3(HUB, MV), r = panel.getBoundingClientRect(); if (sp) { const ex = r.left + 6, ey = r.top + r.height * .32; wl.setAttribute('x1', sp[0]); wl.setAttribute('y1', sp[1]); wl.setAttribute('x2', ex); wl.setAttribute('y2', ey); wc[0].setAttribute('cx', sp[0]); wc[0].setAttribute('cy', sp[1]); wc[1].setAttribute('cx', sp[0]); wc[1].setAttribute('cy', sp[1]); } }
  const fo = ss(.94, .975, p); put(fin, '--o', fo.toFixed(3)); put(fin, 'visibility', fo > .01 ? 'visible' : 'hidden'); put(fin, '--d', ss(.962, .985, p).toFixed(3)); put(fin, '--w', ss(.975, 1, p).toFixed(3));
  prog_.forEach((el, i) => put(el.firstChild, '--k', clamp((p - CH[i]) / (CH[i + 1] - CH[i])).toFixed(3)));
}
// ---- cursor: la emisora más cercana, con anillo y ficha
let pend = false, ex = -1, ey = -1;
function hover() {
  pend = false; if (ex < 0) return;
  const L = layers(pS); let best = -1, bd = 15 * 15, bx = 0, by = 0;
  for (let k = 0; k < 3; k++) { if (L.k[k] < .35) continue; const [s0, n] = range[k];
    for (let i = s0; i < s0 + n; i++) { const o = i * 4, x = st[o], y = st[o + 1], z = st[o + 2];
      const cw = MV[3] * x + MV[7] * y + MV[11] * z + MV[15]; if (cw <= 0) continue;
      const sx = (((MV[0] * x + MV[4] * y + MV[8] * z + MV[12]) / cw) * .5 + .5) * Wd; if (Math.abs(sx - ex) > 15) continue;
      const sy = (1 - (((MV[1] * x + MV[5] * y + MV[9] * z + MV[13]) / cw) * .5 + .5)) * Hd, d = (sx - ex) ** 2 + (sy - ey) ** 2;
      if (d < bd) { bd = d; best = i; bx = sx; by = sy; } } }
  if (best < 0 || L.col > .05) { tip.classList.remove('on'); ring.classList.remove('on'); cv.classList.remove('pick'); hot = -1; return; }
  const pt = pts[best], c = C[pt[3]]; hot = pt[3]; cv.classList.add('pick');
  tip.style.setProperty('--c', KCSS[pt[0]]);
  tip.innerHTML = `<div class="k">${esc(CFG.t['k' + pt[0]] || ['Radio', 'TV', 'Streaming'][pt[0]])}</div><div class="n">${esc(pt[4])}</div>${pt[5] ? `<div class="d">${esc(pt[5])}</div>` : ''}<div class="cn">${esc(c.n)}</div>`;
  tip.classList.add('on'); const r = tip.getBoundingClientRect(); let tx = bx + 18, ty = by + 18; if (tx + r.width + 10 > Wd) tx = bx - r.width - 18; if (ty + r.height + 10 > Hd) ty = by - r.height - 18;
  tip.style.transform = `translate(${tx}px,${ty}px)`; ring.style.transform = `translate(${bx}px,${by}px)`; ring.classList.add('on');
}
stage.addEventListener('pointermove', e => { ex = e.clientX; ey = e.clientY; if (e.pointerType === 'mouse') { mx = e.clientX / Wd - .5; my = e.clientY / Hd - .5; } if (!pend) { pend = true; requestAnimationFrame(hover); } });
stage.addEventListener('pointerleave', () => { ex = -1; mx = my = 0; hot = -1; tip.classList.remove('on'); ring.classList.remove('on'); });
new IntersectionObserver(es => { running = es[0].isIntersecting; }, {rootMargin: '150px 0px'}).observe(story);
const tick = now => { requestAnimationFrame(tick); frame(now); };
if (STILL) frame(0);
requestAnimationFrame(tick);
window.ZSTAGE = {range: () => story.getBoundingClientRect(), progress: () => p};
})();
