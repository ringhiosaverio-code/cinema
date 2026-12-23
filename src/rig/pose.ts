/** Complete parametric pose of a rigged character (all numeric, all animatable). */
export interface Pose {
  lean: number; bob: number; crouch: number; sit: number; spread: number; float: number;
  torsoTilt: number; bodyYaw: number;
  headYaw: number; headTilt: number; headNod: number;
  lookX: number; lookY: number;
  eyeOpen: number; squint: number; brow: number; browTilt: number;
  mouthOpen: number; mouthSmile: number; mouthRound: number; mouthSkew: number; browAsym: number;
  shL: number; elL: number; wrL: number; shR: number; elR: number; wrR: number;
  gripL: number; gripR: number;
  power: number; wind: number; breathBoost: number;
  /** walk cycle: amount 0..1, screen direction -1..1 (0 = towards/away from camera), phase (rad); prop 1 = weapon in hand */
  walk: number; walkDir: number; phase: number; prop: number;
}
export type PoseKey = keyof Pose;
export type PartialPose = Partial<Pose>;

export const NEUTRAL: Pose = {
  lean: 0, bob: 0, crouch: 0, sit: 0, spread: 10, float: 0,
  torsoTilt: 0, bodyYaw: 0,
  headYaw: 0, headTilt: 0, headNod: 0,
  lookX: 0, lookY: 0,
  eyeOpen: 1, squint: 0, brow: 0, browTilt: 0,
  mouthOpen: 0, mouthSmile: 0, mouthRound: 0, mouthSkew: 0, browAsym: 0,
  shL: 8, elL: -10, wrL: 0, shR: 8, elR: -10, wrR: 0,
  gripL: 0.3, gripR: 0.3,
  power: 0, wind: 0.3, breathBoost: 0,
  walk: 0, walkDir: 0, phase: 0, prop: 0,
};
export const POSE_KEYS = Object.keys(NEUTRAL) as PoseKey[];

export function makePose(...layers: (PartialPose | undefined)[]): Pose {
  const p = { ...NEUTRAL };
  for (const l of layers) if (l) for (const k in l) (p as any)[k] = (l as any)[k];
  return p;
}
/** a + b added key-wise (b optional). Keys missing in `b` leave `a` untouched. */
export function addPose(a: Pose, b: PartialPose): Pose {
  const p = { ...a };
  for (const k in b) (p as any)[k] += (b as any)[k];
  return p;
}
export function lerpPose(a: Pose, b: Pose, t: number): Pose {
  const p = { ...a };
  for (const k of POSE_KEYS) p[k] = a[k] + (b[k] - a[k]) * t;
  return p;
}
