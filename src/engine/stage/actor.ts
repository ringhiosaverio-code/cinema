import { blinkAmt, clamp, hash, noise } from '../core/math';
import { baseChar, getChar } from '../character/registry';
import type { Pose, PartialPose } from '../figure/pose';
import { addPose, lerpPose, makePose, mirrorPose } from '../figure/pose';
import type { V3 } from '../figure/space';
import { FaceName, FACES, KeyName, KEYS } from '../anim/keys';
import { bones, Dims, dims, palm, rooted } from '../figure/skeleton';
import { PropKind, resolveToon, ToonSpec } from '../character/schema';
import { azim, wrap } from './cam';
import type { Director } from './director';

/** metres per rig pixel: a 180 cm person is 700 px tall on the model sheet */
export const PX = 1.8 / 700;
const RUN_CYCLE = 841 * PX, WALK_CYCLE = 357 * PX;
export type Attitude = KeyName | `~${KeyName}` | PartialPose;                    // "~name" = the other side
export type Target = Actor | V3 | 'cam' | number | null;                        // number = world azimuth, null = straight ahead
export type EaseKind = 'snap' | 'soft' | 'hit' | 'heavy' | 'lin';
interface PK { t: number; d: number; p: Pose; e: EaseKind } interface FK { t: number; d: number; p: PartialPose } interface GK { t: number; to: Target; k: number; d: number }
interface MK { t: number; d: number; p: V3; e: 'lin' | 'in' | 'out' | 'io'; gait: 0 | 1 | 2; arc: number; len: number } interface YK { t: number; d: number; to: Target }
export interface TalkLine { t0: number; dur: number; env: string; text: string; mood: string }

const EASE: Record<EaseKind, (u: number) => number> = {
  /** anticipation, fast travel, small overshoot, settle */
  snap: u => u < 0.16 ? -0.06 * Math.sin(u / 0.16 * Math.PI) : (v => 1 + 2.4 * Math.pow(v - 1, 3) + 1.4 * Math.pow(v - 1, 2))((u - 0.16) / 0.84),
  soft: u => u * u * (3 - 2 * u), hit: u => 1 - Math.pow(1 - u, 4), heavy: u => u < 0.3 ? -0.09 * Math.sin(u / 0.3 * Math.PI) : (v => 1 + 1.9 * Math.pow(v - 1, 3) + 0.9 * Math.pow(v - 1, 2))((u - 0.3) / 0.7), lin: u => u,
};
const MOVE = { lin: (u: number) => u, in: (u: number) => u * u, out: (u: number) => 1 - (1 - u) * (1 - u), io: (u: number) => u * u * (3 - 2 * u) };
const attitude = (a: Attitude): PartialPose => typeof a !== 'string' ? a : a[0] === '~' ? mirrorPose(KEYS[a.slice(1) as KeyName] as PartialPose) : KEYS[a as KeyName];
const last = <T extends { t: number }>(L: T[], t: number) => { let i = L.length - 1; while (i > 0 && L[i].t > t + 1e-6) i--; return i; };

/** ACTOR – one character on stage: attitudes, faces, gaze, movement, all keyed on the director's clock and evaluated as a pure function of time */
/** anything shorter than this is a cut, not a movement */
const CUT = 0.03;
export class Actor {
  private P: PK[] = []; private F: FK[] = []; private G: GK[] = []; private M: MK[] = []; private Y: YK[] = []; private V: { t: number; on: boolean }[] = []; private from: (Pose | undefined)[] = []; private O: { t: number; p: PartialPose }[] = [];
  private C: { t: number; cast: string }[] = []; readonly talk: TalkLine[] = []; private T: { t: number; to: Actor | null; side: 1 | -1 | 0; by: 1 | -1; o: V3 }[] = []; private A: { t: number; d: number; a: number }[] = []; private I: { t: number; k: PropKind | null }[] = []; readonly h: number; readonly size: number; readonly seed: number; twos = true; private N: [number, number][] = []; private B: Dims; private S: ToonSpec; readonly crown: number;
  constructor(readonly name: string, cast: string, private d: Director) { this.C.push({ t: 0, cast }); const b = baseChar(cast); this.h = b.proportions.heightCm / 100; this.size = b.toon?.stage ?? this.h / 1.8; const def = getChar(cast); this.S = resolveToon(def); this.B = dims(def, this.S); this.crown = (this.S.crown ?? 88) * PX * this.size; this.seed = [...name].reduce((a, c) => a * 31 + c.charCodeAt(0), 7) % 97; }

