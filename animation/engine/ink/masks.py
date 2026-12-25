"""Things worn on the head: the steel face, the hood, helmets, the mirror, the sack."""
import numpy as np
from scipy.spatial import cKDTree
from .core import *; from .body import *; from .rig import *; from .hair import nz; from .face import MAP, poly, ss, catmull, ISHEAD
from .wear import *
def headframe(a): return a.b.h[BN['head']], a.b.height / 1.75
def smooth_depth(a, grow=6.):
    """the same, with every feature ironed out: a low polynomial through forehead, cheeks and jaw"""
    h, k = headframe(a); X = (a.X[ISHEAD > .5] - h) * 1000; N = a.N[ISHEAD > .5]; f = (N[:, 2] > .25) & (X[:, 1] > -88) & (X[:, 1] < 118) & ~((np.abs(X[:, 0]) < 24) & (X[:, 1] < 44) & (X[:, 1] > -50)) & ~((np.abs(X[:, 0]) < 52) & (np.abs(X[:, 1] - 36) < 13)); X = X[f]; B = lambda x, y: np.stack([np.ones_like(x), x * x, y, y * y, x * x * y, x ** 4, y ** 3, x * x * y * y, y ** 4], 1); s = 70.; c, *_ = np.linalg.lstsq(B(X[:, 0] / s, X[:, 1] / s), X[:, 2], rcond=None); return lambda p: B(p[:, 0] / s, p[:, 1] / s) @ c + grow
def front_depth(a, grow=6.):
    """a smooth z(x, y) in map millimetres over this actor's face"""
    h, k = headframe(a); X = (a.X[ISHEAD > .3] - h) * 1000; f = X[:, 2] > 5; X = X[f]; tr = cKDTree(X[:, :2])
    def z(p):
        d, i = tr.query(p, k=24); w = np.exp(-(d / 9.) ** 2) + 1e-9; return (X[i, 2] * w).sum(1) / w.sum(1) + grow
    return z
def heightfield(outline, holes, z, step=1.5):
    lo, hi = np.min(outline, 0) - step, np.max(outline, 0) + step; nx, ny = (int(round((hi[i] - lo[i]) / step)) + 1 for i in (0, 1)); gx, gy = np.meshgrid(np.linspace(lo[0], hi[0], nx), np.linspace(lo[1], hi[1], ny), indexing='ij'); p = np.stack([gx.ravel(), gy.ravel()], 1); sd = poly(p, outline)
    for h in holes: sd = np.minimum(sd, -poly(p, h))
    def g(q):
        s = poly(q, outline)
        for h in holes: s = np.minimum(s, -poly(q, h))
        return s
    for _ in range(2): e = .01; s0 = g(p); gr = np.stack([g(p + [e, 0]) - s0, g(p + [0, e]) - s0], 1) / e; m = np.abs(s0) < step * .72; p = np.where(m[:, None], p - gr * s0[:, None], p)
    s0 = g(p); i, j = np.meshgrid(np.arange(nx - 1), np.arange(ny - 1), indexing='ij'); i, j = i.ravel(), j.ravel(); q = np.stack([i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1], 1); c = g(p[q].mean(1)); q = q[(s0[q] > -.05).all(1) & (c > 0)]; v = np.unique(q); mp = np.full(len(p), -1); mp[v] = np.arange(len(v)); p = p[v]; q = mp[q]; return p, q, z(p)
def solid(p3, q, th=.003):
    """front skin, back skin and the rim between them"""
    T = tri2(q); N = normals(f4(p3), i4(T)); m = Mesh(p3, T, N); n = len(p3); back_ = Mesh(p3 - N * th, T[:, ::-1], -N); rims = []
    for l in loops(q): k = len(l); i = np.arange(k); j = (i + 1) % k; a, b = p3[l], p3[l] - N[l] * th; t = nz(np.roll(a, -1, 0) - np.roll(a, 1, 0)); o = np.cross(t, N[l]); X = np.concatenate([a, b]); Tr = np.concatenate([np.stack([i, i + k, j], 1), np.stack([j, i + k, j + k], 1)]); r = Mesh(X, Tr, np.concatenate([o, o])); c = np.cross(X[Tr[0, 1]] - X[Tr[0, 0]], X[Tr[0, 2]] - X[Tr[0, 0]]); r.T = r.T if c @ o[0] > 0 else i4(r.T[:, ::-1]); rims.append(r)
    r = join([m, back_] + rims); return r, m

