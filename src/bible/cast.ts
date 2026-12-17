import type { CharacterBible, CharId, PersonLook, MotionStyle } from './types';

interface Spec {
  id: CharId; name: string; alias: string; role: string; tagline: string;
  skin: string; hair: string; outfit: string; trim: string; accent: string; boot?: string; eyes: string;
  look: PersonLook; style: MotionStyle; height: number; build: 'slim' | 'avg' | 'big' | 'kid'; pitch: number;
  features: string[]; costume: string[]; summary: string; blink?: number;
}
const sh = (hex: string, k: number) => {
  const n = parseInt(hex.slice(1), 16); const ch = (v: number) => Math.max(0, Math.min(255, Math.round(k < 0 ? v * (1 + k) : v + (255 - v) * k)));
  return '#' + [(n >> 16) & 255, (n >> 8) & 255, n & 255].map(v => ch(v).toString(16).padStart(2, '0')).join('');
};
const PR = {
  slim: { sw: 62, cw: 54, ww: 40, hw: 44, headRx: 34, headRy: 42, arm: 0.95, leg: 1 },
  avg: { sw: 68, cw: 60, ww: 44, hw: 46, headRx: 35, headRy: 43, arm: 1.05, leg: 1.05 },
  big: { sw: 84, cw: 78, ww: 54, hw: 52, headRx: 38, headRy: 45, arm: 1.4, leg: 1.2 },
  kid: { sw: 50, cw: 44, ww: 36, hw: 38, headRx: 36, headRy: 40, arm: 0.8, leg: 0.8 },
};
function mk(s: Spec): CharacterBible {
  const hairDark = sh(s.hair, -0.45);
  return {
    id: s.id, name: s.name, alias: s.alias, role: s.role, tagline: s.tagline,
    colors: {
      skin: s.skin, skinShadow: sh(s.skin, -0.45), skinLight: sh(s.skin, 0.3), hair: s.hair, hairDark,
      outfit: s.outfit, outfitDark: sh(s.outfit, -0.5), trim: s.trim, accent: s.accent, boot: s.boot ?? sh(s.outfit, -0.6),
    },
    swatches: [{ key: 'skin', label: 'Pelle' }, { key: 'hair', label: 'Capelli' }, { key: 'outfit', label: 'Abito' }, { key: 'trim', label: 'Rifiniture' }, { key: 'accent', label: 'Accento' }, { key: 'boot', label: 'Stivali' }],
    eyes: { color: s.eyes, note: 'Occhi ' + s.eyes },
    proportions: { heightCm: s.height, heads: s.build === 'kid' ? 6 : 7.3, ...PR[s.build] },
    physical: [`Altezza ${s.height} cm`, s.build === 'big' ? 'Corporatura massiccia' : s.build === 'slim' ? 'Corporatura snella' : s.build === 'kid' ? 'Bambino/a' : 'Corporatura media'],
    features: s.features, accessories: [], costume: s.costume,
    motion: { style: s.style, summary: s.summary, breathRate: 0.28, breathAmp: 1, blinkEvery: s.blink ?? 4.5, tempo: 1 },
    voice: { pitch: s.pitch, rate: 1, note: '' },
    look: s.look,
  };
}
const L = (o: Partial<PersonLook> & Pick<PersonLook, 'hair' | 'outfit'>): PersonLook => ({ mark: 'none', ...o });