  // ------------------------------------------------------------------ authoring (times are relative to the director's clock)
  /** place the actor: a cut, nothing is interpolated */
  put(at: V3, facing: Target = 0, a: Attitude = 'stand', face: FaceName | PartialPose = 'neutral', after = 0) {
    const t = this.d.t + after; if (this.T.length) this.T.push({ t, to: null, side: 0, by: 1, o: [0, 0, 0] }); this.V.push({ t, on: true }); this.M.push({ t, d: 0, p: at, e: 'lin', gait: 0, arc: 0, len: 0 }); this.Y.push({ t, d: 0, to: facing }); this.P.push({ t, d: 0, p: this.full(a, t), e: 'lin' }); this.F.push({ t, d: 0, p: typeof face === 'string' ? FACES[face] : face }); this.G.push({ t, to: null, k: 1, d: 0 }); return this;
  }
  /** forgets what was planned for later (a new instruction takes over) */
  clear() { const t = this.d.t + 1e-6; for (const L of [this.P, this.F, this.G, this.M, this.Y, this.V, this.T] as { t: number }[][]) for (let i = L.length - 1; i >= 0; i--) if (L[i].t > t) L.splice(i, 1); this.from = []; return this; }
  private full(a: Attitude, t: number) { return makePose(...this.O.filter(o => o.t <= t + 1e-6).map(o => o.p), attitude(a)); }
  /** values kept under every following attitude (a prop in the hand, open wings ...) */
  hold(p: PartialPose, after = 0) { this.O.push({ t: this.d.t + after, p }); return this; }
  pose(a: Attitude, o: { in?: number; after?: number; e?: EaseKind } = {}) { const t = this.d.t + (o.after ?? 0); this.P.push({ t, d: o.in ?? 0.34, p: this.full(a, t), e: o.e ?? 'snap' }); this.P.sort((x, y) => x.t - y.t); this.from = []; return this; }
  face(f: FaceName | PartialPose, o: { in?: number; after?: number } = {}) { this.F.push({ t: this.d.t + (o.after ?? 0), d: o.in ?? 0.16, p: typeof f === 'string' ? FACES[f] : f }); this.F.sort((x, y) => x.t - y.t); return this; }
  look(to: Target, after = 0, k = 1, d = 0.3) { this.G.push({ t: this.d.t + after, to, k, d }); this.G.sort((x, y) => x.t - y.t); return this; }
  turn(to: Target, o: { in?: number; after?: number } = {}) { this.Y.push({ t: this.d.t + (o.after ?? 0), d: o.in ?? 0.35, to }); this.Y.sort((x, y) => x.t - y.t); return this; }
  private move(p: V3, d: number, gait: 0 | 1 | 2, o: { after?: number; e?: MK['e']; arc?: number; turn?: boolean }) { const t = this.d.t + (o.after ?? 0), a = this.posAt(t); this.M.push({ t, d, p, e: o.e ?? (gait === 2 ? 'lin' : gait ? 'io' : 'io'), gait, arc: o.arc ?? 0, len: 0 }); this.M.sort((x, y) => x.t - y.t); if (o.turn !== false && Math.hypot(p[0] - a[0], p[2] - a[2]) > 0.2) { this.Y.push({ t: t - 0.02, d: 0.22, to: azim(a, p) }); this.Y.sort((x, y) => x.t - y.t); } return this; }
  walk(p: V3, d: number, o: { after?: number; e?: MK['e']; turn?: boolean } = {}) { return this.move(p, d, 1, o); }
  run(p: V3, d: number, o: { after?: number; e?: MK['e']; turn?: boolean } = {}) { return this.move(p, d, 2, o); }
  /** no steps: jumps (arc = extra height), falls, flights, slides */
  fly(p: V3, d: number, o: { after?: number; e?: MK['e']; arc?: number; turn?: boolean } = {}) { return this.move(p, d, 0, { turn: false, ...o }); }
  hide(after = 0) { this.V.push({ t: this.d.t + after, on: false }); this.V.sort((a, b) => a.t - b.t); return this; }
  show(after = 0) { this.V.push({ t: this.d.t + after, on: true }); this.V.sort((a, b) => a.t - b.t); return this; }
  /** hangs from the hands of another actor (side 1 left, -1 right, 0 both) by its own hand; null = lets go */
  hang(to: Actor | null, o: { side?: 1 | -1 | 0; by?: 1 | -1; after?: number; o?: V3 } = {}) { this.T.push({ t: this.d.t + (o.after ?? 0), to, side: o.side ?? 0, by: o.by ?? 1, o: o.o ?? [0, 0, 0] }); this.T.sort((x, y) => x.t - y.t); return this; }
  /** picks up an object (null = empty hand) */
  take(k: PropKind | null, after = 0, rp?: number) { this.I.push({ t: this.d.t + after, k }); this.O.push({ t: this.d.t + after, p: { prop: k ? 1 : 0, ...(rp !== undefined ? { rp } : {}) } }); return this; }
  itemAt(t: number): PropKind | undefined { let v: PropKind | null = null; for (const i of this.I) if (i.t <= t + 1e-6) v = i.k; return v ?? undefined; }
  private propAt(t: number): number | undefined { let v: number | undefined; for (const o of this.O) if (o.t <= t + 1e-6 && o.p.prop !== undefined) v = o.p.prop; return v; }
  /** a memory made of light: alpha 0..1 (undefined = flesh and blood) */
  ghost(a: number, d = 0, after = 0) { this.A.push({ t: this.d.t + after, d, a }); this.A.sort((x, y) => x.t - y.t); return this; }
  ghostAt(t: number): number | undefined { if (!this.A.length) return undefined; let v = 0; for (const k of this.A) { if (k.t > t + 1e-6) break; v += (k.a - v) * (k.d ? clamp((t - k.t) / k.d) : 1); } return v; }
  /** a new drawing on every frame while a fast action lasts (otherwise one every two, as in hand-made animation) */
  ones(d: number, after = 0) { this.N.push([this.d.t + after, this.d.t + after + d]); return this; }
  smooth(t: number) { return !this.twos || this.N.some(n => t >= n[0] && t < n[1]); }
  /** change of costume, e.g. "valdrek@senza-maschera" */
  wear(cast: string, after = 0) { this.C.push({ t: this.d.t + after, cast }); return this; }

