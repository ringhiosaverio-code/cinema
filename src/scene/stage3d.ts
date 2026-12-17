import * as THREE from 'three';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js';
import { hash, TAU } from '../core/math';
import type { Cam } from './camera';
import type { RenderOpts, Set3D } from './set3d';

/**
 * Multi-preset 3D stage: laboratory, arena, borderland, council hall, ruins, desert, camp.
 * Coordinates as everywhere: x right, y up, Z forward (three-z = −Z); a person ≈ 3.7 units. Characters stand around Z = 58.
 * Every preset is a THREE.Group toggled by `preset`; lights/fog/background are switched with it. Fully deterministic in t.
 */
export const FIGHT_HITS = [8, 12.6, 16.6];      // arena: moments at which each glass creature is struck (shared with the scene's acting)

function canvasTex(w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, repeat?: [number, number], srgb = true) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')!);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  if (repeat) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat); }
  return t;
}
const glowTex = () => canvasTex(64, 64, g => { const r = g.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.25, 'rgba(255,255,255,.55)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 64, 64); });
const noiseTex = (base: string, a: string, b: string, rep: [number, number], n = 3000, line?: string) => canvasTex(256, 256, g => {
  g.fillStyle = base; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < n; i++) { g.fillStyle = hash(i * 1.7) > 0.5 ? a : b; g.globalAlpha = 0.06 + hash(i * 3.1) * 0.16; g.fillRect(hash(i * 5.3) * 256, hash(i * 7.1) * 256, 1 + hash(i) * 4, 1 + hash(i + 3) * 4); }
  g.globalAlpha = 1;
  if (line) { g.strokeStyle = line; g.lineWidth = 2; for (let i = 0; i <= 4; i++) { g.beginPath(); g.moveTo(0, i * 64); g.lineTo(256, i * 64); g.moveTo(i * 64, 0); g.lineTo(i * 64, 256); g.stroke(); } }
}, rep);
const skyGrad = (stops: [number, string][]) => canvasTex(8, 256, g => { const gr = g.createLinearGradient(0, 0, 0, 256); stops.forEach(([o, c]) => gr.addColorStop(o, c)); g.fillStyle = gr; g.fillRect(0, 0, 8, 256); });

type Cfg = { bg: number; fog: [number, number]; hemi: [number, number, number]; key: [number, number, number, number, number]; fill?: [number, number, number, number, number, number]; exposure: number; bloom: [number, number] };
interface Preset { group: THREE.Group; cfg: Cfg; update?: (t: number, lit: number, fx: number) => void }

export class Stage3D implements Set3D {
  renderer: THREE.WebGLRenderer; scene = new THREE.Scene(); camera = new THREE.PerspectiveCamera(50, 16 / 9, 0.1, 1200);
  composer: EffectComposer; bloom: UnrealBloomPass;
  private hemi = new THREE.HemisphereLight(0xffffff, 0x222222, 1); private key = new THREE.DirectionalLight(0xffffff, 1); private fillL = new THREE.PointLight(0xffffff, 0, 60, 1.6);
  private presets = new Map<string, Preset>(); private cur = ''; private W = 1; private H = 1;
  private dust: THREE.Points;
  private tmp = new THREE.Object3D();

  constructor(public canvas: HTMLCanvasElement, names: string[]) {
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.scene.add(this.hemi, this.key, this.key.target, this.fillL);
    const dg = new THREE.BufferGeometry(); dg.setAttribute('position', new THREE.BufferAttribute(new Float32Array(240 * 3), 3));
    this.dust = new THREE.Points(dg, new THREE.PointsMaterial({ map: glowTex(), size: 0.22, color: 0xffe8c8, transparent: true, opacity: 0.35, depthWrite: false, blending: THREE.AdditiveBlending })); this.dust.frustumCulled = false; this.scene.add(this.dust);
    for (const n of names) this.add(n);
    this.composer = new EffectComposer(this.renderer);
    this.composer.addPass(new RenderPass(this.scene, this.camera));
    this.bloom = new UnrealBloomPass(new THREE.Vector2(512, 288), 0.4, 0.8, 0.85);
    this.composer.addPass(this.bloom); this.composer.addPass(new OutputPass());
    this.use(names[0]);
  }
  resize(W: number, H: number, dpr: number) {
    this.W = W; this.H = H; this.renderer.setPixelRatio(dpr); this.renderer.setSize(W, H, false);
    this.composer.setPixelRatio(dpr); this.composer.setSize(W, H); this.camera.aspect = W / H; this.camera.updateProjectionMatrix();
  }
  private M(color: number, o: THREE.MeshStandardMaterialParameters = {}) { return new THREE.MeshStandardMaterial({ color, roughness: 0.75, metalness: 0.05, ...o }); }
  private add(name: string) {
    const p = (this as any)['p_' + name]?.() as Preset | undefined; if (!p) throw new Error('preset ' + name);
    p.group.visible = false; this.scene.add(p.group); this.presets.set(name, p);
  }
  private use(name: string) {
    if (name === this.cur || !this.presets.has(name)) return;
    this.cur = name; const p = this.presets.get(name)!;
    this.presets.forEach((q, k) => (q.group.visible = k === name));
    const c = p.cfg; this.scene.background = new THREE.Color(c.bg); this.scene.fog = new THREE.FogExp2(c.fog[0], c.fog[1]);
    this.hemi.color.set(c.hemi[0]); this.hemi.groundColor.set(c.hemi[1]); this.hemi.intensity = c.hemi[2];
    this.key.color.set(c.key[0]); this.key.intensity = c.key[1]; this.key.position.set(c.key[2], c.key[3], -c.key[4]); this.key.target.position.set(0, 0, -58);
    if (c.fill) { this.fillL.color.set(c.fill[0]); this.fillL.intensity = c.fill[1]; this.fillL.position.set(c.fill[2], c.fill[3], -c.fill[4]); this.fillL.distance = c.fill[5]; } else this.fillL.intensity = 0;
    this.renderer.toneMappingExposure = c.exposure; this.bloom.strength = c.bloom[0]; this.bloom.threshold = c.bloom[1];
  }

  // ------------------------------------------------------------------ helpers
  private box(g: THREE.Object3D, w: number, h: number, d: number, m: THREE.Material, x: number, y: number, Z: number) { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(x, y, -Z); g.add(o); return o; }
  private cyl(g: THREE.Object3D, rt: number, rb: number, h: number, m: THREE.Material, x: number, y: number, Z: number, seg = 16) { const o = new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), m); o.position.set(x, y, -Z); g.add(o); return o; }
  private floor(g: THREE.Object3D, w: number, d: number, m: THREE.Material, Zc: number) { const o = new THREE.Mesh(new THREE.PlaneGeometry(w, d), m); o.rotation.x = -Math.PI / 2; o.position.set(0, 0, -Zc); g.add(o); return o; }
  private sky(g: THREE.Group, stops: [number, string][]) { const m = new THREE.Mesh(new THREE.SphereGeometry(900, 32, 16), new THREE.MeshBasicMaterial({ map: skyGrad(stops), side: THREE.BackSide, fog: false })); g.add(m); return m; }

  // ------------------------------------------------------------------ 1. LABORATORIO SOTTERRANEO (Casa delle Eco)
  private p_lab(): Preset {
    const g = new THREE.Group();
    const stone = this.M(0xffffff, { map: noiseTex('#5e7886', '#b8ccd4', '#2a3a44', [5, 3], 3500, 'rgba(0,0,0,.35)'), roughness: 0.85 });
    this.floor(g, 44, 44, this.M(0xffffff, { map: noiseTex('#8a6648', '#c49a6c', '#4a3220', [6, 6], 3000, 'rgba(0,0,0,.4)'), roughness: 0.6 }), 58);
    this.box(g, 44, 14, 1, stone, 0, 7, 76); this.box(g, 1, 14, 44, stone, -16, 7, 58); this.box(g, 1, 14, 44, stone, 16, 7, 58);
    const ceil = this.floor(g, 44, 44, this.M(0x141a20), 58); ceil.rotation.x = Math.PI / 2; ceil.position.y = 13;
    const wood = this.M(0x5a3a22, { roughness: 0.7 });
    for (const Z of [44, 56, 68]) { this.box(g, 33, 0.9, 0.9, wood, 0, 11.6, Z); for (const sx of [-1, 1]) this.box(g, 0.9, 12, 0.9, wood, sx * 15, 6, Z); }
    // map of the Junctures on the back wall
    const mapTex = canvasTex(1024, 512, c => {
      c.fillStyle = '#1e4254'; c.fillRect(0, 0, 1024, 512);
      const nodes = Array.from({ length: 34 }, (_, i) => [60 + hash(i * 3.7) * 904, 40 + hash(i * 5.3) * 432] as [number, number]);
      c.strokeStyle = 'rgba(255,190,110,.55)'; c.lineWidth = 2;
      nodes.forEach((a, i) => { const b = nodes[(i * 7 + 3) % nodes.length], d = nodes[(i * 5 + 1) % nodes.length]; c.beginPath(); c.moveTo(a[0], a[1]); c.lineTo(b[0], b[1]); c.moveTo(a[0], a[1]); c.lineTo(d[0], d[1]); c.stroke(); });
      nodes.forEach((a, i) => { c.fillStyle = i % 5 === 0 ? '#ffd98a' : '#9fe8e0'; c.beginPath(); c.arc(a[0], a[1], i % 5 === 0 ? 7 : 4, 0, TAU); c.fill(); });
      c.strokeStyle = 'rgba(255,255,255,.12)'; for (let i = 0; i < 16; i++) { c.beginPath(); c.moveTo(i * 64, 0); c.lineTo(i * 64, 512); c.stroke(); }
    });
    const map = new THREE.Mesh(new THREE.PlaneGeometry(21, 10.5), new THREE.MeshBasicMaterial({ map: mapTex, color: 0xffffff })); map.position.set(-2, 7, -75.4); g.add(map);
    const fr = this.box(g, 22, 11.4, 0.4, wood, -2, 7, 75.7); fr.position.z = -75.7;
    // pulsating wall light
    const ripple = canvasTex(256, 256, c => { c.fillStyle = '#000'; c.fillRect(0, 0, 256, 256); for (let r = 20; r < 128; r += 16) { c.strokeStyle = `rgba(255,190,100,${1 - r / 140})`; c.lineWidth = 4; c.beginPath(); c.arc(128, 128, r, 0, TAU); c.stroke(); } });
    const pm = new THREE.MeshBasicMaterial({ map: ripple, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, opacity: 0.2 });
    const pulse = new THREE.Mesh(new THREE.PlaneGeometry(8, 8), pm); pulse.position.set(10, 6.5, -75.2); g.add(pulse);
    // work table with glass tubes and the portable tuning fork (the Resonator)
    this.box(g, 18, 1.3, 4, wood, -2, 0.65, 68.5);
    const paper = this.M(0xe8dcc0, { roughness: 0.9 }); for (let i = 0; i < 4; i++) { const p = this.box(g, 3.2, 0.05, 2.4, paper, -8 + i * 3.4, 1.35, 68.4 + (i % 2) * 0.3); p.rotation.y = (hash(i) - 0.5) * 0.4; }
    const liquid = [0x41e0d4, 0xffb347, 0x9a6cff, 0x41e0d4, 0xff6a7a]; const tubeMats: THREE.MeshStandardMaterial[] = [];
    liquid.forEach((c, i) => { const m = this.M(c, { emissive: c, emissiveIntensity: 0.8, transparent: true, opacity: 0.85, roughness: 0.2 }); tubeMats.push(m); this.cyl(g, 0.38, 0.38, 2.4, m, -6.4 + i * 1.2, 2.5, 69.4); this.cyl(g, 0.44, 0.44, 0.15, this.M(0x888c98, { metalness: 1, roughness: 0.3 }), -6.4 + i * 1.2, 3.75, 69.4); });
    const forkMat = this.M(0xe8c070, { metalness: 1, roughness: 0.25, emissive: 0xff9a40, emissiveIntensity: 0.3 });
    const fork = new THREE.Group(); fork.position.set(4.2, 1.3, -68.2);
    this.cyl(fork, 0.09, 0.09, 1.2, forkMat, 0, 0.6, 0); for (const sx of [-1, 1]) this.box(fork, 0.1, 1.9, 0.1, forkMat, sx * 0.22, 2.0, 0);
    fork.rotation.z = -0.25; g.add(fork);
    // shelves with books, hanging lamps, doorway
    const books = [0x9a4a3a, 0x3a6a7a, 0xc89a54, 0x5a4a7a, 0x4a7a5a];
    for (let s = 0; s < 4; s++) { this.box(g, 0.8, 0.15, 12, wood, -15.2, 2 + s * 2.4, 56); for (let b = 0; b < 22; b++) this.box(g, 0.6, 1.5 + hash(b + s * 9) * 0.5, 0.35, this.M(books[(b + s) % 5]), -15.1, 2.85 + s * 2.4, 50.4 + b * 0.5); }
    const lamps: THREE.PointLight[] = [];
    for (const [x, Z] of [[-8, 56], [6, 56], [-2, 66]] as [number, number][]) {
      this.cyl(g, 0.08, 0.08, 3, wood, x, 10, Z, 6); const sh = new THREE.Mesh(new THREE.ConeGeometry(1.1, 0.9, 16, 1, true), this.M(0xc89a54, { metalness: 0.8, roughness: 0.4, side: THREE.DoubleSide })); sh.position.set(x, 8.3, -Z); g.add(sh);
      const glow = new THREE.Mesh(new THREE.SphereGeometry(0.32, 12, 8), new THREE.MeshBasicMaterial({ color: 0xffd9a0 })); glow.position.set(x, 8.1, -Z); g.add(glow);
      const l = new THREE.PointLight(0xffb870, 40, 26, 1.7); l.position.set(x, 7.8, -Z); g.add(l); lamps.push(l);
    }
    for (const sz of [-1, 1]) this.box(g, 0.6, 8.6, 0.6, wood, 15.4, 4.3, 54 + sz * 2.4); this.box(g, 0.6, 0.6, 6, wood, 15.4, 8.6, 54);
    const door = new THREE.Mesh(new THREE.PlaneGeometry(4.2, 8), new THREE.MeshBasicMaterial({ color: 0xffd9a8 })); door.rotation.y = -Math.PI / 2; door.position.set(15.6, 4, -54); g.add(door);
    return { group: g, cfg: { bg: 0x05080c, fog: [0x0b1218, 0.012], hemi: [0x6a8aa0, 0x2a1a10, 0.35], key: [0xffc890, 0.35, 8, 14, 40], exposure: 0.95, bloom: [0.45, 0.8] }, update: (t, lit, fx) => {
      pm.opacity = 0.12 + 0.88 * fx * (0.8 + 0.2 * Math.sin(t * 30)); pulse.scale.setScalar(1 + fx * 0.25);
      lamps.forEach((l, i) => { l.intensity = 34 + 6 * Math.sin(t * 1.3 + i * 2) + fx * 10; });
      tubeMats.forEach((m, i) => { m.emissiveIntensity = 0.6 + 0.35 * Math.sin(t * 1.1 + i) + fx * 0.8; });
      forkMat.emissiveIntensity = 0.25 + fx * 2.6; fork.rotation.z = -0.25 + Math.sin(t * 80) * 0.012 * fx;
    } };
  }

  // ------------------------------------------------------------------ 2. ARENA DEL SOLE ROSSO
  private p_arena(): Preset {
    const g = new THREE.Group(); const R = 24, CZ = 64;
    this.sky(g, [[0, '#3b2a52'], [0.35, '#c85a4a'], [0.5, '#ffb070'], [1, '#c9803a']]);
    const sand = this.floor(g, 140, 140, this.M(0xffffff, { map: noiseTex('#b5603a', '#e8a070', '#6a2e1a', [8, 8], 5000), roughness: 1 }), CZ);
    void sand;
    const wallM = this.M(0xffffff, { map: noiseTex('#8a5a44', '#d8a888', '#4a2a1e', [10, 1], 2500, 'rgba(30,10,0,.45)'), roughness: 0.9, side: THREE.DoubleSide });
    const wall = new THREE.Mesh(new THREE.CylinderGeometry(R, R, 5.5, 72, 1, true), wallM); wall.position.set(0, 2.75, -CZ); g.add(wall);
    const tierM = this.M(0xc8886a, { roughness: 0.9, side: THREE.DoubleSide }), riseM = this.M(0x9a6048, { roughness: 0.9, side: THREE.DoubleSide });
    const seats: THREE.Matrix4[] = [];
    for (let i = 0; i < 7; i++) {
      const r0 = R + i * 2.8, h = 5.5 + i * 2.3;
      const rise = new THREE.Mesh(new THREE.CylinderGeometry(r0 + 2.8, r0 + 2.8, 2.3, 72, 1, true), riseM); rise.position.set(0, h - 1.15 + 2.3, -CZ); rise.position.y = h + 1.15; g.add(rise);
      const top = new THREE.Mesh(new THREE.RingGeometry(r0, r0 + 2.8, 72), tierM); top.rotation.x = -Math.PI / 2; top.position.set(0, h, -CZ); g.add(top);
      for (let a = 0; a < 90; a++) { const ang = (a / 90) * TAU; if (hash(a * 3 + i * 17) < 0.12) continue; const rr = r0 + 1.4 + (hash(a + i) - 0.5) * 0.8; const m = new THREE.Matrix4().makeTranslation(Math.sin(ang) * rr, h + 1.0, -CZ - Math.cos(ang) * rr); seats.push(m); }
    }
    const pal = [0xa04a3a, 0x3a5a7a, 0xc89a54, 0x6a4a7a, 0x5a7a4a, 0xd8c8a8, 0x8a8a96];
    const bodies = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.42, 0.55, 1.6, 7), this.M(0xffffff, { roughness: 0.9 }), seats.length);
    const heads = new THREE.InstancedMesh(new THREE.SphereGeometry(0.4, 8, 6), this.M(0xffffff, { roughness: 0.8 }), seats.length);
    const skins = [0xf0cfae, 0xd9a577, 0xa8714b, 0x7a4b2e];
    seats.forEach((m, i) => { bodies.setMatrixAt(i, m); bodies.setColorAt(i, new THREE.Color(pal[i % pal.length])); heads.setMatrixAt(i, m); heads.setColorAt(i, new THREE.Color(skins[i % 4])); });
    g.add(bodies, heads);
    const base = seats.map(m => new THREE.Vector3().setFromMatrixPosition(m));
    // royal box with canopy
    const stoneM = this.M(0xb88a6a); this.box(g, 9, 3, 4, stoneM, 0, 7, CZ + R + 4.4); this.box(g, 9.6, 0.5, 4.6, this.M(0x7a2a24), 0, 8.8, CZ + R + 4.4);
    for (const sx of [-1, 1]) this.cyl(g, 0.2, 0.2, 6, this.M(0xc89a54, { metalness: 0.8 }), sx * 4.4, 11.6, CZ + R + 3, 8);
    const canopy = this.box(g, 10, 0.25, 5.4, this.M(0xa03a30, { side: THREE.DoubleSide }), 0, 14.6, CZ + R + 3.4); canopy.rotation.x = 0.12;
    // banners with the three-ring emblem
    const bT = canvasTex(64, 256, c => { c.fillStyle = '#8a2a24'; c.fillRect(0, 0, 64, 256); c.strokeStyle = '#f0c070'; c.lineWidth = 4; for (const r of [8, 15, 22]) { c.beginPath(); c.arc(32, 80, r, 0, TAU); c.stroke(); } });
    for (let i = 0; i < 10; i++) { const a = (i / 10) * TAU + 0.3; if (Math.cos(a) < -0.4) continue; const b = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 9), new THREE.MeshBasicMaterial({ map: bT, side: THREE.DoubleSide })); b.position.set(Math.sin(a) * (R + 0.2), 9.4, -CZ - Math.cos(a) * (R + 0.2)); b.rotation.y = -a; g.add(b); }
    // the bronze sun, low and red
    const sunDisc = new THREE.Mesh(new THREE.CircleGeometry(34, 48), new THREE.MeshBasicMaterial({ color: 0xff8a50, fog: false })); sunDisc.position.set(-90, 120, -520); g.add(sunDisc);
    const sunSpr = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: 0xff7a3a, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, fog: false })); sunSpr.scale.set(520, 520, 1); sunSpr.position.copy(sunDisc.position); g.add(sunSpr);
    // creatures of the Dissonance: cracked glass bodies
    const glass = new THREE.MeshStandardMaterial({ color: 0x9fe8e4, emissive: 0x2fd6c8, emissiveIntensity: 0.55, roughness: 0.12, metalness: 0.3, transparent: true, opacity: 0.78, flatShading: true });
    const wire = new THREE.MeshBasicMaterial({ color: 0xbffcf4, wireframe: true, transparent: true, opacity: 0.5 });
    const makeCreature = () => {
      const c = new THREE.Group();
      const body = new THREE.Mesh(new THREE.IcosahedronGeometry(1.5, 0), glass); body.scale.set(0.95, 1.7, 0.85); body.position.y = 2.4; c.add(body);
      const cage = new THREE.Mesh(new THREE.IcosahedronGeometry(1.52, 0), wire); cage.scale.copy(body.scale); cage.position.copy(body.position); c.add(cage);
      for (const s of [-1, 1]) { const arm = new THREE.Mesh(new THREE.ConeGeometry(0.38, 3.2, 5), glass); arm.position.set(s * 1.5, 2.6, 0); arm.rotation.z = s * 2.2; c.add(arm); }
      const head = new THREE.Mesh(new THREE.OctahedronGeometry(0.8, 0), glass); head.position.y = 4.6; c.add(head);
      const eye = new THREE.Mesh(new THREE.SphereGeometry(0.1, 8, 6), new THREE.MeshBasicMaterial({ color: 0xcffff8 })); eye.position.set(0, 4.7, 0.7); c.add(eye);
      const frags = Array.from({ length: 12 }, (_, i) => { const f = new THREE.Mesh(new THREE.TetrahedronGeometry(0.5 + hash(i) * 0.4), glass); f.visible = false; c.add(f); return f; });
      g.add(c); return { c, frags };
    };
    const cre = [makeCreature(), makeCreature(), makeCreature()];
    // approach paths (start → contact point near the gladiator at (0, Z=58))
    const paths: [number, number, number, number][] = [[-12, 62, -2.4, 58.4], [13, 60, 2.6, 58.6], [0.4, 70, 0.4, 60.6]];
    const dust = new THREE.Points(new THREE.BufferGeometry(), new THREE.PointsMaterial({ map: glowTex(), size: 0.5, color: 0xf0b070, transparent: true, opacity: 0.4, depthWrite: false, blending: THREE.AdditiveBlending })); dust.frustumCulled = false;
    dust.geometry.setAttribute('position', new THREE.BufferAttribute(new Float32Array(120 * 3), 3)); g.add(dust);
    const upd = (t: number) => {
      cre.forEach((o, i) => {
        const hit = FIGHT_HITS[i], [x0, z0, x1, z1] = paths[i];
        const u = Math.min(1, Math.max(0, (t - (hit - 3.2)) / 3.2)); const e = u * u * (3 - 2 * u);
        o.c.visible = t > hit - 3.4 && t < hit + 2.4;
        const rise = Math.min(1, Math.max(0, (t - (hit - 3.4)) / 0.8));
        o.c.position.set(x0 + (x1 - x0) * e, -3 * (1 - rise), -(z0 + (z1 - z0) * e));
        o.c.rotation.y = Math.atan2(x1 - x0, -(z1 - z0)) * 0.0 + Math.sin(t * 3 + i) * 0.1; o.c.rotation.z = Math.sin(t * 5 + i) * 0.05;
        const dt = t - hit; const broken = dt > 0;
        o.c.children.slice(0, 6).forEach(ch => (ch.visible = !broken || dt < 0.02));
        o.frags.forEach((f, k) => {
          f.visible = broken && dt < 2.2; if (!f.visible) return;
          const vx = (hash(k * 3 + i) - 0.5) * 7, vy = 3 + hash(k * 5 + i) * 6, vz = (hash(k * 7 + i) - 0.5) * 5;
          f.position.set(vx * dt, Math.max(0.1, 2.4 + vy * dt - 9.8 * dt * dt * 0.5), vz * dt); f.rotation.set(dt * (k + 3), dt * (k + 1), 0); f.scale.setScalar(Math.max(0.01, 1 - dt / 2.2));
        });
      });
      const hits = FIGHT_HITS.filter(h => t > h).length; const cheer = 0.6 + hits * 0.25;
      base.forEach((p, i) => { this.tmp.position.set(p.x, p.y + Math.max(0, Math.sin(t * (3 + hash(i) * 3) + i)) * 0.35 * cheer * (hash(i * 3) > 0.4 ? 1 : 0.3), p.z); this.tmp.updateMatrix(); bodies.setMatrixAt(i, this.tmp.matrix); this.tmp.position.y += 1.15; this.tmp.updateMatrix(); heads.setMatrixAt(i, this.tmp.matrix); });
      bodies.instanceMatrix.needsUpdate = true; heads.instanceMatrix.needsUpdate = true;
      const dp = dust.geometry.attributes.position as THREE.BufferAttribute; for (let i = 0; i < 120; i++) dp.setXYZ(i, (hash(i * 1.3) - 0.5) * 40 + Math.sin(t * 0.3 + i) * 1.5, 0.3 + ((hash(i * 4.1) * 6 + t * 0.35 * (0.5 + hash(i))) % 6), -(40 + hash(i * 9.3) * 40)); dp.needsUpdate = true;
    };
    return { group: g, cfg: { bg: 0x9a5a44, fog: [0xd09a78, 0.0075], hemi: [0xffd0b0, 0x8a4a30, 0.9], key: [0xffc08a, 2.6, -60, 70, 220], exposure: 0.9, bloom: [0.3, 0.88] }, update: upd };
  }

  // ------------------------------------------------------------------ 3. CONFINE MUTEVOLE (assemblea dei Cambiati)
  private p_confine(): Preset {
    const g = new THREE.Group();
    this.sky(g, [[0, '#1a1030'], [0.35, '#4a2a6a'], [0.5, '#c06aa0'], [1, '#6a3a6a']]);
    this.floor(g, 200, 200, this.M(0xffffff, { map: noiseTex('#3a2c46', '#8a7aa6', '#140c1e', [14, 14], 5000), roughness: 0.95 }), 70);
    const rock = this.M(0x4a3a5e, { roughness: 0.9, flatShading: true });
    for (let i = 0; i < 38; i++) { const x = (hash(i * 3.3) - 0.5) * 120, Z = 30 + hash(i * 5.1) * 90; if (Math.abs(x) < 26 && Z > 80) continue; const h = 6 + hash(i * 7.7) * 26; const c = new THREE.Mesh(new THREE.ConeGeometry(2 + hash(i) * 4, h, 5 + (i % 3)), rock); c.position.set(x, h / 2 - 0.5, -Z); c.rotation.y = hash(i); g.add(c); }
    // the great Juncture: two cliffs meeting, a seam of light between them
    const cliff = this.M(0x2c2040, { roughness: 0.95, flatShading: true });
    for (const sx of [-1, 1]) { const w = new THREE.Mesh(new THREE.BoxGeometry(24, 46, 16), cliff); w.position.set(sx * 13.2, 23, -106); w.rotation.y = sx * 0.12; g.add(w); const t2 = new THREE.Mesh(new THREE.ConeGeometry(10, 30, 5), cliff); t2.position.set(sx * 15, 56, -106); g.add(t2); }
    const seamTex = canvasTex(64, 256, c => { const gr = c.createLinearGradient(0, 0, 64, 0); gr.addColorStop(0, 'rgba(180,120,255,0)'); gr.addColorStop(0.5, 'rgba(255,245,255,1)'); gr.addColorStop(1, 'rgba(180,120,255,0)'); c.fillStyle = gr; c.fillRect(0, 0, 64, 256); });
    const seam = new THREE.Mesh(new THREE.PlaneGeometry(7, 52), new THREE.MeshBasicMaterial({ map: seamTex, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false })); seam.position.set(0, 26, -98); g.add(seam);
    const seamG = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: 0xc08aff, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, fog: false })); seamG.scale.set(60, 80, 1); seamG.position.set(0, 24, -96); g.add(seamG);
    // podium and banners
    const wood = this.M(0x6a4a34, { roughness: 0.8 }); this.box(g, 9, 1, 5, wood, 0, 0.5, 59); this.box(g, 10, 0.2, 5.6, this.M(0x8a6a4a), 0, 1.05, 59);
    const cols = [0xffb347, 0x41e0d4, 0xc08aff, 0x9be66a]; for (let i = 0; i < 4; i++) { const sx = i < 2 ? -1 : 1; const x = sx * (6 + (i % 2) * 7); this.cyl(g, 0.12, 0.12, 9, wood, x, 4.5, 62 + (i % 2) * 3, 6); const b = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 4.5), new THREE.MeshBasicMaterial({ color: cols[i], side: THREE.DoubleSide })); b.position.set(x + 0.9, 6.6, -(62 + (i % 2) * 3)); g.add(b); }
    // the assembly: silhouettes of the Changed, on the flanks, facing the podium
    const N = 150; const body = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.5, 0.7, 2.4, 7), this.M(0xffffff, { roughness: 0.9 }), N), head = new THREE.InstancedMesh(new THREE.SphereGeometry(0.5, 8, 6), this.M(0xffffff, { roughness: 0.8 }), N);
    const sk = [0x9fc8a0, 0xc8a0d0, 0xe0a070, 0x90b0e0, 0xd0d090, 0xb08a70]; const crowd: { x: number; Z: number; s: number; ph: number }[] = [];
    for (let i = 0; i < N; i++) {
      const side = i % 2 ? 1 : -1; const x = side * (7 + hash(i * 3.1) * 14), Z = 46 + hash(i * 5.7) * 30; if (Math.abs(x) < 8 && Z < 64) { crowd.push({ x: x * 1.6, Z, s: 1, ph: i }); } else crowd.push({ x, Z, s: 0.85 + hash(i) * 0.7, ph: i });
      body.setColorAt(i, new THREE.Color(sk[i % 6]).multiplyScalar(0.55)); head.setColorAt(i, new THREE.Color(sk[(i * 5) % 6]));
    }
    g.add(body, head);
    const motes = new THREE.Points(new THREE.BufferGeometry(), new THREE.PointsMaterial({ map: glowTex(), size: 0.5, color: 0xd8b0ff, transparent: true, opacity: 0.6, depthWrite: false, blending: THREE.AdditiveBlending })); motes.frustumCulled = false; motes.geometry.setAttribute('position', new THREE.BufferAttribute(new Float32Array(160 * 3), 3)); g.add(motes);
    return { group: g, cfg: { bg: 0x2a1840, fog: [0x4a2e66, 0.0085], hemi: [0xb89ae0, 0x3a2a4a, 0.75], key: [0xe0c0ff, 1.5, 0, 40, 10], fill: [0xc08aff, 120, 0, 16, 90, 90], exposure: 0.95, bloom: [0.5, 0.78] }, update: (t, lit) => {
      seam.material.opacity = 0.75 + 0.25 * Math.sin(t * 2.1) * Math.sin(t * 5.3); seamG.material.opacity = 0.55 + 0.2 * Math.sin(t * 1.4);
      crowd.forEach((p, i) => { const b = Math.abs(Math.sin(t * 1.7 + p.ph)) * 0.08 * (1 + lit); this.tmp.position.set(p.x, 1.2 * p.s + b, -p.Z); this.tmp.scale.set(1, p.s, 1); this.tmp.rotation.set(0, 0, 0); this.tmp.updateMatrix(); body.setMatrixAt(i, this.tmp.matrix); this.tmp.position.y = 2.7 * p.s + b; this.tmp.scale.setScalar(p.s * 0.95); this.tmp.updateMatrix(); head.setMatrixAt(i, this.tmp.matrix); });
      body.instanceMatrix.needsUpdate = true; head.instanceMatrix.needsUpdate = true;
      const mp = motes.geometry.attributes.position as THREE.BufferAttribute; for (let i = 0; i < 160; i++) mp.setXYZ(i, (hash(i * 1.1) - 0.5) * 18 + Math.sin(t * 0.5 + i) * 0.6, 0.5 + ((hash(i * 3.3) * 40 + t * (0.8 + hash(i))) % 40), -(92 + hash(i * 8.1) * 8)); mp.needsUpdate = true;
    } };
  }

  // ------------------------------------------------------------------ 4. SALA DELLE CASE (Consiglio)
  private p_council(): Preset {
    const g = new THREE.Group(); const R = 26, CZ = 62;
    const stone = this.M(0xffffff, { map: noiseTex('#7a82a8', '#c8cef0', '#343a58', [10, 2], 3500, 'rgba(0,0,10,.3)'), roughness: 0.7, side: THREE.DoubleSide });
    const mosaic = canvasTex(512, 512, c => {
      c.fillStyle = '#1b1e30'; c.fillRect(0, 0, 512, 512); const cols = ['#9a6cff', '#ffb347', '#7a8aa6'];
      for (let i = 0; i < 24; i++) for (const [r0, r1] of [[40, 130], [130, 250]]) { c.beginPath(); c.arc(256, 256, r1, i / 24 * TAU, (i + 1) / 24 * TAU); c.arc(256, 256, r0, (i + 1) / 24 * TAU, i / 24 * TAU, true); c.closePath(); c.fillStyle = cols[(i + (r0 > 100 ? 1 : 0)) % 3]; c.globalAlpha = 0.55; c.fill(); c.globalAlpha = 1; c.strokeStyle = '#090a14'; c.lineWidth = 3; c.stroke(); }
      c.fillStyle = '#f2e6c8'; c.beginPath(); c.arc(256, 256, 30, 0, TAU); c.fill();
    });
    const fl = new THREE.Mesh(new THREE.CircleGeometry(R, 64), this.M(0xffffff, { map: mosaic, roughness: 0.28, metalness: 0.3 })); fl.rotation.x = -Math.PI / 2; fl.position.set(0, 0, -CZ); g.add(fl);
    const wall = new THREE.Mesh(new THREE.CylinderGeometry(R, R, 26, 64, 1, true), stone); wall.position.set(0, 13, -CZ); g.add(wall);
    const dome = new THREE.Mesh(new THREE.SphereGeometry(R, 48, 16, 0, TAU, 0, Math.PI / 2), this.M(0x14172a, { side: THREE.BackSide })); dome.position.set(0, 26, -CZ); g.add(dome);
    const wTex = canvasTex(64, 256, c => { const gr = c.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, '#fff0c8'); gr.addColorStop(0.5, '#ffc88a'); gr.addColorStop(1, '#9fe8e0'); c.fillStyle = gr; c.fillRect(0, 0, 64, 256); c.strokeStyle = '#0a0c1c'; c.lineWidth = 4; c.beginPath(); c.moveTo(32, 0); c.lineTo(32, 256); c.moveTo(0, 100); c.lineTo(64, 100); c.stroke(); });
    const bronze = this.M(0xc89a54, { metalness: 0.9, roughness: 0.3 }); const ray = new THREE.MeshBasicMaterial({ color: 0xffe0a8, transparent: true, opacity: 0.08, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide });
    for (let i = 0; i < 12; i++) {
      const a = (i / 12) * TAU; const x = Math.sin(a) * (R - 0.3), Z = CZ + Math.cos(a) * (R - 0.3);
      const win = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 15), new THREE.MeshBasicMaterial({ map: wTex, side: THREE.DoubleSide })); win.position.set(x, 12, -Z); win.rotation.y = a + Math.PI; g.add(win);
      const col = new THREE.Mesh(new THREE.CylinderGeometry(0.7, 0.8, 22, 12), stone); col.position.set(Math.sin(a + 0.26) * (R - 1), 11, -(CZ + Math.cos(a + 0.26) * (R - 1))); g.add(col);
      if (Math.cos(a) > -0.2) { const r = new THREE.Mesh(new THREE.PlaneGeometry(4, 26), ray); r.position.set(x * 0.8, 8, -(CZ + Math.cos(a) * (R - 5))); r.rotation.y = a + Math.PI; r.rotation.x = 0.4; g.add(r); }
    }
    // round table of the Houses (behind the actors) and the three banners
    const tbl = new THREE.Mesh(new THREE.TorusGeometry(7.4, 1.4, 12, 64), this.M(0x8a5e3c, { roughness: 0.45, metalness: 0.2 })); tbl.rotation.x = Math.PI / 2; tbl.scale.z = 0.55; tbl.position.set(0, 2.1, -(CZ + 8)); g.add(tbl);
    const inner = new THREE.Mesh(new THREE.CircleGeometry(6.4, 48), this.M(0x14172a, { roughness: 0.3 })); inner.rotation.x = -Math.PI / 2; inner.position.set(0, 2.5, -(CZ + 8)); g.add(inner);
    for (let i = 0; i < 9; i++) { const a = Math.PI + (i - 4) * 0.34 + Math.PI / 2 * 0; const x = Math.sin(a) * 9.4, Z = CZ + 8 - Math.cos(a) * 6.4 * 1; this.box(g, 1.6, 2.6, 1.3, this.M([0x6a4a9a, 0xb87a2a, 0x56667e][i % 3]), x, 1.3, Z + 1.2); }
    const bc = [0x9a6cff, 0xffb347, 0x7a8aa6]; bc.forEach((c, i) => { const x = (i - 1) * 9; const b = new THREE.Mesh(new THREE.PlaneGeometry(3.4, 14), new THREE.MeshBasicMaterial({ map: canvasTex(64, 256, k => { k.fillStyle = '#' + c.toString(16).padStart(6, '0'); k.fillRect(0, 0, 64, 256); k.strokeStyle = 'rgba(255,255,255,.8)'; k.lineWidth = 4; k.beginPath(); k.arc(32, 90, 16 + i * 4, 0, TAU); k.stroke(); k.strokeRect(4, 4, 56, 248); }), side: THREE.DoubleSide })); b.position.set(x, 13, -(CZ + R - 1.4)); g.add(b); const rod = this.box(g, 3.8, 0.25, 0.25, bronze, x, 20.2, CZ + R - 1.4); void rod; });
    return { group: g, cfg: { bg: 0x0a0c18, fog: [0x1a1c30, 0.008], hemi: [0xb8c0ff, 0x2a2438, 0.55], key: [0xffe0b0, 1.4, 12, 22, 40], fill: [0xffd9a0, 60, 0, 12, 50, 50], exposure: 0.95, bloom: [0.4, 0.82] }, update: (t) => { ray.opacity = 0.075 + 0.02 * Math.sin(t * 0.5); } };
  }

  // ------------------------------------------------------------------ 5. ROVERETO (rovine)
  private p_rovereto(): Preset {
    const g = new THREE.Group();
    this.sky(g, [[0, '#8a98a8'], [0.4, '#c4ccc4'], [0.5, '#dcdcc4'], [1, '#a8a890']]);
    this.floor(g, 220, 220, this.M(0xffffff, { map: noiseTex('#5a6a44', '#9aaa70', '#2a3420', [16, 16], 5500), roughness: 1 }), 70);
    const st = this.M(0xffffff, { map: noiseTex('#8a8a84', '#d0d0c4', '#4a4a44', [2, 2], 2800, 'rgba(0,0,0,.4)'), roughness: 0.95, flatShading: true });
    // broken castle: walls with notches, an arch, fallen blocks
    for (const [x, Z, w, h] of [[-12, 76, 14, 12], [8, 80, 18, 16], [-26, 66, 10, 9], [22, 70, 10, 7]] as number[][]) { this.box(g, w, h, 2.4, st, x, h / 2, Z); for (let i = 0; i < w / 2.4; i++) if (hash(i + x) > 0.35) this.box(g, 1.3, 1.5, 2.4, st, x - w / 2 + 1.2 + i * 2.4, h + 0.75, Z); }
    const arch = new THREE.Mesh(new THREE.TorusGeometry(4.5, 1.1, 8, 20, Math.PI), st); arch.position.set(-1, 8.5, -78); g.add(arch);
    for (const sx of [-1, 1]) this.box(g, 2.2, 8.5, 2.6, st, -1 + sx * 4.5, 4.2, 78);
    for (let i = 0; i < 16; i++) { const b = this.box(g, 1.2 + hash(i) * 1.6, 0.9 + hash(i + 3), 1.2 + hash(i + 5), st, (hash(i * 3) - 0.5) * 36, 0.5, 52 + hash(i * 7) * 20); b.rotation.y = hash(i); }
    // forest
    const trunk = this.M(0x4a3a2a), leaf = [this.M(0x3a5a34, { flatShading: true }), this.M(0x4a6a3a, { flatShading: true })];
    for (let i = 0; i < 70; i++) { const x = (hash(i * 3.7) - 0.5) * 140, Z = 36 + hash(i * 5.3) * 100; if (Math.abs(x) < 9 && Z < 76) continue; const s = 0.8 + hash(i) * 1.2; this.cyl(g, 0.35 * s, 0.5 * s, 4 * s, trunk, x, 2 * s, Z, 6); const c = new THREE.Mesh(new THREE.ConeGeometry(2.6 * s, 7 * s, 7), leaf[i % 2]); c.position.set(x, 6.5 * s, -Z); g.add(c); }
    const sun = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: 0xfff0c8, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, fog: false })); sun.scale.set(200, 200, 1); sun.position.set(40, 120, -500); g.add(sun);
    return { group: g, cfg: { bg: 0xaab0a8, fog: [0xaeb6aa, 0.011], hemi: [0xe0e8f0, 0x4a5a3a, 0.9], key: [0xfff0d0, 1.6, 30, 50, 30], exposure: 0.9, bloom: [0.2, 0.9] } };
  }

  // ------------------------------------------------------------------ 6. SABBIA ROSSA (deserto + pagoda)
  private p_deserto(): Preset {
    const g = new THREE.Group();
    this.sky(g, [[0, '#4a6aa8'], [0.35, '#e8b890'], [0.5, '#ffd0a0'], [1, '#d0905a']]);
    this.floor(g, 260, 260, this.M(0xffffff, { map: noiseTex('#c4663a', '#f0b078', '#7a3418', [18, 18], 6000), roughness: 1 }), 70);
    const sand = this.M(0xc96e40, { roughness: 1 });
    for (let i = 0; i < 14; i++) { const d = new THREE.Mesh(new THREE.SphereGeometry(14 + hash(i) * 16, 24, 12), sand); d.scale.set(1.6, 0.22, 1); d.position.set((hash(i * 3) - 0.5) * 160, -1, -(70 + hash(i * 7) * 90)); g.add(d); }
    // skeleton of a wrecked starship
    const bone = this.M(0xcfc6b4, { metalness: 0.4, roughness: 0.6 });
    for (let i = 0; i < 9; i++) { const r = new THREE.Mesh(new THREE.TorusGeometry(10 - Math.abs(i - 4) * 0.8, 0.28, 6, 28, Math.PI), bone); r.position.set(-26 + i * 2.2, 0, -90); r.rotation.y = Math.PI / 2; g.add(r); }
    this.box(g, 0.5, 0.5, 20, bone, -26 + 8.8 + 0.6, 10.2, 90).rotation.x = 0;
    // pagoda (Hui meditates on the platform at x≈10)
    const wood = this.M(0x6a2a20, { roughness: 0.7 }), roof = this.M(0x2a3a4a, { roughness: 0.6 }), gold = this.M(0xd8a850, { metalness: 0.9, roughness: 0.3 });
    this.box(g, 12, 1.0, 10, this.M(0xb8a888), 11, 0.5, 60);
    for (const [px, pz] of [[6, 56], [16, 56], [6, 64], [16, 64]]) this.cyl(g, 0.38, 0.45, 8, wood, px, 5, pz, 10);
    for (let k = 0; k < 3; k++) { const r = new THREE.Mesh(new THREE.ConeGeometry(9.6 - k * 1.8, 2.6, 4), roof); r.position.set(11, 9.2 + k * 3.2, -60); r.rotation.y = Math.PI / 4; g.add(r); this.box(g, 8 - k * 1.5, 0.4, 7 - k * 1.2, wood, 11, 8.1 + k * 3.2, 60); }
    this.cyl(g, 0.12, 0.12, 3, gold, 11, 18.6, 60, 6);
    const lantern = new THREE.PointLight(0xffb870, 25, 22, 1.8); lantern.position.set(11, 7, -60); g.add(lantern);
    const sunDisc = new THREE.Mesh(new THREE.CircleGeometry(22, 40), new THREE.MeshBasicMaterial({ color: 0xffe0a8, fog: false })); sunDisc.position.set(60, 90, -480); g.add(sunDisc);
    const dust = new THREE.Points(new THREE.BufferGeometry(), new THREE.PointsMaterial({ map: glowTex(), size: 0.45, color: 0xf0c090, transparent: true, opacity: 0.5, depthWrite: false, blending: THREE.AdditiveBlending })); dust.frustumCulled = false; dust.geometry.setAttribute('position', new THREE.BufferAttribute(new Float32Array(180 * 3), 3)); g.add(dust);
    return { group: g, cfg: { bg: 0xe8b890, fog: [0xe8b890, 0.0058], hemi: [0xffe0c0, 0xa8603a, 0.9], key: [0xffd0a0, 2.0, -40, 50, 20], exposure: 0.88, bloom: [0.25, 0.9] }, update: (t) => {
      const dp = dust.geometry.attributes.position as THREE.BufferAttribute; for (let i = 0; i < 180; i++) dp.setXYZ(i, ((hash(i * 1.3) * 70 - 35 + t * (1.2 + hash(i))) % 70) - 35, 0.4 + hash(i * 4.1) * 7, -(30 + hash(i * 9.3) * 60)); dp.needsUpdate = true; lantern.intensity = 22 + 4 * Math.sin(t * 7);
    } };
  }

  // ------------------------------------------------------------------ 7. CAMPO (statua spezzata)
  private p_campo(): Preset {
    const g = new THREE.Group();
    this.sky(g, [[0, '#2a3a5a'], [0.4, '#8a7a8a'], [0.5, '#e0a878'], [1, '#6a4a3a']]);
    this.floor(g, 200, 200, this.M(0xffffff, { map: noiseTex('#5a4a38', '#9a8a68', '#2a2018', [14, 14], 5000), roughness: 1 }), 70);
    const stone = this.M(0xffffff, { map: noiseTex('#7a7a80', '#c0c0c8', '#3a3a40', [1, 1], 2600), roughness: 0.9, flatShading: true });
    const vine = this.M(0x3a6a34, { roughness: 0.9 });
    // broken statue of a long-haired warrior, overgrown
    const s = new THREE.Group(); s.position.set(0, 0, -68); g.add(s);
    const ped = new THREE.Mesh(new THREE.BoxGeometry(8, 3, 8), stone); ped.position.y = 1.5; s.add(ped);
    const legs = new THREE.Mesh(new THREE.CylinderGeometry(2.3, 2.7, 7, 8), stone); legs.position.y = 6.5; s.add(legs);
    const torso = new THREE.Mesh(new THREE.BoxGeometry(5.4, 5.4, 3.2), stone); torso.position.set(0.8, 11.6, 0); torso.rotation.z = -0.22; s.add(torso);
    const cut = new THREE.Mesh(new THREE.BoxGeometry(5.4, 0.3, 3.2), this.M(0xaaaab2)); cut.position.set(1.6, 14.4, 0); cut.rotation.z = -0.22; s.add(cut);
    const head = new THREE.Mesh(new THREE.SphereGeometry(1.7, 12, 10), stone); head.position.set(-6.5, 1.6, 4.5); head.rotation.z = 0.3; s.add(head);
    for (let i = 0; i < 9; i++) { const h = new THREE.Mesh(new THREE.ConeGeometry(0.4, 3.4, 5), stone); h.position.set(-6.5 - 1.2 - i * 0.2, 1.2 + (i % 3) * 0.3, 4.5 + (i - 4) * 0.35); h.rotation.z = Math.PI / 2 + 0.2; s.add(h); }
    const arm = new THREE.Mesh(new THREE.CylinderGeometry(0.8, 0.9, 5, 8), stone); arm.position.set(5.2, 0.9, 3.4); arm.rotation.z = Math.PI / 2; s.add(arm);
    for (let i = 0; i < 26; i++) { const v = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([new THREE.Vector3((hash(i) - 0.5) * 5, 0, 1.8 + hash(i + 3)), new THREE.Vector3((hash(i + 5) - 0.5) * 6, 4 + hash(i) * 4, 2.4), new THREE.Vector3((hash(i + 8) - 0.5) * 6, 8 + hash(i * 3) * 6, 2)]), 12, 0.08 + hash(i) * 0.08, 5), vine); s.add(v); }
    // the camp: tents and a fire
    const cloth = [0x8a7a5a, 0x6a5a48, 0x7a6a50];
    for (let i = 0; i < 5; i++) { const t = new THREE.Mesh(new THREE.ConeGeometry(3.2, 4.6, 6), this.M(cloth[i % 3], { flatShading: true })); t.position.set(-22 + i * 11 + (hash(i) - 0.5) * 3, 2.3, -(46 + hash(i * 5) * 10)); g.add(t); }
    const fireL = new THREE.PointLight(0xff9a48, 40, 26, 1.7); fireL.position.set(10, 1.4, -57); g.add(fireL);
    const flame = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: 0xffa050, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true })); flame.position.set(10, 1.6, -57); flame.scale.set(2.4, 3.2, 1); g.add(flame);
    this.cyl(g, 0.6, 0.8, 0.4, this.M(0x3a2a22), 10, 0.2, 57, 8);
    return { group: g, cfg: { bg: 0x3a3048, fog: [0x6a5a68, 0.0085], hemi: [0xc0a8c8, 0x4a3a30, 0.7], key: [0xffc890, 1.3, -30, 30, 20], exposure: 0.95, bloom: [0.35, 0.85] }, update: (t) => { const f = 0.8 + 0.2 * Math.sin(t * 17) + 0.1 * Math.sin(t * 29); fireL.intensity = 36 * f; flame.scale.set(2.0 + 0.5 * f, 2.6 + 0.9 * f, 1); } };
  }

  render(cam: Cam, t: number, lit: number, o: RenderOpts = {}) {
    if (o.preset) this.use(o.preset);
    const { W, H } = this; const c = this.camera;
    c.position.set(cam.x, cam.y, -cam.z); c.fov = THREE.MathUtils.radToDeg(2 * Math.atan(H / (2 * cam.f * W)));
    c.setViewOffset(W, H, 0, -cam.tilt * H, W, H); c.updateProjectionMatrix(); c.updateMatrixWorld();
    const p = this.presets.get(this.cur);
    // sky domes follow the camera
    p?.group.children.forEach(ch => { if ((ch as any).geometry?.parameters?.radius === 900) ch.position.copy(c.position); });
    p?.update?.(t, lit, o.fx ?? 0);
    const dp = this.dust.geometry.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < 240; i++) dp.setXYZ(i, (hash(i * 1.7) - 0.5) * 40 + Math.sin(t * 0.15 + i) * 0.8, 0.5 + ((hash(i * 4.1) * 12 + t * (0.1 + hash(i) * 0.2)) % 12), -(30 + hash(i * 9.3) * 50));
    dp.needsUpdate = true;
    this.composer.render();
  }
}
