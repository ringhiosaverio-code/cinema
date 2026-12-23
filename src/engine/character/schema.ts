/**
 * CHARACTER SCHEMA – plain, serialisable data. The engine never knows who a character is, which story it belongs to or
 * who owns it: it only knows how to draw, move and voice what it is given.
 */
import type { PartialPose } from '../figure/pose';

export type MotionStyle = 'solemn' | 'mechanical' | 'powerful' | 'agile' | 'fluid';
export type CharId = string;
export interface Swatch { key: string; label: string }
export interface Proportions {
  heightCm: number; heads: number;
  /** half widths (rig px): shoulders, chest, waist, hips */
  sw: number; cw: number; ww: number; hw: number;
  headRx: number; headRy: number; arm: number; leg: number;
}
export interface PersonLook {
  hair: 'short' | 'long' | 'bun' | 'braid' | 'crop' | 'bald' | 'mohawk';
  beard?: boolean; outfit: 'tunic' | 'armor' | 'coat' | 'robe' | 'suit' | 'jacket' | 'dress' | 'guard' | 'gladiator' | 'sovereign' | 'exo' | 'shepherd';
  cape?: boolean; shield?: boolean; wings?: boolean; crystalArm?: boolean;
  mark: 'star' | 'ring' | 'wave' | 'bolt' | 'none'; glow?: boolean; scar?: boolean;
}
/** one lock of the fringe: root angle, root y, tip angle, tip y (degrees from the nose line, head units) */
export type Bang = [aRoot: number, yRoot: number, aTip: number, yTip: number];
export type BangStyle = 'swept' | 'parted' | 'tidy' | 'messy' | 'crop' | 'fringe' | 'none';
export interface HairSpec { kind: 'short' | 'long' | 'bun' | 'braid' | 'mohawk' | 'bald' | 'comet'; vol: number; nape: number; bangs: Bang[] | BangStyle; spikes?: number; len?: number }
/** printed or sewn motif of a cloth */
export type MotifKind = 'rain' | 'stars' | 'patches' | 'leaves' | 'notes';
export type HatKind = 'hood' | 'cap' | 'helm' | 'kerchief' | 'straw' | 'laurel' | 'crown' | 'circlet';
export type PropKind = 'sword' | 'radio' | 'pike' | 'staff' | 'lantern' | 'basket' | 'broom' | 'sickle' | 'horn' | 'kite' | 'book' | 'rod' | 'toysword' | 'flask' | 'scroll' | 'fork' | 'greatfork';
/** what the drawn renderer needs beyond colours and body */
export interface ToonSpec {
  head?: 'mask' | 'mute' | 'strings' | 'visor'; fem?: boolean; kid?: boolean;
  /** body made of blocks instead of flesh; four legs or none at all */
  matter?: 'stone' | 'crystal'; body?: 'beast' | 'horse' | 'drone';
  /** part of the sheet that contains the whole figure, when it is not a person's (x, y, w, h) */
  frame?: [number, number, number, number];
  /** head scale (kids > 1.15), default facing (+1 right) */
  hk: number; face: number;
  /** jaw width 0..1, eye size, brow thickness, nose size, age 0..1 */
  jaw: number; eye: number; brow: number; nose: number; age?: number;
  iris: string; sclera?: string; browCol?: string; scar?: boolean; stubble?: boolean;
  beard?: string; beardLen?: number; beardBraid?: boolean; goggles?: string; collar?: boolean; metal?: string; cape?: string; boot?: number;
  hair: HairSpec;
  hat?: { kind: HatKind; color?: string; trim?: string };
  /** object in the right hand while pose.prop > 0.5 */
  prop?: PropKind;
  shawl?: string; apron?: string; fleece?: string; pattern?: MotifKind; patternCol?: string;
  /** diver's gear: shoulder lamp, kite sails on the back, bell-shaped collar, light of the closed visor */
  lamp?: string; sails?: string; bell?: string; visor?: string;
  /** moss that grows on the shoulders, and its flowers */
  moss?: string; flower?: string;
  /** broken golden ring behind the head; number of strings of a faceless singer */
  ring?: string; strings?: number;
  aura?: string;
  /** cables of light that tie the figure to something above it */
  cables?: string;
  /** golden mending seams on the face: polylines of [angle from the nose, height] in head units */
  seams?: [number, number][][]; seamCol?: string;
  /** long scarf trailing behind; bare arms; gloves; wrapped forearms; chest harness; satchel */
  scarf?: string; bare?: boolean; glove?: string; wraps?: string; harness?: string; bag?: string;
  /** light the character sheds in the dark (eyes, chest, hands) */
  selfLit?: string;
  /** fixed scale on stage (otherwise from the height in cm) */
  stage?: number;
  /** hair, hat or crown above the centre of the head, rig px (measured on the drawing; used to frame the shots) */
  crown?: number;
}
export interface Power { name: string; text: string }
export interface Personality { traits: string[]; wants: string; fears: string; speech: string }
export interface Voice { pitch: number; rate: number; note: string; f0?: number; kind?: 'm' | 'f' }
/** alternate outfit, age or state: only what changes */
export interface CostumeDef { id: string; name: string; note?: string; colors?: Record<string, string>; look?: Partial<PersonLook>; toon?: Partial<ToonSpec>; proportions?: Partial<Proportions>; features?: string[]; costume?: string[] }
/** where the drawing comes from: the drawn renderer, a figure of the pack, an imported picture or 3D model, or nothing yet */
export type ModelRef = { kind: 'toon' } | { kind: 'figure'; id: string } | { kind: 'image'; src: string; w: number; h: number } | { kind: 'glb'; src: string; scale?: number; turn?: number } | { kind: 'missing' };