  // ------------------------------------------------------------------ evaluation
  visible(t: number) { let on = false; for (const v of this.V) if (v.t <= t + 1e-6) on = v.on; return on; }
  castAt(t: number) { return this.C[last(this.C, t)].cast; }
  get def() { return getChar(this.C[0].cast); }
  private seg(i: number, t: number): V3 { const m = this.M[i]; if (i === 0 || m.d < CUT) return m.p; const a = this.seg(i - 1, m.t), u = clamp((t - m.t) / m.d), k = MOVE[m.e](u); return [a[0] + (m.p[0] - a[0]) * k, a[1] + (m.p[1] - a[1]) * k + m.arc * 4 * u * (1 - u), a[2] + (m.p[2] - a[2]) * k]; }
  private off(side: 1 | -1 | 0, t: number): V3 { const b = bones(this.res(last(this.P, t), t), this.B, this.S, 0, true), y = this.yawAt(t), l = palm(b, this.B, 0), r = palm(b, this.B, 1), v: V3 = side > 0 ? l : side < 0 ? r : [(l[0] + r[0]) / 2, (l[1] + r[1]) / 2, (l[2] + r[2]) / 2]; return this.out(v, [0, 0, 0], y); }
  posAt(t: number): V3 {
    const h = this.T.length && this.T[0].t <= t + 1e-6 ? this.T[last(this.T, t)] : null; if (h?.to) { const p = h.to.posAt(t), a = h.to.off(h.side, t), b = this.off(h.by, t); return [p[0] + a[0] - b[0] + h.o[0], p[1] + a[1] - b[1] + h.o[1], p[2] + a[2] - b[2] + h.o[2]]; }
    return this.M.length ? this.seg(last(this.M, t), t) : [0, 0, 0];
  }
  private az(k: Target, t: number, prev: number): number { if (k === null) return prev; if (typeof k === 'number') return k; const p = this.posAt(t), q = k === 'cam' ? this.d.camPos(t) : k instanceof Actor ? k.posAt(t) : k; return azim(p, q); }
  yawAt(t: number): number { let y = 0; const n = last(this.Y, t); let i = n; while (i > 0 && this.Y[i].d >= CUT) i--; for (i = Math.max(0, i); i <= n && i < this.Y.length; i++) { const k = this.Y[i], b = this.az(k.to, t, y); const u = k.d < CUT ? 1 : clamp((t - k.t) / k.d); y = y + wrap(b - y) * (u * u * (3 - 2 * u)); } return y; }
  private res(i: number, t: number): Pose { const k = this.P[i]; if (i === 0 || k.d < CUT) return k.p; const u = (t - k.t) / k.d; if (u >= 1) return k.p; this.from[i] ??= this.res(i - 1, k.t); return lerpPose(this.from[i]!, k.p, EASE[k.e](clamp(u))); }
  /** rig space -> stage */
  private out(v: V3, p: V3, yaw: number): V3 { const k = PX * this.size, a = yaw * Math.PI / 180, c = Math.cos(a), s = Math.sin(a); return [p[0] + k * (v[0] * c + v[2] * s), p[1] + k * v[1], p[2] + k * (v[2] * c - v[0] * s)]; }
  /** centre of the head in the attitude of this moment, without the bounce of the steps (what the camera follows) */
  headAt(t: number): V3 {
    if (!this.P.length) return [0, this.h, 0]; let q = this.res(last(this.P, t), t); const m = this.M[last(this.M, t)]; if (m?.gait) { const w = clamp((t - m.t) / 0.16) * clamp((m.t + m.d - t) / 0.16); q = { ...q, run: m.gait === 2 ? w : 0, walk: m.gait === 1 ? w : 0 }; }
    const b = bones(q, this.B, this.S, 0, true); return this.out(rooted(b, b.head), this.posAt(t), this.yawAt(t));
  }
  /** top of hair or crown above the feet */
  headY(t: number) { return this.headAt(t)[1] - this.posAt(t)[1] + this.crown; }
  eye(t: number): V3 { return this.headAt(t); }
  /** the palm of a hand exactly as drawn: 1 = its left, -1 = its right (the one that holds things). o = offset in metres (left, up, forward) */
  hand(side: 1 | -1 = -1, o: V3 = [0, 0, 0]) { return (t: number): V3 => { const f = this.frame(t), b = bones(f.pose, this.B, this.S), v = palm(b, this.B, side > 0 ? 0 : 1), k = PX * this.size; return this.out([v[0] + o[0] / k, v[1] + o[1] / k, v[2] + o[2] / k], f.pos, f.yaw); }; }
  /** tip of the object held in the right hand */
  tip(len = 0.15) { return (t: number): V3 => { const f = this.frame(t), b = bones(f.pose, this.B, this.S), a = b.arms[1], r = f.pose.rp * Math.PI / 180; let k: V3 = [a.fd[1] * b.K.x[2] - a.fd[2] * b.K.x[1], a.fd[2] * b.K.x[0] - a.fd[0] * b.K.x[2], a.fd[0] * b.K.x[1] - a.fd[1] * b.K.x[0]]; const l = Math.hypot(...k) || 1; k = [k[0] / l, k[1] / l, k[2] / l]; const L = len / (PX * this.size), A: V3 = [a.fd[0] * Math.cos(r) + k[0] * Math.sin(r), a.fd[1] * Math.cos(r) + k[1] * Math.sin(r), a.fd[2] * Math.cos(r) + k[2] * Math.sin(r)], v = palm(b, this.B, 1); return this.out(rooted(b, [v[0] + A[0] * L, v[1] + A[1] * L, v[2] + A[2] * L]), f.pos, f.yaw); }; }
  /** chest, for hits and threads */
  chest(t: number): V3 { const q = this.res(last(this.P, t), t), b = bones(q, this.B, this.S, 0, true); return this.out(rooted(b, b.neck), this.posAt(t), this.yawAt(t)); }
  speaking(t: number) { return this.talk.find(l => t >= l.t0 && t < l.t0 + l.dur); }

