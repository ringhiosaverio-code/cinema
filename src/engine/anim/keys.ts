import { HAND, PartialPose } from '../figure/pose';
const { relax, fist, open, point, grip, flat, pinch } = HAND;

/**
 * KEY POSES – acting and action attitudes, authored for the character's own body (never for the camera). Each one must
 * read as a silhouette. The director blends between them with anticipation and overshoot; mirrorPose() gives the other side.
 */
export const KEYS = {
  // ---- standing, listening, waiting
  stand: { pTilt: 3, px: 5, side: -2, flx: 36, flz: -4, frx: 24, frz: 14, lx: 0.2, ly: -0.92, lz: 0.08, rx: 0.2, ry: -0.93, rz: 0.12 },
  proud: { bend: -6, hNod: 4, flx: 46, frx: 46, lx: 0.3, ly: -0.86, lz: 0.02, rx: 0.3, ry: -0.86, rz: 0.02, lh: fist, rh: fist },
  hips: { pTilt: 4, px: 6, flx: 44, frx: 34, frz: 12, lx: 0.06, ly: -0.68, lz: 0.2, le: 78, lw: -40, lh: fist, rx: 0.06, ry: -0.68, rz: 0.2, re: 78, rw: -40, rh: fist },
  hip1: { pTilt: 5, px: 8, side: -3, flx: 40, frx: 28, frz: 16, lx: 0.06, ly: -0.68, lz: 0.2, le: 78, lw: -40, lh: fist, rx: 0.18, ry: -0.92, rz: 0.12 },
  crossed: { bend: -3, flx: 40, frx: 34, lx: -0.44, ly: -0.42, lz: 0.4, lh: fist, le: 10, rx: -0.42, ry: -0.36, rz: 0.46, rh: flat, re: 10 },
  behind: { bend: -4, flx: 30, frx: 30, lx: -0.16, ly: -0.62, lz: -0.32, le: 20, rx: -0.16, ry: -0.6, rz: -0.32, re: 20 },
  clasp: { flx: 22, frx: 22, lx: -0.4, ly: -0.6, lz: 0.32, rx: -0.4, ry: -0.58, rz: 0.36, lh: flat, rh: flat },
  slump: { bend: 12, hNod: 10, shrug: -0.4, hip: 12, lx: 0.1, ly: -0.95, lz: 0.2, rx: 0.1, ry: -0.95, rz: 0.2 },
  // ---- talking
  explain: { twist: 8, bend: 3, flx: 40, frz: 20, rx: 0.34, ry: -0.24, rz: 0.56, rh: open, rw: 14, lx: 0.2, ly: -0.9, lz: 0.12 },
  explain2: { twist: -6, bend: 4, flx: 40, frz: 20, rx: 0.16, ry: -0.16, rz: 0.6, rh: open, lx: 0.4, ly: -0.36, lz: 0.5, lh: open, lw: 12 },
  open: { bend: -4, flx: 40, frx: 40, lx: 0.66, ly: -0.36, lz: 0.42, lh: open, lw: 16, rx: 0.66, ry: -0.36, rz: 0.42, rh: open, rw: 16 },
  shrug: { shrug: 1, hTilt: 9, flx: 34, frx: 34, lx: 0.52, ly: -0.42, lz: 0.42, lh: open, lw: 24, rx: 0.52, ry: -0.42, rz: 0.42, rh: open, rw: 24 },
  point: { twist: 14, bend: 7, flx: 30, flz: -26, frx: 34, frz: 36, hip: 14, rx: 0.02, ry: -0.02, rz: 0.96, rh: point, lx: 0.24, ly: -0.84, lz: -0.12, lh: fist },
  finger: { bend: 4, frz: 18, rx: 0.02, ry: -0.06, rz: 0.72, re: -6, rh: point, rw: 34, lx: 0.06, ly: -0.68, lz: 0.2, le: 78, lw: -40, lh: fist },
  chest: { bend: 5, frz: 10, rx: -0.46, ry: -0.3, rz: 0.34, re: 14, rh: flat, lx: 0.18, ly: -0.92, lz: 0.12 },
  plead: { bend: 11, hNod: -6, hip: 16, frz: 34, flz: -22, lx: 0.1, ly: -0.2, lz: 0.72, lh: open, lw: 10, rx: 0.04, ry: -0.12, rz: 0.78, rh: open, rw: 10 },
  think: { twist: -6, bend: 4, hNod: 6, hTilt: -5, frz: 12, rx: -0.3, ry: -0.03, rz: 0.4, rh: pinch, rw: 30, lx: -0.44, ly: -0.44, lz: 0.36, lh: fist },
  listen: { bend: 9, hTilt: 10, twist: 10, frz: 16, rx: 0.0, ry: 0.13, rz: 0.24, rh: flat, rw: 24, lx: 0.2, ly: -0.9, lz: 0.1 },
  hold: { bend: 6, hNod: 14, frz: 12, rx: -0.24, ry: -0.16, rz: 0.5, rh: grip, lx: -0.2, ly: -0.3, lz: 0.5, lh: open, lw: 20 },
  show: { bend: 3, frz: 20, rx: 0.12, ry: 0.16, rz: 0.62, rh: grip, lx: 0.24, ly: -0.86, lz: 0.02 },
  offer: { bend: 9, frz: 30, flz: -14, rx: -0.04, ry: -0.14, rz: 0.86, rh: grip, lx: 0.2, ly: -0.9, lz: 0.1 },
  whisper: { bend: 13, twist: 16, hTilt: 6, rx: -0.14, ry: 0.12, rz: 0.38, rh: flat, rw: 34, lx: 0.16, ly: -0.9, lz: 0.16 },
  hush: { bend: 6, rx: -0.3, ry: 0.06, rz: 0.4, rh: point, rw: 46, lx: 0.3, ly: -0.6, lz: 0.4, lh: open },
  // ---- emotion
  recoil: { bend: -13, hNod: 8, hip: 16, frx: 30, frz: -54, flz: 30, shrug: 0.5, lx: 0.24, ly: 0.04, lz: 0.5, lh: open, lw: 34, rx: 0.3, ry: -0.06, rz: 0.46, rh: open, rw: 34 },
  scared: { bend: 9, shrug: 0.9, hip: 24, flx: 24, frx: 22, frp: 6, lx: -0.2, ly: -0.12, lz: 0.44, lh: fist, rx: -0.2, ry: -0.16, rz: 0.44, rh: fist },
  cower: { bend: 34, hNod: 16, shrug: 1, hip: 96, flx: 30, frx: 30, lx: -0.18, ly: 0.3, lz: 0.34, lh: open, rx: -0.18, ry: 0.32, rz: 0.32, rh: open },
  grief: { bend: 20, hNod: 24, hip: 30, shrug: 0.4, lx: -0.3, ly: 0.04, lz: 0.42, lh: open, lw: 20, rx: -0.3, ry: 0.0, rz: 0.4, rh: open, rw: 20 },
  temple: { bend: 14, hNod: 14, hTilt: 12, hip: 24, frz: 22, rx: -0.04, ry: 0.28, rz: 0.2, rh: open, rw: 10, lx: 0.24, ly: -0.84, lz: 0.16, lh: fist },
  cheer: { bend: -8, hNod: -8, lift: 0, lx: 0.34, ly: 0.9, lz: 0.1, lh: fist, rx: 0.34, ry: 0.9, rz: 0.1, rh: fist, flx: 44, frx: 40 },
  raise: { bend: -6, hNod: -6, twist: 10, flx: 40, frz: 20, rx: 0.12, ry: 0.93, rz: 0.2, rh: fist, lx: 0.26, ly: -0.84, lz: -0.06, lh: fist },
  // ---- kneeling, sitting, lying
  crouch: { hip: 118, bend: 26, hNod: -14, flx: 40, flz: 34, frx: 44, frz: -22, frp: 26, lx: 0.1, ly: -0.6, lz: 0.56, rx: 0.1, ry: -0.7, rz: 0.36 },
  kneel: { hip: 164, bend: 8, flx: 30, flz: 78, frx: 26, frz: -86, frp: 62, lx: 0.12, ly: -0.62, lz: 0.5, lh: fist, rx: 0.16, ry: -0.86, rz: 0.16 },
  knees: { hip: 176, bend: 12, hNod: 16, flx: 30, flz: -96, flp: 72, frx: 30, frz: -96, frp: 72, lx: 0.14, ly: -0.8, lz: 0.3, rx: 0.14, ry: -0.8, rz: 0.3 },
  chained: { hip: 176, bend: 20, hNod: 14, shrug: 0.5, flx: 32, flz: -96, flp: 72, frx: 32, frz: -96, frp: 72, lx: -0.14, ly: -0.62, lz: -0.36, rx: -0.14, ry: -0.62, rz: -0.36, lh: fist, rh: fist },
  throne: { hip: 138, pz: -46, bend: -2, flx: 42, flz: 66, frx: 46, frz: 74, lx: 0.3, ly: -0.52, lz: 0.42, lh: grip, rx: 0.3, ry: -0.52, rz: 0.42, rh: grip },
  bow: { hip: 176, bend: 62, hNod: 12, flx: 30, flz: -96, flp: 72, frx: 30, frz: -96, frp: 72, lx: 0.1, ly: -0.5, lz: 0.74, lh: flat, rx: 0.1, ry: -0.5, rz: 0.74, rh: flat },
  // ---- action
  guard: { hip: 52, bend: 10, twist: -18, hYaw: 16, flx: 28, flz: 64, frx: 34, frz: -66, frp: 14, lx: 0.02, ly: -0.26, lz: 0.62, le: 24, lh: fist, rx: 0.4, ry: -0.34, rz: 0.12, rh: grip, rp: 70 },
  windup: { hip: 44, bend: -8, twist: -38, hYaw: 34, flx: 26, flz: 74, frx: 36, frz: -60, lx: 0.02, ly: -0.12, lz: 0.68, lh: fist, rx: 0.36, ry: 0.66, rz: -0.38, re: 30, rh: grip, rp: 100 },
  slash: { hip: 74, bend: 22, twist: 40, hYaw: -26, flx: 26, flz: 118, frx: 34, frz: -96, frp: 36, lx: 0.44, ly: -0.42, lz: -0.3, lh: fist, rx: -0.42, ry: -0.34, rz: 0.72, rh: grip, rp: 20 },
  uppercut: { hip: 24, bend: -10, twist: 34, hYaw: -20, flx: 30, flz: 84, frx: 32, frz: -82, frp: 40, lx: 0.4, ly: -0.6, lz: -0.2, lh: fist, rx: 0.02, ry: 0.72, rz: 0.62, rh: grip, rp: 40 },
  thrust: { hip: 92, bend: 20, twist: 34, hYaw: -28, flx: 22, flz: 148, frx: 30, frz: -112, frp: 40, lx: 0.4, ly: -0.3, lz: -0.5, lh: fist, rx: 0.02, ry: -0.02, rz: 0.98, rh: grip, rp: 6 },
  block: { hip: 86, bend: 16, twist: 16, hNod: 6, flx: 30, flz: 72, frx: 36, frz: -88, frp: 30, lx: -0.12, ly: 0.12, lz: 0.62, le: 30, lh: fist, rx: 0.4, ry: -0.56, rz: -0.2, rh: grip, rp: 50 },
  bash: { hip: 60, bend: 18, twist: -34, hYaw: 28, flx: 24, flz: 120, frx: 30, frz: -100, frp: 38, lx: 0.02, ly: 0.02, lz: 0.94, le: 34, lh: fist, rx: 0.4, ry: -0.36, rz: -0.44, rh: grip, rp: 60 },
  stagger: { hip: 40, bend: -20, roll: -8, twist: 22, hNod: 14, flx: 40, flz: 40, fly: 40, flp: -20, frx: 40, frz: -60, lx: 0.72, ly: 0.12, lz: 0.2, lh: open, rx: 0.68, ry: 0.3, rz: -0.06, rh: open },
  leap: { lift: 60, hip: -6, bend: 16, flz: 96, fly: 90, flp: 6, frz: -120, fry: 40, frp: 56, lx: 0.5, ly: 0.32, lz: 0.5, lh: open, rx: 0.5, ry: 0.1, rz: -0.52, rh: open },
  tuck: { lift: 60, hip: 40, bend: 44, hNod: 24, flz: 58, fly: 170, frz: 50, fry: 160, lx: 0.1, ly: -0.62, lz: 0.5, lh: fist, rx: 0.1, ry: -0.62, rz: 0.5, rh: fist },
  fall: { lift: 40, bend: -16, hNod: -8, flz: 60, fly: 120, flp: 20, frz: -30, fry: 70, frp: 40, lx: 0.62, ly: 0.56, lz: 0.32, lh: open, rx: 0.6, ry: 0.66, rz: 0.14, rh: open },
  dangle: { lift: 40, bend: -4, hNod: -14, flz: 20, fly: 26, flp: 40, frz: -14, fry: 50, frp: 52, lx: 0.04, ly: 0.98, lz: 0.06, lh: grip, rx: 0.5, ry: -0.6, rz: 0.36, rh: open },
  land: { hip: 146, bend: 34, hNod: -22, flx: 52, flz: 42, frx: 48, frz: -52, frp: 40, lx: 0.24, ly: -0.72, lz: 0.62, lh: open, rx: 0.74, ry: 0.2, rz: -0.34, rh: open },
  dive: { flip: 74, bend: -14, hNod: -46, lift: 40, flz: -14, flp: 66, frz: -10, frp: 66, lx: 0.3, ly: 0.86, lz: 0.2, lh: fist, rx: 0.3, ry: 0.86, rz: 0.2, rh: fist },
  fly: { flip: 58, bend: -14, hNod: -40, lift: 40, flz: -16, flp: 66, frz: 16, fry: 30, frp: 60, lx: 0.3, ly: -0.86, lz: 0.24, rx: 0.3, ry: -0.86, rz: 0.24, wing: 1 },
  hover: { lift: 40, bend: 8, flz: -10, fly: 30, flp: 48, frz: 16, fry: 10, frp: 40, lx: 0.42, ly: -0.72, lz: 0.3, lh: open, rx: 0.42, ry: -0.72, rz: 0.3, rh: open, wing: 1 },
  carry: { lift: 40, bend: 14, hNod: 4, flz: -16, fly: 26, flp: 50, frz: 14, frp: 44, lx: -0.06, ly: -0.5, lz: 0.72, lh: grip, rx: -0.06, ry: -0.44, rz: 0.74, rh: grip, wing: 1 },
  haul: { flip: 42, bend: 4, hNod: -22, lift: 40, flz: -18, flp: 64, frz: 12, fry: 24, frp: 56, lx: -0.06, ly: -0.7, lz: 0.62, lh: grip, rx: -0.06, ry: -0.7, rz: 0.62, rh: grip, wing: 1 },
  toss: { bend: 14, twist: 34, hip: 26, flz: 74, frz: -52, frp: 30, rx: 0.06, ry: 0.44, rz: 0.86, rh: open, rw: 20, lx: 0.46, ly: -0.3, lz: -0.3, lh: open },
  catchIt: { bend: -6, hNod: -14, flx: 40, frz: -30, flz: 26, lx: 0.02, ly: 0.5, lz: 0.74, lh: open, rx: 0.02, ry: 0.56, rz: 0.72, rh: grip },
  twoHand: { hip: 40, bend: 6, twist: -30, hYaw: 24, flx: 34, flz: 60, frx: 34, frz: -52, lx: 0.0, ly: 0.05, lz: 0.6, lh: grip, rx: 0.22, ry: -0.3, rz: 0.3, rh: grip, rp: 74, two: 1, tw: 78 },
  struck: { hip: 66, bend: 20, twist: 34, hYaw: -20, flx: 30, flz: 104, frx: 34, frz: -90, frp: 34, lx: -0.2, ly: -0.2, lz: 0.82, lh: grip, rx: -0.02, ry: -0.16, rz: 0.9, rh: grip, rp: 14 },
  lifted: { lift: 40, bend: -14, hNod: -24, shrug: 0.6, flz: -8, fly: 20, flp: 58, frz: 14, fry: 44, frp: 50, lx: 0.3, ly: -0.5, lz: 0.1, lh: open, rx: -0.2, ry: 0.02, rz: 0.34, rh: open },
  lean: { pTilt: 7, px: 12, side: -7, flx: 26, frx: 26, frz: 24, fro: 30, lx: 0.24, ly: -0.7, lz: 0.2, le: 40, lh: relax, rx: 0.2, ry: -0.36, rz: 0.52, rh: open, rw: 30, hTilt: 5 },
  balance: { hip: 26, bend: 6, flx: 2, flz: 30, frx: 2, frz: -34, lx: 0.9, ly: 0.12, lz: 0.1, lh: open, rx: 0.9, ry: 0.02, rz: 0.1, rh: open },
  reach: { hip: 34, bend: 20, twist: 26, hYaw: -12, flz: -60, flp: 24, frz: 64, rx: 0.0, ry: 0.12, rz: 0.97, rh: open, lx: 0.34, ly: -0.72, lz: -0.36, lh: open },
  reachUp: { bend: -10, hNod: -22, frz: 20, flp: 16, rx: 0.1, ry: 0.96, rz: 0.22, rh: open, lx: 0.24, ly: -0.84, lz: 0.06 },
  hug: { bend: 16, hNod: 10, lx: -0.12, ly: -0.2, lz: 0.72, lh: open, rx: -0.12, ry: -0.3, rz: 0.7, rh: open },
  conduct: { bend: -6, hNod: -6, twist: 10, flx: 38, frz: 24, rx: 0.2, ry: 0.72, rz: 0.44, rh: grip, rp: 60, lx: 0.66, ly: 0.02, lz: 0.44, lh: open, lw: 16 },
  strike: { bend: 18, twist: 30, hip: 46, flz: 84, frz: -66, frp: 26, rx: -0.1, ry: -0.32, rz: 0.86, rh: grip, rp: 20, lx: 0.5, ly: 0.1, lz: -0.2, lh: open },
  cast: { twist: 16, bend: 4, hip: 14, flz: -22, frz: 40, rx: 0.02, ry: 0.12, rz: 0.94, rh: open, rw: 52, lx: 0.24, ly: -0.8, lz: -0.14, lh: fist, power: 0.9 },
  command: { bend: -4, twist: 12, frz: 26, rx: 0.24, ry: 0.2, rz: 0.78, rh: open, rw: 34, lx: 0.24, ly: -0.84, lz: 0.02, lh: fist, power: 0.8 },
  clench: { bend: 2, twist: 8, frz: 20, rx: 0.02, ry: -0.06, rz: 0.62, re: 6, rh: fist, rw: 10, lx: 0.24, ly: -0.84, lz: 0.02, lh: fist, power: 1 },
  salute: { bend: -4, rx: -0.42, ry: -0.24, rz: 0.36, rh: fist, lx: 0.2, ly: -0.92, lz: 0.02, lh: fist, flx: 24, frx: 24 },
} satisfies Record<string, PartialPose>;
export type KeyName = keyof typeof KEYS;

