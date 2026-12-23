import type { CharId } from '../bible/types';

/** Cartoon model sheet of each character: what the drawn renderer needs beyond the Bible's colours and look. */
export type Bang = [aRoot: number, yRoot: number, aTip: number, yTip: number];   // degrees from the nose line, head units
export interface HairSpec { kind: 'short' | 'long' | 'bun' | 'braid' | 'mohawk' | 'bald'; vol: number; nape: number; bangs: Bang[]; spikes?: number; len?: number }
export interface ToonSpec {
  head?: 'mask'; fem?: boolean; kid?: boolean;
  /** head scale (kids > 1.15), default facing (+1 right) */
  hk: number; face: number;
  /** jaw width 0..1, eye size, brow thickness, nose size, age 0..1 */
  jaw: number; eye: number; brow: number; nose: number; age?: number;
  iris: string; sclera?: string; browCol?: string; scar?: boolean;
  beard?: string; beardLen?: number; goggles?: string; radio?: boolean; collar?: boolean; metal?: string; cape?: string; boot?: number;
  hair: HairSpec;
}
// fringes, left temple -> right temple
const SWEPT: Bang[] = [[-44, -30, -58, -8], [-18, -34, -36, -14], [8, -36, -10, -17], [30, -35, 16, -20], [54, -28, 40, -18]];
const PARTED: Bang[] = [[-40, -30, -62, 2], [-6, -42, -36, -12], [22, -38, 34, -14], [48, -28, 58, -2]];
const TIDY: Bang[] = [[-30, -34, -50, -22], [0, -38, -14, -28], [30, -36, 18, -28], [56, -28, 46, -24]];
const MESSY: Bang[] = [[-50, -26, -60, -2], [-30, -30, -44, -10], [-8, -32, -20, -6], [16, -32, 4, -9], [36, -30, 26, -4], [56, -26, 50, -8]];
const CROP: Bang[] = [[-34, -36, -44, -31], [-8, -39, -18, -34], [18, -39, 8, -34], [44, -35, 36, -31], [58, -28, 52, -27]];
const FRINGE: Bang[] = [[-44, -26, -56, -4], [-22, -28, -34, -8], [0, -30, -12, -9], [22, -29, 12, -9], [44, -27, 36, -7], [58, -24, 54, 0]];
const base: ToonSpec = { hk: 1, face: 1, jaw: 0.5, eye: 0.92, brow: 5, nose: 1, iris: '#6a4228', hair: { kind: 'short', vol: 7, nape: 22, bangs: SWEPT } };
const F: Partial<ToonSpec> = { fem: true, jaw: 0.12, eye: 1.08, brow: 3.6, nose: 0.8 };
const K: Partial<ToonSpec> = { kid: true, hk: 1.3, jaw: 0.15, eye: 1.2, brow: 3.6, nose: 0.62 };

const T: Partial<Record<CharId, Partial<ToonSpec>>> = {
  valdrek: { head: 'mask', metal: '#7d8ca3' },
  sira: { ...F, iris: '#8a5a2c', hair: { kind: 'bun', vol: 6, nape: 16, bangs: PARTED } },
  dorian: { jaw: 0.72, iris: '#8a93a3', brow: 6, beard: '#2e2622', beardLen: 4, metal: '#a8743c', cape: '#4a3fa8', hair: { kind: 'short', vol: 7, nape: 24, bangs: SWEPT } },
  aldric: { jaw: 0.95, eye: 0.84, iris: '#4f9bd8', brow: 7, nose: 1.15, scar: true, age: 0.5, metal: '#8d99a8', hair: { kind: 'short', vol: 4, nape: 14, bangs: CROP, spikes: 0.05 }, beard: undefined },
  vesna: { ...F, face: 1, jaw: 0.2, iris: '#b45cff', brow: 3.4, collar: true, hair: { kind: 'bun', vol: 4, nape: 14, bangs: TIDY } },
  brann: { jaw: 1, eye: 0.8, brow: 7.5, nose: 1.2, age: 0.8, scar: true, iris: '#7a5230', beard: '#8a8a94', beardLen: 9, metal: '#565d6c', cape: '#7a1f24', hair: { kind: 'short', vol: 4, nape: 14, bangs: CROP } },
  maelis: { ...F, face: 1, iris: '#3f9a5a', brow: 3.8, collar: true, hair: { kind: 'long', vol: 9, nape: 40, len: 118, bangs: PARTED } },
  ines: { ...F, face: -1, jaw: 0.2, iris: '#8a5230', brow: 4.4, goggles: '#ffd34a', hair: { kind: 'braid', vol: 7, nape: 18, bangs: MESSY } },
  nico: { face: 1, jaw: 0.35, eye: 1.02, brow: 5, iris: '#f2a51e', hair: { kind: 'short', vol: 8, nape: 18, bangs: MESSY, spikes: 0.2 } },
  bruno: { jaw: 1, eye: 0.8, brow: 7.5, nose: 1.3, iris: '#ffd23a', browCol: '#2d3b30', hair: { kind: 'bald', vol: 0, nape: 0, bangs: [] } },
  kaa: { ...F, jaw: 0.22, iris: '#ffd23a', brow: 4.4, hair: { kind: 'mohawk', vol: 6, nape: 0, bangs: [] } },
  ruth: { ...F, jaw: 0.25, age: 0.7, iris: '#6fa8ff', eye: 1, hair: { kind: 'long', vol: 7, nape: 40, len: 132, bangs: PARTED } },
  cassian: { face: -1, jaw: 0.55, iris: '#4fc4ff', brow: 6, metal: '#3f639e', hair: { kind: 'short', vol: 9, nape: 26, bangs: SWEPT, spikes: 0.16 } },
  hui: { jaw: 0.5, eye: 0.84, age: 1, brow: 6.5, iris: '#2a2420', browCol: '#f2f2f4', beard: '#f0f0f2', beardLen: 34, hair: { kind: 'bald', vol: 0, nape: 0, bangs: [] } },
  lume: { ...F, radio: true, iris: '#7a5230', hair: { kind: 'bun', vol: 7, nape: 16, bangs: FRINGE } },
  dax: { jaw: 0.5, iris: '#56b04a', brow: 5.6, collar: true, hair: { kind: 'mohawk', vol: 6, nape: 0, bangs: [] } },
  tobias: { ...K, iris: '#8a6a2c', hair: { kind: 'short', vol: 9, nape: 20, bangs: MESSY, spikes: 0.16 } },
  lio: { ...K, iris: '#7a4a28', hair: { kind: 'short', vol: 8, nape: 20, bangs: FRINGE } },
  nera: { ...K, fem: true, iris: '#7a4a28', hair: { kind: 'braid', vol: 7, nape: 18, bangs: FRINGE } },
  anselm: { ...K, iris: '#8a6a3a', hair: { kind: 'short', vol: 7, nape: 18, bangs: TIDY } },
  ilse: { ...F, iris: '#8a6a3a', hair: { kind: 'long', vol: 8, nape: 40, len: 108, bangs: PARTED } },
  naia: { ...F, eye: 1.14, iris: '#5fb4ff', hair: { kind: 'long', vol: 8, nape: 40, len: 150, bangs: FRINGE } },
};
export const toonSpec = (id: CharId): ToonSpec => ({ ...base, ...(T[id] ?? {}) }) as ToonSpec;
export const isToon = (id: CharId) => id in T;
