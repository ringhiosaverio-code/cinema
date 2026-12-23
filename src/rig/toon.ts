import type { CharacterBible } from '../bible/types';
import { blinkAmt, clamp, mix, noise, shade, TAU } from '../core/math';
import type { Pose } from './pose';
import { f, Pt, smoothPath } from './svg';
import { toonSpec, ToonSpec } from '../characters/toonspec';

/**
 * TOON – drawn-cartoon character renderer. No jointed puppet parts: every frame the whole figure is re-drawn from the
 * pose as continuous shapes with variable-weight ink, two-tone cel shading and a head that really turns in 3/4 view.
 * Same contract as Rig: render(pose, t) is a pure function.
 */
const INK = '#17101c';
const D = Math.PI / 180;
const lp = (a: number, b: number, k: number) => a + (b - a) * k;
const lpt = (a: Pt, b: Pt, k: number): Pt => [lp(a[0], b[0], k), lp(a[1], b[1], k)];
let UID = 0;

interface CelOpts { sh?: string; off?: Pt; w?: number; ink?: string; inner?: string; op?: number }

export class ToonRig {
  svg: SVGSVGElement;
  /** screen anchors of glowing parts (rig px), refreshed by render() */
  anchors: { eyes: Pt[]; chest: Pt; hands: Pt[] } = { eyes: [], chest: [200, 240], hands: [] };
  /** extras seen from behind */
  backView = false;
  private g: SVGGElement; private n = 0; private p: string; private S: ToonSpec;
  constructor(public bible: CharacterBible, private opts: { title?: string; plain?: boolean } = {}) {
    this.p = `t${++UID}-`; this.S = { ...toonSpec(bible.id), ...(opts.plain ? { goggles: undefined, scar: false, browCol: undefined, metal: undefined, beard: toonSpec(bible.id).beard ? shade(bible.colors.hair, -0.15) : undefined } : {}) };
    this.svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    this.svg.setAttribute('viewBox', '0 0 400 800'); this.svg.setAttribute('xmlns', 'http://www.w3.org/2000/svg');
    this.svg.setAttribute('role', 'img'); this.svg.setAttribute('aria-label', opts.title ?? bible.name); this.svg.style.overflow = 'visible';
    const a = bible.colors.accent ?? bible.colors.energy ?? '#fff';
    this.svg.innerHTML = `<defs><radialGradient id="${this.p}glow"><stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset=".3" stop-color="${a}" stop-opacity=".6"/><stop offset="1" stop-color="${a}" stop-opacity="0"/></radialGradient></defs><g></g>`;
    this.g = this.svg.querySelector('g')!;
  }

  // ------------------------------------------------------------------ drawing primitives
  /** ink outline (heavier on the shadow side) + flat colour + hard-edged shadow */
  private cel(d: string, base: string, o: CelOpts = {}) {
    const id = `${this.p}c${this.n++}`, w = o.w ?? 3, ink = o.ink ?? INK, [ox, oy] = o.off ?? [-9, -7], sh = o.sh ?? this.sh(base);
    return `<clipPath id="${id}"><path d="${d}"/></clipPath><path d="${d}" fill="${ink}" stroke="${ink}" stroke-width="${f(w * 1.7)}" stroke-linejoin="round" transform="translate(${f(w * 0.3)} ${f(w * 0.36)})"/>`
      + `<path d="${d}" fill="${sh}"/><g clip-path="url(#${id})"><path d="${d}" fill="${base}" transform="translate(${ox} ${oy})"/>${o.inner ?? ''}</g>`
      + `<path d="${d}" fill="none" stroke="${ink}" stroke-width="${f(w)}" stroke-linejoin="round"/>`;
  }
  private sh(c: string) { return mix(shade(c, -0.34), '#3a2270', 0.2); }
  private ln(d: string, w = 2, c = INK, op = 1) { return `<path d="${d}" fill="none" stroke="${c}" stroke-width="${f(w)}" stroke-linecap="round" stroke-linejoin="round"${op < 1 ? ` opacity="${f(op)}"` : ''}/>`; }
  private fl(d: string, c: string, op = 1) { return `<path d="${d}" fill="${c}"${op < 1 ? ` opacity="${f(op)}"` : ''}/>`; }
  private poly(p: Pt[], close = true) { return 'M' + p.map(q => `${f(q[0])} ${f(q[1])}`).join('L') + (close ? 'Z' : ''); }

  /** one continuous tapered limb through three joints; w = half-widths at start, upper bulge, middle, lower bulge, end */
  private limb(a: Pt, b: Pt, c: Pt, w: [number, number, number, number, number], from = 0, to = 1) {
    const N = 14, P: Pt[] = [], W: number[] = [];
    for (let i = 0; i <= N; i++) {
      const s = lp(from, to, i / N);
      // rounded joint: blend the two bones around the middle
      const r = 0.13; let q: Pt;
      if (s < 0.5 - r) q = lpt(a, b, s * 2); else if (s > 0.5 + r) q = lpt(b, c, s * 2 - 1);
      else { const k = (s - 0.5 + r) / (2 * r), A = lpt(a, b, 1 - 2 * r), C = lpt(b, c, 2 * r); q = lpt(lpt(A, b, k), lpt(b, C, k), k); }
      P.push(q); const x = s * 4, j = Math.min(3, Math.floor(x)), k = x - j, e = k * k * (3 - 2 * k); W.push(lp(w[j], w[j + 1], e));
    }
    const L: Pt[] = [], R: Pt[] = [];
    P.forEach((q, i) => { const u = P[Math.max(0, i - 1)], v = P[Math.min(N, i + 1)], dx = v[0] - u[0], dy = v[1] - u[1], l = Math.hypot(dx, dy) || 1; L.push([q[0] - dy / l * W[i], q[1] + dx / l * W[i]]); R.push([q[0] + dy / l * W[i], q[1] - dx / l * W[i]]); });
    return smoothPath([...L, ...R.reverse()], true, 0.5);
  }

