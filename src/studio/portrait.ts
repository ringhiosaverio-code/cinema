import { FaceName, FACES, KeyName, KEYS } from '../engine/anim/keys';
import type { Light } from '../engine/character/pen';
import { getChar } from '../engine/character/registry';
import type { CharacterDef, PropKind } from '../engine/character/schema';
import { Figure } from '../engine/figure/figure';
import { blinkAmt, noise } from '../engine/core/math';
import { addPose, lerpPose, makePose, PartialPose, Pose } from '../engine/figure/pose';
import { onFrame } from './dom';

/** part of the model sheet that is shown (rig px: 200 = middle, 770 = ground) */
export type Crop = [x: number, y: number, w: number, h: number];
export const CROP = { full: [20, 0, 360, 800] as Crop, bust: [84, 22, 232, 262] as Crop, face: [118, 58, 164, 164] as Crop, wide: [-90, 0, 580, 800] as Crop };
/** the crop that contains a whole figure (creatures and giants bring their own), its bust or its face */
export const cropOf = (c: CharacterDef, kind: 'full' | 'bust' | 'face' | 'move' = 'full'): Crop => {
  const f = c.toon?.frame; if (f) return kind === 'move' ? [f[0] - 70, f[1] - 40, f[2] + 140, f[3] + 80] : kind !== 'full' && c.toon?.matter ? [f[0] + 40, f[1] + (c.toon.matter === 'crystal' ? 10 : 60), f[2] - 80, 440] : f; const k = c.toon?.kid, s = c.toon?.head === 'strings', crest = Math.max(0, (c.toon?.crown ?? 100) - 104), tail = c.toon?.hair?.kind === 'comet';
  if (kind === 'face') return k ? [108, 78, 184, 184] : CROP.face; if (kind === 'bust') return k ? (crest > 8 ? [56, 6, 288, 324] : [70, 40, 260, 290]) : s ? [60, -30, 280, 330] : tail ? [40, 4, 280, 300] : crest > 8 ? [74, 6 - crest * 0.6, 252, 280 + crest * 0.4] : CROP.bust;
  return kind === 'move' ? [-60, -40, 520, 860] : c.look?.wings || c.toon?.sails ? CROP.wide : s || tail ? [-40, -30, 480, 830] : CROP.full;
};
export interface Shown { pose?: KeyName | PartialPose; face?: FaceName | PartialPose; yaw?: number; pitch?: number; crop?: Crop; lw?: number; t?: number; item?: PropKind; light?: Light; extra?: PartialPose; hold?: boolean }
const P = (p: KeyName | PartialPose | undefined) => typeof p === 'string' ? KEYS[p] as PartialPose : p, F = (p: FaceName | PartialPose | undefined) => typeof p === 'string' ? FACES[p] as PartialPose : p;

/** a character drawn for the page, by the same hand that draws the films */
export function drawn(who: string | CharacterDef, o: Shown = {}): Figure {
  const def = typeof who === 'string' ? getChar(who) : who, f = new Figure(def), c = o.crop ?? CROP.full, s = f.svg; s.setAttribute('viewBox', c.join(' ')); s.style.overflow = 'hidden'; s.style.display = 'block'; s.style.width = '100%'; s.style.height = '100%';
  show(f, o); return f;
}
export function show(f: Figure, o: Shown = {}) {
  const c = o.crop ?? CROP.full; f.render(makePose({ wind: 0.12 }, P(o.pose), F(o.face), o.hold ? { prop: 1, rh: 4 } : {}, o.extra), o.t ?? 1.3, { yaw: o.yaw ?? 22, pitch: o.pitch ?? 0, lw: o.lw ?? Math.min(2.2, Math.max(0.9, c[3] / 420)), light: o.light, item: o.item });
}

/** MODEL ON THE TURNTABLE – breathes, blinks, changes attitude, walks, talks; the person turns it round by dragging */
export class LiveFigure {
  yaw = 24; pitch = 0; item?: PropKind; mode: 'still' | 'walk' | 'run' | 'talk' = 'still'; private f?: Figure; private from: Pose = makePose(); private to: Pose = makePose(); private fa: PartialPose = {}; private at = -9; private now = 0; private ph = 0; private stop: () => void; private frame = -1; spin = false;
  constructor(private host: HTMLElement, private ref: string, private crop: Crop = CROP.full) {
    this.build(); let x0: number | null = null, y0 = 0; host.style.touchAction = 'pan-y'; host.style.cursor = 'grab';
    host.onpointerdown = e => { x0 = e.clientX; y0 = e.clientY; this.spin = false; host.setPointerCapture(e.pointerId); host.style.cursor = 'grabbing'; }; host.onpointermove = e => { if (x0 === null) return; this.yaw += (e.clientX - x0) * 0.7; this.pitch = Math.max(-30, Math.min(40, this.pitch + (e.clientY - y0) * (e.pointerType === 'mouse' ? 0.3 : 0))); x0 = e.clientX; y0 = e.clientY; }; host.onpointerup = host.onpointercancel = () => { x0 = null; host.style.cursor = 'grab'; };
    this.stop = onFrame((dt, t) => this.step(dt, t));
  }
  private build() { this.f?.svg.remove(); this.f = drawn(this.ref, { crop: this.crop, yaw: this.yaw }); this.host.append(this.f.svg); }
  /** another costume, or new colours */
  wear(ref: string) { this.ref = ref; this.build(); }
  private cur() { const u = Math.min(1, (this.now - this.at) / 0.42), k = u < 0.16 ? -0.06 * Math.sin(u / 0.16 * Math.PI) : (v => 1 + 2.4 * (v - 1) ** 3 + 1.4 * (v - 1) ** 2)((u - 0.16) / 0.84); return lerpPose(this.from, this.to, u >= 1 ? 1 : k); }
  pose(p: KeyName | PartialPose, extra: PartialPose = {}) { this.from = this.cur(); this.to = makePose({ wind: 0.2 }, P(p), extra); this.at = this.now; }
  face(f: FaceName) { this.fa = { ...FACES[f] }; }
  private step(dt: number, t: number) {
    this.now = t; if (this.spin) this.yaw += dt * 46; const n = Math.floor(t * 24); if (n === this.frame || !this.host.isConnected) return; this.frame = n; let p = { ...this.cur(), ...this.fa } as Pose; const m = getChar(this.ref).motion;
    if (this.mode === 'walk' || this.mode === 'run') { this.ph += dt * (this.mode === 'run' ? 11 : 6.2); p[this.mode] = 1; p.phase = this.ph; }
    if (this.mode === 'talk') { const v = Math.max(0, noise(t * 9, 3)) * 1.1 + Math.max(0, noise(t * 5, 8)) * 0.4; p.mouthOpen = Math.min(1, v); p = addPose(p, { hNod: v * 5, hTilt: noise(t * 1.4, 4) * 4, rw: v * 7, twist: noise(t * 1.1, 6) * 3 }); }
    p = addPose(p, { px: noise(t * 0.45, 1) * 3, bend: noise(t * 0.5, 2) * 1.2, hTilt: noise(t * 0.6, 5) * 1.8, lookX: noise(t * 0.5, 7) * 0.25 }); if (m.blinkEvery) p.eyeOpen *= 1 - blinkAmt(t, m.blinkEvery) * 0.96;
    this.f!.render(p, t, { yaw: this.yaw, pitch: this.pitch, lw: Math.min(2, Math.max(1, this.crop[3] / 460)), item: this.item });
  }
  destroy() { this.stop(); }
}
