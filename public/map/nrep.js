/* Reports: cabecera que se solidifica y menú móvil. Sin dependencias. */
(() => {
'use strict';
const hdr = document.getElementById('hdr');
const f = () => { hdr && hdr.classList.toggle('solid', scrollY > 40); requestAnimationFrame(f); }; f();
const bur = document.getElementById('bur');
if (bur) { const set = o => { document.documentElement.classList.toggle('menu', o); bur.setAttribute('aria-expanded', o); };
  bur.addEventListener('click', () => set(!document.documentElement.classList.contains('menu')));
  document.querySelectorAll('#nav a').forEach(a => a.addEventListener('click', () => set(false))); }
})();
