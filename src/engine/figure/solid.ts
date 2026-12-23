import { clamp, hash, mix, shade, TAU } from '../core/math';
import { INK, lp, Pen } from '../character/pen';
import { f, Pt, smoothPath } from '../character/svg';
import type { ToonSpec } from '../character/schema';
import type { Pose } from './pose';
import type { Bones, Dims } from './skeleton';
import { add, at, bend, cross, dot, Frame, hull, ID, len, mad, mix3, mulS, norm, RAD, ring, sub, turn, V3, View, xy } from './space';

/**
 * SOLIDS – bodies of stone, crystal and glass. Every piece is a faceted block built along a bone in space; its faces are
 * turned towards the real point of view, shaded one by one and closed in one ink outline, so giants and animals share the
 * hand of the drawn figures without being made of tubes.
 */
export interface Solid { a: V3; b: V3; ra: number; rb: number; col: string; /** radius in the middle */ mid?: number; sides?: number; seed?: number; glass?: boolean; /** depth / width of the section */ squash?: number; /** direction of the depth axis */ side?: V3; w?: number; cap?: number }

function facets(s: Solid): V3[][] {
  const ax = norm(sub(s.b, s.a)), ref: V3 = s.side ?? (Math.abs(ax[1]) > 0.8 ? [0, 0, 1] : [0, 1, 0]); let u = cross(ref, ax); u = len(u) < 0.05 ? [1, 0, 0] : norm(u); const w = cross(ax, u), n = s.sides ?? 6, q = s.squash ?? 1, sd = s.seed ?? 1, R: V3[][] = [];
  (s.mid ? [[0, s.ra], [0.52, s.mid], [1, s.rb]] : [[0, s.ra], [1, s.rb]]).forEach(([k, r], j) => { const c = mix3(s.a, s.b, k), o: V3[] = []; for (let i = 0; i < n; i++) { const A = (i + 0.5 + (hash(sd * 7.1 + i * 3.7 + j * 1.3) - 0.5) * 0.55) / n * TAU, rr = r * (0.88 + hash(sd * 3.3 + i * 5.1 + j * 2.7) * 0.24); o.push(add(add(mad(c, ax, (hash(sd + i * 1.9 + j * 4.3) - 0.5) * r * 0.34), mulS(u, Math.cos(A) * rr)), mulS(w, Math.sin(A) * rr * q))); } R.push(o); });
  const F: V3[][] = []; for (let j = 0; j < R.length - 1; j++) for (let i = 0; i < n; i++) { const k = (i + 1) % n; F.push([R[j][i], R[j][k], R[j + 1][k]], [R[j][i], R[j + 1][k], R[j + 1][i]]); }
  // pointed or flat ends
  const tip = (r: V3[], c: V3) => r.forEach((p, i) => F.push([p, r[(i + 1) % n], c])); const cp = s.cap ?? 0.25; tip(R[0], mad(s.a, ax, -s.ra * cp)); tip(R[R.length - 1], mad(s.b, ax, s.rb * cp)); return F;
}
export function solid(pen: Pen, view: View, s: Solid, t = 0): { d: number; s: string } {
  const c = mix3(s.a, s.b, 0.5), F = facets(s), L = pen.light, lx = L.side * 0.62, ink = pen.held(s.col), all: Pt[] = [], lw = s.w ?? 2.6; let o = '', sheen = '';
  F.forEach((v, i) => {
    let n = cross(sub(v[1], v[0]), sub(v[2], v[0])); const l = len(n); if (l < 1e-3) return; n = mulS(n, 1 / l); const m = mulS(add(add(v[0], v[1]), v[2]), 1 / 3); if (dot(n, sub(m, c)) < 0) n = mulS(n, -1);
    const q = view.v(n), P = v.map(p => xy(view.p(p))); all.push(...P); if (q.d < 0.02) return; const k = q.x * lx - q.y * 0.66 + q.d * 0.36, h = hash(i * 1.7 + (s.seed ?? 1) * 9.1) * 0.1, col = k > 0.62 ? pen.lit(mix(s.col, '#ffffff', 0.2 + h)) : k > 0.18 ? pen.lit(shade(s.col, h - 0.03)) : k > -0.12 ? mix(pen.lit(s.col), pen.sh(s.col), 0.6) : pen.sh(shade(s.col, -0.1 - h));
    o += `<path d="${pen.poly(P)}" fill="${col}" stroke="${col}" stroke-width=".7"/>` + pen.ln(pen.poly(P), 0.9, s.glass ? mix(s.col, '#ffffff', 0.5) : ink, s.glass ? 0.4 : 0.26);
    if (s.glass && k > 0.62) sheen += pen.fl(pen.poly([P[0], [lp(P[0][0], P[1][0], 0.6), lp(P[0][1], P[1][1], 0.6)], [lp(P[0][0], P[2][0], 0.5), lp(P[0][1], P[2][1], 0.5)]]), '#ffffff', 0.5 + 0.15 * Math.sin(t * 2 + i));
  });
  const H = pen.poly(hull(all)); return { d: view.p(c).d, s: `<path d="${H}" fill="${ink}" stroke="${ink}" stroke-width="${f(lw * 2 * pen.lw)}" stroke-linejoin="round"/>` + `<g${s.glass ? ' opacity=".94"' : ''}>${o}</g>` + sheen };
}
export const solids = (pen: Pen, view: View, list: Solid[], t = 0) => list.map(s => solid(pen, view, s, t)).sort((a, b) => a.d - b.d).map(x => x.s).join('');

