import type { WorldFactory } from '../../../engine/stage/painter';
import { arena } from './arena';
import { city } from './city';
import { edge, voidW } from './edge';
import { chamber, house, night, throne } from './interiors';
import { plaza } from './plaza';
/** every set of the Mosaica universe, built on demand */
export const WORLDS: Record<string, WorldFactory> = { city, plaza, arena, house, throne, chamber, night, edge, void: voidW };
