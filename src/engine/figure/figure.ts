import { clamp, hash, mix, noise, shade, TAU } from '../core/math';
import { DAYLIGHT, INK, Light, lp, lpt, Pen } from '../character/pen';
import { f, Pt, smoothPath } from '../character/svg';
import { CharacterDef, PropKind, resolveToon, ToonSpec } from '../character/schema';
import type { Pose } from './pose';
import { add, at, bend, cross, dot, Frame, hull, ID, len, mad, mix3, mulS, norm, P2, RAD, ring, rotate, sub, turn, V3, View, xy } from './space';
import { drawFace, ears, Hair, HeadColors, HeadGeo, mp } from './head';
import { bones, Dims, dims } from './skeleton';
import { crownMask, muteHead } from './masks';
import { drawHand } from './hands';
import { drawProp } from './props';
import { auraOf, bellCollar, brokenRing, cometTail, fleece, kiteSails, lightCables, moss, motes, motif, shoulderLamp, singerHead, visorHead } from './gear';
import { BodyOut, drone, giant, quadruped } from './solid';

/** how the stage looks at the figure */
export interface Look { yaw: number; pitch?: number; persp?: number; /** height of the vanishing axis above the ground, rig px */ hub?: number; light?: Light; lw?: number; /** object in the right hand instead of the usual one */ item?: PropKind }
interface Ring { o: V3; F: Frame; a: number; b: number; z: number; y: number }
export interface Colors extends HeadColors { bootTop: string }

/**
 * FIGURE – a drawn character on a three-dimensional skeleton. The pose moves joints in space; every part is then projected
 * from the real point of view and inked as one continuous shape, so a figure can turn round, run, reach towards the
 * camera and fight without ever becoming a flat cut-out. render(pose, t, look) is a pure function.
 */
export class Figure {
  svg: SVGSVGElement;
  /** screen anchors (rig px) refreshed by render(): eyes, mouth, chest, hands [left, right], tip of the held object */
  anchors: { eyes: Pt[]; mouth: Pt; head: Pt; chest: Pt; hands: [Pt, Pt]; tip: Pt } = { eyes: [], mouth: [200, 160], head: [200, 130], chest: [200, 250], hands: [[260, 400], [140, 400]], tip: [140, 300] };
  readonly S: ToonSpec; readonly pen = new Pen(); private g: SVGGElement; private defs: SVGDefsElement; private view = new View(); private hair: Hair; private lightKey = ''; private legJoin = '';
  private B: Dims;

  constructor(public def: CharacterDef, opts: { title?: string } = {}) {
    const S = this.S = resolveToon(def); this.B = dims(def, S);
    this.hair = new Hair(S);
    this.svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    this.svg.setAttribute('viewBox', '0 0 400 800'); this.svg.setAttribute('xmlns', 'http://www.w3.org/2000/svg'); this.svg.setAttribute('role', 'img'); this.svg.setAttribute('aria-label', opts.title ?? def.name); this.svg.style.overflow = 'visible';
    this.svg.innerHTML = '<defs></defs><g></g>'; this.defs = this.svg.querySelector('defs')!; this.g = this.svg.querySelector('g')!;
  }

