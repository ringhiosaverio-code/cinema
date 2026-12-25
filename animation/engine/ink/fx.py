"""Things without a body: dust, smoke, fire, curtains of light, snow, sparks, chains of light."""
import numpy as np
from .core import *; from .hair import nz
def st_(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def cards(C, P_, W, H=None, mt=None, seed=0., alpha=1., base=False, roll=0., bright=None):
    """camera-facing cards, far ones first. base: the card stands on its point, v runs 0..1"""
    P_ = np.atleast_2d(np.asarray(P_, float)); n = len(P_)
    if n == 0: return
    b = lambda a: np.broadcast_to(np.asarray(a, float), n).copy(); W = b(W); H = W.copy() if H is None else b(H); seed = b(seed) + (np.arange(n) * .137 if np.ndim(seed) == 0 else 0); alpha = b(alpha); roll = b(roll); R = C.pg.Rc; d = (P_ - C.pg.eye) @ R[2]; o = np.argsort(-d); o = o[(d[o] > .05) & (alpha[o] > .004)]
    if not len(o): return
    P_, W, H, seed, alpha, roll = P_[o], W[o], H[o], seed[o], alpha[o], roll[o]; n = len(o); X, Y = np.tile(R[0], (n, 1)), np.tile(R[1], (n, 1))
    if base: Y = np.tile([0., 1, 0], (n, 1)); X = np.tile(nz(R[0] * [1, 0, 1]), (n, 1))
    c, s = np.cos(roll)[:, None], np.sin(roll)[:, None]; X, Y = c * X + s * Y, c * Y - s * X; V = []; A = np.zeros((n, 4, 8), 'f4'); A[:, :, 2] = seed[:, None]; A[:, :, 3] = alpha[:, None]; A[:, :, 4:7] = 1 if bright is None else np.asarray(bright)[o][:, None] if np.ndim(bright) == 2 else np.asarray(bright)
    for k, (u, v) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))): V.append(P_ + X * (W * u)[:, None] + Y * ((H * (v + 1)) if base else (H * v))[:, None]); A[:, k, 0] = u; A[:, k, 1] = (v + 1) / 2 if base else v
    V = np.stack(V, 1).reshape(-1, 3); i = np.arange(n)[:, None] * 4; T = np.concatenate([i + [0, 1, 2], i + [0, 2, 3]], 1).reshape(-1, 3); C.pg.draw(Mesh(V, T, np.tile(-R[2], (len(V), 1)), None, A.reshape(-1, 8)), mt, flags=8)
def SMOKE(t, c0='#f2dcb8', c1='#c99a72', c2='#5a3428', a=.8, e=.03, ink=.55, l=(.6, .7), soft=.3): return mat('smoke', c0, c1, c2, p=(e, l[0], l[1], ink), alpha=a, time=t, soft=soft)
def FLAME(t, sp=1.5, ink=.8, g=.9, c0='#fffbe0', c1='#ffd24a', c2='#ff8a1e', c3='#c83210', a=1.): return mat('flame', c0, c1, c2, c3, p=(sp, ink, g), alpha=a, time=t)
def GLOW(c0='#ffe0a0', c1='#ff9a3c', a=.6, g=.6): return mat('glow', c0, c1, p=(g,), alpha=a)
def ENERGY(t, c0='#f0ffe0', c1='#3fe06a', n=5., sp=1.2, a=1., g=1.): return mat('energy', c0, c1, p=(n, sp, 8., g), alpha=a, time=t)
def dust(C, t0, p, size=1., n=9, spread=1.4, dur=1.6, seed=0, up=.8, col=None, a=.85, flat_=.35, dirn=None):
    """a burst: puffs that jump out of the ground and thin away"""
    t = C.tt - t0; col = (col,) if isinstance(col, str) else col
    if t < 0 or t > dur: return
    q = np.random.default_rng(seed + int(t0 * 97)); an = q.uniform(0, 2 * np.pi, n); r = q.uniform(.25, 1, n) ** .6; k = 1 - (1 - min(1, t / dur)) ** 3; d = np.stack([np.cos(an) * r, up * q.uniform(.2, 1, n), np.sin(an) * r], 1)
    if dirn is not None: d = d * .6 + np.asarray(dirn, float) * q.uniform(.4, 1.3, (n, 1))
    P_ = np.asarray(p, float) + d * spread * size * k; s = size * q.uniform(.35, .8, n) * (.35 + .95 * k); cards(C, P_, s, s * .8, SMOKE(C.tt * .6, *(col or ()), a=a), seed=q.uniform(0, 9, n), alpha=(1 - (t / dur) ** 2) * q.uniform(.7, 1, n), roll=q.uniform(-.5, .5, n))
