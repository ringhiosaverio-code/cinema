"""Physics check of a scene, without drawing it: feet that slide or sink, bodies that hang in the air, joints that jump.
   fisica.py N [N ...]  ->  one line per fault: shot, who, what, how much"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from regia import *
from ink.film import clock, FPS
from ink.rig import I, qr
from ink.film import aim, look, V3, cast
def visto(cam, X, m=1.04):
    """is this point (T x 3) inside the picture"""
    r = np.zeros(len(X), bool)
    for i in range(len(X)): R = look(cam[0][i], cam[1][i]); d = R @ (X[i] - cam[0][i]); t = np.tan(np.radians(float(cam[2][i])) / 2); r[i] = d[2] > .05 and abs(d[0] / d[2]) < t * m and abs(d[1] / d[2]) < t * m * 9 / 16
    return r
def look_(sc, shots=None):
    sc.stacchi(); S = sc.times(); out = []; fl = sc.floor or (lambda x, z: 0.)
    for x in S:
        if shots and x['n'] not in shots: continue
        N = x['f1'] - x['f0']; T = clock(x['f0'], x['f1'], np.arange(N), False); ev = {}
        if N < 6: continue
        for n, r in sc.roles.items():
            if r.on(x['f0'] / FPS + .05) or r.on(x['f1'] / FPS - .05): q, p, G, X = r.play(T); ev[n] = dict(r=r, q=q, p=p, G=G, X=X, tt=T, tq=T, eye=X[:, I['head']] + qr(G[:, I['head']], V3(0, .040, .085) * r.b.height / 1.75), fw=qr(G[:, I['head']], V3(0, 0, 1)), off=np.asarray(getattr(r, '_off', np.zeros(N, bool))).copy(), su=bool(r.lift))
        try: cam = aim(sc, x, ev)
        except KeyError:
            try: cam = aim(sc, x, sc.evaluate(x['f0'], x['f1'])) # a camera tied to a hand or to an object needs the whole actor
            except Exception as e: print('camera', x['n'], repr(e)[:90]); continue
        except Exception as e: print('camera', x['n'], repr(e)[:90]); continue
        for n, r in sc.roles.items():
            if not (r.on(x['f0'] / FPS + .05) or r.on(x['f1'] / FPS - .05)) or n in x.get('hide', ()): continue
            on = np.array([bool(r.on(t)) for t in T])
            if N < 6 or on.sum() < 6: continue
            e = ev[n]; X = e['X']; an = r.b.ankle; vf = visto(cam, (X[:, I['footL']] + X[:, I['footR']]) / 2); vb = visto(cam, X[:, I['chest']], 1.2)
            if not (vf.any() or vb.any()): continue
            an = r.b.ankle; bad = []; h = lambda j: X[:, I[j], 1] - np.array([float(fl(a, b)) for a, b in X[:, I[j]][:, [0, 2]]])
            fy = {k: h(k) for k in ('footL', 'footR', 'toeL', 'toeR')}; low = np.minimum.reduce([fy['footL'] - an, fy['footR'] - an, fy['toeL'] - .02, fy['toeR'] - .02, h('hips') - .12, h('shinL') - .09, h('shinR') - .09, h('handL') - .04, h('handR') - .04]); air = np.array([bool(getattr(r, '_off', np.zeros(1)).any())]) if False else None
            if low.min() > .3 and np.ptp(low) < .12: low = low - np.median(low); base = True # on a terrace, on a cart, on a table: the floor is what they stand on
            fly = (e['off'] > 0) | e['su'] | ~vf
            for S_ in 'LR':
                P_ = (X[:, I['foot' + S_]] + X[:, I['toe' + S_]]) / 2; v = np.linalg.norm(np.diff(P_[:, [0, 2]], axis=0), axis=1) * FPS; c = (fy['foot' + S_] - an < .022) & (fy['toe' + S_] < .055) & ~fly; c = c[1:] & c[:-1]; run = 0.; best = 0.
                for a, b in zip(c, v): run = run + b / FPS if a and b > .06 else 0.; best = max(best, run)
                if best > .06: bad.append(f'piede {S_} scivola {best * 100:.0f} cm')
            s = float(np.where(fly, 0, np.minimum(fy['footL'] - an, fy['footR'] - an)).min())
            if s < -.03: bad.append(f'sotto terra {-s * 100:.0f} cm')
            f = (low > .05) & ~fly; k = mx = 0
            for a in f: k = k + 1 if a else 0; mx = max(mx, k)
            if mx > 9: bad.append(f'sospeso {mx} fot, {np.median(low[f]) * 100:.0f} cm')
            A = np.linalg.norm(np.diff(X, 2, axis=0), axis=2) * FPS ** 2 * (vb[1:-1] & vb[:-2] & vb[2:])[:, None]
            for j, lim in (('hips', 90), ('head', 160), ('handL', 420), ('handR', 420)):
                a = float(A[:, I[j]].max()); 
                if a > lim: bad.append(f'scatto {j} {a:.0f} m/s2 a {(x["f0"] + int(A[:, I[j]].argmax()) + 1) / FPS:.2f}')
            if bad: out.append((x['n'], x['kind'], n, bad))
    return out
if __name__ == '__main__':
    for n in sys.argv[1:]:
        t = time.time(); sc = load(n); R = look_(sc); print(f'== scena {n}: {len(R)} segnalazioni, {time.time() - t:.0f} s · spostati allo stacco: {getattr(sc, "spostati", [])}')
        for a, k, w, b in R: print(f'  {a:3d} {k:4s} {w:10s} ' + ' · '.join(b))
