"""The sound department.   python suono.py 1 --voci DIR [--font F.sf2] [--senza musica] [--ascolta WHISPER_DIR]
Reads WORK/sNN/scena.json (regia.py dati N), writes WORK/suono/scena_NN.wav (with four seconds of tail, for the cutting room) and, if the pictures are there, WORK/scena_NN_suono.mp4.
Words first: the orchestra, the noises and the air make room for them."""
import os, sys, json, time, subprocess, tempfile
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, '..', 'suono'), os.path.join(H, '..')]
import numpy as np
import rumori as R, rumori_e2, musica as MU
from dsp import *
from concurrent.futures import ProcessPoolExecutor
WORK = os.environ.get('INK_WORK', os.path.join(tempfile.gettempdir(), 'inchiostro', 'film')); AN = os.path.normpath(os.path.join(H, '..', '..')); TAIL = 4.
# (seconds, dB, distance of the walls, brightness)
ROOMS = dict(cabina=(.22, -15, .003, 3400), stanza=(.45, -17, .010, 5000), campo=(.7, -27, .040, 2600), navata=(3.4, -12, .040, 5200), grotta=(1.7, -13, .025, 3000), galleria=(2.0, -13, .030, 3200), bottega=(.45, -17, .010, 5000), strada=(1.4, -17, .030, 4200), arena=(2.6, -14, .070, 3800), palco=(.9, -18, .015, 4600), capsula=(.20, -14, .003, 3400), aperto=(.9, -27, .050, 2600), sutura=(1.8, -22, .080, 2700), sala=(3.4, -12, .040, 5200), villa=(1.0, -18, .015, 4600), pozzo=(2.4, -10, .020, 3000), fosse=(1.7, -13, .025, 3000), studio=(.55, -18, .010, 4600), mercato=(.8, -20, .020, 3800), balcone=(.9, -23, .030, 3600), gabbie=(1.1, -18, .020, 3600), osservatorio=(2.6, -15, .040, 4600), acquedotto=(3.2, -9, .035, 2800), cresta=(1.3, -24, .090, 2700), casa=(.40, -17, .008, 4200), cortile=(1.1, -16.5, .030, 3600), muto=(.1, -60, .01, 3000))
LEVEL = dict(piano=-18.6, grido=-14.4, lontano=-19.5, bocca=-16.6, arena=-15.8, mente=-16.6, fuori=-18.5, disco=-17.5, galleria=-16.5, elmo=-16.5, scarica=-17, fiamma=-16)
AIRY = {'campane', 'persiane', 'scia', 'mormorio_niente', 'grida', 'fischi', 'risate', 'boato', 'vuoto', 'saluto_gola', 'libro', 'mani', 'legno_geme', 'strada', 'decollo'}
BAL = dict(s=10.5, w=9.5, k=12.5, p=8.5); HALL = dict(s=(2.1, -8.5), w=(2.3, -8), k=(2.0, -9), p=(1.8, -12))
def seat(x, p): # somewhere between the two loudspeakers
    p = float(np.clip(p, -1, 1)); return x * np.array([[1 - max(0, p) * .62, 1 + min(0, p) * .62]])
def voice(x, fx):
    x = hp(x, 75); x = peak(peak(x, 280, -2, .9), 3300, 2., .8); x = comp(norm(x, .7), -20, 3.); return x * db(LEVEL.get(fx, -16.4) - lufs(np.stack([x, x], 1)))
def room_at(d, t): return ROOMS[[n_ for a, n_ in d['rooms'] if a <= t + .02][-1] if any(a <= t + .02 for a, _ in d['rooms']) else d['rooms'][0][1]]
def orchestra(a):
    d, font = a; s = MU.compose(d)
    if not s.N: return np.zeros((n(d['dur'] + TAIL), 2), 'f4')
    st = s.render(font, d['dur'] + TAIL); out = np.zeros((n(d['dur'] + TAIL), 2))
    for k, x in st.items(): x = shelf(x, 6500, 1.5) if k == 's' else x; w = reverb(hp(x, 160), HALL[k][0], HALL[k][1], .024, 6500)[:len(x)]; m = min(len(out), len(x)); out[:m] += (x + np.pad(w, ((0, len(x) - len(w)), (0, 0))))[:m] * db(BAL[k])
    return out.astype('f4')
