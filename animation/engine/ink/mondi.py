"""The world from above: lands sewn together by somebody in a hurry, flown over in one breath (scene 2)."""
from .luoghi import *; from .luoghi import st_
from . import fx as FX
from .crowd import Crowd
from .helios import Arena, BRONZE, RED, RED2, TRIM
def mixs(a, b, k): # two looks, one passing into the other
    o = {}; f = lambda v: np.asarray(hexc(v) if isinstance(v, str) else v, float)
    for q in {**a, **b}: x, y = f(a.get(q, b.get(q))), f(b.get(q, a.get(q))); o[q] = x + (y - x) * k
    return o
LOOK = dict(
    D=(dict(line=1.35, shade=(.52, .61, .86), mid=(.93, .95, .98), light=(1.03, 1., .97), hb=.10, hbk=.30, tb=-1.6, fw=.22, rimthr=2., fog0=150, fog1=1500, fog='#f6e2d6', fogmax=.80, vig=.12, sat=1.05, con=1.04, dot=0, dotpx=6.), dict(zenith='#7fb2da', horizon='#ffe3cc', ground='#e8d6cc', clouds=.42, cscale=.9, clight='#fff6ec', cshade='#e8c3c8')),
    A=(dict(line=1.5, shade=(.42, .52, .60), mid=(.82, .88, .87), light=(.98, 1., .97), hb=.42, hbk=.68, tb=-.30, fw=.36, rimthr=2., fog0=40, fog1=560, fog='#cbd6d4', fogmax=.95, vig=.20, sat=.90, con=1.02, dot=0, dotpx=6.), dict(zenith='#8ea6b2', horizon='#dde4df', ground='#9fb0a8', clouds=.70, cscale=1.4, clight='#f2f5f1', cshade='#a9b8bb')),
    R=(dict(line=1.9, shade=(.46, .30, .38), mid=(.92, .74, .68), light=(1.06, 1., .93), hb=.48, hbk=.74, tb=-.12, fw=.42, rimthr=.7, fog0=60, fog1=820, fog='#eaa86c', fogmax=.92, vig=.22, sat=1.12, con=1.07, dot=.45, dotpx=7.), dict(zenith='#a8402f', horizon='#ffcf86', ground='#8a3f28', clouds=.55, cscale=1.2, clight='#ffdba0', cshade='#b2503a')),
    H=(dict(line=1.8, shade=(.55, .36, .50), mid=(.93, .82, .82), light=(1.06, 1.01, .95), hb=.30, hbk=.62, tb=-.10, fw=.42, rimthr=2., fog0=260, fog1=3800, fog='#efc59c', fogmax=.80, vig=.18, sat=1.10, con=1.06, dot=.35, dotpx=7.), dict(zenith='#12808f', horizon='#e9e2b4', ground='#e8bd84', clouds=.22, cscale=1.1, clight='#fff6e0', cshade='#9cc4bd')))
def sweep(P, R, n=18, g=0): # a skin round a curve
    P = np.asarray(P, float); d = nz(np.gradient(P, axis=0)); u = np.zeros_like(P); v = nz(np.cross(d[0], [0, 1, .01]))
    for i in range(len(P)): v = nz(v - d[i] * (v @ d[i])); u[i] = v
    w = np.cross(d, u); a = np.linspace(0, 2 * np.pi, n, endpoint=False); X = P[:, None] + (u[:, None] * np.cos(a)[None, :, None] + w[:, None] * np.sin(a)[None, :, None]) * np.asarray(R, float)[:, None, None]; m = grid(X, closed_v=True); m.G[:] = g; return m
