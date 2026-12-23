#!/usr/bin/env python3
"""Neural dubbing (offline): renders every spoken line into public/audio/<scene>/<n>.mp3 + manifest.json.

Engine: Supertonic 3 (Italian, 44.1 kHz) through sherpa-onnx. Every character has an own timbre (a preset voice or a
blend of two), and every line has a direction: phrases, pauses, pace. Several takes are generated per phrase; takes the
speech recogniser does not transcribe correctly are discarded, and the one whose intonation best fits the mood wins.

Usage: python -I tools/make_voices.py <lines.json> <supertonic-model-dir> <whisper-model-dir> [scene ...]
Then:  python -I tools/make_voices.py --manifest <lines.json>
Requires: pip install sherpa-onnx numpy soundfile; ffmpeg with rubberband. lines.json: tools/dump-lines.cjs."""
import json, os, re, subprocess, sys, tempfile, difflib, unicodedata
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public', 'audio')
SR = 44100
# char -> ({preset: weight}, pitch semitones, formant follows pitch, speed, ffmpeg colour)
F1, F2, F3, F4, F5, M1, M2, M3, M4, M5 = range(10)
V = {
  'sira':    ({F1: 1}, 0, 0, .96, ''),
  'vesna':   ({F5: 1}, -.6, 0, .92, ''),
  'ines':    ({F2: .8, F4: .2}, -1, 0, 1.06, ''),
  'maelis':  ({F3: 1}, .4, 0, .98, ''),
  'ruth':    ({F5: .5, F4: .5}, -1.6, 1, .86, ''),
  'lume':    ({F4: 1}, .5, 0, .98, 'highpass=f=260,lowpass=f=4200,acompressor=threshold=0.1:ratio=4'),  # radio
  'tobias':  ({F2: .6, F4: .4}, 2.6, 1, 1.0, ''),
  'nico':    ({M1: 1}, .8, 0, 1.08, ''),
  'cassian': ({M4: 1}, 0, 0, 1.02, ''),
  'dax':     ({M3: .6, M1: .4}, 0, 0, .96, ''),
  'dorian':  ({M3: 1}, -.8, 0, .92, ''),
  'aldric':  ({M2: 1}, -.6, 1, .92, ''),
  'hui':     ({M5: .55, M4: .45}, -.5, 0, .84, ''),
  'valdrek': ({M5: 1}, -1.8, 1, .86, 'equalizer=f=130:t=q:w=1:g=3,aecho=0.9:0.5:23|41:0.16|0.1'),  # behind the mask
}
PACE = .87  # unhurried, acted delivery
# target intonation spread (semitones): flat = cold, wide = lively
SPREAD = {'cold': 1.7, 'calm': 2.0, 'sad': 2.3, 'warm': 2.8, 'tense': 3.2, 'wry': 3.6, 'angry': 4.0, None: 3.8}
# direction: "scene/index" -> [(phrase, speed factor, pause after)]
D = {
  'ep01-panoramica/0': [('Prima c’era il Coro.', .92, .5), ('Infinite voci, infinite canzoni.', .95, 0)],
  'ep01-panoramica/1': [('Poi… qualcosa ha stonato.', .9, 0)],
  'ep01-panoramica/2': [('Qualcuno ha ricostruito ciò che restava.', .97, .45), ('Ha chiamato il risultato: pace.', .9, 0)],
  'ep01-vetrata/0': [('Scusate!', 1.05, .15), ('Io non esisto, sono un’illusione ottica!', 1.05, 0)],
  'ep01-vetrata/1': [('Sei pazzo?!', 1.05, .15), ('Oggi c’è la Parata!', 1.03, 0)],
  'ep01-parata/6': [('Voglio dire che non lo so.', .95, .45), ('E questo è peggio.', .9, 0)],
  'ep01-casa/0': [('La Cartografa è convocata.', .95, .35), ('Domattina.', .92, 0)],
  'ep01-casa/1': [('Dorian…', .85, .35), ('Sono io.', .85, 0)],
  'ep01-casa/2': [('Lo so.', .92, .4), ('Sei la Cartografa.', .95, 0)],
  'ep01-arena/4': [('Sul tuo scudo c’è un segno.', .98, .35), ('Tre anelli concentrici.', .94, .4), ('Cos’era?', .95, 0)],
  'ep01-arena/6': [('Lasciatelo in vita.', .96, .4), ('Il Sovrano vuole vederlo.', .94, 0)],
  'ep01-cambiati/1': [('Parli di pace a un popolo in gabbia!', 1.02, .35), ('Dimmi, Madre: quanto vale una pace, con le sbarre?', .97, 0)],
  'ep01-dispersi/1': [('Pronto?', .98, .4), ('Mi sentite?', .98, .5), ('Niente.', .9, .35), ('Solo sabbia.', .88, 0)],
  'ep01-dispersi/2': [('Il silenzio non è assenza.', 1, .5), ('È attesa.', .92, 0)],
  'pilot/0': [('Avete combattuto per salvare il vostro universo.', 1, .5), ('Io ho fatto ciò che nessuno di voi ha avuto il coraggio di fare.', 1, .6), ('Ho costruito un mondo… dalle sue ceneri.', .92, 0)],
  'ep01-consiglio/0': [('Il Sovrano è inquieto.', .98, .35), ('Si vede.', .95, 0)],
  'ep01-stanza/0': [('Oggi la città di vetro ha cantato.', .97, .45), ('Ti sarebbe piaciuto, Ilse.', .95, .7), ('Anselm, ho riparato il tuo aquilone.', .97, .8), ('Perché non parlate?', .88, 0)],
}
norm = lambda s: re.sub(r'[^a-z ]', '', ''.join(c for c in unicodedata.normalize('NFD', s.lower().replace('’', ' ').replace("'", ' ').replace('…', ' ')) if not unicodedata.combining(c)))
same = lambda a, b: difflib.SequenceMatcher(None, norm(a).replace(' ', ''), norm(b).replace(' ', '')).ratio()

