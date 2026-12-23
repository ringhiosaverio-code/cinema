import { clamp, hash, mix, noise, shade, TAU } from '../core/math';
import { INK, lp, Pen } from '../character/pen';
import { f, Pt, smoothPath } from '../character/svg';
import type { ToonSpec } from '../character/schema';
import type { Pose } from './pose';
import type { Dims } from './skeleton';
import { HeadColors, HeadGeo, mp } from './head';
import { add, at, Frame, mad, mulS, norm, P2, RAD, ring, turn, V3, View, xy } from './space';

type Out = { back: string; front: string; eyes: Pt[] };
type Col = HeadColors & { accent: string };

// ------------------------------------------------------------------ heads
/** diver's helmet: three plates that slide over each other, a band of light for the eyes */
export function visorHead(pen: Pen, g: HeadGeo, S: ToonSpec, C: Col, pose: Pose, t: number): Out {
  const z = g.hk, col = C.outfit, gl = S.visor ?? C.accent, vis = Array.from({ length: 11 }, (_, i) => lp(-90, 90, i / 10) - g.yaw), back = Math.abs(g.yaw) > 100, eyes: Pt[] = [], pl = (y0: number, y1: number, r: number, dip = 0) => smoothPath([...vis.map(a => g.P(a, y0 - dip * Math.max(0, Math.cos(a * RAD)), r)), ...vis.slice().reverse().map(a => g.P(a, y1 - dip * Math.max(0, Math.cos(a * RAD)), r))], true, 0.5);
  const dome = 'M' + vis.map(a => g.P(a, 16, 1.2)).map(p => `${f(p[0])} ${f(p[1])}`).join('L') + 'L' + smoothPath([...Array.from({ length: 6 }, (_, i) => g.edge(lp(16, 57, i / 5), 1, 1.2, false)), xy(g.p(0, 76, -4)), ...Array.from({ length: 6 }, (_, i) => g.edge(lp(16, 57, i / 5), -1, 1.2, false)).reverse()], false, 0.6).slice(1) + 'Z';
  const fin = [-40, -16, 10, 34].map((q, i) => { const a = g.p(0, 66 + 9 * Math.cos(q / 34), -q), b = g.p(0, 84 + 13 * Math.cos(q / 34), -q - 6); return [a, b, i] as const; }), crest = pen.cel(smoothPath([...fin.map(x => xy(x[0])), ...fin.slice().reverse().map(x => xy(x[1]))], true, 0.6), C.trim, { off: [-3, -3], w: 2.2, flat: true });
  let s = pen.cel(pl(-22, -66, 1.16, 5), col, { off: [-9, -6], w: 2.7, inner: back ? '' : pen.ln(pen.poly([g.P(0, -34, 1.16), g.P(0, -66, 1.16)], false), 1.8, pen.held(col)) + [-34, -20, 20, 34].map(a => g.vis(a) > 0.15 ? pen.ln(pen.poly([g.P(a, -42, 1.16), g.P(a, -52, 1.16)], false), 3, pen.held(col), 0.8) : '').join('') }) + pen.cel(dome, col, { off: [-9, -7], w: 2.7, inner: pen.ln(smoothPath(vis.map(a => g.P(a, 25, 1.2)), false, 0.6), 2, pen.held(col), 0.7) });
  if (!back) { const pul = 0.86 + 0.14 * Math.sin(t * 3); s += pen.cel(pl(20, -26, 1.2, 3), C.boot, { off: [-6, -5], w: 2.6 }) + pen.fl(pl(12, -18, 1.21, 3), gl, 0.96) + pen.fl(pl(12, 2, 1.215, 3), '#ffffff', 0.4 * pul) + [-24, 24].map(a => g.vis(a) > 0 ? pen.ln(pen.poly([g.P(a, 14, 1.22), g.P(a * 1.06, -20, 1.22)], false), 3, pen.held(C.boot)) : '').join(''); const o = g.P(0, -3, 1.2); if (g.vis(0) > 0.05) s += pen.glow(o[0], o[1], 62 * z, 0.4 * pul + pose.power * 0.3); for (const k of [-1, 1]) if (g.vis(k * 25) > 0.1) { const m = g.plane(k * 25, -3), e = clamp(pose.eyeOpen, 0.08, 1.2) * 5; const q = m(0, 0); eyes.push(q); s += pen.fl(mp(m, `M-8 0Q0 ${f(e)} 8 0Q0 ${f(-e)} -8 0Z`), '#fffaf0', 0.95); } }
  else s += pen.cel(pl(20, -26, 1.2), C.boot, { off: [-6, -5], w: 2.6 });
  return { back: '', front: s + crest, eyes };
}

