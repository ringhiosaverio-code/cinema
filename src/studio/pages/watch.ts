import { UNIVERSES } from '../../universes/index';
import { Live } from '../live';
import { $, $$, Cleanup, esc, fmt } from '../dom';
import { drawn } from '../portrait';

const BASE = import.meta.env.BASE_URL;
/** finished films that are published with the site */
const FILMS: Record<string, { src: string; note: string }> = { ep01: { src: 'video/ep01.mp4', note: 'Prima versione, 7 minuti e 7 secondi. Musica, ambienti e doppiaggio italiano in una sola traccia.' } };
const all = UNIVERSES.flatMap(u => u.episodes.map(e => ({ u, e }))), find = (id: string) => { for (const x of all) { const i = x.e.scenes.findIndex(s => s.id === id); if (i >= 0) return { ...x, i, s: x.e.scenes[i] }; } return undefined; };

export function homePage(root: HTMLElement): Cleanup {
  const u = UNIVERSES[0], films = all.filter(x => FILMS[x.e.id]), heroes = ['aldric', 'sira', 'valdrek', 'nico', 'ines'].filter(id => u.characters.some(c => c.id === id));
  root.innerHTML = `
    <section class="hero"><div class="heroes" aria-hidden="true">${heroes.map(h => `<div data-h="${h}"></div>`).join('')}</div>
      <div class="herotext"><h1>${esc(u.name)}</h1><p class="lead">${esc(u.tagline)}</p><p>${esc(u.premise)}</p>
      <p class="btns"><a class="btn primary" href="#/episodi">Guarda le scene</a><a class="btn" href="#/personaggi">Chi è chi</a></p></div></section>
    <h2 class="sec">Episodi completi</h2>
    ${films.map(({ e }) => `<section class="film"><h3>Episodio ${e.number} — ${esc(e.title)}</h3><p>${esc(e.synopsis)}</p>
      <video controls preload="metadata" playsinline src="${BASE}${FILMS[e.id].src}"></video><p class="small">${esc(FILMS[e.id].note)} <a href="${BASE}${FILMS[e.id].src}" download>Scarica il video (MP4)</a></p></section>`).join('')}`;
  heroes.forEach((h, i) => { const pose = (['proud', 'show', 'command', 'crouch', 'hips'] as const)[i], f = drawn(h, { pose, yaw: [34, 18, 4, -22, -30][i], hold: h === 'aldric' || h === 'sira', extra: { rp: 80, wing: 0.55, power: h === 'valdrek' ? 0.7 : 0 }, crop: [-20, 20, 440, 770] }); f.svg.style.overflow = 'visible'; $(root, `[data-h="${h}"]`).append(f.svg); });
  return () => undefined;
}

export function episodesPage(root: HTMLElement): Cleanup {
  root.innerHTML = UNIVERSES.map(u => { const acts = [...new Set(u.episodes.map(e => e.act))]; return `<h1>${esc(u.name)}</h1><p class="note">${esc(u.premise)}</p>` + acts.map(a => `<h2 class="sec">${esc(a)}</h2>` + u.episodes.filter(e => e.act === a).map(e => `
    <article class="ep"><span class="num" aria-hidden="true">${e.number}</span><div><h3>${esc(e.title)}</h3><p>${esc(e.synopsis)}</p>
      ${e.scenes.length ? `<ol class="scenes">${e.scenes.map(s => `<li><a href="#/scena/${s.id}"><b>${esc(s.title)}</b><i>${fmt(s.length)}</i><span>${esc(s.text)}</span></a></li>`).join('')}</ol><p class="btns"><a class="btn primary" href="#/scena/${e.scenes[0].id}~tutto">Guarda tutto di seguito (${fmt(e.scenes.reduce((q, s) => q + s.length, 0))})</a>${e.script ? `<a class="btn" href="#/copione/${e.id}">Leggi il copione</a>` : ''}</p>`
      : `<p class="small">Copione scritto, animazione da realizzare. ${e.script ? `<a href="#/copione/${e.id}">Leggi il copione</a>` : ''}</p>`}</div></article>`).join('')).join(''); }).join('');
  return () => undefined;
}

