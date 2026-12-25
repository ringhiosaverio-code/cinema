"""The builder's kit: walls with openings, arches, roofs, stairs, columns, houses, ropes, rocks. Every face is flat, every place remembers where it stands."""
import numpy as np
from .core import *; from .rig import *
from .hair import nz
def flat(V, F, uv=None, g=0, sm=None):
    """polygons (lists of indices, or an n x 3 / n x 4 array) -> a mesh whose faces keep their edges"""
    V = np.asarray(V, float); T = []; P_ = []; N = []; k = 0
    for f in F:
        q = V[list(f)]; n = np.zeros(3)
        for i in range(len(q)): a, b = q[i], q[(i + 1) % len(q)]; n += np.cross(a, b)
        l = np.linalg.norm(n)
        if l < 1e-12: continue
        P_.append(q); N.append(np.tile(n / l, (len(q), 1))); T += [(k, k + i, k + i + 1) for i in range(1, len(q) - 1)]; k += len(q)
    if not P_: return Mesh(np.zeros((0, 3), 'f4'), np.zeros((0, 3), 'i4'), np.zeros((0, 3), 'f4'))
    P_ = np.concatenate(P_); A = np.zeros((len(P_), 8), 'f4'); A[:, 2] = 1; A[:, 4:7] = 1; m = Mesh(P_, np.array(T, 'i4'), np.concatenate(N), None, A); m.G[:] = g; return m
def RY(a): c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def RX(a): c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def RZ(a): c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def X4(at=(0, 0, 0), yaw=0, r=None, s=1.): m = np.eye(4); m[:3, :3] = (RY(yaw) if r is None else r) * np.asarray(s, float); m[:3, 3] = at; return m
def Y4(at=(0, 0, 0), yaw=0, r=None, s=1.): return X4(at, 0, RY(yaw) if r is None else RY(yaw) @ r, s) # first turned by r, then by yaw (X4 with r forgets the yaw)
def move(m, at=(0, 0, 0), yaw=0, r=None, s=1., rest=True):
    q = m.xf(X4(at, yaw, r, s))
    if rest: q.R = q.P.copy()
    return q
def box(w, h, d, at=(0, 0, 0), yaw=0, g=0, r=None, taper=1., base=True):
    """w x h x d standing on `at`; taper narrows the top"""
    x, z = w / 2, d / 2; t = taper; V = np.array([[-x, 0, -z], [x, 0, -z], [x, 0, z], [-x, 0, z], [-x * t, h, -z * t], [x * t, h, -z * t], [x * t, h, z * t], [-x * t, h, z * t]]); F = [(0, 1, 2, 3)] * base + [(4, 7, 6, 5), (3, 2, 6, 7), (1, 0, 4, 5), (2, 1, 5, 6), (0, 3, 7, 4)]; m = flat(V @ (RY(yaw) if r is None else r).T + np.asarray(at, float), F, g=g); return m
