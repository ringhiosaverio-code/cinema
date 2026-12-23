import { Mix, type Levels, type SoundPlan, type VoiceClip } from './mix';
import type { Sounds } from './library';

let live: AudioContext | undefined;
/** one audio output for the whole app. On the iPhone it asks to be heard even with the silent switch on, as a film would */
export function output() { if (!live || live.state === 'closed') { live = new AudioContext({ latencyHint: 'playback' }); const n = navigator as Navigator & { audioSession?: { type: string } }; try { if (n.audioSession) n.audioSession.type = 'playback'; } catch { /* not allowed: the switch decides */ } } return live; }

/** TRACK – what is heard while a film is watched live. The picture asks it what time it is, so the two never drift apart. */
export class SoundTrack {
  private mix?: Mix; private base = 0; private at = 0; private gain?: GainNode; private silent = false; private turn = 0;
  constructor(private s: Sounds, public plan: SoundPlan, public voices: Map<string, VoiceClip>, public levels: Levels = { voice: 1, music: 1, noise: 1 }, public own: Map<string, VoiceClip> = new Map()) {}
  async load() { await this.s.load(this.plan.scenes.map(x => x.music)); }
  async start(at: number) {
    this.stop(); const me = ++this.turn, c = output(), wake = c.resume(); await Promise.race([wake, new Promise(r => setTimeout(r, 1500))]); await this.load(); if (me !== this.turn) return; const m = this.mix = new Mix(c, this.s, this.plan, this.voices, this.levels, this.own), g = this.gain = c.createGain(); g.gain.value = this.silent ? 0 : 1; m.out.connect(g).connect(c.destination); const t = c.currentTime + 0.08; m.play(at, this.plan.duration, t); this.base = t - at; this.at = at;
  }
  stop() { this.turn++; const m = this.mix, g = this.gain; this.mix = undefined; if (!m || !g) return; const c = g.context; g.gain.setTargetAtTime(0, c.currentTime, 0.008); setTimeout(() => { m.stop(); g.disconnect(); }, 60); }
  /** second of the film that is being heard */
  now() { if (!this.mix || !live) return null; if (live.state !== 'running') return this.at; return this.at = Math.max(this.at, live.currentTime - this.base - Math.min(0.25, live.outputLatency || live.baseLatency || 0)); }
  mute(m: boolean) { this.silent = m; if (this.gain) this.gain.gain.setTargetAtTime(m ? 0 : 1, this.gain.context.currentTime, 0.02); }
}