def grit(C, t0, p, n=26, v=5., dur=.9, seed=0, col='#d9a868', w=.012, up=1., dirn=None, g=9.8):
    """splinters and sand thrown by a blow: short strokes that fall"""
    t = C.tt - t0
    if t < 0 or t > dur: return
    q = np.random.default_rng(seed + int(t0 * 89)); d = nz(q.normal(0, 1, (n, 3))); d[:, 1] = np.abs(d[:, 1]) * up; d = d * v * q.uniform(.3, 1, (n, 1)); d = d if dirn is None else d * .5 + np.asarray(dirn, float) * v * q.uniform(.3, 1, (n, 1)); p = np.asarray(p, float)
    for i in range(n): a, b = (p + d[i] * s - np.array([0, .5 * g * s * s, 0]) for s in (t, max(0, t - .045))); b[1] = max(b[1], .01); a[1] = max(a[1], .01); C.pg.stroke(np.stack([b, a]), w * q.uniform(.5, 1.4) * np.array([.3, 1]), col)
def speed(C, n=40, seed=0, col='#140f16', w=1.6, r0=.55, k=1., c=(.5, .5)):
    """speed lines drawn on the page itself, towards a point of it (page coordinates 0..1)"""
    pg = C.pg; q = np.random.default_rng(seed + int(C.tt * 12)); z = .4
    for i in range(n):
        a = q.uniform(0, 2 * np.pi); r1 = q.uniform(.85, 1.2); r = r0 * q.uniform(.85, 1.35); f = lambda R_: np.array([(c[0] - .5 + np.cos(a) * R_ * .62), (c[1] - .5 + np.sin(a) * R_ * .62 * 9 / 16 * 1.4)])
        a_, b_ = f(r1), f(r); P_ = [pg.eye + pg.Rc[2] * z + (pg.Rc[0] * s_[0] * pg.W + pg.Rc[1] * s_[1] * pg.W) / pg.f * z for s_ in (a_, b_)]; pg.stroke(np.stack(P_), np.array([-w * q.uniform(.6, 2.2), -.2]) * k, col, bias=1.)
def snow(C, box, n=400, seed=0, w=.012, v=.9, wind=(0, 0, 0), col='#f4f7ff', sway=.3, near=.25):
    """flakes in a box (x0, x1, y0, y1, z0, z1) that wraps round"""
    q = np.random.default_rng(seed); b = np.asarray(box, float).reshape(3, 2); u = q.uniform(0, 1, (n, 3)); t = C.t; sz = b[:, 1] - b[:, 0]; d = np.array([wind[0], -v, wind[2]]) * t; p = b[:, 0] + np.mod(u * sz + d * q.uniform(.7, 1.2, (n, 1)) + np.stack([np.sin(t * q.uniform(.6, 1.4, n) + u[:, 0] * 9), 0 * u[:, 0], np.cos(t * q.uniform(.6, 1.4, n) + u[:, 1] * 9)], 1) * sway, sz); e = nz(np.array([wind[0], -v, wind[2]])) * .03
    dd = (p - C.pg.eye) @ C.pg.Rc[2]; X = C.pg.Rc[0]; Y = C.pg.Rc[1]; m = dd > near; p = p[m]; r = w * q.uniform(.5, 1.3, n)[m]
    if not len(p): return
    a = np.array([0, 60, 120, 180, 240, 300]) * np.pi / 180; V = (p[:, None] + (X[None, None] * np.cos(a)[None, :, None] + Y[None, None] * np.sin(a)[None, :, None]) * r[:, None, None]).reshape(-1, 3); i = np.arange(len(p))[:, None] * 6; T = np.concatenate([i + [0, 1, 2], i + [0, 2, 3], i + [0, 3, 4], i + [0, 4, 5]], 1).reshape(-1, 3); C.pg.draw(Mesh(V, T), mat('light', col, line=0), flags=2 | 32)
