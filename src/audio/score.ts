import { hash } from '../core/math';
import { LipSync } from '../anim/lipsync';

/**
 * Original orchestral score, synthesised procedurally (D minor) and rendered OFFLINE into an AudioBuffer.
 * Rendering offline makes playback frame-exact: pause, seek and restart are sample-accurate and the
 * music is locked to the scene timeline (hits on the head-raise, the light ignition, the final flash).
 */
type C = BaseAudioContext;
const mtof = (n: number) => 440 * Math.pow(2, (n - 69) / 12);

function noiseBuf(ctx: C, secs = 3): AudioBuffer {
  const b = ctx.createBuffer(1, ctx.sampleRate * secs, ctx.sampleRate);
  const d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = hash(i * 0.37) * 2 - 1 + (Math.random() * 2 - 1) * 0;
  return b;
}
function reverbIR(ctx: C, secs: number, decay: number): AudioBuffer {
  const b = ctx.createBuffer(2, ctx.sampleRate * secs, ctx.sampleRate);
  for (let c = 0; c < 2; c++) { const d = b.getChannelData(c); for (let i = 0; i < d.length; i++) d[i] = (hash(i * 0.713 + c * 91.7) * 2 - 1) * Math.pow(1 - i / d.length, decay); }
  return b;
}

