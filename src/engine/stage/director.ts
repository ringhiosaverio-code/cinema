import { clamp, ease, EaseName, lerp, noise } from '../core/math';
import type { V3 } from '../figure/space';
import { add, mix3 } from '../figure/space';
import type { FaceName } from '../anim/keys';
import type { PartialPose } from '../figure/pose';
import { Actor, Attitude, EaseKind, TalkLine, Target } from './actor';
import { azim, CamState, polar } from './cam';
import type { FxEvent, FxName } from './fx';
import type { Env } from './painter';

export interface DialogueLine { id: string; char: string; voice?: string; mood: string; fx?: string; who?: string; text: string }
export interface Dialogue { episode: number; title: string; scenes: Record<string, DialogueLine[]> }
export type Timing = Record<string, { dur: number; env: string }>;

/** framing = height of the picture at the subject, in metres */
export const SIZE = { xcu: 0.34, cu: 0.62, mcu: 0.92, ms: 1.25, mls: 1.75, fs: 2.35, ws: 4.6, ews: 11 } as const;
type Who = Actor | V3 | ((t: number) => V3); const isActor = (w: Who): w is Actor => w instanceof Actor;
export interface ShotSpec {
  /** subject(s) */ on?: Who | Who[];
  size?: keyof typeof SIZE | number;
  /** camera azimuth round the subject: world degrees (0 = from +z, 90 = from +x) */ az?: number;
  /** or measured from where the subject faces: 0 = frontal, 35 = three quarters, 90 = its left profile, 180 = from behind */ face?: number;
  el?: number; fov?: number; /** subject in the frame, fractions from the centre */ x?: number; y?: number; roll?: number;
  /** over the shoulder of */ ots?: Actor; side?: number; /** how far the camera stands beside that shoulder, metres */ off?: number;
  /** explicit camera */ pos?: V3; look?: Who; /** camera distance multiplier with the framing kept: small = wide lens */ dist?: number;
  /** keeps the subject framed while it moves */ follow?: boolean;
  hand?: number; blur?: number;
  /** who the picture is about: anybody else who would cover them, or be cut by the edge, is left out */ clean?: Actor[];
}
interface Shot { t: number; end: number; a: ShotSpec; b?: Partial<ShotSpec>; e: EaseName; ref: number }
export interface Card { t0: number; t1: number; who: Actor; name: string; role: string; side: -1 | 1 }
export interface Sfx { t: number; id: string; gain: number; pan: number; rate: number; /** how long it lasts, for the noises that can go on */ dur?: number }
export interface SceneLine extends TalkLine { id: string; char: string; who: string; voice: string; fx: string; pan: number }
interface KF { t: number; v: number; d: number; e: EaseName }
export interface Wash { t0: number; t1: number; color: string; a: number; blend: string; fi: number; fo: number }

/** DIRECTOR – a scene is written as a list of beats on a running clock: say this, cut there, do that, meanwhile ... */
export class Director {
  t = 0; readonly actors: Actor[] = []; readonly lines: SceneLine[] = []; readonly shots: Shot[] = []; readonly fx: FxEvent[] = []; readonly cards: Card[] = []; readonly sfxs: Sfx[] = []; readonly marks: { t: number; id: string }[] = []; readonly worlds: { t: number; id: string }[] = []; readonly washes: Wash[] = []; readonly titles: { t0: number; t1: number; html: string; cls: string }[] = [];
  private env: Record<string, KF[]> = {}; private quakes: { t: number; a: number; d: number }[] = []; duration = 0; private shown = new Set<string>();
  constructor(readonly scene: string, private dlg: Dialogue, private timing: Timing) {}

