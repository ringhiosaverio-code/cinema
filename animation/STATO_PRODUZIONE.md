# Stato di produzione, Episodio 1 «Il giorno dopo la fine»

Aggiornato il 24 dicembre 2026. Qui solo ciò che è stato fatto davvero.

**L'episodio è completo:** 19 scene, 1920 × 1080, 24 disegni al secondo, 28 minuti e 59 secondi con titoli e crediti. Dettagli e impronta del file in `REGISTRO.md`.

| scena | durata | inquadrature | battute | disegnata in Full HD | guardata dopo il disegno | suono |
|---|---|---|---|---|---|---|
| 1 Doomstadt | 62 s | 26 | 14 | sì | sì | sì |
| 2 In volo | 17 s | 6 | 2 | sì | sì | sì |
| 3 La Bilancia | 163 s | 101 | 39 | sì | sì | sì |
| 4 Il cratere | 101 s | 65 | 24 | sì | sì | sì |
| 5 Il grano | 9 s | 4 | 1 | sì | sì | sì |
| 6 La Tavola | 221 s | 112 | 45 | sì | sì | sì |
| 7 Le Fosse, sera | 100 s | 62 | 38 | sì | sì | sì |
| 8 Le Fosse, notte | 81 s | 42 | 21 | sì | sì | sì |
| 9 Il mercato | 81 s | 50 | 24 | sì | sì | sì |
| 10 La Torre | 40 s | 23 | 12 | sì | sì | sì |
| 11 Il ponte | 66 s | 28 | 15 | sì | sì | sì |
| 12 La stessa notte | 62 s | 23 | 19 | sì | sì | sì |
| 13 La lampada | 71 s | 30 | 12 | sì | sì | sì |
| 14 Mezzogiorno | 73 s | 45 | 26 | sì | sì | sì |
| 15 La Porta del Sole | 175 s | 108 | 36 | sì | sì | sì |
| 16 Sotto | 99 s | 55 | 22 | sì | sì | sì |
| 17 e 18, La cresta | 167 s | 74 | 25 | sì | sì | sì |
| 19 Una direzione | 116 s | 53 | 33 | sì | sì | sì |

**Corretto alla radice prima dell'ultimo disegno:** postura di testa, collo e busto (`engine/tools/collo.py`); appoggi, prese e contatti (`engine/tools/fisica.py`); Doom sempre in viso quando parla, col cappuccio e il colletto senza pieghe rovesciate.

**Difetti minori ancora presenti, senza effetto sulla storia:** baffi e tempie di Reed un po' duri da vicino; qualche lampo d'inchiostro sulle pieghe più strette delle stoffe.

**Dopo l'episodio:** schede di tutti i personaggi e degli ambienti; poi, solo su richiesta, l'episodio 2.

## Episodio 2 (approvata la versione da 60 scene)
- Consegnate le parti 1–7 (13:41, 10:29, 14:00, 6:48, 6:55, 10:36, 12:51; totale 75 minuti): 1920×1080, sottotitoli con nomi. Le parti 1–2 hanno i tagli di `episode_02/tagli.json`; cinque cartigli spostati sulla prima inquadratura tenuta. La parte 7 ha i titoli di coda prima della 1107.
- Aperto, se richiesto: nelle parti 1–2 portare la correzione dei volti bruciati (ridisegno col motore di allora più le due righe di `core/ink.cpp`); col motore attuale il barattolo della 106 sparisce (presa scartata allo stacco, `ink/film.py`, `nuovo`): controllare lo stesso caso nelle parti 3–7.
- Il motore è cambiato nella parte 5 (piedi di chi è in aria, sciarpa di Gambit, sguardo di Ross): controllarlo quando si ridisegnano scene già consegnate.