export interface BodyOut { svg: string; eyes: Pt[]; mouth: Pt; head: Pt; chest: Pt; hands: [Pt, Pt]; tip: Pt }
interface Leg { s: number; hip: V3; kn: V3; an: V3; F: Frame }

/** burning eyes on a faceless solid */
const eyesOn = (pen: Pen, view: View, o: V3, F: Frame, w: number, h: number, r: number, col: string, open: number): { s: string; at: Pt[] } => {
  const P: Pt[] = []; let s = ''; const faceD = view.v(F.z).d; if (faceD < -0.05) return { s, at: [xy(view.p(at(o, F, -w, h, r))), xy(view.p(at(o, F, w, h, r)))] };
  for (const k of [-1, 1]) { const m = (x: number, y: number): Pt => xy(view.p(at(o, F, k * w + x, h + y, r))), c = m(0, 0); P.push(c); if (view.v(add(F.z, mulS(F.x, k * 0.75))).d < 0.05) continue; const e = Math.max(0.12, open); s += pen.fl(pen.poly([m(-k * 9, 5 * e), m(k * 11, 9 * e), m(k * 8, -4 * e), m(-k * 7, -5 * e)]), '#0c0914') + pen.fl(pen.poly([m(-k * 6.5, 3 * e), m(k * 8.5, 6.4 * e), m(k * 6, -2.4 * e), m(-k * 5, -3 * e)]), col) + pen.fl(pen.poly([m(-k * 2, 2 * e), m(k * 4, 3.4 * e), m(k * 3, -0.6 * e), m(-k * 1.6, -1 * e)]), '#ffffff', 0.95) + pen.glow(c[0], c[1], 26, 0.55); }
  return { s, at: P };
};

