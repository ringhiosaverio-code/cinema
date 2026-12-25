"""The sewing room of the heroes: tight suits in several colours, masks, lenses that squint, emblems, wings, blades."""
import numpy as np
from scipy.spatial import cKDTree
from .core import *; from .body import *; from .rig import *; from .hair import nz
from .face import MAP, SKQ, SKV, SUB, FT_, ISHEAD, HAIRM, poly, ss, catmull, _nb
from .wear import *; from .wear import _X; from .masks import *; from .wardrobe import *
from .build import extrude, RX, RY, RZ, X4
from .actor import mul as _mul, mixc
def paintwrap(c, field):
    """fields over a head wrap, from map millimetres (n x 3); metres out"""
    c.mesh.A[:, 4:7] = np.stack(np.broadcast_arrays(*[np.asarray(q, float) for q in field(c.M)]), 1); return c
def fangs(a, m, drop=.115, n=9, L=.034, r=.0075, wide=.088, off=.010, src=None, oid=66, string=None, top_=1.0):
    """a necklace of teeth, lying on the chest"""
    k = a.b.height / 1.75; f = abs(a.b.h[BN['upperarm01.L'], 0]) / .188 / k; x = np.linspace(-1, 1, 41); P_, N = path_on(a, [(q * wide * f, top_ - drop * (1 - abs(q) ** 2.2)) for q in x], src, off, n=3); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))]; ms = []; at = []
    for u in np.linspace(.04, .96, n): i = int(np.argmin(np.abs(L_ / L_[-1] - u))); l = L * (1.15 - .55 * abs(u - .5) * 2) * k; o = P_[i] + N[i] * .003; t = tube(np.array([o, o + N[i] * .004 - [0, l * .5, 0], o + N[i] * .003 - [0, l, 0]]), np.array([r, r * .7, .0004]) * k, 7); ms.append(t); at.append(np.repeat(P_[i][None], len(t.P), 0))
    q = join(ms); a.add(q, *near(a, np.vstack(at)), m, oid)
    if string is not None: t = tube(P_ + N * .001, .0022 * k, 6); a.add(t, *near(a, t.P), string, oid + 1)
def neckrings(a, m, n=4, r0=.0605, dr=-.0014, dy=.0102, y=.008, th=.0042, oid=67):
    b = a.b; k = b.height / 1.75; c = b.h[BN['neck01']]; ax = b.h[BN['head']] - c; ax = ax / ax[1]; g = np.linspace(0, 2 * np.pi, 49); f = (np.interp(1, [0, 1], [0, 1]) if True else 1); ms = []; d = cKDTree(a.X)
    for i in range(n):
        h = (y + dy * i) * k; o = c + ax * h; q = o + np.stack([np.sin(g), -.10 * np.cos(g), np.cos(g)], 1) * (r0 + dr * i) * k; e, j = d.query(q); q = a.X[j] + a.N[j] * th * k * .9
        for _ in range(8): q[:-1] = q[:-1] * .4 + (np.roll(q[:-1], 1, 0) + np.roll(q[:-1], -1, 0)) * .3; q[-1] = q[0]
        q = o + nz(q - o) * (np.linalg.norm(q - o, axis=1)[:, None] + .003 * k); ms.append(tube(q, th * k, 8))
    q = join(ms); a.add(q, *near(a, q.P, 8), m, oid)
def freckles(a, n=46, k=.22, seed=0, col=(.55, .30, .18)):
    """across the nose and under the eyes"""
    r = np.random.default_rng(seed); w = np.zeros(len(MAP)); f = (ISHEAD > .5) & (MAP[:, 2] > 45)
    for _ in range(n): x, y, s_ = r.normal(0, 25), r.normal(3, 8), r.uniform(.8, 1.6); w = np.maximum(w, f * ss(s_ * 1.5, s_ * .6, np.hypot(MAP[:, 0] - x, MAP[:, 1] - y)))
    w = (w * k)[:, None]; a.A[:, 4:7] = a.A[:, 4:7] * (1 - w) + np.array(col) * w * a.A[:, 4:7] * 1.3; return a
def dark(c, k=.5):
    """the same colour, darker (or lighter); hex or triple"""
    return _mul(hexc(c) if isinstance(c, str) else c, k)
NC = len(SKV); MC = MAP[:NC]; HEADC = ISHEAD[:NC]; H0 = _nb.h[BN['head']]; _mid = _nb.h[BN['neck01'], 2] - .035
_J = lambda *n: np.array([_nb.h[BN[x + '.L']] for x in n]); _AJ = _J('upperarm01', 'lowerarm01', 'wrist', 'finger3-1'); _LJ = _J('upperleg01', 'lowerleg01', 'foot')
class Co:
    """where a point of the costume is, on the neutral body: metres and joints"""
    def __init__(s, X, src):
        s.X = X; s.x, s.y, s.z = X.T; s.ax = np.abs(s.x); s.sd = np.sign(s.x); s.ta, s.tl, s.v, s.aw, s.lw = src.T; s.arm, s.leg = s.aw > .5, s.lw > .5; s.fr = s.z - _mid
        s.ao_, s.af, s.al = s._round(_AJ, s.ta); s.lo, s.lf, s.ll = s._round(_LJ, s.tl); s.m = (X - H0) * 1000
    def _round(s, J, t):
        """round a limb: how far out, how far in front of its axis, how far down it (metres)"""
        X = np.stack([s.ax, s.y, s.z], 1); n = len(J) - 1; i = np.clip(np.floor(t).astype(int), 0, n - 1); D_ = np.diff(J, axis=0); L_ = np.linalg.norm(D_, axis=1); d = nz(D_)[i]; r = X - J[i]; r = r - d * (r * d).sum(1)[:, None]; e1 = nz(np.array([0, 0, 1.]) - d * d[:, 2:]); out = np.cross(e1, d); c = np.concatenate([[0], np.cumsum(L_)]); return (r * out).sum(1), (r * e1).sum(1), c[i] + (t - i) * L_[i]
    def pick(s, torso, arm, leg): return np.where(s.arm, arm, np.where(s.leg, leg, torso))
H_ = .571
def na_(n, o, side):
    """cells round an arm (1) or a leg (2)"""
    import copy
    q = copy.copy(o); q.arm = np.full(o.arm.shape, side == 1); q.leg = np.full(o.leg.shape, side == 2); return float(np.asarray(n(q)).max())