class Kit {
  noise: AudioBuffer;
  constructor(public ctx: C, public dry: AudioNode, public wet: AudioNode) { this.noise = noiseBuf(ctx); }
  private env(g: GainNode, t0: number, dur: number, a: number, r: number, vol: number) {
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(vol, t0 + a);
    g.gain.setValueAtTime(vol, Math.max(t0 + a, t0 + dur - r));
    g.gain.linearRampToValueAtTime(0.0001, t0 + dur);
  }
  private route(n: AudioNode, wet: number, dest: AudioNode = this.dry) {
    n.connect(dest);
    if (wet > 0) { const g = this.ctx.createGain(); g.gain.value = wet; n.connect(g); g.connect(this.wet); }
  }
  /** Section strings: detuned saws, slow bow attack, vibrato */
  strings(t0: number, dur: number, notes: number[], vol: number, cutoff = 2200, attack = 0.9, release = 1.2, trem = 0) {
    const ctx = this.ctx;
    const out = ctx.createGain(); this.env(out, t0, dur, attack, release, vol);
    const lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = cutoff; lp.Q.value = 0.4;
    out.connect(lp); this.route(lp, 0.4);
    if (trem > 0) { const l = ctx.createOscillator(), lg = ctx.createGain(); l.frequency.value = trem; lg.gain.value = vol * 0.4; l.connect(lg); lg.connect(out.gain); l.start(t0); l.stop(t0 + dur); }
    for (const n of notes) for (const dt of [-8, 0, 8]) {
      const o = ctx.createOscillator(); o.type = 'sawtooth'; o.frequency.value = mtof(n); o.detune.value = dt;
      const v = ctx.createOscillator(), vg = ctx.createGain(); v.frequency.value = 5.2 + hash(n + dt) * 0.8; vg.gain.value = 6; v.connect(vg); vg.connect(o.detune); v.start(t0); v.stop(t0 + dur);
      const g = ctx.createGain(); g.gain.value = 0.11 / notes.length * 3; o.connect(g); g.connect(out); o.start(t0); o.stop(t0 + dur);
    }
  }
  brass(t0: number, dur: number, notes: number[], vol: number, bright = 2600) {
    const ctx = this.ctx;
    const out = ctx.createGain(); this.env(out, t0, dur, 0.14, Math.min(0.9, dur * 0.4), vol);
    const lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.Q.value = 1.2;
    lp.frequency.setValueAtTime(400, t0); lp.frequency.exponentialRampToValueAtTime(bright, t0 + 0.28); lp.frequency.exponentialRampToValueAtTime(bright * 0.55, t0 + dur);
    out.connect(lp); this.route(lp, 0.35);
    for (const n of notes) {
      for (const [type, dt, gain] of [['sawtooth', 0, 0.12], ['sawtooth', 6, 0.1], ['square', -1200, 0.04]] as const) {
        const o = ctx.createOscillator(); o.type = type; o.frequency.value = mtof(n); o.detune.value = dt === -1200 ? -1200 : dt;
        const g = ctx.createGain(); g.gain.value = gain * 3 / notes.length; o.connect(g); g.connect(out); o.start(t0); o.stop(t0 + dur);
      }
    }
  }
  choir(t0: number, dur: number, notes: number[], vol: number) {
    const ctx = this.ctx;
    const out = ctx.createGain(); this.env(out, t0, dur, 1.4, 1.6, vol);
    this.route(out, 0.8);
    for (const n of notes) {
      const o = ctx.createOscillator(); o.type = 'sawtooth'; o.frequency.value = mtof(n);
      const v = ctx.createOscillator(), vg = ctx.createGain(); v.frequency.value = 5.6; vg.gain.value = 9; v.connect(vg); vg.connect(o.detune); v.start(t0); v.stop(t0 + dur);
      for (const [f, q, gn] of [[700, 7, 1.0], [1150, 9, 0.6], [2600, 10, 0.25]] as const) {
        const bp = ctx.createBiquadFilter(); bp.type = 'bandpass'; bp.frequency.value = f; bp.Q.value = q;
        const g = ctx.createGain(); g.gain.value = gn * 1.4 / notes.length; o.connect(bp); bp.connect(g); g.connect(out);
      }
      o.start(t0); o.stop(t0 + dur);
    }
  }
  timp(t: number, note: number, vol: number) {
    const ctx = this.ctx, f = mtof(note);
    const o = ctx.createOscillator(); o.type = 'sine'; o.frequency.setValueAtTime(f * 1.9, t); o.frequency.exponentialRampToValueAtTime(f, t + 0.12);
    const g = ctx.createGain(); g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.001, t + 1.5);
    o.connect(g); this.route(g, 0.3); o.start(t); o.stop(t + 1.6);
    const n = ctx.createBufferSource(); n.buffer = this.noise;
    const lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 420;
    const ng = ctx.createGain(); ng.gain.setValueAtTime(vol * 0.9, t); ng.gain.exponentialRampToValueAtTime(0.001, t + 0.12);
    n.connect(lp); lp.connect(ng); this.route(ng, 0.2); n.start(t); n.stop(t + 0.2);
  }
  boom(t: number, vol: number) {
    const ctx = this.ctx;
    const o = ctx.createOscillator(); o.type = 'sine'; o.frequency.setValueAtTime(90, t); o.frequency.exponentialRampToValueAtTime(28, t + 2.2);
    const g = ctx.createGain(); g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.001, t + 3.2);
    o.connect(g); this.route(g, 0.25); o.start(t); o.stop(t + 3.3);
  }
  crash(t: number, vol: number, dur = 3.6) {
    const ctx = this.ctx;
    const n = ctx.createBufferSource(); n.buffer = this.noise; n.loop = true;
    const hp = ctx.createBiquadFilter(); hp.type = 'highpass'; hp.frequency.value = 3200;
    const g = ctx.createGain(); g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.001, t + dur);
    n.connect(hp); hp.connect(g); this.route(g, 0.5); n.start(t); n.stop(t + dur);
  }
  riser(t0: number, t1: number, vol: number, f0 = 300, f1 = 7000) {
    const ctx = this.ctx;
    const n = ctx.createBufferSource(); n.buffer = this.noise; n.loop = true;
    const bp = ctx.createBiquadFilter(); bp.type = 'bandpass'; bp.Q.value = 1.6;
    bp.frequency.setValueAtTime(f0, t0); bp.frequency.exponentialRampToValueAtTime(f1, t1);
    const g = ctx.createGain(); g.gain.setValueAtTime(0.0001, t0); g.gain.exponentialRampToValueAtTime(vol, t1 - 0.05); g.gain.linearRampToValueAtTime(0, t1);
    n.connect(bp); bp.connect(g); this.route(g, 0.4); n.start(t0); n.stop(t1);
  }
  pluck(t: number, midi: number, vol: number) {
    const ctx = this.ctx;
    for (const [type, mul, gn] of [['triangle', 1, 1], ['sine', 2, 0.4]] as const) {
      const o = ctx.createOscillator(); o.type = type; o.frequency.value = mtof(midi) * mul;
      const g = ctx.createGain(); g.gain.setValueAtTime(vol * gn, t); g.gain.exponentialRampToValueAtTime(0.001, t + 1.1);
      o.connect(g); this.route(g, 0.55); o.start(t); o.stop(t + 1.2);
    }
  }
  wind(t0: number, dur: number, vol: number) {
    const ctx = this.ctx;
    const n = ctx.createBufferSource(); n.buffer = this.noise; n.loop = true;
    const bp = ctx.createBiquadFilter(); bp.type = 'bandpass'; bp.Q.value = 0.8;
    for (let t = t0; t < t0 + dur; t += 1.5) bp.frequency.setTargetAtTime(250 + hash(t * 1.3) * 650, t, 0.8);
    const g = ctx.createGain(); g.gain.setValueAtTime(0.0001, t0); g.gain.linearRampToValueAtTime(vol, t0 + 3);
    for (let t = t0 + 3; t < t0 + dur; t += 2) g.gain.setTargetAtTime(vol * (0.5 + hash(t) * 0.8), t, 0.9);
    n.connect(bp); bp.connect(g); this.route(g, 0.3); n.start(t0); n.stop(t0 + dur);
  }
  crackle(t0: number, t1: number, vol: number) {
    const ctx = this.ctx;
    for (let t = t0, i = 0; t < t1; t += 0.05 + hash(i * 3.3) * 0.28, i++) {
      const n = ctx.createBufferSource(); n.buffer = this.noise;
      const hp = ctx.createBiquadFilter(); hp.type = 'highpass'; hp.frequency.value = 2500 + hash(i) * 3000;
      const g = ctx.createGain(); g.gain.setValueAtTime(vol * (0.3 + hash(i + 9) * 0.7), t); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.012 + hash(i + 2) * 0.02);
      n.connect(hp); hp.connect(g); this.route(g, 0.1); n.start(t, hash(i) * 2, 0.05);
    }
  }
}

