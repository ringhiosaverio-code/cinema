import type { V3 } from '../figure/space';
import type { Env } from './painter';

/** PLACE – what the automatic director must know of a set to work in it */
export interface Place {
  id: string; name: string; /** set to build (several places may share one) */ world: string; /** other names a writer may use */ words: string[]; text: string;
  /** middle of the acting area, azimuth of the camera side, free radius (m) */ o: V3; az: number; r: number;
  /** establishing shot, slowly moving to `to` */ wide: { pos: V3; look: V3; fov?: number; to?: V3 };
  env?: Env; /** values that turn day into night, if the set can */ night?: Env; /** always dark */ dark?: boolean; /** air of the place for the sound department */ air?: 'wind' | 'crowd' | 'hall' | 'rift' | 'none';
}
