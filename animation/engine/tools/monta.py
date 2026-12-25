"""The cutting room.
  python monta.py scena N [--invio FILE]   the pictures of a scene + the names at the bottom + its sound -> WORK/finale/NN.mp4 (and a lighter copy to be sent)
  python monta.py prova N FILE.jpg         a still for every name of the scene, to be looked at before anything is encoded
  python monta.py episodio FILE.mp4        the whole episode: order, titles, credits, one sound from beginning to end
Pictures are encoded once: the scenes are never decoded again when the episode is put together."""
import os, sys, json, subprocess, tempfile, argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); AN = os.path.normpath(os.path.join(H, '..', '..')); CA = os.path.join(H, '..', 'data', 'caratteri'); EP = os.path.join(AN, 'episode_01')
WORK = os.environ.get('INK_WORK', os.path.join(tempfile.gettempdir(), 'inchiostro', 'film')); FIN = os.path.join(WORK, 'finale'); W, HH, FPS = 1920, 1080, 24; BAND = 300 # the names live in the lowest 300 lines
INK, PAPER = (14, 11, 17), (246, 236, 214); font = lambda f, s: ImageFont.truetype(os.path.join(CA, f), s)
V709 = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv']
X264 = lambda crf, pre='medium': ['-c:v', 'libx264', '-preset', pre, '-crf', str(crf), '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-x264-params', 'keyint=48:min-keyint=24:open-gop=0', '-video_track_timescale', '12288'] + V709
X265 = lambda crf, pre='fast': ['-c:v', 'libx265', '-preset', pre if crf < 26 else 'medium', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-tag:v', 'hvc1', '-x265-params', f'log-level=error:keyint={48 if crf < 26 else 240}:min-keyint=24:open-gop=0:colorprim=bt709:transfer=bt709:colormatrix=bt709:range=limited:aq-mode=3', '-video_track_timescale', '12288'] + V709
UNA = lambda crf: ['-c:v', 'libx265', '-preset', 'medium', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-tag:v', 'hvc1', '-x265-params', 'log-level=error:keyint=240:min-keyint=24:open-gop=0:colorprim=bt709:transfer=bt709:colormatrix=bt709:range=limited:aq-mode=3:frame-threads=1:pools=2', '-video_track_timescale', '12288'] + V709 # episode 2: every shot is encoded once, always with these words
HEVC = os.environ.get('MONTA_CODEC', 'hevc') == 'hevc'; COD = lambda crf: X265(crf) if HEVC else X264(crf) # what everybody watches: H.265, or H.264 on request
hexc = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
ease = lambda x: 1 - (1 - np.clip(x, 0, 1)) ** 3
def piece(nome, chi, col):
    """two layers, drawn at double size: the name on black, who it is on paper"""
    S = 2; fn, fc = font('InterDisplay-Black.otf', 56 * S), font('Inter-SemiBold.otf', 30 * S); d0 = ImageDraw.Draw(Image.new('L', (8, 8))); nome = nome.upper().replace('’', "'"); wn, wc = d0.textlength(nome, font=fn), d0.textlength(chi, font=fc); col = hexc(col); sl = 16 * S
    # the name
    h, w = 82 * S, int(wn + 74 * S); a = Image.new('RGBA', (w + 60 * S, h + 24 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(a); q = lambda x0, x1, y0=0, y1=h, o=0: [(x0 + sl * (1 - y0 / h) + o, y0 + o), (x1 + sl * (1 - y0 / h) + o, y0 + o), (x1 + sl * (1 - y1 / h) + o, y1 + o), (x0 + sl * (1 - y1 / h) + o, y1 + o)]
    d.polygon(q(0, w, o=9 * S), fill=(*INK, 96)); d.polygon(q(0, w), fill=(*INK, 255)); d.polygon(q(9 * S, 23 * S, 9 * S, h - 9 * S), fill=(*col, 255)); d.text((44 * S + sl * .5, h / 2 + 1 * S), nome, font=fn, fill=(255, 255, 255, 255), anchor='lm')
    # who
    h2, w2 = 50 * S, int(wc + 92 * S); b = Image.new('RGBA', (w2 + 60 * S, h2 + 20 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(b); s2 = sl * h2 / h; r = lambda x0, x1, i=0: [(x0 + s2 + i, i), (x1 + s2 - i, i), (x1 - i, h2 - i), (x0 + i, h2 - i)]
    d.polygon([(x + 7 * S, y + 7 * S) for x, y in r(0, w2)], fill=(*INK, 80)); d.polygon(r(0, w2), fill=(*INK, 255)); m = Image.new('L', b.size, 0); ImageDraw.Draw(m).polygon(r(0, w2, 3 * S), fill=255); p = Image.new('RGBA', b.size, (*PAPER, 255)); e = ImageDraw.Draw(p); g = 9 * S
    for j in range(-1, int(h2 / g) + 2): # the dots of a cheap print, fading towards the words
        for i in range(12):
            x, y = w2 + s2 - i * g - (j % 2) * g / 2, j * g; k = g * .60 * (1 - i / 9.); k > 1 and e.ellipse((x - k, y - k, x + k, y + k), fill=(*col, 255))
    b.paste(p, (0, 0), m); d.text((26 * S + s2 * .5, h2 / 2), chi, font=fc, fill=(23, 19, 26, 255), anchor='lm')
    f = lambda z: z.resize((z.width // S, z.height // S), Image.LANCZOS); return f(a), f(b)
def durata(nome, chi): return float(np.clip(1.15 + (len(nome) + len(chi)) / 19, 2.5, 3.9))
def frames(nome, chi, col, lato, dur, su=0):
    """the band at the bottom of the page, one picture per frame"""
    A, B = piece(nome, chi, col); N = round(dur * FPS); out = []; dx = lato == 'dx'; xa = W - 92 - A.width + 40 if dx else 92; xb = W - 92 - B.width + 46 if dx else 122; ya, yb = 112 - su, 112 - su + 80; sg = 1 if dx else -1
    for k in range(N):
        im = Image.new('RGBA', (W, BAND), (0, 0, 0, 0)); u, v = ease((k + 1) / 7), ease((k - 2) / 7); g = ease((k - (N - 6)) / 6) if k > N - 6 else 0
        for z, x, y, q in ((B, xb, yb, v), (A, xa, ya, u)): # uncovered from its own side while it slides the last few steps
            if q <= 0: continue
            t = z.copy(); w = z.width; c = int(w * q); m = np.asarray(t).copy(); g and m.__setitem__((slice(None), slice(None), 3), (m[..., 3] * (1 - g)).astype('u1')); m[:, c:] = 0 if not dx else m[:, c:];
            if dx: m[:, :w - c] = 0
            im.alpha_composite(Image.fromarray(m), (int(np.clip(x + sg * (46 * (1 - q) + 30 * g), 0, W - w)), y))
        out.append(np.asarray(im))
    return np.stack(out)
def presenta(n, sc):
    """episode 2: the names place themselves. The first good moment of each face: big enough, long enough, turned to us; on the side where it is not"""
    out = []
    for v in json.load(open(f'{AN}/episode_02/nomi.json'))['cartigli']:
        if v['scena'] != n: continue
        if 't' in v: out.append([v['t'], v['nome'], v['chi'], v['colore'], v.get('lato', 'sx'), v.get('dur') or durata(v['nome'], v['chi']), v.get('su', 0)]); continue # placed by hand: the finder does not know who is hidden
        L = [l for l in sc['lines'] if l['who'] == v['ruolo']]; C = [q for q in sc['volti'] if q[0] == v['ruolo'] and q[2] / FPS > v.get('dopo', 0) and q[4] > v.get('min', .12)]; best = None
        for _, a, b, x, s in C:
            a = max(a, round(v.get('dopo', 0) * FPS)); others = [o for o in sc['volti'] if o[0] != v['ruolo'] and o[1] < b and o[2] > a and o[4] > s * .8]; T = (b - a) / FPS
            for t0 in [a / FPS + .12] + [e + .1 for e in (o[0] + o[5] for o in out) if a / FPS < e < b / FPS]: # one name at a time
                d = b / FPS - t0 - .08; busy = any(t0 < o[0] + o[5] and t0 + 1.4 > o[0] for o in out)
                if d < v.get('breve', 1.35) or busy: continue
                p = min(d, 2.6) * 1. + min(s, .4) * 3 - .9 * bool(others) - .10 * t0 + (.6 if any(l['t0'] - .3 < t0 < l['t1'] for l in L) else 0)
                if best is None or p > best[0]: best = (p, t0, min(durata(v['nome'], v['chi']), d), 'sx' if x > -.02 else 'dx')
        if best: out.append([best[1], v['nome'], v['chi'], v['colore'], v.get('lato', best[3]), best[2], v.get('su', 0)])
        else: print(f"  NOME SENZA POSTO: {v['nome']} nella {n}")
    return sorted(out)
def quando(n, sc):
    """when every name of the scene comes up: [t, name, who, colour, side, seconds, lift]"""
    if n > 99: return presenta(n, sc)
    J = json.load(open(f'{EP}/nomi.json')); out = []
    for k, v in J['cartigli'].items():
        if v['scena'] != n: continue
        a = v['quando']; t = a['t'] if 't' in a else next(l['t0'] for l in sc['lines'] if l['id'] == a['battuta']) + a.get('dt', 0) if 'battuta' in a else sc['shots'][a['inq']][1] / FPS + a.get('dt', .2)
        out.append([t, v['nome'], v['chi'], v['colore'], a.get('lato', 'sx'), a.get('dur') or durata(v['nome'], v['chi']), a.get('su', 0)])
    return sorted(out)
def run(c): subprocess.run(c, check=True)
def cuci(Q, T, zero=0):
    """the names over the pictures: more inputs and the filter that lays them down"""
    I_ = []; f = '[0:v]scale=in_color_matrix=bt601:out_color_matrix=bt709:in_range=tv:out_range=tv,setsar=1[v0]'; last = 'v0'
    for i, (t, nome, chi, col, lato, dur, su) in enumerate(Q):
        F = frames(nome, chi, col, lato, dur, su); p = f'{T}/{i}.mov'; q = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{BAND}', '-r', str(FPS), '-i', '-', '-c:v', 'png', '-pred', 'mixed', p], stdin=subprocess.PIPE); q.stdin.write(F.tobytes()); q.stdin.close(); q.wait()
        k = round(t * FPS) - zero; I_ += ['-i', p]; f += f';[{i + 1}:v]scale=out_color_matrix=bt709:out_range=tv,format=yuva444p,setpts=PTS-STARTPTS+{k}/{FPS}/TB[c{i}];[{last}][c{i}]overlay=0:{HH - BAND}:eof_action=pass:repeatlast=0:format=yuv420[v{i + 1}]'; last = f'v{i + 1}'
    return I_, f + f';[{last}]null[x]'
TEMPI = f'{AN}/episode_02/nomi_tempi.json'
def nomi(N):
    """where the names of these scenes go, written once: whoever draws a shot also writes the names that belong to it"""
    J = json.load(open(TEMPI)) if os.path.exists(TEMPI) else {}
    for n in N: J[str(n)] = quando(n, json.load(open(f'{WORK}/s{n}/scena.json')))
    open(TEMPI, 'w', encoding='utf8').write('{\n' + ',\n'.join(f'"{k}": {json.dumps([[round(q[0], 3), *q[1:5], round(q[5], 3), q[6]] for q in v], ensure_ascii=False)}' for k, v in sorted(J.items(), key=lambda a: int(a[0]))) + '\n}\n'); [print(n, *(f'{q[0]:.1f}s {q[1]} ({q[4]}, {q[5]:.1f})' for q in J[str(n)]), sep=' | ') for n in N]
def abito(n, a, N, P, out, crf):
    """one shot as it will be watched: its pieces, its names, H.265 once and for all"""
    T = tempfile.mkdtemp(dir=WORK); open(f'{T}/l.txt', 'w').write(''.join(f"file '{p}'\n" for p in P)); Q = [q for q in json.load(open(TEMPI)).get(str(n), []) if a <= round(q[0] * FPS) < a + N] if os.path.exists(TEMPI) else []; I_, f = cuci(Q, T, a)
    run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', f'{T}/l.txt'] + I_ + ['-filter_complex', f, '-map', '[x]', '-r', str(FPS), '-frames:v', str(N)] + UNA(crf) + ['-an', out + '.tmp.mp4']); os.replace(out + '.tmp.mp4', out); [os.remove(f'{T}/{x}') for x in os.listdir(T)]; os.rmdir(T); return len(Q)
def scena(n, invio=None, crf=21):
    os.makedirs(FIN, exist_ok=True); N = f'{n:02d}'; sc = json.load(open(f'{WORK}/s{N}/scena.json')); T = tempfile.mkdtemp(dir=WORK); film = f'{WORK}/scena_{N}.mp4'; Q = quando(n, sc); J_, f = cuci(Q, T); I_ = ['-i', film] + J_
    wav = f'{WORK}/suono/scena_{N}.wav'; has = os.path.exists(wav); d = sc['shots'][-1][2] / FPS
    run(['ffmpeg', '-y', '-v', 'error'] + I_ + ['-filter_complex', f, '-map', '[x]', '-r', str(FPS)] + COD(crf) + ['-an', f'{FIN}/{N}.tmp.mp4']); os.replace(f'{FIN}/{N}.tmp.mp4', f'{FIN}/{N}.mp4')
    if invio: run(['ffmpeg', '-y', '-v', 'error', '-i', f'{FIN}/{N}.mp4'] + (['-i', wav, '-map', '0:v', '-map', '1:a', '-af', f'volume=4dB,alimiter=limit=0.89:level=false,afade=t=out:st={d - .12:.3f}:d=0.12', '-c:a', 'aac', '-b:a', '192k'] if has else []) + ['-t', f'{d:.4f}', '-c:v', 'copy'] + (['-tag:v', 'hvc1'] if HEVC else []) + ['-movflags', '+faststart', invio])
    [os.remove(f'{T}/{x}') for x in os.listdir(T)]; os.rmdir(T); print(f'scena {n}: {d:.1f} s, {len(Q)} nomi' + ('' if has else ', senza suono'))
def prova(n, out, w=960):
    """one still for every name, one second after it has come up; and what is on screen when it goes"""
    N = f'{n:02d}'; sc = json.load(open(f'{WORK}/s{N}/scena.json')); R = []
    for t, nome, chi, col, lato, dur, su in quando(n, sc):
        F = frames(nome, chi, col, lato, dur, su)
        for u in (.6, dur - .45):
            r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t + u:.3f}', '-i', f'{WORK}/scena_{N}.mp4', '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE).stdout
            if len(r) < W * HH * 3: continue
            im = Image.fromarray(np.frombuffer(r, 'u1').reshape(HH, W, 3)).convert('RGBA'); im.alpha_composite(Image.fromarray(F[round(u * FPS)]), (0, HH - BAND)); R.append(np.asarray(im.convert('RGB').resize((w, w * 9 // 16), Image.LANCZOS)))
    if not R: print('nessun nome'); return
    c = 4; R += [np.zeros_like(R[0])] * (-len(R) % c); Image.fromarray(np.vstack([np.hstack(R[i:i + c]) for i in range(0, len(R), c)])).save(out, quality=86); print(out, len(R))
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('cosa'); ap.add_argument('n'); ap.add_argument('file', nargs='*'); ap.add_argument('--invio'); ap.add_argument('--crf', type=int, default=21); a = ap.parse_args()
    if a.cosa == 'scena': scena(int(a.n), a.invio, a.crf)
    elif a.cosa == 'prova': prova(int(a.n), a.file[0])
    elif a.cosa == 'nomi': nomi([int(x) for x in [a.n, *a.file]])
    else: from episodio import episodio; episodio(a.n)