export interface CharacterDef {
  id: string; name: string; alias: string; role: string; tagline: string;
  /** who they are, in three words */
  title?: string;
  /** what they do in the story, in one plain sentence */
  story?: string;
  group?: string; minor?: boolean;
  /** colour tokens: the only place where the colours of a character live */
  colors: Record<string, string>; swatches: Swatch[];
  eyes: { color: string; note: string };
  proportions: Proportions;
  physical: string[]; features: string[]; accessories: string[]; costume: string[];
  motion: { style: MotionStyle; summary: string; breathRate: number; breathAmp: number; blinkEvery: number; tempo: number };
  voice: Voice;
  look?: PersonLook; toon?: Partial<ToonSpec>; model?: ModelRef;
  costumes?: CostumeDef[]; powers?: Power[]; personality?: Personality;
  poses?: { id: string; label: string; pose: PartialPose }[];
  signature?: { label: string; duration: number; keys: [number, PartialPose][] };
  line?: string; episodes?: number[];
}
export type CharacterBible = CharacterDef;

// ------------------------------------------------------------------ model-sheet presets
export const BANGS: Record<BangStyle, Bang[]> = {
  swept: [[-44, -30, -58, -8], [-18, -34, -36, -14], [8, -36, -10, -17], [30, -35, 16, -20], [54, -28, 40, -18]],
  parted: [[-40, -30, -62, 2], [-6, -42, -36, -12], [22, -38, 34, -14], [48, -28, 58, -2]],
  tidy: [[-30, -34, -50, -22], [0, -38, -14, -28], [30, -36, 18, -28], [56, -28, 46, -24]],
  messy: [[-50, -26, -60, -2], [-30, -30, -44, -10], [-8, -32, -20, -6], [16, -32, 4, -9], [36, -30, 26, -4], [56, -26, 50, -8]],
  crop: [[-34, -36, -44, -31], [-8, -39, -18, -34], [18, -39, 8, -34], [44, -35, 36, -31], [58, -28, 52, -27]],
  fringe: [[-44, -26, -56, -4], [-22, -28, -34, -8], [0, -30, -12, -9], [22, -29, 12, -9], [44, -27, 36, -7], [58, -24, 54, 0]],
  none: [],
};
export const TOON_BASE: ToonSpec = { hk: 1.1, face: 1, jaw: 0.5, eye: 0.96, brow: 5, nose: 1, iris: '#6a4228', hair: { kind: 'short', vol: 7, nape: 22, bangs: 'swept' } };
export const FEM: Partial<ToonSpec> = { fem: true, jaw: 0.12, eye: 1.12, brow: 3.6, nose: 0.78 };
export const KID: Partial<ToonSpec> = { kid: true, hk: 1.36, jaw: 0.15, eye: 1.24, brow: 3.6, nose: 0.6 };
export const BUILDS: Record<'slim' | 'avg' | 'big' | 'kid', Omit<Proportions, 'heightCm' | 'heads'>> = {
  slim: { sw: 62, cw: 54, ww: 40, hw: 44, headRx: 34, headRy: 42, arm: 0.95, leg: 1 },
  avg: { sw: 68, cw: 60, ww: 44, hw: 46, headRx: 35, headRy: 43, arm: 1.05, leg: 1.05 },
  big: { sw: 84, cw: 78, ww: 54, hw: 52, headRx: 38, headRy: 45, arm: 1.4, leg: 1.2 },
  kid: { sw: 50, cw: 44, ww: 36, hw: 38, headRx: 36, headRy: 40, arm: 0.8, leg: 0.8 },
};
export const resolveToon = (d: CharacterDef): ToonSpec => {
  const s = { ...TOON_BASE, ...(d.toon ?? {}) } as ToonSpec, b = s.hair.bangs;
  return { ...s, hair: { ...s.hair, bangs: Array.isArray(b) ? b : BANGS[b] ?? BANGS.swept } };
};
