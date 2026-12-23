import { LipSync, estimateSpeech } from '../anim/lipsync';
import { idleLayer } from '../anim/idle';
import { renderFormantLines, renderMusic } from '../audio/score';
import { renderAmbience } from '../audio/ambience';
import { soundPlan } from './soundplan';
import { Tts } from '../audio/voice';
import { getBible, onBibleChange } from '../bible/store';
import { createRig, AnyRig } from '../characters';
import { applyLife } from '../anim/life';
import { clamp, noise, smooth } from '../core/math';
import { sample } from '../core/tracks';
import { addPose, makePose, Pose } from '../rig/pose';
import { Cam, project } from './camera';
import { DOOM_WORLD } from './hall';
import { renderHall, renderHallFx } from './hall';
import { Hall3D } from './hall3d';
import { renderPlanet, renderSpace } from './planet';
import { D_END, SceneDef, Move } from './pilot';
import { Vetrata3D } from './vetrata3d';
import { crowdsReady } from './crowd';
import { Stage3D } from './stage3d';
import type { Set3D } from './set3d';

export type VoiceMode = 'auto' | 'rec' | 'tts' | 'formant' | 'off';
type RecEntry = { t0: number; file: string; dur: number };
let manifestP: Promise<Record<string, RecEntry[]>> | null = null;
const loadManifest = () => (manifestP ??= fetch(import.meta.env.BASE_URL + 'audio/manifest.json').then(r => (r.ok ? (r.json() as Promise<Record<string, RecEntry[]>>) : ({} as Record<string, RecEntry[]>))).catch(() => ({} as Record<string, RecEntry[]>)));
export const CHAPTERS: [number, string][] = [[0, 'Panoramica'], [5, 'Avanzata'], [11.5, 'Primo piano'], [15.5, 'Il risveglio'], [18.7, 'La luce'], [20, 'Il regno'], [25.7, 'Il discorso'], [38.6, 'Il pianeta']];

export class ScenePlayer {
  readonly el: HTMLElement;
  t = 0; playing = false;
  voiceMode: VoiceMode = 'auto';
  muted = false;
  onTick?: (t: number, playing: boolean) => void;
  onStatus?: (s: string) => void;

  private gl!: HTMLCanvasElement; private hall3d: Set3D | null = null;
  private bg!: HTMLCanvasElement; private fx!: HTMLCanvasElement; private bgc!: CanvasRenderingContext2D; private fxc!: CanvasRenderingContext2D;
  private world!: HTMLElement; private charBox!: HTMLElement; private stage!: HTMLElement;
  private insertEl!: HTMLElement; private flashEl!: HTMLElement; private titleEl!: HTMLElement; private lowerEl!: HTMLElement; private subsEl!: HTMLElement; private endEl!: HTMLElement; private fadeEl!: HTMLElement;
  private rig!: AnyRig;
  private extraRigs: { rig: AnyRig; e: NonNullable<SceneDef['extras']>[number] }[] = [];
  private W = 0; private H = 0; private dpr = 1;
  private raf = 0; private last = 0;
  private lines: { t0: number; char: string; who: string; text: string; rate: number; pitch: number; kind: 'm' | 'f'; f0: number; ls: LipSync }[] = [];
  private spoken = new Set<number>();
  private rec: (AudioBuffer | null)[] = []; private amb: AudioBuffer | null = null; private recSrcs: AudioBufferSourceNode[] = []; private recGain: GainNode | null = null; private ambSrc: AudioBufferSourceNode | null = null;
  hasRec = false;
  private shadowEls: HTMLElement[] = [];
  private tts = new Tts();
  private ac: AudioContext | null = null;
  private music: AudioBuffer | null = null; private formant: AudioBuffer | null = null;
  private musicSrc: AudioBufferSourceNode | null = null; private formantSrc: AudioBufferSourceNode | null = null;
  private masterGain: GainNode | null = null; private formantGain: GainNode | null = null;
  private sentences: { t0: number; t1: number; text: string; who: string }[] = [];
  private disposers: (() => void)[] = [];
  private lowPerf = false;
  private frameTimes: number[] = [];