export interface ScoreCues { dStart: number; dEnd: number; flashIgnite: number; flashEnd: number; duration: number }

export async function renderMusic(cues: ScoreCues, sr = 22050): Promise<AudioBuffer> {
  const len = Math.ceil((cues.duration + 2.2) * sr);
  const ctx = new OfflineAudioContext(2, len, sr);
  const master = ctx.createGain();
  const comp = ctx.createDynamicsCompressor(); comp.threshold.value = -16; comp.ratio.value = 3.5; comp.attack.value = 0.01; comp.release.value = 0.25;
  const wetIn = ctx.createGain(); const conv = ctx.createConvolver(); conv.buffer = reverbIR(ctx, 3.8, 2.6);
  const wetOut = ctx.createGain(); wetOut.gain.value = 0.55; wetIn.connect(conv); conv.connect(wetOut);
  // music bus (ducked under the dialogue)
  const bus = ctx.createGain(); bus.connect(master); wetOut.connect(master);
  const lim = ctx.createWaveShaper(); const lc = new Float32Array(1024); for (let i = 0; i < 1024; i++) { const x = i / 512 - 1; lc[i] = Math.tanh(x * 1.1) * 0.95; } lim.curve = lc;
  master.connect(comp); comp.connect(lim); lim.connect(ctx.destination);
  const k = new Kit(ctx, bus, wetIn);
  const { dStart, dEnd, flashIgnite: hit, flashEnd: fin, duration } = cues;

  // ducking automation
  bus.gain.setValueAtTime(1, 0);
  bus.gain.setValueAtTime(1, dStart - 0.6); bus.gain.linearRampToValueAtTime(0.52, dStart + 0.3);
  bus.gain.setValueAtTime(0.52, dEnd - 3.4); bus.gain.linearRampToValueAtTime(0.8, dEnd - 0.2); bus.gain.linearRampToValueAtTime(1, fin);
  master.gain.setValueAtTime(0.5, 0); master.gain.setValueAtTime(0.5, duration - 2.2); master.gain.linearRampToValueAtTime(0, duration + 1.6);

  // ---------- 0–5  silent hall: drone, wind, torches, slow heartbeat ----------
  k.wind(0, duration - 3, 0.06);
  k.crackle(0, hit, 0.05); k.crackle(hit, duration - 1, 0.08);
  k.strings(0, 13, [38, 45], 0.2, 520, 3.2, 3);
  k.strings(3, 9, [93, 98], 0.04, 4200, 2.8, 3, 5.5);
  k.timp(1.1, 38, 0.5); k.timp(3.1, 38, 0.55); k.timp(5.1, 38, 0.6);
  // ---------- 5–11.5 dolly: pizzicato ostinato in Dm + low brass ----------
  const arp = [50, 53, 57, 62, 57, 53, 50, 57];
  for (let i = 0, t = 5; t < 15.4; i++, t += 0.41) k.pluck(t, arp[i % arp.length] + (i % 16 >= 8 ? 0 : 0), 0.07 + Math.min(0.1, (t - 5) * 0.012));
  k.brass(7.5, 5.5, [38, 45], 0.2, 900);
  k.choir(8.5, 7, [62, 69, 74], 0.13);
  for (let t = 5.5; t < 11.5; t += 1.6) k.timp(t, 38, 0.32 + (t - 5.5) * 0.04);
  // ---------- 11.5–15.5 tremolo strings + timpani roll → close-up ----------
  k.strings(11.5, 5.4, [62, 65, 69, 74], 0.16, 3600, 1.8, 0.4, 9);
  for (let t = 12.2; t < 15.5; t += 0.14) k.timp(t, 38, 0.1 + (t - 12.2) * 0.1);
  k.riser(12.2, 15.5, 0.12, 500, 6000);
  // ---------- 15.5–18.7 held breath: heartbeat, rising harmonics, riser ----------
  k.strings(15, 4, [81, 86], 0.07, 5200, 2.5, 0.2, 6);
  for (let t = 15.9; t < hit - 0.2; t += 0.95 - (t - 15.9) * 0.1) { k.timp(t, 36, 0.5); k.timp(t + 0.24, 36, 0.35); }
  k.riser(16.4, hit - 0.12, 0.18, 400, 9000);
  // ---------- 18.7 IGNITION: tutti chord Dm + boom + crash ----------
  k.boom(hit, 0.95); k.crash(hit, 0.28, 4); k.timp(hit, 38, 0.9); k.timp(hit, 50, 0.6);
  k.brass(hit, 3.6, [38, 45, 50, 53, 57], 0.34, 3000);
  k.strings(hit, 8, [50, 57, 62, 65, 69, 74, 77], 0.22, 3800, 0.15, 2.4);
  k.choir(hit, 8, [62, 69, 74, 77], 0.2);
  // ---------- 19.9–25.4 theme A (hero-dark) ----------
  const melody: [number, number, number][] = [[hit + 1.2, 74, 1.4], [hit + 2.6, 77, 0.7], [hit + 3.3, 76, 0.65], [hit + 3.95, 74, 1.4], [hit + 5.35, 72, 0.65], [hit + 6.0, 70, 0.7], [hit + 6.7, 69, 2.2]];
  for (const [t, n, d] of melody) { k.brass(t, d + 0.25, [n, n - 12], 0.26, 2800); k.strings(t, d + 0.4, [n, n - 5], 0.1, 3000, 0.1, 0.4); }
  k.strings(hit + 1.2, 2.9, [38, 50, 57, 62], 0.2, 1800, 0.2, 0.6);      // Dm
  k.strings(hit + 4.0, 2.6, [34, 46, 53, 58], 0.2, 1800, 0.2, 0.6);      // Bb
  k.strings(hit + 6.6, 3.6, [33, 45, 52, 61], 0.17, 1800, 0.2, 1.2);     // A
  for (let t = hit + 1.2; t < dStart; t += 0.8333) k.timp(t, 38, 0.28 + 0.22 * ((t - hit) % 3.33 < 0.1 ? 1 : 0));
  // ---------- dialogue underscore (dStart → dEnd): sparse, dark, ducked ----------
  k.strings(dStart - 0.4, 5.6, [38, 50, 57, 65], 0.15, 1500, 1.4, 1.4);
  k.strings(dStart + 5, 4.4, [34, 46, 53, 62], 0.15, 1500, 1.2, 1.2);
  k.strings(dStart + 9, dEnd - dStart - 8.2 + 0.4, [33, 45, 52, 61, 69], 0.22, 2400, 3.5, 0.8, 4.5);
  [62, 69, 65, 62, 69, 74, 65, 61].forEach((n, i) => k.pluck(dStart + 0.8 + i * 1.55, n, 0.07));
  for (let t = dStart + 0.5; t < dEnd - 1; t += 2.0) k.timp(t, 38, 0.24);
  k.choir(dStart + 8.5, dEnd - dStart - 8, [57, 64, 69], 0.1);
  k.riser(dEnd - 2.6, fin - 0.05, 0.14, 500, 8000);
  for (let t = fin - 1.1; t < fin; t += 0.11) k.timp(t, 38, 0.2 + (t - fin + 1.1) * 0.5);
  // ---------- 38.6 finale: flash + theme (major lift) over the planet ----------
  k.boom(fin, 1); k.crash(fin, 0.3, 4.5); k.timp(fin, 38, 0.95); k.timp(fin, 45, 0.5);
  k.brass(fin, 5.6, [38, 45, 50, 54, 57], 0.32, 3200);
  k.strings(fin, 8, [50, 57, 62, 66, 69, 74, 78], 0.22, 4200, 0.2, 2.6);
  k.choir(fin, 8, [62, 66, 69, 74], 0.22);
  const fm: [number, number, number][] = [[fin + 0.4, 74, 1.8], [fin + 2.2, 78, 0.9], [fin + 3.1, 81, 1.7], [fin + 4.8, 74, 2.8]];
  for (const [t, n, d] of fm) { k.brass(t, d, [n, n - 12], 0.26, 3000); k.strings(t, d + 0.3, [n, n - 7], 0.12, 3600, 0.1, 0.5); }
  for (let t = fin + 1.2; t < fin + 4.4; t += 0.833) k.pluck(t, [62, 66, 69, 74][Math.floor((t - fin) / 0.833) % 4] + 12, 0.07);
  k.timp(duration - 0.9, 38, 0.8); k.crash(duration - 0.9, 0.12, 3);
  return ctx.startRendering();
}

