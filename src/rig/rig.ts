import type { CharacterBible } from '../bible/types';
import { clamp, noise, TAU } from '../core/math';
import { Pose } from './pose';
import { f } from './svg';

const RIM: Record<string, string> = { valdrek: '#7ff7ea', halcyon: '#ffe0a8', brontar: '#ffe9a0', filo: '#9bffd8', ilyara: '#ffffff' };
export const SH_Y = 198;      // shoulder joint y
export const HIP_Y = 420;     // hip joint y (standing)
export const FLOOR_Y = 770;
export const UL = 112, FL = 104, TH = 172, SHN = 172;

export interface ArtCtx {
  p: string; b: CharacterBible; c: Record<string, string>; P: CharacterBible['proportions'];
  u: (name: string) => string; // url(#prefix-name)
  id: (name: string) => string;
}
export interface CapeSpec {
  fill: string; fold: string; topHalf: number; hemHalf: number; y0: number; hemY: number;
  amp: number; speed: number; rim?: string; opacity?: number; sitHemHalf?: number;
}
export interface Art {
  defs: string;
  fxBack?: string; fxFront?: string; back?: string;
  cape?: CapeSpec;
  torso: string;
  upperArm(side: 'L' | 'R'): string; foreArm(side: 'L' | 'R'): string;
  handOpen(side: 'L' | 'R'): string; handFist(side: 'L' | 'R'): string;
  thigh(side: 'L' | 'R'): string; shin(side: 'L' | 'R'): string; foot(side: 'L' | 'R'): string;
  hipHalf: number;
  headBack: string; face: string; headFront: string;
  /** characters that hover (no floor contact shadow) */
  hover?: boolean;
  update?(r: Rig, pose: Pose, t: number): void;
}
export type ArtFactory = (x: ArtCtx) => Art;

let UID = 0;

export class Rig {
  svg: SVGSVGElement;
  art: Art;
  x: ArtCtx;
  private cache = new Map<string, SVGElement>();
  private lastFx = -1;

  constructor(public bible: CharacterBible, factory: ArtFactory, opts: { title?: string } = {}) {
    const p = `r${++UID}-`;
    const x: ArtCtx = {
      p, b: bible, c: bible.colors, P: bible.proportions,
      u: n => `url(#${p}${n})`, id: n => `${p}${n}`,
    };
    this.x = x;
    this.art = factory(x);
    const a = this.art;
    const I = (n: string) => `id="${p}${n}"`;
    const arm = (s: 'L' | 'R') => `
      <g ${I('arm' + s)}>${a.upperArm(s)}
        <g ${I('fore' + s)} transform="translate(0 ${UL})">${a.foreArm(s)}
          <g ${I('hand' + s)} transform="translate(0 ${FL})">
            <g ${I('open' + s)}>${a.handOpen(s)}</g><g ${I('fist' + s)} style="display:none">${a.handFist(s)}</g>
          </g>
        </g>
      </g>`;
    const leg = (s: 'L' | 'R') => `
      <g ${I('thigh' + s)}>${a.thigh(s)}</g><g ${I('shin' + s)}>${a.shin(s)}</g><g ${I('foot' + s)}>${a.foot(s)}</g>`;
    const cape = a.cape ? `<g ${I('capeG')}><path ${I('cape')} fill="${a.cape.fill}" ${a.cape.rim ? `stroke="${a.cape.rim}" stroke-width="2.2"` : ''} stroke-linejoin="round" opacity="${a.cape.opacity ?? 1}"/><g ${I('capeFolds')}></g></g>` : '';
    this.svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    this.svg.setAttribute('viewBox', '0 0 400 800');
    this.svg.setAttribute('xmlns', 'http://www.w3.org/2000/svg');
    this.svg.setAttribute('role', 'img');
    this.svg.setAttribute('aria-label', opts.title ?? bible.name);
    this.svg.style.overflow = 'visible';
    this.svg.innerHTML = `
      <defs><filter id="${p}grade" x="-20%" y="-10%" width="140%" height="120%" color-interpolation-filters="sRGB">
        <feColorMatrix type="saturate" values="1.22" result="s"/>
        <feComponentTransfer in="s" result="c"><feFuncR type="linear" slope="1.07" intercept="-0.025"/><feFuncG type="linear" slope="1.07" intercept="-0.025"/><feFuncB type="linear" slope="1.07" intercept="-0.02"/></feComponentTransfer>
        <feOffset in="SourceAlpha" dx="-2.2" dy="-2.2" result="o"/><feComposite in="SourceAlpha" in2="o" operator="out" result="edge"/>
        <feFlood flood-color="${RIM[bible.id] ?? '#fff'}" flood-opacity=".75"/><feComposite in2="edge" operator="in" result="rim"/>
        <feMerge><feMergeNode in="c"/><feMergeNode in="rim"/></feMerge></filter>${a.defs.replace(/<(linearGradient|radialGradient) id="([^"]+)"/g, (m, t, n) => n.startsWith(p) ? m : `<${t} id="${p}${n}"`)}</defs>
      <g ${I('fxBack')}>
        ${a.hover ? '' : `<ellipse ${I('shadow')} cx="200" cy="776" rx="96" ry="9" fill="#000" opacity=".38"/>`}${a.fxBack ?? ''}
      </g>
      <g ${I('yaw')} filter="url(#${p}grade)">
        ${cape}
        ${a.back ?? ''}
        <g ${I('legs')}>${leg('L')}${leg('R')}</g>
        <g ${I('upper')}>
          <g ${I('torsoG')}>${a.torso}</g>
          ${arm('L')}${arm('R')}
          <g ${I('headG')}>
            <g ${I('headBack')}>${a.headBack}</g>
            <g ${I('faceYaw')}>${a.face}</g>
            <g ${I('headFront')}>${a.headFront}</g>
          </g>
        </g>
      </g>
      <g ${I('fxFront')}>${a.fxFront ?? ''}</g>`;
  }

