export type MotionStyle = 'solemn' | 'mechanical' | 'powerful' | 'agile' | 'fluid';

export interface Swatch { key: string; label: string }

export interface CharacterBible {
  id: CharId;
  name: string;
  alias: string;
  role: string;
  tagline: string;
  /** Colour tokens – the ONLY place where colours are defined. Rigs read from here. */
  colors: Record<string, string>;
  swatches: Swatch[];            // which colour tokens appear in the palette panel (ordered)
  eyes: { color: string; note: string };
  proportions: {
    heightCm: number;
    heads: number;               // height expressed in head units
    sw: number;                  // half shoulder width (rig px)
    cw: number;                  // half chest width
    ww: number;                  // half waist width
    hw: number;                  // half hip width
    headRx: number; headRy: number;
    arm: number;                 // arm thickness multiplier
    leg: number;                 // leg thickness multiplier
  };
  physical: string[];
  features: string[];            // distinctive traits that must never change
  accessories: string[];
  costume: string[];
  motion: {
    style: MotionStyle;
    summary: string;
    breathRate: number;          // Hz
    breathAmp: number;
    blinkEvery: number;          // seconds (0 = no blinking: masked / energy)
    tempo: number;               // 0..2 global speed multiplier of secondary motion
  };
  voice: { pitch: number; rate: number; note: string };
  /** parametric look for the shared 'person' rig (cast characters) */
  look?: PersonLook;
}
export interface PersonLook {
  hair: 'short' | 'long' | 'bun' | 'braid' | 'crop' | 'bald' | 'mohawk';
  beard?: boolean; outfit: 'tunic' | 'armor' | 'coat' | 'robe' | 'suit';
  cape?: boolean; shield?: boolean; wings?: boolean; crystalArm?: boolean;
  mark: 'star' | 'ring' | 'wave' | 'bolt' | 'none'; glow?: boolean; scar?: boolean;
}

export const MAIN_IDS = ['valdrek', 'halcyon', 'brontar', 'filo', 'ilyara'] as const;
export const CAST_IDS = ['sira', 'dorian', 'aldric', 'naia', 'vesna', 'brann', 'maelis', 'ines', 'bruno', 'kaa', 'ruth', 'cassian', 'hui', 'lume', 'dax', 'tobias', 'lio', 'nera', 'ilse', 'anselm', 'nico'] as const;
export type CharId = typeof MAIN_IDS[number] | typeof CAST_IDS[number];
export const CHAR_IDS: CharId[] = [...MAIN_IDS, ...CAST_IDS];
