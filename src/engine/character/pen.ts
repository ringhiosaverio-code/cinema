import { mix, noise, shade } from '../core/math';
import { f, Pt, smoothPath } from './svg';

export const INK = '#17101c';
export const lp = (a: number, b: number, k: number) => a + (b - a) * k;
export const lpt = (a: Pt, b: Pt, k: number): Pt => [lp(a[0], b[0], k), lp(a[1], b[1], k)];
const ch = (h: string) => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];
/** multiply blend of two #rrggbb colours */
export const mul = (a: string, b: string) => { const x = ch(a), y = ch(b); return '#' + x.map((v, i) => Math.round(v * y[i] / 255).toString(16).padStart(2, '0')).join(''); };

/** light of the scene as the figures see it. side: -1 from the left, +1 from the right */
export interface Light { key: string; amb: string; side: number; rim: string; rimK: number; soft: number }
export const DAYLIGHT: Light = { key: '#ffffff', amb: '#9a90c4', side: -1, rim: '#fff4dc', rimK: 0.5, soft: 0.2 };

export interface CelOpts { sh?: string; off?: Pt; w?: number; ink?: string; inner?: string; op?: number; flat?: boolean }
let UID = 0;

/** PEN – ink and paint. Every drawn thing (figures, props, creatures) is made with these strokes, so all share one hand. */
export class Pen {
  readonly p = `t${++UID}-`; n = 0;
  /** line weight multiplier (set by the stage from the size on screen) */
  lw = 1; light: Light = DAYLIGHT;

  defs(accent: string) {
    const L = this.light, g = (id: string, x1: number, x2: number, y2: number, stops: string) => `<linearGradient id="${this.p}${id}" x1="${x1}" x2="${x2}" y1="0" y2="${y2}">${stops}</linearGradient>`;
    const rim = `<stop offset="0" stop-color="${L.rim}" stop-opacity="${f(L.rimK)}"/><stop offset=".34" stop-color="${L.rim}" stop-opacity="${f(L.rimK * 0.4)}"/><stop offset=".6" stop-color="${L.rim}" stop-opacity="0"/>`;
    return `<radialGradient id="${this.p}glow"><stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset=".3" stop-color="${accent}" stop-opacity=".6"/><stop offset="1" stop-color="${accent}" stop-opacity="0"/></radialGradient>`
      + g('rim', L.side < 0 ? 0 : 1, L.side < 0 ? 1 : 0, 0.35, rim) + g('soft', 0, 0, 1, `<stop offset=".25" stop-color="${L.amb}" stop-opacity="0"/><stop offset="1" stop-color="${mul(L.amb, '#7a6aa8')}" stop-opacity="${f(L.soft)}"/>`);
  }
  lit(c: string) { return mul(c, this.light.key); }
  sh(c: string) { return mul(shade(c, -0.12), this.light.amb); }
  /** line colour held by the colour it encloses */
  held(c: string) { return mix(mul(c, '#4a3350'), INK, 0.5); }

  /** colour-held line (heavier on the shadow side) + flat colour + hard-edged shadow + soft falloff + lit edge */
  cel(d: string, base: string, o: CelOpts = {}) {
    const id = `${this.p}c${this.n++}`, w = (o.w ?? 3) * this.lw, big = (o.w ?? 3) >= 2.6 && !o.flat, ink = o.ink ?? this.held(base), [x, y] = o.off ?? [-9, -7], sd = this.light.side, ox = x * -sd, sh = o.sh ? this.lit(o.sh) : this.sh(base);
    return `<clipPath id="${id}"><path d="${d}"/></clipPath><path d="${d}" fill="${ink}" stroke="${ink}" stroke-width="${f(w * 1.6)}" stroke-linejoin="round" transform="translate(${f(w * 0.35 * -sd)} ${f(w * 0.36)})"/>`
      + `<path d="${d}" fill="${sh}"/><g clip-path="url(#${id})"><path d="${d}" fill="${this.lit(base)}" transform="translate(${ox} ${y})"/>${o.inner ?? ''}`
      + (big ? `<path d="${d}" fill="url(#${this.p}soft)"/>` + (this.light.rimK > 0 ? `<path d="${d}" fill="none" stroke="url(#${this.p}rim)" stroke-width="${f(6.4 * Math.max(0.6, this.lw))}"/>` : '') : '') + '</g>'
      + `<path d="${d}" fill="none" stroke="${ink}" stroke-width="${f(w)}" stroke-linejoin="round"/>`;
  }
  ln(d: string, w = 2, c = INK, op = 1) { return `<path d="${d}" fill="none" stroke="${c}" stroke-width="${f(c === INK || w < 3 ? w * this.lw : w)}" stroke-linecap="round" stroke-linejoin="round"${op < 1 ? ` opacity="${f(op)}"` : ''}/>`; }
  fl(d: string, c: string, op = 1) { return `<path d="${d}" fill="${c}"${op < 1 ? ` opacity="${f(op)}"` : ''}/>`; }
  poly(p: Pt[], close = true) { return 'M' + p.map(q => `${f(q[0])} ${f(q[1])}`).join('L') + (close ? 'Z' : ''); }

  /** one continuous tapered limb through three joints; w = half-widths at start, upper bulge, middle, lower bulge, end */
  limb(a: Pt, b: Pt, c: Pt, w: [number, number, number, number, number], from = 0, to = 1) {
    const N = 14, P: Pt[] = [], W: number[] = [];
    for (let i = 0; i <= N; i++) {
      const s = lp(from, to, i / N), r = 0.13; let q: Pt;     // rounded joint: blend the two bones around the middle
      if (s < 0.5 - r) q = lpt(a, b, s * 2); else if (s > 0.5 + r) q = lpt(b, c, s * 2 - 1);
      else { const k = (s - 0.5 + r) / (2 * r), A = lpt(a, b, 1 - 2 * r), C = lpt(b, c, 2 * r); q = lpt(lpt(A, b, k), lpt(b, C, k), k); }
      P.push(q); const x = s * 4, j = Math.min(3, Math.floor(x)), k = x - j, e = k * k * (3 - 2 * k); W.push(lp(w[j], w[j + 1], e));
    }
    const L: Pt[] = [], R: Pt[] = [];
    P.forEach((q, i) => { const u = P[Math.max(0, i - 1)], v = P[Math.min(N, i + 1)], dx = v[0] - u[0], dy = v[1] - u[1], l = Math.hypot(dx, dy) || 1; L.push([q[0] - dy / l * W[i], q[1] + dx / l * W[i]]); R.push([q[0] + dy / l * W[i], q[1] - dx / l * W[i]]); });
    return smoothPath([...L, ...R.reverse()], true, 0.5);
  }
  /** point at fraction k of a segment, offset sideways */
  off(a: Pt, b: Pt, k: number, o: number): Pt { const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1; return [lp(a[0], b[0], k) - dy / l * o, lp(a[1], b[1], k) + dx / l * o]; }
  /** glow disc in the accent colour */
  glow(x: number, y: number, r: number, op: number) { return op > 0.01 ? `<circle cx="${f(x)}" cy="${f(y)}" r="${f(r)}" fill="url(#${this.p}glow)" opacity="${f(op)}"/>` : ''; }
  flick(t: number, s = 0) { return 0.85 + 0.15 * noise(t * 8 + s, s); }
}
