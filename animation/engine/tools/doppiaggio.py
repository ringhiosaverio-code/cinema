"""The dubbing: synthetic Italian voices (Supertonic 3 through sherpa-onnx), several takes for every phrase, whisper picks the clearest.
Nobody's voice is imitated: every timbre is a blend of the neutral presets.
  python -I doppiaggio.py <supertonic-dir> <whisper-dir> <wav-dir> [--part i/n] [--only id,id]     python -I doppiaggio.py --tempi <wav-dir>"""
import difflib, json, os, re, subprocess, sys, tempfile, unicodedata
import numpy as np
SR = 44100; H = os.path.dirname(os.path.abspath(__file__)); AN = os.path.normpath(os.path.join(H, '..', '..')); COP = json.load(open(os.path.join(AN, 'episode_01', 'copione.json'), encoding='utf8'))
_T = os.path.join(AN, 'episode_01', 'tagli.json')
for _i, _P in (json.load(open(_T, encoding='utf8')) if os.path.exists(_T) else {}).get('accorciate', {}).items(): # rhythm cuts
    for _p in _P: COP[_i]['text'] = COP[_i]['text'].replace(_p, ''); COP[_i]['say'] = [q for q in ([t.replace(_p.strip(), '').replace('  ', ' ').strip(), k, z] for t, k, z in COP[_i]['say']) if q[0]]
F1, F2, F3, F4, F5, M1, M2, M3, M4, M5 = range(10)
MASK = 'equalizer=f=140:t=q:w=1:g=3,equalizer=f=2300:t=q:w=1.2:g=2.5,aecho=0.9:0.55:17|29:0.20|0.13'
V = { # voice: blend, semitones, does the size of the head follow, speed, colour
  'steve': ({M3: .75, M2: .25}, -1.1, 1, .97, ''), 'tony': ({M1: .55, M4: .45}, -.9, 0, 1.08, ''), 'doom': ({M5: .65, M2: .35}, -3., 1, .90, MASK), 'emerald': ({F5: .8, F3: .2}, -1.4, 0, .93, ''), 'zemo': ({M4: .6, M5: .4}, -.5, 0, .96, ''), 'mbaku': ({M2: .7, M3: .3}, -2.8, 1, 1.0, 'equalizer=f=120:t=q:w=1:g=3'),
  'reed': ({M4: .6, M3: .4}, .3, 0, .97, ''), 'kristoff': ({F2: .6, F4: .4}, 3.2, 1, 1.0, ''), 'johnny': ({M1: .85, M4: .15}, 1.3, 0, 1.07, ''), 'irina': ({F4: .6, F5: .4}, 0, 0, 1.0, ''), 'owen': ({M1: .5, M5: .5}, .9, 0, .92, ''), 'sue': ({F3: .6, F5: .4}, -.4, 0, 1.0, ''), 'cantastorie': ({M5: .55, M4: .45}, -1., 0, .90, ''), 'morgan': ({F2: .5, F1: .5}, 4.2, 1, 1.02, ''),
  'ruta': ({F4: .5, F1: .5}, -1.1, 1, 1.05, ''), 'banditore': ({M1: .6, M3: .4}, -.4, 0, 1.06, ''), 'dragan': ({M2: .5, M1: .5}, -.4, 0, 1.06, ''), 'carl': ({F4: .6, F2: .4}, 3.8, 1, 1.0, ''), 'zora': ({F5: .5, F4: .5}, -1.8, 1, .93, ''), 'walt': ({M5: .6, M1: .4}, .4, 0, .95, ''), 'guardia': ({M4: 1}, -1.3, 0, .94, ''), 'danil': ({M1: .7, M3: .3}, .6, 0, 1.02, ''), 'vera': ({F3: .5, F5: .5}, -1.5, 1, .95, ''),
  'rossa': ({F1: .6, F3: .4}, .6, 0, .90, ''), 'vecchio': ({M2: .5, M5: .5}, -1.2, 1, .92, ''), 'mirela': ({F1: 1}, -.4, 0, 1.0, ''), 'mirela2': ({F1: 1}, -.25, 0, 1.0, ''), 'osk': ({M3: .5, M5: .5}, -1.9, 1, .92, ''), 'heike': ({F3: .7, F1: .3}, -.3, 0, 1.03, ''), 'guercia': ({F5: .6, F2: .4}, -2.1, 1, 1.02, ''), 'ben': ({M2: 1}, -4.6, 1, .9, 'equalizer=f=95:t=q:w=1:g=5,aecho=0.9:0.4:13:0.2'), 'donna': ({F4: .7, F2: .3}, .2, 0, 1.0, ''),
  'c0': ({M1: 1}, 0, 0, 1, ''), 'c1': ({M2: 1}, -1, 1, 1, ''), 'c2': ({M3: 1}, .6, 0, 1, ''), 'c3': ({F1: 1}, 0, 0, 1, ''), 'c4': ({F3: 1}, -1, 1, 1, ''), 'c5': ({F5: 1}, .8, 0, 1, ''), 'c6': ({M5: 1}, 0, 0, 1, ''), 'c7': ({F2: .7, F4: .3}, 2.5, 1, 1, '')}
