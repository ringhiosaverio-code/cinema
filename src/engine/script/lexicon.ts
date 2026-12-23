import type { CharacterDef } from '../character/schema';
import type { Place } from '../stage/auto';
import { Lexicon, namesOf } from './parse';

/** the words of a story: other names of its people, names good only as the label of a line, where to go when a place is unknown */
export interface Words { also?: Record<string, string[]>; labels?: Record<string, string[]>; inside: string; outside: string }
export function lexicon(people: CharacterDef[], places: Place[], words: Words): Lexicon {
  return { people: namesOf(people.map(c => ({ ref: c.id, name: c.name, alias: c.alias, also: words.also?.[c.id], labels: words.labels?.[c.id] }))), places: places.map(p => ({ id: p.id, name: p.name, words: p.words })), inside: words.inside, outside: words.outside };
}
