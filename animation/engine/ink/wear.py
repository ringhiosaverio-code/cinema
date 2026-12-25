"""The tailor: clothes cut on the body, belts, straps, plates, hoods and hems."""
import numpy as np
from scipy.spatial import cKDTree
from .core import *; from .body import *; from .rig import *; from .hair import nz
from .face import MAP, SKQ, SKV, SUB, FT_, ISHEAD, poly, ss, catmull, _nb
# ---- where on the body: measured once on the neutral body, true for everyone
_X = _nb.V[SKV]; _WB = unpackw(D['wi'][SKV], D['ww'][SKV]); _z = {}
for _b_ in range(NB):
    _n = D['bones'][_b_]; _d = DRV[_b_][0]
    _k = 'arm' if _d.startswith(('arm', 'fore')) else 'hand' if _d.startswith('hand') else 'leg' if _d.startswith(('leg', 'shin')) else 'foot' if _d.startswith(('foot', 'toe')) else 'neck' if _d == 'neck' else 'head' if _d == 'head' else 'torso'
    _z.setdefault(_k, []).append(_b_)
WZ = {k: _WB[:, v].sum(1) for k, v in _z.items()}
def _along(b, a, c): h, t = b.h[BN[a]], b.h[BN[c]]; d = t - h; return h, d / (d @ d)
def _par(chain):
    r = np.zeros(len(_X)); best = np.full(len(_X), -1e9)
    for S in 'LR':
        sd = _X[:, 0] * (1 if S == 'L' else -1) > 0; v = np.zeros(len(_X)); 
        for i, (a, c, bones) in enumerate(chain):
            h, d = _along(_nb, a + '.' + S, c + '.' + S); w = _WB[:, [BN[x + '.' + S] for x in bones]].sum(1); v += w * (i + ((_X - h) * d).sum(1))
        tot = sum(_WB[:, [BN[x + '.' + S] for x in bones]].sum(1) for _, _, bones in chain); r = np.where(sd & (tot > .02), v / np.maximum(tot, .02), r)
    return r
_fing = [n[:-2] for n in BN if n.startswith(('finger', 'metacarpal')) and n.endswith('.L')]; _toes = [n[:-2] for n in BN if n.startswith('toe') and n.endswith('.L')]
TARM = _par([('upperarm01', 'lowerarm01', ['upperarm01', 'upperarm02']), ('lowerarm01', 'wrist', ['lowerarm01', 'lowerarm02']), ('wrist', 'finger3-1', ['wrist', *_fing])]); TLEG = _par([('upperleg01', 'lowerleg01', ['upperleg01', 'upperleg02']), ('lowerleg01', 'foot', ['lowerleg01', 'lowerleg02', 'foot', *_toes])])
_y0, _y1 = _nb.h[BN['upperleg01.L'], 1], _nb.h[BN['neck01'], 1]; VT = (_X[:, 1] - _y0) / (_y1 - _y0)                  # 0 hip joint, 1 root of the neck
ARMW = WZ['arm'] + WZ['hand']; LEGW = WZ['leg'] + WZ['foot']; CROTCH = _X[:, 1] < _y0 + .02
def zone(torso=None, arms=None, legs=None, neck=None, arm0=-9, leg0=-9, hands=False, feet=False):
    """boolean per coarse vertex. torso=(v0, v1); arms / legs: how far down (0 joint, 1 elbow or knee, 2 wrist or ankle)"""
    a = ARMW > .5; l = LEGW > .5; t = ~a & ~l & (WZ['head'] < .5); s = np.zeros(len(_X), bool)
    if torso is not None: s |= t & (VT >= torso[0]) & (VT <= torso[1]) & ((neck is not None) | (WZ['neck'] < .5)); s |= l & (VT >= torso[0]) & (torso[0] < .12)
    if neck is not None: s |= (WZ['neck'] >= .3) & (WZ['head'] < .55) & (_X[:, 1] < _nb.h[BN['neck01'], 1] + neck)
    if arms is not None: s |= a & (TARM <= arms) & (TARM >= arm0) & (hands | (WZ['hand'] < .75) | (arms > 2.05))
    if legs is not None: s |= l & (TLEG <= legs) & (TLEG >= leg0) & (feet | (WZ['foot'] < .6) | (legs > 2.05))
    return s
def fine(sel): return SUB.linear(sel.astype(float)[:, None])[:, 0]
TARMF, TLEGF, VTF, ARMF, LEGF = (SUB.linear(x[:, None])[:, 0] for x in (TARM, TLEG, VT, ARMW, LEGW)); XNF = SUB.smooth(_X); SRCF = np.stack([TARMF, TLEGF, VTF, ARMF, LEGF], 1); _zn = _nb.h[BN['neck01'], 2]
def trim(hem=None, sl=None, leg=None, neck=None, vee=None, open=None, arm0=None, leg0=None, waist=None, hole=None, wide=None):
    """where the scissors go. Heights in v, sleeves and legs in joints; returns metres of cloth left before the edge"""
    def f(x, s):
        ta, tl, v, aw, lw = s.T; d = np.full(len(x), 9.); m = lambda q: np.minimum(d, q); arm, lg = aw > .5, lw > .5; fr = x[:, 2] > _zn - .035
        if hem is not None: d = m(np.where(arm, 9, (v - hem) * .571))
        if waist is not None: d = m(np.where(arm, 9, (waist - v) * .571))
        if sl is not None: d = m(np.where(arm | (ta > .02) & (aw > .2), (sl - ta) * .25, 9))
        if arm0 is not None: d = m(np.where(arm, (ta - arm0) * .25, -1))
        if leg is not None: d = m(np.where(lg, (leg - tl) * .42, 9))
        if leg0 is not None: d = m(np.where(lg, (tl - leg0) * .42, -1))
        if neck is not None: vb, dr = neck; t = np.clip((x[:, 2] - _zn + .03) / .085, 0, 1); d = m(np.where(np.abs(x[:, 0]) < .16, (vb - dr * t * t * (3 - 2 * t) - v) * .571, 9))
        if vee is not None: v0, wd = vee; d = m(np.where(fr & ~arm, np.maximum(np.abs(x[:, 0]) - wd * np.clip((v - v0) / (.95 - v0), 0, 1.3), (v0 - v) * .571), 9))
        if hole is not None: r_, dz, dr = hole; d = m(np.where((v > .62) & (aw < .9), np.hypot(x[:, 0], np.where(x[:, 2] > _zn, (x[:, 2] - _zn) * .55 + np.minimum(0, (x[:, 1] - _y1 + dr)) * -1.0 * 0, (x[:, 2] - _zn) * 1.)) - r_ + np.where(x[:, 2] > _zn, np.clip((dr - (_y1 - x[:, 1])) * -.9, 0, 9), 0), 9))
        if wide is not None: d = m(wide + .016 * np.clip((v - .80) / .2, 0, 1) - np.abs(x[:, 0])) # a sleeveless edge, straight down from the shoulder
        if open is not None: d = m(np.where(fr & ~arm, np.abs(x[:, 0]) - np.interp(v, [0, .5, .95], open), 9))
        return d
    return f