  constructor(root: HTMLElement, public def: SceneDef) {
    this.el = root;
    const src = def.lines ?? [{ ...def.dialogue, char: def.char ?? 'valdrek' }];
    this.lines = src.map(l => ({ ...l, kind: l.kind ?? 'm', f0: l.f0 ?? 74, ls: new LipSync(l.text, estimateSpeech(l.text, l.rate + 0.12)) }));
    this.buildSentences();
    this.build();
    this.disposers.push(onBibleChange(() => this.rebuildRig()));
    this.resize();
    const ro = new ResizeObserver(() => this.resize()); ro.observe(this.stage); this.disposers.push(() => ro.disconnect());
    this.renderAt(0); void crowdsReady().then(() => { if (!this.playing) this.renderAt(this.t); });
    void loadManifest().then(m => { const e = m[def.id]; if (e && e.length === this.lines.length) { this.hasRec = true; this.onStatus?.(''); } });
  }

  private get cid() { return this.def.char ?? 'valdrek'; }
  private get dStart() { return this.lines[0].t0; }
  private get dEndAll() { const l = this.lines[this.lines.length - 1]; return l.t0 + l.ls.duration; }

  private buildSentences() {
    this.sentences = [];
    this.lines.forEach((ln, li) => {
      const { text, ls } = ln;
      const parts = text.match(/[^.!?]+[.!?]/g) ?? [text];
      let idx = 0;
      const mine = parts.map(p => {
        const start = text.indexOf(p, idx); idx = start + p.length;
        const a = ls.charTime[start] ?? 0, b = ls.charTime[Math.min(idx, ls.charTime.length - 1)] ?? ls.duration;
        return { t0: ln.t0 + a, t1: ln.t0 + b + 0.35, text: p.trim(), who: ln.who };
      });
      const next = this.lines[li + 1]?.t0 ?? 1e9;
      mine[mine.length - 1].t1 = Math.min(ln.t0 + ls.duration + 0.9, next - 0.05);
      this.sentences.push(...mine);
    });
  }

  /** mouth state of whoever speaks as `char` at scene time t */
  private mouthOf(char: string, t: number) {
    for (const l of this.lines) if (l.char === char) { const m = l.ls.at(t - l.t0); if (m.active) return m; }
    return { open: 0, round: 0, active: false };
  }

  private build() {
    this.el.innerHTML = `
      <div class="stage" tabindex="0" aria-label="Scena: ${this.def.title}">
        <div class="world">
          <canvas class="gl"></canvas><canvas class="bg"></canvas><div class="charbox"></div><canvas class="fx"></canvas>
        </div>
        <div class="grade"></div><div class="flash"></div><div class="fade"></div>
        <div class="bars top"></div><div class="bars bot"></div>
        <div class="insert"></div><div class="titlecard"></div><div class="lower"></div><div class="endcard"></div><div class="subs"></div>
        <div class="statusline" role="status"></div>
      </div>`;
    const q = <T extends HTMLElement>(s: string) => this.el.querySelector(s) as T;
    this.stage = q('.stage'); this.world = q('.world');
    this.gl = q('.gl'); this.bg = q('.bg');
    try { this.hall3d = this.def.set === 'vetrata' ? new Vetrata3D(this.gl, { parade: !!this.def.parade }) : this.def.set === 'stage' ? new Stage3D(this.gl, this.def.presets!) : new Hall3D(this.gl); } catch (e) { console.warn('WebGL non disponibile, uso il fallback 2D', e); this.hall3d = null; this.gl.style.display = 'none'; }
     this.fx = q('.fx'); this.charBox = q('.charbox');
    this.bgc = this.bg.getContext('2d')!; this.fxc = this.fx.getContext('2d')!;
    this.insertEl = q('.insert'); this.flashEl = q('.flash'); this.titleEl = q('.titlecard'); this.lowerEl = q('.lower'); this.subsEl = q('.subs'); this.endEl = q('.endcard'); this.fadeEl = q('.fade');
    this.rebuildRig();
  }

