"""Crowds: real people of the cast, dressed and posed, boiled down to a few hundred triangles and printed by the thousand."""
import numpy as np, os, hashlib, tempfile
from .core import *; from .rig import *; from .moves import *; from .cloth import layers; from .hair import nz
from .build import X4, RY, flat, box
CACHE = os.environ.get('INK_CACHE', os.path.join(tempfile.gettempdir(), 'inchiostro', 'cache'))
class Rec:
    """a page that only takes notes: every mesh with the colour of its material"""
    def __init__(s): s.eye = np.array([0, 1.5, 3.]); s.f = 1500.; s.W = 1920; s.M = []; s.oid = 0
    def newid(s): s.oid += 1; return s.oid
    def stroke(s, *a, **k): pass
    def draw(s, m, mt, oid=None, flags=0, xf=None, tint=None, tex=None):
        if flags & (4 | 8): return
        C = np.stack([q[4:7] if q[0] != 2 else q[7:10] for q in (mt if isinstance(mt, (list, tuple)) else [mt])]); m = m if xf is None else m.xf(np.asarray(xf, float).reshape(-1, 4)[:3] if np.asarray(xf).shape != (4, 4) else xf); vc = m.A[:, 4:7].copy(); m1 = mt[0] if isinstance(mt, (list, tuple)) else mt
        if m1[0] == 18: vc = np.where(vc[:, 1:2] > 0, m1[10:13], np.where(vc[:, :1] > 0, m1[7:10], m1[4:7])) / np.maximum(C[0], 1e-3) # a painted suit keeps distances there, not colours
        s.M.append((m.P.copy(), m.T.copy(), np.asarray(m.G, int).copy(), vc, C))
def cluster(P_, T, C, cell):
    """vertices that share a small cube become one"""
    k = np.floor(P_ / cell).astype(np.int64); key = (k[:, 0] + 4096) * 67108864 + (k[:, 1] + 4096) * 8192 + (k[:, 2] + 4096); u, inv = np.unique(key, return_inverse=True); n = np.bincount(inv).astype(float); q = np.stack([np.bincount(inv, P_[:, i]) / n for i in range(3)], 1); c = np.stack([np.bincount(inv, C[:, i]) / n for i in range(3)], 1); t = inv[T]; ok = (t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2]); t = t[ok]; s = np.sort(t, 1); _, i = np.unique(s[:, 0].astype(np.int64) * len(q) * len(q) + s[:, 1].astype(np.int64) * len(q) + s[:, 2], return_index=True); return q, t[i], c
def mesh(P_, T, C): m = Mesh(P_, T); m.A[:, 4:7] = C; return m
def bake(name, poses, arms=None, cells=(.034, .075), cloth=True):
    """poses: [(q, p)]. -> [[mesh per pose] per size]"""
    from .cast import cast
    from .stage import armpose
    h = hashlib.md5(repr((name, [np.round(np.r_[q.ravel(), p], 3).tolist() for q, p in poses], arms, cells, 8 if name.startswith('helios') else 10 if name.startswith('legionario') else 7)).encode()).hexdigest()[:16]; f = os.path.join(CACHE, f'{name.replace("/", "_")}_{h}.npz')
    if os.path.exists(f): z = np.load(f); return [[mesh(z[f'P{c}_{i}'], z[f'T{c}_{i}'], z[f'C{c}_{i}']) for i in range(len(poses))] for c in range(len(cells))]
    a = cast(name); b = a.b; Q = np.stack([q for q, _ in poses]); Pp = np.stack([p for _, p in poses])
    if arms:
        for j, v in armpose(b, arms).items(): Q[:, j] = v
    G, X = fk(Q, Pp, b.off); Pp = Pp.copy(); Pp[:, 1] -= X[:, [I['footL'], I['footR'], I['toeL'], I['toeR']], 1].min(1) - b.ankle * .5 if arms != 'seduto' else 0; pl = a.plan(Q, Pp); out = [[] for _ in cells]; sh = getattr(a, 'sheets', None); Xs = layers(sh, [s.run(b, pl['M'], warm=20)[-len(Q):] for s in sh]) if sh and cloth else []
    for i in range(len(Q)):
        r = Rec(); a.ink(r, pl, i, oid=1); [s.draw(r, X_[i], 1) for s, X_ in zip(sh or [], Xs)]; o = np.cumsum([0] + [len(m[0]) for m in r.M]); P_ = np.concatenate([m[0] for m in r.M]).astype(float); T = np.concatenate([m[1] + o[k] for k, m in enumerate(r.M)]); tc = np.concatenate([m[4][np.minimum(m[2], len(m[4]) - 1)] for m in r.M]); vc = np.concatenate([m[3] for m in r.M]); acc = np.zeros((len(P_), 3)); cnt = np.zeros(len(P_)); [(np.add.at(acc, T[:, k], tc), np.add.at(cnt, T[:, k], 1)) for k in range(3)]; C = acc / np.maximum(1, cnt)[:, None] * vc; used = cnt > 0; mp = np.cumsum(used) - 1; P_, C, T = P_[used], C[used], mp[T]
        for k, c in enumerate(cells): out[k].append(cluster(P_, T, C, c))
    os.makedirs(CACHE, exist_ok=True); tmp = f'{f[:-4]}.{os.getpid()}.npz'; np.savez_compressed(tmp, **{f'{n}{c}_{i}': np.asarray(v, 'f4' if n != 'T' else 'i4') for c in range(len(cells)) for i in range(len(Q)) for n, v in zip('PTC', out[c][i])}); os.replace(tmp, f); return [[mesh(*m) for m in L_] for L_ in out]
