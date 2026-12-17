/** Procedural sound design: ambience beds per location + one-shot effects. Offline-rendered, deterministic (seeded noise). */
export type Bed = 'market' | 'lab' | 'arena' | 'confine' | 'council' | 'desert' | 'forest' | 'camp' | 'orbit' | 'parade';
export type Sfx = 'drum' | 'shatter' | 'swish' | 'note' | 'thud' | 'step' | 'cheer' | 'paper' | 'bell';
export interface AmbDef { duration: number; beds: { t0: number; t1: number; kind: Bed }[]; sfx: { t: number; kind: Sfx; v?: number }[] }

function seeded(seed: number) { let s = seed >>> 0 || 1; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }
function noiseBuf(ctx: BaseAudioContext, sec: number, seed: number, colour: 'white' | 'pink' = 'pink') {
  const b = ctx.createBuffer(1, Math.ceil(sec * ctx.sampleRate), ctx.sampleRate); const d = b.getChannelData(0); const r = seeded(seed);
  let b0 = 0, b1 = 0, b2 = 0;
  for (let i = 0; i < d.length; i++) { const w = r() * 2 - 1; if (colour === 'white') d[i] = w; else { b0 = 0.99765 * b0 + w * 0.099046; b1 = 0.963 * b1 + w * 0.2965164; b2 = 0.57 * b2 + w * 1.0526913; d[i] = (b0 + b1 + b2 + w * 0.1848) * 0.2; } }
  return b;
}