/** faces: only the head features, laid over any attitude */
export const FACES = {
  neutral: {}, smile: { mouthSmile: 0.7, squint: 0.2, brow: 0.15 }, grin: { mouthSmile: 1, mouthOpen: 0.25, squint: 0.45, brow: 0.3 }, smirk: { mouthSmile: 0.45, mouthSkew: 0.7, browAsym: 0.6, squint: 0.2, brow: 0.1 },
  sad: { mouthSmile: -0.6, brow: 0.35, browTilt: 0.8, eyeOpen: 0.86 }, cry: { mouthSmile: -0.7, brow: 0.3, browTilt: 1, eyeOpen: 0.76, tear: 1, squint: 0.35 }, warm: { mouthSmile: 0.42, brow: 0.2, browTilt: 0.35, eyeOpen: 0.94 },
  angry: { mouthSmile: -0.5, brow: -0.5, browTilt: -0.9, squint: 0.35 }, rage: { mouthSmile: -0.6, brow: -0.6, browTilt: -1, squint: 0.3, teeth: 1, eyeOpen: 1.12, iris: 0.86 }, stern: { mouthSmile: -0.25, brow: -0.35, browTilt: -0.55, squint: 0.25 },
  fear: { mouthSmile: -0.35, brow: 0.7, browTilt: 0.75, eyeOpen: 1.26, iris: 0.72, mouthOpen: 0.16 }, shock: { brow: 0.95, eyeOpen: 1.36, iris: 0.64, mouthOpen: 0.5, mouthRound: 0.6 }, worried: { mouthSmile: -0.3, brow: 0.3, browTilt: 0.6, eyeOpen: 1.05 },
  cold: { mouthSmile: -0.08, brow: -0.12, browTilt: -0.2, eyeOpen: 0.76 }, blank: { eyeOpen: 0.82, iris: 0.82, mouthSmile: -0.05 }, tender: { mouthSmile: 0.36, brow: 0.3, browTilt: 0.6, eyeOpen: 0.86, tear: 0.4 }, closed: { eyeOpen: 0, brow: -0.1 }, strain: { mouthSmile: -0.4, brow: -0.5, browTilt: -0.7, squint: 0.8, teeth: 1, eyeOpen: 0.7, sweat: 0.8 },
  doubt: { mouthSkew: -0.5, browAsym: 0.8, squint: 0.2, mouthSmile: -0.15 }, awe: { brow: 0.7, eyeOpen: 1.22, mouthOpen: 0.22, mouthSmile: 0.15, iris: 1.08 },
} satisfies Record<string, PartialPose>;
export type FaceName = keyof typeof FACES;