SPREAD = dict(cold=1.7, calm=2.1, sad=2.3, warm=2.8, tense=3., wry=3.6, fear=3.8, joy=4., angry=4.)
SHOUT = 'acompressor=threshold=0.08:ratio=5:attack=3:release=80:makeup=2.2,asoftclip=type=tanh:threshold=0.85'
FX = dict(piano=(.95, 0, -5, 'highpass=f=150', .05), grido=(1.04, .8, 2, SHOUT, .05), bocca=(.97, 0, 0, 'highpass=f=240,lowpass=f=4000,equalizer=f=900:t=q:w=1.5:g=4,aecho=0.9:0.6:31|59:0.28|0.2,aecho=0.9:0.7:230|410:0.26|0.15', 1.2), arena=(1.0, .5, 1.5, SHOUT + ',highpass=f=220,lowpass=f=4600,equalizer=f=1100:t=q:w=1.4:g=3,aecho=0.9:0.6:37|71:0.25|0.2,aecho=0.9:0.75:290|530|810:0.30|0.2|0.12', 1.6),
  lontano=(.90, 0, 0, 'highpass=f=260,lowpass=f=3300,equalizer=f=800:t=q:w=1.4:g=4,aecho=0.9:0.8:61|113:0.35|0.3,aecho=0.9:0.8:340|620|990:0.4|0.3|0.2', 2.4), mente=(.94, 0, -2, 'highpass=f=240,lowpass=f=7000,aecho=0.85:0.75:60|140|260|420:0.42|0.3|0.2|0.12', 1.2), disco=(1, 0, -1, 'highpass=f=480,lowpass=f=5200,equalizer=f=2400:t=q:w=1.2:g=4,acrusher=bits=10:mix=0.25', .1), galleria=(.98, 0, 1, 'highpass=f=380,lowpass=f=5000,equalizer=f=2000:t=q:w=1.2:g=3,aecho=0.9:0.8:47|89|131:0.35|0.3|0.22,aecho=0.9:0.8:370|690|1130:0.42|0.3|0.2', 2.2),
  scarica=(.95, 0, 0, 'highpass=f=380,lowpass=f=5000,equalizer=f=2000:t=q:w=1.2:g=3', .1), elmo=(1, 0, 0, 'highpass=f=170,equalizer=f=620:t=q:w=1:g=5,lowpass=f=5200,aecho=0.9:0.5:9|14:0.3|0.22', .05), fiamma=(1, 0, 0, 'equalizer=f=5200:t=q:w=1:g=3,aecho=0.9:0.45:11|23:0.20|0.14', .1), fuori=(1, 0, -3, 'lowpass=f=3400,aecho=0.9:0.5:27|49:0.2|0.12', .2))
