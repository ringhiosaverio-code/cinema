"""The wardrobe: shirts, coats, cloaks, furs, aprons, belts. Every garment is a function of the actor who wears it."""
import numpy as np
from .core import *; from .body import *; from .rig import *; from .hair import nz, seeds, grow, tubes; from . import salon as S
from .face import *; from .wear import *; from .masks import *; from .cloth import Sheet
def cloth(c, c1=None, fold=.8, foldf=9, **k): return mat('flat', c, c1, fold=fold, foldf=foldf, **k)
def qmq(n):
    """turn +z towards n"""
    v = np.cross([0, 0, 1.], n); s = np.linalg.norm(v); return ID if s < 1e-6 else qa(v / s, np.degrees(np.arctan2(s, n[2])))
def cape(a, m, inner, w=1., L=1.32, nu=30, nv=66, spread=150, flare=1.5, pleats=13, depth=.030, oid=9, r0=(.088, .082), y0=-.012, z0=-.004, pinrows=2, **kw):
    """a cloak hanging from the neck: over the shoulders and down the back. spread: degrees each side of the spine"""
    b = a.b; s = b.height / 1.75; c = b.h[BN['neck01']] * [0, 1, 1] + [0, y0 * s, z0 * s]; g = np.radians(np.linspace(-spread, spread, nv)) + np.pi; sh = abs(b.h[BN['upperarm01.L'], 0]) + .07 * s; X = np.zeros((nu, nv, 3)); t = np.linspace(0, 1, nu); L_ = L * s; ph = np.linspace(-1, 1, nv) * pleats * np.pi
    for j, f in enumerate(g):
        d = np.array([np.sin(f), 0, np.cos(f)]); q0 = np.array(r0) * s * w; q1 = np.array([sh * 1.06 * w, .185 * s]); run = np.hypot(d[0] * (q1[0] - q0[0]), d[2] * (q1[1] - q0[1])) * 1.08
        for i, u in enumerate(t):
            l = u * L_; q = min(1, l / run); e = np.sin(q * 1.5708) ** .9; r = q0 + (q1 - q0) * e; dn = max(0, l - run); y = c[1] - .10 * s * q ** 2 - dn; fl = 1 + (flare - 1) * (dn / L_) ** 1.05; wv = depth * s * np.cos(ph[j]) * (.12 + .88 * min(1, dn / (.5 * L_))) * (q > .3); X[i, j] = [d[0] * (r[0] * fl + wv), y, c[2] + d[2] * (r[1] * fl * (1 + .25 * dn / L_) + wv)]
    near(a, X[0, :1]); top_ = np.nonzero(t * L_ < .34 * s)[0]; lift = kw.get('thick', .012) + .008
    for _ in range(3): # the yoke lies on the shoulders, never inside them
        Y = X[top_]; d_, i_ = a.kd.query(Y.reshape(-1, 3)); e = ((Y.reshape(-1, 3) - a.X[i_]) * a.N[i_]).sum(1); D_ = (a.N[i_] * (np.maximum(0, lift - e) * (d_ < .09))[:, None]).reshape(Y.shape)
        for _ in range(2): D_[:, 1:-1] = D_[:, 1:-1] * .5 + (D_[:, 2:] + D_[:, :-2]) * .25; D_[1:-1] = D_[1:-1] * .5 + (D_[2:] + D_[:-2]) * .25
        X[top_] = Y + D_ * 1.1
    pin = np.zeros((nu, nv)); pin[:pinrows] = 1; pin[pinrows] = .5; wi, ww = near(a, X.reshape(-1, 3), 6); return Sheet(X, pin, wi, ww, mat=m, inner=inner, oid=oid, **{**dict(fat=1.06, bend=.45), **kw})
