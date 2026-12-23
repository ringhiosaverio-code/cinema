import { Track } from '../core/tracks';
import { estimateSpeech } from '../anim/lipsync';
import type { DialogueLine, Mood } from './pilot';
import { voiceOf } from './voices';

/** Spoken line with a character id; the voice, rate and mouth timing come from the casting table. */
export function L(t0: number, char: string, who: string, text: string, mood: Mood = 'calm'): DialogueLine {
  const v = voiceOf(char);
  return { t0, char, who, text, rate: v.rate, pitch: v.pitch, f0: v.f0, kind: v.kind, mood };
}
export const lineEnd = (l: DialogueLine) => l.t0 + estimateSpeech(l.text, l.rate + 0.12);

// tilt > 0 raises the inner brow (sorrow), tilt < 0 lowers it (anger)
const MOOD: Record<Mood, { brow: number; tilt: number; smile: number; nod: number; sq: number }> = {
  calm: { brow: 0.05, tilt: -0.05, smile: 0.05, nod: 0, sq: 0 },
  tense: { brow: 0.35, tilt: -0.5, smile: -0.2, nod: 0.05, sq: 0.1 },
  sad: { brow: 0.1, tilt: 0.9, smile: -0.4, nod: 0.25, sq: 0 },
  warm: { brow: 0.15, tilt: 0.2, smile: 0.5, nod: 0.05, sq: 0 },
  cold: { brow: -0.1, tilt: -0.3, smile: -0.1, nod: -0.05, sq: 0.25 },
  wry: { brow: 0.45, tilt: -0.1, smile: 0.4, nod: 0, sq: 0.1 },
  angry: { brow: -0.2, tilt: -1.0, smile: -0.5, nod: 0.1, sq: 0.35 },
};
const h = (n: number) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

export interface Actor { char: string; x: number; /** yaw sign override (+1 default) */ ys?: number; /** gesture amplitude 0..1.5 */ amp?: number }
type TrackSet = Record<string, [number, number, any?][]>;

/**
 * Procedural acting: from the dialogue, every actor gets head turns toward the speaker/interlocutor,
 * rhythmic arm gestures and brow/mouth emotion while speaking, and a small reaction while listening.
 * Deterministic. Returns Track maps ready to be used as `doom.pose` / `extras[].pose`.
 */
