import { hash, noise, TAU } from '../core/math';
import type { MotionStyle } from '../bible/types';
import type { PartialPose } from '../rig/pose';

/** Additive idle layer that gives every character its own motion signature. Pure function of t. */
export function idleLayer(style: MotionStyle, t: number, amp = 1): PartialPose {
  switch (style) {
    case 'solemn': {          // slow, almost still: a statue that decides to move
      return {
        headYaw: Math.sin(t * TAU / 17) * 0.07 * amp, headTilt: Math.sin(t * TAU / 23 + 1) * 0.9 * amp,
        lean: Math.sin(t * TAU / 19) * 1.2 * amp, shL: Math.sin(t * TAU / 13) * 0.8, shR: Math.sin(t * TAU / 13 + 2) * 0.8,
        wrL: Math.sin(t * 0.5) * 1.5, wrR: Math.sin(t * 0.5 + 1) * 1.5,
      };
    }
    case 'mechanical': {      // quantised servo steps + hum
      const q = (v: number, n: number) => Math.round(v * n) / n;
      const step = (rate: number, seed: number) => q(noise(Math.floor(t * rate) + seed, seed) , 4);
      return {
        headYaw: step(0.6, 1) * 0.12 * amp, headTilt: step(0.45, 2) * 2.2 * amp, headNod: step(0.5, 3) * 0.12,
        shL: q(Math.sin(t * 1.3) * 1.2, 2) , shR: q(Math.sin(t * 1.1 + 1) * 1.2, 2),
        wrL: step(0.9, 5) * 5, wrR: step(0.8, 6) * 5, lean: step(0.35, 7) * 1.6,
        torsoTilt: step(0.4, 8) * 0.6,
      };
    }
    case 'powerful': {        // heavy breathing, shoulders drive everything
      const b = Math.sin(t * TAU * 0.3);
      return {
        shL: b * 2.4 * amp, shR: b * 2.4 * amp, torsoTilt: Math.sin(t * TAU / 7) * 0.9 * amp, lean: Math.sin(t * TAU / 9) * 3.2 * amp,
        headTilt: Math.sin(t * TAU / 8 + 1) * 1.4, headYaw: Math.sin(t * TAU / 11) * 0.09, bob: b * 1.2,
        elL: -b * 3, elR: -b * 3, gripL: 0.55, gripR: 0.55,
      };
    }
    case 'agile': {           // bouncing, restless, quick micro-moves
      const bn = Math.sin(t * TAU * 1.7);
      const j = (r: number, s: number) => noise(t * r + s * 11, s);
      return {
        crouch: 0.1 + bn * 0.05 * amp, bob: bn * -2.4, lean: Math.sin(t * TAU * 0.5) * 6 * amp + j(2, 1) * 3,
        headTilt: j(2.2, 2) * 4.5 * amp, headYaw: j(1.6, 3) * 0.28 * amp, torsoTilt: Math.sin(t * TAU * 0.5) * 2.2,
        shL: 14 + Math.sin(t * TAU * 0.85) * 6, shR: 14 + Math.sin(t * TAU * 0.85 + 1.8) * 6,
        elL: -18 + bn * 7, elR: -18 - bn * 7, spread: 6 + Math.abs(bn) * 4,
        gripL: 0.7, gripR: 0.7,
      };
    }
    case 'fluid': {           // levitation, sinuous limbs, no weight
      const w = (f: number, p = 0) => Math.sin(t * f + p);
      return {
        float: 58 + w(0.8) * 12, lean: w(0.5, 1) * 9 * amp, bodyYaw: w(0.37) * 0.1 * amp, torsoTilt: w(0.6, 2) * 2.6,
        shL: 26 + w(0.9) * 12, shR: 26 + w(0.9, 2.2) * 12, elL: -24 + w(1.1, 1) * 18, elR: -24 + w(1.1, 3) * 18,
        wrL: w(1.3) * 14, wrR: w(1.3, 2) * 14, headTilt: w(0.7, 1) * 3.4, headYaw: w(0.4) * 0.12, headNod: w(0.55) * 0.12,
        gripL: 0, gripR: 0, spread: 4 + Math.abs(w(0.6)) * 3,
      };
    }
  }
  void hash;
}