def curva(P, n): P = np.asarray(P, float); u = np.linspace(0, len(P) - 1, n); i = np.clip(u.astype(int), 0, len(P) - 2); f = (u - i)[:, None]; a, b, c, d = (P[np.clip(i + k, 0, len(P) - 1)] for k in (-1, 0, 1, 2)); return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)
def tettoia(w, d, h, hr, g=1, top=.30): return [box(w, h, d, g=0), prism([(-w / 2 - .5, -d / 2 - .5), (w / 2 + .5, -d / 2 - .5), (w / 2 + .5, d / 2 + .5), (-w / 2 - .5, d / 2 + .5)], hr, (0, h, 0), top=top, g=g)]
def finestre(w, d, h, nx=3, ny=3, g=2): return [box(1.0, 1.6, .12, ((i - (nx - 1) / 2) * w / nx, 1.6 + k * h / ny, z), g=g) for i in range(nx) for k in range(ny) for z in (-d / 2, d / 2)] + [box(.12, 1.6, 1.0, (x, 1.6 + k * h / ny, (i - (nx - 1) / 2) * d / nx), g=g) for i in range(nx) for k in range(ny) for x in (-w / 2, w / 2)]
def castello():
    M = [box(30, 34, 26), box(33, 3, 29, (0, 34, 0))] + [box(2.2, 2.6, 2.2, (sx * 15.4, 37, z)) for sx in (-1, 1) for z in np.arange(-13, 14, 4.4)] + [box(2.2, 2.6, 2.2, (x, 37, sz * 13.4)) for sz in (-1, 1) for x in np.arange(-13, 14, 4.4)]
    for x, z, h in ((-16, -14, 46), (16, -14, 40), (-16, 14, 40), (16, 14, 52)): M += [cyl(6.2, h, (x, 0, z), 12), cyl(7.0, 2.4, (x, h - 2.4, z), 12), cyl(7.6, 15, (x, h, z), 12, g=1, r2=.15)] + [box(1.1, 3.0, .5, (x, h * k, z - 6.1), g=2) for k in (.35, .6, .8)]
    a = np.radians(np.arange(6) * 60 + 30); C = np.c_[np.cos(a) * 46, np.sin(a) * 46]
    for i in range(6): p, q = C[i], C[(i + 1) % 6]; m = (p + q) / 2; M += [box(46, 14, 3.4, (m[0], -6 + 0, m[1]), np.degrees(np.arctan2(-(q - p)[1], (q - p)[0]))), cyl(5.2, 30, (p[0], -12, p[1]), 12), cyl(6.4, 9, (p[0], 18, p[1]), 12, g=1, r2=.15)]
    return join(M + [box(1.3, 3.4, .5, (x, y, -13.1), g=2) for x in (-9, -3, 3, 9) for y in (12, 22)])
def cottage(): # thatch, a barred door, blind windows
    return join([box(7.4, 2.9, 5.4), prism([(-4.5, -3.5), (4.5, -3.5), (4.5, 3.5), (-4.5, 3.5)], 3.9, (0, 2.6, 0), top=.34, g=1), box(.9, 2.4, .9, (2.2, 4.6, 0)), box(1.15, 2.05, .14, (0, 0, -2.74), g=2), box(1.7, .20, .12, (0, .62, -2.86), g=3), box(1.7, .20, .12, (0, 1.42, -2.86), g=3)] + [box(.95, .85, .12, (x, 1.1, -2.73), g=2) for x in (-2.3, 2.3)] + [box(.10, .95, .06, (x + o, 1.05, -2.82), g=3) for x in (-2.3, 2.3) for o in (-.22, .22)])
def fronda(seed=0): # a crown of leaves: flattened balls with a torn edge
    q = np.random.default_rng(seed); M = []
    for p, k in (((0, 15.5, 0), (7.6, 2.7, 7.0)), ((3.6, 12.2, 1.6), (4.2, 1.7, 4.0)), ((-3.2, 18.3, -1.2), (4.6, 1.9, 4.4)), ((-4.4, 13.4, 2.6), (3.2, 1.4, 3.0)), ((2.6, 17.6, -3.0), (3.6, 1.5, 3.4))):
        m = ball_((0, 0, 0), 1); d = nz(m.P); f = lambda w, e: np.sin(d @ np.array(w) + e); r = 1 + .10 * f((9, 5, -7), seed) * f((-6, 8, 9), 1.3) + .13 * np.abs(f((17, 3, 11), .4) * f((-13, 9, 15), 2.1)); e = 1 - .45 * np.clip(-d[:, 1], 0, 1); m.P = f4(d * r[:, None] * np.array(k) * e[:, None] + np.array(p)); m.N = f4(normals(m.P, m.T)); m.R = m.P.copy(); M.append(m)
    return join(M)
def loftz(S, n=22, g=0): # sections (z, half width, top, bottom, squareness) -> a closed skin
    a = np.linspace(0, 2 * np.pi, n, endpoint=False); X = []
    for z, w, t, b, k in S: c, d = np.cos(a), np.sin(a); f = lambda v: np.sign(v) * np.abs(v) ** k; X.append(np.stack([f(c) * w, (t + b) / 2 + f(d) * (t - b) / 2, np.full(n, z)], 1))
    m = grid(np.stack(X), closed_v=True); m.G[:] = g; return m
