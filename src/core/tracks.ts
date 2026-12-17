import { ease, EaseName, lerp } from './math';

export interface Key { t: number; v: number; e?: EaseName }

/** Keyframe track. Value between keys k0→k1 is eased with k1's ease (default inOut). */
export class Track {
  keys: Key[];
  constructor(keys: Key[]) { this.keys = [...keys].sort((a, b) => a.t - b.t); }
  at(t: number): number {
    const k = this.keys;
    if (t <= k[0].t) return k[0].v;
    if (t >= k[k.length - 1].t) return k[k.length - 1].v;
    let i = 0;
    while (i < k.length - 1 && k[i + 1].t < t) i++;
    const a = k[i], b = k[i + 1];
    const u = (t - a.t) / (b.t - a.t);
    return lerp(a.v, b.v, ease[b.e ?? 'inOut'](u));
  }
}

/** Shorthand: tr([t,v,ease?], ...) */
export function tr(...keys: [number, number, EaseName?][]): Track {
  return new Track(keys.map(([t, v, e]) => ({ t, v, e })));
}

export type TrackMap<K extends string = string> = Partial<Record<K, Track>>;
export function sample<K extends string>(m: TrackMap<K>, t: number): Partial<Record<K, number>> {
  const out: Partial<Record<K, number>> = {};
  for (const k in m) out[k] = m[k]!.at(t);
  return out;
}
