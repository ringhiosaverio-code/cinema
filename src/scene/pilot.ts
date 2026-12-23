import { Track, tr } from '../core/tracks';
import type { PartialPose } from '../rig/pose';
import type { Cam } from './camera';

/** ------------------------------------------------------------------
 *  Scene definition = pure data. A new episode scene is a new object of this shape.
 *  ------------------------------------------------------------------ */
export interface SubtitleCue { t0: number; t1: number; who: string; text: string }
export type Mood = 'calm' | 'tense' | 'sad' | 'warm' | 'cold' | 'wry' | 'angry';
export interface DialogueLine { t0: number; char: string; who: string; text: string; rate: number; pitch: number; kind?: 'm' | 'f'; f0?: number; mood?: Mood }
export interface Move { x?: Track; y?: Track; z?: Track }
export interface SceneDef {
  id: string; title: string; duration: number;
  /** 3D set used when world === 'hall' (default: the throne hall) */
  set?: 'hall' | 'vetrata' | 'stage'; shadows?: boolean; groundY?: number;
  /** Vetrata options: parade of the Mute guards, bronze balcony */
  parade?: boolean;
  /** stage presets to build, and the cuts between them */
  presets?: string[]; cuts?: { t: number; preset: string }[];
  /** free per-scene effect track passed to the set (e.g. resonator pulse) */
  fx?: Track;
  /** show the planet panorama until this time, then the 3D set */
  planetUntil?: number;
  /** visibility windows (montage): main actor / extras by index */
  mainVis?: [number, number][];
  /** full-frame inserts (newspaper page, letter) */
  inserts?: { t0: number; t1: number; html: string }[];
  /** several speakers: each line is lip-synced on the rig of `char` (main or extra). Overrides `dialogue` for audio/subtitles */
  lines?: DialogueLine[];
  /** moving anchor for the main actor (added to `anchor`) */
  move?: Move;
  /** protagonist of the shot (Bible id, default 'valdrek'), its world anchor (feet/seat) and neutral pose */
  char?: string; anchor?: { x: number; y: number; z: number }; base?: Record<string, number>;
  /** music cue: moment of the light 'hit' (default 18.7) and lip-sync end (default D_END) */
  ignite?: number; dEnd?: number;
  /** silent supporting actors placed in the world */
  extras?: { char: string; vis?: [number, number][]; anchor: { x: number; y: number; z: number }; move?: Move; base?: Record<string, number>; pose?: Record<string, Track> }[];
  world: 'hall' | 'planet';
  /** cross-fade point between the hall and the planet panorama */
  worldSwitch?: number;
  camera: { x: Track; y: Track; z: Track; f: Track; tilt: Track; roll: Track };
  planetCam?: { zoom: Track; cx: Track; cy: Track };
  lit: Track;                                  // environment illumination 0..1
  flash: Track;                                // full-screen light flash 0..1
  doom: { pose: Record<string, Track>; wind: Track };
  dialogue: { t0: number; who: string; text: string; rate: number; pitch: number; sentenceStarts: number[] };
  subtitles: SubtitleCue[];
  titleCard: { t0: number; t1: number; main: string; sub: string };
  lowerThird: { t0: number; t1: number; main: string; sub: string };
  endCard: { t0: number; main: string; sub: string };
}

export const D_START = 25.7;      // dialogue begins
export const D_END = 38.4;        // lip-sync window end (estimated)

const T = (obj: Record<string, Track>) => obj;

