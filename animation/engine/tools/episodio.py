"""The whole episode: order, titles, credits, one sound from beginning to end. Pictures are copied as they were encoded, never decoded again.
  python monta.py episodio FILE.mp4 [--parti SECONDI]"""
from monta import *
import re, soundfile as sf
sys.path.insert(0, os.path.join(H, '..', 'suono')); sys.path.insert(0, os.path.join(H, '..')); sys.path.insert(0, os.path.normpath(os.path.join(AN, '..', 'tools', 'audio')))
SR = 44100; SPF = SR / FPS; NOTE = 'Opera amatoriale non ufficiale, senza scopo di lucro. I personaggi appartengono a Marvel.'
LUOGHI = {1: 'Doomstadt, alba', 2: 'In volo', 3: 'La Bilancia', 4: 'Il cratere', 5: 'Il grano', 6: 'La Tavola', 7: 'Le Fosse, sera', 8: 'Le Fosse, notte', 9: 'Il mercato', 10: 'La Torre', 11: 'Il ponte dei ragazzi', 12: 'La stessa notte', 13: 'La lampada', 14: 'Mezzogiorno', 15: 'La Porta del Sole', 16: 'Sotto', 17: 'La cresta', 19: 'Una direzione'}
def ordine():
    T = json.load(open(f'{EP}/tagli.json')); o = [n for n in T['ordine'] if n != 18]; return o # 18 lives at the end of 17
