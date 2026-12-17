import { clamp, hash, lerp, noise, TAU } from '../core/math';
import { Cam, Proj, project } from './camera';

/** World: x∈[-14,14], y up, z from the entrance (-12) to the back wall (70). Dais at z 52–64, throne at z≈62. */
export const HALL = { zBack: 70, zThrone: 60, floorY: 1.8, colX: 9, wallX: 14, colH: 15, rows: [4, 12, 20, 28, 36, 44, 52, 60, 68] };
export const DOOM_WORLD = { x: 0, y: 1.8, z: 60, pxToWorld: 0.0046 };

type Ctx = CanvasRenderingContext2D;
const rgba = (r: number, g: number, b: number, a: number) => `rgba(${r | 0},${g | 0},${b | 0},${a})`;

function poly(ctx: Ctx, pts: (Proj | null)[], fill: string | CanvasGradient, stroke?: string, lw = 1) {
  if (pts.some(p => !p)) return false;
  ctx.beginPath();
  pts.forEach((p, i) => (i ? ctx.lineTo(p!.sx, p!.sy) : ctx.moveTo(p!.sx, p!.sy)));
  ctx.closePath();
  ctx.fillStyle = fill; ctx.fill();
  if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = lw; ctx.stroke(); }
  return true;
}

export interface HallState { cam: Cam; W: number; H: number; t: number; lit: number }