def paint(c, field, n=None):
    """field(Co) -> three numbers for every point. Where a sleeve meets the trunk each stitch belongs to one side only.
    n: cells round a limb, to close the web behind it"""
    import copy
    o = Co(c.Xn, c.src); m = c.mesh; row = np.concatenate([np.arange(c.nv)] + [np.asarray(l) for l in c.loops]) if c.loops else np.arange(c.nv); row = row[:len(m.P)]; row = np.r_[row, np.zeros(len(m.P) - len(row), int)] # which point of the cloth each vertex copies
    def ev(arm, leg): q = copy.copy(o); q.arm, q.leg = np.broadcast_to(arm, o.arm.shape), np.broadcast_to(leg, o.leg.shape); return np.stack(np.broadcast_arrays(*[np.asarray(f, float) for f in field(q)]), 1)[row]
    kd = (o.arm * 1 + (o.leg & ~o.arm) * 2)[row]; E_ = ev(o.arm, o.leg); CH_ = [4, 5, 6, 1, 7][:E_.shape[1]]; m.A[:, CH_] = E_; T = np.asarray(m.T); K = np.sort(kd[T], 1); mix_ = np.nonzero(K[:, 0] != K[:, 2])[0]
    def dup(T2, vs, A2): G = m.G; c.mesh = Mesh(np.concatenate([m.P, m.P[vs]]), T2, np.concatenate([m.N, m.N[vs]]), np.concatenate([m.R, m.R[vs]]), np.concatenate([m.A, A2])); c.mesh.G = G; c.wi = np.concatenate([c.wi, c.wi[vs]]); c.ww = np.concatenate([c.ww, c.ww[vs]]); return c.mesh
    if len(mix_): # the seam runs where the weight of the limb is one half: the triangles are cut there
        E0, Ea, El = ev(False, False), ev(True, False), ev(False, True); S_ = np.where(o.arm | (o.aw > o.lw), o.aw, o.lw)[row] - .5; kk = np.where(kd > 0, kd, 0); W = unpackw(c.wi, c.ww); base = len(m.P); add = []; tn = []; key = {}
        def mid(i, j, side): # a new stitch between two, for one of the two sides
            h = (min(i, j), max(i, j), side)
            if h not in key: t = float(np.clip(S_[i] / (S_[i] - S_[j]) if abs(S_[i] - S_[j]) > 1e-9 else .5, .02, .98)); key[h] = base + len(add); add.append((i, j, t, side))
            return key[h]
        for tri_ in T[mix_]:
            ks = kd[tri_]; u_, ct = np.unique(ks, return_counts=True)
            if len(u_) != 2: tn.append(tuple(tri_)); continue
            lone = u_[np.argmin(ct)]; oth = u_[np.argmax(ct)]; r = int(np.nonzero(ks == lone)[0][0]); a_, b_, d_ = tri_[r], tri_[(r + 1) % 3], tri_[(r + 2) % 3]; x, y = mid(a_, b_, lone), mid(a_, d_, lone); x2, y2 = mid(a_, b_, oth), mid(a_, d_, oth); tn += [(a_, x, y), (x2, b_, d_), (x2, d_, y2)]
        if add:
            I_, J_, t_, sd_ = (np.array(q) for q in zip(*add)); t_ = t_[:, None]; L_ = lambda Q: Q[I_] * (1 - t_) + Q[J_] * t_; Fk = np.stack([E0, Ea, El]); FA, FB = Fk[sd_, I_], Fk[sd_, J_]
            if n is not None: du = FB[:, 1] - FA[:, 1]; nn_ = np.where(sd_ > 0, np.asarray(n(o)).max(), 0); FB[:, 1] -= np.where((nn_ > 0) & (np.abs(du) > nn_ * .5), np.sign(du) * nn_, 0)
            A2 = L_(m.A); A2[:, CH_] = FA * (1 - t_) + FB * t_; G = m.G; W2 = L_(W); wi2, ww2 = packw(W2, c.wi.shape[1]) if c.wi.shape[1] != 6 else packw(W2); c.mesh = Mesh(np.concatenate([m.P, L_(m.P)]), np.concatenate([np.delete(T, mix_, 0), np.array(tn)]), np.concatenate([m.N, nz(L_(m.N))]), np.concatenate([m.R, L_(m.R)]), np.concatenate([m.A, A2])); c.mesh.G = G; c.wi = np.concatenate([c.wi, wi2]); c.ww = np.concatenate([c.ww, ww2]); m = c.mesh; row = np.r_[row, np.where(t_[:, 0] < .5, row[I_], row[J_])]; side_ = np.r_[np.full(base, -1), sd_]
        else: side_ = np.full(base, -1)
    else: side_ = np.full(len(m.P), -1)
    if n is not None: # the last cell meets the first one
        T = np.asarray(m.T); N_ = np.asarray(n(o))[row].astype(float); N_ = np.where(side_ == 0, 0, np.where(side_ > 0, np.asarray(n(o)).max() if False else np.where(side_ == 1, na_(n, o, 1), na_(n, o, 2)), N_)); u = m.A[:, 5]; r = u[T].max(1) - u[T].min(1); bad = np.nonzero((r > N_[T].min(1) * .5) & (N_[T].min(1) > 0))[0]; vs = np.unique(T[bad]); vs = vs[u[vs] < 0]; mp = np.arange(len(m.P)); mp[vs] = len(m.P) + np.arange(len(vs)); T2 = T.copy(); T2[bad] = mp[T[bad]]; A2 = m.A[vs].copy(); A2[:, 5] += N_[vs]; m = dup(T2, vs, A2)
    return c
def suit(a, field, m, arms=1.93, legs=1.97, torso=(-.8, 1.3), neck=(1.06, .05), off=.0035, soft=2, folds=.0016, foldf=1.4, oid=1, hands=False, feet=False, n=None, hem=.0025, cover=True, cut=None, waist=None, **k):
    """a second skin in up to four colours, from the neck to wherever it ends"""
    z = zone(torso=torso, arms=9 if hands else arms + .22 if arms is not None else None, legs=9 if feet else legs + .2 if legs is not None else None, neck=.10 if neck else None, hands=hands, feet=feet)
    c = shell(a, z, off, soft, folds=folds, foldf=foldf, hem=hem, shoe=feet, cover=cover, cut=cut or trim(sl=None if hands else arms, leg=None if feet else legs, neck=neck, waist=waist), **k); paint(c, field, n); return put(a, c, m, oid)
def suitm(c0, c1=None, c2=None, c3=None, line=.0009, fold=.35, gloss=.22, gpow=16, rim=1., p=(), pipe=None, pipe2=None, scales=None, **k):
    """pipe = (distance from the border in metres, half width, which colour): a cord. scales = (half width of the line, metres per scale, 1 if on the second colour)"""
    if not p: p = (line, 3 if scales else 0, *(pipe or (0, 0, 0)), *(pipe2 or (0, 0, 0)), *(scales or (0, 0, 0)))
    return mat('suit', c0, c1, c2, c3, p=p, fold=fold, foldf=10, gloss=gloss, gpow=gpow, rim=rim, **k)

