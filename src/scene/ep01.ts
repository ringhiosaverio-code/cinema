import { tr } from '../core/tracks';
import type { SceneDef } from './pilot';

const T0 = 7.5;
/** EP.1 · scena 10 – LA STANZA SEGRETA (versione sul podio del trono). Re Cenere parla alle ricostruzioni di Ilse e Anselm. */
export const EP01_SECRET: SceneDef = {
  id: 'ep01-stanza', title: 'LA STANZA SEGRETA', duration: 34, world: 'hall',
  char: 'valdrek', anchor: { x: 0, y: 1.2, z: 59 }, base: { spread: 8 }, ignite: 2.0, dEnd: T0 + 15,
  camera: {
    x: tr([0, 1.4], [14, -0.4, 'inOut'], [34, 0.2, 'inOut']),
    y: tr([0, 3.0], [14, 2.9, 'inOut'], [34, 2.85]),
    z: tr([0, 43], [14, 46.5, 'inOut'], [34, 49, 'inOut']),
    f: tr([0, 0.95], [34, 1.05]),
    tilt: tr([0, 0]), roll: tr([0, 0.1], [14, -0.1], [34, 0]),
  },
  lit: tr([0, 0.28], [34, 0.34]),
  flash: tr([0, 0]),
  extras: [
    { char: 'ilse', anchor: { x: -3.2, y: 1.2, z: 59 }, base: { spread: 8, shL: 8, shR: 8 } },
    { char: 'anselm', anchor: { x: 3.0, y: 1.2, z: 59 }, base: { spread: 8, shL: 20, elL: -70, gripL: 0.8, headNod: 0.25 } },
  ],
  doom: {
    wind: tr([0, 0.05]),
    pose: {
      eyeOpen: tr([0, 1]),
      power: tr([0, 0.15], [20, 0.3], [34, 0.1]),
      headNod: tr([0, 0.2], [T0, 0.25], [T0 + 9, 0.1, 'inOut'], [T0 + 14, 0.38, 'inOut'], [34, 0.3]),
      headYaw: tr([0, 0.3], [T0 + 3, -0.25, 'inOut'], [T0 + 7, 0.28, 'inOut'], [T0 + 12, 0, 'inOut']),
      brow: tr([0, 0.15], [T0 + 12, 0.45, 'inOut']),
      browTilt: tr([0, 0.4], [T0 + 12, 0.9, 'inOut']),
      torsoTilt: tr([0, 0], [T0 + 12, 2.5, 'inOut']),
      shR: tr([0, 8], [T0 + 8, 8], [T0 + 10, 40, 'inOut'], [T0 + 13, 14, 'inOut']),
      elR: tr([0, -10], [T0 + 10, -60, 'inOut'], [T0 + 13, -25, 'inOut']),
      shL: tr([0, 8]), elL: tr([0, -10]),
    },
  },
  dialogue: {
    t0: T0, who: 'RE CENERE', rate: 0.82, pitch: 0.55,
    text: 'Oggi la città di vetro ha cantato. Ti sarebbe piaciuto, Ilse. Anselm, ho riparato il tuo aquilone. Perché non parlate?',
    sentenceStarts: [0, 38, 59, 91],
  },
  subtitles: [],
  titleCard: { t0: 0.5, t1: 4.5, main: 'LA STANZA SEGRETA', sub: 'Episodio 1 · scena 10' },
  lowerThird: { t0: 5, t1: 7.3, main: 'ROCCA CENERE', sub: 'Il solo luogo in cui il Sovrano si toglie la maschera' },
  endCard: { t0: 29, main: 'IL REGNO DI DIO', sub: 'Fine episodio 1' },
};
