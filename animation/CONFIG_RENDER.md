# Configurazione di resa

| voce | valore |
|---|---|
| Quadro finale | 1920 × 1080, 16:9, 24 fps, BT.709, gamma limitata |
| Calcolo interno | 2576 × 1449 (`ss=1.34`), poi ridotto: è ciò che rende puliti i contorni |
| Pezzi del motore | H.264 crf 15, senza etichette di colore (BT.601): li converte il montaggio |
| Consegna | H.265 (`hvc1`), `fast`; episodio 1: crf 22, 1,34 GB per 29 minuti; con `MONTA_CODEC=x264` esce in H.264 |
| Audio | 48 kHz stereo, AAC 256 kb/s, −16 LUFS, picco sotto −1 dB |
| Memoria | 0,7–2 GB per processo; 4 processi su 4 CPU |
| Velocità | circa 5 secondi di macchina per ogni secondo di film (4 CPU AVX-512) |

**2560 × 1440 (provato, non usato).** Il motore disegna a qualsiasi misura: `--w 2560 --ss 1.0` costa quanto oggi, `--ss 1.34` circa 1,4 volte. Il 24 dicembre si è scelto il Full HD.

**Comandi** (in `engine/`, con `INK_WORK` e `INK_CACHE` fuori dal repository)
- `tools/regia.py tavole N` · `quadro N inq 0.5 -o f.png` · `gira N [--shots 0-6,9]` · `unisci N` · `dati N`
- `tools/suono.py N --voci DIR` · `tools/monta.py scena N` · `tools/monta.py episodio FILE.mp4`
- Controlli: `tools/fisica.py N` (piedi, appoggi, articolazioni) · `tools/collo.py N` (testa, collo, busto)
- Più macchine: `tools/squadra.py assegna|lavora|ritira`, coda in `episode_01/coda.json`: ogni pezzo ha un solo proprietario.

**Compilare il nucleo:** `cd core; g++ -O3 -march=native -ffast-math -fno-finite-math-only -fPIC -shared -std=c++17 -w ink.cpp cloth.cpp -o ink.so`
