/** the page the camera films: #s=<scene>&dpr=1.5&set=1  (&plan=1 = only the timeline, nothing is drawn; &subs=0 = without subtitles) */
import '@fontsource/nunito/700.css'; import '@fontsource/nunito/800.css'; import '@fontsource/nunito/900.css'; import '@fontsource/cinzel/700.css'; import '@fontsource/cinzel/900.css';
import { registerCharacters } from '../../src/engine/character/registry';
import { Reel } from '../../src/engine/stage/reel';
import { fontsReady } from '../../src/studio/live';
import { UNIVERSES } from '../../src/universes/index';
const q = new URLSearchParams(location.hash.slice(1)), id = q.get('s') ?? '', W = window as unknown as Record<string, unknown>, u = UNIVERSES.find(x => x.episodes.some(e => e.scenes.some(s => s.id === id)));
if (!u?.direct) throw new Error('scena sconosciuta: ' + id); registerCharacters(u.characters); const d = await u.direct(id); W.d = d; W.tl = () => d.export();
if (!q.get('plan')) { const el = document.getElementById('r')!; if (q.get('w')) el.style.width = q.get('w') + 'px'; const reel = new Reel(el, d, u.worlds, { dpr: +(q.get('dpr') ?? 1), setDpr: +(q.get('set') ?? 1) }); reel.showSubs = q.get('subs') !== '0'; W.reel = reel; W.show = (t: number) => { reel.renderAt(t); }; await fontsReady(); await reel.prepare(); reel.renderAt(+(q.get('t') ?? 0)); W.ready = true; }