/** singers out of time: no face, only one, two or three strings that sound when they speak */
export function singerHead(pen: Pen, g: HeadGeo, S: ToonSpec, C: Col, pose: Pose, t: number): Out {
  const n = S.strings ?? 1, z = g.hk, c = g.p(0, 0, 0), kx = lp(0.62, 1, Math.abs(Math.cos(g.yaw * RAD))) * z * c.s, ky = z * c.s, q = (x: number, y: number): Pt => [c.x + g.n[0] * x * kx + g.up[0] * y * ky, c.y + g.n[1] * x * kx + g.up[1] * y * ky], col = C.skin, gold = C.trim, voice = clamp(pose.mouthOpen), br = 0.8 + 0.2 * Math.sin(t * 1.7);
  const P = (l: [number, number][], k = 0.62) => smoothPath(l.map(([x, y]) => q(x, y)), true, k), rays = Array.from({ length: 13 }, (_, i) => { const a = (i / 12 - 0.5) * 230 * RAD, r0 = 88, r1 = 112 + (i % 2 ? 14 : 40) + 10 * Math.sin(t * 2 + i) + voice * 22; return pen.ln(pen.poly([q(Math.sin(a) * r0, 14 + Math.cos(a) * r0), q(Math.sin(a) * r1, 14 + Math.cos(a) * r1)], false), i % 2 ? 2.4 : 4.4, gold, 0.75 * br); }).join('');
  const shape = n === 1 ? P([[0, 128], [22, 74], [40, 26], [38, -16], [20, -50], [0, -64], [-20, -50], [-38, -16], [-40, 26], [-22, 74]])
    : n === 2 ? P([[0, -62], [30, -48], [48, -14], [54, 30], [74, 72], [66, 106], [46, 84], [32, 48], [0, 32], [-32, 48], [-46, 84], [-66, 106], [-74, 72], [-54, 30], [-48, -14], [-30, -48]])
      : P([[0, 88], [38, 76], [60, 40], [62, -4], [44, -44], [16, -62], [0, -64], [-16, -62], [-44, -44], [-62, -4], [-60, 40], [-38, 76]], 0.7);
  const hole = n === 1 ? P([[0, 78], [12, 40], [17, 6], [12, -28], [0, -44], [-12, -28], [-17, 6], [-12, 40]]) : n === 2 ? P([[0, 18], [26, 20], [30, -8], [16, -36], [0, -44], [-16, -36], [-30, -8], [-26, 20]]) : P([[0, 62], [26, 54], [42, 28], [42, -6], [28, -34], [0, -46], [-28, -34], [-42, -6], [-42, 28], [-26, 54]], 0.7);
  let s = pen.cel(shape, col, { off: [-12, -8], w: 2.6 }) + pen.fl(hole, C.dark) + pen.ln(hole, 4, pen.lit(gold));
  const xs = n === 1 ? [0] : n === 2 ? [-10, 10] : [-20, 0, 20], y1 = n === 1 ? 76 : n === 2 ? 20 : 58, y0 = -42; if (Math.abs(g.yaw) < 100) for (const x of xs) { const N = 12, a = 1.2 + voice * 7, l: Pt[] = []; for (let i = 0; i <= N; i++) { const k = i / N; l.push(q(x + Math.sin(k * Math.PI) * Math.sin(t * 38 + x) * a * Math.sin(k * Math.PI * (1 + Math.abs(x) % 3)), lp(y1, y0, k))); } s += pen.ln(smoothPath(l, false, 0.6), 8, C.accent, 0.45) + pen.ln(smoothPath(l, false, 0.6), 3, '#ffffff') + [l[0], l[N]].map(p => `<circle cx="${f(p[0])}" cy="${f(p[1])}" r="${f(4 * z)}" fill="${pen.lit(gold)}" stroke="${INK}" stroke-width="1.4"/>`).join(''); }
  const e = q(0, 6); return { back: pen.glow(e[0], e[1], 150 * z, 0.5 * br) + rays, front: s + pen.glow(e[0], e[1], 54 * z, 0.35 + 0.5 * voice), eyes: [e] };
}