/** Draw the whole hall. `mirror` draws the reflected (below-floor) copy used for the glossy floor. */
export function renderHall(ctx: Ctx, s: HallState) {
  const { cam, W, H, t, lit } = s;
  const P = (X: number, Y: number, Z: number) => project(cam, W, H, X, Y, Z);
  ctx.clearRect(0, 0, W, H);

  // ---- ambient backdrop (everything beyond geometry) ----
  const bg = ctx.createLinearGradient(0, 0, 0, H);
  bg.addColorStop(0, '#04050d'); bg.addColorStop(1, '#080a16');
  ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H);

  const warm = [255, 196, 120], teal = [60, 235, 215];
  const zBack = HALL.zBack;

  // ---- back wall + rose window ----
  const bl = P(-HALL.wallX, 0, zBack), br = P(HALL.wallX, 26, zBack);
  if (bl && br) {
    const g = ctx.createLinearGradient(0, br.sy, 0, bl.sy);
    g.addColorStop(0, '#0d0f24'); g.addColorStop(1, '#171a38');
    ctx.fillStyle = g; ctx.fillRect(bl.sx, br.sy, br.sx - bl.sx, bl.sy - br.sy);
  }
  drawRose(ctx, P, t, lit);

  // ---- side walls ----
  for (const sx of [-1, 1]) {
    const zs = [-12, zBack];
    const a = P(sx * HALL.wallX, 0, zs[1]), b = P(sx * HALL.wallX, 26, zs[1]);
    // near edge may be behind camera: clip to z≥cam.z+0.25
    const z0 = Math.max(zs[0], cam.z + 0.25);
    const c = P(sx * HALL.wallX, 26, z0), d = P(sx * HALL.wallX, 0, z0);
    if (a && b && c && d) {
      const gx = ctx.createLinearGradient(sx > 0 ? d.sx : a.sx, 0, sx > 0 ? a.sx : d.sx, 0);
      gx.addColorStop(0, '#0e1022'); gx.addColorStop(1, '#171a34');
      poly(ctx, [d, c, b, a], gx);
    }
  }

  // ---- windows (arched, on both walls) ----
  const wz = [8, 16, 24, 32, 40, 48, 56, 64];
  for (const sx of [-1, 1]) for (const z of wz) {
    const pts: (Proj | null)[] = [];
    const hw = 2.1, y0 = 6.5, y1 = 16;
    pts.push(P(sx * 13.95, y0, z - hw), P(sx * 13.95, y1, z - hw));
    for (let i = 1; i < 8; i++) { const a = Math.PI * i / 8; pts.push(P(sx * 13.95, y1 + Math.sin(a) * hw * 1.1, z - hw * Math.cos(a))); }
    pts.push(P(sx * 13.95, y1, z + hw), P(sx * 13.95, y0, z + hw));
    if (pts.some(p => !p)) continue;
    const top = pts[3]!, bot = pts[0]!;
    const g = ctx.createLinearGradient(0, top.sy, 0, bot.sy);
    const L = lit;
    g.addColorStop(0, rgba(lerp(40, 255, L), lerp(70, 205, L), lerp(150, 140, L), 1));
    g.addColorStop(0.55, rgba(lerp(18, 255, L * 0.9), lerp(30, 150, L), lerp(70, 90, L), 1));
    g.addColorStop(1, rgba(lerp(14, 70, L), lerp(20, 210, L), lerp(46, 205, L), 1));
    poly(ctx, pts, g, '#2a2d52', Math.max(1, top.k * 0.06));
    // tracery
    ctx.strokeStyle = 'rgba(8,9,20,.85)'; ctx.lineWidth = Math.max(1, top.k * 0.05);
    const m0 = P(sx * 13.95, y0, z), m1 = P(sx * 13.95, y1 + hw * 1.1, z);
    if (m0 && m1) { ctx.beginPath(); ctx.moveTo(m0.sx, m0.sy); ctx.lineTo(m1.sx, m1.sy); ctx.stroke(); }
  }

  // ---- floor (with reflection of the pillars drawn first) ----
  const zNear = Math.max(-12, cam.z + 0.3);
  const f0 = P(-HALL.wallX, 0, zNear), f1 = P(HALL.wallX, 0, zNear), f2 = P(HALL.wallX, 0, zBack), f3 = P(-HALL.wallX, 0, zBack);
  if (f0 && f1 && f2 && f3) {
    const g = ctx.createLinearGradient(0, f3.sy, 0, f0.sy);
    g.addColorStop(0, '#0b0c1c'); g.addColorStop(1, '#05060d');
    poly(ctx, [f0, f1, f2, f3], g);
    ctx.save();
    ctx.beginPath(); [f0, f1, f2, f3].forEach((p, i) => (i ? ctx.lineTo(p.sx, p.sy) : ctx.moveTo(p.sx, p.sy))); ctx.closePath(); ctx.clip();
    // reflected pillars + windows glow (mirror in y)
    ctx.globalAlpha = 0.38;
    drawColumns(ctx, s, true);
    ctx.globalAlpha = 1;
    // floor gloss from windows
    const rg = ctx.createLinearGradient(0, f3.sy, 0, f0.sy);
    rg.addColorStop(0, rgba(255, 200, 130, 0.0)); rg.addColorStop(0.5, rgba(255, 200, 130, 0.06 + 0.1 * lit)); rg.addColorStop(1, rgba(255, 200, 130, 0.0));
    ctx.fillStyle = rg; ctx.fillRect(0, 0, W, H);
    // tile lines
    ctx.strokeStyle = 'rgba(120,130,200,.10)'; ctx.lineWidth = 1;
    for (let z = Math.ceil(zNear / 4) * 4; z < zBack; z += 4) {
      const a = P(-HALL.wallX, 0, z), b = P(HALL.wallX, 0, z);
      if (a && b) { ctx.beginPath(); ctx.moveTo(a.sx, a.sy); ctx.lineTo(b.sx, b.sy); ctx.stroke(); }
    }
    for (let x = -12; x <= 12; x += 3) {
      const a = P(x, 0, zNear), b = P(x, 0, zBack);
      if (a && b) { ctx.beginPath(); ctx.moveTo(a.sx, a.sy); ctx.lineTo(b.sx, b.sy); ctx.stroke(); }
    }
    drawRunes(ctx, P, t, lit);
    ctx.restore();
  }

  // ---- ceiling ribs ----
  drawCeiling(ctx, s);

  // ---- columns & banners ----
  drawColumns(ctx, s, false);

  // ---- dais + throne ----
  drawThrone(ctx, s);

  // torches (always visible, brighter when lit)
  drawTorches(ctx, s);
  void warm; void teal;
}

