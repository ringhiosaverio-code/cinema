import * as THREE from 'three';
import { clamp, hash, hex2rgb, lerp, mix, rgba, smooth, TAU } from '../core/math';

/** KIT – building blocks of the painted sets: brushed textures, stained glass, stitched skies, simple geometry with painted gradients */
type Ctx = CanvasRenderingContext2D;
export function tex(w: number, h: number, draw: (g: Ctx) => void, o: { rep?: [number, number]; data?: boolean } = {}) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')!); const t = new THREE.CanvasTexture(c); if (!o.data) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (o.rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...o.rep); } return t;
}
let _glow: THREE.Texture | undefined;
export const glowTex = () => _glow ??= tex(64, 64, g => { const r = g.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.25, 'rgba(255,255,255,.5)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 64, 64); });
/** broad brush strokes over a base colour */
export function strokes(g: Ctx, w: number, h: number, base: string, vary: string[], n = 260, seed = 1, k = 0.16, vertical = false) {
  g.fillStyle = base; g.fillRect(0, 0, w, h); g.lineCap = 'round';
  for (let i = 0; i < n; i++) { const x = hash(i * 1.7 + seed) * w, y = hash(i * 3.3 + seed) * h, l = (0.05 + hash(i * 5.1 + seed) * 0.2) * w, a = (vertical ? Math.PI / 2 : 0) + (hash(i * 7.9 + seed) - 0.5) * 0.5; g.strokeStyle = rgba(vary[i % vary.length], k * (0.4 + hash(i + seed))); g.lineWidth = (0.008 + hash(i * 9.1 + seed) * 0.05) * w; g.beginPath(); for (const ox of [-w, 0, w]) { g.moveTo(x + ox, y); g.lineTo(x + ox + Math.cos(a) * l, y + Math.sin(a) * l); } g.stroke(); }
}
/** cut stone / planks: rows of blocks, each with its own tone, brushed edges */
export const blocks = (w: number, h: number, cols: number, rows: number, base: string, dark: string, lightC: string, o: { seed?: number; rep?: [number, number]; joint?: string; jw?: number; offset?: boolean; vary?: number } = {}) => tex(w, h, g => {
  const s = o.seed ?? 1, bw = w / cols, bh = h / rows, jw = o.jw ?? 3; strokes(g, w, h, base, [dark, lightC], 200, s, 0.14);
  for (let r = 0; r < rows; r++) for (let c = -1; c <= cols; c++) { const x = (c + (o.offset !== false && r % 2 ? 0.5 : 0)) * bw, y = r * bh, q = hash(((c + cols) % cols) * 3.7 + r * 9.1 + s) - 0.5; g.fillStyle = q > 0 ? rgba(lightC, q * (o.vary ?? 0.5)) : rgba(dark, -q * (o.vary ?? 0.5)); g.fillRect(x, y, bw, bh); g.fillStyle = rgba(lightC, 0.28); g.fillRect(x + jw, y + jw, bw - jw * 2, 2.5); g.fillStyle = rgba(dark, 0.3); g.fillRect(x + jw, y + bh - jw - 3, bw - jw * 2, 3); g.strokeStyle = o.joint ?? rgba(dark, 0.75); g.lineWidth = jw; g.strokeRect(x, y, bw, bh); }
}, { rep: o.rep ?? [1, 1] });

/** leaded glass: irregular coloured panes with dark cames; some panes shine */
export function stained(pal: string[], o: { seed?: number; cols?: number; rows?: number; lead?: string; lw?: number; lit?: string[]; litK?: number; w?: number; h?: number; rep?: [number, number]; rose?: boolean } = {}) {
  const W = o.w ?? 256, H = o.h ?? 512, C = o.cols ?? 5, R = o.rows ?? 10, S = o.seed ?? 1, lead = o.lead ?? '#1d2438', lw = o.lw ?? 5, cells: { p: [number, number][]; c: string; lit: boolean }[] = [];
  const J = (c: number, r: number): [number, number] => [(c + (((c % C) + C) % C ? (hash(((c % C) + C) % C * 5.3 + ((r % R) + R) % R * 2.9 + S) - 0.5) * 0.62 : 0)) * W / C, (r + (((r % R) + R) % R ? (hash(((c % C) + C) % C * 7.7 + ((r % R) + R) % R * 3.1 + S) - 0.5) * 0.62 : 0)) * H / R];
  for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) { const a = J(c, r), b = J(c + 1, r), d = J(c + 1, r + 1), e = J(c, r + 1), q = hash(c * 3.1 + r * 5.7 + S), lit = hash(c * 9.1 + r * 1.3 + S) < (o.litK ?? 0.16), col = (k: number) => lit ? (o.lit ?? ['#ffe2a0'])[Math.floor(k * 97) % (o.lit ?? ['x']).length] : pal[Math.floor(k * pal.length) % pal.length]; if (q < 0.45) { cells.push({ p: [a, b, d], c: col(q * 2.2), lit }, { p: [a, d, e], c: col(hash(q * 31)), lit }); } else if (q < 0.7) cells.push({ p: [b, d, e], c: col(hash(q * 17)), lit }, { p: [a, b, e], c: col(hash(q * 13)), lit }); else cells.push({ p: [a, b, d, e], c: col(hash(q * 7)), lit }); }
  const draw = (em: boolean) => (g: Ctx) => { g.fillStyle = em ? '#000' : lead; g.fillRect(0, 0, W, H); for (const k of cells) { const y0 = Math.min(...k.p.map(p => p[1])), y1 = Math.max(...k.p.map(p => p[1])), x0 = Math.min(...k.p.map(p => p[0])), gr = g.createLinearGradient(x0, y0, x0 + 20, y1); if (em) { gr.addColorStop(0, k.lit ? k.c : mix(k.c, '#000000', 0.55)); gr.addColorStop(1, k.lit ? mix(k.c, '#ff9a4a', 0.3) : mix(k.c, '#000000', 0.78)); } else { gr.addColorStop(0, mix(k.c, '#ffffff', 0.34)); gr.addColorStop(0.5, k.c); gr.addColorStop(1, mix(k.c, '#1a2a5a', 0.3)); } g.beginPath(); k.p.forEach(p => g.lineTo(p[0], p[1])); g.closePath(); g.fillStyle = gr; g.fill(); g.strokeStyle = em ? '#000' : lead; g.lineWidth = lw; g.lineJoin = 'round'; g.stroke(); } };
  return { map: tex(W, H, draw(false), { rep: o.rep ?? [1, 1] }), em: tex(W, H, draw(true), { rep: o.rep ?? [1, 1] }) };
}

// ------------------------------------------------------------------ skies
const vn = (x: number, y: number, z: number) => { const i = Math.floor(x), j = Math.floor(y), k = Math.floor(z), f = x - i, g = y - j, h = z - k, u = f * f * (3 - 2 * f), v = g * g * (3 - 2 * g), w = h * h * (3 - 2 * h), H = (a: number, b: number, c: number) => { let n = (i + a) * 374761393 + (j + b) * 668265263 + (k + c) * 2147483647; n = Math.imul(n ^ (n >>> 13), 1274126177); return ((n ^ (n >>> 16)) >>> 0) / 4294967295; }; return lerp(lerp(lerp(H(0, 0, 0), H(1, 0, 0), u), lerp(H(0, 1, 0), H(1, 1, 0), u), v), lerp(lerp(H(0, 0, 1), H(1, 0, 1), u), lerp(H(0, 1, 1), H(1, 1, 1), u), v), w); };
const fbm = (x: number, y: number, z: number, o = 4) => { let s = 0, a = 0.5, n = 0; for (let i = 0; i < o; i++) { s += vn(x, y, z) * a; n += a; a *= 0.5; x = x * 2.03 + 7.1; y = y * 2.03 + 3.7; z = z * 2.03 + 1.9; } return s / n; };
/** one patch of the stitched sky: colours from horizon to zenith, cloud colour, stars, aurora */
export interface Patch { a: string; b: string; c: string; cloud: string; ck?: number; stars?: number; aurora?: string }
export interface SkySpec { patches: Patch[]; seams: string; haze: string; hazeTop?: number; n?: number; seed?: number; seamW?: number; ground?: string }
export function stitchedSky(o: SkySpec, W = 2048, H = 1024) {
  const S = o.seed ?? 1, N = o.n ?? 22, seeds: [number, number, number][] = []; for (let i = 0; i < N; i++) { const y = 1 - (i + 0.5) / N * 1.15, r = Math.sqrt(Math.max(0, 1 - y * y)), a = i * 2.39996 + hash(i * 3.7 + S) * 1.1; seeds.push([Math.cos(a) * r, y, Math.sin(a) * r]); }
  const P = o.patches.map(p => ({ ...p, A: hex2rgb(p.a), B: hex2rgb(p.b), C: hex2rgb(p.c), K: hex2rgb(p.cloud), R: p.aurora ? hex2rgb(p.aurora) : null })), sm = hex2rgb(o.seams), hz = hex2rgb(o.haze), gd = hex2rgb(o.ground ?? o.haze), sw = o.seamW ?? 0.0042;
  return tex(W, H, g => {
    const im = g.createImageData(W, H), D = im.data;
    for (let y = 0; y < H; y++) { const th = y / H * Math.PI, el = 90 - y / H * 180, cy = Math.cos(th), sy = Math.sin(th); if (el < -12) { for (let x = 0; x < W; x++) { const i = (y * W + x) * 4; D[i] = gd[0]; D[i + 1] = gd[1]; D[i + 2] = gd[2]; D[i + 3] = 255; } continue; }
      for (let x = 0; x < W; x++) {
        const ph = x / W * TAU, dx = -Math.cos(ph) * sy, dz = Math.sin(ph) * sy, wx = dx + (vn(dx * 5, cy * 5, dz * 5) - 0.5) * 0.16, wy = cy + (vn(dx * 5 + 9, cy * 5, dz * 5) - 0.5) * 0.16, wz = dz + (vn(dx * 5, cy * 5 + 9, dz * 5) - 0.5) * 0.16;
        let b1 = -9, b2 = -9, i1 = 0, i2 = 0; for (let k = 0; k < N; k++) { const s = seeds[k], q = s[0] * wx + s[1] * wy + s[2] * wz; if (q > b1) { b2 = b1; i2 = i1; b1 = q; i1 = k; } else if (q > b2) { b2 = q; i2 = k; } }
        const p = P[(i1 * 7 + (i1 >> 1)) % P.length], e = clamp(el / 70), t = e < 0.4 ? e / 0.4 : (e - 0.4) / 0.6, F = e < 0.4 ? p.A : p.B, T = e < 0.4 ? p.B : p.C; let r = lerp(F[0], T[0], t), gg = lerp(F[1], T[1], t), b = lerp(F[2], T[2], t);
        const n = fbm(dx * 3.2 + i1 * 5, cy * 7.5, dz * 3.2, 4), cl = smooth(0.52, 0.56, n) * 0.62 + smooth(0.6, 0.63, n) * 0.38, ck = cl * (p.ck ?? 0.8); r = lerp(r, p.K[0], ck); gg = lerp(gg, p.K[1], ck); b = lerp(b, p.K[2], ck);
        if (p.stars) { const q = hash(Math.floor(x / 2) * 1.37 + Math.floor(y / 2) * 91.7); if (q > 1 - 0.0045 * p.stars) { const k = (1 - ck) * (0.5 + hash(x + y) * 0.5); r = lerp(r, 255, k); gg = lerp(gg, 250, k); b = lerp(b, 235, k); } }
        if (p.R) { const k = smooth(0.42, 0.75, fbm(dx * 6 + cy * 2, cy * 1.6, dz * 6, 3)) * smooth(0.1, 0.35, e) * 0.75; r = lerp(r, p.R[0], k); gg = lerp(gg, p.R[1], k); b = lerp(b, p.R[2], k); }
        // seams: a gold line and its stitches
        const d = b1 - b2; if (d < sw * 14) { const A = seeds[i1], B = seeds[i2], nx = A[0] - B[0], ny = A[1] - B[1], nz = A[2] - B[2], mx = A[0] + B[0], my = A[1] + B[1], mz = A[2] + B[2], cx = ny * mz - nz * my, c2 = nz * mx - nx * mz, c3 = nx * my - ny * mx, L = Math.hypot(cx, c2, c3) || 1, s = (cx * wx + c2 * wy + c3 * wz) / L, st = smooth(0.4, 0.44, Math.abs(((s * 34) % 1 + 1) % 1 - 0.5)) * (1 - smooth(sw * 4.4, sw * 5.4, d)), ln = 1 - smooth(sw * 0.8, sw * 1.7, d), gl = Math.pow(1 - clamp(d / (sw * 14)), 2) * 0.42, k = Math.max(ln, st * 0.9, gl); r = lerp(r, sm[0], k); gg = lerp(gg, sm[1], k); b = lerp(b, sm[2], k); if (ln > 0.6 || st > 0.6) { r = Math.min(255, r + 18); gg = Math.min(255, gg + 18); b = Math.min(255, b + 10); } }
        const hk = Math.pow(1 - clamp((el + 2) / (o.hazeTop ?? 20)), 1.4); r = lerp(r, hz[0], hk); gg = lerp(gg, hz[1], hk); b = lerp(b, hz[2], hk); const i = (y * W + x) * 4; D[i] = r; D[i + 1] = gg; D[i + 2] = b; D[i + 3] = 255;
      } }
    g.putImageData(im, 0, 0);
  });
}
/** heaped cartoon clouds with a lit side, on a card */
export const cloudTex = (seed: number, lit: string, mid: string, dark: string) => tex(512, 256, g => { const C = Array.from({ length: 22 }, (_, i) => { const u = i / 21, h = Math.sin(u * Math.PI); return [40 + u * 432 + (hash(i * 3 + seed) - 0.5) * 30, 205 - h * 95 * (0.5 + hash(i * 7 + seed)) , 26 + h * 44 * (0.6 + 0.5 * hash(i * 5 + seed))]; }); for (const [c, ox, oy, s] of [[dark, 0, 0, 1], [mid, -5, -9, 0.92], [lit, -12, -20, 0.74]] as const) { g.fillStyle = c; for (const [x, y, r] of C) { g.beginPath(); g.arc(x + ox, y + oy, r * s, 0, TAU); g.fill(); } } g.globalCompositeOperation = 'destination-out'; const q = g.createLinearGradient(0, 196, 0, 238); q.addColorStop(0, 'rgba(0,0,0,0)'); q.addColorStop(1, 'rgba(0,0,0,1)'); g.fillStyle = q; g.fillRect(0, 190, 512, 66); });

// ------------------------------------------------------------------ geometry
export type Mat = THREE.Material | THREE.Material[];
export class Kit {
  constructor(public g: THREE.Object3D) {}
  static flat(c: THREE.ColorRepresentation, o: THREE.MeshLambertMaterialParameters = {}) { return new THREE.MeshLambertMaterial({ color: c, ...o }); }
  static glowing(c: THREE.ColorRepresentation, k = 1, o: THREE.MeshBasicMaterialParameters = {}) { const m = new THREE.MeshBasicMaterial({ color: c, ...o }); m.color.multiplyScalar(k); return m; }
  static gloss(c: THREE.ColorRepresentation, o: THREE.MeshPhongMaterialParameters = {}) { return new THREE.MeshPhongMaterial({ color: c, shininess: 60, specular: 0x888888, ...o }); }
  mesh(geo: THREE.BufferGeometry, m: Mat, x = 0, y = 0, z = 0, o: { ry?: number; rx?: number; rz?: number; s?: number | [number, number, number]; cast?: boolean; get?: boolean } = {}) { const q = new THREE.Mesh(geo, m as THREE.Material); q.position.set(x, y, z); q.rotation.set(o.rx ?? 0, o.ry ?? 0, o.rz ?? 0); if (o.s) typeof o.s === 'number' ? q.scale.setScalar(o.s) : q.scale.set(...o.s); q.castShadow = o.cast ?? true; q.receiveShadow = o.get ?? true; this.g.add(q); return q; }
  box(w: number, h: number, d: number, m: Mat, x: number, y: number, z: number, o: Parameters<Kit['mesh']>[5] = {}) { return this.mesh(new THREE.BoxGeometry(w, h, d), m, x, y, z, o); }
  cyl(r1: number, r0: number, h: number, m: Mat, x: number, y: number, z: number, n = 16, o: Parameters<Kit['mesh']>[5] = {}) { return this.mesh(new THREE.CylinderGeometry(r1, r0, h, n), m, x, y, z, o); }
  ball(r: number, m: Mat, x: number, y: number, z: number, o: Parameters<Kit['mesh']>[5] = {}) { return this.mesh(new THREE.SphereGeometry(r, 24, 16), m, x, y, z, o); }
  plane(w: number, h: number, m: Mat, x: number, y: number, z: number, o: Parameters<Kit['mesh']>[5] = {}) { return this.mesh(new THREE.PlaneGeometry(w, h), m, x, y, z, { cast: false, ...o }); }
  floor(w: number, d: number, m: Mat, x = 0, y = 0, z = 0) { return this.plane(w, d, m, x, y, z, { rx: -Math.PI / 2 }); }
  lathe(p: [number, number][], m: Mat, x: number, y: number, z: number, n = 28, o: Parameters<Kit['mesh']>[5] = {}) { return this.mesh(new THREE.LatheGeometry(p.map(q => new THREE.Vector2(q[0], q[1])), n), m, x, y, z, o); }
  tube(p: [number, number, number][], r: number, m: Mat, n = 60) { return this.mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(p.map(q => new THREE.Vector3(...q))), n, r, 6), m, 0, 0, 0); }
  glow(x: number, y: number, z: number, s: number, c: THREE.ColorRepresentation, k = 1, o: { fog?: boolean } = {}) { const m = new THREE.SpriteMaterial({ map: glowTex(), color: c, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: k, fog: o.fog ?? false }), q = new THREE.Sprite(m); q.scale.set(s, s, 1); q.position.set(x, y, z); this.g.add(q); return q; }
  group(x = 0, y = 0, z = 0, ry = 0) { const q = new THREE.Group(); q.position.set(x, y, z); q.rotation.y = ry; this.g.add(q); return new Kit(q); }
  /** beam of light: soft additive card facing the camera around its own axis */
  shaft(x0: number, y0: number, z0: number, x1: number, y1: number, z1: number, w0: number, w1: number, c: THREE.ColorRepresentation, k: number) { const a = new THREE.Vector3(x0, y0, z0), b = new THREE.Vector3(x1, y1, z1), L = a.distanceTo(b), geo = new THREE.PlaneGeometry(1, L, 1, 1), p = geo.attributes.position as THREE.BufferAttribute; for (let i = 0; i < 4; i++) p.setX(i, p.getX(i) * (p.getY(i) > 0 ? w0 : w1)); const m = new THREE.MeshBasicMaterial({ map: _shaft ??= tex(64, 64, g => { const q = g.createLinearGradient(0, 0, 64, 0); q.addColorStop(0, 'rgba(255,255,255,0)'); q.addColorStop(0.5, 'rgba(255,255,255,1)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, 64, 64); g.globalCompositeOperation = 'destination-in'; const v = g.createLinearGradient(0, 0, 0, 64); v.addColorStop(0, 'rgba(0,0,0,1)'); v.addColorStop(1, 'rgba(0,0,0,.1)'); g.fillStyle = v; g.fillRect(0, 0, 64, 64); }), color: c, transparent: true, opacity: k, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false }), q = new THREE.Mesh(geo, m); q.position.copy(a).add(b).multiplyScalar(0.5); q.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), a.clone().sub(b).normalize()); this.g.add(q); return q; }
}
let _shaft: THREE.Texture | undefined;
/** paints a vertical gradient on a geometry (multiplied with the material: use vertexColors) */
export function grade(geo: THREE.BufferGeometry, bottom: string, top: string) { geo.computeBoundingBox(); const b = geo.boundingBox!, p = geo.attributes.position, c = new Float32Array(p.count * 3), A = new THREE.Color(bottom), B = new THREE.Color(top), q = new THREE.Color(); for (let i = 0; i < p.count; i++) { q.lerpColors(A, B, clamp((p.getY(i) - b.min.y) / (b.max.y - b.min.y || 1))); c.set([q.r, q.g, q.b], i * 3); } geo.setAttribute('color', new THREE.BufferAttribute(c, 3)); return geo; }
export function sunLight(scene: THREE.Scene, c: THREE.ColorRepresentation, k: number, az: number, el: number, target: [number, number, number], size: number, map = 2048) { const L = new THREE.DirectionalLight(c, k), a = az * Math.PI / 180, e = el * Math.PI / 180, D = size * 2.2; L.position.set(target[0] + Math.sin(a) * Math.cos(e) * D, target[1] + Math.sin(e) * D, target[2] + Math.cos(a) * Math.cos(e) * D); L.target.position.set(...target); L.castShadow = true; L.shadow.mapSize.set(map, map); const s = L.shadow.camera; s.left = s.bottom = -size; s.right = s.top = size; s.near = 0.5; s.far = D * 2; L.shadow.bias = -0.0006; L.shadow.normalBias = 0.05; scene.add(L, L.target); return L; }
export const skyDome = (map: THREE.Texture, r = 900) => { const m = new THREE.Mesh(new THREE.SphereGeometry(r, 64, 32), new THREE.MeshBasicMaterial({ map, side: THREE.BackSide, fog: false, depthWrite: false })); m.renderOrder = -10; return m; };
