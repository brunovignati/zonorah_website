/* Neuroscience Lab: cifras, texto que se ilumina, pestañas y sección fija. Sin dependencias. */
(() => {
'use strict';
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v;
const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
const prog = el => { const r = el.getBoundingClientRect(); return clamp(-r.top / Math.max(1, r.height - innerHeight)); };
const fmt = n => n.toLocaleString(document.documentElement.lang === 'en' ? 'en-US' : 'de-DE');
// cifras
$$('.nstat b').forEach(b => { const to = +b.dataset.n; if (RM) { b.textContent = fmt(to); return; } const t0 = performance.now() + 700; (function s(t) { const k = clamp((t - t0) / 1600); b.textContent = fmt(Math.round(to * (1 - Math.pow(1 - k, 3)))); if (k < 1) requestAnimationFrame(s); })(performance.now()); });
const fsec = $('#nfill'), fls = $$('.nfl');
const words = $$('#nval span'), val = $('#nval'), tabs = $$('.tab'), tns = $$('.tn'), tsec = $('#ntabs'), wsec = $('#nwhy'), wis = $$('.wi'), hdr = $('#hdr');
function frame() {
  const r = val.getBoundingClientRect(), p = clamp((innerHeight * .8 - r.top) / (innerHeight * .55 + r.height));
  const n = Math.round(p * words.length); words.forEach((w, i) => w.classList.toggle('on', i < n));
  if (fsec) { const fp = prog(fsec) * fls.length; fls.forEach((l, i) => l.style.setProperty('--p', clamp(fp - i))); }
  const tp = prog(tsec), k = tabs.length, a = Math.min(k - 1, Math.floor(tp * k));
  tabs.forEach((t, i) => t.classList.toggle('on', i === a));
  tns.forEach((t, i) => { t.classList.toggle('on', i === a); t.querySelector('b').style.transform = `scaleX(${i < a ? 1 : i === a ? clamp(tp * k - a) : 0})`; });
  const wp = prog(wsec), m = wis.length, b = Math.min(m - 1, Math.floor(wp * m));
  wis.forEach((w, i) => w.classList.toggle('on', i === b)); wsec.classList.toggle('alt', b >= 1);
  hdr.classList.toggle('solid', scrollY > 40); requestAnimationFrame(frame);
}
frame();
tns.forEach((t, i) => t.addEventListener('click', () => { const r = tsec.getBoundingClientRect(); scrollTo({ top: scrollY + r.top + (i + .5) / tabs.length * (r.height - innerHeight), behavior: RM ? 'auto' : 'smooth' }); }));
const bur = $('#bur'); if (bur) { const set = o => { document.documentElement.classList.toggle('menu', o); bur.setAttribute('aria-expanded', o); }; bur.addEventListener('click', () => set(!document.documentElement.classList.contains('menu'))); $$('#nav a').forEach(a => a.addEventListener('click', () => set(false))); }
})();