def testa(): # five metres of head, looking along +z; the origin is the nape
    H = loftz([(-1.6, .2, .3, -.3, 1), (-1.2, 1.5, 1.35, -1.6, 1), (.3, 1.95, 1.75, -1.85, .95), (1.5, 2.05, 1.95, -1.75, .85), (2.6, 1.65, 1.55, -1.55, .8), (4.0, 1.25, .75, -1.25, .75), (5.3, 1.20, .55, -1.10, .75), (6.2, .95, .30, -.95, .8), (6.55, .35, -.1, -.6, 1), (6.6, .02, -.34, -.36, 1)])
    G = loftz([(.2, 1.2, -1.2, -2.0, 1), (1.6, 1.62, -1.0, -2.25, .9), (3.4, 1.12, -.95, -1.95, .8), (5.2, .98, -.85, -1.62, .8), (6.1, .70, -.80, -1.35, .9), (6.35, .02, -1.0, -1.05, 1)], 16)
    O = [move(ball_((0, 0, 0), 1), (sx * 1.72, .72, 2.05), s=np.array([.30, .36, .42])) for sx in (-1, 1)]; [m.G.__setitem__(slice(None), 1) for m in O]; B = [move(ball_((0, 0, 0), 1), (sx * 1.58, 1.18, 1.95), s=np.array([.62, .34, .86])) for sx in (-1, 1)]; N = [move(ball_((0, 0, 0), 1), (sx * .46, .22, 5.95), s=np.array([.17, .13, .24])) for sx in (-1, 1)]; [m.G.__setitem__(slice(None), 2) for m in N]
    C = [loftz([(-.5, .02, .1, 0, 1), (-.2, .10, .75 - .10 * i, -.2, 1), (.5, .02, .1, -.2, 1)], 8) for i in range(4)]; return join([H, G] + O + B + N + [move(c, (0, 1.6 - .12 * i, .9 + .8 * i)) for i, c in enumerate(C)])
