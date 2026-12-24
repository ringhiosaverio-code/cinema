# Piano di produzione · Episodio 1

## 1. Che cosa c'era e che cosa cambia

Il repository contiene *Mosaica*, uno studio di animazione con un suo motore. Quel motore **non viene usato**: la richiesta è di costruirne uno nuovo, fedele alla sceneggiatura e ai fumetti di riferimento. *Mosaica* resta al suo posto, intatta. Tutto il materiale di *Secret Wars* vive in `animation/`.

## 2. Il motore nuovo: «Inchiostro»

Il metodo è quello delle serie animate a fumetti di oggi: **si scolpisce in tre dimensioni e si inchiostra come una tavola**. Così un personaggio resta identico da ogni angolo, la luce è vera, la macchina da presa si muove davvero, e ciò che si vede è comunque disegno.

| Parte | Che cosa fa | Da dove viene |
|---|---|---|
| **Rasterizzatore** | Disegna i fotogrammi: contorno, neri, tratteggio, retino, colore dipinto | Scritto da zero in C++ |
| **Corpo** | Anatomia di bambini, adulti e anziani, con volti tutti diversi | Modello base MakeHuman, **CC0** (pubblico dominio) |
| **Movimento** | Camminate, corse, lotte, gesti di persone vere, poi recitati | Archivio CMU, **libero per qualsiasi uso** |
| **Volto** | Espressioni, sguardo, palpebre, labiale dall'audio | Forme del volto CC0, regia nostra |
| **Capelli, abiti, armature** | Modellati per ogni personaggio | Scritti da zero |
| **Stoffe** | Mantelli e cappotti con peso, vento e urti | Simulazione scritta da zero |
| **Set, effetti, regia** | Ambienti, fuoco, magia, acqua, folla, inquadrature | Scritti da zero |

> *The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.*

Il motore serve anche per gli episodi 2-10: personaggi, luoghi e movimenti sono schede riutilizzabili.

## 3. Le fasi

| # | Fase | Che cosa produce | Finita quando |
|---|---|---|---|
| 0 | Verifica del repository, lettura dei quattro documenti, continuity, piano | Questi documenti | Sono sul branch |
| 1 | Motore | `engine/` | Rende un personaggio che si muove e parla |
| 2 | Direzione artistica | `DIREZIONE_ARTISTICA.md` | È approvata |
| 3 | Schede personaggio | `characters/` | Fronte, lato, retro, espressioni, costumi, movimenti, poteri |
| 4 | Schede ambiente | `environments/` | Ogni luogo, con la sua luce |
| 5 | Storyboard delle 19 scene | `storyboards/` | Ogni battuta ha un'inquadratura |
| 6 | Doppiaggio | `audio/` | 376 battute, fedeli parola per parola |
| 7 | **Prova animata: scena 1** | `episode_01/scene_01/` | Si guarda, con voci, musica e suoni |
| 8 | Confronto con `ep01.md` | Verbale nel registro | Nessuna differenza non spiegata |
| 9 | Scene 2–19 | `episode_01/` | Ognuna controllata prima di passare alla successiva |
| 10 | Montaggio, missaggio, controllo finale | `renders/` | L'episodio si riproduce dall'inizio alla fine |

### Durata della serie

Dieci episodi, circa 240 minuti in tutto (±10). Il primo dura 29 minuti con i titoli; gli altri nove si dividono i restanti 211: dal 2 al 9 circa 23 minuti ciascuno, il 10 circa 27. Nessun episodio si allunga per arrivare al numero.

### Come si produce in fretta senza togliere qualità

Le scene si scrivono e si controllano su una macchina sola (fermi, tavole, misure); il disegno definitivo si divide a pezzi fra più macchine con `engine/tools/squadra.py` e la coda `episode_01/coda.json`: ogni pezzo ha un solo proprietario e torna cifrato su un ramo temporaneo. Ogni scena si codifica una volta; il montaggio copia i pezzi senza ricodificarli, quindi correggere un'inquadratura costa solo quella scena.