/** GIANTS – a colossus of stone, a giant of crystal: the human skeleton rebuilt with blocks that float around a light */
export function giant(pen: Pen, view: View, Q: Bones, B: Dims, S: ToonSpec, C: { outfit: string; dark: string; trim: string; accent: string; metal: string }, legs: Leg[], pose: Pose, t: number): BodyOut {
  const cry = S.matter === 'crystal', L: Solid[] = [], col = C.outfit, c2 = C.dark, K = Q.K, n = cry ? 5 : 6, add2 = (o: Omit<Solid, 'col'> & { col?: string }) => L.push({ col, glass: cry, sides: n, ...o } as Solid), up = K.y, breathe = Math.sin(t * 1.3) * 1.5;
  const chest = at(Q.waist, K, 0, 96 + breathe, -2), top = at(Q.waist, K, 0, (B.shY - B.waistY) + 6, -10);
  add2({ a: at(Q.pel, Q.P, 0, -30, 0), b: at(Q.waist, Q.P, 0, -6, 0), ra: B.hw * 1.1, rb: B.ww * 1.26, seed: 2, squash: 0.8, side: Q.P.z, col: c2 });
  add2({ a: at(Q.waist, K, 0, 12, 0), b: top, ra: B.ww * 1.2, mid: B.sw * 1.24, rb: B.sw * 0.84, seed: 3, squash: 0.76, side: K.z });
  add2({ a: at(chest, K, 0, 10, -46), b: at(chest, K, 0, 74, -44), ra: 34, rb: 24, seed: 4, col: c2 });
  if (cry) for (const [x, y, z, h, i] of [[-46, 96, -30, 84, 1], [40, 100, -34, 108, 2], [-6, 108, -52, 128, 3], [66, 84, -14, 62, 4], [-72, 80, -14, 56, 5]]) add2({ a: at(Q.waist, K, x, y, z), b: at(Q.waist, K, x * 1.5, y + h, z * 1.7), ra: 17, rb: 3, seed: 20 + i, sides: 4, cap: 1.2, w: 2.2 });
  else for (const [x, y, z, r, i] of [[-50, 118, -16, 22, 1], [52, 122, -20, 25, 2], [4, 120, -40, 21, 3]]) add2({ a: at(Q.waist, K, x, y, z), b: at(Q.waist, K, x * 1.1, y + r * 1.3, z), ra: r, rb: r * 0.7, seed: 20 + i, col: i === 2 ? c2 : col });
  for (const a of Q.arms) { const i = a.s > 0 ? 1 : 7; add2({ a: mad(mad(a.sh, up, 16), K.x, a.s * 4), b: mad(mad(a.sh, up, -20), K.x, a.s * 15), ra: 27 * B.A * 0.86, rb: 34 * B.A * 0.86, seed: 30 + i, col }); add2({ a: mix3(a.sh, a.el, 0.24), b: mix3(a.sh, a.el, 0.9), ra: 19 * B.A, rb: 17 * B.A, seed: 40 + i, col: c2 }); add2({ a: mix3(a.el, a.wr, 0.06), b: mix3(a.el, a.wr, 0.96), ra: 17 * B.A, mid: 27 * B.A, rb: 23 * B.A, seed: 50 + i }); add2({ a: mad(a.wr, a.hd, 8), b: mad(a.wr, a.hd, 44), ra: 22 * B.A * 0.92, rb: 18 * B.A * 0.92, seed: 60 + i, col: c2 }); }
  for (const l of legs) { const i = l.s > 0 ? 1 : 7; add2({ a: mix3(l.hip, l.kn, 0.05), b: mix3(l.hip, l.kn, 0.9), ra: 33 * B.LW, rb: 24 * B.LW, seed: 70 + i }); add2({ a: mix3(l.kn, l.an, 0.04), b: mix3(l.kn, l.an, 0.94), ra: 22 * B.LW, mid: 29 * B.LW, rb: 25 * B.LW, seed: 80 + i, col: c2 }); add2({ a: at(l.an, l.F, 0, -1, -20), b: at(l.an, l.F, 0, -3, 38), ra: 22 * B.LW, rb: 17 * B.LW, seed: 90 + i, squash: 0.62, side: l.F.y }); }
  const hd = Q.head, H = Q.H, hs = S.hk; add2({ a: at(hd, H, 0, -46 * hs, 2), b: at(hd, H, 0, 38 * hs, -4), ra: 27 * hs, mid: 40 * hs, rb: 25 * hs, seed: 5, side: H.z, squash: 0.94, sides: cry ? 6 : 7 });
  if (cry) for (const [x, h, i] of [[-20, 58, 1], [6, 84, 2], [28, 50, 3]]) add2({ a: at(hd, H, x, 26 * hs, -10), b: at(hd, H, x * 1.7, (30 + h) * hs, -20), ra: 13, rb: 3, sides: 4, seed: 100 + i, cap: 1.2, w: 2.1 }); else add2({ a: at(hd, H, -36, 18 * hs, 24), b: at(hd, H, 36, 18 * hs, 24), ra: 13, rb: 13, seed: 101, col: c2, sides: 5 });
  // light that holds the pieces together
  const J: V3[] = [Q.waist, chest, Q.neck, ...Q.arms.flatMap(a => [a.sh, a.el, a.wr]), ...legs.flatMap(l => [l.hip, l.kn, l.an])], gl = J.map((p, i) => { const q = view.p(p); return pen.glow(q.x, q.y, 34 + 5 * Math.sin(t * 2 + i), 0.5 + pose.power * 0.4); }).join('');
  const E = eyesOn(pen, view, hd, H, 14 * hs, 2, 40 * hs, C.accent, clamp(pose.eyeOpen, 0, 1.3)), chestP = view.p(at(Q.waist, K, 0, 86, B.sw * 0.98)), rune = view.v(K.z).d > 0.1 ? (cry ? collar(pen, view, Q, B, C) : runes(pen, view, Q, B, C, t)) : cry ? collar(pen, view, Q, B, C) : '';
  const hands = Q.arms.map(a => xy(view.p(mad(a.wr, a.hd, 30)))), l = Q.arms[0].s > 0; return { svg: gl + solids(pen, view, L, t) + rune + E.s, eyes: E.at, mouth: xy(view.p(at(hd, H, 0, -26 * hs, 40 * hs))), head: xy(view.p(hd)), chest: xy(chestP), hands: (l ? hands : hands.slice().reverse()) as [Pt, Pt], tip: hands[l ? 1 : 0] };
}
/** carved signs that pulse on a breast of stone */
const runes = (pen: Pen, view: View, Q: Bones, B: Dims, C: { accent: string }, t: number) => { const m = (x: number, y: number): Pt => xy(view.p(at(Q.waist, Q.K, x, 78 + y, B.sw * 0.98 - Math.abs(x) * 0.32))), k = 0.7 + 0.3 * Math.sin(t * 2.4), d = pen.poly([m(-26, 24), m(-26, -4), m(-12, -18)], false) + pen.poly([m(26, 24), m(26, -4), m(12, -18)], false) + pen.poly([m(0, 30), m(0, -34)], false) + pen.poly([m(-10, 12), m(10, 12)], false); return pen.ln(d, 7, INK, 0.7) + pen.ln(d, 4, C.accent, k) + pen.ln(d, 1.6, '#ffffff', k * 0.8); };
/** the bronze collar that keeps a giant obedient */
const collar = (pen: Pen, view: View, Q: Bones, B: Dims, C: { metal: string; accent: string }) => { const P: { p: Pt; d: number }[] = []; for (let i = 0; i <= 24; i++) { const a = i / 24 * TAU, q = view.p(at(Q.neck, Q.K, Math.sin(a) * B.sw * 0.6, -4 + Math.cos(a) * -12, Math.cos(a) * B.sw * 0.62)); P.push({ p: xy(q), d: q.d }); } const c = view.p(Q.neck).d, V = P.filter(q => q.d > c - 2).map(q => q.p).sort((a, b) => a[0] - b[0]); return V.length < 3 ? '' : pen.ln(smoothPath(V, false, 0.7), 21, INK) + pen.ln(smoothPath(V, false, 0.7), 16, pen.lit(C.metal)) + pen.ln(smoothPath(V.map(([x, y]) => [x, y - 4] as Pt), false, 0.7), 4, '#fff', 0.45) + V.filter((_, i) => i % 3 === 1).map(([x, y]) => `<circle cx="${f(x)}" cy="${f(y)}" r="3.4" fill="${C.accent}" stroke="${INK}" stroke-width="1.6"/>`).join(''); };

