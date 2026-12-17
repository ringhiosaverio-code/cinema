import { clamp, shade } from '../core/math';
import { hands, material, Side, torsoPath } from '../rig/body';
import { Art, ArtCtx, FL, SHN, TH, UL } from '../rig/rig';
import { f, lg, limbPath, rg, rivets, smoothPath, sym, Pt, ST } from '../rig/svg';

/** Corazza – il Genio tecnologico: esoscheletro perla e cobalto con nucleo triangolare. */
export function halcyonArt(x: ArtCtx): Art {
  const c = x.c, P = x.P, u = x.u, id = x.id;
  const sw = P.sw, cw = P.cw, ww = P.ww, hw = P.hw, A = P.arm, Lg = P.leg;
  const defs = `
    ${lg('shellG', [[0, c.shellLight], [0.4, c.shell], [1, c.shellDark]], 0, 0, 1, 1)}
    ${lg('shellV', [[0, c.shellLight], [0.35, c.shell], [1, c.shellDark]], 0, 0, 0, 1)}
    ${lg('cobG', [[0, c.cobaltLight], [0.4, c.cobalt], [1, c.cobaltDark]], 0, 0, 1, 1)}
    ${lg('cobV', [[0, c.cobaltLight], [0.35, c.cobalt], [1, c.cobaltDark]], 0, 0, 0, 1)}
    ${lg('jointG', [[0, shade(c.joint, 0.25)], [1, c.metalDark]], 0, 0, 1, 1)}
    ${lg('amberG', [[0, '#fff3d0'], [0.5, c.amber], [1, shade(c.amber, -0.5)]], 0, 0, 0, 1)}
    ${rg('coreG', [[0, '#ffffff'], [0.35, c.core], [1, c.amber, 0]])}
    ${rg('glowG', [[0, '#fff', 0.9], [0.3, c.repulsor, 0.8], [1, c.repulsor, 0]])}
    <pattern id="${id('hatch')}" width="4" height="4" patternUnits="userSpaceOnUse" patternTransform="rotate(-20)"><path d="M0 0 L0 4" stroke="#fff" stroke-width="0.5" opacity=".18"/></pattern>`;
  const plate = (d: string, fill: string, edge = shade(c.shellDark, -0.3), w = 1.4) =>
    `<path d="${d}" fill="${fill}" stroke="${edge}" stroke-width="${w}" stroke-linejoin="round"/><path d="${d}" fill="${u('hatch')}"/>`;

  const torso = `
    <path d="${torsoPath(sw, cw, ww, hw)}" fill="${u('jointG')}"/>
    ${plate(`M${200 - cw + 2} 208 Q200 190 ${200 + cw - 2} 208 L${200 + cw - 9} 286 Q200 304 ${200 - cw + 9} 286Z`, u('shellG'))}
    ${plate(`M${200 - cw + 2} 208 L${200 - 20} 202 L${200 - 24} 290 Q${200 - cw + 18} 288 ${200 - cw + 9} 286Z`, u('cobG'))}
    ${plate(`M${200 + cw - 2} 208 L${200 + 20} 202 L${200 + 24} 290 Q${200 + cw - 18} 288 ${200 + cw - 9} 286Z`, u('cobG'))}
    <path d="M${200 - 22} 204 L200 214 L${200 + 22} 204" ${ST(c.amber, 2, 0.95)}/>
    <g id="${id('coreG')}">
      <path d="M200 276 L228 224 L172 224Z" fill="${c.metalDark}" stroke="${u('amberG')}" stroke-width="3.4" stroke-linejoin="round"/>
      <path id="${id('core')}" d="M200 266 L219 230 L181 230Z" fill="${u('coreG')}" stroke="${c.glow}" stroke-width="1.3" stroke-linejoin="round"/>
      <circle id="${id('coreHalo')}" cx="200" cy="244" r="36" fill="${u('coreG')}" opacity=".35"/>
    </g>
    ${[0, 1, 2].map(i => plate(`M${200 - ww + 4 - i * 0.5} ${298 + i * 19} L${200 + ww - 4 + i * 0.5} ${298 + i * 19} L${200 + ww - 6} ${314 + i * 19} L${200 - ww + 6} ${314 + i * 19}Z`, u(i === 1 ? 'cobV' : 'shellV'), shade(c.shellDark, -0.3), 1.2)).join('')}
    ${plate(`M${200 - hw - 1} 360 L${200 + hw + 1} 360 L${200 + hw + 6} 392 L${200 - hw - 6} 392Z`, u('cobV'))}
    <path d="M${200 - hw} 372 L${200 + hw} 372" ${ST(c.amber, 1.6, 0.9)}/>
    ${plate(`M${200 - hw - 6} 394 L${200 + hw + 6} 394 L${200 + hw + 10} 432 L${200 - hw - 10} 432Z`, u('shellV'))}
    ${rivets([[200 - cw + 8, 216], [200 + cw - 8, 216]], 1.8, c.shellDark)}
    <path d="M${200 - 18} 182 Q200 170 ${200 + 18} 182 L${200 + 22} 200 Q200 208 ${200 - 22} 200Z" fill="${u('jointG')}"/>`;

  const upperArm = (s: Side) => `
    <path d="${limbPath(UL, 19 * A, 20 * A, 16 * A)}" fill="${u('jointG')}"/>
    ${plate(`M${-20 * A} 38 L${20 * A} 38 L${18 * A} ${UL - 12} L${-18 * A} ${UL - 12}Z`, u('shellV'))}
    <circle cx="0" cy="${UL - 2}" r="${15 * A}" fill="${u('jointG')}" stroke="#000" stroke-opacity=".4"/>
    <g>
      ${plate(`M-34 4 Q-34 -30 0 -31 Q34 -30 34 4 Q30 30 0 32 Q-30 30 -34 4Z`, u('shellG'))}
      <path d="M-30 6 Q0 20 30 6" ${ST(c.cobalt, 5, 1)}/><path d="M-28 -6 Q0 -22 28 -6" ${ST(c.shellLight, 1.6, 0.7)}/>
      ${rivets([[-22, 18], [22, 18]], 1.9, c.shellDark)}
    </g>
    <path d="M${-17 * A} 52 L${17 * A} 52" ${ST(c.amber, 1.4, 0.9)}/>`;
  const foreArm = (s: Side) => `
    <path d="${limbPath(FL, 17 * A, 18.5 * A, 14 * A)}" fill="${u('cobG')}" stroke="${shade(c.cobaltDark, -0.4)}" stroke-width="1.4"/>
    <path d="${limbPath(FL, 17 * A, 18.5 * A, 14 * A)}" fill="${u('hatch')}"/>
    ${plate(`M${-19 * A} 0 L${19 * A} 0 L${17 * A} 22 L${-17 * A} 22Z`, u('shellV'))}
    <path d="M${-13 * A} 40 L${-10 * A} ${FL - 14}" ${ST(c.cobaltLight, 2.2, 0.55)}/>
    <path d="M${-14 * A} ${FL - 18} L${14 * A} ${FL - 18}" ${ST(c.amber, 2, 0.95)}/>
    ${plate(`M${-15 * A} ${FL - 12} L${15 * A} ${FL - 12} L${13 * A} ${FL + 2} L${-13 * A} ${FL + 2}Z`, u('shellV'))}`;
  const H = (s: Side) => hands(s, c.shell, shade(c.shell, -0.12), c.shellDark, '#fff', 1.05);
  const palm = (n: string) => `<circle id="${id(n)}" cx="0" cy="9" r="46" fill="${u('glowG')}" opacity="0"/><circle cx="0" cy="10" r="7" fill="${c.metalDark}" stroke="${u('amberG')}" stroke-width="2"/><circle cx="0" cy="10" r="3.6" fill="${c.repulsor}"/>`;
  const handOpen = (s: Side) => H(s).open.replace('<path', palm('pg' + s) + '<path') ;
  const handFist = (s: Side) => `<circle id="${id('pf' + s)}" cx="0" cy="12" r="40" fill="${u('glowG')}" opacity="0"/>` + H(s).fist;

  const thigh = (_s: Side) => `
    <path d="${limbPath(TH, 25 * Lg, 24 * Lg, 19 * Lg)}" fill="${u('jointG')}"/>
    ${plate(`M${-24 * Lg} 16 L${24 * Lg} 16 L${22 * Lg} ${TH - 20} L${-21 * Lg} ${TH - 20}Z`, u('shellV'))}
    ${plate(`M${-10 * Lg} 26 L${10 * Lg} 26 L${9 * Lg} ${TH - 34} L${-9 * Lg} ${TH - 34}Z`, u('cobV'), shade(c.cobaltDark, -0.3), 1.2)}
    <path d="M${-23 * Lg} 40 L${23 * Lg} 40" ${ST(c.amber, 1.3, 0.8)}`+`/>`;
  const shin = (_s: Side) => `
    <circle cx="0" cy="0" r="${17 * Lg}" fill="${u('jointG')}"/>
    <path d="${limbPath(SHN, 19 * Lg, 18 * Lg, 12.5 * Lg)}" fill="${u('cobG')}" stroke="${shade(c.cobaltDark, -0.4)}" stroke-width="1.4"/>
    <path d="${limbPath(SHN, 19 * Lg, 18 * Lg, 12.5 * Lg)}" fill="${u('hatch')}"/>
    ${plate(`M${-19 * Lg} -6 Q0 -22 ${19 * Lg} -6 L${17 * Lg} 20 Q0 28 ${-17 * Lg} 20Z`, u('shellG'))}
    <path d="M${-12 * Lg} 44 L${-9 * Lg} ${SHN - 22}" ${ST(c.cobaltLight, 2.2, 0.55)}/>
    <path d="M${-13 * Lg} ${SHN - 26} L${13 * Lg} ${SHN - 26}" ${ST(c.amber, 2, 0.9)}/>`;
  const foot = (_s: Side) => `
    <path d="M-15 -14 L15 -14 L17 2 Q31 6 30 15 L-26 15 Q-27 5 -17 2Z" fill="${u('shellG')}" stroke="${shade(c.shellDark, -0.3)}" stroke-width="1.5"/>
    <path d="M-26 15 L30 15 L30 19 L-26 19Z" fill="${c.metalDark}"/>
    <rect x="-10" y="-2" width="20" height="5" rx="2" fill="${u('amberG')}"/>
    <ellipse id="${id('thr' + _s)}" cx="0" cy="22" rx="14" ry="9" fill="${u('glowG')}" opacity="0"/>`;

  // ---------- helmet ----------
  const hp: Pt[] = [[200, 66], [220, 71], [230, 92], [230, 118], [222, 142], [210, 154], [200, 158]];
  const hd = smoothPath([...hp, ...hp.slice(1, -1).reverse().map(([a, b]) => [400 - a, b] as Pt)], true, 0.55);
  const visorSeg = (s: 'L' | 'R') => {
    const k = s === 'L' ? -1 : 1;
    const ox = 200 + k * 29, ix = 200 + k * 2.5;
    const d = `M${ox} 96 Q${200 + k * 16} 90 ${ix} 98 L${ix} 108.5 Q${200 + k * 16} 105 ${ox - k * 2} 109 Q${ox + k * 1.5} 102 ${ox} 96Z`;
    return `
    <g id="${id('vis' + s)}">
      <clipPath id="${id('visC' + s)}"><path d="${d}"/></clipPath>
      <path d="${d}" fill="#05070d" stroke="${c.cobaltDark}" stroke-width="1.6"/>
      <g clip-path="${u('visC' + s)}">
        <path id="${id('visG' + s)}" d="${d}" fill="${c.glow}"/>
        <rect id="${id('visL' + s)}" x="${k < 0 ? 168 : 202}" y="96" width="30" height="14" fill="#05070d" opacity="0"/>
      </g>
    </g>`;
  };
  const headBack = `
    <path d="M${200 - 17} 150 L${200 - 20} 196 L${200 + 20} 196 L${200 + 17} 150Z" fill="${u('jointG')}"/>
    ${[0, 1, 2].map(i => `<path d="M${200 - 18} ${160 + i * 10} Q200 ${166 + i * 10} ${200 + 18} ${160 + i * 10}" ${ST('#000', 1.4, 0.5)}/>`).join('')}
    <path d="M${200 - 6} 70 L${200 - 4} 12 L${200 + 4} 12 L${200 + 6} 70Z" fill="${u('cobV')}" stroke="${c.cobaltDark}" stroke-width="1.2"/>
    <path d="${hd}" fill="${u('shellG')}" stroke="${shade(c.shellDark, -0.3)}" stroke-width="2"/>
    <path d="${hd}" fill="${u('hatch')}"/>`;
  const face = `
    <path d="M169 98 L231 98 L229 114 Q200 122 171 114Z" fill="#000" opacity=".12"/>
    <path d="M200 70 Q226 78 229 96 L200 94 L171 96 Q174 78 200 70Z" fill="${u('cobV')}"/>
    <path d="M200 70 L200 94" ${ST(c.cobaltLight, 1.6, 0.8)}/>
    ${visorSeg('L')}${visorSeg('R')}
    <path d="M171 112 L229 112" ${ST(c.shellDark, 1.4, 0.5)}/>
    <path d="M174 118 Q168 136 186 152 M226 118 Q232 136 214 152" fill="none" stroke="${c.cobalt}" stroke-width="5.5" stroke-linecap="round"/>
    <path d="M174 118 Q169 136 186 150" ${ST(c.cobaltLight, 1.4, 0.7)}/>
    <g id="${id('nose')}"><path d="M200 112 L200 126" ${ST(c.shellDark, 1.8, 0.45)}/><path d="M196 128 Q200 132 204 128" ${ST(c.shellDark, 1.4, 0.55)}/></g>
    <rect id="${id('mGap')}" x="188" y="134" width="24" height="2" fill="#05070d"/>
    <rect id="${id('mGlow')}" x="189" y="135" width="22" height="2" fill="${c.glow}" opacity="0"/>
    <g id="${id('jaw')}">
      <path d="M180 136 Q200 133 220 136 L214 150 Q200 158 186 150Z" fill="${u('shellG')}" stroke="${shade(c.shellDark, -0.3)}" stroke-width="1.6"/>
      ${[-6, -2, 2, 6].map(o => `<path d="M${200 + o} 139 L${200 + o} 146" ${ST(c.shellDark, 1.3, 0.7)}/>`).join('')}
    </g>`;
  const headFront = `
    <path d="M${200 - 24} 180 Q200 196 ${200 + 24} 180 L${200 + 32} 196 Q200 212 ${200 - 32} 196Z" fill="${u('shellV')}" stroke="${shade(c.shellDark, -0.3)}" stroke-width="1.4"/>
    <path d="M${200 - 22} 188 Q200 202 ${200 + 22} 188" ${ST(c.amber, 1.5, 0.9)}/>`;

  return {
    defs, torso, upperArm, foreArm, handOpen, handFist, thigh, shin, foot, hipHalf: hw * 0.55,
    headBack, face, headFront,
    update(r, pose, t) {
      const eo = clamp(pose.eyeOpen);
      const flick = 0.9 + Math.sin(t * 23) * 0.03 + Math.sin(t * 7.3) * 0.04;
      for (const s of ['L', 'R'] as const) {
        const k = s === 'L' ? 1 : -1;
        r.attr('visG' + s, 'opacity', f(clamp((0.55 + pose.power * 0.45) * flick * (eo > 0.08 ? 1 : 0))));
        // lid shutters from the top; squint raises from the bottom; browTilt rotates the segment
        r.attr('visL' + s, 'opacity', 1);
        r.attr('visL' + s, 'height', f(14 * (1 - eo) + pose.squint * 5));
        r.tf('vis' + s, `translate(${f(pose.lookX * 1.5)} ${f(-pose.brow * 1.2 - pose.browAsym * k * 1.4)}) rotate(${f(k * -pose.browTilt * -9)} ${200 + (s === 'L' ? -14 : 14)} 102)`);
      }
      const op = pose.mouthOpen;
      r.tf('jaw', `translate(${f(pose.mouthSkew * 1.6)} ${f(op * 3.6)})`);
      r.attr('mGap', 'height', f(2 + op * 3.8));
      r.attr('mGlow', 'opacity', f(clamp(op * 1.0 + pose.power * 0.6) * flick));
      const pulse = 0.75 + Math.sin(t * 3.2) * 0.2 + pose.power * 0.4;
      r.attr('core', 'opacity', f(clamp(pulse)));
      r.attr('coreHalo', 'opacity', f(clamp(0.18 + 0.2 * Math.sin(t * 3.2) + pose.power * 0.5)));
      const g = clamp(pose.power + (pose.gripL < 0.5 && pose.shL > 55 ? 0.5 : 0));
      const gR = clamp(pose.power + (pose.gripR < 0.5 && pose.shR > 55 ? 0.5 : 0));
      r.attr('pgL', 'opacity', f(g * flick)); r.attr('pgR', 'opacity', f(gR * flick));
      r.attr('pfL', 'opacity', f(pose.power * 0.6)); r.attr('pfR', 'opacity', f(pose.power * 0.6));
      const th = clamp(pose.float / 40);
      r.attr('thrL', 'opacity', f(th)); r.attr('thrR', 'opacity', f(th));
    },
  };
}
