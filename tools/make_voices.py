#!/usr/bin/env python3
"""Neural dubbing (offline). Reads a dialogue file (src/universes/<u>/dialogue/<ep>.json) and renders every line.

  python -I tools/make_voices.py <dialogue.json> <supertonic-dir> <whisper-dir> <wav-out-dir> [--part i/n] [--only id,id]
  python -I tools/make_voices.py --timing <dialogue.json> <wav-out-dir>      -> writes <dialogue>.timing.json

Engine: Supertonic 3 (Italian, 44.1 kHz) through sherpa-onnx. Every character owns a timbre (a preset or a blend); every
line has a mood. Several takes per phrase: those the recogniser does not transcribe correctly are discarded, and the one
whose intonation best fits the mood wins. The timing file holds the real length and the mouth envelope of every line, so
the animation follows the recording and the edit never waits for a voice that has already finished.
Requires: sherpa-onnx numpy soundfile; ffmpeg with rubberband."""
import difflib, json, os, re, subprocess, sys, tempfile, unicodedata
import numpy as np
SR = 44100
F1, F2, F3, F4, F5, M1, M2, M3, M4, M5 = range(10)
# voice -> ({preset: weight}, pitch semitones, formant follows pitch, speed, ffmpeg colour)
V = {
  'sira':    ({F1: 1}, 0, 0, 1.0, ''),
  'vesna':   ({F5: 1}, -.6, 0, .98, ''),
  'ines':    ({F2: .8, F4: .2}, -1, 0, 1.1, ''),
  'maelis':  ({F3: 1}, .4, 0, 1.02, ''),
  'ruth':    ({F5: .5, F4: .5}, -1.6, 1, .92, ''),
  'lume':    ({F4: 1}, .5, 0, 1.0, ''),
  'donna':   ({F4: .6, F1: .4}, .6, 0, 1.02, ''),
  'figlio':  ({F2: .7, F4: .3}, 3.4, 1, 1.03, ''),
  'jem':     ({F2: .5, F1: .5}, 4, 1, 1.02, ''),
  'anselm':  ({F4: .7, F2: .3}, 3.8, 1, .94, ''),
  'tobias':  ({F2: .6, F4: .4}, 2.6, 1, 1.06, ''),
  'nico':    ({M1: 1}, .8, 0, 1.12, ''),
  'cassian': ({M4: 1}, 0, 0, 1.06, ''),
  'dax':     ({M3: .6, M1: .4}, 0, 0, 1.04, ''),
  'dorian':  ({M3: 1}, -.8, 0, .98, ''),
  'dorian_vivo': ({M3: .75, M1: .25}, .5, 0, .98, ''),
  'aldric':  ({M2: 1}, -.6, 1, .99, ''),
  'brann':   ({M2: .6, M5: .4}, -2.2, 1, 1.02, ''),
  'hui':     ({M5: .55, M4: .45}, -.5, 0, .9, ''),
  'valdrek': ({M5: 1}, -1.8, 1, .97, 'equalizer=f=130:t=q:w=1:g=3,aecho=0.9:0.5:23|41:0.16|0.1'),  # behind the mask
  'orvald':  ({M5: 1}, -.8, 0, .95, ''),                                                          # without it
}
# target intonation spread (semitones): flat = cold, wide = lively
SPREAD = {'cold': 1.7, 'calm': 2.1, 'sad': 2.3, 'warm': 2.8, 'tense': 3.0, 'wry': 3.6, 'fear': 3.8, 'joy': 4.0, 'angry': 4.0}
FX = {  # name -> (speed, pitch, level dB, ffmpeg)
  'shout': (1.04, .5, 1.5, 'acompressor=threshold=0.08:ratio=5:attack=3:release=80:makeup=2.2,asoftclip=type=tanh:threshold=0.85'),
  'whisper': (.97, 0, -4, 'highpass=f=180'),
  'memory': (.98, 0, -1, 'highpass=f=260,lowpass=f=6500,aecho=0.85:0.75:60|140|260|420:0.42|0.3|0.2|0.12'),
  'speaker': (1, 0, 0, 'highpass=f=320,lowpass=f=3600,aecho=0.9:0.6:170|330:0.22|0.1'),
  'voice-over': (1, 0, 0, 'equalizer=f=180:t=q:w=1:g=1.5'),
}
norm = lambda s: re.sub(r'[^a-z ]', '', ''.join(c for c in unicodedata.normalize('NFD', re.sub(r'<\w+>', '', s).lower().replace('’', ' ').replace("'", ' ').replace('…', ' ')) if not unicodedata.combining(c)))
same = lambda a, b: difflib.SequenceMatcher(None, norm(a).replace(' ', ''), norm(b).replace(' ', '')).ratio()
lines_of = lambda path: [(sc, l) for sc, ls in json.load(open(path))['scenes'].items() for l in ls]

