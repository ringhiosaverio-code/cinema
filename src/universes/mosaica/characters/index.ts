import type { CharacterDef } from '../../../engine/character/schema';
import { EP01_CAST } from './ep01';
import { SAGA_CAST } from './saga';
/** everybody who appears in the twelve episodes */
export const CAST: CharacterDef[] = [...EP01_CAST, ...SAGA_CAST];