  private rebuildRig() {
    this.charBox.innerHTML = ''; this.shadowEls = [];
    const mkShadow = () => { const d = document.createElement('div'); d.style.cssText = 'position:absolute;left:0;top:0;width:100px;height:100px;border-radius:50%;background:radial-gradient(closest-side,rgba(20,14,10,.55),rgba(20,14,10,0));pointer-events:none;display:none'; this.charBox.appendChild(d); this.shadowEls.push(d); };
    if (this.def.shadows) for (let i = 0; i <= (this.def.extras?.length ?? 0); i++) mkShadow();
    this.rig = createRig(this.cid as any);
    this.rig.svg.style.cssText = 'position:absolute;left:0;top:0;width:400px;height:800px;transform-origin:0 0;overflow:visible';
    this.charBox.appendChild(this.rig.svg);
    this.extraRigs = (this.def.extras ?? []).map(e => { const rig = createRig(e.char as any); rig.svg.style.cssText = 'position:absolute;left:0;top:0;width:400px;height:800px;transform-origin:0 0;overflow:visible'; this.charBox.insertBefore(rig.svg, this.rig.svg); return { rig, e }; });
    if (this.W) this.renderAt(this.t);
  }

  resize() {
    const r = this.stage.getBoundingClientRect();
    if (!r.width) return;
    this.dpr = Math.min(window.devicePixelRatio || 1, this.lowPerf ? 1 : 2);
    this.W = r.width; this.H = r.height;
    for (const c of [this.bg, this.fx]) { c.width = Math.round(this.W * this.dpr); c.height = Math.round(this.H * this.dpr); c.style.width = this.W + 'px'; c.style.height = this.H + 'px'; }
    this.hall3d?.resize(this.W, this.H, this.dpr); this.gl.style.width = this.W + 'px'; this.gl.style.height = this.H + 'px';
    this.bgc.setTransform(this.dpr, 0, 0, this.dpr, 0, 0); this.fxc.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
    this.stage.style.setProperty('--u', this.W / 1280 + '');
    this.renderAt(this.t);
  }

  // ------------------------------------------------------------------ rendering
  camAt(t: number): Cam {
    const c = this.def.camera;
    const shake = 0.5 + (t > 11 && t < 19.5 ? 0.35 : 0);
    return {
      x: c.x.at(t) + noise(t * 0.9, 1) * 0.04 * shake, y: c.y.at(t) + noise(t * 0.8, 2) * 0.03 * shake,
      z: c.z.at(t), f: c.f.at(t), tilt: c.tilt.at(t), roll: c.roll.at(t) + noise(t * 0.5, 3) * 0.12 * shake,
    };
  }

  /** drawn textures (crowds, creatures) are decoded asynchronously */
  readonly ready = crowdsReady;

