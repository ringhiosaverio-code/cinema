import * as THREE from 'three';
import { hash, TAU } from '../../../engine/core/math';
import { blocks, cloudTex, Kit, skyDome, stained, sunLight, tex } from '../../../engine/stage/kit';
import type { WorldFactory } from '../../../engine/stage/painter';
import { banner, C, cityMats, daySky, tower, wave } from './common';

/** VETRATA from above: the roofs where Nico runs, the cable over the void, the belfry where the thieves stop to breathe */
export const CABLE = { x0: 18, x1: 46, y0: 12.4, y1: 14.4, sag: 1.5 };
export const cableY = (x: number) => { const u = (x - CABLE.x0) / (CABLE.x1 - CABLE.x0); return CABLE.y0 + (CABLE.y1 - CABLE.y0) * u - CABLE.sag * 4 * u * (1 - u); };
export const BELFRY = { x: -60, y: 26, z: 0 };
export const cityRoof = (x: number, z: number) => Math.abs(x - BELFRY.x) < 6 && Math.abs(z) < 6 ? BELFRY.y : x < 2 && x > -26 ? 12 : x > 5.4 && x < 18.4 ? 11.2 : x > 45.6 && x < 54 ? 14.4 : 0;

export const city: WorldFactory = () => {
  const scene = new THREE.Scene(), front = new THREE.Scene(), haze = '#ffe0b6'; scene.fog = new THREE.FogExp2(haze, 0.0058); scene.background = new THREE.Color(haze); scene.add(skyDome(daySky(haze)));
  scene.add(new THREE.HemisphereLight('#eaf0ff', '#ffd2b4', 2.1)); const sun = sunLight(scene, '#ffe2b0', 2.7, -142, 36, [2, 11, 0], 26); const front2 = new THREE.DirectionalLight('#fff0e2', 1.15); front2.position.set(20, 30, 60); scene.add(front2);
  const k = new Kit(scene), m = cityMats(), waves: THREE.Mesh[] = [];
  // plaza far below
  const pave = blocks(512, 512, 8, 8, '#e8d2b2', '#b08f84', '#fff2d8', { seed: 9, offset: false, rep: [26, 26] }); k.floor(420, 420, new THREE.MeshLambertMaterial({ map: pave }), 0, 0, 0); for (const r of [9, 14, 20]) k.mesh(new THREE.RingGeometry(r, r + 0.7, 64), m.gold, 32, 0.05, 0, { rx: -Math.PI / 2, cast: false });
  // towers: near rows behind the roofs, then a ring of haze
  let n = 0; const free = (x: number, z: number, r: number) => !(z > -11 - r && z < 26 + r && x > -34 - r && x < 80 + r) && !(Math.hypot(x - BELFRY.x, z - BELFRY.z) < 13 + r);
  const spots: [number, number, number, number][] = [[-27, -20, 4.2, 26], [3, -24, 4.6, 24], [36, -22, 4.4, 27], [66, -26, 5, 34], [-12, -44, 6, 40], [18, -50, 7, 52], [50, -48, 6.4, 44], [82, -40, 6, 46], [-40, -40, 6, 44], [-79, -18, 5, 44], [-50, -34, 5, 36], [-66, -42, 7, 50], [-84, 10, 5, 42], [-42, 22, 4.6, 36], [-66, 26, 5, 40]]; for (const [x, z, r, h] of spots) tower(k, x, z, r, h, n, n++);
  for (let i = 0; i < 74; i++) { const a = i * 2.399, R = 62 + i * 1.8, x = Math.cos(a) * R + 2, z = Math.sin(a) * R - 6, r = 4 + hash(i * 3) * 4.4; if (free(x, z, r)) tower(k, x, z, r, 18 + hash(i * 7) * 34, i, n++); }
  // low glass roofs filling the streets
  for (let i = 0; i < 46; i++) { const x = -90 + hash(i * 3.1) * 200, z = -12 - hash(i * 5.7) * 46, w = 5 + hash(i) * 6; if (z > -13 && x > -30 && x < 60) continue; const h = 6 + hash(i * 9) * 6; k.box(w, h, w, m.wall, x, h / 2, z, { cast: false, ry: hash(i) }); k.mesh(new THREE.ConeGeometry(w * 0.76, w * 0.5, 4), m.glass[i % 4], x, h + w * 0.25, z, { cast: false, ry: hash(i) + Math.PI / 4 }); }

  // --- roof A: terrace with washing lines
  const wallTex = blocks(512, 512, 7, 9, '#f3dcbc', '#b98f80', '#fff6e2', { seed: 14, rep: [4, 1.6] }), wallM = new THREE.MeshLambertMaterial({ map: wallTex }), tile = new THREE.MeshLambertMaterial({ map: blocks(512, 512, 6, 6, '#f0c89a', '#b9785e', '#ffe9c4', { seed: 6, offset: true, rep: [7, 3], vary: 0.6 }) });
  k.box(28, 12, 9, wallM, -12, 6, 0); k.floor(28, 9, tile, -12, 12.01, 0); for (const z of [-4.4]) { k.box(28.4, 0.75, 0.35, m.stone, -12, 12.36, z); k.box(28.6, 0.12, 0.5, m.gold, -12, 12.78, z); } k.box(0.5, 0.35, 9, m.stone, 1.9, 12.17, 0);
  for (const [x, z, h] of [[-21, -3, 2.4], [-13.5, -3.4, 3], [-4.6, -3.2, 2.2]]) { k.box(1.1, h, 0.9, wallM, x, 12 + h / 2, z); k.box(1.4, 0.2, 1.2, m.stone, x, 12 + h, z); for (const d of [-0.28, 0.28]) k.cyl(0.13, 0.17, 0.6, m.dark, x + d, 12.4 + h, z, 10); }
  const cloth = ['#f2705a', '#fff0d0', '#3fb8b0', '#f7b84a', '#7a8fe8', '#ffd9e0', '#e85a86']; const line = (x0: number, x1: number, z: number, y: number, s: number) => { k.cyl(0.05, 0.06, y - 12, m.dark, x0, 12 + (y - 12) / 2, z, 8); k.cyl(0.05, 0.06, y - 12, m.dark, x1, 12 + (y - 12) / 2, z, 8); k.tube([[x0, y, z], [(x0 + x1) / 2, y - 0.14, z], [x1, y, z]], 0.02, m.dark, 12); for (let i = 0; i < (x1 - x0) / 1.05 - 1; i++) { const w = 0.7 + hash(i + s) * 0.35, h = 0.9 + hash(i * 3 + s) * 0.75, g = new THREE.PlaneGeometry(w, h, 4, 8); g.translate(0, -h / 2, 0); const q = k.mesh(g, new THREE.MeshLambertMaterial({ color: cloth[(i * 3 + s) % 7], side: THREE.DoubleSide }), x0 + 0.8 + i * 1.05, y - 0.08, z); q.userData.wave = g.attributes.position.array.slice(); waves.push(q); } };
  line(-19, -9.5, -1.7, 14.3, 1); line(-10.5, -2, -2.6, 14.6, 4);
  // potted glass flowers and boxes
  for (let i = 0; i < 9; i++) { const x = -24 + i * 3, z = -3.6 + (i % 3) * 0.3; k.cyl(0.24, 0.17, 0.36, new THREE.MeshLambertMaterial({ color: '#d8765a' }), x, 12.18, z, 10); for (let j = 0; j < 5; j++) k.mesh(new THREE.OctahedronGeometry(0.13), new THREE.MeshLambertMaterial({ color: cloth[(i + j) % 7], emissive: cloth[(i + j) % 7], emissiveIntensity: 0.3 }), x + (hash(j + i) - 0.5) * 0.4, 12.5 + hash(j * 3 + i) * 0.35, z + (hash(j * 5) - 0.5) * 0.3); }

  // --- roof B: the greenhouse, ribs and stained panes
  k.box(12.8, 10.6, 9, new THREE.MeshLambertMaterial({ map: blocks(512, 512, 7, 9, '#e8d4d0', '#9f8098', '#fff4ea', { seed: 24, rep: [2.4, 1.5] }) }), 12, 5.3, 0); const gs = stained(['#48c4bc', '#7fe0d2', '#3a9fd0', '#f7cf6a', '#f0886a', '#a8ecd8'], { seed: 41, cols: 8, rows: 6, w: 768, h: 512, lead: '#24506a', litK: 0.22, lw: 6 }); k.box(12.8, 0.6, 9, m.stone, 12, 10.9, 0); k.floor(12.4, 8.6, new THREE.MeshLambertMaterial({ map: gs.map, emissive: 0xffffff, emissiveMap: gs.em, emissiveIntensity: 0.6 }), 12, 11.215, 0); for (let i = 0; i <= 5; i++) k.box(0.16, 0.14, 8.8, m.gold, 5.8 + i * 2.48, 11.24, 0); k.box(13, 0.9, 0.3, m.stone, 12, 11.6, -4.4); k.box(13.2, 0.12, 0.45, m.gold, 12, 12.1, -4.4);
  for (let i = 0; i < 4; i++) { const x = 7.4 + i * 3.1; k.cyl(0.1, 0.1, 1.9, m.gold, x, 12.6, -4.3, 8); k.ball(0.3, Kit.glowing('#fff0b8', 1.1), x, 13.7, -4.3, { cast: false }); }

  // --- cable, end pylons, tower C
  const cp: [number, number, number][] = Array.from({ length: 25 }, (_, i) => { const x = CABLE.x0 + (CABLE.x1 - CABLE.x0) * i / 24; return [x, cableY(x), 0]; }); k.tube(cp, 0.045, m.dark, 90);
  k.box(0.3, 1.5, 0.3, m.gold, 18.1, 11.9, 0); k.box(9, 14.4, 10, wallM, 50.2, 7.2, 0); k.floor(9, 10, tile, 50.2, 14.41, 0); k.box(9.4, 0.7, 0.35, m.stone, 50.2, 14.75, -4.8); k.box(0.3, 1.4, 0.3, m.gold, 45.9, 15, 0);
  const tri = new THREE.BufferGeometry(); tri.setAttribute('position', new THREE.Float32BufferAttribute([-0.24, 0, 0, 0.24, 0, 0, 0, -0.62, 0], 3)); tri.computeVertexNormals(); const string = (a: [number, number, number], b: [number, number, number], sag: number, N: number) => { const p = (u: number): [number, number, number] => [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - sag * 4 * u * (1 - u), a[2] + (b[2] - a[2]) * u]; k.tube(Array.from({ length: 13 }, (_, i) => p(i / 12)), 0.02, m.dark, 24); for (let i = 1; i < N; i++) { const q = p(i / N); k.mesh(tri, new THREE.MeshBasicMaterial({ color: cloth[i % 7], side: THREE.DoubleSide }), ...q, { cast: false }); } };
  string([-26, 17, -9], [4, 16, -9.5], 1.6, 30); string([20, 20, -12], [58, 19, -11], 2.6, 36);
  for (const [x, y, z, w, h] of [[-8, 31, -15.6, 3.4, 9], [33, 27, -14.2, 3, 8.5], [6, 23, -13.6, 2.6, 7], [47, 38, -18.6, 4, 11]]) { const b = banner(k, x, y, z, w, h); waves.push(b); }
  // trams on their lines
  const trams = [0, 1].map(i => { const q = k.group(); q.box(5.4, 1.7, 1.9, new THREE.MeshLambertMaterial({ color: '#fff4de' }), 0, 0, 0, { cast: false }); q.box(5, 0.8, 1.95, Kit.glowing('#ffe6a4'), 0, 0.2, 0, { cast: false }); for (let j = 0; j < 5; j++) q.box(0.1, 0.84, 2, m.dark, -2.2 + j * 1.1, 0.2, 0, { cast: false }); q.box(5.44, 0.22, 1.96, new THREE.MeshLambertMaterial({ color: i ? '#e85a5a' : '#2fb0a8' }), 0, -0.62, 0, { cast: false }); q.box(0.1, 1.3, 0.1, m.dark, 0, 1.4, 0, { cast: false }); k.tube([[-120, 26 + i * 5, -13 - i * 24], [0, 22 + i * 5, -13 - i * 24], [120, 26 + i * 5, -13 - i * 24]], 0.05, m.dark, 60); return q.g; });

  // --- belfry: rose window, columns, balustrade, bell
  const B = k.group(BELFRY.x, BELFRY.y, BELFRY.z), warm = new THREE.MeshLambertMaterial({ map: blocks(512, 512, 5, 6, '#f6e0c0', '#c09a86', '#fffaf0', { seed: 34, rep: [2, 1.4] }) });
  B.cyl(6.2, 5.4, 26, warm, 0, -13.1, 0, 8, { ry: Math.PI / 8 }); B.mesh(new THREE.CylinderGeometry(6.4, 6.4, 0.3, 8), m.stone, 0, -0.16, 0, { ry: Math.PI / 8 }); B.mesh(new THREE.CircleGeometry(6.1, 8), new THREE.MeshLambertMaterial({ map: blocks(512, 512, 6, 6, '#f2cfa0', '#b98068', '#fff0cc', { seed: 16, rep: [1, 1] }) }), 0, 0.005, 0, { rx: -Math.PI / 2, ry: 0, cast: false });
  const rose = tex(512, 512, g => { g.fillStyle = '#2a2150'; g.fillRect(0, 0, 512, 512); g.translate(256, 256); const cs = ['#ffcf5a', '#ff8a5a', '#e8507a', '#7a5ae0', '#3fa8e8', '#3fd0b8']; for (let r = 5; r >= 1; r--) for (let i = 0; i < r * 6; i++) { const a0 = i / (r * 6) * TAU, a1 = (i + 1) / (r * 6) * TAU, r0 = (r - 1) * 48 + 14, r1 = r * 48 + 8; g.beginPath(); g.arc(0, 0, r1, a0 + 0.02, a1 - 0.02); g.arc(0, 0, r0, a1 - 0.03, a0 + 0.03, true); g.closePath(); const q = g.createRadialGradient(0, 0, r0, 0, 0, r1); const c = cs[(i * (r % 2 ? 1 : 5) + r) % 6]; q.addColorStop(0, '#fff6d8'); q.addColorStop(0.35, c); q.addColorStop(1, c); g.fillStyle = q; g.fill(); } g.fillStyle = '#fff2c0'; g.beginPath(); g.arc(0, 0, 13, 0, TAU); g.fill(); });
  B.box(7.6, 6.4, 0.6, warm, 0, 3.2, -4.9); B.mesh(new THREE.CircleGeometry(2.15, 48), Kit.glowing('#ffffff', 1.05, { map: rose }), 0, 3.15, -4.58, { cast: false }); B.mesh(new THREE.TorusGeometry(2.24, 0.16, 10, 48), m.gold, 0, 3.15, -4.56); for (const s of [-1, 1]) { B.cyl(0.32, 0.36, 5.8, m.stone, s * 4.4, 2.9, -3.6, 14); B.cyl(0.3, 0.34, 5.8, m.stone, s * 5.3, 2.9, 1.4, 14); B.cyl(0.46, 0.34, 0.4, m.gold, s * 4.4, 5.9, -3.6, 14); B.cyl(0.46, 0.34, 0.4, m.gold, s * 5.3, 5.9, 1.4, 14); }
  B.mesh(new THREE.CylinderGeometry(6.5, 6.6, 0.5, 8), m.stone, 0, 6.35, 0, { ry: Math.PI / 8 }); B.mesh(new THREE.ConeGeometry(6.3, 5.5, 8), m.glass[2], 0, 9.3, 0, { ry: Math.PI / 8 }); B.lathe([[0.02, 1.2], [0.3, 1.16], [0.5, 0.8], [0.6, 0.2], [0.86, -0.1], [0.9, -0.16]], m.gold, 0, 5, -1.2, 24); B.cyl(0.05, 0.05, 0.6, m.dark, 0, 6.1, -1.2, 8);
  const rail = (x0: number, z0: number, x1: number, z1: number) => { const L = Math.hypot(x1 - x0, z1 - z0), a = Math.atan2(x1 - x0, z1 - z0), N = Math.round(L / 0.42); B.box(0.26, 0.14, L, m.stone, (x0 + x1) / 2, 0.98, (z0 + z1) / 2, { ry: a }); for (let i = 0; i <= N; i++) B.lathe([[0.05, 0], [0.09, 0.1], [0.045, 0.3], [0.085, 0.55], [0.045, 0.8], [0.08, 0.92]], m.stone, x0 + (x1 - x0) * i / N, 0, z0 + (z1 - z0) * i / N, 8); }; rail(-5.4, 1.8, -5.4, -3); rail(5.4, 1.8, 5.4, -3); rail(-5.2, 2.2, -2.4, 5.1); rail(5.2, 2.2, 2.4, 5.1);

  // clouds drifting between the towers
  const clouds = Array.from({ length: 9 }, (_, i) => { const s = 26 + hash(i) * 26, q = k.plane(s, s * 0.5, new THREE.MeshBasicMaterial({ map: cloudTex(i, '#fffdf2', '#ffe6c8', '#f3bfa8'), transparent: true, depthWrite: false, fog: false, opacity: 0.95 }), -120 + i * 30, 24 + hash(i * 3) * 26, -90 - hash(i * 5) * 50, { get: false }); return q; });
  // blurred things passing close to the camera
  const F = new Kit(front), sil = (c: string) => new THREE.MeshBasicMaterial({ color: c }); for (let i = 0; i < 8; i++) { const x = -23 + i * 5.6 + hash(i) * 2; if (i % 3 === 0) { F.box(0.8, 5, 0.6, sil('#6a4658'), x, 11.2, 4.7); F.box(1.1, 0.25, 0.8, sil('#8a5a60'), x, 13.7, 4.7); } else F.plane(0.9, 1.4, sil(['#c8483f', '#2f8a86', '#d8963a'][i % 3]), x, 14.9, 4.4, { ry: 0.3 }); }
  void sun;
  return { scene, front, look: { exposure: 0.92, bloom: [0.22, 0.95, 0.6] }, ground: cityRoof, light: () => ({ az: -142, el: 36, key: '#fff6e4', amb: '#a392cf', rim: '#fff0c0', rimK: 0.75, soft: 0.16, shadow: 0.34 }),
    update(t) { waves.forEach(w => wave(w, t)); trams.forEach((g, i) => { const u = ((t * (i ? -5 : 6) + 60 + i * 50) % 240 + 240) % 240 - 120; g.position.set(u, 22 + i * 5 + 4 * (u / 120) ** 2 - 2.1, -13 - i * 24); }); clouds.forEach((c, i) => { c.position.x = ((-120 + i * 30 + t * 0.8 + 150) % 300) - 150; }); } };
};
void C;
