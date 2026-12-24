# Registro di produzione

Si aggiorna a ogni passo. **Una scena è «completa» solo quando esiste un video con movimento, voci, musica e suoni, controllato contro `ep01.md`.** Storyboard e immagini ferme non bastano.

## Episodio 1, prima versione completa

| voce | valore |
|---|---|
| File | `Secret_Wars_E01_Il_giorno_dopo_la_fine.mp4` (fuori dal repository: supera i 100 MB) |
| Durata | 28 minuti e 59 secondi, titoli e crediti compresi |
| Quadro | 1920 × 1080, 24 fotogrammi al secondo, tutti disegnati |
| Video | HEVC (hvc1), bt709 |
| Audio | AAC 48 kHz, 2 canali, −16 LUFS |
| Peso | 1343 MB |
| SHA-256 | `ef44f57ddc41bad6b9e18cfd330a6cd36145fbb03d1d1cbbf84235ebe0eca64a` |
| Contenuto | 19 scene, 907 inquadrature, 356 battute, capitoli e sottotitoli italiani (spenti) |

Consegnato in quattro file, perché l'invio accetta al massimo 400 MiB l'uno: stesse immagini del file intero, copiate senza ricodifica, tagliate fra una scena e l'altra (`episodio(…, inizi=(7, 15))` in `engine/tools/episodio.py`).

| parte | scene | durata | SHA-256 |
|---|---|---|---|
| 1a | 1, 2, 3, 4, 5 | 6:02 | `67874f5d326fa4558bfbaa37549381f5038cffaeee457f80d69657b68d4638cf` |
| 1b | 6 | 3:41 | `2b038aa439439ca0248efc905a43ca7632bb5fe4f1fdb4569c4c4883bb4995e5` |
| 2 | 7, 8, 9, 11, 13, 10, 12, 14 | 9:33 | `7445cdf6a37b99e1ca0380b63707ce76489ffe1e206be40933a36d43f01dc1d5` |
| 3 | 15, 16, 17, 18, 19, titoli | 9:43 | `f6d22e901baad1460553cc560b5f346c1665eae1114b9371c789a40a57738a8f` |

Controlli sul file finito: 41.737 fotogrammi decodificati senza errori; scarto fra immagine e suono 0 ms in tutte le scene; −16,2 LUFS, picco −1,0 dBFS; 216 fermi guardati, uno ogni otto secondi.

## Stato

| Fase | Stato |
|---|---|
| Verifica del repository, lettura dei quattro documenti | ✅ Originali intatti |
| Continuity e piano di produzione | ✅ `continuity/CONTINUITY.md`, `PIANO_DI_PRODUZIONE.md` |
| Direzione artistica | ✅ `DIREZIONE_ARTISTICA.md`, applicata in ogni scena |
| Motore «Inchiostro» | ✅ `engine/` |
| Personaggi della saga | ✅ Modellati tutti; le schede impaginate si fanno dopo l'episodio |
| Ambienti dell'episodio | ✅ Costruiti tutti; le schede impaginate si fanno dopo l'episodio |
| Storyboard | Non disegnato a parte: la regia di ogni inquadratura sta in `episode_01/scene_NN/scena.py`, provata con fermi e tavole |
| Doppiaggio | ✅ 356 battute con labiale (voci sintetiche, non imitano nessuno) |
| Scene completate | ✅ 19 di 19 |
| Episodio montato | ✅ |

## Scene

| Scena | Titolo | Durata | Inquadrature | Animazione | Suono | Guardata dopo il disegno |
|---|---|---|---|---|---|---|
| 1 | Doomstadt | 62 s | 26 | ✅ | ✅ | ✅ |
| 2 | In volo | 17 s | 6 | ✅ | ✅ | ✅ |
| 3 | La Bilancia | 163 s | 101 | ✅ | ✅ | ✅ |
| 4 | Il cratere | 101 s | 65 | ✅ | ✅ | ✅ |
| 5 | Il grano | 9 s | 4 | ✅ | ✅ | ✅ |
| 6 | La Tavola | 221 s | 112 | ✅ | ✅ | ✅ |
| 7 | Le Fosse, sera | 100 s | 62 | ✅ | ✅ | ✅ |
| 8 | Le Fosse, notte | 81 s | 42 | ✅ | ✅ | ✅ |
| 9 | Il mercato | 81 s | 50 | ✅ | ✅ | ✅ |
| 10 | La Torre | 40 s | 23 | ✅ | ✅ | ✅ |
| 11 | Il ponte | 66 s | 28 | ✅ | ✅ | ✅ |
| 12 | La stessa notte | 62 s | 23 | ✅ | ✅ | ✅ |
| 13 | La lampada | 71 s | 30 | ✅ | ✅ | ✅ |
| 14 | Mezzogiorno | 73 s | 45 | ✅ | ✅ | ✅ |
| 15 | La Porta del Sole | 175 s | 108 | ✅ | ✅ | ✅ |
| 16 | Sotto | 99 s | 55 | ✅ | ✅ | ✅ |
| 17 e 18 | La cresta (17 e 18) | 167 s | 74 | ✅ | ✅ | ✅ |
| 19 | Una direzione | 116 s | 53 | ✅ | ✅ | ✅ |

## Decisioni approvate

| Data | Decisione | Chi |
|---|---|---|
| 23/12/2026 | L'episodio da animare è `ep01.md`, con tutti i documenti di *Secret Wars* | Utente |
| 23/12/2026 | Il motore di *Mosaica* non si usa. Se ne costruisce uno nuovo, fedele alla sceneggiatura e ai fumetti di riferimento | Utente |
| 24/12/2026 | Episodio più rapido: via i tempi morti e le ripetizioni, su una copia; la serie dura in tutto circa quattro ore | Utente |
| 24/12/2026 | Quando un personaggio entra in scena, il suo nome compare in basso | Utente |
| 24/12/2026 | Il definitivo è in Full HD, non in 2K | Utente |

## Problemi tecnici risolti

| Problema | Soluzione |
|---|---|
| Teste chine, scatti del collo | Postura di testa, collo e busto rifatta nel motore; misura in `engine/tools/collo.py` |
| Piedi che scivolano, mani che non toccano | Appoggi e prese controllati da `engine/tools/fisica.py` |
| Disegno troppo lungo su una macchina sola | Coda divisa fra più macchine, `engine/tools/squadra.py` |
| Pieghe rovesciate nel cappuccio e nel colletto di Doom | Maglia stirata e pesi comuni alle due facce (`ink/masks.py`) |

## Modifiche alla sceneggiatura

`ep01.md` non è stato toccato. La versione montata usa i tagli di `episode_01/tagli.json` (20 battute tolte, 5 accorciate, alcune scene unite); i passaggi che servono agli episodi successivi sono tutti presenti.
