import { clamp, noise, shade } from '../core/math';
import { humanFace } from '../rig/faces';
import { hands, Side, torsoPath } from '../rig/body';
import { Art, ArtCtx, FL, SHN, TH, UL } from '../rig/rig';
import { f, lg, limbPath, rg, rivets, ST } from '../rig/svg';
import { hash } from '../core/math';

/** Tuonante – il Dio guerriero: massiccio, mantello blu tempesta, capelli argento, fulmini ambra. */
export function brontarArt(x: ArtCtx): Art {
  const c = x.c, P = x.P, u = x.u, id = x.id;
  const sw = P.sw, cw = P.cw, ww = P.ww, hw = P.hw, A = P.arm, Lg = P.leg;
  const face = humanFace(x, {
    skin: c.skin, skinShadow: c.skinShadow, skinLight: c.skinLight, eye: x.b.eyes.color, brow: shade(c.hairDark, -0.2),
    lip: shade(c.skinShadow, 0.05), jaw: 0.95, glowEyes: true, browThick: 5, scar: true, beard: c.beard, beardDark: c.hairDark, browFlat: undefined,
  } as any);
  const defs = `${face.defs}
    ${lg('capeG', [[0, c.capeDark], [0.25, c.cape], [0.5, shade(c.cape, 0.18)], [0.75, c.cape], [1, c.capeDark]], 0, 0, 1, 0)}
    ${lg('armorG', [[0, c.armorLight], [0.45, c.armor], [1, c.armorDark]], 0, 0, 1, 1)}
    ${lg('armorV', [[0, c.armorLight], [0.4, c.armor], [1, c.armorDark]], 0, 0, 0, 1)}
    ${lg('goldG', [[0, shade(c.gold, 0.5)], [0.5, c.gold], [1, shade(c.gold, -0.5)]], 0, 0, 1, 1)}
    ${lg('suitG', [[0, shade(c.suit, 0.3)], [1, shade(c.suit, -0.4)]], 0, 0, 1, 1)}
    ${lg('leatherG', [[0, shade(c.leather, 0.3)], [1, shade(c.leather, -0.3)]], 0, 0, 0, 1)}
    ${lg('hairG', [[0, c.hairDark], [0.4, c.hair], [0.7, shade(c.hair, 0.3)], [1, c.hairDark]], 0, 0, 1, 1)}
    ${lg('skinArm', [[0, c.skinLight], [0.35, c.skin], [1, c.skinShadow]], 0, 0, 1, 0)}
    ${rg('boltG', [[0, '#fff', 0.8], [0.3, c.lightning, 0.55], [1, c.lightning, 0]])}
    <filter id="${id('glow')}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3"/></filter>
    <pattern id="${id('hatch')}" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(28)"><path d="M0 0 L0 5" stroke="#000" stroke-width="0.6" opacity=".16"/></pattern>`;
  const plate = (d: string, fill = u('armorG'), edge = c.armorDark, w = 1.5) =>
    `<path d="${d}" fill="${fill}" stroke="${edge}" stroke-width="${w}" stroke-linejoin="round"/><path d="${d}" fill="${u('hatch')}"/>`;

  const torso = `
    <path d="${torsoPath(sw, cw, ww, hw)}" fill="${u('suitG')}"/>
    ${plate(`M${200 - cw + 4} 208 Q200 192 ${200 + cw - 4} 208 L${200 + cw - 6} 270 Q${200 + 30} 296 200 298 Q${200 - 30} 296 ${200 - cw + 6} 270Z`)}
    <path d="M${200 - cw + 8} 222 Q200 238 ${200 + cw - 8} 222" ${ST(c.armorLight, 1.5, 0.6)}/>
    <path d="M200 200 L200 296" ${ST(c.armorDark, 1.6, 0.5)}/>
    <circle cx="200" cy="246" r="22" fill="${u('armorV')}" stroke="${c.armorDark}" stroke-width="2"/>
    <circle cx="200" cy="246" r="16" fill="none" stroke="${u('goldG')}" stroke-width="2.6"/>
    ${Array.from({ length: 8 }, (_, i) => { const a = i / 8 * Math.PI * 2; return `<circle cx="${f(200 + Math.cos(a) * 19)}" cy="${f(246 + Math.sin(a) * 19)}" r="1.9" fill="${c.gold}"/>`; }).join('')}
    <path d="M200 236 L206 248 L200 256 L194 248Z" fill="${c.skyBlue ?? c.cape}" opacity=".9"/><path d="M200 236 L200 256 M194 246 L206 246" ${ST(c.armorLight, 1, 0.7)}/>
    ${[[-1, -32, 240], [1, 32, 240]].map(([k, o, y]) => `<g><circle cx="${200 + o * 1.45 * k * k}" cy="${y - 28}" r="10" fill="${u('goldG')}" stroke="${c.armorDark}" stroke-width="1.4"/><circle cx="${200 + o * 1.45 * k * k}" cy="${y - 28}" r="4" fill="${c.cape}"/></g>`).join('')}
    ${[0, 1, 2].map(i => `<path d="M${200 - ww - 2} ${302 + i * 17} Q200 ${310 + i * 17} ${200 + ww + 2} ${302 + i * 17}" ${ST(c.armorDark, 1.4, 0.6)}/>`).join('')}
    <path d="M${200 - cw + 2} 270 L${200 - ww} 350 M${200 + cw - 2} 270 L${200 + ww} 350" ${ST(c.leather, 5, 0.9)}/>
    <path d="M${200 - ww - 3} 352 L${200 + ww + 3} 352 L${200 + hw + 2} 382 L${200 - hw - 2} 382Z" fill="${u('leatherG')}" stroke="#000" stroke-opacity=".6"/>
    ${[-30, -18, -6, 6, 18, 30].map(o => `<circle cx="${200 + o}" cy="367" r="3.2" fill="${u('goldG')}"/>`).join('')}
    <rect x="${200 - 12}" y="357" width="24" height="20" rx="4" fill="${u('goldG')}" stroke="#000" stroke-opacity=".5"/>
    <g id="${id('tabard')}">
      <path d="M${200 - hw + 4} 380 L${200 + hw - 4} 380 L${200 + hw + 10} 500 L${200 - hw - 10} 500Z" fill="${u('suitG')}" stroke="#000" stroke-opacity=".5"/>
      ${[-22, -8, 8, 22].map(o => `<path d="M${200 + o} 384 L${200 + o * 1.3} 494" ${ST('#000', 2, 0.15)}/>`).join('')}
      <path d="M${200 - hw - 8} 494 L${200 + hw + 8} 494" ${ST(c.gold, 2.4, 0.9)}/>
    </g>
    <path d="M${200 - 16} 176 Q200 168 ${200 + 16} 176 L${200 + 28} 194 Q200 204 ${200 - 28} 194Z" fill="${u('leatherG')}"/>`;

  const skinLimb = (len: number, w0: number, wm: number, w1: number) => `<path d="${limbPath(len, w0, wm, w1)}" fill="${u('skinArm')}"/>`;
  const upperArm = (s: Side) => `
    ${skinLimb(UL, 25 * A, 28 * A, 21 * A)}
    <path d="M${-8 * A} 24 Q${-14 * A} 52 ${-10 * A} 82" ${ST(c.skinShadow, 3, 0.35)}/>
    <path d="M${6 * A} 30 Q${12 * A} 48 ${8 * A} 70" ${ST(c.skinLight, 5, 0.3)}/>
    <path d="M${-20 * A} 56 Q0 66 ${20 * A} 56" ${ST(c.skinShadow, 1.6, 0.4)}/>
    ${plate(`M-38 -2 Q-38 -34 0 -34 Q38 -34 38 -2 Q34 26 0 28 Q-34 26 -38 -2Z`, u('armorG'))}
    <path d="M-30 -4 Q0 -22 30 -4" ${ST(c.armorLight, 1.8, 0.7)}/>
    <path d="M-34 10 Q0 22 34 10" ${ST(c.gold, 3, 0.9)}/>
    <path d="M-14 -4 l5 8 l5 -8 M2 -2 l5 8 l5 -8" ${ST(c.gold, 1.3, 0.8)}/>
    ${rivets([[-26, 18], [0, 24], [26, 18]], 2.3, c.armorDark)}`;
  const foreArm = (s: Side) => `
    ${skinLimb(FL, 20 * A, 22 * A, 16 * A)}
    <path d="M${-14 * A} 8 Q${-16 * A} 22 ${-12 * A} 36" ${ST(c.skinShadow, 2.2, 0.4)}/>
    <path d="${limbPath(FL - 38, 21 * A, 20 * A, 16.5 * A).replace(/^M/, 'M')}" transform="translate(0 36)" fill="${u('armorV')}" stroke="${c.armorDark}" stroke-width="1.5"/>
    <path d="M${-17 * A} 42 L${17 * A} 42 M${-15 * A} ${FL - 10} L${15 * A} ${FL - 10}" ${ST(c.gold, 3, 0.95)}/>
    <path d="M${-13 * A} 54 L${-11 * A} ${FL - 20}" ${ST(c.armorLight, 2, 0.5)}/>
    ${rivets([[-9 * A, 50], [9 * A, 50], [-9 * A, FL - 18], [9 * A, FL - 18]], 1.6, c.armorDark)}`;
  const H = (s: Side) => hands(s, c.skin, shade(c.skin, -0.06), c.skinShadow, c.skinLight, 1.2);
  const aura = (n: string) => `<circle id="${id(n)}" cx="0" cy="12" r="48" fill="${u('boltG')}" opacity="0"/>`;
  const handOpen = (s: Side) => aura('bg' + s) + H(s).open;
  const handFist = (s: Side) => aura('bf' + s) + H(s).fist;

  const thigh = () => `
    <path d="${limbPath(TH, 29 * Lg, 28 * Lg, 22 * Lg)}" fill="${u('suitG')}" stroke="#000" stroke-opacity=".5"/>
    <path d="M${-10 * Lg} 20 L${-8 * Lg} ${TH - 14}" ${ST(shade(c.suit, 0.5), 3, 0.3)}/>
    ${plate(`M${-27 * Lg} 8 L${27 * Lg} 8 L${26 * Lg} 46 L${-26 * Lg} 46Z`, u('leatherG'), '#000', 1)}
    <path d="M${-27 * Lg} 28 L${27 * Lg} 28" ${ST(c.gold, 1.4, 0.7)}/>`;
  const shin = () => `
    <ellipse cx="0" cy="0" rx="${22 * Lg}" ry="15" fill="${u('armorV')}" stroke="${c.armorDark}" stroke-width="1.5"/>
    <path d="${limbPath(SHN, 21 * Lg, 19 * Lg, 14 * Lg)}" fill="${u('leatherG')}" stroke="#000" stroke-opacity=".6"/>
    ${plate(`M${-19 * Lg} 14 L${19 * Lg} 14 L${15 * Lg} ${SHN - 30} L${-15 * Lg} ${SHN - 30}Z`, u('armorG'))}
    <path d="M${-12 * Lg} 40 L${-9 * Lg} ${SHN - 40}" ${ST(c.armorLight, 2.2, 0.5)}/>
    <path d="M${-17 * Lg} 26 L${17 * Lg} 26 M${-15 * Lg} ${SHN - 34} L${15 * Lg} ${SHN - 34}" ${ST(c.gold, 2.2, 0.9)}/>`;
  const foot = () => `
    <path d="M-17 -14 L17 -14 L19 2 Q33 6 32 16 L-30 16 Q-31 5 -19 2Z" fill="${u('leatherG')}" stroke="#000" stroke-opacity=".7" stroke-width="1.5"/>
    <path d="M-30 16 L32 16 L32 20 L-30 20Z" fill="#0a0806"/><path d="M-15 -4 Q0 3 15 -4" ${ST(c.gold, 2, 0.85)}/>`;

  const cape = { fill: u('capeG'), fold: c.capeDark, topHalf: sw - 6, hemHalf: 120, y0: 184, hemY: 772, amp: 20, speed: 2.1, rim: shade(c.capeDark, -0.3), sitHemHalf: 50 };

  // hair: back mass + two braids + front cap (all animated in update)
  const hairBack = `<path id="${id('hairB')}" fill="${u('hairG')}" stroke="${c.hairDark}" stroke-width="1.4"/><g id="${id('hairStrands')}"></g>`;
  const headBack = hairBack + face.back;
  const paint = `<g>${[0, 1, 2].map(i => `<path d="M${180 - i * 3.5} ${116 + i * 0.5} L${173 - i * 3.5} ${136 + i * 0.2}" stroke="${c.paint}" stroke-width="2.6" stroke-linecap="round" opacity=".92"/>`).join('')}</g>`;
  const faceG = face.face + paint;
  const headFront = `
    <path id="${id('hairF')}" fill="${u('hairG')}" stroke="${c.hairDark}" stroke-width="1.2"/>
    <g id="${id('braids')}"></g>`;

  return {
    defs, torso, upperArm, foreArm, handOpen, handFist, thigh, shin, foot, hipHalf: hw * 0.55, cape,
    headBack, face: faceG, headFront,
    fxFront: `<g id="${id('bolts')}" style="mix-blend-mode:screen"></g>`,
    update(r, pose, t) {
      face.update(r, pose, t);
      const wd = 0.5 + pose.wind;
      const sw1 = Math.sin(t * 2.1) * 5 * wd + noise(t * 1.1, 4) * 4 * wd;
      const sw2 = Math.sin(t * 2.6 + 1.2) * 6 * wd;
      const yawS = pose.headYaw * 6;
      // back hair mass
      const hb = `M${165 + yawS} 96 C${150 + yawS} 40 ${250 + yawS} 40 ${235 + yawS} 96 C${248 + yawS} 150 ${256 + yawS + sw1} 210 ${248 + yawS + sw1} 252 Q${232 + yawS + sw1 * 1.4} 270 ${218 + yawS + sw2} 258 Q${200 + yawS} 276 ${182 + yawS + sw1} 258 Q${166 + yawS + sw2 * 1.3} 270 ${152 + yawS + sw1} 252 C${144 + yawS + sw1} 210 ${152 + yawS} 150 ${165 + yawS} 96Z`;
      r.attr('hairB', 'd', hb);
      let st = '';
      for (let i = 0; i < 9; i++) {
        const u0 = (i - 4) / 4;
        st += `<path d="M${200 + yawS + u0 * 30} 90 Q${200 + yawS + u0 * 52 + sw1 * 0.5} 170 ${200 + yawS + u0 * 44 + sw1 * (0.8 + (i % 3) * 0.3)} ${248 + (i % 3) * 8}" fill="none" stroke="${i % 2 ? c.hairDark : shade(c.hair, 0.4)}" stroke-width="1.2" opacity=".5"/>`;
      }
      r.$('hairStrands').innerHTML = st;
      // front cap
      r.attr('hairF', 'd', `M${163 + yawS * 0.6} 104 C${160 + yawS * 0.6} 56 ${240 + yawS * 0.6} 56 ${237 + yawS * 0.6} 104 L${229 + yawS * 0.6} 82 Q${200 + yawS * 0.6} 62 ${171 + yawS * 0.6} 82Z`);
      // braids (two, in front of the shoulders) – chain of dashed strokes with inertia
      const bd = (side: number) => {
        const x0 = 200 + side * 36 + yawS * 0.6, y0 = 96;
        const sway = (Math.sin(t * 2.4 + side) * 3 + pose.torsoTilt * -1.2 + pose.lean * -0.2) * wd;
        const d = `M${x0} ${y0} Q${x0 + side * 14} ${y0 + 56} ${x0 + side * 9 + sway} ${y0 + 108} T${x0 + side * 4 + sway * 1.8} ${y0 + 168}`;
        return `<path d="${d}" fill="none" stroke="${c.hairDark}" stroke-width="9" stroke-linecap="round"/><path d="${d}" fill="none" stroke="${c.hair}" stroke-width="6.5" stroke-linecap="round" stroke-dasharray="4 3"/><circle cx="${x0 + side * 4 + sway * 1.8}" cy="${y0 + 172}" r="4" fill="${c.gold}"/>`;
      };
      r.$('braids').innerHTML = bd(-1) + bd(1);
      // lightning
      const g = clamp(pose.power);
      for (const s of ['L', 'R'] as const) { r.attr('bg' + s, 'opacity', f(g * (0.55 + hash(Math.floor(t * 18)) * 0.35))); r.attr('bf' + s, 'opacity', f(g * 0.8)); }
      if (r.stepFx(t, 22)) {
        const holder = r.$('bolts');
        if (g < 0.02) { holder.innerHTML = ''; return; }
        const k0 = Math.floor(t * 22);
        let out = '';
        const n = 2 + Math.round(g * 4);
        for (let b = 0; b < n; b++) {
          const hsh = (v: number) => hash(k0 * 7.13 + b * 13.7 + v);
          const side = hsh(1) > 0.5 ? 1 : -1;
          let px = 200 + side * (30 + hsh(2) * 40), py = 150 + hsh(3) * 220;
          const len = 5 + Math.floor(hsh(4) * 4);
          let d = `M${f(px)} ${f(py)}`;
          for (let i = 0; i < len; i++) { px += side * (10 + hsh(i + 5) * 22); py += (hsh(i + 20) - 0.5) * 70; d += `L${f(px)} ${f(py)}`; }
          out += `<path d="${d}" fill="none" stroke="${c.lightning}" stroke-width="${f(4 + g * 3)}" opacity=".55" filter="${u('glow')}"/><path d="${d}" fill="none" stroke="#fff" stroke-width="1.6" opacity=".95" stroke-linejoin="round"/>`;
        }
        holder.innerHTML = out;
      }
    },
  };
}
