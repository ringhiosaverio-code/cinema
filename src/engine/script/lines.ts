import { clamp } from '../core/math';
import type { Mood, Say, Script } from './parse';

/** short stable name of a line: the same words said by the same person keep their voice even if the script moves around them */
export const lineId = (who: string, text: string) => { let h = 0x811c9dc5; for (const c of `${who}|${text}`) { h ^= c.charCodeAt(0); h = Math.imul(h, 0x01000193) >>> 0; } return 'l' + h.toString(36); };
export const linesOf = (s: Script): Say[] => s.scenes.flatMap(c => c.beats.filter((b): b is Say => b.k === 'say'));

/** some moods hurry, some take their time */
export const TEMPO: Partial<Record<Mood, number>> = { shout: 0.95, fear: 0.93, joy: 0.96, shock: 0.95, whisper: 1.08, sad: 1.12, cry: 1.14, cold: 1.06, tender: 1.06, awe: 1.08, strain: 1.1, plead: 1.03 };
/** how long a line will last and how the mouth will move, before there is a voice (measured on 108 recorded lines) */
export function estimate(text: string, mood: Mood = 'neutral'): { dur: number; env: string } {
  const n = text.replace(/[^\p{L}\p{N}]/gu, '').length, p = (text.match(/[,;:–—]/g) ?? []).length, q = (text.trim().replace(/[.!?…]+$/, '').match(/[.!?…]+/g) ?? []).length, dur = Math.max(0.55, (0.02 + 0.077 * n + 0.2 * p + 0.38 * q) * (TEMPO[mood] ?? 1));
  // one opening for every vowel, lips closed on the pauses
  const w: [number, number][] = [...text].map(c => /[aeiouàèéìòóù]/i.test(c) ? [0.1, /[aàeèé]/i.test(c) ? 1 : 0.72] : /[,;:–—]/.test(c) ? [0.2, 0] : /[.!?…]/.test(c) ? [0.32, 0] : /\p{L}|\p{N}/u.test(c) ? [0.055, /[mbpfv]/i.test(c) ? 0.05 : 0.34] : [0.02, 0.2]); while (w.length && !w[w.length - 1][1]) w.pop();
  const tot = w.reduce((a, x) => a + x[0], 0) || 1; let i = 0, at = w[0]?.[0] ?? 0, env = '';
  for (let f = 0; f < Math.ceil(dur * 24); f++) { const t = (f + 0.5) / 24 / dur * tot; while (i < w.length - 1 && t > at) at += w[++i][0]; env += Math.round(clamp(w[i]?.[1] ?? 0) * 15).toString(16); }
  return { dur, env };
}
