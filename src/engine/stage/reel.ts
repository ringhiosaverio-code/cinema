import { clamp, mix, rgba, smooth } from '../core/math';
import { getChar } from '../character/registry';
import type { Light } from '../character/pen';
import { Figure } from '../figure/figure';
import type { V3 } from '../figure/space';
import { Actor, PX } from './actor';
import { azim, polar, Projector, wrap } from './cam';
import type { Director } from './director';
import { crowdsReady } from './crowd';
import { FX } from './fx';
import { Painter, StageLight, WorldFactory } from './painter';

const CSS = `
.reel{position:relative;width:100%;aspect-ratio:16/9;overflow:hidden;background:#05060c;container-type:size;user-select:none}
.reel>.w,.reel canvas,.reel .actors,.reel .wash,.reel .vig{position:absolute;inset:0;width:100%;height:100%}
.reel>.w,.reel .actors{isolation:isolate}
.reel .actors svg{position:absolute;left:0;top:0;width:400px;height:800px;transform-origin:0 0;overflow:visible}
.reel .vig{background:radial-gradient(ellipse 78% 82% at 50% 46%,transparent 64%,rgba(20,8,44,.26) 100%);pointer-events:none}
.reel .card{position:absolute;bottom:20cqh;display:flex;flex-direction:column;gap:.5cqh;padding:1.5cqh 3.4cqh 1.4cqh;color:#fff;font-family:Nunito,system-ui,sans-serif;clip-path:polygon(0 0,100% 0,calc(100% - 2.6cqh) 100%,0 100%);background:linear-gradient(90deg,rgba(18,12,34,.94),rgba(18,12,34,.82))}
.reel .card.l{left:0;padding-left:6cqh}.reel .card.r{right:0;padding-right:6cqh;text-align:right;clip-path:polygon(2.6cqh 0,100% 0,100% 100%,0 100%)}
.reel .card i{position:absolute;top:0;bottom:0;width:1.6cqh}.reel .card.l i{left:0}.reel .card.r i{right:0}
.reel .card b{font:900 5.2cqh/1 Nunito,system-ui,sans-serif;letter-spacing:.01em}.reel .card span{font:700 2.7cqh/1.15 Nunito,system-ui,sans-serif;opacity:.94}
.reel .subs{position:absolute;left:9%;right:9%;bottom:4.2cqh;text-align:center;font:800 3.7cqh/1.26 Nunito,system-ui,sans-serif;color:#fff;text-wrap:balance;-webkit-text-stroke:.75cqh rgba(16,9,30,.92);paint-order:stroke fill;text-shadow:0 .3cqh .9cqh rgba(0,0,0,.45)}
.reel .title{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;color:#fff3d2;font-family:Cinzel,serif}
.reel .title.big b{font:900 15cqh/1 Cinzel,serif;letter-spacing:.09em;color:#ffe9b8;-webkit-text-stroke:.9cqh rgba(28,14,48,.85);paint-order:stroke fill;text-shadow:0 0 5cqh rgba(255,196,92,.7)}
.reel .title.big span{margin-top:2.4cqh;font:700 4.2cqh/1.2 Cinzel,serif;letter-spacing:.24em;-webkit-text-stroke:.7cqh rgba(28,14,48,.85);paint-order:stroke fill}
.reel .title.loc{inset:auto auto auto 0;top:5cqh;display:block;text-align:left;padding:1.1cqh 3cqh 1.2cqh 5cqh;background:linear-gradient(90deg,rgba(18,12,34,.86),rgba(18,12,34,0));font:800 3.4cqh/1.2 Nunito,system-ui,sans-serif;color:#ffe9b8;transform-origin:0 50%}
.reel .title.cap{background:rgba(10,6,20,.62)}.reel .title.cap b{font:900 7cqh/1.2 Cinzel,serif;letter-spacing:.06em;color:#ffe9b8;max-width:80%;text-wrap:balance}
.reel .card[hidden],.reel .title[hidden]{display:none}
.reel .title.end b{font:900 8cqh/1.1 Cinzel,serif;letter-spacing:.12em;color:#ffe9b8}.reel .title.end span{margin-top:2cqh;font:700 3.6cqh/1.3 Nunito,sans-serif;letter-spacing:.06em}
`;
let styled = false;