export function act(actors: Actor[], lines: DialogueLine[], duration: number, over: Record<string, Record<string, Track>> = {}): Record<string, Record<string, Track>> {
  const out: Record<string, Record<string, Track>> = {};
  for (const a of actors) {
    const k: TrackSet = { headYaw: [[0, 0]], headNod: [[0, 0]], browTilt: [[0, 0]], brow: [[0, 0]], mouthSmile: [[0, 0]], squint: [[0, 0]], shL: [[0, 9]], shR: [[0, 9]], elL: [[0, -12]], elR: [[0, -12]], gripL: [[0, 0.3]], gripR: [[0, 0.3]], torsoTilt: [[0, 0]] };
    const amp = a.amp ?? 1, ys = a.ys ?? 1;
    const others = actors.filter(o => o !== a);
    const faceTo = (x: number) => Math.max(-0.5, Math.min(0.5, (x - a.x) * 0.1)) * ys;
    for (const [li, l] of lines.entries()) {
      const end = lineEnd(l), m = MOOD[l.mood ?? 'calm'];
      const mine = l.char === a.char;
      const t0 = l.t0, dur = Math.max(0.8, end - t0);
      if (mine) {
        const tgt = others.length ? others.reduce((p, o) => (Math.abs(o.x - a.x) < Math.abs(p.x - a.x) ? o : p)).x : a.x;
        k.headYaw.push([t0 - 0.35, faceTo(tgt) * 0.8, 'inOut'], [end, faceTo(tgt) * 0.5, 'inOut']);
        k.brow.push([t0 - 0.2, m.brow, 'inOut'], [end + 0.3, m.brow * 0.5, 'inOut']);
        k.browTilt.push([t0 - 0.2, m.tilt, 'inOut'], [end + 0.3, m.tilt * 0.6, 'inOut']);
        k.mouthSmile.push([t0 - 0.1, m.smile, 'inOut'], [end + 0.3, m.smile * 0.6, 'inOut']);
        k.squint.push([t0, m.sq, 'inOut'], [end + 0.3, 0, 'inOut']);
        // gesture beats: every ~1.4 s one arm lifts and comes back; slow and controlled for sad/calm, bigger for angry/wry
        const big = (l.mood === 'angry' ? 1.5 : l.mood === 'wry' || l.mood === 'warm' ? 1.15 : l.mood === 'sad' ? 0.4 : 0.8) * amp;
        let tt = t0 + 0.4, bi = 0;
        while (tt < end - 0.5) {
          const right = h(li * 7 + bi) > 0.45; const S = right ? 'R' : 'L', E = right ? 'R' : 'L';
          const up = (22 + h(li * 3 + bi * 5) * 34) * big, bend = -(20 + h(bi * 9 + li) * 40) * big;
          k['sh' + S].push([tt, 9, 'inOut'], [tt + 0.45, 9 + up, 'inOut'], [tt + 0.95, 9 + up * 0.5, 'inOut'], [tt + 1.3, 9, 'inOut']);
          k['el' + E].push([tt, -12, 'inOut'], [tt + 0.45, -12 + bend, 'inOut'], [tt + 0.95, -12 + bend * 0.6, 'inOut'], [tt + 1.3, -12, 'inOut']);
          k['grip' + S].push([tt, 0.3], [tt + 0.4, 0.1, 'inOut'], [tt + 1.3, 0.3, 'inOut']);
          k.headNod.push([tt + 0.3, 0.05 + m.nod, 'inOut'], [tt + 0.7, -0.04 + m.nod, 'inOut']);
          tt += 1.35 + h(bi + li * 11) * 0.5; bi++;
        }
      } else {
        // listening: look at the speaker, small reaction
        const sp = actors.find(o => o.char === l.char);
        const tx = sp ? sp.x : (a.x + 1);
        k.headYaw.push([t0 - 0.1, faceTo(tx), 'inOut'], [end + 0.2, faceTo(tx), 'inOut']);
        k.headNod.push([t0 + 0.2, m.nod * 0.5 + 0.03, 'inOut'], [end, m.nod * 0.3, 'inOut']);
        k.browTilt.push([t0 + 0.6, (m.tilt) * 0.5, 'inOut'], [end + 0.6, 0, 'inOut']);
        k.brow.push([t0 + 0.6, m.brow * 0.5, 'inOut'], [end + 0.6, 0, 'inOut']);
      }
    }
    const tracks: Record<string, Track> = {};
    for (const key in k) {
      // keep keys sorted & unique in time
      const ks = k[key].slice().sort((p, q) => p[0] - q[0]); const clean: [number, number, any?][] = [];
      for (const kk of ks) { if (clean.length && kk[0] <= clean[clean.length - 1][0]) kk[0] = clean[clean.length - 1][0] + 0.02; clean.push(kk); }
      clean.push([Math.max(duration, clean[clean.length - 1][0] + 0.1), clean[clean.length - 1][1]]);
      tracks[key] = new Track(clean.map(([t, v, e]) => ({ t, v, e })));
    }
    out[a.char] = { ...tracks, ...(over[a.char] ?? {}) };
  }
  return out;
}

/** replace the keys of one track inside the time range covered by `keys` (used to hand-author a beat inside generated acting) */
export function patch(set: Record<string, Track>, key: string, keys: [number, number, any?][]): void {
  const t0 = keys[0][0], t1 = keys[keys.length - 1][0];
  const old = set[key]?.keys ?? [];
  const before = old.filter(k => k.t < t0 - 0.001), after = old.filter(k => k.t > t1 + 0.001);
  const mid = keys.map(([t, v, e]) => ({ t, v, e }));
  // hold the generated value just before and after the authored beat so the blend is smooth
  set[key] = new Track([...before, ...mid, ...after]);
}

/** camera path: [t, x, y, z, f, 'cut'?]. A 'cut' key jumps from the previous framing in 0.04 s. */
export function camPath(keys: [number, number, number, number, number, string?][], tilt = 0, roll = 0) {
  const kx: [number, number, any?][] = [], ky: [number, number, any?][] = [], kz: [number, number, any?][] = [], kf: [number, number, any?][] = [];
  keys.forEach(([t, x, y, z, f, c], i) => {
    if (c === 'cut' && i > 0) { const p = keys[i - 1]; kx.push([t - 0.04, p[1], 'linear']); ky.push([t - 0.04, p[2], 'linear']); kz.push([t - 0.04, p[3], 'linear']); kf.push([t - 0.04, p[4], 'linear']); kx.push([t, x, 'linear']); ky.push([t, y, 'linear']); kz.push([t, z, 'linear']); kf.push([t, f, 'linear']); }
    else { kx.push([t, x, 'inOut']); ky.push([t, y, 'inOut']); kz.push([t, z, 'inOut']); kf.push([t, f, 'inOut']); }
  });
  const T = (k: [number, number, any?][]) => new Track(k.map(([t, v, e]) => ({ t, v, e })));
  const flat = (v: number) => new Track([{ t: 0, v }]);
  return { x: T(kx), y: T(ky), z: T(kz), f: T(kf), tilt: flat(tilt), roll: flat(roll) };
}
