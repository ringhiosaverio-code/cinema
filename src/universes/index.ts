import type { Universe } from './types';
import { MOSAICA } from './mosaica/index';
/** the packs of content that come with the studio. Remove one and everything else keeps working. */
export const UNIVERSES: Universe[] = [MOSAICA];
export type { Episode, SceneInfo, Universe } from './types';
