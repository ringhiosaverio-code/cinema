import type { Cam } from './camera';
export interface RenderOpts { /** free effect value 0..1 authored per scene (SceneDef.fx) */ fx?: number; /** stage preset to show */ preset?: string }
/** common contract of the 3D sets (throne hall, Vetrata, stage presets, ...) */
export interface Set3D {
  resize(W: number, H: number, dpr: number): void;
  render(cam: Cam, t: number, lit: number, o?: RenderOpts): void;
}
