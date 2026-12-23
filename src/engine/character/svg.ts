export const f = (n: number) => Math.round(n * 100) / 100;
export type Pt = [number, number];

/** Closed/open Catmull-Rom → cubic Bézier path. Duplicate a point to get a sharp corner. */
export function smoothPath(pts: Pt[], closed = true, k = 0.5): string {
  const n = pts.length;
  const P = (i: number) => closed ? pts[(i + n) % n] : pts[Math.max(0, Math.min(n - 1, i))];
  let d = `M${f(pts[0][0])} ${f(pts[0][1])}`;
  const end = closed ? n : n - 1;
  for (let i = 0; i < end; i++) {
    const p0 = P(i - 1), p1 = P(i), p2 = P(i + 1), p3 = P(i + 2);
    const c1: Pt = [p1[0] + (p2[0] - p0[0]) * k / 3 * 1, p1[1] + (p2[1] - p0[1]) * k / 3 * 1];
    const c2: Pt = [p2[0] - (p3[0] - p1[0]) * k / 3 * 1, p2[1] - (p3[1] - p1[1]) * k / 3 * 1];
    d += `C${f(c1[0])} ${f(c1[1])} ${f(c2[0])} ${f(c2[1])} ${f(p2[0])} ${f(p2[1])}`;
  }
  return closed ? d + 'Z' : d;
}
/** right-side points (top→bottom) → full symmetric contour around cx */
export function sym(right: Pt[], cx = 200): Pt[] {
  const left = right.slice().reverse().map(([x, y]) => [2 * cx - x, y] as Pt);
  return [...right, ...left];
}
/** Limb contour hanging down from (0,0): half-widths w0 (top), wm (belly at ~40%), w1 (end). */
export function limbPath(len: number, w0: number, wm: number, w1: number): string {
  const r: Pt[] = [[w0 * 0.85, -2], [w0, len * 0.06], [wm, len * 0.38], [(wm + w1) / 2, len * 0.7], [w1, len * 0.97], [w1 * 0.55, len + 2]];
  return smoothPath(sym(r, 0), true);
}
export function lg(id: string, stops: [number, string, number?][], x1 = 0, y1 = 0, x2 = 1, y2 = 0, units = 'objectBoundingBox'): string {
  return `<linearGradient id="${id}" x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" gradientUnits="${units}">` +
    stops.map(([o, c, a]) => `<stop offset="${o}" stop-color="${c}"${a !== undefined ? ` stop-opacity="${a}"` : ''}/>`).join('') + `</linearGradient>`;
}
export function rg(id: string, stops: [number, string, number?][], cx = 0.5, cy = 0.5, r = 0.5, fx?: number, fy?: number, units = 'objectBoundingBox'): string {
  return `<radialGradient id="${id}" cx="${cx}" cy="${cy}" r="${r}"${fx !== undefined ? ` fx="${fx}" fy="${fy}"` : ''} gradientUnits="${units}">` +
    stops.map(([o, c, a]) => `<stop offset="${o}" stop-color="${c}"${a !== undefined ? ` stop-opacity="${a}"` : ''}/>`).join('') + `</radialGradient>`;
}
/** Regular rivets */
export function rivets(pts: Pt[], r: number, fill: string, hi = '#fff'): string {
  return pts.map(([x, y]) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${fill}"/><circle cx="${x - r * .3}" cy="${y - r * .3}" r="${r * .4}" fill="${hi}" opacity=".7"/>`).join('');
}
export const ST = (c: string, w: number, o = 1, extra = '') => `fill="none" stroke="${c}" stroke-width="${w}" stroke-opacity="${o}" stroke-linecap="round" stroke-linejoin="round" ${extra}`;
