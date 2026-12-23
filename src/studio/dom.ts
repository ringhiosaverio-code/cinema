export type Cleanup = () => void;
export const esc = (s: string) => s.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]!));
export const fmt = (t: number) => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, '0')}`;
export const $ = <T extends HTMLElement = HTMLElement>(root: ParentNode, s: string) => root.querySelector(s) as T;
export const $$ = <T extends HTMLElement = HTMLElement>(root: ParentNode, s: string) => [...root.querySelectorAll<T>(s)];
type Fn = (dt: number, t: number) => void;
const subs = new Set<Fn>(); let raf = 0, last = 0, t0 = 0;
function tick(now: number) { if (!subs.size || document.hidden) { raf = 0; return; } t0 ||= now; const dt = Math.min(0.1, (now - last) / 1000 || 0.016); last = now; subs.forEach(f => f(dt, (now - t0) / 1000)); raf = requestAnimationFrame(tick); }
const start = () => { if (!raf) { last = performance.now(); raf = requestAnimationFrame(tick); } };
document.addEventListener('visibilitychange', () => { if (!document.hidden) start(); });
/** one loop for every moving preview on the page; returns the function that stops it */
export function onFrame(fn: Fn): Cleanup { subs.add(fn); start(); return () => { subs.delete(fn); }; }
/** runs f the first time the element comes into view (drawings are not free) */
export function whenSeen(els: HTMLElement[], f: (el: HTMLElement) => void): Cleanup { const o = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { o.unobserve(e.target); f(e.target as HTMLElement); } }), { rootMargin: '300px' }); els.forEach(e => o.observe(e)); return () => o.disconnect(); }