  render(pose: Pose, t: number, look: Look = { yaw: 24 }) {
    const { def, S, B, pen, view } = this, c = def.colors, m = def.motion, L = def.look;
    pen.n = 0; pen.lw = look.lw ?? 1; pen.light = look.light ?? DAYLIGHT;
    const accent = c.accent ?? c.energy ?? '#fff', lk = JSON.stringify(pen.light) + accent; if (lk !== this.lightKey) { this.lightKey = lk; this.defs.innerHTML = pen.defs(accent); }
    const C: Colors = { outfit: c.outfit, dark: c.outfitDark, trim: c.trim, accent, boot: c.boot, bootTop: shade(c.boot, 0.1), skin: c.skin, hair: c.hair, metal: S.metal ?? c.outfit };
    const outfit = L?.outfit ?? 'tunic', breath = Math.sin(t * TAU * (m.breathRate || 0.25)) * (1 + pose.breath * 2.4), fem = !!S.fem, kid = !!S.kid, big = B.sw > 84;

    // ================================================================ skeleton
    const Q0 = bones(pose, B, S, breath), { loco, sway, ph, pel, P, W, K, H, waist, neck, head, up, arms } = Q0, run = pose.run, Y = (y: number) => y - B.waistY, hk = S.hk, gait = (u0: number) => {
      const u = u0 - Math.floor(u0), wS = (() => { const st = 0.6; if (u < st) return [lp(104, -110, u / st), 0, lp(-20, 30, Math.pow(u / st, 1.6))]; const k = (u - st) / (1 - st); return [lp(-110, 104, k * k * (3 - 2 * k)), Math.sin(k * Math.PI) * 34, lp(54, -22, k)]; })();
      const rS = (() => { const st = 0.34; if (u < st) return [lp(118, -168, u / st), 0, lp(-12, 34, u / st)]; const k = (u - st) / (1 - st), z = k < 0.42 ? lp(-168, -96, k / 0.42) : lp(-96, 132, Math.pow((k - 0.42) / 0.58, 0.9)); return [z, Math.sin(Math.min(1, k * 1.04) * Math.PI) * 138 + 26 * Math.sin(k * Math.PI * 2), k < 0.5 ? lp(66, 74, k * 2) : lp(74, -16, k * 2 - 1)]; })();
      return [0, 1, 2].map(i => lp(wS[i], rS[i], clamp(run)));
    };
    view.root = Q0.root;
    view.set(look.yaw, look.pitch ?? 0, look.persp ?? 0.00035, look.hub ?? 380); if (S.body) return this.solidBody(S.body === 'drone' ? drone(pen, view, C, pose, t) : quadruped(pen, view, S, C, pose, t)); const pr = (v: V3) => view.p(v), PT = (v: V3) => xy(view.p(v));
    const ty = ((look.yaw + pose.turn + 540) % 360) - 180;      // facing of the body relative to the viewer

    // torso rings, bottom to top
    const q = 1 + breath * 0.008, rg = (y: number, a: number, b: number, z: number, F: Frame, o: V3, y0: number): Ring => ({ o: at(o, F, 0, y - y0, 0), F, a, b, z, y });
    const R: Ring[] = [rg(B.hipY - 34, B.hw * 0.9, B.hw * 0.68, -1, P, pel, B.hipY), rg(B.hipY + 6, B.hw, B.hw * 0.75, -3, P, pel, B.hipY), rg(B.waistY, B.ww, B.ww * 0.76, 1, W, waist, B.waistY), rg(lp(B.waistY, B.chestY, 0.5), lp(B.ww, B.cw, 0.62), lp(B.ww, B.cw, 0.6) * 0.72, 2, K, waist, B.waistY),
      rg(B.chestY, B.cw * q, B.cw * (fem ? 0.76 : 0.7) * q, fem ? 7 : 4, K, waist, B.waistY), rg(B.shY - 16, B.sw * 0.9, B.cw * 0.6 * q, 1, K, waist, B.waistY), rg(B.shY + 7 + up * 0.6, B.sw * 0.7, B.cw * 0.45, -3, K, waist, B.waistY), rg(B.shY + 23 + up * 0.3, B.nw * 1.4, B.nw * 1.35, -4, K, waist, B.waistY)];
    /** point of the body surface: angle from the front (deg, + = its left), height in the standing model */
    const rp = (r: Ring, a: number, k = 1): V3 => at(r.o, r.F, r.a * k * Math.sin(a * RAD), 0, r.z + r.b * k * Math.cos(a * RAD));
    const T3 = (a: number, y: number, k = 1): V3 => { let i = 1; while (i < R.length - 1 && R[i].y < y) i++; const r = R[i - 1], s = R[i]; return mix3(rp(r, a, k), rp(s, a, k), (y - r.y) / (s.y - r.y)); };
    /** same, clamped to the visible side of the body (screen angle u: -90 left edge .. 90 right edge when `u` flag) */
    const cl = (a: number) => { const b = ((a + ty + 540) % 360) - 180; return Math.abs(b) <= 90 ? a : (b > 0 ? 90 : -90) - ty; };
    const T = (a: number, y: number, k = 1): Pt => PT(T3(cl(a), y, k)), see = (a: number) => Math.cos((a + ty) * RAD);
    const edge = (r: Ring, k: number, g = 1): Pt => { const c0 = pr(at(r.o, r.F, 0, 0, r.z)), X = view.v(r.F.x), Z = view.v(r.F.z), Up = view.v(r.F.y), l = Math.hypot(Up.x, Up.y) || 1; let n: Pt = [-Up.y / l, Up.x / l]; if (n[0] < 0) n = [-n[0], -n[1]]; const a = r.a * g * c0.s, b = r.b * g * c0.s, An = (X.x * n[0] + X.y * n[1]) * a, Bn = (Z.x * n[0] + Z.y * n[1]) * b, s = Math.hypot(An, Bn) || 1; return [c0.x + k * (X.x * a * An + Z.x * b * Bn) / s, c0.y + k * (X.y * a * An + Z.y * b * Bn) / s]; };

    // legs
    const legs = [1, -1].map(s => {
      const l = s > 0, G = gait(ph + (l ? 0 : 0.5)), fx = l ? pose.flx : pose.frx, fy = l ? pose.fly : pose.fry, fz = l ? pose.flz : pose.frz, fp = l ? pose.flp : pose.frp, fo = l ? pose.flo : pose.fro, kn = l ? pose.flk : pose.frk;
      const X = s * lp(fx, 13 - run * 6, loco), yy = lp(fy, G[1], loco), zz = lp(fz, G[0], loco), pit = lp(fp, G[2], loco), out = lp(fo, 6, loco), hip = at(pel, P, s * B.hw * 0.5, -2, 0);
      const heel = Math.sin(clamp(pit, 0, 80) * RAD) * 26, an: V3 = [X, 15 + yy + pose.lift + heel, zz], pole = at([0, 0, 0], turn(P, s * (out * 0.7 + kn), 0), 0, 0.12, 1), b = bend(hip, an, B.ul, B.ll, pole);
      const F = turn(turn(ID, s * out + pose.pYaw * 0.4, 0), 0, pit); return { s, hip, kn: b.mid, an: b.end, F };
    });

    if (S.matter) return this.solidBody(giant(pen, view, Q0, B, S, C, legs, pose, t));

    // ================================================================ drawing helpers bound to this frame
    const chestD = pr(at(waist, K, 0, Y(B.chestY), 0)).d, tube = (a: V3, b: V3, c2: V3, w: [number, number, number, number, number], from = 0, to = 1, caps = true) => this.tube(pr(a), pr(b), pr(c2), w, from, to, caps);
    const poly = (p: Pt[], close = true) => pen.poly(p, close), line = (l: [number, number][], k = 1) => { const o: Pt[] = []; for (const [a, y] of l) o.push(T(a, y, k)); return o; };
    /** line drawn on the body, only where the surface faces the viewer */
    const seam = (l: [number, number][], w = 2, col = '', op = 1, soft = 0.7) => { const vis = l.filter(([a]) => see(a) > -0.02); return vis.length < 2 ? '' : pen.ln(smoothPath(vis.map(([a, y]) => T(a, y)), false, soft), w, col || INK, op); };
    const wrapP = (y0: number, y1: number, col: string, k = 1.02) => { const a = [-90, -60, -30, 0, 30, 60, 90].map(q => q - ty); return pen.fl(poly([...a.map(q => T(q, y0, k)), ...a.slice().reverse().map(q => T(q, y1, k))]), pen.lit(col)); };
    const patch = (l: [number, number][], col: string, op = 1) => pen.fl(poly(line(l)), pen.lit(col), op);
    /** cloth hanging around the body between two angles, from height y0 to a hem; clipped to the side that faces the viewer */
    const hemR = (y: number, flare: number, trail: number): { c: V3; a: number; b: number } => {
      const ks = legs.map(g => { const h = clamp((B.hipY - y) / (B.hipY - 14)), kk = 0.515; return h < kk ? mix3(g.hip, g.kn, h / kk) : mix3(g.kn, g.an, (h - kk) / (1 - kk)); }), cx = (ks[0][0] + ks[1][0]) / 2, cz = (ks[0][2] + ks[1][2]) / 2, k = clamp((B.waistY - y) / 300);
      const hx = Math.max(Math.abs(ks[0][0] - cx), Math.abs(ks[1][0] - cx)) * (flare < 5 ? 0.6 : 1), hz = Math.max(Math.abs(ks[0][2] - cz), Math.abs(ks[1][2] - cz)), low = Math.min(ks[0][1], ks[1][1]);
      return { c: [lp(pel[0], cx, 0.7) - pose.dx * trail * k, Math.max(y + Math.min(0, (pel[1] - B.hipY) * 0.8) + pose.lift * 0.85 + pose.dy * -trail * 0.3 * k, lp(y, low, 0.2) * 0 + 8), lp(pel[2], cz, 0.55) - pose.dz * trail * k - 4], a: B.hw * 0.72 + hx * 0.9 + flare, b: B.hw * 0.62 + hz * 0.8 + flare * 0.7 };
    };
    interface Cloth { y0: number; y1: number; flare: number; from: number; to: number; col: string; hem?: string; trail?: number; line?: number; k0?: number; folds?: number; mid?: number }
    const cloth = (o: Cloth, inside = false): string => {
      const h = hemR(o.y1, o.flare, o.trail ?? 26), wind = pose.wind, r1 = R[1], N = 25, v0 = inside ? 90 - ty : -90 - ty, segs: number[][] = []; let cur: number[] = [];
      const isIn = (a: number) => { const n = ((a - o.from) % 360 + 360) % 360; return n <= o.to - o.from + 1e-6; };
      const as: number[] = []; for (let i = 0; i <= N; i++) as.push(v0 + 180 * i / N); for (const b of [o.from, o.to]) { for (const m of [-360, 0, 360]) { const a = b + m; if (a > v0 + 0.5 && a < v0 + 179.5) as.push(a); } } as.sort((a, b) => a - b);
      for (const a of as) { if (isIn(a)) cur.push(a); else if (cur.length) { segs.push(cur); cur = []; } } if (cur.length) segs.push(cur);
      const hemP = (a: number): V3 => { const wob = Math.sin(a * 0.105 + 1.3) * 5 + Math.sin(t * 2.6 + a * 0.05) * (1.5 + 5 * wind), k = 1 + wob / 90; return [h.c[0] + h.a * k * Math.sin(a * RAD), h.c[1] + Math.sin(a * 0.16 + 0.6) * 4 + Math.sin(t * 2.1 + a * 0.08) * 3 * wind, h.c[2] + h.b * k * Math.cos(a * RAD)]; };
      const midP = (a: number): V3 => { const p = mix3(rp(r1, a, 1.09), hemP(a), o.mid ?? 0.12); return p; }, topP = (a: number): V3 => T3(a, o.y0, o.k0 ?? 1.04);
      return segs.filter(s => s.length > 1).map(sg => {
        const s = sg, a0 = s[0], a1 = s[s.length - 1], H1 = s.map(a => PT(hemP(a))), T1 = s.map(a => PT(topP(a))), e = (a: number): Pt[] => [PT(midP(a))], q2 = (a: number, b: Pt, c3: Pt) => { const M = e(a)[0]; return `Q${f(M[0] * 1.0)} ${f(M[1])} ${f(c3[0])} ${f(c3[1])}`; };
        const d = 'M' + T1.map(p => `${f(p[0])} ${f(p[1])}`).join('L') + q2(a1, T1[T1.length - 1], H1[H1.length - 1]) + smoothPath(H1.slice().reverse(), false, 0.7).replace(/^M[^C]*/, '') + q2(a0, H1[0], T1[0]) + 'Z';
        if (inside) return pen.cel(d, o.col, { off: [0, -8], w: o.line ?? 2.6, flat: true });
        let inn = ''; const nf = o.folds ?? 5; for (let i = 0; i < nf; i++) { const a = lp(a0, a1, (i + 0.55 + (hash(i * 3.3 + o.y1) - 0.5) * 0.5) / nf), h0 = PT(hemP(a - 3.4)), h1 = PT(hemP(a + 4.4)), md = PT(midP(a)), sk = 0.25 + hash(i + o.flare) * 0.35, st = lpt(md, PT(hemP(a)), sk); inn += pen.fl(`M${f(st[0])} ${f(st[1])}Q${f(lp(st[0], h0[0], 0.6))} ${f(lp(st[1], h0[1], 0.55))} ${f(h0[0])} ${f(h0[1] + 6)}L${f(h1[0])} ${f(h1[1] + 6)}Q${f(lp(st[0], h1[0], 0.45))} ${f(lp(st[1], h1[1], 0.5))} ${f(st[0])} ${f(st[1])}Z`, pen.sh(o.col), 0.62) + pen.ln(`M${f(st[0])} ${f(st[1])}Q${f(lp(st[0], h1[0], 0.45))} ${f(lp(st[1], h1[1], 0.5))} ${f(h1[0])} ${f(h1[1])}`, 1.4, pen.held(o.col), 0.75); }
        if (S.pattern) { const pc = S.patternCol ?? C.trim, big2 = S.pattern === 'patches'; let i = 0; for (let k = big2 ? 0.3 : 0.12; k < 0.97; k += big2 ? 0.27 : 0.13) for (let a = a0 + (i % 2 ? 6 : 13); a < a1 - 5; a += big2 ? 44 : 19) { i++; if (hash(i * 4.1 + o.y1) < 0.18) continue; const q = a + (hash(i) - 0.5) * 9, m = midP(q); inn += motif(pen, S.pattern, PT(mix3(mix3(topP(q), m, k), mix3(m, hemP(q), k), k)), i, pc, o.col); } }
        if (o.hem) inn += pen.ln(smoothPath(s.map(a => { const p = hemP(a), b = midP(a); return PT(mix3(p, b, 0.045)); }), false, 0.7), 8, pen.lit(o.hem));
        return pen.cel(d, o.col, { off: [-11, -3], w: o.line ?? 2.8, inner: inn });
      }).join('');
    };

    // ================================================================ parts
    const wear = { ...DEFAULT_WEAR, ...WEAR[outfit] } as Wear, items: { d: number; s: string }[] = []; void items;
    // ---- legs and boots
    const pants = wear.pants === 'outfit' ? C.outfit : wear.pants === 'skin' ? C.skin : mix(C.dark, C.outfit, outfit === 'suit' ? 0.3 : 0.14), bootK = S.boot ?? wear.boot, LW = B.LW;
    const legS = legs.map(g => {
      const depth = pr(mix3(g.kn, g.an, 0.3)).d + pr(g.hip).d, near = depth;
      const wl: [number, number, number, number, number] = wear.loose ? [29 * LW, 28 * LW, 22 * LW, 20 * LW, 15 * LW] : [28 * LW, 25.5 * LW, 17.5 * LW, 17.5 * LW, 10 * LW];
      let o = pen.cel(tube(g.hip, g.kn, g.an, wl), pants, { off: [-8 * LW, -1], inner: this.kneeFolds(pr(g.hip), pr(g.kn), pr(g.an), LW, pants) });
      // foot: three discs (heel, ball, toe) wrapped in one outline
      const sc = (kid ? 0.86 : fem ? 0.88 : big ? 1.12 : 1), dn = g.F.y, fz = g.F.z, F0 = (z: number, y: number) => mad(mad(g.an, fz, z * sc), dn, y * sc), disc = (z: number, y: number, rx: number, ry: number): Pt[] => { const c0 = pr(F0(z, y)); return ring(c0.x, c0.y, rx * sc * c0.s, ry * sc * c0.s, 12); };
      const foot = hull([...disc(-9, -3, 14, 12), ...disc(24, -5, 15, 9.5), ...disc(42, -7, 11, 7), ...disc(0, 8, 13.5, 10)]), sole = hull([...disc(-10, -13, 13.5, 2.6), ...disc(24, -13, 15.5, 2.6), ...disc(43, -13, 11.5, 2.4)]);
      o += pen.cel(smoothPath(sole, true, 0.8), shade(C.boot, -0.35), { w: 2.4, flat: true }) + pen.cel(smoothPath(foot, true, 0.8), C.boot, { off: [-4, -6], w: 2.6, inner: (() => { const a = pr(F0(16, 6)), b = pr(F0(30, -2)); return pen.ln(`M${f(a.x - 8)} ${f(a.y)}Q${f(a.x)} ${f(a.y + 3)} ${f(a.x + 8)} ${f(a.y - 1)}M${f(b.x - 8)} ${f(b.y)}Q${f(b.x)} ${f(b.y + 3)} ${f(b.x + 8)} ${f(b.y - 1)}`, 1.4, pen.held(C.boot), 0.6); })() });
      // shaft
      if (bootK < 0.95) {
        o += pen.cel(tube(g.hip, g.kn, g.an, [28 * LW, 25 * LW, 19.5 * LW, 19.5 * LW, 13.4 * LW], bootK, 1), C.boot, { off: [-7 * LW, 0], w: 2.7 });
        const a = pr(mix3(g.kn, g.an, (bootK - 0.5) * 2)), b = pr(mix3(g.kn, g.an, (bootK - 0.5) * 2 + 0.1)), w = 20.5 * LW * a.s; o += pen.cel(this.band(a, b, w, w * 0.96), wear.cuffTrim ? C.trim : C.bootTop, { off: [-8, 0], w: 2.2, flat: true });
      }
      if (wear.segment) o += this.segments([pr(g.hip), pr(g.kn), pr(g.an)], pr(mix3(g.hip, g.kn, 0.84)), pr(mix3(g.kn, g.an, 0.14)), 20 * LW, pants, C.dark, bootK);
      if (wear.greave) { const a = mix3(g.kn, g.an, 0.02), b = mix3(g.kn, g.an, 0.86), n = pr(g.kn); o += pen.cel(tube(a, mix3(a, b, 0.5), b, [20 * LW, 19 * LW, 16 * LW, 13.6 * LW, 12.6 * LW]), C.metal, { off: [-8, -2], w: 2.6 }) + pen.cel(smoothPath(ring(n.x, n.y, 16.5 * LW * n.s, 17 * LW * n.s, 8), true, 0.8), C.metal, { off: [-6, -6], w: 2.4, inner: pen.fl(smoothPath(ring(n.x - 5, n.y - 6, 5, 4, 6), true, 0.8), '#fff', 0.35) }); }
      return { d: near, s: o };
    }).sort((a, b) => a.d - b.d);

    // ---- arms
    const armS = arms.map(a => {
      const A = B.A, l = a.s > 0, crys = !!L?.crystalArm && !l, col = crys ? C.accent : wear.sleeve === 'dark' ? C.dark : wear.sleeve === 'skin' ? C.skin : C.outfit, Q = [pr(a.sh), pr(a.el), pr(a.wr)], flex = clamp(1 - dot(norm(sub(a.el, a.sh)), a.fd), 0, 1.4);
      const slim: [number, number, number, number, number] = [20 * A, 19.5 * A, 14.4 * A, 15.6 * A, 10 * A], wide: [number, number, number, number, number] = [21 * A, 21 * A, 19 * A, 24 * A, 29 * A], loose: [number, number, number, number, number] = [21.5 * A, 21 * A, 17.5 * A, 17.5 * A, 14 * A];
      const w = wear.sleeves === 'wide' ? wide : wear.sleeves === 'loose' ? loose : slim, hand = drawHand(pen, view, a.wr, a.hd, K, a.s, a.shape, S.glove ? S.glove : crys ? C.accent : wear.glove ? C.boot : C.skin, B.hs, !!S.fem);
      let o = ''; const pw = pose.power, tip = pr(mad(a.wr, a.hd, 24 * B.hs)), hp: Pt = [tip.x, tip.y]; this.anchors.hands[l ? 0 : 1] = hp;
      if (pw > 0.02 && (L?.glow || S.selfLit || outfit === 'sovereign')) o += pen.glow(hp[0], hp[1], 64 + 8 * Math.sin(t * 9 + a.s), clamp(pw));
      const held = look.item ?? S.prop, prop = !l && pose.prop > 0.5 && held ? drawProp(pen, view, held, a.wr, a.hd, a.fd, K, pose.rp, B.hs, C, t) : null; if (prop) { this.anchors.tip = prop.tip; if (prop.behind) o += prop.s; }
      const cut = wear.sleeves === 'wide' ? 0.97 : wear.sleeveTo, handFirst = pr(mad(a.wr, a.hd, 20)).d < Q[2].d - 6; let h2 = hand; if (prop && !prop.behind) h2 = prop.s + hand;
      if (handFirst || wear.sleeves === 'wide') o += h2;
      if (cut < 0.95 && !crys) o += pen.cel(tube(a.sh, a.el, a.wr, slim), C.skin, { off: [-6 * A, -3], w: 2.7, inner: this.muscle(Q, A, big) });
      o += pen.cel(tube(a.sh, a.el, a.wr, w, 0, crys ? 1 : cut), col, { off: [-7 * A, -3], w: 2.8, inner: (crys ? this.crystal(Q, A) : this.elbowFolds(Q, A * (wear.sleeves === 'fit' ? 1 : 1.3), flex, col, cut)) });
      if (wear.segment) o += this.segments(Q, pr(mix3(a.sh, a.el, 0.82)), pr(mix3(a.el, a.wr, 0.18)), w[2], col, C.dark);
      if (wear.sleeves === 'wide') { const p1 = pr(mix3(a.el, a.wr, 0.9)), p2 = pr(mix3(a.el, a.wr, 0.98)); o += pen.ln(poly([this.sideP(Q[1], Q[2], 0.93, 28 * A * p1.s), xy(p2), this.sideP(Q[1], Q[2], 0.93, -28 * A * p1.s)], false), 5, pen.lit(C.trim)); }
      if (!crys && wear.bracer) { const col2 = wear.bracer === 'metal' ? C.metal : wear.bracer === 'boot' ? C.boot : C.dark; o += pen.cel(tube(mix3(a.el, a.wr, 0.2), mix3(a.el, a.wr, 0.6), a.wr, [17 * A, 17 * A, 15.4 * A, 13.6 * A, 12.4 * A], 0, 0.99, false), col2, { off: [-6, -2], w: 2.5, inner: pen.ln(poly([this.sideP(Q[1], Q[2], 0.34, 20 * A), this.sideP(Q[1], Q[2], 0.34, -20 * A)], false), 3.6, pen.lit(C.trim)) + pen.ln(poly([this.sideP(Q[1], Q[2], 0.9, 20 * A), this.sideP(Q[1], Q[2], 0.9, -20 * A)], false), 3, pen.lit(C.trim)) }); }
      if (S.wraps && !crys) { o += pen.cel(tube(mix3(a.el, a.wr, 0.28), mix3(a.el, a.wr, 0.65), a.wr, [15.6 * A, 15.4 * A, 14 * A, 12 * A, 11.4 * A], 0, 1, false), S.wraps, { off: [-5, -2], w: 2.2, inner: [0.36, 0.48, 0.6, 0.72, 0.84].map(k => pen.ln(poly([this.sideP(Q[1], Q[2], k, 18 * A), this.sideP(Q[1], Q[2], k + 0.07, -18 * A)], false), 1.4, pen.held(S.wraps!), 0.8)).join('') }); }
      if (wear.pauldron) o += this.pauldron(a.sh, a.el, K, a.s, A * (wear.pauldron === 'spike' && l ? 1.2 : 1), C, wear.pauldron, view);
      if (S.lamp && l) o += shoulderLamp(pen, view, mad(mad(a.sh, K.y, 25), K.x, 4), K, S.lamp, C.trim, t, pose.power);
      if (!handFirst && wear.sleeves !== 'wide') o += h2;
      if (L?.shield && l && pose.shield > 0.5) o += this.shield(a.el, a.wr, K, C, view);
      if (!wear.pauldron && col === C.outfit) { const j = Q[0], n1 = pr(at(waist, K, a.s * B.sw * 0.6, Y(B.shY - 2) + up, 0)), r1 = 15.4 * A * j.s; o += pen.fl(smoothPath(hull([...ring(j.x, j.y + 1, r1, r1, 10), ...ring(lp(j.x, n1.x, 0.75), lp(j.y, n1.y, 0.75) + 3, r1 * 0.72, r1 * 0.72, 8)]), true, 0.8), pen.lit(col)); }
      if (S.moss) o += moss(pen, pr(mad(mad(a.sh, K.y, 15), K.x, a.s * -3)), 31 * A * 0.8, S.moss, S.flower ?? '#ffd9e6', a.s + 3);
      const mid = pr(mix3(a.el, a.wr, 0.5)).d * 0.65 + Q[1].d * 0.35 - chestD, eyeY = pr(at(head, H, 0, -40 * hk, 0)), high = Q[2].y < eyeY.y + 30 && mid > 14;
      return { d: mid, s: o, front: mid > -7, high };
    });

    // ---- torso
    let pelvis = ''; if (wear.short) { const Rp = R.slice(0, 3), pr2 = Rp.map(r => edge(r, 1, 1.01)), pl2 = Rp.map(r => edge(r, -1, 1.01)); pelvis = pen.cel(smoothPath([...pr2, ...pl2.reverse()], true, 0.6), pants, { off: [-9, -2], w: 2.7 }); const jn = legs.map(g => { const a = pr(g.hip), b = pr(at(pel, P, g.s * B.hw * 0.3, 16, 0)), c2 = pr(mix3(g.hip, g.kn, 0.2)), r1 = 21.5 * LW * a.s; return pen.fl(smoothPath(hull([...ring(a.x, a.y, r1, r1, 10), ...ring(b.x, b.y, r1 * 0.8, r1 * 0.8, 8), ...ring(c2.x, c2.y, r1 * 0.96, r1 * 0.7, 8)]), true, 0.8), pen.lit(pants)); }); pelvis += `<!--p-->`; this.legJoin = jn.join('') + pen.ln(`M${f(PT(at(pel, P, 0, 10, B.hw * 0.6))[0])} ${f(PT(at(pel, P, 0, 10, B.hw * 0.6))[1])}L${f(PT(at(pel, P, 0, -26, B.hw * 0.5))[0])} ${f(PT(at(pel, P, 0, -26, B.hw * 0.5))[1])}`, 1.6, pen.held(pants), Math.cos(ty * RAD) > 0.2 ? 0.8 : 0); } else this.legJoin = '';
    const RT = wear.short ? [rg(B.waistY - 12, B.ww * 1.06, B.ww * 0.82, 0, W, waist, B.waistY), ...R.slice(2)] : R, right = RT.map(r => edge(r, 1)), left = RT.map(r => edge(r, -1)), tor = smoothPath([...right, ...left.slice().reverse()], true, 0.66), H0 = B.hipY, WY = B.waistY, CY = B.chestY, SY = B.shY;
    const ctx: WearCtx = { pen, C, S, T, T3, PT, pr, see, seam, patch, wrapP, poly, line, ty, t, pose, fem, big, kid, H0, WY, CY, SY, c, view, K, B, Lk: L };
    let inner = wear.inner ? wear.inner(ctx) : '';
    // cloth creases at the waist and under the arms
    if (!wear.plate) for (const k of [-1, 1]) { const e0 = edge(R[2], k), e1 = edge(R[3], k), e2 = edge(R[5], k), ic = pen.held(C.outfit); inner += pen.ln(`M${f(e0[0])} ${f(e0[1] - 3)}q${f(-k * 11)} -3 ${f(-k * 19)} 3M${f(e0[0])} ${f(e0[1] + 6)}q${f(-k * 9)} 2 ${f(-k * 14)} 9`, 1.5, ic, 0.75) + pen.ln(`M${f(lp(e1[0], e2[0], 0.6))} ${f(lp(e1[1], e2[1], 0.6))}q${f(-k * 12)} 3 ${f(-k * 20)} 13`, 1.5, ic, 0.6); }
    if (S.pattern && !wear.plate) { let i = 0; const big2 = S.pattern === 'patches'; for (let y = WY + 8; y < SY - 4; y += big2 ? 40 : 22) for (let a = -160 + (i % 2) * 11; a < 180; a += big2 ? 58 : 23) { i++; if (see(a) < 0.18 || Math.abs(a) < 20 || hash(i * 3.7) < 0.25) continue; inner += motif(pen, S.pattern, T(a + (hash(i) - 0.5) * 8, y + (hash(i * 2) - 0.5) * 8), i, S.patternCol ?? C.trim, C.outfit, 0.86); } }
    // chin shadow on the chest
    const ns = pr(neck); inner += `<ellipse cx="${f(ns.x - pen.light.side * 8)}" cy="${f(ns.y + 8)}" rx="${f(B.nw * 2.5)}" ry="${f(kid ? 13 : 19)}" fill="${pen.sh(C.outfit)}" opacity=".75"/>`;
    let torso = pen.cel(tor, C.outfit, { off: [-12, -4], inner }); if (wear.over) torso += wear.over(ctx);
    if (S.harness) torso += [[-50, SY - 2, 34, WY + 6], [50, SY - 2, -34, WY + 6]].map(([a, y, b, z]) => { const l: [number, number][] = [0, 0.25, 0.5, 0.75, 1].map(k => [lp(a, b, k), lp(y, z, k)]); return seam(l, 10, pen.held(S.harness!)) + seam(l, 6.4, pen.lit(S.harness!)); }).join('') + (see(0) > 0.1 ? (() => { const p = T(0, lp(SY, WY, 0.5), 1.02); return pen.cel(smoothPath(ring(p[0], p[1], 9 * Math.max(0.4, see(0)), 9, 8), true, 0.8), C.trim, { off: [-3, -3], w: 2 }); })() : '');
    if (S.bag) { const l: [number, number][] = [0, 0.2, 0.4, 0.6, 0.8, 1].map(k => [lp(58, -66, k), lp(SY + 2, H0 + 26, k)]); torso += seam(l, 9, pen.held(S.bag)) + seam(l, 5.6, pen.lit(S.bag)); }
    this.anchors.chest = T(0, SY - 40);

    // ---- skirts, coat tails, belt
    let lowBack = '', low = ''; for (const s of wear.skirts ?? []) { const o = s(ctx); lowBack += cloth({ ...o, col: o.inside ?? shade(o.col, -0.42), hem: undefined }, true); low += cloth(o); }
    if (wear.straps) low += this.straps(ctx, hemR);
    let belt = ''; if (wear.belt) { const y = WY - 2, vis = [-90, -60, -30, 0, 30, 60, 90].map(a => a - ty), bc = wear.belt === 'trim' ? C.trim : C.boot, up2 = vis.map(a => PT(T3(a, y + 8, 1.05))), dn = vis.map(a => PT(T3(a, y - 9, 1.06))); belt = pen.cel(smoothPath([...up2, ...dn.reverse()], true, 0.6), bc, { off: [-10, -3], w: 2.3, flat: true }); if (see(0) > 0.12) { const m0 = T3(0, y - 0.5, 1.09), v = see(0), p = PT(m0); belt += pen.cel(poly([[p[0] - 10 * v, p[1] - 10], [p[0] + 10 * v, p[1] - 10], [p[0] + 10 * v, p[1] + 10], [p[0] - 10 * v, p[1] + 10]]), wear.belt === 'trim' ? C.accent : C.trim, { off: [-3, -3], w: 2, flat: true }); } if (wear.beltGear) belt += wear.beltGear(ctx); }
    if (S.bag) { const p = pr(T3(-72, H0 + 4, 1.24)), k = Math.max(0.5, Math.abs(Math.cos((-72 + ty) * RAD))); if (see(-72) > -0.55) belt += pen.cel(`M${f(p.x - 26 * k)} ${f(p.y - 18)}L${f(p.x + 26 * k)} ${f(p.y - 18)}Q${f(p.x + 28 * k)} ${f(p.y + 22)} ${f(p.x + 20 * k)} ${f(p.y + 26)}L${f(p.x - 20 * k)} ${f(p.y + 26)}Q${f(p.x - 28 * k)} ${f(p.y + 22)} ${f(p.x - 26 * k)} ${f(p.y - 18)}Z`, S.bag, { off: [-6, -5], w: 2.5, inner: pen.ln(`M${f(p.x - 27 * k)} ${f(p.y + 2)}Q${f(p.x)} ${f(p.y + 14)} ${f(p.x + 27 * k)} ${f(p.y + 2)}`, 2, pen.held(S.bag)) }); }

    // ---- head
    const hg = new HeadGeo(view, head, H, hk, S.jaw, S.nose, pose.mouthOpen * 6), HC: HeadColors = C; let hBack = '', hFront = '', braid = '', cap = '';
    this.anchors.head = PT(head);
    if (S.head === 'mask') { const o = crownMask(pen, hg, def, C, pose, t); hBack = o.back; hFront = o.front; this.anchors.eyes = o.eyes; this.anchors.mouth = xy(hg.ridge(-44)); }
    else if (S.head === 'mute') { const o = muteHead(pen, hg, S, C, pose, t); hBack = o.back; hFront = o.front; this.anchors.eyes = o.eyes; this.anchors.mouth = xy(hg.ridge(-44)); }
    else if (S.head === 'strings' || S.head === 'visor') { const o = (S.head === 'visor' ? visorHead : singerHead)(pen, hg, S, C, pose, t); hBack = o.back; hFront = o.front; this.anchors.eyes = o.eyes; this.anchors.mouth = xy(hg.ridge(-44)); }
    else {
      const hr = this.hair.draw(pen, hg, HC, pose, t), F = drawFace(pen, hg, S, HC, pose, t, m.blinkEvery, hr.shadow), E = hr.ears ? ears(pen, hg, C.skin) : { far: '', near: '' }, behind = Math.abs(hg.yaw) > 105;
      hBack = hr.back; hFront = behind ? F.base + E.far + hr.cap + hr.front + E.near : E.far + F.base + F.feats + hr.cap + hr.front + E.near; braid = this.hair.over;
      this.anchors.eyes = F.eyes; this.anchors.mouth = F.mouth; if (S.goggles) cap += this.goggles(hg, C); if (S.hat) cap += this.hat(hg, C, S.hat);
    }
    // ---- neck and collar
    const n0 = pr(at(waist, K, 0, Y(SY + 17), 0)), n1 = pr(hg.p(0, 0, 0) && at(head, H, 0, -44 * hk, -10 * hk)), nw = B.nw, neckD = `M${f(n1.x - nw)} ${f(n1.y)}Q${f(n0.x - nw * 0.98)} ${f(lp(n1.y, n0.y, 0.62))} ${f(n0.x - nw * 1.75)} ${f(n0.y + 5)}Q${f(n0.x)} ${f(n0.y + 16)} ${f(n0.x + nw * 1.75)} ${f(n0.y + 5)}Q${f(n0.x + nw * 0.98)} ${f(lp(n1.y, n0.y, 0.62))} ${f(n1.x + nw)} ${f(n1.y)}Z`;
    const turned = Math.abs(ty) > 96; let behindHead = '', overHead = '';
    if (S.hair.kind === 'comet') { const q = cometTail(pen, hg, C.hair, C.accent, pose, t); behindHead += q.back; overHead += q.front; }
    if (S.ring) { const q = brokenRing(pen, hg, S.ring, t); if (turned) overHead += q; else behindHead = q + behindHead; }
    const neckS = pen.cel(neckD, S.head === 'mask' || S.head === 'mute' || S.head === 'visor' ? C.dark : C.skin, { off: [-7, 19], w: 2.4, flat: true }); let collar = wear.collar ? wear.collar(ctx, n0, nw) : '', scarf = { back: '', front: '' }; if (S.scarf) scarf = this.scarf(ctx, neck, S.scarf, nw, pr);
    if (S.bell) { const q = bellCollar(pen, view, waist, K, B, S.bell, C.trim, ty); behindHead += q.far; if (turned) overHead = q.near + overHead; else collar += q.near; }
    // ---- cape, wings, back gear
    let capeIn = '', capeOut = ''; if (L?.cape || outfit === 'sovereign') { const col = outfit === 'sovereign' ? c.cloak : S.cape ?? mix(C.outfit, C.accent, 0.5), k = outfit === 'sovereign' ? 1.35 : 1, o = this.cape(ctx, col, k, waist, pel, pr); capeIn = o.back; capeOut = o.front; }
    let wing = { back: '', front: '' }; if (L?.wings) wing = this.wings(ctx, waist, K, pr);
    if (S.sails) { const q = kiteSails(pen, view, waist, K, B, S.sails, C.accent, C.dark, pose, t).map(x => x.s).join(''); if (Math.abs(ty) > 92) wing.front += q; else wing.back += q; }
    const cab = S.cables ? [arms[0].wr, arms[1].wr, at(waist, K, B.sw * 0.7, Y(B.shY), -10), at(waist, K, -B.sw * 0.7, Y(B.shY), -10), at(waist, K, 20, Y(B.chestY), -B.cw * 0.7), at(waist, K, -20, Y(B.chestY), -B.cw * 0.7)].map(PT) : [], cabB = cab.length ? lightCables(pen, cab.slice(2), this.anchors.chest, S.cables!, t) : '', cabF = cab.length ? lightCables(pen, cab.slice(0, 2), this.anchors.chest, S.cables!, t) : '';
    const halo = S.aura ? auraOf(pen, this.anchors.chest, this.anchors.head, 1 + pose.power * 0.5, t) : '', dust = S.aura ? motes(pen, this.anchors.chest, S.aura, t) : '';

    // ================================================================ painter's order
    const back = Math.abs(ty) > 96, [aF, aN] = armS.slice().sort((a, b) => a.d - b.d), A0 = (a: typeof aF) => a.front ? '' : a.s, A1 = (a: typeof aF) => a.front && !a.high ? a.s : '', A2 = (a: typeof aF) => a.front && a.high ? a.s : '', robe = wear.legs === false;
    const headG = hFront + cap, tr = lowBack + pelvis + legS[0].s + legS[1].s + this.legJoin, shawl = (wear.overArms ? wear.overArms(ctx) : '') + (S.fleece ? fleece(pen, view, waist, K, B, S.fleece, ty) : '');
    this.g.innerHTML = halo + (turned ? '' : cabB) + (back
      ? A0(aF) + A0(aN) + tr + (Math.abs(ty) > 150 ? '' : '') + low + torso + belt + neckS + collar + A1(aF) + scarf.front + wing.back + capeOut + A1(aN) + shawl + behindHead + hBack + headG + overHead + scarf.back + wing.front + A2(aF) + A2(aN)
      : capeIn + wing.back + scarf.back + behindHead + hBack + A0(aF) + A0(aN) + tr + (wear.torsoOverSkirt ? low + torso : torso + low) + belt + neckS + collar + capeOut + scarf.front + A1(aF) + A1(aN) + shawl + braid + headG + overHead + wing.front + A2(aF) + A2(aN)) + (turned ? cabB : '') + cabF + dust;
  }
  private solidBody(o: BodyOut) { this.g.innerHTML = o.svg; this.anchors.eyes = o.eyes; this.anchors.mouth = o.mouth; this.anchors.head = o.head; this.anchors.chest = o.chest; this.anchors.hands = o.hands; this.anchors.tip = o.tip; }

