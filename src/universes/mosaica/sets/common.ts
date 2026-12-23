import * as THREE from 'three';
import { hash, TAU } from '../../../engine/core/math';
import { blocks, grade, Kit, Patch, SkySpec, stained, stitchedSky, tex } from '../../../engine/stage/kit';

/** the sky of Mosaica: pieces of different worlds sewn together */
const DAY: Patch[] = [
  { a: '#d3f1f7', b: '#6cc3ea', c: '#2f78cc', cloud: '#ffffff', ck: 0.9 }, { a: '#ffe2b4', b: '#ffab7e', c: '#d9668f', cloud: '#fff3d6', ck: 0.8 }, { a: '#d3f8e6', b: '#5ccdbb', c: '#21879b', cloud: '#f4fff6', ck: 0.8 },
  { a: '#7d86dc', b: '#3b44a8', c: '#1b1f66', cloud: '#8f97ee', ck: 0.4, stars: 1.4 }, { a: '#ffedb4', b: '#fbbd58', c: '#e07f38', cloud: '#fffadf', ck: 0.8 }, { a: '#f8cfe2', b: '#b287e0', c: '#5a45b8', cloud: '#ffe0f0', ck: 0.7 }, { a: '#5b7fcc', b: '#2a448f', c: '#141f56', cloud: '#6d8fd8', ck: 0.3, stars: 1.2, aurora: '#6ff5bf' },
];
const NIGHT: Patch[] = [
  { a: '#3a4fa0', b: '#1c2a6c', c: '#0c1238', cloud: '#4a5fb8', ck: 0.35, stars: 2 }, { a: '#6a4aa0', b: '#35246c', c: '#170f3c', cloud: '#7a5ab8', ck: 0.4, stars: 1.4 }, { a: '#2a7a8c', b: '#174a66', c: '#0b2140', cloud: '#3f98a4', ck: 0.35, stars: 1.4 },
  { a: '#a8527c', b: '#58306c', c: '#22143f', cloud: '#c86a8c', ck: 0.4, stars: 1 }, { a: '#2f5a9c', b: '#172f6c', c: '#0a1438', cloud: '#3f6ab0', ck: 0.25, stars: 2, aurora: '#59e8b4' }, { a: '#c07a4a', b: '#6a3f5c', c: '#241638', cloud: '#e09a5a', ck: 0.4, stars: 0.8 },
];
const cache = new Map<string, THREE.Texture>();
export const daySky = (haze = '#ffe3bd', o: Partial<SkySpec> = {}) => { const k = 'd' + haze + JSON.stringify(o); let t = cache.get(k); if (!t) cache.set(k, t = stitchedSky({ patches: DAY, seams: '#ffd98a', haze, hazeTop: 24, n: 24, seed: 3, ...o })); return t; };
export const nightSky = (haze = '#3a3a78', o: Partial<SkySpec> = {}) => { const k = 'n' + haze + JSON.stringify(o); let t = cache.get(k); if (!t) cache.set(k, t = stitchedSky({ patches: NIGHT, seams: '#ffcf70', haze, hazeTop: 18, n: 24, seed: 3, ...o })); return t; };