  // ------------------------------------------------------------------ writing
  actor(name: string, cast = name) { const a = new Actor(name, cast, this); this.actors.push(a); return a; }
  world(id: string) { this.worlds.push({ t: this.t, id }); return this; }
  wait(s: number) { this.t += s; return this; }
  /** something that happens s seconds from now without moving the clock */
  in(s: number, f: () => void) { const t = this.t; this.t = t + s; f(); this.t = t; return this; }
  shot(a: ShotSpec, to?: Partial<ShotSpec> & { e?: EaseName }) { const p = this.shots[this.shots.length - 1]; if (p && p.end > this.t) p.end = this.t; const { e, ...b } = to ?? {}; while (this.shots.length && this.shots[this.shots.length - 1].t >= this.t - 1e-6) this.shots.pop(); this.shots.push({ t: this.t, end: 1e9, a, b: to ? b : undefined, e: e ?? 'inOut', ref: this.t }); return this; }
  /** a line of the script. o.in = delay before it, o.gap = air after it, o.keep = start the next beat this many seconds before the end */
  say(id: string, o: { in?: number; gap?: number; keep?: number; shot?: ShotSpec; to?: Partial<ShotSpec> & { e?: EaseName }; pose?: Attitude; pin?: number; pe?: EaseKind; face?: FaceName | PartialPose; look?: Target; who?: Actor } = {}) {
    if (o.shot) this.shot(o.shot, o.to); this.t += o.in ?? 0;
    const l = this.dlg.scenes[this.scene]?.find(x => x.id === id), tm = this.timing[id]; if (!l || !tm) throw new Error('battuta mancante: ' + id);
    const a = o.who ?? this.actors.find(x => x.name === l.char), t0 = this.t, line: SceneLine = { id, char: l.char, who: l.who ?? (a ? a.def.name : l.char), voice: l.voice ?? l.char, fx: l.fx ?? '', text: l.text, mood: `${l.mood} ${l.fx ?? ''}`, t0, dur: tm.dur, env: tm.env, pan: 0 };
    this.lines.push(line); if (a && !/voice-over|memory/.test(l.fx ?? '')) { a.talk.push(line); if (o.pose) a.pose(o.pose, { in: o.pin ?? 0.36, after: -0.06, e: o.pe }); if (o.face) a.face(o.face, { after: -0.08 }); if (o.look !== undefined) a.look(o.look, -0.1); }
    this.t += o.keep !== undefined ? Math.max(0.1, tm.dur - o.keep) : tm.dur + (o.gap ?? 0.14); return line;
  }
  fxAt(name: FxName, o: Omit<Partial<FxEvent>, 'name' | 't0'> & { after?: number } = {}) { const { after = 0, dur = 0.5, ...r } = o; this.fx.push({ name, t0: this.t + after, dur, at: [0, 0, 0], ...r }); return this; }
  sfx(id: string, o: { after?: number; gain?: number; pan?: number; rate?: number; dur?: number } = {}) { this.sfxs.push({ t: this.t + (o.after ?? 0), id, gain: o.gain ?? 1, pan: o.pan ?? 0, rate: o.rate ?? 1, dur: o.dur }); return this; }
  mark(id: string) { this.marks.push({ t: this.t, id }); return this; }
  /** drives a number of the set */
  set(k: string, v: number, d = 0, o: { after?: number; e?: EaseName } = {}) { (this.env[k] ??= []).push({ t: this.t + (o.after ?? 0), v, d, e: o.e ?? 'inOut' }); this.env[k].sort((a, b) => a.t - b.t); return this; }
  quake(a: number, d = 0.4, after = 0) { this.quakes.push({ t: this.t + after, a, d }); return this; }
  wash(color: string, a: number, dur: number, o: { blend?: string; fi?: number; fo?: number; after?: number } = {}) { const t0 = this.t + (o.after ?? 0); this.washes.push({ t0, t1: t0 + dur, color, a, blend: o.blend ?? 'normal', fi: o.fi ?? 0.05, fo: o.fo ?? 0.25 }); return this; }
  flash(color = '#ffffff', a = 0.9, dur = 0.22, after = 0) { return this.wash(color, a, dur, { fi: 0, fo: dur, after }); }
  title(html: string, dur: number, cls = 'big', after = 0) { this.titles.push({ t0: this.t + after, t1: this.t + after + dur, html, cls }); return this; }
  /** who is who: name and role, once per character */
  card(who: Actor, o: { name?: string; role?: string; side?: -1 | 1; after?: number; dur?: number } = {}) { const t0 = this.t + (o.after ?? 0.15); if (this.shown.has(who.name)) return this; this.shown.add(who.name); this.cards.push({ t0, t1: t0 + (o.dur ?? 2.3), who, name: o.name ?? who.def.name, role: o.role ?? who.def.title ?? '', side: o.side ?? -1 }); return this; }
  end(tail = 0) { this.duration = this.t + tail; return this; }

