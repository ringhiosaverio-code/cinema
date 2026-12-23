#!/usr/bin/env python3
"""CHECK – listens to the finished track: every line is cut out of the final mix (music and noises included) and transcribed; what the recogniser
does not understand, a person will hardly understand either.
  python -I tools/audio/check.py --mix ep01.wav --timeline timeline.json --whisper DIR [--part i/n] [--below .8]"""
import argparse, difflib, json, os, re, unicodedata, wave
import numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('--mix'); ap.add_argument('--timeline'); ap.add_argument('--whisper'); ap.add_argument('--part', default='0/1'); ap.add_argument('--below', type=float, default=0.8); o = ap.parse_args()
import sherpa_onnx as s
norm = lambda x: re.sub(r'[^a-z]', '', ''.join(c for c in unicodedata.normalize('NFD', x.lower()) if not unicodedata.combining(c)))
w = lambda x: os.path.join(o.whisper, x); rec = s.OfflineRecognizer.from_whisper(encoder=w('small-encoder.int8.onnx'), decoder=w('small-decoder.int8.onnx'), tokens=w('small-tokens.txt'), language='it', num_threads=1)
with wave.open(o.mix, 'rb') as f: SR = f.getframerate(); x = np.frombuffer(f.readframes(f.getnframes()), '<i2').reshape(-1, f.getnchannels()).mean(1).astype(np.float32) / 32768
i0, k = (int(q) for q in o.part.split('/')); T = 0.0; L = []
for sc in json.load(open(o.timeline)):
    for l in sc['lines']: L.append((l['id'], T + l['t'], l['dur'], l['text']))
    T += sc['duration']
bad = []; tot = []
for id, t, d, text in L[i0::k]:
    y = x[max(0, int((t - 0.05) * SR)):int((t + d + 0.12) * SR)]; st = rec.create_stream(); st.accept_waveform(SR, np.concatenate([np.zeros(8000, np.float32), y, np.zeros(12000, np.float32)])); rec.decode_stream(st); h = st.result.text.strip(); q = difflib.SequenceMatcher(None, norm(text), norm(h)).ratio(); tot.append(q)
    if q < o.below: bad.append((round(q, 2), id, text, h))
print(f'parte {o.part}: {len(tot)} battute, media {np.mean(tot):.2f}, sotto {o.below}: {len(bad)}')
for b in sorted(bad): print('  ', *b[:2], '|', b[2], '|', b[3])