def skirt(a, m, inner=None, v=.12, L=.85, nu=16, nv=48, flare=1.5, off=.012, arc=None, oid=9, src=None, pleats=11, depth=.016, bulge=.035, **kw):
    """hangs from the hips; arc=(from, to) degrees for a panel, 0 is front"""
    if arc is None and L > .5: from .wear import XNF; a.hide |= (XNF[:, 1] < 1.0) & (XNF[:, 1] > 1.02 - L * .88) & (np.abs(XNF[:, 0]) < .30) # the knees stay under the cloth
    P_, d = ring(a, v=v, off=off, src=src, n=96); th = np.arctan2(d[:, 0], d[:, 2]); g = np.radians(np.linspace(*(arc or (-180, 180)), nv, endpoint=arc is not None)); X = np.zeros((nu, nv, 3)); c = np.array([P_[:, 0].mean(), 0, P_[:, 2].mean()]); s = a.b.height / 1.75; hipw = a.b.h[BN['upperleg01.L'], 0] + .085 * s
    for j, f in enumerate(g):
        i = int(np.argmin(np.abs((th - f + np.pi) % (2 * np.pi) - np.pi))); p = P_[i]; q = p - c; q[1] = 0; r = np.linalg.norm(q); wv = np.cos(j / nv * pleats * 2 * np.pi)
        for u in range(nu): t = u / (nu - 1); e = 1 + (flare - 1) * t + wv * depth * s * (.15 + .85 * t) / r; X[u, j] = [c[0] + d[i][0] * max(r * e, 0) + d[i][0] * bulge * s * np.sin(min(1, t * 5) * 1.57), p[1] - t * L * s, c[2] + d[i][2] * r * e + d[i][2] * bulge * s * np.sin(min(1, t * 5) * 1.57)]
    pin = np.zeros((nu, nv)); pin[0] = 1; wi, ww = near(a, X.reshape(-1, 3), 6); return Sheet(X, pin, wi, ww, closed=arc is None, mat=m, inner=inner, oid=oid, **kw)


def notch(sel, x=.03, v0=.5, v1=9., back=False):
    """cut a garment open down the front between two heights"""
    b = _X[:, 2] < _midz if back else _X[:, 2] > _midz; return sel & ~((np.abs(_X[:, 0]) < (x if np.isscalar(x) else np.interp(VT, [v0, v1], x))) & b & (VT > v0) & (VT < v1) & (ARMW < .5))
from .wear import _X, _nb
_midz = _nb.h[BN['spine03'], 2] - .01
def tails(a, m, inner=None, v=.10, L=.22, off=.022, arc=14, oid=3, flare=.012, nu=9, nv=72, up=.012):
    """the bottom of a jacket: it goes round the hips as one piece and follows them, without a seam"""
    from scipy.spatial import ConvexHull
    k = a.b.height / 1.75; P0, d0 = ring(a, v=v, off=0, n=96); y0 = P0[:, 1].mean(); body = a.X[(np.abs(a.X[:, 0]) < .27 * k * max(1, abs(a.b.h[BN['upperleg01.L'], 0]) / .11)) & (a.X[:, 1] < y0 + .05) & (a.X[:, 1] > y0 - L * k - .06)]; g = np.radians(np.linspace(arc, 360 - arc, nv)); D = np.stack([np.sin(g), np.cos(g)], 1); c = np.array([0, P0[:, 2].mean()]); R = np.zeros((nu, nv)); ys = y0 + up * k - np.linspace(0, 1, nu) * (L + up) * k
    for i, y in enumerate(ys):
        q = body[np.abs(body[:, 1] - y) < .016][:, [0, 2]] - c; h = q[ConvexHull(q).vertices]; e = np.roll(h, -1, 0) - h; n = np.stack([e[:, 1], -e[:, 0]], 1); n = n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; w = (n * h).sum(1); s_ = np.sign(w); n, w = n * s_[:, None], w * s_; t = w[None] / np.maximum(D @ n.T, 1e-6); t[D @ n.T <= 1e-6] = 9; R[i] = t.min(1)
    R = np.maximum.accumulate(R, 0) * .75 + R * .25
    for _ in range(3): R[:, 1:-1] = R[:, 1:-1] * .5 + (R[:, 2:] + R[:, :-2]) * .25; R[1:-1] = R[1:-1] * .5 + (R[2:] + R[:-2]) * .25
    t = np.linspace(0, 1, nu)[:, None]; R = R + (off + .0012) * k + flare * k * t; X = np.stack([c[0] + D[None, :, 0] * R, np.repeat(ys[:, None], nv, 1), c[1] + D[None, :, 1] * R], 2); g0 = grid(X); S_ = Sub(g0.q, len(g0.P)); Y = S_.smooth(X.reshape(-1, 3)); Q = S_.Q; N_ = normals(f4(Y), i4(tri2(Q))); Q = Q if (N_ * (Y - [c[0], 0, c[1]]))[:, [0, 2]].sum() > 0 else Q[:, ::-1]; full, _ = solid(Y, Q, .0030); full.A[:, 0] = f4(full.P[:, 1]); full.A[:, 7] = 0; full.A[:, 2] = 1; a.add(full, *near(a, full.P, 10), m, oid)
    if inner is not None: b = solid(Y - normals(f4(Y), i4(tri2(Q))) * .0045, Q, .0010)[0]; b.A[:, 2] = .35; a.add(b, *near(a, b.P, 10), inner, oid + 40)
    return full
