"""Cloaks, skirts, blankets: sheets with weight, simulated for a whole shot."""
import numpy as np, ctypes as ct
from .core import L, P, vp, ci, cf, f4, i4, Mesh, skin, normals
from .body import *; from .rig import *; from .hair import nz
L.cloth_step.argtypes = [ci, vp, vp, vp, vp, ci, vp, vp, vp, ci, vp, vp, cf, vp, vp, cf, cf, cf, cf, cf, cf, ci, ci, ci, vp]
# body as tapered capsules: joint, bone end, radii (in metres on a 1.75 m body), sideways offset
def capsules(b, fat=1.):
    k = b.height / 1.75 * fat; h = lambda n: b.h[BN[n]]; r = []
    def c(b0, p0, r0, b1, p1, r1): r.append((BN[b0], np.asarray(p0, float), r0 * k, BN[b1], np.asarray(p1, float), r1 * k))
    X = b.V; tor = np.unique(quads('body')); 
    def half(y, lim=.2): m = np.abs(X[tor, 1] - y) < .02; p = X[tor][m]; p = p[np.abs(p[:, 0]) < lim * k]; return np.abs(p[:, 0]).max(), p[:, 2].min(), p[:, 2].max()
    for n, bn, lim in (('spine05', 'spine05', .2), ('spine04', 'spine04', .2), ('spine03', 'spine03', .2), ('spine02', 'spine02', .19), ('spine01', 'spine01', .17)):
        y = (h(n)[1] + b.t[BN[n]][1]) / 2 if n != 'spine05' else h('upperleg01.L')[1] + .03; w, z0, z1 = half(y, lim); rad = (z1 - z0) / 2; x = max(.001, w - rad); r.append((BN[bn], np.array([-x, y, (z0 + z1) / 2]), rad, BN[bn], np.array([x, y, (z0 + z1) / 2]), rad))
    y = b.h[BN['neck01'], 1]; c('neck01', h('neck01') + [0, -.02, .0], .062, 'neck03', h('neck03'), .058); hd = h('head'); c('head', hd + [0, .075 * k, -.012], .092, 'head', hd + [0, .05 * k, .025], .078)
    def rad(p, ax, S, lim, q=93): # how thick is the limb here
        ax = nz(np.asarray(ax, float)); sd = 1 if S == 'L' else -1; Y = X[tor]; m = Y[:, 0] * sd > .0; Y = Y[m]; e = Y - p; t = e @ ax; r_ = np.linalg.norm(e - t[:, None] * ax, axis=1); f = (np.abs(t) < .022 * k) & (r_ < lim * k); return float(np.percentile(r_[f], q)) / k if f.sum() > 5 else lim * .5
    for S, g in (('L', 1), ('R', -1)):
        P = {n: h(f'{n}.{S}') for n in ('upperarm01', 'lowerarm01', 'wrist', 'upperleg01', 'lowerleg01', 'foot')}; A_, F_, T_, C_ = P['lowerarm01'] - P['upperarm01'], P['wrist'] - P['lowerarm01'], P['lowerleg01'] - P['upperleg01'], P['foot'] - P['lowerleg01']; at = lambda a_, d_, u: a_ + d_ * u
        c(f'clavicle.{S}', h(f'clavicle.{S}') + [0, -.01, -.02], .06, f'upperarm01.{S}', P['upperarm01'], .066); c(f'upperarm02.{S}', at(P['upperarm01'], A_, .3), rad(at(P['upperarm01'], A_, .35), A_, S, .085), f'lowerarm01.{S}', P['lowerarm01'], rad(P['lowerarm01'], A_, S, .07)); c(f'lowerarm01.{S}', at(P['lowerarm01'], F_, .15), rad(at(P['lowerarm01'], F_, .2), F_, S, .07), f'wrist.{S}', P['wrist'], rad(P['wrist'], F_, S, .05)); c(f'wrist.{S}', P['wrist'], .034, f'wrist.{S}', h(f'finger3-2.{S}'), .026)
        c(f'upperleg01.{S}', at(P['upperleg01'], T_, .12), min(.13, rad(at(P['upperleg01'], T_, .25), T_, S, .15)), f'lowerleg01.{S}', P['lowerleg01'], rad(P['lowerleg01'], T_, S, .10)); c(f'lowerleg01.{S}', at(P['lowerleg01'], C_, .25), rad(at(P['lowerleg01'], C_, .3), C_, S, .10), f'foot.{S}', P['foot'], .048); c(f'foot.{S}', P['foot'] + [0, -.03, -.02], .044, f'foot.{S}', h(f'toe3-1.{S}'), .036)
    # nothing falls between the legs: bridges from one to the other
    for bn, n0, n1, us, rad in (('upperleg01', 'upperleg01', 'lowerleg01', (.3, .6, .9), .070), ('lowerleg01', 'lowerleg01', 'foot', (.2, .5, .85), .050)):
        for u in us:
            pL, pR = (h(f'{n0}.{S}') * (1 - u) + h(f'{n1}.{S}') * u for S in 'LR'); r.append((BN[bn + '.L'], pL, rad * k, BN[bn + '.R'], pR, rad * k))
    return r