function drawRose(ctx: Ctx, P: (x: number, y: number, z: number) => ReturnType<typeof project>, t: number, lit: number) {
  const c = P(0, 13, HALL.zBack - 0.2);
  const e = P(9.5, 13, HALL.zBack - 0.2);
  if (!c || !e) return;
  const R = e.sx - c.sx;
  // halo
  const halo = ctx.createRadialGradient(c.sx, c.sy, R * 0.2, c.sx, c.sy, R * 2.3);
  halo.addColorStop(0, `rgba(255,190,110,${0.12 + 0.5 * lit})`); halo.addColorStop(0.5, `rgba(80,220,210,${0.05 + 0.18 * lit})`); halo.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = halo; ctx.fillRect(c.sx - R * 2.4, c.sy - R * 2.4, R * 4.8, R * 4.8);
  // patchwork disc: 20 wedge segments, each its own "world" tint
  const tints = [[255, 170, 90], [70, 220, 205], [120, 130, 255], [255, 110, 120], [150, 230, 120], [255, 220, 130]];
  for (let i = 0; i < 24; i++) {
    const a0 = i / 24 * TAU, a1 = (i + 1) / 24 * TAU;
    const tn = tints[Math.floor(hash(i * 3.3) * tints.length)];
    const k = 0.18 + lit * (0.5 + 0.3 * hash(i * 7.1)) + 0.04 * Math.sin(t * 0.7 + i);
    for (const [r0, r1] of [[0.18, 0.55], [0.55, 1]] as const) {
      ctx.beginPath();
      ctx.arc(c.sx, c.sy, R * r1, a0, a1); ctx.arc(c.sx, c.sy, R * r0, a1, a0, true); ctx.closePath();
      const shade = r0 < 0.5 ? 0.8 : 1;
      ctx.fillStyle = rgba(tn[0] * k * shade, tn[1] * k * shade, tn[2] * k * shade, 1); ctx.fill();
    }
  }
  ctx.strokeStyle = 'rgba(5,6,14,.9)'; ctx.lineWidth = Math.max(2, R * 0.025);
  for (const r of [0.18, 0.55, 1]) { ctx.beginPath(); ctx.arc(c.sx, c.sy, R * r, 0, TAU); ctx.stroke(); }
  for (let i = 0; i < 24; i += 2) { const a = i / 24 * TAU; ctx.beginPath(); ctx.moveTo(c.sx + Math.cos(a) * R * 0.18, c.sy + Math.sin(a) * R * 0.18); ctx.lineTo(c.sx + Math.cos(a) * R, c.sy + Math.sin(a) * R); ctx.stroke(); }
  ctx.strokeStyle = `rgba(255,214,150,${0.25 + 0.6 * lit})`; ctx.lineWidth = Math.max(1, R * 0.012);
  ctx.beginPath(); ctx.arc(c.sx, c.sy, R * 1.04, 0, TAU); ctx.stroke();
}

function drawRunes(ctx: Ctx, P: (x: number, y: number, z: number) => ReturnType<typeof project>, t: number, lit: number) {
  const a = 0.12 + lit * 0.75;
  ctx.lineCap = 'round';
  const line = (pts: [number, number][], w: number) => {
    ctx.beginPath(); let started = false;
    for (const [x, z] of pts) { const p = P(x, 0.02, z); if (!p) { started = false; continue; } if (!started) { ctx.moveTo(p.sx, p.sy); started = true; } else ctx.lineTo(p.sx, p.sy); }
    ctx.stroke(); void w;
  };
  for (const [col, wd, al] of [['rgba(60,235,215,', 7, 0.18], ['rgba(190,255,245,', 2, 0.9]] as const) {
    ctx.strokeStyle = col + (a * al) + ')'; ctx.lineWidth = wd * (P(0, 0, 30)?.k ?? 10) * 0.012 + 1;
    line([[-1.3, -12], [-1.3, 52]], 1); line([[1.3, -12], [1.3, 52]], 1);
    // ring before the dais
    const ring: [number, number][] = []; for (let i = 0; i <= 64; i++) { const an = i / 64 * TAU; ring.push([Math.cos(an) * 6.5, 44 + Math.sin(an) * 6.5]); }
    line(ring, 1);
    const ring2: [number, number][] = []; for (let i = 0; i <= 64; i++) { const an = i / 64 * TAU; ring2.push([Math.cos(an) * 4.2, 44 + Math.sin(an) * 4.2]); }
    line(ring2, 1);
    for (let z = -8; z < 38; z += 4) line([[-1.3, z], [-3.2, z + 1.4]], 1), line([[1.3, z], [3.2, z + 1.4]], 1);
    // star in ring
    const star: [number, number][] = []; for (let i = 0; i <= 6; i++) { const an = i / 6 * TAU * 2 / 2 + t * 0.05; star.push([Math.cos(an * 2) * 4.2, 44 + Math.sin(an * 2) * 4.2]); }
    line(star, 1);
  }
}

