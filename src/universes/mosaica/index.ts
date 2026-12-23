import type { Episode, Universe } from '../types';
import { CAST } from './characters/index';
import { PLACES, WORDS } from './places';
import { WORLDS } from './sets/index';

const scripts = import.meta.glob<string>('./scripts/ep*.md', { query: '?raw', import: 'default' });
const script = (n: number) => scripts[`./scripts/ep${String(n).padStart(2, '0')}.md`];
const A = ['Atto I — Il mondo del Sovrano', 'Atto II — La ribellione', 'Atto III — La caduta del Sovrano', 'Atto IV — L’ultima scelta'];
const ep = (number: number, act: number, title: string, synopsis: string, scenes: Episode['scenes'] = []): Episode => ({ id: `ep${String(number).padStart(2, '0')}`, number, act: A[act - 1], title, synopsis, scenes, script: script(number) });

export const EPISODES: Episode[] = [
  ep(1, 1, 'Il Regno di Dio', 'In un mondo cucito con i pezzi di altri mondi è vietato ricordare chi si è perso. Un ladro ruba un diapason e dentro ci sente la risata di un bambino.', [
    { id: 'ep01-tetti', title: 'Sui tetti', place: 'Vetrata', length: 48.7, text: 'Nico ha rubato un diapason. Dentro c’è la voce di un bambino: il ricordo di qualcuno.' },
    { id: 'ep01-piazza', title: 'La piazza', place: 'Vetrata', length: 38.7, text: 'Una donna urla il nome del marito. Vesna, l’Inquisitrice, glielo toglie davanti a tutti.' },
    { id: 'ep01-arena', title: 'L’arena', place: 'Arena del Sole Rosso', length: 31.8, text: 'Aldric non sa chi era, ma si butta davanti a un ragazzo. Il ricordo rubato è il suo.' },
    { id: 'ep01-casa', title: 'La Casa delle Eco', place: 'Laboratorio di Sira', length: 56.5, text: 'Sira scopre chi ruba i ricordi. Suo marito viene ad arrestarla e per tre secondi la riconosce.' },
    { id: 'ep01-trono', title: 'La sala del trono', place: 'La Rocca', length: 53.3, text: 'Re Cenere mostra il suo potere e detta la condizione: chiudere l’ultima Giuntura, o i figli la dimenticheranno.' },
    { id: 'ep01-nota', title: 'La nota', place: 'La Giuntura', length: 54, text: 'A mezzanotte Sira suona. Per tre secondi tutto il mondo ricorda. Anche il Sovrano.' },
  ]),
  ep(2, 1, 'Il Volto del Fato', 'Il passato di Orvald a Kethra, il regime delle Case, i figli di Sira come ostaggi. Qualcosa di estraneo sfiora il cielo.'),
  ep(3, 1, 'L’Uomo nella Navicella', 'Corazza cade nel Nuovo Mondo senza ricordi e riconosce il volto sulla statua. Re Cenere ordina di catturarlo vivo.'),
  ep(4, 2, 'I Ricordi Perduti', 'Sira scopre nell’Archivio le 4.309 Voci silenziate. Aldric ricorda Jem, Pia e Brontar e si ribella nell’arena.'),
  ep(5, 2, 'La Ribellione', 'Rivolta di migliaia di prigionieri, nasce la Resistenza. Dorian non riconosce Sira.'),
  ep(6, 2, 'Due Volti, un Destino', 'Corazza e Orvald, stesso volto, vite opposte: il confronto centrale sulla perdita.'),
  ep(7, 2, 'Il Segreto di Mosaica', 'Naia, l’Accordatrice, regge il mondo dal Diapason. La Resistenza si divide. Lio ritrova il padre.'),
  ep(8, 3, 'L’Assalto alla Rocca', 'Tre fronti di battaglia, Dorian ricorda. Sira raggiunge il trono.'),
  ep(9, 3, 'Il Potere dei Cantori', 'Orvald tenta di assorbire tutto il Bordone e perde il controllo. Mosaica si frantuma.'),
  ep(10, 4, 'La Caduta del Sovrano', 'Naia affida il Bordone a Sira. Orvald torna uomo e accetta, per la prima volta, di non controllare tutto.'),
  ep(11, 4, 'La Ricostruzione', 'Sira ricostruisce ciò che può e scrive nel Muro dei Nomi ciò che non può. Aldric ritrova Pia ma non Jem.'),
  ep(12, 4, 'Un Nuovo Mosaico', 'Epilogo, e una scena dopo i titoli con i Cantori.'),
];

export const MOSAICA: Universe = {
  id: 'mosaica', name: 'Mosaica', tagline: 'Un mondo cucito con i pezzi di altri mondi.',
  premise: 'C’erano infiniti mondi, poi si sono spezzati l’uno contro l’altro. Un uomo, Re Cenere, ha cucito insieme i frammenti rimasti e lo ha chiamato Mosaica. Ma perché regga ha tolto a tutti il ricordo di ciò che hanno perso. Sira, che disegna le mappe di quel mondo, è una delle poche persone che ricordano ancora.',
  rights: { origin: 'original', note: 'Personaggi, storia, disegni, musica e voci sono nati con questo progetto.' },
  characters: CAST, groups: ['La famiglia Valen', 'La resistenza', 'I combattenti', 'L’uomo di Aelin', 'I Cambiati', 'Il potere', 'La stanza segreta', 'Il segreto di Mosaica', 'I ricordi', 'Il popolo', 'Le creature'],
  worlds: WORLDS, places: PLACES, words: WORDS, episodes: EPISODES,
  direct: async id => (await import('./episodes/ep01/index')).direct(id),
};