# ---------------------------------------------------------------- the head
def hcut(f): return lambda x, s: f((x - H0) * 1000) / 1000
def ironed(ears=1., face=0., n=70, nose=.35):
    """close cloth over a head: ears pressed flat, and with face > 0 no eyelids, no lips, a nose that is only a hint"""
    def g(X, T, vi):
        M_ = MC[vi]; sx, y, z = M_[:, 0], M_[:, 1], M_[:, 2]; x = np.abs(sx); w = ss(58, 68, x) * ss(-62, -44, y) * ss(70, 54, y) * ss(-62, -44, z) * ss(52, 34, z)
        if ears: X = laplace(X, T, int(n * ears), .6, w)
        if face:
            fr = ss(8, 34, z) * (HEADC[vi] > .3); oval = lambda cx, cy, rx, ry: ss(1.0, .62, np.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2)); m = fr * np.maximum(oval(0, -32, 40, 25), oval(31, 38, 27, 21)); X = laplace(X, T, int(420 * face), .92, m); X = laplace(X, T, int(46 * nose / .35), .7, fr * oval(0, 2, 26, 30)); X = laplace(X, T, 14, .6, fr)
        return X
    return g
_wrapw = {}
def _wrapmap(rows=88, nth=112):
    """a clean grid over the head, once for all: every knot is a mix of three points of the skin. No ears, no lids, no lips, no nostrils"""
    if (rows, nth) in _wrapw: return _wrapw[rows, nth]
    c = np.array([0, 30., 8.]); x, y, z = MAP.T; ax = np.abs(x); ear = (ax > 60) & (y > -50) & (y < 72) & (z > -66) & (z < 46); inn = ((ax / 34) ** 2 + ((y + 32) / 17) ** 2 < 1) & (z > 20) | (((ax - 31) / 23) ** 2 + ((y - 38) / 15) ** 2 < 1) & (z > 20) | (ax < 21) & (y > -20) & (y < -4) & (z > 60) & (fine_n[:, 1] < -.25); fa = np.nonzero((ax < 46) & (y > -62) & (y < 62) & (ISHEAD > .3) & (z > -40))[0]; tr = cKDTree(MAP[fa][:, :2]); zm = np.array([z[fa[j]].max() for j in tr.query_ball_point(MAP[fa][:, :2], 5.5)]); deep = np.zeros(len(MAP), bool); deep[fa] = z[fa] < zm - np.interp(ax[fa], [0, 26, 46], [9, 13, 26]); ok = ((ISHEAD > .02) | (_nk > .02)) & ~ear & ~inn & ~deep & (y > -190); v = np.nonzero(ok)[0]; d = MAP[v] - c; r = np.linalg.norm(d, axis=1); d = d / r[:, None]; k = (fine_n[v] * d).sum(1) > .04; v, d = v[k], d[k]; rho = np.degrees(np.arccos(np.clip(d[:, 1], -1, 1))); th = np.arctan2(d[:, 0], d[:, 2]); uv = np.stack([rho * np.sin(th), rho * np.cos(th)], 1); D_ = Delaunay(uv)
    def look_(q): f = D_.find_simplex(q); f = np.where(f < 0, 0, f); t = D_.transform[f]; b = np.einsum('nij,nj->ni', t[:, :2], q - t[:, 2]); b = np.c_[b, 1 - b.sum(1)].clip(0); return v[D_.simplices[f]], b / b.sum(1)[:, None]
    g = np.linspace(0, 2 * np.pi, nth, endpoint=False); R = np.linspace(1.6, 171, 340); q = np.stack([np.outer(R, np.sin(g)), np.outer(R, np.cos(g))], 2); i_, b_ = look_(q.reshape(-1, 2)); Y = (MAP[i_] * b_[:, :, None]).sum(1).reshape(len(R), nth, 3); _wrapw[rows, nth] = (R, g, Y, look_); return _wrapw[rows, nth]
