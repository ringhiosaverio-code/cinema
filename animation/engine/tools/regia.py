"""The director's desk.   python regia.py tavole 1 [--w 480] [--shots 3,4]   |   python regia.py gira 1 [--ss 1.34] [--shots ..]   |   python regia.py quadro 1 <shot> <0..1>
tavole: storyboard (first, middle, last drawing of every shot). gira: films the scene, four shots at a time."""
import os, sys, time, importlib.util, subprocess, json, tempfile
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); os.environ.setdefault('OMP_NUM_THREADS', '1')
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..')); AN = os.path.normpath(os.path.join(H, '..', '..'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from ink.film import *
WORK = os.environ.get('INK_WORK', os.path.join(tempfile.gettempdir(), 'inchiostro', 'film'))
def load(n):
    p = os.path.join(AN, 'episode_01', f'scene_{int(n):02d}', 'scena.py'); sp = importlib.util.spec_from_file_location(f'scena{n}', p); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m.scene()
def par(jobs, fn, k=4):
    """run fn(job) in k forks, biggest first; returns when all are done"""
    q = list(jobs); run = {}; bad = 0
    while q or run:
        while q and len(run) < k:
            j = q.pop(0); pid = os.fork()
            if pid == 0:
                try: fn(j); os._exit(0)
                except BaseException: import traceback; traceback.print_exc(); sys.stderr.flush(); os._exit(1)
            run[pid] = j
        pid, st = os.wait()
        if pid in run: j = run.pop(pid); bad += st != 0
    return bad
def warm(sc): # everybody dressed before we fork
    t = time.time(); names = {n for r in sc.roles.values() for _, n in r.costume}
    for n in sorted(names): cast(n)
    if not sc.stage.made: sc.stage.build(); sc.stage.made = True
    if hasattr(sc.stage, 'prepare'): sc.stage.prepare(sc)
    print(f'{len(names)} costumi e il set in {time.time() - t:.1f} s', flush=True)
