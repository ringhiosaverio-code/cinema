import { Animator, signatureClip } from '../anim/animator';
import { EXPRESSIONS, posesFor } from '../anim/library';
import { LipSync, estimateSpeech } from '../anim/lipsync';
import { Tts } from '../audio/voice';
import { DEFAULT_BIBLE } from '../bible/bible';
import { exportBible, getBible, importOverrides, isModified, onBibleChange, resetAll, resetCharacter, setColor } from '../bible/store';
import { CHAR_IDS, CharId, MAIN_IDS } from '../bible/types';
import { EPISODES, STORY, TITLES, CAST, findScene } from '../episodes/registry';
import { CHAPTERS, ScenePlayer, VoiceMode } from '../scene/player';
import { COSTUME_BOX, FACE_BOX, PORTRAIT_BOX, FULL, liveRig, setBox, staticRig } from './mount';
import { onFrame } from './loop';

export type Cleanup = () => void;
const esc = (s: string) => s.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]!));
const fmt = (t: number) => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, '0')}`;

export const SAMPLE_LINE: Record<string, string> = {
  valdrek: 'Ogni mondo che cade è un mattone del mio trono.',
  halcyon: 'Calibrazione completata. Adesso viene la parte divertente.',
  brontar: 'Che la tempesta mi ascolti: oggi nessuno cadrà.',
  filo: 'Ehi, tranquilli! Ho tutto sotto controllo. Più o meno.',
  ilyara: 'Vi osservo da prima che aveste un nome.',
  sira: 'Ogni persona ha una nota. Io la ascolto.',
  dorian: 'Ho una sola missione: proteggere il trono.',
  aldric: 'Avevo un figlio. Si chiamava Jem.',
  naia: 'Mi dispiace per tutti.',
  vesna: 'La memoria non si cancella: si addormenta.',
  brann: 'L\'ordine è una forma di misericordia.',
  maelis: 'Io sto sempre dalla parte di chi vince.',
  ines: 'Non c\'è un posto dove io non possa arrivare.',
  bruno: 'Non sono un mostro. Sono solo grande.',
  kaa: 'Se corri, ti prendo.',
  ruth: 'La pace non è debolezza.',
  cassian: 'Quanto vale una pace con le sbarre?',
  hui: 'La fiducia è un debito che si paga a rate.',
  lume: 'Io prego con le mani.',
  dax: 'C\'è sempre una porta sul retro.',
  tobias: 'Alla fine ti diranno che sei libero.',
  lio: 'Non sono scemo, mamma.',
  nera: 'Hai portato la canzone delle formiche?',
  ilse: 'Domani non lavori, vero?',
  nico: 'Le mele erano in saldo.',
  anselm: 'Papà, non stringere troppo.',
};

// ============================================================ GALLERY
export function galleryPage(root: HTMLElement): Cleanup {
  const off: Cleanup[] = [];
  const draw = () => {
    off.splice(0).forEach(f => f());
    root.innerHTML = `
      <section class="hero"><h1>Galleria dei personaggi</h1>
      <p>Tutto il cast della serie: i cinque protagonisti animati dal vivo e gli altri personaggi della storia. ognuno con la propria firma di movimento. Tocca una scheda per il Character Design completo.</p><details open class="story"><summary>La storia in breve</summary><p>${STORY.premise}</p></details></section>
      <div class="cards">${CHAR_IDS.map(id => { const b = getBible(id); return `
        <a class="card" href="#/character/${id}" aria-label="Scheda di ${b.name}">
          <div class="cardfig" data-live="${id}"></div>
          <div class="cardtxt"><h2>${b.name} <small>— ${TITLES[id]}</small></h2><p class="role">${b.role}</p><p class="tag">“${b.tagline}”</p>
          <p class="plot">${STORY.roles[id] ?? b.alias}</p>
          <div class="sw">${b.swatches.slice(0, 6).map(s => `<i style="background:${b.colors[s.key]}" title="${s.label}"></i>`).join('')}</div></div>
        </a>`; }).join('')}</div>`;
    CHAR_IDS.filter(id => !(MAIN_IDS as readonly string[]).includes(id)).forEach(id => {
      const host = root.querySelector(`[data-live="${id}"]`) as HTMLElement; host.innerHTML = ''; host.appendChild(staticRig(id, { expr: 'neutral' }).svg);
    });
    const lives = MAIN_IDS.map(id => { const host = root.querySelector(`[data-live="${id}"]`) as HTMLElement; return liveRig(host, id, id === 'ilyara' ? [0, 0, 400, 800] : FULL); });
    // each card cycles through expressions so the gallery is never static
    lives.forEach(({ an }, i) => { an.idleAmp = 1; setTimeout(() => cycle(an, i), 600 + i * 350); });
    off.push(onFrame((dt, t) => lives.forEach(l => l.an.update(dt, t))));
    const timers: number[] = [];
    function cycle(an: Animator, i: number) {
      const exprs = ['neutral', 'stern', 'smirk', 'determined', 'neutral', 'surprise'];
      let k = 0;
      timers.push(window.setInterval(() => { an.setExpression(exprs[k++ % exprs.length]); }, 2200 + i * 300));
    }
    off.push(() => timers.forEach(clearInterval));
  };
  draw();
  const un = onBibleChange(draw);
  return () => { un(); off.forEach(f => f()); };
}
const labelStyle = (s: string) => ({ solemn: 'Solenne', mechanical: 'Meccanico', powerful: 'Potente', agile: 'Agile', fluid: 'Fluido' } as Record<string, string>)[s] ?? s;

// ============================================================ CHARACTER SHEET
export function sheetPage(root: HTMLElement, id: CharId): Cleanup {
  const off: Cleanup[] = [];
  const tts = new Tts();
  const draw = () => {
    off.splice(0).forEach(f => f());
    const b = getBible(id);
    const poses = posesFor(id);
    root.innerHTML = `
    <nav class="crumbs"><a href="#/galleria">← Galleria</a>${CHAR_IDS.map(c => `<a class="pill ${c === id ? 'on' : ''}" href="#/character/${c}">${getBible(c).name}</a>`).join('')}</nav>
    <header class="sheethead"><div><h1>${b.name} <small>— ${TITLES[id]}</small></h1><p class="alias">${b.alias}</p><p class="role">${b.role}</p><p class="tag">“${b.tagline}”</p></div></header>

    <h2 class="sec">Turnaround e dettagli</h2>
    <div class="views">
      <figure><div data-v="front"></div><figcaption>Ritratto frontale</figcaption></figure>
      <figure><div data-v="three"></div><figcaption>Vista a tre quarti</figcaption></figure>
      <figure><div data-v="side"></div><figcaption>Vista laterale</figcaption></figure>
      <figure class="tall"><div data-v="full"></div><figcaption>Figura intera</figcaption></figure>
      <figure><div data-v="face"></div><figcaption>Dettaglio del volto</figcaption></figure>
      <figure><div data-v="costume"></div><figcaption>Dettaglio del costume</figcaption></figure>
    </div>
    <p class="note">Le viste laterale e a tre quarti sono ottenute dal rig parametrico (rotazione di testa e corpo con parallasse dei tratti): stessa geometria, stessi colori, stessa identità in ogni angolazione.</p>

    <h2 class="sec">Espressioni facciali</h2>
    <div class="grid8">${EXPRESSIONS.map(e => `<figure><div data-e="${e.id}"></div><figcaption>${e.label}</figcaption></figure>`).join('')}</div>

    <h2 class="sec">Pose dinamiche</h2>
    <div class="grid8 poses">${poses.map(p => `<figure><div data-p="${p.id}"></div><figcaption>${p.label}</figcaption></figure>`).join('')}</div>

    <h2 class="sec">Animazione dal vivo</h2>
    <div class="play">
      <div class="stagebox"><div id="live" aria-label="Anteprima animata di ${b.name}"></div></div>
      <div class="controls">
        <label>Espressione<select id="selE">${EXPRESSIONS.map(e => `<option value="${e.id}">${e.label}</option>`).join('')}</select></label>
        <label>Posa<select id="selP">${poses.map(p => `<option value="${p.id}">${p.label}</option>`).join('')}</select></label>
        <label>Intensità idle<input id="idle" type="range" min="0" max="2" step="0.05" value="1"></label>
        <div class="btns"><button id="bSig">▶ Azione speciale</button><button id="bSay">💬 Pronuncia battuta</button></div>
        <p class="note small"><b>Movimento:</b> ${b.motion.summary}</p>
        <p class="note small" id="sayline">“${SAMPLE_LINE[id]}”</p>
        <label class="chk"><input type="checkbox" id="useTts" ${tts.hasItalian ? 'checked' : ''} ${tts.hasItalian ? '' : 'disabled'}> Voce del browser${tts.hasItalian ? '' : ' (nessuna voce italiana disponibile: solo sincronia labiale)'}</label>
      </div>
    </div>

    <h2 class="sec">Palette cromatica</h2>
    <div class="palette">${b.swatches.map(s => `<div class="chip"><i style="background:${b.colors[s.key]}"></i><span><b>${s.label}</b><code>${b.colors[s.key]}</code></span></div>`).join('')}
      <div class="chip"><i style="background:${b.eyes.color}"></i><span><b>Occhi</b><code>${b.eyes.color}</code></span></div></div>
    <p class="note">${b.eyes.note}</p>

    <h2 class="sec">Scheda tecnica</h2>
    <div class="facts">
      <section><h3>Caratteristiche fisiche</h3><ul>${b.physical.map(x => `<li>${x}</li>`).join('')}</ul>
        <dl class="dl"><dt>Altezza</dt><dd>${b.proportions.heightCm} cm</dd><dt>Proporzioni</dt><dd>${b.proportions.heads} teste</dd></dl></section>
      <section><h3>Tratti distintivi (immutabili)</h3><ul>${b.features.map(x => `<li>${x}</li>`).join('')}</ul></section>
      <section><h3>Accessori</h3><ul>${b.accessories.map(x => `<li>${x}</li>`).join('')}</ul></section>
      <section><h3>Costume</h3><ul>${b.costume.map(x => `<li>${x}</li>`).join('')}</ul></section>
      <section><h3>Stile di movimento</h3><p><b>${labelStyle(b.motion.style)}</b> — ${b.motion.summary}</p><p class="small">Voce: ${b.voice.note}</p></section>
    </div>`;

    // --- mount static views
    const put = (sel: string, rig: ReturnType<typeof staticRig>) => { const h = root.querySelector(sel) as HTMLElement; h.appendChild(rig.svg); };
    put('[data-v=front]', staticRig(id, { box: PORTRAIT_BOX[id], yaw: 0 }));
    put('[data-v=three]', staticRig(id, { box: PORTRAIT_BOX[id], yaw: 0.55 }));
    put('[data-v=side]', staticRig(id, { box: PORTRAIT_BOX[id], yaw: 1 }));
    put('[data-v=full]', staticRig(id, { box: FULL }));
    put('[data-v=face]', staticRig(id, { box: FACE_BOX[id], expr: 'stern' }));
    put('[data-v=costume]', staticRig(id, { box: COSTUME_BOX }));
    for (const e of EXPRESSIONS) put(`[data-e=${e.id}]`, staticRig(id, { box: FACE_BOX[id], expr: e.id, t: 1.3 }));
    for (const p of poses) put(`[data-p=${p.id}]`, staticRig(id, { box: FULL, pose: p.id, expr: p.pose.power ? 'determined' : 'neutral' }));

    // --- live playground
    const { an } = liveRig(root.querySelector('#live') as HTMLElement, id, FULL);
    off.push(onFrame((dt, t) => an.update(dt, t)));
    const $ = <T extends HTMLElement>(s: string) => root.querySelector(s) as T;
    $<HTMLSelectElement>('#selE').onchange = e => an.setExpression((e.target as HTMLSelectElement).value);
    $<HTMLSelectElement>('#selP').onchange = e => an.setPose((e.target as HTMLSelectElement).value);
    $<HTMLInputElement>('#idle').oninput = e => { an.idleAmp = +(e.target as HTMLInputElement).value; };
    $('#bSig').onclick = () => an.playClip(signatureClip(id));
    $('#bSay').onclick = () => {
      const line = SAMPLE_LINE[id], useTts = ($<HTMLInputElement>('#useTts')).checked;
      const rate = b.voice.rate;
      const ls = new LipSync(line, estimateSpeech(line, rate));
      an.speak(ls);
      if (useTts) tts.speak(line, { rate, pitch: b.voice.pitch, volume: 1, onBoundary: i => ls.syncBoundary(i, an.time - (an.lip?.t0 ?? an.time)) });
    };
    off.push(() => tts.cancel());
  };
  draw();
  const un = onBibleChange(draw);
  return () => { un(); off.forEach(f => f()); };
}

// ============================================================ SCENE
export function scenePage(root: HTMLElement, rawId = 'pilot'): Cleanup {
  const auto = rawId.endsWith('~auto'); const sceneId = rawId.replace('~auto', '');
  const sc = findScene(sceneId) ?? findScene('pilot')!;
  const ep = EPISODES.find(e => e.scenes.includes(sc))!; const idx = ep.scenes.indexOf(sc); const next = ep.scenes[idx + 1];
  root.innerHTML = `
    <nav class="crumbs"><a href="#/galleria">← Galleria</a><a class="pill" href="#/episodes">Episodi</a>${auto ? `<span class="pill">Episodio ${ep.number} · scena ${idx + 1}/${ep.scenes.length}</span>` : ''}</nav>
    <h1 class="scenetitle">${sc.def.title}</h1>
    <p class="note">${sc.logline} · ${sc.def.duration} s · animazione in tempo reale, musica orchestrale originale, dialogo sincronizzato.</p>
    <div id="splayer"></div>
    <div class="transport" role="group" aria-label="Controlli">
      <button id="play" class="primary" aria-label="Riproduci">▶ Riproduci</button>
      <button id="restart" aria-label="Ricomincia">⟲</button>
      <div class="scrub"><input id="seek" type="range" min="0" max="${sc.def.duration}" step="0.01" value="0" aria-label="Posizione"><div class="chap" id="chap"></div></div>
      <span id="time" class="time">0:00 / ${fmt(sc.def.duration)}</span>
      <button id="mute" aria-label="Audio">🔊</button>
      <label class="vsel">Voce
        <select id="vmode"><option value="auto">Automatica (doppiaggio registrato)</option><option value="rec">Doppiaggio registrato</option><option value="tts">Voce del browser</option><option value="formant">Voce a formanti (effetto)</option><option value="off">Solo sottotitoli</option></select></label>
      <button id="fs" aria-label="Schermo intero">⛶</button>
    </div>
    <p id="vinfo" class="note small"></p>
    <details open class="story"><summary>Chi è chi</summary><p>${STORY.pilot}</p><ul class="who">${CHAR_IDS.map(c => `<li><b>${getBible(c).name}</b> — ${TITLES[c]}: ${STORY.roles[c]}</li>`).join('')}</ul></details>
    <div class="shots"><h3>Inquadrature</h3><ol>${sc.shots.map(s => `<li><button data-t="${s.t}"><span>${fmt(s.t)}</span>${s.name}</button></li>`).join('')}</ol></div>`;
  const host = root.querySelector('#splayer') as HTMLElement;
  const player = new ScenePlayer(host, sc.def);
  const $ = <T extends HTMLElement>(s: string) => root.querySelector(s) as T;
  const seek = $<HTMLInputElement>('#seek'), play = $('#play'), time = $('#time');
  const chap = $('#chap');
  chap.innerHTML = CHAPTERS.map(([t, n]) => `<i style="left:${t / sc.def.duration * 100}%" title="${n}"></i>`).join('');
  player.onTick = (t, playing) => {
    seek.value = String(t); time.textContent = `${fmt(t)} / ${fmt(sc.def.duration)}`;
    play.textContent = playing ? '❚❚ Pausa' : '▶ Riproduci';
    if (auto && !playing && t >= sc.def.duration - 0.05 && next) location.hash = '#/scene/' + next.def.id + '~auto';
  };
  if (auto) setTimeout(() => { void player.play(); }, 300);
  player.onStatus = s => { ($('.statusline') as HTMLElement).textContent = s; };
  play.onclick = () => { void player.toggle(); };
  $('#restart').onclick = () => { player.seek(0); void player.play(); };
  seek.oninput = () => player.seek(+seek.value);
  $('#mute').onclick = e => { const m = !player.muted; player.setMuted(m); (e.currentTarget as HTMLElement).textContent = m ? '🔇' : '🔊'; };
  $<HTMLSelectElement>('#vmode').onchange = e => { player.setVoiceMode((e.target as HTMLSelectElement).value as VoiceMode); info(); };
  $('#fs').onclick = () => { const s = host.querySelector('.stage') as HTMLElement; if (document.fullscreenElement) void document.exitFullscreen(); else void s.requestFullscreen?.(); };
  root.querySelectorAll<HTMLElement>('[data-t]').forEach(b => b.onclick = () => { player.seek(+b.dataset.t!); });
  const info = () => {
    const v = player.resolvedVoice;
    $('#vinfo').textContent = v === 'rec' ? 'Doppiaggio italiano preregistrato per ogni battuta (voci neurali italiane, un timbro per personaggio, generate al computer), con ambienti sonori ed effetti; le labbra seguono la durata reale della registrazione.'
      : v === 'tts' ? 'Il dialogo è pronunciato dalla voce italiana del tuo browser (nessun servizio a pagamento); il movimento delle labbra si risincronizza sulle parole.'
      : v === 'formant' ? 'Nessuna voce italiana nel browser: il dialogo usa una voce sintetica a formanti, bloccata al movimento delle labbra (è un effetto vocale, non parlato). I sottotitoli riportano il testo.'
      : 'Solo sottotitoli: musica e sincronia labiale restano attive.';
  };
  info();
  const key = (e: KeyboardEvent) => {
    if ((e.target as HTMLElement).tagName === 'SELECT') return;
    if (e.code === 'Space') { e.preventDefault(); void player.toggle(); }
    if (e.code === 'ArrowRight') player.seek(player.t + 2);
    if (e.code === 'ArrowLeft') player.seek(player.t - 2);
    if (e.code === 'KeyF') $('#fs').click();
  };
  window.addEventListener('keydown', key);
  (window as any).__player = player;
  return () => { window.removeEventListener('keydown', key); player.destroy(); delete (window as any).__player; };
}

// ============================================================ BIBLE
export function biblePage(root: HTMLElement): Cleanup {
  const off: Cleanup[] = [];
  let sel: CharId = 'valdrek';
  const draw = () => {
    off.splice(0).forEach(f => f());
    const b = getBible(sel);
    root.innerHTML = `
      <h1>Character Bible</h1>
      <p class="note">Fonte unica di verità per volto, colori, proporzioni, accessori e movimento. Ogni modifica di colore si applica subito a galleria, schede e scena pilota (e a ogni scena futura, perché legge sempre da qui). Le modifiche sono salvate nel browser; esporta il JSON per condividerle.</p>
      <div class="crumbs">${CHAR_IDS.map(c => `<button class="pill ${c === sel ? 'on' : ''}" data-c="${c}">${getBible(c).name}${isModified(c) ? ' •' : ''}</button>`).join('')}</div>
      <div class="biblegrid">
        <div class="stagebox small"><div id="bprev"></div></div>
        <div>
          <h3>Colori — ${b.name}</h3>
          <div class="colors">${Object.keys(DEFAULT_BIBLE[sel].colors).map(k => `<label class="col"><input type="color" data-k="${k}" value="${b.colors[k]}"><span><b>${k}</b><code>${b.colors[k]}</code></span></label>`).join('')}</div>
          <div class="btns"><button id="rst">Ripristina ${b.name}</button><button id="rstAll">Ripristina tutti</button><button id="exp">Esporta JSON</button><label class="filebtn">Importa JSON<input id="imp" type="file" accept="application/json" hidden></label></div>
          <p id="bmsg" class="note small" role="status"></p>
          <h3>Dati invariabili</h3>
          <dl class="dl wide"><dt>Altezza</dt><dd>${b.proportions.heightCm} cm (${b.proportions.heads} teste)</dd>
          <dt>Spalle / torace / vita / fianchi</dt><dd>${b.proportions.sw} / ${b.proportions.cw} / ${b.proportions.ww} / ${b.proportions.hw} (unità rig)</dd>
          <dt>Testa</dt><dd>${b.proportions.headRx}×${b.proportions.headRy}</dd><dt>Occhi</dt><dd>${b.eyes.note}</dd>
          <dt>Movimento</dt><dd>${labelStyle(b.motion.style)}: ${b.motion.summary}</dd></dl>
          <details><summary>Tratti distintivi, accessori, costume</summary><ul>${[...b.features, ...b.accessories, ...b.costume].map(x => `<li>${x}</li>`).join('')}</ul></details>
        </div>
      </div>`;
    const { an } = liveRig(root.querySelector('#bprev') as HTMLElement, sel, FULL);
    off.push(onFrame((dt, t) => an.update(dt, t)));
    root.querySelectorAll<HTMLElement>('[data-c]').forEach(e => e.onclick = () => { sel = e.dataset.c as CharId; draw(); });
    let pending = 0;
    root.querySelectorAll<HTMLInputElement>('input[type=color]').forEach(inp => inp.oninput = () => {
      // live preview without rebuilding the page while dragging the picker
      setColorQuiet(sel, inp.dataset.k!, inp.value);
      clearTimeout(pending); pending = window.setTimeout(() => commit(inp.dataset.k!, inp.value), 120);
      inp.nextElementSibling!.querySelector('code')!.textContent = inp.value;
    });
    (root.querySelector('#rst') as HTMLElement).onclick = () => { resetCharacter(sel); };
    (root.querySelector('#rstAll') as HTMLElement).onclick = () => { resetAll(); };
    (root.querySelector('#exp') as HTMLElement).onclick = () => {
      const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([exportBible()], { type: 'application/json' })); a.download = 'character-bible.json'; a.click();
    };
    (root.querySelector('#imp') as HTMLInputElement).onchange = async e => {
      const f = (e.target as HTMLInputElement).files?.[0]; if (!f) return;
      const ok = importOverrides(await f.text());
      (root.querySelector('#bmsg') as HTMLElement).textContent = ok ? 'Bible importata.' : 'File non valido.';
    };
  };
  const quiet = new Map<string, string>();
  const setColorQuiet = (id: string, k: string, v: string) => { quiet.set(id + k, v); };
  const commit = (k: string, v: string) => { setColor(sel, k, v); };
  draw();
  const un = onBibleChange(draw);
  return () => { un(); off.forEach(f => f()); };
}

// ============================================================ EPISODES
export function episodesPage(root: HTMLElement): Cleanup {
  root.innerHTML = `
    <h1>Sistema episodi</h1><p class="note">${STORY.premise}</p>
    <details class="story" open><summary>Chi è chi: tutto il cast</summary><ul class="who">${CAST.map(c => `<li><b>${c.name}</b> — ${c.title}. ${c.role} <i>Potere:</i> ${c.power} <i>Colori:</i> ${c.color}.</li>`).join('')}</ul></details>
    <p class="note">Ogni scena è un oggetto dati (<code>SceneDef</code>): tracce di camera, luce, posa e dialogo. Il player, le inquadrature, i sottotitoli e l’audio funzionano per qualunque scena registrata; i personaggi vengono sempre letti dalla Character Bible, quindi una modifica al volto, ai colori o al costume si riflette in tutte le scene.</p>
    ${EPISODES.map(e => `<section class="ep"><h2>Episodio ${e.number} — ${e.title}</h2><p>${e.synopsis}</p>${e.scenes.length ? `<p><a class="primary btn" href="#/scene/${e.scenes[0].def.id}~auto">▶ Guarda l’episodio ${e.number} di seguito (${e.scenes.length} scene, ${fmt(e.scenes.reduce((a, x) => a + x.def.duration, 0))})</a></p>` : ''}
      ${e.scenes.map(s => `<article class="scenecard"><div><h3>${s.def.title}</h3><p>${s.logline}</p><p class="small">Durata ${s.def.duration} s · Cast: ${s.cast.map(c => getBible(c).name + ' (' + TITLES[c] + ')').join(', ')}</p>
        <ol class="small">${s.shots.map(x => `<li>${fmt(x.t)} — ${x.name}</li>`).join('')}</ol></div>
        <a class="primary btn" href="#/scene/${s.def.id}">▶ Apri scena</a></article>`).join('')}</section>`).join('')}
    <section class="ep"><h2>Come aggiungere una scena</h2>
      <ol class="small"><li>Crea un nuovo <code>SceneDef</code> accanto a <code>src/scene/pilot.ts</code> (tracce di camera <code>x,y,z,f,tilt,roll</code>, luce, pose, dialogo).</li>
      <li>Registralo in <code>src/episodes/registry.ts</code> dentro un episodio.</li>
      <li>Per un nuovo personaggio: aggiungi i dati in <code>src/bible/bible.ts</code> e il disegno in <code>src/characters/</code> (il rig fornisce pose, espressioni, sincronia labiale e idle già pronti).</li></ol>
      <p class="note small">Stato attuale: tutte e dieci le scene dell’episodio 1 sono animate (dialoghi a più voci, set 3D di Vetrata, laboratorio, arena, Confine, Sala delle Case, rovine, deserto, campo). Gli episodi 2–12 hanno copione ma non ancora animazione. Nuovi set: <code>stage3d.ts</code> (preset) e <code>vetrata3d.ts</code>.</p></section>`;
  return () => { /* nothing */ };
}
void setBox; void esc;

// ============================================================ EPISODI COMPLETI
const VIDEOS: Record<string, string> = { ep01: 'video/ep01.mp4' };
export function completePage(root: HTMLElement): Cleanup {
  const total = (e: typeof EPISODES[number]) => e.scenes.reduce((a, x) => a + x.def.duration, 0);
  root.innerHTML = `
    <h1>Episodi completi</h1>
    <p class="note">${STORY.premise}</p>
    <p class="note small">Premi play sul video: l’episodio scorre intero, senza interruzioni, con una sola traccia audio (musica, ambienti e doppiaggio).</p>
    ${EPISODES.map(e => e.scenes.length ? `
      <section class="ep full"><h2>Episodio ${e.number} — ${e.title}</h2>
        <p>${e.synopsis}</p>
        <p class="small">${e.scenes.length} scene animate · durata ${fmt(total(e))} · video unico con musica, ambienti sonori e doppiaggio italiano in una sola traccia audio.</p>
        ${VIDEOS[e.id] ? `<video class="epvideo" controls preload="metadata" playsinline src="${import.meta.env.BASE_URL}${VIDEOS[e.id]}"></video><p class="small"><a href="${import.meta.env.BASE_URL}${VIDEOS[e.id]}" download>Scarica il video (MP4)</a></p>` : ''}
        <p class="small">Scene singole (versione interattiva in tempo reale):</p>
        <ol class="small">${e.scenes.map((s, i) => `<li><a href="#/scene/${s.def.id}">${i + 1}. ${s.def.title}</a> — ${fmt(s.def.duration)}</li>`).join('')}</ol>
      </section>` : `
      <section class="ep full soon"><h2>Episodio ${e.number} — ${e.title}</h2><p>${e.synopsis}</p><p class="small">In lavorazione: sceneggiatura scritta (<code>docs/story/ep${String(e.number).padStart(2, '0')}.md</code>), animazione non ancora realizzata.</p></section>`).join('')}`;
  return () => { /* static page */ };
}