  // ------------------------------------------------------------------ frame
  render(pose: Pose, t: number) {
    this.n = 0;
    const { bible: b, S } = this, c = b.colors, P = b.proportions, m = b.motion, look = b.look;
    const mask = S.head === 'mask';
    const C = { outfit: c.outfit ?? c.tunic, dark: c.outfitDark ?? c.cloakDark, trim: c.trim ?? c.gold, accent: c.accent ?? c.energy, boot: c.boot ?? c.armor, skin: c.skin ?? c.mask, hair: c.hair ?? '#000', metal: S.metal ?? c.armor ?? c.outfit };
    const outfit = mask ? 'robe' : look!.outfit;
    const fem = S.fem ? 1 : 0, big = P.sw > 80, kid = S.hk > 1.15;
    const breath = Math.sin(t * TAU * (m.breathRate || 0.2)) * (m.breathAmp || 1) + pose.breathBoost;

    // ---- orientation: nobody stands flat to the camera; the body follows the look in 3/4 view
    const yw = clamp(pose.headYaw * 1.15 + pose.bodyYaw + 0.24 * Math.tanh(pose.headYaw * 9 + S.face * 0.9), -1.15, 1.15);
    const th = yw * 0.72, ph = th * 0.8, dir = Math.tanh(yw * 5), sn = Math.sin(ph), cs = Math.cos(ph);
    const walk = pose.walk, wd = pose.walkDir, wp = pose.phase;
    const drop = pose.crouch * 74 + pose.sit * 104, up = pose.bob - pose.float - Math.abs(Math.cos(wp)) * 8 * walk;

    const hk = S.hk, HIP = kid ? 474 : fem ? 424 : 430, SH = kid ? 246 : 216, sw = P.sw * (fem ? 0.8 : big ? 1.12 : 0.98) * (kid ? 0.92 : 1), cw = P.cw * (fem ? 0.8 : big ? 1.06 : 0.96), ww = P.ww * (fem ? 0.74 : big ? 1.06 : 0.92), hw = P.hw * (fem ? 0.98 : 0.92);
    const hipX = 200 + dir * 9 * (1 - walk) * (1 - pose.sit), hy = HIP + drop + up;
    const tilt = (pose.torsoTilt - dir * 2.6 * (1 - pose.sit) + wd * walk * 4 + Math.sin(wp) * walk * 1.5) * D, ct = Math.cos(tilt), st = Math.sin(tilt);
    /** body space (x from the spine, y absolute) -> frame */
    const B = (x: number, y: number): Pt => { const dy = y - HIP; return [hipX + pose.lean * (1 - (y - SH) / (HIP - SH) * 0.6) + x * ct - dy * st, hy + x * st + dy * ct]; };
    const hwAt = (y: number) => { const k = clamp((y - SH) / (HIP - SH)); return k < 0.24 ? lp(sw, cw, k / 0.24) : k < 0.62 ? lp(cw, ww, (k - 0.24) / 0.38) : lp(ww, hw, (k - 0.62) / 0.38); };
    /** point on the torso surface: u = -1 (screen-left side) .. 0 front centre .. 1 */
    const T = (u: number, y: number): Pt => B(hwAt(y) * Math.sin(clamp(u * 1.45 + ph, -1.52, 1.52)), y);
    const bw = (y: number) => hwAt(y) * (0.86 + 0.14 * cs);

    // ---- legs
    const FLOOR = 770, legL = (FLOOR - 14 - HIP) / 2 + 3, legs: Record<string, string> = {}; const knees: Pt[] = [], feet: Pt[] = [];
    const LW = P.leg * (fem ? 0.86 : big ? 1.2 : 1);
    for (const s of [-1, 1]) {
      const near = s * dir < 0;
      const h0: Pt = [hipX + s * hw * 0.5 * cs, hy - 2];
      const wa = wp + (s > 0 ? Math.PI : 0), sp = (pose.spread * 1.15 + hw * 0.42 + pose.crouch * 34) * (1 - walk * 0.75 * Math.abs(wd));
      let ax = 200 + s * sp + Math.sin(wa) * 86 * walk * wd, ay = FLOOR - 14 - pose.float - Math.max(0, Math.cos(wa)) * 26 * walk - (near ? 0 : 5);
      if (pose.float > 8) { const k = clamp(pose.float / 30); ay = lp(ay, hy + legL * 1.86 - (near ? 0 : 26), k); ax = lp(ax, 200 + s * 16 + Math.sin(t * 1.6 + s) * 4, k); }
      const dx = ax - h0[0], dy = ay - h0[1], d = Math.max(20, Math.hypot(dx, dy)), h = Math.sqrt(Math.max(0, legL * legL - d * d / 4));
      const kd = lp(s * 0.5, dir, Math.min(1, Math.abs(dir) * (0.5 + walk * 0.5) + (pose.float > 8 ? 0.3 : 0)));
      let k: Pt = [(h0[0] + ax) / 2 + kd * h * 0.8, (h0[1] + ay) / 2 + 4];
      if (pose.sit > 0) { k = lpt(k, [hipX + s * (hw * 0.5 + 30), hy + 46], pose.sit); ax = lp(ax, 200 + s * (hw * 0.5 + 24), pose.sit); ay = lp(ay, FLOOR - 14, pose.sit); }
      knees.push(k); const a: Pt = [ax, ay]; feet.push(a);
      const legCol = mix(C.dark, C.outfit, outfit === 'tunic' ? 0.2 : outfit === 'suit' ? 0.85 : 0.35), base = near ? legCol : this.sh(legCol);
      let o = this.cel(this.limb(h0, k, a, [27 * LW, 24 * LW, 17 * LW, 16 * LW, 10.5 * LW]), base, { off: [-8 * LW, 0] });
      // boot: shaft + foot pointing where the body faces
      const bc = near ? C.boot : this.sh(C.boot), fd = Math.abs(dir) > 0.3 ? dir : s * 0.4, L = 42 * (kid ? 0.85 : fem ? 0.88 : 1) * (0.55 + 0.45 * Math.abs(fd));
      const toe = walk * Math.max(0, -Math.sin(wa) * Math.sign(wd || 1)) * 10, hang = pose.float > 8 ? 12 : 0;
      const ft = smoothPath([[ax - fd * 14 - 3, ay - 16], [ax + fd * 9 + 6 * Math.abs(fd), ay - 15], [ax + fd * L * 0.8, ay + 1 + hang], [ax + fd * (L + 8), ay + 10 + hang], [ax + fd * (L + 6), ay + 16 + hang], [ax + fd * 6, ay + 16 + hang * 0.4], [ax - fd * 16, ay + 16 - toe], [ax - fd * 19, ay + 4 - toe]], true, 0.6);
      o += this.cel(ft, bc, { off: [-3, -8] });
      const cuff = S.boot ?? 0.62;
      o += this.cel(this.limb(h0, k, a, [27 * LW, 24 * LW, 18.5 * LW, 18.5 * LW, 13.5 * LW], cuff, 1), bc, { off: [-7 * LW, 0] });
      const q = lpt(k, a, (cuff - 0.5) * 2 + 0.03), q2 = lpt(k, a, (cuff - 0.5) * 2 + 0.13), W = 19.5 * LW;
      o += this.cel(this.poly([[q[0] - W, q[1] - 2], [q[0] + W, q[1] - 2], [q2[0] + W * 0.94, q2[1]], [q2[0], q2[1] + 5], [q2[0] - W * 0.94, q2[1]]]), C.trim, { off: [-10, 0], w: 2.2 });
      legs[near ? 'near' : 'far'] = o;
      if (Math.abs(dir) < 1e-3) legs[s < 0 ? 'near' : 'far'] = o;
    }

    // ---- arms
    const UL = (kid ? 84 : 102) * (big ? 1.08 : 1), FL = (kid ? 78 : 94) * (big ? 1.08 : 1), A = P.arm * (fem ? 0.78 : big ? 1.06 : 0.96) * (kid ? 0.95 : 1);
    const arms: { d: string; near: boolean; high: boolean }[] = []; this.anchors.hands = [];
    for (const s of [-1, 1]) {
      const near = s * dir <= 0, L = s < 0, sh = L ? pose.shL : pose.shR, el = L ? pose.elL : pose.elR, wr = L ? pose.wrL : pose.wrR, grip = L ? pose.gripL : pose.gripR;
      const swing = -Math.sin(wp + (s > 0 ? Math.PI : 0)) * walk;
      const rest = clamp(1 - Math.abs(sh) / 40) * clamp(1 - Math.abs(el) / 60) * (1 - walk), a0 = (sh * -s + rest * -s * (near ? 7 : 4) + swing * 26 * wd) * D, a1 = a0 + ((el - rest * (near ? 20 : 12)) * -s - wd * Math.max(0, swing * wd) * 24 - 5 * dir) * D, a2 = a1 + wr * -s * D;
      const S0 = B(s * (sw - 13 * A) * (0.84 + 0.16 * cs) + sn * 10, SH + 12 - breath * 0.8 + (near ? 2 : -2));
      const E: Pt = [S0[0] - Math.sin(a0) * UL, S0[1] + Math.cos(a0) * UL], W: Pt = [E[0] - Math.sin(a1) * FL, E[1] + Math.cos(a1) * FL];
      this.anchors.hands.push([W[0] - Math.sin(a1) * 18, W[1] + Math.cos(a1) * 18]);
      const crys = !!look?.crystalArm && !L, sleeve = crys ? C.accent : C.outfit;
      let o = '';
      if (pose.power > 0.02 && (look?.glow || mask)) o += `<circle cx="${f(W[0] - Math.sin(a1) * 18)}" cy="${f(W[1] + Math.cos(a1) * 18)}" r="${f(60 + 8 * Math.sin(t * 7 + s))}" fill="url(#${this.p}glow)" opacity="${f(clamp(pose.power))}"/>`;
      if (pose.prop > 0.5 && !L) o += this.S.radio ? `<g transform="translate(${f(W[0])} ${f(W[1])}) rotate(${f(a2 / D)})">${this.ln('M9 30L22 74', 3.6)}${this.cel('M-15 0L15 0L15 42L-15 42Z', '#c8542e', { off: [-5, -5] })}${this.ln('M-8 10L8 10M-8 17L8 17M-8 24L8 24', 2.6)}</g>` : this.sword(W, a2, C);
      o += this.hand(W, a2, s, grip, mask ? c.armorDark : crys ? C.accent : C.skin, (kid ? 0.98 : fem ? 1.0 : big ? 1.42 : 1.2), C);
      const lw: [number, number, number, number, number] = [19 * A, 18.5 * A, 14 * A, 14.5 * A, 10 * A];
      const bare = outfit === 'tunic' && !kid ? 0.42 : 1;
      if (bare < 1) o += this.cel(this.limb(S0, E, W, lw), C.skin, { off: [-6 * A, -2] });
      o += this.cel(this.limb(S0, E, W, outfit === 'robe' ? [19 * A, 19 * A, 17 * A, 21 * A, 25 * A] : lw, 0, outfit === 'robe' ? 0.97 : bare < 1 ? bare : 0.96), sleeve, { off: [-7 * A, -3], inner: crys ? this.ln(this.poly([S0, lpt(S0, E, 0.6), [E[0] + 6, E[1] - 8], lpt(E, W, 0.5)], false), 2.4, '#fff', 0.8) : '' });
      // elbow crease
      const cr = lpt(S0, E, 0.9); if (Math.abs(el) > 24 && !crys) o += this.ln(`M${f(cr[0] - 6 * A)} ${f(cr[1] + 2)}q${f(6 * A)} ${f(5 * A)} ${f(11 * A)} -1`, 1.8, INK, 0.7);
      if (!crys) {
        if (outfit === 'robe') o += this.ln(this.poly([this.off(E, W, 0.9, 23.5 * A), this.off(E, W, 0.94, 0), this.off(E, W, 0.9, -23.5 * A)], false), 4.5, C.trim);
        else if (outfit === 'armor' || outfit === 'suit' || outfit === 'coat' || bare < 1) o += this.cel(this.limb(E, lpt(E, W, 0.72), W, [15.5 * A, 15.5 * A, 14 * A, 13 * A, 12.4 * A], 0.62, 0.98), outfit === 'armor' ? C.metal : outfit === 'coat' ? C.dark : C.boot, { off: [-6, 0], w: 2.6, inner: this.ln(this.poly([this.off(E, W, 0.52, 18 * A), this.off(E, W, 0.52, -18 * A)], false), 4, C.trim) });
      }
      if (outfit === 'armor' || mask) o += this.pauldron(S0, a0, A * (mask && L ? 1.22 : 1), s, C, mask);
      if (look?.shield && L) o += this.shield(lpt(E, W, 0.55), C, dir);
      arms.push({ d: o, near, high: W[1] < B(0, SH - 24)[1] });
    }

    // ---- torso
    const pts: Pt[] = [[13, SH - 24], [28, SH - 13], [bw(SH) - 12, SH - 6], [bw(SH) - 1, SH + 10], [bw(SH + 52), SH + 52], [bw(lp(SH, HIP, 0.62)), lp(SH, HIP, 0.62)], [bw(HIP), HIP], [bw(HIP) * 0.9, HIP + 16]];
    const br = 1 + breath * 0.007, tor = smoothPath([...pts.map(([x, y]) => B(x * br, y)), ...pts.slice().reverse().map(([x, y]) => B(-x * br, y))], true, 0.62);
    const WY = lp(SH, HIP, 0.66), up2 = (us: [number, number][]) => us.map(([u, y]) => T(u, y));
    const metal = outfit === 'armor' || mask; let inner = '';
    if (outfit === 'coat' || outfit === 'robe') {
      inner += this.fl(this.poly(up2([[-0.3, SH - 24], [0.3, SH - 24], [0.03, WY]])), mask ? c.armorDark : mix(C.trim, '#ffffff', fem ? 0.35 : 0.1)) + this.fl(this.poly(up2([[0.0, SH - 24], [0.3, SH - 24], [0.03, WY]])), INK, 0.18)
        + this.ln(this.poly(up2([[-0.32, SH - 22], [0.02, WY + 4], [0.32, SH - 22]]), false), 7, C.trim) + this.ln(this.poly(up2([[-0.37, SH - 22], [-0.03, WY + 6], [-0.03, HIP + 20]]), false), 2.2);
    } else if (outfit === 'suit') {
      inner += this.fl(this.poly(up2([[-1, SH - 20], [-0.45, SH - 20], [-0.3, SH + 66], [-0.62, HIP], [-1.2, HIP]])), C.boot, 0.9) + this.fl(this.poly(up2([[1.2, SH - 20], [0.45, SH - 20], [0.3, SH + 66], [0.62, HIP], [1.2, HIP]])), C.boot, 0.9)
        + [-1, 1].map(k => this.ln(this.poly(up2([[k * 0.45, SH - 20], [k * 0.3, SH + 66], [k * 0.62, HIP + 10]]), false), 3.6, C.trim)).join('') + this.ln(this.poly(up2([[0, SH - 16], [0, HIP]]), false), 2, INK, 0.55);
    } else if (outfit === 'tunic') {
      inner += this.fl(this.poly(up2([[-0.24, SH - 26], [0.24, SH - 26], [0, SH + 34]])), C.skin) + this.ln(this.poly(up2([[-0.25, SH - 24], [0, SH + 36], [0.25, SH - 24]]), false), 5, C.trim) + this.ln(this.poly(up2([[0, SH + 36], [0.02, WY]]), false), 1.8, INK, 0.6);
    }
    if (this.backView) inner = this.ln(this.poly(up2([[0, SH], [0, HIP]]), false), 2, INK, 0.4);
    let torso = this.cel(tor, C.outfit, { off: [-12, -4], inner });
    if (metal) {
      const top = SH - 8, bot = SH + 84, pl = smoothPath([T(-0.8, top), T(0, top + 9), T(0.8, top), T(1.0, SH + 40), T(0.82, bot - 8), T(0, bot + 9), T(-0.82, bot - 8), T(-1.0, SH + 40)], true, 0.45);
      torso += this.cel(pl, C.metal, { off: [-14, -10], inner: this.fl(smoothPath([T(-0.75, SH + 4), T(-0.35, SH + 6), T(-0.42, SH + 40), T(-0.78, SH + 34)], true, 0.5), '#fff', 0.28) + this.ln(this.poly(up2([[0, SH], [0, bot + 6]]), false), 2.4, INK, 0.6) + this.ln(smoothPath([T(-0.86, bot - 16), T(0, bot + 1), T(0.86, bot - 16)], false, 0.6), 4.5, C.trim) });
      for (const y of [SH + 104, SH + 124]) if (y < WY) torso += this.ln(smoothPath([T(-0.8, y - 4), T(0, y + 5), T(0.8, y - 4)], false, 0.6), 2, INK, 0.55);
    }
    torso += this.mark(look?.mark ?? (mask ? 'hex' : 'none'), T(outfit === 'coat' || outfit === 'robe' && !mask ? -0.42 : 0, SH + 36), C, cs); this.anchors.chest = T(0, SH + 36);
    // ---- skirt / coat tails
    const sway = Math.sin(t * 1.9) * 5 * (0.4 + pose.wind * 1.6) + wd * walk * -16 + Math.sin(wp * 2) * 5 * walk;
    const fm = (feet[0][0] + feet[1][0]) / 2 - 200;
    const skirt = (len: number, flare: number, open: number, col: string, trim: boolean) => {
      const y0 = WY, w0 = bw(WY) + 3, y1 = Math.min(FLOOR - 6 - pose.float * 0.6, len + drop * (len > 700 ? 0.1 : 0.7) + up * (len > 700 ? 0.3 : 1)), w1 = hw * cs + flare + pose.crouch * 18 + walk * Math.abs(wd) * 14 + (feet[1][0] - feet[0][0]) * 0.1;
      const L0 = B(-w0, y0), R0 = B(w0, y0), LH = B(-bw(HIP) - 6, HIP + 6), RH = B(bw(HIP) + 6, HIP + 6), mx = hipX + sway + fm * 0.6, wv = (k: number) => Math.sin(t * 2.3 + k * 2.1) * 3 * (0.3 + pose.wind) + (k % 2 ? 5 : -3);
      const part = (u0: number, u1: number) => {
        const X = (u: number) => mx + w1 * u, top0 = lpt(L0, R0, (u0 + 1) / 2), top1 = lpt(L0, R0, (u1 + 1) / 2), h0 = lpt(LH, RH, (u0 + 1) / 2), h1 = lpt(LH, RH, (u1 + 1) / 2), hem: Pt[] = [];
        for (let i = 0; i <= 5; i++) hem.push([X(lp(u0, u1, i / 5)), y1 + wv(i + u0 * 3)]);
        const d = `M${f(top0[0])} ${f(top0[1])}Q${f(h0[0])} ${f(h0[1])} ${f(hem[0][0])} ${f(hem[0][1])}` + smoothPath(hem, false, 0.6).replace(/^M[^C]*/, '') + `Q${f(h1[0])} ${f(h1[1])} ${f(top1[0])} ${f(top1[1])}Z`;
        const folds = [0.25, 0.5, 0.78].map((k, i) => { const u = lp(u0, u1, k), a = lpt(lpt(LH, RH, (u + 1) / 2), [X(u), y1], 0.25 + i * 0.09); return this.fl(`M${f(a[0])} ${f(a[1])}Q${f(lp(a[0], X(u), 0.5) + 3)} ${f(lp(a[1], y1, 0.5))} ${f(X(u) - 5)} ${f(y1 + 14)}L${f(X(u) + 9)} ${f(y1 + 14)}Z`, INK, 0.2); }).join('');
        return this.cel(d, col, { off: [-13, -3], inner: folds + (trim ? this.ln(smoothPath(hem.map(([x, y]) => [x, y - 5] as Pt), false, 0.6), 8, C.trim) : '') });
      };
      return open ? part(-1, -0.02 + sn * 0.5 - open) + part(-0.02 + sn * 0.5 + open, 1) : part(-1, 1);
    };
    let low = '', lowBack = '';
    if (mask) low = this.lap(pose, T, B, bw, WY, HIP, hy, hw, knees, feet, C, c, t, skirt);
    else if (outfit === 'robe') low = skirt(FLOOR - 16, 34, 0, C.outfit, true) + skirt(660, 2, 0.24, mix(C.outfit, C.dark, 0.35), true);
    else if (outfit === 'coat') { lowBack = this.cel(this.poly([B(-bw(WY), WY), B(bw(WY), WY), [hipX + 46 + sway, 600 + drop * 0.7 + up], [hipX - 46 + sway, 600 + drop * 0.7 + up]]), C.dark, {}); low = skirt(622, 26, 0.13, C.outfit, true); }
    else if (outfit === 'tunic') low = skirt(kid ? 556 : 536, 16, 0, C.outfit, true);
    else if (outfit === 'armor') low = [-0.86, -0.3, 0.26, 0.82].map((u, i) => { const a = T(u - 0.3, WY + 8), e = T(u + 0.3, WY + 8), k = B(0, HIP + 78 + (i % 2) * 8), x0 = a[0] + (a[0] - hipX) * 0.28 + sway * 0.4, x1 = e[0] + (e[0] - hipX) * 0.28 + sway * 0.4; return this.cel(`M${f(a[0])} ${f(a[1])}L${f(e[0])} ${f(e[1])}L${f(x1)} ${f(k[1] - 12)}L${f((x0 + x1) / 2)} ${f(k[1])}L${f(x0)} ${f(k[1] - 12)}Z`, i % 2 ? C.outfit : mix(C.metal, C.dark, 0.3), { off: [-6, -3], w: 2.6, inner: this.ln(`M${f(x0)} ${f(k[1] - 16)}L${f((x0 + x1) / 2)} ${f(k[1] - 5)}L${f(x1)} ${f(k[1] - 16)}`, 4, C.trim) }); }).join('');
    // belt
    const bl = smoothPath([T(-1.05, WY - 7), T(0, WY + 1), T(1.05, WY - 7), T(1.05, WY + 9), T(0, WY + 17), T(-1.05, WY + 9)], true, 0.4), bk = T(0, WY + 9);
    let belt = outfit === 'suit' ? '' : this.cel(bl, mask ? c.leather : outfit === 'robe' ? C.trim : shade(C.boot, 0.12), { off: [-10, -3], w: 2.4 }) + this.cel(this.poly([[bk[0] - 9 * cs, bk[1] - 9], [bk[0] + 9 * cs, bk[1] - 9], [bk[0] + 9 * cs, bk[1] + 9], [bk[0] - 9 * cs, bk[1] + 9]]), outfit === 'robe' ? C.accent : C.trim, { off: [-3, -3], w: 2 });
    if (outfit === 'robe' && !mask) { const s0 = T(0.5, WY + 10); belt += this.cel(`M${f(s0[0] - 8)} ${f(s0[1])}L${f(s0[0] + 8)} ${f(s0[1])}Q${f(s0[0] + 14 + sway)} ${f(s0[1] + 70)} ${f(s0[0] + 8 + sway * 2)} ${f(s0[1] + 128)}L${f(s0[0] - 12 + sway * 2)} ${f(s0[1] + 122)}Q${f(s0[0] - 6 + sway)} ${f(s0[1] + 60)} ${f(s0[0] - 8)} ${f(s0[1])}Z`, C.trim, { off: [-5, 0], w: 2.4 }); }

    // ---- head
    const nk = B(sn * 5, SH - 14), head = this.head(pose, t, th, C, hk, mask);
    const hx = nk[0] + sn * 7 + pose.headYaw * 3, chinY = nk[1] - (kid ? 6 : 14) * 1, hcy = chinY - 58 * hk + pose.headNod * 5 - breath * 0.8;
    const rot = pose.headTilt + tilt / D * 0.4 + pose.headNod * dir * 9, htf = `translate(${f(hx)} ${f(hcy)}) rotate(${f(rot)} 0 ${f(40 * hk)}) scale(${f(hk)})`;
    const eyeW = (q: Pt): Pt => { const r = rot * D, x = q[0] * hk, y = q[1] * hk - 40 * hk; return [hx + x * Math.cos(r) - y * Math.sin(r), hcy + 40 * hk + x * Math.sin(r) + y * Math.cos(r)]; };
    this.anchors.eyes = head.eyes.map(eyeW);
    const nw = (fem ? 13 : big ? 25 : kid ? 11 : 18), n0 = B(sn * 4, SH - 8), n1: Pt = [hx + sn * 2, hcy + 38 * hk];
    const neck = this.cel(`M${f(n1[0] - nw)} ${f(n1[1])}Q${f(n0[0] - nw * 0.96)} ${f(lp(n1[1], n0[1], 0.6))} ${f(n0[0] - nw * 1.6)} ${f(n0[1] + 2)}Q${f(n0[0])} ${f(n0[1] + 14)} ${f(n0[0] + nw * 1.6)} ${f(n0[1] + 2)}Q${f(n0[0] + nw * 0.96)} ${f(lp(n1[1], n0[1], 0.6))} ${f(n1[0] + nw)} ${f(n1[1])}Z`, mask ? c.leather : C.skin, { off: [-8, 24] });
    let collar = '';
    if ((outfit === 'coat' || S.collar) && !this.backView) for (const k of [-1, 1]) collar += this.cel(this.poly([T(k * 0.12, SH + 22), T(k * 0.3, SH - 26), [T(k * 0.62, SH - 28)[0], T(k * 0.62, SH - 30)[1] - 4], T(k * 0.72, SH - 6), T(k * 0.42, SH + 12)]), S.collar ? C.outfit : C.dark, { off: [-5, -4], w: 2.6 });
    else if (outfit === 'armor' || outfit === 'suit') collar = this.cel(smoothPath([[n0[0] - nw * 1.5, n0[1] - 14], [n0[0], n0[1] - 5], [n0[0] + nw * 1.5, n0[1] - 14], [n0[0] + nw * 1.75, n0[1] + 5], [n0[0], n0[1] + 14], [n0[0] - nw * 1.75, n0[1] + 5]], true, 0.5), outfit === 'armor' ? C.metal : C.boot, { off: [-6, -3], w: 2.6 });

    // ---- cape & wings
    let back = '';
    if (look?.cape || mask) back += this.cape(pose, t, mask ? c.cloak : S.cape ?? mix(C.outfit, C.accent, 0.5), mask ? 118 : 84, drop, hipX, hy - HIP, B, SH, sw, sway, FLOOR, mask);
    if (look?.wings) back += this.wings(pose, t, B, SH, C);
    const far = arms.find(a => !a.near)!, nearA = arms.find(a => a.near)!;
    const shadow = pose.float > 8 || mask ? '' : `<ellipse cx="${f(200 + fm)}" cy="776" rx="${f(78 + hw * 0.4)}" ry="8" fill="#120a18" opacity=".32"/>`;
    this.g.innerHTML = shadow + back + `<g transform="${htf}">${head.back}</g>` + (far.high ? '' : far.d) + lowBack + legs.far + legs.near + torso + low + belt + neck + collar
      + (nearA.high ? '' : nearA.d) + `<g transform="${htf}">${head.front}</g>` + (far.high ? far.d : '') + (nearA.high ? nearA.d : '');
  }

