import { Animator } from '../anim/animator';
import { expressionById, poseById } from '../anim/library';
import { idleLayer } from '../anim/idle';
import { getBible } from '../bible/store';
import type { CharId } from '../bible/types';
import { createRig } from '../characters';
import { addPose, makePose, PartialPose } from '../rig/pose';
import type { Rig } from '../rig/rig';

export type Box = [number, number, number, number];
export const FULL: Box = [0, 0, 400, 800];
const FB: Record<string, Box> = {
  valdrek: [138, 14, 124, 160], halcyon: [146, 6, 108, 164], brontar: [140, 36, 120, 150], filo: [146, 52, 108, 118], ilyara: [132, 4, 136, 160],
};
const PB: Record<string, Box> = {
  valdrek: [84, 6, 232, 236], halcyon: [96, 0, 208, 240], brontar: [88, 24, 224, 226], filo: [100, 38, 200, 190], ilyara: [76, 0, 248, 250],
};
export const FACE_BOX = new Proxy(FB, { get: (t, k: string) => t[k] ?? [146, 20, 108, 140] }) as Record<CharId, Box>;
export const PORTRAIT_BOX = new Proxy(PB, { get: (t, k: string) => t[k] ?? [92, 10, 216, 236] }) as Record<CharId, Box>;
export const COSTUME_BOX: Box = [96, 168, 208, 270];

export function setBox(rig: Rig, b: Box) {
  rig.svg.setAttribute('viewBox', b.join(' '));
  rig.svg.style.aspectRatio = `${b[2]} / ${b[3]}`;
  rig.svg.style.overflow = 'hidden'; rig.svg.style.width = '100%'; rig.svg.style.height = 'auto'; rig.svg.style.display = 'block';
}

/** Static (single frame) render of a character with the given pose/expression ids. */
export function staticRig(id: CharId, opts: { pose?: string; expr?: string; extra?: PartialPose; box?: Box; t?: number; yaw?: number; speak?: number } = {}): Rig {
  const rig = createRig(id);
  const style = getBible(id).motion.style;
  const base = makePose(poseById(id, opts.pose ?? 'stand').pose, expressionById(opts.expr ?? 'neutral').pose, opts.extra);
  if (style === 'fluid' && !(opts.pose && poseById(id, opts.pose).pose.float !== undefined) && opts.extra?.float === undefined) base.float = 55;
  if (opts.yaw !== undefined) { base.headYaw = opts.yaw; base.bodyYaw = opts.yaw; }
  const t = opts.t ?? 1.3;
  const p = addPose(base, style === 'solemn' || style === 'powerful' ? idleLayer(style, t, 0.0) : {});
  rig.render(p, t);
  setBox(rig, opts.box ?? FULL);
  return rig;
}

/** Live animated character (idle + signature + expression). Returns controls. */
export function liveRig(host: HTMLElement, id: CharId, box: Box = FULL) {
  const rig = createRig(id);
  setBox(rig, box);
  host.innerHTML = ''; host.appendChild(rig.svg);
  const an = new Animator(rig, id);
  return { rig, an };
}