def prism(poly, h, at=(0, 0, 0), yaw=0, g=0, r=None, top=None):
    """a polygon in x, z (counter-clockwise from above is x to -z) raised by h"""
    p = np.asarray(poly, float); a = ((p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]).sum()); p = p if a < 0 else p[::-1]; n = len(p); q = p if top is None else p * top; V = np.concatenate([np.c_[p[:, 0], np.zeros(n), p[:, 1]], np.c_[q[:, 0], np.full(n, h), q[:, 1]]]); F = [tuple(range(n, 2 * n)), tuple(range(n - 1, -1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]; return flat(V @ (RY(yaw) if r is None else r).T + np.asarray(at, float), F, g=g)
def extrude(poly, d, at=(0, 0, 0), yaw=0, g=0, r=None):
    """a polygon in x, y pushed back by d along -z"""
    p = np.asarray(poly, float); a = ((p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]).sum()); p = p if a > 0 else p[::-1]; n = len(p); V = np.concatenate([np.c_[p, np.zeros(n)], np.c_[p, np.full(n, -d)]]); F = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [((i + 1) % n, i, n + i, n + (i + 1) % n) for i in range(n)]; return flat(V @ (RY(yaw) if r is None else r).T + np.asarray(at, float), F, g=g)
def cyl(r, h, at=(0, 0, 0), n=20, g=0, r2=None, cap=True, rot=None, smooth=True):
    r2 = r if r2 is None else r2; a = np.linspace(0, 2 * np.pi, n + 1); c, s = np.cos(a), np.sin(a); P_ = np.concatenate([np.c_[r * c, 0 * a, r * s], np.c_[r2 * c, 0 * a + h, r2 * s]]); N = nz(np.concatenate([np.c_[c * h, 0 * a + (r - r2), s * h]] * 2)); i = np.arange(n); T = np.concatenate([np.c_[i, i + n + 1, i + 1], np.c_[i + 1, i + n + 1, i + n + 2]]); A = np.zeros((len(P_), 8), 'f4'); A[:, 2] = 1; A[:, 4:7] = 1; A[:, 0] = np.r_[a, a] * r; m = Mesh(P_, T, N, None, A); ms = [m]
    if cap: q = np.c_[r2 * c, 0 * a + h, r2 * s][:-1][::-1]; b = np.c_[r * c, 0 * a, r * s][:-1]; ms += [flat(q, [tuple(range(n))]), flat(b, [tuple(range(n))])]
    m = join(ms); M = np.eye(3) if rot is None else rot; m.P = f4(m.P @ M.T + np.asarray(at, float)); m.N = f4(m.N @ M.T); m.R = m.P.copy(); m.G[:] = g; return m
def turned(prof, at=(0, 0, 0), n=24, g=0, a0=0, a1=360, rot=None, s=1.):
    """a profile (r, y) from bottom to top, spun round"""
    p = np.asarray(prof, float) * s; a = np.radians(np.linspace(a0, a1, n + 1)); m = len(p); t = np.gradient(p, axis=0); nr = nz(np.c_[t[:, 1], -t[:, 0]]); P_ = np.stack([p[:, :1] * np.cos(a), np.repeat(p[:, 1:], n + 1, 1), p[:, :1] * np.sin(a)], -1).reshape(-1, 3); N = np.stack([nr[:, :1] * np.cos(a), np.repeat(nr[:, 1:], n + 1, 1), nr[:, :1] * np.sin(a)], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(m - 1), np.arange(n), indexing='ij'); q = (i * (n + 1) + j).ravel(); T = np.concatenate([np.c_[q, q + n + 1, q + 1], np.c_[q + 1, q + n + 1, q + n + 2]]); A = np.zeros((len(P_), 8), 'f4'); A[:, 2] = 1; A[:, 4:7] = 1; A[:, 0] = np.tile(a, m) * p[:, 0].max(); M = np.eye(3) if rot is None else rot; o = Mesh(P_ @ M.T + np.asarray(at, float), T, N @ M.T, None, A); o.G[:] = g; return o
def wall(p0, p1, h, t=.4, holes=(), g=0, gin=None, y0=0, sill=None, top=None, back=True):
    """a wall from p0 to p1 (x, z), front to its left hand; holes (u0, u1, v0, v1[, arch rise]); top: function of u for sloping tops"""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); L_ = np.linalg.norm(p1 - p0); d = (p1 - p0) / L_; nrm = np.array([-d[1], d[0]]) * -1; gin = g if gin is None else gin; us = {0., L_}
    if top is not None: us |= set(np.linspace(0, L_, 13))
    for o in holes:
        us |= {o[0], o[1]}
        if len(o) > 4 and o[4]: us |= set(np.linspace(o[0], o[1], 13))
    us = np.array(sorted(u for u in us if -1e-9 <= u <= L_ + 1e-9)); us = us[np.r_[True, np.diff(us) > 1e-6]]; tp = top or (lambda u: h)
    def ht(o, u): # the top of an opening at u
        if len(o) > 4 and o[4]: x = np.clip((u - (o[0] + o[1]) / 2) / ((o[1] - o[0]) / 2), -1, 1); return o[3] - o[4] + o[4] * np.sqrt(1 - x * x)
        return o[3]
    P3 = lambda u, v, k: np.array([p0[0] + d[0] * u + nrm[0] * k, y0 + v, p0[1] + d[1] * u + nrm[1] * k]); Q = []; QI = []
    def quad(a, b, c, e, L__): L__.append((a, b, c, e))
    for a, b in zip(us[:-1], us[1:]):
        m = (a + b) / 2; hs = sorted([o for o in holes if o[0] - 1e-9 <= m <= o[1] + 1e-9], key=lambda o: o[2]); lo = [(0, 0)]; spans = []; y = (0., 0.)
        for o in hs: spans.append((y, (o[2], o[2]))); y = (ht(o, a), ht(o, b))
        spans.append((y, (tp(a), tp(b))))
        for (la, lb), (ha, hb) in spans:
            if ha - la < 1e-6 and hb - lb < 1e-6: continue
            quad(P3(a, la, 0), P3(b, lb, 0), P3(b, hb, 0), P3(a, ha, 0), Q)
            if back: quad(P3(b, lb, -t), P3(a, la, -t), P3(a, ha, -t), P3(b, hb, -t), QI)
        for o in hs: quad(P3(b, ht(o, b), 0), P3(b, ht(o, b), -t), P3(a, ht(o, a), -t), P3(a, ht(o, a), 0), Q); (quad(P3(a, o[2], 0), P3(a, o[2], -t), P3(b, o[2], -t), P3(b, o[2], 0), Q) if o[2] > 0 else None)
        quad(P3(a, tp(a), 0), P3(b, tp(b), 0), P3(b, tp(b), -t), P3(a, tp(a), -t), Q)
    for o in holes:
        ya, yb = ht(o, o[0]), ht(o, o[1])
        if ya > o[2] + 1e-6: quad(P3(o[0], o[2], 0), P3(o[0], ya, 0), P3(o[0], ya, -t), P3(o[0], o[2], -t), Q); quad(P3(o[1], o[2], -t), P3(o[1], yb, -t), P3(o[1], yb, 0), P3(o[1], o[2], 0), Q)
    quad(P3(0, 0, -t), P3(0, 0, 0), P3(0, tp(0), 0), P3(0, tp(0), -t), Q); quad(P3(L_, 0, 0), P3(L_, 0, -t), P3(L_, tp(L_), -t), P3(L_, tp(L_), 0), Q); mk = lambda S, g_: flat(np.concatenate([np.array(q) for q in S]), np.arange(len(S) * 4).reshape(-1, 4), g=g_) if S else None; return join([mk(Q, g), mk(QI, gin)])
