/**
 * AUTOMATIC DIRECTOR – takes a script that has been read and stages it: who stands where, who looks at whom, which shot,
 * which gesture, when to cut. It works with the same tools as a hand-directed scene (Director, Actor) and obeys the same
 * grammar: one line of action, speaker and answer from opposite shoulders, closer when it hurts, no empty seconds.
 */
import { clamp } from '../core/math';
import { baseChar, getChar, hasChar } from '../character/registry';
import type { PropKind } from '../character/schema';
import type { FaceName, KeyName } from '../anim/keys';
import type { V3 } from '../figure/space';
import { dot, sub } from '../figure/space';
import { Beat, Do, EVERYONE, Mood, NARRATOR, Say, SceneDoc, Script } from '../script/parse';
import { estimate, linesOf } from '../script/lines';
import { Actor, Attitude } from './actor';
import { polar, wrap } from './cam';
import { Dialogue, Director, ShotSpec, SIZE, Timing } from './director';
import { MOVES, SETFX } from './moves';
import type { Env } from './painter';
import type { RoomName, SoundPlan } from '../sound/mix';

/** PLACE – what the automatic director must know of a set to work in it */
export interface Place {
  id: string; name: string; /** set to build (several places may share one) */ world: string; /** other names a writer may use */ words: string[]; text: string;
  /** middle of the acting area, azimuth of the camera side, free radius (m) */ o: V3; az: number; r: number;
  /** establishing shot, slowly moving to `to` */ wide: { pos: V3; look: V3; fov?: number; to?: V3 };
  env?: Env; /** values that turn day into night, if the set can */ night?: Env; /** always dark */ dark?: boolean; /** air of the place and how it answers, for the sound department */ air?: 'wind' | 'crowd' | 'hall' | 'rift' | 'none'; room?: RoomName;
}
export interface SceneSpan { t0: number; t1: number; title: string; place: string; air: string; room: RoomName; memory: boolean; /** music */ mood: string; line: number }
export interface Staged { d: Director; scenes: SceneSpan[]; /** line of the script being played, in time order */ cues: { t: number; line: number }[]; cast: string[] }
export type XZ = [x: number, z: number];

/** somebody on stage. x = metres to the right of the picture, z = metres towards the camera */
export interface Spot { id: string; ref: string; a: Actor; /** the others of a group ("the guards") */ kin: Actor[]; home: XZ; left: boolean; arm: PropKind | null; armed: boolean; low: boolean; beast: boolean; big: number; pose: string }
type Kind = 'two' | 'ots' | 'ms' | 'mcu' | 'cu' | 'low';
const LEFT: XZ[] = [[-0.62, 0.05], [-1.22, -0.5], [-0.5, -1.05], [-1.8, 0.05], [-1.3, -1.45], [-2.3, -0.65]], RIGHT: XZ[] = [[0.62, -0.05], [1.25, -0.55], [0.44, -1.1], [1.84, 0], [1.34, -1.5], [2.35, -0.7]];
const COMES = /^(enter|appear|land|fly|run|walk|approach)$/, HARD = /^(attack|fight|block|dodge|power|break)$/;

/** attitudes and faces for every mood: the wheel never gives the same one twice in a row */
const ACT: Record<Mood, KeyName[]> = {
  neutral: ['explain', 'hip1', 'open', 'explain2', 'stand', 'offer'], ask: ['open', 'explain', 'shrug', 'offer', 'think'], angry: ['point', 'explain2', 'finger', 'clench', 'hips'], shout: ['point', 'open', 'command', 'raise'], sad: ['slump', 'chest', 'behind', 'clasp'], cry: ['grief', 'chest', 'clasp'], tender: ['chest', 'offer', 'clasp', 'open'],
  whisper: ['whisper', 'hush', 'clasp'], fear: ['scared', 'plead', 'recoil'], shock: ['recoil', 'open', 'temple'], cold: ['behind', 'proud', 'crossed', 'finger'], irony: ['hip1', 'shrug', 'crossed', 'explain2'], joy: ['open', 'hips', 'chest', 'explain2'], stern: ['proud', 'finger', 'hips', 'explain2', 'point'], doubt: ['think', 'shrug', 'clasp', 'temple'], strain: ['clench', 'temple', 'slump'], awe: ['open', 'clasp', 'reachUp'], plead: ['plead', 'offer', 'chest', 'reach'],
};
const FACE: Record<Mood, FaceName[]> = {
  neutral: ['neutral', 'smile', 'stern'], ask: ['doubt', 'neutral', 'worried'], angry: ['angry', 'rage'], shout: ['rage', 'angry'], sad: ['sad'], cry: ['cry'], tender: ['tender', 'warm'], whisper: ['worried', 'stern', 'neutral'], fear: ['fear', 'worried'], shock: ['shock', 'fear'], cold: ['cold', 'blank'], irony: ['smirk', 'grin'], joy: ['grin', 'smile'], stern: ['stern', 'angry'], doubt: ['doubt', 'worried'], strain: ['strain', 'worried'], awe: ['awe'], plead: ['worried', 'sad'],
};
/** how the one who listens takes it */
const HEARS: Partial<Record<Mood, FaceName[]>> = { angry: ['worried', 'stern', 'angry'], shout: ['shock', 'stern', 'worried'], sad: ['worried', 'sad'], cry: ['tender', 'sad'], tender: ['warm', 'tender'], fear: ['worried', 'stern'], shock: ['worried', 'doubt'], cold: ['stern', 'fear', 'angry'], irony: ['doubt', 'smirk', 'stern'], joy: ['smile', 'grin'], plead: ['worried', 'cold'], awe: ['awe', 'smile'], ask: ['neutral', 'doubt'] };
const LISTEN: KeyName[] = ['stand', 'crossed', 'hip1', 'listen', 'behind', 'stand', 'clasp'];
const WEAPON = /^(sword|pike|staff|sickle|broom|rod|toysword)$/, TUNED = /^(fork|greatfork|horn|book)$/;
const esc = (s: string) => s.replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]!));

