/* Zonorah · portada: apertura, cabecera, apariciones y las secciones que se recorren con el scroll. */
(() => {
'use strict';
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const root = document.documentElement, q = new URLSearchParams(location.search);
const RM = matchMedia('(prefers-reduced-motion: reduce)').matches || q.has('still');
const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, ss = (a, b, v) => { const k = clamp((v - a) / (b - a)); return k * k * (3 - 2 * k); };
root.classList.remove('no-js');
const put = (el, k, v) => { const m = el._p || (el._p = {}); if (m[k] === v) return; m[k] = v; if (k.startsWith('--')) el.style.setProperty(k, v); else el.style[k] = v; };

// ---- apertura: un punto cuenta de 0 a 100 y se abre en el mundo
const count = $('#count'); let opened = false;
const open = () => { if (opened) return; opened = true; root.classList.add('open'); };
if (RM || scrollY > 50) { open(); if (count) count.textContent = ''; }
else { const t0 = performance.now(); const tick = now => { const k = clamp((now - t0) / 1300); count.textContent = Math.round(k * 100); if (k < 1) requestAnimationFrame(tick); else setTimeout(open, 150); }; requestAnimationFrame(tick); setTimeout(open, 3500); }

// ---- cabecera
const hdr = $('#hdr'), navA = $$('#nav a[href^="#"]');
const onScroll = () => hdr.classList.toggle('solid', scrollY > innerHeight * 8.1 || false);
// ---- apariciones al entrar en pantalla
const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), {threshold: .15});
$$('.rv:not(.hero .rv), .hz').forEach(el => io.observe(el));
// ---- ir a un punto de la historia
$$('[data-go]').forEach(a => a.addEventListener('click', e => { e.preventDefault(); const s = $('#story'), r = s.getBoundingClientRect(); scrollTo({top: scrollY + r.top + parseFloat(a.dataset.go) * (r.height - innerHeight), behavior: RM ? 'auto' : 'smooth'}); }));
// ---- navegación: marca la sección actual
const secs = ['story', 'data', 'platform'].map(id => $('#' + id)).filter(Boolean);
new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) navA.forEach(a => a.classList.toggle('on', a.getAttribute('href') === '#' + e.target.id)); }), {rootMargin: '-45% 0px -45% 0px'}).observe(secs[0]);
secs.slice(1).forEach(s => new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) navA.forEach(a => a.classList.toggle('on', a.getAttribute('href') === '#' + e.target.id)); }), {rootMargin: '-45% 0px -45% 0px'}).observe(s));

// ---- progreso de una sección alta con escenario fijo (0..1)
const prog = el => { const r = el.getBoundingClientRect(); return clamp(-r.top / Math.max(1, r.height - innerHeight)); };
const data = $('#data'), sts = $$('.st'), plat = $('#platform'), pns = $$('.pn'), lab = $('#lab'), track = $('#ltrack');
const fmt = n => n.toLocaleString(document.documentElement.lang === 'en' ? 'en-US' : 'de-DE');
const shown = new Map();
function dataUI() {
  const p = prog(data), n = sts.length;
  sts.forEach((el, i) => { const a = i / n, b = (i + 1) / n, o = ss(i === 0 ? -.2 : a - .02, i === 0 ? -.1 : a + .06, p) * (1 - (i < n - 1 ? ss(b - .06, b + .02, p) : 0));
    put(el, '--o', o.toFixed(3)); put(el, 'visibility', o > .01 ? 'visible' : 'hidden');
    const b2 = $('b', el), tgt = +b2.dataset.n; if (!shown.has(el) && o > .3) { shown.set(el, 1); if (RM) return; const t0 = performance.now(); (function s(t) { const k = clamp((t - t0) / 1100), e = 1 - Math.pow(1 - k, 3); b2.textContent = fmt(Math.round(tgt * e)); if (k < 1) requestAnimationFrame(s); })(t0); } });
}
function platUI() {
  if (!plat) return;
  const p = prog(plat), n = pns.length, seg = .82 / n;
  pns.forEach((el, i) => { const a = .04 + i * seg, o = ss(a, a + seg * .6, p), up = i < n - 1 ? ss(a + seg, a + seg * 1.6, p) : 0; put(el, '--o', o.toFixed(3)); put(el, '--up', up.toFixed(3)); put(el, 'zIndex', String(i + 1)); });
}
let labW = 0;
function labSize() { if (!lab || !track) return; labW = Math.max(0, track.scrollWidth - innerWidth + innerWidth * .08); lab.style.height = (labW + innerHeight) + 'px'; }
function labUI() { if (!lab || !track) return; const p = prog(lab); put(track, 'transform', `translate3d(${(-labW * p).toFixed(1)}px,0,0)`); }
labSize(); addEventListener('resize', labSize); addEventListener('load', labSize); if (document.fonts) document.fonts.ready.then(labSize);
function loop() { dataUI(); platUI(); labUI(); hdr.classList.toggle('solid', scrollY > 40); requestAnimationFrame(loop); }
loop();
})();

{ const b = document.getElementById('bur'); if (b) { const set = o => { document.documentElement.classList.toggle('menu', o); b.setAttribute('aria-expanded', o); }; b.addEventListener('click', () => set(!document.documentElement.classList.contains('menu'))); document.querySelectorAll('#nav a').forEach(a => a.addEventListener('click', () => set(false))); } }
