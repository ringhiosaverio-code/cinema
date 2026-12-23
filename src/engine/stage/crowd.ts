import * as THREE from 'three';
import type { CharacterDef } from '../character/schema';
import { shade } from '../core/math';
import { Figure } from '../figure/figure';
import { makePose, PartialPose } from '../figure/pose';
import { FACES, KEYS } from '../anim/keys';
import { PX } from './actor';

/** Drawn extras: bystanders are the same figures as the cast, painted once into an atlas and instanced on the set */
export interface ExtraLook { base: CharacterDef; colors?: Record<string, string>; look?: Partial<NonNullable<CharacterDef['look']>>; toon?: CharacterDef['toon'] }
const POSES: { p: PartialPose; yaw: number }[] = [
  { p: { ...KEYS.stand }, yaw: 12 }, { p: { ...KEYS.clasp, ...FACES.worried }, yaw: -14 }, { p: { ...KEYS.cheer, ...FACES.grin, mouthOpen: 0.8 }, yaw: 8 }, { p: { ...KEYS.raise, ...FACES.grin, mouthOpen: 0.7 }, yaw: -10 }, { p: { ...KEYS.stand }, yaw: 180 }, { p: { ...KEYS.cheer }, yaw: 180 }, { p: { ...KEYS.bow }, yaw: 20 }, { p: { ...KEYS.salute, prop: 1, rh: 4, rx: 0.3, ry: -0.5, rz: 0.4 }, yaw: 0 },
];
export const CELL = { stand: 0, worry: 1, cheerA: 2, cheerB: 3, back: 4, backCheer: 5, kneel: 6, guard: 7 };
const CW = 180, CH = 320, VW = 520, VH = 924;       // cell size, visible part of the figure's space
const svgImage = async (svg: string) => { const i = new Image(); i.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg); await i.decode(); return i; };
const pending: Promise<unknown>[] = [];
export const crowdsReady = () => Promise.all(pending);

export class CrowdAtlas {
  readonly tex: THREE.CanvasTexture; readonly cols: number;
  constructor(looks: ExtraLook[], light?: { key: string; amb: string }) {
    this.cols = looks.length; const cv = document.createElement('canvas'); cv.width = CW * looks.length; cv.height = CH * POSES.length; const g = cv.getContext('2d')!; this.tex = new THREE.CanvasTexture(cv); this.tex.colorSpace = THREE.SRGBColorSpace; this.tex.anisotropy = 4;
    pending.push(Promise.all(looks.flatMap((l, i) => { const c = { ...l.base.colors, ...l.colors }; if (l.colors?.outfit) { c.outfitDark = l.colors.outfitDark ?? shade(l.colors.outfit, -0.4); c.boot = shade(l.colors.outfit, -0.55); }
      const fig = new Figure({ ...l.base, colors: c, look: { ...l.base.look!, ...l.look }, toon: { ...l.base.toon, scarf: undefined, bag: undefined, goggles: undefined, ...l.toon } } as CharacterDef);
      return POSES.map(async ({ p, yaw }, r) => { fig.render(makePose({ wind: 0 }, p), 1.3 + i, { yaw, lw: 2, light: { key: light?.key ?? '#ffffff', amb: light?.amb ?? '#9a90c4', side: -1, rim: '#fff4dc', rimK: 0.3, soft: 0.1 } }); const s = fig.svg.cloneNode(true) as SVGSVGElement; s.setAttribute('xmlns', 'http://www.w3.org/2000/svg'); s.setAttribute('viewBox', `${200 - VW / 2} ${800 - VH} ${VW} ${VH}`); s.setAttribute('width', String(CW)); s.setAttribute('height', String(CH)); s.removeAttribute('style'); g.drawImage(await svgImage(new XMLSerializer().serializeToString(s)), i * CW, r * CH, CW, CH); });
    })).then(() => { this.tex.needsUpdate = true; }).catch(e => console.warn('comparse non disegnate', e)));
  }
}
/** billboards standing on the ground, turned towards the camera around the vertical */
export class Crowd {
  mesh: THREE.InstancedMesh; private cell: THREE.InstancedBufferAttribute; private tmp = new THREE.Object3D(); readonly mat: THREE.MeshBasicMaterial; private P: { x: number; y: number; z: number; s: number; who: number; row: number; flip: boolean }[] = [];
  constructor(atlas: CrowdAtlas, readonly n: number, tint: THREE.ColorRepresentation = 0xffffff, gain = 1) {
    const h = VH * PX, w = VW * PX, geo = new THREE.PlaneGeometry(w, h); geo.translate(0, h / 2 - 30 * PX, 0); this.cell = new THREE.InstancedBufferAttribute(new Float32Array(n * 2), 2); geo.setAttribute('cell', this.cell);
    this.mat = new THREE.MeshBasicMaterial({ map: atlas.tex, alphaTest: 0.5, side: THREE.DoubleSide }); this.mat.color.set(tint).multiplyScalar(gain); const rows = POSES.length.toFixed(1), cols = atlas.cols.toFixed(1);
    this.mat.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 cell;').replace('#include <uv_vertex>', `#include <uv_vertex>\nvMapUv = vec2((cell.x + uv.x) / ${cols}, 1. - (cell.y + 1. - uv.y) / ${rows});`); }; this.mat.customProgramCacheKey = () => `crowd${cols}x${rows}`;
    this.mesh = new THREE.InstancedMesh(geo, this.mat, n); this.mesh.frustumCulled = false; this.mesh.count = 0; this.cols = atlas.cols;
  }
  readonly cols: number;
  set(i: number, x: number, y: number, z: number, s: number, who: number, row: number, flip = false) { this.P[i] = { x, y, z, s, who: who % this.cols, row, flip }; }
  /** face the camera; row may be animated by the set before this call. Nobody stands against the lens, nor between the camera and the subject (fd = its distance) in the close shots */
  commit(cam: THREE.Camera, n = this.P.length, fd = 0) { const T = this.tmp, F = cam.getWorldDirection(new THREE.Vector3()), C = cam.position, lim = fd && fd < 7.5 ? fd * 0.94 : 2.8; for (let i = 0; i < n; i++) { const p = this.P[i]; T.position.set(p.x, p.y, p.z); const dx = p.x - C.x, dy = p.y + 1 - C.y, dz = p.z - C.z, dep = dx * F.x + dy * F.y + dz * F.z, off = dep < Math.max(2.8, lim) && Math.hypot(dx, dy, dz) < Math.max(3.4, lim * 1.6); T.rotation.set(0, Math.atan2(cam.position.x - p.x, cam.position.z - p.z), 0); if (off) T.scale.set(0, 0, 0); else T.scale.set(p.flip ? -p.s : p.s, p.s, p.s); T.updateMatrix(); this.mesh.setMatrixAt(i, T.matrix); this.cell.setXY(i, p.who, p.row); } this.mesh.count = n; this.mesh.instanceMatrix.needsUpdate = true; this.cell.needsUpdate = true; }
  at(i: number) { return this.P[i]; }
}
