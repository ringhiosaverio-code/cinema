import { shade } from '../core/math';
import { humanFace } from '../rig/faces';
import { hands, Side, torsoPath } from '../rig/body';
import { Art, ArtCtx, FL, SHN, TH, UL } from '../rig/rig';
import { f, lg, limbPath, rg, rivets, ST } from '../rig/svg';
import type { PersonLook } from '../bible/types';

/**
 * PERSONA – rig parametrico condiviso dal cast: il look (capelli, abito, mantello, scudo, ali, braccio di cristallo)
 * è dichiarato nella Character Bible (`look`), i colori nei token `colors`.
 */
export function personArt(x: ArtCtx): Art {
  const c = x.c, P = x.P, u = x.u, id = x.id;
  const L = (x.b.look ?? { hair: 'short', outfit: 'tunic', mark: 'none' }) as PersonLook;
  const sw = P.sw, cw = P.cw, ww = P.ww, hw = P.hw, A = P.arm, Lg = P.leg;
  const face = humanFace(x, {
    skin: c.skin, skinShadow: c.skinShadow, skinLight: c.skinLight, eye: x.b.eyes.color, brow: shade(c.hairDark, -0.2),
    lip: shade(c.skinShadow, 0.05), jaw: 0.7, glowEyes: !!L.glow, browThick: L.hair === 'bald' ? 3.4 : 4, scar: L.scar, bald: L.hair === 'bald',
    beard: L.beard ? c.hair : undefined, beardDark: L.beard ? c.hairDark : undefined,
  } as any);
  const defs = `${face.defs}
    ${lg('outG', [[0, shade(c.outfit, 0.3)], [0.5, c.outfit], [1, c.outfitDark]], 0, 0, 1, 1)}
    ${lg('outV', [[0, shade(c.outfit, 0.25)], [0.5, c.outfit], [1, c.outfitDark]], 0, 0, 0, 1)}
    ${lg('trimG', [[0, shade(c.trim, 0.5)], [0.5, c.trim], [1, shade(c.trim, -0.5)]], 0, 0, 1, 1)}
    ${lg('bootG', [[0, shade(c.boot, 0.3)], [1, shade(c.boot, -0.4)]], 0, 0, 0, 1)}
    ${lg('hairG', [[0, c.hairDark], [0.45, c.hair], [1, c.hairDark]], 0, 0, 1, 1)}
    ${lg('skinArm', [[0, c.skinLight], [0.35, c.skin], [1, c.skinShadow]], 0, 0, 1, 0)}
    ${lg('capeG', [[0, c.outfitDark], [0.5, shade(c.outfit, 0.12)], [1, c.outfitDark]], 0, 0, 1, 0)}
    ${lg('crysG', [[0, '#fff'], [0.4, c.accent], [1, shade(c.accent, -0.5)]], 0, 0, 1, 1)}
    ${rg('glowG', [[0, '#fff', 0.8], [0.35, c.accent, 0.5], [1, c.accent, 0]])}`;
  const outfitFill = L.outfit === 'armor' ? u('outV') : u('outG');
  const mark = (cy: number) => L.mark === 'star'
    ? `<path d="M200 ${cy - 14} L${f(200 + 4)} ${cy - 4} L${f(200 + 14)} ${cy - 4} L${f(200 + 6)} ${cy + 3} L${f(200 + 9)} ${cy + 13} L200 ${cy + 7} L${f(200 - 9)} ${cy + 13} L${f(200 - 6)} ${cy + 3} L${f(200 - 14)} ${cy - 4} L${f(200 - 4)} ${cy - 4}Z" fill="${u('trimG')}" stroke="#000" stroke-opacity=".4"/>`
    : L.mark === 'ring' ? `<circle cx="200" cy="${cy}" r="12" fill="none" stroke="${u('trimG')}" stroke-width="3.4"/><circle cx="200" cy="${cy}" r="4.5" fill="${c.accent}"/>`
    : L.mark === 'wave' ? `<path d="M${200 - 14} ${cy} q7 -10 14 0 t14 0" ${ST(c.trim, 3.4, 1)}/>`
    : L.mark === 'bolt' ? `<path d="M${200 + 4} ${cy - 14} L${200 - 8} ${cy + 2} L${200 - 1} ${cy + 2} L${200 - 5} ${cy + 14} L${200 + 9} ${cy - 3} L${200 + 1} ${cy - 3}Z" fill="${c.accent}" stroke="#000" stroke-opacity=".4"/>` : '';
  const longSkirt = L.outfit === 'robe' || L.outfit === 'coat';
  const skirtLen = L.outfit === 'robe' ? 740 : L.outfit === 'coat' ? 560 : 470;
  const torso = `
    <path d="${torsoPath(sw, cw, ww, hw)}" fill="${outfitFill}"/>
    ${L.outfit === 'armor' ? `<path d="M${200 - cw + 4} 208 Q200 194 ${200 + cw - 4} 208 L${200 + cw - 6} 268 Q200 296 ${200 - cw + 6} 268Z" fill="${u('outV')}" stroke="${c.outfitDark}" stroke-width="1.6"/><path d="M${200 - cw + 10} 224 Q200 238 ${200 + cw - 10} 224" ${ST(c.trim, 2, 0.8)}/>` : ''}
    ${L.outfit === 'coat' || L.outfit === 'robe' ? `<path d="M200 196 L${200 - 24} 300 M200 196 L${200 + 24} 300" ${ST(c.trim, 2.4, 0.8)}/><path d="M200 196 L200 400" ${ST(c.outfitDark, 2, 0.6)}/>` : ''}
    ${L.outfit === 'suit' ? `<path d="M200 200 L200 340" ${ST(c.accent, 1.8, 0.7)}/><path d="M${200 - cw + 6} 250 Q200 262 ${200 + cw - 6} 250" ${ST(c.accent, 1.6, 0.6)}/>` : ''}
    ${mark(246)}
    <rect x="${200 - ww - 3}" y="342" width="${(ww + 3) * 2}" height="14" rx="4" fill="${u('bootG')}" stroke="#000" stroke-opacity=".5"/>
    <rect x="${200 - 8}" y="343" width="16" height="12" rx="3" fill="${u('trimG')}"/>
    <g id="${id('tabard')}">
      <path d="M${200 - hw + 2} 356 L${200 + hw - 2} 356 L${200 + hw + (longSkirt ? 16 : 6)} ${skirtLen} L${200 - hw - (longSkirt ? 16 : 6)} ${skirtLen}Z" fill="${longSkirt ? outfitFill : u('outG')}" stroke="#000" stroke-opacity=".45"/>
      ${longSkirt ? `<path d="M200 360 L200 ${skirtLen - 6}" ${ST('#000', 2, 0.2)}/><path d="M${200 - hw - 14} ${skirtLen - 4} L${200 + hw + 14} ${skirtLen - 4}" ${ST(c.trim, 2.4, 0.9)}/>` : ''}
    </g>
    <path d="M${200 - 16} 176 Q200 168 ${200 + 16} 176 L${200 + 26} 194 Q200 202 ${200 - 26} 194Z" fill="${u('outV')}"/>`;
  const skin = (len: number, w0: number, wm: number, w1: number) => `<path d="${limbPath(len, w0, wm, w1)}" fill="${u('skinArm')}"/>`;
  const upperArm = (s: Side) => `
    <path d="${limbPath(UL, 24 * A, 26 * A, 20 * A)}" fill="${u('outG')}" stroke="#000" stroke-opacity=".4"/>
    <path d="M${-12 * A} 18 Q${-14 * A} 52 ${-10 * A} 86" ${ST(c.outfitDark, 3, 0.3)}/>
    ${L.outfit === 'armor' ? `<path d="M-34 -2 Q-34 -30 0 -30 Q34 -30 34 -2 Q30 24 0 26 Q-30 24 -34 -2Z" fill="${u('outV')}" stroke="${c.outfitDark}" stroke-width="1.5"/><path d="M-28 6 Q0 18 28 6" ${ST(c.trim, 2.6, 0.9)}/>` : ''}`;
  const crys = (s: Side) => L.crystalArm && s === 'R';
  const foreArm = (s: Side) => crys(s)
    ? `<path d="${limbPath(FL, 20 * A, 22 * A, 16 * A)}" fill="${u('crysG')}" stroke="${shade(c.accent, -0.5)}" stroke-width="1.6" opacity=".92"/><path d="M-6 10 L2 50 L-4 90 M7 20 L10 70" ${ST('#fff', 1.4, 0.55)}/>`
    : `${skin(FL, 19 * A, 21 * A, 15 * A)}
    <path d="${limbPath(40, 20 * A, 21 * A, 18 * A)}" fill="${u('outG')}" stroke="#000" stroke-opacity=".4"/>
    <path d="M${-17 * A} ${FL - 40} L${17 * A} ${FL - 40} L${15 * A} ${FL - 12} L${-15 * A} ${FL - 12}Z" fill="${L.outfit === 'armor' || L.outfit === 'suit' ? u('trimG') : u('bootG')}" stroke="#000" stroke-opacity=".5"/>
    ${L.shield && s === 'L' ? `<g transform="translate(${-34} 54)"><circle r="44" fill="${u('outV')}" stroke="${c.trim}" stroke-width="5"/><circle r="30" fill="none" stroke="${c.trim}" stroke-width="3"/><circle r="16" fill="none" stroke="${c.accent}" stroke-width="3"/><circle r="5" fill="${c.accent}"/><path d="M-44 0 L-30 0 M30 0 L44 0" stroke="${c.trim}" stroke-width="4"/></g>` : ''}`;
  const H = (s: Side) => hands(s, c.skin, shade(c.skin, -0.06), c.skinShadow, c.skinLight, 1);
  const glow = (n: string) => L.glow ? `<circle id="${id(n)}" cx="0" cy="12" r="40" fill="${u('glowG')}" opacity="0"/>` : '';
  const handOpen = (s: Side) => glow('gl' + s) + H(s).open;
  const handFist = (s: Side) => glow('gf' + s) + H(s).fist;
  const thigh = () => `<path d="${limbPath(TH, 28 * Lg, 26 * Lg, 21 * Lg)}" fill="${u('outG')}" stroke="#000" stroke-opacity=".5"/><path d="M${-9 * Lg} 20 L${-7 * Lg} ${TH - 14}" ${ST(shade(c.outfit, 0.45), 3, 0.25)}/>`;
  const shin = () => `<ellipse cx="0" cy="0" rx="${21 * Lg}" ry="14" fill="${u('outG')}"/><path d="${limbPath(SHN, 20 * Lg, 18 * Lg, 14 * Lg)}" fill="${u('bootG')}" stroke="#000" stroke-opacity=".6"/><path d="M${-16 * Lg} 34 L${16 * Lg} 34" ${ST(c.trim, 2.2, 0.85)}/>`;
  const foot = () => `<path d="M-17 -14 L17 -14 L19 2 Q33 6 32 16 L-30 16 Q-31 5 -19 2Z" fill="${u('bootG')}" stroke="#000" stroke-opacity=".7" stroke-width="1.5"/><path d="M-30 16 L32 16 L32 20 L-30 20Z" fill="#0a0806"/>`;
  const cape = L.cape ? { fill: u('capeG'), fold: c.outfitDark, topHalf: sw - 8, hemHalf: 100, y0: 186, hemY: 740, amp: 16, speed: 1.9, rim: shade(c.outfitDark, -0.3), sitHemHalf: 48 } : undefined;
  const back = L.wings ? `<g>${[-1, 1].map(k => `<path d="M${200 + k * 20} 210 Q${200 + k * 120} 120 ${200 + k * 190} 200 Q${200 + k * 150} 215 ${200 + k * 170} 250 Q${200 + k * 110} 250 ${200 + k * 20} 290Z" fill="${u('trimG')}" stroke="#000" stroke-opacity=".5"/><path d="M${200 + k * 30} 230 Q${200 + k * 120} 170 ${200 + k * 172} 214" ${ST('#000', 1.4, 0.35)}/>`).join('')}</g>` : '';
  const headBack = `<path id="${id('hairB')}" fill="${u('hairG')}" stroke="${c.hairDark}" stroke-width="1.2"/>` + face.back;
  const headFront = `<path id="${id('hairF')}" fill="${u('hairG')}" stroke="${c.hairDark}" stroke-width="1.1"/><g id="${id('extra')}"></g>`;
  return {
    defs, torso, upperArm, foreArm, handOpen, handFist, thigh, shin, foot, hipHalf: hw * 0.55, cape, back,
    headBack, face: face.face, headFront,
    update(r, pose, t) {
      face.update(r, pose, t);
      const ys = pose.headYaw * 6, sway = Math.sin(t * 2.2) * 3 * (0.5 + pose.wind);
      let hb = '', hf = '', ex = '';
      const top = (k: number) => `M${162 + ys * 0.6} 104 C${156 + ys * 0.6} ${46 - k} ${244 + ys * 0.6} ${46 - k} ${238 + ys * 0.6} 104 L${231 + ys * 0.6} 84 Q${200 + ys * 0.6} ${70 - k} ${169 + ys * 0.6} 84Z`;
      switch (L.hair) {
        case 'bald': break;
        case 'crop': hf = top(-4); break;
        case 'short': hf = top(0); hb = `M${166 + ys} 100 C${160 + ys} 60 ${240 + ys} 60 ${234 + ys} 100 L${232 + ys} 128 L${168 + ys} 128Z`; break;
        case 'mohawk': hf = `M${192 + ys * 0.6} 74 L${196 + ys * 0.6} 52 L${204 + ys * 0.6} 52 L${208 + ys * 0.6} 74Z`; hb = top(-2); break;
        case 'long': hf = top(2); hb = `M${165 + ys} 96 C${150 + ys} 40 ${250 + ys} 40 ${235 + ys} 96 C${246 + ys} 150 ${252 + ys + sway} 220 ${244 + ys + sway} 262 Q${200 + ys} 280 ${156 + ys + sway} 262 C${148 + ys + sway} 220 ${154 + ys} 150 ${165 + ys} 96Z`; break;
        case 'bun': hf = top(0); hb = `M${166 + ys} 100 C${160 + ys} 62 ${240 + ys} 62 ${234 + ys} 100 L${232 + ys} 124 L${168 + ys} 124Z`; ex = `<circle cx="${200 + ys * 0.6}" cy="58" r="15" fill="${c.hair}" stroke="${c.hairDark}" stroke-width="1.2"/>`; break;
        case 'braid': hf = top(0); hb = `M${166 + ys} 100 C${160 + ys} 60 ${240 + ys} 60 ${234 + ys} 100 L${232 + ys} 126 L${168 + ys} 126Z`; ex = `<path d="M${236 + ys * 0.6} 100 Q${252 + ys} 160 ${244 + sway + ys} 230" fill="none" stroke="${c.hairDark}" stroke-width="12" stroke-linecap="round"/><path d="M${236 + ys * 0.6} 100 Q${252 + ys} 160 ${244 + sway + ys} 230" fill="none" stroke="${c.hair}" stroke-width="8.5" stroke-linecap="round" stroke-dasharray="5 3"/>`; break;
      }
      r.attr('hairB', 'd', hb || 'M0 0'); r.attr('hairF', 'd', hf || 'M0 0'); r.$('extra').innerHTML = ex;
      if (L.glow) for (const s of ['L', 'R'] as const) { r.attr('gl' + s, 'opacity', f(pose.power * 0.8)); r.attr('gf' + s, 'opacity', f(pose.power * 0.9)); }
    },
  };
}
void rivets;
