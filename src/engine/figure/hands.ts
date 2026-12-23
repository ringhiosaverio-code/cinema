import { clamp } from '../core/math';
import type { Pen } from '../character/pen';
import type { Pt } from '../character/svg';
import { mp } from './head';
import { add, cross, dot, Frame, mulS, norm, sub, V3, View } from './space';

/** HANDS – drawn in the plane of the hand (thumb on +x, fingers along +y), then placed by the real direction of the wrist. */
const SHAPES: { hand: string; lines: string; thumb: string; under?: string }[] = [
  { hand: 'M-8 -9C-12 0 -13 9 -12 16C-13 23 -12 29 -9 33C-7 37 -3 36 -2 33C-1 38 3 38 4 33C6 36 9 35 9 30L11 19C12 9 10 -2 8 -9Z', lines: 'M-2 33L-3 22M4 33L3 22M-12 16Q-6 13 0 15', thumb: 'M8 0C15 4 19 11 18 20C18 25 13 25 12 21L8 14Z' },
  { hand: 'M-9 -9C-15 1 -16 15 -11 23C-6 29 6 29 11 24C16 17 15 3 9 -9Z', lines: 'M-10 12Q-1 8 12 11M-5 13L-5 25M1 12L1 27M7 11L7 25', thumb: 'M10 2C18 5 18 14 8 17C2 19 -3 17 -2 13C0 10 6 11 6 7Z' },
  { hand: 'M-8 -9C-12 0 -13 8 -14 14L-19 27C-20 32 -15 33 -13 29L-9 20L-10 37C-10 42 -4 42 -4 37L-2 21L0 40C1 45 6 44 6 39L5 21L11 36C13 40 18 38 16 33L11 16C12 6 10 -2 8 -9Z', lines: 'M-7 7Q0 11 6 7M-9 20L-8 15M-2 21L-2 16M5 21L4 16', thumb: 'M7 -1C17 3 24 8 28 15C30 19 26 22 23 19L9 14Z' },
  { under: 'M4 12L8 44C8 49 14 49 14 44L13 10Z', hand: 'M-9 -9C-15 1 -16 15 -11 23C-6 28 2 28 7 24C14 18 15 3 9 -9Z', lines: 'M-10 12Q-1 8 7 11M-5 13L-5 25M1 12L1 26', thumb: 'M10 1C18 5 17 14 8 17C2 19 -3 17 -2 13C0 10 6 11 6 7Z' },
  { hand: 'M-9 -9C-15 1 -16 15 -12 22C-6 28 7 28 12 23C16 17 15 3 9 -9Z', lines: 'M-11 14Q0 8 13 12M-5 13L-5 25M1 11L1 27M7 11L7 25', thumb: 'M9 3C19 5 20 13 11 17C4 20 -2 19 -2 15C0 11 7 12 7 8Z' },
  { hand: 'M-8 -9C-12 0 -13 9 -12 16L-11 38C-11 42 -7 43 -6 39C-5 45 -1 45 0 41C1 45 5 44 6 39C7 41 10 40 10 36L11 18C12 8 10 -2 8 -9Z', lines: 'M-6 39L-5 22M0 41L0 22M6 39L5 22', thumb: 'M8 0C14 4 17 12 17 22C17 27 12 27 12 22L8 14Z' },
  { hand: 'M-8 -9C-13 0 -13 10 -11 17C-12 24 -7 29 -2 27C2 30 8 28 10 24L14 36C16 40 20 38 19 34L13 14C12 6 10 -2 8 -9Z', lines: 'M-5 26L-5 16M1 27L1 15M10 24L8 14', thumb: 'M8 2C18 6 22 16 22 30C22 35 17 35 16 31L9 14Z' },
];
/** thumb direction for a wrist: inwards, forwards and up, perpendicular to the hand */
export function thumbDir(hd: V3, K: Frame, s: number): V3 { const T = add(add(mulS(K.x, -s * 0.62), mulS(K.z, 0.6)), mulS(K.y, 0.66)), k = dot(T, hd); let o = sub(T, mulS(hd, k)); if (Math.hypot(...o) < 0.08) o = mulS(K.x, -s); return norm(o); }

export function drawHand(pen: Pen, view: View, wr: V3, hd: V3, K: Frame, s: number, shape: number, col: string, k: number, fem: boolean): string {
  const S = SHAPES[clamp(Math.round(shape), 0, 6)], o = view.p(wr), d = view.v(hd), th = thumbDir(hd, K, s), T = view.v(th), l = Math.hypot(d.x, d.y), N = mulS(cross(hd, th), s), palm = view.v(N).d > 0;
  let ux: number, uy: number; if (l > 0.12) { ux = d.x / l; uy = d.y / l; } else { const t = Math.hypot(T.x, T.y) || 1; ux = -T.y / t; uy = T.x / t; if (uy > 0) { ux = -ux; uy = -uy; } }
  const c = T.x * -uy + T.y * ux, sg = c >= 0 ? 1 : -1, w = clamp(Math.abs(c), 0.66, 1) * k * o.s * (fem ? 0.9 : 1), h = clamp(l, 0.52, 1) * k * o.s, X: Pt = [-uy * sg * w, ux * sg * w], Y: Pt = [ux * h, uy * h];
  const m = (u: number, v: number): Pt => [o.x + X[0] * u + Y[0] * v, o.y + X[1] * u + Y[1] * v], ink = pen.held(col);
  const thumb = pen.cel(mp(m, S.thumb), col, { off: [-2, -3], w: 2.2, flat: true }), hand = (S.under ? pen.cel(mp(m, S.under), col, { off: [-3, -2], w: 2.3, flat: true }) : '') + pen.cel(mp(m, S.hand), col, { off: [-4, -4], w: 2.4, flat: true }) + pen.ln(mp(m, S.lines), 1.5, ink, 0.85);
  return palm || shape === 1 || shape === 4 ? hand + thumb : thumb + hand;
}