from scipy.spatial import Delaunay
fine_n = normals(f4(MAP), i4(FT_)); _nk = fine(zone(neck=.13)); _nk = np.maximum(_nk, fine((_X[:, 1] < H0[1] - .07) & (_X[:, 1] > H0[1] - .19) & (ARMW < .02)))
class Wrap: pass
def headwrap(a, off=.0045, low=None, soft=3, nose=.5, m=None, oid=40, rows=88, nth=112, swell=None, hem=.0022, flat_=0, rigid_=None, keep=None, hide=True, shape=None):
    """cloth pulled over a whole head. low(theta) = where it ends, in map millimetres (theta 0 in front); swell(map mm) = extra millimetres outwards (a helmet)"""
    R, g, Y, look_ = _wrapmap(rows, nth); h, k = headframe(a); low = low or (lambda t: -106 + 26 * (1 - np.cos(t)) / 2); lv = low(g); rl = np.array([np.interp(lv[j], Y[::-1, j, 1][np.argsort(Y[::-1, j, 1])], R[::-1][np.argsort(Y[::-1, j, 1])]) for j in range(nth)]); t = np.linspace(0, 1, rows) ** .92; q = 1.6 + (rl[None] - 1.6) * t[:, None]; q = np.stack([q * np.sin(g), q * np.cos(g)], 2).reshape(-1, 2); i_, b_ = look_(q); M_ = (MAP[i_] * b_[:, :, None]).sum(1); X = (a.X[i_] * b_[:, :, None]).sum(1).reshape(rows, nth, 3); Mg = M_.reshape(rows, nth, 3)
    def blur(Z, n, w=.5):
        for _ in range(int(n)): U = np.vstack([Z[1:2] * 0 + Z[0].mean(0), Z[:-1]]); D_ = np.vstack([Z[1:], 2 * Z[-1:] - Z[-2:-1]]); Z = Z + w * ((U + D_ + np.roll(Z, 1, 1) + np.roll(Z, -1, 1)) / 4 - Z)
        return Z
    x, y, z = np.abs(Mg[..., 0]), Mg[..., 1], Mg[..., 2]; fr = ss(6, 30, z); ov = lambda cx, cy, rx, ry: (fr * ss(1., .55, np.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2)))[..., None]; X = blur(X, 3); X = blur(X, 260, .9 * ov(0, -30, 50, 34)); X = blur(X, 200, .9 * ov(31, 38, 36, 28)); ears = (ss(48, 58, x) * ss(-70, -52, y) * ss(84, 66, y) * ss(-84, -60, z) * ss(62, 40, z))[..., None]; X = blur(X, 90, .9 * ears); X = blur(X, 60 * nose, .8 * ov(0, 2, 30, 40)); X = blur(X, soft)
    if flat_: X = blur(X, flat_, .8)
    if shape is not None: X = shape(X, Mg, h, k, off)
    T = np.asarray(grid(X, closed_v=True).T); N = normals(f4(X.reshape(-1, 3)), i4(T)); s_ = 1 if ((X.reshape(-1, 3) - h) * N).sum() > 0 else -1; N = N * s_; T = T if s_ > 0 else T[:, ::-1]; Nn = nz(blur(N.reshape(rows, nth, 3), 6)).reshape(-1, 3); P_ = X.reshape(-1, 3) + Nn * (off * k + (0 if swell is None else swell(Mg.reshape(-1, 3)) * k / 1000)[..., None] if swell is not None else off * k)
    n = len(P_); last = np.arange(n - nth, n); hm = [P_[last] - Nn[last] * hem * .4 + [0, -hem * .5, 0], P_[last] - Nn[last] * hem * 2.2]; top_ = P_[:nth].mean(0) + [0, .0002, 0]; V = np.vstack([P_, *hm, top_]); j = np.arange(nth); jn = (j + 1) % nth; T2 = [T]
    for a_, b in ((n - nth, n), (n, n + nth)): T2 += [np.stack([a_ + j, a_ + jn, b + j], 1), np.stack([a_ + jn, b + jn, b + j], 1)]
    cp = np.stack([np.full(nth, len(V) - 1), j, jn], 1); T2.append(cp); T2 = np.vstack(T2); fn = np.cross(V[T2[:, 1]] - V[T2[:, 0]], V[T2[:, 2]] - V[T2[:, 0]]); vn = np.vstack([Nn, Nn[last], Nn[last], [[0, 1, 0]]]); bad = (fn * vn[T2].mean(1)).sum(1) < 0; T2[bad] = T2[bad][:, ::-1]; N2 = normals(f4(V), i4(T2)); me = Mesh(V, T2, N2); me.A[:, 0] = np.concatenate([np.repeat(np.arange(rows), nth) * .003, np.full(2 * nth + 1, 0)]); me.A[:, 2] = ss(.04, .7, ao(np.concatenate([me.P, a.X]), np.concatenate([me.N, a.N]), np.concatenate([me.T, FT_ + len(V)]), 80, 640, .004)[:len(V)]); me.A[:, 3] = 0
    wi, ww = near(a, np.vstack([X.reshape(-1, 3), X[-1], X[-1], X[0].mean(0)[None]])); Mf = np.vstack([M_, M_[last], M_[last], [[0, 147, 0]]]); hb = (ss(-26, -4, Mf[:, 1]) if rigid_ is None else rigid_(Mf))[:, None]; wi = np.c_[wi, np.full(len(wi), BN['head'])]; ww = np.c_[ww * (1 - hb), hb]
    c = Wrap(); c.mesh, c.wi, c.ww, c.nv, c.M = me, i4(wi), f4(ww), n, Mf; c.src = np.zeros((len(V), 5)); c.loops = []; c.lat = Nn; c.f = lambda q: q[:, 1] - np.interp(np.arctan2(q[:, 0], q[:, 2]) % (2 * np.pi), np.r_[g, 2 * np.pi], np.r_[lv, lv[:1]])
    if keep is not None: clip(c, keep, hem * 1.4); c.f, f0 = (lambda q, f0=c.f: np.minimum(f0(q), keep(q))), None
    if hide: a.hide |= ((ISHEAD > .3) | (_nk > .5)) & (c.f(MAP) > 7)
    if m is not None: a.add(c.mesh, c.wi, c.ww, m, oid)
    return c
def clip(c, keep, hem=.003):
    """cut a piece along keep(map mm) = 0, exactly, and turn the edge inwards"""
    m = c.mesh; T = np.asarray(m.T); f = keep(c.M).astype(float); f = np.where(np.abs(f) < 1e-6, 1e-6, f); W = unpackw(c.wi, c.ww); Q = np.hstack([m.P, m.N, m.A, W, c.M]); s = f[T] > 0; k = s.sum(1); out = [T[k == 3]]; ed = {}; new = []; seg = []; n0 = len(Q)
    def cut(i, j):
        key = (min(i, j), max(i, j))
        if key not in ed: t = f[i] / (f[i] - f[j]); ed[key] = n0 + len(new); new.append(Q[i] * (1 - t) + Q[j] * t)
        return ed[key]
    for t, q in zip(T[(k == 1) | (k == 2)], s[(k == 1) | (k == 2)]):
        if q.sum() == 1: i = int(np.argmax(q)); a, b, d = t[i], t[(i + 1) % 3], t[(i + 2) % 3]; x, y = cut(a, b), cut(a, d); out.append(np.array([[a, x, y]])); seg.append((x, y))
        else: i = int(np.argmin(q)); a, b, d = t[i], t[(i + 1) % 3], t[(i + 2) % 3]; x, y = cut(a, b), cut(a, d); out.append(np.array([[x, b, d], [x, d, y]])); seg.append((y, x))
    Q = np.vstack([Q, np.array(new)]) if new else Q; T = np.vstack(out); seg = np.array(seg).reshape(-1, 2)
    if len(seg): # the hem
        e, inv = np.unique(seg, return_inverse=True); inv = inv.reshape(-1, 2); nn = nz(Q[e, 3:6]); d = np.zeros((len(e), 3)); np.add.at(d, inv[:, 0], Q[seg[:, 1], :3] - Q[seg[:, 0], :3]); np.add.at(d, inv[:, 1], Q[seg[:, 1], :3] - Q[seg[:, 0], :3]); o = nz(np.cross(nz(d), nn)); R1 = Q[e].copy(); R1[:, 3:6] = o; R2 = R1.copy(); R2[:, :3] -= nn * hem; b1, b2 = len(Q), len(Q) + len(e); Q = np.vstack([Q, R1, R2]); i, j = inv.T; T3 = np.vstack([np.stack([b1 + i, b2 + i, b1 + j], 1), np.stack([b1 + j, b2 + i, b2 + j], 1)]); fn = np.cross(Q[T3[:, 1], :3] - Q[T3[:, 0], :3], Q[T3[:, 2], :3] - Q[T3[:, 0], :3]); bad = (fn * Q[T3[:, 0], 3:6]).sum(1) < 0; T3[bad] = T3[bad][:, ::-1]; T = np.vstack([T, T3])
    u, inv = np.unique(T, return_inverse=True); Q = Q[u]; T = inv.reshape(-1, 3); nw = W.shape[1]; me = Mesh(Q[:, :3], T, nz(Q[:, 3:6])); me.A[:] = Q[:, 6:14]; c.mesh = me; c.wi, c.ww = packw(Q[:, 14:14 + nw]); c.M = Q[:, 14 + nw:]; c.nv = len(Q); return c
