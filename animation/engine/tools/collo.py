"""collo.py N…: testa, collo e busto di chi si vede, inquadratura per inquadratura. Angoli della testa rispetto al petto (giro, piega, fianco), quanto gira il busto, velocità, tremolio.
Limits: comfortable 60/42/28 degrees, never beyond 78/58/40; a turn of the head faster than 420 degrees a second is a jerk; a head that bobs more than 1.6 degrees above 3 Hz pecks."""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fisica import *
import ink.film as F
def angoli(G):
    c, h = G[:, I['chest']], G[:, I['head']]; f = qr(qc(c), qr(h, V3(0, 0, 1))); y = np.degrees(np.arctan2(f[:, 0], f[:, 2])); p = np.degrees(np.arcsin(np.clip(f[:, 1], -1, 1))); u = qr(qc(c), qr(h, V3(0, 1, 0))); yr = np.radians(y); lat = np.stack([np.cos(yr), 0 * yr, -np.sin(yr)], 1); r = np.degrees(np.arcsin(np.clip((u * lat).sum(1), -1, 1))); return y, p, r
def veloce(q): return np.degrees(2 * np.arccos(np.clip(np.abs((q[1:] * q[:-1]).sum(-1)), 0, 1))) * FPS
def alto(x):
    """what is left above about 3 Hz: the tremble"""
    if len(x) < 12: return 0.
    k = np.hanning(11); k /= k.sum(); z = np.pad(x, 5, mode='edge'); return float(np.sqrt(np.mean((x - np.convolve(z, k, 'valid')) ** 2)))
if __name__ == '__main__':
    for n in sys.argv[1:]:
        sc = load(n); sc.stacchi(); R_ = []; tot = 0; V_ = []; D_ = []
        for x in sc.times():
            ev = sc.evaluate(x['f0'], x['f1']); T = np.arange(x['f0'], x['f1']) / FPS; cam = F.aim(sc, x, ev); eye, at, fov = np.asarray(cam[0], float), np.asarray(cam[1], float), np.ravel(np.asarray(cam[2], float)); hid = x.get('hide') or ()
            for m, e in ev.items():
                r = e['r']
                if m in hid or m == 'coro' or not (r.on(T[0] + .02) or r.on(T[-1] - .02)): continue
                N = len(T); k0 = (len(e['G']) - N) // 2; G = e['G'][k0:k0 + N] if len(e['G']) >= N else e['G']; X = e['X'][k0:k0 + N] if len(e['X']) >= N else e['X']; j = min(len(G), len(eye)); H = X[:j, I['head']] + [0, .06, 0]; f = nz(at[:j] - eye[:j]) if len(at) >= j else nz(np.tile(at[:1] - eye[:1], (j, 1))); d = H - eye[:j]; z = (d * f).sum(1); fo = 960 / np.tan(np.radians(fov[min(len(fov) - 1, j // 2)]) / 2); off = np.linalg.norm(d - f * z[:, None], axis=1) / np.maximum(z, .05) * fo; px = .24 / np.maximum(z, .05) * fo; ok = (z > .1) & (off < 1100)
                if ok.sum() < 4 or np.median(px[ok]) < 45: continue
                y, p, l = angoli(G[:j]); v = veloce(G[:j, I['head']]); vc = veloce(G[:j, I['chest']]); w = ok[1:] & ok[:-1]; tot += 1; q = np.hypot(np.hypot(y / 78, np.where(p < 0, p / 58, p / 58)), l / 40); g = []
                if np.abs(y[ok]).max() > 66: g.append(f'giro {y[ok][np.abs(y[ok]).argmax()]:.0f}')
                if p[ok].min() < -48: g.append(f'giù {p[ok].min():.0f}')
                if p[ok].max() > 46: g.append(f'su {p[ok].max():.0f}')
                if np.abs(l[ok]).max() > 30: g.append(f'fianco {l[ok][np.abs(l[ok]).argmax()]:.0f}')
                if q[ok].max() > 1.02: g.append(f'somma {q[ok].max():.2f}')
                if len(v) and v[w].size and v[w].max() > 420: g.append(f'scatto {v[w].max():.0f}/s')
                hw = qr(G[:j, I['head']], V3(0, 0, 1)); tr = float(np.hypot(alto(np.degrees(np.arcsin(np.clip(hw[:, 1], -1, 1)))[ok]), alto(np.degrees(np.unwrap(np.arctan2(hw[:, 0], hw[:, 2])))[ok]) * .7)); (tr > 1.1) and g.append(f'becchetta {tr:.1f}')
                V_.append((np.abs(y[ok]).max(), np.abs(p[ok]).max(), np.abs(l[ok]).max(), v[w].max() if v[w].size else 0, tr)); D_.append([int(x['n']), m, x['kind'], round(float(np.median(px[ok])))] + [round(float(a), 2) for a in V_[-1]] + [round(float(q[ok].max()), 2), round(float(np.percentile(np.abs(y[ok]), 60)), 1), round(j / FPS, 2)]); g and R_.append((x['n'] if 'n' in x else x.get('i'), x['kind'], m, round(float(np.median(px[ok]))), ' · '.join(g)))
        A = np.array(V_) if V_ else np.zeros((1, 5)); print(f'== {n}: {tot} persone-inquadratura, {len(R_)} da vedere | giro 95% {np.percentile(A[:, 0], 95):.0f}  piega {np.percentile(A[:, 1], 95):.0f}  fianco {np.percentile(A[:, 2], 95):.0f}  velocità {np.percentile(A[:, 3], 95):.0f}/s  tremolio {np.percentile(A[:, 4], 95):.2f}')
        if os.environ.get('COLLO_JSON'): json.dump(D_, open(f"{os.environ['COLLO_JSON']}_{int(n):02d}.json", 'w'))
        for q in sorted(R_, key=lambda q: -q[3])[:40]: print('  ', *q)
