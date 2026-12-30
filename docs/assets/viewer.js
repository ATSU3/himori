// STL と URDF を画面に出す小さな部品。three.js は vendor/ に同梱
import * as T from './vendor/three.bundle.js';

export function stage(el, { floor = true } = {}) {
  const r = new T.WebGLRenderer({ antialias: true });
  r.setPixelRatio(Math.min(devicePixelRatio, 2)); r.toneMapping = T.ACESFilmicToneMapping; el.append(r.domElement);
  const scene = new T.Scene(); scene.background = new T.Color('#1c1820');
  const cam = new T.PerspectiveCamera(32, 1, 0.001, 20); cam.up.set(0, 0, 1);
  const hemi = new T.HemisphereLight('#fff6e8', '#4a4038', 2.4), sun = new T.DirectionalLight('#ffffff', 2.8), back = new T.DirectionalLight('#ffd9a0', 1.6);
  sun.position.set(2, 1.6, 3); back.position.set(-2, -2, 1); scene.add(hemi, sun, back);
  if (floor) { const g = new T.GridHelper(1.2, 12, '#6a5c43', '#3b342e'); g.rotation.x = Math.PI / 2; scene.add(g); }
  const c = new T.OrbitControls(cam, r.domElement); c.enableDamping = true; c.enableZoom = false;
  r.domElement.addEventListener('pointerdown', () => { c.enableZoom = true; });
  const fit = (o, dir = [1, 0.75, 0.42], k = 1.12) => {
    const b = new T.Box3().setFromObject(o), m = b.getCenter(new T.Vector3()), s = b.getSize(new T.Vector3()).length() / 2;
    const f = cam.fov * Math.PI / 360, d = s / Math.sin(Math.min(f, Math.atan(Math.tan(f) * cam.aspect))) * k;
    cam.position.copy(new T.Vector3(...dir).normalize().multiplyScalar(d).add(m)); c.target.copy(m); c.update();
  };
  let last = 0, on = true; const tick = [];
  const size = () => { const w = el.clientWidth, h = el.clientHeight; if (w && h) { r.setSize(w, h); cam.aspect = w / h; cam.updateProjectionMatrix(); } };
  new ResizeObserver(size).observe(el); size();
  r.setAnimationLoop(t => { const dt = Math.min((t - last) / 1000, 0.1); last = t; tick.forEach(f => f(dt)); c.update(); r.render(scene, cam); });
  return { scene, fit, tick, hemi, sun, back, stop() { if (on) { on = false; r.setAnimationLoop(null); r.dispose(); r.domElement.remove(); } } };
}
const loader = new T.STLLoader();
export async function stl(url, mat, scale = 1) {
  const res = await fetch(url); if (!res.ok) throw Error(url);
  const g = loader.parse(await res.arrayBuffer()); return new T.Mesh(g.scale(scale, scale, scale), mat);
}
export const material = gold => new T.MeshStandardMaterial(gold ? { color: '#d9a441', metalness: 0.55, roughness: 0.4 } : { color: '#4a4a50', metalness: 0.1, roughness: 0.6 });

const nums = s => (s || '0 0 0').trim().split(/\s+/).map(Number);
const place = (o, el) => { const q = el?.querySelector(':scope > origin'); o.position.set(...nums(q?.getAttribute('xyz'))); const [a, b, c] = nums(q?.getAttribute('rpy')); o.rotation.set(a, b, c, 'ZYX'); return o; };
export async function urdf(url, meshDir) {
  const x = new DOMParser().parseFromString(await (await fetch(url)).text(), 'text/xml'), links = {}, wheels = [], mats = {}, jobs = [];
  const M = { urushi: { color: '#26262a', roughness: 0.32, metalness: 0.25 }, gold: { color: '#d9a441', roughness: 0.38, metalness: 0.55 }, washi: { color: '#f6ecd8', roughness: 0.95 }, akari: { color: '#ffd79a', roughness: 0.6 }, parts: { color: '#3b4048', roughness: 0.6 }, rubber: { color: '#1b1b1c', roughness: 0.9 } };
  x.querySelectorAll('robot > link').forEach(l => {
    const g = links[l.getAttribute('name')] = new T.Group();
    l.querySelectorAll(':scope > visual').forEach(v => {
      const f = v.querySelector('mesh')?.getAttribute('filename'), n = v.querySelector('material')?.getAttribute('name'); if (!f) return;
      mats[n] ??= new T.MeshStandardMaterial(M[n]); jobs.push(stl(meshDir + f.split('/').pop(), mats[n]).then(m => g.add(place(m, v))));
    });
  });
  const child = new Set();
  x.querySelectorAll('robot > joint').forEach(j => {
    const p = j.querySelector('parent').getAttribute('link'), c = j.querySelector('child').getAttribute('link'), o = place(new T.Group(), j), spin = new T.Group();
    o.add(spin); spin.add(links[c]); links[p].add(o); child.add(c); if (j.getAttribute('type') === 'continuous') wheels.push(spin);
  });
  await Promise.all(jobs); return { root: links[Object.keys(links).find(n => !child.has(n))], wheels, mats, links };
}
export { T };