  private off(a: Pt, b: Pt, k: number, o: number): Pt { const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1; return [lp(a[0], b[0], k) - dy / l * o, lp(a[1], b[1], k) + dx / l * o]; }

  // ------------------------------------------------------------------ hands & props
  private hand(w: Pt, a: number, s: number, grip: number, col: string, k: number, _C: unknown) {
    const tf = `translate(${f(w[0])} ${f(w[1])}) rotate(${f(a / D)}) scale(${f(-s * k)} ${f(k)})`; // drawn with the thumb on +x (towards the body)
    let o: string;
    if (grip > 0.55) o = this.cel('M-9 -8C-15 2 -16 16 -11 24C-6 30 6 30 11 25C16 18 15 4 9 -8Z', col, { off: [-4, -4], w: 2.6 }) + this.ln('M-10 13Q-1 9 12 12M-5 14L-5 26M1 13L1 28M7 12L7 26', 1.7) + this.cel('M10 3C17 6 17 14 8 17C2 19 -3 17 -2 13C0 10 6 11 6 8Z', col, { off: [-2, -3], w: 2.2 });
    else {
      const sp = clamp((0.45 - grip) / 0.45) * 5, y = 36 - grip * 14;
      o = this.cel(`M8 2C17 8 22 15 ${f(20 + sp)} 26C${f(18 + sp)} 30 14 29 13 25L9 16Z`, col, { off: [-2, -3], w: 2.4 })
        + this.cel(`M-8 -8C-12 2 -13 10 -13 16L${f(-14 - sp)} ${f(y - 8)}C${f(-14 - sp)} ${f(y - 2)} ${f(-9 - sp)} ${f(y - 2)} -8 ${f(y - 7)}L-7 24L${f(-6.5 - sp * 0.3)} ${f(y + 2)}C-6 ${f(y + 8)} 0 ${f(y + 8)} 0 ${f(y + 1)}L0 25L${f(2 + sp * 0.4)} ${f(y)}C3 ${f(y + 6)} ${f(8 + sp * 0.4)} ${f(y + 5)} ${f(8 + sp * 0.3)} ${f(y - 2)}L8 22L${f(9.5 + sp)} ${f(y - 9)}C${f(11 + sp)} ${f(y - 4)} ${f(15 + sp)} ${f(y - 6)} ${f(14.5 + sp)} ${f(y - 11)}L12 10C12 4 10 -2 8 -8Z`, col, { off: [-4, -4], w: 2.6 });
    }
    return `<g transform="${tf}">${o}</g>`;
  }
  private sword(w: Pt, a: number, C: any) {
    return `<g transform="translate(${f(w[0])} ${f(w[1])}) rotate(${f(a / D)}) translate(0 13) rotate(-78)">${this.cel('M-7 -22L-7 -118L0 -140L7 -118L7 -22Z', '#dfe6ee', { off: [-7, 0], sh: '#8b97ab' })}${this.cel('M-20 -26L20 -26L20 -16L-20 -16Z', C.trim, { off: [-4, -3] })}${this.cel('M-4 -16L4 -16L4 22L-4 22Z', '#5a3a28', { off: [-3, 0] })}</g>`;
  }
  private shield(p: Pt, C: any, dir: number) {
    const sx = 0.9 - Math.abs(dir) * 0.12, r = (n: number) => `M${-n} 0A${n} ${n} 0 1 1 ${n} 0A${n} ${n} 0 1 1 ${-n} 0Z`;
    return `<g transform="translate(${f(p[0] - 8)} ${f(p[1])}) scale(${f(sx)} 1)">${this.cel(r(62), C.metal, { off: [-12, -12], w: 4 })}${[[50, 7, C.trim], [33, 6, C.accent], [16, 6, C.trim]].map(([q, w, c]) => `<circle r="${q}" fill="none" stroke="${INK}" stroke-width="${+w + 4}"/><circle r="${q}" fill="none" stroke="${c}" stroke-width="${w}"/>`).join('')}${this.fl('M-44 -30C-34 -46 -14 -54 4 -53C-16 -44 -32 -32 -40 -14Z', '#fff', 0.35)}</g>`;
  }
  private pauldron(s: Pt, a: number, k: number, side: number, C: any, spikes: boolean) {
    const sp = spikes ? [-24, -2, 20].map((x, i) => this.cel(`M${x - 8} -24L${x + side * 6} ${i === 1 ? -58 : -48}L${x + 9} -24Z`, C.trim, { off: [-4, 0], w: 2.4 })).join('') : '';
    return `<g transform="translate(${f(s[0])} ${f(s[1])}) rotate(${f(a / D * 0.55)}) scale(${f(k)})">${sp}${this.cel('M-30 6C-34 -20 -16 -33 2 -32C22 -31 34 -16 31 6C27 24 12 32 0 32C-13 32 -26 24 -30 6Z', C.metal, { off: [-9, -9], inner: this.fl('M-22 -6C-20 -18 -10 -24 0 -24C-8 -17 -13 -8 -14 2Z', '#fff', 0.4) + this.ln('M-30 10Q0 26 31 10', 5.5, C.trim) })}</g>`;
  }
  private mark(k: string, p: Pt, C: any, cs: number) {
    const g = (s: string) => `<g transform="translate(${f(p[0])} ${f(p[1])}) scale(${f(cs)} 1)">${s}</g>`, cir = (r: number, c: string) => `<circle r="${r}" fill="${c}" stroke="${INK}" stroke-width="2.2"/>`;
    if (k === 'ring') return g(cir(13, C.trim) + cir(7, C.accent) + '<circle cx="-2.5" cy="-2.5" r="2" fill="#fff"/>');
    if (k === 'wave') return g(this.ln('M-16 0Q-8 -13 0 0T16 0', 7.5) + this.ln('M-16 0Q-8 -13 0 0T16 0', 3.8, C.trim));
    if (k === 'bolt') return g(this.cel('M5 -19L-11 4L-1 4L-7 20L12 -4L2 -4Z', C.accent, { off: [-3, -2], w: 2.2 }));
    if (k === 'star') return g(this.cel('M0 -14L10 0L0 14L-10 0Z', C.trim, { off: [-4, -4], w: 2.2 }));
    if (k === 'hex') return g(this.cel('M0 -22L19 -11L19 11L0 22L-19 11L-19 -11Z', C.trim, { off: [-5, -5] }) + this.cel('M0 -13L11 -6L11 6L0 13L-11 6L-11 -6Z', C.accent, { off: [-4, -4], w: 2.2 }));
    return '';
  }

