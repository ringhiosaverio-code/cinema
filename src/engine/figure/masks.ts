import { clamp, mix, shade } from '../core/math';
import { INK, lp, Pen } from '../character/pen';
import { f, Pt, smoothPath } from '../character/svg';
import type { CharacterDef, ToonSpec } from '../character/schema';
import type { Pose } from './pose';
import { HeadColors, HeadGeo, mp } from './head';
import { xy } from './space';

type Out = { back: string; front: string; eyes: Pt[] };
const outline = (g: HeadGeo, pts: [number, number][], k: number): Pt[] => pts.map(([y, r]) => g.edge(y, k, r, false));

/** the Sovereign: faceted metal face, burning eye slits, ring of spikes, hood and fan collar */
export function crownMask(pen: Pen, g: HeadGeo, def: CharacterDef, C: HeadColors, pose: Pose, t: number): Out {
  const c = def.colors, z = g.hk, m = c.mask, gold = c.gold ?? C.trim, glow = c.eyeGlow ?? C.accent, eyes: Pt[] = [], q = (x: number, y: number, zz: number): Pt => xy(g.p(x, y, zz)), from = Math.abs(g.yaw) > 100;
  const fan = smoothPath([q(-78, -96, -6), q(-104, -44, -22), q(-92, 10, -44), q(-52, 40, -58), q(0, 48, -64), q(52, 40, -58), q(92, 10, -44), q(104, -44, -22), q(78, -96, -6), q(0, -84, -34)], true, 0.45), rib = [-0.8, -0.45, 0.45, 0.8].map(k => { const a = q(k * 42, -70, -30), b = q(k * 108, 30 - Math.abs(k) * 36, -48); return pen.ln(pen.poly([a, b], false), 2.4, pen.held(c.collar ?? c.cloak), 0.8); }).join('');
  const collar = pen.cel(fan, c.collar ?? c.cloak, { off: [-14, -7], w: 3, inner: rib + pen.ln(smoothPath([q(-104, -44, -22), q(-92, 10, -44), q(-52, 40, -58), q(0, 48, -64), q(52, 40, -58), q(92, 10, -44), q(104, -44, -22)], false, 0.45), 7, pen.lit(gold)) });
  const hoodPts = (k: number) => outline(g, [[-64, 1.5], [-40, 1.34], [-14, 1.24], [16, 1.22], [40, 1.2], [56, 1.16]], k), hood = pen.cel(smoothPath([...hoodPts(1), q(0, 76, -10), ...hoodPts(-1).reverse()], true, 0.6), c.cloakDark ?? shade(c.cloak, -0.4), { off: [-10, -8], w: 2.8 });
  const spike = (a: number) => { const b0 = g.P(a - 13, 40, 1.17), b1 = g.P(a + 13, 40, 1.17), big = Math.abs(((a + 540) % 360) - 180) < 5, s = g.S(a, 40, 1.24), tp = q(s[0] * 1.1, 40 + (big ? 74 : Math.abs(((a + 540) % 360) - 180) < 40 ? 54 : 44), s[2] * 1.1); return pen.cel(pen.poly([b0, tp, b1]), gold, { off: [-5, -3], w: 2.3, flat: true, inner: pen.fl(pen.poly([[lp(b0[0], b1[0], 0.5), lp(b0[1], b1[1], 0.5)], tp, pen.light.side < 0 ? b1 : b0]), pen.sh(gold), 0.7) }); };
  const as = Array.from({ length: 12 }, (_, i) => i * 30), backS = as.filter(a => g.vis(a) <= 0.02).map(spike).join(''), frontS = as.filter(a => g.vis(a) > 0.02).sort((a, b) => g.vis(a) - g.vis(b)).map(spike).join('');
  const bandA = Array.from({ length: 9 }, (_, i) => lp(-90, 90, i / 8) - g.yaw), bnd = pen.cel(smoothPath([...bandA.map(a => g.P(a, 43, 1.18)), ...bandA.slice().reverse().map(a => g.P(a, 25 - 5 * Math.max(0, Math.cos(a * Math.PI / 180)), 1.15))], true, 0.6), gold, { off: [-7, -4], w: 2.5 });
  if (from) return { back: '', front: hood + frontS + bnd + collar, eyes };
  const op = pose.mouthOpen, E = (k: number) => outline(g, [[36, 1.08], [12, 1.07], [-8, 1.09], [-22, 1.06], [-40, 1.04]], k), jaw = xy(g.ridge(-60)), face = pen.poly([...E(1), g.edge(-54, 1, 1.1, false), [jaw[0], jaw[1] + 7 * z], g.edge(-54, -1, 1.1, false), ...E(-1).reverse()]);
  const R = (y: number, n = 0): Pt => { const e = g.ridge(y, 0.9); return [e.x, e.y + n]; }, P = (a: number, y: number) => g.P(a, y, 1.05), L = pen.light.side, plane = (k: number, col: string, o: number) => pen.fl(pen.poly([R(28), P(k * 40, 26), P(k * 62, -4), P(k * 44, -30), P(k * 20, -54), R(-56)]), col, o);
  let s = pen.cel(face, m, { off: [-9, -6], w: 2.8, inner: plane(-L, pen.sh(m), 0.55) + plane(L, '#ffffff', 0.1) + pen.fl(pen.poly([P(L * 26, 24), P(L * 50, 18), P(L * 56, 0), P(L * 30, 8)]), '#fff', 0.35) + [-1, 1].map(k => pen.ln(pen.poly([P(k * 66, -14), P(k * 40, -34), P(k * 22, -58)], false), 2, pen.held(m)) + pen.ln(pen.poly([P(k * 62, 24), P(k * 48, 14), P(k * 22, 17)], false), 1.6, pen.held(m), 0.7)).join('') });
  const bt = -pose.browTilt * 3, eo = clamp(pose.eyeOpen, 0, 1.25), pul = 0.86 + 0.14 * Math.sin(t * 5);
  for (const k of [-1, 1]) {
    if (g.vis(k * 26) < 0.08) continue; const pl = g.plane(k * 26, -2), i = -k, M = (u: number, v: number) => pl(u * i, v); const o = M(0, -2); eyes.push(o);
    s += pen.fl(mp(M, `M-17 6L15 ${f(-3 - bt * 0.4)}L14 -10L-6 -11L-15 -3Z`), '#08050e');
    if (eo > 0.05) s += pen.fl(mp(M, `M-13 ${f(3.4 * eo)}L12 ${f(-4.6 + 1 * eo)}L11 -8.4L-5 -9L-12 -2Z`), glow, clamp(eo) * pul) + pen.fl(mp(M, `M${f(-4 + pose.lookX * i * 4)} ${f(-0.8)}L${f(6 + pose.lookX * i * 4)} -4L${f(5 + pose.lookX * i * 4)} -7L${f(-3 + pose.lookX * i * 4)} -6.6Z`), '#ffffff', clamp(eo) * 0.95) + pen.glow(o[0], o[1], 30 * z, 0.42 * clamp(eo) * pul);
    s += pen.cel(mp(M, `M-20 ${f(11 - bt * 0.5)}L-4 ${f(9 + bt * 0.2)}L18 ${f(1 + bt)}L18 ${f(-5 + bt)}L-3 ${f(2 + bt * 0.2)}L-19 ${f(4 - bt * 0.5)}Z`), shade(m, 0.1), { off: [-4, -3], w: 2.1, flat: true });
  }
  s += pen.cel(pen.poly([R(8), R(-26), [R(-31)[0], R(-31)[1]], P(L * 9, -30), P(L * 5, -6)]), mix(m, '#ffffff', 0.08), { off: [-3, 0], w: 1.9, flat: true });
  // articulated jaw with a glowing grille
  const jd = op * 7 * z, dn = (p: Pt, k = 1): Pt => [p[0] - g.up[0] * jd * k, p[1] - g.up[1] * jd * k], ga = [-26, -13, 0, 13, 26], up = ga.map(a => a ? P(a, -38) : R(-38)), lo = ga.map(a => dn(a ? P(a, -45) : R(-45))), lum = clamp(0.18 + op * 1.1 + pose.power * 0.2);
  s += pen.fl(pen.poly([...up, ...lo.slice().reverse()]), mix('#0a0612', glow, lum)) + up.map((p, i) => pen.ln(pen.poly([p, lo[i]], false), 2, INK)).join('') + (op > 0.1 ? pen.glow(up[2][0], (up[2][1] + lo[2][1]) / 2, 34 * z, op * 0.6) : '');
  s += pen.cel(pen.poly([...lo, dn(P(19, -56)), dn([jaw[0], jaw[1] + 7 * z]), dn(P(-19, -56))]), shade(m, -0.06), { off: [-5, -4], w: 2.3, flat: true });
  const gem = g.P(0, 36, 1.22); return { back: collar + hood + backS, front: s + frontS + bnd + (g.vis(0) > 0.1 ? pen.cel(pen.poly([[gem[0], gem[1] - 11 * z], [gem[0] + 7 * z * g.vis(0), gem[1]], [gem[0], gem[1] + 11 * z], [gem[0] - 7 * z * g.vis(0), gem[1]]]), glow, { off: [-2, -2], w: 1.9, flat: true }) : ''), eyes };
}