// ------------------------------------------------------------------ animals and machines of glass
/** four-legged creature: hunting beast or saddled mount. It walks and runs with the same `walk`, `run` and `phase` of the people; `side` 90 = lying on its flank */
export function quadruped(pen: Pen, view: View, S: ToonSpec, C: { outfit: string; dark: string; trim: string; accent: string; metal: string }, pose: Pose, t: number): BodyOut {
  const horse = S.body === 'horse', H = horse ? 392 : 300, half = horse ? 122 : 128, loco = clamp(Math.max(pose.walk, pose.run)), run = clamp(pose.run), ph = pose.phase / TAU, bob = loco * Math.sin(ph * 2 * TAU) * lp(4, 16, run) + Math.sin(t * 1.6) * 2, pit = loco * Math.sin(ph * TAU) * 5 * run - pose.bend * 0.7;
  const dn = clamp(Math.abs(pose.side) / 90), c: V3 = [pose.px, lp(H + bob, 64, dn) + pose.lift, pose.pz], F = turn(turn(ID, pose.pYaw), 0, pit * (1 - dn), pose.side * 0.96), L: Solid[] = [], put = (o: Partial<Solid> & Pick<Solid, 'a' | 'b' | 'ra' | 'rb'>) => L.push({ col: C.outfit, glass: true, sides: 6, ...o }), P = (x: number, y: number, z: number) => at(c, F, x, y, z);
  put({ a: P(0, -2, -half), b: P(0, 4, -6), ra: horse ? 47 : 40, mid: horse ? 60 : 50, rb: horse ? 51 : 47, seed: 2, squash: 1.12, side: F.y }); put({ a: P(0, 4, -14), b: P(0, 14, half - 10), ra: horse ? 52 : 46, mid: horse ? 63 : 66, rb: horse ? 44 : 48, seed: 3, squash: 1.18, side: F.y });
  const nk = turn(F, pose.hYaw * 0.5, pose.hNod * 0.4 - loco * run * 6), nb = P(0, 34, half - 10), nt = at(nb, nk, 0, horse ? 124 : 54, horse ? 76 : 78), hF = turn(nk, pose.hYaw * 0.5, pose.hNod * 0.6 + (horse ? 26 : 8), pose.hTilt), hd = nt;
  put({ a: nb, b: at(nt, hF, 0, -6, -10), ra: horse ? 45 : 44, rb: horse ? 27 : 33, seed: 4 }); put({ a: at(hd, hF, 0, 6, -20), b: at(hd, hF, 0, horse ? -14 : -12, horse ? 92 : 66), ra: horse ? 30 : 36, rb: horse ? 17 : 19, seed: 5, squash: 1.1, side: hF.y });
  const jaw = clamp(pose.mouthOpen) * 24; put({ a: at(hd, hF, 0, -22, 2), b: at(hd, turn(hF, 0, jaw), 0, horse ? -34 : -36, horse ? 72 : 56), ra: 17, rb: 10, seed: 6, col: C.dark });
  for (const k of [-1, 1]) if (horse) put({ a: at(hd, hF, k * 15, 24, -14), b: at(hd, hF, k * 21, 62, -24), ra: 9, rb: 2, sides: 4, seed: 7 + k, cap: 1, w: 2 }); else { put({ a: at(hd, hF, k * 22, 22, -14), b: at(hd, hF, k * 48, 84, -62), ra: 14, rb: 3, sides: 4, seed: 7 + k, cap: 1, w: 2.2, col: C.trim }); }
  // mane or crest: shards along the neck and the back
  for (let i = 0; i < (horse ? 6 : 7); i++) { const u = i / (horse ? 5 : 6), r = horse ? mix3(at(nt, hF, 0, 18, -26), P(0, 62, half - 58), u) : P(0, 56 - Math.abs(u - 0.3) * 20, lp(half + 6, -half * 0.9, u)), sw = Math.sin(t * 2.4 - i * 0.7) * (4 + 8 * loco), hgt = horse ? 46 : lp(66, 34, u); put({ a: r, b: add(r, at([0, 0, 0], F, sw, hgt * 0.72, -hgt * (0.7 + 0.5 * run))), ra: 13, rb: 2.4, sides: 4, seed: 30 + i, cap: 1, w: 2, col: i % 2 ? C.trim : C.accent }); }
  let tp = P(0, 18, -half - 8); for (let i = 0; i < 4; i++) { const q = add(tp, at([0, 0, 0], turn(F, Math.sin(t * 2 - i * 0.8) * 16, 0), 0, horse ? lp(-6, -46, i / 3) : lp(20, 8, i / 3), -lp(40, horse ? 14 : 34, i / 3))); put({ a: tp, b: q, ra: lp(15, 9, i / 3), rb: lp(12, i === 3 ? 2 : 7, i / 3), sides: 5, seed: 50 + i, col: i % 2 ? C.dark : C.outfit, w: 2.2 }); tp = q; }
  const joints: V3[] = [P(0, 0, -half * 0.5), P(0, 10, half * 0.6), nt];
  [[-1, -1, 0], [1, -1, 0.5], [-1, 1, 0.5], [1, 1, 0]].forEach(([sx, sz, p0], i) => {
    const u = ((ph + p0 * lp(1, 0.55, run) + (sz > 0 ? 0.08 : 0)) % 1 + 1) % 1, st = lp(0.62, 0.42, run), am = lp(70, 128, run), zz = loco * (u < st ? lp(am, -am, u / st) : lp(-am, am, (k => k * k * (3 - 2 * k))((u - st) / (1 - st)))), yy = loco * (u < st ? 0 : Math.sin((u - st) / (1 - st) * Math.PI) * lp(36, 92, run));
    const hip = P(sx * (horse ? 34 : 40), -16, sz * (half - 26)), len0 = H - 8, up: V3 = [hip[0] + sx * 4, 14 + yy + pose.lift, hip[2] + zz + (sz < 0 ? -10 : 6)], flat = P(sx * 26 + (sx < 0 ? 16 : 0), -H * 0.66, sz * (half - 26) + (sx > 0 ? 52 : -8)), foot: V3 = dn ? mix3(up, [flat[0], Math.max(14, flat[1]), flat[2]], dn) : up, b = bend(hip, foot, len0 * 0.51, len0 * 0.49, at([0, 0, 0], F, 0, 0, sz < 0 ? -1 : 1)); joints.push(hip, b.mid);
    put({ a: hip, b: b.mid, ra: horse ? 30 : 36, rb: horse ? 14 : 18, seed: 60 + i, col: i % 2 ? C.outfit : shade(C.outfit, -0.06) }); put({ a: b.mid, b: b.end, ra: horse ? 13 : 17, rb: horse ? 9 : 13, seed: 70 + i, col: C.dark }); put({ a: mad(b.end, [0, 1, 0], 6), b: dn > 0.5 ? add(b.end, at([0, 0, 0], F, 0, -13, 18)) : add(b.end, [0, -13, horse ? 5 : 24]), ra: horse ? 13 : 16, rb: horse ? 16 : 12, seed: 80 + i, col: horse ? C.metal : C.trim, sides: 5, w: 2.3 });
  });
  const gl = joints.map((p, i) => { const q = view.p(p); return pen.glow(q.x, q.y, 40, 0.34 + 0.1 * Math.sin(t * 2 + i)); }).join(''), sad = horse ? saddle(pen, view, P, C) : '', E = eyesOn(pen, view, at(hd, hF, 0, 0, 0), hF, horse ? 19 : 20, 8, horse ? 34 : 38, C.accent, clamp(pose.eyeOpen, 0, 1.3));
  const m = xy(view.p(at(hd, hF, 0, -20, 80))); return { svg: gl + solids(pen, view, L, t) + sad + E.s, eyes: E.at.length ? E.at : [xy(view.p(hd))], mouth: m, head: xy(view.p(hd)), chest: xy(view.p(P(0, 0, half))), hands: [m, m], tip: m };
}
const saddle = (pen: Pen, view: View, P: (x: number, y: number, z: number) => V3, C: { trim: string; metal: string; dark: string }) => { const q = (a: number, z: number, r = 68): Pt => xy(view.p(P(Math.sin(a * RAD) * r, 2 + Math.cos(a * RAD) * r * 1.02, z))), near = view.v([1, 0, 0]).d >= 0 ? 1 : -1, A = [-50, -20, 10, 45, 80].map(a => a * near); return pen.cel(pen.poly([...A.map(a => q(a, 34)), ...A.slice().reverse().map(a => q(a, -44))]), C.trim, { off: [-8, -6], w: 2.6, flat: true, inner: pen.ln(pen.poly(A.map(a => q(a, 26)), false), 4, pen.lit(C.metal)) + pen.ln(pen.poly(A.map(a => q(a, -36)), false), 4, pen.lit(C.metal)) }); };