  // ------------------------------------------------------------------ cloth
  private cape(pose: Pose, t: number, col: string, hem: number, drop: number, hx: number, dy: number, B: (x: number, y: number) => Pt, SH: number, sw: number, sway: number, FLOOR: number, mask: boolean) {
    const L: Pt[] = [], R: Pt[] = [], N = 9, y1 = FLOOR - 26 - pose.float * 0.4 + (mask ? 24 : 0), a = B(-sw * 0.86, SH - 8), b = B(sw * 0.86, SH - 8), hh = hem + pose.sit * 50, w = 0.35 + pose.wind;
    for (let i = 0; i <= N; i++) { const s = i / N, q = Math.pow(s, 1.4), v = (Math.sin(t * 1.7 - s * 4.4) * 13 * w + noise(t * 0.7 + s * 2, 3) * 10 * w) * q + sway * q * 1.7; const y = lp(a[1], y1, s); L.push([lp(a[0], hx - hh, Math.pow(s, 0.7)) + v, y]); R.push([lp(b[0], hx + hh, Math.pow(s, 0.7)) + v * 1.2, y + 0 * dy * drop]); }
    const H: Pt[] = []; for (let i = 1; i < 8; i++) { const k = i / 8; H.push([lp(L[N][0], R[N][0], k), y1 + (i % 2 ? 13 : -5) + Math.sin(t * 2 + i) * 4 * w]); }
    const d = smoothPath([...L, ...H, ...R.reverse()], true, 0.55); R.reverse();
    const folds = [0.16, 0.36, 0.62, 0.84].map((k, i) => { const s0 = lpt(L[2], R[2], k), m = lpt(L[6], R[6], k), e = lpt(L[N], R[N], k); return this.fl(`M${f(s0[0])} ${f(s0[1])}Q${f(m[0] - 4)} ${f(m[1])} ${f(e[0] - 13 - i * 2)} ${f(e[1] + 20)}L${f(e[0] + 13)} ${f(e[1] + 20)}Q${f(m[0] + 8)} ${f(m[1])} ${f(s0[0])} ${f(s0[1])}Z`, INK, 0.26); }).join('');
    return this.cel(d, col, { off: [-18, -4], w: 3.6, inner: folds });
  }
  private wings(pose: Pose, t: number, B: (x: number, y: number) => Pt, SH: number, C: any) {
    const o = clamp(0.25 + pose.float / 26), fl = Math.sin(t * (pose.float > 8 ? 9 : 1.4)) * (pose.float > 8 ? 6 : 1.5);
    return [-1, 1].map(k => { const p = B(k * 14, SH + 24); return `<g transform="translate(${f(p[0])} ${f(p[1])}) scale(${k} 1) rotate(${f(lp(58, 0, o) - fl)})">` + [3, 2, 1, 0].map(i => `<g transform="rotate(${f(i * 17 * o)})">${this.cel(`M0 -8L${70 - i * 6} -34L${190 - i * 26} ${-26 + i * 3}L${178 - i * 26} ${-6 + i * 3}L${64 - i * 4} 6L0 12Z`, i % 2 ? C.trim : mix(C.trim, C.outfit, 0.55), { off: [-6, -7], inner: this.ln(`M20 -6L${160 - i * 24} -18`, 2, INK, 0.5) })}</g>`).join('') + this.cel('M-14 -14L22 -18L30 4L18 18L-14 18Z', C.boot, { off: [-6, -6] }) + `<circle cx="8" cy="0" r="6" fill="${C.accent}" stroke="${INK}" stroke-width="2"/></g>`; }).join('');
  }
  /** seated sovereign: tunic over the knees, tabard falling between the legs */
  private lap(pose: Pose, T: any, B: any, bw: any, WY: number, HIP: number, hy: number, hw: number, kn: Pt[], ft: Pt[], C: any, c: Record<string, string>, t: number, skirt: any) {
    if (pose.sit < 0.5) return skirt(640, 26, 0, c.tunic, true) + skirt(690, -10, 0.2, C.outfit, true);
    const [kl, kr] = kn, l0 = B(-bw(WY), WY), r0 = B(bw(WY), WY), w = Math.sin(t * 1.4) * 2; void hw; void HIP; void ft;
    const d = `M${f(l0[0])} ${f(l0[1])}Q${f(kl[0] - 40)} ${f(kl[1] - 40)} ${f(kl[0] - 38)} ${f(kl[1] + 14)}Q${f(kl[0] - 34)} ${f(kl[1] + 70)} ${f(kl[0] - 30)} ${f(kl[1] + 118)}Q${f(kl[0])} ${f(kl[1] + 132)} ${f(kl[0] + 22)} ${f(kl[1] + 112)}L${f(kl[0] + 26)} ${f(kl[1] + 34)}Q${f((kl[0] + kr[0]) / 2)} ${f(kl[1] + 54)} ${f(kr[0] - 26)} ${f(kr[1] + 34)}L${f(kr[0] - 22)} ${f(kr[1] + 112)}Q${f(kr[0])} ${f(kr[1] + 132)} ${f(kr[0] + 30)} ${f(kr[1] + 118)}Q${f(kr[0] + 34)} ${f(kr[1] + 70)} ${f(kr[0] + 38)} ${f(kr[1] + 14)}Q${f(kr[0] + 40)} ${f(kr[1] - 40)} ${f(r0[0])} ${f(r0[1])}Z`;
    const mx = (kl[0] + kr[0]) / 2, tb = `M${f(mx - 21)} ${f(hy - 60)}L${f(mx + 21)} ${f(hy - 60)}L${f(mx + 25 + w)} ${f(hy + 176)}L${f(mx + w)} ${f(hy + 192)}L${f(mx - 25 + w)} ${f(hy + 176)}Z`;
    return this.cel(d, c.tunic, { off: [-10, -12], inner: [kl, kr].map(k => this.ln(`M${f(k[0] - 24)} ${f(k[1] + 14)}Q${f(k[0])} ${f(k[1] + 26)} ${f(k[0] + 22)} ${f(k[1] + 12)}`, 2.4, INK, 0.5)).join('') }) + this.cel(tb, c.cloakLining ?? c.cloak, { off: [-7, -3], inner: this.ln(`M${f(mx - 25 + w)} ${f(hy + 168)}L${f(mx + w)} ${f(hy + 184)}L${f(mx + 25 + w)} ${f(hy + 168)}M${f(mx - 17)} ${f(hy - 60)}L${f(mx - 20 + w)} ${f(hy + 176)}M${f(mx + 17)} ${f(hy - 60)}L${f(mx + 20 + w)} ${f(hy + 176)}`, 4, C.trim) });
  }

