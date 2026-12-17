# Battleworld Animatic — fan project originale

Sistema di character design + animazione cinematografica nel browser (Vite + TypeScript, zero dipendenze runtime, nessun servizio a pagamento).

**Personaggi originali** costruiti sugli archetipi della saga: Valdrek (il Sovrano), Halcyon (il Genio tecnologico), Brontar (il Dio guerriero), Filo (l'Acrobata), Ilyara (l'Entità cosmica).

- `npm install && npm run dev` — avvio; `npm run build` — typecheck + build.
- `src/bible/` Character Bible (unica fonte di colori/proporzioni/tratti; override salvati in localStorage, export/import JSON).
- `src/rig/` rig SVG parametrico (posa → fotogramma, funzione pura), `src/characters/` disegno dei 5 personaggi, `src/anim/` espressioni, pose, idle per stile, spring, lip-sync.
- `src/scene/` motore scena (camera, sala del trono Canvas, pianeta), `pilot.ts` = scena dati-driven; `src/audio/` musica orchestrale procedurale (render offline) e voce.
- `src/episodes/registry.ts` sistema episodi: ogni scena è un `SceneDef`.