def top(a, m, hem=-.06, sl=1.93, off=.010, fold=.006, neck=(1.05, .10), soft=6, oid=1, open=None, vee=None, foldf=1., band=None, **k):
    """anything worn on the trunk. neck=(height behind, how much lower in front); vee=(bottom, half width); open=(half widths at hip, chest, neck)"""
    z = zone(torso=(hem - .12, 1.3), arms=min(sl + .22, 2.4), neck=.10); c = put(a, shell(a, z, off, soft, folds=fold, foldf=foldf, cut=trim(hem=hem, sl=sl, neck=neck, vee=vee, open=open), **k), m, oid)
    if band is not None: P_, d = ring(a, v=hem + .035, off=off + .001, src=None); belt(a, hem + .035, band, .020, .004, off + .001, oid=oid + 40)
    return c
def pants(a, m, top=.33, leg=1.95, off=.009, fold=.007, soft=5, oid=4, foldf=1., **k): return put(a, shell(a, zone(torso=(-.8, top + .12), legs=leg + .2), off, soft, folds=fold, foldf=foldf, shoe=False, cut=trim(waist=top, leg=leg), **k), m, oid)
def neckband(a, m, off=.013, h=.045, v=.965, oid=15, **k): return put(a, shell(a, zone(torso=(v, 1.3), neck=h), off, 3, cover=False, **k), m, oid)
FE = lambda c='#99a1a9', **k: mat('flat', c, '#565d68', **_kw(dict(gloss=.45, gpow=30, black=.2, rim=.8), k))
def collar(a, m, h=.036, fold=.040, gap=13, tip=.030, off=.010, flare=.013, oid=15, v=1.035, tilt=24, n=40, stand=False):
    """a shirt collar round the neck: stands up, folds over, points at the front"""
    k = a.b.height / 1.75; P_, d = ring(a, v=v, off=off, tilt=tilt, n=120, zoff=a.b.h[BN['neck01'], 2]); th = np.arctan2(d[:, 0], d[:, 2]); g = np.radians(np.linspace(gap, 360 - gap, n)); g = (g + np.pi) % (2 * np.pi) - np.pi; i = [int(np.argmin(np.abs((th - q + np.pi) % (2 * np.pi) - np.pi))) for q in g]; B, D_ = P_[i], d[i]; f = np.abs(np.linspace(-1, 1, n)) ** 6; rows = [B, B + np.array([0, h * .6 * k, 0]) + D_ * .003, B + np.array([0, h * k, 0]) + D_ * .006]
    if not stand: rows += [B + np.array([0, h * k * .92, 0]) + D_ * (.006 + flare * .7), B + np.array([0, (h * .45 - fold * .2) * k, 0]) + D_ * (.009 + flare)[None] if False else B + np.array([0, (h * .45 - fold * .2) * k, 0]) + D_ * (.009 + flare), B + np.stack([0 * f, (h - fold - tip * f) * k, 0 * f], 1) + D_ * (.011 + flare * 1.35 + .004 * f[:, None])]
    X = np.array(rows); g0 = grid(X); S_ = Sub(g0.q, len(g0.P)); Y = S_.smooth(g0.P); full, _ = solid(Y, S_.Q if (normals(f4(Y), i4(tri2(S_.Q))) * (Y - Y.mean(0)))[:, [0, 2]].sum() > 0 else S_.Q[:, ::-1], .0022); full.A[:, 7] = .3; bi = np.zeros((len(full.P), 2), 'i4'); bi[:] = [BN['neck01'], BN['spine01']]; bw = np.full((len(full.P), 2), .5, 'f4'); a.add(full, bi, bw, m, oid)
