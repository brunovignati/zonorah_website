/* Zonorah · mapa mundial de la portada: puntos en WebGL, cámara que viaja con el scroll, hover y panel por país. */
(() => {
'use strict';
const W = (typeof WORLD !== 'undefined') ? WORLD : null, cv = document.getElementById('wmCanvas');
if (!W || !cv) return;
const C = W.countries, $ = s => document.querySelector(s);
const LANG = (document.documentElement.lang || 'en').slice(0, 2);
const L = {
  en: {cap: '{N} radio stations and channels listed in {C} countries', hint: 'Move the cursor over the map · click a country', note: 'Counts are what the open directories list today. The lists show the most-voted radios and a sample of TV and streaming channels.', radio: 'Radio', tv: 'TV', st: 'Streaming', close: 'Close', cont: 'Source'},
  es: {cap: '{N} emisoras y canales listados en {C} países', hint: 'Mueve el cursor sobre el mapa · haz clic en un país', note: 'Las cifras son lo que listan hoy los directorios abiertos. Las listas muestran las radios más votadas y una muestra de canales de TV y streaming.', radio: 'Radio', tv: 'TV', st: 'Streaming', close: 'Cerrar', cont: 'Fuente'},
  id: {cap: '{N} stasiun dan kanal tercatat di {C} negara', hint: 'Gerakkan kursor di atas peta · klik sebuah negara', note: 'Angka adalah yang dicatat direktori terbuka saat ini. Daftar menampilkan radio dengan suara terbanyak dan contoh kanal TV dan streaming.', radio: 'Radio', tv: 'TV', st: 'Streaming', close: 'Tutup', cont: 'Sumber'}
}[LANG] || {};
const KIND = [{k: L.radio, col: [.62, .91, .44], css: '#9FE870', tot: 'r'}, {k: L.tv, col: [.37, .78, .90], css: '#5EC8E5', tot: 't'}, {k: L.st, col: [.95, .72, .29], css: '#F3B84B', tot: 's'}];
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
const fmt = n => n.toLocaleString(LANG === 'es' ? 'es-PE' : LANG === 'id' ? 'id-ID' : 'en-US');
const q = new URLSearchParams(location.search);
const RM = matchMedia('(prefers-reduced-motion: reduce)').matches || q.has('still');
const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, lerp = (a, b, k) => a + (b - a) * k;
const ss = (a, b, v) => { const k = clamp((v - a) / (b - a)); return k * k * (3 - 2 * k); };

// ---- proyección Equal Earth
const A1 = 1.340264, A2 = -0.081106, A3 = 0.000893, A4 = 0.003796, S3 = Math.sqrt(3);
function proj(lon, lat) {
  const l = lon * Math.PI / 180, f = lat * Math.PI / 180, th = Math.asin(S3 / 2 * Math.sin(f)), t2 = th * th, t6 = t2 * t2 * t2;
  return [2 * S3 * l * Math.cos(th) / (3 * (9 * A4 * t6 * t2 + 7 * A3 * t6 + 3 * A2 * t2 + A1)), th * (A1 + A2 * t2 + t6 * (A3 + A4 * t2))];
}
const WX = proj(180, 0)[0], WY = proj(0, 84)[1], WY0 = proj(0, -58)[1];

// ---- datos en buffers
const land = new Float32Array(W.land.length * 3);
W.land.forEach((p, i) => { const g = proj(p[0], p[1]); land[i * 3] = g[0]; land[i * 3 + 1] = g[1]; land[i * 3 + 2] = p[2]; });
const pts = W.pts.slice().sort((a, b) => a[0] - b[0]);
const pp = new Float32Array(pts.length * 3), range = [[0, 0], [0, 0], [0, 0]];
pts.forEach((p, i) => { const g = proj(p[1], p[2]); pp[i * 3] = g[0]; pp[i * 3 + 1] = g[1]; pp[i * 3 + 2] = p[3]; });
for (let k = 0, i = 0; k < 3; k++) { const n = pts.filter(p => p[0] === k).length; range[k] = [i, n]; i += n; }
const tot = {r: 0, t: 0, s: 0}; let nCountries = 0;
C.forEach(c => { tot.r += c.r; tot.t += c.t; tot.s += c.s; if (c.r) nCountries++; });
const ka = [1, 1, 1];   // opacidad actual de cada capa

// ---- índice espacial
const CELL = .04, hash = new Map(), key = (x, y) => Math.floor(x / CELL) + ',' + Math.floor(y / CELL);
const addH = (x, y, ref) => { const k = key(x, y); let a = hash.get(k); if (!a) hash.set(k, a = []); a.push(ref); };
for (let i = 0; i < pts.length; i++) addH(pp[i * 3], pp[i * 3 + 1], i + 1);
for (let i = 0; i < land.length / 3; i++) addH(land[i * 3], land[i * 3 + 1], -(i + 1));
function near(x, y, rw, stationsOnly) {
  let best = null, bd = 1e9;
  const c0 = Math.floor((x - rw) / CELL), c1 = Math.floor((x + rw) / CELL), r0 = Math.floor((y - rw) / CELL), r1 = Math.floor((y + rw) / CELL);
  for (let a = c0; a <= c1; a++) for (let b = r0; b <= r1; b++) { const l = hash.get(a + ',' + b); if (!l) continue;
    for (const ref of l) { let px, py;
      if (ref > 0) { const i = ref - 1; if (ka[pts[i][0]] < .5) continue; px = pp[i * 3]; py = pp[i * 3 + 1]; }
      else { if (stationsOnly) continue; const i = -ref - 1; px = land[i * 3]; py = land[i * 3 + 1]; }
      const d = (px - x) ** 2 + (py - y) ** 2; if (d < bd && d < rw * rw) { bd = d; best = ref; } } }
  return best;
}

// ---- WebGL
const gl = cv.getContext('webgl', {antialias: false, alpha: false});
if (!gl) return;
const VS = `attribute vec3 a; uniform vec2 u_res,u_c,u_par; uniform float u_z,u_z0,u_dpr,u_t,u_hot,u_sel,u_mode,u_size;
varying float v_h; varying float v_tw;
void main(){vec2 p=(a.xy-u_c)*u_z+vec2(u_par.x,-u_par.y); gl_Position=vec4(p.x/(u_res.x*.5),p.y/(u_res.y*.5),0.,1.);
 float h=(abs(a.z-u_hot)<.5)?1.:0.; float s=(abs(a.z-u_sel)<.5)?1.:0.; v_h=max(h*.7,s);
 float zs=clamp(pow(u_z/u_z0,.5),.8,2.2); float sz=u_size*zs;
 v_tw=u_mode>.5?(.7+.3*sin(u_t*1.6+a.x*53.+a.y*71.)):1.;
 sz*=(1.+v_h*(u_mode>.5?.5:.8)); gl_PointSize=sz*u_dpr;}`;
const FS = `precision mediump float; uniform vec3 u_col; uniform float f_mode,f_a; varying float v_h; varying float v_tw;
void main(){float d=length(gl_PointCoord-.5)*2.; if(d>1.)discard; float soft=smoothstep(1.,.35,d);
 if(f_mode>.5){gl_FragColor=vec4(mix(u_col,vec3(1.),v_h*.35),soft*v_tw*.9*f_a);}
 else{gl_FragColor=vec4(mix(vec3(.40,.52,.36),vec3(.62,.91,.44),v_h),soft*(.34+v_h*.6)*f_a);}}`;
const mk = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw gl.getShaderInfoLog(o); return o; };
const prog = gl.createProgram(); gl.attachShader(prog, mk(gl.VERTEX_SHADER, VS)); gl.attachShader(prog, mk(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(prog);
if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) { console.warn(gl.getProgramInfoLog(prog)); return; }
gl.useProgram(prog);
const aLoc = gl.getAttribLocation(prog, 'a'), U = {};
['u_res', 'u_c', 'u_par', 'u_z', 'u_z0', 'u_dpr', 'u_t', 'u_hot', 'u_sel', 'u_mode', 'u_size', 'u_col', 'f_mode', 'f_a'].forEach(n => U[n] = gl.getUniformLocation(prog, n));
const bufL = gl.createBuffer(), bufP = gl.createBuffer();
gl.bindBuffer(gl.ARRAY_BUFFER, bufL); gl.bufferData(gl.ARRAY_BUFFER, land, gl.STATIC_DRAW);
gl.bindBuffer(gl.ARRAY_BUFFER, bufP); gl.bufferData(gl.ARRAY_BUFFER, pp, gl.STATIC_DRAW);
gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.clearColor(.039, .071, .031, 1);

// ---- estado y cámara por capítulos
let dimA = .4, w = 1, h = 1, dpr = 1, z0 = 1, cx = 0, cy = 0, z = 1, par = [0, 0], mpar = [0, 0], hot = -1, sel = -1, running = true, prog_ = 0, progS = 0;
const NARROW = () => w < 760;
// [lon, lat, zoom relativo, desplazamiento x, y (fracción de pantalla), capas radio/tv/streaming]
const KF = [
  {c: [12, 12], k: 1,    o: [0, .13],   a: [1, 1, 1]},
  {c: [18, 28], k: 1.35, o: [.19, 0],   a: [1, 0, 0]},
  {c: [95, 28], k: 1.8,  o: [.19, 0],   a: [0, 1, 0]},
  {c: [-35, 40], k: 1.6, o: [.19, 0],   a: [.12, .12, 1]},
  {c: [-75, -9], k: 7.5, o: [.19, 0],   a: [1, 1, 1]},
  {c: [12, 12], k: 1,    o: [0, .06],   a: [1, 1, 1]}
];
const TK = KF.map((_, i) => i / (KF.length - 1));
function resize() {
  const r = cv.getBoundingClientRect(); w = Math.max(1, r.width); h = Math.max(1, r.height); dpr = Math.min(devicePixelRatio || 1, 2);
  cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr); gl.viewport(0, 0, cv.width, cv.height);
  z0 = Math.min(w / (2 * WX) * .92, (h * (NARROW() ? .5 : .6)) / (WY + Math.abs(WY0)));
}
addEventListener('resize', resize); resize();
function camera(p) {
  let i = Math.min(KF.length - 2, Math.floor(p * (KF.length - 1) - 1e-9)); i = Math.max(0, i);
  const u = ss(.18, .82, (p - TK[i]) / (TK[i + 1] - TK[i])), A = KF[i], B = KF[i + 1];
  const pa = proj(A.c[0], A.c[1]), pb = proj(B.c[0], B.c[1]);
  cx = lerp(pa[0], pb[0], u); cy = lerp(pa[1], pb[1], u);
  z = z0 * Math.exp(lerp(Math.log(A.k), Math.log(B.k), u));
  const nar = NARROW(); const ox = nar ? 0 : lerp(A.o[0], B.o[0], u), oy = nar ? (i === 0 || i === 4 ? 0 : 0) + lerp(A.o[1] || (i > 0 ? -.2 : 0), B.o[1] || (i + 1 < 5 ? -.2 : 0), u) : lerp(A.o[1], B.o[1], u);
  par[0] = ox * w + mpar[0]; par[1] = oy * h + mpar[1];
  for (let k = 0; k < 3; k++) ka[k] = lerp(A.a[k], B.a[k], u);
}
function draw(t) {
  gl.clear(gl.COLOR_BUFFER_BIT);
  gl.uniform2f(U.u_res, w, h); gl.uniform2f(U.u_c, cx, cy); gl.uniform2f(U.u_par, par[0], par[1]);
  gl.uniform1f(U.u_z, z); gl.uniform1f(U.u_z0, z0); gl.uniform1f(U.u_dpr, dpr); gl.uniform1f(U.u_t, t / 1000);
  gl.uniform1f(U.u_hot, hot); gl.uniform1f(U.u_sel, sel); gl.enableVertexAttribArray(aLoc);
  gl.bindBuffer(gl.ARRAY_BUFFER, bufL); gl.vertexAttribPointer(aLoc, 3, gl.FLOAT, false, 12, 0);
  gl.uniform1f(U.u_mode, 0); gl.uniform1f(U.f_mode, 0); gl.uniform1f(U.f_a, dimA); gl.uniform1f(U.u_size, 2.4); gl.drawArrays(gl.POINTS, 0, land.length / 3);
  gl.bindBuffer(gl.ARRAY_BUFFER, bufP); gl.vertexAttribPointer(aLoc, 3, gl.FLOAT, false, 12, 0);
  gl.uniform1f(U.u_mode, 1); gl.uniform1f(U.f_mode, 1); gl.uniform1f(U.u_size, 3.6);
  for (let k = 0; k < 3; k++) { if (ka[k] < .02 || !range[k][1]) continue; gl.uniform3fv(U.u_col, KIND[k].col); gl.uniform1f(U.f_a, ka[k] * introA * dimA); gl.drawArrays(gl.POINTS, range[k][0], range[k][1]); }
}

// ---- elementos de interfaz
const hero = cv.closest('.hero'), first = hero.querySelector('.hero-inner'), chips = $('#wmChips'), logos = hero.querySelector('.logos');
const chaps = [...hero.querySelectorAll('.wm-chap')];
const fill = s => s.replace(/\{R\}/g, fmt(tot.r)).replace(/\{T\}/g, fmt(tot.t)).replace(/\{S\}/g, fmt(tot.s)).replace(/\{N\}/g, fmt(tot.r + tot.t + tot.s)).replace(/\{C\}/g, nCountries)
  .replace(/\{PE_R\}/g, fmt((C.find(c => c.c === 'PE') || {}).r || 0)).replace(/\{PE_T\}/g, fmt((C.find(c => c.c === 'PE') || {}).t || 0));
chaps.forEach(c => { c.innerHTML = fill(c.innerHTML); });
chips.innerHTML = `<p class="wm-hint">${esc(L.hint)}</p>` + KIND.map(k => `<span class="wm-chip" style="--c:${k.css}"><i></i>${esc(k.k)}<b>${fmt(tot[k.tot])}</b></span>`).join('');
const cap = document.createElement('div'); cap.className = 'wm-caption'; cap.textContent = fill(L.cap); hero.querySelector('.wm-stage').appendChild(cap);
const ticks = document.createElement('div'); ticks.className = 'wm-ticks'; ticks.innerHTML = KF.map(() => '<i></i>').join(''); hero.querySelector('.wm-stage').appendChild(ticks);
const ctry = document.createElement('div'); ctry.id = 'wmCtry'; hero.querySelector('.wm-stage').appendChild(ctry);
const tip = document.createElement('div'); tip.id = 'wmTip'; document.body.appendChild(tip);
const side = document.createElement('aside'); side.id = 'wmSide'; side.setAttribute('aria-live', 'polite'); document.body.appendChild(side);
function ui() {
  const o1 = clamp(1 - progS / .07);
  first.style.opacity = o1; first.style.visibility = o1 <= 0 ? 'hidden' : '';
  chips.style.opacity = clamp(1 - progS / .08); if (logos) logos.style.opacity = clamp(1 - progS / .08);
  chaps.forEach((c, n) => { const d = Math.abs(progS - TK[n + 1]), o = clamp((.095 - d) / .06); c.style.opacity = o; c.style.translate = `0 ${(1 - o) * 18 * (Math.sign(progS - TK[n + 1]) || 1)}px`; c.style.visibility = o <= 0 ? 'hidden' : 'visible'; });
  const near_ = Math.round(progS * (KF.length - 1)); [...ticks.children].forEach((t, i) => t.classList.toggle('on', i === near_));
  ctry.style.opacity = '';
}

// ---- bucle
let introA = RM ? 1 : 0, tPrev = 0;
function frame(t) {
  if (!running) { tPrev = 0; return; }
  const dt = tPrev ? Math.min(.05, (t - tPrev) / 1000) : .016; tPrev = t;
  if (introA < 1) introA = Math.min(1, introA + dt * .7);
  const target = (window.ZMAP && typeof window.ZMAP.progress === 'number' && !q.has('p')) ? window.ZMAP.progress : prog_;
  progS = RM ? target : progS + (target - progS) * Math.min(1, dt * 7);
  mpar[0] += ((RM ? 0 : mx_) - mpar[0]) * .08; mpar[1] += ((RM ? 0 : my_) - mpar[1]) * .08;
  dimA = lerp(.42, 1, ss(0, .07, progS)) * (1 - .6 * ss(.9, 1, progS)); camera(progS); ui(); draw(t); requestAnimationFrame(frame);
}
if (q.has('p')) prog_ = clamp(parseFloat(q.get('p')) || 0);
progS = prog_; dimA = lerp(.42, 1, ss(0, .07, progS)) * (1 - .6 * ss(.9, 1, progS)); camera(progS); ui(); draw(0);
new IntersectionObserver(es => { const v = es[0].isIntersecting; if (v && !running) { running = true; requestAnimationFrame(frame); } else if (!v) { running = false; closePanel(); tip.classList.remove('on'); } }, {threshold: 0}).observe(hero);
requestAnimationFrame(frame);

// ---- cursor: país y emisora más cercana
let mx = -1, my = -1, mx_ = 0, my_ = 0;
const toWorld = (sx, sy) => [(sx - w / 2 - par[0]) / z + cx, (h / 2 - sy + par[1]) / z + cy];
function updateHover() {
  if (mx < 0 || progS > .995 && false) return;
  const [x, y] = toWorld(mx, my);
  const sref = near(x, y, 9 / z, true), pi = sref ? sref - 1 : -1;
  let c = pi >= 0 ? pts[pi][3] : -1;
  if (c < 0) { const r = near(x, y, 14 / z, false); if (r !== null) c = r > 0 ? pts[r - 1][3] : land[(-r - 1) * 3 + 2]; }
  hot = c; cv.classList.toggle('pick', c >= 0);
  if (c >= 0 && progS < .96) { const k = C[c]; ctry.innerHTML = `${esc(k.n)} <span>· ${fmt(k.r)} ${esc(L.radio)} · ${fmt(k.t)} ${esc(L.tv)} · ${fmt(k.s)} ${esc(L.st)}</span>`; ctry.classList.add('on'); } else ctry.classList.remove('on');
  if (pi >= 0) { const p = pts[pi], K = KIND[p[0]]; tip.style.setProperty('--c', K.css);
    tip.innerHTML = `<div class="k">${esc(K.k)}</div><div class="n">${esc(p[4])}</div>${p[5] ? `<div class="d">${esc(p[5])}</div>` : ''}<div class="cn">${esc(C[p[3]].n)}</div>`;
    tip.classList.add('on'); const r = tip.getBoundingClientRect(); let tx = ev_.clientX + 14, ty = ev_.clientY + 14; if (tx + r.width + 10 > innerWidth) tx = ev_.clientX - r.width - 14; if (ty + r.height + 10 > innerHeight) ty = ev_.clientY - r.height - 14; tip.style.left = tx + 'px'; tip.style.top = ty + 'px';
  } else tip.classList.remove('on');
}
let ev_ = {clientX: 0, clientY: 0};
hero.addEventListener('pointermove', e => { const r = cv.getBoundingClientRect(); ev_ = e; mx = e.clientX - r.left; my = e.clientY - r.top;
  if (e.pointerType === 'mouse') { mx_ = -(mx - w / 2) / w * 14; my_ = -(my - h / 2) / h * 14; } updateHover(); });
hero.addEventListener('pointerleave', () => { mx = -1; hot = sel; tip.classList.remove('on'); ctry.classList.remove('on'); mx_ = my_ = 0; });
cv.addEventListener('click', e => { const r = cv.getBoundingClientRect(), [x, y] = toWorld(e.clientX - r.left, e.clientY - r.top);
  const sref = near(x, y, 12 / z, true); let c = -1;
  if (sref) c = pts[sref - 1][3]; else { const l = near(x, y, 16 / z, false); if (l !== null) c = l > 0 ? pts[l - 1][3] : land[(-l - 1) * 3 + 2]; }
  if (c >= 0) openCountry(c); else closePanel(); });

// ---- panel de país
function openCountry(ci) {
  sel = ci; hot = ci; const c = C[ci];
  const by = k => pts.filter(p => p[3] === ci && p[0] === k);
  const li = (arr, k, n) => arr.slice(0, n).map(p => `<li style="--c:${KIND[k].css}"><i></i><div>${/^https?:\/\//i.test(p[6]) ? `<a href="${esc(p[6])}" target="_blank" rel="noopener noreferrer">${esc(p[4])}</a>` : `<span class="t">${esc(p[4])}</span>`}${p[5] ? `<small>${esc(p[5])}</small>` : ''}</div></li>`).join('');
  const sec = (k, n) => { const a = by(k); return a.length ? `<h3>${esc(KIND[k].k)}</h3><ul>${li(a, k, n)}</ul>` : ''; };
  side.innerHTML = `<button class="x" aria-label="${esc(L.close)}">×</button><div class="cont">${esc(c.k)}</div><h2>${esc(c.n)}</h2>
   <div class="stats">${KIND.map(k => `<div class="stat" style="--c:${k.css}"><b>${fmt(c[k.tot])}</b><span>${esc(k.k)}</span></div>`).join('')}</div>
   <p class="note">${esc(L.note)}</p>${sec(0, 12)}${sec(1, 8)}${sec(2, 6)}`;
  side.classList.add('on'); side.scrollTop = 0;
}
function closePanel() { if (sel < 0) return; sel = -1; side.classList.remove('on'); }
side.addEventListener('click', e => { if (e.target.closest('.x')) closePanel(); });
addEventListener('keydown', e => { if (e.key === 'Escape') closePanel(); });
window.ZMAP = window.ZMAP || {progress: 0};
})();
