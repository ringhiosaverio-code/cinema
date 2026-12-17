/** Voice casting: pitch (TTS), f0 (formant fallback), gender hint, rate. One place so a character always sounds the same. */
export interface VoiceCast { f0: number; pitch: number; kind: 'm' | 'f'; rate: number }
const V = (f0: number, pitch: number, kind: 'm' | 'f', rate = 0.92): VoiceCast => ({ f0, pitch, kind, rate });
export const VOICES: Record<string, VoiceCast> = {
  valdrek: V(74, 0.55, 'm', 0.82), sira: V(165, 1.1, 'f', 0.92), dorian: V(92, 0.8, 'm', 0.86), aldric: V(84, 0.75, 'm', 0.9),
  tobias: V(210, 1.6, 'm', 1.0), vesna: V(150, 0.95, 'f', 0.86), brann: V(78, 0.6, 'm', 0.88), maelis: V(158, 1.15, 'f', 0.9),
  ruth: V(170, 0.9, 'f', 0.82), cassian: V(110, 1.0, 'm', 0.96), nico: V(118, 1.2, 'm', 1.0), ines: V(150, 1.25, 'f', 0.95),
  halcyon: V(100, 0.95, 'm', 0.88), hui: V(96, 0.7, 'm', 0.8), narr: V(165, 1.1, 'f', 0.88),
};
export const voiceOf = (c: string) => VOICES[c] ?? V(110, 1, 'm');
