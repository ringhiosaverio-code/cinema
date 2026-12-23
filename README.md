# Battleworld Animatic — fan project originale

Sistema di character design + animazione cinematografica nel browser (Vite + TypeScript, zero dipendenze runtime, nessun servizio a pagamento).

**Personaggi originali** costruiti sugli archetipi della saga: Re Cenere (il Sovrano), Corazza (il Genio tecnologico), Tuonante (il Dio guerriero), Funambolo (l'Acrobata), Onnisciente (l'Entità cosmica).

- `npm install && npm run dev` — avvio; `npm run build` — typecheck + build.
- `src/bible/` Character Bible (unica fonte di colori/proporzioni/tratti; override salvati in localStorage, export/import JSON).
- `src/rig/` rig SVG parametrico (posa → fotogramma, funzione pura), `src/characters/` disegno dei 5 personaggi, `src/anim/` espressioni, pose, idle per stile, spring, lip-sync.
- `src/scene/` motore scena (camera, set 3D: sala del trono `hall3d.ts` e città di Vetrata `vetrata3d.ts`, pianeta), `pilot.ts` = tipi dati-driven della scena, `ep01*.ts` = scene dell’episodio 1; dialogo a più voci con `lines`; `src/audio/` musica orchestrale procedurale (render offline) e voce.
- `src/episodes/registry.ts` sistema episodi: ogni scena è un `SceneDef`.

## Aggiornamento: sala 3D e storia

- **Sala del trono in 3D reale** (`src/scene/hall3d.ts`, Three.js): pavimento riflettente, colonne scanalate, volte, finestre, bracieri con luci tremolanti, raggi di luce, bloom. Se WebGL non è disponibile il player ripiega sulla sala 2D (`hall.ts`).
- **12 espressioni** per personaggio e livello "vita" (`src/anim/life.ts`): battiti di ciglia, saccadi dello sguardo, rughe dinamiche.
- **Guida alla storia in italiano** (`STORY` in `src/episodes/registry.ts`): premessa e ruolo di ogni personaggio, mostrati in galleria e nella pagina Episodi.
- I personaggi sono originali (Re Cenere, Corazza, Tuonante, Funambolo, Onnisciente): ispirati ad archetipi, senza usare personaggi o nomi protetti.
- Limiti noti: viste laterali/3-4 parametriche; Re Cenere è un overlay SVG 2D sulla scena 3D; voce TTS del browser non testata su telefoni reali.

- **Cast completo**: 23 personaggi nella galleria (5 con rig dedicato, 18 con il rig parametrico `person.ts` guidato dalla Character Bible). Le sceneggiature dei 12 episodi sono in `docs/story/`.

## Doppiaggio e audio
- **Doppiaggio neurale**: `tools/make_voices.py` usa Supertonic 3 (italiano, 44,1 kHz) tramite sherpa-onnx, tutto offline. Ogni personaggio ha un timbro suo (voce base o miscela di due), ogni battuta una regia (frasi, pause, ritmo); si generano 7 ciak per frase, si scartano quelli che un riconoscitore vocale (Whisper) non trascrive bene e si tiene quello con l'intonazione più adatta all'umore. Sono voci generate al computer, non attori. `tools/dump-lines.cjs` esporta le battute dalle scene. Il player usa le registrazioni e ricade su voce del browser o formanti.
- **Disegno a cartone**: `src/rig/toon.ts` ridisegna l'intera figura a ogni posa (china a spessore variabile, ombre nette a due toni, testa che gira in 3/4, ciclo di camminata); le schede modello sono in `src/characters/toonspec.ts`. I personaggi si muovono "a due" (12 disegni al secondo). `src/scene/toonpass.ts` trasforma i set 3D in fondali dipinti con linee a china; `src/scene/crowd.ts` disegna folle e creature con lo stesso segno.
- `src/audio/ambience.ts` + `src/scene/soundplan.ts`: ambienti sonori (mercato, laboratorio, arena, confine, deserto, bosco, campo…) ed effetti (tamburi, vetro che si rompe, passi, nota del Risonatore), renderizzati proceduralmente.
