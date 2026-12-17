import { PILOT, SceneDef } from '../scene/pilot';
import { EP01_SECRET } from '../scene/ep01';
import { EP01_VETRATA } from '../scene/ep01-vetrata';
import { EP01_PANORAMICA, EP01_PARATA, EP01_CASA, EP01_ARENA, EP01_CAMBIATI, EP01_DISPERSI, EP01_CONSIGLIO } from '../scene/ep01-scenes';

export interface Scene { def: SceneDef; cast: string[]; shots: { t: number; name: string }[]; logline: string }
export interface Episode { id: string; number: number; title: string; synopsis: string; scenes: Scene[] }

/**
 * EPISODE REGISTRY – the reusable system for the full series.
 * A scene is a plain `SceneDef` (camera / light / pose tracks + dialogue). To add one:
 *   1. write a new SceneDef next to `scene/pilot.ts` (characters are pulled from the Character Bible by id),
 *   2. register it here. The player, audio score hooks, subtitles and chapters work for every scene.
 */
export const EPISODES: Episode[] = [
  {
    id: 'ep01', number: 1, title: 'Frammenti',
    synopsis: 'Il mondo è stato ricucito dalle ceneri di molti universi. Chi lo governa non ha mai spiegato come.',
    scenes: [{
      def: EP01_PANORAMICA, cast: ['sira'],
      logline: 'Dall’orbita, il pianeta cucito dai frammenti di mille universi; poi la discesa su Vetrata. Sira racconta in voce fuori campo come il Coro si è spezzato.',
      shots: [{ t: 0, name: 'Il pianeta cucito' }, { t: 16.5, name: 'Discesa su Vetrata' }, { t: 26, name: 'Verso il mercato' }],
    }, {
      def: EP01_VETRATA, cast: ['nico', 'ines'],
      logline: 'Sul mercato di Vetrata, un acrobata con un sacco di mele rubate sfugge a una guardia muta e viene intercettato in volo da Ines Falco.',
      shots: [{ t: 0, name: 'Gru sul mercato' }, { t: 7, name: 'Il cavo del tram' }, { t: 13, name: 'Ines lo afferra' }, { t: 26, name: 'Il dettaglio' }],
    }, {
      def: EP01_PARATA, cast: ['vesna','brann','nico','ines'],
      logline: 'Il Generale Brann guida la parata dei Muti; Vesna legge il Decalogo dal balcone. Sul cavo, Nico e Ines guardano la gente dimenticare.',
      shots: [{ t: 0, name: 'Gru sul viale' }, { t: 8, name: 'Vesna al balcone' }, { t: 19, name: 'Il passaggio dei Muti' }, { t: 25.5, name: 'Nico e Ines sul cavo' }],
    }, {
      def: EP01_CASA, cast: ['sira','dorian'],
      logline: 'Nel laboratorio sotterraneo Dorian, spento, convoca Sira e non riconosce più i propri figli. Il Risonatore vibra, e lui si porta la mano al petto.',
      shots: [{ t: 0, name: 'Il laboratorio' }, { t: 7.4, name: 'Entra Dorian' }, { t: 25, name: 'I nomi dei figli' }, { t: 39, name: 'Il Risonatore' }],
    }, {
      def: EP01_ARENA, cast: ['aldric','tobias','vesna'],
      logline: 'Nell’Arena del Sole Rosso Aldric abbatte tre creature di vetro; Tobias gli porta l’acqua. Vesna nota i tre anelli sul suo scudo.',
      shots: [{ t: 0, name: 'Panoramica dell’arena' }, { t: 8, name: 'Primo colpo' }, { t: 16.6, name: 'L’ultima creatura' }, { t: 22, name: 'Aldric e Tobias' }, { t: 38.5, name: 'Il palco' }, { t: 53, name: 'La scheggia di memoria' }],
    }, {
      def: EP01_CAMBIATI, cast: ['ruth','cassian','bruno','kaa'],
      logline: 'Madre Ruth parla ai Cambiati; Cassian le risponde con rabbia. L’assemblea si divide, mentre sullo sfondo la Giuntura brilla.',
      shots: [{ t: 0, name: 'Il Confine' }, { t: 4, name: 'Madre Ruth' }, { t: 12.4, name: 'Cassian' }, { t: 22, name: 'La folla si divide' }],
    }, {
      def: EP01_DISPERSI, cast: ['dax','lume','hui'],
      logline: 'Montaggio: un cavaliere tra le rovine di Rovereto, una voce nella radio in mezzo alla sabbia, un Maestro in una pagoda; un giornale annuncia la scomparsa del Tonante.',
      shots: [{ t: 0, name: 'Rovereto' }, { t: 10, name: 'Sabbia Rossa' }, { t: 20, name: 'La pagoda' }, { t: 30, name: 'Il giornale' }, { t: 36, name: 'Il campo' }],
    }, {
      def: PILOT, cast: ['valdrek'],
      logline: 'Nella sala del trono di Mosaica, il Sovrano si risveglia e rivolge agli eroi sconfitti un discorso solenne.',
      shots: [
        { t: 0, name: 'Panoramica della sala' }, { t: 5, name: 'Avanzata verso il trono' }, { t: 11.5, name: 'Primo piano sulla maschera' },
        { t: 15.5, name: 'Il Sovrano alza il capo' }, { t: 18.7, name: 'La sala si illumina' }, { t: 20, name: 'Reveal: la vastità del regno' },
        { t: 25.7, name: 'Il discorso' }, { t: 38.6, name: 'Panoramica del pianeta' },
      ],
    }, {
      def: EP01_CONSIGLIO, cast: ['maelis','vesna'],
      logline: 'Nella Sala delle Case, Maelis e Vesna parlano in privato: il Sovrano vuole che l’ultima Giuntura sia chiusa entro la notte.',
      shots: [{ t: 0, name: 'La sala' }, { t: 3.6, name: 'Maelis' }, { t: 19, name: 'Il sorriso' }],
    }, {
      def: EP01_SECRET, cast: ['valdrek', 'ilse', 'anselm'],
      logline: 'Di notte, davanti alle ricostruzioni della moglie e del figlio, Re Cenere scopre che il suo potere non ha cancellato il dolore.',
      shots: [{ t: 0, name: 'Apertura sul podio' }, { t: 7.5, name: 'Il Sovrano parla' }, { t: 22, name: 'Silenzio' }, { t: 29, name: 'Chiusura' }],
    }],
  },
  { id: 'ep02', number: 2, title: 'Il Volto del Fato', synopsis: 'Il passato di Orvald a Kethra, il regime delle Case, i figli di Sira come ostaggi. Qualcosa di estraneo sfiora il cielo.', scenes: [] },
  { id: 'ep03', number: 3, title: "L'Uomo nella Navicella", synopsis: 'Corazza cade nel Nuovo Mondo senza ricordi e riconosce il volto sulla statua. Re Cenere ordina di catturarlo vivo.', scenes: [] },
  { id: 'ep04', number: 4, title: 'I Ricordi Perduti', synopsis: "Sira scopre nell'Archivio le 4.309 Voci silenziate. Aldric ricorda Jem, Pia e Brontar e si ribella nell'arena.", scenes: [] },
  { id: 'ep05', number: 5, title: 'La Ribellione', synopsis: 'Rivolta di migliaia di prigionieri, nasce la Resistenza. Dorian non riconosce Sira.', scenes: [] },
  { id: 'ep06', number: 6, title: 'Due Volti, un Destino', synopsis: 'Corazza e Orvald, stesso volto, vite opposte: il confronto centrale sulla perdita.', scenes: [] },
  { id: 'ep07', number: 7, title: 'Il Segreto di Mosaica', synopsis: "Naia, l'Accordatrice, regge il mondo dal Diapason. La Resistenza si divide. Lio ritrova il padre.", scenes: [] },
  { id: 'ep08', number: 8, title: "L'Assalto alla Rocca", synopsis: 'Tre fronti di battaglia, Dorian ricorda. Sira raggiunge il trono.', scenes: [] },
  { id: 'ep09', number: 9, title: 'Il Potere dei Cantori', synopsis: 'Orvald tenta di assorbire tutto il Bordone e perde il controllo. Mosaica si frantuma.', scenes: [] },
  { id: 'ep10', number: 10, title: 'La Caduta del Sovrano', synopsis: 'Naia affida il Bordone a Sira. Orvald torna uomo e accetta, per la prima volta, di non controllare tutto.', scenes: [] },
  { id: 'ep11', number: 11, title: 'La Ricostruzione', synopsis: 'Sira ricostruisce ciò che può e fissa nel Muro dei Nomi ciò che non può. Aldric ritrova Pia ma non Jem.', scenes: [] },
  { id: 'ep12', number: 12, title: 'Un Nuovo Mosaico', synopsis: 'Epilogo e scena post-credit con i Cantori.', scenes: [] },
];
export function findScene(id: string) { for (const e of EPISODES) for (const s of e.scenes) if (s.def.id === id) return s; return undefined; }