function drawCeiling(ctx: Ctx, s: HallState) {
  const { cam, W, H, lit } = s;
  const P = (X: number, Y: number, Z: number) => project(cam, W, H, X, Y, Z);
  ctx.lineCap = 'round';
  const rows = [-8, ...HALL.rows.map(r => r + 4), 52, 60, 68];
  for (const z of rows) {
    const pts: ReturnType<typeof P>[] = [];
    for (let i = 0; i <= 16; i++) { const u = i / 16; const x = lerp(-HALL.colX, HALL.colX, u); const y = HALL.colH + Math.sin(u * Math.PI) * 7; pts.push(P(x, y, z)); }
    if (pts.some(p => !p)) continue;
    const k = pts[8]!.k;
    ctx.strokeStyle = '#10122a'; ctx.lineWidth = Math.max(2, k * 0.7);
    ctx.beginPath(); pts.forEach((p, i) => (i ? ctx.lineTo(p!.sx, p!.sy) : ctx.moveTo(p!.sx, p!.sy))); ctx.stroke();
    ctx.strokeStyle = `rgba(255,205,140,${0.05 + 0.2 * lit})`; ctx.lineWidth = Math.max(1, k * 0.08);
    ctx.beginPath(); pts.forEach((p, i) => (i ? ctx.lineTo(p!.sx, p!.sy - k * 0.3) : ctx.moveTo(p!.sx, p!.sy - k * 0.3))); ctx.stroke();
  }
  // longitudinal ribs
  for (const x of [-9, 0, 9]) {
    const a = P(x, x === 0 ? HALL.colH + 7 : HALL.colH, Math.max(-12, cam.z + 0.3)), b = P(x, x === 0 ? HALL.colH + 7 : HALL.colH, HALL.zBack);
    if (a && b) { ctx.strokeStyle = '#0e1026'; ctx.lineWidth = Math.max(1, a.k * 0.5); ctx.beginPath(); ctx.moveTo(a.sx, a.sy); ctx.lineTo(b.sx, b.sy); ctx.stroke(); }
  }
}

function drawColumns(ctx: Ctx, s: HallState, mirror: boolean) {
  const { cam, W, H, t, lit } = s;
  const m = mirror ? -1 : 1;
  const P = (X: number, Y: number, Z: number) => project(cam, W, H, X, Y * m, Z);
  const rows = [...HALL.rows].sort((a, b) => b - a);
  for (const z of rows) {
    for (const sx of [-1, 1]) {
      const x = sx * HALL.colX, hw = 0.95;
      const bl = P(x - hw, 0, z), br = P(x + hw, 0, z), tl = P(x - hw, HALL.colH, z), tr = P(x + hw, HALL.colH, z);
      if (!bl || !br || !tl || !tr) continue;
      const g = ctx.createLinearGradient(bl.sx, 0, br.sx, 0);
      const l = 0.35 + 0.65 * lit;
      g.addColorStop(0, rgba(16 + 26 * l, 18 + 26 * l, 42 + 30 * l, 1));
      g.addColorStop(0.45, rgba(34 + 70 * l, 36 + 60 * l, 70 + 60 * l, 1));
      g.addColorStop(1, rgba(10, 11, 26, 1));
      poly(ctx, [bl, br, tr, tl], g);
      // fluting
      ctx.strokeStyle = 'rgba(0,0,0,.35)'; ctx.lineWidth = Math.max(1, bl.k * 0.03);
      for (let i = 1; i < 5; i++) { const u = i / 5; const a = P(x - hw + 2 * hw * u, 0, z), b = P(x - hw + 2 * hw * u, HALL.colH, z); if (a && b) { ctx.beginPath(); ctx.moveTo(a.sx, a.sy); ctx.lineTo(b.sx, b.sy); ctx.stroke(); } }
      // capital + base
      for (const [y0, y1, ex] of [[0, 0.9, 0.35], [HALL.colH - 1.3, HALL.colH, 0.5]] as const) {
        const a = P(x - hw - ex, y0, z), b = P(x + hw + ex, y0, z), c = P(x + hw + ex, y1, z), d = P(x - hw - ex, y1, z);
        const gg = ctx.createLinearGradient(a?.sx ?? 0, 0, b?.sx ?? 1, 0);
        gg.addColorStop(0, '#1a1c3a'); gg.addColorStop(0.5, rgba(70 + 90 * l, 60 + 70 * l, 60 + 40 * l, 1)); gg.addColorStop(1, '#0c0d1e');
        poly(ctx, [a, b, c, d], gg, 'rgba(0,0,0,.5)', 1);
      }
      // banner on inner face
      if (!mirror || true) {
        const bx = x - sx * (hw + 0.05);
        const q = [P(bx, HALL.colH - 1.6, z - 0.8), P(bx, HALL.colH - 1.6, z + 0.8), P(bx, 6.4, z + 0.8), P(bx, 5.8, z), P(bx, 6.4, z - 0.8)];
        const sway = Math.sin(t * 0.8 + z) * 0.12;
        const q2 = q.map((p, i) => (p && i >= 2 ? { ...p, sx: p.sx + sway * p.k * 0.5 } : p));
        const gb = ctx.createLinearGradient(0, q[0]?.sy ?? 0, 0, q[3]?.sy ?? 1);
        gb.addColorStop(0, rgba(40 + 30 * l, 40 + 30 * l, 140 + 40 * l, 1)); gb.addColorStop(1, rgba(14, 14, 60 + 30 * l, 1));
        poly(ctx, q2, gb, rgba(190 * l + 40, 140 * l + 30, 70, 0.9), Math.max(1, (q[0]?.k ?? 10) * 0.04));
        const em = P(bx, 10.6, z);
        if (em) { ctx.strokeStyle = rgba(230 * l + 20, 176 * l + 20, 100, 0.9); ctx.lineWidth = Math.max(1, em.k * 0.07); ctx.beginPath(); const r = em.k * 0.35; for (let i = 0; i < 6; i++) { const a = i / 6 * TAU + Math.PI / 6; (i ? ctx.lineTo : ctx.moveTo).call(ctx, em.sx + Math.cos(a) * r * 0.5 + sway * em.k * 0.2, em.sy + Math.sin(a) * r * 1.0); } ctx.closePath(); ctx.stroke(); }
      }
    }
  }
}

