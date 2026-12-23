import { clamp } from '../core/math';
import { NO_MUSIC } from '../script/music';
import { db } from './loud';
import type { Clip, Piece, Sounds } from './library';

/** how a place answers: seconds of reverberation, level (dB), distance of the walls (s), brightness (Hz) */
export const ROOMS = { open: [0.5, -19, 0.03, 5000], tower: [1.1, -16, 0.012, 6500], void: [2.6, -14, 0.02, 7000], square: [1.5, -16, 0.035, 5500], arena: [1.4, -17, 0.04, 5000], house: [0.42, -18, 0.006, 4500], hall: [3, -13.5, 0.025, 6000], room: [0.4, -19, 0.005, 4200], canyon: [1.2, -18, 0.03, 6000], cave: [1.6, -13.5, 0.01, 4500], dream: [2.2, -12, 0.03, 5200], none: [0.3, -40, 0.005, 4000] } as const;
export type RoomName = keyof typeof ROOMS;
export interface SpokenLine { id: string; t: number; dur: number; fx: string; pan: number; mood: string }
export interface Noise { t: number; id: string; gain: number; pan: number; rate: number; dur?: number }
export interface Stretch { t0: number; t1: number; air: string; music: string; room: RoomName; memory?: boolean }
/** everything that is heard in a film, and when */
export interface SoundPlan { duration: number; lines: SpokenLine[]; sfx: Noise[]; scenes: Stretch[] }
/** a recorded line; gain brings it to the common loudness */
export interface VoiceClip { buffer: AudioBuffer; gain: number }
/** the three faders of the person at the desk, 1 = as it comes */
export interface Levels { voice: number; music: number; noise: number; /** without the last compressor and limiter, to measure one part at a time */ raw?: boolean }
export const VOICE_LUFS = -16;
/** noises that grow: when they must be short it is the beginning that goes */
const RISES = new Set(['gather']);
interface Cue { t0: number; t1: number; id: string; end: boolean }
const BY_MOOD: Record<string, number> = { shout: 1.2, angry: 0.5, cold: -1, whisper: -3, sad: -0.5 }, SOFT = 0.45, LEAD = 0.14, /** how much music, noises and air give way to the words (dB) */ DUCK = { music: 11, noise: 5, air: 5 };

/** scenes that share the same music are played through without starting again */
export function cuesOf(scenes: Stretch[]): Cue[] { const out: Cue[] = []; for (const s of scenes) { const p = out[out.length - 1]; if (!s.music || s.music === NO_MUSIC) continue; if (p && p.id === s.music && Math.abs(p.t1 - s.t0) < 0.05) p.t1 = s.t1; else out.push({ t0: s.t0, t1: s.t1, id: s.music, end: true }); } return out; }
/** where to enter a piece so that a bar line falls exactly on the ending: as near as possible to the beginning of a section, a different one each time */
export function entry(p: Piece, dur: number, turn: number): number {
  const L = p.len, S = p.sections.map(b => b * p.bar), want = S[turn % S.length]; let best = 0, cost = 1e9; for (let e = 0; e < p.bars; e++) { const at = ((e * p.bar - dur) % L + L) % L; for (const s of S) { const early = ((s - at) % L + L) % L, late = ((at - s) % L + L) % L, c = Math.min(early * 1.0, late * 1.6) + (s === want ? 0 : 1.2) + (e % 4 ? e % 2 ? 1.6 : 0.8 : 0); if (c < cost) { cost = c; best = at; } } } return best;
}