  // ------------------------------------------------------------------ limbs
  /** tapered limb through three projected joints, with round ends so that it survives foreshortening */
  private tube(a: P2, b: P2, c: P2, w: [number, number, number, number, number], from = 0, to = 1, caps = true) {
    const N = 16, P: Pt[] = [], W: number[] = [], r = 0.12, A: Pt = [a.x, a.y], Bp: Pt = [b.x, b.y], Cp: Pt = [c.x, c.y];
    for (let i = 0; i <= N; i++) {
      const s = lp(from, to, i / N); let q: Pt; if (s < 0.5 - r) q = lpt(A, Bp, s * 2); else if (s > 0.5 + r) q = lpt(Bp, Cp, s * 2 - 1); else { const k = (s - 0.5 + r) / (2 * r), a1 = lpt(A, Bp, 1 - 2 * r), c1 = lpt(Bp, Cp, 2 * r); q = lpt(lpt(a1, Bp, k), lpt(Bp, c1, k), k); }
      const x = s * 4, j = Math.min(3, Math.floor(x)), k = x - j, e = k * k * (3 - 2 * k), sc = s < 0.5 ? lp(a.s, b.s, s * 2) : lp(b.s, c.s, s * 2 - 1); P.push(q); W.push(lp(w[j], w[j + 1], e) * sc);
    }
    const D: Pt[] = []; let last: Pt = [0, 1]; for (let i = 0; i <= N; i++) { const u = P[Math.max(0, i - 1)], v = P[Math.min(N, i + 1)], dx = v[0] - u[0], dy = v[1] - u[1], l = Math.hypot(dx, dy), k = clamp(l / 9); const n: Pt = [lp(last[0], dx / (l || 1), k), lp(last[1], dy / (l || 1), k)], m = Math.hypot(n[0], n[1]) || 1; last = [n[0] / m, n[1] / m]; D.push(last); }
    const L: Pt[] = [], R: Pt[] = []; P.forEach((q, i) => { const [dx, dy] = D[i]; L.push([q[0] - dy * W[i], q[1] + dx * W[i]]); R.push([q[0] + dy * W[i], q[1] - dx * W[i]]); });
    const cap = (i: number, k: number): Pt[] => { const [dx, dy] = D[i], q = P[i], r0 = W[i], h = caps ? 0.98 : 0.14; return [62, 32, 0, -32, -62].map(a => { const c = Math.cos(a * RAD) * r0 * h * k, u = Math.sin(a * RAD) * r0 * k; return [q[0] + dx * c - dy * u, q[1] + dy * c + dx * u] as Pt; }); };
    return smoothPath([...L, ...cap(N, 1), ...R.reverse(), ...cap(0, -1)], true, 0.62);
  }
  private sideP(a: P2, b: P2, k: number, o: number): Pt { const dx = b.x - a.x, dy = b.y - a.y, l = Math.hypot(dx, dy) || 1; return [lp(a.x, b.x, k) - dy / l * o, lp(a.y, b.y, k) + dx / l * o]; }
  private band(a: P2, b: P2, w0: number, w1: number) { const dx = b.x - a.x, dy = b.y - a.y, l = Math.hypot(dx, dy) || 1, n: Pt = [-dy / l, dx / l], k = 5; return `M${f(a.x + n[0] * w0)} ${f(a.y + n[1] * w0)}Q${f(a.x + dx / l * k)} ${f(a.y + dy / l * k)} ${f(a.x - n[0] * w0)} ${f(a.y - n[1] * w0)}L${f(b.x - n[0] * w1)} ${f(b.y - n[1] * w1)}Q${f(b.x + dx / l * k)} ${f(b.y + dy / l * k)} ${f(b.x + n[0] * w1)} ${f(b.y + n[1] * w1)}Z`; }
  private elbowFolds(Q: P2[], A: number, flex: number, col: string, cut: number) {
    const pen = this.pen, ink = pen.held(col), [s, e, w] = Q; let o = pen.ln(poly2([this.sideP(s, e, 0.42, 17 * A), this.sideP(s, e, 0.5, 5 * A)]), 1.4, ink, 0.6);
    if (flex > 0.12 && cut > 0.5) { const inn = Math.sign((e.x - s.x) * (w.y - e.y) - (e.y - s.y) * (w.x - e.x)) || 1, p = this.sideP(s, e, 0.94, inn * 13 * A), q = this.sideP(s, e, 0.86, -inn * 5 * A), r = this.sideP(e, w, 0.1, inn * 12 * A), u = this.sideP(e, w, 0.2, -inn * 4 * A); o += pen.ln(`M${f(p[0])} ${f(p[1])}Q${f(lp(p[0], q[0], 0.5))} ${f(lp(p[1], q[1], 0.5) - 2)} ${f(q[0])} ${f(q[1])}M${f(r[0])} ${f(r[1])}Q${f(lp(r[0], u[0], 0.5))} ${f(lp(r[1], u[1], 0.5) + 2)} ${f(u[0])} ${f(u[1])}`, 1.7, ink, 0.85); }
    return o;
  }
  private kneeFolds(a: P2, b: P2, c: P2, k: number, col: string) { const ink = this.pen.held(col), p = this.sideP(a, b, 0.9, 15 * k), q = this.sideP(a, b, 0.95, 3 * k), r = this.sideP(b, c, 0.12, -14 * k), u = this.sideP(b, c, 0.06, -2 * k), h = this.sideP(a, b, 0.12, 20 * k), i = this.sideP(a, b, 0.24, 6 * k); return this.pen.ln(poly2([p, q]) + poly2([r, u]) + poly2([h, i]), 1.6, ink, 0.7); }
  private muscle(Q: P2[], A: number, big: boolean) { const ink = this.pen.held(this.def.colors.skin), [s, e, w] = Q, p = this.sideP(s, e, 0.34, 8 * A), q = this.sideP(s, e, 0.72, 9 * A), r = this.sideP(e, w, 0.14, 7 * A), u = this.sideP(e, w, 0.42, 9 * A); return this.pen.ln(poly2([p, lpt(p, q, 0.5), q]) + poly2([r, u]), 1.5, ink, big ? 0.7 : 0.35); }
  /** concertina joints of a pressure suit: rings across the limb, a dark hinge at the elbow or knee */
  private segments(Q: P2[], j0: P2, j1: P2, w: number, col: string, dark: string, to = 1) {
    const pen = this.pen, [s, e, q] = Q, ink = pen.held(col), R = (a: P2, b: P2, k: number, r: number) => { const p = this.sideP(a, b, k, r), u = this.sideP(a, b, k, -r), m = this.sideP(a, b, k + 0.05, 0); return `M${f(p[0])} ${f(p[1])}Q${f(m[0])} ${f(m[1])} ${f(u[0])} ${f(u[1])}`; };
    return pen.ln([0.22, 0.36, 0.5, 0.64].map(k => R(s, e, k, w * 1.3 * s.s)).join('') + (to > 0.7 ? [0.42, 0.58].map(k => R(e, q, k, w * 1.16 * e.s)).join('') : ''), 2, ink, 0.85) + pen.cel(this.tube(j0, e, j1, [w * 0.98, w * 1.1, w * 1.12, w * 1.08, w * 0.98], 0, 1, false), dark, { off: [-5, -2], w: 2.4, inner: pen.ln(R(j0, e, 0.5, w * 1.3) + R(j0, e, 1, w * 1.3) + R(e, j1, 0.5, w * 1.3), 1.8, pen.held(dark), 0.9) });
  }
  private crystal(Q: P2[], A: number) { const [s, e, w] = Q, pen = this.pen, P = [this.sideP(s, e, 0.05, 12 * A), this.sideP(s, e, 0.45, -8 * A), this.sideP(s, e, 0.9, 10 * A), this.sideP(e, w, 0.35, -9 * A), this.sideP(e, w, 0.8, 6 * A)]; return pen.fl(pen.poly([P[0], P[1], this.sideP(s, e, 0.5, 22 * A)]), '#fff', 0.35) + pen.fl(pen.poly([P[2], P[3], this.sideP(e, w, 0.3, 20 * A)]), '#fff', 0.3) + pen.ln(pen.poly(P, false), 1.8, '#ffffff', 0.85); }
  private pauldron(sh: V3, el: V3, K: Frame, s: number, k: number, C: Colors, kind: string, view: View) {
    const pen = this.pen, up = norm(add(mulS(norm(sub(el, sh)), -0.55), mulS(K.y, 0.75))), out = norm(add(mulS(K.x, s), mulS(up, 0.35))), fw = K.z, c = mad(sh, out, 4), D = (x: number, y: number, z: number): Pt => xy(view.p(add(c, add(add(mulS(out, x * k), mulS(up, y * k)), mulS(fw, z * k)))));
    const dome: Pt[] = []; for (let i = 0; i < 3; i++) { const y = [-13, 6, 21][i], r = [32, 28, 13][i]; for (let j = 0; j < 12; j++) { const a = j / 12 * TAU; dome.push(D(Math.cos(a) * r * 0.9 + 2, y, Math.sin(a) * r)); } }
    const o = smoothPath(hull(dome), true, 0.75), spikes = kind === 'spike' ? [-16, 2, 20].map((z, i) => { const a = D(6, 12, z - 8), b = D(6, 12, z + 8), t2 = D(18, i === 1 ? 62 : 48, z * 1.35); return pen.cel(pen.poly([a, t2, b]), C.trim, { off: [-4, 0], w: 2.2, flat: true }); }).join('') : '';
    const rim: Pt[] = []; for (let j = 0; j <= 12; j++) { const a = j / 12 * TAU; const p3 = add(c, add(add(mulS(out, (Math.cos(a) * 28 + 2) * k), mulS(up, -12 * k)), mulS(fw, Math.sin(a) * 31 * k))); if (view.v(add(mulS(out, Math.cos(a)), mulS(fw, Math.sin(a)))).d > -0.12) rim.push(xy(view.p(p3))); }
    const h0 = D(-6, 17, 12), h1 = D(8, 15, 14), h2 = D(6, 2, 26);
    return spikes + pen.cel(o, C.metal, { off: [-9, -9], w: 2.8, inner: pen.fl(`M${f(h0[0])} ${f(h0[1])}L${f(h1[0])} ${f(h1[1])}L${f(h2[0])} ${f(h2[1])}Z`, '#fff', 0.32) + (rim.length > 2 ? pen.ln(smoothPath(rim, false, 0.7), 8, pen.lit(C.trim)) : '') });
  }
  private shield(el: V3, wr: V3, K: Frame, C: Colors, view: View) {
    const pen = this.pen, u = norm(sub(wr, el)); let n = add(mulS(K.x, 0.85), mulS(K.z, 0.62)); n = norm(sub(n, mulS(u, dot(n, u)))); const v = cross(n, u), c = mad(mix3(el, wr, 0.6), n, 16), face = view.v(n).d > 0;
    const disc = (r: number, d = 0) => { const p: Pt[] = []; for (let i = 0; i < 20; i++) { const a = i / 20 * TAU; p.push(xy(view.p(add(mad(c, n, d), add(mulS(u, Math.cos(a) * r), mulS(v, Math.sin(a) * r)))))); } return smoothPath(p, true, 0.9); };
    if (!face) return pen.cel(disc(64), shade(C.metal, -0.45), { off: [-6, -6], w: 3 });
    const hl = [[-0.6, 44], [-0.1, 48], [0.1, 40], [-0.5, 36]].map(([a, r]) => xy(view.p(add(mad(c, n, 8), add(mulS(u, -Math.cos(a) * r), mulS(v, Math.sin(a) * r))))));
    // dark iron with three thin rings of bronze let into it, one inside the other, rivets on the rim, the dents of the arena
    const iron = shade(C.metal, -0.5), bronze = '#c08a4a', on = (a: number, r: number, d: number) => xy(view.p(add(mad(c, n, d), add(mulS(u, Math.cos(a) * r), mulS(v, Math.sin(a) * r))))), ring = (r: number, w: number) => pen.ln(disc(r, 6), w + 2.4, INK) + pen.ln(disc(r, 6), w, pen.lit(bronze)), dent = (a: number, r: number, l: number) => pen.ln(pen.poly([on(a, r, 7), on(a + l, r - 7, 7)], false), 2, shade(iron, -0.4));
    return pen.cel(disc(66), shade(C.metal, -0.18), { off: [-10, -10], w: 3.2 }) + pen.cel(disc(58, 5), iron, { off: [-9, -9], w: 2.2 }) + Array.from({ length: 10 }, (_, i) => { const p = on(i / 10 * TAU, 62, 5); return `<circle cx="${f(p[0])}" cy="${f(p[1])}" r="2.4" fill="${INK}"/>`; }).join('') + ring(45, 3.4) + ring(31, 3.4) + ring(17, 3.4) + dent(0.9, 53, 0.16) + dent(3.6, 38, 0.24) + dent(5.2, 52, 0.12) + pen.fl(pen.poly(hl), '#fff', 0.16);
  }

