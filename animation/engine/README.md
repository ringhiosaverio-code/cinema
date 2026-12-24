# Inchiostro — il motore di *Secret Wars*

Corpi 3D anatomici disegnati come una tavola: linee a spessore variabile, neri pieni, tratteggio a piuma, retino, colore a stampa.
Nessun codice o disegno di Mosaica: è scritto da zero per questa serie.

| Cartella | Contenuto |
|---|---|
| `core/` | nucleo C++ (AVX-512): `ink.cpp` disegna, `cloth.cpp` muove le stoffe; `build.sh` li compila in `ink.so` (non versionato) |
| `ink/` | pacchetto Python: `core` (pagina, materiali, luci), `body` (corpo e muscoli), `rig` (scheletro, motion capture), `face` e `salon`/`hair` (volto, capelli), `wear`/`wardrobe`/`cloth`/`masks` (sartoria), `actor` e `cast` (i personaggi) |
| `data/` | corpo e varianti ricavati dalle risorse CC0 di MakeHuman |
| `tools/` | script che hanno prodotto i dati |

**Preparazione:** `bash core/build.sh` (serve g++ e una CPU con AVX-512), poi Python 3 con `numpy`, `scipy`, `pillow`.

**Crediti:** mesh e varianti del corpo: MakeHuman, rilasciate in CC0. Motion capture: *The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.*