  /** Pure render of the frame at time t (no audio side effects). */
  renderAt(t: number) {
    if (!this.W) return;
    const { W, H, def } = this;
    const lit = def.lit.at(t);
    const inHall = def.planetUntil !== undefined ? t >= def.planetUntil : t < (def.worldSwitch ?? 1e9);
    const cam = this.camAt(t);
    const flash = def.flash.at(t);

    this.world.style.transform = `rotate(${cam.roll.toFixed(3)}deg) scale(1.03)`;
    this.bgc.save();
    if (inHall) {
      const near = this.def.set && this.def.set !== 'hall' ? 0 : clamp((cam.z - ((this.def.anchor?.z ?? 60) - 7)) / 5);
      const blur = near > 0.05 ? `blur(${(near * 5).toFixed(1)}px)` : '';
      if (this.hall3d) {
        this.gl.style.display = ''; this.bg.style.display = 'none';
        this.hall3d.render(cam, t, lit, { fx: def.fx?.at(t) ?? 0, preset: [...(def.cuts ?? [])].reverse().find(c => t >= c.t)?.preset ?? def.presets?.[0] });
        this.fxc.clearRect(0, 0, W, H);
        this.gl.style.filter = blur;
      } else {
        this.bg.style.display = '';
        if (this.def.set && this.def.set !== 'hall') { const g = this.bgc.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#4a78b8'); g.addColorStop(0.6, '#f4c896'); g.addColorStop(1, '#d9c3a0'); this.bgc.fillStyle = g; this.bgc.fillRect(0, 0, W, H); } else
        renderHall(this.bgc, { cam, W, H, t, lit });
        renderHallFx(this.fxc, { cam, W, H, t, lit });
        this.bg.style.filter = blur;
      }
      this.placeExtras(t, cam, lit);
      this.placeDoom(t, cam, lit);
      if (this.cid === 'valdrek') this.doomGlow(t, cam);
      this.charBox.style.display = '';
    } else {
      this.charBox.style.display = 'none';
      this.gl.style.display = 'none'; this.bg.style.display = ''; this.bg.style.filter = '';
      const pc = def.planetCam!;
      renderSpace(this.bgc, W, H, t, W * pc.cx.at(t), H * pc.cy.at(t), pc.zoom.at(t), 1);
      renderPlanet(this.bgc, W, H, t, pc.zoom.at(t), W * pc.cx.at(t), H * pc.cy.at(t));
      this.fxc.clearRect(0, 0, W, H);
    }
    this.bgc.restore();

    // overlays
    const ins = def.inserts?.find(i => t >= i.t0 && t < i.t1);
    if (this.insertEl.dataset.k !== (ins?.html ?? '')) { this.insertEl.dataset.k = ins?.html ?? ''; this.insertEl.innerHTML = ins?.html ?? ''; }
    this.insertEl.style.opacity = ins ? String(smooth(ins.t0, ins.t0 + 0.5, t) * (1 - smooth(ins.t1 - 0.5, ins.t1, t))) : '0';
    this.flashEl.style.opacity = String(flash);
    const fadeIn = 1 - smooth(0, 0.9, t), fadeOut = smooth(def.duration - 1.1, def.duration, t);
    this.fadeEl.style.opacity = String(Math.max(fadeIn, fadeOut));
    this.overlay(this.titleEl, t, def.titleCard);
    this.overlay(this.lowerEl, t, def.lowerThird);
    const e = def.endCard;
    const ee = smooth(e.t0, e.t0 + 0.9, t) * (1 - smooth(def.duration - 1.2, def.duration - 0.2, t));
    this.endEl.style.opacity = String(ee);
    if (ee > 0) this.endEl.innerHTML = `<b>${e.main}</b><span>${e.sub}</span>`;
    const s = this.sentences.find(s => t >= s.t0 && t < s.t1);
    const sub = s ? `<span class="who">${s.who}</span>${s.text}` : '';
    if (this.subsEl.dataset.k !== sub) { this.subsEl.dataset.k = sub; this.subsEl.innerHTML = sub; }
    this.subsEl.style.opacity = s ? String(smooth(s.t0, s.t0 + 0.25, t) * (1 - smooth(s.t1 - 0.3, s.t1, t))) : '0';
  }

  private overlay(el: HTMLElement, t: number, o: { t0: number; t1: number; main: string; sub: string }) {
    const a = smooth(o.t0, o.t0 + 0.9, t) * (1 - smooth(o.t1 - 0.9, o.t1, t));
    el.style.opacity = String(a);
    if (a > 0 && el.dataset.k !== o.main) { el.dataset.k = o.main; el.innerHTML = `<b>${o.main}</b><span>${o.sub}</span>`; }
    el.style.letterSpacing = (0.18 + (1 - a) * 0.04) + 'em';
  }

  private doomPose(t: number) {
    const d = this.def.doom;
    const tr = sample(d.pose, t);
    const style = getBible(this.cid as any).motion.style;
    let p = addPose(makePose((this.def.base ?? { sit: 1, spread: 8 }) as any, tr as any), idleLayer(style, t, 0.8));
    p.wind = d.wind.at(t);
    // lip-sync from the dialogue
    const m = this.mouthOf(this.cid, t);
    if (m.active) { p.mouthOpen = clamp(m.open); p.mouthRound = m.round; p.breathBoost = 0.25; p.headNod += m.open * 0.03; }
    applyLife(p, t, this.cid as any, p.mouthOpen, m.active);
    p.eyeOpen = clamp(p.eyeOpen);
    return p;
  }

  /** real height of the character relative to the 180 cm model sheet */
  private tall(id: string) { return id === 'valdrek' ? 1 : clamp(getBible(id as any).proportions.heightCm / 180, 0.6, 1.25); }
  /** drawn on twos: the characters change drawing 12 times a second while camera and sets move at full rate */
  private two(t: number) { return Math.floor(t * 12 + 1e-4) / 12; }
  /** walk cycle from the actual displacement of the anchor, so the steps match the ground covered */
  private gait(p: Pose, m: Move | undefined, t: number) {
    if (!m || p.float > 8 || p.sit > 0.3) return;
    const g = (k: 'x' | 'z', q: number) => m[k]?.at(q) ?? 0, vx = (g('x', t + 0.06) - g('x', t - 0.06)) / 0.12, vz = (g('z', t + 0.06) - g('z', t - 0.06)) / 0.12, v = Math.hypot(vx, vz);
    const w = clamp((v - 0.15) / 1.1); if (w <= 0) return;
    p.walk = w; p.walkDir = Math.abs(vx) > 0.2 ? clamp(vx / v * 1.2, -1, 1) : 0; p.phase = (Math.abs(vx) > Math.abs(vz) ? g('x', t) * Math.sign(vx) : g('z', t) * Math.sign(vz)) * 2.4;
    p.bodyYaw += p.walkDir * 0.5 * w;
  }

  private placeExtras(t0: number, cam: Cam, lit: number) {
    const t = this.two(t0);
    for (const { rig, e } of this.extraRigs) {
      if (e.vis && !e.vis.some(([a, b]) => t >= a && t < b)) { rig.svg.style.display = 'none'; continue; }
      const style = getBible(e.char as any).motion.style;
      const p = addPose(makePose((e.base ?? {}) as any, sample(e.pose ?? {}, t) as any), idleLayer(style, t + e.anchor.x, 0.5));
      const m = this.mouthOf(e.char, t);
      if (m.active) { p.mouthOpen = clamp(m.open); p.mouthRound = m.round; p.breathBoost = 0.25; p.headNod += m.open * 0.03; }
      applyLife(p, t, e.char as any, p.mouthOpen, m.active); p.eyeOpen = clamp(p.eyeOpen); this.gait(p, e.move, t);
      rig.render(p, t);
      const an = this.at(e.anchor, e.move, t0);
      this.shadow(1 + this.extraRigs.findIndex(x => x.rig === rig), cam, an);
      const pr = project(cam, this.W, this.H, an.x, an.y, an.z);
      if (!pr) { rig.svg.style.display = 'none'; continue; }
      rig.svg.style.display = '';
      const kk = DOOM_WORLD.pxToWorld * pr.k * this.tall(e.char);
      rig.svg.style.transform = `translate(${(pr.sx - 200 * kk).toFixed(2)}px,${(pr.sy - 770 * kk).toFixed(2)}px) scale(${kk.toFixed(4)})`;
      const b = 0.45 + 0.55 * lit;
      rig.svg.style.filter = `brightness(${b.toFixed(3)})`;
    }
  }

  private at(a: { x: number; y: number; z: number }, m: Move | undefined, t: number) {
    return { x: a.x + (m?.x?.at(t) ?? 0), y: a.y + (m?.y?.at(t) ?? 0), z: a.z + (m?.z?.at(t) ?? 0) };
  }
  /** soft contact shadow on the ground under an actor (DOM, behind the rig) */
  private shadow(i: number, cam: Cam, a: { x: number; y: number; z: number }) {
    const el = this.shadowEls[i]; if (!el) return;
    const gy = this.def.groundY ?? 0;
    const pr = project(cam, this.W, this.H, a.x, gy, a.z);
    if (!pr) { el.style.display = 'none'; return; }
    const lift = clamp(1 - (a.y - gy) / 14, 0.25, 1);
    const w = 2.8 * pr.k, h = 0.7 * pr.k;
    el.style.display = ''; el.style.opacity = String(0.9 * lift);
    el.style.width = w.toFixed(1) + 'px'; el.style.height = h.toFixed(1) + 'px';
    el.style.transform = `translate(${(pr.sx - w / 2).toFixed(1)}px,${(pr.sy - h / 2).toFixed(1)}px)`;
  }

  private doomXform(cam: Cam, t = 0) {
    const a = this.def.anchor; const w = a ? { ...DOOM_WORLD, ...this.at(a, this.def.move, t) } : DOOM_WORLD;
    const pr = project(cam, this.W, this.H, w.x, w.y, w.z);
    if (!pr) return null;
    const kk = w.pxToWorld * pr.k * this.tall(this.cid);
    return { kk, ox: pr.sx - 200 * kk, oy: pr.sy - (this.def.anchor ? 770 : 772) * kk, pr };
  }

  private placeDoom(t: number, cam: Cam, lit: number) {
    if (this.def.mainVis && !this.def.mainVis.some(([a, b]) => t >= a && t < b)) { this.rig.svg.style.display = 'none'; return; }
    const td = this.two(t), pose = this.doomPose(td); this.gait(pose, this.def.move, td);
    this.rig.render(pose, td);
    const x = this.doomXform(cam, t);
    if (!x) { this.rig.svg.style.display = 'none'; return; }
    if (this.def.anchor) this.shadow(0, cam, this.at(this.def.anchor, this.def.move, t));
    this.rig.svg.style.display = '';
    this.rig.svg.style.transform = `translate(${x.ox.toFixed(2)}px,${x.oy.toFixed(2)}px) scale(${x.kk.toFixed(4)})`;
    const b = 0.5 + 0.5 * lit;
    this.rig.svg.style.filter = `brightness(${b.toFixed(3)})`;
  }

  /** Light emitted by the character itself (eyes, sigil, hands) so it reads even in the dark hall. */
  private doomGlow(t: number, cam: Cam) {
    const x = this.doomXform(cam, t); if (!x) return;
    const p = this.doomPose(t);
    const ctx = this.fxc;
    const to = (rx: number, ry: number) => ({ x: x.ox + rx * x.kk, y: x.oy + ry * x.kk });
    ctx.globalCompositeOperation = 'lighter';
    const spot = (rx: number, ry: number, r: number, a: number, c0: string, c1: string) => {
      if (a <= 0.004) return;
      const q = to(rx, ry), R = r * x.kk;
      const g = ctx.createRadialGradient(q.x, q.y, 0, q.x, q.y, R);
      g.addColorStop(0, c0.replace('A', String(a))); g.addColorStop(1, c1);
      ctx.fillStyle = g; ctx.fillRect(q.x - R, q.y - R, R * 2, R * 2);
    };
    const eo = clamp(p.eyeOpen), an = 'anchors' in this.rig ? this.rig.anchors : null;
    if (an) {
      for (const [ex, ey] of an.eyes) spot(ex, ey, 24, 0.5 * eo * (0.8 + p.power * 0.4), 'rgba(120,255,235,A)', 'rgba(60,230,215,0)');
      spot(an.chest[0], an.chest[1], 36, p.power * 0.5, 'rgba(120,255,235,A)', 'rgba(60,230,215,0)');
      for (const [hx, hy] of an.hands) spot(hx, hy, 46, p.power * 0.5, 'rgba(120,255,235,A)', 'rgba(60,230,215,0)');
    }
    ctx.globalCompositeOperation = 'source-over';
    // global bloom on ignition
    const lit = this.def.lit.at(t);
    const burst = this.def.flash.at(t);
    if (burst > 0.02 && t < 30) { ctx.fillStyle = `rgba(255,236,200,${burst * 0.25})`; ctx.fillRect(0, 0, this.W, this.H); }
    void lit;
  }

  // ------------------------------------------------------------------ transport
  async ensureAudio() {
    if (this.ac && this.music) return;
    this.onStatus?.('Preparazione dell’audio e del doppiaggio…');
    this.ac ??= new (window.AudioContext || (window as any).webkitAudioContext)();
    const ent = (await loadManifest())[this.def.id];
    if (ent && ent.length === this.lines.length && !this.rec.length) {
      this.rec = await Promise.all(ent.map(async e => { try { const r = await fetch(import.meta.env.BASE_URL + e.file); return await this.ac!.decodeAudioData(await r.arrayBuffer()); } catch { return null; } }));
      if (this.rec.every(Boolean)) {
        // the mouth follows the real recording length
        this.lines.forEach((l, i) => { l.ls = new LipSync(l.text, this.rec[i]!.duration * 0.97); });
        this.buildSentences(); this.hasRec = true;
      } else this.rec = [];
    }
    this.amb ??= await renderAmbience(soundPlan(this.def));
    const cues = { dStart: this.dStart, dEnd: this.def.dEnd ?? (this.def.lines ? this.dEndAll : D_END), flashIgnite: this.def.ignite ?? 18.7, flashEnd: this.def.worldSwitch ?? (this.def.duration - 1.5), duration: this.def.duration };
    this.music ??= await renderMusic(cues);
    this.formant ??= await renderFormantLines(this.lines.map(l => ({ ls: l.ls, t0: l.t0, f0: l.f0 })));
    this.onStatus?.('');
  }

  get resolvedVoice(): 'rec' | 'tts' | 'formant' | 'off' {
    if (this.hasRec && (this.voiceMode === 'auto' || this.voiceMode === 'rec')) return 'rec';
    if (this.voiceMode === 'auto' || this.voiceMode === 'rec') return this.tts.hasItalian ? 'tts' : 'formant';
    if (this.voiceMode === 'tts') return this.tts.available ? 'tts' : 'formant';
    return this.voiceMode;
  }

  /** the score steps back while somebody speaks */
  private duck(g: AudioParam, base: number, at: number, now: number) {
    const low = base * 0.42, speaking = this.lines.some((l, i) => at >= l.t0 && at < l.t0 + (this.rec[i]?.duration ?? l.ls.duration));
    g.setValueAtTime(speaking ? low : base, now);
    this.lines.forEach((l, i) => { const a = l.t0 - 0.35 - at, b = l.t0 + (this.rec[i]?.duration ?? l.ls.duration) + 0.25 - at; if (a > 0) g.setTargetAtTime(low, now + a, 0.12); if (b > 0) g.setTargetAtTime(base, now + b, 0.35); });
  }
  private startAudio(at: number) {
    this.stopAudio();
    if (!this.ac || !this.music) return;
    const ac = this.ac;
    this.masterGain = ac.createGain(); this.masterGain.gain.value = this.muted ? 0 : 1; const lim = ac.createDynamicsCompressor(); lim.threshold.value = -8; lim.knee.value = 10; lim.ratio.value = 6; lim.attack.value = 0.004; lim.release.value = 0.2; this.masterGain.connect(lim); lim.connect(ac.destination);
    this.musicSrc = ac.createBufferSource(); this.musicSrc.buffer = this.music; const mg = ac.createGain(); this.duck(mg.gain, 1, at, ac.currentTime); this.musicSrc.connect(mg); mg.connect(this.masterGain);
    this.musicSrc.start(0, at);
    if (this.amb) { this.ambSrc = ac.createBufferSource(); this.ambSrc.buffer = this.amb; const ag = ac.createGain(); ag.gain.value = 0.9; this.ambSrc.connect(ag); ag.connect(this.masterGain); this.ambSrc.start(0, at); }
    if (this.rec.length) {
      this.recGain = ac.createGain(); this.recGain.gain.value = this.resolvedVoice === 'rec' ? 1.25 : 0; this.recGain.connect(this.masterGain);
      this.lines.forEach((l, i) => { const b = this.rec[i]; if (!b) return; const end = l.t0 + b.duration; if (end <= at) return; const s = ac.createBufferSource(); s.buffer = b; s.connect(this.recGain!); const off = Math.max(0, at - l.t0); s.start(ac.currentTime + Math.max(0, l.t0 - at), off); this.recSrcs.push(s); });
    }
    const mode = this.resolvedVoice;
    if (this.formant) {
      this.formantGain = ac.createGain(); this.formantGain.gain.value = mode === 'formant' ? 0.9 : 0;
      this.formantSrc = ac.createBufferSource(); this.formantSrc.buffer = this.formant; this.formantSrc.connect(this.formantGain); this.formantGain.connect(this.masterGain);
      this.formantSrc.start(0, at);
    }
    this.spoken = new Set(this.lines.map((l, i) => (l.t0 < at - 0.2 ? i : -1)).filter(i => i >= 0));   // seeking inside a line: stay silent (subtitles continue)
  }
  private stopAudio() {
    try { this.musicSrc?.stop(); } catch { /* */ } try { this.formantSrc?.stop(); } catch { /* */ } try { this.ambSrc?.stop(); } catch { /* */ }
    this.recSrcs.forEach(s => { try { s.stop(); } catch { /* */ } }); this.recSrcs = []; this.ambSrc = null;
    this.musicSrc = this.formantSrc = null; this.masterGain?.disconnect(); this.masterGain = null;
    this.tts.cancel();
  }
  setMuted(m: boolean) { this.muted = m; if (this.masterGain) this.masterGain.gain.value = m ? 0 : 1; if (m) this.tts.cancel(); }
  setVoiceMode(m: VoiceMode) {
    this.voiceMode = m;
    if (this.formantGain) this.formantGain.gain.value = this.resolvedVoice === 'formant' ? 0.9 : 0;
    if (this.recGain) this.recGain.gain.value = this.resolvedVoice === 'rec' ? 1.25 : 0;
    if (this.resolvedVoice !== 'tts') this.tts.cancel();
  }

  /** Offline mix of the whole scene (music + ambience + recorded dubbing) exactly as played live; used to export the episode video. */
  async mixdown(sr = 44100): Promise<AudioBuffer> {
    this.ac ??= new (window.AudioContext || (window as any).webkitAudioContext)();
    await this.ensureAudio();
    const oc = new OfflineAudioContext(2, Math.ceil(this.def.duration * sr), sr);
    const lim = oc.createDynamicsCompressor(); lim.threshold.value = -8; lim.knee.value = 10; lim.ratio.value = 6; lim.attack.value = 0.004; lim.release.value = 0.2; lim.connect(oc.destination);
    const add = (b: AudioBuffer | null, t: number, g: number, duck = false) => { if (!b) return; const s = oc.createBufferSource(); s.buffer = b; const gn = oc.createGain(); gn.gain.value = g; if (duck) this.duck(gn.gain, g, 0, 0); s.connect(gn); gn.connect(lim); s.start(Math.max(0, t)); };
    add(this.music, 0, 1, true); add(this.amb, 0, 0.9);
    if (this.rec.length && this.rec.every(Boolean)) this.lines.forEach((l, i) => add(this.rec[i], l.t0, 1.25));
    else add(this.formant, 0, 0.9);
    return oc.startRendering();
  }

  async play() {
    if (this.playing) return;
    if (this.t >= this.def.duration - 0.05) this.t = 0;
    await this.ensureAudio();
    await this.ac!.resume();
    this.playing = true; this.last = performance.now();
    this.startAudio(this.t);
    const loop = (now: number) => {
      if (!this.playing) return;
      const dt = Math.min(0.1, (now - this.last) / 1000); this.last = now;
      this.t += dt;
      this.watchPerf(dt);
      if (this.t >= this.def.duration) { this.t = this.def.duration; this.pause(); this.renderAt(this.t); this.onTick?.(this.t, false); return; }
      this.maybeSpeak();
      this.renderAt(this.t); this.onTick?.(this.t, true);
      this.raf = requestAnimationFrame(loop);
    };
    this.raf = requestAnimationFrame(loop);
  }
  pause() {
    this.playing = false; cancelAnimationFrame(this.raf);
    this.stopAudio();
    this.onTick?.(this.t, false);
  }
  async toggle() { if (this.playing) this.pause(); else await this.play(); }
  seek(t: number) {
    const was = this.playing;
    this.t = clamp(t, 0, this.def.duration);
    this.lines.forEach(l => (l.ls.offset = 0));
    if (was) this.startAudio(this.t);
    this.renderAt(this.t); this.onTick?.(this.t, this.playing);
  }

  private maybeSpeak() {
    if (this.resolvedVoice !== 'tts' || this.muted) return;
    const i = this.lines.findIndex((l, k) => !this.spoken.has(k) && this.t >= l.t0);
    if (i < 0) return;
    this.spoken.add(i);
    const d = this.lines[i];
    d.ls.offset = 0;
    this.tts.speak(d.text, {
      rate: d.rate, pitch: d.pitch, volume: 1, kind: d.kind,
      onBoundary: c => d.ls.syncBoundary(c, this.t - d.t0),
    });
  }

  /** if frames are consistently slow, drop to DPR 1 (phones) */
  private watchPerf(dt: number) {
    this.frameTimes.push(dt);
    if (this.frameTimes.length < 40) return;
    const avg = this.frameTimes.reduce((a, b) => a + b, 0) / this.frameTimes.length;
    this.frameTimes.length = 0;
    if (avg > 1 / 28 && !this.lowPerf && this.dpr > 1) { this.lowPerf = true; this.resize(); }
  }

  destroy() { this.pause(); this.disposers.forEach(d => d()); this.ac?.close(); this.el.innerHTML = ''; }
}
