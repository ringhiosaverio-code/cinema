import type { CharId } from '../bible/types';
import { getBible } from '../bible/store';
import { Rig, ArtFactory } from '../rig/rig';
import { ToonRig } from '../rig/toon';
import { isToon } from './toonspec';
import { valdrekArt } from './valdrek';
import { halcyonArt } from './halcyon';
import { brontarArt } from './brontar';
import { filoArt } from './filo';
import { ilyaraArt } from './ilyara';
import { personArt } from './person';
import { CAST_IDS } from '../bible/types';

export const FACTORIES = {
  valdrek: valdrekArt, halcyon: halcyonArt, brontar: brontarArt, filo: filoArt, ilyara: ilyaraArt,
  ...Object.fromEntries(CAST_IDS.map(i => [i, personArt])),
} as Record<CharId, ArtFactory>;

export type AnyRig = Rig | ToonRig;
/** Characters with a cartoon model sheet are drawn by ToonRig; the remaining archetypes keep the older rig. */
export function createRig(id: CharId): AnyRig {
  return isToon(id) ? new ToonRig(getBible(id)) : new Rig(getBible(id), FACTORIES[id]);
}
