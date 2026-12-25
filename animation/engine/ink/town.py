"""Houses, streets, things people own: the pieces every town of Battleworld is made of."""
import numpy as np
from .core import *; from .rig import *; from .build import *; from .hair import nz
# groups of a house: 0 wall 1 trim 2 dark glass 3 roof 4 wood 5 iron 6 lit glass
def house(w=6., floors=3, d=7., seed=0, fh=3.1, door=True, roof='tetto', shop=False, arch=True, balcony=.35, win=(.95, 1.55), h0=3.5, y0=-2.5, trim=True, gap=1.95, lit=.2, plain=False):
    """front at z = 0 looking to +z, centred in x; returns mesh and the list of shutters (hinge point, side, height)"""
    q = np.random.default_rng(seed); H = h0 + fh * floors; holes = []; M = []; sh = []; n = max(1, int((w - .7) / gap)); xs = (np.arange(n) - (n - 1) / 2) * min(gap * 1.05, (w - .6) / n) + w / 2; dk = q.integers(n) if door else -1
    for i, x in enumerate(xs):
        if i == dk: holes.append((x - .58, x + .58, 0, 2.55, .58 if arch else 0)); M.append(box(1.08, 2.5, .08, (x - w / 2, 0, -.30), g=4)); M += [box(.03, 2.4, .02, (x - w / 2 + a, 0.05, -.25), g=5) for a in (-.18, .18)]; M.append(box(1.5, .16, .5, (x - w / 2, -.14, .22), g=1))
        elif shop: holes.append((x - .75, x + .75, .75, 2.45, .3 if arch else 0)); M.append(box(1.5, 1.9, .04, (x - w / 2, .7, -.28), g=2)); M += [box(.05, 1.75, .05, (x - w / 2 + a, .72, -.24), g=4) for a in (-.38, 0, .38)]; M.append(box(1.8, .1, .32, (x - w / 2, .68, .08), g=1))
        else: holes.append((x - .36, x + .36, 1.15, 2.35, .36 if arch else 0)); M.append(box(.72, 1.25, .04, (x - w / 2, 1.12, -.28), g=2)); M += [box(.03, 1.2, .03, (x - w / 2 + a, 1.15, -.10), g=5) for a in (-.2, 0, .2)] + [box(.72, .03, .03, (x - w / 2, 1.15 + a, -.10), g=5) for a in (.35, .75)]
    for f in range(floors):
        y = h0 + fh * f + .72; ww, wh = win[0], win[1] * (1 - .12 * f)
        for i, x in enumerate(xs):
            holes.append((x - ww / 2, x + ww / 2, y, y + wh, (ww / 2 if arch and f == 0 and seed % 3 == 0 else 0))); g_ = 6 if q.random() < lit else 2; M.append(box(ww, wh + .1, .04, (x - w / 2, y - .05, -.27), g=g_)); M += [box(.05, wh, .05, (x - w / 2, y, -.23), g=4), box(ww, .05, .05, (x - w / 2, y + wh * .62, -.23), g=4)]; sh.append((x - w / 2 - ww / 2, y, ww / 2, wh)); 
            if trim: M.append(box(ww + .34, .10, .26, (x - w / 2, y - .10, .07), g=1)); M.append(box(ww + .30, .12, .20, (x - w / 2, y + wh + .02, .05), g=1)) if not plain else None
            if q.random() < balcony and f < 2 and not plain: # iron balcony
                M.append(box(ww + .7, .10, .75, (x - w / 2, y - .16, .37), g=1)); M += [box(.025, .85, .025, (x - w / 2 + a, y - .06, .70), g=5) for a in np.linspace(-(ww + .6) / 2, (ww + .6) / 2, 9)] + [box(ww + .64, .04, .04, (x - w / 2, y + .78, .70), g=5)] + [box(.04, .04, .7, (x - w / 2 + a, y + .78, .36), g=5) for a in (-(ww + .6) / 2, (ww + .6) / 2)]
                if q.random() < .6: M += [ball_((x - w / 2 + a, y + .02, .52), .16, 7) for a in (-.25, .1, .35)]
    M.append(wall((0, 0), (w, 0), H, .35, holes, g=0, back=False)); M[-1].P[:, 0] -= w / 2; M[-1].R = M[-1].P.copy()
    if y0 < 0: M.append(box(w, -y0, d, (0, y0, -d / 2), g=0, base=False))
    M += [box(.02, H, d, (-w / 2 + .01, 0, -d / 2), g=0), box(.02, H, d, (w / 2 - .01, 0, -d / 2), g=0), box(w, H, .02, (0, 0, -d + .01), g=0)]
    if trim:
        for f in range(floors): M.append(cornice((-w / 2, 0), (w / 2, 0), h0 + fh * f - .10, g=1))
        M.append(cornice((-w / 2, 0), (w / 2, 0), H - .25, prof=((0, 0), (.14, .05), (.16, .18), (.34, .24), (.36, .40), (0, .40)), g=1, ends=.12)); M.append(box(w + .10, .55, .12, (0, 0, .03), g=1))
    if roof == 'tetto': e = .45; hh = d * .24; pr = [(-e, 0), (d / 2, hh), (d + e, 0), (d + e, -.14), (d / 2, hh - .16), (-e, -.14)]; M.append(extrude([(a, b) for a, b in pr], w + .3, (w / 2 + .15, H + .14, 0), 90, g=3)); M[-1] = M[-1]
    elif roof == 'piano': M += [box(w, .7, .25, (0, H, -.13), g=0), box(w + .1, .12, .4, (0, H + .7, -.13), g=1), box(w, .1, d, (0, H, -d / 2), g=1)]
    if q.random() < .7: cx = q.uniform(-w * .3, w * .3); M += [box(.55, 1.7, .55, (cx, H + .7, -d * .35), g=0), box(.72, .12, .72, (cx, H + 2.4, -d * .35), g=1), cyl(.12, .35, (cx, H + 2.5, -d * .35), 10, g=3)]
    return join(M), sh, H
