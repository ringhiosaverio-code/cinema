import * as THREE from 'three';
import type { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { toonComposer, toonPass } from './toonpass';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js';
import { Reflector } from 'three/examples/jsm/objects/Reflector.js';
import { hash, noise, TAU } from '../core/math';
import type { Cam } from './camera';

/**
 * Real 3D throne hall (three.js). Authoring coordinates match the 2D camera model:
 * x right, y up, Z forward (entrance −12 → back wall 70). Internally three-z = −Z.
 */
const ZB = 70, COLX = 9, COLH = 15;
const ROWS = [4, 12, 20, 28, 36, 44, 52, 60, 68];
const WZ = [8, 16, 24, 32, 40, 48, 56, 64];

function canvasTex(w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, repeat?: [number, number], srgb = true) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d')!);
  const t = new THREE.CanvasTexture(c);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  if (repeat) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat); }
  return t;
}
const stoneTex = (rep: [number, number], base = '#2a2e58') => canvasTex(256, 256, g => {
  g.fillStyle = base; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 2600; i++) { const v = hash(i * 1.9) * 40 - 20; g.fillStyle = `rgba(${v > 0 ? 255 : 0},${v > 0 ? 255 : 0},${v > 0 ? 255 : 20},${Math.abs(v) / 260})`; g.fillRect(hash(i * 3.3) * 256, hash(i * 7.7) * 256, 1 + hash(i) * 3, 1 + hash(i + 4) * 3); }
  g.strokeStyle = 'rgba(0,0,10,.45)'; g.lineWidth = 2;
  for (let y = 0; y <= 256; y += 64) { g.beginPath(); g.moveTo(0, y); g.lineTo(256, y); g.stroke(); }
  for (let y = 0; y < 4; y++) for (let x = 0; x < 2; x++) { const xx = (x * 128 + (y % 2) * 64); g.beginPath(); g.moveTo(xx, y * 64); g.lineTo(xx, y * 64 + 64); g.stroke(); }
}, rep);
const bumpTex = (rep: [number, number]) => canvasTex(128, 128, g => {
  g.fillStyle = '#808080'; g.fillRect(0, 0, 128, 128);
  for (let i = 0; i < 900; i++) { const v = (hash(i * 2.1) * 255) | 0; g.fillStyle = `rgba(${v},${v},${v},.5)`; g.fillRect(hash(i * 5.3) * 128, hash(i * 9.1) * 128, 2, 2); }
  g.strokeStyle = '#303030'; g.lineWidth = 3; for (let y = 0; y <= 128; y += 32) { g.beginPath(); g.moveTo(0, y); g.lineTo(128, y); g.stroke(); }
}, rep, false);
const fluteTex = () => canvasTex(128, 16, g => { for (let x = 0; x < 128; x++) { const v = 128 + Math.sin(x / 128 * TAU * 8) * 90; g.fillStyle = `rgb(${v | 0},${v | 0},${v | 0})`; g.fillRect(x, 0, 1, 16); } }, [1, 1], false);
const bannerTex = () => canvasTex(128, 512, g => {
  const gr = g.createLinearGradient(0, 0, 0, 512); gr.addColorStop(0, '#4a3fc4'); gr.addColorStop(1, '#161458'); g.fillStyle = gr; g.fillRect(0, 0, 128, 512);
  g.strokeStyle = '#d9a85c'; g.lineWidth = 6; g.strokeRect(5, 5, 118, 470);
  g.beginPath(); g.moveTo(5, 470); g.lineTo(64, 508); g.lineTo(123, 470); g.stroke();
  g.lineWidth = 5; g.beginPath(); for (let i = 0; i < 6; i++) { const a = i / 6 * TAU + Math.PI / 6; g.lineTo(64 + Math.cos(a) * 34, 190 + Math.sin(a) * 40); } g.closePath(); g.stroke();
  g.fillStyle = '#6ff2e6'; g.beginPath(); g.ellipse(64, 190, 14, 8, 0, 0, TAU); g.fill(); g.fillStyle = '#10102a'; g.beginPath(); g.arc(64, 190, 4, 0, TAU); g.fill();
  for (let y = 0; y < 512; y += 4) { g.fillStyle = `rgba(0,0,0,${0.05 + 0.05 * hash(y)})`; g.fillRect(0, y, 128, 1); }
});
const windowTex = () => canvasTex(128, 256, g => {
  const gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, '#ffd9a0'); gr.addColorStop(0.45, '#ff9a5a'); gr.addColorStop(1, '#2fe0cf'); g.fillStyle = gr; g.fillRect(0, 0, 128, 256);
  for (let i = 0; i < 9; i++) { g.fillStyle = `rgba(${hash(i) > .5 ? '255,255,255' : '40,70,170'},.28)`; g.beginPath(); g.moveTo(hash(i * 3) * 128, hash(i * 5) * 256); g.lineTo(hash(i * 7) * 128, hash(i * 9) * 256); g.lineTo(hash(i * 11) * 128, hash(i * 13) * 256); g.fill(); }
  g.strokeStyle = '#080a1c'; g.lineWidth = 5; g.beginPath(); g.moveTo(64, 0); g.lineTo(64, 256); g.moveTo(0, 90); g.lineTo(128, 90); g.moveTo(0, 170); g.lineTo(128, 170); g.stroke();
});
const roseTex = () => canvasTex(512, 512, g => {
  const tints = ['#ff9a4a', '#3fe0cf', '#7a86ff', '#ff6a78', '#9be66a', '#ffd070'];
  for (let i = 0; i < 24; i++) for (const [r0, r1] of [[0.18, 0.55], [0.55, 1]]) {
    g.beginPath(); g.arc(256, 256, r1 * 250, i / 24 * TAU, (i + 1) / 24 * TAU); g.arc(256, 256, r0 * 250, (i + 1) / 24 * TAU, i / 24 * TAU, true); g.closePath();
    g.fillStyle = tints[Math.floor(hash(i * 3.3 + r0) * 6)]; g.fill(); g.strokeStyle = '#070816'; g.lineWidth = 4; g.stroke();
  }
  g.fillStyle = '#fff6dd'; g.beginPath(); g.arc(256, 256, 44, 0, TAU); g.fill();
});
const floorTex = () => canvasTex(1024, 2048, g => {
  const W = 1024, H = 2048, px = (X: number) => (X + 14) / 28 * W, py = (Z: number) => (70 - Z) / 82 * H;
  g.fillStyle = '#000'; g.fillRect(0, 0, W, H);
  g.lineCap = 'round'; g.strokeStyle = '#fff';
  const L = (a: [number, number][], w: number) => { g.lineWidth = w; g.beginPath(); a.forEach(([x, z], i) => (i ? g.lineTo(px(x), py(z)) : g.moveTo(px(x), py(z)))); g.stroke(); };
  L([[-1.3, -12], [-1.3, 52]], 5); L([[1.3, -12], [1.3, 52]], 5);
  for (const r of [6.5, 4.2]) L(Array.from({ length: 65 }, (_, i) => [Math.cos(i / 64 * TAU) * r, 44 + Math.sin(i / 64 * TAU) * r] as [number, number]), 5);
  L(Array.from({ length: 7 }, (_, i) => [Math.cos(i / 6 * TAU * 2) * 4.2, 44 + Math.sin(i / 6 * TAU * 2) * 4.2] as [number, number]), 3);
  for (let z = -8; z < 38; z += 4) { L([[-1.3, z], [-3.2, z + 1.4]], 3); L([[1.3, z], [3.2, z + 1.4]], 3); }
});
const glowTex = () => canvasTex(64, 64, g => { const r = g.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.25, 'rgba(255,255,255,.55)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 64, 64); });

export class Hall3D {
  renderer: THREE.WebGLRenderer; scene = new THREE.Scene(); camera = new THREE.PerspectiveCamera(50, 16 / 9, 0.1, 400);
  composer: EffectComposer; bloom: UnrealBloomPass;
  private runeMat!: THREE.MeshStandardMaterial; private winMats: THREE.MeshBasicMaterial[] = []; private roseMat!: THREE.MeshBasicMaterial;
  private rayMats: THREE.MeshBasicMaterial[] = []; private torch: { l: THREE.PointLight; s: THREE.Sprite }[] = [];
  private banners: THREE.Mesh[] = []; private dust!: THREE.Points; private embers!: THREE.Points;
  private sun!: THREE.DirectionalLight; private hemi!: THREE.HemisphereLight; private throneL!: THREE.PointLight; private spot!: THREE.SpotLight; private fill!: THREE.PointLight;
  private ring!: THREE.Mesh; private inlayMats: THREE.MeshBasicMaterial[] = []; private haloMat!: THREE.MeshBasicMaterial;
  private W = 1; private H = 1;

  constructor(public canvas: HTMLCanvasElement) {
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping; this.renderer.toneMappingExposure = 0.72;
    this.scene.background = new THREE.Color(0x04050d);
    this.scene.fog = new THREE.FogExp2(0x070a18, 0.016);
    this.build();
    this.composer = toonComposer(this.renderer);
    this.composer.addPass(new RenderPass(this.scene, this.camera)); this.composer.addPass(toonPass(this.camera));
    this.bloom = new UnrealBloomPass(new THREE.Vector2(512, 288), 0.6, 0.7, 0.78);
    this.composer.addPass(this.bloom);
    this.composer.addPass(new OutputPass());
  }
  resize(W: number, H: number, dpr: number) {
    this.W = W; this.H = H;
    this.renderer.setPixelRatio(dpr); this.renderer.setSize(W, H, false);
    this.composer.setPixelRatio(dpr); this.composer.setSize(W, H);
    this.camera.aspect = W / H; this.camera.updateProjectionMatrix();
  }

  private mat(o: THREE.MeshStandardMaterialParameters) { return new THREE.MeshStandardMaterial(o); }

  private build() {
    const S = this.scene;
    const stone = this.mat({ color: 0xffffff, map: stoneTex([2, 3]), bumpMap: bumpTex([2, 3]), bumpScale: 1.2, roughness: 0.72, metalness: 0.08 });
    const stoneDark = this.mat({ color: 0x9aa0d0, map: stoneTex([6, 8], '#1c2044'), bumpMap: bumpTex([6, 8]), bumpScale: 1.4, roughness: 0.8, metalness: 0.05 });
    const bronze = this.mat({ color: 0xc89a54, roughness: 0.32, metalness: 0.9 });
    const obsidian = this.mat({ color: 0x1a1f4a, roughness: 0.38, metalness: 0.3, emissive: 0x070b20, emissiveIntensity: 0.4 });

    this.hemi = new THREE.HemisphereLight(0x6f7fe0, 0x101326, 0.3); S.add(this.hemi);
    this.sun = new THREE.DirectionalLight(0xffd9a0, 0); this.sun.position.set(-12, 16, -30); this.sun.target.position.set(4, 0, -40); S.add(this.sun, this.sun.target);
    this.throneL = new THREE.PointLight(0x4af0e0, 40, 40, 1.6); this.throneL.position.set(0, 8, -58); S.add(this.throneL);
    this.fill = new THREE.PointLight(0x7a8cff, 10, 30, 1.4); this.fill.position.set(0, 7, -52); S.add(this.fill);
    this.spot = new THREE.SpotLight(0xbfe9ff, 0, 60, 0.5, 0.6, 1.2); this.spot.position.set(0, 24, -46); this.spot.target.position.set(0, 2, -60); S.add(this.spot, this.spot.target);

    // floor: mirror + semi-transparent stone with emissive runes
    const refl = new Reflector(new THREE.PlaneGeometry(28, 84), { color: 0x3a3f66, textureWidth: 1024, textureHeight: 1024, clipBias: 0.003 });
    refl.rotation.x = -Math.PI / 2; refl.position.set(0, -0.01, -29); S.add(refl);
    this.runeMat = this.mat({ color: 0x0a0c1c, map: stoneTex([6, 18], '#12142e'), bumpMap: bumpTex([6, 18]), bumpScale: 0.8, roughness: 0.3, metalness: 0.6, transparent: true, opacity: 0.78, emissive: 0x3cebd7, emissiveMap: floorTex(), emissiveIntensity: 0.2 });
    const fl = new THREE.Mesh(new THREE.PlaneGeometry(28, 82), this.runeMat); fl.rotation.x = -Math.PI / 2; fl.position.set(0, 0, -29); S.add(fl);

    // walls, ceiling, back wall
    for (const sx of [-1, 1]) { const w = new THREE.Mesh(new THREE.BoxGeometry(1.2, 34, 100), stoneDark); w.position.set(sx * 14.6, 15, -29); S.add(w); }
    const ceil = new THREE.Mesh(new THREE.PlaneGeometry(40, 100), this.mat({ color: 0x080918, roughness: 1 })); ceil.rotation.x = Math.PI / 2; ceil.position.set(0, 25, -29); S.add(ceil);
    const back = new THREE.Mesh(new THREE.BoxGeometry(30, 34, 1.4), stoneDark); back.position.set(0, 15, -(ZB + 0.8)); S.add(back);
    this.roseMat = new THREE.MeshBasicMaterial({ map: roseTex(), color: 0x222233 });
    const rose = new THREE.Mesh(new THREE.CircleGeometry(9.5, 64), this.roseMat); rose.position.set(0, 13, -(ZB - 0.05)); S.add(rose);
    const roseRing = new THREE.Mesh(new THREE.TorusGeometry(9.6, 0.35, 12, 64), bronze); roseRing.position.copy(rose.position); S.add(roseRing);

    // columns, capitals, vault ribs, banners, braziers
    const flute = fluteTex();
    const shaftMat = this.mat({ color: 0xffffff, map: stoneTex([1, 3], '#2c3060'), bumpMap: flute, bumpScale: 2, roughness: 0.55, metalness: 0.12 });
    const shaftGeo = new THREE.CylinderGeometry(0.88, 0.98, COLH - 2.2, 32, 1);
    const baseGeo = new THREE.CylinderGeometry(1.45, 1.6, 1.0, 32), capGeo = new THREE.CylinderGeometry(1.6, 1.15, 1.3, 32), abGeo = new THREE.BoxGeometry(3.6, 0.7, 3.6), torGeo = new THREE.TorusGeometry(1.0, 0.12, 8, 32);
    const archCurve = new THREE.QuadraticBezierCurve3(new THREE.Vector3(-COLX, COLH + 0.6, 0), new THREE.Vector3(0, COLH + 14, 0), new THREE.Vector3(COLX, COLH + 0.6, 0));
    const archGeo = new THREE.TubeGeometry(archCurve, 40, 0.42, 10);
    const bTex = bannerTex(); const bannerMat = new THREE.MeshStandardMaterial({ map: bTex, roughness: 0.85, side: THREE.DoubleSide, emissive: 0x222266, emissiveMap: bTex, emissiveIntensity: 0.12 });
    const flameTex = glowTex();
    let ti = 0;
    for (const z of ROWS) {
      const arch = new THREE.Mesh(archGeo, stone); arch.position.z = -z - 4; S.add(arch);
      for (const sx of [-1, 1]) {
        const g = new THREE.Group(); g.position.set(sx * COLX, 0, -z);
        const sh = new THREE.Mesh(shaftGeo, shaftMat); sh.position.y = 0.9 + (COLH - 2.2) / 2; g.add(sh);
        const b = new THREE.Mesh(baseGeo, stone); b.position.y = 0.5; g.add(b);
        const t1 = new THREE.Mesh(torGeo, bronze); t1.rotation.x = Math.PI / 2; t1.position.y = 1.15; t1.scale.setScalar(1.18); g.add(t1);
        const c = new THREE.Mesh(capGeo, stone); c.position.y = COLH - 0.65; g.add(c);
        const t2 = new THREE.Mesh(torGeo, bronze); t2.rotation.x = Math.PI / 2; t2.position.y = COLH - 1.35; t2.scale.setScalar(1.05); g.add(t2);
        const ab = new THREE.Mesh(abGeo, stone); ab.position.y = COLH + 0.35; g.add(ab);
        S.add(g);
        // banner
        const bn = new THREE.Mesh(new THREE.PlaneGeometry(1.9, 8.2, 1, 14), bannerMat); bn.position.set(sx * (COLX - 1.15), COLH - 5.6, -z); bn.rotation.y = sx * Math.PI / 2; (bn.userData as any).base = (bn.geometry.attributes.position as THREE.BufferAttribute).array.slice(); (bn.userData as any).seed = ti; S.add(bn); this.banners.push(bn);
        // brazier
        const bz = new THREE.Group(); bz.position.set(sx * (COLX - 1.9), 0, -z - 1.3);
        const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.22, 4.4, 10), bronze); stem.position.y = 2.2; bz.add(stem);
        const bowl = new THREE.Mesh(new THREE.CylinderGeometry(0.6, 0.28, 0.5, 14), bronze); bowl.position.y = 4.6; bz.add(bowl);
        S.add(bz);
        const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: flameTex, color: 0xffa050, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true })); sp.position.set(bz.position.x, 5.3, bz.position.z); sp.scale.set(1.6, 2.4, 1); S.add(sp);
        const pl = new THREE.PointLight(0xff9a48, 8, 24, 1.8); pl.position.set(bz.position.x, 5.4, bz.position.z); S.add(pl);
        this.torch.push({ l: pl, s: sp }); ti++;
      }
    }
    // longitudinal ribs
    for (const x of [-COLX, COLX]) { const r = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.8, 100), stone); r.position.set(x, COLH + 0.9, -29); S.add(r); }
    const ridge = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.6, 100), stone); ridge.position.set(0, COLH + 14.4, -29); S.add(ridge);

    // windows + god rays
    const wTex = windowTex();
    const shape = new THREE.Shape(); const hw = 2.1; shape.moveTo(-hw, 0); shape.lineTo(hw, 0); shape.lineTo(hw, 9.5); shape.absarc(0, 9.5, hw, 0, Math.PI, false); shape.lineTo(-hw, 0);
    const wGeo = new THREE.ShapeGeometry(shape);
    const uv = wGeo.attributes.uv as THREE.BufferAttribute, pos = wGeo.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < uv.count; i++) uv.setXY(i, (pos.getX(i) + hw) / (2 * hw), pos.getY(i) / (9.5 + hw));
    const frameShape = new THREE.Shape(); frameShape.moveTo(-hw - 0.3, -0.2); frameShape.lineTo(hw + 0.3, -0.2); frameShape.lineTo(hw + 0.3, 9.5); frameShape.absarc(0, 9.5, hw + 0.3, 0, Math.PI, false); frameShape.lineTo(-hw - 0.3, -0.2);
    const hole = new THREE.Path(); hole.moveTo(-hw, 0); hole.lineTo(hw, 0); hole.lineTo(hw, 9.5); hole.absarc(0, 9.5, hw, 0, Math.PI, false); hole.lineTo(-hw, 0); frameShape.holes.push(hole);
    const frameGeo = new THREE.ExtrudeGeometry(frameShape, { depth: 0.5, bevelEnabled: false });
    for (const sx of [-1, 1]) for (const z of WZ) {
      const m = new THREE.MeshBasicMaterial({ map: wTex, color: 0x111122 }); this.winMats.push(m);
      const w = new THREE.Mesh(wGeo, m); w.position.set(sx * 13.95, 6, -z); w.rotation.y = -sx * Math.PI / 2; S.add(w);
      const fr = new THREE.Mesh(frameGeo, bronze); fr.position.set(sx * 13.85, 6, -z); fr.rotation.y = -sx * Math.PI / 2; S.add(fr);
      if (z % 16 === 8 || z === 64) {
        const rm = new THREE.MeshBasicMaterial({ color: 0xffd9a0, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, vertexColors: true }); this.rayMats.push(rm);
        const gm = new THREE.BufferGeometry();
        const a = new THREE.Vector3(sx * 13.7, 6, -z - 2.1), b = new THREE.Vector3(sx * 13.7, 6, -z + 2.1), c = new THREE.Vector3(sx * 13.7, 15.5, -z + 1.6), d = new THREE.Vector3(sx * 13.7, 15.5, -z - 1.6);
        const e = new THREE.Vector3(sx * 3, 0.05, -z + 6), f = new THREE.Vector3(sx * 3, 0.05, -z - 3), g2 = new THREE.Vector3(sx * 9, 0.05, -z - 3), h = new THREE.Vector3(sx * 9, 0.05, -z + 6);
        const v = [a, b, h, a, h, g2, d, c, f, c, e, f, a, d, g2, a, g2, f, b, c, e, b, e, h, ...[a, b, c, a, c, d]];
        const col: number[] = [];
        v.forEach(p => { const k = THREE.MathUtils.clamp((p.y - 0.05) / 15.5, 0, 1); col.push(1, 0.85, 0.62, k * 0.9 + 0.1); });
        gm.setAttribute('position', new THREE.Float32BufferAttribute(v.flatMap(p => [p.x, p.y, p.z]), 3)); gm.setAttribute('color', new THREE.Float32BufferAttribute(col, 4));
        S.add(new THREE.Mesh(gm, rm));
      }
    }

    // dais + throne
    const tiers = [{ z: 51, h: 0.6, hw: 7.4 }, { z: 53.2, h: 1.2, hw: 6.6 }, { z: 55.4, h: 1.8, hw: 5.8 }];
    const edgeMat = new THREE.MeshBasicMaterial({ color: 0x4af0e0 }); this.inlayMats.push(edgeMat);
    tiers.forEach(t => {
      const d = 66 - t.z; const m = new THREE.Mesh(new THREE.BoxGeometry(t.hw * 2, t.h, d), stone); m.position.set(0, t.h / 2, -(t.z + d / 2)); S.add(m);
      const e = new THREE.Mesh(new THREE.BoxGeometry(t.hw * 2, 0.06, 0.1), edgeMat); e.position.set(0, t.h + 0.01, -t.z); S.add(e);
    });
    const pts: [number, number][] = [[-2.4, 1.8], [-2.8, 7], [-3.4, 9.4], [-2.2, 9], [-1.9, 13.4], [-1, 10.6], [0, 15.2], [1, 10.6], [1.9, 13.4], [2.2, 9], [3.4, 9.4], [2.8, 7], [2.4, 1.8]];
    const ts = new THREE.Shape(pts.map(([x, y]) => new THREE.Vector2(x, y)));
    const tGeo = new THREE.ExtrudeGeometry(ts, { depth: 0.9, bevelEnabled: true, bevelSize: 0.1, bevelThickness: 0.1, bevelSegments: 2 });
    const tb = new THREE.Mesh(tGeo, obsidian); tb.position.set(0, 0, -63); S.add(tb);
    this.haloMat = new THREE.MeshBasicMaterial({ color: 0x4af0e0, side: THREE.BackSide }); const halo = new THREE.Mesh(tGeo, this.haloMat); halo.position.set(0, -0.15, -63.1); halo.scale.set(1.045, 1.025, 1); S.add(halo);
    for (const x of [-1.4, 0, 1.4]) { const m = new THREE.MeshBasicMaterial({ color: 0x4af0e0 }); this.inlayMats.push(m); const l = new THREE.Mesh(new THREE.BoxGeometry(0.07, x === 0 ? 11 : 8, 0.05), m); l.position.set(x, x === 0 ? 8 : 6.3, -62.05); S.add(l); }
    for (const sx of [-1, 1]) { const a = new THREE.Mesh(new THREE.BoxGeometry(0.8, 2.6, 3.4), obsidian); a.position.set(sx * 2.4, 3.1, -60); S.add(a); const cap = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.12, 3.5), bronze); cap.position.set(sx * 2.4, 4.45, -60); S.add(cap); }
    const seat = new THREE.Mesh(new THREE.BoxGeometry(4, 0.6, 3.6), obsidian); seat.position.set(0, 2.1, -61); S.add(seat);
    this.ring = new THREE.Mesh(new THREE.TorusGeometry(5.2, 0.06, 8, 96), new THREE.MeshBasicMaterial({ color: 0x6ff2e6 })); this.ring.position.set(0, 9, -64.4); S.add(this.ring);

    // particles
    const dg = new THREE.BufferGeometry(); dg.setAttribute('position', new THREE.BufferAttribute(new Float32Array(320 * 3), 3));
    this.dust = new THREE.Points(dg, new THREE.PointsMaterial({ map: glowTex(), size: 0.22, color: 0xffe2b8, transparent: true, opacity: 0.5, depthWrite: false, blending: THREE.AdditiveBlending })); this.dust.frustumCulled = false; S.add(this.dust);
    const eg = new THREE.BufferGeometry(); eg.setAttribute('position', new THREE.BufferAttribute(new Float32Array(90 * 3), 3));
    this.embers = new THREE.Points(eg, new THREE.PointsMaterial({ map: glowTex(), size: 0.18, color: 0xff9a40, transparent: true, opacity: 0.9, depthWrite: false, blending: THREE.AdditiveBlending })); this.embers.frustumCulled = false; S.add(this.embers);
  }

  /** deterministic render of time t */
  render(cam: Cam, t: number, lit: number) {
    const { W, H } = this;
    const c = this.camera;
    c.position.set(cam.x, cam.y, -cam.z);
    c.fov = THREE.MathUtils.radToDeg(2 * Math.atan(H / (2 * cam.f * W)));
    c.setViewOffset(W, H, 0, -cam.tilt * H, W, H);
    c.updateProjectionMatrix(); c.updateMatrixWorld();

    this.hemi.intensity = 0.22 + 0.25 * lit; this.sun.intensity = 1.8 * lit; this.spot.intensity = 22 * lit; this.throneL.intensity = 30 + 70 * lit; this.fill.intensity = 3 + 10 * lit;
    this.runeMat.emissiveIntensity = 0.12 + 0.8 * lit;
    const wk = 0.06 + 0.7 * lit; this.winMats.forEach(m => m.color.setRGB(wk, wk, wk * 0.95));
    const rk = 0.12 + 0.88 * lit; this.roseMat.color.setRGB(0.18 * rk + 0.05, 0.17 * rk + 0.05, 0.2 * rk + 0.05).multiplyScalar(1 + lit * 1.4);
    this.rayMats.forEach(m => { m.opacity = 0.09 * lit * (0.75 + 0.25 * Math.sin(t * 0.6)); });
    this.inlayMats.forEach(m => m.color.setRGB(0.1 + 0.9 * lit, 0.45 + 0.55 * lit, 0.42 + 0.5 * lit).multiplyScalar(1 + lit * 0.3));
    this.haloMat.color.setRGB(0.08 + 0.2 * lit, 0.3 + 0.7 * lit, 0.28 + 0.6 * lit);
    this.ring.rotation.z = t * 0.12; this.ring.rotation.y = Math.sin(t * 0.2) * 0.2;
    this.torch.forEach((o, i) => {
      const fl = 0.78 + 0.22 * noise(t * 9 + i * 3.1, i) + 0.08 * Math.sin(t * 23 + i);
      const k = (0.3 + 0.7 * lit) * fl; o.l.intensity = 7 * k; o.s.material.opacity = 0.55 + 0.45 * k; o.s.scale.set(1.2 + 0.8 * k, 1.8 + 1.2 * k, 1);
    });
    this.banners.forEach(b => {
      const base = (b.userData as any).base as Float32Array, seed = (b.userData as any).seed as number;
      const p = b.geometry.attributes.position as THREE.BufferAttribute;
      for (let i = 0; i < p.count; i++) { const y = base[i * 3 + 1]; const k = (4.1 - y) / 8.2; p.setZ(i, Math.sin(t * 1.1 + seed + y * 0.7) * 0.18 * k * k + Math.sin(t * 2.3 + seed * 2 + y) * 0.04 * k); }
      p.needsUpdate = true;
    });
    // dust (deterministic drift) and embers
    const dp = this.dust.geometry.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < 320; i++) dp.setXYZ(i, (hash(i * 1.7) - 0.5) * 26 + Math.sin(t * 0.12 + i) * 0.8, 1 + ((hash(i * 4.1) * 16 + t * (0.15 + hash(i) * 0.25)) % 16), -(hash(i * 9.3) * 82 - 12));
    dp.needsUpdate = true; (this.dust.material as THREE.PointsMaterial).opacity = 0.18 + 0.5 * lit;
    const ep = this.embers.geometry.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < 90; i++) { const o = this.torch[i % this.torch.length].l.position; const life = (t * (0.35 + hash(i) * 0.3) + hash(i * 3)) % 1; ep.setXYZ(i, o.x + Math.sin(life * 6 + i) * 0.5, 5.4 + life * 6, o.z); }
    ep.needsUpdate = true;
    this.bloom.strength = 0.28 + 0.3 * lit; this.bloom.threshold = 0.88;
    this.composer.render();
  }
}
