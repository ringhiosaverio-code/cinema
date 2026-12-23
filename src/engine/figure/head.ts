import { blinkAmt, clamp, hash, mix, noise, shade } from '../core/math';
import { INK, lp, lpt, Pen } from '../character/pen';
import { f, Pt, smoothPath } from '../character/svg';
import type { ToonSpec } from '../character/schema';
import type { Pose } from './pose';
import { at, Frame, P2, RAD, V3, View, xy } from './space';

/**
 * HEAD – modelled as stacked cross-sections and re-projected at every frame, then inked as a drawing: the contour, the
 * nose in profile, the eyes sliding round the cheek all follow from the real angle, front to back.
 * Head units: skull half width 45, chin at y = -58, top at y = +60, origin at the skull centre, +z = nose.
 */
export interface HeadColors { skin: string; hair: string; trim: string; accent: string; outfit: string; dark: string; boot: string; metal: string }
export interface HeadOut { back: string; front: string; over: string; eyes: Pt[]; mouth: Pt }
type M2 = (u: number, v: number) => Pt;
//            y    half width  front  back
const RINGS: [number, number, number, number][] = [[60, 4, 0, 8], [55, 21, 17, 27], [44, 34, 32, 43], [28, 42.5, 41, 52], [10, 45, 45, 55], [-2, 44, 42, 54], [-12, 43.5, 43, 50], [-22, 42.5, 44, 40], [-32, 38, 44.5, 26], [-42, 31, 44, 8], [-51, 20, 42.5, -12], [-58, 8, 39, -24]];
/** how far the middle line (brow, nose, lips, chin) stands out of the cross-section */
const RIDGE: [number, number][] = [[40, 0], [14, 0.5], [8, 1.5], [1, 0.5], [-6, 3.5], [-14, 8.5], [-20, 13.5], [-23.5, 15], [-27, 11], [-29.5, 3.5], [-33, 3.4], [-37, 5], [-39.5, 2.6], [-42, 4.6], [-46, 1.6], [-51, 3.6], [-55, 4], [-58, 1]];
const spline = (T: number[][], y: number, c: number) => { const n = T.length; if (y >= T[0][0]) return T[0][c]; for (let i = 1; i < n; i++) if (y >= T[i][0]) { const a = T[i - 1], b = T[i], k = (a[0] - y) / (a[0] - b[0]), p = T[Math.max(0, i - 2)], q = T[Math.min(n - 1, i + 1)], h = a[0] - b[0], m0 = i > 1 ? (b[c] - p[c]) / (p[0] - b[0]) * h : b[c] - a[c], m1 = i < n - 1 ? (q[c] - a[c]) / (a[0] - q[0]) * h : b[c] - a[c], k2 = k * k, k3 = k2 * k; return (2 * k3 - 3 * k2 + 1) * a[c] + (k3 - 2 * k2 + k) * m0 + (3 * k2 - 2 * k3) * b[c] + (k3 - k2) * m1; } return T[n - 1][c]; };
const lookup = (T: number[][], y: number, c: number) => { if (y >= T[0][0]) return T[0][c]; for (let i = 1; i < T.length; i++) if (y >= T[i][0]) { const k = (T[i - 1][0] - y) / (T[i - 1][0] - T[i][0]); return lp(T[i - 1][c], T[i][c], k * k * (3 - 2 * k)); } return T[T.length - 1][c]; };

export class HeadGeo {
  constructor(public v: View, public o: V3, public F: Frame, public hk: number, private jaw: number, private nose: number, public jawDrop = 0) {
    const z = v.v(F.z), u = v.v(F.y), l = Math.hypot(u.x, u.y) || 1; this.up = [u.x / l, u.y / l]; this.n = [-this.up[1], this.up[0]]; if (this.n[0] < 0) this.n = [-this.n[0], -this.n[1]];
    const xv = v.v(F.x); this.yaw = Math.atan2(z.x * this.n[0] + z.y * this.n[1], z.d) / RAD; void xv; this.pitch = Math.asin(clamp(z.y, -1, 1)) / RAD;
  }
  /** screen up vector, screen side vector, yaw of the head relative to the viewer (+ = towards screen right), pitch (+ = looks down) */
  up: Pt; n: Pt; yaw: number; pitch: number;
  p(x: number, y: number, z: number): P2 { return this.v.p(at(this.o, this.F, x * this.hk, y * this.hk, z * this.hk)); }
  a(y: number) { const w = spline(RINGS, y, 1); return y < -18 ? w * (0.94 + this.jaw * 0.13 * clamp((-18 - y) / 14)) + (y < -36 ? this.jaw * 5 * clamp((-36 - y) / 10) : 0) : w; }
  private fr(y: number) { return spline(RINGS, y, 2); } private bk(y: number) { return spline(RINGS, y, 3); }
  private yd(y: number) { return y < -40 ? y - this.jawDrop * clamp((-40 - y) / 10) : y; }
  /** point on the head: angle from the nose (deg, + = its left), height, radius factor */
  S(a: number, y: number, r = 1): V3 { const A = a * RAD, w = this.a(y), fr = this.fr(y), b = this.bk(y), zc = (fr - b) / 2, d = (fr + b) / 2; return [w * Math.sin(A) * r, y > 0 && r !== 1 ? y * (1 + (r - 1) * clamp(y / 60) * 1.05) : this.yd(y), (zc + d * Math.cos(A)) * r - (r - 1) * 4]; }
  P(a: number, y: number, r = 1): Pt { const s = this.S(a, y, r); return xy(this.p(s[0], s[1], s[2])); }
  /** how much a point of the head faces the viewer (1 = straight, 0 = edge, <0 = hidden) */
  vis(a: number) { return Math.cos(clamp(a + this.yaw, -180, 180) * RAD); }
  ridge(y: number, nz = this.nose): P2 { const n = lookup(RIDGE, y, 1); return this.p(0, this.yd(y), this.fr(y) + (y < -2 && y > -30 ? n * nz * 0.86 : n)); }
  /** extreme point of a cross-section on one side of the screen (k = +1 right, -1 left) */
  edge(y: number, k: number, r = 1, ridge = true): Pt {
    const w = this.a(y) * r, fr = this.fr(y) * r, b = this.bk(y) * r, zc = (fr - b) / 2 - (r - 1) * 4, d = (fr + b) / 2, yy = y > 0 && r !== 1 ? y * (1 + (r - 1) * clamp(y / 60) * 1.05) : this.yd(y);
    const c = this.p(0, yy, zc), X = this.v.v(this.F.x), Z = this.v.v(this.F.z), q = this.hk * c.s, A: Pt = [X.x * w * q, X.y * w * q], B: Pt = [Z.x * d * q, Z.y * d * q];
    const An = A[0] * this.n[0] + A[1] * this.n[1], Bn = B[0] * this.n[0] + B[1] * this.n[1], s = Math.hypot(An, Bn) || 1; let e: Pt = [c.x + k * (A[0] * An + B[0] * Bn) / s, c.y + k * (A[1] * An + B[1] * Bn) / s];
    if (ridge && r === 1 && this.yaw * k > 0 && Math.abs(this.yaw) < 128) { const g = this.ridge(y), m = (g.x - e[0]) * this.n[0] + (g.y - e[1]) * this.n[1]; if (m * k > 0) e = xy(g); }
    return e;
  }
  /** local drawing plane on the surface at (a, y): u along the face, v up */
  plane(a: number, y: number): M2 { const s = this.S(a, y), A = a * RAD, c = this.p(s[0], s[1], s[2]), tx = this.v.v(at([0, 0, 0], this.F, Math.cos(A), 0, -Math.sin(A))), up = this.v.v(this.F.y), q = this.hk * c.s; return (u, v) => [c.x + (tx.x * u + up.x * v) * q, c.y + (tx.y * u + up.y * v) * q]; }
  /** wrapped plane: follows the curve of the face (mouth, beard) */
  wrap(y: number): M2 { return (u, v) => { const g = this.S(u / 45 / RAD, y + v), n = lookup(RIDGE, y + v, 1) * Math.max(0, 1 - Math.abs(u) / 12); const q = this.p(g[0], g[1], g[2] + n); return [q.x, q.y]; }; }
}
/** svg path with every coordinate pair sent through a mapping */
export const mp = (m: M2, d: string) => d.replace(/(-?[\d.]+)[ ,](-?[\d.]+)/g, (_, a, b) => { const q = m(+a, +b); return `${f(q[0])} ${f(q[1])}`; });
const n2 = (...v: number[]) => v.map(f).join(' ');