export async function renderAmbience(def: AmbDef, sr = 22050): Promise<AudioBuffer> {
  const ctx = new OfflineAudioContext(2, Math.ceil((def.duration + 1) * sr), sr);
  const master = ctx.createGain(); master.gain.value = 1; master.connect(ctx.destination);
  const noise = (seed: number, c: 'white' | 'pink' = 'pink') => { const s = ctx.createBufferSource(); s.buffer = noiseBuf(ctx, def.duration + 2, seed, c); s.loop = true; return s; };
  const bus = (t0: number, t1: number, vol: number) => { const g = ctx.createGain(); g.gain.setValueAtTime(0, t0); g.gain.linearRampToValueAtTime(vol, t0 + 1.2); g.gain.setValueAtTime(vol, Math.max(t0 + 1.2, t1 - 1.2)); g.gain.linearRampToValueAtTime(0, t1); g.connect(master); return g; };
  const filt = (type: BiquadFilterType, f: number, q = 0.7) => { const b = ctx.createBiquadFilter(); b.type = type; b.frequency.value = f; b.Q.value = q; return b; };
  const lfoGain = (g: AudioParam, rate: number, depth: number, t0: number, t1: number) => { const o = ctx.createOscillator(); o.frequency.value = rate; const k = ctx.createGain(); k.gain.value = depth; o.connect(k); k.connect(g); o.start(t0); o.stop(t1 + 0.1); };
  let seed = 11;
  for (const bd of def.beds) {
    const { t0, t1 } = bd; const rnd = seeded(seed++ * 7919);
    const src = (c: 'white' | 'pink', lo: number, hi: number, vol: number, mod?: [number, number]) => {
      const s = noise(seed++ * 31, c); const a = filt('highpass', lo), b = filt('lowpass', hi); const g = bus(t0, t1, vol);
      s.connect(a); a.connect(b); b.connect(g); s.start(t0, 0); s.stop(t1 + 0.1); if (mod) lfoGain(g.gain, mod[0], vol * mod[1], t0, t1);
    };
    const tone = (f: number, vol: number, type: OscillatorType = 'sine') => { const o = ctx.createOscillator(); o.type = type; o.frequency.value = f; const g = bus(t0, t1, vol); o.connect(g); o.start(t0); o.stop(t1 + 0.1); };
    const chirps = (n: number, f0: number, vol: number) => { for (let i = 0; i < n; i++) { const t = t0 + 1 + rnd() * (t1 - t0 - 2); const o = ctx.createOscillator(); const g = ctx.createGain(); o.frequency.setValueAtTime(f0 * (1 + rnd() * 0.6), t); o.frequency.exponentialRampToValueAtTime(f0 * (1.5 + rnd()), t + 0.09); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + 0.02); g.gain.exponentialRampToValueAtTime(0.0005, t + 0.16); o.connect(g); g.connect(master); o.start(t); o.stop(t + 0.2); } };
    const clicks = (n: number, vol: number, f: number) => { for (let i = 0; i < n; i++) { const t = t0 + rnd() * (t1 - t0); const s = ctx.createBufferSource(); s.buffer = noiseBuf(ctx, 0.05, seed++, 'white'); const g = ctx.createGain(); g.gain.setValueAtTime(vol * (0.3 + rnd()), t); g.gain.exponentialRampToValueAtTime(0.0005, t + 0.04); const b = filt('bandpass', f * (0.6 + rnd()), 2); s.connect(b); b.connect(g); g.connect(master); s.start(t); } };
    switch (bd.kind) {
      case 'market': src('pink', 260, 1400, 0.16, [0.17, 0.5]); src('pink', 80, 400, 0.05, [0.07, 0.6]); tone(98, 0.01); chirps(5, 2600, 0.01); break;
      case 'lab': tone(60, 0.05); tone(120.5, 0.022); tone(180, 0.01); src('pink', 400, 2500, 0.012); clicks(10, 0.05, 3500); break;
      case 'arena': src('pink', 200, 2200, 0.2, [0.22, 0.45]); src('pink', 60, 300, 0.07); break;
      case 'confine': src('pink', 60, 700, 0.17, [0.11, 0.7]); tone(110, 0.018, 'triangle'); tone(164.8, 0.012, 'triangle'); tone(111.3, 0.014, 'triangle'); src('pink', 400, 1500, 0.04, [0.2, 0.6]); break;
      case 'council': src('pink', 50, 500, 0.05); tone(55, 0.018); clicks(5, 0.03, 1500); break;
      case 'desert': src('pink', 120, 1200, 0.17, [0.09, 0.7]); src('white', 1500, 5000, 0.012, [0.13, 0.9]); break;
      case 'forest': src('pink', 100, 900, 0.09, [0.12, 0.6]); chirps(22, 3000, 0.022); break;
      case 'camp': src('pink', 90, 700, 0.07, [0.1, 0.5]); clicks(60, 0.07, 2200); src('pink', 500, 3000, 0.02, [4, 0.8]); break;
      case 'orbit': tone(55, 0.05); tone(82.4, 0.03); src('pink', 40, 200, 0.06); break;
      case 'parade': src('pink', 200, 1500, 0.1, [0.2, 0.4]); break;
    }
  }
  // ---- one-shot effects
  for (const e of def.sfx) {
    const v = e.v ?? 1, t = e.t;
    const env = (g: GainNode, peak: number, dec: number) => { g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(peak * v, t + 0.006); g.gain.exponentialRampToValueAtTime(0.0003, t + dec); };
    const burst = (f: number, q: number, type: BiquadFilterType, peak: number, dec: number, attack = 0) => { const s = ctx.createBufferSource(); s.buffer = noiseBuf(ctx, dec + 0.2, Math.floor(t * 1000) + Math.floor(f), 'white'); const b = filt(type, f, q); const g = ctx.createGain(); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(peak * v, t + 0.005 + attack); g.gain.exponentialRampToValueAtTime(0.0003, t + dec); s.connect(b); b.connect(g); g.connect(master); s.start(t); s.stop(t + dec + 0.2); };
    const ping = (f: number, peak: number, dec: number, delay = 0) => { const o = ctx.createOscillator(); o.frequency.value = f; const g = ctx.createGain(); const tt = t + delay; g.gain.setValueAtTime(0, tt); g.gain.linearRampToValueAtTime(peak * v, tt + 0.004); g.gain.exponentialRampToValueAtTime(0.0003, tt + dec); o.connect(g); g.connect(master); o.start(tt); o.stop(tt + dec + 0.1); };
    switch (e.kind) {
      case 'drum': { const o = ctx.createOscillator(); o.frequency.setValueAtTime(110, t); o.frequency.exponentialRampToValueAtTime(48, t + 0.25); const g = ctx.createGain(); env(g, 0.5, 0.55); o.connect(g); g.connect(master); o.start(t); o.stop(t + 0.7); burst(900, 0.8, 'bandpass', 0.12, 0.08); break; }
      case 'thud': { const o = ctx.createOscillator(); o.frequency.setValueAtTime(90, t); o.frequency.exponentialRampToValueAtTime(40, t + 0.2); const g = ctx.createGain(); env(g, 0.5, 0.4); o.connect(g); g.connect(master); o.start(t); o.stop(t + 0.5); burst(300, 0.7, 'lowpass', 0.2, 0.12); break; }
      case 'swish': { const s = ctx.createBufferSource(); s.buffer = noiseBuf(ctx, 0.6, Math.floor(t * 100), 'white'); const b = filt('bandpass', 600, 1.4); b.frequency.setValueAtTime(500, t - 0.25); b.frequency.exponentialRampToValueAtTime(4200, t + 0.12); const g = ctx.createGain(); g.gain.setValueAtTime(0, t - 0.25); g.gain.linearRampToValueAtTime(0.28 * v, t - 0.05); g.gain.exponentialRampToValueAtTime(0.0003, t + 0.25); s.connect(b); b.connect(g); g.connect(master); s.start(t - 0.25); s.stop(t + 0.4); break; }
      case 'shatter': { burst(5200, 0.6, 'highpass', 0.34, 0.9); burst(2400, 1, 'bandpass', 0.2, 0.5); const r = seeded(Math.floor(t * 77)); for (let i = 0; i < 14; i++) ping(2200 + r() * 5200, 0.08, 0.12 + r() * 0.3, r() * 0.7); ping(180, 0.3, 0.25); break; }
      case 'note': { for (const [m, a, d] of [[1, 0.2, 6], [2.756, 0.07, 3.6], [5.4, 0.03, 2], [0.5, 0.05, 7]] as number[][]) ping(440 * m, a, d); break; }
      case 'step': { burst(220, 0.9, 'lowpass', 0.22, 0.1); burst(1400, 1, 'bandpass', 0.05, 0.05); break; }
      case 'cheer': { const s = ctx.createBufferSource(); s.buffer = noiseBuf(ctx, 3.2, Math.floor(t * 9), 'pink'); const a = filt('bandpass', 900, 0.5); const g = ctx.createGain(); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(0.42 * v, t + 0.5); g.gain.exponentialRampToValueAtTime(0.001, t + 3); s.connect(a); a.connect(g); g.connect(master); s.start(t); s.stop(t + 3.2); break; }
      case 'paper': { burst(3000, 0.5, 'highpass', 0.14, 0.35, 0.06); burst(1200, 1, 'bandpass', 0.07, 0.25, 0.1); break; }
      case 'bell': { for (const [m, a, d] of [[1, 0.16, 4], [2.4, 0.08, 3], [3.9, 0.04, 2]] as number[][]) ping(660 * m, a, d); break; }
    }
  }
  return ctx.startRendering();
}
