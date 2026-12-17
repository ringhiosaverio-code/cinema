import { blinkAmt, clamp, mix, shade } from '../core/math';
import type { Pose } from './pose';
import type { ArtCtx, Rig } from './rig';
import { f, lg, rg, smoothPath, sym, Pt } from './svg';

export interface HumanFaceOpts {
  skin: string; skinShadow: string; skinLight: string;
  eye: string; sclera?: string; brow: string; lip: string;
  jaw?: number;            // 0 narrow … 1 wide/square
  noPupil?: boolean; glowEyes?: boolean; browThick?: number;
  scar?: boolean; bald?: boolean; neckShade?: string;
  /** beard colour -> draws a full beard + moustache (mouth sits inside) */
  beard?: string; beardDark?: string;
  ear?: boolean; ethereal?: boolean;
}
export interface HeadParts { back: string; face: string; front: string; defs: string; update(r: Rig, pose: Pose, t: number): void }

const CX = 200, CY = 112;

export function humanFace(x: ArtCtx, o: HumanFaceOpts): HeadParts {
  const { P } = x;
  const rx = P.headRx, ry = P.headRy, jaw = o.jaw ?? 0.6;
  const N = (s: string) => x.id(s);
  const pts: Pt[] = [
    [CX, CY - ry], [CX + rx * 0.62, CY - ry * 0.9], [CX + rx * 0.98, CY - ry * 0.45], [CX + rx * 1.0, CY - ry * 0.02],
    [CX + rx * (0.78 + jaw * 0.2), CY + ry * 0.52], [CX + rx * (0.45 + jaw * 0.14), CY + ry * 0.9], [CX + rx * (0.16 + jaw * 0.1), CY + ry * 1.02],
  ];
  const head = smoothPath([...pts, ...pts.slice(1, -1).reverse().map(([a, b]) => [2 * CX - a, b] as Pt), [CX, CY - ry]].slice(0, -1) as Pt[], true).replace(/Z$/, 'Z');
  // symmetric proper contour (top→chin on right, chin→top on left)
  const right = pts.slice(1);
  const contour = smoothPath([[CX, CY - ry], ...right, ...right.slice().reverse().map(([a, b]) => [2 * CX - a, b] as Pt)], true);
  void head;
  const ex = rx * 0.47, ey = CY - 4;
  const eyeW = 11.5, eyeH = o.ethereal ? 7.6 : 6.6;
  const almond = (cx: number, s: number) => `M${f(cx - eyeW * s)} ${ey} Q${f(cx)} ${f(ey - eyeH * 1.15)} ${f(cx + eyeW * s)} ${f(ey - 0.6)} Q${f(cx)} ${f(ey + eyeH * 0.9)} ${f(cx - eyeW * s)} ${ey}Z`;
  const eye = (side: 'L' | 'R') => {
    const cx = side === 'L' ? CX - ex : CX + ex;
    const k = side === 'L' ? 1 : -1;
    const sclera = o.sclera ?? '#f4efe9';
    const ir = o.ethereal ? 6.0 : 4.7;
    return `
      <clipPath id="${N('clip' + side)}"><path d="${almond(cx, 1)}"/></clipPath>
      <g id="${N('eye' + side)}">
        ${o.glowEyes ? `<ellipse id="${N('eg' + side)}" cx="${cx}" cy="${ey}" rx="19" ry="12" fill="${o.eye}" opacity=".35" filter="${x.u('blur6')}"/>` : ''}
        <path d="${almond(cx, 1.12)}" fill="${o.skinShadow}" opacity=".5"/>
        <path d="${almond(cx, 1)}" fill="${o.ethereal ? o.eye : sclera}"/>
        <g clip-path="${x.u('clip' + side)}">
          <g id="${N('iris' + side)}">
            <circle cx="${cx}" cy="${ey}" r="${ir}" fill="${x.u('iris')}"/>
            ${o.noPupil ? '' : `<circle cx="${cx}" cy="${ey}" r="${ir * 0.46}" fill="#0a0a10"/>`}
            <circle cx="${cx - 1.6 * k}" cy="${ey - 1.9}" r="1.25" fill="#fff" opacity=".95"/>
          </g>
          <path id="${N('lid' + side)}" fill="${x.u('lidg')}"/>
          <path id="${N('low' + side)}" fill="${x.u('lidg')}"/>
          <ellipse cx="${cx}" cy="${ey - eyeH * 0.1}" rx="${eyeW}" ry="${eyeH}" fill="none" stroke="${o.skinShadow}" stroke-width="1.4" opacity=".55"/>
        </g>
        <path d="M${f(cx - eyeW * 1.05)} ${ey} Q${f(cx)} ${f(ey - eyeH * 1.3)} ${f(cx + eyeW * 1.05)} ${f(ey - 1)}" fill="none" stroke="${shade(o.skinShadow, -0.45)}" stroke-width="${o.ethereal ? 1.3 : 2}" stroke-linecap="round" opacity=".9"/>
        <path id="${N('crease' + side)}" fill="none" stroke="${o.skinShadow}" stroke-width="1.2" opacity=".7" stroke-linecap="round"/>
      </g>`;
  };
  const browThick = o.browThick ?? 4.2;
  const brow = (side: 'L' | 'R') => `<path id="${N('brow' + side)}" fill="none" stroke="${o.brow}" stroke-width="${browThick}" stroke-linecap="round"/>`;
  const my = CY + ry * 0.62;
  const scar = o.scar ? `<path d="M${CX + ex - 4} ${ey - 15} l6 14" stroke="${shade(o.skinShadow, -0.1)}" stroke-width="1.6" opacity=".85" fill="none" stroke-linecap="round"/><path d="M${CX + ex - 3} ${ey - 14} l5 12" stroke="${o.skinLight}" stroke-width=".7" opacity=".6" fill="none"/>` : '';

  const beard = o.beard ? `
      <path d="M${CX - rx * 0.98} ${CY + 1} C${CX - rx * 1.02} ${CY + ry * 0.7} ${CX - rx * 0.6} ${CY + ry * 1.18} ${CX} ${CY + ry * 1.3} C${CX + rx * 0.6} ${CY + ry * 1.18} ${CX + rx * 1.02} ${CY + ry * 0.7} ${CX + rx * 0.98} ${CY + 1} C${CX + rx * 0.86} ${CY + ry * 0.35} ${CX + rx * 0.5} ${CY + ry * 0.42} ${CX + rx * 0.34} ${CY + ry * 0.42} L${CX - rx * 0.34} ${CY + ry * 0.42} C${CX - rx * 0.5} ${CY + ry * 0.42} ${CX - rx * 0.86} ${CY + ry * 0.35} ${CX - rx * 0.98} ${CY + 1}Z" fill="${x.u('beardg')}"/>
      ${Array.from({ length: 11 }, (_, i) => { const u = (i - 5) / 5; return `<path d="M${CX + u * rx * 0.7} ${CY + ry * 0.55} q${u * 3} ${ry * 0.3} ${u * 7} ${ry * 0.62 - Math.abs(u) * 8}" fill="none" stroke="${o.beardDark}" stroke-width="1.1" opacity=".55"/>`; }).join('')}` : '';
  const mustache = o.beard ? `
      <path d="M${CX} ${my - 6} C${CX + 9} ${my - 11} ${CX + 20} ${my - 6} ${CX + 24} ${my - 1} C${CX + 15} ${my - 3} ${CX + 7} ${my - 2} ${CX} ${my - 3} C${CX - 7} ${my - 2} ${CX - 15} ${my - 3} ${CX - 24} ${my - 1} C${CX - 20} ${my - 6} ${CX - 9} ${my - 11} ${CX} ${my - 6}Z" fill="${x.u('beardg')}"/>` : '';

  const defs = `
    ${rg('skin', [[0, o.skinLight], [0.55, o.skin], [1, o.skinShadow]], 0.4, 0.32, 0.85)}
    ${lg('lidg', [[0, o.skin], [1, mix(o.skin, o.skinShadow, 0.45)]], 0, 0, 0, 1)}
    ${rg('iris', [[0, shade(o.eye, 0.35)], [0.6, o.eye], [1, shade(o.eye, -0.5)]])}
    ${lg('beardg', [[0, shade(o.beard ?? '#000', 0.15)], [1, shade(o.beard ?? '#000', -0.25)]], 0, 0, 1, 1)}
    ${lg('neckg', [[0, shade(o.skinShadow, -0.1)], [0.5, o.skin], [1, shade(o.skinShadow, -0.15)]])}
    <filter id="${x.id('blur6')}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6"/></filter>`;

  const back = `
    <path d="M${CX - 16} ${CY + ry * 0.7} L${CX - 19} 196 L${CX + 19} 196 L${CX + 16} ${CY + ry * 0.7}Z" fill="${x.u('neckg')}"/>
    <path d="M${CX - 16} ${CY + ry * 0.95} Q${CX} ${CY + ry * 1.25} ${CX + 16} ${CY + ry * 0.95} L${CX + 16} ${CY + ry * 0.75} L${CX - 16} ${CY + ry * 0.75}Z" fill="#000" opacity=".28"/>
    ${o.ear === false ? '' : `<ellipse cx="${CX - rx * 1.0}" cy="${CY + 3}" rx="5" ry="9" fill="${x.u('skin')}"/><ellipse cx="${CX + rx * 1.0}" cy="${CY + 3}" rx="5" ry="9" fill="${x.u('skin')}"/>
    <path d="M${CX - rx - 1} ${CY - 2} q-2 6 1 11" stroke="${o.skinShadow}" fill="none" stroke-width="1.3" opacity=".7"/><path d="M${CX + rx + 1} ${CY - 2} q2 6 -1 11" stroke="${o.skinShadow}" fill="none" stroke-width="1.3" opacity=".7"/>`}
    <path d="${contour}" fill="${x.u('skin')}"/>`;

  const face = `
    <path d="M${CX - rx * 0.9} ${CY - ry * 0.3} Q${CX - rx * 0.5} ${CY - ry * 0.55} ${CX - rx * 0.2} ${CY - ry * 0.28}" fill="none" stroke="${o.skinShadow}" stroke-width="5" opacity=".18" stroke-linecap="round"/>
    <path d="M${CX + rx * 0.9} ${CY - ry * 0.3} Q${CX + rx * 0.5} ${CY - ry * 0.55} ${CX + rx * 0.2} ${CY - ry * 0.28}" fill="none" stroke="${o.skinShadow}" stroke-width="5" opacity=".18" stroke-linecap="round"/>
    ${o.bald ? '' : ''}
    <path d="M${CX - rx * 0.95} ${CY + 4} Q${CX - rx * 0.8} ${CY + ry * 0.55} ${CX - rx * 0.35} ${CY + ry * 0.9}" fill="none" stroke="${o.skinShadow}" stroke-width="7" opacity=".17" stroke-linecap="round"/>
    <path d="M${CX + rx * 0.95} ${CY + 4} Q${CX + rx * 0.8} ${CY + ry * 0.55} ${CX + rx * 0.35} ${CY + ry * 0.9}" fill="none" stroke="${o.skinShadow}" stroke-width="7" opacity=".17" stroke-linecap="round"/>
    <g id="${N('nose')}">
      <path d="M${CX - 3} ${CY - 6} Q${CX - 6} ${CY + 8} ${CX - 7} ${CY + 14}" fill="none" stroke="${o.skinShadow}" stroke-width="2.4" opacity=".4" stroke-linecap="round"/>
      <path d="M${CX - 8} ${CY + 14} Q${CX} ${CY + 21} ${CX + 8} ${CY + 14}" fill="none" stroke="${shade(o.skinShadow, -0.3)}" stroke-width="2.2" opacity=".6" stroke-linecap="round"/>
      <ellipse cx="${CX - 2.5}" cy="${CY + 7}" rx="2.2" ry="5" fill="${o.skinLight}" opacity=".35"/>
      <ellipse cx="${CX - 4.6}" cy="${CY + 15}" rx="1.6" ry="1" fill="#000" opacity=".4"/><ellipse cx="${CX + 4.6}" cy="${CY + 15}" rx="1.6" ry="1" fill="#000" opacity=".4"/>
    </g>
    ${eye('L')}${eye('R')}${brow('L')}${brow('R')}${scar}
    ${beard}
    <g id="${N('mouthG')}">
      <path id="${N('mouthIn')}" fill="#2b0e12"/>
      <g clip-path="${x.u('mouthClip')}"><rect id="${N('teeth')}" x="${CX - 20}" fill="#f2ece4"/></g>
      <clipPath id="${N('mouthClip')}"><path id="${N('mouthClipP')}"/></clipPath>
      <path id="${N('lipU')}" fill="none" stroke="${o.lip}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>
      <path id="${N('lipL')}" fill="none" stroke="${mix(o.lip, o.skinLight, 0.25)}" stroke-width="3.6" stroke-linecap="round" opacity=".95"/>
    </g>
    ${mustache}
    <g id="${N('wr')}" fill="none" stroke="${o.skinShadow}" stroke-linecap="round" stroke-width="1.3">
      <path id="${N('crowL')}" d="M${CX - ex - 15} ${ey - 1} l-5 -3 M${CX - ex - 15} ${ey + 2} l-6 0 M${CX - ex - 14} ${ey + 5} l-5 3"/>
      <path id="${N('crowR')}" d="M${CX + ex + 15} ${ey - 1} l5 -3 M${CX + ex + 15} ${ey + 2} l6 0 M${CX + ex + 14} ${ey + 5} l5 3"/>
      <path id="${N('nasoL')}" d="M${CX - 9} ${CY + 14} Q${CX - 15} ${CY + 24} ${CX - 14} ${my - 3}"/>
      <path id="${N('nasoR')}" d="M${CX + 9} ${CY + 14} Q${CX + 15} ${CY + 24} ${CX + 14} ${my - 3}"/>
      <path id="${N('fore')}" d="M${CX - 17} ${ey - 24} q17 -4 34 0 M${CX - 14} ${ey - 28} q14 -3 28 0"/>
      <path id="${N('frown')}" d="M${CX - 4} ${ey - 13} l0 -7 M${CX + 4} ${ey - 13} l0 -7"/>
    </g>
    <path d="M${CX - 4} ${my + (o.beard ? 12 : 11)} q4 2 8 0" stroke="${o.skinShadow}" opacity=".35" fill="none" stroke-width="1.6"/>`;

  const update = (r: Rig, pose: Pose, t: number) => {
    const blink = blinkAmt(t, r.bible.motion.blinkEvery);
    const open = clamp(pose.eyeOpen * (1 - blink) * (1 - pose.squint * 0.28));
    const lidH = (1 - open) * (eyeH * 1.8) + 0.6;
    const lowH = pose.squint * eyeH * 0.5 + blink * 0.2 * eyeH;
    const gx = pose.lookX * 3.2 + pose.headYaw * 1.2, gy = pose.lookY * 1.8 + pose.headNod * 0.8;
    for (const s of ['L', 'R'] as const) {
      const cx = s === 'L' ? CX - ex : CX + ex;
      // tilt lids to express anger/sadness: browTilt<0 → inner end lower
      const inner = s === 'L' ? 1 : -1;
      const tilt = -pose.browTilt * 2.6;       // + = inner lower
      const tOuter = lidH + Math.max(0, -tilt) * 0.5, tInner = lidH + tilt + (tilt > 0 ? 0 : 0);
      const xi = cx + inner * eyeW * 1.3, xo = cx - inner * eyeW * 1.3, top = ey - eyeH * 1.4;
      r.attr('lid' + s, 'd', `M${f(xo)} ${f(top)} L${f(xi)} ${f(top)} L${f(xi)} ${f(top + clamp(tInner, 0, 40))} Q${f(cx)} ${f(top + clamp((tInner + tOuter) / 2 + 1.2, 0, 40))} ${f(xo)} ${f(top + clamp(tOuter, 0, 40))}Z`);
      r.attr('low' + s, 'd', `M${f(cx - eyeW * 1.3)} ${f(ey + eyeH * 1.3)} L${f(cx + eyeW * 1.3)} ${f(ey + eyeH * 1.3)} L${f(cx + eyeW * 1.3)} ${f(ey + eyeH * 1.3 - lowH)} Q${f(cx)} ${f(ey + eyeH * 1.3 - lowH - 1.5)} ${f(cx - eyeW * 1.3)} ${f(ey + eyeH * 1.3 - lowH)}Z`);
      r.tf('iris' + s, `translate(${f(gx)} ${f(gy)})`);
      r.attr('crease' + s, 'd', `M${f(cx - eyeW)} ${f(ey - eyeH * (1.4 + (1 - open) * 0.2) - 2)} Q${f(cx)} ${f(ey - eyeH * 1.9 - (1 - open) * 1)} ${f(cx + eyeW)} ${f(ey - eyeH * 1.3 - 2)}`);
      if (o.glowEyes) r.attr('eg' + s, 'opacity', f((0.25 + pose.power * 0.6) * open));
      // brows
      const ix = cx + inner * eyeW * -0.0;
      const bIn = cx + inner * 11, bOut = cx - inner * 13;
      const bY = ey - 13.5 - pose.brow * 5.2 - pose.browAsym * (s === 'L' ? 1 : -1) * 3.6;
      const bInY = bY + pose.browTilt * -4.4 - (pose.brow < 0 ? 0 : 0);
      const bOutY = bY + pose.browTilt * 1.8 + 1.2;
      const bMidY = Math.min(bInY, bOutY) - 2.4 - pose.brow * 1.4;
      void ix;
      r.attr('brow' + s, 'd', o.ethereal ? '' : `M${f(bIn)} ${f(bInY)} Q${f((bIn + bOut) / 2)} ${f(bMidY)} ${f(bOut)} ${f(bOutY)}`);
    }
    const E = o.ethereal ? 0.3 : 1, sm0 = pose.mouthSmile;
    r.attr('crowL', 'opacity', f(clamp(pose.squint * 0.8 + Math.max(0, sm0) * 0.9) * 0.8 * E)); r.attr('crowR', 'opacity', f(clamp(pose.squint * 0.8 + Math.max(0, sm0) * 0.9) * 0.8 * E));
    const nz = clamp(Math.abs(sm0) * 0.7 + (pose.browTilt < -0.3 ? 0.3 : 0)) * 0.75 * E;
    r.attr('nasoL', 'opacity', f(nz)); r.attr('nasoR', 'opacity', f(nz));
    r.attr('fore', 'opacity', f(clamp(pose.brow) * 0.8 * E)); r.attr('frown', 'opacity', f(clamp(-pose.brow * 0.7 - pose.browTilt * 0.7) * 0.9 * E));
    // mouth
    const W = (13 + pose.mouthSmile * 2.2) * (1 - 0.34 * pose.mouthRound) + pose.mouthOpen * 0.5;
    const yc = my + 1, sm = pose.mouthSmile * 3.6, op = pose.mouthOpen * 10.5;
    const xl = CX - W, xr = CX + W;
    const cy = yc - sm, cyl = cy - pose.mouthSkew * 2.8, cyr = cy + pose.mouthSkew * 2.8;
    const up = `M${f(xl)} ${f(cyl)} Q${f(CX - W * 0.5)} ${f(yc - 2.6 - op * 0.08)} ${f(CX)} ${f(yc - 2.2)} Q${f(CX + W * 0.5)} ${f(yc - 2.6 - op * 0.08)} ${f(xr)} ${f(cyr)}`;
    const low = `Q${f(CX + W * 0.55)} ${f(yc + op + 3.6 + pose.mouthRound * 1.5 - sm * 0.5)} ${f(CX)} ${f(yc + op + 4.2 + pose.mouthRound * 1.5)} Q${f(CX - W * 0.55)} ${f(yc + op + 3.6 + pose.mouthRound * 1.5 - sm * 0.5)} ${f(xl)} ${f(cyl)}`;
    r.attr('mouthIn', 'd', up + low + 'Z');
    r.attr('mouthClipP', 'd', up + low + 'Z');
    r.attr('mouthIn', 'opacity', op > 0.4 ? 1 : 0);
    r.attr('teeth', 'y', f(yc - 3)); r.attr('teeth', 'width', 40); r.attr('teeth', 'height', f(Math.min(op, 4.2)));
    r.attr('lipU', 'd', up);
    const lowY = yc + op + 4.2 + pose.mouthRound * 1.5;
    r.attr('lipL', 'd', `M${f(xr - 2)} ${f(cyr + 1.2)} Q${f(CX + W * 0.55)} ${f(lowY - 0.6 - sm * 0.5)} ${f(CX)} ${f(lowY)} Q${f(CX - W * 0.55)} ${f(lowY - 0.6 - sm * 0.5)} ${f(xl + 2)} ${f(cyl + 1.2)}`);
  };
  return { back, face, front: '', defs, update };
}