export class Stage {
  readonly d: Director; readonly here = new Map<string, Spot>(); place!: Place; readonly known = new Set<string>(); readonly spans: SceneSpan[] = []; readonly cues: Staged['cues'] = [];
  private people = new Map<string, { a: Actor; kin: Actor[]; ref: string }>(); private wheels = new Map<string, number>(); private envs = new Set<string>(); private since = 0; private framed = new Map<string, Kind>(); private last = ''; private voices: string[] = []; private fresh = false; private titled = false; private heat = 0; private visits = new Map<string, number>(); private sc!: SceneDoc;
  constructor(private script: Script, private places: Place[], private timing: Timing) {
    const lines = linesOf(script), dlg: Dialogue = { episode: 0, title: script.title, scenes: { film: lines.map(l => ({ id: l.id!, char: this.base(l.who), mood: l.mood, fx: l.off || l.who === NARRATOR ? 'voice-over' : '', who: l.who === NARRATOR ? 'Narratore' : l.who === EVERYONE ? 'Tutti' : getChar(l.who).name, text: l.text })) } };
    this.d = new Director('film', dlg, timing);
  }
  private base(ref: string) { return ref.split('@')[0]; }

  // ------------------------------------------------------------------ geometry of the acting area
  private get R() { return polar(this.place.az + 90, 0, 1); } private get C() { return polar(this.place.az, 0, 1); }
  at(x: number, z: number, y = 0): V3 { const { R, C } = this, o = this.place.o; return [o[0] + R[0] * x + C[0] * z, o[1] + y, o[2] + R[2] * x + C[2] * z]; }
  xz(p: V3): XZ { const v = sub(p, this.place.o); return [dot(v, this.R), dot(v, this.C)]; }
  pos(s: Spot): XZ { return this.xz(s.a.posAt(this.d.t)); }
  /** keeps a point inside the free floor */
  fit([x, z]: XZ, k = 1): XZ { const r = (this.place.r + 0.4) * k, l = Math.hypot(x, z * 1.25); return l > r ? [x * r / l, z * r / l] : [x, z]; }
  /** azimuth from a point towards another; `open` turns the body to the camera, as actors do. n = where the camera is for these two */
  aim([x, z]: XZ, q: XZ, open = 32, n = 0) { let a = wrap(Math.atan2(q[0] - x, q[1] - z) * 180 / Math.PI - n); a -= Math.sign(a) * Math.min(open, Math.abs(a)); return this.place.az + n + clamp(a, -132 + open, 132 - open); }
  /** the camera stays across the line that joins two people: 0 when they stand side by side, turned when one is further back */
  axis(p: XZ, q: XZ) { const a = Math.atan2(q[0] - p[0], q[1] - p[1]) * 180 / Math.PI, l = Math.hypot(q[0] - p[0], q[1] - p[1]); if (l < 0.3) return 0; const u = wrap(a - 90), v = wrap(a + 90); return clamp(Math.abs(u) < Math.abs(v) ? u : v, -48, 48); }
  private leftIn(p: XZ, q: XZ, n: number) { const c = Math.cos(n * Math.PI / 180), s = Math.sin(n * Math.PI / 180); return (p[0] - q[0]) * c - (p[1] - q[1]) * s < 0; }
  isLeft(s: Spot, of?: Spot) { const x = this.pos(s)[0], y = of && of !== s ? this.pos(of)[0] : 0; return Math.abs(x - y) < 0.05 ? s.left : x < y; }
  gap(a: Spot, b: Spot) { const p = this.pos(a), q = this.pos(b); return Math.hypot(p[0] - q[0], p[1] - q[1]); }
  /** next one of a list, never twice the same */
  pick<T>(key: string, L: readonly T[]): T { const i = (this.wheels.get(key) ?? [...key].reduce((a, c) => a * 31 + c.charCodeAt(0), 5) % 7) + 1; this.wheels.set(key, i); return L[i % L.length]; }