  // ------------------------------------------------------------------ cloth and gear
  private cape(x: WearCtx, col: string, k: number, waist: V3, pel: V3, pr: (v: V3) => P2) {
    const { pen, pose, t, B, K, ty } = x, w = pose.wind, hem = 22 + pose.lift * 0.7 + clamp(-pose.dy, 0, 1) * 0, N = 9, back = -34 - pose.dz * 60, top = (a: number): V3 => at(waist, K, B.sw * 0.96 * Math.sin(a * RAD), B.shY - B.waistY + 4 - Math.abs(Math.cos(a * RAD)) * 4, -2 + B.cw * 0.6 * Math.cos(a * RAD));
    const pt = (a: number, s: number): V3 => { const q = Math.pow(s, 1.5), A = a * RAD, fl = Math.sin(t * 2.2 - s * 4.6 + a * 0.02) * 12 * w * q + noise(t * 0.8 + s * 2 + a * 0.01, 3) * 10 * w * q, T0 = top(a), hx = pel[0] * 0.6 + (B.sw * 0.9 + 26 * k) * Math.sin(A) * lp(1, 1.18, w), hz = back + Math.cos(A) * 30 * k + fl; return [lp(T0[0], hx, Math.pow(s, 0.75)) - pose.dx * 60 * q + fl * 0.5, lp(T0[1], hem + Math.sin(a * 0.09 + t * 2) * 4 * (0.4 + w) - pose.dy * 46 * q, s) + pose.dz * pose.dz * 26 * q + (Math.sin(a * 0.13) * 5) * q, lp(T0[2], hz, Math.pow(s, 0.8))]; };
    const draw = (a0: number, a1: number, inside: boolean) => { if (a1 - a0 < 6) return ''; const col2 = inside ? mix(col, '#0a0614', 0.42) : col, e = (a: number) => Array.from({ length: N }, (_, i) => xy(pr(pt(a, i / (N - 1))))), l = e(a0), r = e(a1), hm: Pt[] = []; for (let i = 1; i < 10; i++) hm.push(xy(pr(pt(lp(a0, a1, i / 10), 1)))); const tp: Pt[] = []; for (let i = 1; i < 5; i++) tp.push(xy(pr(pt(lp(a1, a0, i / 5), 0))));
      const d = smoothPath([...l, ...hm, ...r.slice().reverse(), ...tp], true, 0.62); let inn = ''; const nf = Math.max(2, Math.round((a1 - a0) / 26)); for (let i = 0; i < nf; i++) { const a = lp(a0, a1, (i + 0.5) / nf), p = [0.12, 0.45, 0.8, 1.02].map(s => xy(pr(pt(a, s)))), q2 = [1.02, 0.7, 0.4].map(s => xy(pr(pt(a + 7 + (i % 2) * 3, s)))); inn += pen.fl(smoothPath([...p, ...q2], true, 0.5), pen.sh(col2), 0.7) + pen.ln(smoothPath(p, false, 0.7), 1.6, pen.held(col2), 0.7); }
      return pen.cel(d, col2, { off: inside ? [-4, -10] : [-14, -4], w: 3, inner: inn, flat: inside }); };
    // cloth between 96 and 264 degrees (back half): split where it turns away from the viewer
    const lo = 94, hi = 266, v0 = -90 - ty, clampI = (a: number, b: number) => { const o: [number, number][] = []; for (const m of [-360, 0, 360]) { const s = Math.max(lo + m, a), e = Math.min(hi + m, b); if (e - s > 2) o.push([s, e]); } return o; };
    return { front: clampI(v0, v0 + 180).map(([a, b]) => draw(a, b, false)).join(''), back: clampI(v0 + 180, v0 + 360).map(([a, b]) => draw(a, b, true)).join('') };
  }
  private wings(x: WearCtx, waist: V3, K: Frame, pr: (v: V3) => P2) {
    const { pen, pose, t, B, C } = x, o = clamp(pose.wing), fl = pose.flap * 26 + (o > 0.5 ? Math.sin(t * 5) * 3 : 0), out = { back: '', front: '' }; const parts: { d: number; s: string }[] = [];
    for (const s of [-1, 1]) {
      const root = at(waist, K, s * 15, B.shY - B.waistY - 34, -B.cw * 0.7 - 5), aBase = lp(-66, 14, o) + fl, sweep = lp(-10, -22, o), dir = (a: number, sw: number): V3 => { const c = Math.cos(a * RAD), q = Math.sin(a * RAD); return at([0, 0, 0], K, s * c * Math.cos(sw * RAD), q, c * Math.sin(sw * RAD) - 0.1); };
      for (let i = 4; i >= 0; i--) { const a = aBase - i * lp(5, 17, o), L = lp(150 - i * 18, 262 - i * 32, o), u = dir(a, sweep), n = dir(a - 90, sweep), w = lp(15, 23, o), p = (l: number, z: number) => xy(pr(add(root, add(mulS(u, l), mulS(n, z))))); const pts2 = [p(10, -6), p(L * 0.45, -w * 0.62), p(L, -w * 0.1), p(L * 0.93, w * 0.75), p(L * 0.4, w * 0.95), p(8, 9)]; const col = i % 2 ? C.trim : mix(C.trim, C.outfit, 0.45); parts.push({ d: pr(add(root, mulS(u, 80))).d + i * -0.5, s: pen.cel(poly2(pts2) + 'Z', col, { off: [-5, -6], w: 2.5, inner: pen.ln(poly2([p(16, 2), p(L * 0.9, w * 0.3)]), 1.5, pen.held(col), 0.7) + pen.fl(poly2([p(L * 0.8, -20), p(L * 1.02, -20), p(L * 1.02, 30), p(L * 0.84, 30)]) + 'Z', pen.lit(C.accent), 0.8) }) }); }
      const h = pr(root); parts.push({ d: h.d + 6, s: pen.cel(smoothPath(ring(h.x, h.y, 15 * h.s, 17 * h.s, 8), true, 0.8), C.boot, { off: [-5, -5], w: 2.4 }) + `<circle cx="${f(h.x)}" cy="${f(h.y)}" r="6" fill="${pen.lit(C.accent)}"/>` });
    }
    parts.sort((a, b) => a.d - b.d); const all = parts.map(p => p.s).join(''); if (Math.abs(x.ty) > 92) out.front = all; else out.back = all; return out;
  }
  private scarf(x: WearCtx, neck: V3, col: string, nw: number, pr: (v: V3) => P2) {
    const { pen, pose, t, K } = x, n = pr(at(neck, K, 0, -2, 2)), w = nw * 1.85, wrap = pen.cel(smoothPath([[n.x - w, n.y - 11], [n.x - w * 0.3, n.y - 6], [n.x + w * 0.6, n.y - 7], [n.x + w * 1.02, n.y - 12], [n.x + w * 1.14, n.y + 6], [n.x + w * 0.4, n.y + 20], [n.x - w * 0.5, n.y + 19], [n.x - w * 1.16, n.y + 5]], true, 0.66), col, { off: [-6, -5], w: 2.6, inner: pen.ln(`M${f(n.x - w)} ${f(n.y + 1)}Q${f(n.x)} ${f(n.y + 11)} ${f(n.x + w)} ${f(n.y - 1)}M${f(n.x - w * 0.6)} ${f(n.y + 11)}Q${f(n.x + 4)} ${f(n.y + 15)} ${f(n.x + w * 0.7)} ${f(n.y + 5)}`, 1.6, pen.held(col), 0.8) });
    const sp = Math.min(1.6, Math.hypot(pose.dx, pose.dz, pose.dy)), d3 = norm([-pose.dx * 1.2, -0.85 + sp * 0.75 - pose.dy * 1.1, -pose.dz * 1.2 - 0.32 - pose.wind * 0.5]);
    const tail = (off: number, len0: number, ph: number) => { const P: Pt[] = [], N = 8, root = at(neck, K, off, -2, -20); for (let i = 0; i <= N; i++) { const s = i / N, wv = Math.sin(t * (4 + sp * 5) - s * 5 + ph) * (3 + 15 * (pose.wind * 0.6 + sp * 0.7)) * s, p = add(root, mulS(d3, len0 * s)); P.push(xy(pr([p[0] + wv * 0.35, p[1] + wv * 0.8 - 40 * s * s * (1 - Math.min(1, sp)), p[2] + wv * 0.3]))); } const L: Pt[] = [], R: Pt[] = []; P.forEach((q, i) => { const u = P[Math.max(0, i - 1)], v = P[Math.min(N, i + 1)], dx = v[0] - u[0], dy = v[1] - u[1], l = Math.hypot(dx, dy) || 1, h = lp(8, 13, i / N) * (0.75 + 0.25 * Math.abs(Math.sin(t * 2 + i * 0.7))); L.push([q[0] - dy / l * h, q[1] + dx / l * h]); R.push([q[0] + dy / l * h, q[1] - dx / l * h]); }); return pen.cel(smoothPath([...L, ...R.reverse()], true, 0.6), col, { off: [-4, -5], w: 2.5, inner: pen.ln(smoothPath(P, false, 0.6), 1.4, pen.held(col), 0.55) }); };
    return { back: tail(9, 150, 0) + tail(-7, 118, 1.7), front: wrap };
  }
  private straps(x: WearCtx, hemR: (y: number, fl: number, tr: number) => { c: V3; a: number; b: number }) {
    const { pen, PT, T3, ty, B, C } = x, h = hemR(B.hipY - 96, 8, 20); let o = '';
    for (let i = 0; i < 12; i++) { const a = i * 30 + 15, b = ((a + ty + 540) % 360) - 180; if (Math.abs(b) > 100) continue; const p = (d: number, s: number): Pt => { const A = (a + d) * RAD, e: V3 = [h.c[0] + h.a * Math.sin(A), h.c[1] + (i % 2) * 9, h.c[2] + h.b * Math.cos(A)]; return PT(mix3(T3(a + d, B.waistY - 6, 1.06), e, s)); }; const d = `M${f(p(-14, 0)[0])} ${f(p(-14, 0)[1])}L${f(p(14, 0)[0])} ${f(p(14, 0)[1])}L${f(p(13, 0.86)[0])} ${f(p(13, 0.86)[1])}L${f(p(0, 1)[0])} ${f(p(0, 1)[1])}L${f(p(-13, 0.86)[0])} ${f(p(-13, 0.86)[1])}Z`; o += pen.cel(d, i % 2 ? C.dark : shade(C.boot, 0.08), { off: [-5, -2], w: 2.4, flat: true, inner: pen.ln(poly2([p(-13, 0.72), p(0, 0.84), p(13, 0.72)]), 4, pen.lit(C.trim)) + [0.28, 0.5].map(s => { const q = p(0, s); return `<circle cx="${f(q[0])}" cy="${f(q[1])}" r="3" fill="${pen.lit(C.trim)}"/>`; }).join('') }); }
    return o;
  }
  private goggles(g: HeadGeo, C: Colors) {
    const pen = this.pen, y = 27, vis = [-90, -60, -30, 0, 30, 60, 90].map(b => b - g.yaw), strap = smoothPath(vis.map(a => g.P(a, y, 1.15)), false, 0.7); let o = pen.ln(strap, 11 * g.hk, pen.held(C.boot)) + pen.ln(strap, 7.4 * g.hk, pen.lit(C.boot));
    for (const k of [-1, 1]) if (g.vis(k * 21) > 0.05) { const m = g.plane(k * 21, y + 2), up = (u: number, v: number): Pt => { const q = m(u, v), c = g.P(k * 21, y + 2), e = g.P(k * 21, y + 2, 1.2); return [q[0] + e[0] - c[0], q[1] + e[1] - c[1]]; }; o += pen.cel(mp(up, 'M-16 0C-16 14 16 14 16 0C16 -13 -16 -13 -16 0Z'), C.trim, { off: [-3, -4], w: 2.4 }) + pen.cel(mp(up, 'M-11 0C-11 9 11 9 11 0C11 -8.5 -11 -8.5 -11 0Z'), this.S.goggles!, { off: [-4, -4], w: 1.8, inner: pen.ln(mp(up, 'M-7 3L-1 6.5'), 2.6, '#fff', 0.9) }); }
    return o;
  }
  private hat(g: HeadGeo, C: Colors, h: NonNullable<ToonSpec['hat']>) {
    const pen = this.pen, col = h.color ?? C.outfit, tr = h.trim ?? C.trim, z = g.hk, vis = Array.from({ length: 13 }, (_, i) => lp(-90, 90, i / 12) - g.yaw), rimY = (a: number) => { const q = Math.abs(((a + 540) % 360) - 180); return q < 70 ? 30 : lp(30, -20, clamp((q - 70) / 60)); }, low = vis.map(a => g.P(a, rimY(a), 1.13)), up = (k: number, y0: number) => Array.from({ length: 7 }, (_, i) => g.edge(lp(y0, 58, i / 6), k, 1.17, false)), dome = 'M' + low.map(p => `${f(p[0])} ${f(p[1])}`).join('L') + 'L' + smoothPath([...up(1, rimY(90 - g.yaw)), xy(g.p(0, 74, -4)), ...up(-1, rimY(-90 - g.yaw)).reverse()], false, 0.6).slice(1) + 'Z';
    if (h.kind === 'kerchief') { const kn = g.p(0, -26, -56); return pen.cel(dome, col, { off: [-8, -6], w: 2.5, inner: pen.ln(smoothPath(low.map(p => [p[0], p[1] - 6 * z] as Pt), false, 0.7), 4, pen.lit(tr)) }) + (Math.abs(g.yaw) > 60 ? pen.cel(`M${f(kn.x)} ${f(kn.y)}l-13 26l10 -4l6 8l6 -26Z`, col, { off: [-3, -3], w: 2.2 }) : ''); }
    if (h.kind === 'straw') {
      const br = (a: number, r: number): Pt => { const A = a * RAD, c = Math.cos(A), q = Math.sin(A); return xy(g.p(q * r, 33 + c * 9 - Math.abs(q) * 7, c * r * 0.98 - 4)); }, near = Array.from({ length: 17 }, (_, i) => lp(-90, 90, i / 16) - g.yaw), rimB = [...near.map(a => br(a, 92)), ...near.map(a => br(a + 180, 92))], crown = 'M' + near.map(a => g.P(a, 37, 1.18)).map(p => `${f(p[0])} ${f(p[1])}`).join('L') + 'L' + smoothPath([...[40, 52, 60].map(y => g.edge(y, 1, 1.2, false)), xy(g.p(0, 82, -4)), ...[60, 52, 40].map(y => g.edge(y, -1, 1.2, false))], false, 0.7).slice(1) + 'Z', weave = near.filter((_, i) => i % 2 === 0).map(a => pen.ln(pen.poly([br(a, 58), br(a, 90)], false), 1.4, pen.held(col), 0.55)).join('');
      return pen.cel(smoothPath(rimB, true, 0.7), col, { off: [-6, -8], w: 2.7, inner: weave + pen.ln(smoothPath(near.map(a => br(a, 74)), false, 0.7), 1.4, pen.held(col), 0.5) }) + pen.cel(crown, col, { off: [-8, -6], w: 2.5, inner: [48, 58].map(y => pen.ln(smoothPath(near.map(a => g.P(a, y, 1.19)), false, 0.7), 1.4, pen.held(col), 0.5)).join('') }) + pen.ln(smoothPath(near.map(a => g.P(a, 41, 1.2)), false, 0.7), 9, pen.held(tr)) + pen.ln(smoothPath(near.map(a => g.P(a, 41, 1.2)), false, 0.7), 6, pen.lit(tr));
    }
    if (h.kind === 'cap') { const m = (a: number, y: number, r: number) => g.P(a, y, r), v = g.vis(0) > -0.1 ? pen.cel(smoothPath([m(-52, 26, 1.14), m(-30, 20, 1.62), m(0, 17, 1.76), m(30, 20, 1.62), m(52, 26, 1.14), m(0, 31, 1.18)], true, 0.6), shade(col, -0.15), { off: [-4, -4], w: 2.4 }) : ''; return pen.cel(dome, col, { off: [-8, -6], w: 2.5 }) + v; }
    if (h.kind === 'helm') { const cr = [-46, -20, 6, 30, 46].map(q => g.p(0, 64 + 22 * Math.cos(q / 46), -q * 0.9 - 6)); return pen.cel(dome, col, { off: [-10, -8], w: 2.8, inner: pen.ln(smoothPath(low.map(p => [p[0], p[1] - 7 * z] as Pt), false, 0.7), 7, pen.lit(tr)) }) + pen.ln(smoothPath(cr.map(xy), false, 0.8), 12, pen.held(tr)) + pen.ln(smoothPath(cr.map(xy), false, 0.8), 8, pen.lit(tr)); }
    if (h.kind === 'circlet' || h.kind === 'laurel') { const p = vis.map(a => g.P(a, 27, 1.16)); return pen.ln(smoothPath(p, false, 0.7), 7.5, pen.held(tr)) + pen.ln(smoothPath(p, false, 0.7), 4.6, pen.lit(tr)) + (g.vis(0) > 0.1 ? pen.cel(mp(g.plane(0, 29), 'M0 9L6 0L0 -9L-6 0Z'), C.accent, { off: [-2, -2], w: 1.8 }) : ''); }
    return pen.cel(dome, col, { off: [-8, -6], w: 2.5 });
  }
}
const poly2 = (p: Pt[]) => 'M' + p.map(q => `${f(q[0])} ${f(q[1])}`).join('L');