export function drawFace(pen: Pen, g: HeadGeo, S: ToonSpec, C: HeadColors, pose: Pose, t: number, blinkEvery: number, hairShadow: string): { base: string; feats: string; eyes: Pt[]; mouth: Pt } {
  const { yaw } = g, d2 = yaw >= 0 ? 1 : -1, as = Math.min(1, Math.abs(yaw) / 90), skin = C.skin, sk2 = pen.sh(skin), eyes: Pt[] = [], ink = pen.held(skin), dk = INK, z = g.hk;
  // contour, right side downwards then left side upwards
  const ys = [52, 40, 26, 12, 6, 0, -6, -12, -18, -21, -24, -27, -30, -34, -37, -40, -43, -47, -52, -56], R = ys.map(y => g.edge(y, 1)), L = ys.map(y => g.edge(y, -1));
  if (as > 0.16 && as < 0.8) { const W = d2 > 0 ? R : L, dent = [0, 0, 0, 0.6, 1.6, 2.6, 2.2, 0.6, -0.8, -1.2, -1.2, -1, -0.6, 0, 0, 0, 0, 0, 0, 0]; dent.forEach((q, i) => { const k = q * z * -d2 * Math.sin(clamp((as - 0.16) / 0.5) * Math.PI * 0.5); W[i] = [W[i][0] + g.n[0] * k, W[i][1] + g.n[1] * k]; }); }
  const top = g.edge(60, 1), chin = g.ridge(-59), nr = R.length, body: Pt[] = [top, ...R, xy(chin), ...L.reverse()]; void nr;
  const face = smoothPath(body, true, as > 0.62 ? 0.42 : 0.7);
  const cheekY = (k: number) => g.P(k * 40, -24);
  let inner = hairShadow;
  if (!S.age && (S.fem || S.kid) || pose.blush > 0) for (const k of [-1, 1]) { const v = g.vis(k * 40); if (v > 0.25) { const q = cheekY(k); inner += `<ellipse cx="${f(q[0])}" cy="${f(q[1])}" rx="${f(10 * v * z)}" ry="${f(5.4 * z)}" fill="#ff5a4a" opacity="${f(0.16 + 0.3 * pose.blush)}"/>`; } }
  const base = pen.cel(face, skin, { off: [-8, -4], w: 2.7, inner });
  if (Math.abs(yaw) > 118) return { base, feats: '', eyes, mouth: xy(chin) };
  let ft = '';
  // age: folds beside the nose, tired eyes
  if (S.age) for (const k of [-1, 1]) if (g.vis(k * 26) > 0.2) { const m = g.wrap(-30); ft += pen.ln(mp(m, `M${k * 12} 6Q${k * 19} 0 ${k * 20} -9`), 1.5, ink, 0.55 * S.age); }

  const E = S.eye, blink = blinkAmt(t, blinkEvery), open = clamp(pose.eyeOpen * (1 - blink), 0, 1.4);
  for (const k of [-1, 1]) {
    const v = g.vis(k * 29); if (v < 0.16) continue;
    const m = g.plane(k * 27.5, -6), w = 12.8 * E, i = -k, c = m(0, 0); eyes.push(c);                    // i = direction of the nose in local u
    const o = open * (1 - pose.squint * 0.3), H = 11 * E * (S.fem || S.kid ? 1.04 : 0.86), sl = clamp(-pose.browTilt, -1, 1) * 3;
    const topv = H * o - (1 - Math.min(1, o)) * 2, botv = -(H * 0.66 - pose.squint * 3 - Math.max(0, pose.mouthSmile) * 2.2 * Math.min(1, o));
    const xi = i * w * 0.96, xo = -i * w, yi = -2.6 - Math.max(0, sl) * 0.35, yo = 1, ti = Math.max(botv, topv - Math.max(0, sl) * 1.15 + Math.min(0, sl) * 0.2), to = Math.max(botv, topv + Math.min(0, sl) * 0.95);
    if (o > 0.12) {
      const d = mp(m, `M${n2(xi, yi)}C${n2(i * w * 0.72, ti)} ${n2(-i * w * 0.3, to + 1.6)} ${n2(xo, yo)}C${n2(-i * w * 0.72, botv - 0.6)} ${n2(i * w * 0.42, botv - 1.4)} ${n2(xi, yi)}Z`);
      const id = `${pen.p}c${pen.n++}`, gx = clamp(pose.lookX, -1, 1) * 5.6 * (0.6 + 0.4 * v), gy = -clamp(pose.lookY, -1, 1) * 3.6, ir = 8 * E * clamp(pose.iris, 0.4, 1.4), IR = (r: number, du = 0, dv = 0) => mp(m, `M${n2(gx + du - r, gy + dv)}C${n2(gx + du - r, gy + dv + r * 0.62)} ${n2(gx + du - r * 0.55, gy + dv + r * 1.12)} ${n2(gx + du, gy + dv + r * 1.12)}C${n2(gx + du + r * 0.55, gy + dv + r * 1.12)} ${n2(gx + du + r, gy + dv + r * 0.62)} ${n2(gx + du + r, gy + dv)}C${n2(gx + du + r, gy + dv - r * 0.62)} ${n2(gx + du + r * 0.55, gy + dv - r * 1.12)} ${n2(gx + du, gy + dv - r * 1.12)}C${n2(gx + du - r * 0.55, gy + dv - r * 1.12)} ${n2(gx + du - r, gy + dv - r * 0.62)} ${n2(gx + du - r, gy + dv)}Z`);
      const lit = -pen.light.side, hl = m(gx + lit * -ir * 0.34, gy + ir * 0.42), hl2 = m(gx + lit * ir * 0.36, gy - ir * 0.46), wh = pen.lit(S.sclera ?? '#fcfaf6'), eye = S.iris, wet = pose.tear;
      ft += `<clipPath id="${id}"><path d="${d}"/></clipPath><path d="${d}" fill="${wh}"/><g clip-path="url(#${id})">`
        + pen.fl(IR(ir), shade(eye, -0.55)) + pen.fl(IR(ir * 0.86), eye) + pen.fl(mp(m, `M${n2(gx - ir, gy + ir * 1.2)}L${n2(gx + ir, gy + ir * 1.2)}L${n2(gx + ir, gy + 0.5)}Q${n2(gx, gy + 3)} ${n2(gx - ir, gy + 0.5)}Z`), shade(eye, -0.62), 0.5)
        + pen.fl(IR(ir * 0.5, 0, -ir * 0.58), mix(eye, '#ffffff', 0.6), 0.55) + pen.fl(IR(ir * 0.42), '#0b0710')
        + pen.fl(mp(m, `M${n2(-w - 3, H + 8)}L${n2(w + 3, H + 8)}L${n2(w + 3, Math.max(ti, to) - 5)}Q${n2(0, Math.max(ti, to) - 3)} ${n2(-w - 3, Math.max(ti, to) - 5)}Z`), '#3c2a5a', 0.3)
        + `<circle cx="${f(hl[0])}" cy="${f(hl[1])}" r="${f(2.6 * E * z * Math.sqrt(v))}" fill="#fff"/><circle cx="${f(hl2[0])}" cy="${f(hl2[1])}" r="${f((1.3 + wet * 1.2) * E * z * Math.sqrt(v))}" fill="#fff" opacity=".9"/>`
        + (wet > 0.05 ? pen.fl(mp(m, `M${n2(-w, botv - 2)}L${n2(w, botv - 2)}L${n2(w, botv + 2.6)}Q${n2(0, botv + 0.5 + wet * 2.5)} ${n2(-w, botv + 2.6)}Z`), '#eefbff', 0.85 * wet) : '') + '</g>';
      const lw = S.fem ? 4.4 : S.kid ? 3.8 : 3.4, wing = S.fem ? 4.8 : 1.2;
      ft += pen.fl(mp(m, `M${n2(xi, yi - 0.4)}C${n2(i * w * 0.72, ti + 0.8)} ${n2(-i * w * 0.3, to + 2.4)} ${n2(xo - i * wing, yo + wing * 0.62)}L${n2(xo + i * 0.4, yo - 1.4)}C${n2(-i * w * 0.32, to - lw + 1.8)} ${n2(i * w * 0.6, ti - lw * 0.42)} ${n2(xi, yi - 0.4)}Z`), dk);
      ft += pen.ln(mp(m, `M${n2(xo + i * w * 0.3, botv - 0.2)}Q${n2(0, botv - 1.9)} ${n2(i * w * 0.5, botv - 0.6)}`), 1.2, ink, 0.8);
      if (o > 0.45) ft += pen.ln(mp(m, `M${n2(xo + i * 1.5, Math.max(yo, to * 0.72) + 4.6)}Q${n2(0, to + 6.4)} ${n2(i * w * 0.7, ti + 3)}`), 1.2, ink, 0.6);
    } else {
      const up = pose.mouthSmile > 0.45 ? 1 : 0;
      ft += pen.ln(mp(m, up ? `M${n2(xi, -5)}Q${n2(0, 5)} ${n2(xo - i, -4)}` : `M${n2(xi, -3.5)}Q${n2(0, -8.5)} ${n2(xo - i * 2, -2)}`), 3.1, dk); if (S.fem) ft += pen.ln(mp(m, up ? `M${n2(xo, -3)}L${n2(xo - i * 4, -6)}` : `M${n2(xo, -3)}L${n2(xo - i * 4.5, -5.5)}`), 2.2, dk);
    }
    // brow: tapered wedge, heavier towards the nose
    const by = 17.5 * E + 1.5 + pose.brow * 7 + pose.browAsym * k * 5, b0: Pt = [i * w * 1.02, by + pose.browTilt * 7.5 - 1.5], b2: Pt = [-i * w * 1.24, by - pose.browTilt * 3.2 - 3.4], b1: Pt = [-i * w * 0.3, Math.max(b0[1], b2[1]) + 3 + pose.brow * 1.4], bt = S.brow * 0.94;
    ft += pen.fl(mp(m, `M${n2(b0[0], b0[1] + bt * 0.5)}Q${n2(b1[0], b1[1] + bt * 0.55)} ${n2(b2[0], b2[1])}Q${n2(b1[0], b1[1] - bt * 0.62)} ${n2(b0[0] - i * 0.8, b0[1] - bt * 0.62)}Z`), pen.lit(S.browCol ?? mix(shade(C.hair, -0.4), dk, 0.3)));
    if (S.scar && k === 1) ft += pen.ln(mp(m, 'M4 27L-1 15M-3 -9L-7 -24'), 3.4, mix(skin, '#ffffff', 0.42)) + pen.ln(mp(m, 'M5.6 27L0.8 15M-1.2 -9L-5.4 -24'), 1.1, ink, 0.9);
    if (pose.tear > 0.45) { const s0 = (t * 0.55 + (k > 0 ? 0.35 : 0)) % 1, y0 = botv - 1, y1 = botv - 30 * Math.min(1, s0 * 1.5); ft += pen.ln(mp(m, `M${n2(-i * 3, y0)}Q${n2(-i * 5, (y0 + y1) / 2)} ${n2(-i * 4, y1)}`), 2.6, '#dff6ff', 0.75 * clamp((pose.tear - 0.45) * 3)) + `<circle cx="${f(m(-i * 4, y1)[0])}" cy="${f(m(-i * 4, y1)[1])}" r="${f(2.8 * z)}" fill="#f4fdff" opacity="${f(0.95 * clamp((pose.tear - 0.45) * 3))}"/>`; }
  }
  if (pose.browTilt < -0.45 && g.vis(0) > 0.3) { const m = g.plane(0, 6); ft += pen.ln(mp(m, 'M-3.4 4L-2.4 -3M4 4L3 -3'), 1.4, ink, 0.75); }

  // nose
  const nn = S.nose, tip = g.ridge(-23), side = -d2;
  if (g.vis(0) > -0.2) {
    const wing = g.p(side * 7.5 * nn, -28, 45), base2 = g.p(0, -30, 46.5), br = g.ridge(2), mid = g.ridge(-11), wing2 = g.p(-side * 6.5 * nn, -28, 45);
    if (as > 0.1) ft += pen.fl(`M${f(br.x)} ${f(br.y)}Q${f(mid.x)} ${f(mid.y)} ${f(tip.x)} ${f(tip.y)}L${f(base2.x)} ${f(base2.y)}L${f(wing.x)} ${f(wing.y)}Q${f(lp(mid.x, wing.x, 0.55))} ${f(lp(mid.y, wing.y, 0.35))} ${f(br.x)} ${f(br.y)}Z`, sk2, pen.light.side * d2 > 0 ? 0.35 : 0.7);
    else ft += pen.fl(`M${f(wing.x)} ${f(wing.y)}Q${f(tip.x)} ${f(tip.y - 1)} ${f(wing2.x)} ${f(wing2.y)}Q${f(tip.x)} ${f(base2.y + 5 * z)} ${f(wing.x)} ${f(wing.y)}Z`, sk2, 0.75);
    if (as > 0.2 && as < 0.72) ft += pen.ln(`M${f(lp(br.x, mid.x, 0.35))} ${f(lp(br.y, mid.y, 0.35))}Q${f(mid.x)} ${f(mid.y)} ${f(tip.x)} ${f(tip.y)}`, S.fem ? 1.3 : 1.9, ink, clamp((as - 0.12) * 3, 0, S.fem ? 0.65 : 0.95));
    if (as < 0.72) ft += pen.ln(`M${f(tip.x)} ${f(tip.y)}Q${f(tip.x + d2 * 1.5 * as)} ${f(lp(tip.y, base2.y, 0.75))} ${f(lp(base2.x, tip.x, 0.35))} ${f(base2.y)}`, 1.9, ink, as > 0.1 ? 1 : 0);
    ft += pen.ln(`M${f(lp(wing.x, base2.x, 0.55))} ${f(lp(wing.y, base2.y, 0.6))}Q${f(wing.x)} ${f(wing.y + 3 * z)} ${f(wing.x)} ${f(wing.y - 4 * z)}`, 1.6, ink, 0.9) + (as < 0.2 ? pen.ln(`M${f(lp(wing2.x, base2.x, 0.55))} ${f(lp(wing2.y, base2.y, 0.6))}Q${f(wing2.x)} ${f(wing2.y + 3 * z)} ${f(wing2.x)} ${f(wing2.y - 4 * z)}`, 1.6, ink, 0.9) : '');
    const h = g.ridge(-19); if (as < 0.8 && !S.age) ft += `<ellipse cx="${f(h.x + pen.light.side * 1.4)}" cy="${f(h.y)}" rx="${f(1.9 * z)}" ry="${f(2.3 * z)}" fill="#fff" opacity=".4"/>`;
  }
  if (S.beard) ft += beard(pen, g, S, C, ink);
  if (S.stubble) ft += pen.fl(jawBand(g, 0), shade(C.hair, -0.2), 0.22);

  // mouth (kept inside the contour of the face when it is seen from the side)
  const pre = ft; ft = '';
  const mw = g.wrap(-40), op = pose.mouthOpen, sm = pose.mouthSmile, w = (15.4 + sm * 4 - pose.mouthRound * 6.6 + op * 1.8) * (S.fem ? 0.94 : S.kid ? 0.92 : 1.1), mo = op * 17 + pose.mouthRound * op * 4, cu = -sm * 4.4, sk = pose.mouthSkew * 3.4;
  const yl = -cu * 0.9 - sk, yr = -cu * 0.9 + sk, a0 = clamp(1 - as * 0.05), mouth = mw(0, -mo / 2); void a0;
  if (g.vis(0) > 0.02 || as > 0.6) {
    const cut = as > 0.66 ? (d2 > 0 ? [-w * 0.95, 1] : [-1, w * 0.95]) : [-w, w], [xl, xr] = cut, yL = as > 0.66 && d2 < 0 ? 0 : yl, yR = as > 0.66 && d2 > 0 ? 0 : yr, mx = (xl + xr) / 2;
    if (op > 0.07 || pose.teeth > 0.3) {
      const tt = pose.teeth > 0.3, mh = tt ? Math.max(mo * 0.8, 7) : mo, d = tt ? mp(mw, `M${n2(xl - 1.5, yL + 1.5)}Q${n2(mx, cu * 0.3 + 3.5)} ${n2(xr + 1.5, yR + 1.5)}Q${n2(xr + 1, -mh * 0.7)} ${n2(xr * 0.72, -mh)}Q${n2(mx, -mh - 1)} ${n2(xl * 0.72, -mh)}Q${n2(xl - 1, -mh * 0.7)} ${n2(xl - 1.5, yL + 1.5)}Z`)
        : mp(mw, `M${n2(xl, yL)}Q${n2(mx, 3 - sm * 2.6 + op * 1.4)} ${n2(xr, yR)}Q${n2(xr - w * 0.08, -mh * 0.92)} ${n2(mx, -mh)}Q${n2(xl + w * 0.08, -mh * 0.92)} ${n2(xl, yL)}Z`), id = `${pen.p}c${pen.n++}`;
      ft += `<clipPath id="${id}"><path d="${d}"/></clipPath><path d="${d}" fill="${tt ? pen.lit('#fffaf2') : '#4d1220'}"/><g clip-path="url(#${id})">` + (tt ? pen.ln(mp(mw, `M${n2(xl - 3, -mh * 0.42 + 1)}Q${n2(mx, -mh * 0.5)} ${n2(xr + 3, -mh * 0.42 + 1)}`), 1.4, ink, 0.8)
        : pen.fl(mp(mw, `M${n2(mx - w * 0.74, -mh * 0.72)}Q${n2(mx, -mh * 0.3)} ${n2(mx + w * 0.74, -mh * 0.72)}L${n2(mx + w * 0.74, -mh - 6)}L${n2(mx - w * 0.74, -mh - 6)}Z`), pen.lit('#d9626a')) + pen.fl(mp(mw, `M${n2(xl - 2, 10)}L${n2(xr + 2, 10)}L${n2(xr + 2, -1 - mh * 0.12)}Q${n2(mx, -2.6 - mh * 0.16)} ${n2(xl - 2, -1 - mh * 0.12)}Z`), pen.lit('#fffaf2'))) + `</g>` + pen.ln(d, 2.1, dk);
    } else {
      ft += pen.ln(mp(mw, `M${n2(xl, yL)}Q${n2(mx, cu * 1.25 - 1.4)} ${n2(xr, yR)}`), 2.3, dk);
      if (sm > 0.28 && as < 0.7) ft += pen.ln(mp(mw, `M${n2(xl - 2, yL + 2.4)}Q${n2(xl - 3.6, yL)} ${n2(xl - 1.6, yL - 2)}M${n2(xr + 2, yR + 2.4)}Q${n2(xr + 3.6, yR)} ${n2(xr + 1.6, yR - 2)}`), 1.4, ink, 0.8);
    }
    if (S.fem && !S.kid) { const lipc = pen.lit(mix(skin, S.age ? '#a86a66' : '#a8323f', 0.6)); if (op <= 0.07 && pose.teeth < 0.3) ft += pen.fl(mp(mw, `M${n2(mx - w * 0.6, cu * 0.8 - 1.6)}Q${n2(mx, cu * 1.25 - 2.4)} ${n2(mx + w * 0.6, cu * 0.8 - 1.6)}Q${n2(mx, cu * 1.25 - 8)} ${n2(mx - w * 0.6, cu * 0.8 - 1.6)}Z`), lipc, 0.85); else ft += pen.ln(mp(mw, `M${n2(mx - w * 0.5, -mo - 2)}Q${n2(mx, -mo - 4.4)} ${n2(mx + w * 0.5, -mo - 2)}`), 2.6, lipc); }
    else if (as < 0.75) ft += pen.ln(mp(mw, `M${n2(mx - 5, -mo - 7.4)}Q${n2(mx, -mo - 9.4)} ${n2(mx + 5, -mo - 7.4)}`), 1.4, ink, 0.6);
  }
  if (as > 0.3 && ft) { const id = `${pen.p}f${pen.n++}`; ft = `<clipPath id="${id}"><path d="${face}"/></clipPath><g clip-path="url(#${id})">${ft}</g>`; }
  ft = pre + ft;
  if (pose.sweat > 0.1) { const k = -d2, q = g.P(k * 52, 14 - ((t * 26) % 22)); if (g.vis(k * 52) > 0.1) ft += pen.fl(`M${f(q[0])} ${f(q[1] - 6 * z)}Q${f(q[0] + 5 * z)} ${f(q[1] + 2 * z)} ${f(q[0])} ${f(q[1] + 5 * z)}Q${f(q[0] - 5 * z)} ${f(q[1] + 2 * z)} ${f(q[0])} ${f(q[1] - 6 * z)}Z`, '#dff6ff', 0.9 * pose.sweat) + pen.ln(`M${f(q[0])} ${f(q[1] - 6 * z)}Q${f(q[0] + 5 * z)} ${f(q[1] + 2 * z)} ${f(q[0])} ${f(q[1] + 5 * z)}`, 1.2, '#6aa0b8', 0.8 * pose.sweat); }
  if (S.seams) for (const s of S.seams) { const P = s.map(([a, y]) => g.P(a, y, 1.005)); if (s.some(([a]) => g.vis(a) < 0.08)) continue; const d = pen.poly(P, false); ft += pen.ln(d, 4, S.seamCol ?? '#ffcf6a', 0.35) + pen.ln(d, 1.7, S.seamCol ?? '#ffe2a0'); }
  return { base, feats: ft, eyes, mouth };
}