  /** element lookup by short name (cached) */
  $(n: string): SVGElement {
    let e = this.cache.get(n);
    if (!e) { e = this.svg.querySelector(`#${CSS.escape(this.x.p + n)}`) as SVGElement; this.cache.set(n, e); }
    return e;
  }
  has(n: string) { return !!this.$(n); }
  attr(n: string, k: string, v: string | number) { const e = this.$(n); if (e) e.setAttribute(k, String(v)); }
  tf(n: string, v: string) { const e = this.$(n); if (e) e.setAttribute('transform', v); }

  /** Pure render: same (pose,t) → same frame. */
  render(pose: Pose, t: number) {
    const { bible: b } = this;
    const m = b.motion;
    const breath = (m.breathRate > 0 ? Math.sin(t * TAU * m.breathRate) * m.breathAmp : 0) + pose.breathBoost;
    const drop = pose.crouch * 74 + pose.sit * 104;
    const lift = pose.float;
    const up = pose.bob - lift;

    // body yaw (turnaround)
    const by = Math.abs(pose.bodyYaw);
    this.tf('yaw', `translate(${f(200 + pose.bodyYaw * 8)} 0) scale(${f(1 - 0.4 * by)} 1) translate(-200 0)`);

    // upper body
    this.tf('upper', `translate(${f(pose.lean)} ${f(drop + up)}) rotate(${f(pose.torsoTilt)} 200 ${HIP_Y})`);
    this.tf('torsoG', `translate(200 300) scale(${f(1 + 0.007 * breath)} ${f(1 + 0.014 * breath)}) translate(-200 -300)`);
    if (this.has('tabard')) this.tf('tabard', `translate(0 ${HIP_Y}) scale(1 ${f(1 - pose.sit * 0.52 - pose.crouch * 0.25)}) translate(0 ${-HIP_Y})`);

    // arms
    const sx = this.bible.proportions.sw - 9;
    const shY = SH_Y - breath * 0.9;
    const armT = (s: 'L' | 'R', sh: number, el: number, wr: number, grip: number) => {
      const sgn = s === 'L' ? 1 : -1;
      const x = s === 'L' ? 200 - sx : 200 + sx;
      this.tf('arm' + s, `translate(${f(x)} ${f(shY)}) rotate(${f(sgn * sh)})`);
      this.tf('fore' + s, `translate(0 ${UL}) rotate(${f(sgn * el)})`);
      this.tf('hand' + s, `translate(0 ${FL}) rotate(${f(sgn * wr)})`);
      const fist = grip > 0.55;
      const o = this.$('open' + s), fi = this.$('fist' + s);
      if (o) o.style.display = fist ? 'none' : '';
      if (fi) fi.style.display = fist ? '' : 'none';
    };
    armT('L', pose.shL, pose.elL, pose.wrL, pose.gripL);
    armT('R', pose.shR, pose.elR, pose.wrR, pose.gripR);

    // head
    const hy = pose.headYaw, ay = Math.abs(hy), nod = pose.headNod;
    const hx = 0, hyOff = nod * 5 - breath * 1.1;
    this.tf('headG', `translate(${hx} ${f(hyOff)}) rotate(${f(pose.headTilt)} 200 168)`);
    this.tf('headBack', `translate(${f(200 + hy * 7)} 112) scale(${f(1 - 0.2 * ay)} ${f(1 + Math.abs(nod) * 0.02)}) translate(-200 -112)`);
    this.tf('faceYaw', `translate(${f(200 + hy * 21)} ${f(112 + nod * 9)}) scale(${f(1 - 0.44 * ay)} ${f(1 - Math.abs(nod) * 0.07)}) translate(-200 -112)`);
    this.tf('headFront', `translate(${f(200 + hy * 8)} ${f(nod * 3)}) scale(${f(1 - 0.22 * ay)} 1) translate(-200 0)`);
    if (this.has('nose')) this.tf('nose', `translate(${f(hy * 7)} 0)`);

    // legs (2-bone IK in the frontal plane)
    const hipHalf = this.art.hipHalf;
    for (const s of ['L', 'R'] as const) {
      const sg = s === 'L' ? -1 : 1;
      const hx0 = 200 + sg * hipHalf, hy0 = HIP_Y + drop + pose.bob * 0.5 - lift * 0.1;
      let ax = 200 + sg * (hipHalf + pose.spread + pose.crouch * 20), ay0 = this.art.hover ? hy0 + (TH + SHN) * 0.985 : FLOOR_Y - 6 - lift;
      let kx: number, ky: number;
      const dx = ax - hx0, dy = ay0 - hy0, d = Math.hypot(dx, dy);
      const reach = TH + SHN - 1;
      let stretch = 1;
      if (d > reach) { stretch = d / reach; }
      const dd = Math.min(d, reach * stretch);
      const half = dd / 2;
      const h = Math.sqrt(Math.max(0, (TH * stretch) ** 2 - half * half));
      const mx = (hx0 + ax) / 2, my = (hy0 + ay0) / 2;
      // perpendicular, pointing outward/forward
      let px = dy / (d || 1), py = -dx / (d || 1);
      if (px * sg < 0) { px = -px; py = -py; }
      kx = mx + px * h; ky = my + py * h;
      if (pose.sit > 0) {
        const sk = [200 + sg * (hipHalf + 20), hy0 + 38], sa = [200 + sg * (hipHalf + 14), FLOOR_Y - 8 - lift];
        kx += (sk[0] - kx) * pose.sit; ky += (sk[1] - ky) * pose.sit;
        ax += (sa[0] - ax) * pose.sit; ay0 += (sa[1] - ay0) * pose.sit;
      }
      const seg = (name: string, x1: number, y1: number, x2: number, y2: number, nominal: number) => {
        const len = Math.hypot(x2 - x1, y2 - y1);
        const ang = Math.atan2(-(x2 - x1), y2 - y1) * 180 / Math.PI;
        this.tf(name, `translate(${f(x1)} ${f(y1)}) rotate(${f(ang)}) scale(1 ${f(len / nominal)})`);
      };
      seg('thigh' + s, hx0, hy0, kx, ky, TH);
      seg('shin' + s, kx, ky, ax, ay0, SHN);
      this.tf('foot' + s, `translate(${f(ax)} ${f(ay0 + 2)}) rotate(${f(sg * (pose.spread * 0.7 + 4))})`);
    }
    if (this.has('shadow')) {
      this.attr('shadow', 'rx', f(96 - lift * 0.5)); this.attr('shadow', 'opacity', f(Math.max(0.05, 0.38 - lift * 0.003)));
    }

    // cape
    if (this.art.cape) this.updateCape(pose, t, drop);

    this.art.update?.(this, pose, t);
  }