STEEL = lambda **k: mat('metal', '#59636f', '#e6ebef', '#a3adb9', '#2b303c', p=(.35, .85, .0, 0, 0), rim=1.2, line=1.1, **k)
def doom_mask(a, m, dark=None, oid=6, scale=1., half=False): # half: only the right side of the face is still behind it
    h, k = headframe(a); z0 = smooth_depth(a, 9.); out = np.array([(0, 110), (26, 108), (48, 99), (63, 80), (71, 52), (73, 18), (69, -18), (60, -46), (44, -68), (24, -82), (0, -86)], float); out = np.vstack([out, out[-2:0:-1] * [-1, 1]]); eye = np.array([(13.5, 33.), (28, 30.5), (46.5, 33.5), (48.5, 42.), (31, 41.0), (14.0, 37.5)], float); mouth = np.array([(-19, -31.0), (19, -31.0), (20.5, -34), (17.5, -37.6), (-17.5, -37.6), (-20.5, -34)], float); holes = [eye, eye[::-1] * [-1, 1], mouth]
    def z(p):
        x, y = p[:, 0], p[:, 1]; ax = np.abs(x); b = z0(p); brow = 10. * np.exp(-((y - 46.5 - .17 * ax) / 7.5) ** 2) * ss(66, 48, ax); de = np.maximum(poly(p, eye), poly(p * [-1, 1], eye)); dm = poly(p, mouth)
        nose = np.clip(1 - ax / np.interp(y, [-12, -8, 40, 56], [15.5, 15.5, 7, 6]), 0, 1) * np.interp(y, [-16, -11, -5, 44, 58], [0, 13, 21, 5, 0]); socket = -7. * np.exp(-(np.minimum(0, de + 0) / 7.) ** 2) * (y < 47); rim = 1.7 * ss(-5.0, -3.2, dm) + 1.2 * ss(-4.6, -3.2, de) - 3.2 * np.exp(-(((ax - 0) / 26) ** 4 + ((y + 22) / 4.5) ** 2)); cheek = 6.5 * np.exp(-(((ax - 38) / 15) ** 2 + ((y - 8) / 13) ** 2)) - 4.5 * np.exp(-(((ax - 36) / 11) ** 2 + ((y + 22) / 14) ** 2)); chin = 7. * np.exp(-((x / 22) ** 2 + ((y + 66) / 12) ** 2)); return b + brow + nose + socket * .8 + rim + cheek + chin
    p, q, zz = heightfield(out, holes, z, 1.6); P3 = h + np.stack([p[:, 0], p[:, 1], zz], 1) / 1000 * scale; full, front = solid(P3, q); full, front = (keep_side(full, h), keep_side(front, h)) if half else (full, front); full.A[:, 2] = ss(.05, .7, ao(full.P, full.N, full.T, 80, 512, .002)); a.onhead(full, m, oid)
    # only the eyes are left of the man behind it
    f = (MAP[:, 2] > 10) & (ISHEAD > .4); ey = np.maximum(poly(MAP[:, :2], eye), poly(MAP[:, :2] * [-1, 1], eye)); a.hide |= f & (poly(MAP[:, :2], out) > 4) & (ey < -7) & ((MAP[:, 0] < 0) | (not half)); a.masked = True; hid = (MAP[:, 0] < 0) | (not half); a.A[:, 4:7] = np.where(((ISHEAD > .5) & hid & ~((MAP[:, 2] > 60) & (ey > -9)))[:, None], .06, a.A[:, 4:7]) * np.where(((ISHEAD > .5) & hid & (MAP[:, 2] > 60) & (ey < 1))[:, None], .45, 1)
    pz = lambda x, y, d=0.: h + np.array([x, y, float(z(np.array([[x, y]], float))[0]) + d]) / 1000 * scale; nr = lambda x, y: nz(np.array([-(pz(x + 1, y) - pz(x - 1, y))[2], -(pz(x, y + 1) - pz(x, y - 1))[2], .002]))
    riv = []
    for x, y in [(0, 101), (30, 97), (54, 80), (64, 54), (66, 20), (62, -16), (52, -44), (36, -64), (14, -76)]:
        for s_ in (((-1,) if x else ()) if half else (1, -1) if x else (1,)): c = pz(x * s_, y, .4); riv.append(ball(c, .0026, 6))
    a.onhead(join(riv), m, oid + 1)
    g = lambda pts, w: (np.array([pz(x, y, .5) for x, y in catmull(np.array(pts, float), 4)]), catmull(np.array(w, float)[:, None], 4)[:, 0].clip(0) / 1000); L2 = []
    for s_ in ((-1,) if half else (1, -1)): L2 += [g([(s_ * 15.2, -9.5), (s_ * 11, 10), (s_ * 7.2, 32), (s_ * 8.5, 45)], [.9, .6, .45, .1]), g([(s_ * 16, -9), (s_ * 9, -12.8), (s_ * 2, -11.5)], [.6, 1.1, .3]), g([(s_ * 20, 4), (s_ * 30, -8), (s_ * 34, -24), (s_ * 30, -46)], [.1, .7, .9, .1]), g([(s_ * 52, 30), (s_ * 58, 10), (s_ * 54, -18), (s_ * 42, -48)], [.1, .6, .6, .1]), g([(s_ * 6, 49), (s_ * 28, 54), (s_ * 52, 55)], [.3, 1., .15])]
    L2 += [g([(-20, -56), (0, -58), (20, -56)], [.1, .8, .1])]
    def lines(s, pg, M, oid_, flags):
        B = M[BN['head']]; to = nz(pg.eye - s.b.X[I['head']]) * .0015
        if (pg.eye - s.b.X[I['head']]) @ qr(s.b.G[I['head']], [0, 0, 1.]) > -.1:
            for P_, w in L2: pg.stroke(P_ @ B[:, :3].T + B[:, 3] + to, w * scale)
    a.extra.append(lines); a.mask_z = z; return a