/** lower face area: cheek line -> jaw contour */
function jawBand(g: HeadGeo, L: number): string {
  const y = -g.yaw, a0 = clamp(-84, y - 86, y + 86), a1 = clamp(84, y - 86, y + 86), top: Pt[] = [], N = 10;
  for (let i = 0; i <= N; i++) { const a = lp(a0, a1, i / N), q = Math.abs(a); top.push(g.P(a, q > 58 ? lp(-22, 2, (q - 58) / 26) : q > 22 ? lp(-31, -23, (q - 22) / 36) : -33, 1.015)); }
  const ys = [0, -14, -26, -36, -44, -52, -58], ex = (k: number) => ys.map(v => { const e = g.edge(v, k, 1.03, false), r = g.edge(v, k); return (r[0] - e[0]) * g.n[0] * k > 0 ? r : e; }), r = ex(1).filter(q => q[1] > top[N][1] - 1), l = ex(-1).filter(q => q[1] > top[0][1] - 1), c = g.ridge(-59), dn = (q: Pt, k: number): Pt => [q[0] - g.up[0] * k * g.hk, q[1] - g.up[1] * k * g.hk];
  const low = [...r.map((q, i) => dn(q, L * Math.max(0, (i - r.length + 4) / 4))), dn(xy(c), L * 1.25), ...l.map((q, i) => dn(q, L * Math.max(0, (i - l.length + 4) / 4))).reverse()];
  return pen0(top) + low.map(q => `L${f(q[0])} ${f(q[1])}`).join('') + 'Z';
}
const pen0 = (p: Pt[]) => 'M' + p.map(q => `${f(q[0])} ${f(q[1])}`).join('L');
function beard(pen: Pen, g: HeadGeo, S: ToonSpec, C: HeadColors, ink: string) {
  void C; const L = S.beardLen ?? 6, col = S.beard!, m = g.wrap(-40), v = g.vis(0); let o = pen.cel(jawBand(g, L), col, { off: [-8, -7], w: 2.2 });
  if (L > 20) { const c = xy(g.ridge(-58)), w = 20 * g.hk, l = L * g.hk * 1.5; o += pen.cel(smoothPath([[c[0] - w, c[1] - 8], [c[0] - w * 0.9, c[1] + l * 0.4], [c[0] - w * 0.3, c[1] + l * 0.86], [c[0], c[1] + l], [c[0] + w * 0.34, c[1] + l * 0.84], [c[0] + w * 0.9, c[1] + l * 0.4], [c[0] + w, c[1] - 8]], true, 0.6), col, { off: [-8, -4], w: 2.2, inner: [-0.5, 0, 0.5].map(k => pen.ln(`M${f(c[0] + k * w)} ${f(c[1] + 4)}Q${f(c[0] + k * w * 1.1)} ${f(c[1] + l * 0.4)} ${f(c[0] + k * w * 0.4)} ${f(c[1] + l * 0.8)}`, 1.5, ink, 0.5)).join('') }) + (S.beardBraid ? pen.ln(`M${f(c[0] - 6)} ${f(c[1] + l * 0.72)}l12 0`, 5, C.trim) : ''); }
  if (v > 0.1) o += pen.fl(mp(m, 'M-18 0Q-10 9 0 6Q10 9 18 0Q9 3.6 0 2.6Q-9 3.6 -18 0Z'), pen.lit(shade(col, 0.06))) + pen.ln(mp(m, 'M-18 0Q-10 9 0 6Q10 9 18 0'), 1.5, ink, 0.8) + pen.ln(mp(m, 'M-20 -8L-17 -15M-12 -14L-10 -20M12 -14L10 -20M20 -8L17 -15'), 1.4, ink, 0.45);
  return o;
}