  // ------------------------------------------------------------------ reading
  shaking(t: number) { return this.quakes.some(q => t >= q.t && t < q.t + q.d); }
  worldAt(t: number) { let w = this.worlds[0]?.id ?? ''; for (const x of this.worlds) if (x.t <= t + 1e-6) w = x.id; return w; }
  envAt(t: number): Env { const o: Env = {}; for (const k in this.env) { let v = 0; for (const f of this.env[k]) { if (f.t > t + 1e-6) break; const u = f.d ? clamp((t - f.t) / f.d) : 1; v = lerp(v, f.v, ease[f.e](u)); } o[k] = v; } return o; }
  /** where the picture is centred: eyes on the upper third in close shots, air over the head in the wide ones */
  private point(w: Who, t: number, H: number): V3 {
    if (typeof w === 'function') return w(t); if (!isActor(w)) return w; const p = w.posAt(t), e = w.headAt(t), top = e[1] - p[1] + w.crown;
    if (H > top * 1.12) return [p[0] + (e[0] - p[0]) * 0.4, p[1] + Math.max(H * 0.42, top * 0.5), p[2] + (e[2] - p[2]) * 0.4];
    const k = clamp((1.6 - H) / 0.7); return [p[0] + (e[0] - p[0]) * (0.5 + 0.5 * k), e[1] + Math.min(0.4 * H, w.crown + 0.075 * H) - H / 2, p[2] + (e[2] - p[2]) * (0.5 + 0.5 * k)];
  }
  private frameOf(s: ShotSpec, t: number, ref: number, lo = 0, hi = 1e9): CamState {
    const fov = s.fov ?? 34, H = typeof s.size === 'number' ? s.size : SIZE[s.size ?? 'ms'], fol = s.follow ?? (H < 1.5 && !s.pos), tt = fol ? t : ref, ta = s.follow ? t : ref, roll = s.roll ?? 0, blur = s.blur ?? (H < 0.5 ? 3 : H < 0.9 ? 2.2 : H < 1.4 ? 1.2 : 0);
    if (s.pos) { const l = s.look ? this.point(s.look, tt, 1) : [0, 1.4, 0] as V3; return { p: s.pos, l, fov, roll, blur: s.blur ?? 0 }; }
    const on = s.on ? (Array.isArray(s.on) && typeof s.on[0] !== 'number' ? s.on as Who[] : [s.on as Who]) : [[0, 1, 0] as V3], pt = (q: number): V3 => { const P = on.map(w => this.point(w, q, H)); return [P.reduce((a, p) => a + p[0], 0) / P.length, P.reduce((a, p) => a + p[1], 0) / P.length, P.reduce((a, p) => a + p[2], 0) / P.length]; };
    let S = pt(tt); if (fol) { const A = pt(Math.max(t - 0.16, Math.min(lo, t))), B = pt(Math.min(t + 0.1, Math.max(hi - 0.002, t))); S = mix3(S, mix3(A, B, 0.5), 0.8); }
    if (s.ots) {
      const a = s.ots, A = a.posAt(ta), az = azim(pt(ta), A), sd = s.side ?? 1, sh: V3 = [A[0], A[1] + a.headY(ta) - 0.02, A[2]], P = add(add(sh, polar(az, 0, 1.5 * (s.dist ?? 1))), polar(az + 90 * sd, 0, s.off ?? 0.62)); const D = Math.hypot(P[0] - S[0], P[1] - S[1], P[2] - S[2]), fv = s.fov ?? clamp(2 * Math.atan(H * 1.25 / 2 / D) * 180 / Math.PI, 16, 46), W = 2 * D * Math.tan(fv * Math.PI / 360) * 16 / 9;
      const L = add(S, polar(az + 90 * sd, 0, -(s.x ?? 0.12) * W)); return { p: [P[0], P[1] + (s.el ?? 0) * 0.02, P[2]], l: [L[0], L[1] - (s.y ?? 0) * W * 9 / 16, L[2]], fov: fv, roll, blur };
    }
    const az = s.face !== undefined && isActor(on[0]) ? on[0].yawAt(ta) + s.face : s.az ?? 0, D = H / 2 / Math.tan(fov * Math.PI / 360) * (s.dist ?? 1), W = H * 16 / 9, dir = polar(az, s.el ?? 2, D), P = add(S, dir), off = add(polar(az + 90, 0, -(s.x ?? 0) * W), [0, -(s.y ?? 0) * H, 0]);
    const q = add(P, off), l = add(S, off); return { p: [q[0], Math.max(q[1], 0.12), q[2]], l, fov, roll, blur };
  }
  shotAt(t: number) { let i = this.shots.length - 1; while (i > 0 && this.shots[i].t > t + 1e-6) i--; return this.shots[i]; }
  camAt(t: number): CamState {
    const s = this.shotAt(t); if (!s) return { p: [0, 1.5, 6], l: [0, 1.2, 0], fov: 34, roll: 0, blur: 0 };
    const end = Math.min(s.end, this.duration || 1e9), A = this.frameOf(s.a, t, s.ref, s.t, end); let c = A;
    if (s.b) { const B = this.frameOf({ ...s.a, ...s.b }, t, s.ref, s.t, end), u = ease[s.e](clamp((t - s.t) / Math.max(0.05, end - s.t))); c = { p: mix3(A.p, B.p, u), l: mix3(A.l, B.l, u), fov: lerp(A.fov, B.fov, u), roll: lerp(A.roll, B.roll, u), blur: lerp(A.blur, B.blur, u) }; }
    // hand-held breathing and shocks, scaled with the framing
    const D = Math.hypot(c.l[0] - c.p[0], c.l[1] - c.p[1], c.l[2] - c.p[2]), H = 2 * D * Math.tan(c.fov * Math.PI / 360), h = (s.a.hand ?? 0.5) * H * 0.006; let q = 0; for (const k of this.quakes) if (t >= k.t && t < k.t + k.d) q = Math.max(q, k.a * Math.pow(1 - (t - k.t) / k.d, 1.6));
    const j: V3 = [noise(t * 0.8, 1) * h + noise(Math.floor(t * 24) * 0.9, 4) * q * H * 0.03, noise(t * 0.7, 2) * h + noise(Math.floor(t * 24) * 0.9, 5) * q * H * 0.035, 0];
    return { ...c, p: add(c.p, j), l: add(c.l, [j[0] * 0.6, j[1] * 0.6, 0]), roll: c.roll + noise(t * 0.5, 3) * 0.12 * (s.a.hand ?? 0.5) + noise(Math.floor(t * 24) * 0.7, 6) * q * 1.1 };
  }
  camPos(t: number): V3 { return this.camAt(t).p; }
  /** timeline for the sound department */
  export() { return { scene: this.scene, duration: this.duration, lines: this.lines.map(l => ({ id: l.id, t: l.t0, dur: l.dur, char: l.char, voice: l.voice, fx: l.fx, who: l.who, text: l.text, pan: l.pan })), sfx: this.sfxs, marks: this.marks, shots: this.shots.map(s => s.t) }; }
}
export type SceneScript = (d: Director) => void;