/** a scene drawn live, one after the other if asked */
export function scenePage(root: HTMLElement, arg: string): Cleanup {
  const run = arg.endsWith('~tutto'), f = find(arg.replace('~tutto', '')); if (!f) { root.innerHTML = '<h1>Scena non trovata</h1><p><a href="#/episodi">Torna agli episodi</a></p>'; return () => undefined; }
  const { u, e, i, s } = f, next = e.scenes[i + 1], prev = e.scenes[i - 1]; let live: Live | undefined, off = false;
  root.innerHTML = `<p class="crumbs"><a href="#/episodi">Episodi</a> › Episodio ${e.number}, scena ${i + 1} di ${e.scenes.length}</p><h1>${esc(s.title)}</h1><p class="note">${esc(s.text)}</p>
    <div class="screen" id="screen"><div class="wait" id="wait">Dipingo la scenografia…</div></div>
    <div class="transport"><button id="play" class="primary" disabled>Riproduci</button><input id="seek" type="range" min="0" max="${s.length}" step="0.01" value="0" aria-label="Posizione nella scena"><span class="time" id="time">0:00 / ${fmt(s.length)}</span><button id="fs">Schermo intero</button></div>
    <p class="small" id="info">Animazione disegnata in tempo reale dal tuo dispositivo, con i sottotitoli e senza audio.</p>
    <p class="btns">${prev ? `<a class="btn" href="#/scena/${prev.id}">Scena precedente</a>` : ''}${next ? `<a class="btn" href="#/scena/${next.id}">Scena successiva: ${esc(next.title)}</a>` : ''}</p>
    <h2 class="sec">Le battute</h2><ol class="lines" id="lines"></ol>`;
  const box = $(root, '#screen'), play = $<HTMLButtonElement>(root, '#play'), seek = $<HTMLInputElement>(root, '#seek'), time = $(root, '#time');
  const key = (ev: KeyboardEvent) => { if (!live || /INPUT|SELECT|TEXTAREA|BUTTON|A/.test((ev.target as HTMLElement).tagName)) return; if (ev.code === 'Space') { ev.preventDefault(); live.toggle(); } if (ev.code === 'ArrowRight') live.seek(live.t + 2); if (ev.code === 'ArrowLeft') live.seek(live.t - 2); };
  addEventListener('keydown', key);
  void (async () => {
    try {
      const d = await u.direct!(s.id); if (off) return; const host = document.createElement('div'); box.prepend(host); live = new Live(host, d, u.worlds);
      seek.max = String(d.duration); live.onTick = (t, p) => { seek.value = String(t); time.textContent = `${fmt(t)} / ${fmt(d.duration)}`; play.textContent = p ? 'Pausa' : 'Riproduci'; if (!p && t >= d.duration - 0.05 && run && next) location.hash = `#/scena/${next.id}~tutto`; };
      $(root, '#lines').innerHTML = d.lines.map(l => `<li><button data-t="${l.t0}"><i>${fmt(l.t0)}</i><b>${esc(l.who)}</b><span>${esc(l.text)}</span></button></li>`).join(''); $$(root, '[data-t]').forEach(b => { b.onclick = () => live!.seek(+b.dataset.t!); });
      await live.ready(); if (off) return; $(root, '#wait').remove(); play.disabled = false; play.onclick = () => live!.toggle(); seek.oninput = () => live!.seek(+seek.value); $(root, '#fs').onclick = () => { if (document.fullscreenElement) void document.exitFullscreen(); else void box.requestFullscreen?.(); }; if (run) void live.play();
    } catch (err) { console.error(err); const w = $(root, '#wait'); if (w) w.textContent = 'Questo browser non riesce a disegnare la scena: serve WebGL 2 attivo.'; }
  })();
  return () => { off = true; removeEventListener('keydown', key); live?.destroy(); };
}

/** screenplays: plain markdown, shown as a script */
export function scriptPage(root: HTMLElement, id: string): Cleanup {
  const x = all.find(q => q.e.id === id); if (!x?.e.script) { root.innerHTML = '<h1>Copione non trovato</h1><p><a href="#/episodi">Torna agli episodi</a></p>'; return () => undefined; }
  const i = all.indexOf(x), nav = [all[i - 1], all[i + 1]].map((q, k) => q?.e.script ? `<a class="btn" href="#/copione/${q.e.id}">${k ? 'Episodio successivo' : 'Episodio precedente'}</a>` : '').join('');
  root.innerHTML = `<p class="crumbs"><a href="#/episodi">Episodi</a> › Copione</p><h1>${esc(x.e.title)}</h1><div class="script" id="s"><p>Apro il copione…</p></div><p class="btns">${nav}</p>`;
  void x.e.script().then(t => { $(root, '#s').innerHTML = screenplay(t); }); return () => undefined;
}
const inline = (s: string) => esc(s).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/\*(.+?)\*/g, '<em>$1</em>').replace(/`(.+?)`/g, '$1');
export const screenplay = (t: string) => t.split('\n').filter((l, i) => l.trim() && !(i < 2 && /^# /.test(l))).map(l => {
  if (/^#{2,3} /.test(l)) return `<h2>${inline(l.replace(/^#+ /, ''))}</h2>`; if (/^# /.test(l)) return `<h2>${inline(l.slice(2))}</h2>`; if (/^- /.test(l)) return `<p class="li">${inline(l.slice(2))}</p>`; if (/^\*\*(ESTERNO|INTERNO|NOTTE|GIORNO)/.test(l)) return `<p class="slug">${inline(l.replace(/\*\*/g, ''))}</p>`;
  const m = l.match(/^([A-ZÀ-Ú][A-ZÀ-Ú' .’]{1,34}?)(\s*\([^)]*\))?:\s*(.+)$/); return m ? `<p class="line"><b>${esc(m[1])}</b>${m[2] ? `<i>${esc(m[2].trim())}</i>` : ''}<span>${inline(m[3])}</span></p>` : `<p>${inline(l)}</p>`;
}).join('');
