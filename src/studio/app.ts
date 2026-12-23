import '@fontsource/nunito/600.css'; import '@fontsource/nunito/700.css'; import '@fontsource/nunito/800.css'; import '@fontsource/nunito/900.css'; import '@fontsource/cinzel/700.css'; import '@fontsource/cinzel/900.css';
import './ui.css';
import { loadColors, registerCharacters } from '../engine/character/registry';
import { UNIVERSES } from '../universes/index';
import type { Cleanup } from './dom';
import { castPage } from './pages/cast';
import { characterPage } from './pages/character';
import { episodesPage, homePage, scenePage, scriptPage } from './pages/watch';

const COLORS = 'mosaica.colori';
type Page = (root: HTMLElement, arg: string) => Cleanup;
const ROUTES: Record<string, { page: Page; tab: string }> = {
  '': { page: homePage, tab: 'home' }, episodi: { page: episodesPage, tab: 'episodi' }, scena: { page: scenePage, tab: 'episodi' }, copione: { page: scriptPage, tab: 'episodi' },
  personaggi: { page: castPage, tab: 'personaggi' }, personaggio: { page: characterPage, tab: 'personaggi' },
};
const TABS: [string, string, string][] = [['home', '#/', 'Episodi completi'], ['episodi', '#/episodi', 'Scene e copioni'], ['personaggi', '#/personaggi', 'Personaggi']];
/** addresses of the first version of the site */
const OLD: Record<string, string> = { episodes: 'episodi', bible: 'personaggi', galleria: 'personaggi', character: 'personaggio', scene: 'episodi' };

export function startApp(root: HTMLElement) {
  for (const u of UNIVERSES) registerCharacters(u.characters);
  try { loadColors(JSON.parse(localStorage.getItem(COLORS) ?? '{}'), c => { try { localStorage.setItem(COLORS, JSON.stringify(c)); } catch { /* private browsing: the change lasts until the page is closed */ } }); } catch { loadColors({}); }
  root.innerHTML = `<a class="skip" href="#view">Vai al contenuto</a><header class="top"><a class="brand" href="#/">Mosaica<span>studio di animazione</span></a><nav aria-label="Principale">${TABS.map(([k, h, n]) => `<a href="${h}" data-tab="${k}">${n}</a>`).join('')}</nav></header><main id="view" tabindex="-1"></main>
    <footer>Motore, personaggi, storia, musica e voci di Mosaica sono originali. Ciò che crei o importi resta su questo dispositivo.</footer>`;
  const view = root.querySelector('#view') as HTMLElement; let done: Cleanup | null = null;
  const route = () => {
    const [p0 = '', ...rest] = location.hash.replace(/^#\/?/, '').split('/'), p = OLD[p0] ?? p0, r = ROUTES[p] ?? ROUTES[''], arg = decodeURIComponent(rest.join('/')); if (location.hash === '#view') return;
    done?.(); done = null; document.body.dataset.page = p || 'home'; view.innerHTML = '';
    try { done = r.page(view, arg); } catch (e) { console.error(e); view.innerHTML = '<h1>Qualcosa non ha funzionato</h1><p>Ricarica la pagina; se succede ancora, torna agli <a href="#/">episodi completi</a>.</p>'; }
    root.querySelectorAll<HTMLElement>('[data-tab]').forEach(a => { const on = a.dataset.tab === r.tab; a.classList.toggle('on', on); if (on) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current'); }); window.scrollTo(0, 0);
  };
  addEventListener('hashchange', route); route();
}
