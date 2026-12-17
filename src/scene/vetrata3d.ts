import * as THREE from 'three';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js';
import { hash, TAU } from '../core/math';
import type { Cam } from './camera';
import type { Set3D } from './set3d';

/**
 * VETRATA – the glass city at dawn (original set). Authoring coordinates match the 2D camera model
 * (x right, y up, Z forward; three-z = −Z). A person is ≈3.7 units tall.
 * The tram cable at Z = 58 is where the acrobat walks: cableY(x).
 */
/** parade front (Z) at time t: the ceremonial float and its guards advance toward the camera */
export const paradeZ = (t: number) => 100 - 2.6 * t;
export const cableY = (x: number, base = 8, k = 3, span = 34) => base + k * (x / span) ** 2;

function canvasTex(w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, repeat = false, srgb = true) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d')!);
  const t = new THREE.CanvasTexture(c);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping;
  return t;
}
const glowTex = () => canvasTex(64, 64, g => { const r = g.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.2, 'rgba(255,255,255,.6)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 64, 64); });

const skyTex = () => canvasTex(1024, 512, g => {
  const gr = g.createLinearGradient(0, 0, 0, 512);
  gr.addColorStop(0, '#2c4f96'); gr.addColorStop(0.28, '#5f8fcf'); gr.addColorStop(0.42, '#bcc8e2'); gr.addColorStop(0.49, '#ffd2a0'); gr.addColorStop(0.55, '#f6c58f'); gr.addColorStop(1, '#d8b08a');
  g.fillStyle = gr; g.fillRect(0, 0, 1024, 512);
  for (let i = 0; i < 46; i++) { // soft streaky clouds lit from below by the sun
    const x = hash(i * 2.3) * 1024, y = 110 + hash(i * 5.1) * 120, w = 80 + hash(i * 7.7) * 220, h = 6 + hash(i * 3.9) * 14;
    const r = g.createRadialGradient(x, y, 0, x, y, w); r.addColorStop(0, `rgba(255,${190 + (y / 3) | 0},150,${0.18 + 0.16 * hash(i)})`); r.addColorStop(1, 'rgba(255,200,150,0)');
    g.save(); g.translate(x, y); g.scale(1, h / w); g.translate(-x, -y); g.fillStyle = r; g.fillRect(x - w, y - w, w * 2, w * 2); g.restore();
  }
});
const pavingTex = () => canvasTex(512, 512, g => {
  g.fillStyle = '#d6c6a8'; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 5000; i++) { const v = hash(i * 1.3) * 46 - 22; g.fillStyle = `rgba(${v > 0 ? 255 : 90},${v > 0 ? 245 : 70},${v > 0 ? 225 : 50},${Math.abs(v) / 200})`; g.fillRect(hash(i * 3.1) * 512, hash(i * 7.9) * 512, 1 + hash(i) * 3, 1 + hash(i + 9) * 3); }
  g.strokeStyle = 'rgba(80,60,40,.38)'; g.lineWidth = 3;
  for (let i = 0; i <= 4; i++) { g.beginPath(); g.moveTo(0, i * 128); g.lineTo(512, i * 128); g.moveTo(i * 128, 0); g.lineTo(i * 128, 512); g.stroke(); }
  g.strokeStyle = 'rgba(255,240,210,.35)'; g.lineWidth = 1.5;
  for (let i = 0; i <= 4; i++) { g.beginPath(); g.moveTo(0, i * 128 + 3); g.lineTo(512, i * 128 + 3); g.stroke(); }
}, true);
const glassTex = () => canvasTex(256, 512, g => {
  const gr = g.createLinearGradient(0, 0, 0, 512); gr.addColorStop(0, '#d8f4ee'); gr.addColorStop(0.5, '#a8dcd8'); gr.addColorStop(1, '#7fb8c8'); g.fillStyle = gr; g.fillRect(0, 0, 256, 512);
  for (let y = 0; y < 16; y++) for (let x = 0; x < 8; x++) {
    const lit = hash(x * 7 + y * 13) > 0.94;
    g.fillStyle = lit ? 'rgba(255,226,170,.7)' : `rgba(${70 + hash(x + y * 3) * 25},${120 + hash(y) * 25},${150 + hash(x * 2) * 25},.2)`;
    g.fillRect(x * 32 + 3, y * 32 + 3, 26, 26);
  }
  g.strokeStyle = 'rgba(255,255,255,.7)'; g.lineWidth = 2; for (let i = 0; i <= 8; i++) { g.beginPath(); g.moveTo(i * 32, 0); g.lineTo(i * 32, 512); g.stroke(); }
  for (let i = 0; i <= 16; i += 4) { g.lineWidth = 5; g.strokeStyle = 'rgba(30,70,90,.7)'; g.beginPath(); g.moveTo(0, i * 32); g.lineTo(256, i * 32); g.stroke(); }
}, true);
const awningTex = (a: string, b: string) => canvasTex(128, 64, g => { for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? b : a; g.fillRect(i * 16, 0, 16, 64); } const sh = g.createLinearGradient(0, 0, 0, 64); sh.addColorStop(0, 'rgba(255,255,255,.25)'); sh.addColorStop(1, 'rgba(0,0,0,.25)'); g.fillStyle = sh; g.fillRect(0, 0, 128, 64); }, true);
const screenTex = (line1: string, line2: string, tone: string) => canvasTex(512, 288, g => {
  const gr = g.createLinearGradient(0, 0, 512, 288); gr.addColorStop(0, '#1b1530'); gr.addColorStop(1, '#2d2342'); g.fillStyle = gr; g.fillRect(0, 0, 512, 288);
  // bronze mask of the sovereign
  g.save(); g.translate(110, 150);
  const mg = g.createLinearGradient(-50, -80, 50, 90); mg.addColorStop(0, '#f1c987'); mg.addColorStop(0.5, '#b98443'); mg.addColorStop(1, '#6e4a22');
  g.fillStyle = mg; g.beginPath(); g.moveTo(0, -92); g.bezierCurveTo(58, -88, 66, -20, 52, 30); g.bezierCurveTo(40, 78, 16, 98, 0, 104); g.bezierCurveTo(-16, 98, -40, 78, -52, 30); g.bezierCurveTo(-66, -20, -58, -88, 0, -92); g.fill();
  g.strokeStyle = 'rgba(40,20,0,.6)'; g.lineWidth = 2.5; g.beginPath(); g.moveTo(0, -92); g.lineTo(0, -46); g.moveTo(-40, -30); g.lineTo(-12, 4); g.moveTo(40, -30); g.lineTo(12, 4); g.stroke();
  g.fillStyle = tone; g.shadowColor = tone; g.shadowBlur = 14; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(s * 22, -14, 15, 5, s * 0.25, 0, TAU); g.fill(); }
  g.restore();
  g.fillStyle = '#fff3d6'; g.font = '700 30px system-ui,sans-serif'; g.textAlign = 'left'; g.fillText(line1, 210, 130);
  g.fillStyle = tone; g.font = '600 20px system-ui,sans-serif'; g.fillText(line2, 210, 168);
  g.fillStyle = 'rgba(255,255,255,.07)'; for (let y = 0; y < 288; y += 4) g.fillRect(0, y, 512, 1);
});
const plaqueTex = () => canvasTex(256, 96, g => {
  g.fillStyle = '#7b5a2c'; g.fillRect(0, 0, 256, 96);
  g.fillStyle = '#c99b55'; g.font = '700 16px serif'; g.textAlign = 'center'; g.fillText('A COLUI CHE HA CUCITO IL MONDO', 128, 34);
  g.fillStyle = 'rgba(40,24,8,.9)'; g.fillRect(70, 52, 116, 26);                    // a name chiselled away
  for (let i = 0; i < 26; i++) { g.strokeStyle = `rgba(210,170,100,${0.2 + hash(i) * 0.3})`; g.beginPath(); g.moveTo(72 + hash(i * 3) * 110, 54 + hash(i * 5) * 22); g.lineTo(72 + hash(i * 7) * 110, 54 + hash(i * 9) * 22); g.stroke(); }
  g.strokeStyle = '#2b1b08'; g.lineWidth = 5; g.strokeRect(2, 2, 252, 92);
});

