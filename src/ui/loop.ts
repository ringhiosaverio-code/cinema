type Fn = (dt: number, t: number) => void;
const subs = new Set<Fn>();
let raf = 0, last = 0, t0 = 0;
function tick(now: number) {
  if (!subs.size || document.hidden) { raf = 0; return; }
  if (!t0) t0 = now;
  const dt = Math.min(0.1, (now - last) / 1000 || 0.016); last = now;
  const t = (now - t0) / 1000;
  subs.forEach(f => f(dt, t));
  raf = requestAnimationFrame(tick);
}
function start() { if (!raf) { last = performance.now(); raf = requestAnimationFrame(tick); } }
document.addEventListener('visibilitychange', () => { if (!document.hidden) start(); });
/** Shared animation loop for live character previews. Returns an unsubscribe function. */
export function onFrame(fn: Fn) { subs.add(fn); start(); return () => { subs.delete(fn); }; }