def headshell(a, field=None, off=.004, soft=8, ears=1., face=0., m=None, oid=40, hem=.003, neck=.12, low=-105., hide=True, folds=0., pre=None, **k):
    """something close to the head: a mask, a cowl, a cap. field(map mm) > 0 is kept"""
    f = field or (lambda M_: M_[:, 1] - low); c = shell(a, (HEADC > .22) | zone(neck=neck), off, soft, cut=hcut(f), joints=0, cover=False, hem=hem, pre=pre or ironed(ears, face), folds=folds, shoe=False, **k); c.mesh.A[:, 3] = 0
    if hide: a.hide |= (np.maximum(ISHEAD, 0) > .3) & (f(MAP) > 7)
    c.f = f; return put(a, c, m, oid) if m is not None else c
def rimtube(a, c, r=.003, m=None, oid=41, pick=None, bone=None, up=0.):
    """a cord along the free edges of a piece"""
    for l in getattr(c, 'edges', c.loops):
        if len(l) < 12 or (pick and not pick(c.Xn[l])): continue
        P_ = c.mesh.P[l] + c.mesh.N[l] * up
        for _ in range(5): P_ = P_ * .5 + (np.roll(P_, 1, 0) + np.roll(P_, -1, 0)) * .25
        P_ = np.vstack([P_, P_[:1]]); t = tube(P_, r, 8); a.add(t, *near(a, t.P), m, oid)
def depth_of(a, P_, back=False, s=8., k=16):
    """z(x, y) over any piece, in millimetres from the head joint of this actor"""
    h, q = headframe(a); X = (np.asarray(P_, float) - h) * 1000 / q; X = X[X[:, 2] < 0] if back else X[X[:, 2] > 5]; tr = cKDTree(X[:, :2])
    def z(p): d, i = tr.query(p, k=k); w = np.exp(-(d / s) ** 2) + 1e-9; return (X[i, 2] * w).sum(1) / w.sum(1)
    return z
def sheet_of(sd, lo, hi, z, step=1.2):
    """a thin sheet where sd(p) > 0, its edge on the line"""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float); nx, ny = (int(round((hi[i] - lo[i]) / step)) + 1 for i in (0, 1)); gx, gy = np.meshgrid(np.linspace(lo[0], hi[0], nx), np.linspace(lo[1], hi[1], ny), indexing='ij'); p = np.stack([gx.ravel(), gy.ravel()], 1)
    for _ in range(3): e = .01 * step; s0 = sd(p); gr = np.stack([sd(p + [e, 0]) - s0, sd(p + [0, e]) - s0], 1) / e; g2 = np.maximum(.2, (gr ** 2).sum(1)); mv = np.abs(s0) < step * .75; p = np.where(mv[:, None], p - gr * (s0 / g2)[:, None] * .95, p)
    s0 = sd(p); i, j = np.meshgrid(np.arange(nx - 1), np.arange(ny - 1), indexing='ij'); i, j = i.ravel(), j.ravel(); q = np.stack([i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1], 1); q = q[(s0[q] > -.06 * step).all(1) & (sd(p[q].mean(1)) > 0)]; v = np.unique(q); mp = np.full(len(p), -1); mp[v] = np.arange(len(v)); p = p[v]; return p, mp[q], z(p)
def ring_out(P_, d):
    """a closed line moved outwards by d"""
    P_ = np.asarray(P_, float); t = nz(np.roll(P_, -1, 0) - np.roll(P_, 1, 0)); n = np.stack([t[:, 1], -t[:, 0]], 1); A_ = .5 * np.sum(P_[:, 0] * np.roll(P_[:, 1], -1) - np.roll(P_[:, 0], -1) * P_[:, 1]); return P_ + n * d * (1 if A_ > 0 else -1)
def _loop(p, n):
    r = []; m = len(p)
    for i in range(m):
        a, b, c, d = p[i - 1], p[i], p[(i + 1) % m], p[(i + 2) % m]; t = np.linspace(0, 1, n, endpoint=False)[:, None]; r.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.concatenate(r)
def lens(a, c, pts, m, rim=None, rimw=2.4, off=1.2, squeeze=.5, oid=44, smooth_=4, flat_=0., rimpts=None):
    """the eyes of a mask: they squint and widen with the face underneath. pts: the left eye (x > 0) in map millimetres"""
    h, k = headframe(a); z = depth_of(a, c.mesh.P, s=7.); from scipy.interpolate import LinearNDInterpolator as LI; Vm, Nm = (c.mesh.P[:c.nv] - h) / k * 1000, c.mesh.N[:c.nv]; fv = (Nm[:, 2] > .12) & (Vm[:, 2] > 5); si = LI(Vm[fv][:, :2] + np.random.default_rng(1).normal(0, 1e-4, (fv.sum(), 2)), np.c_[Vm[fv][:, 2], Nm[fv]])
    def onto(p2, u): q = si(p2); b_ = np.isnan(q[:, 0]); q[b_, 0] = z(p2[b_]); q[b_, 1:] = [0, 0, 1]; n_ = nz(q[:, 1:]); return np.c_[p2, q[:, 0]] + n_ * u
    LV = np.linspace(-1, 1, 7); base = np.asarray(pts, float); cy = base[:, 1].mean(); cxm = base[:, 0].mean(); inn = base[:, 0].min(); B = []
    for e in LV:
        def warp(q0, e=e):
            q = q0.copy(); up = q[:, 1] > cy; q[:, 1] = cy + (q[:, 1] - cy) * np.where(up, 1 - squeeze * max(0, e) + .18 * max(0, -e), 1 - squeeze * .55 * max(0, e) + .16 * max(0, -e)); q[:, 1] -= up * np.clip(1 - (q[:, 0] - inn) / 26, 0, 1) * 3.2 * max(0, e); q[:, 0] = cxm + (q[:, 0] - cxm) * (1 + .05 * max(0, -e)); return q
        q = warp(base); RQ = None if rimpts is None else _loop(warp(np.asarray(rimpts, float)), smooth_); L_ = _loop(q, smooth_) if smooth_ else q; row = []
        for w, mt, o, u in ((rimw, rim, 0, off), (0, m, 1, off + .9)):
            if mt is None: continue
            R_ = (RQ if RQ is not None else ring_out(L_, w)) if w else L_; p, f, zz = sheet_of(lambda x, R_=R_: poly(x, R_), R_.min(0) - 2, R_.max(0) + 2, lambda x: z(x) * (1 - flat_) + flat_ * z(x * 0 + R_.mean(0)) + u, 1.25)
            for g in (1, -1): P3 = h + ((onto(p, u) if not flat_ else np.c_[p, zz]) * [g, 1, 1]) / 1000 * k; full, _ = solid(P3, f if g > 0 else f[:, ::-1], .0012); full.A[:, 2] = 1; wi, ww = near(a, full.P); row.append((Part(full, wi, ww), mt, oid + o + (4 if g < 0 else 0), g))
        B.append(row)
    a.lensmesh = B
    def f(s, pg, M, oid_, flags):
        for g, S in ((1, 'Left'), (-1, 'Right')):
            U = lambda n: s.u.get(S + n, 0); e = .75 * U('BrowDown') + .55 * U('LowerLidUp') + .5 * U('CheekUp') + .5 * U('UpperLidClosed') - 1.1 * U('UpperLidOpen') - .7 * U('OuterBrowUp') - .3 * U('InnerBrowUp') + 1.0 * s.shut; i = int(np.argmin(np.abs(LV - np.clip(e, -1, 1))))
            for pt, mt, o, gg in B[i]:
                if gg == g: pg.draw(pt.pose(M), mt, oid=oid_ + o * 1000, flags=flags)
    a.extra.append(f); a.masked = a.blind = True; return a

