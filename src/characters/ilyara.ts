import { clamp, hash, shade, TAU } from '../core/math';
import { humanFace } from '../rig/faces';
import { hands, Side, torsoPath } from '../rig/body';
import { Art, ArtCtx, FL, SHN, TH, UL } from '../rig/rig';
import { f, lg, limbPath, rg, ST } from '../rig/svg';

/** Onnisciente – l'Entità cosmica: luce dorata, veste di nebulosa, alone di raggi, fluttuazione. */
export function ilyaraArt(x: ArtCtx): Art {
  const c = x.c, P = x.P, u = x.u, id = x.id;
  const sw = P.sw, cw = P.cw, ww = P.ww, hw = P.hw, A = P.arm, Lg = P.leg;
  const face = humanFace(x, {
    skin: c.skin, skinShadow: c.skinShadow, skinLight: c.skinLight, eye: c.eyeGlow, sclera: '#ffffff', brow: c.skinShadow,
    lip: shade(c.skinShadow, 0.1), jaw: 0.2, noPupil: true, glowEyes: true, ethereal: true, ear: false,
  });
  const stars = Array.from({ length: 46 }, (_, i) => `<circle cx="${f(hash(i * 3.1) * 400)}" cy="${f(hash(i * 5.7) * 800)}" r="${f(0.7 + hash(i * 9.3) * 1.6)}" fill="#fff" opacity="${f(0.4 + hash(i * 2.2) * 0.6)}"/>`).join('');
  const defs = `${face.defs}
    ${lg('bodyG', [[0, c.skinLight], [0.5, c.skin], [1, c.energy]], 0, 0, 1, 1)}
    ${lg('bodyV', [[0, c.skinLight], [0.6, c.skin], [1, shade(c.energy, -0.1)]], 0, 0, 0, 1)}
    ${lg('nebG', [[0, c.robe], [0.3, c.nebulaA], [0.55, c.robeLight], [0.8, c.nebulaB], [1, c.robe]], 0, 0, 1, 1)}
    ${lg('nebV', [[0, c.robeLight], [0.4, c.nebulaA], [0.75, c.robe], [1, c.void]], 0, 0, 0, 1)}
    ${rg('hotG', [[0, '#fff'], [0.3, c.energyHot], [0.7, c.energy, 0.6], [1, c.energy, 0]])}
    ${rg('haloG', [[0, '#fff', 0.9], [0.4, c.energy, 0.5], [1, c.energy, 0]])}
    <pattern id="${id('stars')}" width="400" height="800" patternUnits="userSpaceOnUse">${stars}</pattern>
    <filter id="${id('glow')}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4"/></filter>`;
  const body = (d: string) => `<path d="${d}" fill="${u('bodyV')}"/><path d="${d}" fill="${u('stars')}" opacity=".18"/>`;

  const tp = torsoPath(sw, cw, ww, hw);
  const torso = `
    ${body(tp)}
    <path d="M${200 - 24} 200 Q200 296 ${200 + 24} 200 L${200 + cw - 6} 214 Q${200 + cw + 4} 300 ${200 + hw + 6} 430 L${200 - hw - 6} 430 Q${200 - cw - 4} 300 ${200 - cw + 6} 214Z" fill="${u('nebV')}"/>
    <path d="M${200 - 24} 200 Q200 296 ${200 + 24} 200 L${200 + cw - 6} 214 Q${200 + cw + 4} 300 ${200 + hw + 6} 430 L${200 - hw - 6} 430 Q${200 - cw - 4} 300 ${200 - cw + 6} 214Z" fill="${u('stars')}" opacity=".9"/>
    <path d="M${200 - 24} 200 Q200 296 ${200 + 24} 200" ${ST(c.energyHot, 2.4, 0.9)}/>
    <circle id="${id('core')}" cx="200" cy="250" r="14" fill="${u('hotG')}"/>
    <circle cx="200" cy="250" r="30" fill="${u('haloG')}" opacity=".5"/>
    <path d="M${200 - ww - 6} 352 Q200 372 ${200 + ww + 6} 352" ${ST(c.energyHot, 3.2, 0.95)}/>
    <path d="M${200 - ww - 6} 352 Q200 372 ${200 + ww + 6} 352" ${ST(c.energy, 8, 0.4)} filter="${u('glow')}"/>
    <path d="M${200 - hw - 4} 400 Q${200 - hw - 30} 560 ${200 - 96} 704 Q${200 - 48} 722 200 706 Q${200 + 48} 722 ${200 + 96} 704 Q${200 + hw + 30} 560 ${200 + hw + 4} 400Z" fill="${u('nebV')}" opacity=".96"/>
    <path d="M${200 - hw - 4} 400 Q${200 - hw - 30} 560 ${200 - 96} 704 Q${200 - 48} 722 200 706 Q${200 + 48} 722 ${200 + 96} 704 Q${200 + hw + 30} 560 ${200 + hw + 4} 400Z" fill="${u('stars')}" opacity=".7"/>
    ${[-1, 1].map(k => `<path d="M${200 + k * 24} 204 Q${200 + k * 40} 260 ${200 + k * 34} 330" ${ST(c.nebulaC, 1.6, 0.6)}/>`).join('')}`;

  const upperArm = () => `<path d="${limbPath(UL, 15.5 * A, 15.5 * A, 12 * A)}" fill="${u('bodyV')}"/>
    <path d="M${-9 * A} 10 Q${-10 * A} 50 ${-6 * A} ${UL - 8}" ${ST(c.skinLight, 3, 0.7)}/>
    <ellipse cx="0" cy="${UL}" rx="${12 * A}" ry="${6}" fill="${u('haloG')}" opacity=".5"/>
    <path d="M${-4} 4 Q${-16 * A} 40 -2 ${UL - 6}" ${ST(c.energy, 1.2, 0.55)}/>`;
  const foreArm = () => `<path d="${limbPath(FL, 12 * A, 12.5 * A, 9 * A)}" fill="${u('bodyV')}"/>
    <path d="M${-7 * A} 6 Q${-8 * A} 50 ${-5 * A} ${FL - 6}" ${ST(c.skinLight, 2.6, 0.7)}/>
    <path d="M${-13 * A} ${FL - 22} Q0 ${FL - 16} ${13 * A} ${FL - 22}" ${ST(c.energy, 3, 0.9)}/>`;
  const H = (s: Side) => hands(s, c.skin, shade(c.skin, -0.04), c.skinShadow, '#fff', 0.98);
  const glow = (n: string) => `<circle id="${id(n)}" cx="0" cy="14" r="54" fill="${u('haloG')}" opacity=".4"/>`;
  const handOpen = (s: Side) => glow('hg' + s) + H(s).open;
  const handFist = (s: Side) => glow('hf' + s) + H(s).fist;
  const thigh = () => `<path d="${limbPath(TH, 21 * Lg, 20 * Lg, 15 * Lg)}" fill="${u('nebV')}" opacity=".95"/>`;
  const shin = () => `<path d="${limbPath(SHN, 16 * Lg, 14 * Lg, 9 * Lg)}" fill="${u('bodyV')}"/><path d="M${-9 * Lg} 10 L${-6 * Lg} ${SHN - 20}" ${ST(c.skinLight, 2.4, 0.7)}/>`;
  const foot = () => `<ellipse cx="0" cy="6" rx="16" ry="6" fill="${u('hotG')}"/><path d="M-10 -10 Q0 -4 10 -10 L12 4 Q0 10 -12 4Z" fill="${u('bodyV')}"/>`;

  const cape = { fill: u('nebG'), fold: c.void, topHalf: sw - 10, hemHalf: 138, y0: 190, hemY: 770, amp: 26, speed: 1.15, opacity: 0.9, sitHemHalf: 30 };
  const rays = Array.from({ length: 18 }, (_, i) => {
    const a = i / 18 * TAU, len = i % 2 ? 62 : 86;
    return `<path d="M${f(Math.cos(a - 0.07) * 40)} ${f(Math.sin(a - 0.07) * 40)} L${f(Math.cos(a) * len)} ${f(Math.sin(a) * len)} L${f(Math.cos(a + 0.07) * 40)} ${f(Math.sin(a + 0.07) * 40)}Z" fill="${c.energy}" opacity="${i % 2 ? 0.45 : 0.75}"/>`;
  }).join('');
  const headBack = `
    <g transform="translate(200 108)"><circle r="96" fill="${u('haloG')}" opacity=".55"/><g id="${id('halo')}">${rays}</g>
    <circle r="62" fill="none" stroke="${c.energyHot}" stroke-width="1.8" opacity=".75"/></g>${face.back}`;
  const orbit = Array.from({ length: 16 }, (_, i) => `<circle id="${id('pt' + i)}" r="${f(1.6 + hash(i) * 2.6)}" fill="${i % 3 ? c.energyHot : c.nebulaC}"/>`).join('');
  return {
    defs, torso, upperArm, foreArm, handOpen, handFist, thigh, shin, foot, hipHalf: hw * 0.55, cape, hover: true,
    headBack, face: face.face, headFront: '',
    fxBack: `<ellipse id="${id('ring1')}" cx="200" cy="420" rx="200" ry="46" fill="none" stroke="${c.energy}" stroke-width="2.4" opacity=".55"/><ellipse id="${id('ring2')}" cx="200" cy="420" rx="180" ry="30" fill="none" stroke="${c.nebulaC}" stroke-width="1.6" opacity=".5"/>`,
    fxFront: `<g>${orbit}</g>`,
    update(r, pose, t) {
      face.update(r, pose, t);
      r.tf('halo', `rotate(${f(t * 6)})`);
      r.attr('core', 'opacity', f(0.75 + Math.sin(t * 2.4) * 0.2 + pose.power * 0.25));
      const g = clamp(pose.power);
      for (const s of ['L', 'R'] as const) { r.attr('hg' + s, 'opacity', f(0.35 + g * 0.6)); r.attr('hf' + s, 'opacity', f(0.35 + g * 0.6)); }
      const fl = pose.float;
      const cy = 420 - fl * 0.5 + pose.bob;
      r.attr('ring1', 'cy', f(cy + 60 + Math.sin(t) * 8)); r.attr('ring1', 'ry', f(46 + Math.sin(t * 0.7) * 8 + g * 10));
      r.attr('ring2', 'cy', f(cy - 40 + Math.cos(t * 0.8) * 8)); r.attr('ring2', 'ry', f(30 + Math.cos(t * 0.9) * 6));
      for (let i = 0; i < 16; i++) {
        const a = t * (0.35 + hash(i) * 0.5) + i * 1.9;
        const rad = 120 + hash(i + 40) * 90 + g * 30;
        r.attr('pt' + i, 'cx', f(200 + Math.cos(a) * rad));
        r.attr('pt' + i, 'cy', f(cy - 30 + Math.sin(a * 1.3) * (180 + hash(i + 9) * 80)));
        r.attr('pt' + i, 'opacity', f(0.35 + 0.55 * Math.abs(Math.sin(t * 1.5 + i))));
      }
    },
  };
}