// ------------------------------------------------------------------ around the head
/** great golden ring, broken in two places, hanging behind the head */
export function brokenRing(pen: Pen, g: HeadGeo, col: string, t: number): string {
  const A = (a: number, r: number, dx = 0, dy = 0): Pt => { const s = Math.sin(a * RAD), c = Math.cos(a * RAD); return xy(g.p(s * r + dx, 14 + c * r + dy, -46)); }, arc = (a0: number, a1: number, r: number, dx = 0, dy = 0) => Array.from({ length: 16 }, (_, i) => A(lp(a0, a1, i / 15), r, dx, dy)), fl = Math.sin(t * 1.4) * 3, sl = t * 5;
  const seg = (a0: number, a1: number, dx = 0, dy = 0) => { const o = arc(a0, a1, 108, dx, dy), i = arc(a0 + 2, a1 - 2, 90, dx, dy).reverse(), d = 'M' + [...o, ...i].map(p => `${f(p[0])} ${f(p[1])}`).join('L') + 'Z'; return pen.cel(d, col, { off: [-4, -4], w: 2.4, flat: true, inner: pen.ln('M' + arc(a0 + 3, a1 - 3, 103, dx, dy).map(p => `${f(p[0])} ${f(p[1])}`).join('L'), 2.4, '#ffffff', 0.7) }); };
  let s = seg(-128, 46) + seg(66, 104, 14 + fl, 8 + fl * 0.6) + seg(118, 214, 4, -6 - fl * 0.5); for (let i = 0; i < 5; i++) { const a = 50 + i * 4 + Math.sin(sl * 0.1 + i) * 5, p = A(a, 100 + i * 7, 6 + i * 5, i * 3 + fl); s += pen.cel(pen.poly([[p[0], p[1] - 6], [p[0] + 4, p[1]], [p[0], p[1] + 6], [p[0] - 4, p[1]]]), col, { off: [-1, -1], w: 1.5, flat: true }); }
  const c = A(0, 0); return pen.glow(c[0], c[1], 168 * g.hk, 0.5) + s;
}
/** hair of a comet: a tail of light that streams away from the head */
export function cometTail(pen: Pen, g: HeadGeo, hair: string, accent: string, pose: Pose, t: number): { back: string; front: string } {
  const L: { d: number; s: string }[] = [], N = 8, W = pose.wind; for (let i = 0; i < 11; i++) {
    const k = i / 10, a = lp(-74, 74, k), r = a * RAD, len0 = 190 + 90 * hash(i * 3.1) + 40 * W, up = lp(0.1, 0.62, hash(i * 7.7)), P: P2[] = []; for (let j = 0; j <= N; j++) { const s = j / N, wv = Math.sin(t * 2.3 - s * 4.2 + i * 1.3) * 20 * s * (0.7 + W); P.push(g.p(Math.sin(r) * 34 - s * len0 * (0.62 + 0.3 * k) + wv * 0.4, 34 + Math.cos(r) * 16 + s * len0 * (0.16 + up * 0.62) - s * s * len0 * 0.5 + wv, -26 - s * len0 * 0.42)); }
    const w = (13 + 5 * hash(i * 1.9)) * g.hk, l: Pt[] = [], rr: Pt[] = []; P.forEach((q, j) => { const u = P[Math.max(0, j - 1)], v = P[Math.min(N, j + 1)], dx = v.x - u.x, dy = v.y - u.y, m = Math.hypot(dx, dy) || 1, h = w * q.s * Math.pow(1 - j / N, 0.6) * (0.55 + 0.45 * Math.min(1, j / 2)) + 0.6; l.push([q.x - dy / m * h, q.y + dx / m * h]); rr.push([q.x + dy / m * h, q.y - dx / m * h]); });
    const d = smoothPath([...l, ...rr.reverse()], true, 0.6), c = i % 3 === 0 ? mix(hair, '#ffffff', 0.55) : i % 3 === 1 ? hair : mix(hair, accent, 0.6); L.push({ d: P[3].d, s: pen.cel(d, c, { off: [-4, -4], w: 2, flat: true, inner: pen.ln(smoothPath(P.slice(1, -1).map(xy), false, 0.6), 1.6, '#ffffff', 0.7) }) });
    if (i % 2) { const q = P[N - 1]; L.push({ d: P[3].d + 1, s: star(pen, [q.x + 10 * Math.sin(t + i), q.y - 8], 6 + 3 * Math.sin(t * 3 + i), '#ffffff') }); } }
  L.sort((x, y) => x.d - y.d); const s = L.map(x => x.s).join(''); return Math.abs(g.yaw) > 96 ? { back: '', front: s } : { back: s, front: '' };
}
export const star = (pen: Pen, p: Pt, r: number, c: string, op = 1) => pen.fl(pen.poly([[p[0], p[1] - r], [p[0] + r * 0.24, p[1] - r * 0.24], [p[0] + r, p[1]], [p[0] + r * 0.24, p[1] + r * 0.24], [p[0], p[1] + r], [p[0] - r * 0.24, p[1] + r * 0.24], [p[0] - r, p[1]], [p[0] - r * 0.24, p[1] - r * 0.24]]), c, op);

