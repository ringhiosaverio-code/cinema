import { tr } from '../core/tracks';
import type { SceneDef } from './pilot';
import { act, camPath, L, patch } from './acting';
import { FIGHT_HITS } from './stage3d';
import { paradeZ, cableY } from './vetrata3d';

const none = tr([0, 0]);
const blank = { t0: 0, who: '', text: '', rate: 1, pitch: 1, sentenceStarts: [] as number[] };
const base = { subtitles: [] as never[], dialogue: blank, flash: none };

// ======================================================================= SCENA 1 · PANORAMICA DI MOSAICA
const S1_LINES = [
  L(3.0, 'sira', 'SIRA · VOCE FUORI CAMPO', 'Prima c’era il Coro. Infinite voci, infinite canzoni.', 'sad'),
  L(9.5, 'sira', 'SIRA · VOCE FUORI CAMPO', 'Poi qualcosa ha stonato.', 'sad'),
  L(21.0, 'sira', 'SIRA · VOCE FUORI CAMPO', 'Qualcuno ha ricostruito ciò che restava. Ha chiamato il risultato pace.', 'cold'),
];
export const EP01_PANORAMICA: SceneDef = {
  ...base, id: 'ep01-panoramica', title: 'PANORAMICA DI MOSAICA', duration: 38, world: 'hall', set: 'vetrata', planetUntil: 16.5,
  char: 'sira', anchor: { x: 0, y: 0, z: 58 }, mainVis: [], ignite: 1.0,
  camera: camPath([[0, 0, 12, 0, 0.9], [16.5, 0, 12, 0, 0.9], [16.6, 4, 52, 2, 0.8], [26, 1.5, 20, 30, 0.9], [38, 0, 9, 46, 1.0]]),
  planetCam: { zoom: tr([0, 0.55], [16.5, 1.15, 'inOut']), cx: tr([0, 0.5]), cy: tr([0, 0.5], [16.5, 0.58, 'inOut']) },
  lit: tr([0, 1]), flash: tr([15.4, 0], [16.4, 0.95, 'inOut'], [18.2, 0, 'out']),
  doom: { pose: {}, wind: tr([0, 0.2]) },
  lines: S1_LINES,
  titleCard: { t0: 0.8, t1: 2.8, main: '', sub: '' },
  lowerThird: { t0: 24, t1: 31, main: 'VETRATA · ROVERETO · SABBIA ROSSA', sub: 'Un sole di bronzo che non tramonta: l’occhio della Rocca' },
  endCard: { t0: 32.5, main: 'MOSAICA', sub: 'Episodio 1 · Il Regno di Dio' },
};

