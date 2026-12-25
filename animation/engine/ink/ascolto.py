"""What a scene sounds like, read off the bodies: when a sole meets the ground, how quick the sleeves are, where in the frame a voice comes from."""
import numpy as np
from .stage import *; from .film import aim, FPS
CLOTH = ('handL', 'handR', 'foreL', 'foreR', 'shinL', 'shinR', 'chest')
def lens(cam):
    """(point per frame) -> place across the frame (-1 left, 1 right) and distance"""
    eye, at, fov, roll, sh = cam; f = nz(np.asarray(at, float) - eye); r = nz(np.cross(f, [0, 1., 0])); t = np.tan(np.radians(np.asarray(fov, float)) / 2); sx = np.asarray(sh, float).reshape(len(f), -1)[:, 0]
    def fn(P_): v = np.asarray(P_, float) - eye; z = (v * f).sum(1); d = np.linalg.norm(v, axis=1); return np.where(z > .1, (v * r).sum(1) / np.maximum(z, .1) / t + 2 * sx, np.sign((v * r).sum(1)) * 1.6), d
    return fn
def volti(sc, x, ev, cam):
    """whose face can be read, from when to when, where on the page and how big: the names at the bottom are put by this"""
    from .film import bone
    eye, at, fov, roll, sh = cam; eye = np.asarray(eye, float); f = nz(np.asarray(at, float) - eye); r = nz(np.cross(f, [0, 1., 0])); u = np.cross(r, f); t = np.tan(np.radians(np.asarray(fov, float)) / 2); i = np.arange(0, x['f1'] - x['f0'], 3); hide = x.get('hide') or (); out = []
    for n, e in ev.items():
        if n in hide: continue
        k = e['r'].b.height / 1.75; h = e['X'][i][:, I['head']] + [0, .07 * k, 0]; v = h - eye[i]; z = (v * f[i]).sum(1); w = np.maximum(z, .1) * t[i]; X, Y = (v * r[i]).sum(1) / w, (v * u[i]).sum(1) / w * 16 / 9; s = .25 * k / w * 8 / 9; g = np.array([nz(np.asarray(bone(e, int(j), 'head'))[:3, 2]) for j in i]); q = -(g * nz(v)).sum(1); on = np.array([e['r'].on((x['f0'] + j) / FPS) for j in i])
        ok = on & (z > .2) & (np.abs(X) < .82) & (np.abs(Y) < .86) & (q > .22) & (s > .085); j = 0
        while j < len(i):
            if not ok[j]: j += 1; continue
            m = j
            while m + 1 < len(i) and ok[m + 1]: m += 1
            if m - j > 5: out.append([n, x['f0'] + int(i[j]), x['f0'] + int(i[m]), round(float(X[j:m + 1].mean()), 2), round(float(s[j:m + 1].mean()), 3)])
            j = m + 1
    return out
def listen(sc, x):
    """steps, cloth and voices of one shot"""
    ev = sc.evaluate(x['f0'], x['f1']); cam = aim(sc, x, ev); at = lens(cam); N = x['f1'] - x['f0']; steps, cloth, place = [], [], {}; floor = getattr(sc, 'suolo', None) or getattr(sc.stage, 'suolo', 'pietra'); fl = getattr(sc.stage, 'floor', None)
    for n, e in ev.items():
        r = e['r']; X = e['X']; on = np.array([r.on((x['f0'] + i) / FPS) for i in range(N)])
        if not on.any(): continue
        c, d = at(X[:, I['chest']]); i = np.arange(0, N, 2); Y = X[i]; k = r.b.height / 1.75
        for l in sc.lines:
            a, b = max(0, int(l['t0'] * FPS) - x['f0']), min(N, int(l['t1'] * FPS) - x['f0'])
            if l['who'] == n and not l['off'] and not l.get('mute') and b > a: place.setdefault(l['id'], []).append((b - a, float(np.clip(c[a:b].mean(), -1.6, 1.6)), float(d[a:b].mean())))
        if len(i) < 3 or d.min() > 24 or getattr(r, 'zitto', False): continue
        for S in 'LR':
            f, t = Y[:, I[f'foot{S}']], Y[:, I[f'toe{S}']]; g = np.array([fl(*p[[0, 2]]) if fl else 0. for p in t]); base = getattr(r, 'suola', None); g = g if base is None else np.full(len(g), base); h = np.minimum(t[:, 1] - .03 * k, f[:, 1] - .085 * k) - g; v = np.linalg.norm(np.diff(f, axis=0), axis=1) * 12; v = np.r_[v[:1], v]; last = -9
            for j in range(1, len(i)):
                q = v[max(0, j - 3):j].max()
                if v[j] < max(.30, q * .38) and q > .75 and h[j] < .075 and j - last > 2 and on[i[j]]: last = j; m = i[j]; steps.append(dict(t=(x['f0'] + float(m)) / FPS, who=n, pan=float(np.clip(c[m], -1.5, 1.5)), dist=float(d[m]), force=float(np.clip(q / 2.8 * k ** 1.5, .15, 1.5)), floor=floor(f[j]) if callable(floor) else floor))
        if d.min() < 9 and np.abs(c).min() < 1.25:
            v = np.mean([np.linalg.norm(np.diff(Y[:, I[j]], axis=0), axis=1) * 12 for j in CLOTH], 0); v = np.clip((np.r_[v[:1], v] - .3) / 2.4, 0, 1) * on[i]
            if v.max() > .07: cloth.append(dict(t=x['f0'] / FPS, dt=1 / 12, v=[round(float(a), 3) for a in v], pan=float(np.clip(c.mean(), -1.2, 1.2)), dist=float(np.median(d)), who=n))
    return dict(steps=steps, cloth=cloth, place=place, volti=volti(sc, x, ev, cam))
def score_sheet(sc, parts):
    """everything the sound department needs to know about a scene"""
    P_ = {}; [P_.setdefault(k, []).extend(v) for p in parts for k, v in p['place'].items()]; place = {k: [float(np.average([a[1] for a in v], weights=[a[0] for a in v])), float(np.average([a[2] for a in v], weights=[a[0] for a in v]))] for k, v in P_.items()}; S = sc.times(); ch = getattr(sc, 'cheers', None); ch = ch if ch is None or callable(ch) else (lambda L: lambda t: float(np.interp(t, *zip(*L))))(sorted(ch)); num = lambda m: {k: v for k, v in (m or {}).items() if not callable(v)}
    st = sorted((s for p in parts for s in p['steps']), key=lambda s: s['t']); keep = []
    for s in st: # nobody puts the same foot down twice because of a cut
        if not any(q['who'] == s['who'] and s['t'] - q['t'] < .17 for q in keep[-12:]): keep.append(s)
    cues = [c for c in sc.cues]; return dict(dur=sc.t, shots=[(x['n'], x['f0'], x['f1']) for x in S], lines=[{k: l.get(k) for k in ('id', 'who', 't0', 't1', 'off', 'gain', 'text', 'mute')} for l in sc.lines], cues=cues, beds=sc.beds, music=[{**m, 'marks': num(m.get('marks'))} for m in sc.music], marks=num(sc.marks), rooms=getattr(sc, 'rooms', None) or [(0., getattr(sc.stage, 'sala', 'strada'))], cheers=[round(float(ch(t)), 3) for t in np.arange(0, sc.t + .1, .1)] if ch else None, steps=keep, cloth=[c for p in parts for c in p['cloth']], place=place, volti=sorted((v for p in parts for v in p.get('volti', [])), key=lambda v: v[1]))
