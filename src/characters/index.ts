import type { CharId } from '../bible/types';
import { getBible } from '../bible/store';
import { Rig, ArtFactory } from '../rig/rig';
import { valdrekArt } from './valdrek';
import { halcyonArt } from './halcyon';
import { brontarArt } from './brontar';
import { filoArt } from './filo';
import { ilyaraArt } from './ilyara';

export const FACTORIES: Record<CharId, ArtFactory> = {
  valdrek: valdrekArt, halcyon: halcyonArt, brontar: brontarArt, filo: filoArt, ilyara: ilyaraArt,
};

export function createRig(id: CharId): Rig {
  return new Rig(getBible(id), FACTORIES[id]);
}
