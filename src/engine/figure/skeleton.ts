import { clamp, TAU } from '../core/math';
import { lp } from '../character/pen';
import type { CharacterDef, ToonSpec } from '../character/schema';
import type { Pose } from './pose';
import { add, at, bend, cross, Frame, ID, len, mad, mix3, mulS, norm, RAD, rotate, sub, turn, V3 } from './space';

/** body measures of a character in rig units (feet at 0, a standard adult 700 tall) */
export interface Dims { hipY: number; waistY: number; chestY: number; shY: number; sw: number; cw: number; ww: number; hw: number; A: number; LW: number; ua: number; fa: number; ul: number; ll: number; nw: number; hs: number }
export function dims(def: CharacterDef, S: ToonSpec): Dims {
  const P = def.proportions, fem = !!S.fem, kid = !!S.kid, big = P.sw > 80, hipY = kid ? 292 : fem ? 356 : big ? 342 : 350, shY = kid ? 508 : fem ? 542 : big ? 556 : 548, arm = kid ? 0.84 : fem ? 0.97 : big ? 1.08 : 1;
  return { hipY, shY, waistY: lp(hipY, shY, kid ? 0.3 : 0.36), chestY: lp(hipY, shY, 0.72), sw: P.sw * (fem ? 0.9 : big ? 1.14 : 1.05) * (kid ? 0.92 : 1), cw: P.cw * (fem ? 0.84 : big ? 1.06 : 0.98), ww: P.ww * (fem ? 0.76 : big ? 1.06 : 0.92), hw: P.hw * (fem ? 1.02 : 0.93), A: P.arm * (fem ? 0.8 : big ? 1.08 : 1) * (kid ? 0.98 : 1), LW: P.leg * (fem ? 0.9 : big ? 1.18 : 1) * (kid ? 1.05 : 1), ua: 104 * arm, fa: 94 * arm, ul: (hipY - 14) * 0.515, ll: (hipY - 14) * 0.5, nw: kid ? 11 : fem ? 12.5 : big ? 25 : 18, hs: kid ? 0.98 : fem ? 1.02 : big ? 1.44 : 1.22 };
}
export interface Arm { s: number; sh: V3; el: V3; wr: V3; fd: V3; hd: V3; shape: number }
export interface Bones { loco: number; sway: number; ph: number; pel: V3; P: Frame; W: Frame; K: Frame; H: Frame; waist: V3; neck: V3; head: V3; up: number; root: { c: V3; F: Frame } | null; arms: Arm[] }