def main(path, md, wd, only):
    import numpy as np, sherpa_onnx as s, soundfile as sf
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
        g = s.GenerationConfig(); g.sid, g.speed, g.num_steps, g.extra = sid, speed, 20, {'lang': 'it'}
        x = np.array(tts.generate(text, g).samples, dtype=np.float32); on = np.where(np.abs(x) > .012)[0]
        if not len(on): return x[:0]
        x = x[max(0, on[0] - 700):on[-1] + 2600].copy(); k = min(1500, len(x) // 4); x[-k:] *= np.linspace(1, 0, k); x[:200] *= np.linspace(0, 1, 200)[:len(x[:200])]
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
    for sc, lines in json.load(open(path)).items():
        if only and sc not in only: continue
        os.makedirs(os.path.join(ROOT, sc), exist_ok=True)
        for i, l in enumerate(lines):
            ch, mood = l['char'], l.get('mood'); _, pit, form, spd, col = V[ch]
            parts = []; log = []
            for text, k, pause in D.get(f'{sc}/{i}', [(l['text'], 1, 0)]):
                takes = [say(text, names.index(ch), spd * k * (1 if ch == 'valdrek' else PACE)) for _ in range(7)]
                takes = sorted((x for x in takes if len(x)), key=lambda x: abs(spread(x) - SPREAD[mood])); best = (0, None, '')
                for x in takes:
                    h = heard(x); q = same(h, text)
                    if q > best[0]: best = (q, x, h)
                    if q > .96: break
                parts += [best[1], np.zeros(int(pause * SR), np.float32)]; log.append(f'{best[0]:.2f} «{best[2]}»')
            wav = tempfile.mktemp(suffix='.wav'); sf.write(wav, np.concatenate(parts), SR)
            nxt = lines[i+1]['t0'] - .15 if i + 1 < len(lines) else 1e9
            room = nxt - l['t0']; dur = sum(len(p) for p in parts) / SR; tempo = max(1.0, dur / room)
            af = [f'rubberband=pitch={2**(pit/12):.4f}:tempo={tempo:.4f}:formant={"shifted" if form else "preserved"}:pitchq=quality' if pit or tempo > 1 else '',
                  'highpass=f=65', col, 'acompressor=threshold=0.12:ratio=2.5:attack=8:release=120:makeup=1.6', 'loudnorm=I=-16:TP=-1.5:LRA=11']
            out = os.path.join(ROOT, sc, f'{i}.mp3')
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-af', ','.join(x for x in af if x), '-ar', '44100', '-ac', '1', '-b:a', '96k', out], check=True); os.remove(wav)
            print(f'{sc}/{i} {ch} {dur:.2f}s room {room:.1f} tempo {tempo:.2f}', ' | '.join(log), flush=True)

def manifest(path):
    out = {}
    for sc, lines in json.load(open(path)).items():
        out[sc] = [{'t0': l['t0'], 'file': f'audio/{sc}/{i}.mp3', 'dur': round(float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', os.path.join(ROOT, sc, f'{i}.mp3')])), 3)} for i, l in enumerate(lines)]
    json.dump(out, open(os.path.join(ROOT, 'manifest.json'), 'w'), indent=1); print('lines:', sum(map(len, out.values())))

if sys.argv[1] == '--manifest': manifest(sys.argv[2])
else: main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:])