// ======================================================================= SCENA 3 · LA PARATA DELL'ORDINE
const S3_LINES = [
  L(7.0, 'vesna', 'VESNA · L’INQUISITRICE', 'Le Case non si cambiano.', 'cold'),
  L(10.6, 'vesna', 'VESNA · L’INQUISITRICE', 'Le Voci non si cercano.', 'cold'),
  L(14.2, 'vesna', 'VESNA · L’INQUISITRICE', 'I morti non si chiamano.', 'cold'),
  L(26.0, 'ines', 'INES FALCO', 'Ogni giorno qualcuno si dimentica di aver avuto una vita.', 'sad'),
  L(32.2, 'nico', 'NICO · IL FUNAMBOLO', 'E poi sono tutti contenti.', 'wry'),
  L(35.6, 'ines', 'INES FALCO', 'Vuoi dire che è sbagliato?', 'tense'),
  L(38.8, 'nico', 'NICO · IL FUNAMBOLO', 'Voglio dire che non lo so. E questo è peggio.', 'sad'),
];
const NX = 5.6, IX = 8.8;
const a3 = act([{ char: 'vesna', x: -9 }, { char: 'nico', x: NX }, { char: 'ines', x: IX }], S3_LINES, 46, { });
patch(a3.nico, 'shL', [[0, 12]]); // arms relaxed while watching
export const EP01_PARATA: SceneDef = {
  ...base, id: 'ep01-parata', title: 'LA PARATA DELL’ORDINE', duration: 46, world: 'hall', set: 'vetrata', parade: true,
  char: 'vesna', anchor: { x: -9, y: 8.1, z: 58 }, base: { spread: 8 }, ignite: 1.0,
  camera: camPath([[0, 6, 24, 6, 0.8], [6, 3, 7.5, 30, 0.95], [8, -9, 9.6, 43, 1.0, 'cut'], [18.5, -8.6, 9.5, 46, 1.05], [19, 2, 3.2, 34, 0.9, 'cut'], [24.5, 5, 4.6, 40, 0.95], [25.5, 7.2, 10.0, 46, 1.0, 'cut'], [46, 7.0, 9.8, 49, 1.05]]),
  lit: tr([0, 1]),
  extras: [
    { char: 'brann', anchor: { x: 0.5, y: 1.2, z: 100 }, move: { z: tr([0, 0], [46, -2.6 * 46, 'linear']) }, base: { spread: 8, shR: 36, elR: -105, shL: 14 } },
    { char: 'nico', anchor: { x: NX, y: cableY(NX), z: 58 }, base: { spread: 8 }, pose: a3.nico },
    { char: 'ines', anchor: { x: IX, y: 8.7, z: 58 }, base: { spread: 8, float: 24 }, pose: { ...a3.ines, float: tr([0, 26]) } },
  ],
  doom: { pose: a3.vesna, wind: tr([0, 0.2]) },
  lines: S3_LINES,
  titleCard: { t0: 0.6, t1: 4.2, main: 'LA PARATA DELL’ORDINE', sub: 'Episodio 1 · scena 3' },
  lowerThird: { t0: 5.2, t1: 9.2, main: 'VIALE DELLA ROCCA', sub: 'Il Generale Brann guida i Muti: tamburi a una nota sola' },
  endCard: { t0: 41, main: 'LA DOMANDA', sub: 'È sbagliato dimenticare, se tutti sono contenti?' },
};
void paradeZ;

// ======================================================================= SCENA 4 · LA CASA DELLE ECO
const S4_LINES = [
  L(12.2, 'dorian', 'DORIAN VALEN · IL CUSTODE', 'La Cartografa è convocata. Domattina.', 'cold'),
  L(17.6, 'sira', 'SIRA VALEN', 'Dorian. Sono io.', 'sad'),
  L(21.0, 'dorian', 'DORIAN VALEN · IL CUSTODE', 'Lo so. Sei la Cartografa.', 'cold'),
  L(25.0, 'sira', 'SIRA VALEN', 'Ti ricordi come abbiamo scelto i nomi di Lio e di Nera?', 'sad'),
  L(32.4, 'dorian', 'DORIAN VALEN · IL CUSTODE', 'Non ho figli, Cartografa.', 'cold'),
];
const a4 = act([{ char: 'sira', x: -1.6 }, { char: 'dorian', x: 3.6 }], S4_LINES, 50);
patch(a4.sira, 'shL', [[2, 14], [4, 40, 'inOut'], [5, 34], [6.2, 44], [7.4, 32], [9, 42], [10.6, 16, 'inOut']]);    // drawing the lattice of Junctures
patch(a4.sira, 'elL', [[2, -12], [4, -80, 'inOut'], [9, -76], [10.6, -14, 'inOut']]);
patch(a4.sira, 'shR', [[37.2, 12, 'inOut'], [39.0, 74, 'inOut'], [40.4, 72], [43, 18, 'inOut']]);               // she touches the Resonator
patch(a4.sira, 'elR', [[37.2, -12], [39.0, -28, 'inOut'], [43, -12, 'inOut']]);
patch(a4.sira, 'headNod', [[36, 0.1], [40, 0.4, 'inOut'], [46, 0.35]]);
patch(a4.dorian, 'shR', [[40.2, 12], [41.2, 54, 'inOut'], [43.2, 56], [45, 12, 'inOut']]);                      // hand to the chest
patch(a4.dorian, 'elR', [[40.2, -12], [41.2, -118, 'inOut'], [43.2, -116], [45, -12, 'inOut']]);
export const EP01_CASA: SceneDef = {
  ...base, id: 'ep01-casa', title: 'LA CASA DELLE ECO', duration: 50, world: 'hall', set: 'stage', presets: ['lab'], ignite: 1.0,
  char: 'sira', anchor: { x: -1.6, y: 0, z: 58 }, base: { spread: 8 },
  camera: camPath([[0, -1, 2.9, 36, 0.9], [9, 0.4, 2.9, 42, 0.98], [14, 0.8, 2.9, 44, 1.0], [26, 0.6, 2.9, 46, 1.08], [38, 1.4, 2.9, 45, 1.0], [48, 3.4, 2.9, 41, 0.95]]),
  lit: tr([0, 0.75]),
  fx: tr([0, 0.08], [39.0, 0.08], [39.15, 1, 'out'], [44, 0.35, 'out'], [50, 0.12]),
  extras: [{
    char: 'dorian', anchor: { x: 3.6, y: 0, z: 58 }, base: { spread: 8 }, pose: a4.dorian,
    move: { x: tr([0, 14], [7.6, 14], [11.4, 0, 'inOut'], [34, 0], [37, 3, 'inOut'], [40.2, 4.4, 'out'], [44.6, 4.4], [47.4, 11.4, 'in']) },
    vis: [[7.4, 50]],
  }],
  doom: { pose: a4.sira, wind: tr([0, 0.2]) },
  lines: S4_LINES,
  titleCard: { t0: 0.6, t1: 4.4, main: 'LA CASA DELLE ECO', sub: 'Episodio 1 · scena 4' },
  lowerThird: { t0: 4.6, t1: 8.6, main: 'LABORATORIO SOTTERRANEO', sub: 'Sira Valen disegna il reticolo di Mosaica, di notte' },
  endCard: { t0: 45, main: 'UNA NOTA', sub: 'Il Risonatore vibra. Qualcuno, nel corridoio, la sente.' },
};