def cycle_poses(gait, b, n=12):
    c = clip(gait); f = np.linspace(0, c.n, n, endpoint=False); q, p = c.at(np.minimum(f, c.n - 1)); return [(q[i].copy(), np.array([p[i, 0] * b.leg, p[i, 1] * b.leg + b.ankle * .4, p[i, 2] * b.leg * 0])) for i in range(n)]
def clip_poses(name, b, n=8, a=0, e=1.):
    c = clip(name); f = np.linspace(c.n * a, (c.n - 1) * e, n); q, p = c.at(f); R = qy(-float(np.median(yaw_of(c.q[:, 0])))); q = q.copy(); q[:, 0] = qm(R, q[:, 0]); return [(q[i], np.array([0, p[i, 1] * b.leg + b.ankle * .4, 0])) for i in range(n)]
def _one(a): Crowd([a[0]], **a[1]); return a[0]
def prebake(jobs, k=4):
    """[(name, Crowd arguments)]: every person drawn once, several at a time, before anybody needs them"""
    import multiprocessing as mp
    if len(jobs) < 3: return [_one(j) for j in jobs]
    with mp.get_context('fork').Pool(min(k, len(jobs))) as p: return p.map(_one, jobs, chunksize=1)
class Crowd:
    """types x drawings; every instance has a place, a heading, a type, a phase"""
    WHITE = None
    def __init__(s, names, gait=None, do=None, n=12, arms=None, cells=(.034, .075), a=0, e=1.):
        from .cast import cast
        s.names = names; s.walk = gait; s.n = n; s.M = []; s.leg = []
        for i, nm in enumerate(names): b = cast(nm).b; ps = cycle_poses(gait, b, n) if gait else clip_poses(do if isinstance(do, str) else do[i % len(do)], b, n, a, e); s.M.append(bake(nm, ps, arms if not isinstance(arms, (list, tuple)) else arms[i % len(arms)], cells)); s.leg.append(b.leg)
        s.mt = [mat('flat', '#ffffff', line=.9, rim=.7), mat('flat', '#ffffff', line=.55, rim=.5)]
        if gait: from .stage import library_d; s.step = library_d(gait); s.fps = clip(gait).n / 24.
    def place(s, X, yaw, kind=None, phase=None, speed=1., scale=None, seed=0): q = np.random.default_rng(seed); n = len(X); s.X = np.asarray(X, float); s.yaw = np.broadcast_to(np.asarray(yaw, float), n).copy(); s.kind = q.integers(0, len(s.names), n) if kind is None else np.asarray(kind); s.phase = q.uniform(0, 1, n) if phase is None else np.broadcast_to(phase, n); s.speed = np.broadcast_to(speed, n) * q.uniform(.93, 1.07, n); s.scale = q.uniform(.95, 1.05, n) if scale is None else np.broadcast_to(scale, n); c = q.uniform(.86, 1.08, (n, 1)) * q.uniform(.94, 1.04, (n, 3)); s.tint = np.c_[c, np.zeros(n)]; return s
    def draw(s, C, X=None, yaw=None, near=16., far=1e9, rate=None, t=None, keep=None, mt=None):
        """walkers go on along their heading; rate: cycles per second for the ones who stay"""
        t = C.tt if t is None else t; X = s.X if X is None else X; yaw = s.yaw if yaw is None else yaw; n = len(X); d = np.linalg.norm(X - C.eye, axis=1); ph = np.mod(s.phase + (t * s.speed / s.fps if s.walk and rate is None else t * (rate or 0) * s.speed), 1.); ph = ph if s.walk else 1 - np.abs(2 * ph - 1); k = np.minimum(s.n - 1, (ph * (s.n if s.walk else s.n - .01)).astype(int)); ok = d < far; ok &= ((X - C.eye) @ C.pg.Rc[2] > -3) if keep is None else keep; a = np.radians(yaw); c_, s_ = np.cos(a) * s.scale, np.sin(a) * s.scale; M = np.zeros((n, 3, 4), 'f4'); M[:, 0, 0] = c_; M[:, 0, 2] = s_; M[:, 1, 1] = s.scale; M[:, 2, 0] = -s_; M[:, 2, 2] = c_; M[:, :, 3] = X; lod = sum((d > q_).astype(int) for q_ in (near if isinstance(near, tuple) else (near,)))
        for l in range(len(s.M[0])):
            for j in range(len(s.names)):
                m0 = ok & (lod == l) & (s.kind == j)
                if not m0.any(): continue
                for f in np.unique(k[m0]): m = m0 & (k == f); C.pg.many(s.M[j][l][f], (mt or s.mt)[min(l, 1)], M[m], s.tint[m])
def blob():
    """someone far away: a head and shoulders"""
    m = [flat([(-.20, 0, -.13), (.20, 0, -.13), (.20, 0, .15), (-.20, 0, .15), (-.19, .46, -.08), (.19, .46, -.08), (.17, .46, .08), (-.17, .46, .08)], [(3, 2, 6, 7), (1, 0, 4, 5), (2, 1, 5, 6), (0, 3, 7, 4), (4, 7, 6, 5)])]; h = [(0, .50, .10), (.085, .60, 0), (0, .60, .10), (-.085, .60, 0), (0, .60, -.10), (0, .74, 0), (0, .47, 0)]; m.append(flat(h, [(6, 1, 2), (6, 2, 3), (6, 3, 4), (6, 4, 1), (5, 2, 1), (5, 3, 2), (5, 4, 3), (5, 1, 4)], g=1)); from .core import join; return join(m)