def ball_(c, r, g=0): from .wear import ball; m = ball(c, r, 5); m.R = m.P.copy(); m.G[:] = g; return m
def shutter(w=.48, h=1.5):
    """one leaf hinged at x = 0, hanging to +x, slats"""
    M = [box(.06, h, .045, (.03, 0, 0)), box(.06, h, .045, (w - .03, 0, 0)), box(w, .07, .045, (w / 2, 0, 0)), box(w, .07, .045, (w / 2, h - .07, 0)), box(w, .06, .045, (w / 2, h * .5, 0))] + [box(w - .1, .05, .02, (w / 2, y, 0), r=RX(28)) for y in np.arange(.10, h - .1, .085)]; return join(M)
def leaves(sh, at, yaw, op): # the shutters of a house, opened by op (degrees)
    L, R = [], []
    for k, (x, y, w, h) in enumerate(sh):
        a = op(k) if callable(op) else op; base = X4(at, yaw)
        L.append(base @ X4((x, y, .02), -a, s=(w / .48, h / 1.5, 1))); R.append(base @ X4((x + 2 * w, y, .02), a) @ np.diag([-w / .48, h / 1.5, 1, 1]))
    return np.stack(L + R)[:, :3] if L else np.zeros((0, 3, 4))
def wheel(r=.42, n=10, w=.06, g=0):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False); M = [turned([(r - .05, -w / 2), (r, -w / 2), (r, w / 2), (r - .05, w / 2), (r - .05, -w / 2)], n=28, g=g, rot=RX(90)), cyl(.07, w * 2.2, (0, 0, -w * 1.1), 12, g=g, rot=RX(90))] + [box(.035, r - .06, .035, (0, 0, 0), r=RZ(np.degrees(t)), g=g) for t in a]; return join(M)
def milkcan(at=(0, 0, 0), s=1., g=0): return join([turned([(0, 0), (.15, 0), (.16, .02), (.16, .34), (.15, .37), (.08, .45), (.08, .50), (.11, .52), (.11, .55), (0, .56)], at, 16, g=g, s=s), move(turned([(.012, 0), (.012, .001)], n=4), at)])
def cart(): # a two-wheeled cart, shafts to +z; groups 0 wood 1 iron/tin 2 wheels
    M = [box(1.0, .07, 1.5, (0, .72, 0)), box(.05, .34, 1.5, (-.5, .75, 0)), box(.05, .34, 1.5, (.5, .75, 0)), box(1., .34, .05, (0, .75, -.75)), box(.06, .06, 1.7, (-.40, .74, 1.5)), box(.06, .06, 1.7, (.40, .74, 1.5)), cyl(.035, 1.24, (-.62, .5, -.1), 10, g=1, rot=RZ(-90)), box(.06, .25, .2, (-.4, .5, -.1)), box(.06, .25, .2, (.4, .5, -.1)), box(.05, .7, .05, (-.4, .04, .85))]
    for i, (x, z) in enumerate([(-.27, -.5), (.1, -.5), (-.25, -.08), (.15, -.1), (-.22, .35), (.2, .36)]): M.append(milkcan((x, .79, z), 1., 1))
    return join(M)