# ---------------------------------------------------------------- shapes, as distances in millimetres (inside is positive)
def S_poly(P_): P_ = np.asarray(P_, float); return lambda p: poly(p, P_)
def S_line(pts, r0, r1=None):
    P_ = np.asarray(pts, float); n = len(P_); r = np.linspace(r0, r0 if r1 is None else r1, n)
    def f(p):
        b = np.full(len(p), -1e9)
        for i in range(n - 1): d = P_[i + 1] - P_[i]; t = np.clip(((p - P_[i]) @ d) / max(1e-9, d @ d), 0, 1); b = np.maximum(b, r[i] + (r[i + 1] - r[i]) * t - np.linalg.norm(p - P_[i] - t[:, None] * d, axis=1))
        return b
    return f
def S_oval(c, rx, ry): c = np.asarray(c, float); return lambda p: (1 - np.sqrt((((p - c) / [rx, ry]) ** 2).sum(1))) * min(rx, ry)
def S_or(*f): return lambda p: np.maximum.reduce([g(p) for g in f])
def S_and(*f): return lambda p: np.minimum.reduce([g(p) for g in f])
def S_not(g): return lambda p: -g(p)
def S_mir(f): return lambda p: np.maximum(f(p), f(p * [-1, 1]))
def S_star(r, n=5, k=.40, rot=0.): g = np.radians(rot) + np.pi * np.arange(2 * n) / n; q = np.where(np.arange(2 * n) % 2 == 0, r, r * k); return S_poly(np.stack([np.sin(g) * q, np.cos(g) * q], 1))
def decal(a, c, sd, m, at=(0, .8), box_=60, side=1, off=.0012, th=.0012, oid=50, step=1.2, s=1., rot=0.):
    """a shape laid on a garment, on the chest (side 1) or on the back (-1)"""
    k = a.b.height / 1.75; P_, N = path_on(a, [(at[0], at[1]), (at[0], at[1] - .01)], c, 0, side=side); o = P_[0]; X = c.mesh.P[:c.nv] if hasattr(c, 'nv') else c.P; X = X[(X[:, 2] - o[2]) * side > -.09]; tr = cKDTree(X[:, :2]); cr, sr = np.cos(np.radians(rot)), np.sin(np.radians(rot))
    def z(p): w_ = np.stack([o[0] + (p[:, 0] * cr - p[:, 1] * sr) * side * s * k / 1000, o[1] + (p[:, 0] * sr + p[:, 1] * cr) * s * k / 1000], 1); d, i = tr.query(w_, k=10); q = X[i, 2]; best = (q * side).max(1)[:, None]; w = np.exp(-(d / .009) ** 2) * (q * side > best - .05) + 1e-9; return (q * w).sum(1) / w.sum(1)
    b = np.broadcast_to(np.asarray(box_, float), (2,)); p, q, zz = sheet_of(sd, -b, b, z, step); P3 = np.stack([o[0] + (p[:, 0] * cr - p[:, 1] * sr) * side * s * k / 1000, o[1] + (p[:, 0] * sr + p[:, 1] * cr) * s * k / 1000, zz], 1); f = q; N_ = normals(f4(P3), i4(tri2(f))); f = f if N_[:, 2].mean() * side > 0 else f[:, ::-1]; N_ = normals(f4(P3), i4(tri2(f))); P3 = P3 + N_ * off; full, _ = solid(P3, f, th); full.A[:, 2] = 1; a.add(full, *near(a, full.P), m, oid); return full
def spider_shape(body=(4.4, 8.5), head=(3.4, 3.6), up=(26, 24), dn=(24, 30), w=(1.9, .7), knee=11.):
    """the emblem: eight legs, each with a knee"""
    L_ = [S_oval((0, -5), *body), S_oval((0, 5.6), *head)]; ux, uy = up; dx, dy = dn
    for i, (kx, ky, ex, ey) in enumerate(((knee * .8, 13, ux * .55, uy), (knee * 1.15, 7.5, ux, uy * .62), (knee * 1.15, -4, dx, -dy * .62), (knee * .8, -9, dx * .55, -dy))): L_.append(S_mir(S_line([(1.5, 3.5 - i * 2.6), (kx, ky), (ex, ey)], *w)))
    return S_or(*L_)

# ---------------------------------------------------------------- things that heroes carry on their bodies
def blades(a, S='LR', n=3, L=.24, w=.0085, gap=.021, out=.015, m=None, oid=60):
    """claws between the knuckles"""
    b = a.b; k = b.height / 1.75; m = m or FE('#cfd6dd', gloss=.8, black=.05)
    for g in S:
        h = lambda q: b.h[BN[f'{q}.{g}']]; f = nz(h('finger3-1') - h('wrist')); ac = nz(h('finger2-1') - h('finger5-1')); pn = nz(np.cross(f, ac)); pn = pn if pn[1] < 0 else -pn
        for i in range(n):
            o = h('finger3-1') * .5 + h('finger4-1') * .5 + ac * (i - (n - 1) / 2) * gap * k - pn * out * k - f * .012; t = np.linspace(0, 1, 9); c = o + f * (t[:, None] * L * k) + pn * (t[:, None] ** 2 * .020 * k); wd = w * k * np.sqrt(np.clip(1 - t ** 3.2, 0, 1)) + .0004; e = [c + pn * wd[:, None], c + ac * .0016 * k, c - pn * wd[:, None], c - ac * .0016 * k]; X = np.stack(e, 1); q = grid(X, closed_v=True); q = flatmesh(q); a.add(q, np.full((len(q.P), 1), BN[f'wrist.{g}'], 'i4'), np.ones((len(q.P), 1), 'f4'), m, oid + i)