/** TRAMA – guida in italiano ai personaggi e alla storia (tutto originale). */
export const TITLES: Record<string, string> = { valdrek: 'Il Sovrano', halcyon: 'L\'Armato', brontar: 'Il Tonante', filo: 'Il Funambolo', ilyara: 'La Testimone', sira: 'La Cartografa', dorian: 'Il Custode', aldric: 'Il Gladiatore', naia: 'L\'Accordatrice', vesna: 'L\'Inquisitrice', brann: 'Il Generale', maelis: 'La Reggente', ines: 'La Pilota', bruno: 'Il Cambiato', kaa: 'La Cambiata', ruth: 'La Madre', cassian: 'Il Militante', hui: 'Il Maestro', lume: 'La Guaritrice', dax: 'Il Ladro', tobias: 'Il Ragazzino', lio: 'Il Figlio', nera: 'La Figlia', ilse: 'Il Ricordo', anselm: 'Il Ricordo', nico: 'Il Funambolo' };

/** GUIDA AL CAST – ruolo, potere e colore di ogni personaggio, in parole semplici. */
export const CAST: { name: string; title: string; role: string; power: string; color: string }[] = [
  { name: 'Re Cenere (Orvald Keth)', title: 'Il Sovrano', role: 'Antagonista. Scienziato che ha perso la famiglia e ha ricostruito il mondo scegliendo chi salvare.', power: 'Il Bordone: accorda la materia e la memoria delle persone.', color: 'Indaco e bronzo' },
  { name: 'Sira Valen', title: 'La Cartografa', role: 'Protagonista. Ex allieva di Orvald, guida la ribellione.', power: 'Il Risonatore: risveglia i ricordi suonando la nota di una persona.', color: 'Verde salvia e rame' },
  { name: 'Corazza', title: 'L\'Armato', role: 'Inventore in armatura. Una variante di Orvald dove la famiglia è salva.', power: 'Esoscheletro: raggi di luce, scudi e volo.', color: 'Perla, cobalto e ambra' },
  { name: 'Tuonante (Brontar)', title: 'Il Tonante', role: 'Guerriero della tempesta, morto nel Collasso per proteggere un bambino.', power: 'Fulmini e tempesta.', color: 'Blu e argento' },
  { name: 'Il Funambolo (Nico)', title: 'L\'Acrobata', role: 'Ragazzo ironico che vive sui cavi di Vetrata.', power: 'Agilità estrema, fili tesi come funi.', color: 'Nero e smeraldo' },
  { name: 'La Testimone', title: 'La Quarta Cantore', role: 'Entità cosmica dissidente: scende tra i mortali e sussurra, non interviene.', power: 'Luce e percezione di tutte le Voci.', color: 'Oro e nebulosa' },
  { name: 'Aldric Vane', title: 'Il Gladiatore', role: 'Soldato nelle arene, senza memoria. Ricorda il figlio Jem e si ribella.', power: 'Scudo con i tre anelli concentrici, forza e tattica.', color: 'Grigio acciaio e rosso' },
  { name: 'Dorian Valen', title: 'Il Custode del Trono', role: 'Marito di Sira, plasmato dal Sovrano come guardia fedele.', power: 'Spada e nota incatenata.', color: 'Bronzo scuro e indaco' },
  { name: 'Naia', title: 'L\'Accordatrice', role: 'Prigioniera nel Diapason: sostiene il mondo senza averlo scelto.', power: 'Accorda la materia, può cedere il Bordone.', color: 'Grigio perla' },
  { name: 'Vesna', title: 'L\'Inquisitrice', role: 'Braccio destro del Sovrano, crede nell\'ordine.', power: 'Note imperiose che addormentano la memoria.', color: 'Nero e viola' },
  { name: 'Ines Falco', title: 'La Pilota', role: 'Corriera con ali meccaniche, franca e impaziente.', power: 'Volo.', color: 'Arancio e grigio' },
  { name: 'Bruno e Kaa', title: 'I Cambiati', role: 'Fratelli alterati dalla Dissonanza.', power: 'Lui: forza enorme. Lei: velocità.', color: 'Verde e giallo' },
  { name: 'Madre Ruth e Cassian', title: 'I capi dei Cambiati', role: 'Lei pacifista, lui militante: si dividono e si ritrovano.', power: 'Lei: nota che svela. Lui: braccio di cristallo.', color: 'Bianco perla / blu ghiaccio' },
  { name: 'Maestro Hui', title: 'Il Maestro', role: 'Combattente silenzioso di una Voce di arti marziali.', power: 'Combattimento a mani nude.', color: 'Bianco e ocra' },
  { name: 'Sorella Lume', title: 'La Guaritrice', role: 'Ex monaca di Rovereto, cura i feriti.', power: 'Guarigione.', color: 'Bianco e oro' },
  { name: 'Dax', title: 'Il Ladro', role: 'Imbroglione che parla troppo, scappa sempre, torna sempre.', power: 'Scassinare e sparire.', color: 'Rosso e nero' },
];
export const STORY = {
  premise: 'La realtà è un Coro di universi, le Voci. Quando alcune stonarono, il Collasso le schiantò l\'una contro l\'altra. Dalle macerie Orvald Keth, Re Cenere, ha cucito Mosaica: un mondo di frammenti che regge solo perché lui ha scelto quali Voci salvare e ha messo a tacere le altre. La Cartografa Sira Valen, sua ex allieva, scopre il prezzo e guida la ribellione.',
  roles: {
    valdrek: 'Re Cenere (Orvald Keth), il Sovrano di Mosaica. Antagonista: ha perso moglie e figlio e crede che governare i resti sia l\'unico modo di non perdere più nessuno.',
    halcyon: 'Corazza, l\'inventore in armatura. Una variante di Orvald da un mondo dove la famiglia è salva: l\'opposto del Sovrano.',
    brontar: 'Tuonante (Brontar), il guerriero della tempesta. Morto nel Collasso a proteggere un bambino; vive nei ricordi di Aldric.',
    filo: 'Il Funambolo (Nico), giovane acrobata dei cavi di Vetrata: ironico, agile, sempre a un passo dalla guardia.',
    ilyara: 'La Testimone, un Cantore dissidente. Scende tra i mortali ma non interviene mai: sussurra soltanto.',
  } as Record<string, string>,
  pilot: 'Scena pilota (ep. 1, scena 8): nella sala del trono Re Cenere parla agli eroi sconfitti: ha salvato il mondo costruendolo dalle ceneri degli altri.',
};