// ======================================================================= SCENA 5 · LE ARENE
const S5_LINES = [
  L(23.0, 'tobias', 'TOBIAS', 'Alla fine ti diranno che sei libero, Aldric.', 'sad'),
  L(28.2, 'aldric', 'ALDRIC VANE · IL GLADIATORE', 'Lo dicono a tutti.', 'calm'),
  L(30.9, 'tobias', 'TOBIAS', 'Ma tu sei sempre qui.', 'sad'),
  L(33.6, 'aldric', 'ALDRIC VANE · IL GLADIATORE', 'Qualcuno deve restare per ricordarlo.', 'sad'),
  L(40.0, 'vesna', 'VESNA · L’INQUISITRICE', 'Sul tuo scudo c’è un segno. Tre anelli concentrici. Cos’era?', 'cold'),
  L(47.6, 'aldric', 'ALDRIC VANE · IL GLADIATORE', 'Non lo so.', 'sad'),
  L(50.6, 'vesna', 'VESNA · L’INQUISITRICE', 'Lasciatelo in vita. Il Sovrano vuole vederlo.', 'cold'),
];
const a5 = act([{ char: 'aldric', x: 0 }, { char: 'tobias', x: -5.2 }, { char: 'vesna', x: 0 }], S5_LINES, 58);
const [h1, h2, h3] = FIGHT_HITS;
// the fight: wind-up and strike on each hit (side, side, overhead)
patch(a5.aldric, 'shR', [[1, 14], [h1 - 0.7, 95, 'inOut'], [h1 - 0.1, 110], [h1 + 0.15, 16, 'out'], [h1 + 1.2, 28, 'inOut'], [h2 - 0.7, 92, 'inOut'], [h2 - 0.1, 108], [h2 + 0.15, 14, 'out'], [h2 + 1.2, 40, 'inOut'], [h3 - 0.9, 168, 'inOut'], [h3 - 0.1, 172], [h3 + 0.18, 18, 'out'], [h3 + 2.0, 10, 'inOut']]);
patch(a5.aldric, 'elR', [[1, -12], [h1 - 0.7, -50, 'inOut'], [h1 + 0.15, -8, 'out'], [h2 - 0.7, -50, 'inOut'], [h2 + 0.15, -8, 'out'], [h3 - 0.9, -30, 'inOut'], [h3 + 0.18, -6, 'out'], [h3 + 2, -12, 'inOut']]);
patch(a5.aldric, 'shL', [[1, 30], [h1 - 1.4, 70, 'inOut'], [h1 + 1, 55], [h2 - 1.5, 80, 'inOut'], [h2 + 1.2, 40], [h3 - 1.5, 30, 'inOut'], [h3 + 2, 10, 'inOut']]);   // shield arm
patch(a5.aldric, 'elL', [[1, -60], [h1 - 1.4, -90, 'inOut'], [h2 - 1.5, -100, 'inOut'], [h3 + 2, -12, 'inOut']]);
patch(a5.aldric, 'headYaw', [[1, 0], [h1 - 0.8, 0.35, 'inOut'], [h1 + 1.5, 0], [h2 - 0.8, -0.35, 'inOut'], [h2 + 1.5, 0], [h3 - 1, 0.05, 'inOut'], [h3 + 2, 0]]);
patch(a5.aldric, 'lean', [[1, 0], [h1 - 0.4, 0.5, 'inOut'], [h1 + 0.4, -0.2], [h2 - 0.4, -0.5, 'inOut'], [h2 + 0.4, 0.2], [h3 - 0.5, -0.3, 'inOut'], [h3 + 0.5, 0.6], [h3 + 2.4, 0, 'inOut']]);
patch(a5.aldric, 'crouch', [[1, 0.1], [h1 - 0.5, 0.3, 'inOut'], [h1 + 0.5, 0.05], [h2 - 0.5, 0.3, 'inOut'], [h2 + 0.5, 0.05], [h3 - 0.5, 0.0, 'inOut'], [h3 + 0.3, 0.4, 'out'], [h3 + 2.4, 0, 'inOut']]);
patch(a5.aldric, 'brow', [[1, 0.3], [h3 + 2.5, 0.3]]);
// memory shard at the end: he closes his eyes
patch(a5.aldric, 'headNod', [[52.5, 0.1], [54.6, 0.4, 'inOut'], [57, 0.3]]);
export const EP01_ARENA: SceneDef = {
  ...base, id: 'ep01-arena', title: 'LE ARENE', duration: 58, world: 'hall', set: 'stage', presets: ['arena'], ignite: 1.0,
  char: 'aldric', anchor: { x: 0, y: 0, z: 58 }, base: { spread: 12 },
  camera: camPath([[0, 0, 24, 30, 0.8], [5.5, 0, 6, 41, 0.92], [8, 0, 2.9, 44, 0.98], [20.5, 0.4, 2.9, 46, 1.02], [22, -2.8, 2.9, 46.5, 1.02, 'cut'], [37, -1.8, 2.9, 46, 1.1], [38.5, 0, 10, 72, 1.0, 'cut'], [46.5, 0, 10.5, 74, 1.2], [47.2, 0.2, 2.9, 44, 1.15, 'cut'], [50.3, 0.2, 2.9, 45, 1.18], [50.6, 0, 10.5, 74, 1.2, 'cut'], [58, 0, 10.4, 76, 1.3], ]),
  lit: tr([0, 1]), flash: tr([53.2, 0], [53.7, 0.35, 'out'], [55.6, 0, 'out']),
  extras: [
    { char: 'tobias', anchor: { x: -5.2, y: 0, z: 57 }, base: { spread: 8 }, pose: a5.tobias },
    { char: 'vesna', anchor: { x: 0, y: 8.9, z: 89.6 }, base: { spread: 8 }, pose: a5.vesna },
  ],
  doom: { pose: a5.aldric, wind: tr([0, 0.2]) },
  lines: S5_LINES,
  titleCard: { t0: 0.6, t1: 4.6, main: 'LE ARENE', sub: 'Episodio 1 · scena 5' },
  lowerThird: { t0: 5.4, t1: 9.4, main: 'ARENA DEL SOLE ROSSO', sub: 'Aldric Vane contro le creature della Dissonanza' },
  endCard: { t0: 53, main: 'TRE ANELLI', sub: 'Un bambino che ride. Il suono di un tuono.' },
};

