/* Reports: cabecera, menú móvil y el formulario de informes (sector, empresa, correo corporativo, idioma). Sin dependencias. */
(() => {
'use strict';
const hdr = document.getElementById('hdr');
const f = () => { hdr && hdr.classList.toggle('solid', scrollY > 40); requestAnimationFrame(f); }; f();
const bur = document.getElementById('bur');
if (bur) { const set = o => { document.documentElement.classList.toggle('menu', o); bur.setAttribute('aria-expanded', o); };
  bur.addEventListener('click', () => set(!document.documentElement.classList.contains('menu')));
  document.querySelectorAll('#nav a').forEach(a => a.addEventListener('click', () => set(false))); }
const form = document.getElementById('repForm'); if (!form) return;
const M = JSON.parse(form.dataset.msg), lang = form.dataset.lang;
const err = document.getElementById('repErr'), ok = document.getElementById('repOk'), link = document.getElementById('repLink');
const btn = form.querySelector('.rsend');
form.addEventListener('submit', async e => {
  e.preventDefault(); err.hidden = true;
  const d = new FormData(form);
  const body = { sector: d.get('sector') || '', empresa: d.get('empresa') || '', correo: d.get('correo') || '', idioma: d.get('idioma') || 'es', web: d.get('web') || '' };
  btn.disabled = true; btn.textContent = M.sending;
  try {
    const r = await fetch('/platform/api/informes/solicitar?lang=' + lang, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) });
    const j = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(typeof j.detail === 'string' ? j.detail : M.err);
    if (!j.url) throw new Error(M.err);
    link.href = j.url + (j.url.includes('lang=') ? '' : ''); form.classList.add('done'); ok.hidden = false; link.focus();
  } catch (x) { err.textContent = x.message || M.err; err.hidden = false; }
  finally { btn.disabled = false; btn.textContent = M.send; }
});
document.getElementById('repAgain').addEventListener('click', () => { form.classList.remove('done'); ok.hidden = true; form.reset(); });
})();