def words(a):
    d, raw, copy = a; N = n(d['dur'] + TAIL + 3); V, W = np.zeros((N, 2)), np.zeros((N, 2)); say = []
    for l in d['lines']:
        if l.get('mute') or l['id'] not in raw: continue
        fx = copy[l['id']].get('fx') or ''; pan, dist = d['place'].get(l['id'], (0., 1.6 if not l['off'] else 5.)); q = np.log2(max(1., dist / 1.7)); y = stereo(voice(raw[l['id']], fx)) * db(-min(4., 1.25 * q)) * (l.get('gain') or 1); y = seat(y, np.clip(pan, -1, 1) * .5) if fx not in ('bocca', 'arena', 'mente') else y; rt, wet, pre, br = room_at(d, l['t0']); at = l['t0']; put(V, y, at); say.append((l['id'], at, len(y) / SR))
        if fx == 'mente': put(W, lp(y, 3000)[:, ::-1] * db(-15), at + .021); continue
        if fx in ('bocca', 'arena'): [put(W, lp(y, 2400)[:, ::-1] * db(g), at + e) for e, g in (((.17, -9), (.36, -14), (.62, -20)) if fx == 'bocca' else ((.23, -9), (.47, -13), (.81, -18)))]; wet += 4
        put(W, reverb(hp(y, 180), rt, wet + min(5., 1.4 * q), pre, br), at)
    return V.astype('f4'), W.astype('f4'), say
def noises(a):
    d, voci = a; R.voices(voci); N = n(d['dur'] + TAIL + 3); F = np.zeros((N, 2)); miss = set()
    for i, c in enumerate(d['cues']):
        if c['name'] in ('passi_sabbia', 'corsa_sabbia', 'passi'): continue
        if c['name'] not in R.G: miss.add(c['name']); continue
        k = {q: v for q, v in c.items() if q not in ('t', 'name', 'gain', 'dur', 'd', 'pan', 'seed')}; y = seat(R.make(c['name'], c.get('dur', c.get('d')), c.get('seed', i), **k), c.get('pan', 0)) * c.get('gain', 1); put(F, y, c['t'])
        if c['name'] not in AIRY: rt, wet, pre, br = room_at(d, c['t']); put(F, reverb(hp(y, 120), rt, wet + 2.5, pre, br), c['t'])
    S = np.zeros((N, 2)); cache = {}
    for i, s in enumerate(d['steps']):
        k = (s['floor'], round(s['force'] * 4) / 4, i % 5)
        if k not in cache: cache[k] = R.step(k[0], max(.2, k[1]), k[2] + 3)
        y = seat(stereo(cache[k]), s['pan'] * .7) * db(-19 + 5 * np.log2(max(.2, s['force'])) - min(16, 3.2 * np.log2(max(1., s['dist'] / 2.)))); y = lp(y, 9000 / max(1, s['dist'] / 4)) if s['dist'] > 5 else y; put(S, y, s['t'] - .012); rt, wet, pre, br = room_at(d, s['t']); put(S, reverb(hp(y, 130), rt, wet + 2, pre, br), s['t'] - .012)
    for i, c in enumerate(d['cloth']): y = seat(stereo(R.rustle(np.array(c['v']), c['t'], c['dt'], i)), c['pan'] * .7) * db(-27 - min(12, 3 * np.log2(max(1., c['dist'] / 1.6)))); put(S, fade(y, .03, .05), c['t'])
    if miss: print('  RUMORI CHE MANCANO:', ', '.join(sorted(miss)), flush=True)
    return F.astype('f4'), S.astype('f4')