def keep_side(m, h):
    """what is left of a mask broken down the middle: the right side of the face, a jagged edge"""
    edge = h[0] + .002 + .004 * np.sign(np.sin((m.P[:, 1] - h[1]) * 260)); ok = (m.P[:, 0] < edge)[m.T].all(1); q = m.copy(); q.T = m.T[ok]; q.G = m.G[ok]; return q
def shade_eyes(a, k=.35):
    """a face seen through a mask: skin in the dark"""
    a.A[:, 4:7] *= np.where((MAP[:, 2] > 20) & (ISHEAD > .5), k, 1)[:, None]; return a

def relax(Y, Q, w, n=12, a=None, su=.016):
    """irons the folds that turned over: every point drifts to the middle of its neighbours (w: how much), and stays outside the body"""
    E = np.unique(np.sort(np.concatenate([np.stack([Q[:, k], Q[:, (k + 1) % Q.shape[1]]], 1) for k in range(Q.shape[1])]), 1), axis=0); E = E[E[:, 0] != E[:, 1]]; c = np.zeros(len(Y)); np.add.at(c, E.ravel(), 1); w = np.broadcast_to(np.asarray(w, float), len(Y))[:, None]; tr = cKDTree(a.X) if a is not None else None
    for _ in range(n):
        s_ = np.zeros_like(Y); np.add.at(s_, E[:, 0], Y[E[:, 1]]); np.add.at(s_, E[:, 1], Y[E[:, 0]]); Y = Y + (s_ / np.maximum(c, 1)[:, None] - Y) * w
        if tr is not None: d, i = tr.query(Y); e = ((Y - a.X[i]) * a.N[i]).sum(1); Y = Y + a.N[i] * np.maximum(0, su - e)[:, None]
    return Y
