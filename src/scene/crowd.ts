import * as THREE from 'three';
import { getBible } from '../bible/store';
import type { CharId, PersonLook } from '../bible/types';
import { ToonRig } from '../rig/toon';
import { makePose, PartialPose } from '../rig/pose';
import { shade } from '../core/math';

/** Drawn extras: every bystander is a cartoon figure from an atlas rendered with the same renderer as the cast. */
type Extra = [CharId, string, string, string, string, PersonLook['outfit']];   // model sheet, skin, hair, outfit, trim, clothes
const CITY: Extra[] = [
  ['lume', '#e8c4a2', '#7a4a2a', '#8a6a4a', '#d8c08a', 'robe'], ['cassian', '#c58b62', '#2a2018', '#4f6a7c', '#c9b27a', 'tunic'], ['dorian', '#a8714b', '#3a2a20', '#7a4f4a', '#d8b070', 'coat'],
  ['maelis', '#f0cfae', '#c8963a', '#5a7a5a', '#e6d6a0', 'coat'], ['tobias', '#d9a577', '#3a2418', '#a05a3a', '#e0c080', 'tunic'], ['hui', '#d8ab80', '#e8e8ea', '#5a4a66', '#b8a0c8', 'robe'],
  ['sira', '#8a5a3a', '#1c1410', '#c08a3a', '#f0dca0', 'coat'], ['nico', '#e2b48c', '#8a4a2a', '#3f4b66', '#a8b8d0', 'tunic'], ['ilse', '#7a4b2e', '#181010', '#9a4a4a', '#e8c090', 'robe'],
  ['nera', '#f0cfae', '#a8642a', '#4a7a8a', '#d8e0c0', 'tunic'], ['bruno', '#c98e68', '#3a2a20', '#6b5a48', '#c8b080', 'tunic'], ['vesna', '#e8c4a2', '#5a2a1a', '#6a7a4a', '#d8d0a0', 'robe'],
];
const CHANGED: Extra[] = CITY.map((e, i) => [e[0], ['#9fc8a0', '#c8a0d8', '#e0a070', '#90b0e0', '#d8d090', '#7fb8b0'][i % 6], ['#e6d24a', '#f2f2fa', '#d86a8a', '#3a2a5a', '#5ad0c0', '#e88a3a'][(i * 5) % 6], ['#5a4468', '#44586a', '#6a4a44', '#4a6050', '#6a5a80', '#3f4a6a'][(i * 7) % 6], '#c8b0e0', e[5]]);
const GUARD: Extra[] = [['aldric', '#e4e0d8', '#23234a', '#33337a', '#c8a050', 'armor'], ['cassian', '#e4e0d8', '#23234a', '#2c2c6c', '#c8a050', 'armor']];
const SETS = { city: CITY, changed: CHANGED, guard: GUARD };
export type CrowdKind = keyof typeof SETS;
/** atlas rows */
export const ROW = { frontA: 0, frontB: 1, backA: 2, backB: 3, cheerA: 4, cheerB: 5 };
const POSES: PartialPose[] = [
  { walk: 1, phase: 0.2 }, { walk: 1, phase: 3.34 }, { walk: 1, phase: 0.2 }, { walk: 1, phase: 3.34 },
  { shL: 24, elL: -40, shR: 20, elR: -30, mouthSmile: 0.3 }, { shL: 155, elL: -18, shR: 148, elR: -22, mouthOpen: 0.8, mouthSmile: 0.7, brow: 0.5, gripL: 0.9 },
];
const CW = 160, CH = 320;
export const CROWD_H = 800 * 0.0046;

export async function svgImage(svg: string): Promise<HTMLImageElement> { const i = new Image(); i.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg); await i.decode(); return i; }

const cache = new Map<CrowdKind, { tex: THREE.CanvasTexture; cols: number }>(); const pending: Promise<unknown>[] = [];
export const crowdsReady = () => Promise.all(pending);
export const track = <T,>(p: Promise<T>) => { pending.push(p.catch(e => console.warn('disegno non riuscito', e))); return p; };

