import type { CharId } from '../bible/types';
import { getBible } from '../bible/store';
import { Rig, ArtFactory } from '../rig/rig';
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

export function createRig(id: CharId): Rig {
  return new Rig(getBible(id), FACTORIES[id]);
}
