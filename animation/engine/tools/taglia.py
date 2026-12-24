"""The cuts of the rhythm report, applied to copies: the script, the voices. The originals stay.
   taglia.py copione            ->  sceneggiature/secret-wars/ep01_montaggio.md
   taglia.py voci <wav-dir>     ->  shortens the approved takes at their pauses (the whole takes go to <wav-dir>/originali)"""
import json, os, re, shutil, sys
H = os.path.dirname(os.path.abspath(__file__)); AN = os.path.normpath(os.path.join(H, '..', '..')); SW = os.path.join(AN, '..', 'sceneggiature', 'secret-wars')
T = json.load(open(os.path.join(AN, 'episode_01', 'tagli.json'), encoding='utf8')); COP = json.load(open(os.path.join(AN, 'episode_01', 'copione.json'), encoding='utf8'))
def copione():
    L = open(os.path.join(SW, 'ep01.md'), encoding='utf8').read().split('\n'); via = set(); n0 = len(L)
    for i in T['tolte']:
        a = b = COP[i]['line'] - 1
        assert L[a].startswith('**'), (i, L[a])
        while L[b].strip(): b += 1
        via |= set(range(a, b + 1))
    for t in T['didascalie_tolte']: k = [i for i, r in enumerate(L) if r.strip() == t]; assert len(k) == 1, t; via |= {k[0], k[0] + 1}
    for i, P in T['accorciate'].items():
        a = COP[i]['line'] - 1; b = a
        while L[b].strip(): b += 1
        for p in P:
            q = [k for k in range(a, b) if p.strip() in L[k]]; assert len(q) == 1, (i, p)
            L[q[0]] = re.sub(r'\s*\*\([^)]*\)\*\s*«»', '', L[q[0]].replace(p if p in L[q[0]] else p.strip(), '')).replace('« ', '«').replace(' »', '»')
    h = {int(m[1]): k for k, r in enumerate(L) if (m := re.match(r'### SCENA (\d+)', r))}; c = next(k for k in range(h[13], len(L)) if L[k].strip() == '---'); h[14] = c; keep = lambda r: [L[k] for k in r if k not in via] # the night, in its new order
    out = keep(range(0, h[10])) + sum((keep(range(h[n], h[n + 1])) for n in T['ordine'] if 10 <= n <= 13), []) + keep(range(c, len(L)))
    k = next(i for i, r in enumerate(out) if r.strip() == '---'); out[k:k] = [f"> **Versione di montaggio.** Copia di `ep01.md` con i tagli elencati in `animation/episode_01/tagli.json`: {len(T['tolte'])} battute in meno, {len(T['accorciate'])} accorciate, due mondi in meno nel volo. La 5 apre la 6; la notte va 11, 13, 10 e 12, e le ultime due sono una scena sola; la 18 chiude la 17. L'originale resta intatto.", '']
    open(os.path.join(SW, 'ep01_montaggio.md'), 'w', encoding='utf8').write('\n'.join(out)); print('righe', n0, '->', len(out))
def voci(d):
    import soundfile as sf, numpy as np
    o = os.path.join(d, 'originali'); os.makedirs(o, exist_ok=True)
    for i, C in T['voci'].items():
        src = os.path.join(o, i + '.wav'); os.path.exists(src) or shutil.copy(os.path.join(d, i + '.wav'), src); x, r = sf.read(src, dtype='float32'); y = np.zeros(0, 'f4'); p = 0; f = int(.03 * r); up = np.linspace(0, 1, f, dtype='f4')
        for a, b in C + [[len(x) / r, 0]]:
            z = x[int(p * r):min(len(x), int(a * r))].copy()
            if p: z[:f] *= up; y[-f:] *= up[::-1]; y[-f:] += z[:f]; z = z[f:]
            y = np.concatenate([y, z]); p = b
            if p * r >= len(x): k = min(len(y), int(.25 * r)); y[-k:] *= np.linspace(1, 0, k, dtype='f4'); break
        sf.write(os.path.join(d, i + '.wav'), y, r); print(i, f'{len(x) / r:.2f} -> {len(y) / r:.2f} s')
if __name__ == '__main__': copione() if sys.argv[1] == 'copione' else voci(sys.argv[2])