  // ------------------------------------------------------------------ head (unit space: skull half-width 45, chin at +58, top at -60)
  private head(pose: Pose, t: number, th: number, C: any, hk: number, mask: boolean): { back: string; front: string; eyes: Pt[] } {
    void hk; const S = this.S, s = Math.sin(th), R = 45, ny = pose.headNod * 7, d2 = Math.sign(s) || 1, as = Math.abs(s);
    /** point on the face: a = degrees from the nose line, y */
    const P = (a: number, y: number, r = 1): Pt => [R * r * Math.sin(clamp(a * D + th, -1.55, 1.55)), y + ny * (1 - Math.abs(y) / 120)];
    const vis = (a: number) => Math.cos(clamp(a * D + th, -1.57, 1.57));
    const op = pose.mouthOpen, jawD = op * 5;
    if (mask) return this.maskHead(pose, t, th, P, vis, C);
    const j = S.jaw, cx = s * 17, ch = 7 + j * 8;
    // contour: front side carries brow / cheek / chin, the other side is cheek → jaw corner → ear
    const Fp: Pt[] = [[R * 0.92, -34], [R * (0.99), -10 + ny * 0.4], [R * (0.99 - as * 0.13), 5 + ny * 0.6], [R * (0.98 - as * 0.02), 20 + ny * 0.6], [R * (0.72 + j * 0.12), 42 + jawD * 0.6]];
    const Bp: Pt[] = [[R * 0.98, -30], [R * 1.0, -6], [R * 0.97, 14], [R * (0.8 + j * 0.13), 34 + jawD * 0.4]];
    const rs = d2 > 0 ? Fp : lerpPts(Fp, Bp, as), ls = d2 > 0 ? lerpPts(Fp, Bp, as) : Fp;
    const face = smoothPath([[s * -3, -58], ...rs, [cx + ch, 57 + jawD], [cx, 60 + jawD], [cx - ch, 57 + jawD], ...ls.slice().reverse().map(([x, y]) => [-x, y] as Pt)], true, 0.62);
    const skin = C.skin, sk2 = this.sh(skin), blush = mix(skin, '#e0503a', 0.35);
    const E = S.eye, blink = blinkAmt(t, this.bible.motion.blinkEvery), open = clamp(pose.eyeOpen * (1 - blink)), eyes: Pt[] = [];
    let ft = '';
    // cheeks & age
    if (!S.age && S.eye >= 0.98) for (const a of [-42, 42]) if (vis(a) > 0.3) { const q = P(a, 25); ft += `<ellipse cx="${f(q[0])}" cy="${f(q[1])}" rx="${f(8 * vis(a))}" ry="4" fill="${blush}" opacity=".45"/>`; }
    if (S.age) for (const a of [-17, 17]) { const q = P(a, 24), r = P(a * 1.5, 38); ft += this.ln(`M${f(q[0])} ${f(q[1])}Q${f(lp(q[0], r[0], 0.8))} ${f(lp(q[1], r[1], 0.4))} ${f(r[0])} ${f(r[1])}`, 1.7, INK, 0.5 * S.age); }
    for (const k of [-1, 1]) {
      const a = k * 27, v = vis(a); if (v < 0.12) continue;
      const w = 12.6 * E * Math.pow(v, 0.75), [ex, ey] = P(a, 7), inn = -k; // inn: direction of the nose
      eyes.push([ex, ey]);
      const o = open * (1 - pose.squint * 0.35), H = 10.4 * E * (S.fem ? 1.06 : 0.92), sl = clamp(-pose.browTilt, -1, 1) * 2.6; // sl>0: angry, inner lid lower
      const top = ey - H * o + (1 - o) * 2.5, bot = ey + H * 0.66 - pose.squint * 2.6 - Math.max(0, pose.mouthSmile) * 1.6;
      const xi = ex + inn * w, xo = ex - inn * w, yi = ey + 2.4 + Math.max(0, sl) * 0.2, yo = ey - 0.6;
      const ti = Math.min(bot, top + sl + 1), to = Math.min(bot, top - sl * 0.6);
      if (o > 0.1) {
        const d = `M${f(xi)} ${f(yi)}C${f(ex + inn * w * 0.7)} ${f(ti)} ${f(ex - inn * w * 0.35)} ${f(to - 1.5)} ${f(xo)} ${f(yo)}C${f(ex - inn * w * 0.75)} ${f(bot + 1)} ${f(ex + inn * w * 0.5)} ${f(bot + 2)} ${f(xi)} ${f(yi)}Z`;
        const id = `${this.p}c${this.n++}`, gx = clamp(pose.lookX * 5 + pose.headYaw * 3.4 + s * 2, -5, 5) * v, gy = pose.lookY * 3 + ny * 0.25, ir = 7.2 * E, ix = ex + gx, iy = ey - 0.5 + gy, eye = S.iris;
        ft += `<clipPath id="${id}"><path d="${d}"/></clipPath><path d="${d}" fill="${S.sclera ?? '#fdfaf4'}"/><g clip-path="url(#${id})"><ellipse cx="${f(ix)}" cy="${f(iy)}" rx="${f(ir * Math.sqrt(v))}" ry="${f(ir * 1.12)}" fill="${eye}" stroke="${INK}" stroke-width="1.6"/><path d="M${f(ix - ir)} ${f(iy)}A${f(ir)} ${f(ir * 1.12)} 0 0 1 ${f(ix + ir)} ${f(iy)}Z" fill="${shade(eye, -0.5)}" opacity=".75"/><ellipse cx="${f(ix)}" cy="${f(iy + 0.5)}" rx="${f(ir * 0.42)}" ry="${f(ir * 0.52)}" fill="#0c0810"/><ellipse cx="${f(ix)}" cy="${f(iy + ir * 0.62)}" rx="${f(ir * 0.5)}" ry="${f(ir * 0.24)}" fill="#fff" opacity=".35"/><circle cx="${f(ix - 2.6)}" cy="${f(iy - 3.2)}" r="${f(2.3 * E)}" fill="#fff"/><circle cx="${f(ix + 2.8)}" cy="${f(iy + 3)}" r="1.1" fill="#fff" opacity=".9"/><path d="M${f(ex - w - 2)} ${f(top - 6)}L${f(ex + w + 2)} ${f(top - 6)}L${f(ex + w + 2)} ${f(top + 3)}L${f(ex - w - 2)} ${f(top + 3)}Z" fill="#4a3a68" opacity=".28"/></g>`;
        // upper lid: thick tapered ink; lashes for the women
        const lw = S.fem ? 4.6 : 3.8;
        ft += this.fl(`M${f(xi)} ${f(yi + 0.6)}C${f(ex + inn * w * 0.7)} ${f(ti - 0.6)} ${f(ex - inn * w * 0.35)} ${f(to - 2)} ${f(xo - inn * (S.fem ? 5 : 1.5))} ${f(yo - (S.fem ? 3.6 : 0))}L${f(xo + inn * 0.4)} ${f(yo + 1.2)}C${f(ex - inn * w * 0.35)} ${f(to + lw - 1.4)} ${f(ex + inn * w * 0.6)} ${f(ti + lw * 0.5)} ${f(xi)} ${f(yi + 0.6)}Z`, INK);
        ft += this.ln(`M${f(xo + inn * w * 0.3)} ${f(bot + 0.4)}Q${f(ex)} ${f(bot + 2.2)} ${f(ex + inn * w * 0.55)} ${f(bot + 0.4)}`, 1.5, INK, 0.65);
        ft += this.ln(`M${f(xo + inn * 2)} ${f(Math.min(yo, to) - 4.5)}Q${f(ex)} ${f(top - 6)} ${f(ex + inn * w * 0.65)} ${f(ti - 3.6)}`, 1.3, sk2, 0.9);
      } else {
        ft += this.ln(`M${f(xi)} ${f(ey + 4)}Q${f(ex)} ${f(ey + 9)} ${f(xo - inn * 2)} ${f(ey + 2)}`, 3.6);
        if (S.fem) ft += this.ln(`M${f(xo - inn * 1)} ${f(ey + 3)}l${f(-inn * 4)} 2.5`, 2.4);
      }
      // brow: tapered wedge, thicker towards the nose
      const by = ey - 16 * E - 1 - pose.brow * 6.5 - pose.browAsym * -k * 4 - (S.age ? 0 : 1), bi: Pt = [ex + inn * w * 0.98, by - pose.browTilt * 6.5 + 1], bo: Pt = [ex - inn * w * 1.18, by + pose.browTilt * 3 + 3], bm: Pt = [ex - inn * w * 0.25, Math.min(bi[1], bo[1]) - 3.4 - pose.brow * 1.5], bt = S.brow;
      ft += this.fl(`M${f(bi[0])} ${f(bi[1] - bt * 0.5)}Q${f(bm[0])} ${f(bm[1] - bt * 0.5)} ${f(bo[0])} ${f(bo[1])}Q${f(bm[0])} ${f(bm[1] + bt * 0.75)} ${f(bi[0] - inn * 0.5)} ${f(bi[1] + bt * 0.65)}Z`, S.browCol ?? mix(shade(C.hair, -0.45), INK, 0.35));
      if (S.scar && k === 1) ft += this.ln(`M${f(ex + 3)} ${f(ey - 24)}L${f(ex + 8)} ${f(ey - 13)}M${f(ex + 9)} ${f(ey + 11)}L${f(ex + 13)} ${f(ey + 24)}`, 4, mix(skin, '#ffffff', 0.45)) + this.ln(`M${f(ex + 5)} ${f(ey - 24)}L${f(ex + 10)} ${f(ey - 13)}M${f(ex + 11)} ${f(ey + 11)}L${f(ex + 15)} ${f(ey + 24)}`, 1.2, sk2);
    }
    // frown lines
    if (pose.browTilt < -0.45) { const q = P(0, -7); ft += this.ln(`M${f(q[0] - 3)} ${f(q[1] - 4)}l1 6M${f(q[0] + 4)} ${f(q[1] - 4)}l-1 6`, 1.6, INK, 0.6); }
    // nose: shadow wedge + tip
    const nt = P(0, 25, 1), nx = nt[0] + s * 9 * S.nose, nb = P(0, 6), nn = S.nose;
    ft += this.fl(`M${f(nx)} ${f(nt[1] + 1)}L${f(nx - d2 * (5 + as * 5) * nn)} ${f(nt[1] + 5 * nn)}L${f(nx + d2 * 2 * nn)} ${f(nt[1] + 5.5 * nn)}Z`, sk2)
      + (as > 0.28 || !S.fem ? this.ln(`M${f(nb[0] + s * 4)} ${f(nb[1])}Q${f(lp(nb[0], nx, 0.6) - s * 1)} ${f(lp(nb[1], nt[1], 0.6))} ${f(nx + s * 1)} ${f(nt[1])}`, S.fem ? 1.5 : 2.1, INK, clamp(0.25 + as)) : '')
      + this.ln(`M${f(nx + s * 1.2)} ${f(nt[1])}Q${f(nx + d2 * 3 * nn)} ${f(nt[1] + 4)} ${f(nx - d2 * 1.5)} ${f(nt[1] + 5.5 * nn)}l${f(-d2 * 3.2 * nn)} -0.8`, 2.1);
    // beard under the mouth
    if (S.beard) ft += this.beard(P, s, cx, jawD, rs, ls);
    // mouth
    const mv = vis(0), sm = pose.mouthSmile, mw = (13.5 + sm * 3.4 - pose.mouthRound * 5 + op * 1.5) * Math.max(0.5, mv) * (S.fem ? 0.92 : 1.06), mc = P(0, 41), mx = mc[0] + s * 1.5, my = mc[1], mo = op * 15 + pose.mouthRound * op * 4;
    const yl = my - sm * 4.6 - pose.mouthSkew * 3, yr = my - sm * 4.6 + pose.mouthSkew * 3, xl = mx - mw, xr = mx + mw;
    if (op > 0.07) {
      const d = `M${f(xl)} ${f(yl)}Q${f(mx)} ${f(my - 3 + sm * 2.4 - op * 1.5)} ${f(xr)} ${f(yr)}Q${f(xr - mw * 0.12)} ${f(my + mo * 0.95)} ${f(mx)} ${f(my + mo)}Q${f(xl + mw * 0.12)} ${f(my + mo * 0.95)} ${f(xl)} ${f(yl)}Z`, id = `${this.p}c${this.n++}`;
      ft += `<clipPath id="${id}"><path d="${d}"/></clipPath><path d="${d}" fill="#4a1420"/><g clip-path="url(#${id})"><ellipse cx="${f(mx)}" cy="${f(my + mo + 1)}" rx="${f(mw * 0.72)}" ry="${f(mo * 0.42)}" fill="#d9626a"/><path d="M${f(xl)} ${f(my - 8)}L${f(xr)} ${f(my - 8)}L${f(xr)} ${f(my + 1.2 + mo * 0.12)}Q${f(mx)} ${f(my + 2.4 + mo * 0.16)} ${f(xl)} ${f(my + 1.2 + mo * 0.12)}Z" fill="#fffaf2"/></g>` + this.ln(d, 2.6);
    } else ft += this.ln(`M${f(xl)} ${f(yl)}Q${f(mx)} ${f(my + sm * 6.5 + 1.8)} ${f(xr)} ${f(yr)}`, 2.7) + (Math.abs(sm) > 0.25 ? this.ln(`M${f(xl - 1.5)} ${f(yl - 2.5)}q-1.5 2.5 0 4.5M${f(xr + 1.5)} ${f(yr - 2.5)}q1.5 2.5 0 4.5`, 1.8, INK, 0.7) : '');
    if (S.fem && !S.kid) { const ly = my + mo + 4.4; ft += this.ln(`M${f(mx - mw * 0.42)} ${f(ly)}Q${f(mx)} ${f(ly + 2.8)} ${f(mx + mw * 0.42)} ${f(ly)}`, 2.6, mix(skin, '#a03848', 0.55)); if (op <= 0.07) ft += ''; }
    else ft += this.ln(`M${f(mx - 5)} ${f(my + mo + 6.5)}q5 2 10 0`, 1.6, INK, 0.45);
    if (this.backView) {
      const h = S.hair.kind === 'bald' || S.hair.kind === 'mohawk' ? skin : C.hair, v = S.hair.vol, hb = this.hair(P, th, s, as, d2, t, pose, C);
      const sk = this.cel(smoothPath([[0, -61 - v], [34 + v, -44], [45 + v, -8], [38 + v, 30], [22, S.hair.nape + 22], [-22, S.hair.nape + 22], [-38 - v, 30], [-45 - v, -8], [-34 - v, -44]], true, 0.62), h, { off: [-8, -6], inner: [-18, 0, 18].map(x => this.ln(`M${x * 0.5} -56Q${x * 1.7} -10 ${x} ${S.hair.nape + 14}`, 1.8, INK, 0.35)).join('') });
      return { back: '', front: sk + (S.hair.kind === 'long' || S.hair.kind === 'bun' ? hb.back : ''), eyes };
    }
    // ears
    const ear = (k: number) => { const v = Math.cos(k * 90 * D + th); void v; const back = k * d2 < 0; const x = k * R * lp(1.0, 0.86, back ? as : 0) * (back ? Math.cos(th * 0.55) : 1); return back || as < 0.35 ? this.cel(`M${f(x - k * 2)} -3C${f(x + k * 9)} -9 ${f(x + k * 12)} 2 ${f(x + k * 8)} 10C${f(x + k * 6)} 17 ${f(x + k * 1)} 20 ${f(x - k * 2)} 17Z`, skin, { off: [-3, -3], w: 2.6 }) + this.ln(`M${f(x + k * 2)} 0q${f(k * 6)} 2 ${f(k * 2)} 11`, 1.6, INK, 0.6) : ''; };
    const hair = this.hair(P, th, s, as, d2, t, pose, C);
    const front = (hair.earsOver ? '' : ear(-1) + ear(1)) + this.cel(face, skin, { off: [-9, -5], inner: hair.shadow }) + ft + hair.front + (hair.earsOver ? (as > 0.12 ? ear(-d2) : ear(-1) + ear(1)) : '') + hair.over;
    return { back: hair.back, front, eyes };
  }