/** direction of an object held in a hand: rp = angle from the forearm, 90 = across it, upwards */
export const shaft = (fd: V3, K: Frame, rp: number): V3 => { let k = cross(fd, K.x); k = len(k) < 0.15 ? sub(K.y, mulS(fd, fd[0] * K.y[0] + fd[1] * K.y[1] + fd[2] * K.y[2])) : k; return norm(add(mulS(fd, Math.cos(rp * RAD)), mulS(norm(k), Math.sin(rp * RAD)))); };
/** pelvis, spine, head and arms for a pose. steady = without the bounce of the steps (for the camera) */
export function bones(pose: Pose, B: Dims, S: ToonSpec, breath = 0, steady = false): Bones {
  const loco = clamp(Math.max(pose.walk, pose.run)), run = pose.run, ph = pose.phase / TAU, kid = !!S.kid;
  const bobW = -Math.cos(ph * 2 * TAU - 0.6) * 5, bobR = Math.max(0, Math.sin(ph * 2 * TAU - 1.9)) * 26 - 12, bob = steady ? 0 : loco * lp(bobW, bobR, run);
  const pel: V3 = [pose.px, B.hipY - pose.hip * (1 - loco * 0.5) + pose.lift + bob, pose.pz], sway = steady ? 0 : Math.sin(ph * TAU) * loco;
  const P = turn(ID, pose.pYaw + sway * lp(6, 14, run), pose.bend * 0.2 + run * 5, pose.pTilt + sway * 2.5);
  const W = turn(P, pose.twist * 0.4 - sway * lp(5, 14, run), pose.bend * 0.4 + run * 6, pose.side * 0.4 - pose.pTilt * 0.7), K = turn(W, pose.twist * 0.6 - sway * lp(5, 12, run), pose.bend * 0.4 + run * 4, pose.side * 0.6 - pose.pTilt * 0.4);
  const waist = at(pel, P, 0, B.waistY - B.hipY, 0), Y = (y: number) => y - B.waistY, up = pose.shrug * 13 + breath * 0.9;
  const neck = at(waist, K, 0, Y(B.shY + 16), -1), H = turn(K, pose.hYaw, pose.hNod - pose.bend * 0.35 - run * 8, pose.hTilt - pose.side * 0.4), hk = S.hk;
  const head = at(at(neck, K, 0, kid ? 4 : 10, 2), H, 0, 58 * hk - (kid ? 6 : 3), 6 * hk), root = pose.flip || pose.roll || pose.turn ? { c: pel, F: turn(ID, pose.turn, pose.flip, pose.roll) } : null;
  let grip: { p: V3; A: V3 } | null = null;
  const arms = [-1, 1].map(s => {
    const l = s > 0, x = l ? pose.lx : pose.rx, y = l ? pose.ly : pose.ry, z = l ? pose.lz : pose.rz, sw = -sway * s, reach = B.ua + B.fa;
    const runT: V3 = [0.12 - 0.05 * sw, -0.42 + 0.14 * sw * sw + 0.12 * Math.max(0, sw), 0.06 + 0.44 * sw], wk: V3 = [x, y + 0.05 * Math.abs(sw), z + 0.3 * sw], tgt = mix3([x, y, z], mix3(wk, runT, clamp(run)), (l ? pose.lh : pose.rh) >= 2 && !run ? 0.25 * loco : loco);
    const lift = clamp((tgt[1] + 0.25) / 1.1) * 17, fw = clamp(tgt[2]) * 9;
    const sh = at(waist, K, s * (B.sw - 12 * B.A) * (1 - clamp(-tgt[0]) * 0.12), Y(B.shY - 9) + up + lift, -3 + fw);
    let T0 = at(sh, K, s * tgt[0] * reach, tgt[1] * reach, tgt[2] * reach); if (l && pose.two > 0 && grip) T0 = mix3(T0, mad(grip.p, grip.A, pose.tw), clamp(pose.two)); const dir = norm(sub(T0, sh));
    let pole = at([0, 0, 0], K, s * (0.55 + 0.25 * clamp(tgt[1])), -0.75, -0.75); const e = (l ? pose.le : pose.re); if (e) pole = rotate(pole, dir, s * e * RAD * -1);
    const b = bend(sh, T0, B.ua, B.fa, pole), fd = norm(sub(b.end, b.mid)); let hd = fd; const w = l ? pose.lw : pose.rw;
    if (w) { let ax = cross(fd, add(K.y, mulS(K.z, -0.35))); ax = len(ax) < 0.05 ? K.x : norm(ax); hd = rotate(fd, ax, w * RAD); }
    if (!l) grip = { p: mad(b.end, hd, 0), A: shaft(fd, K, pose.rp) };
    return { s, sh, el: b.mid, wr: b.end, fd, hd, shape: l ? pose.lh : pose.rh };
  }).reverse();
  return { loco, sway, ph, pel, P, W, K, H, waist, neck, head, up, root, arms };
}
/** a point of the figure after the whole-figure rotation */
export const rooted = (b: Bones, v: V3): V3 => b.root ? at(b.root.c, b.root.F, v[0] - b.root.c[0], v[1] - b.root.c[1], v[2] - b.root.c[2]) : v;
/** centre of the grip of a hand */
export const palm = (b: Bones, B: Dims, i: 0 | 1): V3 => rooted(b, mad(b.arms[i].wr, b.arms[i].hd, 15 * B.hs));
