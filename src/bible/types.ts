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
}

export type CharId = 'valdrek' | 'halcyon' | 'brontar' | 'filo' | 'ilyara';
export const CHAR_IDS: CharId[] = ['valdrek', 'halcyon', 'brontar', 'filo', 'ilyara'];