def flatmesh(m): T = np.asarray(m.T); P_ = m.P[T].reshape(-1, 3); n = np.repeat(nz(np.cross(m.P[T[:, 1]] - m.P[T[:, 0]], m.P[T[:, 2]] - m.P[T[:, 0]])), 3, 0); r = Mesh(P_, np.arange(len(P_)).reshape(-1, 3), n); r.A[:, 2] = 1; return r
def rigid(a, m, mt, bone, oid=61): a.add(m, np.full((len(m.P), 1), BN[bone], 'i4'), np.ones((len(m.P), 1), 'f4'), mt, oid); return m
def pouches(a, v, xs, m, w=.026, h=.05, d=.022, off=.012, oid=62):
    """little bags along a belt"""
    k = a.b.height / 1.75; P_, d_ = ring(a, v=v, off=off, n=180); th = np.degrees(np.arctan2(d_[:, 0], d_[:, 2]))
    for x in xs: i = int(np.argmin(np.abs((th - x + 180) % 360 - 180))); n = nz(d_[i] * [1, 0, 1]); R_ = np.stack([np.cross([0, 1., 0], n), [0, 1, 0], n], 1); b = box(P_[i] + n * d * .5 * k, (w * k, h * .5 * k, d * .5 * k), R_); fl = box(P_[i] + n * (d + .001) * k * .52 + [0, h * .3 * k, 0], (w * 1.05 * k, h * .22 * k, d * .56 * k), R_); q = join([b, fl]); a.add(q, *near(a, np.repeat(P_[i][None], len(q.P), 0)), m, oid)
def glasses(a, m, r=(17.5, 14.5), y=37., x=31., sq=2.6, th=1.1, oid=64, glass=None, z0=None):
    """spectacles that follow the head"""
    h, k = headframe(a); z = front_depth(a, 9.); g = np.linspace(0, 2 * np.pi, 41); ms = []; at = lambda p, zz: h + np.array([p[0], p[1], zz]) / 1000 * k; zc = float(z(np.array([[x * .75, y]]))[0]) + 4; X_ = (np.asarray(a.X) - h) * 1000 / k; X_ = X_[(X_[:, 2] > 40) & (abs(X_[:, 1] - y) < 40)]; pelle = lambda u, v: X_[(abs(X_[:, 0] - u) < 4.5) & (abs(X_[:, 1] - v) < 4.5), 2].max(initial=0); zc = max(zc, pelle(0, y + 7) + .5, *[pelle(x + r[0] * np.cos(t), y + r[1] * np.sin(t)) + 1.8 + .0045 * (x + r[0] * np.cos(t)) ** 2 * .9 for t in g[:-1:2]]) # in front of the brow and of the nose, whoever wears them
    for s_ in (1, -1):
        P_ = np.array([at((s_ * (x + r[0] * np.sign(np.cos(t)) * abs(np.cos(t)) ** (2 / sq)), y + r[1] * np.sign(np.sin(t)) * abs(np.sin(t)) ** (2 / sq)), zc - .0045 * (x + r[0] * np.cos(t)) ** 2 * .9) for t in g]); ms.append(tube(P_, th / 1000 * k, 6)); e = at((s_ * (x + r[0]), y + 4), zc - .0045 * (x + r[0]) ** 2 * .9); ms.append(tube(np.array([e, at((s_ * 73, y + 5), 52), at((s_ * 78, y + 3), 4), at((s_ * 77, y - 14), -14)]), th / 1000 * k, 6))
        if glass is not None: c = P_[:-1]; q = Mesh(np.vstack([c.mean(0), c]), [(0, 1 + i, 1 + (i + 1) % 40) for i in range(40)]); a.onhead(q, glass, oid + 1)
    ms.append(tube(np.array([at((-(x - r[0]), y + 4), zc - 1), at((0, y + 7), zc + 1.5), at((x - r[0], y + 4), zc - 1)]), th / 1000 * k, 6)); a.onhead(join(ms), m, oid)
def gloves(a, m, arm0=1.84, off=.0045, oid=34, sides=None, **k):
    z = zone(arms=9, arm0=arm0, hands=True); z = z if sides is None else z & (_X[:, 0] * sides > 0); return put(a, shell(a, z, off, 1, cover=False, joints=0, cut=trim(arm0=arm0), **k), m, oid)
def torn(base, amp=.02, freq=60., seed=0.):
    """an edge that has been ripped"""
    return lambda x, s: base(x, s) - amp * (.5 + .5 * np.sin(np.arctan2(x[:, 0], x[:, 2]) * 9 + x[:, 1] * freq + seed) * np.sin(x[:, 0] * 190 + x[:, 2] * 140 + seed * 3)) - amp * .4 * np.sin(x[:, 2] * 420 + x[:, 0] * 260)
def placed(m, R, c, s=1.): X = np.eye(4); X[:3, :3] = np.asarray(R, float) * s; X[:3, 3] = c; return m.xf(X)
def onarm(a, side='L', t=.5, off=.07, out=(1, .40, .45), spin=0.):
    """a place on the forearm: (rotation, point, bone). +z looks away from the arm, +y goes to the elbow"""
    b = a.b; g = 1 if side == 'L' else -1; k = b.height / 1.75; e, w = b.h[BN[f'lowerarm01.{side}']], b.h[BN[f'wrist.{side}']]; f = nz(w - e); o = np.array(out, float) * [g, 1, 1]; o = nz(o - f * (o @ f)); u = -f; x = np.cross(u, o); R = np.stack([x, u, o], 1); c, s_ = np.cos(np.radians(spin)), np.sin(np.radians(spin)); R = R @ np.array([[c, -s_, 0], [s_, c, 0], [0, 0, 1.]]); return R, e + (w - e) * t + o * off * k, f'lowerarm02.{side}'
def shield(a, cols=('#a5333b', '#d8dce1', '#a5333b', '#355a92'), star='#e4e7ea', R=.36, dome=.075, radii=(1., .80, .60, .40), at=None, oid=62, emblem=None, back='#7d8590'):
    """a round shield, ring by ring"""
    M_, c, bone = at or onarm(a, 'L', .55, .085); z = lambda r: dome * (1 - (r / R) ** 2); rr = [R * q for q in radii] + [0.]; k = a.b.height / 1.82
    for i, col in enumerate(cols): r1, r0 = rr[i], rr[i + 1]; n = 7; g = np.linspace(r0, r1, n); m = lathe([(max(1e-5, q), z(q)) for q in g], 64, 'z'); m.A[:, 0] = .5; rigid(a, placed(m, M_, c, k), mat('flat', col, dark(col, .6), gloss=.55, gpow=22, rim=1.2, black=.1, line=.8), bone, oid + i)
    g = np.linspace(R, 0, 9); b = lathe([(max(1e-5, q), z(q) - .008) for q in g], 64, 'z'); e = lathe([(R * .999, 0), (R + .004, -.002), (R + .003, -.007), (R * .999, -.008)], 64, 'z'); rigid(a, placed(join([b, e]), M_, c, k), FE(back), bone, oid + 5)
    if star is not None: p, f, zz = sheet_of(emblem or S_star(R * 1000 * radii[-1] * .97), (-R * 420, -R * 420), (R * 420, R * 420), lambda p: z(np.linalg.norm(p, axis=1) / 1000) * 1000 + 1.0, 4.); P3 = np.c_[p, zz] / 1000; full, _ = solid(P3, f, .0012); full.A[:, 2] = 1; rigid(a, placed(full, M_, c, k), mat('flat', star, gloss=.4, gpow=20, line=.6), bone, oid + 6)