class Cut: pass
def whole(q, least=10):
    """drop the crumbs: keep only pieces of cloth with enough patches"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    n = q.max() + 1; m = len(q); g = coo_matrix((np.ones(m * 4), (np.repeat(np.arange(m), 4), q.ravel())), (m, n)).tocsr(); _, l = connected_components(g @ g.T, False); return np.bincount(l)[l] >= least
def tesa(X, T, vi, n=45, lim=.026):
    """cloth does not sink into the hollows of a body: it is stretched from one high point to the next. h >= 0 along the normal, n steps"""
    from scipy.sparse import coo_matrix, diags
    m = len(X); e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]]); G = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (m, m)).tocsr(); G.data[:] = 1; G = diags(1 / np.maximum(1, np.asarray(G.sum(1))[:, 0])) @ G
    N = normals(f4(laplace(X, T, 12, .5)), i4(T)).astype(float); h = np.zeros(m); L = np.full(m, lim); p = _X[vi]
    L[(ARMW[vi] > .02) & (TARM[vi] < .42) & (N[:, 1] < .35)] = .004; L[(LEGW[vi] > .02) & (TLEG[vi] < .45) & (N[:, 0] * np.sign(p[:, 0]) < -.15)] = .002 # armpit and groin stay close
    for _ in range(n): Y = X + N * h[:, None]; h = np.clip(((G @ Y - X) * N).sum(1), 0, L)
    return X + N * laplace(h[:, None], T, 2, .5)
def shell(a, sel, off=.006, soft=6, folds=0., foldf=1., hem=.004, sub=True, cover=True, push=None, seed=0, joints=1., shoe=True, cut=None, pre=None, tese=None):
    """a garment cut on the body where sel is true. off: distance from the skin (number or function of cut data)"""
    b = a.b; qs = SKQ[sel[SKQ].all(1)]; qs = qs[whole(qs)]; vi = np.unique(qs); mp = np.full(len(SKV), -1); mp[vi] = np.arange(len(vi)); q = mp[qs]; X = b.V[SKV][vi]; T = tri2(q)
    if soft: X = laplace(X, T, soft, .5)
    if pre is not None: X = pre(X, T, vi)
    if tese is None: tese = (45, .026) if not callable(off) and np.ndim(off) == 0 and off >= .0065 else None
    if tese: X = tesa(X, T, vi, *tese)
    ft = np.clip((WZ['foot'][vi] - .35) * 3, 0, 1)
    if ft.max() > 0 and shoe: # toes disappear into a shoe
        lo = X[:, 1].min(); X2 = laplace(X, T, 36, .6, ft); N_ = normals(f4(X2), i4(T)); X = X2 + N_ * (.011 * ft)[:, None]; X[:, 1] = np.where(ft > .3, np.maximum(X[:, 1], lo - .001), X[:, 1])
    N = normals(f4(X), i4(T)); o = off(vi) if callable(off) else off; X = X + N * (np.asarray(o)[:, None] if np.ndim(o) else o); W = unpackw(D['wi'][SKV[vi]], D['ww'][SKV[vi]]); fl = flow(b, SKV[vi]); ta, tl = TARM[vi], TLEG[vi]; aw, lw = ARMW[vi], LEGW[vi]
    bend = np.maximum.reduce([np.exp(-((ta - 1) / .30) ** 2) * (aw > .5), np.exp(-((tl - 1) / .24) ** 2) * (lw > .5), np.exp(-(ta / .28) ** 2) * np.clip(aw * 2, .4, 1) * (np.abs(_X[vi, 0]) > .08), np.exp(-(tl / .22) ** 2) * (lw > .2), np.exp(-((ta - 1.85) / .16) ** 2) * (aw > .5) * .7, np.exp(-((tl - 1.85) / .16) ** 2) * (lw > .5) * .9, np.exp(-((VT[vi] - .32) / .16) ** 2) * (aw < .5) * (lw < .5) * .55]); bend = np.clip(.18 + bend, 0, 1) * joints
    if sub: S = Sub(q, len(vi)); Xn = S.smooth(_X[vi]); X = S.smooth(X); W = S.linear(W); fl, bend = (S.linear(x[:, None])[:, 0] for x in (fl, bend)); q = S.Q; src = S.linear(np.stack([ta, tl, VT[vi], aw, lw], 1))
    else: src = np.stack([ta, tl, VT[vi], aw, lw], 1)
    if cut is not None and sub:
        dd = cut(Xn, src); ok = dd > 1e-5; q2 = q[ok[q].all(1)]; use = np.zeros(len(X), bool); use[q2] = True; e = np.concatenate([q[:, [0, 1]], q[:, [1, 2]], q[:, [2, 3]], q[:, [3, 0]], q[:, [0, 2]], q[:, [1, 3]]]); e = np.concatenate([e, e[:, ::-1]]); e = e[use[e[:, 0]] & ~ok[e[:, 1]]]; dr = (dd[e[:, 0]] - dd[e[:, 1]]) / np.maximum(1e-6, np.linalg.norm(X[e[:, 0]] - X[e[:, 1]], axis=1)); o_ = np.argsort(dr); e = e[o_]; best = np.full(len(X), -1); best[e[:, 0]] = np.arange(len(e)); p = np.nonzero(best >= 0)[0]; n_ = e[best[p], 1]; k = np.clip(dd[p] / (dd[p] - dd[n_]), 0, 1)[:, None]; X0 = X; X = X.copy(); X[p] += (X[n_] - X[p]) * k; Xn[p] += (Xn[n_] - Xn[p]) * k; src[p] += (src[n_] - src[p]) * k; W[p] += (W[n_] - W[p]) * k; fl[p] += (fl[n_] - fl[p]) * k[:, 0]; q2 = crumbs(q2, X0, X); use = np.zeros(len(X), bool); use[q2] = True; v_ = np.nonzero(use)[0]; mp2 = np.full(len(X), -1); mp2[v_] = np.arange(len(v_)); X, W, fl, bend, src, Xn, q = X[v_], W[v_], fl[v_], bend[v_], src[v_], Xn[v_], mp2[q2]
        for l in loops(q):
            if len(l) > 9:
                for _ in range(4): X[l] = X[l] * .5 + (X[np.roll(l, 1)] + X[np.roll(l, -1)]) * .25
        edge = np.maximum(0, dd[v_])
    if sub: fl = laplace(fl[:, None], tri2(q), 14, .6)[:, 0]
    T = i4(tri2(q)); N = normals(f4(X), T)
    if folds: n = ridged(X, fl, foldf, seed); X = X + N * (n * bend * folds)[:, None]; N = normals(f4(X), T)
    if cut is not None and sub and off is not None: # near an edge the skin is still there: the cloth must stay over it
        _ = near(a, X[:1]) if not hasattr(a, 'kd') else 0; m = np.nonzero(edge < .06)[0]; d_, i_ = a.kd.query(X[m]); e = ((X[m] - a.X[i_]) * a.N[i_]).sum(1); lo = np.minimum(.0042, .75 * (np.mean(o) if np.ndim(o) else o)); up = np.maximum(0, lo - e) * (d_ < .03); dv = np.zeros_like(X); dv[m] = a.N[i_] * up[:, None]; dv = 1.4 * laplace(dv, T, 5, .5) if up.any() else dv; X = X + dv; N = normals(f4(X), T)
    nv = len(X); A = np.zeros((nv, 8), 'f4'); A[:, 0] = fl; A[:, 4:7] = 1; A[:, 7] = bend; lp = loops(q)
    if hem: # the thickness of the cloth, turned inwards: a band of its own, facing out of the edge
        Xs, Ws, As, Ns, Ts = [X], [W], [A], [N], [T]; c = nv
        for l in lp:
            k = len(l); i = np.arange(k); j = (i + 1) % k; t = nz(np.roll(X[l], -1, 0) - np.roll(X[l], 1, 0)); o = nz(np.cross(t, N[l]))
            for _ in range(3): o = nz(o * .5 + (np.roll(o, 1, 0) + np.roll(o, -1, 0)) * .25)
            dp = np.full(k, hem + .004)
            if hasattr(a, 'kd'): d_, i_ = a.kd.query(X[l]); e = ((X[l] - a.X[i_]) * a.N[i_]).sum(1); dp = np.where((e > 0) & (e < .017) & (d_ < .025), np.maximum(dp, e + .003), dp)
            for _ in range(4): dp = dp * .5 + (np.roll(dp, 1) + np.roll(dp, -1)) * .25
            nb = N[l].astype(float)
            for _ in range(10): nb = nz(nb * .5 + (np.roll(nb, 1, 0) + np.roll(nb, -1, 0)) * .25)
            Y = X[l] - nb * dp[:, None]; Xs += [X[l], Y]; Ws += [W[l], W[l]]; As += [A[l], A[l] * [1, 1, 1, 1, .8, .8, .8, 1]]; Ns += [o, o]; f = np.concatenate([np.stack([c + i, c + k + i, c + j], 1), np.stack([c + j, c + k + i, c + k + j], 1)]); V_ = np.concatenate([X[l], Y]); g = np.cross(V_[f[:, 1] - c] - V_[f[:, 0] - c], V_[f[:, 2] - c] - V_[f[:, 0] - c]); q_ = (g * np.concatenate([o, o])).sum(); Ts.append(f if q_ > 0 else f[:, ::-1]); c += 2 * k
        X, W, A, N, T = np.concatenate(Xs), np.concatenate(Ws), np.concatenate(As), np.concatenate(Ns), np.concatenate(Ts)
    A[:, 2] = ss(.05, .8, ao(X, N, T, 64, 512, .004)); r = Cut(); r.mesh = Mesh(X, T, N, X, A); r.wi, r.ww = packw(W); r.src = src; r.Xn = Xn if sub else _X[vi]; r.nv = nv; r.edges = lp; r.loops = [l for l in lp for _ in range(2 if hem else 1)]; r.sel = sel; r.bend = bend
    if cover: a.hide |= (fine(inner(sel)) > .5) & (True if cut is None else cut(XNF, SRCF) > .036)
    return r
def crumbs(q, X0, X):
    """take away the patches that the cut has turned over or squeezed to nothing, and those that hang by one side"""
    dg = lambda Y: np.cross(Y[q[:, 2]] - Y[q[:, 0]], Y[q[:, 3]] - Y[q[:, 1]]); a, b = dg(X0), dg(X); la, lb = np.linalg.norm(a, axis=1), np.linalg.norm(b, axis=1); q = q[((a * b).sum(1) > .35 * la * lb) & (lb > .06 * la)]
    for _ in range(4):
        e = np.sort(np.stack([q, np.roll(q, -1, 1)], 2).reshape(-1, 2), 1); _, inv, c = np.unique(e, axis=0, return_inverse=True, return_counts=True); nb = (c[inv.ravel()].reshape(-1, 4) == 1).sum(1)
        if not (nb >= 3).any(): break
        q = q[nb < 3]
    return q
def inner(sel, n=1):
    s = sel.copy(); e = np.concatenate([SKQ[:, [0, 1]], SKQ[:, [1, 2]], SKQ[:, [2, 3]], SKQ[:, [3, 0]]])
    for _ in range(n): bad = np.zeros(len(s), bool); m = s[e[:, 0]] != s[e[:, 1]]; bad[e[m].ravel()] = True; s = s & ~bad
    return s
def loops(q):
    e = np.concatenate([q[:, [0, 1]], q[:, [1, 2]], q[:, [2, 3]], q[:, [3, 0]]]); e = e[e[:, 0] != e[:, 1]]; k = np.sort(e, 1); _, i, c = np.unique(k, axis=0, return_index=True, return_counts=True); b = e[i[c == 1]]; nx = {}
    for x, y in b: nx[int(x)] = int(y)
    r = []
    while nx:
        s = next(iter(nx)); l = [s]; c = nx.pop(s)
        while c != s and c in nx: l.append(c); c = nx.pop(c)
        if len(l) > 3: r.append(np.array(l))
    return r
def _vn(p):
    f = np.floor(p).astype(int); u = p - f; u = u * u * (3 - 2 * u); h = lambda x, y, z: ((np.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453) % 1.); r = 0
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1): r = r + h(f[:, 0] + i, f[:, 1] + j, f[:, 2] + k) * (u[:, 0] if i else 1 - u[:, 0]) * (u[:, 1] if j else 1 - u[:, 1]) * (u[:, 2] if k else 1 - u[:, 2])
    return r
def ridged(X, fl, f=1., seed=0):
    """folds: long ridges across the limb, a little slanted"""
    c = X[:, 0] + X[:, 2] * .8; w = _vn(np.stack([fl * 9 * f, c * 7 * f, X[:, 1] * 3 + seed], 1)) - .5; n = _vn(np.stack([(fl + c * .35) * 21 * f + w * 1.6 + seed * 7.3, c * 5 * f, X[:, 2] * 6 * f], 1)); m = _vn(np.stack([(fl - c * .45) * 34 * f + w * 2 + seed * 3.1, c * 8 * f, X[:, 0] * 7 * f + 5], 1)); return (1 - np.abs(n * 2 - 1)) * .8 + (1 - np.abs(m * 2 - 1)) * .35 - .55
PIEGHE = dict(amp=.0045, base=.42, gain=6.5)
def sotto(a):
    """the lines of the body do not show through what is worn over it"""
    F_ = [f for f in a.extra if hasattr(f, 'k')]
    for p in a.parts if F_ else ():
        g = p[0]
        if getattr(g, 'bordo', None) is None: continue
        kd, ke = cKDTree(g.m.R[:g.n0]), cKDTree(g.bordo)
        for f in F_: d_, i_ = kd.query(f.P, distance_upper_bound=.045); f.k[np.isfinite(d_) & (ke.query(f.P)[0] > .008)] = 0
def put(a, c, m, oid=1, folds=None, **k):
    """wear it. A cloth (fold > 0) wrinkles where the joints bend"""
    m1 = m[0] if isinstance(m, (list, tuple)) else m; f = float(m1[41]) if folds is None else folds
    if f > .05 and m1[0] not in (1, 12, 18) and getattr(c, 'nv', 0): m = [q.copy() for q in m] if isinstance(m, (list, tuple)) else m.copy(); [q.__setitem__(41, min(1.2, .35 + .75 * float(q[41]))) for q in (m if isinstance(m, list) else [m]) if q[41] > .05]
    if getattr(c, 'nv', 0): # what goes under lies flat
        kd = None
        for pt, *_ in a.parts:
            if pt.folds is None: continue
            kd = kd or cKDTree(c.mesh.R[:c.nv]); n0 = pt.folds['n0']; R0, N0 = pt.m.R[:n0], pt.m.N[:n0]; d_, i_ = kd.query(R0, distance_upper_bound=.045); q = np.isfinite(d_); up = np.zeros(n0); up[q] = ((c.mesh.R[i_[q]] - R0[q]) * N0[q]).sum(1); u_ = q & (up > .0005); pt.folds = dict(pt.folds, pat=f4(np.where(u_, 0, pt.folds['pat'])), val=f4(np.where(u_, 0, pt.folds['val'])))
            in_ = i_[q & (up <= .0005)]; c.flat_ = np.union1d(getattr(c, 'flat_', np.zeros(0, int)), in_)
    if getattr(c, 'nv', 0) and len(c.edges): # nobody sees the shirt where the jacket is: take it away there, so it can never come through
        nb = c.mesh.R[np.concatenate(c.edges)]; nR, nN = c.mesh.R[:c.nv], c.mesh.N[:c.nv]
        def under(pt, R1, N1, bd): # drop what of pt lies inside the garment (R1, N1), away from its hems
            kd, ke = cKDTree(R1), cKDTree(bd); g = pt if isinstance(pt, Mesh) else pt.m; R0 = g.R; d_, i_ = kd.query(R0, distance_upper_bound=.040); q = np.isfinite(d_); v = (R0[q] - R1[i_[q]]).astype(float); n_ = N1[i_[q]].astype(float); s_ = (v * n_).sum(1); ins = np.zeros(len(R0), bool); ins[q] = s_ < .018; far = ke.query(R0)[0]
            up = np.where((np.linalg.norm(v - n_ * s_[:, None], axis=1) < .013) & (s_ > -.0045), np.minimum(s_ + .0045, .022), 0); dP = np.zeros((len(R0), 3)); dP[q] = -n_ * up[:, None]; same = g.R is g.P; g.P = f4(g.P + dP); g.R = g.P if same else f4(g.R + dP) # tucked in: the inner layer goes under the outer one
            ins &= far > .040; ok = ~ins[g.T].all(1)
            if ok.sum() > 20 and not ok.all(): g.G = g.G[ok] if len(g.G) == len(ok) else g.G[:int(ok.sum())]; g.T = i4(g.T[ok])
        for pt, mt, *_ in a.parts: # who is inside is measured, not guessed from the order of dressing
            if getattr(pt, 'bordo', None) is None: continue
            d_, i_ = cKDTree(nR).query(pt.m.R[:pt.n0], distance_upper_bound=.040); q = np.isfinite(d_)
            if q.sum() < 30: continue
            if np.median(((pt.m.R[:pt.n0][q] - nR[i_[q]]) * nN[i_[q]]).sum(1)) < 0: under(pt, nR, nN, nb)
            else: under(c.mesh, pt.m.R[:pt.n0], pt.m.N[:pt.n0], pt.bordo)
    a.add(c.mesh, c.wi, c.ww, m, oid, **k)
    if getattr(c, 'nv', 0) and len(c.edges): a.parts[-1][0].bordo, a.parts[-1][0].n0 = nb, c.nv
    if f > .05 and m1[0] not in (1, 12, 18) and getattr(c, 'nv', 0):
        n = c.nv; own = np.concatenate([np.arange(n)] + [np.r_[l, l] for l in c.edges]).astype('i4') if len(c.mesh.P) > n else np.arange(n, dtype='i4')
        if len(own) == len(c.mesh.P): T_ = c.mesh.T[(c.mesh.T < n).all(1)]; fl_ = np.ones(n); fl_[getattr(c, 'flat_', np.zeros(0, int)).astype(int)] = 0; fl_ = laplace(fl_[:, None], T_, 3, .5)[:, 0] * fl_; a.parts[-1][0].folds = dict(n0=n, pat=f4(fl_), val=f4(fl_), own=own, amp=PIEGHE['amp'] * min(1.25, f) * a.b.height / 1.75, base=PIEGHE['base'], gain=PIEGHE['gain'])
    return c

def near(a, P_, k=4, src=None):
    """weights of the closest skin"""
    if not hasattr(a, 'kd'): a.kd = cKDTree(a.X); a.kw = unpackw(*_AW())
    d, i = a.kd.query(P_, k=k); w = 1 / (d + 1e-3) ** 2; w /= w.sum(1, keepdims=True); return packw((a.kw[i] * w[:, :, None]).sum(1))
def _AW(): from .actor import _W; return _W
def slab(P_, U, w, th, N=None, closed=False, flat=False):
    """a strap: path P (n x 3), outward U, half width w, thickness th -> box section with its own normals"""
    P_ = np.asarray(P_, float); n = len(P_); t = np.gradient(P_, axis=0) if not closed else np.roll(P_, -1, 0) - np.roll(P_, 1, 0); t = nz(t); U = nz(U - t * (U * t).sum(1, keepdims=True)); s = nz(np.cross(t, U)); w = np.broadcast_to(w, n)[:, None]; R = [P_ + s * w * a + U * h for a, h in ((-1, 0), (-1, th), (1, th), (1, 0))]; ms = []; L_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))]); idx = np.arange(n if closed else n - 1); nx = (idx + 1) % n
    for (i, j, nn) in ((0, 1, -s), (1, 2, U), (2, 3, s)):
        X = np.concatenate([R[i], R[j]]); T = np.concatenate([np.stack([idx, idx + n, nx], 1), np.stack([nx, idx + n, nx + n], 1)]); m = Mesh(X, T, np.concatenate([nn, nn])); 
        c = np.cross(X[T[0, 1]] - X[T[0, 0]], X[T[0, 2]] - X[T[0, 0]]); 
        if c @ nn[idx[0]] < 0: m.T = i4(m.T[:, ::-1])
        m.A[:, 0] = np.concatenate([L_, L_]); m.A[:, 1] = np.concatenate([np.zeros(n), np.ones(n)]); ms.append(m)
    if not closed:
        for e, g in ((0, -1), (n - 1, 1)): X = np.array([R[k][e] for k in range(4)]); T = np.array([[0, 1, 2], [0, 2, 3]]); nn = t[e] * g; c = np.cross(X[1] - X[0], X[2] - X[0]); m = Mesh(X, T if c @ nn > 0 else T[:, ::-1], np.tile(nn, (4, 1))); ms.append(m)
    return join(ms)
def slice_(P_, T, o, n):
    """the outline where a plane cuts a mesh: the longest loop, ordered"""
    d = (P_ - o) @ n; s = d[T]; r = []
    for a, b in ((0, 1), (1, 2), (2, 0)): m = (s[:, a] > 0) != (s[:, b] > 0); k = s[:, a] / np.where(m, s[:, a] - s[:, b], 1); r.append((m, P_[T[:, a]] + (P_[T[:, b]] - P_[T[:, a]]) * k[:, None]))
    pts = np.concatenate([p[m] for m, p in r]); return pts
def ring(a, bone_y=None, v=None, w=.025, th=.008, off=.008, tilt=0., src=None, n=72, zoff=0.):
    """a belt round the trunk at torso height v (0 hip, 1 neck)"""
    b = a.b; y = b.h[BN['upperleg01.L'], 1] + v * (b.h[BN['neck01'], 1] - b.h[BN['upperleg01.L'], 1]); X, T = (a.X, FT_) if src is None else (src.mesh.P, src.mesh.T); m = (ARMF if src is None else np.pad(src.src[:, 3], (0, len(X) - len(src.src)), constant_values=1)) < .5; T = T[m[T].all(1)]; nn = np.array([0, np.cos(np.radians(tilt)), np.sin(np.radians(tilt))]); p = slice_(np.asarray(X, float), T, np.array([0, y, zoff]), nn); c = np.array([p[:, 0].mean(), 0, (p[:, 2].min() + p[:, 2].max()) / 2]); th_ = np.arctan2(p[:, 0] - c[0], p[:, 2] - c[2]); r = np.hypot(p[:, 0] - c[0], p[:, 2] - c[2]); g = np.linspace(-np.pi, np.pi, n, endpoint=False); R = np.array([r[np.abs((th_ - q + np.pi) % (2 * np.pi) - np.pi) < .16].max(initial=0) for q in g]); R = np.where(R <= 0, np.median(r), R)
    for _ in range(3): R = np.maximum(R, (np.roll(R, 1) + np.roll(R, -1)) / 2)
    d = np.stack([np.sin(g), np.zeros(n), np.cos(g)], 1); P_ = c + d * (R + off)[:, None]; P_[:, 1] = y - (P_[:, 2] - zoff) * nn[2] / nn[1]; return P_, d
def belt(a, v, m, w=.024, th=.007, off=.006, tilt=0., src=None, oid=2, buckle=None, **k):
    P_, d = ring(a, v=v, off=off, tilt=tilt, src=src); s = slab(P_, d, w, th, closed=True)
    if k.get('davanti') is not None: c_ = s.P[s.T].mean(1); z_ = P_[:, 2]; ok = c_[:, 2] > z_.min() + (z_.max() - z_.min()) * k['davanti']; s.G = s.G[ok] if len(s.G) == len(ok) else s.G; s.T = s.T[ok] # under a cloak that never opens behind
    a.add(s, *near(a, s.P), m, oid)
    if buckle: i = int(np.argmin(np.abs(np.arctan2(P_[:, 0], P_[:, 2])))); c = P_[i] + d[i] * (th + .002); bw, bh, mt = buckle; q = box(c, (bw, bh, .008)); a.add(q, *near(a, np.repeat(c[None], len(q.P), 0)), mt, oid + 1)
    return P_, d
def cuff(a, sel, m, off=.012, th=.006, soft=2, oid=2, **k): c = shell(a, sel, off, soft, hem=th, cover=False, **k); put(a, c, m, oid); return c
def limb(a, m, t, w=.02, off=.010, th=.004, leg=False, oid=2, sides=(1, -1), n=36, tilt=0., src=None):
    """a band round an arm (t: 0 shoulder, 1 elbow, 2 wrist) or a leg (0 hip, 1 knee, 2 ankle)"""
    b = a.b; ch = ('upperleg01', 'lowerleg01', 'foot') if leg else ('upperarm01', 'lowerarm01', 'wrist'); X = np.asarray(a.X, float); W_ = LEGF if leg else ARMF
    for g in sides:
        S = 'L' if g > 0 else 'R'; J_ = [b.h[BN[f'{c}.{S}']] for c in ch]; i = min(1, int(t)); o = J_[i] + (J_[i + 1] - J_[i]) * (t - i); ax = nz(J_[i + 1] - J_[i]); u = nz(np.cross(ax, [0, 0, 1.] if leg else [0, 1., 0])); 
        if tilt: ax = nz(ax + u * np.tan(np.radians(tilt))); u = nz(u - ax * (u @ ax))
        v = np.cross(ax, u); f = (W_ > .3) & (X[:, 0] * g > 0) & (np.linalg.norm(X - o, axis=1) < .17 * b.height / 1.75); T = FT_[f[FT_].all(1)]; p = slice_(X, T, o, ax) - o; x, y = p @ u, p @ v; k = np.hypot(x, y) < (.14 if leg else .10) * b.height / 1.75; x, y = x[k], y[k]; c = np.array([(x.min() + x.max()) / 2, (y.min() + y.max()) / 2]); th_ = np.arctan2(y - c[1], x - c[0]); r = np.hypot(x - c[0], y - c[1]); q = np.linspace(-np.pi, np.pi, n, endpoint=False); R = np.array([r[np.abs((th_ - z + np.pi) % (2 * np.pi) - np.pi) < .22].max(initial=0) for z in q]); R = np.where(R <= 0, np.median(r), R)
        for _ in range(2): R = np.maximum(R, (np.roll(R, 1) + np.roll(R, -1)) / 2)
        d = np.cos(q)[:, None] * u + np.sin(q)[:, None] * v; P_ = o + u * c[0] + v * c[1] + d * (R + off)[:, None]; s = slab(P_, d, w, th, closed=True); a.add(s, *near(a, s.P), m, oid)
def path_on(a, pts, src=None, off=.006, n=6, side=1, limit=None):
    """a line drawn on the trunk from the front (side 1) or the back (-1): points (x, v) -> surface points and normals"""
    b = a.b; y0, y1 = b.h[BN['upperleg01.L'], 1], b.h[BN['neck01'], 1]; X, N, T = (a.X, a.N, FT_) if src is None else (np.asarray(src.mesh.P, float), src.mesh.N, src.mesh.T); m = (ARMF if src is None else np.pad(src.src[:, 3], (0, len(X) - len(src.src)), constant_values=1)) < .75; ok = m & (N[:, 2] * side > -.1); tr = cKDTree(X[ok][:, :2]); XX, NN = X[ok], N[ok]; p = catmull(np.array([(x, y0 + v * (y1 - y0)) for x, v in pts]), n); d, i = tr.query(p, k=6); w = 1 / (d + 1e-3) ** 2; w /= w.sum(1, keepdims=True); z = (XX[i, 2] * w).sum(1); P_ = np.stack([p[:, 0], p[:, 1], z], 1); t3 = cKDTree(XX)
    for _ in range(2): d, i = t3.query(P_, k=5); w = 1 / (d + 2e-3) ** 2; w /= w.sum(1, keepdims=True); nn = nz((NN[i] * w[:, :, None]).sum(1)); P_ = P_ - nn * ((P_ - (XX[i] * w[:, :, None]).sum(1)) * nn).sum(1)[:, None]
    return P_ + nn * off, nn
def strap(a, pts, m, w=.018, th=.006, off=.006, src=None, side=1, oid=3): P_, N = path_on(a, pts, src, off, side=side); s = slab(P_, N, w, th); a.add(s, *near(a, s.P), m, oid); return s

def hullring(q, n=32, c=None):
    """the convex outline of 2D points, sampled by angle"""
    from scipy.spatial import ConvexHull
    h = q[ConvexHull(q).vertices]; c = h.mean(0) if c is None else c; g = np.linspace(0, 2 * np.pi, n, endpoint=False); d = np.stack([np.cos(g), np.sin(g)], 1); a, b = h - c, np.roll(h, -1, 0) - c; e = b - a; den = d[:, :1] * e[None, :, 1] - d[:, 1:] * e[None, :, 0]; t = (a[None, :, 0] * e[None, :, 1] - a[None, :, 1] * e[None, :, 0]) / np.where(np.abs(den) < 1e-12, 1e-12, den); s = (a[None, :, 0] * d[:, 1:] - a[None, :, 1] * d[:, :1]) / np.where(np.abs(den) < 1e-12, 1e-12, den); ok = (t > 0) & (s >= -1e-6) & (s <= 1 + 1e-6); return c + d * np.where(ok, t, 0).max(1)[:, None]
def shoes(a, m, off=.008, sole='#2a2422', oid=5, heel=.0, toe=.018, top=.045, soleh=.018, n=32, paint=None, solo='LR'):
    """a shoe on a last: hulls of the foot, slice by slice, so that toes are never seen"""
    b = a.b; V_ = b.V[SKV]; s_ = b.height / 1.75; y0 = V_[(WZ['foot'] > .5)][:, 1].min()
    for S, g in [q for q in (('L', 1), ('R', -1)) if q[0] in solo]:
        f = (WZ['foot'] > .3) & (_X[:, 0] * g > 0) & (V_[:, 1] < b.h[BN[f'foot.{S}'], 1] + top * s_); X = V_[f]; ax = b.h[BN[f'toe2-1.{S}']] - b.h[BN[f'foot.{S}']]; ax[1] = 0; ax /= np.linalg.norm(ax); sd = np.cross([0, 1, 0], ax); L_ = np.stack([X @ sd, X[:, 1]], 1); t = X @ ax; t0, t1 = t.min(), t.max(); R = []
        for u in np.linspace(.03, .985, 15):
            tt = t0 + (t1 - t0) * u; k = np.abs(t - tt) < .016 * s_; k = k if k.sum() > 6 else np.abs(t - tt) < .03 * s_; q = L_[k]; q = np.concatenate([q, q * [1, 0] + [0, y0]]); c = np.array([(q[:, 0].min() + q[:, 0].max()) / 2, y0 + (q[:, 1].max() - y0) * .42]); r = hullring(q, n, c); d = nz(r - c); r = r + d * off; r[:, 1] = np.maximum(r[:, 1], y0 - .001); R.append((tt, c, r))
        P_ = []; r0, r1 = R[0], R[-1]
        for e, k in ((-.012, .55), (-.0095, .82), (-.004, .96)): P_.append((r0[0] + e - off * .5, r0[1], r0[1] + (r0[2] - r0[1]) * k))
        P_ += R
        for e, k in ((.35, .95), (.7, .80), (.92, .55), (1., .2)): P_.append((r1[0] + toe * e, r1[1], r1[1] + (r1[2] - r1[1]) * [k, k ** .6] - [0, .0]))
        Y = np.array([r for _, _, r in P_]); T_ = np.array([t_ for t_, _, _ in P_])
        for _ in range(2): Y[1:-1] = Y[1:-1] * .5 + (Y[:-2] + Y[2:]) * .25
        Y = np.maximum(Y, [-9, y0 - .001]); G = sd * Y[:, :, :1] + ax * T_[:, None, None]; G[:, :, 1] = Y[:, :, 1]; c = G.mean((0, 1)); mm = grid(G, closed_v=True); 
        if ((mm.P - c) * mm.N).sum() < 0: mm = grid(G, closed_v=True, flip=True)
        cap = Mesh(np.concatenate([G[-1], G[-1].mean(0)[None]]), np.array([[i, (i + 1) % n, n] for i in range(n)])); cap = cap if cap.N[-1] @ ax > 0 else Mesh(cap.P, cap.T[:, ::-1]); c2 = Mesh(np.concatenate([G[0], G[0].mean(0)[None]]), np.array([[i, (i + 1) % n, n] for i in range(n)])); c2 = c2 if c2.N[-1] @ ax < 0 else Mesh(c2.P, c2.T[:, ::-1]); mm = join([mm, cap, c2]); paint and paint(mm, mm.P @ sd - c @ sd, np.interp(mm.P @ ax, T_, Y[:, :, 1].max(1)) - mm.P[:, 1], mm.P @ ax); wr = near(a, mm.P * [1, 1, 1] + [0, 0, 0], 6); mm.A[:, 0] = f4(mm.P @ ax); a.add(mm, *wr, m, oid)
        h = np.array([[r[:, 0].min(), r[:, 0].max()] for r in Y]); o = np.concatenate([np.stack([h[:, 0] - .004, T_], 1), np.stack([h[:, 1] + .004, T_], 1)[::-1]]); o = np.vstack([o]); q2 = hullring(o, 48); d = nz(q2 - q2.mean(0)); lv = [(y0 + soleh, -.003), (y0 + soleh, .003), (y0 + soleh * .4, .004), (y0 - .003, .001)]; Z = np.stack([sd * (q2[:, :1] + d[:, :1] * o_) + ax * (q2[:, 1:] + d[:, 1:] * o_) + np.array([0, y, 0]) for y, o_ in lv]); r = grid(Z, closed_v=True); r = r if (r.N * (r.P - Z.mean((0, 1)))).sum() > 0 else grid(Z, closed_v=True, flip=True)
        a.add(r, *near(a, np.maximum(r.P, [-9, y0 + .02, -9]), 6), mat('flat', sole, black=.1), oid + 60)
    a.hide |= fine((WZ['foot'] > .6) & (((_X[:, 0] > 0) & ('L' in solo)) | ((_X[:, 0] < 0) & ('R' in solo)))) > .5
def boots(a, m, top=1.35, off=.010, sole='#2a2422', oid=5, soft=4, joints=.5, m2=None, **k):
    c = put(a, shell(a, zone(legs=2.14, leg0=top - .15, feet=True), off, soft, joints=joints, shoe=False, cut=trim(leg=2.05, leg0=top)), m, oid); shoes(a, m2 or m, off * .8, sole, oid, **k); return c
def laplace_ring(h, n):
    for _ in range(n): h = h * .5 + (np.roll(h, 1, 0) + np.roll(h, -1, 0)) * .25
    return h

# ---- solids
def box(c, h, R=None, bevel=0):
    """box with hard edges: centre, half sizes"""
    P_, N, T = [], [], []
    for ax in range(3):
        for s in (-1, 1): n = np.zeros(3); n[ax] = s; u = np.zeros(3); u[(ax + 1) % 3] = 1; v = np.cross(n, u); k = len(P_); [P_.append(n * h[ax] + u * h[(ax + 1) % 3] * x + v * h[(ax + 2) % 3] * y) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; N += [n] * 4; T += [[k, k + 1, k + 2], [k, k + 2, k + 3]]
    P_, N = np.array(P_, float), np.array(N, float)
    if R is not None: P_, N = P_ @ np.asarray(R).T, N @ np.asarray(R).T
    m = Mesh(P_ + np.asarray(c, float), T, N); m.R = f4(P_); m.A[:, 0] = P_.sum(1); return m
def lathe(prof, n=32, axis='y', a0=0., a1=360., sharp=None, cap=False):
    """profile [(radius, height)...] turned round the axis. Repeat a point to get a hard edge"""
    p = np.asarray(prof, float); full = abs(a1 - a0) >= 359.9; g = np.radians(np.linspace(a0, a1, n + 1)); d = np.gradient(p, axis=0); k = len(p)
    for i in range(k):
        prv = p[i] - p[i - 1] if i else p[1] - p[0]; nx = p[i + 1] - p[i] if i + 1 < k else p[-1] - p[-2]
        if np.linalg.norm(prv) < 1e-9: d[i] = nx
        elif np.linalg.norm(nx) < 1e-9: d[i] = prv
        else: d[i] = prv / np.linalg.norm(prv) + nx / np.linalg.norm(nx)
    nn = np.stack([d[:, 1], -d[:, 0]], 1); nn = nn / np.maximum(1e-9, np.linalg.norm(nn, axis=1, keepdims=True)); s, c = np.sin(g), np.cos(g); X = np.stack([p[:, :1] * s, np.repeat(p[:, 1:], n + 1, 1), p[:, :1] * c], -1); N = np.stack([nn[:, :1] * s, np.repeat(nn[:, 1:], n + 1, 1), nn[:, :1] * c], -1); i, j = np.meshgrid(np.arange(k - 1), np.arange(n), indexing='ij'); a = (i * (n + 1) + j).ravel(); q = np.stack([a, a + 1, a + n + 2, a + n + 1], 1); T = tri2(q); X, N = X.reshape(-1, 3), N.reshape(-1, 3); m = Mesh(X, T, N); L_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); m.A[:, 0] = np.repeat(L_, n + 1); m.A[:, 1] = np.tile(np.linspace(0, 1, n + 1), k)
    if axis != 'y': Rm = {'x': np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]], float), 'z': np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float).T}[axis]; m.P, m.N, m.R = f4(m.P @ Rm.T), f4(m.N @ Rm.T), f4(m.R @ Rm.T)
    return m
def ball(c, r, n=12, sq=(1, 1, 1)): a = np.linspace(-np.pi / 2, np.pi / 2, n + 1); m = lathe(np.stack([np.cos(a), np.sin(a)], 1), n * 2); q = np.asarray(sq, float) * r; m.P = f4(m.P * q + np.asarray(c, float)); m.N = f4(nz(m.N / q)); m.R = m.P; return m
def grid(X, closed_u=False, closed_v=False, flip=False, N=None):
    """a sheet of points nu x nv x 3"""
    X = np.asarray(X, float); nu, nv = X.shape[:2]; i, j = np.meshgrid(np.arange(nu if closed_u else nu - 1), np.arange(nv if closed_v else nv - 1), indexing='ij'); i, j = i.ravel(), j.ravel(); q = np.stack([i * nv + j, i * nv + (j + 1) % nv, ((i + 1) % nu) * nv + (j + 1) % nv, ((i + 1) % nu) * nv + j], 1); q = q[:, ::-1] if flip else q; m = Mesh(X.reshape(-1, 3), tri2(q), None if N is None else np.asarray(N).reshape(-1, 3)); m.A[:, 0] = np.repeat(np.linspace(0, 1, nu), nv); m.A[:, 1] = np.tile(np.linspace(0, 1, nv), nu); m.q = q; return m
def tube(P_, r, n=8, cap=True):
    P_ = np.asarray(P_, float); k = len(P_); r = np.broadcast_to(r, k); t = nz(np.gradient(P_, axis=0)); u = np.cross(t[0], [0, 1, 0]); u = u if np.linalg.norm(u) > .1 else np.cross(t[0], [1, 0, 0]); U = [u / np.linalg.norm(u)]
    for i in range(1, k): v = U[-1] - t[i] * (U[-1] @ t[i]); U.append(v / np.linalg.norm(v))
    U = np.array(U); V_ = np.cross(t, U); a = np.linspace(0, 2 * np.pi, n, endpoint=False); N = U[:, None] * np.cos(a)[None, :, None] + V_[:, None] * np.sin(a)[None, :, None]; m = grid(P_[:, None] + N * r[:, None, None], closed_v=True, N=N); L_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))]); m.A[:, 0] = np.repeat(L_, n); return m
def place(m, p=(0, 0, 0), q=ID, s=1.): X = np.eye(4); X[:3, :3] = qmat(q) * np.asarray(s, float); X[:3, 3] = p; return m.xf(X)
