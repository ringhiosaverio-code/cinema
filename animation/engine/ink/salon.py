"""Hairdressing: every head of the series is styled here."""
from scipy.spatial import cKDTree
import numpy as np
from .core import *; from .body import BN, NB; from .rig import *; from .hair import *; from .face import MAP, FT_, ISHEAD, HAIRM, BEARD, hairline, ss
from .hair import nz
def hairmat(c, hi=None, halo=.9, strands=.75, sharp=5., **k):
    c = hexc(c); hi = hexc(hi) if hi else tuple(min(1, x * 1.55 + .10) for x in c); return mat('hair', c, hi, p=(.93, .085, 2.5, halo, 1.6, 90., strands, .28), black=k.pop('black', .02), **k)
def _nn(a): return cKDTree(a.X[ISHEAD > .2]), MAP[ISHEAD > .2]
def field_of(a, f):
    """a direction given on the neutral map, carried to this head"""
    t, mp = _nn(a)
    def g(p, s): _, k = t.query(p); return nz(f(mp[k], s))
    return g
# ways of combing: map position (mm) -> direction
def back(up=.35, side=0.):
    def f(m, s): x, y, z = m.T; o = np.stack([np.sign(x) * side + x * .002, np.where(z > 30, up, 0) - ss(20, -70, z) * 1.2 - ss(60, 20, y) * .45, -np.ones(len(x)) * (1 - .75 * ss(-40, -85, z))], 1); return o
    return f
def crown(c=(6, 142, -34), down=.5):
    c = np.array(c, float)
    def f(m, s): d = m - c; d = nz(d); d[:, 1] -= down; return d
    return f
def part_at(x0=24, sweep=.35, back_=.3):
    def f(m, s): x, y, z = m.T; sd = np.where(x > x0, 1., -1.); top = ss(70, 125, y); return np.stack([sd * (1. * top + .12), -.15 - 1.05 * (1 - top), -np.full(len(x), back_) - .5 * (1 - top) * (z < 40) + sweep * top * (z > 40) * 0], 1)
    return f
def fall(x0=0., front=1.):
    """long hair, parted at x0: aside and back at the front, then straight down"""
    def f(m, s): x, y, z = m.T; sd = np.where(x > x0, 1., -1.); top = ss(62, 122, y); fr = ss(12, 52, z) * front; thr = ss(-42, -72, y) * ss(-14, 26, z); return np.stack([sd * (.85 * top + 1.15 * fr * (1 - .5 * top)) * ss(80, 58, np.abs(x)) + np.sign(x) * 1.5 * thr, -.22 - 1.25 * (1 - top) * (1 - .55 * fr), -.30 - .55 * fr - .25 * top], 1)
    return f
def down(fwd=0.):
    def f(m, s): x, y, z = m.T; return np.stack([x * .004, -np.ones(len(x)), np.full(len(x), fwd) + z * .001], 1)
    return f
def toward(q, k=1.):
    q = np.array(q, float)
    def f(m, s): d = nz(q - m); d[:, 1] += 0; return d
    return f