// ======================================================================= SCENA 6 · LA VOCE DEI CAMBIATI
const S6_LINES = [
  L(4.0, 'ruth', 'MADRE RUTH', 'Siamo ciò che la Dissonanza ha cambiato, non ciò che ha rotto.', 'warm'),
  L(12.4, 'cassian', 'CASSIAN', 'Parli di pace a un popolo in gabbia. Dimmi, Madre, quanto vale una pace con le sbarre?', 'angry'),
];
const a6 = act([{ char: 'ruth', x: 0 }, { char: 'cassian', x: 5.2 }, { char: 'bruno', x: -7.4 }, { char: 'kaa', x: -4.4 }], S6_LINES, 40);
patch(a6.kaa, 'headYaw', [[22, 0], [24, -0.4, 'inOut'], [34, -0.4]]);
patch(a6.bruno, 'headNod', [[22, 0], [25, 0.45, 'inOut'], [36, 0.5]]);
patch(a6.bruno, 'headYaw', [[22, 0], [25, 0.3, 'inOut']]);
export const EP01_CAMBIATI: SceneDef = {
  ...base, id: 'ep01-cambiati', title: 'LA VOCE DEI CAMBIATI', duration: 40, world: 'hall', set: 'stage', presets: ['confine'], ignite: 1.0,
  char: 'ruth', anchor: { x: 0, y: 1.1, z: 59 }, base: { spread: 8 },
  camera: camPath([[0, 0, 5, 28, 0.85], [9, 0, 2.9, 43, 0.95], [22, 0, 2.9, 45.5, 1.02], [30, -1.5, 2.9, 47, 1.0], [40, 0, 2.9, 52, 0.95]]),
  lit: tr([0, 0.2], [18, 0.4], [24, 1, 'inOut'], [40, 0.6]),
  extras: [
    { char: 'cassian', anchor: { x: 5.2, y: 0, z: 57 }, base: { spread: 8 }, pose: a6.cassian },
    { char: 'bruno', anchor: { x: -7.4, y: 0, z: 56 }, base: { spread: 12 }, pose: a6.bruno },
    { char: 'kaa', anchor: { x: -4.4, y: 0, z: 55.5 }, base: { spread: 8 }, pose: a6.kaa },
  ],
  doom: { pose: a6.ruth, wind: tr([0, 0.3]) },
  lines: S6_LINES,
  titleCard: { t0: 0.6, t1: 3.8, main: 'LA VOCE DEI CAMBIATI', sub: 'Episodio 1 · scena 6' },
  lowerThird: { t0: 4.0, t1: 8, main: 'IL CONFINE MUTEVOLE', sub: 'Dove i bordi di due Voci diverse si toccano' },
  endCard: { t0: 35, main: 'METÀ APPLAUDE, METÀ NO', sub: 'Una pace con le sbarre divide un popolo' },
};

