/* Zonorah · Neuroscience Lab: globo giratorio de puntos (emisoras reales) y cifras que cuentan al aparecer. */
(() => {
'use strict';
const G = (typeof GLOBE !== 'undefined') ? GLOBE : null, cv = document.getElementById('rsGlobe');
const RM = matchMedia('(prefers-reduced-motion: reduce)').matches || /[?&]still/.test(location.search);
const LANG = (document.documentElement.lang || 'en').slice(0, 2);
// ---- cifras
const nf = new Intl.NumberFormat(LANG === 'en' ? 'en-US' : 'de-DE');
document.querySelectorAll('.rs-stat b[data-n]').forEach(el => {
  const n = +el.dataset.n; if (RM) return;
  el.textContent = nf.format(0);
  new IntersectionObserver((es, ob) => { if (!es[0].isIntersecting) return; ob.disconnect(); const t0 = performance.now();
    (function step(t) { const k = Math.min(1, (t - t0) / 1500), e = 1 - Math.pow(1 - k, 3); el.textContent = nf.format(Math.round(n * e)); if (k < 1) requestAnimationFrame(step); })(t0); }, {threshold: .4}).observe(el);
});
if (!G || !cv) return;
const ctx = cv.getContext('2d'), RAD = Math.PI / 180;
let S = 0, dpr = 1, ry = -1.6, mx = 0, my = 0, tx = 0, ty = 0, run = true;
const COL = [[159, 232, 112], [94, 200, 229], [243, 184, 75]];
function resize() { const r = cv.getBoundingClientRect(); dpr = Math.min(devicePixelRatio || 1, 2); S = r.width; cv.width = Math.round(S * dpr); cv.height = Math.round(S * dpr); }
let redraw = () => {}; addEventListener('resize', () => { resize(); redraw(); }); resize();
const v3 = (lon, lat) => { const l = lon * RAD, f = lat * RAD; return [Math.cos(f) * Math.sin(l), Math.sin(f), Math.cos(f) * Math.cos(l)]; };
const land = G.land.map(p => v3(p[0], p[1])), st = G.st.map(p => ({k: p[0], v: v3(p[1], p[2])}));
// "sinapsis": arcos entre emisoras cercanas del mismo tipo
const arcs = []; for (let i = 0; i < 46; i++) { const a = st[(i * 37) % st.length], b = st[(i * 91 + 17) % st.length]; if (a !== b) arcs.push([a.v, b.v]); }
function rotate(v, a, t) { // gira en Y (a) y luego inclina en X (t)
  const x = v[0] * Math.cos(a) + v[2] * Math.sin(a), z = -v[0] * Math.sin(a) + v[2] * Math.cos(a);
  return [x, v[1] * Math.cos(t) - z * Math.sin(t), v[1] * Math.sin(t) + z * Math.cos(t)];
}
function frame() {
  if (!run) return;
  const R = S * .42, c = S / 2, tilt = .42 + ty * .25, a = ry + tx * .5;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, S, S);
  const g = ctx.createRadialGradient(c, c, R * .2, c, c, R * 1.25); g.addColorStop(0, 'rgba(159,232,112,.10)'); g.addColorStop(.7, 'rgba(159,232,112,.03)'); g.addColorStop(1, 'rgba(159,232,112,0)');
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(c, c, R * 1.25, 0, 7); ctx.fill();
  ctx.strokeStyle = 'rgba(159,232,112,.28)'; ctx.lineWidth = 1; ctx.beginPath(); ctx.arc(c, c, R, 0, 7); ctx.stroke();
  // paralelos y meridianos tenues
  ctx.strokeStyle = 'rgba(238,243,232,.07)'; for (let la = -60; la <= 60; la += 30) { ctx.beginPath(); let f = true; for (let lo = -180; lo <= 180; lo += 6) { const p = rotate(v3(lo, la), a, tilt); if (p[2] < 0) { f = true; continue; } const X = c + p[0] * R, Y = c - p[1] * R; f ? ctx.moveTo(X, Y) : ctx.lineTo(X, Y); f = false; } ctx.stroke(); }
  for (const p0 of land) { const p = rotate(p0, a, tilt); if (p[2] <= 0) continue; ctx.fillStyle = `rgba(159,232,112,${.16 + .5 * p[2]})`; ctx.fillRect(c + p[0] * R - .6, c - p[1] * R - .6, 1.2, 1.2); }
  ctx.lineWidth = 1;
  for (const [A, B] of arcs) { const a1 = rotate(A, a, tilt), b1 = rotate(B, a, tilt); if (a1[2] < .05 || b1[2] < .05) continue;
    let mxv = [(a1[0] + b1[0]) / 2, (a1[1] + b1[1]) / 2, (a1[2] + b1[2]) / 2]; const ml = Math.hypot(...mxv) || 1, lift = 1.22; mxv = mxv.map(q => q / ml * lift);
    ctx.strokeStyle = 'rgba(159,232,112,.22)'; ctx.beginPath(); ctx.moveTo(c + a1[0] * R, c - a1[1] * R); ctx.quadraticCurveTo(c + mxv[0] * R * 1.0, c - mxv[1] * R * 1.0, c + b1[0] * R, c - b1[1] * R); ctx.stroke(); }
  for (const s of st) { const p = rotate(s.v, a, tilt); if (p[2] <= 0) continue; const k = COL[s.k], al = .35 + .65 * p[2], X = c + p[0] * R, Y = c - p[1] * R;
    ctx.fillStyle = `rgba(${k[0]},${k[1]},${k[2]},${al * .25})`; ctx.beginPath(); ctx.arc(X, Y, 3.4, 0, 7); ctx.fill();
    ctx.fillStyle = `rgba(${k[0]},${k[1]},${k[2]},${al})`; ctx.beginPath(); ctx.arc(X, Y, 1.5, 0, 7); ctx.fill(); }
  if (!RM) ry += .0021;
  tx += (mx - tx) * .05; ty += (my - ty) * .05;
  if (!RM) requestAnimationFrame(frame);
}
if (!RM) addEventListener('pointermove', e => { mx = e.clientX / innerWidth - .5; my = e.clientY / innerHeight - .5; }, {passive: true});
new IntersectionObserver(es => { const v = es[0].isIntersecting; if (v && !run) { run = true; requestAnimationFrame(frame); } else if (!v) run = false; }, {threshold: 0}).observe(cv);
redraw = () => { if (RM) frame(); }; frame();
if (RM) { addEventListener('load', redraw); setTimeout(redraw, 600); }
})();
