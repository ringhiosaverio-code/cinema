import type { V3 } from '../figure/space';
import { cross, dot, norm, sub } from '../figure/space';

/** free camera: position, point looked at, vertical field of view (deg), roll (deg), background blur (px at 720p) */
export interface CamState { p: V3; l: V3; fov: number; roll: number; blur: number }
export interface Scr { x: number; y: number; z: number; /** pixels per metre at this depth */ s: number; ok: boolean }

/** projection shared by the drawn actors and effects; the WebGL camera is set from the same numbers */
export class Projector {
  private r: V3 = [1, 0, 0]; private u: V3 = [0, 1, 0]; f: V3 = [0, 0, -1]; private fl = 1; c!: CamState;
  constructor(public W: number, public H: number) {}
  set(c: CamState) {
    this.c = c; const f = this.f = norm(sub(c.l, c.p)), r0 = norm(cross(f, [0, 1, 0])), u0 = cross(r0, f), a = c.roll * Math.PI / 180, C = Math.cos(a), S = Math.sin(a);
    this.r = [r0[0] * C + u0[0] * S, r0[1] * C + u0[1] * S, r0[2] * C + u0[2] * S]; this.u = [u0[0] * C - r0[0] * S, u0[1] * C - r0[1] * S, u0[2] * C - r0[2] * S];
    this.fl = this.H / 2 / Math.tan(c.fov * Math.PI / 360); return this;
  }
  p(v: V3): Scr { const d = sub(v, this.c.p), z = dot(d, this.f), k = this.fl / Math.max(0.05, z); return { x: this.W / 2 + dot(d, this.r) * k, y: this.H / 2 - dot(d, this.u) * k, z, s: k, ok: z > 0.12 }; }
}
/** world azimuth of b seen from a: 0 = towards +z, 90 = towards +x */
export const azim = (a: V3, b: V3) => Math.atan2(b[0] - a[0], b[2] - a[2]) * 180 / Math.PI;
export const wrap = (a: number) => ((a + 540) % 360 + 360) % 360 - 180;
export const polar = (az: number, el: number, r: number): V3 => { const a = az * Math.PI / 180, e = el * Math.PI / 180; return [Math.sin(a) * Math.cos(e) * r, Math.sin(e) * r, Math.cos(a) * Math.cos(e) * r]; };
