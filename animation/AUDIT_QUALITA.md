# Audit di qualità — movimenti, fisica, immagine, tempi

*Episodio 1, 24 dicembre 2026. Si aggiorna dopo ogni blocco di lavoro.*

**Che cosa ho controllato davvero.** Le scene 1, 3, 4, 5, 6, 7 e 8, cioè quelle già dirette. Le scene 2 e 9–19 non esistono ancora come animazione, quindi qui non compaiono. Le tavole complete della 6 sono ancora da guardare.

## Problemi trovati

*P0* blocca la scena · *P1* si vede e disturba · *P2* abbassa la qualità · *P3* rifinitura

| | Problema | Dove | Causa | Correzione | Stato |
|---|---|---|---|---|---|
| P1 | Volti piatti | Tutte | Luce uniforme calcolata in automatico | Luce propria per le figure: chiave, riempimento, controluce | ✅ visto |
| P1 | Movimenti a scatti | Tutte | Attori a 12 disegni al secondo | Tutto a **24 disegni al secondo** | ✅ |
| P1 | Piedi che scivolano | 1, 4, 6 | Passi non legati alla distanza percorsa | Passi interi sulla distanza; chi sta fermo non sposta i piedi | ✅ misurato |
| P1 | Attori che cambiano posto a vista | 1, 4, 6, 7, 8 | Spostamenti messi dentro un'inquadratura | Spostati allo stacco più vicino, in automatico | ✅ misurato |
| P1 | Salti e cadute senza peso | 3, 4 | Traiettorie senza gravità | Caricamento, volo a 9,81 m/s², atterraggio sulle gambe, rimbalzo e scivolata; quattro movimenti reali nuovi | ✅ il salto, visto · 🟡 le cadute, da rivedere in scena |
| P1 | Il capo sotto buca quello sopra | Tony, Zemo, Steve | Due stoffe a pochi millimetri | Il motore misura chi sta sotto e non lo disegna | ✅ visto |
| P1 | Pelle che spunta dalla maglietta | Johnny | Pelle nascosta solo in parte | La pelle coperta non si disegna più | ✅ visto |
| P1 | La mano di Vera non si vede | 3, inq. 90 | Inquadratura troppo larga | Da rifare | ⬜ |
| P1 | M'Baku gira la testa dalla parte sbagliata | 3, inq. 48 | Sguardo su un bersaglio sbagliato | Da rifare | ⬜ |
| P1 | Voce troppo lunga | 4.3 («Grazie, tesoro.» dura 10,5 s) | Errore del sintetizzatore | Pronuncia corretta, ripresa nuova da generare | 🟡 |
| P1 | Le mani non arrivano dove devono | Tutte | Il corpo disegnato era spostato di 2–4 cm rispetto allo scheletro | Errore azzerato: 0 mm su mani, gomiti, testa e piedi | ✅ misurato |
| P1 | Spalle gonfie e squadrate, anche nei bambini | Tutte | La clavicola non seguiva il braccio | Scende quando il braccio pende, sale quando si alza | ✅ visto |
| P1 | Vestiti che sembrano dipinti addosso | Tutte | La stoffa entrava in ogni incavo del corpo | La stoffa si tende da un punto alto all'altro | ✅ visto |
| P2 | Pieghe dei vestiti come anelli dipinti | Tutte | Pieghe disegnate, non calcolate | Pieghe che nascono dove il gomito o la spalla si chiudono | ✅ visto |
| P2 | Linee nere pesanti negli sfondi | Tutte | Stesso inchiostro per figure e sfondi | Inchiostro colorato e più sottile dietro | ✅ visto |
| P2 | Ombre malva sui muri di Doomstadt | 1 | Colore dell'ombra sbagliato rispetto alla direzione artistica | Ombre azzurre | ✅ visto |
| P2 | Bidoni del latte con macchie nere | 1 | Riflesso metallico troppo forte | Latta chiara con un solo riflesso | 🟡 da rivedere |
| P2 | Ciuffi che bucano il fazzoletto di Zora | 1 | Capelli non tagliati sotto la stoffa | Tolti sul davanti | ✅ visto |
| P3 | Zemo non segue bene i gradini | 8, inq. 0 | Discesa su una rampa, non su gradini | Lontano dalla camera, si rivede sul video | ⬜ |

## La fisica, in numeri

Uno strumento nuovo (`engine/tools/fisica.py`) controlla ogni inquadratura senza disegnarla: piedi che scivolano o affondano, corpi sospesi, articolazioni che scattano. Conta solo ciò che la camera vede.

| Scena | Difetti prima | Difetti adesso |
|---|---|---|
| 1 | 5 | 1 |
| 3 | — | in corso di correzione (la Bilancia si muove troppo di scatto) |
| 4 | 11 | 4 |
| 5 | — | 0 |
| 6 | 5 | 2 |
| 7 | 2 | 0 |
| 8 | — | 1 |

I difetti rimasti sono tutti sotto i 10 centimetri o i pochi fotogrammi, e si chiudono scena per scena prima del video finale.

## I tempi

| Che cosa | Prima | Adesso |
|---|---|---|
| Avvio di ogni comando | 38 s | **1,2 s** |
| Costruzione di un personaggio | 4,5 s | 2,4 s |
| Controllo della fisica di una scena | a occhio, sulle tavole | 20 s, in automatico |
| Costumi verificati in un colpo solo | — | 170, senza errori, in 3 minuti |

Nessuno di questi guadagni tocca il disegno: risoluzione, disegni al secondo e dettagli del video finale sono gli stessi o più alti.

**Che cosa resta lento.** Il disegno finale: 6–8 minuti per ogni minuto di film. È il costo dei 24 disegni al secondo e non si taglia.

## Regole che valgono da qui in poi

1. Prima la prova a bassa risoluzione e il controllo della fisica; poi il video finale.
2. Un difetto P0 o P1 si corregge prima di passare alla scena dopo.
3. Un controllo non eseguito si scrive come non eseguito.
4. Personaggi e luoghi approvati non si rifanno: si richiamano per nome.
