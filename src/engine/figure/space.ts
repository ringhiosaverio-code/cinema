import { clamp } from '../core/math';
import { f, Pt } from '../character/svg';

/** SPACE – small 3D toolkit of the drawn figure. Character space: +y up from the ground, +z where the character faces, +x its left side. */
export type V3 = [number, number, number];
export const RAD = Math.PI / 180;
export const add = (a: V3, b: V3): V3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
export const sub = (a: V3, b: V3): V3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
export const mulS = (a: V3, k: number): V3 => [a[0] * k, a[1] * k, a[2] * k];
export const mad = (a: V3, b: V3, k: number): V3 => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k];
export const dot = (a: V3, b: V3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
export const cross = (a: V3, b: V3): V3 => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
export const len = (a: V3) => Math.hypot(a[0], a[1], a[2]);
export const norm = (a: V3): V3 => { const l = len(a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
export const mix3 = (a: V3, b: V3, k: number): V3 => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];

/** orientation as three axes: x (left side), y (up), z (forward) */
export interface Frame { x: V3; y: V3; z: V3 }
export const ID: Frame = { x: [1, 0, 0], y: [0, 1, 0], z: [0, 0, 1] };
const rot = (v: V3, k: V3, a: number): V3 => { const c = Math.cos(a), s = Math.sin(a), d = dot(k, v), x = cross(k, v); return [v[0] * c + x[0] * s + k[0] * d * (1 - c), v[1] * c + x[1] * s + k[1] * d * (1 - c), v[2] * c + x[2] * s + k[2] * d * (1 - c)]; };
export const rotate = rot;
/** yaw (+ = turns towards its left), pitch (+ = bends forward), roll (+ = leans towards its left side); degrees, applied in the frame's own axes */
export function turn(F: Frame, yaw: number, pitch = 0, roll = 0): Frame {
  let { x, y, z } = F;
  if (yaw) { const a = yaw * RAD; x = rot(x, F.y, a); z = rot(z, F.y, a); }
  if (pitch) { const a = pitch * RAD, k = x; y = rot(y, k, a); z = rot(z, k, a); }
  if (roll) { const a = -roll * RAD, k = z; x = rot(x, k, a); y = rot(y, k, a); }
  return { x, y, z };
}
/** local coordinates -> space */
export const at = (o: V3, F: Frame, x: number, y: number, z: number): V3 => [o[0] + F.x[0] * x + F.y[0] * y + F.z[0] * z, o[1] + F.x[1] * x + F.y[1] * y + F.z[1] * z, o[2] + F.x[2] * x + F.y[2] * y + F.z[2] * z];

/** two-bone chain: middle joint for a target, bent towards the pole; the end is pulled back when the target is out of reach */
export function bend(a: V3, t: V3, l1: number, l2: number, pole: V3): { mid: V3; end: V3 } {
  let d = sub(t, a); let L = len(d); const M = (l1 + l2) * 0.998, m = Math.abs(l1 - l2) + 4;
  const n = norm(d); if (L > M) { L = M; } else if (L < m) { L = m; }
  d = mulS(n, L); const end = add(a, d), k = (l1 * l1 - l2 * l2 + L * L) / (2 * L), h = Math.sqrt(Math.max(0, l1 * l1 - k * k));
  let p = sub(pole, mulS(n, dot(pole, n))); if (len(p) < 1e-3) p = sub([0, 0, 1], mulS(n, n[2])); p = norm(p);
  return { mid: add(add(a, mulS(n, k)), mulS(p, h)), end };
}

/** a projected point: screen x, y (rig px, y down), depth towards the viewer, scale */
export interface P2 { x: number; y: number; d: number; s: number }
/** VIEW – how the camera sees the figure. yaw: facing relative to the camera (0 = towards it, +90 = to screen right), pitch: camera above (+) or below (-) */
export class View {
  private cy = 1; private sy = 0; private cp = 1; private sp = 0; private k = 0; private cz = 0; yaw = 0; pitch = 0;
  /** k = perspective strength (1 / distance in rig px); hub = height of the vanishing axis */
  set(yaw: number, pitch: number, k: number, hub = 380) { this.yaw = yaw; this.pitch = pitch; this.cy = Math.cos(yaw * RAD); this.sy = Math.sin(yaw * RAD); this.cp = Math.cos(pitch * RAD); this.sp = Math.sin(pitch * RAD); this.k = k; this.cz = hub; return this; }
  /** whole-figure rotation (somersaults, falls) around a pivot */
  root: { c: V3; F: Frame } | null = null;
  p(v: V3): P2 {
    if (this.root) { const { c, F } = this.root; v = at(c, F, v[0] - c[0], v[1] - c[1], v[2] - c[2]); }
    const X = v[0] * this.cy + v[2] * this.sy, Z = -v[0] * this.sy + v[2] * this.cy, h = v[1] - this.cz, Y = h * this.cp - Z * this.sp, D = h * this.sp + Z * this.cp, s = 1 / clamp(1 - D * this.k, 0.35, 3);
    return { x: 200 + X * s, y: 770 - this.cz - Y * s, d: D, s };
  }
  /** direction (no translation): screen vector and depth component */
  v(v: V3): P2 { if (this.root) v = at([0, 0, 0], this.root.F, v[0], v[1], v[2]); const X = v[0] * this.cy + v[2] * this.sy, Z = -v[0] * this.sy + v[2] * this.cy; return { x: X, y: -(v[1] * this.cp - Z * this.sp), d: v[1] * this.sp + Z * this.cp, s: 1 }; }
}
export const xy = (p: P2): Pt => [p.x, p.y];

/** convex hull (counter-clockwise in screen space) */
export function hull(pts: Pt[]): Pt[] {
  const p = pts.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]); if (p.length < 4) return p;
  const c = (o: Pt, a: Pt, b: Pt) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]), h: Pt[] = [];
  for (const q of p) { while (h.length > 1 && c(h[h.length - 2], h[h.length - 1], q) <= 0) h.pop(); h.push(q); }
  const lo = h.length + 1; for (let i = p.length - 2; i >= 0; i--) { const q = p[i]; while (h.length >= lo && c(h[h.length - 2], h[h.length - 1], q) <= 0) h.pop(); h.push(q); }
  h.pop(); return h;
}
export const ring = (x: number, y: number, rx: number, ry = rx, n = 14, rot = 0): Pt[] => Array.from({ length: n }, (_, i) => { const a = i / n * Math.PI * 2, X = Math.cos(a) * rx, Y = Math.sin(a) * ry, c = Math.cos(rot), s = Math.sin(rot); return [x + X * c - Y * s, y + X * s + Y * c] as Pt; });
export const pts = (p: Pt[], close = true) => 'M' + p.map(q => `${f(q[0])} ${f(q[1])}`).join('L') + (close ? 'Z' : '');
