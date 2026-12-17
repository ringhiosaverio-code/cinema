import { clamp, hash, lerp, TAU } from '../core/math';

/**
 * "Mosaica": a world stitched together from fragments of different realities.
 * A Voronoi-style biome map is rasterised once, then a software sphere shader samples it every frame.
 */
const MW = 640, MH = 320, SZ = 440;
let map: Uint8ClampedArray | null = null;
let rays: { nx: number; ny: number; nz: number; lat: number; lon: number; ok: boolean }[] | null = null;

const BIOMES: [number, number, number][] = [
  [196, 150, 84], [60, 150, 120], [220, 220, 235], [150, 70, 60], [70, 100, 190], [120, 170, 70], [230, 130, 60], [90, 60, 130], [30, 40, 70],
];

function build() {
  const seeds: { x: number; y: number; b: number }[] = [];
  for (let i = 0; i < 34; i++) seeds.push({ x: hash(i * 3.7) * MW, y: (0.12 + hash(i * 6.1) * 0.76) * MH, b: Math.floor(hash(i * 9.9) * BIOMES.length) });
  map = new Uint8ClampedArray(MW * MH * 4);
  const owner = new Int16Array(MW * MH);
  for (let y = 0; y < MH; y++) for (let x = 0; x < MW; x++) {
    let best = 1e9, bi = 0, second = 1e9;
    for (let i = 0; i < seeds.length; i++) {
      let dx = Math.abs(x - seeds[i].x); if (dx > MW / 2) dx = MW - dx;
      // distort the metric so cells have jagged, hand-cut borders
      const dy = (y - seeds[i].y) * 1.6;
      const d = Math.max(0, dx * dx + dy * dy + Math.sin(x * 0.13 + y * 0.07 + i) * 380);
      if (d < best) { second = best; best = d; bi = i; } else if (d < second) second = d;
    }
    owner[y * MW + x] = bi;
    const col = BIOMES[seeds[bi].b];
    const n = 0.82 + 0.18 * Math.sin(x * 0.31 + y * 0.17 + bi) * Math.sin(y * 0.23 - x * 0.05);
    const edge = clamp((Math.sqrt(second) - Math.sqrt(best)) / 9);
    const o = (y * MW + x) * 4;
    const glow = 1 - edge;
    map[o] = col[0] * n * edge + 255 * glow * 0.95;
    map[o + 1] = col[1] * n * edge + 190 * glow * 0.9;
    map[o + 2] = col[2] * n * edge + 120 * glow * 0.7;
    map[o + 3] = glow > 0.5 ? 255 : 0;   // alpha marks seams (emissive)
  }
  rays = [];
  for (let y = 0; y < SZ; y++) for (let x = 0; x < SZ; x++) {
    const px = (x / (SZ - 1)) * 2 - 1, py = (y / (SZ - 1)) * 2 - 1;
    const r2 = px * px + py * py;
    if (r2 > 1) { rays.push({ nx: 0, ny: 0, nz: 0, lat: 0, lon: 0, ok: false }); continue; }
    const nz = Math.sqrt(1 - r2);
    rays.push({ nx: px, ny: -py, nz, lat: Math.asin(-py), lon: Math.atan2(px, nz), ok: true });
  }
}

let off: HTMLCanvasElement | null = null, offCtx: CanvasRenderingContext2D | null = null, img: ImageData | null = null;

