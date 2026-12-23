import { Dialogue, Director, SceneScript, Timing } from '../../../../engine/stage/director';
import dialogue from '../../dialogue/ep01.json';
import timing from '../../dialogue/ep01.timing.json';
import { arena } from './arena';
import { casa } from './casa';
import { nota } from './nota';
import { piazza } from './piazza';
import { tetti } from './tetti';
import { trono } from './trono';
/** the scenes of the episode, in order */
export const SCENES: { id: string; script: SceneScript }[] = [{ id: 'ep01-tetti', script: tetti }, { id: 'ep01-piazza', script: piazza }, { id: 'ep01-arena', script: arena }, { id: 'ep01-casa', script: casa }, { id: 'ep01-trono', script: trono }, { id: 'ep01-nota', script: nota }];
export function direct(id: string) { const s = SCENES.find(x => x.id === id); if (!s) throw new Error('scena sconosciuta: ' + id); const d = new Director(id, dialogue as unknown as Dialogue, timing as Timing); s.script(d); if (!d.duration) d.end(); return d; }