/** IL SOVRANO DEL MONDO FRATTURATO – 45 s */
export const PILOT: SceneDef = {
  id: 'pilot', title: 'IL SOVRANO DEL MONDO FRATTURATO', duration: 45, world: 'hall', worldSwitch: 38.6,
  camera: {
    // 1 wide pan → 2 dolly → 3 push to mask → 4/5 hold & pull back → 6 reveal → 7 medium & push-in (speech)
    x: tr([0, -3.5], [5, 3.2, 'inOut'], [11.5, 0, 'inOut'], [15.5, 0], [19.5, 0], [25, 0], [38.6, 0]),
    y: tr([0, 4.4], [5, 4.0], [11.5, 3.6, 'inOut'], [15.5, 4.45, 'inOut'], [19.5, 4.5], [24.2, 9.4, 'inOut'], [25.9, 4.3, 'inOut'], [38.6, 3.95, 'inOut']),
    z: tr([0, -9.5], [5, -5, 'inOut'], [11.5, 40, 'inOut'], [15.5, 58.95, 'inOut'], [19.3, 58.6], [24.2, 17, 'inOut'], [25.9, 50.6, 'inOut'], [38.6, 55.7, 'inOut']),
    f: tr([0, 0.85], [5, 0.9], [15.5, 0.95], [24.2, 0.7, 'inOut'], [25.9, 0.95, 'inOut'], [38.6, 0.98]),
    tilt: tr([0, 0], [11.5, 0.0], [19.5, 0.0], [21.5, -0.1, 'inOut'], [24.2, -0.17, 'inOut'], [25.9, 0, 'inOut']),
    roll: tr([0, -0.6], [5, 0.4, 'inOut'], [11.5, 0, 'inOut'], [19, 0], [24.2, 0.7, 'inOut'], [25.9, 0, 'inOut']),
  },
  planetCam: {
    zoom: tr([38.6, 1.12], [45, 0.62, 'inOut']),
    cx: tr([38.6, 0.5], [45, 0.5]),
    cy: tr([38.6, 0.56], [45, 0.5, 'inOut']),
  },
  lit: tr([0, 0.24], [12, 0.22], [18.7, 0.16], [19.9, 1, 'out'], [45, 1]),
  flash: tr([18.6, 0], [18.85, 0.85, 'out'], [20.6, 0, 'out'], [38.4, 0], [38.75, 0.9, 'out'], [40.4, 0, 'out']),
  doom: {
    wind: tr([0, 0.1], [18.7, 0.12], [19.4, 0.75, 'out'], [24, 0.45], [45, 0.3]),
    pose: T({
      sit: tr([0, 1]),
      headNod: tr([0, 0.8], [15.4, 0.8], [18.7, -0.08, 'inOutCubic'], [25, -0.08], [30.5, 0.0], [36, -0.1], [38.4, -0.18]),
      headTilt: tr([15.4, 2.2], [18.7, -1.6, 'inOutCubic'], [33, -1.6], [36, 1.2]),
      headYaw: tr([0, 0.04], [26, 0.0], [30, -0.16, 'inOut'], [33.5, 0.14, 'inOut'], [38.4, 0]),
      eyeOpen: tr([0, 0], [16.9, 0, 'in'], [18.5, 1, 'out']),
      power: tr([0, 0], [17.8, 0.1], [18.9, 1, 'out'], [22, 0.25], [29.5, 0.2], [33, 0.55, 'inOut'], [37.6, 0.9, 'inOut'], [38.6, 0.2]),
      brow: tr([18.6, 0], [26, -0.1], [38.4, -0.25]),
      browTilt: tr([18.6, -0.3], [30.5, -0.6, 'inOut'], [38.4, -0.9]),
      squint: tr([18.6, 0.2], [35, 0.35]),
      lookY: tr([15.4, 0.4], [18.7, 0]),
      torsoTilt: tr([0, 0], [26, -0.6], [38.4, -2.4, 'inOut']),
      lean: tr([0, 0], [26, 0], [38.4, 0]),
      // arms: resting on the thighs, then deliberate, controlled gestures
      shR: tr([0, 13], [26.2, 13, 'inOut'], [28.6, 58, 'inOut'], [30.2, 40, 'inOut'], [32.6, 22, 'inOut'], [35.4, 18, 'inOut'], [36.4, 66, 'inOut'], [38.4, 72]),
      elR: tr([0, -42], [26.2, -42], [28.6, -22, 'inOut'], [30.2, -32, 'inOut'], [32.6, -40, 'inOut'], [35.4, -44, 'inOut'], [36.4, -12, 'inOut'], [38.4, -8]),
      gripR: tr([0, 0.6], [26.2, 0.6], [28, 0.05, 'out'], [32.6, 0.4], [35.4, 0.6], [36.2, 0.05]),
      shL: tr([0, 13], [30.4, 13, 'inOut'], [32.6, 46, 'inOut'], [34.8, 30, 'inOut'], [36.2, 64, 'inOut'], [38.4, 70]),
      elL: tr([0, -42], [30.4, -42], [32.6, -26, 'inOut'], [34.8, -38, 'inOut'], [36.2, -10, 'inOut'], [38.4, -6]),
      gripL: tr([0, 0.6], [32.0, 0.6], [32.8, 0.1], [35, 0.5], [36.1, 0.05]),
      wrR: tr([26, 0], [28.6, 8], [32, -6], [36.4, 10]),
      wrL: tr([30, 0], [33, -8], [36.2, -10]),
    }),
  },
  dialogue: {
    t0: D_START, who: 'RE CENERE · IL SOVRANO', rate: 0.82, pitch: 0.55,
    text: 'Avete combattuto per salvare il vostro universo. Io ho fatto ciò che nessuno di voi ha avuto il coraggio di fare. Ho costruito un mondo dalle sue ceneri.',
    sentenceStarts: [0, 48, 114],
  },
  subtitles: [],
  titleCard: { t0: 0.5, t1: 4.4, main: 'IL SOVRANO DEL MONDO FRATTURATO', sub: 'Episodio pilota · scena 1' },
  lowerThird: { t0: 6.2, t1: 10.2, main: 'SALA DEL TRONO', sub: 'Mosaica — il mondo cucito dai frammenti di mille realtà' },
  endCard: { t0: 42.2, main: 'RE CENERE', sub: 'Sovrano di Mosaica' },
};
// subtitles are derived from the dialogue (sentence by sentence) at runtime, see player.ts
export type { Cam, PartialPose };