def air(a):
    d, voci = a; R.voices(voci); N = n(d['dur'] + TAIL + 3); A = np.zeros((N, 2)); miss = set(); end = d['dur']
    for i, b in enumerate(d['beds']):
        if b['name'] not in R.G: miss.add(b['name']); continue
        t0 = max(0., b['a']); t1 = end if b['b'] is None else min(end, b['b']); L = t1 - t0 + (1.2 if b['b'] is None else .5)
        if L < .3: continue
        k = {q: v for q, v in b.items() if q not in ('a', 'b', 'name', 'gain', 'pan')}; y = seat(R.make(b['name'], L, 17 + i, **k)[:n(L)], b.get('pan', 0)); g = b.get('gain', 1); g = np.interp(np.arange(len(y)) / SR + t0, [q[0] for q in g], [q[1] for q in g])[:, None] if isinstance(g, (list, tuple)) else g; put(A, fade(y * g, min(.4, L / 3) if t0 > .05 else .05, min(.6, L / 3)), t0)
    if d.get('cheers'): c = np.array(d['cheers'] + [d['cheers'][-1] * .7, 0]); y = R.folla(end + 1.2, lambda t: np.interp(t, np.arange(len(c)) * .1, c), 5); put(A, fade(y, .1, 1.2) * .5, 0)
    if miss: print('  AMBIENTI CHE MANCANO:', ', '.join(sorted(miss)), flush=True)
    return A.astype('f4')