const SPECS: Spec[] = [
  { id: 'sira', name: 'Sira Valen', alias: 'La Cartografa · Armonista', role: 'Protagonista', tagline: 'Chi ricorda, ascolta.', skin: '#c98e68', hair: '#4a3427', outfit: '#4f8a6c', trim: '#c27a45', accent: '#ffd479', eyes: 'castani caldi', look: L({ hair: 'bun', outfit: 'coat', mark: 'ring' }), style: 'solemn', height: 172, build: 'slim', pitch: 1.1, features: ['Chignon scuro', 'Cappotto verde salvia con rifiniture di rame', 'Anello d\'oro sul petto: il suo Risonatore'], costume: ['Cappotto lungo', 'Stivali da viaggio'], summary: 'Movimenti precisi e attenti, gesti da direttore d\'orchestra.' },
  { id: 'dorian', name: 'Dorian Valen', alias: 'Il Custode del Trono', role: 'Marito di Sira, guardia del Sovrano', tagline: 'Non ho moglie, Cartografa.', skin: '#b8825a', hair: '#2a2420', outfit: '#6b4a2c', trim: '#c9a35a', accent: '#6e63e0', eyes: 'grigi spenti', look: L({ hair: 'short', outfit: 'armor', cape: true, mark: 'ring', beard: true }), style: 'solemn', height: 185, build: 'avg', pitch: 0.85, features: ['Armatura bronzo scuro', 'Mantello indaco', 'Barba corta'], costume: ['Armatura da custode', 'Mantello indaco'], summary: 'Rigido come una statua; si scioglie quando ricorda.' },
  { id: 'aldric', name: 'Aldric Vane', alias: 'Il Gladiatore', role: 'Soldato senza memoria, guida la rivolta', tagline: 'Ricordate chi avete perso.', skin: '#c58b62', hair: '#6a5a4a', outfit: '#5c6572', trim: '#d9d9de', accent: '#c4392f', eyes: 'azzurri', look: L({ hair: 'crop', outfit: 'armor', shield: true, mark: 'ring', scar: true }), style: 'powerful', height: 188, build: 'big', pitch: 0.75, features: ['Scudo rotondo con tre anelli concentrici', 'Cicatrici sul volto', 'Armatura grigio acciaio con dettagli rossi'], costume: ['Armatura da gladiatore'], summary: 'Pesante, solido, ogni passo è una decisione.' },
  { id: 'naia', name: 'Naia', alias: 'L\'Accordatrice', role: 'Prigioniera nel Diapason', tagline: 'Mi dispiace per tutti.', skin: '#d8b79a', hair: '#cfcfd6', outfit: '#8a8f9c', trim: '#b9c4e8', accent: '#9fc8ff', eyes: 'celesti', look: L({ hair: 'long', outfit: 'robe', mark: 'wave', glow: true }), style: 'solemn', height: 158, build: 'slim', pitch: 1.2, features: ['Veste grigio perla', 'Lunghi capelli argento', 'Mani luminose'], costume: ['Veste lunga'], summary: 'Lenta e leggera, come chi ascolta un suono lontano.' },
  { id: 'vesna', name: 'Vesna', alias: 'L\'Inquisitrice', role: 'Braccio destro del Sovrano', tagline: 'La memoria si addormenta. È più umano.', skin: '#d4a07c', hair: '#1c1822', outfit: '#3a2a52', trim: '#b79cdf', accent: '#d36bff', eyes: 'viola', look: L({ hair: 'bun', outfit: 'coat', mark: 'wave', glow: true }), style: 'solemn', height: 176, build: 'slim', pitch: 0.95, features: ['Cappotto viola scuro', 'Mani che emettono note viola'], costume: ['Cappotto d\'inquisitrice'], summary: 'Controllata e affilata, nessun gesto superfluo.' },
  { id: 'brann', name: 'Generale Brann', alias: 'Comandante dell\'esercito', role: 'Leale al Sovrano', tagline: 'L\'ordine è una forma di misericordia.', skin: '#a8734f', hair: '#7a7a82', outfit: '#3d4048', trim: '#9aa0ad', accent: '#d9a23a', eyes: 'castani', look: L({ hair: 'crop', outfit: 'armor', cape: true, beard: true, scar: true }), style: 'mechanical', height: 192, build: 'big', pitch: 0.7, features: ['Armatura nera', 'Mantello', 'Barba grigia'], costume: ['Armatura da generale'], summary: 'Disciplinato e quadrato.' },
  { id: 'maelis', name: 'Maelis', alias: 'Reggente di Rovereto', role: 'Opportunista', tagline: 'Sto sempre dalla parte di chi vince.', skin: '#e0b896', hair: '#a5522a', outfit: '#7a1f38', trim: '#e6c06a', accent: '#e6c06a', eyes: 'verdi', look: L({ hair: 'long', outfit: 'robe', mark: 'star' }), style: 'solemn', height: 170, build: 'slim', pitch: 1.1, features: ['Veste borgogna', 'Capelli ramati'], costume: ['Abito di corte'], summary: 'Elegante e scivolosa.' },
  { id: 'ines', name: 'Ines Falco', alias: 'La Pilota', role: 'Resistenza', tagline: 'Non c\'è nessun posto dove non si possa arrivare.', skin: '#b17a52', hair: '#2a1d16', outfit: '#d9742a', trim: '#8f95a0', accent: '#ffd9a0', eyes: 'marroni', look: L({ hair: 'braid', outfit: 'suit', wings: true }), style: 'agile', height: 168, build: 'slim', pitch: 1.1, features: ['Ali meccaniche', 'Tuta arancione', 'Treccia scura'], costume: ['Tuta da volo'], summary: 'Scattante, sempre in tensione, pronta a staccarsi da terra.' },
  { id: 'bruno', name: 'Bruno', alias: 'Cambiato', role: 'Resistenza, fratello di Kaa', tagline: 'Non sono un mostro. Sono grande.', skin: '#6aa07a', hair: '#2d3b30', outfit: '#46604c', trim: '#c6d6a0', accent: '#d8ff7a', eyes: 'gialli', look: L({ hair: 'bald', outfit: 'tunic', mark: 'none' }), style: 'powerful', height: 220, build: 'big', pitch: 0.6, features: ['Pelle verde', 'Mole enorme'], costume: ['Tunica robusta'], summary: 'Lento e gentile, potentissimo.' },
  { id: 'kaa', name: 'Kaa', alias: 'Cambiata', role: 'Resistenza, sorella di Bruno', tagline: 'Se corri, ti prendo.', skin: '#8cc08a', hair: '#e6d24a', outfit: '#3f6a52', trim: '#f2e27a', accent: '#f2e27a', eyes: 'gialli', look: L({ hair: 'mohawk', outfit: 'suit' }), style: 'agile', height: 165, build: 'slim', pitch: 1.2, features: ['Pelle verde chiaro', 'Cresta gialla'], costume: ['Tuta da corsa'], summary: 'Velocissima e tagliente.' },
  { id: 'ruth', name: 'Madre Ruth', alias: 'Guida dei Cambiati', role: 'Pacifista', tagline: 'La pace non è debolezza.', skin: '#cfd8e6', hair: '#f2f4fa', outfit: '#cdd6ea', trim: '#8fa6d8', accent: '#bcd4ff', eyes: 'azzurri', look: L({ hair: 'long', outfit: 'robe', mark: 'wave', glow: true }), style: 'solemn', height: 160, build: 'slim', pitch: 1.15, features: ['Pelle traslucida', 'Capelli bianchi', 'Veste perla'], costume: ['Veste lunga'], summary: 'Calma, quasi sospesa.' },
  { id: 'cassian', name: 'Cassian', alias: 'Capo militante dei Cambiati', role: 'Resistenza', tagline: 'Quanto vale una pace con le sbarre?', skin: '#a8b6c8', hair: '#1c2433', outfit: '#243a60', trim: '#7fb4ff', accent: '#7fd4ff', eyes: 'azzurri', look: L({ hair: 'short', outfit: 'armor', crystalArm: true, mark: 'bolt' }), style: 'agile', height: 182, build: 'avg', pitch: 0.95, features: ['Braccio destro di cristallo', 'Armatura blu notte'], costume: ['Armatura leggera'], summary: 'Nervoso e teso, sempre sul punto di scattare.' },
  { id: 'hui', name: 'Maestro Hui', alias: 'Il Maestro', role: 'Combattente silenzioso', tagline: 'La fiducia è un debito che si paga a rate.', skin: '#c9a077', hair: '#e8e8ea', outfit: '#e6dcc4', trim: '#a87a3a', accent: '#a87a3a', eyes: 'neri', look: L({ hair: 'bald', outfit: 'robe', beard: true }), style: 'solemn', height: 172, build: 'avg', pitch: 0.8, features: ['Veste ocra e bianca', 'Barba bianca'], costume: ['Veste da maestro'], summary: 'Economico, equilibrato, immobile quando serve.' },
  { id: 'lume', name: 'Sorella Lume', alias: 'La Guaritrice', role: 'Ex monaca di Rovereto', tagline: 'Io prego con le mani.', skin: '#e2c0a2', hair: '#5a3d2a', outfit: '#efe8dc', trim: '#e6c06a', accent: '#ffe9a8', eyes: 'castani', look: L({ hair: 'bun', outfit: 'robe', glow: true, mark: 'ring' }), style: 'solemn', height: 166, build: 'slim', pitch: 1.15, features: ['Veste bianca e oro', 'Mani di luce'], costume: ['Tonaca'], summary: 'Gentile e sicura.' },
  { id: 'dax', name: 'Dax', alias: 'Il Ladro', role: 'Resistenza', tagline: 'C\'è sempre una porta sul retro.', skin: '#c08a64', hair: '#b83a2a', outfit: '#7a2b2b', trim: '#d9d9de', accent: '#ffd34a', eyes: 'verdi', look: L({ hair: 'mohawk', outfit: 'coat', mark: 'star' }), style: 'agile', height: 178, build: 'avg', pitch: 1, features: ['Cappotto rosso scuro', 'Cresta rossa'], costume: ['Cappotto da ladro'], summary: 'Irrequieto e teatrale.' },
  { id: 'tobias', name: 'Tobias', alias: 'Il ragazzino delle Arene', role: 'Amico di Aldric', tagline: 'Alla fine ti diranno che sei libero.', skin: '#c58b62', hair: '#7a4e2a', outfit: '#7a6a4a', trim: '#c9b27a', accent: '#c9b27a', eyes: 'nocciola', look: L({ hair: 'short', outfit: 'tunic' }), style: 'agile', height: 145, build: 'kid', pitch: 1.5, features: ['12 anni', 'Tunica sabbia'], costume: ['Tunica'], summary: 'Veloce e curioso.' },
  { id: 'lio', name: 'Lio', alias: 'Figlio di Sira e Dorian', role: '9 anni', tagline: 'Non sono scemo, mamma.', skin: '#c28a62', hair: '#3a2a1f', outfit: '#5f8aa8', trim: '#d9c9a0', accent: '#ffd479', eyes: 'castani', look: L({ hair: 'short', outfit: 'tunic' }), style: 'agile', height: 130, build: 'kid', pitch: 1.5, features: ['9 anni', 'Maglia azzurra'], costume: ['Maglia'], summary: 'Serio, attento.' },
  { id: 'nera', name: 'Nera', alias: 'Figlia di Sira e Dorian', role: '5 anni', tagline: 'Quella canzone che fa addormentare le formiche!', skin: '#c28a62', hair: '#3a2a1f', outfit: '#b86a8a', trim: '#f2d9a0', accent: '#ffd479', eyes: 'castani', look: L({ hair: 'braid', outfit: 'tunic' }), style: 'agile', height: 108, build: 'kid', pitch: 1.7, features: ['5 anni', 'Treccia'], costume: ['Vestitino'], summary: 'Saltellante.' },
];
export const CAST_BIBLE: Record<string, CharacterBible> = Object.fromEntries(SPECS.map(s => [s.id, mk(s)]));
