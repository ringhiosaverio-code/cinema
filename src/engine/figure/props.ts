import { mix, shade } from '../core/math';
import type { Pen } from '../character/pen';
import { f, Pt, smoothPath } from '../character/svg';
import type { PropKind } from '../character/schema';
import { shaft } from './skeleton';
import { add, cross, dot, Frame, len, mad, mulS, norm, RAD, rotate, sub, V3, View, xy } from './space';

const LONG: Partial<Record<PropKind, 1>> = { pike: 1, staff: 1, broom: 1, rod: 1 };
/** objects held in the right hand: real 3D direction, drawn outline */
export function drawProp(pen: Pen, view: View, kind: PropKind, wr: V3, hd: V3, fd: V3, K: Frame, rp: number, hs: number, C: { trim: string; accent: string; metal: string; boot: string; outfit: string }, t: number): { s: string; tip: Pt; behind: boolean } {
  const g = mad(wr, hd, 14 * hs); let k = cross(fd, K.x); k = len(k) < 0.15 ? sub(K.y, mulS(fd, dot(K.y, fd))) : k; k = norm(k);
  const A = LONG[kind] ? rotate(K.y, K.x, (85 - rp) * RAD) : shaft(fd, K, rp), P = (l: number, side = 0): Pt => { const p = view.p(mad(g, A, l)), u = view.v(A), m = Math.hypot(u.x, u.y) || 1; return [p.x - u.y / m * side * p.s, p.y + u.x / m * side * p.s]; };
  const bar = (a: number, b: number, w0: number, w1: number, col: string, w = 2.3, o: Parameters<Pen['cel']>[2] = {}) => pen.cel(pen.poly([P(a, w0), P(b, w1), P(b, -w1), P(a, -w0)]), col, { off: [-3, -2], w, flat: true, ...o });
  const depth = view.v(A).d; let s = '', tip = P(100);
  if (kind === 'sword' || kind === 'toysword') {
    const toy = kind === 'toysword', L = toy ? 84 : 158, col = toy ? '#c79a5e' : '#dfe7f0', bl = pen.poly([P(12, toy ? 6 : 8), P(L - 22, toy ? 5.5 : 7), P(L), P(L - 22, toy ? -5.5 : -7), P(12, toy ? -6 : -8)]);
    s = bar(-20, 10, 4.4, 4.4, '#5a3a28') + pen.cel(bl, col, { off: [-6, -1], w: 2.5, flat: true, inner: pen.ln(pen.poly([P(14), P(L - 14)], false), 1.8, pen.held(col), 0.6) + (toy ? '' : pen.fl(pen.poly([P(16, 7), P(L - 24, 6), P(L - 24, 2), P(16, 3)]), '#fff', 0.7)) }) + pen.cel(pen.poly([P(7, 21), P(14, 21), P(14, -21), P(7, -21)]), toy ? '#8a6238' : C.trim, { off: [-3, -3], w: 2.2, flat: true }) + pen.cel(smoothPath([P(-26, 0), P(-22, 6), P(-17, 0), P(-22, -6)], true, 0.8), toy ? '#8a6238' : C.trim, { off: [-2, -2], w: 1.9, flat: true }); tip = P(L);
  } else if (kind === 'fork') {
    const glow = 0.8 + 0.2 * Math.sin(t * 13), gold = '#f2c65a'; s = bar(-4, 26, 3.4, 3.4, gold, 2) + pen.cel(pen.poly([P(22, 11), P(70, 11.5), P(72, 6), P(32, 5), P(30, 0), P(32, -5), P(72, -6), P(70, -11.5), P(22, -11)]), gold, { off: [-3, -3], w: 2.2, flat: true }) + pen.fl(pen.poly([P(30, 10), P(66, 10.4), P(66, 8), P(30, 7.6)]), '#fff', 0.75) + pen.glow(...P(56), 46, 0.45 * glow); tip = P(60);
  } else if (kind === 'greatfork') {
    const gold = '#f2c65a'; s = pen.glow(...P(250), 150, 0.5) + bar(-70, 120, 6.5, 6.5, gold, 2.4) + pen.cel(pen.poly([P(112, 14), P(134, 40), P(392, 42), P(398, 22), P(150, 20), P(142, 0), P(150, -20), P(398, -22), P(392, -42), P(134, -40), P(112, -14)]), gold, { off: [-6, -5], w: 2.8, flat: true }) + pen.fl(pen.poly([P(150, 37), P(384, 39), P(384, 32), P(150, 31)]), '#fff', 0.75); tip = P(320);
  } else if (kind === 'pike') {
    s = bar(-215, 196, 4.2, 4.2, '#4a3b52', 2.2) + bar(-28, -8, 5.6, 5.6, C.trim, 1.9) + pen.cel(pen.poly([P(188, 7), P(206, 22), P(262, 20), P(268, 12), P(218, 11), P(208, 0), P(218, -11), P(268, -12), P(262, -20), P(206, -22), P(188, -7)]), C.metal, { off: [-4, -4], w: 2.5, flat: true }) + pen.fl(pen.poly([P(222, 5), P(262, 6), P(262, -6), P(222, -5)]), mix(C.accent, '#ffffff', 0.35), 0.5 + 0.2 * Math.sin(t * 9)) + pen.glow(...P(244), 44, 0.4); tip = P(262);
  } else if (kind === 'staff' || kind === 'rod' || kind === 'broom') {
    s = bar(-215, 210, 5, 5, kind === 'rod' ? '#b87333' : '#7a5636', 2.3) + (kind === 'rod' ? pen.cel(pen.poly([P(200, 6), P(226, 26), P(272, 34), P(236, 14), P(224, 0), P(236, -14), P(272, -34), P(226, -26), P(200, -6)]), '#c98a48', { off: [-4, -4], w: 2.4, flat: true }) + pen.glow(...P(246), 50, 0.5) : ''); tip = P(250);
  } else if (kind === 'kite') {
    const c = view.p(mad(mad(g, K.y, 40), K.z, 14)), m = (x: number, y: number): Pt => [c.x + x, c.y + y]; s = pen.cel(pen.poly([m(0, -92), m(56, -14), m(0, 82), m(-56, -14)]), '#e8574a', { off: [-6, -6], w: 2.6, inner: pen.fl(pen.poly([m(0, -92), m(56, -14), m(0, -14)]), '#ffd27a') + pen.fl(pen.poly([m(-56, -14), m(0, -14), m(0, 82)]), '#ffd27a') + pen.ln(pen.poly([m(0, -92), m(0, 82)], false) + pen.poly([m(-56, -14), m(56, -14)], false), 2.2, '#7a3a28') + pen.ln(pen.poly([m(-26, 6), m(-12, 22), m(4, 14), m(20, 30)], false), 3, '#ffe9a8') }) + pen.ln(smoothPath([m(0, 82), m(16, 108), m(-10, 128), m(10, 152)], false, 0.8), 2.2, pen.held('#e8574a')); tip = m(0, 0);
  } else if (kind === 'book' || kind === 'scroll') { const c = view.p(mad(g, K.z, 10)), m = (x: number, y: number): Pt => [c.x + x, c.y + y]; s = pen.cel(pen.poly([m(-34, -10), m(0, -4), m(34, -10), m(34, 32), m(0, 38), m(-34, 32)]), '#f0e4c8', { off: [-4, -4], w: 2.4, inner: pen.ln(pen.poly([m(0, -4), m(0, 38)], false), 2, pen.held('#c8b088')) + [2, 10, 18].map(y => pen.ln(pen.poly([m(-28, y), m(-6, y + 4)], false) + pen.poly([m(6, y + 4), m(28, y)], false), 1.4, '#a08a68')).join('') }); tip = m(0, 0);
  } else if (kind === 'lantern') { const c = view.p(mad(g, [0, 1, 0], -8)), m = (x: number, y: number): Pt => [c.x + x, c.y + y]; s = pen.glow(c.x, c.y + 44, 90, 0.7) + pen.ln(pen.poly([m(-14, 24), m(0, 0), m(14, 24)], false), 3, pen.held(C.trim)) + pen.cel(pen.poly([m(-17, 24), m(17, 24), m(21, 62), m(-21, 62)]), '#ffd98a', { off: [-3, -3], w: 2.4 }) + pen.cel(pen.poly([m(-20, 18), m(20, 18), m(17, 28), m(-17, 28)]), C.trim, { w: 2.2, flat: true }); tip = m(0, 44);
  } else if (kind === 'radio') { const c = view.p(mad(g, K.z, 8)), m = (x: number, y: number): Pt => [c.x + x, c.y + y]; s = pen.ln(pen.poly([m(10, -20), m(20, -62)], false), 3, '#3a3a44') + pen.cel(pen.poly([m(-18, -22), m(18, -22), m(18, 26), m(-18, 26)]), '#c8542e', { off: [-5, -5], w: 2.4 }) + pen.ln(pen.poly([m(-10, -8), m(10, -8)], false) + pen.poly([m(-10, 0), m(10, 0)], false) + pen.poly([m(-10, 8), m(10, 8)], false), 2.2, pen.held('#c8542e')); tip = m(0, 0);
  } else { s = bar(-30, 60, 5, 5, shade(C.boot, 0.2)); }
  void f; void xy; return { s, tip, behind: depth < -0.35 && !LONG[kind] };
}