def locks(a, comb, n=260, L=.05, w=.0075, th=.42, mask=None, lift=.45, height=.012, grav=.05, curl=0., freq=2, seg=7, sides=6, col=None, hi=None, cling=.6, tip=1.6, gap=.75, jitter=.25, seed=0, wander=.12, bone='head', oid=1, soft=.55, m=None, back_bone=None, wfun=None, hfun=None, reach=None, **mk):
    """cover part of the head. L, w, height may be functions of the map position"""
    if mask is not None and not np.any(np.asarray(mask) > 0): return
    rng = np.random.default_rng(a.seed * 100 + seed); W = np.where((np.hypot(MAP[:, 0], MAP[:, 2] - 5) < 38) & (MAP[:, 1] < 25) & (MAP[:, 1] > -72) & (ISHEAD > .1), -9, HAIRM if mask is None else mask); P_, N, t, B = seeds(a.X, a.hatN, FT_, W, n, rng, gap); mp = (MAP[t] * B[:, :, None]).sum(1); g = lambda v: np.array([v(q) for q in mp]) if callable(v) else np.full(len(P_), float(v)); r = 1 + rng.uniform(-jitter, jitter, len(P_)); LL = g(L) * r; hh = g(height) * (1 + rng.uniform(-.35, .35, len(P_)))
    reach = (.118 * a.b.height / 1.75 if back_bone == 'spine01' and grav > .5 else None) if reach is None else reach; C, O = grow(P_, N, field_of(a, comb), LL, a.surf, seg, lift, cling, hh, grav, curl, freq, rng, wander, reach=reach); C = surfaced(a, C) if back_bone else C; ms = tubes(C, O, g(w) * (1 + rng.uniform(-.25, .3, len(P_))), th, sides, tip, rid=rng.random(len(P_)), soft=soft); mt = m if m is not None else hairmat(col or a.hairc, hi, **mk); bi = np.full((len(ms.P), 2), BN[bone], 'i4'); bw = np.zeros((len(ms.P), 2), 'f4'); bw[:, 0] = 1
    if back_bone: # long hair leans on the neck and shoulders
        y = ms.P[:, 1] - a.b.h[BN['head'], 1]; k = ss(-.02, -.20, y) * .85; bi[:, 1] = BN[back_bone]; bw[:, 0] = 1 - k; bw[:, 1] = k
    a.parts.append((Part_(ms, bi, bw), mt, oid, dict(ciocche=(len(C), C.shape[1], sides)) if back_bone else {})); return ms
def surfaced(a, C):
    """a lock that would sink into the shoulder ends there, and does not come out again at the throat"""
    d, i = cKDTree(a.X).query(C); bad = (((C - a.X[i]) * a.N[i]).sum(2) < -.0035) & (d < .06); bad[:, :3] = False; n, k = bad.shape; hit = bad.any(1); last = np.where(hit, np.argmax(bad, 1) - .4, k - 1); x = np.linspace(0, 1, k)[None] * last[:, None]; i0 = np.minimum(x.astype(int), k - 2); f = (x - i0)[..., None]; r = np.arange(n)[:, None]; return C[r, i0] * (1 - f) + C[r, i0 + 1] * f
def Part_(m, bi, bw): from .body import Part; return Part(m, bi, bw)

# ---- the cuts
def short(comb=None, L=.045, n=300, w=.0072, height=.013, **k):
    def f(a): locks(a, comb or back(.55), n, L, w, height=height, **k)
    return f
def beard(L=.012, n=260, w=.0036, dens=1., mask=None, fwd=.5, col=None, moust=True, **k):
    def f(a):
        M_ = BEARD if mask is None else mask; long = lambda q: L * (1 + .9 * ss(-45, -66, q[1]) * ss(40, 8, abs(q[0])))
        locks(a, down(fwd), int(n * dens), long, w, mask=np.where(M_ > 1.2, M_, -9), lift=.55, height=L * .55, grav=.3, cling=.2, seg=4, sides=5, seed=5, col=col, wander=.3, gap=.7, **k)
        if moust: ms = np.where((np.abs(MAP[:, 0]) < 27) & (MAP[:, 2] > 60), np.minimum(MAP[:, 1] + 27.5 - np.abs(MAP[:, 0]) * .12 + 0, -10.5 - np.abs(MAP[:, 0]) * .28 - MAP[:, 1]), -9); locks(a, lambda m, s: np.stack([np.sign(m[:, 0]) * (.35 + np.abs(m[:, 0]) * .03), -np.ones(len(m)), np.full(len(m), .3)], 1), int(n * .3), L * .95, w, mask=ms, lift=.4, height=L * .4, grav=.2, cling=.2, seg=4, sides=5, seed=6, col=col, wander=.2, gap=.7, **k)
    return f
def several(*fs):
    def f(a):
        for g in fs: g(a)
    return f