function atlas(kind: CrowdKind) {
  const hit = cache.get(kind); if (hit) return hit;
  const set = SETS[kind], cv = document.createElement('canvas'); cv.width = CW * set.length; cv.height = CH * 6; const g = cv.getContext('2d')!;
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
  track(Promise.all(set.flatMap(([id, skin, hair, outfit, trim, clothes], i) => {
    const b = getBible(id), rig = new ToonRig({ ...b, colors: { ...b.colors, skin, hair, outfit, outfitDark: shade(outfit, -0.45), trim, accent: trim, boot: shade(outfit, -0.6) }, look: { hair: 'short', outfit: clothes, mark: 'none' } }, { plain: true });
    return POSES.map(async (p, r) => {
      rig.backView = r === 2 || r === 3; rig.render(makePose(p, kind === 'guard' ? { eyeOpen: 0, headYaw: 0.02 } : { headYaw: r > 3 ? (i % 2 ? 0.25 : -0.25) : 0 }), 1.3 + i);
      rig.svg.setAttribute('width', String(CW)); rig.svg.setAttribute('height', String(CH));
      g.drawImage(await svgImage(new XMLSerializer().serializeToString(rig.svg)), i * CW, r * CH, CW, CH);
    });
  })).then(() => { tex.needsUpdate = true; }));
  const o = { tex, cols: set.length }; cache.set(kind, o); return o;
}

export class Crowd {
  mesh: THREE.InstancedMesh; readonly cols: number; private cell: THREE.InstancedBufferAttribute; private tmp = new THREE.Object3D(); private mat: THREE.MeshBasicMaterial;
  constructor(kind: CrowdKind, n: number, tint: THREE.ColorRepresentation = 0xffffff, gain = 1) {
    const { tex, cols } = atlas(kind); this.cols = cols;
    const geo = new THREE.PlaneGeometry(CROWD_H / 2, CROWD_H); geo.translate(0, CROWD_H / 2 - 30 * 0.0046, 0);
    this.cell = new THREE.InstancedBufferAttribute(new Float32Array(n * 2), 2); geo.setAttribute('cell', this.cell);
    this.mat = new THREE.MeshBasicMaterial({ map: tex, alphaTest: 0.5, side: THREE.DoubleSide }); this.mat.color.set(tint).multiplyScalar(gain);
    this.mat.onBeforeCompile = s => {
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 cell;').replace('#include <uv_vertex>', `#include <uv_vertex>\nvMapUv = vec2((cell.x + uv.x) / ${cols.toFixed(1)}, 1. - (cell.y + 1. - uv.y) / 6.);`);
    };
    this.mat.customProgramCacheKey = () => 'crowd' + cols;
    this.mesh = new THREE.InstancedMesh(geo, this.mat, n); this.mesh.frustumCulled = false;
  }
  tint(c: THREE.ColorRepresentation, gain: number) { this.mat.color.set(c).multiplyScalar(gain); }
  /** place figure i with its feet at (x, y, -Z); s = height scale, flip mirrors the drawing */
  set(i: number, x: number, y: number, Z: number, s: number, who: number, row: number, flip = false) {
    this.tmp.position.set(x, y, -Z); this.tmp.scale.set(flip ? -s : s, s, s); this.tmp.rotation.set(0, 0, 0); this.tmp.updateMatrix(); this.mesh.setMatrixAt(i, this.tmp.matrix); this.cell.setXY(i, who % this.cols, row);
  }
  commit(n = this.mesh.count) { this.mesh.count = n; this.mesh.instanceMatrix.needsUpdate = true; this.cell.needsUpdate = true; }
}

