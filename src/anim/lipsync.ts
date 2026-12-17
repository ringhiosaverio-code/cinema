import { smooth } from '../core/math';

interface Key { t: number; open: number; round: number }
const VOW: Record<string, [number, number]> = {
  a: [0.95, 0], à: [0.95, 0], e: [0.68, 0.05], è: [0.7, 0.05], é: [0.65, 0.05], i: [0.34, 0], ì: [0.34, 0], o: [0.78, 0.75], ò: [0.8, 0.75], u: [0.46, 0.9], ù: [0.46, 0.9],
};
const CLOSED = new Set('bmp');
const LABIO = new Set('fv');

/** Text → mouth keyframes. Fully deterministic, so the same text always animates identically. */
export class LipSync {
  keys: Key[] = [];
  /** time (seconds from start) at which each source character is spoken */
  charTime: number[] = [];
  duration: number;
  offset = 0;
  constructor(public text: string, duration: number) {
    this.duration = duration;
    const w: number[] = [];
    const lower = text.toLowerCase();
    for (const ch of lower) {
      if (VOW[ch]) w.push(1.0);
      else if (ch === ',' || ch === ';' || ch === ':') w.push(3.2);
      else if (ch === '.' || ch === '!' || ch === '?') w.push(6);
      else if (ch === ' ') w.push(0.55);
      else w.push(0.5);
    }
    const total = w.reduce((a, b) => a + b, 0);
    let acc = 0;
    let i = 0;
    for (const ch of lower) {
      const tc = (acc + w[i] / 2) / total * duration;
      this.charTime.push(acc / total * duration);
      let open = 0.2, round = 0;
      if (VOW[ch]) [open, round] = VOW[ch];
      else if (CLOSED.has(ch)) open = 0;
      else if (LABIO.has(ch)) open = 0.12;
      else if (ch === ' ' || ',.;:!?'.includes(ch)) open = 0;
      // slight natural variation so syllables do not look mechanically identical
      const v = 0.86 + 0.14 * Math.sin(i * 12.9898);
      this.keys.push({ t: tc, open: open * v, round });
      acc += w[i]; i++;
    }
  }
  /** Mouth state at time `t` seconds after speech start. */
  at(t: number): { open: number; round: number; active: boolean } {
    t -= this.offset;
    const k = this.keys;
    if (t < 0 || t > this.duration + 0.1) return { open: 0, round: 0, active: false };
    let lo = 0, hi = k.length - 1;
    while (lo < hi - 1) { const m = (lo + hi) >> 1; if (k[m].t <= t) lo = m; else hi = m; }
    const a = k[lo], b = k[Math.min(lo + 1, k.length - 1)];
    const u = b.t === a.t ? 1 : smooth(0, 1, (t - a.t) / (b.t - a.t));
    return { open: a.open + (b.open - a.open) * u, round: a.round + (b.round - a.round) * u, active: true };
  }
  /** Resynchronise using a real speech-synthesis word-boundary event. */
  syncBoundary(charIndex: number, elapsed: number) {
    const ct = this.charTime[Math.min(charIndex, this.charTime.length - 1)];
    const target = elapsed - ct;
    this.offset += (target - this.offset) * 0.6;
  }
}
/** Rough speaking duration for text at a given rate (Italian ≈ 13 chars/s at rate 1). */
export function estimateSpeech(text: string, rate: number): number {
  const pauses = (text.match(/[.!?]/g)?.length ?? 0) * 0.55 + (text.match(/[,;:]/g)?.length ?? 0) * 0.25;
  return text.length / (14 * rate) + pauses;
}
