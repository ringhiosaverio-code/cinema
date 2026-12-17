import { PILOT, SceneDef } from '../scene/pilot';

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
      def: PILOT, cast: ['valdrek'],
      logline: 'Nella sala del trono di Mosaica, il Sovrano si risveglia e rivolge agli eroi sconfitti un discorso solenne.',
      shots: [
        { t: 0, name: 'Panoramica della sala' }, { t: 5, name: 'Avanzata verso il trono' }, { t: 11.5, name: 'Primo piano sulla maschera' },
        { t: 15.5, name: 'Il Sovrano alza il capo' }, { t: 18.7, name: 'La sala si illumina' }, { t: 20, name: 'Reveal: la vastità del regno' },
        { t: 25.7, name: 'Il discorso' }, { t: 38.6, name: 'Panoramica del pianeta' },
      ],
    }],
  },
  { id: 'ep02', number: 2, title: 'La Resistenza', synopsis: 'Nelle terre di confine di Mosaica, Tuonante e Corazza si ritrovano. Lui è legato a un giuramento, lei ha un piano: trovare le cuciture tra i mondi fusi, i punti in cui Re Cenere può essere colpito.', scenes: [] },
  { id: 'ep03', number: 3, title: 'Il Varco', synopsis: 'Ragnatela attraversa da solo la sala del trono per rubare una mappa delle cuciture. Incontra Onnisciente, che lo osserva senza intervenire e gli lascia una domanda: chi ha davvero provocato il collasso?', scenes: [] },
  { id: 'ep04', number: 4, title: 'Il Prezzo della Pace', synopsis: 'Re Cenere mostra ai prigionieri il suo mondo: nessuno ha fame, nessuno muore. Ma ogni cucitura regge perché un universo intero è stato dimenticato. Gli eroi si dividono tra chi accetta e chi no.', scenes: [] },
  { id: 'ep05', number: 5, title: 'Cuciture', synopsis: 'La resistenza attacca tre cuciture insieme. Corazza scopre che separare i mondi li distruggerebbe. Brontar rompe il suo giuramento per proteggere un villaggio che non è il suo.', scenes: [] },
  { id: 'ep06', number: 6, title: 'Cenere e Alba', synopsis: 'Lo scontro finale nella sala del trono. Onnisciente rivela la verità sul collasso e offre una scelta: ricucire tutto o lasciare che ogni mondo torni a essere se stesso, a un costo. Re Cenere deve decidere se è un sovrano o un custode.', scenes: [] },
];
export function findScene(id: string) { for (const e of EPISODES) for (const s of e.scenes) if (s.def.id === id) return s; return undefined; }

/** TRAMA – guida in italiano ai personaggi e alla storia (tutto originale). */
export const TITLES: Record<string, string> = { valdrek: 'Il Sovrano', halcyon: 'L\'Armato', brontar: 'Il Tonante', filo: 'Il Tessitore', ilyara: 'La Testimone' };
export const STORY = {
  premise: 'Molti universi sono collassati l\'uno contro l\'altro. Dalle macerie è nato Mosaica, un pianeta cucito con frammenti di mondi diversi: foreste accanto a città di vetro, oceani sospesi nel cielo. A governarlo c\'è Re Cenere, che dichiara di aver salvato ciò che restava. Gli eroi dei mondi perduti sono i suoi prigionieri, o i suoi nemici.',
  roles: {
    valdrek: 'Il Sovrano di Mosaica. Antagonista: crede che governare i resti sia l\'unico modo di salvarli.',
    halcyon: 'L\'inventore in armatura. Alleato degli eroi: cerca una tecnologia per separare i mondi fusi.',
    brontar: 'Il guerriero della tempesta. Il braccio forte della resistenza, legato da un vecchio giuramento.',
    filo: 'Il giovane acrobata. Agile e ironico, è il primo a trovare un varco nelle difese di Re Cenere.',
    ilyara: 'L\'entità cosmica che osserva. Forse ha provocato il collasso: nessuno conosce le sue vere intenzioni.',
  } as Record<string, string>,
  pilot: 'Scena pilota: nella sala del trono, Re Cenere si risveglia e parla agli eroi sconfitti: ha salvato il mondo costruendolo dalle ceneri degli altri.',
};