  // ------------------------------------------------------------------ people
  private person(ref: string) {
    const id = this.base(ref); let p = this.people.get(id); if (!p) { const def = baseChar(id), many = /^(i|gli|le)\s/i.test(def.name); p = { a: this.d.actor(id, ref), kin: many ? [1, 2].map(i => this.d.actor(`${id}#${i}`, ref)) : [], ref }; this.people.set(id, p); }
    if (p.ref !== ref) { p.ref = ref; for (const a of [p.a, ...p.kin]) a.wear(ref); } return p;
  }
  private spot(ref: string, home: XZ, left: boolean): Spot { const p = this.person(ref), id = this.base(ref), def = getChar(ref), arm = def.toon?.prop, s: Spot = { id, ref, a: p.a, kin: p.kin, home, left, arm: arm && (WEAPON.test(arm) || TUNED.test(arm)) ? arm : null, armed: false, low: false, beast: !!def.toon?.body, big: p.a.size, pose: 'stand' }; this.here.set(id, s); if (def.look?.shield) for (const a of [s.a, ...s.kin]) a.hold({ shield: 0 }); return s; }
  private group(s: Spot, i: number): XZ { return [(i ? 1 : -1) * (0.72 + 0.1 * i) * s.big, -0.62 - 0.3 * i]; }
  /** everything a person does is done by the whole group, a little later */
  each(s: Spot, f: (a: Actor, delay: number, i: number) => void) { [s.a, ...s.kin].forEach((a, i) => f(a, i * 0.07, i)); return this; }
  put(s: Spot, [x, z]: XZ, look: XZ = [0, 0.4], pose: Attitude = 'stand', face: FaceName = 'neutral', y = 0) { this.each(s, (a, _, i) => { const g = i ? this.group(s, i - 1) : [0, 0]; a.clear().put(this.at(x + g[0], z + g[1], y), this.aim([x + g[0], z + g[1]], look), s.beast ? 'stand' : pose, face); }); s.pose = String(pose); s.low = false; return this; }
  /** walks, runs or flies there, looking where it goes */
  go(s: Spot, p: XZ, dur: number, how: 'walk' | 'run' | 'fly' = 'walk', o: { after?: number; arc?: number; turn?: boolean; e?: 'lin' | 'in' | 'out' | 'io' } = {}) { this.each(s, (a, w, i) => { const g = i ? this.group(s, i - 1) : [0, 0], q = this.at(p[0] + g[0], p[1] + g[1]), k = { ...o, after: (o.after ?? 0) + w }; if (how === 'fly') a.fly(q, dur, k); else a[how](q, dur, k); }); return this; }
  act(s: Spot, p: Attitude, o: { in?: number; after?: number; e?: 'snap' | 'soft' | 'hit' | 'heavy' | 'lin' } = {}) { if (!s.beast) this.each(s, (a, w) => a.pose(p, { ...o, after: (o.after ?? 0) + w })); s.pose = String(p); return this; }
  face(s: Spot, f: FaceName, after = 0) { this.each(s, (a, w) => a.face(f, { after: after + w })); return this; }
  look(s: Spot, to: Spot | V3 | null, after = 0) { this.each(s, (a, w) => a.look(to === null ? null : Array.isArray(to) ? to : this.eye(to), after + w, to === null || Array.isArray(to) ? 1 : 0.62)); return this; }
  private eye(s: Spot) { return s.beast ? this.at(...this.pos(s), 1.1 * s.big) : s.a; }
  turn(s: Spot, to: Spot | XZ, dur = 0.3, after = 0, open = 32) { const p = this.pos(s), q = Array.isArray(to) ? to : this.pos(to), n = this.aim(p, q, open, Array.isArray(to) ? 0 : this.axis(p, q)); this.each(s, (a, w) => a.turn(n, { in: dur, after: after + w })); return this; }
  /** takes the weapon in hand */
  draw(s: Spot, on = true) { if (s.arm && s.armed !== on) { s.armed = on; this.each(s, a => a.take(on ? s.arm : null)); } if (s.a.def.look?.shield) this.each(s, a => a.hold({ shield: on ? 1 : 0 })); if (on) this.heat = 4; return this; }
  rise(s: Spot) { if (s.low) { s.low = false; this.act(s, 'stand', { in: 0.3, e: 'soft' }); } return this; }
  others(...no: (Spot | undefined)[]) { return [...this.here.values()].filter(x => !no.includes(x)); }
  accent(s: Spot) { return s.a.def.colors.accent ?? '#ffd479'; }
  /** the one they are talking to, or fighting with */
  partner(s: Spot): Spot | undefined { const l = this.here.get(this.last); if (l && l !== s && !(l.beast && l.low)) return l; const left = this.isLeft(s), up = this.others(s).filter(x => !(x.beast && x.low)); return (up.length ? up : this.others(s)).sort((a, b) => +(this.isLeft(a) === left) - +(this.isLeft(b) === left) || this.gap(a, s) - this.gap(b, s))[0]; }
  /** the last one who spoke to them and is still here */
  private heard(s: Spot) { for (const v of this.voices) { const h = v !== s.id ? this.here.get(v) : undefined; if (h) return h; } return undefined; }
  /** somebody who must be on stage now */
  need(ref: string, away = false): Spot {
    const id = this.base(ref), h = this.here.get(id); if (h) { if (h.ref !== ref && ref.includes('@')) { this.person(ref); h.ref = ref; } return h; }
    const home = this.homes.get(id) ?? this.fit([this.here.size % 2 ? 1.2 : -1.2, -0.6]), s = this.spot(ref, home, home[0] < 0); if (!away) this.put(s, home, [0, 0.2]); return s;
  }
  private homes = new Map<string, XZ>();