export const C = { stone: '#f1e4cd', stoneD: '#a98f86', stoneL: '#fff8e6', gold: '#f0b84e', bronze: '#c8864a', teal: '#36b0a6', violet: '#6a48b8', ink: '#241a3a', ash: '#4a4658' };
const once = <T,>(f: () => T) => { let v: T | undefined; return () => (v ??= f()); };
const M = (o: THREE.MeshLambertMaterialParameters) => new THREE.MeshLambertMaterial(o);
/** shared materials of the glass city */
export const cityMats = once(() => {
  const G = [stained(['#3fb9c0', '#58cfd0', '#2f8fc4', '#8fe3dc', '#f2c15a', '#4a7fd6'], { seed: 3, lead: '#22406a', lit: ['#fff0b8', '#ffd58a'] }), stained(['#5a7fe0', '#7aa8f2', '#8f6ad8', '#b8d4fa', '#f08a7a', '#4a5fc0'], { seed: 11, lead: '#28306a', lit: ['#ffe8b0', '#ffc0a0'] }), stained(['#f2a65a', '#f7c878', '#e8705a', '#ffe2a0', '#d85a7a', '#58c0b0'], { seed: 21, lead: '#5a2f4a', lit: ['#fff4c8', '#fff0b0'] }), stained(['#58c090', '#8fe0a8', '#2f9a8a', '#d8f0a0', '#f2c85a', '#3f8fb0'], { seed: 31, lead: '#1f4a50', lit: ['#fff4c0', '#ffe090'] })];
  for (const g of G) for (const t of [g.map, g.em]) { t.wrapS = t.wrapT = THREE.RepeatWrapping; }
  const glass = G.map(g => M({ map: g.map, emissive: 0xffffff, emissiveMap: g.em, emissiveIntensity: 0.42 }));
  const wall = blocks(512, 512, 6, 10, '#efe0c6', '#b79a88', '#fffaf0', { seed: 4, vary: 0.42 }); wall.wrapS = wall.wrapT = THREE.RepeatWrapping;
  return { glass, stone: M({ color: C.stone }), stoneV: M({ color: 0xffffff, vertexColors: true }), wall: M({ map: wall }), gold: new THREE.MeshPhongMaterial({ color: C.gold, specular: 0xffe6a8, shininess: 50, emissive: 0x4a2c08 }), dark: M({ color: '#4f4a68' }), G };
});
const uvScale = (g: THREE.BufferGeometry, u: number, v: number) => { const a = g.attributes.uv as THREE.BufferAttribute; for (let i = 0; i < a.count; i++) a.setXY(i, a.getX(i) * u, a.getY(i) * v); return g; };
/** a tower of the glass city; y0 = height of its foot */
export function tower(k: Kit, x: number, z: number, r: number, h: number, kind: number, pal: number, y0 = 0) {
  const m = cityMats(), gl = m.glass[pal % 4], n = [6, 4, 20, 8][kind % 4], ry = hash(x + z) * 0.6, seg = Math.max(2, Math.round(h / (r * 3.4))); let y = y0, R = r; const o = { cast: false, ry };
  for (let i = 0; i < seg; i++) { const hh = (h / seg) * (i ? 0.92 : 1.08), R2 = R * (kind % 4 === 1 ? 0.94 : 0.965); const g = uvScale(new THREE.CylinderGeometry(R2, R, hh, n, 1, true), Math.max(2, Math.round(R * 0.62)), hh / (R * 2.1)); k.mesh(g, gl, x, y + hh / 2, z, o); if (n < 12) for (let j = 0; j < n; j++) { const a = j / n * TAU + ry + (n === 4 ? 0 : 0); k.box(R * 0.13, hh, R * 0.13, m.stone, x + Math.sin(a) * R * 0.985, y + hh / 2, z + Math.cos(a) * R * 0.985, { cast: false, ry: a }); } y += hh; k.cyl(R2 * 1.1, R2 * 1.02, r * 0.16, m.stone, x, y + r * 0.08, z, n, o); k.cyl(R2 * 1.05, R2 * 1.05, r * 0.05, m.gold, x, y + r * 0.18, z, n, o); y += r * 0.2; R = R2 * (kind % 4 === 1 ? 0.8 : 0.9); }
  const g2 = m.glass[(pal + 1) % 4];
  if (kind % 4 === 0) { k.lathe([[R * 0.9, 0], [R * 1.12, R * 0.45], [R * 1.05, R * 0.95], [R * 0.6, R * 1.6], [R * 0.2, R * 2.1], [R * 0.06, R * 2.9], [0, R * 3.1]], g2, x, y, z, 14, o); k.ball(R * 0.13, m.gold, x, y + R * 3.1, z, o); }
  else if (kind % 4 === 1) { k.mesh(new THREE.ConeGeometry(R * 1.02, R * 4.2, n), g2, x, y + R * 2.1, z, o); k.cyl(R * 0.02, R * 0.06, R * 1.4, m.gold, x, y + R * 4.7, z, 6, o); }
  else if (kind % 4 === 2) { k.mesh(new THREE.SphereGeometry(R * 1.02, 20, 10, 0, TAU, 0, Math.PI / 2), g2, x, y, z, o); k.cyl(R * 0.26, R * 0.3, R * 0.6, m.stone, x, y + R * 1.2, z, 10, o); k.mesh(new THREE.ConeGeometry(R * 0.36, R * 0.9, 10), m.gold, x, y + R * 1.9, z, o); }
  else { for (let j = 0; j < 8; j++) { const a = j / 8 * TAU + ry; k.mesh(new THREE.ConeGeometry(R * 0.2, R * 1.1, 6), m.gold, x + Math.sin(a) * R * 0.86, y + R * 0.5, z + Math.cos(a) * R * 0.86, o); } k.mesh(new THREE.ConeGeometry(R * 0.78, R * 2.6, 8), g2, x, y + R * 1.3, z, o); }
}
/** banner of the Sovereign: closed eye in a stitched ring */
export const bannerTex = once(() => tex(256, 640, g => { const q = g.createLinearGradient(0, 0, 0, 640); q.addColorStop(0, '#5a3fae'); q.addColorStop(1, '#3b2780'); g.fillStyle = q; g.fillRect(0, 0, 256, 640); g.fillStyle = 'rgba(20,10,60,.28)'; for (let i = 0; i < 5; i++) g.fillRect(18 + i * 52, 0, 16, 640); g.strokeStyle = '#ffcf6a'; g.lineWidth = 9; g.strokeRect(12, -12, 232, 612); g.lineWidth = 11; g.beginPath(); g.arc(128, 230, 74, 0, TAU); g.stroke(); g.lineWidth = 7; for (let i = 0; i < 14; i++) { const a = i / 14 * TAU; g.beginPath(); g.moveTo(128 + Math.cos(a) * 60, 230 + Math.sin(a) * 60); g.lineTo(128 + Math.cos(a) * 90, 230 + Math.sin(a) * 90); g.stroke(); } g.lineWidth = 10; g.beginPath(); g.moveTo(84, 222); g.quadraticCurveTo(128, 262, 172, 222); g.stroke(); for (const s of [-24, 0, 24]) { g.beginPath(); g.moveTo(128 + s, 246 - Math.abs(s) * 0.2); g.lineTo(128 + s * 1.3, 266 - Math.abs(s) * 0.2); g.stroke(); } }));
export function banner(k: Kit, x: number, y: number, z: number, w: number, h: number, ry = 0) { const geo = new THREE.PlaneGeometry(w, h, 6, 14); geo.translate(0, -h / 2, 0); const m = k.mesh(geo, new THREE.MeshLambertMaterial({ map: bannerTex(), side: THREE.DoubleSide, emissive: 0x3a2a7a, emissiveIntensity: 0.35 }), x, y, z, { ry, cast: false }); m.userData.wave = geo.attributes.position.array.slice(); return m; }
export function wave(m: THREE.Mesh, t: number, k = 1) { const p = m.geometry.attributes.position as THREE.BufferAttribute, b = m.userData.wave as Float32Array; for (let i = 0; i < p.count; i++) { const y = -b[i * 3 + 1]; p.setZ(i, Math.sin(t * 2.1 - y * 1.1 + b[i * 3] * 0.8 + m.position.x) * 0.05 * y * k); } p.needsUpdate = true; }
export { grade, uvScale };
