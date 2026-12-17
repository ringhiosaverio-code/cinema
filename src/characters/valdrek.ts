import { clamp, shade, mix } from '../core/math';
import { hands, material, Side } from '../rig/body';
import { Art, ArtCtx, FL, SHN, TH, UL } from '../rig/rig';
import { f, lg, limbPath, rg, rivets, smoothPath, sym, Pt, ST } from '../rig/svg';
import { torsoPath } from '../rig/body';

/** Re Cenere – il Sovrano: solenne, regale, corazzato. Design originale. */
export function valdrekArt(x: ArtCtx): Art {
  const c = x.c, P = x.P, u = x.u, id = x.id;
  const sw = P.sw, cw = P.cw, ww = P.ww, hw = P.hw, A = P.arm, Lg = P.leg;
  const defs = `
    ${lg('cloakG', [[0, c.cloakDark], [0.22, c.cloak], [0.5, shade(c.cloak, 0.12)], [0.78, c.cloak], [1, c.cloakDark]], 0, 0, 1, 0)}
    ${lg('collarG', [[0, shade(c.collar, 0.22)], [0.5, c.collar], [1, shade(c.collar, -0.55)]], 0.2, 0, 0.8, 1)}
    ${lg('tunicG', [[0, shade(c.tunic, 0.2)], [0.5, c.tunic], [1, shade(c.tunic, -0.5)]], 0, 0, 1, 1)}
    ${lg('armorG', material(c.armor, c.armorDark, c.armorLight), 0, 0, 1, 1)}
    ${lg('armorV', material(c.armor, c.armorDark, c.armorLight), 0, 0, 0, 1)}
    ${lg('maskG', [[0, c.armorLight], [0.35, c.mask], [0.75, shade(c.mask, -0.25)], [1, c.maskDark]], 0.15, 0, 0.85, 1)}
    ${lg('goldG', [[0, shade(c.gold, 0.45)], [0.5, c.gold], [1, shade(c.gold, -0.5)]], 0, 0, 1, 1)}
    ${lg('leatherG', [[0, shade(c.leather, 0.25)], [1, shade(c.leather, -0.2)]], 0, 0, 0, 1)}
    ${rg('sigG', [[0, shade(c.sigil, 0.5)], [0.6, c.sigil], [1, shade(c.sigil, -0.5)]], 0.4, 0.35, 0.7)}
    ${rg('eyeG', [[0, '#ffffff'], [0.3, c.eyeGlow], [1, c.eyeGlow, 0]])}
    ${rg('energyG', [[0, '#fff', 0.9], [0.25, c.energy, 0.75], [1, c.energy, 0]])}
    <pattern id="${id('hatch')}" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(32)"><path d="M0 0 L0 5" stroke="#000" stroke-width="0.6" opacity=".16"/></pattern>
    <filter id="${id('soft')}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3.5"/></filter>`;

  const plate = (d: string, fill = u('armorG'), edge = c.maskDark, w = 1.6) =>
    `<path d="${d}" fill="${fill}" stroke="${edge}" stroke-width="${w}" stroke-linejoin="round"/><path d="${d}" fill="${u('hatch')}"/>`;

  // ---------------- torso ----------------
  const torsoD = torsoPath(sw, cw, ww, hw);
  const chest = `M${200 - cw + 3} 206 Q200 192 ${200 + cw - 3} 206 L${200 + cw - 11} 284 Q200 302 ${200 - cw + 11} 284Z`;
  const torso = `
    <path d="${torsoD}" fill="${u('tunicG')}"/>
    ${[0, 1, 2].map(i => `<path d="M${200 - ww + 6 - i} ${304 + i * 17} Q200 ${312 + i * 17} ${200 + ww - 6 + i} ${304 + i * 17}" ${ST(c.armorDark, 1.2, 0.5)}/>`).join('')}
    ${plate(`M${200 - ww + 4} 300 Q200 316 ${200 + ww - 4} 300 L${200 + ww - 2} 352 Q200 362 ${200 - ww + 2} 352Z`, u('tunicG'), shade(c.tunic, -0.6), 1)}
    ${plate(chest)}
    <path d="M200 196 L200 296" ${ST(c.armorDark, 1.5, 0.55)}/>
    <path d="M${200 - cw + 10} 214 Q200 226 ${200 + cw - 10} 214" ${ST(c.armorLight, 1.4, 0.55)}/>
    <path d="M${200 - cw + 12} 262 Q200 276 ${200 + cw - 12} 262" ${ST(c.armorDark, 1.5, 0.5)}/>
    <g id="${id('sigil')}">
      <path d="M200 222 L215 231 L215 249 L200 258 L185 249 L185 231Z" fill="${c.leather}" stroke="${u('goldG')}" stroke-width="3.2" stroke-linejoin="round"/>
      <path d="M200 229 L209 234.5 L209 245.5 L200 251 L191 245.5 L191 234.5Z" fill="none" stroke="${c.sigil}" stroke-width="1.1" opacity=".85"/>
      <ellipse cx="200" cy="240" rx="6.5" ry="3.6" fill="${u('sigG')}"/><circle cx="200" cy="240" r="2" fill="${c.leather}"/>
      <circle id="${id('sigGlow')}" cx="200" cy="240" r="22" fill="${u('energyG')}" opacity="0"/>
    </g>
    ${rivets([[200 - cw + 11, 216], [200 + cw - 11, 216], [200 - cw + 18, 276], [200 + cw - 18, 276]], 2.1, c.armorDark)}
    <!-- gorget -->
    ${plate(`M${200 - 34} 182 Q200 168 ${200 + 34} 182 L${200 + 28} 204 Q200 214 ${200 - 28} 204Z`, u('armorV'))}
    <path d="M${200 - 28} 196 Q200 208 ${200 + 28} 196" ${ST(c.gold, 1.6, 0.85)}/>
    <!-- belt -->
    <path d="M${200 - ww - 2} 356 L${200 + ww + 2} 356 L${200 + hw - 1} 380 L${200 - hw + 1} 380Z" fill="${u('leatherG')}" stroke="#000" stroke-width="1" stroke-opacity=".6"/>
    <path d="M${200 - ww - 2} 360 L${200 + ww + 2} 360" ${ST(c.gold, 1, 0.5)}/>
    <circle cx="200" cy="368" r="10.5" fill="${u('goldG')}" stroke="#000" stroke-opacity=".5"/><circle cx="200" cy="368" r="5.5" fill="${c.cloakDark}"/>
    <!-- tabard (scaled when seated) -->
    <g id="${id('tabard')}">
      <path d="M${200 - hw + 5} 378 L${200 + hw - 5} 378 L${200 + hw + 9} 560 Q200 574 ${200 - hw - 9} 560Z" fill="${u('tunicG')}" stroke="${shade(c.tunic, -0.6)}" stroke-width="1.4"/>
      <path d="M${200 - 14} 380 L${200 + 14} 380 L${200 + 20} 556 Q200 566 ${200 - 20} 556Z" fill="${c.cloakLining}" opacity=".8"/>
      <path d="M${200 - hw - 8} 553 Q200 569 ${200 + hw + 8} 553" ${ST(c.gold, 3, 0.95)}/>
      ${[-26, -12, 12, 26].map(o => `<path d="M${200 + o} 384 L${200 + o * 1.35} 552" ${ST('#000', 2, 0.14)}/>`).join('')}
    </g>
    ${plate(`M${200 - hw - 2} 372 L${200 - hw - 14} 424 L${200 - hw + 14} 428 L${200 - hw + 10} 378Z`, u('armorV'), c.maskDark, 1.2)}
    ${plate(`M${200 + hw + 2} 372 L${200 + hw + 14} 424 L${200 + hw - 14} 428 L${200 + hw - 10} 378Z`, u('armorV'), c.maskDark, 1.2)}`;

  // ---------------- arms ----------------
  const upperArm = (s: Side) => {
    const big = s === 'L' ? 1.12 : 0.9; // screen-left (character's right) pauldron is the massive one
    return `
    <path d="${limbPath(UL, 22 * A, 23.5 * A, 18.5 * A)}" fill="${u('tunicG')}" stroke="${shade(c.tunic, -0.6)}" stroke-width="1.3"/>
    ${[0.25, 0.55].map(v => `<path d="M${-14 * A} ${UL * v} Q0 ${UL * v + 5} ${14 * A} ${UL * v}" ${ST('#000', 1.4, 0.18)}/>`).join('')}
    <path d="M${-12 * A} 8 L${-10 * A} ${UL - 6}" ${ST(c.tunic, 3, 0.35, '')} stroke="${shade(c.tunic, 0.35)}" opacity=".45"/>
    <g transform="scale(${big})">
      ${plate(`M-36 -2 Q-36 -33 0 -34 Q38 -33 38 -3 Q34 30 0 32 Q-34 30 -36 -2Z`)}
      <path d="M-30 -2 Q-28 -24 0 -26 Q30 -24 32 -2" ${ST(c.armorLight, 1.8, 0.7)}/>
      <path d="M-34 8 Q0 20 36 8" ${ST(c.gold, 3, 0.95)}/>
      <path d="M-24 -10 Q0 -3 26 -10 M-26 -1 Q0 7 28 -1" ${ST(c.armorDark, 1.4, 0.45)}/>
      ${rivets([[-26, 18], [0, 24], [27, 18]], 2.2, c.maskDark)}
      ${s === 'L' ? `<path d="M-22 -28 L-30 -58 L-12 -32Z M0 -34 L2 -68 L12 -33Z M22 -30 L34 -56 L30 -24Z" fill="${u('goldG')}" stroke="${c.maskDark}" stroke-width="1.2" stroke-linejoin="round"/>` : `<path d="M-6 -33 L2 -50 L12 -32Z" fill="${u('goldG')}" stroke="${c.maskDark}" stroke-width="1.2" stroke-linejoin="round"/>`}
    </g>`;
  };
  const foreArm = (s: Side) => `
    <path d="${limbPath(FL, 17.5 * A, 19 * A, 14 * A)}" fill="${u('armorG')}" stroke="${c.maskDark}" stroke-width="1.5"/>
    <path d="${limbPath(FL, 17.5 * A, 19 * A, 14 * A)}" fill="${u('hatch')}"/>
    <ellipse cx="0" cy="2" rx="${19 * A}" ry="11" fill="${u('armorV')}" stroke="${c.maskDark}" stroke-width="1.4"/>
    <path d="M${-14 * A} 22 L${14 * A} 22 M${-13 * A} ${FL - 12} Q0 ${FL - 6} ${13 * A} ${FL - 12}" ${ST(c.gold, 3, 0.95)}/>
    <path d="M${-15 * A} 30 Q${-17 * A} 60 ${-12 * A} ${FL - 16}" ${ST(c.armorLight, 2, 0.5)}/>
    ${rivets([[-9 * A, 14], [9 * A, 14]], 1.8, c.maskDark)}`;
  const H = (s: Side) => hands(s, shade(c.armorDark, 0.1), shade(c.armorDark, 0.25), '#0b0d10', c.armorLight, 1.08);
  const glow = (n: string) => `<circle id="${id(n)}" cx="0" cy="14" r="46" fill="${u('energyG')}" opacity="0"/>`;
  const handOpen = (s: Side) => glow('dg' + s) + H(s).open;
  const handFist = (s: Side) => glow('df' + s) + H(s).fist;

  // ---------------- legs ----------------
  const thigh = (_s: Side) => `
    <path d="${limbPath(TH, 26 * Lg, 25 * Lg, 20 * Lg)}" fill="${u('tunicG')}" stroke="${shade(c.tunic, -0.6)}" stroke-width="1.3"/>
    <path d="M${-8 * Lg} 20 L${-6 * Lg} ${TH - 14}" ${ST(shade(c.tunic, 0.4), 3, 0.3)}/>`;
  const shin = (_s: Side) => `
    <path d="${limbPath(SHN, 19 * Lg, 17.5 * Lg, 12.5 * Lg)}" fill="${u('armorG')}" stroke="${c.maskDark}" stroke-width="1.5"/>
    <path d="${limbPath(SHN, 19 * Lg, 17.5 * Lg, 12.5 * Lg)}" fill="${u('hatch')}"/>
    <ellipse cx="0" cy="0" rx="${21 * Lg}" ry="15" fill="${u('armorV')}" stroke="${c.maskDark}" stroke-width="1.5"/>
    <path d="M${-17 * Lg} 4 Q0 12 ${17 * Lg} 4" ${ST(c.gold, 2.4, 0.9)}/>
    <path d="M${-13 * Lg} 40 L${-10 * Lg} ${SHN - 20}" ${ST(c.armorLight, 2.2, 0.5)}/>
    <path d="M${-12 * Lg} ${SHN - 28} Q0 ${SHN - 22} ${12 * Lg} ${SHN - 28}" ${ST(c.gold, 2.4, 0.9)}/>`;
  const foot = (s: Side) => `
    <path d="M-15 -14 L15 -14 L17 2 Q30 6 29 15 L-29 15 Q-29 5 -17 2Z" fill="${u('armorG')}" stroke="${c.maskDark}" stroke-width="1.5"/>
    <path d="M-29 15 L29 15 L29 19 L-29 19Z" fill="#0b0d10"/>
    <path d="M-14 -4 Q0 2 14 -4" ${ST(c.gold, 2, 0.9)}/>`;

  // ---------------- head: hood + mask ----------------
  const fanPts: Pt[] = [[200, 28], [236, 36], [262, 62], [282, 104], [292, 158], [296, 196]];
  const fanD = smoothPath(sym(fanPts, 200), true, 0.4);
  const headBack = `
    <path d="M${200 - 20} 150 L${200 - 25} 200 L${200 + 25} 200 L${200 + 20} 150Z" fill="${c.leather}"/>
    <path d="${fanD}" fill="${u('collarG')}" stroke="${shade(c.collar, -0.6)}" stroke-width="2"/>
    ${[-62, -42, -22, 0, 22, 42, 62].map((o, i) => `<path d="M${200 + o * 0.5} 118 L${200 + o * 1.2} ${70 + Math.abs(o) * 0.55}" ${ST(i % 2 ? c.cloakDark : shade(c.collar, 0.5), 1.6, 0.5)}/>`).join('')}
    <path d="M${200 - 94} 190 Q200 118 ${200 + 94} 190" ${ST(u('goldG'), 3.2, 0.95)}/>
    <ellipse cx="200" cy="110" rx="46" ry="52" fill="#04040a"/>
    <path d="M${200 - 38} 24 L200 -16 L${200 + 38} 24" fill="none"/>`;

  const eyeSlit = (s: 'L' | 'R') => {
    const k = s === 'L' ? -1 : 1, cx = 200 + k * 14.5, cy = 101;
    const poly = `${cx + k * 9},${cy - 1.2} ${cx},${cy - 3.6} ${cx - k * 8.5},${cy - 0.2} ${cx - k * 8.5},${cy + 3.4} ${cx},${cy + 2.4} ${cx + k * 9},${cy + 1.6}`;
    return `
      <g id="${id('slit' + s)}" transform="translate(0 0)">
        <clipPath id="${id('slitC' + s)}"><polygon points="${poly}"/></clipPath>
        <polygon points="${poly}" fill="#02060a" stroke="${c.maskDark}" stroke-width="1.6"/>
        <g clip-path="${u('slitC' + s)}">
          <ellipse id="${id('eyeG' + s)}" cx="${cx}" cy="${cy}" rx="5.6" ry="2.5" fill="${u('eyeG')}"/>
          <rect id="${id('eyeLid' + s)}" x="${cx - 12}" y="${cy - 8}" width="24" height="8" fill="#02060a"/>
        </g>
      </g>`;
  };
  const maskPts: Pt[] = [[200, 66], [222, 69], [233, 84], [236, 104], [233, 120], [226, 136], [216, 148], [200, 157]];
  const maskD = smoothPath([...maskPts, ...maskPts.slice(1, -1).reverse().map(([a, b]) => [400 - a, b] as Pt)], true, 0.5);
  const face = `
    <clipPath id="${id('maskClip')}"><path d="${maskD}"/></clipPath>
    <path d="M170 76 L162 34 L182 60 L200 22 L218 60 L238 34 L230 76 Q200 68 170 76Z" fill="${u('goldG')}" stroke="${c.maskDark}" stroke-width="1.8" stroke-linejoin="round"/>
    <path d="M200 26 L200 62 M178 62 L166 40 M222 62 L234 40" ${ST(c.armorLight, 1.2, 0.55)}/>
    <path d="${maskD}" fill="${u('maskG')}" stroke="${c.maskDark}" stroke-width="2"/>
    <g clip-path="${u('maskClip')}">
      <path d="${maskD}" fill="${u('hatch')}"/>
      <path d="M164 70 L200 66 L236 70 L236 90 Q200 84 164 90Z" fill="#fff" opacity=".12"/>
      <path d="M166 92 Q200 82 234 92" ${ST(c.maskDark, 5, 0.38)}/>
      <path d="M166 90 Q200 79 234 90" ${ST(c.armorLight, 1.6, 0.65)}/>
      <path d="M200 66 L200 88" ${ST(c.maskDark, 1.8, 0.55)}/>
      <path d="M170 118 Q172 134 184 150 M230 118 Q228 134 216 150" ${ST(c.maskDark, 1.8, 0.6)}/>
      <path d="M168 104 Q164 120 172 132 M232 104 Q236 120 228 132" ${ST('#000', 6, 0.14)}/>
      <path d="M214 70 L236 100 L236 70Z" fill="#000" opacity=".12"/>
      <path d="M166 120 L190 118 M234 120 L210 118" ${ST('#000', 1, 0.25)}/>
    </g>
    <g id="${id('nose')}">
      <path d="M200 98 L194.5 130 L205.5 130Z" fill="${c.maskDark}" opacity=".28"/>
      <path d="M200 96 L198 130" ${ST(c.armorLight, 1.6, 0.8)}/>
      <path d="M200 96 L202.5 130 L205.5 130Z" fill="#000" opacity=".18"/>
      <path d="M195 130 L198.5 129 M205 130 L201.5 129" ${ST('#000', 1.6, 0.6)}/>
    </g>
    ${eyeSlit('L')}${eyeSlit('R')}
    <path d="M178 96 Q185 92 192 97 M222 96 Q215 92 208 97" ${ST('#000', 1.4, 0.35)}/>
    ${rivets([[172, 88], [228, 88], [170, 124], [230, 124], [176, 142], [224, 142]], 1.9, c.maskDark)}
    <rect id="${id('mGap')}" x="186" y="130" width="28" height="2" rx="1" fill="#02060a"/>
    <rect id="${id('mGlow')}" x="188" y="131" width="24" height="3.2" rx="1.4" fill="${c.eyeGlow}" opacity="0"/>
    <g id="${id('jaw')}">
      <clipPath id="${id('jawC')}"><path d="M170 132 Q200 128 230 132 L226 136 Q216 150 200 157 Q184 150 174 136Z"/></clipPath>
      <path d="M169 131 Q200 127 231 131 L226 137 Q216 151 200 158 Q184 151 174 137Z" fill="${u('maskG')}" stroke="${c.maskDark}" stroke-width="1.8"/>
      ${[-9, -3, 3, 9].map(o => `<path d="M${200 + o} 133 L${200 + o} 142" ${ST(c.maskDark, 1.5, 0.75)}/>`).join('')}
      <path d="M180 148 Q200 156 220 148" ${ST('#000', 1.4, 0.35)}/>
      <path d="M180 131 Q200 128 220 131" ${ST(c.armorLight, 1.1, 0.6)}/>
    </g>`;

  const headFront = `
    <path d="M${200 - 50} 184 Q200 200 ${200 + 50} 184 L${200 + 66} 204 Q200 224 ${200 - 66} 204Z" fill="${u('collarG')}" stroke="${shade(c.collar, -0.6)}" stroke-width="1.8"/>
    <path d="M${200 - 56} 192 Q200 210 ${200 + 56} 192" ${ST(u('goldG'), 2.4, 0.9)}/>
    <path d="M164 80 Q160 110 168 150" ${ST('#000', 3, 0.25)}/><path d="M236 80 Q240 110 232 150" ${ST('#000', 3, 0.25)}/>`;

  const cape = {
    fill: u('cloakG'), fold: c.cloakDark, topHalf: sw - 6, hemHalf: 112, y0: 184, hemY: 772, amp: 16, speed: 1.35, rim: shade(c.cloakDark, -0.3), sitHemHalf: 70,
  };

  return {
    defs, torso, upperArm, foreArm, handOpen, handFist, thigh, shin, foot, hipHalf: hw * 0.55, cape,
    headBack, face, headFront,
    fxBack: `<ellipse id="${id('aura')}" cx="200" cy="400" rx="170" ry="340" fill="${u('energyG')}" opacity="0"/>`,
    update(r, pose, t) {
      const eo = clamp(pose.eyeOpen);
      const pulse = 0.82 + Math.sin(t * 1.7) * 0.12;
      for (const s of ['L', 'R'] as const) {
        const k = s === 'L' ? 1 : -1;
        r.attr('eyeG' + s, 'transform', `translate(${f(pose.lookX * 2.2 + pose.headYaw * 1.2)} ${f(pose.lookY * 0.9 - pose.headNod * 0.6)})`);
        r.attr('eyeG' + s, 'opacity', f(clamp(eo * pulse * (0.55 + pose.power * 0.45 + (pose.browTilt < 0 ? -pose.browTilt * 0.25 : 0)))));
        r.attr('eyeLid' + s, 'y', f(101 - 8 - 0.2 + (1 - eo) * 11));
        r.tf('slit' + s, `translate(${f(0)} ${f(-pose.brow * 1.5 - pose.browAsym * k * 1.6)}) rotate(${f(k * -pose.browTilt * -11)} ${200 - k * 14.5} 101)`);
      }
      const op = pose.mouthOpen;
      r.tf('jaw', `translate(${f(pose.mouthSkew * 1.6)} ${f(op * 3.4)})`);
      r.attr('mGap', 'height', f(2 + op * 3.8));
      r.attr('mGlow', 'opacity', f(clamp(op * 0.95 + pose.power * 0.5) * (0.6 + 0.4 * pulse)));
      r.attr('mGlow', 'height', f(2.6 + op * 3.6));
      r.attr('sigGlow', 'opacity', f(pose.power * (0.6 + 0.4 * Math.sin(t * 5))));
      const g = clamp(pose.power);
      for (const s of ['L', 'R'] as const) { r.attr('dg' + s, 'opacity', f(g * (0.7 + 0.3 * Math.sin(t * 9 + (s === 'L' ? 0 : 2))))); r.attr('df' + s, 'opacity', f(g * 0.9)); }
      r.attr('aura', 'opacity', f(g * 0.25));
    },
  };
}
void mix;
