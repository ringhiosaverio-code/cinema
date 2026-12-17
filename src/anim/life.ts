import { blinkAmt, clamp, noise } from '../core/math';
import type { CharId } from '../bible/types';
import type { Pose } from '../rig/pose';

const BLINK: Record<string, number> = { valdrek: 7, halcyon: 5, brontar: 0, filo: 3.6, ilyara: 9 };

/** "Life" layer: blinking for every character, eye saccades, speech beats (head/brow/hand accents). Pure function of t. */
export function applyLife(p: Pose, t: number, id: CharId, mouth: number, speaking: boolean) {
  const bl = blinkAmt(t, BLINK[id] ?? 4.5);
  if (bl > 0) p.eyeOpen = clamp(p.eyeOpen * (1 - bl * 0.95));
  // saccades: gaze jumps (held, then snaps) instead of smooth drift
  const k = Math.floor(t * 0.9);
  const jump = (s: number) => (noise(k + s * 7.3, s) * 0.5);
  p.lookX += jump(1) * (speaking ? 0.4 : 1); p.lookY += jump(2) * 0.5;
  // speech beats
  if (speaking) {
    p.headNod += mouth * 0.05 - 0.01;
    p.brow += mouth * 0.14;
    p.headTilt += Math.sin(t * 1.3) * 0.7;
    p.shR += mouth * 7; p.elR -= mouth * 5;
    p.lean += Math.sin(t * 0.9) * 1.2;
  }
  return p;
}