/** REEL – shows a directed scene at any instant t: painted set, drawn actors, effects, captions. Pure function of time. */
export class Reel {
  t = 0; readonly painter: Painter; private P = new Projector(1280, 720); private figs = new Map<string, Figure>(); private W = 0; private H = 0; private dpr = 1;
  private under: CanvasRenderingContext2D; private over: CanvasRenderingContext2D; private box: HTMLElement; private gl = document.createElement('canvas'); private bg: CanvasRenderingContext2D; private occ: CanvasRenderingContext2D[] = []; private fg: HTMLCanvasElement; private washEl: HTMLElement[]; private cardEl: HTMLElement; private subEl: HTMLElement; private titleEl: HTMLElement; readonly el: HTMLElement; showSubs = true;
  constructor(root: HTMLElement, public d: Director, worlds: Record<string, WorldFactory>, private o: { dpr?: number; setDpr?: number } = {}) {
    if (!styled) { styled = true; const s = document.createElement('style'); s.textContent = CSS; document.head.append(s); }
    root.innerHTML = `<div class="reel"><div class="w"><canvas class="bg"></canvas><canvas class="un"></canvas><div class="actors"></div><canvas class="ov"></canvas><canvas class="fg"></canvas></div><div class="wash"></div><div class="wash"></div><div class="wash"></div><div class="vig"></div><div class="card" hidden></div><div class="title" hidden></div><div class="subs"></div></div>`;
    this.el = root.firstElementChild as HTMLElement; const q = <T extends Element>(s: string) => this.el.querySelector(s) as T; this.bg = q<HTMLCanvasElement>('.bg').getContext('2d')!; this.fg = q('.fg'); this.under = q<HTMLCanvasElement>('.un').getContext('2d')!; this.over = q<HTMLCanvasElement>('.ov').getContext('2d')!; this.box = q('.actors'); this.washEl = [...this.el.querySelectorAll<HTMLElement>('.wash')]; this.cardEl = q('.card'); this.subEl = q('.subs'); this.titleEl = q('.title');
    this.painter = new Painter(this.gl, worlds, this.fg); this.resize();
  }
  resize() {
    const r = this.el.getBoundingClientRect(); if (!r.width) return; this.W = r.width; this.H = r.height; this.dpr = this.o.dpr ?? Math.min(2, window.devicePixelRatio || 1); const sd = this.o.setDpr ?? Math.min(1.5, this.dpr);
    for (const g of [this.under, this.over]) { g.canvas.width = Math.round(this.W * this.dpr); g.canvas.height = Math.round(this.H * this.dpr); } this.painter.resize(this.W, this.H, sd); for (const g of [this.bg, ...this.occ]) { g.canvas.width = this.gl.width; g.canvas.height = this.gl.height; } this.P = new Projector(this.W, this.H); this.left.clear();
  }
  private fig(a: Actor, cast: string) { const k = a.name + '|' + cast; let f = this.figs.get(k); if (!f) { f = new Figure(getChar(cast)); f.svg.style.display = 'none'; this.box.append(f.svg); this.figs.set(k, f); } return f; }
  /** cast shadow: the body outline laid on the ground away from the light */
  private shadow(g: CanvasRenderingContext2D, p: V3, gy: number, a: Actor, hy: number, L: StageLight) {
    if (L.shadow <= 0) return; const P = this.P, len = Math.min(2.4, 1 / Math.tan(Math.max(8, L.el) * Math.PI / 180)), d = polar(L.az + 180, 0, 1), n = polar(L.az + 90, 0, 1), up = Math.max(0, p[1] - gy), S = a.size, fade = clamp(1 - up / 5, 0.12, 1);
    const prof: [number, number][] = [[-0.04, 0.05], [0, 0.17], [0.3, 0.19], [0.52, 0.22], [0.78, 0.27], [0.85, 0.1], [0.93, 0.13], [1, 0.03]], q = (s: number, w: number): V3 => { const r = (s * hy + up) * len; return [p[0] + d[0] * r + n[0] * w * S, gy + 0.01, p[2] + d[2] * r + n[2] * w * S]; };
    g.save(); g.fillStyle = rgba('#1a1034', L.shadow * fade); g.beginPath(); let ok = true; for (const [s, w] of prof) { const c = P.p(q(s, w)); ok &&= c.ok; g.lineTo(c.x, c.y); } for (const [s, w] of prof.slice().reverse()) { const c = P.p(q(s, -w)); ok &&= c.ok; g.lineTo(c.x, c.y); } g.closePath(); if (ok) g.fill();
    const c = P.p([p[0], gy + 0.01, p[2]]), e = P.p([p[0], gy + 0.01, p[2] + 0.2]); if (c.ok) { g.fillStyle = rgba('#1a1034', L.shadow * 0.8 * fade * fade); g.beginPath(); g.ellipse(c.x, c.y, c.s * 0.34 * S, Math.max(1.5, Math.abs(e.y - c.y) * 1.1 + c.s * 0.02), 0, 0, Math.PI * 2); g.fill(); } g.restore();
  }
  private left = new Map<object, Set<Actor>>();
  /** people left out of a clean shot, decided once for the whole shot so that nobody pops in or out */
  private out(t: number): Set<Actor> | undefined {
    const { d, W, H } = this, s = d.shotAt(t); if (!s?.a.clean) return undefined; let x = this.left.get(s); if (x) return x; x = new Set(); this.left.set(s, x); const P = new Projector(W, H), end = Math.min(s.end, d.duration || 1e9), keep = new Set([...s.a.clean, s.a.ots]);
    for (const q of [0.04, 0.5, 0.96]) { const u = s.t + (end - s.t) * q; P.set(d.camAt(u)); const near = Math.min(...s.a.clean.filter(a => a.visible(u)).map(a => P.p(a.chest(u)).z)); for (const a of d.actors) { if (keep.has(a) || !a.visible(u)) continue; const p = P.p(a.chest(u)), w = p.s * (a.def.toon?.body ? 1 : 0.34) * a.size; if (!p.ok || p.x + w < 0 || p.x - w > W) continue; if (p.z < near - 0.15 || p.x - w * 0.8 < 0 || p.x + w * 0.8 > W) x.add(a); } } return x;
  }
  /** builds every set of the scene and waits for the drawn bystanders */
  async prepare() { for (const w of new Set(this.d.worlds.map(x => x.id))) this.painter.world(w); await crowdsReady(); }
  figure(name: string) { return [...this.figs].find(([k]) => k.startsWith(name + '|'))?.[1]; }