def capspos(cp, M):
    o = np.empty((len(cp), 8), 'f4')
    for i, (b0, p0, r0, b1, p1, r1) in enumerate(cp): o[i, :3] = M[b0][:, :3] @ p0 + M[b0][:, 3]; o[i, 3] = r0; o[i, 4:7] = M[b1][:, :3] @ p1 + M[b1][:, 3]; o[i, 7] = r1
    return o
def piega_(M, b):
    """how much the thighs are folded on the belly, in degrees (the more folded of the two). M: T x bones x 3 x 4"""
    up = M[:, BN['spine05'], :, 1]; r = []
    for S in 'LR': d = nz(b.h[BN[f'lowerleg01.{S}']] - b.h[BN[f'upperleg01.{S}']]); r.append(np.degrees(np.arccos(np.clip(-((M[:, BN[f'upperleg01.{S}'], :, :3] @ d) * up).sum(1), -1, 1))))
    return np.maximum(*r)
def scende(M0, b, n):
    """the way down: from standing to the first pose of the shot. So a skirt is laid on the knees, and is not born inside them"""
    from scipy.spatial.transform import Rotation as Q
    M0 = np.asarray(M0, float); R0, h = M0[:, :, :3], np.asarray(b.h, float); par = np.asarray(BP); rt = [i for i in range(NB) if par[i] < 0 or par[i] == i]; order = []; todo = list(range(NB))
    while todo: k = [i for i in todo if i in rt or par[i] in order]; order += k; todo = [i for i in todo if i not in k]
    U, _, Vt = np.linalg.svd(R0); R0 = U @ Vt; loc = np.array([Q.from_matrix(R0[i] if i in rt else R0[par[i]].T @ R0[i]).as_rotvec() for i in range(NB)]); out = np.zeros((n, NB, 3, 4)); r0 = rt[0]; f = R0[r0] @ np.array([0, 0, 1.]); y0 = Q.from_euler('y', np.arctan2(f[0], f[2])); P0 = R0[r0] @ h[r0] + M0[r0, :, 3]; low = min((M0[BN[f'foot.{S}'], :, :3] @ h[BN[f'foot.{S}']] + M0[BN[f'foot.{S}'], :, 3])[1] - h[BN[f'foot.{S}']][1] for S in 'LR'); top = np.array([P0[0], low + h[r0][1], P0[2]]); dr = (y0.inv() * Q.from_matrix(R0[r0])).as_rotvec()
    for k in range(n):
        u = min(1., k / (n * .62)); u = u * u * (3 - 2 * u); R = Q.from_rotvec(loc * u).as_matrix()
        for i in order:
            if i in rt: G = (y0 * Q.from_rotvec(dr * u)).as_matrix(); p = top + (P0 - top) * u
            else: G = out[k, par[i], :, :3] @ R[i]; p = out[k, par[i], :, :3] @ h[i] + out[k, par[i], :, 3]
            out[k, i, :, :3] = G; out[k, i, :, 3] = p - G @ h[i]
    return out