export function renderPlanet(ctx: CanvasRenderingContext2D, W: number, H: number, t: number, zoom: number, cx: number, cy: number) {
  if (!map) build();
  if (!off) { off = document.createElement('canvas'); off.width = off.height = SZ; offCtx = off.getContext('2d')!; img = offCtx.createImageData(SZ, SZ); }
  const rot = t * 0.12;
  const data = img!.data;
  const lx = -0.55, ly = 0.42, lz = 0.72;   // sun direction
  const ll = Math.hypot(lx, ly, lz);
  for (let i = 0; i < rays!.length; i++) {
    const r = rays![i], o = i * 4;
    if (!r.ok) { data[o + 3] = 0; continue; }
    let u = ((r.lon + rot) / TAU) % 1; if (u < 0) u += 1;
    const v = clamp(0.5 - r.lat / Math.PI, 0, 0.999);
    const mi = ((v * MH | 0) * MW + (u * MW | 0)) * 4;
    const dif = clamp((r.nx * lx + r.ny * ly + r.nz * lz) / ll, 0, 1);
    const rim = Math.pow(1 - r.nz, 2.4);
    const seam = map![mi + 3] ? 1 : 0;
    const lightK = 0.1 + 0.95 * dif;
    data[o] = clamp(map![mi] * (seam ? 1 : lightK) + rim * 120, 0, 255);
    data[o + 1] = clamp(map![mi + 1] * (seam ? 1 : lightK) + rim * 170, 0, 255);
    data[o + 2] = clamp(map![mi + 2] * (seam ? 1 : lightK) + rim * 255, 0, 255);
    data[o + 3] = 255;
  }
  offCtx!.putImageData(img!, 0, 0);
  const R = Math.min(W, H) * 0.42 * zoom;
  // atmosphere glow
  const g = ctx.createRadialGradient(cx, cy, R * 0.9, cx, cy, R * 1.35);
  g.addColorStop(0, 'rgba(120,180,255,.5)'); g.addColorStop(1, 'rgba(60,90,255,0)');
  ctx.fillStyle = g; ctx.fillRect(cx - R * 1.4, cy - R * 1.4, R * 2.8, R * 2.8);
  ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = 'high';
  ctx.drawImage(off, cx - R, cy - R, R * 2, R * 2);
  // shadow terminator darkening
  const sh = ctx.createRadialGradient(cx - R * 0.35, cy - R * 0.25, R * 0.4, cx, cy, R * 1.02);
  sh.addColorStop(0, 'rgba(0,0,0,0)'); sh.addColorStop(1, 'rgba(0,0,10,.55)');
  ctx.save(); ctx.beginPath(); ctx.arc(cx, cy, R, 0, TAU); ctx.clip(); ctx.fillStyle = sh; ctx.fillRect(cx - R, cy - R, R * 2, R * 2); ctx.restore();
}

/** Space backdrop: parallax stars, nebula, drifting fragments of the shattered realities. */
export function renderSpace(ctx: CanvasRenderingContext2D, W: number, H: number, t: number, cx: number, cy: number, zoom: number, fade: number) {
  ctx.fillStyle = '#02030a'; ctx.fillRect(0, 0, W, H);
  const neb = (x: number, y: number, r: number, c: string) => { const g = ctx.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, c); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.fillRect(x - r, y - r, r * 2, r * 2); };
  neb(W * 0.25 - (cx - W / 2) * 0.05, H * 0.3, W * 0.6, 'rgba(60,50,170,.30)');
  neb(W * 0.85 - (cx - W / 2) * 0.08, H * 0.7, W * 0.5, 'rgba(255,110,70,.18)');
  neb(W * 0.5, H * 0.95, W * 0.55, 'rgba(40,200,190,.14)');
  for (let i = 0; i < 220; i++) {
    const depth = 0.2 + hash(i * 2.2) * 0.8;
    const x = ((hash(i * 1.3) * W * 1.2 - (cx - W / 2) * depth * 0.2 + t * 2 * depth) % (W * 1.2) + W * 1.2) % (W * 1.2) - W * 0.1;
    const y = hash(i * 7.7) * H;
    const tw = 0.5 + 0.5 * Math.sin(t * 2 + i);
    ctx.fillStyle = `rgba(255,255,255,${(0.25 + 0.6 * depth) * (0.6 + 0.4 * tw)})`;
    ctx.fillRect(x, y, depth * 1.8 * (W / 900), depth * 1.8 * (W / 900));
  }
  // orbiting fragments (floating slabs of broken worlds)
  for (let i = 0; i < 16; i++) {
    const a = t * (0.06 + hash(i) * 0.05) + i * 1.7;
    const orbit = (0.62 + hash(i + 4) * 0.5) * Math.min(W, H) * zoom;
    const x = cx + Math.cos(a) * orbit * 1.5, y = cy + Math.sin(a) * orbit * 0.26 + (hash(i + 8) - 0.5) * H * 0.2;
    const behind = Math.sin(a) < 0;
    const sz = (6 + hash(i + 2) * 22) * (W / 1000);
    if (behind && Math.abs(x - cx) < Math.min(W, H) * 0.42 * zoom && Math.abs(y - cy) < Math.min(W, H) * 0.42 * zoom) continue;
    ctx.save(); ctx.translate(x, y); ctx.rotate(t * 0.2 + i);
    ctx.fillStyle = `rgba(${150 + hash(i) * 90 | 0},${120 + hash(i + 1) * 90 | 0},${90 + hash(i + 2) * 120 | 0},.95)`;
    ctx.beginPath(); ctx.moveTo(-sz, -sz * 0.4); ctx.lineTo(sz * 0.2, -sz * 0.9); ctx.lineTo(sz, sz * 0.3); ctx.lineTo(-sz * 0.3, sz * 0.8); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = 'rgba(255,220,160,.7)'; ctx.lineWidth = 1; ctx.stroke();
    ctx.restore();
  }
  void fade; void lerp;
}
