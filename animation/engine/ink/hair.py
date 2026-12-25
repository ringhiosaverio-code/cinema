"""Hair, beards and fur: tapering locks that flow over a surface, as a pen would draw them."""
import numpy as np
from scipy.spatial import cKDTree
from .core import *; from .rig import *
def nz(v): return v / np.maximum(1e-9, np.linalg.norm(v, axis=-1, keepdims=True))
def seeds(P_, N, T, w, n, rng, gap=.8):
    """n points scattered evenly on the triangles where w > 0. -> points, normals, triangle, weights"""
    T = T[(w[T] > 0).all(1)]; a = np.linalg.norm(np.cross(P_[T[:, 1]] - P_[T[:, 0]], P_[T[:, 2]] - P_[T[:, 0]]), axis=1); k = rng.choice(len(T), n * 6, p=a / a.sum()); u, v = rng.random(n * 6), rng.random(n * 6); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]; B = np.stack([1 - u - v, u, v], 1); X = (P_[T[k]] * B[:, :, None]).sum(1); r = gap * np.sqrt(a.sum() / 2 / n); keep = []; tr = cKDTree(X); dead = np.zeros(len(X), bool)
    for i in range(len(X)):
        if dead[i]: continue
        keep.append(i); dead[tr.query_ball_point(X[i], r)] = True
        if len(keep) >= n: break
    k, B = k[keep], B[keep]; return (P_[T[k]] * B[:, :, None]).sum(1), nz((N[T[k]] * B[:, :, None]).sum(1)), T[k], B
def grow(X, N, field, L, surf=None, seg=8, lift=.5, cling=.6, height=.012, grav=0., curl=0., freq=2., rng=None, wander=.12, under=None, reach=None):
    """paths that leave the skin, bend with the field and stay at a height. field(p, s) -> direction. L per lock"""
    n = len(X); L = np.broadcast_to(np.asarray(L, float), n); h = np.broadcast_to(np.asarray(height, float), n); P_ = [X - N * .002]; p = X.copy(); d = nz(field(X, 0.) + N * lift); ph = rng.random(n) * 6.283; wob = rng.normal(size=(n, 3)) * wander; rl = 1 + np.clip(np.random.default_rng(5).normal(0, .07, n), -.12, .16); out = [N]
    for i in range(seg):
        s = (i + 1) / seg; g = field(p, s); d = nz(d * .45 + nz(g + wob) * .55 * (1 + cling) + N * lift * (1 - s) ** 2 + np.array([0, -1., 0]) * grav * s); p = p + d * (L / seg)[:, None]; m = N
        if surf is not None:
            t, Sx, Sn = surf; dist, k = t.query(p); q, m = Sx[k], Sn[k]; e = ((p - q) * m).sum(1); tgt = h * np.sin(np.clip(s * 1.9 + .25, 0, 1.75)); low = e < tgt; near = dist < .07; p = p + m * (np.where(low, tgt - e, np.where(near, (tgt - e) * cling * .5, 0)))[:, None]
        if reach is not None and surf is not None: # falling hair never flies away from the head
            c = surf[1].mean(0); v = p[:, [0, 2]] - c[[0, 2]]; r = np.linalg.norm(v, axis=1); b1 = (reach + h * .8) * rl; b0 = b1 * .80; r2 = np.where(r > b0, b0 + (b1 - b0) * (1 - np.exp(-(r - b0) / (b1 - b0))), r); f = r2 / np.maximum(r, 1e-6); p = p.copy(); p[:, [0, 2]] = c[[0, 2]] + v * f[:, None]; dist, k = surf[0].query(p); q, m2 = surf[1][k], surf[2][k]; e = ((p - q) * m2).sum(1); t2 = np.minimum(tgt, h) * .85; p = p + m2 * (np.where((e < t2) & (dist < .06), t2 - e, 0))[:, None] # nor does it sink into it: a child has a big head
        o = p
        if curl: b = nz(np.cross(d, m)); o = p + (b * np.cos(ph + s * freq * 6.283)[:, None] + m * np.sin(ph + s * freq * 6.283)[:, None]) * (curl * s)
        P_.append(o); out.append(m)
    return np.stack(P_, 1), np.stack(out, 1)
def tubes(C, O, w, th=.4, sides=6, tip=1.6, root=.75, rid=None, soft=.55, belly=.35):
    """C n x k x 3 paths, O outward directions, w half width per lock"""
    n, k, _ = C.shape; w = np.broadcast_to(np.asarray(w, float), n); t = np.gradient(C, axis=1); t = nz(t); b = nz(np.cross(t, O)); u = nz(np.cross(b, t)); s = np.linspace(0, 1, k); pr = (root + (1 - root) * np.sin(np.clip(s / belly, 0, 1) * 1.5708)) * np.clip(1 - s ** tip, 0, 1) ** .8; pr[-1] = .02; a = np.linspace(0, 2 * np.pi, sides, endpoint=False); ca, sa = np.cos(a), np.sin(a); W = w[:, None] * pr[None]; Pt = C[:, :, None] + b[:, :, None] * (W[:, :, None] * ca)[..., None] + u[:, :, None] * (W[:, :, None] * sa * th)[..., None]; Nn = nz(b[:, :, None] * (ca * th)[None, None, :, None] + u[:, :, None] * sa[None, None, :, None]); Nn = nz(Nn * (1 - soft) + O[:, :, None] * soft)
    ln = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(C, axis=1), axis=2), 1)], 1); A = np.zeros((n, k, sides, 8), 'f4'); A[..., 0] = ln[:, :, None]; A[..., 1] = ca; A[..., 2] = (.55 + .45 * s[None, :, None]) * (.30 + .70 * np.clip((sa + .55) / .9, 0, 1)); # the inner side of a lock is dark
    A[..., 4:7] = 1; A[..., 7] = (np.random.default_rng(1).random(n) if rid is None else rid)[:, None, None]
    i = np.arange(k - 1)[:, None] * sides; j = np.arange(sides)[None]; q = np.stack([i + j, i + (j + 1) % sides, i + sides + (j + 1) % sides, i + sides + j], -1).reshape(-1, 4); T = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); T = (T[None] + np.arange(n)[:, None, None] * k * sides).reshape(-1, 3); return Mesh(Pt.reshape(-1, 3), T, Nn.reshape(-1, 3), Pt.reshape(-1, 3), A.reshape(-1, 8))