const impulses = new WeakMap<BaseAudioContext, Map<string, AudioBuffer>>();
function impulse(c: BaseAudioContext, name: RoomName) {
  let m = impulses.get(c); if (!m) impulses.set(c, m = new Map()); let b = m.get(name); if (b) return b; const [rt, , pre, bright] = ROOMS[name], sr = c.sampleRate, n = Math.round(rt * 1.15 * sr), p = Math.round(pre * sr); b = c.createBuffer(2, n + p, sr); let seed = 0x9e3779b9; const rnd = () => { seed ^= seed << 13; seed ^= seed >>> 17; seed ^= seed << 5; return (seed >>> 0) / 4294967296; }, k = (f: number) => 1 - Math.exp(-2 * Math.PI * f / sr), kl = k(500), km = k(2500), kb = k(bright), kh = k(90);
  for (let ch = 0; ch < 2; ch++) { const y = b.getChannelData(ch); let lo = 0, mi = 0, br = 0, hp = 0, e = 0; for (let i = 0; i < n; i++) { const t = i / sr, w = Math.sqrt(-2 * Math.log(rnd() + 1e-12)) * Math.cos(2 * Math.PI * rnd()); br += (w - br) * kb; mi += (br - mi) * km; lo += (mi - lo) * kl; hp += (lo - hp) * kh; y[p + i] = ((lo - hp) * 2.2 * Math.exp(-6.9 * t / (rt * 1.1)) + (mi - lo) * Math.exp(-6.9 * t / rt) + (br - mi) * Math.exp(-6.9 * t / (rt * 0.55))) * Math.min(1, t / 0.006 + 0.1); }
    for (let q = 0; q < 7; q++) { const i = p + Math.round((0.004 + rnd() * Math.min(0.07, rt * 0.08)) * sr); if (i < y.length) y[i] += (1 - q / 9) * (rnd() < 0.5 ? -1 : 1) * 1.6; } for (let i = 0; i < y.length; i++) e += y[i] * y[i]; const g = 1 / Math.sqrt(e || 1); for (let i = 0; i < y.length; i++) y[i] *= g; } m.set(name, b); return b;
}
let curve: Float32Array<ArrayBuffer> | undefined;
/** straight up to -3 dB, then it bends: nothing ever goes over -0.8 */
const ceiling = () => { if (curve) return curve; const n = 4097, c = new Float32Array(n), a = 0.7, top = 0.91; for (let i = 0; i < n; i++) { const x = i / (n - 1) * 2 - 1, v = Math.abs(x); c[i] = Math.sign(x) * (v < a ? v : a + (top - a) * Math.tanh((v - a) / (top - a))); } return curve = c; };

/**
 * MIX – the sound desk. Builds the same graph on a live context (watching) and on an offline one (exporting): voices with
 * their microphone and the room they stand in, noises, air, music that makes way for the words a little before they start.
 */