def main(path, md, wd, out, part, only):
    import sherpa_onnx as s, soundfile as sf
    raw = open(os.path.join(md, 'voice.bin'), 'rb').read(); dim = np.frombuffer(raw[:48], '<i8').copy()
    n, a, b, _, c, d = (int(x) for x in dim); dat = np.frombuffer(raw[48:], '<f4')
    ttl, dp = dat[:n*a*b].reshape(n, -1), dat[n*a*b:].reshape(n, -1)
    names = list(V); mixv = lambda M, w: sum(M[k] * x for k, x in w.items()) / sum(w.values())
    dim[0] = dim[3] = len(names)
    vf = tempfile.NamedTemporaryFile(suffix='.bin', delete=False)
    vf.write(dim.tobytes() + np.stack([mixv(ttl, V[k][0]) for k in names]).astype('<f4').tobytes() + np.stack([mixv(dp, V[k][0]) for k in names]).astype('<f4').tobytes()); vf.close()
    m = s.OfflineTtsModelConfig(); u = m.supertonic; j = lambda x: os.path.join(md, x)
    u.duration_predictor, u.text_encoder, u.vector_estimator, u.vocoder = (j(x + '.int8.onnx') for x in ('duration_predictor', 'text_encoder', 'vector_estimator', 'vocoder'))
    u.tts_json, u.unicode_indexer, u.voice_style, m.num_threads = j('tts.json'), j('unicode_indexer.bin'), vf.name, 1
    tts = s.OfflineTts(s.OfflineTtsConfig(model=m)); w = lambda x: os.path.join(wd, x)
    rec = s.OfflineRecognizer.from_whisper(encoder=w('small-encoder.int8.onnx'), decoder=w('small-decoder.int8.onnx'), tokens=w('small-tokens.txt'), language='it', num_threads=1)
    def say(text, sid, speed):
        g = s.GenerationConfig(); g.sid, g.speed, g.num_steps, g.extra = sid, speed, 16, {'lang': 'it'}
        x = np.array(tts.generate(text, g).samples, dtype=np.float32); on = np.where(np.abs(x) > .012)[0]
        if not len(on): return x[:0]
        x = x[max(0, on[0] - 500):on[-1] + 2000].copy(); k = min(1200, len(x) // 4); x[-k:] *= np.linspace(1, 0, k); x[:200] *= np.linspace(0, 1, 200)[:len(x[:200])]
        return x
    def spread(x):
        q = 1764; o = []
        for i in range(0, len(x) - q, q):
            z = x[i:i+q]
            if (z*z).mean() < 4e-4: continue
            r = np.correlate(z, z, 'full')[q-1:]; p = 110 + r[110:735].argmax()
            if r[p] > .5 * r[0]: o.append(SR / p)
        o = np.array(o); return float(np.std(np.clip(12*np.log2(o/np.median(o)), -8, 8))) if len(o) > 3 else 0
    def heard(x):
        st = rec.create_stream(); st.accept_waveform(SR, np.concatenate([np.zeros(8000, np.float32), x, np.zeros(12000, np.float32)])); rec.decode_stream(st); return st.result.text.strip()
    os.makedirs(out, exist_ok=True); i0, np_ = part
    for k, (sc, l) in enumerate(lines_of(path)):
        if k % np_ != i0 or (only and l['id'] not in only): continue
        dst = os.path.join(out, l['id'] + '.wav')
        if os.path.exists(dst) and not only: continue
        vid, mood = l.get('voice', l['char']), l.get('mood', 'calm'); _, pit, form, spd, col = V[vid]
        fs, fp, lvl, fcol = FX.get(l.get('fx'), (1, 0, 0, '')); pit += fp
        parts = []; log = []
        for text, sk, pause in l.get('say') or [(l['text'], 1, 0)]:
            takes = [x for x in (say(text, names.index(vid), spd * fs * sk) for _ in range(6)) if len(x)]
            takes.sort(key=lambda x: abs(spread(x) - SPREAD[mood])); best = (-1, takes[0], '')
            for x in takes:
                h = heard(x); q = same(h, text)
                if q > best[0]: best = (q, x, h)
                if q > .95: break
            parts += [best[1], np.zeros(int(pause * SR), np.float32)]; log.append(f'{best[0]:.2f} «{best[2]}»')
        wav = tempfile.mktemp(suffix='.wav'); sf.write(wav, np.concatenate(parts), SR)
        af = [f'rubberband=pitch={2**(pit/12):.4f}:formant={"shifted" if form else "preserved"}:pitchq=quality' if pit else '',
              'highpass=f=65', col, 'acompressor=threshold=0.12:ratio=2.5:attack=8:release=120:makeup=1.6', fcol]
        tail = 0.9 if l.get('fx') in ('memory', 'speaker') else 0.05
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-af', ','.join(x for x in af if x) + f',apad=pad_dur={tail}', '-ar', str(SR), '-ac', '1', '-c:a', 'pcm_f32le', dst], check=True); os.remove(wav)
        x, _ = sf.read(dst, dtype='float32'); act = np.abs(x) > .02
        x *= 10 ** ((-17 + lvl) / 20) / max(1e-4, float(np.sqrt((x[act] ** 2).mean())))      # same loudness for everybody
        pk = np.abs(x).max()
        if pk > .97: x = np.tanh(x / pk * 1.2) / np.tanh(1.2) * .97
        sf.write(dst, x, SR, subtype='PCM_16')
        print(f'{l["id"]} {vid} {len(x)/SR:.2f}s', ' | '.join(log), flush=True)

def timing(path, out):
    """real length + mouth envelope (24 values per second, one hex digit each)"""
    import soundfile as sf
    res = {}
    for sc, l in lines_of(path):
        x, _ = sf.read(os.path.join(out, l['id'] + '.wav'), dtype='float32'); tail = 0.9 if l.get('fx') in ('memory', 'speaker') else 0.05
        n = len(x) - int(tail * SR); h = SR / 24; env = np.array([np.sqrt((x[int(i*h):int((i+1)*h)] ** 2).mean()) for i in range(int(np.ceil(n / h)))])
        env = np.clip(env / max(1e-4, np.percentile(env, 92)), 0, 1) ** .8
        res[l['id']] = {'dur': round(n / SR, 3), 'env': ''.join('%x' % int(round(v * 15)) for v in env)}
    dst = re.sub(r'\.json$', '.timing.json', path); json.dump(res, open(dst, 'w'), indent=0); print(len(res), 'battute,', round(sum(v['dur'] for v in res.values()), 1), 's di parlato ->', dst)

if sys.argv[1] == '--timing': timing(sys.argv[2], sys.argv[3])
else:
    av = sys.argv[1:]; opt = lambda k, d: av[av.index(k) + 1] if k in av else d
    p = [int(x) for x in opt('--part', '0/1').split('/')]; o = opt('--only', '')
    main(*av[:4], p, set(o.split(',')) if o else None)