def mix(num, voci, font, senza=(), out=None):
    t_ = time.time(); d = json.load(open(f'{WORK}/s{num:02d}/scena.json')); copy = json.load(open(f'{AN}/episode_0{1 + (num > 99)}/copione.json')); raw = {}; T = d['dur']; N = n(T + TAIL)
    for l in d['lines']:
        p = f"{voci}/{l['id']}.wav"
        if not l.get('mute') and os.path.exists(p): x = read(p); raw[l['id']] = x if x.ndim == 1 else x[:, 0]
    with ProcessPoolExecutor(4) as po:
        jm, jw, jn, ja = po.submit(orchestra, (d, font)), po.submit(words, (d, raw, copy)), po.submit(noises, (d, voci)), po.submit(air, (d, voci)); M = jm.result().astype(float); V, W, say = jw.result(); F, S = jn.result(); A = ja.result().astype(float)
    V, W, F, S, A = (np.asarray(x, float)[:N] for x in (V, W, F, S, A)); M = np.pad(M, ((0, max(0, N - len(M))), (0, 0)))[:N]
    if num > 99 and np.abs(M).max() > 1e-6: import musica2 as M2; q = [M2.FORTE.get(m['name'], -30) for m in d.get('music') or []] or [-30]; g_ = float(np.clip(max(q) - lufs(M), -8, 18)); M = M * db(g_) # how loud a piece is heard is decided in one place
    for k in senza: M, F, S, A, V, W = [x * (k != q) for q, x in (('musica', M), ('effetti', F), ('passi', S), ('ambienti', A), ('voci', V), ('voci', W))]
    q = lambda x: round(float(lufs(x)), 1); rep = dict(voci=q(V), musica=q(M), effetti=q(F), passi=q(S), ambienti=q(A)); M = level(M, -17.5); F = level(F, -15.5, 2.2) + S; e = env(np.abs(V).max(1), .03, .42); e = np.clip((20 * np.log10(e + 1e-6) + 44) / 20, 0, 1); k = n(.09); e = np.concatenate([e[k:], np.zeros(k)]); dk = lambda x, a: x * db(-a * e)[:, None]; M, F, A = dk(M, 8.5), dk(F, 4), dk(A, 5.5); ride = np.zeros(N); low = []
    for i_, a, dd in say:
        i, j = n(a), min(N, n(a + dd)); m = lufs(V[i:j]) - lufs(M[i:j] + F[i:j] + A[i:j]); need = min(11, max(0, 9.5 - m)); low.append((round(float(m), 1), i_)); i0, j0 = max(0, i - n(.12)), min(N, j + n(.1)); ride[i0:j0] = np.maximum(ride[i0:j0], need)
    w = np.hanning(n(.22)); ride = np.convolve(ride, w / w.sum(), 'same')[:N]; g = db(-ride)[:, None]; Z = V + W * .95 + (M + F + A) * g; Z = hp(Z, 28); Z = comp(Z, -15, 1.7, .02, .25); fo = n(.8); Z[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.5
    os.makedirs(f'{WORK}/suono', exist_ok=True); o = out or f'{WORK}/suono/scena_{num:02d}.wav'; write(o, limit(Z, -.8)); low.sort(); print(f'scena {num}: {T:.1f} s, livelli {rep}, insieme {q(Z)} LUFS, picco {20 * np.log10(np.abs(Z).max()):.1f} dB, le voci piu\' coperte prima del ritocco {low[:5]}, {time.time() - t_:.0f} s', flush=True); return o, say, d
def mux(num, wav, gain=None):
    v, o = f'{WORK}/scena_{num:02d}.mp4', f'{WORK}/scena_{num:02d}_suono.mp4'
    if not os.path.exists(v): return None
    x = read(wav); d = json.load(open(f'{WORK}/s{num:02d}/scena.json'))['dur']; x = x[:n(d)]; x = limit(x * db(-15.5 - lufs(x))); x = fade(x, .003, .05); t = wav[:-4] + '_solo.wav'; write(t, x); subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', v, '-i', t, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '224k', '-shortest', '-movflags', '+faststart', o], check=True); os.remove(t); return o
def ascolta(wav, say, copy, model):
    """somebody who has never read the script listens to the finished mix and writes down what he hears"""
    import glob, sherpa_onnx as so, difflib, re; f = lambda k: sorted(glob.glob(f'{model}/*{k}*.onnx'), key=lambda p: ('int8' not in p, p))[0]; r = so.OfflineRecognizer.from_whisper(encoder=f('encoder'), decoder=f('decoder'), tokens=glob.glob(f'{model}/*tokens.txt')[0], language='it', task='transcribe', num_threads=3); x = read(wav).mean(1); c = lambda s: re.sub(r'[^a-zàèéìòù ]', '', s.lower()).split(); bad = []
    for i, a, dd in say:
        y = x[max(0, n(a - .15)):n(a + dd + .2)]; y = lp(y, 7000); m = int(len(y) * 16000 / SR); y = np.interp(np.arange(m) * SR / 16000, np.arange(len(y)), y); s = r.create_stream(); s.accept_waveform(16000, np.pad(norm(y, .6), (3200, 8000)).astype('f4')); r.decode_stream(s); g = s.result.text.strip(); t = copy[i]['text']; k = difflib.SequenceMatcher(None, ' '.join(c(t)), ' '.join(c(g))).ratio(); bad += [(round(k, 2), i, t[:60], g[:60])] if k < .72 else []
    print(f'comprensione: {len(say) - len(bad)} battute su {len(say)}'); [print('  ', *b) for b in sorted(bad)]
if __name__ == '__main__':
    a = sys.argv[1:]; opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d; num = int(a[0]); o, say, d = mix(num, opt('--voci', f'{WORK}/../voci'), opt('--font', '/usr/share/sounds/sf2/FluidR3_GM.sf2'), (opt('--senza') or '').split(',') if opt('--senza') else ())
    if '--ascolta' in a: ascolta(o, say, json.load(open(f'{AN}/episode_0{1 + (num > 99)}/copione.json')), opt('--ascolta'))
    p = mux(num, o); print(o, p or '(senza immagini)')