// ==================================================================== wardrobe
export interface WearCtx {
  pen: Pen; C: Colors; S: ToonSpec; T: (a: number, y: number, k?: number) => Pt; T3: (a: number, y: number, k?: number) => V3; PT: (v: V3) => Pt; pr: (v: V3) => P2; see: (a: number) => number;
  seam: (l: [number, number][], w?: number, col?: string, op?: number, soft?: number) => string; patch: (l: [number, number][], col: string, op?: number) => string; wrapP: (y0: number, y1: number, col: string, k?: number) => string; poly: (p: Pt[], close?: boolean) => string; line: (l: [number, number][], k?: number) => Pt[];
  ty: number; t: number; pose: Pose; fem: boolean; big: boolean; kid: boolean; H0: number; WY: number; CY: number; SY: number; c: Record<string, string>; view: View; K: Frame; B: { sw: number; cw: number; ww: number; hw: number; shY: number; waistY: number; hipY: number; nw: number }; Lk?: CharacterDef['look'];
}
type SkirtSpec = { y0: number; y1: number; flare: number; from: number; to: number; col: string; hem?: string; inside?: string; trail?: number; folds?: number; k0?: number; mid?: number };
interface Wear {
  sleeves: 'fit' | 'loose' | 'wide'; sleeve: 'outfit' | 'dark' | 'skin'; sleeveTo: number; bracer?: 'metal' | 'boot' | 'dark'; pauldron?: 'round' | 'spike'; glove?: boolean; pants: 'dark' | 'outfit' | 'skin'; loose?: boolean; segment?: boolean; boot: number; cuffTrim?: boolean; greave?: boolean; plate?: boolean; legs?: boolean; torsoOverSkirt?: boolean; short?: boolean; overArms?: (x: WearCtx) => string;
  inner?: (x: WearCtx) => string; over?: (x: WearCtx) => string; skirts?: ((x: WearCtx) => SkirtSpec)[]; straps?: boolean; belt?: 'boot' | 'trim'; beltGear?: (x: WearCtx) => string; collar?: (x: WearCtx, n: P2, nw: number) => string;
}
const DEFAULT_WEAR: Partial<Wear> = { sleeves: 'fit', sleeve: 'outfit', sleeveTo: 0.97, pants: 'dark', boot: 0.64 };
const both = (fn: (k: number) => string) => fn(-1) + fn(1);
/** upright collar: two flaps that wrap the neck */
const flaps = (x: WearCtx, h: number, wide: number, col: string, edge = '') => { const { pen, T3, PT, SY, see } = x; return both(k => { if (see(k * 40) < -0.25) return ''; const p = [T3(k * 7, SY - 26, 1.03), T3(k * 20, SY + 6, 1.05), T3(k * 30, SY + 23, 1.3), T3(k * 62, SY + 23, 1.7), T3(k * 100, SY + 20, 1.6), T3(k * 88, SY + 10, 1.06), T3(k * 48, SY - 6, 1.05), T3(k * 26, SY - 20, 1.04)].map((v, i) => i > 1 && i < 5 ? add(v, [k * wide * 0.12, h * (i === 3 ? 1 : 0.8), 0]) : v).map(PT); return pen.cel(pen.poly(p), col, { off: [-5, -4], w: 2.5, inner: edge ? pen.ln(pen.poly(p.slice(0, 5), false), 5, pen.lit(edge)) : '' }); }); };
const plateChest = (x: WearCtx, bot: number, col: string, trim: string) => {
  const { pen, T, SY, see, seam, S } = x, top = SY + 4, L: [number, number][] = [[-64, top - 4], [-30, top + 4], [0, top - 6], [30, top + 4], [64, top - 4], [84, SY - 44], [70, bot + 8], [34, bot - 4], [0, bot - 11], [-34, bot - 4], [-70, bot + 8], [-84, SY - 44]]; void S;
  const d = smoothPath(L.map(([a, y]) => T(a, y, 1.07)), true, 0.5); if (see(0) < -0.2) { const B = L.map(([a, y]) => [a + 180, y] as [number, number]); return pen.cel(smoothPath(B.map(([a, y]) => T(a, y, 1.06)), true, 0.5), col, { off: [-12, -8], inner: seam([[180, SY], [180, bot]], 2, pen.held(col)) }); }
  const g = (l: [number, number][]) => smoothPath(l.map(([a, y]) => T(a, y, 1.07)), true, 0.5);
  return pen.cel(d, col, { off: [-13, -9], inner: pen.fl(g([[-58, SY - 6], [-24, SY - 3], [-30, SY - 36], [-60, SY - 30]]), '#fff', 0.24) + pen.fl(g([[-8, SY - 42], [40, SY - 46], [62, bot + 16], [6, bot - 2]]), pen.sh(col), 0.45) + seam([[0, SY], [0, SY - 40], [0, bot - 8]], 2, pen.held(col), 0.9) + seam([[-62, SY - 46], [-30, SY - 56], [-4, SY - 48]], 2, pen.held(col), 0.8) + seam([[62, SY - 46], [30, SY - 56], [4, SY - 48]], 2, pen.held(col), 0.8) + pen.ln(smoothPath([[-84, bot + 12], [-34, bot + 2], [0, bot - 5], [34, bot + 2], [84, bot + 12]].map(([a, y]) => T(a, y, 1.07)), false, 0.6), 6, pen.lit(trim)) });
};
const emblem = (x: WearCtx, kind: string, y: number, r = 1) => {
  const { pen, C, see, T3, view, K } = x, v = see(0); if (v < 0.15) return ''; const o = view.p(T3(0, y, 1.1)), X = view.v(K.x), U = view.v(K.y), m = (u: number, w: number): Pt => [o.x + (X.x * u + U.x * w) * r, o.y + (X.y * u + U.y * w) * r], cir = (q: number, c: string) => pen.cel(smoothPath(ring(0, 0, q, q, 12).map(([a, b]) => m(a, b)), true, 0.9), c, { off: [-3, -3], w: 1.9 });
  if (kind === 'ring') return cir(13, C.trim) + cir(7.4, C.accent); if (kind === 'wave') return pen.ln(mp(m, 'M-16 0Q-8 13 0 0Q8 -13 16 0'), 7, INK) + pen.ln(mp(m, 'M-16 0Q-8 13 0 0Q8 -13 16 0'), 3.8, pen.lit(C.trim)); if (kind === 'bolt') return pen.cel(mp(m, 'M5 19L-11 -4L-1 -4L-7 -20L12 4L2 4Z'), C.accent, { off: [-3, -2], w: 2 }); if (kind === 'star') return pen.cel(mp(m, 'M0 14L10 0L0 -14L-10 0Z'), C.trim, { off: [-4, -4], w: 2 }); return '';
};
const WEAR: Record<string, Partial<Wear>> = {
  // acrobat: dark fitted suit under a short sleeveless jerkin
  suit: { short: true, sleeve: 'dark', pants: 'dark', boot: 0.66, cuffTrim: true, inner: x => { const { wrapP, seam, SY, WY, H0, C, pen } = x; return wrapP(H0 - 50, WY - 4, mix(C.dark, C.outfit, 0.3), 1.1) + both(k => seam([[k * 24, SY + 14], [k * 30, SY - 30], [k * 42, WY + 10], [k * 46, WY - 6]], 4, pen.lit(C.trim))) + seam([[0, SY + 6], [0, WY - 4]], 2, pen.held(C.outfit)); }, over: x => { const { pen, T, WY, C, ty } = x, a = [-90, -50, -10, 0, 10, 50, 90].map(q => q - ty), u = a.map(q => T(q, WY + 2, 1.06)), d = a.map((q, i) => T(q, WY - 16 - (i % 2) * 5, 1.12)); return pen.cel(smoothPath([...u, ...d.reverse()], true, 0.5), C.outfit, { off: [-9, -3], w: 2.5, flat: true, inner: pen.ln(smoothPath(d, false, 0.5), 4, pen.lit(C.trim)) }) + emblem(x, x.Lk?.mark ?? 'none', x.SY - 46); }, belt: 'boot' },
  // flight jacket, open over a light shirt
  jacket: { short: true, sleeves: 'loose', pants: 'dark', boot: 0.62, bracer: 'boot', inner: x => { const { patch, wrapP, seam, SY, WY, H0, C, pen } = x; return wrapP(H0 - 50, WY - 4, mix(C.dark, C.outfit, 0.12), 1.1) + patch([[-34, SY + 24], [34, SY + 24], [15, SY - 40], [10, WY - 20], [-10, WY - 20], [-15, SY - 40]], shade(C.accent, 0.1)) + both(k => seam([[k * 32, SY + 20], [k * 15, SY - 40], [k * 10, WY - 10]], 3.6, pen.lit(C.trim)) + seam([[k * 70, SY - 34], [k * 46, SY - 38], [k * 28, SY - 34]], 2, pen.held(C.outfit), 0.9)); }, over: x => { const { pen, T, WY, C, ty } = x, a = [-90, -50, -14, 14, 50, 90].map(q => q - ty), u = a.map(q => T(q, WY + 6, 1.09)), d = a.map(q => T(q, WY - 14, 1.13)); return pen.cel(smoothPath([...u, ...d.reverse()], true, 0.5), shade(C.outfit, -0.14), { off: [-9, -3], w: 2.5, flat: true }); }, belt: 'boot', collar: x => flaps(x, 5, 20, x.C.metal === x.C.outfit ? '#e8d6b4' : x.C.metal) },
  coat: { sleeves: 'fit', pants: 'dark', boot: 0.66, inner: x => { const { patch, wrapP, seam, SY, WY, H0, C, S, pen, fem } = x; return wrapP(H0 - 50, WY - 6, mix(C.dark, C.outfit, 0.15), 1.1) + patch([[-32, SY + 24], [32, SY + 24], [12, SY - 46], [6, WY], [-6, WY], [-12, SY - 46]], S.apron ?? mix(C.trim, '#ffffff', fem ? 0.5 : 0.2)) + both(k => seam([[k * 32, SY + 22], [k * 13, SY - 44], [k * 6, WY], [k * 9, H0]], 5, pen.lit(C.trim)) + seam([[k * 40, SY + 4], [k * 24, SY - 40], [k * 12, WY - 2]], 1.8, pen.held(C.outfit), 0.8)); }, skirts: [x => ({ y0: x.WY, y1: 104, flare: 24, from: 13, to: 347, col: x.C.outfit, hem: x.C.trim, trail: 46, folds: 5 })], belt: 'boot', collar: x => flaps(x, x.S.collar ? 24 : 9, 20, x.S.collar ? x.C.outfit : x.C.dark, x.C.trim), over: x => { const p = x.T(-38, x.SY - 42, 1.05), e = x.Lk?.mark; return x.see(-38) > 0.1 && e === 'ring' ? x.pen.cel(smoothPath(ring(p[0], p[1], 11 * x.see(-38), 11, 10), true, 0.9), x.C.trim, { off: [-3, -3], w: 2 }) + x.pen.cel(smoothPath(ring(p[0], p[1], 5.6 * x.see(-38), 5.6, 8), true, 0.9), x.C.accent, { off: [-2, -2], w: 1.6 }) : ''; } },
  armor: { plate: true, pants: 'dark', boot: 0.66, bracer: 'metal', pauldron: 'round', greave: true, inner: x => [18, 36, 54].map(d => x.seam([[-80, x.WY + d], [0, x.WY + d - 7], [80, x.WY + d]], 2, x.pen.held(x.C.outfit), 0.8)).join(''), over: x => plateChest(x, x.CY - 32, x.C.metal, x.C.trim) + emblem(x, x.Lk?.mark ?? 'none', x.SY - 40), straps: true, belt: 'boot', collar: (x, n, nw) => x.pen.cel(smoothPath([[n.x - nw * 1.5, n.y - 13], [n.x, n.y - 5], [n.x + nw * 1.5, n.y - 13], [n.x + nw * 1.85, n.y + 7], [n.x, n.y + 16], [n.x - nw * 1.85, n.y + 7]], true, 0.5), x.C.metal, { off: [-6, -3], w: 2.5 }) },
  // arena fighter: bare arms, one heavy plate, leather straps
  gladiator: { plate: true, sleeve: 'skin', sleeveTo: 0.2, pants: 'dark', boot: 0.62, bracer: 'metal', pauldron: 'round', greave: true, inner: x => [14, 30, 46].map(d => x.seam([[-80, x.WY + d], [0, x.WY + d - 7], [80, x.WY + d]], 2, x.pen.held(x.C.outfit), 0.8)).join(''), over: x => plateChest(x, x.CY - 26, x.C.metal, x.C.trim) + emblem(x, 'ring', x.SY - 40, 0.9), straps: true, belt: 'boot', collar: x => { const l: [number, number][] = [[-60, x.SY + 8], [-20, x.SY - 40], [24, x.WY + 8]]; return x.seam(l, 11, x.pen.held(x.C.accent)) + x.seam(l, 7, x.pen.lit(x.C.accent)); } },
  robe: { sleeves: 'wide', pants: 'dark', boot: 0.7, legs: true, inner: x => { const { patch, seam, SY, WY, C, pen, fem } = x; return patch([[-34, SY + 24], [34, SY + 24], [4, WY + 6]], mix(C.trim, '#ffffff', fem ? 0.45 : 0.15)) + seam([[34, SY + 22], [20, SY - 30], [2, WY + 4]], 6, pen.lit(C.trim)) + seam([[-34, SY + 22], [-20, SY - 30], [6, WY]], 6, pen.lit(C.trim)); }, skirts: [x => ({ y0: x.WY, y1: 16, flare: 30, from: 0, to: 360, col: x.C.outfit, hem: x.C.trim, trail: 60, folds: 6 }), x => ({ y0: x.WY, y1: 150, flare: 14, from: 28, to: 332, col: mix(x.C.outfit, x.C.dark, 0.3), hem: x.C.trim, trail: 48, folds: 4 })], belt: 'trim', collar: x => x.S.collar ? flaps(x, 22, 26, x.C.outfit, x.C.trim) : '' },
  tunic: { sleeves: 'loose', sleeveTo: 0.44, pants: 'dark', loose: true, boot: 0.74, inner: x => { const { patch, seam, SY, WY, C, pen } = x; return patch([[-22, SY + 24], [22, SY + 24], [0, SY - 22]], C.skin) + seam([[-24, SY + 22], [0, SY - 24]], 4.4, pen.lit(C.trim), 1, 0) + seam([[24, SY + 22], [0, SY - 24]], 4.4, pen.lit(C.trim), 1, 0) + seam([[0, SY - 24], [1, WY]], 1.7, pen.held(C.outfit), 0.8); }, skirts: [x => ({ y0: x.WY, y1: x.H0 - 92, flare: 16, from: 0, to: 360, col: x.C.outfit, hem: x.C.trim, trail: 30, folds: 5 })], belt: 'boot' },
  // townswoman: blouse, long skirt, shawl
  dress: { sleeves: 'loose', sleeveTo: 0.88, pants: 'dark', boot: 0.7, inner: x => x.patch([[-26, x.SY + 24], [26, x.SY + 24], [0, x.SY - 14]], x.C.skin) + x.seam([[0, x.SY - 14], [0, x.WY]], 1.8, x.pen.held(x.C.outfit), 0.8), skirts: [x => ({ y0: x.WY, y1: 40, flare: 34, from: 0, to: 360, col: x.S.apron ?? x.C.dark, hem: x.C.trim, trail: 50, folds: 7 })], belt: 'trim', overArms: x => { const { pen, S, T3, PT, SY, ty, C } = x, col = S.shawl ?? C.trim, a = [-90, -60, -30, 0, 30, 60, 90].map(q => q - ty), u = a.map(q => PT(T3(q, SY + 17, 1.12))), front = (q: number) => Math.max(0, Math.cos(q * RAD)), d = a.map(q => PT(T3(q, SY - 30 - 50 * front(q) ** 2 - 40 * Math.max(0, -Math.cos(q * RAD)), 1.42 - 0.2 * front(q)))); return pen.cel(smoothPath([...u, ...d.reverse()], true, 0.55), col, { off: [-9, -5], w: 2.6, inner: pen.ln(smoothPath(d, false, 0.55), 5, pen.lit(shade(col, 0.25))) + x.seam([[8, SY + 6], [4, SY - 40], [0, SY - 74]], 2, pen.held(col), 0.9) }); } },
  // diver of the lighthouse: jointed pressure suit, corselet with bolts, lead weights
  exo: { plate: true, short: true, sleeves: 'loose', pants: 'outfit', loose: true, boot: 0.62, glove: true, bracer: 'boot', cuffTrim: true, segment: true, inner: x => [10, 24, 38].map(d => x.seam([[-88, x.WY + d], [0, x.WY + d - 5], [88, x.WY + d]], 2, x.pen.held(x.C.outfit), 0.9)).join('') + [-8, -24].map(d => x.seam([[-88, x.WY + d], [0, x.WY + d - 4], [88, x.WY + d]], 2, x.pen.held(x.C.outfit), 0.8)).join(''),
    over: x => { const { pen, T, SY, CY, C, see } = x, L: [number, number][] = [[-86, SY + 8], [0, SY + 14], [86, SY + 8], [84, SY - 34], [58, CY - 6], [22, CY - 30], [0, CY - 36], [-22, CY - 30], [-58, CY - 6], [-84, SY - 34]], off = see(0) < -0.2 ? 180 : 0, P = L.map(([a, y]) => T(a + off, y, 1.08)), bolt = ([a, y]: [number, number]) => { if (see(a + off) < 0.12) return ''; const p = T(a + off, y, 1.09); return `<circle cx="${f(p[0])}" cy="${f(p[1])}" r="4.6" fill="${pen.lit(C.trim)}" stroke="${INK}" stroke-width="1.6"/>`; };
      return pen.cel(smoothPath(P, true, 0.7), shade(C.outfit, 0.1), { off: [-12, -8], w: 2.7, inner: x.seam([[off - 30, SY - 8], [off - 26, CY - 6]], 5, pen.lit(C.dark)) + x.seam([[off + 30, SY - 8], [off + 26, CY - 6]], 5, pen.lit(C.dark)) }) + ([[-70, SY - 40], [-44, CY - 2], [-15, CY - 22], [15, CY - 22], [44, CY - 2], [70, SY - 40]] as [number, number][]).map(bolt).join(''); },
    belt: 'boot', beltGear: x => { const { pen, T, WY, see, C } = x; return [-64, -34, 34, 64].map(a => { if (see(a) < 0.1) return ''; const p = T(a, WY - 6, 1.1), w = 10 * see(a); return pen.cel(pen.poly([[p[0] - w, p[1] - 9], [p[0] + w, p[1] - 9], [p[0] + w * 1.05, p[1] + 17], [p[0] - w * 1.05, p[1] + 17]]), C.metal, { off: [-3, -3], w: 2.1, flat: true }); }).join(''); } },
  // storm shepherd: long tunic under a wide shawl of rain
  shepherd: { sleeves: 'loose', sleeve: 'dark', pants: 'dark', loose: true, boot: 0.68, bracer: 'boot', inner: x => x.wrapP(x.H0 - 50, x.WY - 4, mix(x.C.dark, x.C.outfit, 0.2), 1.1), skirts: [x => ({ y0: x.WY, y1: 118, flare: 26, from: 16, to: 344, col: mix(x.C.outfit, x.C.dark, 0.35), hem: x.C.trim, trail: 44, folds: 5 })], belt: 'boot',
    overArms: x => { const { pen, S, C, T3, PT, SY, WY, ty, B, t, pose } = x, a = Array.from({ length: 13 }, (_, i) => -90 + i * 15 - ty), fr = (q: number) => Math.max(0, Math.cos(q * RAD)), u = a.map(q => PT(T3(q, SY + 18, 1.1))), low = (q: number, k: number): V3 => { const y = lp(SY + 18, WY - 34 - 34 * fr(q) ** 1.5 - 20 * Math.max(0, -Math.cos(q * RAD)), k), r = T3(q, Math.max(y, WY + 4), 1), w = 1 + 0.62 * Math.sin(Math.min(1, k * 1.15) * Math.PI / 2), sw = Math.sin(t * 1.9 + q * 0.06) * 5 * pose.wind * k; return [r[0] * w + sw, y + Math.sin(q * 0.13) * 5 * k, r[2] * (w * 0.96) + sw]; }, hem = a.map(q => PT(low(q, 1)));
      let inn = ''; const pc = S.patternCol ?? C.trim; let i = 0; for (let k = 0.24; k < 0.95; k += 0.15) for (let q = -84 + (i % 2) * 9; q < 88; q += 17) { i++; if (hash(i * 2.9) < 0.15) continue; inn += motif(pen, S.pattern ?? 'rain', PT(low(q - ty, k)), i, pc, S.shawl ?? C.outfit); } void B;
      for (const q of [-62, -28, 14, 50]) inn += pen.ln(smoothPath([0.3, 0.6, 1].map(k => PT(low(q - ty, k))), false, 0.6), 1.7, pen.held(S.shawl ?? C.outfit), 0.55);
      return pen.cel(smoothPath([...u, ...hem.slice().reverse()], true, 0.5), S.shawl ?? C.outfit, { off: [-13, -7], w: 2.9, inner: inn + pen.ln(smoothPath(hem, false, 0.5), 13, pen.lit(C.trim)) + pen.ln(smoothPath(hem, false, 0.5), 2, pen.held(C.trim)) }); } },
  // faceless guards
  guard: { sleeves: 'fit', pants: 'dark', boot: 0.62, glove: true, bracer: 'metal', pauldron: 'round', inner: x => both(k => x.seam([[k * 16, x.SY + 10], [k * 14, x.WY], [k * 18, x.H0 - 20]], 3.4, x.pen.lit(x.C.trim))) + x.seam([[0, x.SY + 8], [0, x.H0 - 30]], 2, x.pen.held(x.C.outfit)), skirts: [x => ({ y0: x.WY, y1: 168, flare: 20, from: 12, to: 348, col: x.C.outfit, hem: x.C.trim, trail: 40, folds: 4 })], belt: 'boot', over: x => emblem(x, 'wave', x.SY - 44, 0.9), collar: x => flaps(x, 12, 16, x.C.outfit, x.C.trim) },
  // the Sovereign
  sovereign: { plate: true, sleeves: 'fit', sleeve: 'dark', pants: 'dark', boot: 0.66, bracer: 'metal', glove: true, pauldron: 'spike', greave: true, inner: x => x.patch([[-14, x.SY + 10], [14, x.SY + 10], [14, x.H0 - 40], [-14, x.H0 - 40]], x.c.cloak) + both(k => x.seam([[k * 15, x.SY + 8], [k * 15, x.H0 - 36]], 4, x.pen.lit(x.C.trim))), over: x => { const { pen, view, T3, K, see, C, c, SY } = x, v = see(0); let o = plateChest(x, x.CY - 30, C.metal, C.trim); if (v > 0.12) { const p = view.p(T3(0, SY - 40, 1.12)), X = view.v(K.x), U = view.v(K.y), m = (a: number, b: number): Pt => [p.x + X.x * a + U.x * b, p.y + X.y * a + U.y * b]; o += pen.cel(mp(m, 'M0 25L21 12L21 -12L0 -25L-21 -12L-21 12Z'), C.trim, { off: [-5, -5], w: 2.4 }) + pen.cel(mp(m, 'M0 14L12 7L12 -7L0 -14L-12 -7L-12 7Z'), c.energy ?? C.accent, { off: [-4, -4], w: 2 }) + pen.glow(p.x, p.y, 48, 0.35 + 0.5 * x.pose.power); } return o; }, skirts: [x => ({ y0: x.WY, y1: 60, flare: 22, from: 20, to: 340, col: x.c.tunic ?? x.C.outfit, hem: x.C.trim, trail: 40, folds: 5 })], straps: false, belt: 'trim', beltGear: x => { const { pen, view, C, c, T3, pose, H0, WY, t } = x, a = view.p(T3(-15, WY - 10, 1.12)), b = view.p(T3(15, WY - 10, 1.12)), d = 210 - pose.hip * 0.4, sw = Math.sin(t * 1.5) * 3 * (1 + pose.wind), k = Math.max(0, x.see(0)); void H0; return k < 0.15 ? '' : pen.cel(`M${f(a.x)} ${f(a.y)}L${f(b.x)} ${f(b.y)}L${f(b.x + 6 + sw)} ${f(b.y + d)}L${f((a.x + b.x) / 2 + sw)} ${f(b.y + d + 20)}L${f(a.x - 6 + sw)} ${f(b.y + d)}Z`, c.cloakLining ?? C.accent, { off: [-7, -3], w: 2.6, inner: pen.ln(`M${f(a.x + 5)} ${f(a.y)}L${f(a.x + sw)} ${f(b.y + d - 8)}L${f((a.x + b.x) / 2 + sw)} ${f(b.y + d + 8)}L${f(b.x + sw)} ${f(b.y + d - 8)}L${f(b.x - 5)} ${f(b.y)}`, 4, pen.lit(C.trim)) }); } },
};
