import type { CharacterDef } from '../engine/character/schema';
import type { Director } from '../engine/stage/director';
import type { WorldFactory } from '../engine/stage/painter';
import type { Rights } from '../engine/content/rights';
import type { Words } from '../engine/script/lexicon';
import type { Place } from '../engine/stage/auto';

export interface SceneInfo { id: string; title: string; place: string; text: string; /** seconds */ length: number }
export interface Episode { id: string; number: number; act: string; title: string; synopsis: string; /** scenes already directed: they play live */ scenes: SceneInfo[]; script?: () => Promise<string> }
/** UNIVERSE – a pack of content: people, places, stories. The engine and the studio receive it, they never know what is inside. */
export interface Universe {
  id: string; name: string; tagline: string; premise: string; rights: Rights;
  characters: CharacterDef[]; groups: string[]; worlds: Record<string, WorldFactory>; places: Place[]; /** names used in the screenplays */ words: Words; episodes: Episode[];
  direct?(scene: string): Promise<Director>;
}
