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
  { id: 'ep02', number: 2, title: 'Il Volto del Fato', synopsis: 'Il passato di Re Cenere, il regime, il dilemma di Teo. Prime anomalie nella realtà: qualcosa attraversa il cielo.', scenes: [] },
  { id: 'ep03', number: 3, title: "L'Uomo nella Navicella", synopsis: 'Corazza cade nel Nuovo Mondo senza ricordi e riconosce il volto sulla statua del Sovrano. Re Cenere ordina di catturarlo vivo.', scenes: [] },
  { id: 'ep04', number: 4, title: 'I Ricordi Perduti', synopsis: 'Teo scopre che la perfezione di Mosaica è una menzogna. Aldric ricorda il figlio Jem e decide di ribellarsi.', scenes: [] },
  { id: 'ep05', number: 5, title: 'La Ribellione', synopsis: "Rivolta nell'arena, nasce la Resistenza. Teo scopre che Mara non lo riconosce.", scenes: [] },
  { id: 'ep06', number: 6, title: 'Due Volti, un Destino', synopsis: 'Corazza e Re Cenere si affrontano: stesso volto, vite opposte.', scenes: [] },
  { id: 'ep07', number: 7, title: 'Il Segreto di Mosaica', synopsis: 'Il Cucitore tiene in vita la realtà. Liberarlo potrebbe distruggere tutto.', scenes: [] },
  { id: 'ep08', number: 8, title: "L'Assalto alla Rocca", synopsis: 'Tre fronti di battaglia. Mara comincia a ricordare. Teo raggiunge il trono.', scenes: [] },
  { id: 'ep09', number: 9, title: 'Il Potere degli Osservatori', synopsis: "Re Cenere tenta di assorbire tutta l'energia e perde il controllo. Mosaica si frantuma.", scenes: [] },
  { id: 'ep10', number: 10, title: 'La Caduta del Sovrano', synopsis: 'Il Cucitore sceglie Teo. Re Cenere torna uomo e accetta, per la prima volta, di non controllare tutto.', scenes: [] },
  { id: 'ep11', number: 11, title: 'La Ricostruzione', synopsis: 'Teo ricostruisce i mondi, non tutti si salvano. Aldric ritrova Pia ma non Jem.', scenes: [] },
  { id: 'ep12', number: 12, title: 'Un Nuovo Mosaico', synopsis: 'Epilogo e scena post-credit con gli Osservatori.', scenes: [] },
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