  // ------------------------------------------------------------------ shots
  cut(a: ShotSpec, b?: Partial<ShotSpec> & { e?: 'inOut' | 'out' | 'in' | 'linear' }) { this.d.shot(a, b); this.fresh = false; return this; }
  /** everybody else is left out of the picture if they would cover these, or be cut by its edge */
  only(...L: Spot[]) { return L.flatMap(s => [s.a, ...s.kin]); }
  /** the part of a body that the camera frames */
  on(s: Spot): Actor | ((t: number) => V3) { if (!s.beast) return s.a; const k = s.big; return t => { const p = s.a.posAt(t), y = s.a.yawAt(t) * Math.PI / 180; return [p[0] + Math.sin(y) * 0.25 * k, p[1] + 0.8 * k, p[2] + Math.cos(y) * 0.25 * k]; }; }
  /** picture height that holds these people */
  span(L: Spot[], air = 1.05) { const X = L.map(s => this.pos(s)[0]), w = Math.max(...X) - Math.min(...X) + air + 0.25 * Math.max(0, ...L.map(s => s.big - 1)) * 4, tall = Math.max(...L.map(s => s.a.headY(this.d.t))); return clamp(Math.max(w * 0.62, 1.3, L.some(s => s.beast || s.low || s.big > 1.4) || Math.max(...L.map(s => s.a.headY(this.d.t))) - Math.min(...L.map(s => s.a.headY(this.d.t))) > 0.6 ? tall * 1.12 : 0), 1.3, 7); }
  frame(kind: Kind, s: Spot, to?: Spot, mood: Mood = 'neutral'): ShotSpec {
    const n = to ? this.axis(this.pos(s), this.pos(to)) : 0, left = to ? this.leftIn(this.pos(s), this.pos(to), n) : this.isLeft(s), m = left ? 1 : -1, wide = this.place.r < 2 ? 58 : 76, az = this.place.az + n, side = (a: number) => this.place.az + clamp(n + m * a, -wide, wide), k = s.big > 1.25 ? Math.pow(s.big, 0.9) : Math.pow(clamp(s.a.h / 1.75, 0.7, 1.05), 0.5), el = /angry|cold|stern|shout/.test(mood) ? -5 : /fear|sad|cry|plead/.test(mood) ? 6 : this.pick('el', [2, 4, 0, 3, -3]);
    const clean = this.only(s); if (s.beast) return { on: this.on(s), size: (kind === 'cu' ? 1.3 : 2.1) * s.big, az: side(30), el: 2, x: -m * 0.05, clean };
    if (kind === 'two' && to) return { on: [this.on(s), this.on(to)], size: this.span([s, to]), az: az + this.pick('two', [0, 14, -14, 6]), el: 2, clean: this.only(s, to) };
    if (kind === 'ots' && to && !to.beast) return left ? { on: s.a, ots: to.a, size: this.pick('ots', [1, 0.92, 1.12]) * k, side: -1, x: -0.13, clean } : { on: s.a, ots: to.a, size: this.pick('ots', [1, 0.92, 1.12]) * k, side: 1, x: 0.17, dist: 1.15, off: 0.78, clean };
    if (kind === 'low') return { on: s.a, size: 1.5 * k, az: side(24), el: -9, x: -m * 0.06, fov: 42, clean };
    const H = kind === 'cu' ? SIZE.cu : kind === 'ms' ? SIZE.ms : SIZE.mcu; return { on: s.a, size: H * k, az: side(this.pick('az', [34, 26, 40, 30])), el, x: -m * 0.07, clean };
  }
  /** the whole scene from the place's own point of view, or a group shot when we have already been there */
  wide(dur = 3) {
    const n = (this.visits.get(this.place.id) ?? 0) + 1, w = this.place.wide, L = [...this.here.values()]; this.visits.set(this.place.id, n); void dur;
    if (n % 2 || !L.length) this.d.shot({ pos: w.pos, look: w.look, fov: w.fov ?? 46, hand: 0.4 }, w.to ? { pos: w.to, e: 'out' } : undefined); else { const H = this.span(L, 1.8) * 1.25; this.d.shot({ on: L.map(s => this.on(s)), size: H, az: this.place.az + (n % 4 ? -22 : 22), el: 5, fov: 40 }, { size: H * 0.88 }); }
    this.since = 0;
  }
  group2(L: Spot[], o: Partial<ShotSpec> = {}): ShotSpec { return { on: L.map(s => this.on(s)), clean: this.only(...L), size: this.span(L), az: this.place.az, el: 2, ...o }; }
  /** who is who, the first time somebody is seen close */
  private card(s: Spot, after = 0.12) { if (this.known.has(s.id)) return; this.known.add(s.id); this.d.card(s.a, { after, side: this.isLeft(s) ? 1 : -1, dur: 2.1 }); }