ALL = ('c0', 'c1', 'c2', 'c3', 'c4', 'c5', 'c6', 'c7')
CONTORNO = { # the people around: short takes that the mixer throws together, many at a time
  'niente': (("Niente. In cielo non c'è niente.", "In cielo non c'è niente."), ALL, .92), 'grida': (('No! No!', 'Aiuto!', 'Aaaah!', 'Tenetemi!', 'Oddio!'), ALL, 1.1), 'uh': (('Uh! Uh! Uh!', 'Uuuh! Uuuh!'), ('c0', 'c1', 'c2', 'c6', 'mbaku', 'dragan'), .95), 'risa': (('Ah ah ah ah!', 'Eh eh eh!', 'Oh oh oh!'), ALL, 1.05), 'risabimbo': (('Ah ah ah!', 'Ih ih ih ih!', 'Ah! Ah ah!'), ('carl',), 1.05),
  'strada': (('Buongiorno, buongiorno.', 'Hai dormito bene?', 'Il pane è ancora caldo.', 'Quanto ne vuoi?', 'Passami il secchio, per favore.', 'Oggi fa più fresco.', 'Salutami tua madre.', 'Ci vediamo dopo.'), ALL, 1.), 'tifo': (('Forza! Forza!', 'Dai! Dai!', 'Ancora!', 'Alzati!', 'Colpisci!', 'Eccolo!'), ALL, 1.12), 'mercato': (('Venite a vedere!', 'Due per uno!', 'Quanto costa questo?', 'È troppo.', 'Affare fatto.', 'Non toccare, si rompe.'), ALL, 1.05), 'fiato': (('Ah!', 'Uff!', 'Mh!', 'Ngh!'), ('steve', 'mbaku', 'doom', 'tony', 'zemo', 'ben', 'johnny', 'reed', 'sue', 'owen', 'vera', 'cantastorie'), 1.1)}
