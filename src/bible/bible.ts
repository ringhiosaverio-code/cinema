import type { CharacterBible } from './types';
import { CAST_BIBLE } from './cast';

/**
 * CHARACTER BIBLE – single source of truth.
 * Every rig, sheet, gallery card and scene reads from here.
 * Cinque personaggi ORIGINALI, costruiti sugli stessi archetipi narrativi
 * (sovrano, genio tecnologico, dio del tuono, acrobata, entità cosmica).
 */
export const DEFAULT_BIBLE: Record<string, CharacterBible> = {
  ...CAST_BIBLE,
  valdrek: {
    id: 'valdrek', name: 'Re Cenere', alias: 'L\'Imperatore Cavo · Sovrano del Mondo Fratturato',
    role: 'Archetipo: il Sovrano / Antagonista', tagline: 'Un trono costruito sulle ceneri di tutti i mondi.',
    colors: {
      cloak: '#4a42d0', cloakDark: '#0f1038', cloakLining: '#1a1550', collar: '#3a33ae',
      tunic: '#24242f', armor: '#4a5675', armorDark: '#151821', armorLight: '#a3b0cc',
      gold: '#b9894a', mask: '#e0b366', maskDark: '#5a4124', eyeGlow: '#6ff2e6',
      leather: '#14121a', sigil: '#e0b068', energy: '#3ff0dc',
    },
    swatches: [
      { key: 'cloak', label: 'Mantello indaco' }, { key: 'collar', label: 'Colletto a ventaglio' },
      { key: 'armor', label: 'Acciaio brunito' }, { key: 'mask', label: 'Maschera in bronzo' },
      { key: 'gold', label: 'Rifiniture bronzo antico' }, { key: 'eyeGlow', label: 'Bagliore degli occhi' },
      { key: 'energy', label: 'Energia arcana' }, { key: 'leather', label: 'Cuoio nero' },
    ],
    eyes: { color: '#6ff2e6', note: 'Fessure orizzontali, bagliore turchese freddo che si intensifica quando si adira.' },
    proportions: { heightCm: 203, heads: 8, sw: 72, cw: 64, ww: 42, hw: 44, headRx: 35, headRy: 44, arm: 1.05, leg: 1 },
    physical: ['Alto 203 cm, postura eretta e rigida', 'Spalle ampie, torso severo e squadrato', 'Mani guantate e controllate, mai nervose', 'Il volto non è mai visibile: la maschera è il volto'],
    features: ['Maschera in bronzo con corona a tre punte', 'Fessure oculari orizzontali con bagliore turchese', 'Alto colletto a ventaglio dietro il capo', 'Spallacci asimmetrici (sinistro massiccio, con punte)', 'Sigillo esagonale sul petto'],
    accessories: ['Mantello indaco con fodera scura', 'Cintura di cuoio con fibbia circolare', 'Guanti-gauntlet brunito', 'Tabarda carbone con bordo bronzo'],
    costume: ['Armatura in acciaio brunito', 'Tunica carbone sotto le placche', 'Mantello a ricaduta ampia, orlo logoro', 'Schinieri con ginocchiere bronzee'],
    motion: { style: 'solemn', summary: 'Controllato, solenne. Ogni gesto è una decisione; nulla è frettoloso.', breathRate: 0.16, breathAmp: 0.5, blinkEvery: 0, tempo: 0.55 },
    voice: { pitch: 0.55, rate: 0.78, note: 'Voce grave, lenta, dizione scandita.' },
  },
  halcyon: {
    id: 'halcyon', name: 'Corazza', alias: 'Unità Prisma · Esoscheletro sperimentale',
    role: 'Archetipo: il Genio tecnologico', tagline: 'Se il mondo si piega, si ricalibra.',
    colors: {
      shell: '#e6ecf5', shellDark: '#7c889d', shellLight: '#ffffff', cobalt: '#2b5cff', cobaltDark: '#08195e', cobaltLight: '#6a92ff',
      amber: '#ffb228', glow: '#ffe2a8', core: '#ffc765', metalDark: '#12141b', joint: '#252a37', repulsor: '#ffd890',
    },
    swatches: [
      { key: 'shell', label: 'Guscio perla' }, { key: 'shellDark', label: 'Ombra guscio' },
      { key: 'cobalt', label: 'Pannelli cobalto' }, { key: 'cobaltDark', label: 'Cobalto profondo' },
      { key: 'amber', label: 'Ambra' }, { key: 'core', label: 'Nucleo triangolare' },
      { key: 'joint', label: 'Giunti' }, { key: 'metalDark', label: 'Sottostruttura' },
    ],
    eyes: { color: '#ffe2a8', note: 'Visiera a banda ambra, due semi-segmenti indipendenti che si inclinano per esprimere emozione.' },
    proportions: { heightCm: 186, heads: 7.6, sw: 64, cw: 58, ww: 40, hw: 42, headRx: 31, headRy: 40, arm: 1, leg: 1 },
    physical: ['Alto 186 cm in armatura', 'Silhouette atletica, vita stretta', 'Armatura segmentata con pannelli sovrapposti', 'Postura aperta, leggermente teatrale'],
    features: ['Elmo ovale con visiera a banda ambra', 'Nucleo triangolare luminoso al centro del petto', 'Pannelli cobalto su guscio perla', 'Emettitori a disco sui palmi', 'Antenna dorsale a lama sull\'elmo'],
    accessories: ['Nucleo pulsante', 'Emettitori palmari', 'Giunti articolati a vista', 'Antenna a lama'],
    costume: ['Guscio perla con riflessi freddi', 'Placche cobalto su avambracci, cosce e visiera', 'Sottotuta scuro nei giunti', 'Stivali con propulsori'],
    motion: { style: 'mechanical', summary: 'Movimenti a velocità costante, arresti netti, micro-assestamenti, interfacce che pulsano.', breathRate: 0.0, breathAmp: 0.0, blinkEvery: 0, tempo: 1.1 },
    voice: { pitch: 1.0, rate: 1.05, note: 'Voce brillante, ironica, rapida.' },
  },
  brontar: {
    id: 'brontar', name: 'Tuonante', alias: 'Il Tonante · Campione delle Tempeste',
    role: 'Archetipo: il Dio guerriero', tagline: 'Il tuono non chiede il permesso.',
    colors: {
      skin: '#cc8a5a', skinShadow: '#6f3f24', skinLight: '#e9b088', hair: '#dfe6ef', hairDark: '#8793a8',
      beard: '#cfd7e2', cape: '#2d5be0', capeDark: '#0a1a48', armor: '#8c6c3a', armorDark: '#2c2217',
      armorLight: '#e5c780', leather: '#2f2118', gold: '#f0bf4c', suit: '#1b1e28', lightning: '#ffe27a', paint: '#e8f0ff',
    },
    swatches: [
      { key: 'skin', label: 'Pelle bronzea' }, { key: 'hair', label: 'Capelli argento' },
      { key: 'cape', label: 'Mantello blu tempesta' }, { key: 'armor', label: 'Armatura bronzo' },
      { key: 'suit', label: 'Sottoveste notte' }, { key: 'gold', label: 'Borchie oro' },
      { key: 'lightning', label: 'Fulmine ambra' }, { key: 'paint', label: 'Pittura di guerra' },
    ],
    eyes: { color: '#58b6ee', note: 'Occhi azzurro elettrico, si accendono di bianco quando evoca la tempesta.' },
    proportions: { heightCm: 199, heads: 7.8, sw: 78, cw: 72, ww: 46, hw: 46, headRx: 36, headRy: 44, arm: 1.3, leg: 1.15 },
    physical: ['Alto 199 cm, massiccio', 'Spalle larghissime, torace a botte', 'Braccia molto grosse', 'Mascella forte, barba curata'],
    features: ['Lunghi capelli argento con due trecce frontali', 'Barba piena argentea', 'Tre strisce di pittura di guerra sotto l\'occhio', 'Occhi azzurro elettrico', 'Disco di bronzo con borchie sul petto'],
    accessories: ['Mantello blu fissato da fermagli rotondi', 'Bracciali di bronzo incisi', 'Cintura larga con borchie', 'Paraspalle con rune'],
    costume: ['Corazza bronzo su sottoveste notte', 'Bracciali e schinieri', 'Mantello ampio', 'Stivali di cuoio rinforzati'],
    motion: { style: 'powerful', summary: 'Movimenti ampi e pesanti; spalle e petto guidano il gesto; capelli e mantello inerziali.', breathRate: 0.3, breathAmp: 1.2, blinkEvery: 4.5, tempo: 0.85 },
    voice: { pitch: 0.7, rate: 0.9, note: 'Voce piena e tonante.' },
  },
  filo: {
    id: 'filo', name: 'Funambolo', alias: 'Il Funambolo · Acrobata della rete',
    role: 'Archetipo: l\'Eroe acrobata', tagline: 'Qualunque mondo cada, lui trova dove aggrapparsi.',
    colors: {
      suit: '#12131a', suitLight: '#2f3445', suitDark: '#050509', emerald: '#12d98f', emeraldDark: '#054d37', emeraldLight: '#70f5c0',
      lens: '#ffd35c', lensRim: '#06070b', thread: '#8ff7cf', boot: '#0c5b42', band: '#8c97ad',
    },
    swatches: [
      { key: 'suit', label: 'Tuta nera' }, { key: 'suitLight', label: 'Riflessi tuta' },
      { key: 'emerald', label: 'Smeraldo' }, { key: 'emeraldDark', label: 'Smeraldo ombra' },
      { key: 'thread', label: 'Funambolo luminoso' }, { key: 'lens', label: 'Lenti ambra' },
      { key: 'boot', label: 'Stivali' }, { key: 'band', label: 'Polsiere' },
    ],
    eyes: { color: '#ffd35c', note: 'Lenti tonde ambra con bordo nero: si stringono, si allargano, si inclinano per esprimere emozioni.' },
    proportions: { heightCm: 177, heads: 7.9, sw: 56, cw: 50, ww: 34, hw: 37, headRx: 30, headRy: 38, arm: 0.85, leg: 0.95 },
    physical: ['Alto 177 cm, atletico e snello', 'Fisico da ginnasta: spalle larghe, vita stretta', 'Baricentro basso, posture a molla', 'Mani lunghe e agili'],
    features: ['Maschera integrale con lenti tonde ambra', 'Reticolo di fili smeraldo sulla tuta nera', 'Emblema a nodo infinito sul petto', 'Stivali smeraldo con risvolto nero', 'Polsiere lanciafili argento'],
    accessories: ['Polsiere lanciafili', 'Cintura sottile', 'Guanti smeraldo'],
    costume: ['Tuta aderente nera e smeraldo', 'Reticolo luminoso in rilievo', 'Nessuna pelle visibile'],
    motion: { style: 'agile', summary: 'Rapidi, elastici, rimbalzanti; testa sempre in micro-movimento, baricentro basso.', breathRate: 0.55, breathAmp: 1.0, blinkEvery: 0, tempo: 1.7 },
    voice: { pitch: 1.35, rate: 1.2, note: 'Voce giovane, veloce, ironica.' },
  },
  ilyara: {
    id: 'ilyara', name: 'Onnisciente', alias: 'La Testimone · Entità cosmica',
    role: 'Archetipo: l\'Entità onnipotente', tagline: 'Osserva i mondi come un bambino osserva un formicaio.',
    colors: {
      skin: '#fff0d8', skinShadow: '#d99238', skinLight: '#ffffff', energy: '#ffc45c', energyDeep: '#7a3b08',
      energyHot: '#fffbea', nebulaA: '#1f62d8', nebulaB: '#ff7c3e', nebulaC: '#2ae3cc', eyeGlow: '#ffffff',
      robe: '#0f2250', robeLight: '#4da3ff', void: '#030612',
    },
    swatches: [
      { key: 'skin', label: 'Epidermide di luce' }, { key: 'energy', label: 'Energia dorata' },
      { key: 'energyHot', label: 'Nucleo luminoso' }, { key: 'nebulaB', label: 'Nebulosa arancio' },
      { key: 'nebulaC', label: 'Nebulosa turchese' }, { key: 'robe', label: 'Veste cosmica' },
      { key: 'eyeGlow', label: 'Occhi' }, { key: 'void', label: 'Vuoto' },
    ],
    eyes: { color: '#ffffff', note: 'Occhi senza pupilla, bianco incandescente.' },
    proportions: { heightCm: 210, heads: 8.4, sw: 60, cw: 52, ww: 36, hw: 38, headRx: 33, headRy: 46, arm: 0.9, leg: 0.9 },
    physical: ['Altezza apparente variabile (~210 cm)', 'Corpo longilineo e perfetto, privo di peli', 'Pelle luminescente con venature dorate', 'Fluttua: i piedi non toccano mai il suolo'],
    features: ['Cranio calvo, privo di sopracciglia', 'Occhi bianchi senza pupilla', 'Alone di raggi dorati dietro la testa', 'Veste di nebulosa che fluisce anche senza vento', 'Fluttuazione costante'],
    accessories: ['Anelli di energia orbitanti', 'Particelle stellari', 'Nessun oggetto fisico'],
    costume: ['Tunica di nebulosa blu-arancio', 'Cintura di luce', 'Piedi scoperti, luminosi'],
    motion: { style: 'fluid', summary: 'Fluido e innaturale: scivola, ondeggia, non rispetta pesi né inerzie.', breathRate: 0.2, breathAmp: 0.6, blinkEvery: 0, tempo: 0.8 },
    voice: { pitch: 0.9, rate: 0.85, note: 'Voce calma, eterea, a due toni.' },
  },
};