function drawThrone(ctx: Ctx, s: HallState) {
  const { cam, W, H, t, lit } = s;
  const P = (X: number, Y: number, Z: number) => project(cam, W, H, X, Y, Z);
  const l = 0.3 + 0.7 * lit;
  const stone = (a: number) => rgba(26 * a + 10, 28 * a + 10, 60 * a + 16, 1);
  // steps: front face + top
  const tiers = [{ z: 51, h: 0.6, hw: 7.4 }, { z: 53.2, h: 1.2, hw: 6.6 }, { z: 55.4, h: 1.8, hw: 5.8 }];
  for (let i = 0; i < tiers.length; i++) {
    const T = tiers[i], prev = i ? tiers[i - 1].h : 0;
    const f = [P(-T.hw, prev, T.z), P(T.hw, prev, T.z), P(T.hw, T.h, T.z), P(-T.hw, T.h, T.z)];
    poly(ctx, f, stone(l * 1.2), 'rgba(0,0,0,.55)', 1);
    const top = [P(-T.hw, T.h, T.z), P(T.hw, T.h, T.z), P(T.hw, T.h, T.z + 2.2), P(-T.hw, T.h, T.z + 2.2)];
    const gt = ctx.createLinearGradient(0, top[0]?.sy ?? 0, 0, top[2]?.sy ?? 1);
    gt.addColorStop(0, rgba(60 * l + 20, 62 * l + 20, 110 * l + 20, 1)); gt.addColorStop(1, rgba(28 * l + 10, 30 * l + 10, 66 * l + 10, 1));
    poly(ctx, top, gt);
    // glowing edge
    const e0 = P(-T.hw, T.h, T.z), e1 = P(T.hw, T.h, T.z);
    if (e0 && e1) { ctx.strokeStyle = `rgba(80,240,220,${0.15 + 0.7 * lit})`; ctx.lineWidth = Math.max(1, e0.k * 0.05); ctx.beginPath(); ctx.moveTo(e0.sx, e0.sy); ctx.lineTo(e1.sx, e1.sy); ctx.stroke(); }
  }
  // platform top
  const pl = [P(-5.8, 1.8, 57.6), P(5.8, 1.8, 57.6), P(5.8, 1.8, 66), P(-5.8, 1.8, 66)];
  poly(ctx, pl, rgba(34 * l + 10, 36 * l + 10, 78 * l + 10, 1));

  // glow behind throne
  const gc = P(0, 8, 64);
  if (gc) {
    const r = gc.k * 9;
    const gr = ctx.createRadialGradient(gc.sx, gc.sy, 0, gc.sx, gc.sy, r);
    gr.addColorStop(0, `rgba(90,240,225,${0.1 + 0.5 * lit})`); gr.addColorStop(0.5, `rgba(70,90,230,${0.05 + 0.18 * lit})`); gr.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = gr; ctx.fillRect(gc.sx - r, gc.sy - r, r * 2, r * 2);
  }
  // throne back: tall obsidian slab + crown of spikes
  const back: [number, number][] = [[-2.4, 1.8], [-2.8, 7], [-3.4, 9.4], [-2.2, 9], [-1.9, 13.4], [-1, 10.6], [0, 15.2], [1, 10.6], [1.9, 13.4], [2.2, 9], [3.4, 9.4], [2.8, 7], [2.4, 1.8]];
  const bp = back.map(([x, y]) => P(x, y, 62.5));
  if (bp.every(Boolean)) {
    const top = bp[6]!, bot = bp[0]!;
    const g = ctx.createLinearGradient(0, top.sy, 0, bot.sy);
    g.addColorStop(0, rgba(30 * l + 10, 34 * l + 10, 84 * l + 12, 1)); g.addColorStop(1, rgba(14 * l + 6, 14 * l + 6, 36 * l + 8, 1));
    poly(ctx, bp, g, `rgba(80,240,225,${0.15 + 0.7 * lit})`, Math.max(1.2, top.k * 0.05));
    // inlay lines
    ctx.strokeStyle = `rgba(80,240,225,${0.1 + 0.6 * lit})`; ctx.lineWidth = Math.max(1, top.k * 0.03);
    for (const x of [-1.4, 0, 1.4]) { const a = P(x, 2.2, 62.4), b = P(x, x === 0 ? 14 : 11, 62.4); if (a && b) { ctx.beginPath(); ctx.moveTo(a.sx, a.sy); ctx.lineTo(b.sx, b.sy); ctx.stroke(); } }
  }
  // armrests (blocks on each side of the seat)
  for (const sx of [-1, 1]) {
    const x0 = sx * 2.0, x1 = sx * 2.7;
    const q = [P(x0, 1.8, 58.2), P(x1, 1.8, 58.2), P(x1, 4.4, 58.2), P(x0, 4.4, 58.2)];
    poly(ctx, q, stone(l * 1.3), `rgba(80,240,225,${0.1 + 0.5 * lit})`, 1.2);
    const tp = [P(x0, 4.4, 58.2), P(x1, 4.4, 58.2), P(x1, 4.4, 61.4), P(x0, 4.4, 61.4)];
    poly(ctx, tp, rgba(60 * l + 20, 64 * l + 20, 120 * l + 20, 1));
  }
  void t;
}

