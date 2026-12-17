import type { Cam } from './camera';
/** common contract of the 3D sets (throne hall, Vetrata, ...) */
export interface Set3D {
  resize(W: number, H: number, dpr: number): void;
  render(cam: Cam, t: number, lit: number): void;
}
