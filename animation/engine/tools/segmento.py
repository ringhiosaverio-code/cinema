"""A part of episode 2, put together from the shots as they were drawn and encoded: nothing is encoded twice.
  python segmento.py 1 [--crf 26.5] [--solo 101,102]     -> WORK/consegna/Secret_Wars_E02_parte_01.mp4, checked"""
from episodio import *
import glob
OUT = os.environ.get('CONSEGNA', f'{WORK}/../consegna'); LIM = 400 * 1024 * 1024; C2 = f'{AN}/episode_02'
PARTI = {1: (1,), 2: (2,), 3: (3,), 4: (4, 5), 5: (6, 7), 6: (8, 9), 7: (10, 11)} # seven deliveries, eleven segments
def scene(s): return sorted(int(os.path.basename(p)[:-3]) for q in PARTI[s] for p in glob.glob(f'{C2}/scene/{q}[0-9][0-9].py'))
def titoli_scene(s): return {int(m[1]): m[2].strip() for m in re.finditer(r'^# (\d+) \| ([^|\n]+)', open(f'{C2}/copione/S{s:02d}.txt', encoding='utf8').read(), re.M)}
def firma(p): return subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=codec_tag_string,width,height,extradata_hash', '-show_data_hash', 'md5', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip()
def pts(p): return np.sort(np.array([int(v.strip(',')) for v in subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'packet=pts', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.split() if v.strip(',') not in ('', 'N/A')]))
def scena2(n):
    """the shots of a scene in a row, copied"""
    S = json.load(open(f'{WORK}/s{n}/scena.json'))['shots']; P = [f'{WORK}/s{n}/{x:03d}.mp4' for x, a, b in S]; no = [f'{x}({lungo(p) if os.path.exists(p) else 0}/{b - a})' for p, (x, a, b) in zip(P, S) if not os.path.exists(p) or lungo(p) != b - a]
    if no: print(f'{n} mancano:', *no); return None
    l = f'{WORK}/s{n}/lista.txt'; open(l, 'w').write(''.join(f"file '{p}'\n" for p in P)); o = f'{FIN}/{n}.mp4'; run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', l, '-c', 'copy', '-tag:v', 'hvc1', o]); return {firma(p) for p in P}
def segmento(s, crf, solo=None):
    os.makedirs(FIN, exist_ok=True); os.makedirs(OUT, exist_ok=True); N = [n for n in scene(s) if not solo or n in solo]; F1 = [scena2(n) for n in N]
    if None in F1: return 1
    tit = titoli_scene(s); L = [(str(n), f'{FIN}/{n}.mp4', n, tit.get(n, str(n))) for n in N]; fi = set().union(*F1)
    if s == 1 and not solo:
        for nome, gen in (('avviso2', avviso), ('cartello2', lambda: cartello(ep='EPISODIO 2', nome=''))): carta(nome, gen(), int(crf) if crf == int(crf) else crf, lambda c: UNA(c) + ['-chroma_sample_location', 'left'])
        L = [('avviso', f'{FIN}/avviso2.mp4', None, None), L[0], ('cartello', f'{FIN}/cartello2.mp4', 90, 'Titolo')] + L[1:]; fi |= {firma(f'{FIN}/avviso2.mp4'), firma(f'{FIN}/cartello2.mp4')}
    if s == 7 and not solo: # the end credits of the episode, then the scene that comes after them
        carta('titoli2', lambda: titoli(sotto='Episodio 2', fine='Fine dell’episodio 2'), int(crf) if crf == int(crf) else crf, lambda c: UNA(c) + ['-chroma_sample_location', 'left'])
        i = next(i for i, x in enumerate(L) if x[0] == '1107'); L.insert(i, ('titoli', f'{FIN}/titoli2.mp4', 91, 'Titoli di coda')); fi |= {firma(f'{FIN}/titoli2.mp4')}
    assert len(fi) == 1, fi; F = [lungo(p) for _, p, *_ in L]; X, g = mescola(L, F); o = f'{OUT}/Secret_Wars_E02_parte_{s:02d}.mp4' if not solo else f'{OUT}/prova_{s}.mp4'; chiudi(o, L, F, X, f'Secret Wars — Episodio 2, parte {s} di 7', 256); return controlla(o, sum(F), g)
def controlla(o, n, g=0.):
    """what can be measured is measured: every frame decoded, one after the other at the right moment, sound as long as the pictures"""
    p = pts(o); d = np.diff(p); r = subprocess.run(['ffmpeg', '-v', 'error', '-i', o, '-map', '0:v', '-map', '0:a', '-f', 'null', '-'], capture_output=True, text=True); j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_name,codec_tag_string,width,height,r_frame_rate,duration,sample_rate,channels,bit_rate', '-of', 'json', o], capture_output=True, text=True).stdout)['streams']
    ok = len(p) == n and (d == d[0]).all() and not r.stderr.strip(); print(f'fotogrammi {len(p)}/{n}, passo {sorted(set(d.tolist()))}, decodifica {"pulita" if not r.stderr.strip() else r.stderr[:300]}, guadagno {g:+.1f} dB, {os.path.getsize(o) / 1e6:.0f} MB' + (' TROPPO GRANDE PER UN SOLO INVIO' if os.path.getsize(o) > LIM else '')); [print(' ', {k: v for k, v in q.items()}) for q in j[:2]]; return 0 if ok else 1
if __name__ == '__main__':
    a = sys.argv[1:]; opt = lambda k, d: a[a.index(k) + 1] if k in a else d; sys.exit(segmento(int(a[0]), float(opt('--crf', 26.5)), {int(x) for x in opt('--solo', '').split(',') if x}))