function drawTorches(ctx: Ctx, s: HallState) {
  const { cam, W, H, t, lit } = s;
  const P = (X: number, Y: number, Z: number) => project(cam, W, H, X, Y, Z);
  ctx.globalCompositeOperation = 'lighter';
  let i = 0;
  for (const z of HALL.rows) for (const sx of [-1, 1]) {
    const p = P(sx * (HALL.colX - 1.6), 5.2, z - 1.2);
    i++;
    if (!p) continue;
    const fl = 0.75 + 0.25 * noise(t * 9 + i * 3.1, i) + 0.1 * Math.sin(t * 23 + i);
    const k = (0.22 + 0.78 * lit) * fl;
    const r = p.k * (1.6 + 2.2 * lit);
    const g = ctx.createRadialGradient(p.sx, p.sy, 0, p.sx, p.sy, r);
    g.addColorStop(0, `rgba(255,230,170,${0.9 * k})`); g.addColorStop(0.18, `rgba(255,150,60,${0.5 * k})`); g.addColorStop(1, 'rgba(255,90,20,0)');
    ctx.fillStyle = g; ctx.fillRect(p.sx - r, p.sy - r, r * 2, r * 2);
    // flame tongue
    ctx.fillStyle = `rgba(255,190,90,${0.85 * k})`;
    ctx.beginPath(); ctx.ellipse(p.sx, p.sy - p.k * 0.25, p.k * 0.2, p.k * (0.45 + 0.1 * fl), 0, 0, TAU); ctx.fill();
  }
  ctx.globalCompositeOperation = 'source-over';
  void clamp;
}

