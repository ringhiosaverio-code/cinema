import { shade } from '../core/math';
import { f, smoothPath, sym, Pt } from './svg';

export type Side = 'L' | 'R';

/** Torso silhouette (absolute coords, centred on x=200). */
export function torsoContour(sw: number, cw: number, ww: number, hw: number, trapY = 176): Pt[] {
  const r: Pt[] = [[200 + 14, trapY - 4], [200 + sw - 12, 186], [200 + sw, 200], [200 + sw - 2, 226], [200 + cw, 262], [200 + (cw + ww) / 2 + 2, 300], [200 + ww, 345], [200 + hw - 5, 392], [200 + hw + 2, 428]];
  return sym(r, 200).map(p => p) as Pt[];
}
export const torsoPath = (sw: number, cw: number, ww: number, hw: number) => smoothPath(torsoContour(sw, cw, ww, hw), true, 0.55);

/** Hands: open/fist, local coords with the wrist at (0,0) pointing down. */
export function hands(side: Side, fill: string, mid: string, dark: string, light: string, scale = 1) {
  const k = side === 'L' ? 1 : -1; // thumb on the inner side
  const s = (n: number) => f(n * scale);
  const finger = (x: number, len: number, w = 5.4) =>
    `<path d="M${s(x)} ${s(14)} L${s(x + (x < 0 ? -0.6 : 0.6))} ${s(14 + len)}" stroke="${dark}" stroke-width="${f(w * scale + 1.6)}" stroke-linecap="round"/>` +
    `<path d="M${s(x)} ${s(14)} L${s(x + (x < 0 ? -0.6 : 0.6))} ${s(14 + len)}" stroke="${mid}" stroke-width="${f(w * scale)}" stroke-linecap="round"/>` +
    `<path d="M${s(x - 1.2)} ${s(16)} L${s(x - 1.4)} ${s(12 + len)}" stroke="${light}" stroke-width="${f(1.1 * scale)}" stroke-linecap="round" opacity=".55"/>`;
  const open = `
    <path d="M${s(-10)} ${s(-2)} L${s(10)} ${s(-2)} L${s(11.5)} ${s(20)} Q0 ${s(27)} ${s(-11.5)} ${s(20)}Z" fill="${fill}" stroke="${dark}" stroke-width="${f(1.4 * scale)}"/>
    ${finger(-8.4, 19)}${finger(-2.8, 23)}${finger(2.8, 22)}${finger(8.4, 17)}
    <path d="M${s(k * 9)} ${s(6)} Q${s(k * 21)} ${s(10)} ${s(k * 20)} ${s(24)}" stroke="${dark}" stroke-width="${f(7 * scale)}" stroke-linecap="round" fill="none"/>
    <path d="M${s(k * 9)} ${s(6)} Q${s(k * 21)} ${s(10)} ${s(k * 20)} ${s(24)}" stroke="${mid}" stroke-width="${f(5.2 * scale)}" stroke-linecap="round" fill="none"/>`;
  const fist = `
    <rect x="${s(-12)}" y="${s(-2)}" width="${s(24)}" height="${s(27)}" rx="${s(8)}" fill="${fill}" stroke="${dark}" stroke-width="${f(1.4 * scale)}"/>
    ${[-6, 0, 6].map(x => `<path d="M${s(x)} ${s(7)} L${s(x)} ${s(22)}" stroke="${dark}" stroke-width="${f(1.1 * scale)}" opacity=".7"/>`).join('')}
    <path d="M${s(-12)} ${s(9)} Q0 ${s(13)} ${s(12)} ${s(9)}" stroke="${dark}" stroke-width="${f(1.1 * scale)}" fill="none"/>
    <path d="M${s(k * 11)} ${s(4)} Q${s(k * 4)} ${s(14)} ${s(k * -6)} ${s(17)}" stroke="${dark}" stroke-width="${f(7 * scale)}" stroke-linecap="round" fill="none"/>
    <path d="M${s(k * 11)} ${s(4)} Q${s(k * 4)} ${s(14)} ${s(k * -6)} ${s(17)}" stroke="${mid}" stroke-width="${f(5.2 * scale)}" stroke-linecap="round" fill="none"/>
    <rect x="${s(-10)}" y="${s(0)}" width="${s(5)}" height="${s(22)}" rx="${s(3)}" fill="${light}" opacity=".25"/>`;
  return { open, fist };
}

/** Standard 3-stop gradient trio for a material. */
export function material(base: string, dark?: string, light?: string): [number, string][] {
  return [[0, light ?? shade(base, 0.35)], [0.45, base], [1, dark ?? shade(base, -0.45)]];
}
