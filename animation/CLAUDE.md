# Secret Wars, Episodio 1: istruzioni permanenti

Leggere per primi: `STATO_PRODUZIONE.md` (a che punto siamo), poi solo ciò che serve: `CONFIG_RENDER.md` (comandi e formati), `CONTINUITA.md` (chi, dove, che cosa indossa). Non rileggere tutto il progetto a ogni sessione.

**Fonti di verità** (non modificarle): `sceneggiature/secret-wars/ep01.md`, `01_BIBBIA.md`, `00_RICERCA.md`. `02_SIGILLATO.md` serve solo a controllare la coerenza: non citarne il contenuto in nessun file, messaggio o scheda. I tagli di ritmo stanno in `episode_01/tagli.json` e si annullano togliendo la riga.

**Regole**
- Non cambiare trama, dialoghi, motivazioni, ordine delle rivelazioni, stile 2D/3D.
- Qualità non negoziabile: 1920×1080, 24 disegni al secondo, anatomia, contatti, fisica, volti. Si ottimizza il processo, non il risultato.
- Una scena è «verificata» solo dopo averne guardato i fotogrammi disegnati.
- I difetti si correggono alla radice, nel motore, non inquadratura per inquadratura.
- Prima di modificare: `git status`, copia di ciò che funziona. Si lavora sul ramo `claude/lucid-lovelace-c14qee`; niente pull request se non richiesta.
- I filmati non vanno nel repository: qui stanno il codice, i testi e i dati per rifarli.
- Disegni ispirati ai tratti dei personaggi, non ritratti di attori; voci che non imitano nessuno; niente marchi ufficiali. Dicitura: «Opera amatoriale non ufficiale, senza scopo di lucro. I personaggi appartengono a Marvel».
- Musiche e voci di altri progetti non si riusano.

- Sottotitoli: traccia attivabile con il nome di chi parla (`engine/tools/chi.py`); prima di montare una parte controllare che nessun nome anticipi qualcosa.
- Musica: nelle scene nuove riusare i brani già composti; comporne di nuovi solo nei momenti chiave.