def st(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def griglia(g):
    """distance from the nearest dot of a cheap print, and which dot it is"""
    y, x = np.mgrid[0:HH, 0:W].astype('f4'); r = np.round(y / (g / 2)); best = None
    for k in (-1, 0, 1):
        q = r + k; cy = q * g / 2; o = (q % 2) * g / 2; cx = np.round((x - o) / g) * g + o; d = np.hypot(x - cx, y - cy)
        if best is None: best = [d, cx, cy]
        else: m = d < best[0]; best = [np.where(m, a, b) for a, b in zip((d, cx, cy), best)]
    return best
def testo(rows, im=None):
    """rows: (text, font, size, x, y, anchor, spacing) -> a mask"""
    im = Image.new('L', (W, HH), 0); d = ImageDraw.Draw(im)
    for t, f, s, x, y, a, sp in rows:
        F = font(f, s)
        if not sp: d.text((x, y), t, font=F, fill=255, anchor=a); continue
        w = sum(d.textlength(c, font=F) + sp for c in t) - sp; x0 = x - (w / 2 if a[0] == 'm' else 0)
        for c in t: d.text((x0, y), c, font=F, fill=255, anchor='l' + a[1]); x0 += d.textlength(c, font=F) + sp
    return np.asarray(im, 'f4') / 255
def scrivi(path, gen, crf, cod=None):
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{HH}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1', '-r', str(FPS)] + (cod or COD)(crf) + ['-an', path], stdin=subprocess.PIPE); n = 0
    for f in gen: p.stdin.write(np.clip(f + .5, 0, 255).astype('u1').tobytes()); n += 1
    p.stdin.close(); assert p.wait() == 0; return n
P_, K_ = np.array(PAPER, 'f4'), np.array(INK, 'f4') * .45
def avviso(dur=4.2):
    M = testo([('Opera amatoriale non ufficiale, senza scopo di lucro.', 'Inter-SemiBold.otf', 40, W / 2, 496, 'mm', 0), ('I personaggi appartengono a Marvel. Trama, scene e dialoghi sono originali.', 'Inter-Medium.otf', 32, W / 2, 560, 'mm', 0), ('Contiene spoiler su Avengers: Doomsday.', 'Inter-MediumItalic.otf', 28, W / 2, 640, 'mm', 0)])[..., None]; N = round(dur * FPS)
    for i in range(N): a = st(i / 14) * st((N - 1 - i) / 14); yield K_ * a + M * a * (P_ - K_)
def cartello(dur=5.5, ep='EPISODIO 1', nome='IL GIORNO DOPO LA FINE'):
    """the title is printed, dot by dot, from left to right; the ink of the ground is the red of one city and the green of whoever rules it"""
    d0 = ImageDraw.Draw(Image.new('L', (8, 8))); s = 100; s = int(s * 1500 / d0.textlength('SECRET WARS', font=font('InterDisplay-Black.otf', s))); A = testo([('SECRET WARS', 'InterDisplay-Black.otf', s, W / 2, 500, 'mm', 0)]); B = testo([(ep, 'Inter-SemiBold.otf', 34, W / 2, 500 - s * .62, 'mm', 14)]); C = testo([(nome, 'Inter-SemiBold.otf', 50, W / 2, 500 + s * .66, 'mm', 9)]); g, cx, cy = griglia(26.); g2, cx2, cy2 = griglia(9.); N = round(dur * FPS); red, gr = np.array((188, 58, 36), 'f4'), np.array((28, 112, 74), 'f4'); mx = st((cx - W * .15) / (W * .7))[..., None]; col = red * (1 - mx) + gr * mx; yy = np.abs(cy - 500) / 540
    for i in range(N):
        t = i / FPS; o = st((dur - .08 - t) / .55); u = np.clip((t * 1900 - cx * .55) / 520, 0, 1); w = .5 + .5 * np.sin(cx * .0042 - t * .9 + cy * .0035); r = 13.5 * u * (.18 + .70 * np.clip(1.15 - 1.25 * np.abs(yy - .62 - .10 * w), 0, 1) ** 1.5) * o; k = np.clip(r - g + .5, 0, 1)[..., None] * .92; im = K_ * (1 - k) + col * k
        q = np.clip((t - .30) * 2.6 - cx2 / W * 1.1, 0, 1) * o; a = A * np.clip(q * 8.2 - g2 + .5, 0, 1); sh = np.roll(a, (9, 9), (0, 1))[..., None] * .75; im = im * (1 - sh) + K_ * sh; im = im * (1 - a[..., None]) + P_ * a[..., None]
        for M, t0 in ((B, .25), (C, 1.35)): m = (M * st((t - t0) / .4) * o)[..., None]; im = im * (1 - m) + P_ * m
        yield im
RIGHE = [
    [('SECRET WARS', 'InterDisplay-Black.otf', 96, 430), ('Episodio 1 · Il giorno dopo la fine', 'Inter-SemiBold.otf', 40, 528), ('Opera amatoriale non ufficiale, senza scopo di lucro.', 'Inter-Medium.otf', 30, 640), ('I personaggi appartengono a Marvel. Trama, scene e dialoghi sono originali.', 'Inter-Medium.otf', 30, 684)],
    [('CON UN DEBITO VERSO', 'Inter-SemiBold.otf', 28, 300), ('Secret Wars (2015) di Jonathan Hickman ed Esad Ribić', 'Inter-SemiBold.otf', 36, 390), ('Marvel Super Heroes Secret Wars (1984) di Jim Shooter, Mike Zeck e Bob Layton', 'Inter-SemiBold.otf', 36, 450), ('New Avengers e Avengers di Jonathan Hickman', 'Inter-SemiBold.otf', 36, 510), ('Fantastic Four di Stan Lee e Jack Kirby', 'Inter-SemiBold.otf', 36, 570), ('e verso chi ha creato questi personaggi: Jack Kirby, Stan Lee, Joe Simon,', 'Inter-Medium.otf', 30, 672), ('Larry Lieber, Don Heck, Roy Thomas, John Buscema e tutti gli altri', 'Inter-Medium.otf', 30, 716)],
    [('MOVIMENTI', 'Inter-SemiBold.otf', 26, 268), ('The data used in this project was obtained from mocap.cs.cmu.edu.', 'Inter-Medium.otf', 30, 316), ('The database was created with funding from NSF EIA-0196217.', 'Inter-Medium.otf', 30, 358), ('VOCI', 'Inter-SemiBold.otf', 26, 446), ('Sintetiche (Supertonic 3, sherpa-onnx). Non imitano nessun attore e nessun doppiatore.', 'Inter-Medium.otf', 30, 494), ('MUSICA', 'Inter-SemiBold.otf', 26, 582), ('Originale, suonata dal computer (FluidSynth, FluidR3 GM)', 'Inter-Medium.otf', 30, 630), ('CORPI E CARATTERI', 'Inter-SemiBold.otf', 26, 718), ('MakeHuman (CC0) · Inter (SIL Open Font License) · DejaVu', 'Inter-Medium.otf', 30, 766)],
    [('Disegnato, animato e montato con Inchiostro,', 'Inter-SemiBold.otf', 38, 470), ('un motore scritto per questa serie.', 'Inter-SemiBold.otf', 38, 522), ('Fine dell’episodio 1', 'Inter-MediumItalic.otf', 32, 640)]]
def titoli(dur=26., sotto='Episodio 1 · Il giorno dopo la fine', fine='Fine dell’episodio 1'):
    cambia = {'Episodio 1 · Il giorno dopo la fine': sotto, 'Fine dell’episodio 1': fine}; righe = [[(cambia.get(t, t), *r) for t, *r in R] for R in RIGHE]
    g, cx, cy = griglia(24.); N = round(dur * FPS); D = [.22, .27, .32, .19]; T = np.cumsum([0] + D) * dur; M = [testo([(t, f, s, W / 2, y, 'mm', 6 if t.isupper() and s < 40 else 0) for t, f, s, y in R]) for R in righe]; red, gr = np.array((188, 58, 36), 'f4'), np.array((28, 112, 74), 'f4')
    for i in range(N):
        t = i / FPS; o = st(t / .8) * st((dur - .05 - t) / 1.4); u = t / dur; w = .5 + .5 * np.sin(cx * .0050 - t * .55); e = np.abs(cy - HH / 2) / (HH / 2); r = 12.5 * np.clip((e - .74 - .10 * w) / .30, 0, 1) * o; k = np.clip(r - g + .5, 0, 1)[..., None] * .9; mx = st((cx / W + u * 1.2 - .75) / .7)[..., None]; im = K_ * (1 - k) + (red * (1 - mx) + gr * mx) * k
        for m, a, b in zip(M, T[:-1], T[1:]):
            if a - .1 < t < b + .1: q = (m * st((t - a) / .45) * st((b - t) / .40) * (o if b >= dur - .01 else 1))[..., None]; im = im * (1 - q) + P_ * q
        yield im
def carta(nome, gen, crf, cod=None):
    p = f'{FIN}/{nome}.mp4'; n = scrivi(p, gen, crf, cod); print(nome, n, 'fotogrammi', flush=True); return n
def lungo(p): return int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', p], stdout=subprocess.PIPE, text=True).stdout.strip().strip(','))
def suono(n):
    """the sound of a scene with its tail, 44.1 kHz stereo, as it was made; it becomes 48 kHz only once, at the end"""
    x, r = sf.read(f'{WORK}/suono/scena_{n:02d}.wav', dtype='float32', always_2d=True); assert r == SR, r; return x if x.shape[1] == 2 else np.repeat(x, 2, 1)
def musiche():
    """title and credits are scenes too, for whoever plays the music"""
    for n, nome, dur in ((90, 'titolo', 5.5), (91, 'titoli', 26.)):
        os.makedirs(f'{WORK}/s{n}', exist_ok=True); json.dump(dict(dur=dur, shots=[[0, 0, round(dur * FPS)]], lines=[], cues=[], beds=[], music=[dict(name=nome, t=0, marks={})], marks={}, rooms=[], cheers=[], steps=[], cloth=[], place=[]), open(f'{WORK}/s{n}/scena.json', 'w'))
def lista():
    """(name, file, frames, number of the sound or None, title of the chapter)"""
    o = ordine(); L = [('avviso', f'{FIN}/avviso.mp4', None, None)]
    for n in o: L.append((f'{n:02d}', f'{FIN}/{n:02d}.mp4', n, LUOGHI.get(n, str(n)))); n == o[0] and L.append(('cartello', f'{FIN}/cartello.mp4', 90, 'Titolo'))
    return L + [('titoli', f'{FIN}/titoli.mp4', 91, 'Titoli di coda')]
def spezza(t, w=78):
    """a long line in pieces a phone can show: at the full stops first, then at the commas, never in the middle of a word"""
    P = [t]
    for sep in (r'(?<=[.!?…])\s+', r'(?<=[,;:])\s+', r'\s+'):
        Q = []
        for p in P:
            if len(p) <= w: Q.append(p); continue
            c = ''; k = -(-len(p) // w); m = w if sep != r'\s+' else min(w, len(p) // k + 8)
            for q in re.split(sep, p):
                if c and len(c) + 1 + len(q) > m: Q.append(c); c = q
                else: c = f'{c} {q}'.strip()
            Q.append(c)
        P = Q
    return P
from chi import chi_parla
def righe(t, w=42):
    """two rows of about the same length"""
    if len(t) <= w: return t
    W = t.split(' '); k = min(range(1, len(W)), key=lambda i: abs(len(' '.join(W[:i])) - len(' '.join(W[i:])))); return ' '.join(W[:k]) + '\n' + ' '.join(W[k:])
def sottotitoli(L, F):
    """what they say, as it was cut and spoken, for whoever watches without sound"""
    O = []; f = lambda t: f'{int(t // 3600):02d}:{int(t // 60 % 60):02d}:{t % 60:06.3f}'.replace('.', ','); a = 0
    for (nome, p, n, _), k in zip(L, F):
        if n and not 90 <= n < 100:
            for l in json.load(open(f'{WORK}/s{n:02d}/scena.json'))['lines']:
                t = ' '.join((l.get('text') or '').split())
                if l.get('mute') or not l.get('gain', 1) or not re.search(r'\w', t): continue # lips that move without a voice
                P = spezza(t); c = np.r_[0, np.cumsum([len(x) for x in P])] / sum(len(x) for x in P); d = max(l['t1'] - l['t0'], .8)
                for i, (x, u, v) in enumerate(zip(P, c, c[1:])): O.append([a / FPS + l['t0'] + u * d, a / FPS + l['t0'] + v * d, righe(x if i else f"{chi_parla(n, l)}: {x}")])
        a += k
    O.sort(key=lambda o: o[:2]); Q = []
    for o in O: # two people at once share the same subtitle
        if Q and o[0] < Q[-1][1] - .30: Q[-1][1] = max(Q[-1][1], o[1]); Q[-1][2] = '\n'.join('- ' + r.replace('\n', ' ').removeprefix('- ') for r in (Q[-1][2], o[2])) if o[2] not in Q[-1][2] else Q[-1][2]
        else: Q.append(o)
    for i, q in enumerate(Q): n = Q[i + 1][0] if i + 1 < len(Q) else 1e9; q[1] = min(max(q[1] + .3, q[0] + .9), n - .04)
    assert Q and all(y > x for x, y, _ in Q); return '\n'.join(f'{i + 1}\n{f(x)} --> {f(y)}\n{t}\n' for i, (x, y, t) in enumerate(Q)), len(Q)
def mescola(L, F):
    """one sound from beginning to end; the tail of a scene goes on under the next one"""
    from dsp import lufs, limit, db
    tot = sum(F); X = np.zeros((round(tot * SPF) + SR, 2), 'f4'); a = 0
    for (nome, p, n, _), k in zip(L, F):
        if n: x = suono(n) * (1.8 if n == 91 else 1.); i = round(a * SPF); m = min(len(x), len(X) - i); X[i:i + m] += x[:m]
        a += k
    X = X[:round(tot * SPF)]; g = -16. - lufs(X); return limit(X * db(g)), g
def chiudi(out, L, F, X, titolo, kbs=256):
    """pictures as they were encoded, sound, chapters and subtitles in one file"""
    from spenti import spegni
    X = X.copy(); X[:SR // 100] *= np.linspace(0, 1, SR // 100)[:, None]; X[-SR // 4:] *= np.linspace(1, 0, SR // 4)[:, None]; a = 0; cap = [';FFMETADATA1', f'title={titolo}', f'comment={NOTE}']; T = tempfile.mkdtemp(dir=WORK)
    for (_, p, n, tit), k in zip(L, F):
        if tit: cap += ['[CHAPTER]', 'TIMEBASE=1/24', f'START={a}', f'END={a + k}', f'title={tit}']
        a += k
    sf.write(f'{T}/a.wav', X, SR, subtype='PCM_24'); open(f'{T}/l.txt', 'w').write(''.join(f"file '{p}'\n" for _, p, *_ in L)); open(f'{T}/c.txt', 'w').write('\n'.join(cap)); srt, ns = sottotitoli(L, F); open(f'{T}/s.srt', 'w').write(srt)
    run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', f'{T}/l.txt', '-i', f'{T}/a.wav', '-i', f'{T}/s.srt', '-f', 'ffmetadata', '-i', f'{T}/c.txt', '-map', '0:v', '-map', '1:a', '-map', '2:s', '-map_metadata', '3', '-map_chapters', '3', '-c:v', 'copy', *(['-tag:v', 'hvc1'] if HEVC else []), '-af', 'aresample=48000:filter_size=64:cutoff=0.97', '-ar', '48000', '-c:a', 'aac', '-b:a', f'{kbs}k', '-c:s', 'mov_text', '-metadata:s:s:0', 'language=ita', '-metadata:s:a:0', 'language=ita', '-disposition:s:0', '0', '-movflags', '+faststart', out])
    [os.remove(f'{T}/{x}') for x in os.listdir(T)]; os.rmdir(T); spegni(out); print(f'{out}: {sum(F) / FPS / 60:.2f} min, {len(L)} pezzi, {ns} sottotitoli, picco {20 * np.log10(np.abs(X).max()):.1f} dB, {os.path.getsize(out) / 1e6:.0f} MB', flush=True)
def episodio(out, crf=22, carte=True, inizi=(), intero=True, kbs=256):
    """`inizi`: the scenes that open a new part, for whoever cannot receive a file this big: same pictures, same sound, cut between two scenes"""
    L = lista(); manca = [p for _, p, *_ in L if not os.path.exists(p) and os.path.basename(p)[:2].isdigit()]; assert not manca, ('mancano', manca)
    if carte or not os.path.exists(f'{FIN}/titoli.mp4'): carta('avviso', avviso(), crf); carta('cartello', cartello(), crf); carta('titoli', titoli(), crf)
    F = [lungo(p) for _, p, *_ in L]; X, g = mescola(L, F); print(f'guadagno {g:+.1f} dB', flush=True); T = 'Secret Wars — Il giorno dopo la fine'
    if intero: chiudi(out, L, F, X, T, kbs)
    if inizi:
        I = [0] + [next(i for i, l in enumerate(L) if l[2] == n) for n in inizi] + [len(L)]; A = np.r_[0, np.cumsum(F)]
        def uno(j): a, b = I[j], I[j + 1]; chiudi(out.replace('.mp4', f'_parte_{j + 1}_di_{len(I) - 1}.mp4'), L[a:b], F[a:b], X[round(A[a] * SPF):round(A[b] * SPF)], f'{T}, parte {j + 1} di {len(I) - 1}', kbs)
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(3) as Q: list(Q.map(uno, range(len(I) - 1)))