def curtain(C, path, h, mt, seed=0.):
    """a vertical curtain along a path of points (n x 3)"""
    p = np.asarray(path, float); n = len(p); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; V = np.concatenate([p, p + np.array([0, 1, 0]) * np.broadcast_to(h, n)[:, None]]); A = np.zeros((2 * n, 8), 'f4'); A[:, 0] = np.r_[s, s] + seed; A[:n, 1] = 0; A[n:, 1] = 1; A[:, 2] = seed; A[:, 3] = 1; A[:, 4:7] = 1; i = np.arange(n - 1); C.pg.draw(Mesh(V, np.concatenate([np.c_[i, i + 1, i + n + 1], np.c_[i, i + n + 1, i + n]]), None, None, A), mt, flags=8)
def CURTAIN(t, c0='#0b7a3c', c1='#35e07a', c2='#eafff0', a=.9, k=.35): return mat('curtain', c0, c1, c2, p=(k,), alpha=a, time=t)
def links(p, l=.16):
    """transforms of the links of a chain laid along a line of points"""
    p = np.asarray(p, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(2, int(s[-1] / l)); u = (np.arange(n) + .5) * s[-1] / n; q = np.stack([np.interp(u, s, p[:, k]) for k in range(3)], 1); a = np.stack([np.interp(np.clip(u + .02, 0, s[-1]), s, p[:, k]) - np.interp(np.clip(u - .02, 0, s[-1]), s, p[:, k]) for k in range(3)], 1); z = nz(a); x = np.cross([.13, 1., .21], z); x = nz(x); y = np.cross(z, x); o = np.arange(n) % 2 == 1; x2 = np.where(o[:, None], y, x); y2 = np.where(o[:, None], -x, y); M = np.zeros((n, 3, 4)); M[:, :, 0] = x2; M[:, :, 1] = y2; M[:, :, 2] = z; M[:, :, 3] = q; return M
def link(l=.16, r=.018, w=.045):
    """one link: a long ring, z along the chain"""
    a = np.linspace(0, 2 * np.pi, 11)[:-1]; c = np.stack([np.cos(a) * w, 0 * a, np.sin(a) * w + np.sign(np.sin(a)) * (l * .62 - w)], 1); from .build import rope; return rope(np.vstack([c, c[:2]]), r, 5)
def hang(a, b, L_, floor=None, n=40):
    """a chain of length L_ between two points: it sags, and lies on the floor if it must"""
    a, b = np.asarray(a, float), np.asarray(b, float); d = np.linalg.norm(b - a); t = np.linspace(0, 1, n)[:, None]; sg = np.sqrt(max(0., 3 / 8 * d * (L_ - d))) if L_ > d else 0.; p = a * (1 - t) + b * t; p[:, 1] -= (4 * sg * t * (1 - t))[:, 0]
    if floor is not None and p[:, 1].min() < floor: m = p[:, 1] < floor; k = np.cumsum(m) * 1.; p[:, 1] = np.maximum(p[:, 1], floor); p[m, 2] += np.sin(k[m] * .9) * min(1.4, sg * .35) * np.sin(np.linspace(0, np.pi, m.sum()))
    return p