def onwall(p0, p1, u, k=0.):
    """a point on a wall and the yaw that looks out of it"""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); d = (p1 - p0) / np.linalg.norm(p1 - p0); n = np.array([-d[1], d[0]]) * -1; q = p0 + d * u + n * k; return q, np.degrees(np.arctan2(n[0], n[1]))
def ground(x0, x1, z0, z1, f=None, n=(1, 1), g=0):
    """level ground, or the surface y = f(x, z)"""
    xs, zs = np.linspace(x0, x1, n[0] + 1), np.linspace(z0, z1, n[1] + 1); X, Z = np.meshgrid(xs, zs, indexing='ij'); Y = 0 * X if f is None else f(X, Z); i, j = np.meshgrid(np.arange(n[0]), np.arange(n[1]), indexing='ij'); a = (i * (n[1] + 1) + j).ravel(); w = n[1] + 1; m = Mesh(np.stack([X, Y, Z], -1).reshape(-1, 3), np.concatenate([np.c_[a, a + 1, a + w], np.c_[a + 1, a + w + 1, a + w]])); m.G[:] = g; return m
def stairs(w, n, rise, run, at=(0, 0, 0), yaw=0, g=0, solid=True): return move(join([box(w, rise * (i + 1) if solid else rise, run, (0, 0 if solid else rise * i, -run * (i + .5)), g=g) for i in range(n)]), at, yaw)
def cornice(p0, p1, y, prof=((0, 0), (.10, .03), (.12, .12), (.20, .16), (.20, .24), (0, .24)), g=0, ends=.0):
    """a moulding along a wall: profile (out, up)"""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); d = (p1 - p0) / np.linalg.norm(p1 - p0); n = np.array([-d[1], d[0]]) * -1; p0 = p0 - d * ends; p1 = p1 + d * ends; m = len(prof); V = []; 
    for q in (p0, p1): V += [(q[0] + n[0] * a, y + b, q[1] + n[1] * a) for a, b in prof]
    F = [(i, i + m, (i + 1) % m + m, (i + 1) % m) for i in range(m)] + [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))]; return flat(V, [f[::-1] for f in F] if False else F, g=g)