def hood(a, m, inner, up=1., depth=1., oid=7, peak=.0, wide=1., front=78., low=-70., th=.006, folds=1., sq=1.):
    """a cowl: from the opening round the face to the back of the neck. millimetres on the head map"""
    h, k = headframe(a); nu, nv = 22, 44; ph = np.radians(np.linspace(-62, 242, nv)); s = np.linspace(0, 1, nu); X = np.zeros((nv, nu, 3))
    for i, f in enumerate(ph):
        c, sn = np.cos(f), np.sin(f); c, sn = (np.sign(c) * abs(c) ** sq, abs(sn) ** sq) if sn > 0 else (c, sn); open_ = np.array([86 * wide * c, 34 + (104 * up if sn > 0 else 112) * sn + peak * max(0, sn) ** 8 * 12, front + 26 * max(0, sn) ** 1.5 - 34 * max(0, -sn)]); 
        for j, t in enumerate(s):
            a_ = t * 1.42; r = max(0, np.cos(min(1.5708, t * 1.5708))) ** .55 if t < 1 else 0.; bulge = 1 + .20 * np.sin(min(1, t * 2.2) * np.pi / 2) * (1 if t < .5 else 1); z_ = open_[2] - (open_[2] + 122 * depth) * np.sin(min(np.pi / 2, a_ * 1.08)); x = open_[0] * r * bulge; y = 36 + (open_[1] - 36) * (r * bulge if sn > 0 else 1 + .22 * t) - 10 * t; f_ = folds * (4.2 * np.sin(f * 7 + t * 4) * t * (1 - t) * 4 + 2.4 * np.sin(f * 15 + 2 + t * 2) * np.sin(t * 3.14)); X[i, j] = [x + c * f_, y + sn * f_, z_]
    X = h + X / 1000 * k; g = grid(X, flip=False); S_ = Sub(g.q, len(g.P)); Y = S_.smooth(X.reshape(-1, 3)); d_ = np.linalg.norm(Y - X[ph.searchsorted(np.pi / 2), -1], axis=1) / k; Y = relax(Y, S_.Q, .5 * ss(.045, .015, d_) * (abs(Y[:, 0] - h[0]) > .0016 * k), 14); t_ = S_.linear(np.stack([np.repeat(np.linspace(0, 1, nv), nu), np.tile(s, nv)], 1)); sm = np.nonzero((t_[:, 1] > .999) & (abs(Y[:, 0] - h[0]) < .002))[0]; Y[sm, 0] = h[0]; p_ = X[ph.searchsorted(np.pi / 2), -1].copy(); p_[0] = h[0]; Y[sm[np.linalg.norm(Y[sm] - p_, axis=1) < .0015]] = p_; l_, r_ = sm[t_[sm, 0] < .5], sm[t_[sm, 0] >= .5]; e_, j_ = cKDTree(Y[r_]).query(Y[l_]); Y[l_[e_ < .0015]] = Y[r_[j_[e_ < .0015]]]; T = i4(tri2(S_.Q)); N = normals(f4(Y), T); 
    if ((Y - (h + [0, .04, -.01])) * N).sum() < 0: T = i4(T[:, ::-1]); N = -N; S_.Q = S_.Q[:, ::-1]
    full, _ = solid(Y, S_.Q, th); u = S_.linear(np.stack([np.repeat(np.linspace(0, 1, nv), nu), np.tile(s, nv)], 1)); n = len(Y); full.A[:, 7] = .5
    q_ = (full.P - h) / k * 1000; q_ = (np.arange(len(q_)) >= 2 * n) & (abs(q_[:, 0]) < 8) & (q_[:, 2] < -60); full.T = full.T[~q_[full.T].all(1)]; i_ = np.arange(len(T), 2 * len(T)); i_ = i_[(d_[full.T[i_] - n] < .040).all(1)]; full.T[i_] = full.T[i_][:, :1] # no hem where the two halves meet behind the head
    w_ = ss(.034, .012, d_)[:, None]; m_ = nz(full.N[:n][(d_ > .014) & (d_ < .030)].sum(0)); full.N[:n] = nz(full.N[:n] * (1 - w_) + m_ * w_)
    full.A[:n, 0] = u[:, 0] * .5 * (1 - w_[:, 0]) + .25 * w_[:, 0]; full.A[n:2 * n, 0] = u[:, 0] * .5; full.A[:, 2] = ss(.02, .6, ao(np.concatenate([full.P, a.X]), np.concatenate([full.N, a.N]), np.concatenate([full.T, FT_ + len(full.P)]), 80, 512, .004)[:len(full.P)]); full.A[:n, 2] = full.A[:n, 2] * (1 - w_[:, 0]) + full.A[:n, 2][(d_ > .014) & (d_ < .030)].mean() * w_[:, 0]; G = np.zeros(len(full.T), 'i4'); G[len(T):2 * len(T)] = 1; full.G = G; bi = np.zeros((len(full.P), 3), 'i4'); bi[:] = [BN['head'], BN['neck01'], BN['spine01']]; y = (full.P[:, 1] - h[1]) / k; w = ss(.0, -.10, y); bw = np.stack([1 - w, w * .5, w * .5], 1); a.add(full, bi, bw, [m, inner], oid); return full
