import type { Director } from '../engine/stage/director';
import type { WorldFactory } from '../engine/stage/painter';
import { Reel } from '../engine/stage/reel';

/** what a player can hear: starts at a point of the film and tells where it is, so that the picture follows the sound */
export interface Track { start(at: number): Promise<void> | void; stop(): void; now(): number | null; mute(m: boolean): void }
export const fontsReady = () => Promise.all(['700 20px Nunito', '800 20px Nunito', '900 20px Nunito', '700 20px Cinzel', '900 20px Cinzel'].map(f => document.fonts.load(f))).catch(() => undefined);

/** LIVE – plays a directed scene in the page, drawn while you watch */
export class Live {
  t = 0; playing = false; readonly reel: Reel; onTick?: (t: number, playing: boolean) => void; private raf = 0; private from = 0; private t0 = 0; private dead = false; private last = -1; private slow = 0; private ro: ResizeObserver;
  constructor(host: HTMLElement, readonly d: Director, worlds: Record<string, WorldFactory>, public track?: Track) {
    this.reel = new Reel(host, d, worlds, { dpr: Math.min(2, devicePixelRatio || 1), setDpr: 1 }); let w = 0; this.ro = new ResizeObserver(() => { const q = host.clientWidth; if (Math.abs(q - w) > 1) { w = q; this.reel.resize(); this.draw(true); } }); this.ro.observe(host);
  }
  async ready(at = 0) { await fontsReady(); if (this.dead) return; await this.reel.prepare(); if (this.dead) return; this.t = at; this.reel.resize(); this.draw(true); }
  private draw(force = false) { if (this.dead) return; const f = Math.floor(this.t * 24 + 1e-4); if (!force && f === this.last) return; this.last = f; this.reel.renderAt(Math.min(this.t, this.d.duration - 0.001)); }
  private step = () => {
    if (!this.playing) return; const a = this.track?.now(); this.t = a ?? this.from + (performance.now() - this.t0) / 1000;
    if (this.t >= this.d.duration) { this.t = this.d.duration; this.pause(); return; } const q = performance.now(); this.draw(); this.slow = this.slow * 0.95 + (performance.now() - q) * 0.05; this.onTick?.(this.t, true); this.raf = requestAnimationFrame(this.step);
  };
  /** average milliseconds spent on a drawing */
  get cost() { return this.slow; }
  async play() { if (this.playing || this.dead) return; if (this.t >= this.d.duration - 0.05) this.t = 0; this.playing = true; await this.track?.start(this.t); this.from = this.t; this.t0 = performance.now(); this.raf = requestAnimationFrame(this.step); this.onTick?.(this.t, true); }
  pause() { this.playing = false; cancelAnimationFrame(this.raf); this.track?.stop(); this.onTick?.(this.t, false); }
  toggle() { return this.playing ? this.pause() : void this.play(); }
  seek(t: number) { const p = this.playing; if (p) this.pause(); this.t = Math.max(0, Math.min(this.d.duration, t)); this.draw(true); this.onTick?.(this.t, false); if (p) void this.play(); }
  destroy() { this.pause(); this.dead = true; this.ro.disconnect(); this.reel.destroy(); }
}
