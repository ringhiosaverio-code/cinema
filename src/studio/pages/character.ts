import { FaceName, KeyName } from '../../engine/anim/keys';
import { baseChar, currentColors, getChar, hasChar, isModified, mergeColors, onCharactersChange, resetColors, setColor } from '../../engine/character/registry';
import { $, $$, Cleanup, esc, whenSeen } from '../dom';
import { save } from '../store';
import { CROP, drawn, LiveFigure } from '../portrait';
import { backdrop, epList, stance } from './cast';

export const FACE_LIST: [FaceName, string][] = [['neutral', 'Neutro'], ['smile', 'Sorriso'], ['grin', 'Risata'], ['smirk', 'Furbizia'], ['tender', 'Tenerezza'], ['sad', 'Tristezza'], ['cry', 'Pianto'], ['worried', 'Preoccupazione'], ['fear', 'Paura'], ['shock', 'Sorpresa'], ['angry', 'Rabbia'], ['rage', 'Furia'], ['cold', 'Freddezza'], ['doubt', 'Dubbio'], ['awe', 'Meraviglia'], ['strain', 'Sforzo']];
export const POSE_LIST: [KeyName, string][] = [['stand', 'In piedi'], ['proud', 'Fiero'], ['hips', 'Mani sui fianchi'], ['crossed', 'Braccia conserte'], ['explain', 'Spiega'], ['point', 'Indica'], ['plead', 'Supplica'], ['think', 'Pensa'], ['recoil', 'Si ritrae'], ['grief', 'Dolore'], ['cheer', 'Esulta'], ['kneel', 'In ginocchio'], ['guard', 'In guardia'], ['slash', 'Attacca'], ['block', 'Para'], ['leap', 'Salta'], ['land', 'Atterra'], ['cast', 'Usa il potere']];
const TURN: [number, string][] = [[0, 'Fronte'], [40, 'Tre quarti'], [90, 'Profilo'], [140, 'Tre quarti dietro'], [180, 'Dietro']];
const STYLE: Record<string, string> = { solemn: 'Solenne', mechanical: 'Rigido', powerful: 'Potente', agile: 'Agile', fluid: 'Naturale' };

