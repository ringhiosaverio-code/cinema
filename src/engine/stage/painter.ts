import * as THREE from 'three';
import type { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js';
import { SmoothPass, toonComposer, toonPass } from './toonpass';
import type { CamState } from './cam';
import type { V3 } from '../figure/space';

/** numbers authored by the scene for its set (how far a gate is open, how much a crack of light burns ...) */
export type Env = Record<string, number>;
/** light on the drawn figures. az / el = where the key light stands (world degrees); shadow = darkness of the cast shadow */
export interface StageLight { az: number; el: number; key: string; amb: string; rim: string; rimK: number; soft: number; shadow: number }
/** WORLD – contract of a 3D set. 1 unit = 1 metre, y up, three.js axes. */
export interface World {
  scene: THREE.Scene;
  /** pieces nearer than the actors: painted over them, out of focus */
  front?: THREE.Scene;
  look: { exposure: number; bloom: [strength: number, threshold: number, radius?: number]; ink?: number; sat?: number };
  light(at: V3, t: number, env: Env): StageLight;
  ground?(x: number, z: number): number;
  update?(t: number, env: Env, cam: THREE.PerspectiveCamera): void;
}
export type WorldFactory = (r: THREE.WebGLRenderer) => World;

/** PAINTER – renders a world as a painted background: brush pass, tone bands, ink lines, bloom. One WebGL context for every set. */
export class Painter {
  renderer: THREE.WebGLRenderer; camera = new THREE.PerspectiveCamera(40, 16 / 9, 0.08, 1500);
  private composer: EffectComposer; private rp: RenderPass; private bloom: UnrealBloomPass; private toon: ReturnType<typeof toonPass>; private made = new Map<string, World>(); private fg?: CanvasRenderingContext2D;
  constructor(public canvas: HTMLCanvasElement, private factories: Record<string, WorldFactory>, fg?: HTMLCanvasElement) {
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: false, alpha: true, powerPreference: 'high-performance' });
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping; this.renderer.shadowMap.enabled = true; this.renderer.shadowMap.type = THREE.PCFShadowMap; this.renderer.shadowMap.autoUpdate = false;
    this.composer = toonComposer(this.renderer); this.rp = new RenderPass(new THREE.Scene(), this.camera); this.composer.addPass(this.rp); this.toon = toonPass(this.camera); this.composer.addPass(this.toon);
    this.bloom = new UnrealBloomPass(new THREE.Vector2(512, 288), 0.4, 0.7, 0.85); this.composer.addPass(this.bloom); this.composer.addPass(new OutputPass()); this.composer.addPass(new SmoothPass()); this.fg = fg?.getContext('2d') ?? undefined;
  }
  world(id: string): World {
    let w = this.made.get(id); if (!w) { const f = this.factories[id]; if (!f) throw new Error('scenografia sconosciuta: ' + id); w = f(this.renderer); this.made.set(id, w); } return w;
  }
  resize(W: number, H: number, dpr: number) { this.renderer.setPixelRatio(dpr); this.renderer.setSize(W, H, false); this.composer.setPixelRatio(dpr); this.composer.setSize(W, H); this.bloom.setSize(W * dpr * 0.6, H * dpr * 0.6); this.camera.aspect = W / H; if (this.fg) { this.fg.canvas.width = Math.round(W * dpr); this.fg.canvas.height = Math.round(H * dpr); } }
  /** draws on the canvas the silhouette of everything that stands between the camera and an actor at depth z */
  mask(z: number, gy: number) { if (!this.toon.any(this.renderer, z, gy)) return false; this.toon.mask(this.renderer, z, gy); return true; }
  private last = '';
  draw(id: string, t: number, c: CamState, env: Env) {
    const w = this.world(id), k = this.camera; k.fov = c.fov; k.position.set(...c.p); k.up.set(0, 1, 0); k.lookAt(...c.l); k.rotateZ(c.roll * Math.PI / 180); k.updateProjectionMatrix(); k.updateMatrixWorld();
    w.update?.(t, env, k); this.renderer.toneMappingExposure = w.look.exposure;
    if (this.last !== id || env.shadows) { this.renderer.shadowMap.needsUpdate = true; this.last = id; }
    if (this.fg) { const g = this.fg, cv = g.canvas; g.clearRect(0, 0, cv.width, cv.height); if (w.front) { this.renderer.setRenderTarget(null); this.renderer.setClearColor(0, 0); this.renderer.clear(); this.renderer.render(w.front, k); g.filter = `blur(${(3 + c.blur) * cv.height / 720}px)`; g.drawImage(this.canvas, 0, 0); g.filter = 'none'; } }
    this.rp.scene = w.scene; this.toon.sat = w.look.sat ?? 1.2; this.toon.ink = w.look.ink ?? 1; this.bloom.strength = w.look.bloom[0] * (1 + (env.glow ?? 0)); this.bloom.threshold = w.look.bloom[1]; this.bloom.radius = w.look.bloom[2] ?? 0.7; this.composer.render();
  }
}
