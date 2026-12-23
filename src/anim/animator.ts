import { clamp } from '../core/math';
import type { CharId, MotionStyle } from '../bible/types';
import { getBible } from '../bible/store';
import { addPose, makePose, NEUTRAL, Pose, PoseKey, POSE_KEYS, PartialPose } from '../rig/pose';
import type { AnyRig } from '../characters';
import { expressionById, poseById } from './library';
import { idleLayer } from './idle';
import { LipSync } from './lipsync';
import { applyLife } from './life';

const ANG: PoseKey[] = ['shL', 'elL', 'wrL', 'shR', 'elR', 'wrR', 'headTilt', 'torsoTilt'];
const PX: PoseKey[] = ['lean', 'bob', 'crouch', 'sit', 'spread', 'float'];
const FACE: PoseKey[] = ['eyeOpen', 'squint', 'brow', 'browTilt', 'mouthOpen', 'mouthSmile', 'mouthRound', 'lookX', 'lookY'];

/** Spring constants per motion style: (stiffness, damping). mechanical uses constant-velocity instead. */
const SPRING: Record<MotionStyle, [number, number]> = {
  solemn: [14, 8.5], mechanical: [0, 0], powerful: [60, 11], agile: [210, 15], fluid: [8, 3.4],
};

export interface Clip { id: string; label: string; duration: number; fn: (u: number) => PartialPose }

export class Animator {
  cur: Pose = { ...NEUTRAL };
  vel: Partial<Record<PoseKey, number>> = {};
  expression = 'neutral';
  bodyPose = 'stand';
  clip?: { c: Clip; t0: number };
  lip?: { ls: LipSync; t0: number };
  idleAmp = 1;
  time = 0;
  private lastTime = 0;
  constructor(public rig: AnyRig, public id: CharId) { this.cur = this.target(0); }

  get style(): MotionStyle { return getBible(this.id).motion.style; }

  setExpression(e: string) { this.expression = e; }
  setPose(p: string) { this.bodyPose = p; }
  playClip(c: Clip) { this.clip = { c, t0: this.time }; }
  speak(ls: LipSync) { this.lip = { ls, t0: this.time }; }
  stopSpeaking() { this.lip = undefined; }

  /** Target pose (before smoothing): body pose + expression (+ clip override). */
  private target(t: number): Pose {
    let p = makePose(poseById(this.id, this.bodyPose).pose, expressionById(this.expression).pose);
    if (this.clip) {
      const u = (t - this.clip.t0) / this.clip.c.duration;
      if (u >= 1) this.clip = undefined; else p = makePose(p, this.clip.c.fn(clamp(u)));
    }
    return p;
  }

  update(dt: number, t: number) {
    this.time = t;
    dt = Math.min(dt, 1 / 20);
    const tg = this.target(t);
    const style = this.style;
    const [k, c] = SPRING[style];
    for (const key of POSE_KEYS) {
      const goal = tg[key], x = this.cur[key];
      if (style === 'mechanical') {
        const vmax = ANG.includes(key) ? 150 : PX.includes(key) ? 160 : FACE.includes(key) ? 5 : 3;
        const d = goal - x, step = vmax * dt;
        this.cur[key] = Math.abs(d) <= step ? goal : x + Math.sign(d) * step;
      } else {
        const fk = FACE.includes(key) ? 2.2 : 1;
        const v = this.vel[key] ?? 0;
        const a = k * fk * (goal - x) - c * Math.sqrt(fk) * v;
        const nv = v + a * dt;
        this.vel[key] = nv;
        this.cur[key] = x + nv * dt;
      }
    }
    // final = smoothed pose + idle signature + speech
    let p = addPose(this.cur, idleLayer(style, t, this.idleAmp));
    if (this.lip) {
      const m = this.lip.ls.at(t - this.lip.t0);
      if (!m.active && t - this.lip.t0 > this.lip.ls.duration + 0.2) this.lip = undefined;
      else { p.mouthOpen = clamp(p.mouthOpen * 0.4 + m.open); p.mouthRound = clamp(p.mouthRound + m.round); p.breathBoost += m.active ? 0.2 : 0; }
    }
    applyLife(p, t, this.id, p.mouthOpen, !!this.lip);
    p.eyeOpen = clamp(p.eyeOpen, 0, 1);
    this.rig.render(p, t);
    this.lastTime = t;
  }
}

export function signatureClip(id: CharId): Clip {
  const L = (a: number, b: number, u: number) => a + (b - a) * u;
  const hold = (u: number, a: number, b: number) => clamp((u - a) / (b - a));
  switch (id) {
    case 'valdrek': return { id: 'sig', label: 'Decreto', duration: 5, fn: u => { const k = Math.sin(clamp(u) * Math.PI); const e = Math.min(1, k * 2.2); return { shR: L(8, 80, e), elR: L(-10, -34, e), gripR: 0.05, headNod: -0.25 * e, power: 0.9 * e, brow: -0.3 * e, browTilt: -0.7 * e }; } };
    case 'halcyon': return { id: 'sig', label: 'Calibra e spara', duration: 4.2, fn: u => { const a = Math.sin(hold(u, 0, 0.35) * Math.PI / 2), b = hold(u, 0.45, 0.65), c = hold(u, 0.85, 1); const e = (1 - c); return { shL: L(8, 36, a) * e, elL: L(-10, -130, a) * e, shR: L(8, 96, b) * e, elR: L(-10, 0, b) * e, gripR: 0.1, power: b * e, headYaw: -0.3 * a * e, squint: 0.4 * a, headNod: 0.2 * a }; } };
    case 'brontar': return { id: 'sig', label: 'Evoca la tempesta', duration: 4, fn: u => { const e = Math.sin(clamp(u) * Math.PI); const k = Math.min(1, e * 1.6); return { shL: L(8, 140, k), elL: 18 * k, shR: L(8, 140, k), elR: 18 * k, gripL: 1, gripR: 1, headNod: -0.7 * k, power: k, mouthOpen: 0.7 * k, brow: -0.5 * k, browTilt: -0.9 * k, spread: 10 + 20 * k, crouch: 0.15 * (1 - k) + (u > 0.55 && u < 0.7 ? 0.25 : 0) }; } };
    case 'filo': return { id: 'sig', label: 'Salto e filo', duration: 2.8, fn: u => { const c = Math.sin(hold(u, 0, 0.3) * Math.PI / 2), j = hold(u, 0.3, 0.55), w = hold(u, 0.55, 0.75), d = hold(u, 0.9, 1); return { crouch: 0.7 * c * (1 - j), float: (L(0, 80, Math.sin(j * Math.PI)) + 20 * w) * (1 - d), shR: L(40, 152, w) * (1 - d) + 8 * d, elR: 0, gripR: 0.1, power: w * (1 - d), shL: 60 * c, elL: -40 * c, torsoTilt: 7 * w, headYaw: 0.4 * w, spread: 30 + 10 * j }; } };
    default: return { id: 'sig', label: 'Gesto', duration: 3, fn: u => { const k = Math.sin(clamp(u) * Math.PI); return { shR: L(8, 70, k), elR: L(-10, -40, k), gripR: 0.2, headNod: -0.1 * k, brow: -0.1 * k }; } };
    case 'ilyara': return { id: 'sig', label: 'Ascensione', duration: 6, fn: u => { const e = Math.sin(clamp(u) * Math.PI); const k = Math.min(1, e * 1.5); return { float: 58 + 40 * k, shL: L(26, 112, k), shR: L(26, 112, k), elL: 8 * k, elR: 8 * k, power: k, headNod: -0.45 * k, gripL: 0, gripR: 0 }; } };
  }
}
