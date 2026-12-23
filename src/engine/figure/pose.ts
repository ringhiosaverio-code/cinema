import { clamp } from '../core/math';

/**
 * POSE – everything a drawn figure can do, as plain numbers. Directions are the character's own: "l" = its left side
 * (screen right when it faces the camera). Hands are targets from the shoulder in arm lengths: x outwards, y up, z forward.
 * Feet are targets on the ground: x outwards, y height, z forward (rig px).
 */
export interface Pose {
  // whole figure
  lift: number; hip: number; px: number; pz: number; turn: number; flip: number; roll: number;
  pYaw: number; pTilt: number;
  // chest on the pelvis, head on the chest (degrees; bend / nod + = forward, side / tilt + = to its left, yaw / twist + = to its left)
  bend: number; side: number; twist: number; hYaw: number; hNod: number; hTilt: number; shrug: number;
  // arms: hand target, elbow swivel (deg, + lifts the elbow), wrist (deg, + tips the hand up), hand shape
  lx: number; ly: number; lz: number; le: number; lw: number; lh: number;
  rx: number; ry: number; rz: number; re: number; rw: number; rh: number;
  // legs: foot target, toe pitch (+ down), toe out, knee out
  flx: number; fly: number; flz: number; flp: number; flo: number; flk: number;
  frx: number; fry: number; frz: number; frp: number; fro: number; frk: number;
  walk: number; run: number; phase: number;
  // face
  brow: number; browTilt: number; browAsym: number; eyeOpen: number; squint: number; lookX: number; lookY: number; iris: number;
  mouthOpen: number; mouthSmile: number; mouthRound: number; mouthSkew: number; teeth: number; tear: number; sweat: number; blush: number;
  // props, glow of the hands, wind, breath
  /** 0 = the shield is put away */ shield: number; prop: number; rp: number; /** 0..1: the left hand holds the same object, tw rig px along it */ two: number; tw: number; power: number; wind: number; breath: number;
  // wings (0 folded, 1 open), flap, motion of the whole figure in its own space (cloth and hair trail behind it)
  wing: number; flap: number; dx: number; dy: number; dz: number;
}
export type PoseKey = keyof Pose;
export type PartialPose = Partial<Pose>;
/** hand shapes (never interpolated) */
export const HAND = { relax: 0, fist: 1, open: 2, point: 3, grip: 4, flat: 5, pinch: 6 } as const;
const STEP: Partial<Record<PoseKey, 1>> = { lh: 1, rh: 1, prop: 1, shield: 1 };

export const NEUTRAL: Pose = {
  lift: 0, hip: 5, px: 0, pz: 0, turn: 0, flip: 0, roll: 0, pYaw: 0, pTilt: 0,
  bend: 0, side: 0, twist: 0, hYaw: 0, hNod: 0, hTilt: 0, shrug: 0,
  lx: 0.17, ly: -0.94, lz: 0.1, le: 0, lw: 0, lh: 0, rx: 0.17, ry: -0.94, rz: 0.1, re: 0, rw: 0, rh: 0,
  flx: 30, fly: 0, flz: 4, flp: 0, flo: 14, flk: 0, frx: 30, fry: 0, frz: -4, frp: 0, fro: 14, frk: 0,
  walk: 0, run: 0, phase: 0,
  brow: 0, browTilt: 0, browAsym: 0, eyeOpen: 1, squint: 0, lookX: 0, lookY: 0, iris: 1,
  mouthOpen: 0, mouthSmile: 0, mouthRound: 0, mouthSkew: 0, teeth: 0, tear: 0, sweat: 0, blush: 0,
  shield: 1, prop: 0, rp: 85, two: 0, tw: 60, power: 0, wind: 0.25, breath: 0, wing: 0, flap: 0, dx: 0, dy: 0, dz: 0,
};
export const POSE_KEYS = Object.keys(NEUTRAL) as PoseKey[];
export const makePose = (...layers: (PartialPose | undefined)[]): Pose => Object.assign({ ...NEUTRAL }, ...layers.filter(Boolean));
/** key-wise sum: small procedural layers on top of the authored pose */
export function addPose(a: Pose, b: PartialPose): Pose { const p = { ...a }; for (const k in b) p[k as PoseKey] += b[k as PoseKey]!; return p; }

/** hands travel on arcs around the shoulder instead of straight lines */
function arc(p: Pose, a: Pose, b: Pose, k: number, X: 'lx' | 'rx', Y: 'ly' | 'ry', Z: 'lz' | 'rz') {
  const la = Math.hypot(a[X], a[Y], a[Z]) || 1e-3, lb = Math.hypot(b[X], b[Y], b[Z]) || 1e-3, L = la + (lb - la) * k;
  const x = a[X] / la + (b[X] / lb - a[X] / la) * k, y = a[Y] / la + (b[Y] / lb - a[Y] / la) * k, z = a[Z] / la + (b[Z] / lb - a[Z] / la) * k + 0.12 * Math.sin(clamp(k) * Math.PI) * (a[Z] + b[Z] > -0.2 ? 1 : 0), l = Math.hypot(x, y, z) || 1e-3;
  p[X] = x / l * L; p[Y] = y / l * L; p[Z] = z / l * L;
}
/** k may overshoot 0..1 */
export function lerpPose(a: Pose, b: Pose, k: number): Pose {
  if (k === 0) return a; if (k === 1) return b;
  const p = { ...a }; for (const key of POSE_KEYS) p[key] = STEP[key] ? (k < 0.45 ? a[key] : b[key]) : a[key] + (b[key] - a[key]) * k;
  arc(p, a, b, k, 'lx', 'ly', 'lz'); arc(p, a, b, k, 'rx', 'ry', 'rz'); return p;
}
const PAIRS: [PoseKey, PoseKey][] = [['lx', 'rx'], ['ly', 'ry'], ['lz', 'rz'], ['le', 're'], ['lw', 'rw'], ['lh', 'rh'], ['flx', 'frx'], ['fly', 'fry'], ['flz', 'frz'], ['flp', 'frp'], ['flo', 'fro'], ['flk', 'frk']];
const FLIP: PoseKey[] = ['px', 'turn', 'roll', 'pYaw', 'pTilt', 'side', 'twist', 'hYaw', 'hTilt', 'lookX', 'mouthSkew', 'browAsym', 'dx'];
export function mirrorPose<T extends PartialPose>(p: T): T {
  const o: PartialPose = { ...p }; for (const [a, b] of PAIRS) { delete o[a]; delete o[b]; if (p[b] !== undefined) o[a] = p[b]; if (p[a] !== undefined) o[b] = p[a]; }
  for (const k of FLIP) if (o[k]) o[k] = -o[k]!; return o as T;
}