def sack(at=(0, 0, 0), s=1., g=0, seed=0): q = np.random.default_rng(seed); return turned([(0, 0), (.20, .01), (.25, .10), (.26, .28), (.23, .46), (.14, .56), (.07, .60), (.10, .66), (.12, .70)], at, 14, g=g, s=s * q.uniform(.92, 1.08))
def loaf(at=(0, 0, 0), l=.32, r=.075, yaw=0, g=0):
    t = np.linspace(-1, 1, 11); rr = r * np.sqrt(np.maximum(0, 1 - np.abs(t) ** 2.6)); m = turned(np.c_[np.maximum(rr, .002), t * l / 2], n=12, rot=RZ(90)); m.P[:, 1] = np.maximum(m.P[:, 1] * .82, -.35 * r); m.N = normals(m.P, m.T); m = move(m, (at[0], at[1] + .35 * r, at[2]), yaw); m.G[:] = g; return m
def basket(at=(0, 0, 0), r=.24, h=.26, g=0): return turned([(0, .01), (r * .75, .01), (r, h), (r * 1.06, h), (r * 1.06, h + .02), (r * .96, h + .02), (r * .72, .04), (0, .04)], at, 18, g=g)
def table(w=1.8, d=.8, h=.86, at=(0, 0, 0), yaw=0, g=0): return move(join([box(w, .07, d, (0, h - .07, 0), g=g)] + [box(.09, h - .07, .09, (a * (w / 2 - .1), 0, b * (d / 2 - .1)), g=g) for a in (-1, 1) for b in (-1, 1)] + [box(w - .2, .08, .04, (0, h - .2, a * (d / 2 - .1)), g=g) for a in (-1, 1)]), at, yaw)
def stool(at=(0, 0, 0), h=.48, r=.17, g=0): return move(join([cyl(r, .05, (0, h - .05, 0), 14, g=g)] + [rope([(np.cos(a) * r * .6, h - .05, np.sin(a) * r * .6), (np.cos(a) * r * 1.05, 0, np.sin(a) * r * 1.05)], .02, 6, g=g) for a in (.5, 2.6, 4.7)]), at)
def lampion(at=(0, 0, 0), h=3.6, g=0, gl=1): return move(join([turned([(.16, 0), (.16, .12), (.09, .2), (.07, .5), (.045, .6), (.04, h - .5), (.07, h - .46), (.03, h - .4)], n=12, g=g), turned([(.09, h - .4), (.17, h - .02), (.09, h + .1), (0, h + .2)], n=6, g=g, a0=30, a1=390), turned([(.075, h - .36), (.145, h - .04)], n=6, g=gl, a0=30, a1=390)]), at)
_b = {}
def bocca(k=1.): # k: how far the jaw is down
    """a Mouth: a bronze face with the jaw wide open, looking to +z, one metre tall. groups 0 bronze 1 black 2 stone"""
    kb = 'b' if k == 1. else ('b', round(float(k), 2))
    if kb not in _b:
        from .face import _nb as b, units, SUB, SKV, FT_; from .body import BN; from .actor import _W; from .hair import nz
        q = np.tile(ID, (NJ, 1)); u = units({'JawDrop': 1.55 * k, 'LeftInnerBrowUp': 1.3, 'RightInnerBrowUp': 1.3, 'LeftUpperLidClosed': .7, 'RightUpperLidClosed': .7, 'LeftBrowDown': .5, 'RightBrowDown': .5}); M = b.bones(q, b.stand, u); X = SUB.smooth(b.V[SKV]); N = normals(f4(X), i4(FT_)); P_, N = skin(f4(X), N, _W[0], _W[1], M); hp = b.X[I['head']]; r = X - b.h[BN['head']]; ok = (r[:, 2] > .012) & (r[:, 1] > -.105) & (r[:, 1] < .135) & (np.abs(r[:, 0]) < .073); T = FT_[ok[FT_].all(1)]; v = np.unique(T); mp = np.full(len(X), -1); mp[v] = np.arange(len(v)); s = 1 / .26; m = Mesh((P_[v] - hp - [0, -.005, .03]) * s, mp[T], N[v]); m.R = m.P.copy()
        k = 28; a = np.linspace(0, 2 * np.pi, k, endpoint=False); e = np.stack([.335 * np.cos(a), .50 * np.sin(a) - .03], 1); o = [rope(np.c_[e, 0 * a + .02][np.r_[np.arange(k), 0, 1]], .055, 8), flat(np.c_[e * 1.02, 0 * a - .02], [tuple(range(k))], g=1)]; _b[kb] = join([m, *o, extrude(np.c_[e * 1.22], .16, (0, 0, -.02), g=2)])
    return _b[kb]