def fixn(m, c):
    """turn every face away from c (convex things)"""
    a = m.P[m.T].mean(1) - np.asarray(c, float); n = np.cross(m.P[m.T[:, 1]] - m.P[m.T[:, 0]], m.P[m.T[:, 2]] - m.P[m.T[:, 0]]); f = (a * n).sum(1) < 0; m.T[f] = m.T[f][:, ::-1]; s = (m.N[m.T[:, 0]] * a).sum(1) < 0; v = np.unique(m.T[s]); m.N[v] *= -1; return m
def rope(p, r=.02, n=8, g=0, sag=0.):
    """a rope through points; sag for two points"""
    from .wear import tube
    p = np.asarray(p, float)
    if len(p) == 2 and sag: t = np.linspace(0, 1, 14)[:, None]; p = p[0] * (1 - t) + p[1] * t - np.array([0, 1, 0]) * 4 * sag * t * (1 - t)
    d = np.gradient(p, axis=0); d = nz(d); u = nz(np.cross(d, [0.123, 1, .07])); v = np.cross(d, u); a = np.linspace(0, 2 * np.pi, n + 1); P_ = p[:, None] + r * (np.cos(a)[None, :, None] * u[:, None] + np.sin(a)[None, :, None] * v[:, None]); N = nz(P_ - p[:, None]); m = len(p); i, j = np.meshgrid(np.arange(m - 1), np.arange(n), indexing='ij'); q = (i * (n + 1) + j).ravel(); T = np.concatenate([np.c_[q, q + 1, q + n + 1], np.c_[q + 1, q + n + 2, q + n + 1]]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); A = np.zeros((m * (n + 1), 8), 'f4'); A[:, 2] = 1; A[:, 4:7] = 1; A[:, 0] = np.repeat(s, n + 1); A[:, 1] = np.tile(a, m); o = Mesh(P_.reshape(-1, 3), T, N.reshape(-1, 3), None, A); o.G[:] = g; return o
def rock(r=1., seed=0, at=(0, 0, 0), sq=(1, .7, 1), g=0, k=.28, cut=5):
    """a boulder with flat faces"""
    from scipy.spatial import ConvexHull
    q = np.random.default_rng(seed); p = nz(q.normal(0, 1, (26, 3))) * (1 + q.uniform(-k, k, (26, 1))) * np.asarray(sq) * r; h = ConvexHull(p); m = flat(p, [tuple(t) for t in h.simplices], g=g); m = fixn(m, p.mean(0)); m.P = f4(m.P + np.asarray(at, float)); m.R = m.P.copy(); return m
def sheet(p, n=(8, 8), g=0, bulge=0., two=True):
    """an awning or a banner between four corners (00, 10, 11, 01)"""
    p = np.asarray(p, float); u, v = np.meshgrid(np.linspace(0, 1, n[0] + 1), np.linspace(0, 1, n[1] + 1), indexing='ij'); q = (1 - u)[..., None] * (1 - v)[..., None] * p[0] + u[..., None] * (1 - v)[..., None] * p[1] + u[..., None] * v[..., None] * p[2] + (1 - u)[..., None] * v[..., None] * p[3]; q[..., 1] -= bulge * 4 * u * (1 - u) + bulge * v * (1 - v) * 2; i, j = np.meshgrid(np.arange(n[0]), np.arange(n[1]), indexing='ij'); a = (i * (n[1] + 1) + j).ravel(); w = n[1] + 1; m = Mesh(q.reshape(-1, 3), np.concatenate([np.c_[a, a + w, a + 1], np.c_[a + 1, a + w, a + w + 1]])); m.A[:, 0] = u.ravel(); m.A[:, 1] = v.ravel(); m.G[:] = g; return m
def picture(tex, w, h, at, yaw=0, r=None, two=False):
    """a flat image standing up, u to the right, v up"""
    V = np.array([[-w / 2, 0, 0], [w / 2, 0, 0], [w / 2, h, 0], [-w / 2, h, 0]], float) @ (RY(yaw) if r is None else r).T + np.asarray(at, float); m = flat(V, [(0, 1, 2, 3)]); m.A[:, 0] = [0, 1, 1, 0]; m.A[:, 1] = [1, 1, 0, 0]; m.tex = tex; return m