// ======================================================================= SCENA 7 · GLI EROI DISPERSI
const S7_LINES = [
  L(3.4, 'dax', 'ROVERETO · UN CAVALIERE', 'Quando una spada si spezza, resta solo chi la impugna.', 'sad'),
  L(12.6, 'lume', 'SABBIA ROSSA · UNA VOCE NELLA RADIO', 'Pronto? Mi sentite? Niente. Solo sabbia.', 'sad'),
  L(22.2, 'hui', 'SABBIA ROSSA · IL MAESTRO', 'Il silenzio non è assenza. È attesa.', 'calm'),
];
const a7 = act([{ char: 'dax', x: -1.5 }, { char: 'lume', x: -9 }, { char: 'hui', x: 11 }], S7_LINES, 46);
patch(a7.hui, 'eyeOpen', [[20, 0], [30, 0]]);
patch(a7.hui, 'shL', [[20, 20], [30, 20]]); patch(a7.hui, 'shR', [[20, 20], [30, 20]]);
patch(a7.hui, 'elL', [[20, -128], [30, -128]]); patch(a7.hui, 'elR', [[20, -128], [30, -128]]);
patch(a7.hui, 'gripL', [[20, 0.9], [30, 0.9]]); patch(a7.hui, 'gripR', [[20, 0.9], [30, 0.9]]);
patch(a7.lume, 'shR', [[11.6, 12], [12.4, 62, 'inOut'], [20, 58], [20.3, 12, 'inOut']]); patch(a7.lume, 'elR', [[11.6, -12], [12.4, -150, 'inOut'], [20, -146], [20.3, -12, 'inOut']]);   // radio at the ear
export const EP01_DISPERSI: SceneDef = {
  ...base, id: 'ep01-dispersi', title: 'GLI EROI DISPERSI', duration: 46, world: 'hall', set: 'stage', presets: ['rovereto', 'deserto', 'campo'], ignite: 1.0,
  cuts: [{ t: 0, preset: 'rovereto' }, { t: 10, preset: 'deserto' }, { t: 30, preset: 'campo' }],
  char: 'dax', anchor: { x: -1.5, y: 0, z: 58 }, base: { spread: 8 }, mainVis: [[0, 10]],
  camera: camPath([[0, -1.5, 2.9, 40, 0.95], [9.9, -1.5, 2.9, 46, 1.05], [10, -9, 2.9, 42, 0.95, 'cut'], [19.9, -9, 2.9, 47, 1.05], [20, 11, 3.4, 41, 0.95, 'cut'], [29.9, 11, 3.4, 48, 1.05], [30, 0, 5, 30, 0.95, 'cut'], [46, 0, 3.4, 44, 1.0]]),
  lit: tr([0, 1]),
  extras: [
    { char: 'lume', anchor: { x: -9, y: 0, z: 58 }, base: { spread: 8 }, pose: a7.lume, vis: [[10, 20]] },
    { char: 'hui', anchor: { x: 11, y: 1.0, z: 58 }, base: { spread: 8 }, pose: a7.hui, vis: [[20, 30]] },
  ],
  doom: { pose: a7.dax, wind: tr([0, 0.4]) },
  lines: S7_LINES,
  inserts: [{ t0: 30.4, t1: 36.4, html: '<div class="paper"><small>La Voce di Vetrata · edizione della sera</small><b>IL TONANTE SCOMPARSO</b><span>Nessuno lo vede da mesi.</span></div>' }],
  titleCard: { t0: 0.6, t1: 3.4, main: 'GLI EROI DISPERSI', sub: 'Episodio 1 · scena 7' },
  lowerThird: { t0: 36.8, t1: 42.5, main: 'IL CAMPO', sub: 'Una statua spezzata, ricoperta di rampicanti' },
  endCard: { t0: 42, main: 'RAMI E PIETRA', sub: 'Chi era, nessuno lo ricorda' },
};