def rolled(a, m, at=1.05, off=.011, oid=16, w=.022): limb(a, m, at, w, off, .009, oid=oid, tilt=5); limb(a, m, at + .02, w * .5, off + .006, .006, oid=oid, tilt=-4)
def bands(a, m, v0, v1, n, off=.003, w=.034, oid=17, seed=0, th=.0022):
    """bandages round the ribs"""
    r = np.random.default_rng(seed)
    for i in range(n): belt(a, v0 + (v1 - v0) * i / max(1, n - 1), m, w, th, off + .0015 * (i % 2), r.uniform(-7, 7), oid=oid + (i % 3))
def fur(a, mesh, c, c2=None, n=900, L=.05, w=.008, lift=.55, grav=.35, oid=18, out=.35, comb=None, seed=0, where=None, height=.02, seg=5, jitter=.3, m=None, weights=None):
    """tufts growing from a garment"""
    rng = np.random.default_rng(seed + a.seed); P_, N, T = np.asarray(mesh.P, float), np.asarray(mesh.N, float), mesh.T; W = np.ones(len(P_)) if where is None else where(P_, N).astype(float); X, Nn, t, B = seeds(P_, N, T, W, n, rng, .75); cb = comb or (lambda p, s: np.stack([p[:, 0] * 2.2, -np.ones(len(p)), (p[:, 2] - .02) * 2.], 1)); LL = L * (1 + rng.uniform(-jitter, jitter, len(X))); C, O = grow(X, Nn, lambda p, s: nz(nz(cb(p, s)) + Nn * out), LL, None, seg, lift, 0, height, grav, rng=rng, wander=.35); ms = tubes(C, O, w * (1 + rng.uniform(-.3, .4, len(X))), .5, 5, 1.5, rid=rng.random(len(X)), soft=.6); a.add(ms, *(weights(ms.P) if weights else near(a, np.repeat(X, len(ms.P) // len(X), 0), 4)), m or S.hairmat(c, c2, halo=.35, strands=.5), oid); return ms
def apron(a, m, inner=None, v=.24, L=.62, w=56, bib=.72, oid=12, off=.022, host=None, **k):
    z = zone(torso=(.20, bib)); z &= (_X[:, 2] > _midz + .02) & (np.abs(_X[:, 0]) < .125); put(a, shell(a, z, off, 6, cover=False, tese=(160, .075)), m, oid); tie = strap(a, [(.095, bib - .02), (.075, 1.0)], m, .012, .003, off - .004, oid=oid + 1); strap(a, [(-.095, bib - .02), (-.075, 1.0)], m, .012, .003, off - .004, oid=oid + 1); belt(a, v + .02, m, .011, .004, off - .002, oid=oid + 2); s = skirt(a, m, inner, v=v, L=L, arc=(-w, w), nv=26, flare=1.18, off=off, oid=oid + 3, pleats=2, depth=.008, **k); return s.follow(host, w) if host else s
def pocket(a, x, v, w, h, m, off=.012, src=None, flap=True, button=None, oid=19, side=1):
    P_, N = path_on(a, [(x, v + h / 2), (x, v - h / 2)], src, off, side=side); q = slab(P_, N, w, .003); a.add(q, *near(a, q.P), m, oid)
    if flap: P2, N2 = path_on(a, [(x, v + h / 2 + .004), (x, v + h * .16)], src, off + .003, side=side); q = slab(P2, N2, w * 1.06, .003); a.add(q, *near(a, q.P), m, oid + 1)
    if button is not None: P2, N2 = path_on(a, [(x, v + h * .22), (x, v + h * .20)], src, off + .006, side=side); c = P2[0]; b = ball(c, .0065, 6, (1, 1, .5)); a.add(b, *near(a, np.repeat(c[None], len(b.P), 0)), button, oid + 2)
    return P_.mean(0), N.mean(0)
def buttons(a, x, v0, v1, n, m, r=.0075, off=.012, src=None, oid=20, side=1):
    for v in np.linspace(v0, v1, n): P_, N = path_on(a, [(x, v), (x, v - .01)], src, off, side=side); b = ball(P_[0], r, 6, (1, 1, .6)); a.add(b, *near(a, np.repeat(P_[:1], len(b.P), 0)), m, oid)
def seam(a, pts, w=.0011, off=.011, src=None, side=1, col=None, n=5):
    """an ink line on a garment: follows the body"""
    P_, N = path_on(a, pts, src, off, n=n, side=side); bi, bw = near(a, P_); k = np.sin(np.linspace(.25, 2.9, len(P_))) * w
    def f(s, pg, M, oid, flags): X, Nn = skin(f4(P_), f4(N), bi, bw, M); vis = ((pg.eye - X) * Nn).sum(1) > -.05; pg.stroke(X + Nn * .0015, k * vis, col=col)
    if off < .005: f.k, f.P = k, P_ # on the skin: goes away where something is worn over it
    a.extra.append(f)
def pads(a, m, r=.082, sq=(1.05, .75, 1.0), up=.028, out=.02, oid=22, n=1, sides=(1, -1), step=.055):
    """shoulder plates"""
    b = a.b; k = b.height / 1.75
    for g in sides:
        for i in range(n):
            c = b.h[BN['upperarm01.L']] * [g, 1, 1] + np.array([g * (out + i * step * .55), up - i * step, 0]) * k; q = ball((0, 0, 0), r * k * (1 - .06 * i), 12, sq); keep = (q.P[:, 1] > -.018 * k)[q.T].all(1); s = Mesh(q.P, q.T[keep], q.N, q.R, q.A); s = place(s, c, qa((0, 0, 1), -g * (18 + 16 * i))); w = np.zeros((len(s.P), 3), 'f4'); bi = np.zeros((len(s.P), 3), 'i4'); bi[:] = [BN['shoulder01.L' if g > 0 else 'shoulder01.R'], BN['upperarm01.L' if g > 0 else 'upperarm01.R'], BN['clavicle.L' if g > 0 else 'clavicle.R']]; w[:] = [.45, .55 - .2 * (i == 0), .2 * (i == 0)]; a.add(s, bi, w, m, oid + i)
def scarf(a, m, r=.072, th=.024, y=.035, turns=2, oid=25, seed=3, n=72, giu=.012):
    b = a.b; k = b.height / 1.75; c = b.h[BN['neck01']] + np.array([0, y, .012]) * k; rg = np.random.default_rng(seed); ms = []
    for i in range(turns): g = np.linspace(0, 2 * np.pi, n, endpoint=False); ph = rg.uniform(0, 6, 4); rr = (r + .012 * (turns - 1 - i)) * (1 + .05 * np.sin(g * 3 + ph[0])) * k; P_ = c + np.stack([np.sin(g) * rr, (.004 * np.sin(g * 2 + ph[1]) + .008 * np.sin(g + ph[2]) + i * th * .95 - giu * np.cos(g)) * 1. * k, np.cos(g) * rr * 1.02], 1); P_ = np.vstack([P_, P_[:1]]); t = tube(P_, th * .62 * k * (1 + .16 * np.sin(np.linspace(0, 6.283 * 9, n + 1) + ph[3])), 10); ms.append(t)
    q = join(ms); bi = np.zeros((len(q.P), 3), 'i4'); bi[:] = [BN['neck01'], BN['spine01'], BN['neck02']]; bw = np.zeros((len(q.P), 3), 'f4'); bw[:] = [.5, .3, .2]; q.A[:, 7] = .8; a.add(q, bi, bw, m, oid)
def fullbeard(L=.016, n=560, w=.0031, col=None, dark=.62, paint=1., moust=True, mask=None, sideburns=True, **k):
    """a grown beard: the skin under it is painted like a scalp"""
    def f(a):
        M_ = BEARD if mask is None else mask; h = hexc(col) if col else a.hairc; m = (ss(-1.5, 5, M_) * (1 - LIPS))[:, None] if mask is None else ss(-1, 3, M_)[:, None] * (1 - LIPS[:, None]); m = m * paint; a.A[:, 4:7] = a.A[:, 4:7] * (1 - m) + np.array([q * dark / max(.05, s) for q, s in zip(h, a.skinc)]) * m; a.A[:, 7] = np.where((m[:, 0] > .3) & (paint > .8), 0, a.A[:, 7]); S.beard(L, n, w, mask=mask, col=col, moust=moust, **k)(a)
    return f
def bald(a): a.hairmask = None
_kw = lambda d, k: {**d, **k}
GOLD = lambda **k: mat('flat', '#cf9f45', '#8a5f2a', **_kw(dict(gloss=.5, gpow=46, rim=.7, black=.25), k))
IRON = lambda c='#59606b', **k: mat('metal', c, '#c9d0d6', '#8a929c', '#23262f', **_kw(dict(p=(.5, .8, .5, 0, 0), rim=.9), k))
BRONZE = lambda **k: mat('metal', '#6e4a24', '#f0c98a', '#b98445', '#2e1c10', **_kw(dict(p=(.4, .85, .2, 0, 0), rim=.9), k))
LEATHER = lambda c='#5a3d2b', c1=None, **k: mat('flat', c, c1, **_kw(dict(gloss=.22, gpow=26, fold=.8, foldf=10), k))
_AXA = (('upperarm01', 'lowerarm01'), ('lowerarm01', 'wrist')); _AXL = (('upperleg01', 'lowerleg01'), ('lowerleg01', 'foot'))
def limbseam(a, pts, w, off, leg=False, col=None):
    """an ink line on both arms or both legs: points (how far down, angle: 0 front, 90 outside, 180 back, -90 inside)"""
    from .wear import TARMF, TLEGF, ARMF, LEGF
    b = a.b; t_, m_ = (TLEGF, LEGF) if leg else (TARMF, ARMF); p = catmull(np.array(pts, float), 6)
    for g, S in ((1, '.L'), (-1, '.R')):
        ok = np.nonzero((m_ > .6) & (a.X[:, 0] * g > 0))[0]; P_ = a.X[ok] * [g, 1, 1]; t = t_[ok]; ph = np.zeros(len(ok)); rad = np.zeros(len(ok))
        for j, (p0, p1) in enumerate(_AXL if leg else _AXA):
            A, B = b.h[BN[p0 + S]] * [g, 1, 1], b.h[BN[p1 + S]] * [g, 1, 1]; u = nz(B - A); fz = nz(np.array([0, 0, 1.]) - u * u[2]); o = np.cross(fz, u); s_ = (t < 1) if j == 0 else (t >= 1); d = P_[s_] - A; ph[s_] = np.arctan2(d @ o, d @ fz); rad[s_] = np.hypot(d @ o, d @ fz)
        L = .42 if leg else .26; q = np.radians(p[:, 1]); D_ = np.hypot((p[:, None, 0] - t[None]) * L, rad[None] * np.abs(np.angle(np.exp(1j * (q[:, None] - ph[None]))))); i = np.argsort(D_, 1)[:, :7]; ww = 1 / (np.take_along_axis(D_, i, 1) + 3e-3) ** 2; ww /= ww.sum(1, keepdims=True); Pt = (a.X[ok][i] * ww[..., None]).sum(1); Nn = nz((a.N[ok][i] * ww[..., None]).sum(1))
        for _ in range(3): Pt[1:-1] = Pt[1:-1] * .5 + (Pt[2:] + Pt[:-2]) * .25
        Pt = Pt + Nn * off; bi, bw = near(a, Pt); k = np.sin(np.linspace(.2, 2.95, len(Pt))) * w
        def f(s, pg, M, oid, flags, P1=f4(Pt), N1=f4(Nn), bi=bi, bw=bw, k=k): X, n_ = skin(P1, N1, bi, bw, M); vis = ((pg.eye - X) * n_).sum(1) > -.05; pg.stroke(X + n_ * .0015, k * vis, col=col)
        if off < .005: f.k, f.P = k, Pt
        a.extra.append(f)
def limbs(a, k=1., off=.001):
    """shoulder cap, the two heads of the arm, forearm cords; thigh, the drop above the knee, calf"""
    w = .0013 * k
    for pts, m in (([(.06, 5), (.24, 38), (.40, 72), (.45, 92)], 1.5), ([(.45, 92), (.32, 128), (.12, 160)], 1.4), ([(.50, 84), (.72, 82), (.95, 66)], 1.2), ([(.70, -22), (.86, -2), (.95, 22)], 1.), ([(.48, 178), (.70, 162), (.80, 132)], 1.), ([(.98, 72), (1.22, 52), (1.62, 26)], 1.2), ([(1.06, 118), (1.34, 104), (1.66, 98)], .9)): limbseam(a, pts, w * m, off)
    for pts, m in (([(.12, 52), (.42, 58), (.78, 44)], 1.2), ([(.56, -8), (.76, -34), (.92, -44), (.965, -20)], 1.4), ([(.66, 18), (.84, 34), (.94, 26)], 1.1), ([(.10, 22), (.34, -20), (.62, -66)], 1.1), ([(1.03, 26), (1.08, 0), (1.03, -26)], .9), ([(1.10, 62), (1.34, 58), (1.62, 40)], 1.1), ([(1.12, -58), (1.34, -72), (1.56, -58)], 1.1), ([(1.14, 180), (1.32, 180), (1.46, 178)], 1.1), ([(1.36, 118), (1.50, 146), (1.44, 176)], 1.2), ([(1.40, -118), (1.55, -148), (1.46, -178)], 1.2), ([(.40, 150), (.70, 160), (.95, 140)], 1.)): limbseam(a, pts, w * m, off, True)
def anatomy(a, k=1., back=True, abs_=1., front=True, skip=None, off=.001, limb=None):
    """the muscles of a bare torso, inked: collarbones, chest, ribs, belly, shoulder blades, spine"""
    s = a.b.height / 1.75; f = max(.6, abs(a.b.h[BN['upperarm01.L'], 0]) / .188 / s); _s = globals()['seam']; ok = lambda pts: skip is None or not any(skip[0] < v < skip[1] for _, v in pts); seam = lambda a_, pts, *r: _s(a_, pts, *r) if ok(pts) else None; q = lambda pts, w, side=1: [seam(a, [(g * x * s * f, v) for x, v in pts], w / 1000 * k, off, None, side) for g in (1, -1)]
    if front:
        q([(.012, .915), (.045, .930), (.085, .945), (.122, .965)], 1.4); q([(.010, .570), (.045, .545), (.085, .548), (.118, .585), (.138, .650)], 2.6); q([(.126, .70), (.146, .77), (.150, .84)], 1.6); seam(a, [(0, .80), (.001, .69), (0, .585)], .0013 * k, off); seam(a, [(0, .53), (.001, .42), (0, .30)], .0014 * k * abs_, off); seam(a, [(-.004, .262), (0, .252), (.004, .262)], .0022, off)
        q([(.014, .515), (.045, .475), (.075, .420), (.098, .360)], 1.7); q([(.120, .20), (.092, .125), (.060, .05)], 1.8)
        for v, w in ((.462, 1.2), (.392, 1.3), (.322, 1.2)): q([(.007, v), (.032, v - .008), (.052, v + .006)], w * abs_)
        q([(.060, .455), (.066, .36), (.062, .26), (.050, .13)], 1.2 * abs_)
        for i in range(3): q([(.112 + .006 * i, .535 - .045 * i), (.098 + .004 * i, .515 - .045 * i), (.104 + .004 * i, .492 - .045 * i)], 1.2)
    if getattr(a, 'sculpt', 0) if limb is None else limb: limbs(a, k * min(1.2, .55 + .45 * a.sculpt), off)
    if back: seam(a, [(0, .93), (.001, .6), (0, .3), (0, .10)], .0020 * k, off, None, -1); q([(.045, .85), (.062, .74), (.085, .645), (.115, .625)], 1.8, -1); q([(.030, .62), (.055, .48), (.085, .36)], 1.3, -1); q([(.03, .30), (.036, .2), (.028, .08)], 1.2, -1)