// ------------------------------------------------------------------ hair
/** one lock: root (angle, height), tip offset (angle, height), how far it leaves the skull, half width, sideways curve */
export interface Lock { a: number; y: number; da: number; dy: number; out: number; w: number; curl?: number; r0?: number; tone?: number }
const HAIRLINE: [number, number][] = [[0, 33], [20, 34], [40, 31], [54, 25], [64, 12], [72, -6], [79, -8], [84, 6], [96, 8], [108, -2], [124, -22], [150, -34], [180, -38]];
export const hairline = (a: number, d = 0) => { const q = Math.abs(((a + 540) % 360) - 180); for (let i = 1; i < HAIRLINE.length; i++) if (q <= HAIRLINE[i][0]) { const [a0, y0] = HAIRLINE[i - 1], [a1, y1] = HAIRLINE[i]; return lp(y0, y1, (q - a0) / (a1 - a0)) + d * (q > 100 ? 1 : 0); } return -38 + d; };

/** a spike: root on the scalp (angle, height), direction in head space, length */
interface Spike { a: number; y: number; d: [number, number, number]; len: number; w: number; tone: number }
function styleLocks(S: ToonSpec): { locks: Lock[]; spikes: Spike[] } {
  const H = S.hair, L: Lock[] = [], P: Spike[] = [], j = (i: number, s = 0) => hash(i * 3.17 + s * 7.7 + H.vol) - 0.5, sp = H.spikes ?? 0, bangs = Array.isArray(H.bangs) ? H.bangs : [], big = sp > 0.1;
  // fringe, taken from the model sheet (screen-style heights are turned upside down: head units go up)
  for (const [ar, yr, at2, yt] of bangs) L.push({ a: ar, y: -yr + 8, da: at2 - ar, dy: -(yt - yr) - 6, out: 0.05 + sp * 0.2, w: 12.5, curl: (at2 - ar) * 0.14, tone: 0 });
  if (H.kind === 'bald' || H.kind === 'mohawk') return { locks: L, spikes: P };
  if (H.kind === 'short' || H.kind === 'braid' || H.kind === 'comet') {
    if (big) {
      const k = 0.72 + sp * 2;
      for (let i = 0; i < 6; i++) { const a = lp(-62, 62, i / 5), r = a * RAD; P.push({ a, y: 47, d: [Math.sin(r) * 0.62 + 0.24 + j(i) * 0.3, 0.92, Math.cos(r) * 0.42 - 0.1], len: (25 + j(i, 1) * 12) * k, w: 13, tone: j(i, 2) }); }
      for (let i = 0; i < 7; i++) { const a = lp(-118, 118, i / 6) + j(i, 3) * 8, r = a * RAD; P.push({ a, y: 40 - Math.abs(a) * 0.1, d: [Math.sin(r) * 1.05, 0.72 + j(i, 4) * 0.3, -0.42], len: (25 + j(i, 5) * 12) * k, w: 13.5, tone: j(i, 6) }); }
      for (let i = 0; i < 6; i++) { const a = lp(118, 242, i / 5), r = a * RAD; P.push({ a, y: 34 - (i % 2) * 26, d: [Math.sin(r) * 0.9, 0.25 - (i % 2) * 0.6, Math.cos(r)], len: (24 + j(i, 7) * 10) * k, w: 13.5, tone: j(i, 8) }); }
    } else for (let i = 0; i < 5; i++) { const a = lp(-140, 140, i / 4) + j(i) * 10; L.push({ a, y: 52 + j(i, 1) * 4, da: (a > 0 ? 1 : -1) * 20 + j(i, 2) * 10 - 5, dy: -30 + j(i, 3) * 6, out: 0.06 + sp + j(i, 4) * 0.05, w: 20, curl: 8, tone: j(i, 6) }); }
    for (const k of [-1, 1]) for (let i = 0; i < 2; i++) L.push({ a: k * (73 + i * 28), y: 22 - i * 6, da: k * (3 + i * 5), dy: -25 - (H.nape - 18) * 0.4 + j(i, k) * 6 - (i === 0 ? 3 : -6), out: 0.05 + sp * 0.5, w: 9.5, curl: 2 * k, tone: -0.1 });
    for (let i = 0; i < 5; i++) L.push({ a: 124 + i * 28, y: 4 + j(i, 20) * 10, da: j(i, 21) * 12, dy: -38 - (H.nape - 18) + j(i, 22) * 8, out: 0.05 + sp * 0.5, w: 14, curl: j(i, 23) * 8, tone: -0.2 });
  }
  if (H.kind === 'bun') { L.push({ a: 66, y: 24, da: 9, dy: -50, out: 0.1, w: 4, curl: 7 }, { a: -68, y: 22, da: -7, dy: -40, out: 0.12, w: 3.6, curl: -6 }); }
  if (H.kind === 'long') { for (const k of [-1, 1]) L.push({ a: k * 74, y: 34, da: k * 5, dy: -(H.len ?? 112) * 0.92, out: 0.2, w: 12, curl: k * 3, tone: 0.1 }, { a: k * 62, y: 34, da: k * 6, dy: -64, out: 0.13, w: 7, curl: k * 6, tone: 0.25 }); }
  return { locks: L, spikes: P };
}