  /** true when nothing slides between t and the next 24th: a drawing held for two frames, as in hand-made animation */
  held(t: number) {
    const { d } = this, s = d.shotAt(t), n = t + 1 / 24; if (!s || s.b || s.a.follow || (s.a.hand ?? 0.5) > 1 || d.shotAt(n) !== s || d.worldAt(n) !== d.worldAt(t) || d.shaking(t) || d.shaking(n)) return false; const on = (a: number, b: number) => n >= a - 0.05 && t < b + 0.05;
    return !d.fx.some(e => on(e.t0, e.t0 + e.dur)) && !d.washes.some(e => on(e.t0, e.t0 + e.fi + 0.05) || on(e.t1 - e.fo, e.t1)) && !d.cards.some(e => on(e.t0, e.t0 + 0.25) || on(e.t1 - 0.25, e.t1)) && !d.titles.some(e => on(e.t0, e.t1)) && !d.actors.some(a => { if (!a.visible(t)) return a.visible(n); if (a.smooth(t) || a.smooth(n)) return true; if (!a.visible(n) || a.ghostAt(t) !== a.ghostAt(n)) return true; const p = a.posAt(t), q = a.posAt(n); return Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]) > 0.002; });
  }
  renderAt(t: number) {
    if (!this.W) this.resize(); if (!this.W) return; this.t = t; const { d, P, W, H } = this, cam = d.camAt(t), env = d.envAt(t), wid = d.worldAt(t), w = this.painter.world(wid), K = H / 720;
    const fw = Math.hypot(cam.l[0] - cam.p[0], cam.l[1] - cam.p[1], cam.l[2] - cam.p[2]), U = this.under, O = this.over, dim = clamp(env.dim ?? 0); env.fd = fw;
    P.set(cam); this.painter.draw(wid, t, cam, env); this.bg.globalCompositeOperation = 'copy'; this.bg.drawImage(this.gl, 0, 0);
    const soft = `${cam.blur > 0.2 ? `blur(${(cam.blur * K).toFixed(2)}px)` : ''}${dim > 0.01 ? ` brightness(${(1 - dim * 0.58).toFixed(3)}) saturate(${(1 - dim * 0.35).toFixed(3)})` : ''}`, bs = this.bg.canvas.style; bs.filter = soft; bs.transform = cam.blur > 0.2 ? 'scale(1.012)' : '';
    for (const g of [U, O]) { g.setTransform(this.dpr, 0, 0, this.dpr, 0, 0); g.clearRect(0, 0, W, H); }
    const ots = d.shotAt(t)?.a.ots, out = this.out(t), used = new Set<Figure>(), info: { fig: Figure; z: number; gy: number }[] = [];
    for (const a of d.actors) {
      if (!a.visible(t) || out?.has(a)) continue; const { pos, yaw, pose } = a.frame(t), S = a.size, ff = P.f[0] * P.f[0] + P.f[2] * P.f[2], along = ((pos[0] - cam.p[0]) * P.f[0] + (pos[2] - cam.p[2]) * P.f[2]) / Math.max(ff, 1e-4), hp = ff < 0.02 || along <= 0 ? 380 : clamp((cam.p[1] + P.f[1] * along - pos[1]) / (PX * S), 110, 640), hub: V3 = [pos[0], pos[1] + hp * PX * S, pos[2]], s = P.p(hub); if (!s.ok || s.z < 0.18 || (a !== ots && s.z < Math.min(1.2, fw * 0.46))) continue;
      const k = s.s * PX * S, ext = 740 * k; if (s.x < -ext || s.x > W + ext || s.y < -ext * 1.2 || s.y > H + ext * 1.2) continue;
      const L = w.light(pos, t, env), az = azim(pos, cam.p), dist = Math.hypot(cam.p[0] - pos[0], cam.p[1] - hub[1], cam.p[2] - pos[2]), pitch = Math.atan2(cam.p[1] - hub[1], Math.hypot(cam.p[0] - pos[0], cam.p[2] - pos[2])) * 180 / Math.PI, rel = wrap(L.az - az), back = clamp(-Math.cos(rel * Math.PI / 180));
      const li: Light = { key: back > 0.3 ? mix(L.key, L.amb, 0.2 * back) : L.key, amb: L.amb, side: Math.sin(rel * Math.PI / 180) >= 0 ? 1 : -1, rim: L.rim, rimK: Math.min(1, L.rimK * (1 + back * 0.8)), soft: L.soft }, fig = this.fig(a, a.castAt(t)), lw = clamp((1.35 + 0.95 * Math.sqrt(k / K)) / (2.8 * k / K), 0.32, 2.8);
      fig.render(pose, t, { yaw: wrap(yaw - az), pitch: clamp(pitch, -70, 70), persp: PX * S / Math.max(0.45, dist), hub: hp, light: li, lw, item: a.itemAt(t) }); used.add(fig);
      const st = fig.svg.style; st.display = ''; st.transform = `translate(${s.x.toFixed(2)}px,${s.y.toFixed(2)}px) rotate(${cam.roll.toFixed(2)}deg) scale(${k.toFixed(4)}) translate(-200px,${(hp - 770).toFixed(2)}px)`; const df = Math.abs(s.z - fw) / fw - 0.32, bl = clamp(df * 5, 0, 3.4) * (cam.blur > 0.3 ? 1 : 0.25) * K, near = s.z < fw * 0.7 && cam.blur > 0.3; const gh = a.ghostAt(t), fl = bl > 0.35 ? `blur(${bl.toFixed(1)}px)${near ? ' brightness(.82)' : ''}` : ''; st.opacity = gh === undefined ? '' : gh.toFixed(3); st.filter = gh !== undefined ? `sepia(1) saturate(2.4) hue-rotate(-8deg) brightness(1.28) drop-shadow(0 0 ${(9 * K).toFixed(1)}px rgba(255,206,110,.95)) ${fl}` : dim > 0.01 ? `${fl} brightness(${(1 - dim * 0.3).toFixed(3)})` : fl;
      const gy = w.ground?.(pos[0], pos[2]) ?? 0; info.push({ fig, z: s.z, gy: Math.min(gy, pos[1]) }); if (gh === undefined) this.shadow(U, pos, gy, a, a.headY(t), L);
    }
    for (const f of this.figs.values()) if (!used.has(f)) f.svg.style.display = 'none'; info.sort((a, b) => b.z - a.z);
    // pieces of the set (tables, railings, bystanders) that stand in front of each actor are painted again above it
    info.forEach((x, i) => {
      x.fig.svg.style.zIndex = String(i * 2 + 1); let g = this.occ[i]; if (!g) { const c = document.createElement('canvas'); c.width = this.gl.width; c.height = this.gl.height; this.box.append(c); g = this.occ[i] = c.getContext('2d')!; } const st = g.canvas.style; if (x.z < 1) { st.display = 'none'; return; }
      if (!this.painter.mask(x.z - 0.28, x.gy + 0.035)) { st.display = 'none'; return; } st.display = ''; st.zIndex = String(i * 2 + 2); st.filter = soft; st.transform = bs.transform; g.globalCompositeOperation = 'copy'; g.drawImage(this.gl, 0, 0); g.globalCompositeOperation = 'source-in'; g.drawImage(this.bg.canvas, 0, 0);
    }); for (let i = info.length; i < this.occ.length; i++) this.occ[i].canvas.style.display = 'none';
    for (const e of d.fx) if (t >= e.t0 && t < e.t0 + e.dur) FX[e.name](e.under ? U : O, (t - e.t0) / e.dur, t, P, e, W, H);
    // colour washes, captions
    const ws = d.washes.filter(x => t >= x.t0 && t < x.t1); this.washEl.forEach((el, i) => { const x = ws[ws.length - 1 - i]; if (!x) { el.style.opacity = '0'; return; } el.style.background = x.color; el.style.mixBlendMode = x.blend; el.style.opacity = String(x.a * (x.fi ? smooth(x.t0, x.t0 + x.fi, t) : 1) * (x.fo ? 1 - smooth(x.t1 - x.fo, x.t1, t) : 1)); });
    const c = d.cards.find(x => t >= x.t0 && t < x.t1); this.cardEl.hidden = !c; if (c) { const id = c.who.name; if (this.cardEl.dataset.k !== id) { this.cardEl.dataset.k = id; const col = c.who.def.colors; this.cardEl.className = 'card ' + (c.side < 0 ? 'l' : 'r'); this.cardEl.innerHTML = `<i style="background:linear-gradient(${col.trim},${mix(col.outfit, '#ffffff', 0.15)})"></i><b style="color:${mix(col.trim, '#ffffff', 0.35)}">${c.name}</b><span>${c.role}</span>`; } const i = smooth(c.t0, c.t0 + 0.22, t), o = smooth(c.t1 - 0.2, c.t1, t); this.cardEl.style.transform = `translateX(${(c.side * 104 * (1 - i) + c.side * 104 * o).toFixed(1)}%)`; }
    const ti = d.titles.find(x => t >= x.t0 && t < x.t1); this.titleEl.hidden = !ti; if (ti) { if (this.titleEl.dataset.k !== ti.html) { this.titleEl.dataset.k = ti.html; this.titleEl.className = 'title ' + ti.cls; this.titleEl.innerHTML = ti.html; } this.titleEl.style.opacity = String(smooth(ti.t0, ti.t0 + 0.3, t) * (1 - smooth(ti.t1 - 0.3, ti.t1, t))); this.titleEl.style.transform = `scale(${(1 + 0.05 * (t - ti.t0) / (ti.t1 - ti.t0)).toFixed(4)})`; }
    const l = this.showSubs ? d.lines.find((x, i) => t >= x.t0 && t < Math.min(x.t0 + x.dur + 0.3, d.lines[i + 1]?.t0 ?? 1e9)) : undefined, txt = l ? this.sub(l.text, (t - l.t0) / l.dur) : ''; if (this.subEl.textContent !== txt) this.subEl.textContent = txt; if (l) this.subEl.style.color = /voice-over|memory/.test(l.fx) ? '#ffe3a0' : '#fff';
  }
  /** long lines are shown a sentence or two at a time */
  private sub(text: string, u: number) { if (text.length < 74) return text; const parts: string[] = []; for (const s of text.match(/[^.!?…]+[.!?…]+\s*/g) ?? [text]) { const p = parts[parts.length - 1]; if (p && (p + s).length < 74) parts[parts.length - 1] = p + s; else parts.push(s); } const tot = parts.reduce((a, p) => a + p.length, 0); let acc = 0; for (const p of parts) { acc += p.length; if (u < acc / tot) return p.trim(); } return parts[parts.length - 1].trim(); }
  destroy() { this.painter.renderer.dispose(); this.el.remove(); }
}
