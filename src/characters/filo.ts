import { clamp, shade } from '../core/math';
import { hands, Side, torsoPath } from '../rig/body';
import { Art, ArtCtx, FL, SHN, TH, UL } from '../rig/rig';
import { f, lg, limbPath, rg, smoothPath, sym, Pt, ST } from '../rig/svg';

/** Ragnatela – l'Acrobata: tuta nera con reticolo smeraldo, maschera con lenti tonde ambra. */
export function filoArt(x: ArtCtx): Art {
  const c = x.c, P = x.P, u = x.u, id = x.id;
  const sw = P.sw, cw = P.cw, ww = P.ww, hw = P.hw, A = P.arm, Lg = P.leg;
  const defs = `
    ${lg('suitG', [[0, c.suitLight], [0.45, c.suit], [1, c.suitDark]], 0, 0, 1, 0.6)}
    ${lg('suitV', [[0, c.suitLight], [0.4, c.suit], [1, c.suitDark]], 0, 0, 0, 1)}
    ${lg('emG', [[0, c.emeraldLight], [0.45, c.emerald], [1, c.emeraldDark]], 0, 0, 1, 1)}
    ${lg('emV', [[0, c.emeraldLight], [0.4, c.emerald], [1, c.emeraldDark]], 0, 0, 0, 1)}
    ${lg('bootG', [[0, shade(c.boot, 0.4)], [0.5, c.boot], [1, shade(c.boot, -0.5)]], 0, 0, 0, 1)}
    ${rg('lensG', [[0, '#fff8de'], [0.5, c.lens], [1, shade(c.lens, -0.45)]], 0.38, 0.35, 0.75)}
    ${rg('threadG', [[0, '#fff', 0.8], [0.4, c.thread, 0.5], [1, c.thread, 0]])}
    <pattern id="${id('lat')}" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <path d="M0 0 H14 M0 0 V14" stroke="${c.thread}" stroke-width="0.9" opacity=".55"/></pattern>
    <pattern id="${id('latF')}" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <path d="M0 0 H10 M0 0 V10" stroke="${c.thread}" stroke-width="0.8" opacity=".6"/></pattern>
    <filter id="${id('glow')}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.4"/></filter>`;

  const tpath = torsoPath(sw, cw, ww, hw);
  const torso = `
    <clipPath id="${id('tc')}"><path d="${tpath}"/></clipPath>
    <path d="${tpath}" fill="${u('suitG')}"/>
    <g clip-path="${u('tc')}">
      <path d="${tpath}" fill="${u('lat')}"/>
      <path d="M${200 - sw} 200 Q${200 - cw + 14} 270 ${200 - ww + 6} 350 L${200 - ww - 12} 350 Q${200 - cw - 6} 270 ${200 - sw - 4} 200Z" fill="${u('emG')}"/>
      <path d="M${200 + sw} 200 Q${200 + cw - 14} 270 ${200 + ww - 6} 350 L${200 + ww + 12} 350 Q${200 + cw + 6} 270 ${200 + sw + 4} 200Z" fill="${u('emG')}"/>
      <path d="M${200 - ww + 3} 350 L${200 + ww - 3} 350 L${200 + hw - 2} 384 L${200 - hw + 2} 384Z" fill="${u('emV')}" opacity=".9"/>
    </g>
    <path d="M${200 - 22} 196 Q${200 - 12} 232 200 258 Q${200 + 12} 232 ${200 + 22} 196" fill="none" stroke="${c.suitDark}" stroke-width="1.6" opacity=".6"/>
    <path d="M${200 - cw + 8} 232 Q200 258 ${200 + cw - 8} 232" ${ST('#000', 3, 0.3)}/>
    <g id="${id('emblem')}">
      <path d="M200 244 C188 226 172 232 180 244 C188 256 196 244 200 244 C204 244 212 256 220 244 C228 232 212 226 200 244Z" fill="none" stroke="${c.thread}" stroke-width="3.6" stroke-linejoin="round" filter="${u('glow')}" opacity=".7"/>
      <path d="M200 244 C188 226 172 232 180 244 C188 256 196 244 200 244 C204 244 212 256 220 244 C228 232 212 226 200 244Z" fill="none" stroke="${c.emeraldLight}" stroke-width="2.2" stroke-linejoin="round"/>
    </g>
    <path d="M${200 - ww} 360 L${200 + ww} 360" ${ST(c.band, 3, 0.9)}/>
    <rect x="${200 - 8}" y="355" width="16" height="11" rx="3" fill="${c.suitDark}" stroke="${c.thread}" stroke-width="1.2"/>
    <path d="M${200 - 14} 176 Q200 168 ${200 + 14} 176 L${200 + 20} 196 Q200 206 ${200 - 20} 196Z" fill="${u('suitV')}"/>`;

  const upperArm = (_s: Side) => `
    <clipPath id="${id('ua' + _s)}"><path d="${limbPath(UL, 18 * A, 19.5 * A, 15 * A)}"/></clipPath>
    <path d="${limbPath(UL, 18 * A, 19.5 * A, 15 * A)}" fill="${u('suitG')}"/>
    <g clip-path="${u('ua' + _s)}"><rect x="-30" y="-4" width="60" height="${UL + 8}" fill="${u('lat')}"/>
      <path d="M${-18 * A} 0 L${-12 * A} ${UL}" stroke="${c.emerald}" stroke-width="${7 * A}" opacity=".95"/></g>
    <path d="M${8 * A} 14 Q${12 * A} 44 ${8 * A} 80" ${ST(c.suitLight, 4, 0.4)}/>
    <ellipse cx="0" cy="0" rx="${20 * A}" ry="14" fill="${u('suitG')}"/><ellipse cx="0" cy="-2" rx="${16 * A}" ry="9" fill="${c.suitLight}" opacity=".25"/>`;
  const foreArm = (_s: Side) => `
    <path d="${limbPath(FL, 15 * A, 17 * A, 12 * A)}" fill="${u('emG')}"/>
    <path d="${limbPath(FL, 15 * A, 17 * A, 12 * A)}" fill="${u('latF')}" opacity=".45"/>
    <path d="M${-11 * A} 10 Q${-13 * A} 44 ${-9 * A} ${FL - 12}" ${ST(c.emeraldLight, 2.4, 0.5)}/>
    <rect x="${-15 * A}" y="${FL - 34}" width="${30 * A}" height="13" rx="5" fill="${c.band}" stroke="#000" stroke-opacity=".5"/>
    <rect x="${-7 * A}" y="${FL - 31}" width="${14 * A}" height="7" rx="2.4" fill="${c.suitDark}"/><circle cx="0" cy="${FL - 27.5}" r="2.2" fill="${c.thread}"/>
    <path d="M${-13 * A} ${FL - 12} L${13 * A} ${FL - 12}" ${ST(c.suitDark, 4, 0.8)}/>`;
  const H = (s: Side) => hands(s, c.emerald, shade(c.emerald, -0.1), c.emeraldDark, c.emeraldLight, 1.0);
  const thread = (n: string) => `<g id="${id(n)}" opacity="0"><path id="${id(n + 'P')}" d="M0 24 L0 240" fill="none" stroke="${c.thread}" stroke-width="5" opacity=".5" filter="${u('glow')}"/><path id="${id(n + 'Q')}" d="M0 24 L0 240" fill="none" stroke="#fff" stroke-width="1.5"/></g>`;
  const handOpen = (s: Side) => thread('wo' + s) + H(s).open;
  const handFist = (s: Side) => thread('wf' + s) + H(s).fist;

  const thigh = () => `
    <clipPath id="${id('th')}"><path d="${limbPath(TH, 23 * Lg, 22 * Lg, 17 * Lg)}"/></clipPath>
    <path d="${limbPath(TH, 23 * Lg, 22 * Lg, 17 * Lg)}" fill="${u('suitG')}"/>
    <g clip-path="${u('th')}"><rect x="-30" y="0" width="60" height="${TH}" fill="${u('lat')}"/><path d="M${-20 * Lg} 0 L${-15 * Lg} ${TH}" stroke="${c.emerald}" stroke-width="${6 * Lg}"/></g>
    <path d="M${8 * Lg} 20 L${6 * Lg} ${TH - 20}" ${ST(c.suitLight, 4, 0.35)}/>`;
  const shin = () => `
    <path d="${limbPath(SHN, 17 * Lg, 16 * Lg, 11.5 * Lg)}" fill="${u('suitG')}"/>
    <path d="M${-13 * Lg} 6 L${-9 * Lg} ${SHN - 40}" stroke="${c.emerald}" stroke-width="${5 * Lg}" stroke-linecap="round" opacity=".95"/>
    <ellipse cx="0" cy="0" rx="${18 * Lg}" ry="12" fill="${u('emV')}"/>
    <path d="${limbPath(SHN - 70, 16 * Lg, 15.5 * Lg, 11.8 * Lg)}" transform="translate(0 70)" fill="${u('bootG')}"/>
    <path d="M${-15 * Lg} ${SHN - 112} L${15 * Lg} ${SHN - 112}" stroke="${c.suitDark}" stroke-width="5"/>
    <path d="M${-11 * Lg} ${SHN - 100} L${-9 * Lg} ${SHN - 20}" ${ST(c.emeraldLight, 2, 0.5)}/>`;
  const foot = () => `
    <path d="M-14 -16 L14 -16 L16 2 Q28 6 27 15 L-23 15 Q-24 5 -16 2Z" fill="${u('bootG')}" stroke="#000" stroke-opacity=".5" stroke-width="1.4"/>
    <path d="M-23 15 L27 15 L27 19 L-23 19Z" fill="${c.suitDark}"/><path d="M-13 -4 Q0 2 13 -4" ${ST(c.emeraldLight, 1.6, 0.6)}/>`;

  // ------- mask -------
  const mp: Pt[] = [[200, 70], [219, 74], [228, 92], [229, 112], [224, 132], [213, 148], [200, 154]];
  const md = smoothPath([...mp, ...mp.slice(1, -1).reverse().map(([a, b]) => [400 - a, b] as Pt)], true, 0.55);
  const lens = (s: 'L' | 'R') => {
    const k = s === 'L' ? -1 : 1, cx = 200 + k * 15.5, cy = 104;
    return `
    <g id="${id('lensG' + s)}">
      <clipPath id="${id('lensC' + s)}"><ellipse cx="${cx}" cy="${cy}" rx="11.6" ry="12.4"/></clipPath>
      <ellipse cx="${cx}" cy="${cy}" rx="14.4" ry="15" fill="${c.lensRim}"/>
      <ellipse cx="${cx}" cy="${cy}" rx="11.8" ry="12.6" fill="${u('lensG')}"/>
      <g clip-path="${u('lensC' + s)}">
        <ellipse id="${id('pup' + s)}" cx="${cx}" cy="${cy}" rx="4.2" ry="4.6" fill="${c.lensRim}" opacity=".55"/>
        <path id="${id('lid' + s)}" fill="${c.lensRim}"/>
        <path id="${id('low' + s)}" fill="${c.lensRim}"/>
        <ellipse cx="${cx - k * 4}" cy="${cy - 5}" rx="3.2" ry="2" fill="#fff" opacity=".8"/>
      </g>
      <ellipse cx="${cx}" cy="${cy}" rx="14.4" ry="15" fill="none" stroke="${c.thread}" stroke-width="1" opacity=".35"/>
    </g>`;
  };
  const headBack = `
    <path d="M${200 - 17} 148 L${200 - 20} 196 L${200 + 20} 196 L${200 + 17} 148Z" fill="${u('suitV')}"/>
    <path d="${md}" fill="${u('suitG')}" stroke="${c.suitDark}" stroke-width="2"/>`;
  const face = `
    <clipPath id="${id('mc')}"><path d="${md}"/></clipPath>
    <g clip-path="${u('mc')}">
      <path d="${md}" fill="${u('lat')}" opacity=".9"/>
      <path d="M200 70 L200 156" ${ST(c.thread, 1.4, 0.55)}/>
      <path d="M170 98 Q200 90 230 98 M172 122 Q200 130 228 122 M176 140 Q200 148 224 140" ${ST(c.thread, 1, 0.45)}/>
      <path d="M164 72 L170 150 L162 150Z M236 72 L230 150 L238 150Z" fill="#000" opacity=".25"/>
      <path d="M170 80 Q200 72 230 80" ${ST(c.suitLight, 5, 0.3)}/>
    </g>
    <g id="${id('nose')}"><path d="M200 118 L200 132" ${ST('#000', 1.8, 0.4)}/><path d="M194 134 Q200 138 206 134" ${ST('#000', 1.4, 0.45)}/></g>
    ${lens('L')}${lens('R')}
    <path id="${id('crease')}" fill="none" stroke="#000" stroke-width="1.6" stroke-linecap="round" opacity=".55"/>`;

  return {
    defs, torso, upperArm, foreArm, handOpen, handFist, thigh, shin, foot, hipHalf: hw * 0.55,
    headBack, face, headFront: '',
    update(r, pose, t) {
      const eo = clamp(pose.eyeOpen);
      for (const s of ['L', 'R'] as const) {
        const k = s === 'L' ? -1 : 1, cx = 200 + k * 15.5, cy = 104;
        // upper lid: covers from top, slanted by browTilt (angry: inner end lower)
        const cover = (1 - eo) * 26 + 0.4 + Math.max(0, -pose.browTilt) * 3.5;
        const slant = -pose.browTilt * 5.5 * (-k) * -1;           // + = inner lower
        const inner = -k;                                          // inner side direction
        const yo = cy - 14 + cover - slant * 0.3 * 0, yi = cy - 14 + cover + slant;
        r.attr('lid' + s, 'd', `M${f(cx - inner * 16)} ${f(cy - 18)} L${f(cx + inner * 16)} ${f(cy - 18)} L${f(cx + inner * 16)} ${f(yi)} Q${f(cx)} ${f((yo + yi) / 2 + 1.5)} ${f(cx - inner * 16)} ${f(yo)}Z`);
        const lw = pose.squint * 8 + Math.max(0, pose.browTilt) * 2;
        r.attr('low' + s, 'd', `M${f(cx - 16)} ${f(cy + 16)} L${f(cx + 16)} ${f(cy + 16)} L${f(cx + 16)} ${f(cy + 16 - lw)} Q${f(cx)} ${f(cy + 15 - lw - 2.4)} ${f(cx - 16)} ${f(cy + 16 - lw)}Z`);
        r.attr('pup' + s, 'transform', `translate(${f(pose.lookX * 4 + pose.headYaw * 1.5)} ${f(pose.lookY * 3)})`);
        r.attr('lensG' + s, 'transform', `translate(0 ${f(-pose.brow * 1.5 - pose.browAsym * (s === 'L' ? 1 : -1) * 1.8)})`);
      }
      // hidden mouth cue: crease reacts to open / smile
      const mo = pose.mouthOpen, sm = pose.mouthSmile;
      r.attr('crease', 'd', `M${f(191 - mo * 1.5)} ${f(141 - sm * 2 - pose.mouthSkew * 2)} Q200 ${f(143 + mo * 7 + sm * 1)} ${f(209 + mo * 1.5)} ${f(141 - sm * 2 + pose.mouthSkew * 2)}`);
      r.attr('crease', 'opacity', f(0.35 + mo * 0.5));
      const pulse = 0.8 + Math.sin(t * 4) * 0.2 + pose.power * 0.4;
      r.attr('emblem', 'opacity', f(clamp(pulse)));
      for (const s of ['L', 'R'] as const) {
        const p = clamp(pose.power);
        for (const pre of ['wo', 'wf']) {
          r.attr(pre + s, 'opacity', f(p));
          const len = 90 + p * 460;
          const bow = Math.sin(t * 9 + (s === 'L' ? 0 : 1.5)) * 6 * p;
          const d = `M0 24 Q${f(bow)} ${f(len / 2)} 0 ${f(len)}`;
          r.attr(pre + s + 'P', 'd', d); r.attr(pre + s + 'Q', 'd', d);
        }
      }
    },
  };
}