// ------------------------------------------------------------------ the diver of the lighthouse
/** wide bell-shaped collar: the half behind the head and the half in front of the neck */
export function bellCollar(pen: Pen, view: View, waist: V3, K: Frame, B: Dims, col: string, trim: string, ty: number): { far: string; near: string } {
  const Y = (y: number) => y - B.waistY, SY = B.shY, rim = (a: number, r: number, y: number, tilt: number): P2 => view.p(at(waist, K, Math.sin(a * RAD) * r, Y(y - Math.cos(a * RAD) * tilt), Math.cos(a * RAD) * r * 0.86 - 4)), R = B.sw * 0.99, half = (front: boolean) => { const a0 = (front ? -90 : 90) - ty, as = Array.from({ length: 13 }, (_, i) => a0 + i * 15), up = as.map(a => rim(a, R, SY + 40, 27)), low = as.map(a => rim(a, B.sw * 0.56, SY + 2, 6)), top = smoothPath(up.map(xy), false, 0.6); return { up, low, top, as }; };
  const F = half(true), Bk = half(false), body = (h: typeof F, c: string, inn = '') => pen.cel(smoothPath([...h.up.map(xy), ...h.low.slice().reverse().map(xy)], true, 0.55), c, { off: [-10, -5], w: 2.8, inner: inn });
  const bolts = F.as.filter((_, i) => i % 2 === 0).map(a => { const p = rim(a, B.sw * 0.8, SY + 20, 17); return `<circle cx="${f(p.x)}" cy="${f(p.y)}" r="4.4" fill="${pen.lit(trim)}" stroke="${INK}" stroke-width="1.5"/>`; }).join('');
  return { far: body(Bk, shade(col, -0.34)) + pen.ln(Bk.top, 10, pen.held(trim)) + pen.ln(Bk.top, 6.4, pen.lit(trim)), near: body(F, col, bolts) + pen.ln(F.top, 11, pen.held(trim)) + pen.ln(F.top, 7, pen.lit(trim)) };
}
/** little lighthouse lamp bolted to the left shoulder */
export function shoulderLamp(pen: Pen, view: View, o: V3, K: Frame, col: string, trim: string, t: number, power: number): string {
  const P = (x: number, y: number, z: number): Pt => xy(view.p(at(o, K, x, y, z))), ringP = (r: number, y: number) => Array.from({ length: 10 }, (_, i) => { const a = i / 10 * TAU; return P(Math.cos(a) * r, y, Math.sin(a) * r); }), wall = (r0: number, y0: number, r1: number, y1: number) => { const a = ringP(r0, y0), b = ringP(r1, y1), xs = (l: Pt[]) => { const s = l.slice().sort((p, q) => p[0] - q[0]); return [s[0], s[s.length - 1]]; }, [la, ra] = xs(a), [lb, rb] = xs(b); return pen.poly([la, ra, rb, lb]); };
  const c = P(0, 30, 0), pul = 0.8 + 0.2 * Math.sin(t * 2.6), beam = view.v(K.z), w = 0.35 + power * 0.65;
  return pen.cel(wall(17, 0, 14, 12), trim, { off: [-4, -3], w: 2.2, flat: true }) + (power > 0.05 ? pen.fl(pen.poly([[c[0], c[1] - 10], [c[0] + beam.x * 260 - 60, c[1] + beam.y * 260 - 60], [c[0] + beam.x * 260 + 60, c[1] + beam.y * 260 + 60], [c[0], c[1] + 10]]), col, 0.22 * w) : '') + pen.cel(wall(12.5, 12, 12.5, 44), col, { off: [-4, -4], w: 2.2, inner: pen.fl(wall(6, 12, 6, 44), '#fffbe8', 0.85) }) + pen.ln(pen.poly([P(-12, 28, 4), P(12, 28, 4)], false), 2.6, pen.held(trim)) + pen.cel(pen.poly([...[wallTop(P, 18, 44)[0], wallTop(P, 18, 44)[1]], P(0, 66, 0)]), trim, { off: [-4, -3], w: 2.2, flat: true }) + pen.glow(c[0], c[1], 58, 0.6 * pul + power * 0.4);
}
const wallTop = (P: (x: number, y: number, z: number) => Pt, r: number, y: number): [Pt, Pt] => { const l = Array.from({ length: 10 }, (_, i) => { const a = i / 10 * TAU; return P(Math.cos(a) * r, y, Math.sin(a) * r); }).sort((p, q) => p[0] - q[0]); return [l[0], l[l.length - 1]]; };
/** sails like kites, folded along the back or opened to the wind */
export function kiteSails(pen: Pen, view: View, waist: V3, K: Frame, B: Dims, col: string, trim: string, spar: string, pose: Pose, t: number): { d: number; s: string }[] {
  const o = clamp(pose.wing), fl = pose.flap * 20 + (o > 0.5 ? Math.sin(t * 4) * 3 : 0), R: { d: number; s: string }[] = [], pts = (l: V3[]) => l.map(v => xy(view.p(v)));
  for (const s of [-1, 1]) for (const i of [1, 0]) {
    const root = at(waist, K, s * 20, B.shY - B.waistY - 26 - i * 34, -B.cw * 0.74 - 8), a = lp(72 - i * 30, 34 - i * 52, o) + fl * (1 - i * 0.4) + Math.sin(t * 1.4 + i) * 2, sw = lp(4, -20, o), L = lp(196 - i * 40, 250 - i * 52, o), W = lp(30, 84 - i * 12, o), c = Math.cos(a * RAD), q = Math.sin(a * RAD), u = at([0, 0, 0], K, s * c * Math.cos(sw * RAD), q, c * Math.sin(sw * RAD) - 0.14), nA = (a - 90) * RAD, n = at([0, 0, 0], K, s * Math.cos(nA), Math.sin(nA), -0.08), P = (l: number, w: number, z = 0): V3 => add(mad(mad(root, u, l), n, w), mulS(K.z, z)), bl = 8 * o + Math.sin(t * 3 + i + s) * 3;
    const k = [P(0, 0), P(L * 0.36, -W * 0.62, bl), P(L, 0), P(L * 0.36, W, bl)], sh = pts(k), half = pts([k[0], k[1], k[2]]), mid = pts([k[1], k[3]]);
    const tail = o > 0.4 ? Array.from({ length: 6 }, (_, j) => xy(view.p(mad(P(L + j * 13, Math.sin(t * 5 - j) * 9), [0, -1, 0], j * j * 1.6)))) : [];
    R.push({ d: view.p(mad(root, u, L * 0.4)).d + i * -0.5, s: (tail.length ? pen.ln(smoothPath(tail, false, 0.6), 6, pen.held(trim)) + pen.ln(smoothPath(tail, false, 0.6), 3.4, pen.lit(trim)) : '') + pen.cel(pen.poly(sh), col, { off: [-7, -6], w: 2.6, inner: pen.fl(pen.poly(half), pen.lit(trim), 0.92) + pen.ln(pen.poly(pts([k[0], k[2]]), false), 4, pen.held(spar)) + pen.ln(pen.poly(mid, false), 3.4, pen.held(spar)) }) });
  }
  const h = view.p(at(waist, K, 0, B.shY - B.waistY - 40, -B.cw * 0.74 - 10)); R.push({ d: h.d + 4, s: pen.cel(smoothPath(ring(h.x, h.y, 30 * h.s, 38 * h.s, 10), true, 0.7), spar, { off: [-6, -6], w: 2.5, inner: pen.ln(`M${f(h.x - 26)} ${f(h.y)}L${f(h.x + 26)} ${f(h.y)}`, 4, pen.lit(trim)) }) }); return R.sort((a, b) => a.d - b.d);
}

