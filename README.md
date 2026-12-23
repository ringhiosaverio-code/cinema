# Mosaica – studio di animazione

Una serie animata originale e il motore con cui è fatta: personaggi disegnati a china su uno scheletro tridimensionale, scenografie 3D dipinte, regia a battute, doppiaggio neurale in italiano, orchestra ed effetti sonori. Tutto gira nel browser o in locale, senza servizi a pagamento.

```
npm install
npm run dev      # avvio
npm run build    # controllo dei tipi + sito in dist/
```

## Com'è fatto

| Cartella | Che cosa contiene |
|---|---|
| `src/engine/` | Il motore. Disegna, muove e inquadra ciò che riceve: non conosce nessuna storia e nessun personaggio. |
| `src/engine/figure/` | Il disegnatore: posa → scheletro nello spazio → figura inchiostrata da qualunque lato. |
| `src/engine/stage/` | Attori, regista, cinepresa, effetti disegnati, pittore dei set 3D, compositore (`Reel`). |
| `src/engine/content/` | Provenienza dei contenuti: un'etichetta informativa, mai un blocco. |
| `src/studio/` | L'applicazione: pagine, schede dei personaggi, archivio sul dispositivo. |
| `src/universes/` | I contenuti. `mosaica/` ha personaggi, set, dialoghi, copioni e scene dirette. |
| `tools/` | Doppiaggio (`make_voices.py`), reparto suono (`audio/`), riprese (`film/`). |

Una scena è una funzione che racconta che cosa succede: `d.say('t05', { face: 'angry' })`, `ines.fly(...)`, `d.shot({ on: nico, size: 'cu' })`. Ogni fotogramma è una funzione pura del tempo.

## Dall'idea al video

1. **Dialoghi**: `src/universes/mosaica/dialogue/ep01.json` (battute, umore, modo).
2. **Voci**: `tools/make_voices.py` (Supertonic 3, licenza MIT, in locale). Più ciak per battuta; un riconoscitore vocale scarta quelli poco chiari. `--timing` scrive durata e labiale.
3. **Regia**: `src/universes/mosaica/episodes/ep01/*.ts`.
4. **Suono**: `tools/audio/mix.py` unisce voci, effetti sintetizzati, ambienti e partitura originale (`ep01.py`) suonata da FluidSynth, in una sola traccia. `check.py` riascolta ogni battuta nel mix finito.
5. **Riprese**: `tools/film/shoot.cjs` filma le scene fotogramma per fotogramma, a 24 al secondo.

Le voci sono generate al computer, non sono attori. Personaggi, storia, disegni e musica sono originali.
