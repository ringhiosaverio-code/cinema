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
];
export function findScene(id: string) { for (const e of EPISODES) for (const s of e.scenes) if (s.def.id === id) return s; return undefined; }