// ======================================================================= SCENA 9 · IL CONSIGLIO DELLE CASE
const S9_LINES = [
  L(3.6, 'maelis', 'MAELIS · REGGENTE DI ROVERETO', 'Il Sovrano è inquieto. Si vede.', 'wry'),
  L(8.2, 'vesna', 'VESNA · L’INQUISITRICE', 'Il Sovrano non è inquieto.', 'cold'),
  L(12.2, 'maelis', 'MAELIS · REGGENTE DI ROVERETO', 'Ha chiesto che l’ultima Giuntura sia chiusa entro la notte.', 'calm'),
  L(19.2, 'vesna', 'VESNA · L’INQUISITRICE', 'Allora sarà chiusa.', 'cold'),
];
const a9 = act([{ char: 'maelis', x: -2.6 }, { char: 'vesna', x: 2.6 }], S9_LINES, 32);
patch(a9.maelis, 'mouthSmile', [[21.4, 0.1], [23.4, 0.85, 'inOut'], [30, 0.8]]);
patch(a9.maelis, 'browTilt', [[21.4, 0], [23.4, -0.6, 'inOut'], [30, -0.6]]);
patch(a9.maelis, 'headTilt', [[21.4, 0], [24, 3.5, 'inOut'], [30, 3.5]]);
export const EP01_CONSIGLIO: SceneDef = {
  ...base, id: 'ep01-consiglio', title: 'IL CONSIGLIO DELLE CASE', duration: 32, world: 'hall', set: 'stage', presets: ['council'], ignite: 1.0,
  char: 'maelis', anchor: { x: -2.6, y: 0, z: 58 }, base: { spread: 8 },
  camera: camPath([[0, 2, 6, 30, 0.85], [6, 0.4, 2.9, 42, 0.98], [20, 0, 2.9, 45, 1.05], [32, 0, 2.9, 47, 1.14]]),
  lit: tr([0, 1]),
  extras: [{ char: 'vesna', anchor: { x: 2.6, y: 0, z: 58 }, base: { spread: 8 }, pose: a9.vesna }],
  doom: { pose: a9.maelis, wind: tr([0, 0.2]) },
  lines: S9_LINES,
  titleCard: { t0: 0.6, t1: 3.6, main: 'IL CONSIGLIO DELLE CASE', sub: 'Episodio 1 · scena 9' },
  lowerThird: { t0: 4, t1: 8, main: 'SALA DELLE CASE', sub: 'Ritmo, Pane, Ombra: tre bandiere e un solo padrone' },
  endCard: { t0: 27, main: 'DUE PADRONI', sub: 'Chi vende informazioni non ha mai un solo signore' },
};