norm = lambda s: re.sub(r'[^a-z ]', '', ''.join(c for c in unicodedata.normalize('NFD', s.lower().replace('’', ' ').replace("'", ' ').replace('...', ' ')) if not unicodedata.combining(c)))
same = lambda a, b: difflib.SequenceMatcher(None, norm(a).replace(' ', ''), norm(b).replace(' ', '')).ratio()
def main(md, wd, out, part, only, extra=False):
    import sherpa_onnx as s, soundfile as sf
    raw = open(os.path.join(md, 'voice.bin'), 'rb').read(); dim = np.frombuffer(raw[:48], '<i8').copy(); n, a, b, _, c, d = (int(x) for x in dim); dat = np.frombuffer(raw[48:], '<f4'); ttl, dp = dat[:n*a*b].reshape(n, -1), dat[n*a*b:].reshape(n, -1); names = list(V); mx = lambda M, w: sum(M[k] * x for k, x in w.items()) / sum(w.values()); dim[0] = dim[3] = len(names)
    vf = tempfile.NamedTemporaryFile(suffix='.bin', delete=False); vf.write(dim.tobytes() + np.stack([mx(ttl, V[k][0]) for k in names]).astype('<f4').tobytes() + np.stack([mx(dp, V[k][0]) for k in names]).astype('<f4').tobytes()); vf.close(); m = s.OfflineTtsModelConfig(); u = m.supertonic; j = lambda x: os.path.join(md, x)
    u.duration_predictor, u.text_encoder, u.vector_estimator, u.vocoder = (j(x + '.int8.onnx') for x in ('duration_predictor', 'text_encoder', 'vector_estimator', 'vocoder')); u.tts_json, u.unicode_indexer, u.voice_style, m.num_threads = j('tts.json'), j('unicode_indexer.bin'), vf.name, 1; tts = s.OfflineTts(s.OfflineTtsConfig(model=m)); w = lambda x: os.path.join(wd, x)
    rec = s.OfflineRecognizer.from_whisper(encoder=w('small-encoder.int8.onnx'), decoder=w('small-decoder.int8.onnx'), tokens=w('small-tokens.txt'), language='it', num_threads=1)
    def say(t, v, sp):
        g = s.GenerationConfig(); g.sid, g.speed, g.num_steps, g.extra = names.index(v), sp, 16, {'lang': 'it'}; x = np.array(tts.generate(t, g).samples, dtype=np.float32); on = np.where(np.abs(x) > .012)[0]
        if not len(on): return x[:0]
        x = x[max(0, on[0] - 500):on[-1] + 2000].copy(); k = min(1200, len(x) // 4); x[-k:] *= np.linspace(1, 0, k); x[:200] *= np.linspace(0, 1, 200)[:len(x[:200])]; return x
    def spread(x):
        q = 1764; o = []
        for i in range(0, len(x) - q, q):
            z = x[i:i+q]
            if (z*z).mean() < 4e-4: continue
            r = np.correlate(z, z, 'full')[q-1:]; p = 110 + r[110:735].argmax()
            if r[p] > .5 * r[0]: o.append(SR / p)
        o = np.array(o); return float(np.std(np.clip(12*np.log2(o/np.median(o)), -8, 8))) if len(o) > 3 else 0
    def heard(x): st = rec.create_stream(); st.accept_waveform(SR, np.concatenate([np.zeros(8000, np.float32), x, np.zeros(12000, np.float32)])); rec.decode_stream(st); return st.result.text.strip()
    def ff(x, af, tail): i, o = tempfile.mktemp(suffix='.wav'), tempfile.mktemp(suffix='.wav'); sf.write(i, x, SR); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', i, '-af', ','.join(z for z in af if z) + f',apad=pad_dur={tail}', '-ar', str(SR), '-ac', '1', '-c:a', 'pcm_f32le', o], check=True); y, _ = sf.read(o, dtype='float32'); os.remove(i); os.remove(o); return y
    def level(x, lvl): act = np.abs(x) > .02; x = x * 10 ** ((-17 + lvl) / 20) / max(1e-4, float(np.sqrt((x[act] ** 2).mean())) if act.any() else 1); pk = np.abs(x).max(); return np.tanh(x / pk * 1.2) / np.tanh(1.2) * .97 if pk > .97 else x
    os.makedirs(out, exist_ok=True); i0, np_ = part
    if extra:
        J = [(n_, v, i, t, sp) for n_, (T, W, sp) in CONTORNO.items() for v in W for i, t in enumerate(T)]
        for k, (n_, v, i, t, sp) in enumerate(J):
            dst = os.path.join(out, 'contorno', f'{n_}_{v}_{i}.wav')
            if k % np_ != i0 or os.path.exists(dst): continue
            os.makedirs(os.path.dirname(dst), exist_ok=True); T = [x for x in (say(t, v, V[v][3] * sp) for _ in range(2 if len(t) > 14 else 3)) if len(x) > 2000]
            if not T: print(dst, 'muto', flush=True); continue
            x = max(T, key=(lambda x: same(heard(x), t)) if len(t) > 14 else spread); x = ff(x, [f'rubberband=pitch={2**(V[v][1]/12):.4f}:formant={"shifted" if V[v][2] else "preserved"}' if V[v][1] else '', 'highpass=f=70'], .05); sf.write(dst, level(x, 0), SR, subtype='PCM_16'); print(k, n_, v, i, f'{len(x)/SR:.2f}s', flush=True)
        return
    for k, (id_, l) in enumerate(COP.items()):
        dst = os.path.join(out, id_ + '.wav')
        if k % np_ != i0 or (only and id_ not in only) or (os.path.exists(dst) and not only): continue
        if l['role'].startswith('coro:'): # many throats: eight voices, each a little early or late
            r = np.random.default_rng(k); ys = []; big = l['role'] in ('coro:arena',); q = 0
            for v in ('c0', 'c1', 'c2', 'c3', 'c4', 'c5', 'c6', 'c7'):
                P = []
                for t, _, pz in l['say']: tk = [say(t, v, (.96 if big else .90) * r.uniform(.97, 1.03)) for _ in range(2)]; tk.sort(key=lambda x: -same(heard(x), t)); P += [tk[0], np.zeros(int(pz * SR), 'f4')]
                x = ff(np.concatenate(P), [f'rubberband=pitch={2**(V[v][1]/12):.4f}:formant=shifted' if V[v][1] else '', 'highpass=f=80', SHOUT if big else ''], .05); ys.append(x)
            n_ = int(np.median([len(x) for x in ys])); T_ = n_ + SR; mixd = np.zeros(T_, 'f4'); cp = 7 if big else 3 if l['role'] != 'coro:campo' else 2
            for x in ys:
                for c_ in range(cp): f = r.uniform(.94, 1.06); y = np.interp(np.arange(0, len(x) - 1, f), np.arange(len(x)), x).astype('f4'); y = np.interp(np.linspace(0, len(y) - 1, int(n_ * r.uniform(.98, 1.03))), np.arange(len(y)), y).astype('f4') if big else y; o = int(abs(r.normal(0, .05 if big else .09)) * SR); y = y[:T_ - o]; mixd[o:o + len(y)] += y * r.uniform(.5, 1)
            x = ff(mixd / np.abs(mixd).max() * .5, ['aecho=0.9:0.7:43|89|151:0.3|0.25|0.2' + (',aecho=0.9:0.7:310|570:0.25|0.16' if big else '')], .8 if big else .4); x = level(x, 1 if big else -4 if l['role'] in ('coro:piazza', 'coro:campo') else -2); sf.write(dst, x, SR, subtype='PCM_16'); print(id_, l['role'], f'{len(x)/SR:.2f}s', flush=True); continue
        v = l['role']; _, pit, form, spd, col = V[v]; fs, fp, lvl, fcol, tail = FX.get(l['fx'], (1, 0, 0, '', .05)); parts = []; log = []
        for text, sk, pause in l['say']:
            best = (-1, None, '')
            for rnd in range(3): # three takes at a time, the best intonation first; stop at the first one that is perfectly clear
                takes = [x for x in (say(text, v, spd * fs * sk) for _ in range(3 if len(text) < 90 else 2)) if len(x)]; takes.sort(key=lambda x: abs(spread(x) - SPREAD[l['mood']]))
                for x in takes:
                    h = heard(x); q = same(h, text)
                    if q > best[0]: best = (q, x, h)
                    if q > .93: break
                if best[0] > .86: break
            parts += [best[1], np.zeros(int(pause * SR), np.float32)]; log.append(f'{best[0]:.2f} «{best[2]}»')
        x = np.concatenate(parts)
        if l['fx'] == 'scarica': n_ = len(x); sp = np.linspace(1, .42, n_); pos = np.cumsum(np.interp(np.arange(int(n_ * 1.6)) / (n_ * 1.6), np.linspace(0, 1, n_), sp)); x = np.interp(pos[pos < n_ - 1], np.arange(n_), x).astype('f4')
        pit += fp; x = ff(x, [f'rubberband=pitch={2**(pit/12):.4f}:formant={"shifted" if form else "preserved"}:pitchq=quality' if pit else '', 'highpass=f=65', col, 'acompressor=threshold=0.12:ratio=2.5:attack=8:release=120:makeup=1.6', fcol], tail); x = level(x, lvl); sf.write(dst, x, SR, subtype='PCM_16'); print(f'{id_} {v} {len(x)/SR:.2f}s', ' | '.join(log), flush=True)
def tempi(out):
    import soundfile as sf
    res = {}
    for id_, l in COP.items():
        if not os.path.exists(os.path.join(out, id_ + '.wav')): continue
        x, _ = sf.read(os.path.join(out, id_ + '.wav'), dtype='float32'); tail = FX.get(l['fx'], (0, 0, 0, 0, .05))[4] if not l['role'].startswith('coro:') else (1.3 if l['role'] == 'coro:arena' else .9); n = max(SR // 4, len(x) - int(tail * SR)); h = SR / 24; env = np.array([np.sqrt((x[int(i*h):int((i+1)*h)] ** 2).mean()) for i in range(int(np.ceil(n / h)))]); env = np.clip(env / max(1e-4, np.percentile(env, 92)), 0, 1) ** .8; env[env < .06] = 0; res[id_] = dict(dur=round(n / SR, 3), env=[round(float(v), 2) for v in env])
    dst = os.path.join(AN, 'audio', 'tempi.json'); json.dump(res, open(dst, 'w')); print(len(res), 'battute,', round(sum(v['dur'] for v in res.values()) / 60, 1), 'minuti di parlato ->', dst)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == '--tempi': tempi(a[1])
    else: opt = lambda k, d: a[a.index(k) + 1] if k in a else d; o = opt('--only', ''); main(*a[:3], [int(x) for x in opt('--part', '0/1').split('/')], set(o.split(',')) if o else None, '--contorno' in a)