def tavole(n, w=480, shots=None, k=3, cols=2, dur=None, only=False):
    sc = load(n); S = takes(sc, shots); only or warm(sc); d = os.path.join(WORK, f'tav{n}'); os.makedirs(d, exist_ok=True); h = w * 9 // 16
    def one(x):
        pg = Page(w, h, max(1.34, 1280 / w)); ev = sc.evaluate(x['f0'], x['f1']); cam = aim(sc, x, ev); cl = simulate(sc, x, ev, 16); expose(sc, x, ev, cl, cam); N = x['f1'] - x['f0']; ii = [min(N - 1, 1), N // 2, max(0, N - 2)] if k == 3 else [int(v) for v in np.linspace(min(1, N - 1), max(0, N - 2), k)]; ims = []
        for i in ii: ims.append(frame(sc, x, ev, cl, cam, i, pg)); x['i_'] = i; q = seen(sc, x, ev, pg, ims[-1]); [open(f'{d}/visi.txt', 'a').write(f'{x["n"]:03d} {x["kind"]} {n_} fot {i}: viso in campo {a_:.2f}, nero {b_:.2f}\n') for n_, a_, b_ in q if a_ < .42 or b_ > .55]; k_ = float((np.asarray(ims[-1], float).mean(2) < 26).mean()); k_ > .66 and open(f'{d}/visi.txt', 'a').write(f'{x["n"]:03d} {x["kind"]} fot {i}: pagina nera {k_:.2f}\n')
        Image.fromarray(np.hstack(ims)).save(f'{d}/{x["n"]:03d}.png')
    os.path.exists(f'{d}/visi.txt') and not only and os.remove(f'{d}/visi.txt')
    t = time.time(); bad = 0 if only else par(sorted(S, key=lambda x: x['f0'] - x['f1']), one); F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', max(11, w // 34)); lab = max(16, w // 24); T = []
    for x in S:
        p = f'{d}/{x["n"]:03d}.png'
        if not os.path.exists(p): continue
        im = Image.open(p); q = Image.new('RGB', (im.width, im.height + lab), 'white'); q.paste(im, (0, lab)); says = ' · '.join(l['id'] for l in sc.lines if l['t0'] * 24 < x['f1'] and l['t1'] * 24 > x['f0']); ImageDraw.Draw(q).text((4, 1), f'{x["n"]}  {x["kind"]} {x["who"] if isinstance(x["who"], str) else ""}  {x["f0"] / 24:.1f}-{x["f1"] / 24:.1f}s  [{says}]', 'black', font=F); T.append(np.asarray(q))
    pages = []; per = 7 * cols
    for a in range(0, len(T), per):
        C = T[a:a + per]
        while len(C) % cols: C.append(np.full_like(C[0], 255))
        out = f'{WORK}/tav{n}_{a // per}.png'; Image.fromarray(np.vstack([np.hstack(C[i:i + cols]) for i in range(0, len(C), cols)])).save(out); pages.append(out)
    print(f'{len(T)} inquadrature, {sc.t:.1f} s di scena, tavole in {time.time() - t:.0f} s, errori {bad}', *pages); v = f'{d}/visi.txt'; print(''.join(sorted(open(v))) if os.path.exists(v) else 'visi: tutti in campo'); return bad
def gira(n, w=1920, h=1080, ss=1.34, shots=None, crf=15, chunk=96, out=None, k=4):
    sc = load(n); S = takes(sc, shots); warm(sc); d = os.path.join(WORK, f's{int(n):02d}'); os.makedirs(d, exist_ok=True); jobs = []
    for x in S: N = x['f1'] - x['f0']; c = max(1, round(N / chunk)); e = np.linspace(0, N, c + 1).astype(int); jobs += [(x, int(a), int(b), f'{d}/{x["n"]:03d}_{i:02d}.mp4') for i, (a, b) in enumerate(zip(e[:-1], e[1:]))]
    def one(j): x, a, b, o = j; t = time.time(); k_ = render_shot(sc, x, o + '.tmp.mp4', w, h, ss, a, b, crf); os.replace(o + '.tmp.mp4', o); print(f'{x["n"]:03d} {x["kind"]:4s} {b - a} fot, {k_} disegni, {(time.time() - t) / max(1, k_):.2f} s l\'uno', flush=True)
    t = time.time(); bad = par(sorted(jobs, key=lambda j: j[1] - j[2]), one, k); json.dump(dict(dur=sc.t, shots=[(x['n'], x['f0'], x['f1']) for x in S], lines=[{k: l[k] for k in ('id', 'who', 't0', 't1', 'off', 'gain')} for l in sc.lines], cues=sc.cues, beds=sc.beds, music=sc.music, marks=sc.marks), open(f'{d}/scena.json', 'w'), default=float)
    if shots is None and not bad:
        l = f'{d}/lista.txt'; open(l, 'w').write(''.join(f"file '{j[3]}'\n" for j in jobs)); subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', l, '-c', 'copy', f'{WORK}/scena_{int(n):02d}.mp4'], check=True)
    print(f'scena {n}: {sc.t:.1f} s girati in {(time.time() - t) / 60:.1f} min, errori {bad}'); return bad
if __name__ == '__main__':
    a = sys.argv[1:]; opt = lambda k, d: a[a.index(k) + 1] if k in a else d; sh = opt('--shots', None); sh = None if sh is None else {int(v) for s in sh.split(',') for v in (range(int(s.split('-')[0]), int(s.split('-')[-1]) + 1))}; os.makedirs(WORK, exist_ok=True)
    if a[0] == 'tavole': sys.exit(tavole(a[1], int(opt('--w', 480)), sh, int(opt('--k', 3)), int(opt('--cols', 2)), only='--impagina' in a))
    if a[0] == 'gira': sys.exit(gira(a[1], int(opt('--w', 1920)), int(opt('--w', 1920)) * 9 // 16, float(opt('--ss', 1.34)), sh, k=int(opt('--k', 4))))
    if a[0] == 'quadro': sc = load(a[1]); x = takes(sc, {int(a[2])})[0]; ev = sc.evaluate(x['f0'], x['f1']); cam = aim(sc, x, ev); cl = simulate(sc, x, ev, 16); expose(sc, x, ev, cl, cam); Image.fromarray(frame(sc, x, ev, cl, cam, int((x['f1'] - x['f0'] - 1) * float(a[3])), Page(1920, 1080, 1.34))).save(opt('-o', f'{WORK}/quadro.png'))