def unfold(s, X):
    """a garment that goes round the body never folds back over itself: going along a row, the angle only grows. X: T x n x 3"""
    Y = X.reshape(len(X), s.nu, s.nv, 3).astype(float); ax = Y[:, :1, :, [0, 2]].mean(2, keepdims=True); m = Y[..., [0, 2]].mean(2, keepdims=True); v = m - ax; d = np.linalg.norm(v, axis=3, keepdims=True); c = np.where(d < .22, ax, m - v / np.maximum(d, 1e-6) * .22); q = Y[..., [0, 2]] - c; r = np.linalg.norm(q, axis=3); th = np.unwrap(np.arctan2(q[..., 0], q[..., 1]), axis=2); sg = np.sign((th[..., -1:] - th[..., :1])); t = th * sg; up = np.maximum.accumulate(t, 2); dn = np.minimum.accumulate(t[..., ::-1], 2)[..., ::-1]; t2 = (up + dn) / 2; bad = np.abs(t2 - t).max(2, keepdims=True) > .01
    if not bad.any(): return X
    lin = t2[..., :1] + (t2[..., -1:] - t2[..., :1]) * np.linspace(0, 1, s.nv); t2 = t2 * .97 + lin * .03
    for _ in range(3): t2[..., 1:-1] = t2[..., 1:-1] * .5 + (t2[..., 2:] + t2[..., :-2]) * .25
    k = np.where(bad, 1., 0.); k = np.maximum(k, np.maximum(np.concatenate([k[:, 1:], k[:, -1:]], 1), np.concatenate([k[:, :1], k[:, :-1]], 1)) * .5); w = (s.w.reshape(s.nu, s.nv)[None] > 0) * k; t = (t + (t2 - t) * w) * sg; Y[..., 0] = c[..., 0] + np.sin(t) * r; Y[..., 2] = c[..., 1] + np.cos(t) * r; return Y.reshape(X.shape).astype(X.dtype)
def layers(sheets, Xs, gap=.012):
    """an outer garment stays outside the inner ones: vertices that fell in are pushed out. Xs: list of T x n x 3"""
    from scipy.spatial import cKDTree
    Xs = [unfold(s, X) if getattr(s, 'host', None) is None and s.over else X for s, X in zip(sheets, Xs)]
    for i, s in enumerate(sheets):
        if getattr(s, 'host', None) is not None:
            j = [k for k, u in enumerate(sheets) if u is s.host][0]
            for t in range(len(Xs[i])): B = Xs[j][t]; N = normals(f4(B), s.host.Q); X = (B[s.fi] * s.fw[:, :, None]).sum(1); n = nz((N[s.fi] * s.fw[:, :, None]).sum(1)); q = X.reshape(s.nu, s.nv, 3); q = q.copy(); q[1:-1] = q[1:-1] * .4 + (q[:-2] + q[2:]) * .3; g = np.maximum(((X.reshape(s.nu, s.nv, 3) - q) * n.reshape(s.nu, s.nv, 3)).sum(2), 0); Xs[i][t] = (q + n.reshape(s.nu, s.nv, 3) * (g + s.gap)[:, :, None]).reshape(-1, 3)
            continue
        if not s.over: continue
        for j in range(i):
            u = sheets[j]
            for t in range(len(Xs[i])):
                A, B = Xs[i][t], Xs[j][t]; N = normals(f4(B), u.Q); d, k = cKDTree(B).query(A, k=4); w = 1 / (d + 1e-3) ** 2; w /= w.sum(1, keepdims=True); n = nz((N[k] * w[:, :, None]).sum(1)); e = ((A - (B[k] * w[:, :, None]).sum(1)) * n).sum(1); near_ = (d[:, 0] < .11) & (e > -.09); f = np.where(near_, np.maximum(0, gap - e), 0) * (s.w > 0); f = f.reshape(s.nu, s.nv); f[1:-1] = np.maximum(f[1:-1], (f[:-2] + f[2:]) * .35); Xs[i][t] = A + n * f.reshape(-1)[:, None]
    for i, s in enumerate(sheets): # and the inner ones never come out: seen from the axis of the body, they stop short of the cloak
        if not s.over: continue
        for j in range(i):
            u = sheets[j]
            if getattr(u, 'host', None) is not None: continue
            for t in range(len(Xs[i])):
                O_, B = Xs[i][t], Xs[j][t].copy(); c = B[:u.nv].mean(0); po = O_ - c; ro = np.hypot(po[:, 0], po[:, 2]); m = ro > .06; th = np.arctan2(po[m, 0], po[m, 2]); R0 = .25; tr = cKDTree(np.vstack([np.c_[(th + q) * R0, O_[m, 1]] for q in (-2 * np.pi, 0, 2 * np.pi)])); rr = np.tile(ro[m], 3); pb = B - c; rb = np.hypot(pb[:, 0], pb[:, 2]); d, k = tr.query(np.c_[np.arctan2(pb[:, 0], pb[:, 2]) * R0, B[:, 1]], k=5); lim = rr[k].min(1) - gap * 1.6; f = np.where((d[:, 1] < .06) & (rb > lim) & (u.w > 0), np.maximum(lim, .05) / np.maximum(rb, 1e-6), 1.); B[:, 0] = c[0] + pb[:, 0] * f; B[:, 2] = c[2] + pb[:, 2] * f; Xs[j][t] = B
    for i, s in enumerate(sheets): # a back that bends is no longer round a standing axis: there the cloak itself says which side is out
        if not s.over: continue
        for j in range(i):
            u = sheets[j]
            if getattr(u, 'host', None) is not None: continue
            for t in range(len(Xs[i])):
                A, B = Xs[i][t], Xs[j][t]; n = normals(f4(A), s.Q); T = cKDTree(A)
                for _ in range(2):
                    d, k = T.query(B, k=5); w = 1 / (d + 2e-3) ** 2; w /= w.sum(1, keepdims=True); m = nz((n[k] * w[:, :, None]).sum(1)); e = ((B - (A[k] * w[:, :, None]).sum(1)) * m).sum(1); v = d[:, 0] < .13
                    if v.sum() < 4: break
                    g = -1. if np.median(e[v]) > 0 else 1.; f = np.where(v, np.clip(g * e + gap * 1.5, 0, .16), 0); B = B - m * (g * f)[:, None]
                Xs[j][t] = B.astype(Xs[j][t].dtype)
    return Xs