// ------------------------------------------------------------------ creature of the Dissonance (drawn crystal beast)
const pg = (p: string, c: string, o = 1) => `<polygon points="${p}" fill="${c}"${o < 1 ? ` opacity="${o}"` : ''}/>`;
const BODY = '200,30 228,84 266,36 272,104 330,92 306,152 366,196 322,246 336,326 284,384 306,478 236,484 200,414 164,484 94,478 116,384 64,326 78,246 34,196 94,152 70,92 128,104 134,36 172,84';
export const CREATURE_BODY = `<svg xmlns="http://www.w3.org/2000/svg" width="400" height="500" viewBox="0 0 400 500"><polygon points="${BODY}" fill="#17101c" stroke="#17101c" stroke-width="16" stroke-linejoin="round"/><polygon points="${BODY}" fill="#2fa9ac"/>
${pg('200,30 228,84 200,130 172,84', '#c9fff6')}${pg('134,36 172,84 128,104', '#8ff0e4')}${pg('70,92 128,104 94,152', '#8ff0e4')}${pg('266,36 272,104 228,84', '#1f7f8c')}${pg('330,92 306,152 272,104', '#1f7f8c')}
${pg('94,152 128,104 172,84 200,130 150,200', '#5fd8d0')}${pg('306,152 272,104 228,84 200,130 250,200', '#2794a0')}${pg('34,196 94,152 150,200 78,246', '#a8f8ec')}${pg('366,196 306,152 250,200 322,246', '#186a7c')}
${pg('78,246 150,200 200,300 116,384 64,326', '#46c4c2')}${pg('322,246 250,200 200,300 284,384 336,326', '#1a7484')}${pg('116,384 200,300 200,414 164,484 94,478', '#38b0b2')}${pg('284,384 200,300 200,414 236,484 306,478', '#125a6e')}
<g stroke="#17101c" stroke-width="4" fill="none" stroke-linejoin="round" opacity=".75"><path d="M200 130L150 200L200 300L250 200ZM94 152L150 200L78 246M306 152L250 200L322 246M116 384L200 300L284 384M200 300L200 414"/></g>
<path d="M112 158L186 182L176 206L130 194Z" fill="#17101c"/><path d="M288 158L214 182L224 206L270 194Z" fill="#17101c"/><path d="M126 170L178 187L172 198L136 189Z" fill="#fff3a0"/><path d="M274 170L222 187L228 198L264 189Z" fill="#fff3a0"/><circle cx="160" cy="189" r="5" fill="#d83a2a"/><circle cx="240" cy="189" r="5" fill="#d83a2a"/>
<path d="M122 236L142 224L156 240L172 226L186 244L200 228L214 244L228 226L244 240L258 224L278 236L262 284L244 268L230 290L214 272L200 294L186 272L170 290L156 268L138 284Z" fill="#17101c"/><path d="M132 238L146 232L156 250L172 236L186 254L200 238L214 254L228 236L244 250L254 232L268 238L200 246Z" fill="#eafffb"/><path d="M142 274L156 260L170 280L186 263L200 284L214 263L230 280L244 260L258 274L200 268Z" fill="#eafffb"/>
<path d="M196 318L210 346L194 366L206 396" stroke="#fff3a0" stroke-width="6" fill="none"/></svg>`;
export const CREATURE_ARM = `<svg xmlns="http://www.w3.org/2000/svg" width="220" height="420" viewBox="0 0 220 420"><g stroke="#17101c" stroke-width="9" stroke-linejoin="round"><polygon points="40,20 96,40 116,150 74,190 34,140" fill="#46c4c2"/><polygon points="74,160 122,150 176,270 130,300 84,230" fill="#2fa9ac"/><polygon points="126,276 168,262 208,350 176,330" fill="#c9fff6"/><polygon points="118,284 150,282 176,398 138,340" fill="#8ff0e4"/><polygon points="100,276 128,290 128,404 104,340" fill="#c9fff6"/></g><polygon points="70,34 96,44 112,146 88,166" fill="#1a7484"/><polygon points="108,166 122,156 170,266 146,282" fill="#1a7484"/></svg>`;
export function drawnPlane(svg: string, w: number, h: number, W: number, H: number, pivot: [number, number], gain = 1) {
  const cv = document.createElement('canvas'); cv.width = W; cv.height = H; const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
  track(svgImage(svg).then(i => { cv.getContext('2d')!.drawImage(i, 0, 0, W, H); tex.needsUpdate = true; }));
  const geo = new THREE.PlaneGeometry(w, h); geo.translate(w * (0.5 - pivot[0]), h * (pivot[1] - 0.5), 0); const m = new THREE.MeshBasicMaterial({ map: tex, alphaTest: 0.5, side: THREE.DoubleSide }); m.color.multiplyScalar(gain);
  return new THREE.Mesh(geo, m);
}