  private beard(P: (a: number, y: number, r?: number) => Pt, s: number, cx: number, jd: number, rs: Pt[], ls: Pt[]) {
    const S = this.S, col = S.beard!, L = S.beardLen ?? 8, m = P(0, 34), e = (k: number): Pt => { const q = (k > 0 ? rs : ls); return [k * (q[q.length - 2][0] + 1.5), 14]; }, l = e(-1), r = e(1), rl = P(-34, 34), rr = P(34, 34);
    const jl: Pt = [-(ls[ls.length - 1][0] + 4), 44 + jd], jr: Pt = [rs[rs.length - 1][0] + 4, 44 + jd];
    const d = `M${f(l[0])} ${f(l[1])}Q${f(l[0] + 1)} 34 ${f(jl[0])} ${f(jl[1])}L${f(cx - 17)} ${f(60 + jd + L * 0.5)}L${f(cx - 6)} ${f(60 + jd + L * 0.8)}L${f(cx + s * 4)} ${f(63 + jd + L * 1.25)}L${f(cx + 9)} ${f(60 + jd + L * 0.75)}L${f(cx + 18)} ${f(58 + jd + L * 0.4)}L${f(jr[0])} ${f(jr[1])}Q${f(r[0] - 1)} 34 ${f(r[0])} ${f(r[1])}Q${f(rr[0] + 4)} ${f(rr[1] - 2)} ${f(rr[0])} ${f(rr[1])}Q${f(m[0] + 8)} ${f(m[1] - 5)} ${f(m[0])} ${f(m[1] - 3)}Q${f(m[0] - 8)} ${f(m[1] - 5)} ${f(rl[0])} ${f(rl[1])}Q${f(rl[0] - 4)} ${f(rl[1] - 2)} ${f(l[0])} ${f(l[1])}Z`;
    return this.cel(d, col, { off: [-9, -8], w: 2.4 }) + this.ln(`M${f(cx - 12)} ${f(54 + jd)}l2 ${f(L)}M${f(cx + 10)} ${f(54 + jd)}l-1 ${f(L)}`, 1.7, INK, 0.5);
  }