/** the Mutes: blank porcelain face, stitched mouth, the Sovereign's note glowing on the forehead */
export function muteHead(pen: Pen, g: HeadGeo, S: ToonSpec, C: HeadColors, pose: Pose, t: number): Out {
  const ivory = C.skin, z = g.hk, hoodC = S.hat?.color ?? C.outfit, from = Math.abs(g.yaw) > 98, q = (x: number, y: number, zz: number): Pt => xy(g.p(x, y, zz)), hp = (k: number, r = 1.24) => outline(g, [[-66, r + 0.3], [-46, r + 0.1], [-18, r], [14, r], [40, r], [55, r - 0.04]], k);
  const hoodD = smoothPath([...hp(1), q(0, 78, -14), ...hp(-1).reverse(), q(0, -76, -10)], true, 0.6); if (from) return { back: '', front: pen.cel(hoodD, hoodC, { off: [-10, -7], w: 2.8, inner: pen.ln(smoothPath([q(0, 76, -20), q(0, 30, -66), q(0, -50, -66)], false, 0.7), 2, pen.held(hoodC)) }), eyes: [] };
  const ys = [44, 26, 6, -14, -32, -46, -56], face = smoothPath([xy(g.p(0, 52, 26)), ...ys.map(y => g.edge(y, 1, 1.01, false)), xy(g.ridge(-60)), ...ys.map(y => g.edge(y, -1, 1.01, false)).reverse()], true, 0.6), m0 = g.plane(0, 26), mm = g.wrap(-40), ink = pen.held(ivory), pw = 0.55 + 0.45 * clamp(pose.power) + 0.12 * Math.sin(t * 7), eyes: Pt[] = [];
  let ft = ''; for (const k of [-1, 1]) if (g.vis(k * 27) > 0.12) { const e = g.plane(k * 27, -6); eyes.push(e(0, 0)); ft += pen.fl(mp(e, `M${-k * 12} -2Q0 4 ${k * 12} 1Q0 -6 ${-k * 12} -2Z`), '#2a1c3a') + pen.fl(mp(e, `M${-k * 9} -1.6Q0 1.6 ${k * 9} 0Q0 -3.6 ${-k * 9} -1.6Z`), C.accent, clamp(0.35 + pose.power * 0.65)); }
  if (g.vis(0) > 0.05) { const nt = g.ridge(-22, 0.5), n0 = g.ridge(2, 0.5), nb = g.P(10, -28); ft += pen.fl(pen.poly([xy(n0), xy(nt), nb]), pen.sh(ivory), 0.55) + pen.ln(mp(mm, 'M-15 0Q0 -2 15 0'), 2, ink) + [-11, -5.5, 0, 5.5, 11].map(u => pen.ln(mp(mm, `M${u} 4.5L${u} -4.5`), 1.9, ink)).join('') + pen.ln(mp(m0, 'M0 -13L0 -2M-6 11L-6 3Q-6 -2 0 -2Q6 -2 6 3L6 11'), 4.6, C.accent, 0.4 * pw) + pen.ln(mp(m0, 'M0 -13L0 -2M-6 11L-6 3Q-6 -2 0 -2Q6 -2 6 3L6 11'), 2.2, mix(C.accent, '#ffffff', 0.4), clamp(pw)); const c = m0(0, 2); ft += pen.glow(c[0], c[1], 34 * z, 0.35 * pw); }
  const lip = [[-60, 1.2], [-40, 1.12], [-14, 1.08], [14, 1.08], [38, 1.08]] as [number, number][], rimR = outline(g, lip, 1), rimL = outline(g, lip, -1), top = g.p(0, 60, 30), hoodF = 'M' + [...hp(1), q(0, 78, -14), ...hp(-1).reverse()].map(p => `${f(p[0])} ${f(p[1])}`).join('L') + 'L' + [...rimL, [top.x, top.y] as Pt, ...rimR.slice().reverse()].map(p => `${f(p[0])} ${f(p[1])}`).join('L') + 'Z';
  const shadow = `<path d="${face}" fill="none" stroke="${pen.sh(ivory)}" stroke-width="${f(16 * z)}" opacity=".75" transform="translate(0 ${f(-4 * z)})"/>`;
  return { back: pen.cel(hoodD, shade(hoodC, -0.35), { off: [0, -8], w: 2.8, flat: true }), front: pen.cel(face, ivory, { off: [-10, -4], w: 2.4, inner: shadow }) + ft + pen.cel(hoodF, hoodC, { off: [-9, -6], w: 2.6 }) + pen.ln(smoothPath([...rimR, [top.x, top.y], ...rimL.slice().reverse()], false, 0.55), 5, pen.lit(C.trim)), eyes };
}