  private updateCape(pose: Pose, t: number, drop: number) {
    const c = this.art.cape!;
    const N = 11;
    const sit = pose.sit;
    const y0 = c.y0 + drop * 0.9 + pose.bob - pose.float;
    const hemY = (c.hemY - pose.float * 0.4) - sit * 70 + (drop * 0.25);
    const hemHalf = c.hemHalf + (c.sitHemHalf ?? 0) * sit;
    const wind = pose.wind;
    const L: [number, number][] = [], R: [number, number][] = [];
    const lean = pose.lean * 0.6 + pose.torsoTilt * -2.2;
    for (let i = 0; i <= N; i++) {
      const s = i / N;
      const half = c.topHalf + (hemHalf - c.topHalf) * Math.pow(s, 0.85);
      const y = y0 + (hemY - y0) * s;
      const sw = Math.pow(s, 1.5);
      const w1 = Math.sin(t * c.speed * 1.0 - s * 4.8) * c.amp * sw * (0.5 + wind);
      const w2 = noise(t * c.speed * 0.45 + s * 2.3, 3) * c.amp * 0.7 * sw * (0.3 + wind);
      const sway = (w1 + w2) + lean * s * 0.9 + pose.bodyYaw * -10 * s;
      const flutter = Math.sin(t * c.speed * 1.7 - s * 7.0 + 1.3) * c.amp * 0.22 * sw * wind;
      L.push([200 - half + sway * 0.85 - flutter, y + Math.abs(sway) * 0.05 * s * 8]);
      R.push([200 + half + sway * 1.05 + flutter, y + Math.abs(sway) * 0.05 * s * 8]);
    }
    // hem scallops
    let d = `M${f(L[0][0])} ${f(L[0][1])}`;
    for (let i = 1; i <= N; i++) d += `L${f(L[i][0])} ${f(L[i][1])}`;
    const hemSegs = 6;
    for (let k = 1; k <= hemSegs; k++) {
      const u = k / hemSegs;
      const x = L[N][0] + (R[N][0] - L[N][0]) * u;
      const dip = Math.sin(t * c.speed * 1.3 + k * 1.7) * c.amp * 0.18 + (k % 2 ? 9 : 2);
      const y = L[N][1] + (R[N][1] - L[N][1]) * u + dip + 6;
      d += `Q${f(x - (R[N][0] - L[N][0]) / hemSegs / 2)} ${f(y + 8)} ${f(x)} ${f(y)}`;
    }
    for (let i = N - 1; i >= 0; i--) d += `L${f(R[i][0])} ${f(R[i][1])}`;
    d += 'Z';
    this.attr('cape', 'd', d);
    // folds
    let fd = '';
    for (const u of [0.2, 0.4, 0.6, 0.8]) {
      let s = `M${f(L[1][0] + (R[1][0] - L[1][0]) * u)} ${f(L[1][1] + (R[1][1] - L[1][1]) * u)}`;
      for (let i = 2; i <= N; i += 1) {
        const ph = Math.sin(t * c.speed * 0.9 - i * 0.55 + u * 6) * c.amp * 0.12 * (i / N);
        s += `L${f(L[i][0] + (R[i][0] - L[i][0]) * u + ph)} ${f(L[i][1] + (R[i][1] - L[i][1]) * u)}`;
      }
      fd += `<path d="${s}" fill="none" stroke="${c.fold}" stroke-width="${3 + u * 3}" stroke-opacity="${0.16 + 0.1 * (1 - Math.abs(u - 0.5) * 2)}" stroke-linecap="round" stroke-linejoin="round"/>`;
    }
    this.$('capeFolds').innerHTML = fd;
  }

  /** run `fn` at most ~`hz` times per second (for stochastic FX that should not flicker at 60fps) */
  stepFx(t: number, hz: number): boolean {
    const k = Math.floor(t * hz);
    if (k === this.lastFx) return false;
    this.lastFx = k; return true;
  }
}

export function eyeLidAmount(pose: Pose) { return clamp(pose.eyeOpen, 0, 1); }