def slerpv(a, b, t): a, b = nz(np.asarray(a, float)), nz(np.asarray(b, float)); w = np.arccos(np.clip(a @ b, -1, 1)); return a if w < 1e-4 else (np.sin((1 - t) * w) * a + np.sin(t * w) * b) / np.sin(w)
class Wings:
    """wings of steel. a.wingk: 0 folded on the back, 1 wide open; a.flap: degrees up or down"""
    def __init__(s, a, spar, feather, covert, n=12, span=1.62, root=(.085, -.055, -.135), bone='spine01', oid=70, k=0., w=.085):
        s.a, s.ms, s.n, s.span, s.bone, s.oid, s.w = a, (spar, feather, covert), n, span, bone, oid, w; s.k = a.b.height / 1.75; s.r = np.asarray(root, float); a.wingk = k; a.flap = 0.; s.last = None; a.extra.append(s.draw)
    def geo(s, k, flap=0.):
        out = [[], [], []]; o0 = s.a.b.h[BN['neck01']]; f_ = np.radians(flap); q = s.span / 1.62
        for g in (1, -1):
            G = np.array([g, 1, 1.]); r = s.r * G; d1 = slerpv((.36, .80, -.34), (.80, .58, -.16), k); d2 = slerpv((.10, -.985, -.06), (.985, -.10, -.14), k); rot = lambda v, h: np.array([v[0] * np.cos(h) - v[1] * np.sin(h), v[0] * np.sin(h) + v[1] * np.cos(h), v[2]]); d1, d2 = rot(d1, f_), rot(d2, f_ * 1.5); E = r + d1 * G * (.20 + .40 * k) * q; T = E + d2 * G * (.55 + .50 * k) * q
            def bar(p, t, w0, w1): ax = nz(t - p); u = nz(np.cross(ax, [0, 0, 1.])); v = np.cross(ax, u); R0 = [p + u * w0, p + v * w0 * .6, p - u * w0, p - v * w0 * .6]; R1 = [t + u * w1, t + v * w1 * .6, t - u * w1, t - v * w1 * .6]; return R0, R1
            for p, t, w0, w1 in ((r, E, .030, .024), (E, T, .024, .008)):
                R0, R1 = bar(p, t, w0, w1)
                for i in range(4): j = (i + 1) % 4; out[0].append([R0[i], R0[j], R1[j], R1[i]])
                out[0].append(R1); out[0].append(R0[::-1])
            c = E; 
            for i in range(6): h0, h1 = np.pi / 3 * i, np.pi / 3 * (i + 1); a0 = c + np.array([np.cos(h0), np.sin(h0), 0]) * .027; a1 = c + np.array([np.cos(h1), np.sin(h1), 0]) * .027; out[0].append([c + [0, 0, -.03], a0 + [0, 0, -.022], a1 + [0, 0, -.022]]); out[0].append([c + [0, 0, .03], a1 + [0, 0, .022], a0 + [0, 0, .022]]); out[0].append([a0 + [0, 0, -.022], a0 + [0, 0, .022], a1 + [0, 0, .022], a1 + [0, 0, -.022]])
            for lay, (L0, L1, dz, wd) in enumerate(((.50, .98, 0., 1.), (.22, .44, -.016, .92))):
                for i in range(s.n):
                    u = i / (s.n - 1); b = r + (E - r) * (.35 + u / .42 * .65) if u < .42 else E + (T - E) * ((u - .42) / .58); dd = slerpv((.10 * (1 - k) + .05, -1, -.05), slerpv((.12, -1, -.03), (.90, -.42, -.12), k), u ** 1.25); dd = rot(dd, f_ * (.6 + u)) * G; ln = (L0 + (L1 - L0) * np.sin(min(1, u * 1.12) * 1.5708) ** .8) * (.80 + .20 * k) * q; ax = nz(T - r if k > .5 else np.array([g, 0, -.15])); nr = nz(np.cross(dd, ax)); nr = nr if nr[2] < 0 else -nr; sd = np.cross(nr, dd) * s.w * wd * (.55 + .45 * k); z0 = b + nr * (-.010 + dz * -1 + .0035 * (i % 3)); P_ = [z0 - sd * .30, z0 + dd * ln * .32 - sd * .55, z0 + dd * ln * .86 - sd * .50, z0 + dd * ln, z0 + dd * ln * .93 + sd * .38, z0 + dd * ln * .32 + sd * .52, z0 + sd * .30]
                    out[1 + lay].append(P_); out[1 + lay].append([p - nr * .004 for p in P_[::-1]])
        r_ = []
        for F_ in out:
            P_, T_, n0 = [], [], 0
            for f in F_: P_ += list(f); T_ += [(n0, n0 + i, n0 + i + 1) for i in range(1, len(f) - 1)]; n0 += len(f)
            P_ = np.array(P_) * s.k + o0; T_ = np.array(T_); r_.append((P_, T_))
        return r_
    def draw(s, a, pg, M, oid, flags):
        key = (round(float(a.wingk), 3), round(float(a.flap), 2))
        if s.last != key:
            s.last = key; s.me = []
            for P_, T_ in s.geo(*key): m = Mesh(P_, T_); fn = nz(np.cross(P_[T_[:, 1]] - P_[T_[:, 0]], P_[T_[:, 2]] - P_[T_[:, 0]])); N = np.zeros_like(P_); N[T_.ravel()] = np.repeat(fn, 3, 0); m.N = f4(N); m.A[:, 0] = f4(P_ @ [0, 1, 0]); m.A[:, 2] = 1; s.me.append(m)
        B = M[BN[s.bone]]
        for i, (m, mt) in enumerate(zip(s.me, s.ms)): q = m.copy(); q.P = f4(m.P @ B[:, :3].T + B[:, 3]); q.N = f4(m.N @ B[:, :3].T); pg.draw(q, mt, oid=oid + (s.oid + i) * 1000, flags=flags)