  /** hair masses: `front` over the skull with drawn locks, `back` behind the head */
  private hair(P: (a: number, y: number, r?: number) => Pt, th: number, s: number, as: number, d2: number, t: number, pose: Pose, C: any) {
    const S = this.S, h = C.hair, dark = this.sh(h), hi = mix(h, '#ffffff', 0.42), sw = Math.sin(t * 2.1) * (1.5 + pose.wind * 5) - pose.headYaw * 5, H = S.hair, R = 45;
    if (H.kind === 'bald') return { back: '', front: this.fl('M-24 -48C-16 -56 -4 -58 4 -56C-8 -52 -16 -44 -20 -34Z', '#fff', 0.35), over: '', shadow: '', earsOver: false };
    const v = H.vol, cx = -s * 5, cy = -14, rx = R + v, ry = 47 + v * 1.25;
    const el = (deg: number, x = 1): Pt => [cx + Math.cos(deg * D) * rx * x, cy - Math.sin(deg * D) * ry * x];
    // hairline side points
    const tx = (k: number) => { const q = P(k * 70, 0, 1.02); return q[0]; };
    const nape = H.nape;
    const outer: Pt[] = []; for (let a = -8; a <= 188; a += 14) { let q = el(a); if (H.spikes) { const i = Math.round((a + 8) / 14); if (a > 10 && a < 175) q = el(a + (i % 2 ? d2 * 7 : 0), i % 2 ? 1 + H.spikes * (1 + 0.35 * Math.sin(i * 2.4)) : 0.97); } outer.push(q); }
    // bangs, right temple -> left temple
    const line: string[] = []; const B = H.bangs;
    B.forEach(([ar, yr, at, yt]) => { const tip = P(at, yt, 1.06), r = P(ar, yr, 1.05), pr = P(ar + 10, yr - 4, 1.05); line.push(`Q${f(lp(pr[0], tip[0], 0.42) - 1.5)} ${f(lp(yr, yt, 0.62))} ${f(tip[0] + sw * 0.12)} ${f(tip[1])}Q${f(lp(tip[0], r[0], 0.62) - 1)} ${f(lp(yt, yr, 0.42))} ${f(r[0])} ${f(r[1])}`); });
    const side = (k: number): Pt[] => { const back = k * d2 < 0 ? as : 0, x = tx(k), ob = k > 0 ? el(-8) : el(188); return back > 0.12 ? [[x, 8], [lp(x, ob[0], 0.35), -4], [lp(x, ob[0], 0.6), 14], [ob[0] - k * 3, nape]] : [[x, 6]]; };
    const Rg = side(1), Lf = side(-1);
    const o0 = outer[0], oN = outer[outer.length - 1];
    let d = `M${f(o0[0])} ${f(o0[1])}` + (H.spikes ? outer.slice(1).map((q, i) => `Q${f((outer[i][0] + q[0]) / 2 - ((outer[i][0] + q[0]) / 2 - cx) * 0.05)} ${f((outer[i][1] + q[1]) / 2 - ((outer[i][1] + q[1]) / 2 - cy) * 0.05)} ${f(q[0])} ${f(q[1])}`).join('') : smoothPath(outer, false, 0.6).replace(/^M[^C]*/, ''));
    d += `L${f(oN[0])} ${f(oN[1])}` + Lf.slice().reverse().map(q => `L${f(q[0])} ${f(q[1])}`).join('');
    const start = P(-66, -20, 1.03); d += `L${f(start[0])} ${f(start[1])}`;
    d += line.join('') + `L${f(P(66, -20, 1.03)[0])} -20` + Rg.map(q => `L${f(q[0])} ${f(q[1])}`).join('') + 'Z';
    const hiBand = this.fl(`M${f(cx - rx * 0.72)} ${f(cy - ry * 0.42)}Q${f(cx - rx * 0.3)} ${f(cy - ry * 0.86)} ${f(cx + rx * 0.3)} ${f(cy - ry * 0.8)}Q${f(cx - rx * 0.2)} ${f(cy - ry * 0.7)} ${f(cx - rx * 0.5)} ${f(cy - ry * 0.3)}L${f(cx - rx * 0.56)} ${f(cy - ry * 0.44)}Z`, hi, 0.65);
    const strands = B.slice(0, -1).map(([ar, yr]) => { const a = P(ar, yr, 1.04), b = el(90 - (ar + th / D) * 0.62, 0.84); return this.ln(`M${f(a[0])} ${f(a[1])}Q${f(lp(a[0], b[0], 0.35))} ${f(lp(a[1], b[1], 0.75))} ${f(b[0])} ${f(b[1])}`, 1.7, INK, 0.45); }).join('');
    let front = '', back = '', over = '';
    if (H.kind === 'mohawk') {
      const m: Pt[] = [], crest = [[-52, 30], [-50, 60], [-30, 84], [-6, 92], [18, 82], [34, 58], [36, 34]]; crest.forEach(([x, y], i) => { m.push([x * d2 * -0.9 * (0.6 + as * 0.6) + sw * 0.4 * (i / 6), -y - 6]); if (i < 6) m.push([lp(x, crest[i + 1][0], 0.55) * d2 * -0.9 * (0.6 + as * 0.6), -lp(y, crest[i + 1][1], 0.5) + 2]); });
      const q0 = P(0, -34, 1.02);
      front = this.fl(smoothPath([[-R - 1 + as, 2], [-R * 0.98, -30], [-20, -58], [18, -58], [R * 0.98, -30], [R + 1 - as, 2], [R * 0.7, -26], [q0[0], -40], [-R * 0.7, -26]], true, 0.5), dark, 0.55) + this.cel(`M${f(m[0][0])} ${f(m[0][1])}` + m.slice(1).map(q => `L${f(q[0])} ${f(q[1])}`).join('') + `Q${f(q0[0])} -52 ${f(q0[0] + d2 * 5)} -26Q${f(q0[0] - d2 * 10)} -40 ${f(m[0][0])} ${f(m[0][1])}Z`, h, { off: [-6, -4] });
      return { back, front, over, shadow: '', earsOver: false };
    }
    if (H.kind === 'long') {
      const L = H.len ?? 112, w = rx + 7;
      back = this.cel(`M${f(cx - w + 6)} -26C${f(cx - w - 10)} 20 ${f(cx - w - 6 + sw)} ${f(L * 0.6)} ${f(cx - w - 9 + sw * 2)} ${f(L)}Q${f(cx - w * 0.6 + sw * 2)} ${f(L - 8)} ${f(cx - w * 0.4 + sw * 2)} ${f(L + 14)}Q${f(cx - 6 + sw * 2)} ${f(L - 2)} ${f(cx + 8 + sw * 2)} ${f(L + 17)}Q${f(cx + w * 0.4 + sw * 2)} ${f(L - 2)} ${f(cx + w * 0.6 + sw * 2)} ${f(L + 10)}Q${f(cx + w * 0.7 + sw * 2)} ${f(L - 6)} ${f(cx + w + 10 + sw * 2)} ${f(L - 4)}C${f(cx + w + 5 + sw)} ${f(L * 0.6)} ${f(cx + w + 10)} 20 ${f(cx + w - 6)} -26Z`, shade(h, -0.16), { off: [-14, -6], inner: [-0.55, -0.1, 0.4].map(k => this.ln(`M${f(cx + k * w)} 20Q${f(cx + k * w * 1.2 + sw)} ${f(L * 0.6)} ${f(cx + k * w * 1.1 + sw * 2)} ${f(L)}`, 2.2, INK, 0.4)).join('') });
      // locks falling in front of the ears
      for (const k of [-1, 1]) { const x = tx(k) * 1.0; if (k * d2 > 0 && as > 0.55) continue; over += this.cel(`M${f(x - k * 5)} -22C${f(x + k * 5)} 0 ${f(x + k * 3 + sw * 0.4)} 34 ${f(x - k * 1 + sw)} ${f(66)}C${f(x + k * 11 + sw * 0.6)} 44 ${f(x + k * 14)} 6 ${f(x + k * 9)} -24Z`, h, { off: [-4, -4], w: 2.5 }); }
    }
    if (H.kind === 'bun') { const bx = -s * 24 + cx, by = -70 - v; back += this.cel(smoothPath([[bx - 21, by + 6], [bx - 17, by - 13], [bx + 2, by - 21], [bx + 19, by - 12], [bx + 21, by + 7], [bx + 4, by + 20], [bx - 14, by + 17]], true, 0.6), h, { off: [-7, -7], inner: this.ln(`M${f(bx - 13)} ${f(by + 10)}Q${f(bx - 2)} ${f(by - 14)} ${f(bx + 15)} ${f(by - 4)}`, 1.9, INK, 0.55) }) + this.ln(`M${f(bx - 15)} ${f(by + 17)}Q${f(bx)} ${f(by + 24)} ${f(bx + 16)} ${f(by + 17)}`, 5.5, C.trim); }
    if (H.kind === 'braid') {
      const k = -d2, x0 = cx + k * rx * 0.72; let a = '';
      for (let i = 6; i >= 0; i--) { const y = 22 + i * 17, x = x0 + k * (6 + i * 1.6) + sw * i * 0.32, w = 13 - i * 0.7; a += i === 6 ? this.cel(`M${f(x - 5)} ${f(y - 4)}L${f(x + 5)} ${f(y - 4)}L${f(x + 8)} ${f(y + 16)}L${f(x)} ${f(y + 24)}L${f(x - 7)} ${f(y + 16)}Z`, h, { off: [-3, -3], w: 2.4 }) + this.ln(`M${f(x - 6)} ${f(y - 2)}L${f(x + 6)} ${f(y - 2)}`, 5, C.trim) : this.cel(smoothPath([[x - w, y - 5], [x, y - 11], [x + w, y - 5], [x + w * 0.7, y + 9], [x, y + 14], [x - w * 0.7, y + 9]], true, 0.6), h, { off: [-4, -4], w: 2.4 }); }
      over += a;
    }
    front += this.cel(d, h, { off: [-7, -6], w: 2.5, inner: strands + hiBand });
    if (S.goggles) { const y = -33, a = P(-62, y, 1.14), b = P(62, y, 1.14), g = (q: number) => { const p = P(q, y - 1, 1.1), v2 = Math.max(0.4, Math.cos(q * D + th)); return `<g transform="translate(${f(p[0])} ${f(p[1])}) scale(${f(v2)} 1)">${this.cel('M-15 0C-15 -13 15 -13 15 0C15 12 -15 12 -15 0Z', C.trim, { off: [-3, -4], w: 2.6 })}${this.cel('M-10 0C-10 -8 10 -8 10 0C10 7 -10 7 -10 0Z', S.goggles!, { off: [-4, -4], w: 2 })}<path d="M-6 -3L-1 -6" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/></g>`; }; over += this.ln(`M${f(a[0])} ${f(a[1] + 4)}Q${f((a[0] + b[0]) / 2)} ${f(y - 6)} ${f(b[0])} ${f(b[1] + 4)}`, 10) + this.ln(`M${f(a[0])} ${f(a[1] + 4)}Q${f((a[0] + b[0]) / 2)} ${f(y - 6)} ${f(b[0])} ${f(b[1] + 4)}`, 6, C.boot) + g(-22) + g(22); }
    const shadow = `<path d="${d}" fill="${this.sh(C.skin)}" transform="translate(3 9)"/>`;
    return { back, front, over, shadow, earsOver: H.kind !== 'long' };
  }