/** Foreground effects: god rays, fog, dust, embers, bloom. Drawn above the character. */
export function renderHallFx(ctx: Ctx, s: HallState) {
  const { cam, W, H, t, lit } = s;
  ctx.clearRect(0, 0, W, H);
  const P = (X: number, Y: number, Z: number) => project(cam, W, H, X, Y, Z);
  ctx.globalCompositeOperation = 'lighter';
  // god rays from the windows
  if (lit > 0.01) {
    for (const sx of [-1, 1]) for (const z of [16, 24, 32, 40, 48, 56]) {
      const a = P(sx * 13.9, 16, z - 1.6), b = P(sx * 13.9, 7, z - 1.6), c = P(sx * 13.9, 7, z + 1.6), d = P(sx * 13.9, 16, z + 1.6);
      const e = P(sx * 4.5, 0, z - 4), f = P(sx * 4.5, 0, z + 9), g2 = P(sx * 9, 0, z + 9), h = P(sx * 9, 0, z - 4);
      if (!a || !b || !c || !d || !e || !f || !g2 || !h) continue;
      const gr = ctx.createLinearGradient(a.sx, a.sy, (e.sx + g2.sx) / 2, e.sy);
      const sh = 0.7 + 0.3 * Math.sin(t * 0.6 + z);
      gr.addColorStop(0, `rgba(255,214,150,${0.17 * lit * sh})`); gr.addColorStop(1, 'rgba(255,214,150,0)');
      ctx.fillStyle = gr;
      ctx.beginPath(); ctx.moveTo(a.sx, a.sy); ctx.lineTo(d.sx, d.sy); ctx.lineTo(f.sx, f.sy); ctx.lineTo(e.sx, e.sy); ctx.closePath(); ctx.fill();
    }
  }
  // dust motes (world-space, deterministic)
  const N = 140;
  for (let i = 0; i < N; i++) {
    const x = (hash(i * 1.7) - 0.5) * 26 + Math.sin(t * 0.12 + i) * 0.8;
    const y = 1 + ((hash(i * 4.1) * 16 + t * (0.15 + hash(i) * 0.25)) % 16);
    const z = hash(i * 9.3) * 82 - 12;
    const p = P(x, y, z);
    if (!p || p.sx < -10 || p.sx > W + 10 || p.sy < -10 || p.sy > H + 10) continue;
    const tw = 0.4 + 0.6 * Math.abs(Math.sin(t * (0.6 + hash(i + 3)) + i));
    const r = Math.max(0.6, p.k * 0.035 * (0.4 + hash(i + 11)));
    ctx.fillStyle = `rgba(255,225,180,${(0.05 + 0.4 * lit) * tw * clamp(1 - Math.abs(z - cam.z - 8) / 60, 0.15, 1)})`;
    ctx.beginPath(); ctx.arc(p.sx, p.sy, r, 0, TAU); ctx.fill();
  }
  // embers drifting from the braziers
  for (let i = 0; i < 60; i++) {
    const row = HALL.rows[i % HALL.rows.length], sx = i % 2 ? 1 : -1;
    const life = (t * (0.35 + hash(i) * 0.3) + hash(i * 3)) % 1;
    const p = P(sx * (HALL.colX - 1.6) + Math.sin(life * 6 + i) * 0.5, 5.4 + life * 6, row - 1.2);
    if (!p) continue;
    ctx.fillStyle = `rgba(255,${150 + life * 60 | 0},70,${(1 - life) * (0.25 + 0.6 * lit)})`;
    ctx.beginPath(); ctx.arc(p.sx, p.sy, Math.max(0.7, p.k * 0.03), 0, TAU); ctx.fill();
  }
  // ground fog banks
  ctx.globalCompositeOperation = 'source-over';
  const horizon = P(0, 0, 40);
  if (horizon) {
    for (let i = 0; i < 6; i++) {
      const fx = ((hash(i * 2.1) + t * 0.01 * (i % 2 ? 1 : -1) + 1) % 1) * W * 1.4 - W * 0.2;
      const fy = horizon.sy + (hash(i + 5) - 0.3) * H * 0.12;
      const g = ctx.createRadialGradient(fx, fy, 0, fx, fy, W * 0.38);
      g.addColorStop(0, `rgba(120,140,200,${0.1 + 0.05 * lit})`); g.addColorStop(1, 'rgba(120,140,200,0)');
      ctx.fillStyle = g; ctx.fillRect(fx - W * 0.4, fy - H * 0.3, W * 0.8, H * 0.6);
    }
  }
}