  frame(t0: number, twos = !this.smooth(t0)): { pos: V3; yaw: number; pose: Pose } {
    // drawn on twos, but a cut always starts from its own drawing
    const t = twos ? Math.max(Math.floor(t0 * 12 + 1e-4) / 12, Math.min(t0, this.d.shotAt(t0)?.t ?? 0)) : t0, pos = this.posAt(t0), yaw = this.yawAt(t); let p = { ...this.res(last(this.P, t), t) }; const def = getChar(this.castAt(t)), s = this.seed;
    // face: a new expression takes two or three drawings
    let f: PartialPose = {}; const fi = last(this.F, t); for (let i = Math.max(0, fi - 1); i <= fi && i < this.F.length; i++) { const k = this.F[i], u = i === fi ? clamp((t - k.t) / (k.d || 1e-3)) : 1, e = 1 - (1 - u) * (1 - u); const n: PartialPose = {}; for (const q of new Set([...Object.keys(f), ...Object.keys(k.p)]) as Set<keyof Pose>) { const b = q === 'eyeOpen' || q === 'iris' ? 1 : 0; n[q] = (f[q] ?? b) + ((k.p[q] ?? b) - (f[q] ?? b)) * e; } f = n; }
    p = Object.assign(p, f);
    // steps follow the ground really covered
    const mi = last(this.M, t), m = this.M[mi], dt = 1 / 24, jump = (k?: MK) => !!k && k.d < CUT; let lo = t - dt, hi = t + dt; for (const k of this.M) if (jump(k)) { if (k.t + k.d <= t + 1e-6) lo = Math.max(lo, k.t + k.d); else hi = Math.min(hi, k.t - 1e-4); } const a = this.posAt(lo), b = this.posAt(Math.max(hi, lo)), dT = Math.max(hi - lo, 1e-2), vx = (b[0] - a[0]) / dT, vy = (b[1] - a[1]) / dT, vz = (b[2] - a[2]) / dT, v = Math.hypot(vx, vz), Y = yaw * Math.PI / 180, loc = (x: number, z: number) => [x * Math.cos(Y) - z * Math.sin(Y), x * Math.sin(Y) + z * Math.cos(Y)];
    const [lx, lz] = loc(vx, vz); p.dx = clamp(lx / 5, -1.4, 1.4); p.dz = clamp(lz / 5, -1.4, 1.4); p.dy = clamp(vy / 7, -1.4, 1.4);
    if (m && m.gait && v > 0.05) { let D = 0; for (let i = 1; i <= mi; i++) if (this.M[i].gait) { const q = this.seg(i - 1, this.M[i].t), e = i === mi ? this.seg(i, t) : this.M[i].p; D += Math.hypot(e[0] - q[0], e[2] - q[2]); } const back = lz < -0.1 ? -1 : 1, w = clamp(v / (m.gait === 2 ? 1.6 : 0.4)); if (m.gait === 2) { p.run = w; p.phase = D / (RUN_CYCLE * this.size) * Math.PI * 2 * back; } else { p.walk = w; p.phase = D / (WALK_CYCLE * this.size) * Math.PI * 2 * back; } }
    // living hold: breath, weight shifts
    const st = def.motion.style, calm = st === 'solemn' ? 0.55 : st === 'mechanical' ? 0.25 : st === 'agile' ? 1.25 : 1, still = p.lift || p.flip ? 0.4 : 1, n = (k: number, r: number) => noise(t * r + s * 1.7, k + s) * calm * still;
    p = addPose(p, { px: n(1, 0.45) * 3, pTilt: n(1, 0.45) * 1.3, bend: n(2, 0.5) * 1.2, twist: n(3, 0.4) * 1.6, hTilt: n(4, 0.6) * 1.8, hNod: n(5, 0.55) * 1.2, lx: n(6, 0.7) * 0.014, ly: n(7, 0.6) * 0.012, rx: n(8, 0.7) * 0.014, ry: n(9, 0.6) * 0.012, lw: n(10, 0.8) * 3, rw: n(11, 0.8) * 3 });
    // gaze: the eyes jump first, the head follows a few frames later
    if (this.G.length) {
      const gi = last(this.G, t), k = this.G[gi], rel = (g: GK, tt: number): [number, number, number] => { if (g.to === null || g.to === undefined) return [0, 0, 0]; const e = this.eye(tt); if (typeof g.to === 'number') return [clamp(wrap(g.to - yaw), -110, 110), 0, g.k]; const q: V3 = g.to === 'cam' ? this.d.camPos(tt) : g.to instanceof Actor ? g.to.eye(tt) : g.to; return [clamp(wrap(azim(e, q) - yaw), -110, 110), clamp(Math.atan2(q[1] - e[1], Math.hypot(q[0] - e[0], q[2] - e[2])) * 180 / Math.PI, -60, 60), g.k]; };
      const A = gi ? rel(this.G[gi - 1], t) : [0, 0, 0], B = rel(k, t), eu = clamp((t - k.t) / 0.09), hu0 = clamp((t - k.t - 0.05) / (k.d || 0.01)), hu = hu0 * hu0 * (3 - 2 * hu0), H = (i: number) => A[i] * A[2] * (1 - hu) + B[i] * B[2] * hu, Ey = (i: number) => A[i] * A[2] * (1 - eu) + B[i] * B[2] * eu, base = p.twist + p.pYaw;
      const hy = clamp((H(0) - base * 0.8) * 0.72, -68, 68), hp = H(1) * 0.55; p.hYaw = p.hYaw * 0.25 + hy; p.hNod = p.hNod * 0.7 - hp - (B[2] && Math.abs(B[1]) > 1 ? p.bend * 0.3 : 0); p.lookX += clamp((Ey(0) - hy - base * 0.8) / 30, -1, 1); p.lookY += clamp((Ey(1) - hp) / 22, -1, 1);
    }
    // small eye darts, blinks (also on a change of gaze)
    const dk = Math.floor(t * 1.1 + s), gk = this.G[last(this.G, t)]; p.lookX = clamp(p.lookX + (hash(dk * 3.1 + s) - 0.5) * 0.18, -1, 1); p.lookY = clamp(p.lookY + (hash(dk * 5.7 + s) - 0.5) * 0.12, -1, 1);
    const every = def.motion.blinkEvery; if (every) { const g = gk && gk.t > 0.2 && gk.to !== null ? clamp(1 - Math.abs(t - gk.t - 0.05) / 0.09) : 0, bl = Math.max(blinkAmt(t + s * 0.37, every), g * 0.9); p.eyeOpen *= 1 - bl * 0.96; }
    // speech: mouth from the recording, head and body on the accents
    const l = this.speaking(t0); if (l) { const q = (t - l.t0) * 24, e = (i: number) => parseInt(l.env[clamp(Math.round(i), 0, l.env.length - 1)] ?? '0', 16) / 15, o = Math.max(e(q), e(q + 1) * 0.9), slow = (e(q - 3) + e(q - 1) + e(q + 1) + e(q + 3)) / 4, loud = /shout|angry/.test(l.mood) ? 1.25 : /cold|whisper/.test(l.mood) ? 0.72 : 1, ch = l.text[clamp(Math.floor((t - l.t0) / l.dur * l.text.length), 0, l.text.length - 1)]?.toLowerCase() ?? 'a', rd = /[ouòù]/.test(ch) ? 0.8 : /[qv]/.test(ch) ? 0.4 : 0;
      p.mouthOpen = Math.max(o > 0.08 ? 0.1 : 0, clamp(o * loud)); p.mouthRound = Math.max(p.mouthRound, rd * (o > 0.15 ? 1 : 0)); if (p.mouthOpen > 0.1) { p.teeth *= 0.4; p.mouthSmile *= 0.7; }
      const ac = Math.sin((t - l.t0) * 5.2 + s) * slow; p = addPose(p, { hNod: slow * 5 * loud - 1.5, hTilt: ac * 2.4, brow: (slow - 0.35) * 0.3, bend: slow * 1.8, twist: ac * 2.2, ry: ac * 0.035, ly: -ac * 0.025, rw: slow * 7, lw: slow * 5, shrug: slow * 0.08 }); }
    const held = this.propAt(t); if (held !== undefined) p.prop = held; if (p.prop && p.rh !== 6) p.rh = 4; p.eyeOpen = Math.max(0, p.eyeOpen); return { pos, yaw, pose: p };
  }
}
