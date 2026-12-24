"""a line so short that the synthesiser rambles: it says a longer one, and we keep the first sentence"""
import sys, os, numpy as np, soundfile as sf
sys.path.insert(0, '/home/user/cinema/animation/engine/tools'); import doppiaggio as D
S, W, out = sys.argv[1:4]; J = {'4.3': 'Grazie, tesoro. Adesso esco a vedere com\'è fuori.', '3.12': 'Guarda la Bilancia. Non guardare me, guarda quella.'}
for k, t in J.items(): D.COP[k]['say'] = [[t, 1, 0]]
D.main(S, W, out, (0, 1), set(J))
for k in J:
    x, sr = sf.read(f'{out}/{k}.wav', dtype='float32'); h = sr // 100; e = np.array([np.sqrt((x[i:i + h] ** 2).mean()) for i in range(0, len(x) - h, h)]); q = e < e.max() * .035; r = []; a = None
    for i, v in enumerate(q):
        if v and a is None: a = i
        if not v and a is not None: r.append((a, i)); a = None
    r = [(a, b) for a, b in r if b - a >= 14 and a > 40]; print(k, len(x) / sr, 'pause', [(a / 100, b / 100) for a, b in r], flush=True)
    if r: a = r[0][0]; y = x[:(a + 9) * h].copy(); n = 5 * h; y[-n:] *= np.linspace(1, 0, n); sf.write(f'{out}/{k}_c.wav', y, sr, subtype='PCM_16'); print(k, 'tagliata a', len(y) / sr)