// ------------------------------------------------------------------ cloth, moss, patterns
/** thick fleece around the neck */
export function fleece(pen: Pen, view: View, waist: V3, K: Frame, B: Dims, col: string, ty: number): string {
  const P: Pt[] = [], Q: Pt[] = []; for (let i = 0; i <= 16; i++) { const a = -90 - ty + i * 11.25, b = i % 2 ? 1.16 : 1, u = at(waist, K, Math.sin(a * RAD) * B.sw * 0.72 * b, B.shY - B.waistY + 21 - Math.cos(a * RAD) * 5 + (i % 2) * 6, Math.cos(a * RAD) * B.cw * 0.6 * b - 4), l = at(waist, K, Math.sin(a * RAD) * B.sw * 0.98 * b, B.shY - B.waistY - 14 - Math.max(0, Math.cos(a * RAD)) * 26 - (i % 2) * 8, Math.cos(a * RAD) * B.cw * 0.84 * b - 2); P.push(xy(view.p(u))); Q.push(xy(view.p(l))); }
  const curl = Array.from({ length: 9 }, (_, i) => { const k = (i + 0.6) / 9.4 * 16, j = Math.min(15, Math.floor(k)), a = P[j], b = Q[j], m: Pt = [lp(a[0], b[0], i % 2 ? 0.62 : 0.36), lp(a[1], b[1], i % 2 ? 0.62 : 0.36)]; return `M${f(m[0] - 7)} ${f(m[1])}q3 -8 9 -3q3 6 -4 7`; }).join('');
  return pen.cel(smoothPath([...P, ...Q.reverse()], true, 0.9), col, { off: [-8, -7], w: 2.7, inner: pen.ln(curl, 1.7, pen.held(col), 0.6) });
}
/** cushions of moss with small flowers, growing where the shoulder is */
export function moss(pen: Pen, c: P2, r: number, col: string, flower: string, seed: number): string {
  const N = 13, P: Pt[] = Array.from({ length: N }, (_, i) => { const a = i / N * TAU, k = r * (i % 2 ? 1.12 : 0.9) * (0.9 + hash(i * 2.3 + seed) * 0.24); return [c.x + Math.cos(a) * k * 1.18, c.y - r * 0.18 + Math.sin(a) * k * 0.72]; }), tuft = Array.from({ length: 7 }, (_, i) => { const x = c.x + (hash(i * 3.1 + seed) - 0.5) * r * 1.7, y = c.y - r * 0.2 + (hash(i * 5.3 + seed) - 0.5) * r * 0.8; return `M${f(x)} ${f(y)}q-3 -7 -6 -8M${f(x)} ${f(y)}q1 -8 3 -10`; }).join('');
  const fl = Array.from({ length: 3 }, (_, i) => { const x = c.x + (i - 1) * r * 0.62 + (hash(i + seed) - 0.5) * 8, y = c.y - r * (0.62 + hash(i * 2 + seed) * 0.4); return Array.from({ length: 5 }, (_, j) => { const a = j / 5 * TAU; return `<circle cx="${f(x + Math.cos(a) * 4.6)}" cy="${f(y + Math.sin(a) * 4.6)}" r="3.6" fill="${pen.lit(flower)}" stroke="${pen.held(flower)}" stroke-width=".9"/>`; }).join('') + `<circle cx="${f(x)}" cy="${f(y)}" r="3" fill="#ffd35c"/>`; }).join('');
  return pen.cel(smoothPath(P, true, 0.95), col, { off: [-6, -7], w: 2.5, inner: pen.ln(tuft, 1.6, pen.held(col), 0.7) }) + fl;
}
export type Motif = 'rain' | 'stars' | 'patches' | 'leaves' | 'notes';
/** one element of a printed cloth */
export function motif(pen: Pen, kind: Motif, p: Pt, i: number, col: string, base: string, k = 1): string {
  const h = hash(i * 7.3), r = (6 + h * 5) * k;
  if (kind === 'rain') return pen.ln(`M${f(p[0] + 4 * k)} ${f(p[1] - 11 * k)}L${f(p[0] - 4 * k)} ${f(p[1] + 11 * k)}`, 3.4 * k, col, 0.55 + h * 0.4);
  if (kind === 'stars') return i % 3 ? `<circle cx="${f(p[0])}" cy="${f(p[1])}" r="${f(1.5 + h * 2)}" fill="${col}" opacity="${f(0.5 + h * 0.5)}"/>` : star(pen, p, r, col, 0.95);
  if (kind === 'leaves') return pen.fl(`M${f(p[0])} ${f(p[1] - r * 1.4)}Q${f(p[0] + r)} ${f(p[1])} ${f(p[0])} ${f(p[1] + r * 1.4)}Q${f(p[0] - r)} ${f(p[1])} ${f(p[0])} ${f(p[1] - r * 1.4)}Z`, col, 0.8);
  if (kind === 'notes') return `<circle cx="${f(p[0])}" cy="${f(p[1])}" r="${f(3.6 * k)}" fill="${col}"/>` + pen.ln(`M${f(p[0] + 3.2 * k)} ${f(p[1])}l0 ${f(-13 * k)}l6 3`, 2, col);
  const c = [col, mix(base, '#ffffff', 0.32), mix(col, base, 0.45), shade(base, -0.28)][i % 4], a = (h - 0.5) * 0.5, w = (17 + h * 8) * k, q: Pt[] = [[-1, -0.8], [1, -0.9], [0.9, 0.9], [-0.95, 0.8]].map(([x, y]) => [p[0] + (x * Math.cos(a) - y * Math.sin(a)) * w, p[1] + (x * Math.sin(a) + y * Math.cos(a)) * w]); return pen.fl(pen.poly(q), pen.lit(c)) + `<path d="${pen.poly(q)}" fill="none" stroke="${pen.held(c)}" stroke-width="1.7" stroke-dasharray="5 4"/>`;
}
/** cables of light from wrists, shoulders and back up to something above */
export function lightCables(pen: Pen, from: Pt[], c: Pt, col: string, t: number): string {
  return from.map((p, i) => { const s = p[0] < c[0] ? -1 : 1, e: Pt = [c[0] + s * (60 + (i % 3) * 74), c[1] - 400 - (i % 2) * 40], sag = 60 + (i % 3) * 34 + Math.sin(t * 1.4 + i) * 8, m: Pt = [p[0] + s * sag * 1.5, lp(p[1], e[1], 0.3) + sag * 0.5], d = `M${f(p[0])} ${f(p[1])}C${f(m[0])} ${f(m[1])} ${f(lp(m[0], e[0], 0.6))} ${f(lp(m[1], e[1], 0.5))} ${f(e[0])} ${f(e[1])}`, u = (t * 0.45 + i * 0.27) % 1; return pen.ln(d, 9, col, 0.22) + pen.ln(d, 4.4, col, 0.9) + pen.ln(d, 1.8, '#ffffff', 0.95) + `<path d="${d}" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" stroke-dasharray="14 900" stroke-dashoffset="${f(-u * 640)}" opacity=".9"/>`; }).join('');
}
/** halo of light around a whole body */
export const auraOf = (pen: Pen, chest: Pt, head: Pt, k: number, t: number) => pen.glow(chest[0], chest[1] + 60, 330, 0.3 * k * (0.86 + 0.14 * Math.sin(t * 1.5))) + pen.glow(head[0], head[1], 150, 0.42 * k);
/** floating motes that rise around a body */
export const motes = (pen: Pen, c: Pt, col: string, t: number, n = 9) => Array.from({ length: n }, (_, i) => { const u = (t * (0.1 + hash(i) * 0.1) + hash(i * 3.3)) % 1, x = c[0] + (hash(i * 5.1) - 0.5) * 300 + noise(t * 0.5 + i, i) * 16, y = c[1] + 330 - u * 620; return `<circle cx="${f(x)}" cy="${f(y)}" r="${f(1.6 + hash(i * 9) * 2.4)}" fill="${col}" opacity="${f(Math.sin(u * Math.PI) * 0.9)}"/>`; }).join('');
void norm; void turn;