## 4. Le scene

Il copione intero ne chiederebbe circa settanta; la versione montata ne dura 29, con i tagli di `episode_01/tagli.json` applicati a una copia (l'originale non è toccato).

| Scena | Sequenze brevi in cui si divide | Difficoltà |
|---|---|---|
| **1** Il forno | Buio e paletta · la bottega · la strada e il Sermone · madre e figlio · le ombre che girano | Ombre come lancette |
| **2** In volo | Un piano sequenza, sei mondi | Raccordi invisibili |
| **3** La Bilancia | Presentazione · i nomi · il palco · UNO · DUE · il combattimento strano · la catena · TRE | Il combattimento più lungo |
| **4** La capsula | Morgan · le toppe · il panico · la Fiamma · l'azoto · Johnny · il fiume | Fuoco, gas, gravità storta |
| **5** Vrasna | Una | Un'ombra che cammina |
| **6** La Tavola | Il passo · la petizione · Luka · il rifiuto · il pozzo · Dragan · la piastra · l'editto | Il mondo sotto i piedi |
| **7** Le Fosse | Il verso · la neve · Owen · la canzone · il secchio | Recitazione |
| **8** Articolo diciannove | Una, divisa in tre tempi | Recitazione |
| **9** Il mercato | La zuppa · gli specchi · le arance · l'editto · il sacco | Specchi al posto dei volti |
| **10** Tre metri | Una | Due persone ferme |
| **11** Le gabbie | Il cielo · la storia · la gabbia vuota | Il cielo appeso |
| **12** La Veglia | Il dialogo · la cortina · la stella | Il montaggio in vignette |
| **13** Il sacco, le tacche | Due | Un volto coperto che recita |
| **14** Il volto | La Corte · lo strappo · «Victor?» · «DOOM!» · «Ricordati di respirare» · il fruscio | La folla |
| **15** Dormite | L'anello · «Non cadere» · i bambini · gli specchi · la leva · il vapore · Ben · il trabucco · la Porta · Emerald · la polvere | Il culmine |
| **16** La porta | La volta · il cilindro · la voce · la porta | La commozione più forte |
| **17** Aspetta | Montaggio alternato cresta/sala | La cancellazione senza effetti |
| **18** Lo spazio bianco | Una | Un uomo che conta |
| **19** Più di uno | Il fuoco · i nomi · il taglio · il nero | Il finale |

## 5. Il controllo dopo ogni scena

1. Tutte le battute di `ep01.md`, nell'ordine e con le stesse parole.
2. Nessun avvenimento cambiato, nessun personaggio dimenticato.
3. Costumi, ferite e oggetti come in `continuity/CONTINUITY.md`.
4. Nessuna anticipazione (§6 della continuity).
5. Labiale, voci, musica e suoni in sincrono.
6. Nessuna inquadratura ferma.
7. Esito scritto in `REGISTRO.md`. Se c'è un errore, si corregge **prima** di andare avanti.

## 6. Voci

Sintetiche, originali, in italiano. **Non imitano** attori né doppiatori. Ogni personaggio ha un timbro suo, fissato in `audio/` e uguale per tutta la serie.

## 7. Diritti

- I personaggi appartengono a Marvel. Il progetto è amatoriale, non ufficiale, senza scopo di lucro, e lo scrive in testa e in coda.
- Nessun marchio ufficiale, nessuna tavola o musica altrui.
- Il repository è **pubblico**: chiunque può leggere questi materiali. Si può renderlo privato dalle impostazioni di GitHub.

## 8. File pesanti

GitHub non accetta file oltre i 100 MB. I video finiti si consegnano a parte; nel repository restano il codice e i dati per rifarli identici, le anteprime leggere e l'impronta di ogni file nel registro.