  /** the Sovereign: tall crown, faceted mask, glowing slits, hood and fan collar */
  private maskHead(pose: Pose, t: number, th: number, P: (a: number, y: number, r?: number) => Pt, vis: (a: number) => number, C: any) {
    const c = this.bible.colors, s = Math.sin(th), op = pose.mouthOpen, eyes: Pt[] = [], g = c.eyeGlow, gold = c.gold;
    const back = this.cel(smoothPath([[-92, 100], [-104, 44], [-84, -10], [-60, -30], [0, -40], [60, -30], [84, -10], [104, 44], [92, 100], [0, 84]], true, 0.4), c.collar, { off: [-16, -8], w: 3.6, inner: [-70, -40, 40, 70].map(x => this.ln(`M${f(x * 0.5)} 60L${f(x * 1.35)} ${f(-22 + Math.abs(x) * 0.5)}`, 3, INK, 0.4)).join('') + this.ln('M-98 44Q-80 -20 0 -32Q80 -20 98 44', 6, gold) })
      + this.cel(smoothPath([[-52, 66], [-60, 6], [-46, -46], [0, -68], [46, -46], [60, 6], [52, 66], [0, 74]], true, 0.6), c.cloakDark, { off: [-10, -8] });
    const x = s * 14, m = smoothPath([[-s * 3, -46], [30, -42], [44, -14], [43 - Math.max(0, s) * 5, 12], [33 + x * 0.3, 40], [x + 13, 60], [x, 65], [x - 13, 60], [-33 + x * 0.3, 40], [-43 - Math.min(0, s) * 5, 12], [-44, -14], [-30, -42]], true, 0.4);
    const br0 = P(-48, -4), br1 = P(0, 6), br2 = P(48, -4);
    let front = this.cel(m, c.mask, { off: [-11, -7], inner: this.fl(this.poly([P(0, -46), P(0, 24), P(16, 28), P(46, -8), P(40, -46)]), INK, 0.13) + this.fl(this.poly([P(-46, -34), P(-20, -40), P(-30, -12), P(-50, -10)]), '#fff', 0.35) + this.ln(this.poly([P(-52, 14), P(-34, 38), P(-20, 58)], false), 2.4, INK, 0.6) + this.ln(this.poly([P(52, 14), P(34, 38), P(20, 58)], false), 2.4, INK, 0.6) });
    // crown
    const cr = [-62, -31, 0, 31, 62].map(a => P(a, 0)[0] * 1.04), hts = [-66, -78, -100, -78, -66];
    front += this.cel(`M${f(cr[0])} -30` + cr.map((q, i) => (i ? `L${f((cr[i - 1] + q) / 2)} -50` : '') + `L${f(q * 1.06)} ${hts[i]}`).join('') + `L${f(cr[4])} -30Q${f((cr[0] + cr[4]) / 2 + s * 8)} -20 ${f(cr[0])} -30Z`, gold, { off: [-6, -5], inner: this.ln(`M${f(cr[0])} -37Q${f(s * 8)} -27 ${f(cr[4])} -37`, 2.2, INK, 0.5) }) + this.cel(`M${f(cr[2])} -52l7 10l-7 11l-7 -11Z`, C.accent, { off: [-3, -3], w: 2 });
    // heavy brow ridge
    const bt = -pose.browTilt * 3;
    front += this.cel(`M${f(br0[0])} ${f(br0[1] - 8 - bt)}L${f(br1[0])} ${f(br1[1] - 8 + bt)}L${f(br2[0])} ${f(br2[1] - 8 - bt)}L${f(br2[0])} ${f(br2[1] - bt)}L${f(br1[0])} ${f(br1[1] + 3 + bt)}L${f(br0[0])} ${f(br0[1] - bt)}Z`, shade(c.mask, 0.12), { off: [-6, -3], w: 2.4 });
    const eo = clamp(pose.eyeOpen), pul = 0.85 + 0.15 * Math.sin(t * 3);
    for (const k of [-1, 1]) {
      const q = P(k * 25, 8), v = Math.max(0.2, vis(k * 25)), w = 13 * v; eyes.push(q);
      front += this.fl(`M${f(q[0] - k * w)} ${f(q[1] + 1)}L${f(q[0] + k * w)} ${f(q[1] - 5)}L${f(q[0] + k * w * 0.8)} ${f(q[1] + 4)}L${f(q[0] - k * w * 0.5)} ${f(q[1] + 7)}Z`, '#07050c');
      if (eo > 0.03) front += `<g opacity="${f(eo * pul)}">` + this.fl(`M${f(q[0] - k * w * 0.8)} ${f(q[1] + 1.4)}L${f(q[0] + k * w * 0.82)} ${f(q[1] - 5 * eo + 1)}L${f(q[0] + k * w * 0.66)} ${f(q[1] + 3)}L${f(q[0] - k * w * 0.42)} ${f(q[1] + 5)}Z`, g) + `<ellipse cx="${f(q[0] + pose.lookX * 3)}" cy="${f(q[1] + 1)}" rx="${f(4 * v)}" ry="2.4" fill="#fff"/></g>`;
    }
    const n0 = P(0, 8), n1 = P(0, 30); front += this.cel(`M${f(n0[0])} ${f(n0[1])}L${f(n1[0] + s * 9 + 5)} ${f(n1[1])}L${f(n1[0] + s * 9 - 6)} ${f(n1[1] + 1)}Z`, c.mask, { off: [-4, 0], w: 2 });
    // articulated jaw with a glowing grille
    const jy = op * 6, a = P(-26, 41), b = P(26, 41), e = P(14, 62), h = P(-14, 62), gp = (a[0] + b[0]) / 2;
    front += this.fl(`M${f(a[0] + 2)} ${f(a[1] - 2)}L${f(b[0] - 2)} ${f(b[1] - 2)}L${f(b[0] - 4)} ${f(b[1] + 5 + jy)}L${f(a[0] + 4)} ${f(a[1] + 5 + jy)}Z`, mix('#0a0612', g, clamp(op * 0.95 + pose.power * 0.2)));
    front += [-0.6, -0.2, 0.2, 0.6].map(k => this.ln(`M${f(lp(gp, k > 0 ? b[0] : a[0], Math.abs(k)))} ${f(a[1] - 2)}l0 ${f(8 + jy)}`, 2.4)).join('');
    front += this.cel(`M${f(a[0])} ${f(a[1] + 4 + jy)}L${f(b[0])} ${f(b[1] + 4 + jy)}L${f(e[0])} ${f(e[1] + 4 + jy)}L${f((e[0] + h[0]) / 2)} ${f(e[1] + 8 + jy)}L${f(h[0])} ${f(h[1] + 4 + jy)}Z`, c.mask, { off: [-6, -5], w: 2.6 });
    return { back, front, eyes };
  }
}
const lerpPts = (a: Pt[], b: Pt[], k: number): Pt[] => a.map((p, i) => lpt(p, b[Math.min(i, b.length - 1)], k));
