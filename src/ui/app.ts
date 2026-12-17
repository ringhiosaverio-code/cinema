import { CHAR_IDS, CharId } from '../bible/types';
import { biblePage, Cleanup, completePage, episodesPage, galleryPage, scenePage, sheetPage } from './pages';

export function startApp(root: HTMLElement) {
  root.innerHTML = `
    <header class="top"><a class="brand" href="#/"><b>BATTLEWORLD</b><span>animatic · fan project originale</span></a>
      <nav aria-label="Principale"><a href="#/" data-n="complete">Episodi completi</a><a href="#/galleria" data-n="home">Galleria</a><a href="#/scene/pilot" data-n="scene">Scena pilota</a><a href="#/bible" data-n="bible">Character Bible</a><a href="#/episodes" data-n="episodes">Episodi</a></nav></header>
    <main id="view"></main>
    <footer>Progetto fan indipendente e non ufficiale. Personaggi, musica e fondali sono originali, generati proceduralmente nel browser: nessun servizio API a pagamento.</footer>`;
  const view = root.querySelector('#view') as HTMLElement;
  let cleanup: Cleanup | null = null;
  const route = () => {
    cleanup?.(); cleanup = null; view.scrollTop = 0;
    const h = location.hash.replace(/^#\/?/, '');
    const [page, arg] = h.split('/');
    let n = 'complete';
    if (page === 'character' && CHAR_IDS.includes(arg as CharId)) { cleanup = sheetPage(view, arg as CharId); n = 'home'; }
    else if (page === 'scene') { cleanup = scenePage(view, arg || 'pilot'); n = 'scene'; }
    else if (page === 'bible') { cleanup = biblePage(view); n = 'bible'; }
    else if (page === 'episodes') { cleanup = episodesPage(view); n = 'episodes'; }
    else if (page === 'galleria') { cleanup = galleryPage(view); n = 'home'; }
    else { cleanup = completePage(view); n = 'complete'; }
    root.querySelectorAll('nav a').forEach(a => a.classList.toggle('on', (a as HTMLElement).dataset.n === n));
    document.body.dataset.page = page || 'home';
    window.scrollTo(0, 0);
  };
  window.addEventListener('hashchange', route);
  route();
}