export class Hair {
  private locks: Lock[]; private spikes: Spike[];
  constructor(private S: ToonSpec) { const o = styleLocks(S); this.locks = o.locks; this.spikes = o.spikes; }
  draw(pen: Pen, g: HeadGeo, C: HeadColors, pose: Pose, t: number): { back: string; cap: string; front: string; shadow: string; ears: boolean } {
    const S = this.S, H = S.hair, h = C.hair, yaw = g.yaw, z = g.hk, sway = Math.sin(t * 2.3) * (0.8 + pose.wind * 3.4) + noise(t * 1.7, 5) * pose.wind * 4, ink = mix(pen.held(h), INK, 0.35), v = 1 + H.vol / 62;
    if (H.kind === 'bald') { const q = g.P(-yaw - 26, 46), r = g.P(-yaw - 4, 53), s = g.P(-yaw - 34, 34); return { back: '', cap: pen.fl(`M${f(q[0])} ${f(q[1])}Q${f(lp(q[0], r[0], 0.5))} ${f(r[1] - 2)} ${f(r[0])} ${f(r[1])}Q${f(q[0] + 2)} ${f(q[1] + 5)} ${f(s[0])} ${f(s[1])}Z`, '#fff', 0.35), front: '', shadow: '', ears: true }; }
    const lit = -pen.light.side;
    // cap: hairline of the visible side + silhouette over the top
    const N = 22, low: Pt[] = [], nape = -(H.nape - 18), dz = H.kind === 'mohawk' ? 22 : 0;
    for (let i = 0; i <= N; i++) { const b = lp(90, -90, i / N), a = b - yaw; low.push(g.P(a, hairline(a, nape) + dz, 1.02 + (v - 1) * 0.55)); }
    const yR = hairline(90 - yaw, nape) + dz, yL = hairline(-90 - yaw, nape) + dz, up = (k: number, y0: number) => { const o: Pt[] = []; for (let i = 0; i <= 7; i++) o.push(g.edge(lp(y0, 58, Math.pow(i / 7, 0.8)), k, v, false)); return o; };
    const top = g.p(0, 60 * v + 3, -4), outl = [...up(1, yR), xy(top), ...up(-1, yL).reverse()];
    const capD = pen.poly(low, false) + 'L' + smoothPath(outl.reverse(), false, 0.62).slice(1) + 'Z';
    // locks: leaf shapes along a curve; the root melts into the hair, only the free end is inked
    const leaf = (p0: Pt, p1: Pt, p2: Pt, w: number, col: string, from: number, sh = 0.55): { ink: string; fill: string; all: string } => {
      const N = 8, A: Pt[] = [], B: Pt[] = [], c: Pt = [p1[0] * 2 - (p0[0] + p2[0]) / 2, p1[1] * 2 - (p0[1] + p2[1]) / 2], C2: Pt[] = [];
      for (let i = 0; i <= N; i++) { const s = i / N, q: Pt = [lp(lp(p0[0], c[0], s), lp(c[0], p2[0], s), s), lp(lp(p0[1], c[1], s), lp(c[1], p2[1], s), s)], tx = lp(c[0] - p0[0], p2[0] - c[0], s), ty = lp(c[1] - p0[1], p2[1] - c[1], s), l = Math.hypot(tx, ty) || 1, W = w * Math.min(1, 0.72 + s * 1.1) * Math.pow(1 - s, 0.72); A.push([q[0] - ty / l * W, q[1] + tx / l * W]); B.push([q[0] + ty / l * W, q[1] - tx / l * W]); C2.push(q); }
      const k = Math.round(from * N), all = smoothPath([...A, ...B.slice(0, N).reverse()], true, 0.7), open = smoothPath([...A.slice(k), ...B.slice(k, N).reverse()], false, 0.7), dark = smoothPath([...(lit > 0 ? A : B), ...C2.slice(1, N).reverse()], true, 0.7);
      return { ink: pen.ln(open, 2.1, ink), fill: pen.fl(all, pen.lit(col)) + pen.fl(dark, pen.sh(h), sh), all };
    };
    const colOf = (x: number, tone: number) => { const q = tone * 0.5 + clamp((x - g.p(0, 0, 0).x) * -lit / 60, -1, 1) * 0.28; return q < -0.14 ? mix(h, pen.sh(h), 0.5) : q > 0.2 ? mix(h, '#ffffff', 0.07) : h; };
    const face: { d: number; s: string }[] = [], behind: { d: number; s: string }[] = []; let shadow = '', under = '', overCap = '';
    this.spikes.map((q, i) => { const r = g.S(q.a, q.y, v * 0.8), n = Math.hypot(...q.d), L = q.len * v, dir = q.d.map(x => x / n), sw2 = sway * 0.5 / z, tip: V3 = [r[0] + dir[0] * L * 1.25 + sw2, r[1] + dir[1] * L * 1.25 + 8, r[2] + dir[2] * L * 1.25], m: V3 = [r[0] + dir[0] * L * 0.62, r[1] + dir[1] * L * 0.72 + 9, r[2] + dir[2] * L * 0.62], a = g.p(...r), b = g.p(...m), c = g.p(...tip); return { a, b, c, w: q.w * z * a.s, tone: q.tone, d: b.d, i }; }).sort((x, y) => x.d - y.d).forEach(q => { const l = leaf(xy(q.a), xy(q.b), xy(q.c), q.w, colOf(q.c.x, q.tone), 0); under += pen.ln(l.all, 3.4, ink) + l.fill; const l2 = leaf(xy(q.a), xy(q.b), xy(q.c), q.w * 0.92, colOf(q.c.x, q.tone), 0.42, 0.45); if (q.d > g.p(0, 20, 0).d - 14 * z) overCap += l2.fill + l2.ink; });
    this.locks.forEach((l, i) => {
      const r0 = l.r0 ?? v * 0.985, a1 = l.a + l.da * 0.55 + (l.curl ?? 0), y1 = l.y + l.dy * 0.5, long = l.dy < -52, wv = long ? sway * 1.5 : sway * 0.4, R1 = v * (1 + l.out * 0.62), R2 = v * (1 + l.out);
      const s = (a: number, y: number, r: number): P2 => { if (y >= -30 && y < 58) { const q = g.S(a, y, r); return g.p(q[0], q[1], q[2]); } if (y >= 58) { const q = g.S(a, 50, r), k = (y - 50) / 26; return g.p(q[0] * (1 - 0.3 * k), q[1] + (y - 50) * 1.05, q[2] * (1 - 0.3 * k)); } const q = g.S(a, -16, r), k = (-30 - y) / 60; return g.p(q[0] * (1 + 0.05 * k), y, q[2] * (1 - 0.25 * k) - 6 * k); };
      const p0 = s(l.a, l.y, r0), p1 = s(a1, y1, R1), p2 = s(l.a + l.da, l.y + l.dy, R2); if (long) p1.x += wv * 0.5; p2.x += wv; p2.y += Math.cos(t * 2.1 + i) * wv * 0.1;
      const md = (p1.d - g.p(0, y1, -6).d) / z, lf = leaf(xy(p0), xy(p1), xy(p2), l.w * z * p0.s * (long ? 1.15 : 1), colOf(p1.x, l.tone ?? 0), long ? 0.05 : l.w > 17 ? 0.5 : 0.3), str = lf.fill + lf.ink;
      if (md > -6) { face.push({ d: md + (l.y < 40 ? 6 : 0), s: str }); if (l.y > 20 && l.dy < 0 && Math.abs(l.a + yaw) < 80) shadow += `<path d="${lf.all}" transform="translate(${f(2.5 * lit * -1)} ${f(8 * z)})" fill="${pen.sh(C.skin)}"/>`; } else behind.push({ d: md, s: str });
    });
    face.sort((a, b) => a.d - b.d); behind.sort((a, b) => a.d - b.d);
    shadow = `<path d="${capD}" transform="translate(${f(2 * -lit)} ${f(8.5 * z)})" fill="${pen.sh(C.skin)}"/>` + shadow;
    // strands and sheen on the cap
    let inner = ''; const flow = H.kind === 'bun' || H.kind === 'braid' ? 1 : 0.35, part = H.kind === 'long' || H.kind === 'bun' ? -14 : 0;
    for (let i = 0; i < 9; i++) { const a = lp(-150, 150, i / 8) + part * 0.3; if (Math.cos((a + yaw) * RAD) < 0.05) continue; const p = [0, 0.34, 0.68, 1].map(k => g.P(lp(a, a > 0 ? 160 : -160, k * k * flow * 0.8), lp(hairline(a, nape) + dz + 1, 55, k * (1 - flow * 0.25)), v * 1.0)); inner += pen.ln(smoothPath(p, false, 0.8), 1.1, ink, 0.42); }
    const hb = [-52, -34, -18, -4, 12, 28, 44].map(q => q + lit * -8 - yaw), hu = hb.map((a, i) => g.P(a, 47 - (i % 2) * 2, v * 1.0)), hd = hb.map((a, i) => g.P(a + 3, i === 0 || i === 6 ? 45 : i % 2 ? 32 : 40, v * 1.0)), sheen = S.hair.kind === 'mohawk' ? '' : pen.fl(smoothPath(hu, false, 0.7) + 'L' + hd.slice().reverse().map(p => `${f(p[0])} ${f(p[1])}`).join('L') + 'Z', mix(pen.lit(h), '#ffffff', 0.3), 0.55);
    let cap = pen.cel(capD, h, { off: [-9, -6], w: 2.5, inner: inner + sheen, ink }), back = under + behind.map(l => l.s).join(''), front = overCap + face.map(l => l.s).join('');
    if (H.kind === 'mohawk') { cap = pen.fl(capD, pen.lit(shade(h, -0.35)), 0.6); const crest: string[] = []; for (let i = 0; i < 11; i++) { const k = i / 10, y = 34 + Math.sin(k * Math.PI * 0.92 + 0.12) * 30, zz = lp(42, -50, k), H2 = 30 + 26 * Math.sin(k * Math.PI), a = g.p(0, y - 8, zz + 7), b = g.p(0, y - 8, zz - 9), c = g.p(sway * 0.4, y + H2, zz - 16 - k * 10); crest.push(pen.cel(`M${f(a.x - 5 * z)} ${f(a.y)}Q${f(lp(a.x, c.x, 0.5) - 5)} ${f(lp(a.y, c.y, 0.55))} ${f(c.x)} ${f(c.y)}Q${f(lp(b.x, c.x, 0.5) + 7)} ${f(lp(b.y, c.y, 0.45))} ${f(b.x + 5 * z)} ${f(b.y)}Z`, i % 2 ? h : shade(h, -0.1), { off: [-4, -4], w: 2.1, ink })); } front += (Math.abs(yaw) > 90 ? crest.reverse() : crest.reverse()).join(''); }
    if (H.kind === 'long') { const L = H.len ?? 112, w = 47 * v, q = (x: number, y: number, zz: number) => { const p = g.p(x, y, zz); return [p.x + sway * clamp((20 - y) / 80, 0, 2), p.y] as Pt; }, hem: Pt[] = []; for (let i = 0; i <= 6; i++) { const a = lp(-1, 1, i / 6); hem.push(q(a * (w + 4), -L + (i % 2 ? -10 : 4), -26 - 12 * Math.cos(a * 1.4))); } const s = Math.abs(yaw) > 100;
      const d = smoothPath([q(-w * 0.82, 34, -20), q(-w - 2, 0, -24), q(-w - 4, -L * 0.55, -26), ...hem, q(w + 4, -L * 0.55, -26), q(w + 2, 0, -24), q(w * 0.82, 34, -20)], true, 0.6), pr = Math.abs(Math.sin(yaw * RAD)), side = yaw >= 0 ? -1 : 1;
      const prof = smoothPath([q(0, 40, -36), q(side * -8, 30, -56 * v), q(0, -10, -62 * v), q(0, -L * 0.55, -60), q(0, -L - 4, -52), q(0, -L + 6, -34), q(0, -L - 2, -16), q(0, -L * 0.5, -8), q(0, 10, -4)], true, 0.6);
      const mass = (pr > 0.35 ? pen.cel(prof, shade(h, -0.12), { off: [-8, -4], w: 2.4, ink }) : '') + (pr < 0.92 ? pen.cel(d, shade(h, -0.14), { off: [-12, -5], w: 2.4, ink, inner: [-0.55, -0.1, 0.35, 0.7].map(k => pen.ln(smoothPath([q(k * w, 10, -40), q(k * w * 1.15, -L * 0.5, -44), q(k * w * 1.1, -L, -40)], false, 0.7), 1.5, ink, 0.45)).join('') }) : ''); if (s) { front += mass; } else back = mass + back; }
    if (H.kind === 'bun') { const c = g.p(0, 47, -50 * v), r = 21 * z * c.s, bun = pen.cel(smoothPath([[c.x - r, c.y + 5], [c.x - r * 0.8, c.y - r * 0.72], [c.x, c.y - r * 1.04], [c.x + r * 0.84, c.y - r * 0.66], [c.x + r, c.y + 5], [c.x + r * 0.5, c.y + r * 0.9], [c.x - r * 0.5, c.y + r * 0.9]], true, 0.62), h, { off: [-6, -6], w: 2.4, ink, inner: pen.ln(`M${f(c.x - r * 0.7)} ${f(c.y + r * 0.5)}Q${f(c.x - r * 0.1)} ${f(c.y - r * 0.8)} ${f(c.x + r * 0.8)} ${f(c.y - r * 0.2)}M${f(c.x - r * 0.2)} ${f(c.y + r * 0.8)}Q${f(c.x + r * 0.2)} ${f(c.y)} ${f(c.x + r * 0.9)} ${f(c.y + r * 0.2)}`, 1.5, ink, 0.55) }) + pen.ln(`M${f(c.x - r * 0.72)} ${f(c.y + r * 0.78)}Q${f(c.x)} ${f(c.y + r * 1.12)} ${f(c.x + r * 0.72)} ${f(c.y + r * 0.78)}`, 5, pen.lit(C.trim)); if (Math.abs(yaw) > 90) front += bun; else back = bun + back; }
    if (H.kind === 'braid') { const k = -1, n = 9, P: P2[] = []; for (let i = 0; i <= n; i++) { const s = i / n, x = lp(k * 18, k * (56 + 6 * Math.sin(s * 3)), Math.min(1, s * 2.2)), y = lp(-22, -150, s), zz = lp(-44, 30, clamp((s - 0.05) * 2.4)) - s * 6; const q = g.p(x, y, zz); q.x += sway * s * 2.2; P.push(q); } let b = ''; for (let i = n; i >= 0; i--) { const q = P[i], w = (12.5 - i * 0.65) * z * q.s; b += i === n ? pen.cel(`M${f(q.x - w * 0.6)} ${f(q.y - 6)}L${f(q.x + w * 0.6)} ${f(q.y - 6)}Q${f(q.x + w)} ${f(q.y + 12)} ${f(q.x)} ${f(q.y + 28)}Q${f(q.x - w)} ${f(q.y + 12)} ${f(q.x - w * 0.6)} ${f(q.y - 6)}Z`, h, { off: [-3, -3], w: 2, ink }) + pen.ln(`M${f(q.x - w * 0.7)} ${f(q.y - 4)}L${f(q.x + w * 0.7)} ${f(q.y - 4)}`, 5, pen.lit(C.trim)) : pen.cel(smoothPath([[q.x - w, q.y - 6], [q.x, q.y - 12], [q.x + w, q.y - 6], [q.x + w * 0.74, q.y + 9], [q.x, q.y + 14], [q.x - w * 0.74, q.y + 9]], true, 0.6), h, { off: [-4, -4], w: 2, ink, inner: pen.ln(`M${f(q.x)} ${f(q.y - 11)}Q${f(q.x + w * (i % 2 ? 0.5 : -0.5))} ${f(q.y)} ${f(q.x)} ${f(q.y + 12)}`, 1.1, ink, 0.6) }); } if (g.p(k * 50, -80, 24).d > g.p(0, -80, 0).d) this.over = b; else { this.over = ''; back = b + back; } }
    return { back, cap, front, shadow, ears: H.kind !== 'long' };
  }
  /** braid falling over the chest: drawn after the torso */
  over = '';
}

export function ears(pen: Pen, g: HeadGeo, skin: string): { far: string; near: string } {
  const o = { far: '', near: '' };
  for (const k of [-1, 1]) {
    const e = k * 1, out = Math.sin((g.yaw) * RAD) * -k; if (out < -0.62) continue;      // hidden behind the skull
    const fl = Math.cos(g.yaw * RAD) < -0.1 ? -0.35 : 0.62, m: M2 = (u, v) => { const q = g.p(k * (43 + u * fl), -9 + v, -5 - u * 0.86); return [q.x, q.y]; }; void e;
    const s = pen.cel(mp(m, 'M-3 9C2 17 13 15 13 5C13 -3 8 -7 6 -12C4 -17 -2 -17 -3 -11Z'), skin, { off: [-3, -3], w: 2.2 }) + pen.ln(mp(m, 'M2 9C8 11 9 4 6 0C4 -3 5 -6 3 -8'), 1.3, pen.held(skin), 0.8);
    if (out < 0.02) o.far += s; else o.near += s;
  }
  return o;
}