/** MODEL SHEET – one character from every side, and the workshop where its colours can be changed */
export function characterPage(root: HTMLElement, arg: string): Cleanup {
  const id = arg.split('@')[0]; if (!hasChar(id)) { root.innerHTML = '<h1>Personaggio non trovato</h1><p><a href="#/personaggi">Torna ai personaggi</a></p>'; return () => undefined; }
  let ref = arg, seen: Cleanup = () => undefined; const c = baseChar(id), st = stance(c), list = (t: string, l?: string[]) => l?.length ? `<section><h3>${t}</h3><ul>${l.map(x => `<li>${esc(x)}</li>`).join('')}</ul></section>` : '', p = c.personality, mask = !!c.toon?.head;
  root.innerHTML = `<p class="crumbs"><a href="#/personaggi">Personaggi</a> › ${esc(c.name)}</p>
    <div class="sheet"><div class="turntable" id="live" style="background:${backdrop(c)}" role="img" aria-label="${esc(c.name)}: trascina per girarlo"></div>
      <div class="about"><h1>${esc(c.name)}</h1><p class="lead">${esc(c.title ?? '')}</p>${c.tagline ? `<blockquote>«${esc(c.tagline)}»</blockquote>` : ''}<p>${esc(c.story ?? '')}</p><p class="small">${esc(c.alias)}. ${esc(c.role)}. ${epList(c.episodes)}</p>
        <div class="controls"><label>Posa<select id="pose">${POSE_LIST.map(([k, n]) => `<option value="${k}">${n}</option>`).join('')}</select></label>${mask ? '' : `<label>Espressione<select id="face">${FACE_LIST.map(([k, n]) => `<option value="${k}">${n}</option>`).join('')}</select></label>`}<label>Movimento<select id="mode"><option value="still">Fermo</option><option value="walk">Cammina</option><option value="run">Corre</option><option value="talk">Parla</option></select></label>${c.costumes?.length ? `<label>Costume<select id="cos"><option value="${esc(id)}">Abituale</option>${c.costumes.map(k => `<option value="${esc(id + '@' + k.id)}" ${ref === id + '@' + k.id ? 'selected' : ''}>${esc(k.name)}</option>`).join('')}</select></label>` : ''}</div>
        <p class="btns"><button id="spin">Fallo girare</button></p><p class="small">Trascina la figura per guardarla da ogni lato.</p></div></div>
    <div class="facts">${c.powers?.length ? `<section><h3>Poteri</h3>${c.powers.map(x => `<p><b>${esc(x.name)}.</b> ${esc(x.text)}</p>`).join('')}</section>` : ''}
      ${p ? `<section><h3>Carattere</h3><p>${esc(p.traits.join(', '))}.</p><p><b>Vuole:</b> ${esc(p.wants)}</p><p><b>Teme:</b> ${esc(p.fears)}</p><p><b>Come parla:</b> ${esc(p.speech)}</p></section>` : ''}
      ${list('Segni che lo distinguono', c.features)}${list('Costume', c.costume)}<section><h3>Corpo e movimento</h3><ul>${c.physical.map(x => `<li>${esc(x)}</li>`).join('')}</ul><p>${STYLE[c.motion.style] ?? ''}${c.motion.summary ? `: ${esc(c.motion.summary)}` : ''}</p></section></div>
    <h2 class="sec">Da ogni lato</h2><div class="row5">${TURN.map(([y, n]) => `<figure><div data-turn="${y}"></div><figcaption>${n}</figcaption></figure>`).join('')}</div>
    ${mask ? '' : `<h2 class="sec">Espressioni</h2><div class="grid">${FACE_LIST.map(([k, n]) => `<figure><div data-face="${k}"></div><figcaption>${n}</figcaption></figure>`).join('')}</div>`}
    <h2 class="sec">Pose</h2><div class="grid">${POSE_LIST.map(([k, n]) => `<figure class="tall"><div data-pose="${k}"></div><figcaption>${n}</figcaption></figure>`).join('')}</div>
    <h2 class="sec">Colori</h2><p class="note">Cambia un colore: vale per questa scheda e per tutte le scene. Le modifiche restano su questo dispositivo.</p><div class="colors" id="colors"></div><p class="btns"><button id="reset">Torna ai colori originali</button><button id="exp">Esporta i colori</button><button id="imp">Importa i colori</button><input type="file" id="impf" accept="application/json,.json" hidden></p><p class="small" id="msg" role="status"></p>`;
  const live = new LiveFigure($(root, '#live'), ref, c.look?.wings ? [-120, 0, 640, 800] : [-20, 0, 440, 800]); live.pose(st.pose ?? 'stand');
  const views = () => {
    seen(); const clear = (e: HTMLElement) => { e.innerHTML = ''; return e; }, wide = c.look?.wings ? CROP.wide : CROP.full;
    seen = whenSeen([...$$(root, '[data-turn]'), ...$$(root, '[data-face]'), ...$$(root, '[data-pose]')], e => { const d = e.dataset; clear(e).append((d.turn ? drawn(ref, { yaw: +d.turn, crop: wide }) : d.face ? drawn(ref, { face: d.face as FaceName, yaw: 16, crop: CROP.face }) : drawn(ref, { pose: d.pose as KeyName, yaw: 34, crop: [-60, -40, 520, 860], face: d.pose === 'slash' || d.pose === 'block' ? 'angry' : 'neutral' })).svg); });
    const k = getChar(ref); $(root, '#colors').innerHTML = k.swatches.map(s => `<label><input type="color" data-key="${esc(s.key)}" value="${k.colors[s.key]}"><span>${esc(s.label)}</span></label>`).join(''); $$<HTMLInputElement>(root, '[data-key]').forEach(i => { i.onchange = () => setColor(id, i.dataset.key!, i.value); }); $<HTMLButtonElement>(root, '#reset').disabled = !isModified(id);
  };
  $<HTMLSelectElement>(root, '#pose').onchange = e => { const v = (e.target as HTMLSelectElement).value as KeyName; live.mode = 'still'; $<HTMLSelectElement>(root, '#mode').value = 'still'; live.pose(v, v === 'cast' ? { power: 1 } : {}); }; const fs = root.querySelector<HTMLSelectElement>('#face'); if (fs) fs.onchange = () => live.face(fs.value as FaceName);
  $<HTMLSelectElement>(root, '#mode').onchange = e => { live.mode = (e.target as HTMLSelectElement).value as typeof live.mode; if (live.mode === 'talk') live.pose('explain'); }; const cs = root.querySelector<HTMLSelectElement>('#cos'); if (cs) cs.onchange = () => { ref = cs.value; live.wear(ref); views(); };
  $(root, '#spin').onclick = () => { live.spin = !live.spin; $(root, '#spin').textContent = live.spin ? 'Fermalo' : 'Fallo girare'; }; $(root, '#reset').onclick = () => resetColors(id);
  const msg = (t: string) => { $(root, '#msg').textContent = t; }, file = $<HTMLInputElement>(root, '#impf'); $(root, '#exp').onclick = () => { const c = currentColors(); if (!Object.keys(c).length) { msg('Non hai ancora cambiato nessun colore.'); return; } save(new Blob([JSON.stringify(c, null, 1)], { type: 'application/json' }), 'mosaica-colori.json'); msg('Ho salvato i colori modificati di tutti i personaggi.'); };
  $(root, '#imp').onclick = () => file.click(); file.onchange = async () => { const f = file.files?.[0]; file.value = ''; if (!f) return; try { const n = mergeColors(JSON.parse(await f.text())); msg(n ? `Fatto: ${n} colori importati.` : 'In questo file non ci sono colori per i personaggi dello studio.'); } catch { msg('Questo file non è leggibile: serve un file JSON esportato da qui.'); } };
  views(); const un = onCharactersChange(() => { live.wear(ref); $(root, '#live').style.background = backdrop(getChar(ref)); views(); });
  return () => { un(); seen(); live.destroy(); };
}