export class Vetrata3D implements Set3D {
  renderer: THREE.WebGLRenderer; scene = new THREE.Scene(); camera = new THREE.PerspectiveCamera(50, 16 / 9, 0.1, 1200);
  composer: EffectComposer; bloom: UnrealBloomPass;
  private sky!: THREE.Mesh; private sunSprite!: THREE.Sprite; private sunDisc!: THREE.Mesh;
  private sun!: THREE.DirectionalLight; private hemi!: THREE.HemisphereLight; private key!: THREE.DirectionalLight;
  private tram!: THREE.Group; private tram2!: THREE.Group;
  private crowdBody!: THREE.InstancedMesh; private crowdHead!: THREE.InstancedMesh;
  private crowd: { lane: number; z0: number; dir: number; h: number; ph: number }[] = [];
  private screens: THREE.MeshBasicMaterial[] = []; private flags: THREE.Mesh[] = []; private motes!: THREE.Points;
  private W = 1; private H = 1;
  private tmp = new THREE.Object3D();

  private float?: THREE.Group; private guards?: { body: THREE.InstancedMesh; head: THREE.InstancedMesh; spear: THREE.InstancedMesh; n: number };
  constructor(public canvas: HTMLCanvasElement, private opts: { parade?: boolean } = {}) {
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping; this.renderer.toneMappingExposure = 0.78;
    this.scene.fog = new THREE.FogExp2(0xe9bf98, 0.0026);
    this.build();
    this.composer = new EffectComposer(this.renderer);
    this.composer.addPass(new RenderPass(this.scene, this.camera));
    this.bloom = new UnrealBloomPass(new THREE.Vector2(512, 288), 0.35, 0.8, 0.86);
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
    // sky dome + environment reflections from it
    const skyMat = new THREE.MeshBasicMaterial({ map: skyTex(), side: THREE.BackSide, fog: false });
    this.sky = new THREE.Mesh(new THREE.SphereGeometry(900, 48, 24), skyMat); S.add(this.sky);
    const pm = new THREE.PMREMGenerator(this.renderer);
    const envScene = new THREE.Scene(); envScene.add(new THREE.Mesh(new THREE.SphereGeometry(50, 32, 16), skyMat.clone()));
    S.environment = pm.fromScene(envScene, 0.02).texture; pm.dispose();

    this.hemi = new THREE.HemisphereLight(0xcfe0ff, 0xd8b890, 0.9); S.add(this.hemi);
    this.sun = new THREE.DirectionalLight(0xffc37a, 2.4); this.sun.position.set(-70, 60, -300); S.add(this.sun);
    this.key = new THREE.DirectionalLight(0xfff0dc, 1.2); this.key.position.set(40, 50, 120); S.add(this.key);       // soft light from the camera side
    // the bronze sun that never sets
    this.sunDisc = new THREE.Mesh(new THREE.CircleGeometry(15, 48), new THREE.MeshBasicMaterial({ color: 0xffd08a, fog: false })); this.sunDisc.position.set(-70, 60, -420); S.add(this.sunDisc);
    this.sunSprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: 0xff9a40, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, fog: false })); this.sunSprite.scale.set(150, 150, 1); this.sunSprite.position.copy(this.sunDisc.position); S.add(this.sunSprite);

    // ground
    const pave = pavingTex(); pave.repeat.set(40, 70);
    const ground = new THREE.Mesh(new THREE.PlaneGeometry(160, 280), this.mat({ map: pave, color: 0xffffff, roughness: 0.62, metalness: 0.05, envMapIntensity: 0.5 }));
    ground.rotation.x = -Math.PI / 2; ground.position.set(0, 0, -60); S.add(ground);
    const bronze = this.mat({ color: 0xc89a54, roughness: 0.3, metalness: 0.9 });
    const axis = new THREE.Mesh(new THREE.PlaneGeometry(0.7, 200), bronze); axis.rotation.x = -Math.PI / 2; axis.position.set(0, 0.03, -55); S.add(axis);
    for (const r of [14, 20]) { const ring = new THREE.Mesh(new THREE.RingGeometry(r, r + 0.5, 96), bronze); ring.rotation.x = -Math.PI / 2; ring.position.set(0, 0.03, -104); S.add(ring); }

    this.buildTowers(); this.buildCables(); this.buildStalls(); this.buildStatue(bronze); this.buildScreens(); this.buildCrowd(); this.buildMotes(); if (this.opts.parade) this.buildParade(bronze);
  }

  private buildTowers() {
    const S = this.scene; const gt = glassTex();
    const tints = [0xcdeee8, 0xb4d8f2, 0xe9d9d2, 0xd2eee6, 0xc4dcf4];
    const mats = tints.map(c => this.mat({ color: c, map: gt, metalness: 0.75, roughness: 0.12, envMapIntensity: 1.5, emissive: 0x6a5a3c, emissiveMap: gt, emissiveIntensity: 0.18 }));
    const frame = this.mat({ color: 0x3a4a5a, metalness: 0.9, roughness: 0.3 });
    const make = (x: number, Z: number, r: number, h: number, sides: number, taper: number, mi: number, spire: boolean) => {
      const g = new THREE.CylinderGeometry(r * taper, r, h, sides, 1);
      const uv = g.attributes.uv as THREE.BufferAttribute; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * sides * 1.4, uv.getY(i) * h / 10);
      const m = new THREE.Mesh(g, mats[mi % mats.length]); m.position.set(x, h / 2, -Z); m.rotation.y = Math.PI / sides + hash(x + Z) * 0.3; S.add(m);
      const cap = new THREE.Mesh(new THREE.CylinderGeometry(r * taper * 0.9, r * taper * 1.04, 1.2, sides), frame); cap.position.set(x, h + 0.2, -Z); cap.rotation.y = m.rotation.y; S.add(cap);
      if (spire) { const sp = new THREE.Mesh(new THREE.ConeGeometry(r * taper * 0.8, h * 0.28, sides), mats[(mi + 1) % mats.length]); sp.position.set(x, h + h * 0.14 + 0.8, -Z); sp.rotation.y = m.rotation.y; S.add(sp); }
    };
    // the two cable-bearing towers at Z=58 (cable ends at x = ±34)
    make(-41, 58, 9, 56, 4, 0.7, 0, true); make(41, 58, 9, 62, 4, 0.7, 1, true);
    let n = 0;
    for (const sx of [-1, 1]) for (let i = 0; i < 14; i++) {
      const Z = 4 + i * 12 + hash(i * 3 + sx) * 6; const x = sx * (36 + hash(i * 7 + sx * 5) * 18);
      if (Z > 44 && Z < 72 && Math.abs(x) < 52) continue;
      const h = 40 + hash(i * 11 + sx) * 62; make(x, Z, 6 + hash(i * 13) * 4, h, [4, 6, 3, 5][n % 4], 0.5 + hash(i * 17) * 0.3, n++, n % 3 !== 0);
    }
    // distant skyline in the haze
    for (let i = 0; i < 26; i++) { const x = (i - 13) * 20 + hash(i * 3) * 10; make(x, 150 + hash(i * 5) * 40, 7 + hash(i) * 5, 50 + hash(i * 9) * 70, 4 + (i % 3), 0.55, i, true); }
  }

  private buildCables() {
    const S = this.scene; const cableMat = this.mat({ color: 0x3a3f4a, metalness: 0.9, roughness: 0.35 });
    const cable = (Z: number, base: number, k: number, span: number, thick = 0.07) => {
      const pts = Array.from({ length: 41 }, (_, i) => { const x = -span + (i / 40) * span * 2; return new THREE.Vector3(x, cableY(x, base, k, span), -Z); });
      const m = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 80, thick, 6), cableMat); S.add(m);
    };
    cable(58, 8, 3, 34, 0.09); cable(80, 30, 4, 40); cable(80.6, 30, 4, 40); cable(94, 38, 6, 44); cable(40, 13, 2.5, 30, 0.05);
    // bunting along the walking cable (the colours of the Case: Ritmo violet, Pane amber, Ombra slate)
    const cols = [0x9a6cff, 0xffb347, 0x6f8196];
    const gTri = new THREE.BufferGeometry(); gTri.setAttribute('position', new THREE.Float32BufferAttribute([-0.55, 0, 0, 0.55, 0, 0, 0, -1.3, 0], 3)); gTri.computeVertexNormals();
    for (let i = -14; i <= 14; i++) { if (Math.abs(i * 2.1 + 0.6) < 4.6) continue; const x = i * 2.1, f = new THREE.Mesh(gTri, new THREE.MeshBasicMaterial({ color: cols[(i + 14) % 3], side: THREE.DoubleSide })); f.position.set(x, cableY(x, 8, 3, 34) - 0.05, -58); f.rotation.z = Math.atan2(6 * x / 34 ** 2 * 1, 1) * 0.6; this.flags.push(f); S.add(f); }
    // trams: a long glass car hanging from the cable
    const mk = (len: number) => {
      const g = new THREE.Group();
      const body = new THREE.Mesh(new THREE.BoxGeometry(len, 3.4, 4.2), this.mat({ color: 0xf2efe6, metalness: 0.5, roughness: 0.25 })); g.add(body);
      const glass = new THREE.Mesh(new THREE.BoxGeometry(len - 1, 1.5, 4.3), new THREE.MeshBasicMaterial({ color: 0xffe2a8 })); glass.position.y = 0.45; g.add(glass);
      for (let i = 0; i < Math.floor(len / 2.5); i++) { const mullion = new THREE.Mesh(new THREE.BoxGeometry(0.16, 1.55, 4.4), frameMat); mullion.position.set(-len / 2 + 1.2 + i * 2.5, 0.45, 0); g.add(mullion); }
      const stripe = new THREE.Mesh(new THREE.BoxGeometry(len + 0.05, 0.35, 4.25), new THREE.MeshBasicMaterial({ color: 0x2fd6c8 })); stripe.position.y = -1.2; g.add(stripe);
      const arm = new THREE.Mesh(new THREE.BoxGeometry(0.18, 2.4, 0.18), cableMat); arm.position.y = 2.8; g.add(arm);
      S.add(g); return g;
    };
    const frameMat = this.mat({ color: 0x23323f, metalness: 0.9, roughness: 0.3 });
    this.tram = mk(14); this.tram2 = mk(9);
  }

  private buildStalls() {
    const S = this.scene;
    const wood = this.mat({ color: 0x8a5a32, roughness: 0.8 });
    const crateGeo = new THREE.BoxGeometry(1.1, 0.8, 1.1);
    const fruit = [0xd8352d, 0xf0a030, 0x7cc04a]; const fruitGeo = new THREE.SphereGeometry(0.2, 8, 8);
    const awnings = [['#8a5cff', '#e9dcff'], ['#ffb347', '#fff1d4'], ['#6f8196', '#dfe6ee'], ['#e0553c', '#ffe3d6']];
    let k = 0;
    for (const sx of [-1, 1]) for (let i = 0; i < 9; i++) for (const off of [0, 7]) {
      const Z = 22 + i * 9.5 + hash(i * 3 + off) * 2, x = sx * (14 + off + hash(i + off) * 1.2);
      if (Z > 50 && Z < 66 && off === 0) continue;                         // keep the central action clear
      const [a, b] = awnings[k++ % 4]; const g = new THREE.Group(); g.position.set(x, 0, -Z); g.rotation.y = sx * Math.PI / 2 * -1 + (hash(k) - 0.5) * 0.12;
      const counter = new THREE.Mesh(new THREE.BoxGeometry(4.2, 1.5, 1.7), wood); counter.position.y = 0.75; g.add(counter);
      const top = new THREE.Mesh(new THREE.BoxGeometry(4.4, 0.12, 1.9), this.mat({ color: 0xdcc9a8, roughness: 0.6 })); top.position.y = 1.55; g.add(top);
      for (const px of [-2, 2]) { const post = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 3.6, 8), wood); post.position.set(px, 1.8, 0.8); g.add(post); }
      const tx = awningTex(a, b); tx.repeat.set(1, 1);
      const aw = new THREE.Mesh(new THREE.BoxGeometry(4.8, 0.12, 2.8), this.mat({ map: tx, roughness: 0.9, side: THREE.DoubleSide })); aw.position.set(0, 3.5, 0.55); aw.rotation.x = 0.28; g.add(aw);
      const fr = new THREE.Mesh(new THREE.BoxGeometry(4.8, 0.55, 0.06), this.mat({ map: tx, roughness: 0.9 })); fr.position.set(0, 3.1, 1.85); fr.rotation.x = 0.1; g.add(fr);
      for (let c = 0; c < 3; c++) { const cr = new THREE.Mesh(crateGeo, wood); cr.position.set(-1.4 + c * 1.4, 1.95, -0.05); cr.scale.y = 0.35; g.add(cr); for (let j = 0; j < 7; j++) { const f = new THREE.Mesh(fruitGeo, new THREE.MeshStandardMaterial({ color: fruit[(c + j) % 3], roughness: 0.4 })); f.position.set(-1.4 + c * 1.4 + (hash(j + c * 5 + i) - 0.5) * 0.8, 2.22 + hash(j * 3 + c) * 0.1, (hash(j * 7 + c) - 0.5) * 0.7); g.add(f); } }
      S.add(g);
    }
  }

  private buildStatue(bronze: THREE.MeshStandardMaterial) {
    const S = this.scene; const Z = 112; const g = new THREE.Group(); g.position.set(0, 0, -Z); g.scale.setScalar(0.85);
    const stone = this.mat({ color: 0xcdbfa6, roughness: 0.6 });
    const steps = [[22, 1.6], [17, 1.6], [12, 1.8]]; let y = 0;
    for (const [w, h] of steps) { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, w), stone); b.position.y = y + h / 2; y += h; g.add(b); }
    const ped = new THREE.Mesh(new THREE.BoxGeometry(8, 8, 8), stone); ped.position.y = y + 4; g.add(ped); y += 8;
    const plaque = new THREE.Mesh(new THREE.PlaneGeometry(6.4, 2.4), new THREE.MeshBasicMaterial({ map: plaqueTex() })); plaque.position.set(0, 4.6 + 4.8, 4.04); plaque.position.y = 4 + 5.2; g.add(plaque);
    // robed figure: narrow tall robe, pauldrons, arms along the body, a bronze mask and the disc of the bronze sun behind the head
    const prof = [[0, 0], [4.6, 0], [4.2, 2], [3.2, 9], [2.5, 16], [2.3, 19], [1.2, 21.2], [0, 21.4]].map(([r, h]) => new THREE.Vector2(r, h));
    const robe = new THREE.Mesh(new THREE.LatheGeometry(prof, 28), bronze); robe.position.y = y; g.add(robe);
    const shoulders = new THREE.Mesh(new THREE.SphereGeometry(1, 20, 12), bronze); shoulders.scale.set(4.6, 1.4, 2.0); shoulders.position.y = y + 20.2; g.add(shoulders);
    for (const s of [-1, 1]) { const arm = new THREE.Mesh(new THREE.CylinderGeometry(0.85, 0.7, 12, 12), bronze); arm.position.set(s * 4.5, y + 14.2, 0.2); arm.rotation.z = s * 0.06; g.add(arm); const hand = new THREE.Mesh(new THREE.SphereGeometry(0.85, 12, 10), bronze); hand.position.set(s * 4.7, y + 7.9, 0.3); g.add(hand); }
    const head = new THREE.Mesh(new THREE.SphereGeometry(1.45, 20, 16), bronze); head.scale.set(1, 1.3, 1.05); head.position.y = y + 22.9; g.add(head);
    const mask = new THREE.Mesh(new THREE.SphereGeometry(1.5, 20, 16, -0.8, 1.6, 0.3, 2.4), this.mat({ color: 0xe0b46c, roughness: 0.22, metalness: 1 })); mask.scale.set(1, 1.3, 1.05); mask.position.y = y + 22.9; mask.rotation.y = Math.PI; g.add(mask);
    for (const s of [-1, 1]) { const eye = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.1, 0.1), new THREE.MeshBasicMaterial({ color: 0x6ff2e6 })); eye.position.set(s * 0.6, y + 23.2, 1.55); g.add(eye); }
    const disc = new THREE.Mesh(new THREE.CircleGeometry(4.6, 40), this.mat({ color: 0xd6a85c, roughness: 0.25, metalness: 1, side: THREE.DoubleSide })); disc.position.set(0, y + 23, -1.4); g.add(disc);
    const rim = new THREE.Mesh(new THREE.TorusGeometry(4.6, 0.2, 10, 64), bronze); rim.position.copy(disc.position); g.add(rim);
    S.add(g);
  }

  private buildScreens() {
    const S = this.scene;
    const defs: [number, number, number, string, string, string][] = [
      [-1, 34, 33, 'MOSAICA VI PROTEGGE.', 'Case: Ritmo · Pane · Ombra', '#6ff2e6'],
      [1, 34, 78, 'MOSAICA VI RICORDA.', 'La memoria è un peso.', '#ffb347'],
      [-1, 34.5, 78, 'LASCIALA A CHI LA PORTA', 'per voi.', '#9a6cff'],
      [1, 34, 30, 'PARATA DELL’ORDINE', 'Oggi, ore dodici.', '#6ff2e6'],
    ];
    for (const [sx, x, Z, a, b, tone] of defs) {
      const m = new THREE.MeshBasicMaterial({ map: screenTex(a, b, tone), color: 0xffffff, toneMapped: false }); this.screens.push(m);
      const p = new THREE.Mesh(new THREE.PlaneGeometry(16, 9), m); p.position.set(sx * x, 28 + (Z % 5), -Z); p.rotation.y = -sx * Math.PI / 2; S.add(p);
      const fr = new THREE.Mesh(new THREE.BoxGeometry(16.6, 9.6, 0.5), this.mat({ color: 0x303844, metalness: 0.9, roughness: 0.3 })); fr.position.copy(p.position); fr.position.x += sx * 0.35; fr.rotation.y = p.rotation.y; S.add(fr);
    }
  }

  private buildCrowd() {
    const N = 240;
    const bodyGeo = new THREE.CylinderGeometry(0.5, 0.72, 2.5, 8), headGeo = new THREE.SphereGeometry(0.5, 10, 8);
    this.crowdBody = new THREE.InstancedMesh(bodyGeo, this.mat({ roughness: 0.85 }), N); this.crowdHead = new THREE.InstancedMesh(headGeo, this.mat({ roughness: 0.7 }), N);
    const palette = [0x6b5a48, 0x4f6270, 0x7a4f4a, 0x56604a, 0x8a7a5e, 0x3f4b66, 0x9a8f80, 0x5a4a66];
    const skins = [0xf0cfae, 0xd9a577, 0xa8714b, 0x7a4b2e, 0xf6dcc0];
    let n = 0;
    for (let lane = -10; lane <= 10 && n < N; lane++) for (let row = 0; row < 24 && n < N; row++) {
      const hh = hash(lane * 17 + row * 5.3); if (hh > 0.34) continue;
      const x = lane * 1.9 + (hash(row * 9 + lane) - 0.5) * 0.8;
      if (Math.abs(x) < 6 && row * 4.6 + 20 > 38 && row * 4.6 + 20 < 70) continue;     // keep the actors' corridor clear
      this.crowd.push({ lane: x, z0: row * 4.6, dir: lane % 2 === 0 ? 1 : -1, h: 0.9 + hash(lane + row) * 0.25, ph: hash(row * 3 + lane) * TAU });
      this.crowdBody.setColorAt(n, new THREE.Color(palette[(lane + row + 40) % palette.length]));
      this.crowdHead.setColorAt(n, new THREE.Color(skins[(lane * 3 + row + 40) % skins.length])); n++;
    }
    this.crowdBody.count = this.crowdHead.count = n;
    this.crowdBody.instanceColor!.needsUpdate = true; this.crowdHead.instanceColor!.needsUpdate = true;
    this.scene.add(this.crowdBody, this.crowdHead);
  }

  /** reviewing balcony (x −9, floor y 8) and the parade of the Mute guards led by a ceremonial float */
  private buildParade(bronze: THREE.MeshStandardMaterial) {
    const S = this.scene; const stone = this.mat({ color: 0xd8cbb0, roughness: 0.6 });
    for (const px of [-12, -6]) { const p = new THREE.Mesh(new THREE.BoxGeometry(1.4, 7.4, 1.8), stone); p.position.set(px, 3.7, -58.6); S.add(p); }
    const deck = new THREE.Mesh(new THREE.BoxGeometry(8.4, 0.7, 3.6), stone); deck.position.set(-9, 7.65, -58); S.add(deck);
    const trim = new THREE.Mesh(new THREE.BoxGeometry(8.6, 0.16, 3.8), bronze); trim.position.set(-9, 8.02, -58); S.add(trim);
    for (let i = 0; i <= 8; i++) { const r = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 1.3, 6), bronze); r.position.set(-13.1 + i * 1.025, 8.75, -56.3); S.add(r); }
    const rail = new THREE.Mesh(new THREE.BoxGeometry(8.4, 0.12, 0.14), bronze); rail.position.set(-9, 9.4, -56.3); S.add(rail);
    const cloth = new THREE.Mesh(new THREE.PlaneGeometry(8, 5), new THREE.MeshBasicMaterial({ color: 0x3a2a7a, side: THREE.DoubleSide })); cloth.position.set(-9, 11, -60); S.add(cloth);
    // float: a low bronze platform with a glowing ring
    const f = new THREE.Group(); const base = new THREE.Mesh(new THREE.CylinderGeometry(3.6, 3.9, 1.2, 24), bronze); base.position.y = 0.6; f.add(base);
    const ring = new THREE.Mesh(new THREE.TorusGeometry(3.7, 0.12, 8, 40), new THREE.MeshBasicMaterial({ color: 0x6ff2e6 })); ring.rotation.x = Math.PI / 2; ring.position.y = 0.25; f.add(ring);
    S.add(f); this.float = f;
    // guards: smooth masks, indigo tunics, spears; drummers set the pace
    const rows = 14, cols = 4, n = rows * cols * 2;
    const body = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.55, 0.7, 2.6, 8), this.mat({ color: 0x2a2a5a, roughness: 0.7 }), n);
    const head = new THREE.InstancedMesh(new THREE.SphereGeometry(0.5, 10, 8), this.mat({ color: 0xd8d4cc, roughness: 0.35 }), n);
    const spear = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.05, 0.05, 6, 5), bronze, n);
    this.scene.add(body, head, spear); this.guards = { body, head, spear, n };
  }

  private buildMotes() {
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(260 * 3), 3));
    this.motes = new THREE.Points(g, new THREE.PointsMaterial({ map: glowTex(), size: 0.3, color: 0xfff0cc, transparent: true, opacity: 0.55, depthWrite: false, blending: THREE.AdditiveBlending })); this.motes.frustumCulled = false; this.scene.add(this.motes);
  }

  render(cam: Cam, t: number, lit: number) {
    const { W, H } = this; const c = this.camera;
    c.position.set(cam.x, cam.y, -cam.z);
    c.fov = THREE.MathUtils.radToDeg(2 * Math.atan(H / (2 * cam.f * W)));
    c.setViewOffset(W, H, 0, -cam.tilt * H, W, H);
    c.updateProjectionMatrix(); c.updateMatrixWorld();
    this.sky.position.copy(c.position);
    this.sun.intensity = 1.8 * lit; this.hemi.intensity = 0.3 + 0.35 * lit; this.key.intensity = 0.6 + 0.6 * lit;
    this.sunSprite.scale.setScalar(150 + 8 * Math.sin(t * 0.4));
    // trams glide along their cables
    const place = (g: THREE.Group, Z: number, base: number, k: number, span: number, speed: number, off: number) => {
      const x = ((t * speed + off) % (span * 2 + 40)) - span - 20 + 0 * 1; const cx = THREE.MathUtils.clamp(x, -span, span);
      g.position.set(x, cableY(cx, base, k, span) - 3.4, -Z); g.rotation.z = Math.atan2(2 * k * cx / span ** 2, 1);
    };
    place(this.tram, 80.3, 30, 4, 40, 3.2, 20); place(this.tram2, 94, 38, 6, 44, -2.4, 70);
    if (this.tram2) this.tram2.rotation.y = Math.PI;
    if (this.float && this.guards) {
      const z0 = paradeZ(t);
      this.float.position.set(0.5, 0, -z0); this.float.rotation.y = 0.0;
      const { body, head, spear, n } = this.guards; let k = 0;
      for (const side of [-1, 1]) for (let r = 0; r < 14; r++) for (let c = 0; c < 4; c++) {
        const z = z0 + 8 + r * 3.4, x = side * (4.2 + c * 1.5) * (side > 0 ? 1 : 1) + (side < 0 ? 0.5 - 0.5 : 0.5) , st = Math.abs(Math.sin(t * 2.6 + r * 0.7 + c));
        const bob = st * 0.14;
        this.tmp.position.set(x - (side < 0 ? 0 : 0), 1.3 + bob, -z); this.tmp.rotation.set(0, 0, 0); this.tmp.scale.set(1, 1, 1); this.tmp.updateMatrix(); body.setMatrixAt(k, this.tmp.matrix);
        this.tmp.position.y = 2.95 + bob; this.tmp.updateMatrix(); head.setMatrixAt(k, this.tmp.matrix);
        this.tmp.position.set(x + 0.7, 3 + bob, -z); this.tmp.updateMatrix(); spear.setMatrixAt(k, this.tmp.matrix); k++;
      }
      body.count = head.count = spear.count = Math.min(k, n);
      body.instanceMatrix.needsUpdate = head.instanceMatrix.needsUpdate = spear.instanceMatrix.needsUpdate = true;
    }
    this.flags.forEach((f, i) => { f.rotation.x = Math.sin(t * 1.6 + i * 0.9) * 0.18; });
    this.screens.forEach((m, i) => { const f = 0.92 + 0.08 * Math.sin(t * 1.3 + i * 2.1) + (hash(Math.floor(t * 12) + i) > 0.985 ? -0.25 : 0); m.color.setScalar(Math.max(0.5, f)); });
    // orderly crowd: lanes walking in alternating directions
    const loop = 24 * 4.6;
    this.crowd.forEach((p, i) => {
      const z = 14 + ((p.z0 + p.dir * t * 0.55 + loop * 4) % loop);
      const bob = Math.abs(Math.sin(t * 3 + p.ph)) * 0.1;
      this.tmp.position.set(p.lane + Math.sin(t * 0.7 + p.ph) * 0.06, 1.25 * p.h + bob, -z); this.tmp.rotation.set(0, p.dir > 0 ? 0 : Math.PI, 0); this.tmp.scale.set(1, p.h, 1); this.tmp.updateMatrix(); this.crowdBody.setMatrixAt(i, this.tmp.matrix);
      this.tmp.position.set(p.lane, 2.75 * p.h + bob, -z); this.tmp.scale.setScalar(1); this.tmp.updateMatrix(); this.crowdHead.setMatrixAt(i, this.tmp.matrix);
    });
    this.crowdBody.instanceMatrix.needsUpdate = true; this.crowdHead.instanceMatrix.needsUpdate = true;
    const mp = this.motes.geometry.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < 260; i++) mp.setXYZ(i, (hash(i * 1.7) - 0.5) * 70 + Math.sin(t * 0.2 + i) * 1.2, 0.5 + ((hash(i * 4.1) * 30 + t * (0.2 + hash(i) * 0.3)) % 30), -(hash(i * 9.3) * 90 + 12));
    mp.needsUpdate = true;
    this.bloom.strength = 0.22; this.bloom.threshold = 0.92;
    this.composer.render();
  }
}