/** Formant "voice" – locked to the lip-sync keys, used when no speech-synthesis voice is available. */
export async function renderFormantVoice(ls: LipSync, t0: number, duration: number, sr = 22050, f0 = 74): Promise<AudioBuffer> {
  const ctx = new OfflineAudioContext(1, Math.ceil((t0 + duration + 2.2) * sr), sr);
  const out = ctx.createGain(); out.gain.value = 0;
  const conv = ctx.createConvolver(); conv.buffer = reverbIR(ctx, 2.4, 2.8);
  const wet = ctx.createGain(); wet.gain.value = 0.35;
  const ws = ctx.createWaveShaper(); const curve = new Float32Array(256); for (let i = 0; i < 256; i++) { const x = i / 128 - 1; curve[i] = Math.tanh(x * 2.2); } ws.curve = curve;
  out.connect(ws); ws.connect(ctx.destination); ws.connect(conv); conv.connect(wet); wet.connect(ctx.destination);
  const src = ctx.createOscillator(); src.type = 'sawtooth';
  const sub = ctx.createOscillator(); sub.type = 'sine';
  const subG = ctx.createGain(); subG.gain.value = 0.5; sub.connect(subG);
  const bank = [0, 1, 2].map(i => { const b = ctx.createBiquadFilter(); b.type = 'bandpass'; b.Q.value = [6, 9, 12][i]; const g = ctx.createGain(); g.gain.value = [1.0, 0.7, 0.3][i]; src.connect(b); subG.connect(b); b.connect(g); g.connect(out); return b; });
  const F: Record<string, [number, number, number]> = { a: [800, 1200, 2500], e: [500, 1900, 2500], i: [300, 2300, 3000], o: [500, 900, 2400], u: [320, 800, 2400] };
  const text = ls.text.toLowerCase();
  src.frequency.setValueAtTime(f0, t0); sub.frequency.setValueAtTime(f0 / 2, t0);
  [...text].forEach((ch, i) => {
    const t = t0 + ls.keys[i].t, open = ls.keys[i].open;
    const v = 'aàeèéiìoòuù'.includes(ch) ? 'aaeeeiioouu'['aàeèéiìoòuù'.indexOf(ch)] : '';
    const fm = F[v] ?? [420, 1500, 2500];
    bank.forEach((b, j) => b.frequency.setTargetAtTime(fm[j], t, 0.03));
    out.gain.setTargetAtTime(open > 0.05 ? 0.2 * (0.3 + open) : 0.0, t, 0.02);
    const sent = Math.floor((ls.keys[i].t) / (duration / 3));
    const pitch = f0 * (1 + 0.05 * Math.sin(ls.keys[i].t * 1.7)) * (1 - 0.06 * ((ls.keys[i].t % (duration / 3)) / (duration / 3)));
    src.frequency.setTargetAtTime(pitch, t, 0.05); sub.frequency.setTargetAtTime(pitch / 2, t, 0.05); void sent;
  });
  src.start(t0); sub.start(t0); src.stop(t0 + duration + 0.2); sub.stop(t0 + duration + 0.2);
  return ctx.startRendering();
}

/** several lines (different speakers) mixed into one mono buffer */
export async function renderFormantLines(lines: { ls: LipSync; t0: number; f0: number }[], sr = 22050): Promise<AudioBuffer> {
  const bufs = await Promise.all(lines.map(l => renderFormantVoice(l.ls, l.t0, l.ls.duration, sr, l.f0)));
  const len = Math.max(...bufs.map(b => b.length));
  const out = new AudioBuffer({ length: len, sampleRate: sr, numberOfChannels: 1 });
  const d = out.getChannelData(0);
  for (const b of bufs) { const c = b.getChannelData(0); for (let i = 0; i < c.length; i++) d[i] += c[i]; }
  return out;
}