def cowl(a, m, r0=.085, r1=.21, drop=.07, th=.02, oid=8, n=64, folds=.01, y=.02, front=.02, inner=None, su=.016, iron=0):
    """the heap of cloth on the shoulders"""
    b = a.b; c = b.h[BN['neck01']] + [0, y, 0]; k = b.height / 1.75; nu = 9; g = np.linspace(0, 2 * np.pi, n, endpoint=False); X = np.zeros((nu, n, 3)); sh = abs(b.h[BN['upperarm01.L'], 0]) / .188
    for i in range(nu):
        t = i / (nu - 1); r = r0 + (r1 - r0) * t; fo = folds * np.sin(g * 9 + t * 5) * t + folds * .8 * np.sin(g * 17 + 1.3 - t * 3) * t + .010 * np.sin(t * 9.4) * (1 - t * .5); ry = .78 + .06 * t; X[i] = np.stack([np.sin(g) * (r + fo) * sh * k, np.full(n, .045 * np.sin((1 - t) * 1.6) - drop * t ** 1.5 * (1 + .5 * np.cos(g) * t)) * k + 0 * g, np.cos(g) * (r + fo) * ry * k + front * t * k * np.cos(g)], 1) + c
    m0 = grid(X, closed_v=True); S_ = Sub(m0.q, len(m0.P)); Y = S_.smooth(m0.P); 
    d, i = cKDTree(a.X).query(Y); e = ((Y - a.X[i]) * a.N[i]).sum(1); Y = Y + a.N[i] * np.maximum(0, su - e)[:, None]; Y = relax(Y, S_.Q, .5 * (S_.linear(np.repeat(np.linspace(0, 1, nu), n)[:, None])[:, 0] < .999), iron, a, su) if iron else Y; T = i4(tri2(S_.Q)); N = normals(f4(Y), T)
    if N[:, 1].mean() < 0: S_.Q = S_.Q[:, ::-1]
    full, _ = solid(Y, S_.Q, th * .5); full.A[:, 7] = .7; full.A[:, 0] = np.linspace(0, 1, len(full.P)) * 0 + np.arctan2(full.P[:, 0], full.P[:, 2]) * .12; full.A[:, 2] = ss(.02, .7, ao(full.P, full.N, full.T, 64, 512, .004));
    if iron: # both skins of the cloth follow the body as one, and smoothly: the lining never comes out
        from .wear import packw; from scipy.sparse import coo_matrix
        near(a, Y[:1]); d, i = a.kd.query(Y, k=8); w = 1 / (d + 1e-3) ** 2; w /= w.sum(1, keepdims=True); D = (a.kw[i] * w[:, :, None]).sum(1); E = np.concatenate([S_.Q[:, [q, (q + 1) % 4]] for q in range(4)]); E = np.concatenate([E, E[:, ::-1]]); A = coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (len(Y),) * 2).tocsr(); c_ = np.asarray(A.sum(1))
        for _ in range(30): D = .5 * D + .5 * (A @ D) / c_
        bi, bw = packw(D); j = cKDTree(Y).query(full.P)[1]; j[:len(Y)] = j[len(Y):2 * len(Y)] = np.arange(len(Y)); a.add(full, bi[j], bw[j], m, oid); return full
    a.add(full, *near(a, full.P, 8), m, oid); return full