  // ------------------------------------------------------------------ dialogue
  private cover(s: Spot, to: Spot | undefined, b: Say, dur: number): Kind {
    const strong = /shout|angry|cry|shock|fear|awe|plead|tender/.test(b.mood), prev = this.framed.get(s.id), dh = to ? Math.abs(s.a.headY(this.d.t) - to.a.headY(this.d.t)) : 0; let k: Kind;
    if (!this.known.has(s.id)) k = dur > 1.6 ? 'ms' : 'mcu'; else if (!to) k = this.pick('solo', ['mcu', 'ms', 'cu'] as const); else if (this.since >= 6) k = 'two'; else if (this.last === s.id) k = prev === 'cu' ? 'ms' : 'cu';
    else if (strong) k = this.pick('hot', ['cu', 'ots', 'mcu', 'cu'] as const); else if (/cold|stern/.test(b.mood) && this.pick('low', [0, 1, 0])) k = 'low'; else k = this.pick('talk', ['ots', 'ots', 'mcu', 'ots', 'two', 'cu'] as const);
    if (k === 'ots' && (dh > 0.42 || s.low || to!.low || to!.beast || this.gap(s, to!) > 2.6 || this.gap(s, to!) < 0.6)) k = prev === 'mcu' ? 'cu' : 'mcu'; if (k === prev && k !== 'ots') k = k === 'cu' ? 'mcu' : k === 'mcu' ? 'ms' : k === 'ms' ? 'cu' : 'mcu'; return k;
  }
  private play(s: Spot, b: Say, dur: number, o: { gap?: number; keep?: number } = {}) {
    const d = this.d, t0 = d.t, id = b.id!; if (!s.low && !s.beast) { let p = this.pick(`act:${s.id}:${b.mood}`, ACT[b.mood]); if (p === s.pose) p = this.pick(`act:${s.id}:${b.mood}`, ACT[b.mood]); if (s.armed && /think|temple|chest|clasp|crossed|behind|whisper|hush/.test(p)) p = 'proud'; const side = !s.armed && !this.isLeft(s) && /^(explain|point|finger|offer|open|think|hip1|shrug)$/.test(p) && this.pick('mir', [0, 1]) ? '~' : ''; this.act(s, side + p as Attitude, { in: /shout|angry|shock|fear/.test(b.mood) ? 0.22 : 0.34, after: 0.02, e: /sad|tender|whisper|cry/.test(b.mood) ? 'soft' : 'snap' }); if (dur > 2.9) { const q = this.pick(`act:${s.id}:${b.mood}`, ACT[b.mood]); this.act(s, s.armed ? 'explain2' : q, { after: dur * 0.52, in: 0.36, e: 'soft' }); } }
    else if (s.low && /shout|angry|strain/.test(b.mood)) this.act(s, 'knees', { in: 0.2 });
    this.face(s, this.pick(`face:${s.id}:${b.mood}`, FACE[b.mood]), -0.04); d.say(id, { gap: o.gap ?? 0.1, keep: o.keep, who: s.a }); const l = s.a.talk[s.a.talk.length - 1]; for (const k of s.kin) if (l) k.talk.push(l); return t0;
  }
  /** everyone turns to the one who speaks */
  private listen(s: Spot, to: Spot | undefined, b: Say) {
    this.others(s).forEach((o, i) => { this.look(o, s, 0.04 + 0.07 * i); if (o.low || o.beast) { if (HEARS[b.mood]) this.face(o, this.pick(`hears:${o.id}`, HEARS[b.mood]!), 0.3); return; } this.turn(o, s, 0.4, 0.06 + 0.07 * i); if (HEARS[b.mood] && (o === to || i % 2 === 0)) this.face(o, this.pick(`hears:${o.id}:${b.mood}`, HEARS[b.mood]!), 0.25 + 0.1 * i); else this.face(o, 'neutral', 0.3); if (!o.armed && this.pick(`shift:${o.id}`, [1, 0, 0])) this.act(o, this.pick(`rest:${o.id}`, LISTEN), { in: 0.5, after: 0.2 + 0.2 * i, e: 'soft' }); });
    if (to) this.look(s, to, -0.02).turn(s, to, 0.3); else this.look(s, this.others(s)[0] ?? null);
  }
  say(b: Say) {
    const d = this.d, dur = this.timing[b.id!].dur; if (b.who === NARRATOR || (b.off && !this.here.has(this.base(b.who)))) return this.over(b, dur); if (b.who === EVERYONE) return this.chorus(b, dur);
    const s = this.need(b.who), to = (b.to && b.to !== EVERYONE ? this.here.get(this.base(b.to)) : undefined) ?? this.heard(s) ?? this.partner(s); if (this.voices[0] !== s.id) this.voices = [s.id, ...this.voices.filter(v => v !== s.id)].slice(0, 6); s.a.clear(); if (this.heat > 0 && --this.heat === 0) for (const x of this.here.values()) this.draw(x, false); this.settle(s, to);
    const quick = b.text.length < 22 || /[!]$/.test(b.text), gap = /sad|cry|awe|tender/.test(b.mood) ? 0.16 : quick ? 0.05 : 0.1;
    // the first line starts over the view of the place, then we go to the one who speaks
    if (this.fresh && (this.titled || dur <= 1.7)) { if (!this.titled) d.wait(0.5); this.fresh = this.titled = false; }
    if (this.fresh) { this.listen(s, to, b); d.wait(0.3); const t0 = this.play(s, b, dur, { gap }), t1 = d.t, c = clamp(dur * 0.35, 0.6, 1.1); { d.t = t0 + c; const k: Kind = this.known.has(s.id) ? (to ? 'ots' : 'mcu') : 'ms', f = this.frame(k === 'ots' && to && Math.abs(s.a.headY(d.t) - to.a.headY(d.t)) > 0.42 ? 'ms' : k, s, to, b.mood); d.shot(f, this.drift(f, dur - c, b.mood)); this.card(s); this.framed.set(s.id, k); } d.t = t1; this.fresh = false; this.last = s.id; this.since = 1; return; }
    const k = this.cover(s, to, b, dur), f = this.frame(k, s, to, b.mood); d.shot(f, this.drift(f, dur, b.mood)); if (k !== 'two') this.card(s); this.framed.set(s.id, k); this.since = k === 'two' ? 0 : this.since + 1; this.listen(s, to, b); const t0 = this.play(s, b, dur, { gap }), t1 = d.t;
    // long lines are cut on the face of the one who listens
    if (to && dur > 3.3 && !to.beast) { d.t = t0 + dur * 0.55; const r = this.frame(this.framed.get(to.id) === 'cu' ? 'mcu' : 'cu', to, s); d.shot(r, { x: (r.x ?? 0) * 0.6 }); this.card(to); d.t = t0 + dur * 0.55 + clamp(dur * 0.22, 0.8, 1.3); if (t1 - d.t > 0.7) { const g = this.frame(k === 'cu' ? 'mcu' : 'cu', s, to, b.mood); d.shot(g, this.drift(g, t1 - d.t, b.mood)); this.framed.set(s.id, k === 'cu' ? 'mcu' : 'cu'); } this.since++; } d.t = t1; this.last = s.id;
  }
  /** a slow push for what matters, a slight drift for the rest, nothing on short lines */
  private drift(f: ShotSpec, dur: number, mood: Mood): Partial<ShotSpec> | undefined { if (dur < 1.3 || f.ots) return undefined; const H = typeof f.size === 'number' ? f.size : 1; return /shout|angry|cry|awe|sad|tender|fear|cold|plead/.test(mood) || dur > 2.8 ? { size: H * 0.86 } : { x: (f.x ?? 0) * 0.5 }; }
  /** nobody stays glued to somebody else or out of the picture after an action: the cut hides the step */
  private settle(s: Spot, to?: Spot) { const L = [s, ...(to ? [to] : [])]; for (const x of L) { const p = this.pos(x), far = Math.hypot(p[0], p[1]) > this.place.r + 0.7, tight = L.length > 1 && this.gap(s, to!) < 0.7 * Math.max(1, Math.max(s.big, to!.big) * 0.8) && x === s && this.last !== s.id; if (far || (tight && !this.held)) { const q = far ? x.home : this.fit([p[0] + (this.isLeft(x, to) ? -0.36 : 0.36), p[1]]), low = x.low, pose = x.pose; this.put(x, q, to && x === s ? this.pos(to) : this.pos(s), low ? 'knees' : (pose as Attitude)); x.low = low; } } }
  /** two people in each other's arms are left there */
  held = false;
  /** narrator, or somebody who is not in the room */
  private over(b: Say, dur: number) {
    const d = this.d, L = [...this.here.values()], s = d.shotAt(d.t); if (this.fresh) d.wait(0.35); else if (!L.length || this.pick('over', [0, 1, 1]) === 0) this.wide(dur); else if (!s || d.t - s.t > 1) { const w = this.pick('overwho', L), f = this.frame(this.pick('overkind', ['ms', 'cu', 'low'] as const), w, undefined, b.mood); d.shot(f, this.drift(f, dur, 'sad')); if (HEARS[b.mood]) this.face(w, this.pick('overface', HEARS[b.mood]!)); }
    const t0 = d.t; d.say(b.id!, { gap: 0.12 }); if (dur > 3.4 && L.length) { const t1 = d.t; d.t = t0 + dur * 0.5; const w = this.pick('overwho', L), f = this.frame('cu', w); d.shot(f, this.drift(f, dur / 2, 'sad')); d.t = t1; } this.fresh = false; this.last = '';
  }
  private chorus(b: Say, dur: number) { const d = this.d, L = [...this.here.values()]; if (!L.length) return this.over(b, dur); if (this.fresh) d.wait(0.2); else d.shot(this.group2(L, { size: this.span(L) * 1.05 }), { size: this.span(L) * 0.95 }); for (const s of L) if (!s.low) this.act(s, this.pick(`act:${s.id}:${b.mood}`, ACT[b.mood]), { in: 0.25 }).face(s, this.pick(`face:${b.mood}`, FACE[b.mood])); d.say(b.id!, { gap: 0.1, who: L[0].a }); const l = L[0].a.talk[L[0].a.talk.length - 1]; for (const s of L) for (const a of [s.a, ...s.kin]) if (a !== L[0].a && l) a.talk.push(l); this.fresh = false; this.since = 0; this.last = ''; }

