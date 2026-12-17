export interface Cam { x: number; y: number; z: number; f: number; tilt: number; roll: number }
export interface Proj { sx: number; sy: number; k: number }

/** Pinhole projection. f = focal length as a fraction of stage width; tilt shifts the horizon (fraction of height). */
export function project(cam: Cam, W: number, H: number, X: number, Y: number, Z: number): Proj | null {
  const dz = Z - cam.z;
  if (dz < 0.2) return null;
  const k = cam.f * W / dz;
  return { sx: W / 2 + (X - cam.x) * k, sy: H / 2 - (Y - cam.y) * k + cam.tilt * H, k };
}
