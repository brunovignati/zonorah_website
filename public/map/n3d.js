/* Neuroscience Lab: busto de mármol en 3D real (modelo escaneado CC0 «Marble Bust 01», Rico Cilliers / Poly Haven)
   con un accesorio verde lima distinto en cada sección, como en la referencia. Si WebGL falla, quedan los bustos SVG. */
import * as THREE from 'three';
import { GLTFLoader } from '/map/vendor/loaders/GLTFLoader.js';

const root = document.documentElement;
const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v;
const lerp = (a, b, k) => a + (b - a) * k;
let renderer;
try {
  const cv = document.createElement('canvas'); cv.id = 'n3d'; cv.setAttribute('aria-hidden', 'true');
  renderer = new THREE.WebGLRenderer({ canvas: cv, alpha: true, antialias: true, powerPreference: 'high-performance' });
  document.body.prepend(cv);
} catch (e) { renderer = null; }
if (renderer) init();

function init() {
  const cv = renderer.domElement;
  renderer.setClearColor(0x000000, 0);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
  const scene = new THREE.Scene();
  const cam = new THREE.PerspectiveCamera(28, 1, .1, 50); cam.position.set(0, 0, 6);
  scene.add(new THREE.HemisphereLight(0xf2f0e6, 0x16210f, 1.15));
  const key = new THREE.DirectionalLight(0xfff4e0, 3.2); key.position.set(2.5, 3, 4); scene.add(key);
  const rim = new THREE.DirectionalLight(0x9FE870, 5); rim.position.set(-3, 1.5, -3); scene.add(rim);
  const fill = new THREE.DirectionalLight(0x8fb8ff, .5); fill.position.set(-3, 0, 3); scene.add(fill);

  const pivot = new THREE.Group(); scene.add(pivot);
  const acc = new THREE.Group(); pivot.add(acc);
  const lime = new THREE.MeshStandardMaterial({ color: 0xB7F08F, emissive: 0x5FA83A, emissiveIntensity: .55, roughness: .28, metalness: .15 });
  let H = 1.7, headY = .55, headR = .33;   // se ajustan al modelo al cargar

  // accesorios (uno por sección): auriculares, antena, laurel, micrófono, aro, espiral de transcripción
  function accesorio(i) {
    while (acc.children.length) { const c = acc.children.pop(); c.geometry && c.geometry.dispose(); }
    const g = [];
    const R = headR;
    if (i % 6 === 0) {            // auriculares
      const arco = new THREE.Mesh(new THREE.TorusGeometry(R * 1.28, R * .07, 16, 48, Math.PI), lime); arco.position.y = headY + R * .1; g.push(arco);
      for (const s of [-1, 1]) { const c = new THREE.Mesh(new THREE.CylinderGeometry(R * .34, R * .34, R * .22, 32), lime); c.rotation.z = Math.PI / 2; c.position.set(s * R * 1.28, headY + R * .1, 0); g.push(c); }
    } else if (i % 6 === 1) {     // antena de radio
      const m = new THREE.Mesh(new THREE.CylinderGeometry(R * .035, R * .05, R * 2.3, 12), lime); m.position.set(R * .55, headY + R * 1.9, -R * .1); m.rotation.z = -.18; g.push(m);
      const b = new THREE.Mesh(new THREE.SphereGeometry(R * .13, 24, 16), lime); b.position.set(R * .55 + Math.sin(.18) * R * 1.15, headY + R * 3.0, -R * .1); g.push(b);
    } else if (i % 6 === 2) {     // corona de laurel
      const t = new THREE.Mesh(new THREE.TorusGeometry(R * 1.02, R * .09, 14, 64), lime); t.rotation.x = Math.PI / 2; t.position.y = headY + R * .62; g.push(t);
      for (let k = 0; k < 14; k++) { const a = k / 14 * Math.PI * 2; const l = new THREE.Mesh(new THREE.SphereGeometry(R * .13, 12, 8), lime); l.scale.set(1, .5, 2); l.position.set(Math.cos(a) * R * 1.05, headY + R * .62, Math.sin(a) * R * 1.05); l.rotation.y = -a; g.push(l); }
    } else if (i % 6 === 3) {     // micrófono
      const st = new THREE.Mesh(new THREE.CylinderGeometry(R * .03, R * .03, R * 1.5, 10), lime); st.position.set(R * .75, headY - R * .65, R * .75); st.rotation.set(0, 0, .9); g.push(st);
      const cp = new THREE.Mesh(new THREE.CapsuleGeometry(R * .12, R * .26, 8, 16), lime); cp.position.set(R * .3, headY - R * .2, R * 1.05); cp.rotation.z = .9; g.push(cp);
    } else if (i % 6 === 4) {     // halo
      const t = new THREE.Mesh(new THREE.TorusGeometry(R * .9, R * .05, 14, 64), lime); t.rotation.x = Math.PI / 2.2; t.position.y = headY + R * 1.35; g.push(t);
    } else {                      // línea de onda sobre el hombro
      const pts = []; for (let k = 0; k <= 60; k++) { const x = (k / 60 - .5) * R * 4; pts.push(new THREE.Vector3(x, headY - R * 1.9 + Math.sin(k / 60 * Math.PI * 6) * R * .22 * Math.sin(k / 60 * Math.PI), R * .9)); }
      g.push(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 90, R * .035, 8), lime));
    }
    g.forEach(o => acc.add(o));
  }

  let ready = false;
  new GLTFLoader().load('/map/lab/3d/marble_bust_01_2k.gltf', gl => {
    const m = gl.scene; const box = new THREE.Box3().setFromObject(m); const size = box.getSize(new THREE.Vector3()), c = box.getCenter(new THREE.Vector3());
    const s = H / size.y; m.scale.setScalar(s); m.position.sub(c.multiplyScalar(s));
    m.traverse(o => { if (o.isMesh) { o.material.side = THREE.FrontSide; o.material.envMapIntensity = .6; } });
    headY = H * .22; headR = H * .2;   // cabeza ≈ quinto superior del busto
    pivot.add(m); accesorio(0); ready = true; root.classList.add('g3'); resize(); draw(true);
  }, undefined, () => { cv.remove(); });

  const secs = { hero: document.querySelector('.nh'), tabs: document.getElementById('ntabs'), why: document.getElementById('nwhy') };
  const prog = el => { const r = el.getBoundingClientRect(); return clamp(-r.top / Math.max(1, r.height - innerHeight)); };
  const vis = el => { const r = el.getBoundingClientRect(); return r.bottom > 0 && r.top < innerHeight; };
  let W = 0, Hh = 0;
  function resize() { W = innerWidth; Hh = innerHeight; renderer.setPixelRatio(Math.min(devicePixelRatio, 2)); renderer.setSize(W, Hh, false); cam.aspect = W / Hh; cam.updateProjectionMatrix(); }
  addEventListener('resize', () => { resize(); draw(true); });

  const st = { x: 0, y: -.1, sc: 1, ry: .4, op: 0, tab: -1, why: -1 };
  let t0 = performance.now(), last = 0;
  function target() {
    const mob = W < 980;
    if (vis(secs.hero) && scrollY < Hh * .9) return { x: 0, y: mob ? -.15 : .02, sc: mob ? .95 : 1.1, ry: .35 + scrollY / Hh * 1.2, op: 1 - clamp(scrollY / (Hh * .8)) * .0, tab: -1 };
    const tp = secs.tabs && vis(secs.tabs) ? prog(secs.tabs) : -1;
    if (tp >= 0 && secs.tabs.getBoundingClientRect().top < Hh * .3 && secs.tabs.getBoundingClientRect().bottom > Hh * .7) {
      const k = 6, a = Math.min(k - 1, Math.floor(tp * k));
      return { x: mob ? 0 : (a % 2 ? .55 : -.45) * 0, y: mob ? -.3 : -.12, sc: mob ? .85 : 1.0, ry: a * .75 + .2, op: 1, tab: a };
    }
    const wp = secs.why && vis(secs.why) ? prog(secs.why) : -1;
    if (wp >= 0 && secs.why.getBoundingClientRect().top < Hh * .3 && secs.why.getBoundingClientRect().bottom > Hh * .7) {
      const b = Math.min(2, Math.floor(wp * 3));
      return { x: mob ? 0 : (b >= 1 ? -.9 : -.9) , y: -.1, sc: mob ? .8 : .95, ry: .6 + b * .5, op: 1, tab: 10 + b };
    }
    return { op: 0 };
  }
  function draw(force) {
    if (!ready) return;
    const T = target(); const t = (performance.now() - t0) / 1000;
    st.op = lerp(st.op, T.op, force ? 1 : .12);
    cv.style.opacity = st.op.toFixed(3);
    if (st.op < .01) { cv.style.visibility = 'hidden'; return; } cv.style.visibility = 'visible';
    if (T.op) {
      const k = force ? 1 : .1;
      st.x = lerp(st.x, T.x, k); st.y = lerp(st.y, T.y, k); st.sc = lerp(st.sc, T.sc, k);
      // gira por el camino corto
      let d = T.ry - st.ry; st.ry += d * k;
      if (T.tab !== st.tab) { st.tab = T.tab; accesorio(Math.max(0, T.tab + (T.tab === -1 ? 0 : 0))); }
    }
    pivot.position.set(st.x, st.y + (RM ? 0 : Math.sin(t * .8) * .03), 0); pivot.scale.setScalar(st.sc);
    pivot.rotation.y = st.ry + (RM ? 0 : Math.sin(t * .5) * .08);
    renderer.render(scene, cam);
  }
  function loop() { draw(false); requestAnimationFrame(loop); }
  requestAnimationFrame(loop);
}