def albero(): return join([cyl(1.1, 15, n=7, r2=.6), move(ball_((0, 0, 0), 1), (0, 15.5, 0), s=np.array([7.6, 2.7, 7.0])), move(ball_((0, 0, 0), 1), (3.4, 12.2, 1.5), s=np.array([4.2, 1.7, 4.0])), move(ball_((0, 0, 0), 1), (-3.0, 18.2, -1.2), s=np.array([4.6, 1.9, 4.4]))])
class Volo(Luogo):
    """z is the road of the flight. 700 Doomstadt | 1200 the scar | 1400 the moor | 2200 the red jungle | 3000 the scar, the desert, Helios at 3750. The true arena is at the origin"""
    suolo, sala, hmax, viso = 'sabbia', 'aperto', 420, .35; sole = (.72, .46, -.40); colsole = (1.06, .98, .90); HZ = 3750.
    def __init__(s): super().__init__(); s.fill = .85; s.vera = Arena(); s.bianco = lambda t: 0.; s.scia = None; s.capo = lambda t: 43.; s.volta = 1e9; s.acceso = lambda i, t: 0.; s.caduta = 1e9
    def terra(s, x, z):
        x, z = np.asarray(x, float), np.asarray(z, float); g = lambda a, b, r: np.exp(-((x - a) ** 2 + (z - b) ** 2) / (2 * r * r)); D = -12 + 2.2 * np.sin(.045 * x + .02 * z) + 1.4 * np.sin(.09 * z - .03 * x)
        M = (5 * np.sin(.012 * x + .9) + 4 * np.cos(.014 * z) + 2.4 * np.sin(.031 * x + .027 * z)) * (1 - g(0, 2050, 52)) + 30 * g(-120, 1800, 58); J = (3 * np.sin(.02 * x) + 2.4 * np.cos(.026 * z)) * (1 - g(24, 2700, 70)); H = (6 * np.sin(.013 * x + .9 * np.sin(.009 * z)) + 2.4 * np.sin(.04 * x + .02 * z)) * st_((np.hypot(x, z - s.HZ) - 290) / 160)
        y = D + (M - D) * st_((z - 1380) / 60); y = y + (J - y) * st_((z - 2130) / 70); return np.where(z > 2960, D + (H - D) * st_((z - 3130) / 60), y)
    def floor(s, x, z): return s.vera.floor(x, z) if z < 500 else 0. if z < 1200 else float(s.terra(x, z))
    def build(s):
        q = np.random.default_rng(7); f = s.terra; xs = np.r_[-np.geomspace(620, 60, 22), np.linspace(-55, 55, 23), np.geomspace(60, 620, 22)]; nz_ = lambda X, Z, k: np.sin(X * k + 1.7 * np.sin(Z * k * .7)) * np.cos(Z * k * 1.1 + 1.3 * np.sin(X * k * .6)); s.D = []; I_ = lambda n: np.zeros((n, 3, 4), 'f4')
        def put(z0, z1, m, mt, fl=0, xf=None): s.D.append((z0, z1, m, mt, fl, xf))
        # Doomstadt: roofs, and a cut made with a ruler
        s.casa = [join(tettoia(w, d, h, r, top=t_) + finestre(w, d, h) + [box(.9, 2.2, .9, (w * .28, h + r * .35, d * .1))]) for w, d, h, r, t_ in ((10.5, 11, 10, 3.6, .3), (9, 12, 13, 3.0, .12), (11.5, 9.5, 8.5, 4.2, .4), (8.5, 9, 16, 5.2, .02))]; P_ = []
        for x in np.arange(-260, 261, 12.6):
            for z in np.arange(706, 1192, 13.2):
                if abs(x) < 7 or abs(x + 92) < 6 or abs(z - 905) < 7: continue
                P_.append((x + q.uniform(-.8, .8), 0, z + q.uniform(-.8, .8), q.choice([0, 90, 180, 270]) + q.uniform(-3, 3)))
        P_ = np.array(P_); k = q.integers(0, 4, len(P_)); s.case = [(i, np.stack([X4(p[:3], p[3], s=np.array([1, q.uniform(.85, 1.25), 1]))[:3] for p in P_[k == i]]), np.c_[1 + q.uniform(-.06, .06, ((k == i).sum(), 3)), np.zeros((k == i).sum())]) for i in range(4)]
        s.cm = [mat('stone', '#efdccf', '#e0c6ba', '#d2b3a8', p=(1.6, 2.4, .02, .6, .4, .3, .3, .4)), mat('stone', '#cd6c4a', '#b85a3e', '#a34a36', p=(.55, .7, .03, 1, .5, .6, .4, .2)), mat('flat', '#5a6a94', black=-5)]
        put(500, 1300, box(1300, 40, 700, (0, -40, 850)), mat('marble', '#ecd5c6', '#cfa795', '#dcbab0', p=(.05, .35, .4, .9, 9., .05, .5))); put(500, 1300, join([cyl(9, 26, (62, 0, 1010), 12), cyl(11, 13, (62, 26, 1010), 12, g=1, r2=.2), cyl(7, 34, (-52, 0, 1120), 12), cyl(8.4, 14, (-52, 34, 1120), 12, g=1, r2=.2)]), s.cm)
        # the scar: snow on sand, and a river that stops in the air
        neve = lambda X, Z: 1 + (np.array([1.02, 1.30, 1.95]) - 1) * np.clip(1.6 * nz_(X, Z, .035) + .8, 0, 1)[..., None]; SA = mat('sand', '#e6b678', '#d6a064', '#c08a54', p=(.05, 1.3, .25, .7))
        for z0, z1, a, b in ((1200, 1405, 600, 1700), (2965, 3170, 2600, 3500)): put(a, b, land(xs, np.linspace(z0, z1, 26), f, tint=neve), SA)
        W_ = mat('water', '#1c4a78', '#2f6ea6', '#7fb4d8', p=(.03,), scale=.5); WB = mat('flat', '#1d3f6e', '#122a50', hatch=1.)
        for zz, x0 in (((1196, 1246), 34), ((1268, 1392), 34), ((2990, 3052), 30), ((3074, 3180), 30)): put(*((600, 1900) if zz[0] < 2000 else (2500, 3500)), land(np.linspace(x0 - 9, x0 + 9, 7), np.linspace(*zz, 24), lambda x, z, y0=zz[0]: (-1.2 if y0 in (1196, 2990) else -7.4) + .10 * np.sin(z * 1.1 + x)), W_); put(*((600, 1900) if zz[0] < 2000 else (2500, 3500)), box(18, 4.4, zz[1] - zz[0], (x0, (-5.7 if zz[0] in (1196, 2990) else -11.9), sum(zz) / 2)), WB)
        # the moor: stones that stand, a castle, a village with its doors barred
        erica = lambda X, Z: 1 + (np.array([1.10, .74, 1.42]) - 1) * np.clip(2.2 * nz_(X, Z, .028) - .3, 0, 1)[..., None]; put(1150, 2300, land(xs, np.linspace(1405, 2205, 80), f, tint=erica), mat('sand', '#8fa078', '#768a63', '#5f7152', p=(.05, 1.3, .25, .7))); ST = mat('rock', '#a7b0aa', '#7f8a88', '#c3cac2', '#3a4246', scale=.4); R_ = []
        for i in range(15): a = 2 * np.pi * i / 15; x, z = 30 + 27 * np.cos(a), 1592 + 27 * np.sin(a); R_.append(box(3.2, 9.5 + 1.6 * np.sin(i * 7), 2.0, (x, float(f(x, z)) - .6, z), 90 - np.degrees(a), taper=.74))
        for i in range(5): a = np.radians(200 + 35 * i); x, z = 30 + 13 * np.cos(a), 1592 + 13 * np.sin(a); y = float(f(x, z)) - .5; u = np.array([-np.sin(a), np.cos(a)]) * 2.3; R_ += [box(2.2, 10.5, 1.8, (x + s_ * u[0], y, z + s_ * u[1]), 90 - np.degrees(a), taper=.8) for s_ in (-1, 1)] + [box(7.4, 1.6, 2.2, (x, y + 10.4, z), 90 - np.degrees(a))]
        put(1150, 1750, join(R_), ST); put(1150, 2150, castello(), [mat('stone', '#8f9a9c', '#76828a', '#a9b2b0', p=(1.1, 2.2, .06, 1, .6, .4, .4, .5)), mat('stone', '#4f5f74', '#435064', '#64748a', p=(.8, 1.0, .04, 1, .6, .5, .4, .2)), mat('flat', '#ffcf7a', glow=.35)], 0, X4((-120, float(f(-120, 1800)) - 2, 1800), 24)); s.cot = cottage(); C_ = [(4.6, 2047.5, -8), (-5.4, 2050, 14), (15, 2036, 74), (-15, 2033, -80), (17, 2058, 60), (-18, 2060, -50), (6, 2075, 10), (-9, 2082, -16), (26, 2020, 80), (-27, 2016, -70), (22, 1996, 100), (-22, 1990, -100), (38, 2048, 40), (-40, 2044, -30), (9, 2104, 0), (-32, 2090, 30)]; s.vill = np.stack([X4((x, float(f(x, z)) - .1, z), yw)[:3] for x, z, yw in C_]); s.vm = [mat('stone', '#b3b1a4', '#98978c', '#7d8078', p=(.30, .52, .03, 1, .7, .8, .6, .5)), mat('wood', '#a8925f', '#7f6c48', p=(.10, 0, .5, .010)), mat('wood', '#5a4a3e', '#42362f', p=(.16, 1, .8, .008)), mat('wood', '#7a6248', '#5e4a38', p=(.10, 0, .6, .004))]; n = 5200; a, r = q.uniform(0, 2 * np.pi, n), .5 + 15 * np.sqrt(q.uniform(0, 1, n)); x, z = r * np.cos(a), 2040 + r * np.sin(a); s.erba = np.stack([X4((x_, y_, z_), w_, s=np.array([1, h_, 1]))[:3] for x_, y_, z_, w_, h_ in zip(x, f(x, z) - .02, z, q.uniform(0, 360, n), q.uniform(.7, 1.5, n))]); s.ciuffo = join([flat(np.array([[-.012, 0, 0], [.012, 0, 0], [.008 + .5 * b, .11 * h, c * .5], [b, .20 * h, c]], float) + [dx, 0, dz], [(0, 1, 2, 3)]) for dx, dz, b, c, h in ((0, 0, .03, .02, 1), (.05, .03, .07, -.02, .8), (-.05, .02, -.06, .03, .9), (.02, -.06, .02, -.07, .75), (-.03, -.04, -.04, -.05, 1.1))]); s.er = q.choice([0, 1, 2], n, p=[.6, .28, .12]); s.fog_ = q.uniform([-200, 5, 1430], [200, 16, 2150], (34, 3)); s.fog_ = s.fog_[(np.abs(s.fog_[:, 0]) > 16) | (np.abs(s.fog_[:, 2] - 2040) > 60)]
        # the red jungle, the beast, the thousand
        put(2100, 3000, land(xs, np.linspace(2205, 2965, 70), f), mat('sand', '#9c5230', '#7d3c24', '#5f2b1c', p=(.05, 1.3, .25, .7))); s.tronco = join([cyl(1.0, 15, n=8, r2=.5), move(cyl(.42, 6, n=6, r2=.2), (.4, 9.4, .2), r=RZ(-42)), move(cyl(.42, 6, n=6, r2=.2), (-.4, 11, 0), r=RZ(38))]); s.chiome = [fronda(1), fronda(5)]; s.testa = testa(); T_ = []
        while len(T_) < 1250:
            x, z = q.uniform(-340, 340), q.uniform(2215, 2960)
            if np.hypot(x - 24, z - 2700) < 84 or np.hypot(x + 40, z - 2468) < 21 or (abs(x - 2) < 13 and z < 2620): continue
            T_.append((x, z, q.uniform(.75, 1.35), q.uniform(0, 360)))
        s.sel = np.stack([X4((x, float(f(x, z)) - .5, z), r, s=np.array([k_, k_ * q.uniform(.85, 1.2), k_]))[:3] for x, z, k_, r in T_]); s.st_ = np.c_[np.array([(1, 1, 1), (1.18, .86, .8), (.82, .74, .86), (1.3, 1.16, .8)])[q.integers(0, 4, len(T_))], np.zeros(len(T_))]; s.am = [mat('wood', '#6b3a28', '#4a2620', p=(.3, 1, .8, .02))]; s.chi = mat('blades', '#c2562c', '#e08a48', p=(3.6, .7, .9, .35), hatch=1.)
        a = q.uniform(0, 1, 3200); X_ = []
        for i in range(-34, 35):
            for j in range(-34, 35):
                x, z = i * 2.35 + (j % 2) * 1.1, j * 2.1
                if 6 < np.hypot(x, z) < 72: X_.append((24 + x + q.uniform(-.35, .35), 0, 2700 + z + q.uniform(-.3, .3)))
        X_ = np.array(X_)[q.permutation(len(X_))[:1500]]; X_[:, 1] = [float(f(x, z)) for x, _, z in X_]; s.mille = X_; s.legio = Crowd(['legionario'], do=['fermo'], n=2, cells=(.045, .10)).place(X_, 0., seed=3); s.legio.yaw = q.normal(-60, 14, len(X_)); s.pelle = [mat('rock', '#a5805a', '#8a6246', '#c49a68', '#6b4433', scale=.80, black=-3, rim=0), mat('flat', '#f0b43a', '#a85a1c', gloss=.3, gpow=30), mat('flat', '#2a1614'), mat('flat', '#7c1f1c', '#4a1212')]
        # the desert, and a round city
        put(2900, 9999, land(np.r_[-np.geomspace(2600, 70, 30), np.linspace(-60, 60, 13), np.geomspace(70, 2600, 30)], np.r_[np.linspace(3170, 4300, 60), np.linspace(4380, 6400, 16)], f), mat('sand', '#e9b377', '#db9c5c', '#c5854c', p=(.02, 1.3, .25, .7))); hz = s.HZ; B_ = []; wt = [(272, 0), (270, 17), (274, 17), (274, 20), (266, 20), (266, 17), (262, 17), (262, 0)]; put(2900, 9999, turned(wt, (0, 0, hz), 72), RED2); K_ = []
        for r in np.arange(118, 252, 15.5):
            n = int(2 * np.pi * r / 14.5)
            for i in range(n):
                a = 2 * np.pi * i / n + r
                if min(abs(np.sin(a)), abs(np.cos(a))) * r < 7: continue
                K_.append(X4((np.cos(a) * r, 0, hz + np.sin(a) * r), 90 - np.degrees(a), s=np.array([q.uniform(.8, 1.05), q.uniform(.75, 1.7), q.uniform(.85, 1.05)]))[:3])
        s.cubi = join([box(12, 8, 12), box(12.6, .9, 12.6, (0, 8, 0), g=1), box(10.8, .3, 10.8, (0, 8.7, 0), g=2)] + [box(1.3, 2.4, .2, (x, 3.2, sz * 6.05), g=3) for x in (-3.4, 0, 3.4) for sz in (-1, 1)] + [box(.2, 2.4, 1.3, (sx * 6.05, 3.2, z), g=3) for z in (-3.4, 0, 3.4) for sx in (-1, 1)]); s.cubi_ = np.stack(K_); s.ct = np.c_[1 + q.uniform(-.10, .12, (len(K_), 1)) * np.ones((1, 3)), np.zeros(len(K_))]; s.hm = [mat('stone', '#cf6142', '#b34d34', '#e08a62', p=(1.4, 2.6, .03, .8, .5, .3, .3, .4)), mat('stone', '#e6a674', '#d3905f', '#f0bd90', p=(1, 3, .02, .6, .4, .3, .3, .3)), mat('flat', '#d98a62', '#a85f4c'), mat('flat', '#6a2c2c', black=-3)]
        g_ = [(100, 0), (100, 25), (103, 26), (103, 29), (96, 29), (96, 27)] + [v for k_ in range(3) for v in [(94 - 18 * k_ - 3 * j, 26 - 7.4 * k_ - 1.05 * (j + h_)) for j in range(6) for h_ in (0, 1)]] + [(43, 4.2), (42, 4.2), (42, .3)]; put(2900, 9999, turned(g_, (0, 0, hz), 64), mat('stone', '#d9744f', '#c25a3c', '#e8a074', p=(1.05, 1.9, .03, 1, .7, .25, .5, .6))); put(2900, 9999, cyl(42.2, .5, (0, 0, hz), 48), mat('sand', '#efc58c', '#e2b074', p=(.05, 1.3, .25, .7))); put(2900, 9999, join([cyl(1.2, 11, (0, 0, hz), 10), box(31, 1.3, 1.6, (0, 10.6, hz)), cyl(.8, 15, (0, 0, hz - 10.5), 8), box(17, .9, .9, (6, 14, hz - 10.5), 20)]), mat('wood', '#5a3a2c', '#3e2620', p=(.3, 0, .7, .02)))
        T2 = [(np.cos(a) * 268, hz + np.sin(a) * 268, 30.) for a in np.radians(np.arange(0, 360, 18) + 9)] + [(np.cos(a) * r, hz + np.sin(a) * r, h) for a, r, h in zip(np.radians(np.arange(0, 360, 30) + 14), [150, 212, 176] * 4, [52, 40, 62, 46] * 3)]; s.torri = np.array(T2); put(2900, 9999, join([m for x, z, h in T2 for m in (cyl(6.4, h, (x, 0, z), 14, r2=5.2), cyl(6.8, 2.2, (x, h, z), 14))]), RED); sn = nz(np.array(s.sole)); n_ = nz(sn + nz(np.array([0, 90., -330.]))); s.dirz = n_; s.disco = join([move(cyl(6.6, .9, n=26), r=RX(90)), move(cyl(4.6, 1.3, n=26), r=RX(90))]); s.dx = np.stack([axis((x, h + 8.5, z), np.array([x, h + 8.5, z]) + n_)[:3] for x, z, h in T2]); o = np.argsort(-s.torri[:, 2] - .02 * s.torri[:, 1]); s.ordine = np.empty(len(o), int); s.ordine[o] = np.arange(len(o))
        put(2900, 9999, join([peak(q.uniform(230, 420), q.uniform(170, 390), i, (x, -10, 5000 + q.uniform(-120, 420))) for i, x in enumerate(np.linspace(-1700, 1700, 15))]), mat('rock', '#b8705c', '#a5625e', '#c9866e', '#8f5254', scale=.012, black=-3))
    def bestia(s, t): # it lifts its neck over the trees
        h = s.capo(t); w = .8 * np.sin(t * 1.1); P = curva([(-96, 5, 2508), (-74, 10, 2492), (-54, 14, 2475), (-44, 15, 2467), (-36, 15 + (h - 15) * .16, 2461), (-30 + w * .6, 15 + (h - 15) * .46, 2455), (-24 + w, 15 + (h - 15) * .78, 2447), (-19.4 + w * .3, h - 1.6, 2441.7), (-15.4, h - .1, 2438.4)], 72); R = np.interp(np.linspace(0, 8, 72), [0, 1, 2, 3, 4, 5, 6, 7, 8], [.25, 2.6, 7.4, 7.2, 4.0, 2.5, 1.95, 1.75, 1.5]); L = [sweep([(x, 13, z), (x + d_, 6.5, z + 1), (x, float(s.terra(x, z)) - .6, z)], [3.0, 1.9, 1.7], 10) for x, z, d_ in ((-58, 2470, -1.4), (-52, 2483, 1.2), (-43, 2459, 1.6), (-38, 2470, -1))]
        d = nz(np.gradient(P, axis=0)); c = []; k = once('spina', lambda: loftz([(-.8, .02, .1, 0, 1), (-.4, .14, 1.15, -.3, 1), (.8, .02, .1, -.3, 1)], 8)) # the comb along the neck
        for i in range(26, 70, 2): u = nz(np.array([0, 1, 0]) - d[i] * d[i][1]); u = u if u[1] > 0 else -u; x = nz(np.cross(u, d[i])); c.append(k.xf(np.vstack([np.c_[np.stack([x, u, d[i]], 1), P[i] + u * (R[i] - .12)], [0, 0, 0, 1]])))
        for i in (50, 53): q = sweep([P[i] - d[i] * .16, P[i] + d[i] * .16], [R[i] + .05, R[i] + .05], 20, g=3); c.append(q)
        return join([sweep(P, R, 20)] + L + c), P
    def capo_x(s, t): f = nz(np.array([.72, -.20 + .05 * np.sin(t * 1.7), -.62])); x = nz(np.cross([0, 1, 0], f)); y = np.cross(f, x); return np.vstack([np.c_[np.stack([x, y, f], 1), [-15.2, s.capo(t) + .1, 2438.2]], [0, 0, 0, 1]])
    def dress(s, C):
        if not s.made: s.build(); s.made = True
        if C.t >= s.caduta: return s.vera.dress(C)
        z = C.eye[2]; [C.pg.draw(m, mt, flags=fl | _c.STATIC, xf=xf) for z0, z1, m, mt, fl, xf in s.D if z0 <= z <= z1]; return s.look(C)
    def anim(s, C):
        pg, t, z = C.pg, C.tt, C.eye[2]
        if z < 1300: [pg.many(s.casa[i], s.cm, X, ti, step=0, flags=_c.STATIC) for i, X, ti in s.case]
        if 1100 < z < 1560 or 2900 < z < 3300: e = C.eye; FX.snow(C, (e[0] - 30, e[0] + 30, e[1] - 22, e[1] + 18, e[2] + 2, e[2] + 80), 700, 2, .10, 5., (3, 0, -30))
        if 1250 < z < 2200: pg.many(s.cot, s.vm, s.vill, step=0, flags=_c.STATIC); [pg.many(s.ciuffo, once(('erba', i), lambda: mat('flat', c, two=1, rim=0)), s.erba[s.er == i], step=0, flags=_c.STATIC | _c.NOLINE) for i, c in enumerate(('#7f9668', '#a8b184', '#9a6aa8')) if z > 1960]; w = s.fog_[(s.fog_[:, 2] > z + 6) & (s.fog_[:, 2] < z + 420)]; len(w) and FX.cards(C, w + [0, 0, 0] * np.ones((len(w), 1)), 95., 26., FX.SMOKE(t * .3, '#eef3f0', '#d5dfdc', '#b9c6c6', a=.55, ink=0, soft=.9), seed=w[:, 0] % 9, alpha=.55)
        if 2150 < z < 2990:
            pg.many(s.tronco, s.am, s.sel, step=0, flags=_c.STATIC); [pg.many(s.chiome[i], s.chi, s.sel[i::2], s.st_[i::2], step=0, flags=_c.STATIC) for i in (0, 1)]
            m, P = s.bestia(t); pg.draw(m, s.pelle); pg.draw(s.testa, s.pelle, xf=s.capo_x(t)); k = float(st_((C.t - s.volta) / .34)); y0 = s.legio.yaw; to = np.degrees(np.arctan2(C.eye[0] - s.mille[:, 0], C.eye[2] - 4 - s.mille[:, 2])); s.legio.draw(C, yaw=y0 + ((to - y0 + 180) % 360 - 180) * k, near=38.)
        if z > 2850:
            pg.many(s.cubi, s.hm, s.cubi_, s.ct, step=0, flags=_c.STATIC); on = np.array([s.acceso(i, C.t) for i in s.ordine]); pg.many(s.disco, BRONZE, s.dx[on < .5], step=0); pg.many(s.disco, mat('light', '#ffd98a', glow=1.1), s.dx[on >= .5], step=0)
            for i in np.nonzero(on > .02)[0]: p = s.dx[i][:, 3]; FX.cards(C, (p + s.dirz * 2)[None], 34 * (.7 + 1.3 * (1 - abs(2 * min(1, on[i]) - 1)) * (on[i] < 1) + .3), None, FX.GLOW('#fff2c8', '#ffb040', .75, .8))
        if s.scia is not None: # the line of fire we are after
            p, w = s.scia(C.t); q = np.random.default_rng(int(t * 24)); j = q.normal(0, .12, p.shape); ribbon(C, p + j, w * 2.6, '#ffa43a', '#e2481a', 5., .75, .85); ribbon(C, p + j * .5, w * 1.35, '#ffe08a', '#ffb030', 6., 1., .95); ribbon(C, p, w * .55, '#ffffff', '#fff0b0', 7., 1.2); FX.cards(C, p[-1:], w[-1] * 16, None, FX.GLOW('#fff6d8', '#ff9a3c', .85, .9))
    def look(s, C):
        a, b = super().look(C); z = C.eye[2]; k = float(np.clip(s.bianco(C.t), 0, 1)); m = lambda i, j, u: tuple(mixs(LOOK[i][n], LOOK[j][n], float(u)) for n in (0, 1)); S, K = m('D', 'A', st_((z - 1180) / 260)) if z < 2190 else m('R', 'R', 0) if z < 2920 else m('H', 'H', 0); f = S['fog']; S = dict(S); K = dict(K)
        if k > 0: S.update(fog0=S['fog0'] * (1 - k) - 4 * k, fog1=S['fog1'] * (1 - k) ** 3 + 7, fogmax=S['fogmax'] + (1 - S['fogmax']) * k); K.update({n: K[n] + (f - K[n]) * k for n in ('zenith', 'horizon', 'ground')}, clouds=K['clouds'] * (1 - k))
        return style(**S), sky(**{**K, 'ctime': C.t * .02})
from . import core as _c
