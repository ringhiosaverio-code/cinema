import { tr } from '../core/tracks';
import { camPath } from './acting';
import type { SceneDef } from './pilot';

const T0 = 7.5;
/** EP.1 · scena 10 – LA STANZA SEGRETA (versione sul podio del trono). Re Cenere parla alle ricostruzioni di Ilse e Anselm. */
export const EP01_SECRET: SceneDef = {
  id: 'ep01-stanza', title: 'LA STANZA SEGRETA', duration: 34, world: 'hall',
  char: 'valdrek', anchor: { x: 0, y: 1.2, z: 59 }, base: { spread: 8 }, ignite: 2.0, dEnd: T0 + 15,
  camera: camPath([[0, 1.4, 3.6, 42, 0.95], [6.9, 0.2, 3.6, 46, 0.98], [7.2, 0, 3.85, 53.2, 1.3, 'cut'], [10.3, 0, 3.9, 53.7, 1.3], [10.5, -3.1, 3.75, 53.8, 1.3, 'cut'], [12.8, -3.1, 3.8, 54.2, 1.3], [13.0, 3.0, 2.95, 53.9, 1.3, 'cut'], [16.4, 3.0, 3.0, 54.4, 1.3], [16.6, 0, 3.95, 53.8, 1.3, 'cut'], [21.5, 0, 4.0, 54.8, 1.3], [21.9, 0, 3.4, 47, 1, 'cut'], [34, 0, 4.2, 38, 0.95]]),
  lit: tr([0, 0.85], [34, 0.8]),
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