class Sheet:
    """rest points nu (along the hanging direction) x nv (across), pinned where pin > 0 to the skin they were cut on"""
    def __init__(s, X, pin, wi, ww, closed=False, stretch=.9, bend=.25, shear=.35, thick=.012, drag=.35, fric=.25, mat=None, inner=None, oid=8, g=-9.8, sub=1, thickness=.004, caps=None, fat=1., axis=(0, 0, .05), over=False):
        X = np.asarray(X, float); s.over = over; s.nu, s.nv = X.shape[:2]; s.n = s.nu * s.nv; s.X0 = f4(X.reshape(-1, 3)); s.w = f4(1 - np.clip(np.asarray(pin, float).reshape(-1), 0, 1)); s.w[s.w < .02] = 0; s.pin = f4(np.asarray(pin).reshape(-1)); s.wi, s.ww = i4(wi), f4(ww); s.closed = closed; c, l, k = [], [], []; idx = np.arange(s.n).reshape(s.nu, s.nv); s.thick, s.drag, s.fric, s.g = thick, drag, fric, g; s.mat, s.inner, s.oid, s.sub, s.th, s.fat = mat, inner, oid, sub, thickness, fat
        def add(a, b, st): a, b = a.ravel(), b.ravel(); c.append(np.stack([a, b], 1)); l.append(np.linalg.norm(s.X0[a] - s.X0[b], axis=1)); k.append(np.full(len(a), st))
        add(idx[:-1], idx[1:], stretch); add(idx[:-1, :-1], idx[1:, 1:], shear); add(idx[:-1, 1:], idx[1:, :-1], shear); add(idx[:, :-1], idx[:, 1:], stretch); add(idx[:-2], idx[2:], bend); add(idx[:, :-2], idx[:, 2:], bend)
        if closed: add(idx[:, -1], idx[:, 0], stretch); add(idx[:-1, -1], idx[1:, 0], shear); add(idx[:-1, 0], idx[1:, -1], shear); add(idx[:, -2], idx[:, 0], bend); add(idx[:, -1], idx[:, 1], bend)
        o = np.random.default_rng(0).permutation(sum(len(a) for a in c)); s.C, s.L, s.K = i4(np.concatenate(c)[o]), f4(np.concatenate(l)[o]), f4(np.concatenate(k)[o]); i, j = np.meshgrid(np.arange(s.nu - 1), np.arange(s.nv if closed else s.nv - 1), indexing='ij'); i, j = i.ravel(), j.ravel(); q = np.stack([i * s.nv + j, i * s.nv + (j + 1) % s.nv, (i + 1) * s.nv + (j + 1) % s.nv, (i + 1) * s.nv + j], 1); 
        nn = np.cross(s.X0[q[:, 1]] - s.X0[q[:, 0]], s.X0[q[:, 3]] - s.X0[q[:, 0]]); ce = s.X0[q].mean(1); 
        if axis is not None and (nn * (ce - np.asarray(axis, float)) * [1, 0, 1]).sum() < 0: q = q[:, ::-1]
        s.q = q; s.Q = i4(np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]))
        s.S = Sub(q, s.n); s.S2 = Sub(s.S.Q, s.S.N) if sub > 1 else None; u = np.linspace(0, 1, s.nu)[:, None].repeat(s.nv, 1).reshape(-1, 1); v = np.linspace(0, 1, s.nv)[None].repeat(s.nu, 0).reshape(-1, 1); s.uv = np.concatenate([u, v], 1); s.Ls = np.linalg.norm(s.X0.reshape(s.nu, s.nv, 3)[-1] - s.X0.reshape(s.nu, s.nv, 3)[0], axis=1).mean()
    def follow(s, host, half, gap=.010):
        """lies on another sheet: an apron on its skirt"""
        u = np.linspace(0, 1, s.nu) * (s.nu and np.linalg.norm(s.X0.reshape(s.nu, s.nv, 3)[-1] - s.X0.reshape(s.nu, s.nv, 3)[0], axis=1).mean()) / host.Ls * (host.nu - 1); a_ = np.linspace(-half, half, s.nv) / 360 * host.nv + host.nv / 2; i, j = np.meshgrid(np.clip(u, 0, host.nu - 1.001), a_, indexing='ij'); i0, j0 = np.floor(i).astype(int), np.floor(j).astype(int); fi, fj = (i - i0).ravel(), (j - j0).ravel(); id_ = lambda p, q: (p * host.nv + q % host.nv).ravel(); s.host = host; s.fi = np.stack([id_(i0, j0), id_(i0 + 1, j0), id_(i0, j0 + 1), id_(i0 + 1, j0 + 1)], 1); s.fw = f4(np.stack([(1 - fi) * (1 - fj), fi * (1 - fj), (1 - fi) * fj, fi * fj], 1)); s.gap = gap; s.over = False; return s
    def run(s, body, Ms, wind=(0, 0, 0), gust=.4, floor=0., warm=36, sub=5, iters=9, dt=1 / 24, start=None, extra=None):
        """Ms: bone matrices per frame. -> T x n x 3. wind may be a function of the frame"""
        if getattr(s, 'host', None) is not None: return np.zeros((len(Ms), s.n, 3), 'f4')
        cp = capsules(body, s.fat); T_ = len(Ms); out = np.empty((T_, s.n, 3), 'f4'); tg = lambda M: skin(s.X0, s.X0, s.wi, s.ww, f4(M))[0]; pg_ = piega_(np.asarray(Ms), body); Mw = scende(Ms[0], body, warm) if start is None and warm > 12 and pg_[0] > 50 else None; M_ = lambda f: Ms[f] if f >= 0 else Ms[0] if Mw is None else Mw[f + warm]; X = tg(M_(-warm)) if start is None else start.copy(); V_ = np.zeros_like(X); pc = capspos(cp, M_(-warm)); w = (lambda i: f4(wind(i))) if callable(wind) else (lambda i: f4(wind)); g = f4((0, s.g, 0)); ex = (lambda i: f4(extra(i)).reshape(-1, 8)) if extra else None
        if ex: pc = np.concatenate([pc, ex(0)])
        for f in range(-warm, T_):
            i = max(0, f); cc = capspos(cp, M_(f))
            if ex: cc = np.concatenate([cc, ex(i)])
            t = f4(tg(M_(f))); cc = f4(cc); L.cloth_step(s.n, P(X), P(V_), P(s.w), P(t), len(s.C), P(s.C), P(s.L), P(s.K), len(cc), P(f4(pc)), P(cc), floor, P(g), P(w(i)), gust, (f + warm) * dt, s.drag, s.thick, s.fric, dt, sub, iters, len(s.Q), P(s.Q)); pc = cc
            if f < 0: V_ *= .92
            if f >= 0: out[i] = X
        return out
    def mesh(s, X):
        Y = s.S.smooth(X); q = s.S.Q; uv = s.S.linear(s.uv)
        if s.S2: Y = s.S2.smooth(Y); q = s.S2.Q; uv = s.S2.linear(uv)
        T = i4(tri2(q)); Y = f4(Y); N = normals(Y, T); A = np.zeros((len(Y), 8), 'f4'); A[:, 0] = uv[:, 0] * s.Ls; A[:, 1] = uv[:, 1]; A[:, 2] = 1; A[:, 4:7] = 1; A[:, 7] = .3; R = np.zeros_like(Y); R[:, 0] = uv[:, 1] * s.Ls; R[:, 1] = -uv[:, 0] * s.Ls; return Mesh(Y, T, N, R, A)
    def draw(s, pg, X, oid, flags=0, m=None):
        ms = s.mesh(X); pg.draw(ms, m or s.mat, oid=oid + s.oid * 1000, flags=flags | (2 if s.inner is not None else 0) | (1 if s.inner is not None else 0))
        if s.inner is not None: b = Mesh.__new__(Mesh); b.__dict__.update(ms.__dict__); b.P = f4(ms.P - ms.N * s.th); b.N = -ms.N; b.T = i4(ms.T[:, ::-1]); pg.draw(b, s.inner, oid=oid + s.oid * 1000 + 1, flags=flags | 1)