export class Mix {
  readonly out: GainNode; private src: AudioScheduledSourceNode[] = []; private rooms = new Map<RoomName, GainNode>(); private dry: Record<'voice' | 'noise' | 'music' | 'air', GainNode>; private chains = new Map<string, AudioNode>(); private duckM: GainNode; private duckN: GainNode; private duckA: GainNode;
  constructor(private c: BaseAudioContext, private s: Sounds, private plan: SoundPlan, private voices: Map<string, VoiceClip>, lv: Levels = { voice: 1, music: 1, noise: 1 }, private own: Map<string, VoiceClip> = new Map()) {
    const G = (v = 1) => { const g = c.createGain(); g.gain.value = v; return g; }, D = (thr: number, ratio: number, a: number, r: number, knee: number) => { const q = c.createDynamicsCompressor(); q.threshold.value = thr; q.ratio.value = ratio; q.attack.value = a; q.release.value = r; q.knee.value = knee; return q; };
    this.out = G(); const low = c.createBiquadFilter(); low.type = 'highpass'; low.frequency.value = 28; const glue = D(-15, 1.7, 0.02, 0.25, 6), trim = G(db(-0.4)), lim = D(-4, 20, 0.002, 0.12, 0), back = G(db(-2.2)), top = c.createWaveShaper(); top.curve = ceiling(); top.oversample = '2x'; if (lv.raw) low.connect(this.out); else low.connect(glue).connect(trim).connect(lim).connect(back).connect(top).connect(this.out);
    this.dry = { voice: G(lv.voice), noise: G(lv.noise * db(-2.5)), music: G(lv.music * db(-2)), air: G(lv.noise) }; this.duckM = G(); this.duckN = G(); this.duckA = G(); this.dry.voice.connect(low); this.dry.noise.connect(this.duckN).connect(low); this.dry.music.connect(this.duckM).connect(low); this.dry.air.connect(this.duckA).connect(low); this.low = low; this.lv = lv;
  }
  private low: AudioNode; private lv: Levels;
  private room(n: RoomName) { let g = this.rooms.get(n); if (!g) { const c = this.c, v = c.createConvolver(), w = c.createGain(), h = c.createBiquadFilter(); g = c.createGain(); h.type = 'highpass'; h.frequency.value = 170; v.normalize = false; v.buffer = impulse(c, n); w.gain.value = db(ROOMS[n][1]); g.connect(h).connect(v).connect(w).connect(this.low); this.rooms.set(n, g); } return g; }
  /** the microphone: a little less mud, a little more presence, even levels; the kind says who is speaking and from where */
  private mic(kind: string): AudioNode {
    const have = this.chains.get(kind); if (have) return have; const c = this.c, F = (t: BiquadFilterType, f: number, g = 0, q = 1) => { const b = c.createBiquadFilter(); b.type = t; b.frequency.value = f; b.gain.value = g; b.Q.value = q; return b; }, head = F('highpass', kind === 'whisper' ? 170 : kind === 'speaker' ? 330 : 75, 0, 0.7), k = c.createDynamicsCompressor(); k.threshold.value = -24; k.ratio.value = 3.2; k.attack.value = 0.005; k.release.value = 0.09; k.knee.value = 6; const post = c.createGain(); post.gain.value = db(-5.2);
    const last: AudioNode = kind === 'speaker' ? head.connect(F('lowpass', 3600, 0, 0.7)) : head.connect(F('peaking', 280, -2, 0.9)).connect(F('peaking', 3300, 2.2, 0.8)); (kind === 'whisper' ? last.connect(F('highshelf', 5200, 3)) : kind === 'voice-over' ? last.connect(F('lowshelf', 170, 1.8)) : last).connect(k).connect(post); post.connect(this.dry.voice); this.chains.set(kind, head); this.chains.set(kind + '>', post); return head;
  }
  private play1(b: AudioBuffer, when: number, at: number, len: number, to: AudioNode[], o: { gain?: number; pan?: number; rate?: number; fi?: number; fo?: number; loop?: [number, number]; skip?: number } = {}) {
    const c = this.c, n = c.createBufferSource(), g = c.createGain(), r = o.rate ?? 1, skip = o.skip ?? 0, v = o.gain ?? 1; n.buffer = b; n.playbackRate.value = r; if (o.loop) { n.loop = true; [n.loopStart, n.loopEnd] = o.loop; } const t = Math.max(when, 0), left = len - skip; if (left <= 0.002) return; const fi = o.fi ?? 0.002, fo = Math.min(o.fo ?? 0.02, len * 0.5), lvl = (q: number) => v * clamp(fi ? q / fi : 1) * clamp(fo ? (len - q) / fo : 1);
    g.gain.setValueAtTime(lvl(skip), t); if (skip < fi) g.gain.linearRampToValueAtTime(v, t + fi - skip); if (len - fo > skip) g.gain.setValueAtTime(v, t + len - fo - skip); g.gain.linearRampToValueAtTime(0, t + left); let q: AudioNode = n.connect(g); if (o.pan) { const p = c.createStereoPanner(); p.pan.value = clamp(o.pan, -1, 1); q = q.connect(p); } for (const x of to) q.connect(x); n.start(t, Math.max(0, at + skip * r)); n.stop(t + left + 0.01); this.src.push(n);
  }
  private spanAt(t: number) { const L = this.plan.scenes; let s = L[0]; for (const x of L) if (x.t0 <= t + 0.01) s = x; return s; }
  /** how much of the voice there is: 1 while somebody speaks, a little before and after too */
  private talk(from: number, to: number, hz: number) { const n = Math.max(2, Math.ceil((to - from) * hz) + 1), e = new Float32Array(n); for (const l of this.plan.lines) { const v = this.voices.get(l.id); if (!v) continue; const a = l.t - LEAD - 0.1, d = Math.max(l.dur, v.buffer.duration), b = l.t + d + SOFT; for (let i = Math.max(0, Math.floor((a - from) * hz)); i < Math.min(n, (b - from) * hz + 1); i++) { const t = from + i / hz, k = t < l.t ? clamp((t - a) / 0.14) : t < l.t + d - 0.05 ? 1 : clamp((b - t) / (SOFT + 0.05)); if (k > e[i]) e[i] = k * k * (3 - 2 * k); } } return e; }
  /** plays the film from second `from` to second `to`; `when` = instant of the context at which `from` is heard */
  play(from: number, to: number, when: number) {
    const P = this.plan, T = (t: number) => when + t - from, on = (a: number, b: number) => b > from && a < to, HZ = 50, e = this.talk(from, to, HZ), dur = (e.length - 1) / HZ; for (const [g, d] of [[this.duckM, DUCK.music], [this.duckN, DUCK.noise], [this.duckA, DUCK.air]] as const) g.gain.setValueCurveAtTime(e.map(v => db(-d * v)), when, dur);
    for (const l of P.lines) { const v = this.voices.get(l.id); if (!v || !on(l.t, l.t + v.buffer.duration)) continue; const s = this.spanAt(l.t), kind = /speaker/.test(l.fx) ? 'speaker' : /voice-over/.test(l.fx) ? 'voice-over' : /whisper/.test(l.mood) ? 'whisper' : 'voice', mood = Object.keys(BY_MOOD).find(m => l.mood.includes(m)), head = this.mic(kind), post = this.chains.get(kind + '>')!; const room = kind === 'voice-over' || s?.memory ? 'dream' : s?.room ?? 'house', send = this.sendOf(post, room, kind); void send; this.play1(v.buffer, T(l.t), 0, v.buffer.duration, [head], { gain: v.gain * db(mood ? BY_MOOD[mood] : 0), pan: l.pan, skip: Math.max(0, from - l.t), fi: 0.003, fo: 0.03 }); }
    P.sfx.forEach((x, i) => { const q = this.s.sfx(x.id, i * 7 + 3); if (!q) return; const rate = x.rate * (1 + ((i * 37) % 9 - 4) * 0.006), len = Math.min(q.len / rate, x.dur ?? 1e9); if (!on(x.t, x.t + len)) return; const s = this.spanAt(x.t); this.play1(q.buffer, T(x.t), q.at + (RISES.has(x.id) ? Math.max(0, q.len - len * rate) : 0), len, [this.dry.noise, this.wet(s?.room ?? 'house')], { gain: x.gain, pan: x.pan, rate, fo: x.dur && x.dur < q.len / rate ? Math.min(0.25, x.dur * 0.4) : 0.01, skip: Math.max(0, from - x.t) }); });
    for (const s of P.scenes) { const a = this.s.air(s.air); if (!a || !on(s.t0, s.t1 + 0.3)) continue; const t0 = s.t0 - 0.05, len = s.t1 - s.t0 + 0.35, skip = Math.max(0, from - t0); this.loop(a, T(t0), skip, len, (s.t0 * 1.7) % a.len, this.dry.air, 1, 0.3, 0.35); }
    cuesOf(P.scenes).forEach((q, i, L) => this.tune(q, i, L[i + 1], from, to, T));
  }
  private sends = new Set<string>();
  /** the voice also goes into the room it is in (one connection for each room and kind) */
  private sendOf(post: AudioNode, r: RoomName, kind: string) { const k = kind + r; if (this.sends.has(k)) return; this.sends.add(k); if (kind === 'whisper') { const g = this.c.createGain(); g.gain.value = db(-3); post.connect(g).connect(this.room(r)); } else post.connect(this.room(r)); }
  private wet(r: RoomName) { const k = 'wet:' + r; let g = this.chains.get(k) as GainNode | undefined; if (!g) { g = this.c.createGain(); g.gain.value = this.lv.noise * db(2); g.connect(this.room(r)); this.chains.set(k, g); } return g; }
  private loop(a: Clip, when: number, skip: number, len: number, phase: number, to: AudioNode, gain: number, fi: number, fo: number) { const at = a.at + (phase + skip) % a.len, L: [number, number] = [a.at, a.at + a.len]; this.play1(a.buffer, Math.max(when, when + skip), at - skip, len, [to], { gain, fi, fo, loop: L, skip }); }
  private tune(q: Cue, i: number, next: Cue | undefined, from: number, to: number, T: (t: number) => number) {
    const mine = this.own.get(q.id); if (mine) { if (q.t1 > from && q.t0 < to) this.loop({ buffer: mine.buffer, at: 0, len: mine.buffer.duration }, T(q.t0), Math.max(0, from - q.t0), q.t1 - q.t0 + 0.6, 0, this.dry.music, mine.gain, 0.05, 1.2); return; }
    const p = this.s.tune(q.id); if (!p) return; const dur = q.t1 - q.t0, ends = dur > 9, hit = q.id === 'battaglia' ? 1.07 : q.id === 'epico' ? 1.06 : 0, E = ends ? q.t1 - 0.3 - hit : q.t1 + 0.5, len = E - q.t0 + (ends ? 0.03 : 0.4), at0 = p.late + p.at; if (E > from && q.t0 < to) this.loop({ buffer: p.buffer, at: at0, len: p.len }, T(q.t0), Math.max(0, from - q.t0), len, entry(p, E - q.t0, i), this.dry.music, 1, i ? 0.5 : 0.12, ends ? 0.03 : 0.9);
    if (ends && E + p.endLen > from && E < to) { const quick = next && next.t0 - q.t1 < 0.6; this.play1(p.buffer, T(E), p.late + p.end, quick ? Math.min(p.endLen, 2.6) : p.endLen, [this.dry.music], { fi: 0, fo: quick ? 1.6 : 0.5, skip: Math.max(0, from - E) }); }
  }
  stop() { for (const s of this.src) { try { s.stop(); } catch { /* already finished */ } s.disconnect(); } this.src = []; this.out.disconnect(); }
}
/** rooms and tails that are still sounding when a stretch begins */
const BEFORE = 4;
/** the finished sound of a stretch of film, whatever its length: it is rendered a piece at a time */
export async function render(s: Sounds, plan: SoundPlan, voices: Map<string, VoiceClip>, from: number, to: number, lv?: Levels, own?: Map<string, VoiceClip>, rate = 48000): Promise<AudioBuffer> {
  const a = Math.max(0, from - BEFORE), n = Math.round((to - from) * rate), skip = Math.round((from - a) * rate), c = new OfflineAudioContext(2, skip + n, rate), m = new Mix(c, s, plan, voices, lv, own); m.out.connect(c.destination); m.play(a, to, 0); const b = await c.startRendering(); m.stop(); if (!skip) return b;
  const o = new AudioBuffer({ length: n, numberOfChannels: 2, sampleRate: rate }); for (let k = 0; k < 2; k++) o.copyToChannel(b.getChannelData(k).subarray(skip, skip + n), k); return o;
}