  // ------------------------------------------------------------------ scenes
  private sides(sc: SceneDoc) {
    const cast = sc.cast.filter(r => hasChar(r)).slice(0, 12), ids = [...new Set(cast.map(r => this.base(r)))], refs = new Map(cast.map(r => [this.base(r), r] as const)), says = sc.beats.filter((b): b is Say => b.k === 'say' && b.who !== NARRATOR && b.who !== EVERYONE), does = sc.beats.filter((b): b is Do => b.k === 'do' && b.who[0] !== EVERYONE), count = (id: string) => says.filter(b => this.base(b.who) === id).length;
    const A = says[0] ? this.base(says[0].who) : does[0] ? this.base(does[0].who[0]) : ids[0], B = says[0]?.to ? this.base(says[0].to) : says.find(b => this.base(b.who) !== A) ? this.base(says.find(b => this.base(b.who) !== A)!.who) : ids.find(i => i !== A);
    const rel = (x: string, y?: string) => { if (!y || x === y) return 0; let v = getChar(x).group && getChar(x).group === getChar(y).group ? 1 : 0; for (const b of does) { const P = b.who.map(w => this.base(w)), q = b.to ? this.base(b.to) : ''; if ((P.includes(x) && q === y) || (P.includes(y) && q === x)) v += HARD.test(b.act) ? -3 : /hug|caress|give/.test(b.act) ? 1 : 0; } return v; };
    const L: string[] = A ? [A] : [], R: string[] = B ? [B] : []; for (const id of ids.filter(i => i !== A && i !== B).sort((x, y) => count(y) - count(x))) { const v = rel(id, A) - rel(id, B); (v > 0 ? L : v < 0 ? R : L.length <= R.length ? L : R).push(id); }
    const kx = clamp(this.place.r / 1.8, 0.8, 1.15) * (ids.length > 3 ? 1.12 : 1); this.homes.clear(); const lay = (Q: string[], S: XZ[]) => Q.forEach((id, i) => { const s = S[Math.min(i, S.length - 1)], big = getChar(refs.get(id) ?? id).toon?.stage ?? 1, wide = big > 1.25 ? big * 0.75 : 1; this.homes.set(id, [s[0] * kx * wide, (s[1] - (big > 1.25 ? 0.6 * big : 0)) * kx]); }); lay(L, LEFT); lay(R, RIGHT);
    const comes = (id: string) => { const b = sc.beats.find(b => (b.k === 'say' && this.base(b.who) === id && !b.off) || (b.k === 'do' && b.who.some(w => this.base(w) === id))); return !b ? false : b.k === 'do' ? COMES.test(b.act) && !(b.act === 'walk' || b.act === 'approach' || b.act === 'run' || b.act === 'fly') || (b.act === 'approach' && ids.length < 3 && sc.beats.indexOf(b) > 0) : false; };
    return ids.map(id => ({ id, ref: refs.get(id)!, present: !comes(id) && !(says.length && says.filter(b => this.base(b.who) === id).length && says.filter(b => this.base(b.who) === id).every(b => b.off)) }));
  }
  scene(sc: SceneDoc, i: number) {
    const d = this.d, t0 = d.t; this.sc = sc; for (const s of this.here.values()) this.each(s, a => a.clear().hide()); this.here.clear(); this.last = ''; this.voices = []; this.framed.clear(); this.held = false; this.heat = 0;
    this.place = this.places.find(p => p.id === sc.place) ?? this.places[0]; d.world(this.place.world); const env: Env = { ...this.place.env, ...(sc.night ? this.place.night : {}) }; for (const k of Object.keys(env)) this.envs.add(k); for (const k of this.envs) d.set(k, env[k] ?? 0);
    const cast = this.sides(sc); for (const c of cast) if (c.present) { const h = this.homes.get(c.id)!, s = this.spot(c.ref, h, h[0] < 0); this.put(s, h, this.homes.size > 1 ? [-h[0] * 0.6, h[1] * 0.3] : [0.3, 1.4], this.pick(`rest:${s.id}`, LISTEN)); }
    const L = [...this.here.values()]; for (const s of L) { const p = L.filter(x => x !== s && x.left !== s.left)[0] ?? L.find(x => x !== s); if (p) this.look(s, p); }
    d.mark(sc.music ?? mood(sc)); if (sc.memory) { d.flash('#fff6d8', 0.9, 0.35).sfx('memory', { gain: 0.6 }); } this.wide(); this.fresh = true; this.titled = i === 0;
    if (i === 0) { d.title(`<b>${esc(this.script.title)}</b>${this.script.sub ? `<span>${esc(this.script.sub)}</span>` : ''}`, 2.2, 'big').sfx('title', { gain: 0.7 }); d.wait(1.7); } else { const n = sc.title.replace(/[,–-]?\s*(notte|giorno|sera|alba|tramonto)\.?$/i, '').replace(/[.*#]/g, '').trim(); if (n && !/^scena\b/i.test(n)) d.title(esc(n[0].toUpperCase() + n.slice(1)), 1.7, 'loc', 0.08); }
    sc.beats.forEach((b, j) => { this.cues.push({ t: d.t, line: b.line }); this.beat(b, sc.beats[j + 1]); });
    if (d.t - (d.shotAt(d.t)?.t ?? 0) < 0.35) d.wait(0.35); d.wait(0.12); if (sc.memory) d.washes.push({ t0, t1: d.t, color: '#ffc55e', a: 0.2, blend: 'soft-light', fi: 0.2, fo: 0.2 }); this.spans.push({ t0, t1: d.t, title: sc.title, place: this.place.name, air: this.place.air ?? 'none', room: this.place.room ?? 'house', memory: sc.memory, mood: sc.music ?? mood(sc), line: sc.line });
  }
  private beat(b: Beat, next?: Beat) {
    const d = this.d; if (b.k === 'say') return this.say(b); if (b.k === 'caption') { d.title(`<b>${esc(b.text)}</b>`, 1.6, 'cap'); d.wait(1.5); return; } if (b.k === 'fx') { SETFX[b.fx](this, b, next); return; }
    const all = b.who[0] === EVERYONE, who = all ? [...this.here.values()] : b.who.filter(r => hasChar(r)).map(r => this.need(r, COMES.test(b.act))), to = b.to && hasChar(b.to) ? this.need(b.to) : undefined; if (!who.length) return; for (const s of who) this.each(s, a => a.clear()); if (HARD.test(b.act)) { this.heat = 4; this.held = false; } if (b.act !== 'hug') this.held &&= b.act === 'cry' || b.act === 'caress' || b.act === 'smile';
    MOVES[b.act](this, who, to, b, next); this.last = who[0].id; if (!/^(look|turn|smile|nod|no|think)$/.test(b.act)) this.fresh = false;
  }
  /** a short reaction: on its own if somebody else speaks next, otherwise it goes with the words */
  moment(s: Spot, next: Beat | undefined, dur: number, kind: Kind = 'cu') { const d = this.d; if (next?.k === 'say' && this.base(next.who) === s.id) return; if (this.fresh) { d.wait(0.5); return; } const f = this.frame(this.framed.get(s.id) === kind ? 'mcu' : kind, s, this.partner(s)); d.shot(f, { size: (typeof f.size === 'number' ? f.size : 1) * 0.93 }); this.card(s); this.framed.set(s.id, kind); d.wait(dur); }
  get opening() { return this.fresh; }
  /** already on stage and visible */
  shown(s: Spot) { return s.a.visible(this.d.t); }
  /** same side of the story: a power meant for them helps, it does not strike */
  allies(a: Spot, b: Spot) { return !!a.a.def.group && a.a.def.group === b.a.def.group; }
  /** the light comes back with the next scene */
  dimmed() { this.envs.add('dim'); }
  seenNow(s: Spot) { this.card(s); }
  build(): Staged { this.script.scenes.forEach((s, i) => this.scene(s, i)); const d = this.d; d.wash('#000000', 1, 0.9, { fi: 0.8, fo: 0, after: -0.25 }); d.wait(0.6); d.end(); return { d, scenes: this.spans, cues: this.cues, cast: [...this.people.keys()] }; }
}
/** what the music should say, from what happens */
/** the music of a scene that does not ask for one: what people do and how they speak decide */
function mood(sc: SceneDoc) {
  const n = (re: RegExp) => sc.beats.reduce((a, b) => a + (b.k === 'say' ? +re.test(b.mood) : b.k === 'do' ? 1.6 * +re.test(b.act) : +(b.k === 'fx' && re.test(b.fx))), 0) / Math.max(1, sc.beats.length);
  const S: [string, number][] = [['battaglia', n(/attack|fight|block|dodge|shout|boom|run/) * 1.5], ['epico', n(/raise|cheer|rise|^land|power|awe/) * 1.5], ['tensione', n(/angry|fear|stern|shock|scared|crack/) * 1.1], ['oscuro', n(/cold|dark|whisper|vanish/) * 1.25], ['triste', n(/sad|cry|^fall|kneel|strain/) * 1.2], ['tenero', n(/tender|hug|caress|smile|whisper/) * 1.4], ['meraviglia', n(/awe|magic|light|appear|fly|sing/) * 1.4], ['allegro', n(/joy|irony|laugh|cheer/) * 1.3], ['mistero', n(/doubt|ask|silence|vanish|think/) * 0.8]]; const b = S.sort((x, y) => y[1] - x[1])[0]; return b[1] > 0.16 ? b[0] : 'calmo';
}
/** voices that are not ready yet are replaced by their estimated length, so that a script can be watched at once */
export function stage(script: Script, places: Place[], voices: Timing = {}): Staged { const T: Timing = {}; for (const l of linesOf(script)) T[l.id!] = voices[l.id!] ?? estimate(l.text, l.mood); return new Stage(script, places, T).build(); }
/** what the sound desk needs to know of a staged script */
export const soundOf = (s: Staged): SoundPlan => ({ duration: s.d.duration, lines: s.d.lines.map(l => ({ id: l.id, t: l.t0, dur: l.dur, fx: l.fx, pan: l.pan, mood: l.mood })), sfx: s.d.sfxs, scenes: s.scenes.map(x => ({ t0: x.t0, t1: x.t1, air: x.air, music: x.mood, room: x.room, memory: x.memory })) });
export type { Kind };
