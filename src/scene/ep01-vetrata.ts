import { tr } from '../core/tracks';
import type { SceneDef } from './pilot';

/** EP.1 · scena 2 – IL MERCATO DI VETRATA. Il Funambolo (Nico) sul cavo del tram, Ines Falco lo intercetta in volo. */
const CX = -1.4;            // Nico's x on the cable (cableY(CX) ≈ 8.0)
export const EP01_VETRATA: SceneDef = {
  id: 'ep01-vetrata', title: 'IL MERCATO DI VETRATA', duration: 38, world: 'hall', set: 'vetrata',
  char: 'nico', anchor: { x: CX, y: 8.0, z: 58 }, base: { spread: 8 }, ignite: 1.0,
  camera: {
    // 1 crane down over the market → 2 settle on the cable → 3 two-shot, slow push
    x: tr([0, 6], [7, 1.5, 'inOut'], [11, 0.4, 'inOut'], [38, 0.6, 'inOut']),
    y: tr([0, 26], [7, 11, 'inOut'], [11, 9.2, 'inOut'], [38, 9.0, 'inOut']),
    z: tr([0, 10], [7, 38, 'inOut'], [11, 44.5, 'inOut'], [38, 48, 'inOut']),
    f: tr([0, 0.78], [7, 0.95, 'inOut'], [38, 1.02]),
    tilt: tr([0, 0.1], [7, 0.02, 'inOut'], [38, 0]), roll: tr([0, 0.3], [11, 0, 'inOut'], [38, -0.1]),
  },
  lit: tr([0, 0.9], [38, 1]),
  flash: tr([0, 0]),
  extras: [{
    char: 'ines', anchor: { x: 2.4, y: 8.9, z: 58 },
    move: { x: tr([0, 16], [9.4, 16], [12.6, 0, 'out']), y: tr([0, 5], [9.4, 5], [12.6, 0, 'out']) },
    base: { spread: 8, float: 26, shL: 12, shR: 12, headYaw: 0.15 },
    pose: {
      float: tr([0, 30], [12.6, 22, 'out'], [38, 24]),
      headYaw: tr([0, 0.1], [13, 0.22], [18, -0.25, 'inOut'], [26.5, 0.25, 'inOut']),
      brow: tr([13, 0.1], [14, 0.5, 'out'], [22, 0.4], [26, -0.1, 'inOut']),
      browTilt: tr([13, 0.2], [14, 0.6, 'out'], [26, 0.2]),
      shL: tr([0, 30], [12.2, 34], [13.3, 62, 'out'], [16, 58], [21, 24, 'inOut'], [38, 14]),   // grabs Nico by the collar
      elL: tr([0, -30], [13.3, -28], [16, -34], [21, -52, 'inOut'], [38, -10]),
      shR: tr([0, 36], [12.6, 14, 'out'], [21, 12], [24, 56, 'inOut'], [26.4, 52], [28, 14, 'inOut']),   // hand on hip → gesture
      elR: tr([0, -36], [24, -20], [26, -88, 'inOut'], [28, -14, 'inOut']),
      mouthSmile: tr([0, 0], [25, -0.2], [30, 0.25, 'inOut']),
    },
  }],
  doom: {
    wind: tr([0, 0.15]),
    pose: {
      // balance on the cable: arms out, small constant wobble, then caught by the collar
      shL: tr([0, 62], [3, 76, 'inOut'], [6, 58, 'inOut'], [9, 84, 'inOut'], [12.4, 70], [13.4, 30, 'out'], [18, 20, 'inOut'], [24, 10, 'inOut'], [38, 10]),
      shR: tr([0, 66], [3, 54, 'inOut'], [6, 80, 'inOut'], [9, 70, 'inOut'], [12.4, 78], [13.4, 70], [17.5, 62, 'inOut'], [22.5, 36, 'inOut'], [24, 66, 'inOut'], [27, 24, 'inOut'], [38, 12]),   // sack of apples held up
      elL: tr([0, -12], [9, -8], [13.4, -30, 'out'], [18, -25]), elR: tr([0, -14], [9, -10], [17.5, -52], [24, -30], [27, -70, 'inOut'], [29, -12]),
      lean: tr([0, 0.5], [2, -0.6, 'inOut'], [4, 0.7, 'inOut'], [6, -0.5, 'inOut'], [8, 0.6, 'inOut'], [10, -0.7, 'inOut'], [12, 0.2, 'inOut'], [13.4, -0.8, 'out'], [16, 0, 'inOut']),
      torsoTilt: tr([0, 0], [10, 0], [13.4, -1.6, 'out'], [17, 0, 'inOut'], [26, 1.4, 'inOut']),
      crouch: tr([0, 0], [12.4, 0.1], [13.6, 0.35, 'out'], [18, 0.15, 'inOut']),
      headYaw: tr([0, -0.3], [5, 0.25, 'inOut'], [9, -0.15, 'inOut'], [13.6, -0.35, 'out'], [19, 0.35, 'inOut'], [24, -0.3, 'inOut'], [30, 0.2, 'inOut']),
      headTilt: tr([0, 0], [9, -2], [13.6, 2, 'out'], [24, -2.5, 'inOut'], [30, 1.5]),
      brow: tr([0, 0.1], [9, 0.55, 'out'], [13.6, 0.8, 'out'], [18, 0.4], [26, 0.6, 'inOut'], [30, 0.15]),
      browTilt: tr([0, 0.1], [9, 0.5], [18, 0.3], [24, 0.7, 'inOut'], [30, 0.1]),
      mouthSmile: tr([0, 0.4], [9, 0.1], [13.6, -0.2], [18, 0.4, 'inOut'], [24, 0.55, 'inOut'], [30, 0.4]),
      eyeOpen: tr([0, 1]),
    },
  },
  lines: [
    { t0: 9.0, char: 'nico', who: 'NICO · IL FUNAMBOLO', rate: 0.95, pitch: 1.05, f0: 108, text: 'Scusate! Io non esisto, sono un’illusione ottica!' },
    { t0: 15.2, char: 'ines', who: 'INES FALCO', rate: 0.95, pitch: 1.25, f0: 150, kind: 'f', text: 'Sei pazzo? Oggi c’è la Parata.' },
    { t0: 19.3, char: 'nico', who: 'NICO · IL FUNAMBOLO', rate: 0.95, pitch: 1.05, f0: 108, text: 'Le mele erano in saldo.' },
    { t0: 22.4, char: 'ines', who: 'INES FALCO', rate: 0.95, pitch: 1.25, f0: 150, kind: 'f', text: 'Non c’erano mele in saldo.' },
    { t0: 26.0, char: 'nico', who: 'NICO · IL FUNAMBOLO', rate: 0.95, pitch: 1.05, f0: 108, text: 'Questo è un dettaglio.' },
  ],
  dialogue: { t0: 9.0, who: 'NICO', text: '', rate: 0.95, pitch: 1.05, sentenceStarts: [] },
  subtitles: [],
  titleCard: { t0: 0.6, t1: 5, main: 'IL MERCATO DI VETRATA', sub: 'Episodio 1 · scena 2' },
  lowerThird: { t0: 5.2, t1: 8.8, main: 'VETRATA', sub: 'La città di vetro: qui il Sovrano ricorda a tutti di essere ricordati' },
  endCard: { t0: 33, main: 'IL FUNAMBOLO · INES FALCO', sub: 'Due ricercati sopra la folla' },
};
