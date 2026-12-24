"""Physics check of a scene, without drawing it: feet that slide or sink, bodies that hang in the air, joints that jump.
   fisica.py N [N ...]  ->  one line per fault: shot, who, what, how much"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from regia import *
from ink.film import clock, FPS
from ink.rig import I, qr, qc, qm
from ink.hair import nz
from ink.film import aim, look, V3, cast
def ang(a, b): return np.degrees(np.arccos(np.clip((nz(a) * nz(b)).sum(-1), -1, 1)))
def seg(a0, a1, b0, b1):
    """distance between two segments, for whole takes"""
    u, v, w = a1 - a0, b1 - b0, a0 - b0; A, B, C, D, E = (u * u).sum(-1), (u * v).sum(-1), (v * v).sum(-1), (u * w).sum(-1), (v * w).sum(-1); den = np.maximum(A * C - B * B, 1e-9); s = np.clip((B * E - C * D) / den, 0, 1); t = np.clip((B * s + E) / np.maximum(C, 1e-9), 0, 1); s = np.clip((B * t - D) / np.maximum(A, 1e-9), 0, 1); return np.linalg.norm(w + u * s[:, None] - v * t[:, None], axis=-1)
CAPS = [('hips', 'chest', .125), ('chest', 'neck', .10), ('neck', 'head', .055), ('armL', 'foreL', .045), ('armR', 'foreR', .045), ('foreL', 'handL', .035), ('foreR', 'handR', .035), ('legL', 'shinL', .065), ('legR', 'shinR', .065), ('shinL', 'footL', .045), ('shinR', 'footR', .045)]
def corpo(e, on):
    """anatomy of one actor in one shot: neck, wrists, elbows, hands that do not arrive, arms inside the body"""
    G, X, b = e['G'], e['X'], e['r'].b; k = b.height / 1.75; out = []; q = qr(qc(G[:, I['chest']]), qr(G[:, I['head']], V3(0, 0, 1))); y = np.degrees(np.arctan2(q[:, 0], q[:, 2])); p = np.degrees(np.arcsin(np.clip(q[:, 1], -1, 1))); up = qr(qc(G[:, I['chest']]), qr(G[:, I['head']], V3(0, 1, 0))); y, p = y[on], p[on]
    if np.abs(y).max() > 80: out.append(f'collo girato {np.abs(y).max():.0f}°')
    if np.abs(p).max() > 62: out.append(f'collo piegato {p[np.abs(p).argmax()]:.0f}°')
    rq = qm(qc(G[:, I['chest']]), G[:, I['head']]); v = 2 * np.arccos(np.clip(np.abs((rq[1:] * rq[:-1]).sum(-1)), 0, 1)) * FPS * (on[1:] & on[:-1])
    if len(v) and v.max() > 14: out.append(f'testa a scatto {np.degrees(v.max()):.0f}°/s')
    for S in 'LR':
        a, f, h = X[:, I['arm' + S]], X[:, I['fore' + S]], X[:, I['hand' + S]]; x = 1 if S == 'L' else -1; w = ang(h - f, qr(G[:, I['hand' + S]], V3(x, 0, 0)))[on]; g = 180 - ang(f - a, h - f)[on]
        if np.percentile(w, 90) > 82: out.append(f'polso {S} spezzato {np.percentile(w, 90):.0f}°')
        if g.min() < 22: out.append(f'gomito {S} chiuso {g.min():.0f}°')
        for A, B, r in CAPS[:2]:
            for u, t in ((h, .035), ((h + f) / 2, .03)): d = (r + t) * k - seg(u, u + 1e-4, X[:, I[A]], X[:, I[B]]); d = d[on]; (np.median(d) > .035 or np.percentile(d, 80) > .06) and out.append(f'braccio {S} dentro il busto {np.percentile(d, 80) * 100:.0f} cm')
        t_, s_ = nz(X[:, I['shin' + S]] - X[:, I['leg' + S]]), nz(X[:, I['foot' + S]] - X[:, I['shin' + S]]); fw = qr(G[:, I['leg' + S]], V3(0, 0, 1)); fw = nz(fw - t_ * (fw * t_).sum(1)[:, None]); hy = np.degrees(np.arcsin(np.clip((s_ * fw).sum(1), -1, 1)))[on]
        if np.percentile(hy, 90) > 18: out.append(f'ginocchio {S} al contrario {np.percentile(hy, 90):.0f}°')
        for A, B, C in (('leg', 'shin', 'foot'),): g = 180 - ang(X[:, I[B + S]] - X[:, I[A + S]], X[:, I[C + S]] - X[:, I[B + S]])[on]; g.min() < 24 and out.append(f'ginocchio {S} chiuso {g.min():.0f}°')
    for S, g, tg, kk, d in e.get('prese', ()):
        m = (kk[:len(d)] > .985)[e['cut']] & on if 'cut' in e else kk > .985; D = d[e['cut']] if 'cut' in e else d
        if m.any() and np.median(D[m]) > .035: out.append(f'mano {S} non arriva, mancano {np.median(D[m]) * 100:.0f} cm')
    return list(dict.fromkeys(out))
def scontri(ev, vis):
    """bodies that go through each other (what is meant to touch, touches: up to 3 cm)"""
    out = []; N = sorted(vis)
    for i, a in enumerate(N):
        for b in N[i + 1:]:
            A, B = ev[a]['X'], ev[b]['X']; on = vis[a] & vis[b]
            if on.sum() < 6 or np.linalg.norm(A[:, 0] - B[:, 0], axis=1)[on].min() > 1.6: continue
            ka, kb = ev[a]['r'].b.height / 1.75, ev[b]['r'].b.height / 1.75; w = 0, ''
            for p, q, r in CAPS:
                for u, v, t in CAPS:
                    d = np.percentile(((r * ka + t * kb) - seg(A[:, I[p]], A[:, I[q]], B[:, I[u]], B[:, I[v]]))[on], 75)
                    if d > w[0]: w = d, f'{q} di {a} in {v} di {b}'
            if w[0] > .045: out.append((a, [f'corpi che si attraversano {w[0] * 100:.0f} cm ({w[1]})']))
    return out
def visto(cam, X, m=1.04):
    """is this point (T x 3) inside the picture"""
    r = np.zeros(len(X), bool)
    for i in range(len(X)): R = look(cam[0][i], cam[1][i]); d = R @ (X[i] - cam[0][i]); t = np.tan(np.radians(float(cam[2][i])) / 2); r[i] = d[2] > .05 and abs(d[0] / d[2]) < t * m and abs(d[1] / d[2]) < t * m * 9 / 16
    return r
PRIMA = {}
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
        EV = {} # the same shot as it will be drawn: looks, hands sent to things
        try: EV = sc.evaluate(x['f0'], x['f1'])
        except Exception as e: print('attori', x['n'], repr(e)[:90])
        vis = {}
        for n, e in EV.items():
            if n in x.get('hide', ()): continue
            r = e['r']; o = np.array([bool(r.on(t)) for t in T]) & (visto(cam, e['X'][:, I['chest']], 1.5) | visto(cam, e['X'][:, I['head']], 1.1))
            if o.sum() < 6: continue
            vis[n] = o; e['cut'] = slice(20, 20 + N); b_ = corpo(e, o)
            if b_: out.append((x['n'], x['kind'], n, b_))
        out += [(x['n'], x['kind'], n, b_) for n, b_ in scontri(EV, vis)]
        for n, e in EV.items(): # who can be recognised here for the first time
            if n not in vis or n in PRIMA: continue
            H = e['X'][:, I['head']] + V3(0, .06, 0); d = np.asarray(cam[0], float) - H; L = np.linalg.norm(d, axis=1); px = .24 / L * 960 / np.tan(np.radians(np.asarray(cam[2], float)) / 2); f = ang(qr(e['G'][:, I['head']], V3(0, 0, 1)), d); m = vis[n] & visto(cam, H, .94) & (px > 72) & (f < 78)
            if m.sum() < 27: continue
            i = int(np.flatnonzero(m)[0]); j = int(np.flatnonzero(m)[-1]); R = look(cam[0][i], cam[1][i]); q = R @ (H[i] - cam[0][i]); PRIMA[n] = [x['n'], round(i / FPS, 2), round((j - i) / FPS, 2), 'dx' if q[0] / q[2] < 0 else 'sx']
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
        os.makedirs(f'{WORK}/s{int(n):02d}', exist_ok=True); json.dump(PRIMA, open(f'{WORK}/s{int(n):02d}/prima.json', 'w')); print('  prima apparizione:', ' '.join(f'{k}@{v[0]}+{v[1]}/{v[2]}{v[3]}' for k, v in PRIMA.items())); PRIMA.clear()
        U = {} # the same fault in the same shot is told once
        for a, k, w, b in R:
            for f in b: U.setdefault((a, k, f.split()[0], '' if f.split()[0] in ('sospeso', 'piede', 'sotto') else w), []).append((w, f))
        R = [(a, k, L[0][0] if len({w for w, _ in L}) == 1 else f'{len({w for w, _ in L})} persone', list(dict.fromkeys(f for _, f in L))[:3]) for (a, k, _, _), L in U.items()]
        for a, k, w, b in R: print(f'  {a:3d} {k:4s} {w:10s} ' + ' · '.join(b))