/** a singing drone: a bell of glass with a tuning fork for a clapper and one eye that turns round */
export function drone(pen: Pen, view: View, C: { outfit: string; dark: string; trim: string; accent: string; metal: string }, pose: Pose, t: number): BodyOut {
  const c: V3 = [pose.px, 470 + Math.sin(t * 1.9) * 14 + pose.lift, pose.pz], F = turn(ID, pose.hYaw + pose.pYaw, pose.hNod + pose.dz * 14, pose.hTilt + Math.sin(t * 1.3) * 4), P = (x: number, y: number, z: number) => at(c, F, x, y, z), L: Solid[] = [], put = (o: Partial<Solid> & Pick<Solid, 'a' | 'b' | 'ra' | 'rb'>) => L.push({ col: C.outfit, glass: true, sides: 8, ...o });
  put({ a: P(0, 78, 0), b: P(0, 26, 0), ra: 26, rb: 52, seed: 2 }); put({ a: P(0, 24, 0), b: P(0, -46, 0), ra: 55, mid: 62, rb: 86, seed: 3, cap: 0.05 }); put({ a: P(0, 84, 0), b: P(0, 108, 0), ra: 12, rb: 8, col: C.metal, glass: false, seed: 4 });
  for (const k of [-1, 1]) { const w = Math.sin(t * 9 + k) * 8, r = P(k * 50, 34, -8); put({ a: r, b: P(k * 128, 66 + w, -26), ra: 15, rb: 3, sides: 4, seed: 8 + k, col: C.trim, cap: 1 }); put({ a: r, b: P(k * 104, 4 - w, -30), ra: 12, rb: 3, sides: 4, seed: 11 + k, col: C.accent, cap: 1 }); }
  const q = (x: number, y: number): Pt => xy(view.p(P(x, y, 0))), sw = Math.sin(t * 5) * (2 + pose.power * 5), fork = pen.poly([q(0 + sw * 0.2, -40), q(sw * 0.5, -86)], false) + pen.poly([q(-17 + sw, -150), q(-17 + sw, -98), q(sw, -86), q(17 + sw, -98), q(17 + sw, -150)], false), a0 = pose.lookX * 34, ey = (r: number, dz = 0) => ring(0, 0, r, r, 14).map(([x, y]) => { const A = (a0 + x * 0.9) * RAD; return xy(view.p(P(Math.sin(A) * (62 + dz), -2 + y, Math.cos(A) * (62 + dz)))); }), vis = view.v(at([0, 0, 0], F, Math.sin(a0 * RAD), 0, Math.cos(a0 * RAD))).d > 0, e0 = ey(2)[0];
  const eye = vis ? pen.cel(smoothPath(ey(25), true, 0.9), C.metal, { off: [-4, -4], w: 2.4 }) + pen.fl(smoothPath(ey(18, 2), true, 0.9), '#0c0914') + pen.fl(smoothPath(ey(12, 3), true, 0.9), C.accent) + pen.fl(smoothPath(ey(5, 4), true, 0.9), '#ffffff') + pen.glow(e0[0], e0[1], 46, 0.6 + 0.3 * pose.power) : '';
  const tip = q(sw, -150); return { svg: pen.glow(q(0, -110)[0], q(0, -110)[1], 90, 0.35 + pose.power * 0.5) + pen.ln(fork, 13, INK) + pen.ln(fork, 8.4, pen.lit('#f2c65a')) + solids(pen, view, L, t) + eye, eyes: [e0], mouth: tip, head: xy(view.p(c)), chest: xy(view.p(c)), hands: [tip, tip], tip };
}
