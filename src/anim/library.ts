import type { CharId } from '../bible/types';
import type { PartialPose } from '../rig/pose';

export interface Named { id: string; label: string; pose: PartialPose }

/** 8 facial expressions (face parameters only). Each character reads them through its own face rig. */
export const EXPRESSIONS: Named[] = [
  { id: 'neutral', label: 'Neutra', pose: {} },
  { id: 'stern', label: 'Severa', pose: { brow: -0.35, browTilt: -0.45, squint: 0.2 } },
  { id: 'anger', label: 'Furia', pose: { brow: -0.6, browTilt: -1, squint: 0.55, mouthOpen: 0.25, mouthSmile: -0.7, power: 0.35 } },
  { id: 'smirk', label: 'Sorriso beffardo', pose: { mouthSmile: 0.85, browTilt: -0.15, brow: 0.25, headTilt: 4, squint: 0.25 } },
  { id: 'surprise', label: 'Sorpresa', pose: { brow: 1, mouthOpen: 0.75, mouthRound: 0.85, browTilt: 0.2, eyeOpen: 1 } },
  { id: 'sad', label: 'Tristezza', pose: { brow: -0.15, browTilt: 0.9, mouthSmile: -0.85, eyeOpen: 0.72, headNod: 0.45 } },
  { id: 'determined', label: 'Determinazione', pose: { brow: -0.25, browTilt: -0.65, squint: 0.3, mouthSmile: -0.2, headNod: 0.15 } },
  { id: 'contempt', label: 'Disprezzo', pose: { mouthSkew: 0.9, mouthSmile: 0.3, browAsym: 0.9, brow: -0.1, squint: 0.35, headTilt: -3, headNod: 0.1 } },
  { id: 'fear', label: 'Paura', pose: { brow: 0.9, browTilt: 0.9, mouthOpen: 0.4, mouthSmile: -0.5, eyeOpen: 1, headNod: 0.2, lookX: 0.6 } },
  { id: 'joy', label: 'Gioia', pose: { mouthSmile: 1, mouthOpen: 0.3, brow: 0.35, squint: 0.5, headTilt: 3 } },
  { id: 'suspicious', label: 'Sospetto', pose: { browAsym: 1, squint: 0.4, mouthSkew: -0.4, browTilt: -0.3, lookX: -0.5, headYaw: 0.1 } },
  { id: 'shout', label: 'Grido', pose: { mouthOpen: 1, brow: -0.45, browTilt: -0.85, squint: 0.45, power: 0.8 } },
];

const STAND: PartialPose = {};
const GENERIC_POSES: Named[] = [
  { id: 'stand', label: 'Attesa', pose: STAND },
  { id: 'hips', label: 'Mani sui fianchi', pose: { shL: 40, elL: -100, shR: 40, elR: -100, gripL: 0.8, gripR: 0.8, spread: 22 } },
  { id: 'point', label: 'Indica', pose: { shR: 92, elR: 6, gripR: 0.1, shL: 10, elL: -25, torsoTilt: -2, headYaw: -0.25, spread: 20 } },
  { id: 'guard', label: 'Guardia', pose: { crouch: 0.3, spread: 44, shL: 38, elL: -125, shR: 38, elR: -125, gripL: 1, gripR: 1, torsoTilt: 3, headNod: 0.2 } },
  { id: 'triumph', label: 'Trionfo', pose: { shL: 150, elL: 10, shR: 150, elR: 10, gripL: 1, gripR: 1, headNod: -0.5, spread: 26, mouthOpen: 0.6, power: 0.6 } },
  { id: 'strike', label: 'Colpo', pose: { crouch: 0.35, spread: 56, torsoTilt: -5, shR: 100, elR: -8, gripR: 1, shL: 30, elL: -120, gripL: 1, headYaw: 0.35, lean: 6, headNod: 0.2 } },
];
const SPECIAL: Partial<Record<CharId, Named[]>> = {
  valdrek: [
    { id: 'decree', label: 'Decreto', pose: { shR: 78, elR: -40, gripR: 0.1, shL: 6, elL: -30, headNod: -0.15, power: 0.5, spread: 14 } },
    { id: 'throne', label: 'Sul trono', pose: { sit: 1, shL: 24, elL: -40, shR: 24, elR: -40, gripL: 0.7, gripR: 0.7, spread: 8 } },
  ],
  halcyon: [
    { id: 'blast', label: 'Raggio repulsore', pose: { shR: 96, elR: 0, gripR: 0.1, power: 0.9, crouch: 0.15, spread: 30, torsoTilt: -3, headYaw: -0.3, shL: 30, elL: -60 } },
    { id: 'flight', label: 'Volo', pose: { float: 90, shL: 28, shR: 28, elL: -8, elR: -8, spread: 6, power: 0.5, torsoTilt: 0 } },
  ],
  brontar: [
    { id: 'summon', label: 'Evoca la tempesta', pose: { shL: 135, elL: 20, shR: 135, elR: 20, gripL: 1, gripR: 1, headNod: -0.7, power: 1, spread: 30, mouthOpen: 0.7, brow: -0.5, browTilt: -0.9 } },
    { id: 'slam', label: 'Colpo a terra', pose: { crouch: 0.4, spread: 52, shL: 50, elL: -20, shR: 50, elR: -20, gripL: 1, gripR: 1, torsoTilt: 4, headNod: 0.5, power: 0.6 } },
  ],
  filo: [
    { id: 'crouch', label: 'Accucciato', pose: { crouch: 0.68, spread: 38, shL: 52, elL: -35, shR: 52, elR: -35, gripL: 0.9, gripR: 0.9, headNod: -0.3, torsoTilt: -4, lean: -6 } },
    { id: 'swing', label: 'Lancia il filo', pose: { float: 40, shR: 150, elR: 0, gripR: 0.1, power: 1, shL: 62, elL: -40, torsoTilt: 6, spread: 36, headYaw: 0.4, lean: 10 } },
  ],
  ilyara: [
    { id: 'ascend', label: 'Ascensione', pose: { float: 90, shL: 108, elL: 8, shR: 108, elR: 8, power: 1, headNod: -0.4, gripL: 0, gripR: 0 } },
    { id: 'watch', label: 'Osserva', pose: { float: 52, shL: 20, elL: -50, shR: 20, elR: -50, headTilt: -5, headNod: 0.1, power: 0.2 } },
  ],
};
const DEFAULT_SPECIAL: Named[] = [
  { id: 'plead', label: 'Appello', pose: { shL: 70, elL: -50, shR: 70, elR: -50, gripL: 0.2, gripR: 0.2, headNod: -0.1, brow: 0.2 } },
  { id: 'brace', label: 'Si prepara', pose: { crouch: 0.2, spread: 36, shL: 40, elL: -110, shR: 40, elR: -110, gripL: 1, gripR: 1, headNod: 0.15 } },
];
/** 8 dynamic poses per character: 6 shared + 2 signature. */
export function posesFor(id: CharId): Named[] { return [...GENERIC_POSES.slice(0, 6), ...(SPECIAL[id] ?? DEFAULT_SPECIAL)]; }
export function expressionById(id: string) { return EXPRESSIONS.find(e => e.id === id) ?? EXPRESSIONS[0]; }
export function poseById(c: CharId, id: string) { return posesFor(c).find(p => p.id === id) ?? posesFor(c)[0]; }
