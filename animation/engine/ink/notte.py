"""The night of Helios: a yard with six cages and one torch (11), a baron's study and the doorpost of a child's room (13)."""
from .luoghi import *; from .luoghi import st_, stelle
from . import fx as FX, core as _c, luoghi as Lu
from .props import WOODP, IRONP, once
NIGHT = dict(zenith='#111c4c', horizon='#4a6cb4', ground='#1b2447', clouds=.18, cscale=1.4, clight='#42568c', cshade='#1a2450', cline=.4, haze=.35, hazedir=(1, .15), hazew=.7, hazecol='#5b6284')
def fronda_(L=2.7, up=.75, n=15, seed=0): # one leaf of a palm: a spine that gives way, two rows of blades
    q = np.random.default_rng(seed); u = np.linspace(0, 1, n); S = np.stack([0 * u, up * np.sin(u * 2.0) * .9 - 1.55 * u ** 2.3, L * (u - .13 * u ** 3)], 1); M = [rope([tuple(p) for p in S], .022, 5)]; d = nz(np.gradient(S, axis=0))
    for i in range(2, n):
        l = .62 * np.sin(np.pi * min(1, .18 + u[i] * .80)) * q.uniform(.85, 1.1)
        for sg in (1, -1): a = S[i]; t = nz(np.array([sg * 1., -.45 - .3 * u[i], .55])); w = d[i] * .030; e = a + t * l + np.array([0, -.16 * l, 0]); m = a + t * l * .5; M.append(flat(np.array([a - w, m - w * 1.1, e, m + w * 1.1, a + w]), [(0, 1, 2, 3, 4)], g=1))
    return join(M)
def palma(h=5.2, seed=2):
    q = np.random.default_rng(seed); y = np.linspace(0, h, 15); X = np.stack([.42 * (y / h) ** 2, y, .10 * np.sin(y)], 1); T = [rope([tuple(p) for p in X], .15, 10)] + [cyl(.185, .10, tuple(p), 9, r2=.15) for p in X[1:-1]]; top = X[-1]; F = [move(fronda_(q.uniform(2.3, 2.9), q.uniform(.55, 1.05), seed=i), tuple(top), 360 * i / 13 + q.uniform(-9, 9)) for i in range(13)]; C = [move(ball_((0, 0, 0), .11), tuple(top + np.array([np.cos(a) * .17, -.16, np.sin(a) * .17]))) for a in (0, 2.1, 4.2)]; return join(T), join(F), join(C)
def gabbia(w=2.2, h=2.25, d=2.1, gap=.185): # where its bars stand (x, z, thickness), and the frame that holds them
    xs = np.linspace(-w / 2, w / 2, int(w / gap) + 1); zs = np.linspace(-d / 2, d / 2, int(d / gap) + 1); B = [(x, sz * d / 2, 1.) for x in xs[1:-1] for sz in (-1, 1)] + [(sx * w / 2, z, 1.) for z in zs[1:-1] for sx in (-1, 1)] + [(sx * w / 2, sz * d / 2, 2.6) for sx in (-1, 1) for sz in (-1, 1)] + [(x, d / 2 + .02, 1.8) for x in (-.02, .80)]
    F = [box(w + .08, .045, .06, (0, y, sz * d / 2)) for y in (0, .62, h - .02) for sz in (-1, 1)] + [box(.06, .045, d, (sx * w / 2, y, 0)) for y in (0, .62, h - .02) for sx in (-1, 1)] + [box(w, .025, .035, (0, h, z)) for z in np.linspace(-d / 2, d / 2, 7)[1:-1]]
    return np.array(B), join(F)
def lucchetto(): return join([box(.105, .115, .045, (0, -.115, 0)), rope([(-.034, 0, 0), (-.034, .035, 0), (-.018, .058, 0), (.018, .058, 0), (.034, .035, 0), (.034, 0, 0)], .010, 8), cyl(.011, .012, (0, -.055, .020), 10, g=1, rot=RX(90)), box(.008, .026, .006, (0, -.085, .0235), g=1)])
class Gabbie(Luogo):
    """x east, +z north: the Pole stands in front of the cages"""
    suolo, sala, hmax, viso = 'sabbia', 'aperto', 16, 0; X_ = [-6.0, -3.6, -1.2, 1.2, 3.6, 6.0]; TOR = np.array([-2.75, 2.28, 1.55])
    sty = dict(line=1.85, hb=.60, hbk=.85, tb=-.06, fw=.40, hk=1., dot=.45, dotpx=6.5, shade=(.40, .46, .80), mid=(.76, .82, 1.02), light=(1.06, 1.06, 1.06), rim='#8fb0ff', rimdir=(.5, .6, .6), rimthr=.62, fog0=26, fog1=210, fog='#22315e', fogmax=.65, vig=.34, sat=1.05, con=1.12, grain=.055); cielo = NIGHT; sole = (-.52, .66, .54); colsole = (.58, .72, 1.10)
    def __init__(s): super().__init__(); s.fill = .60; s.room = lambda p: -8.6 < p[0] < 8.6 and -1.7 < p[2] < 9.4 and .1 < p[1] < 7; s.stelle = stelle(); s.fuma = 1.; s.frigge = lambda t: 0.; s.aperta = None
    def floor(s, x, z): return 0.
    def build(s):
        ST = mat('stone', '#a65a48', '#8c4a40', '#bf7a5c', p=(.62, 1.25, .022, 1., .35, 0, 0, .4), rim=0, black=-3); s.put(land(np.linspace(-10, 10, 40), np.linspace(-4.5, 12, 34), lambda x, z: .015 * np.sin(2.3 * x) * np.cos(1.9 * z) - .015), mat('sand', '#b98a62', '#a3754f', '#8a5f44', p=(.09, 1.5, .55, 1.2)), flags=2); s.put(join([wall((-9.4, -2.6), (9.4, -2.6), 5.6, .6, [(2.2, 3.2, 3.1, 4.4, .5), (8.9, 9.9, 3.1, 4.4, .5), (15.4, 16.4, 3.1, 4.4, .5)]), cornice((-9.4, -2.6), (9.4, -2.6), 5.5)]), ST, flags=2)
        s.put(join([wall((9.2, -3), (9.2, 11), 4.2, .5), wall((-9.2, 11), (-9.2, -3), 4.2, .5), wall((9.4, 10), (-9.4, 10), 3.1, .5, [(8.0, 10.8, 0, 2.6, 1.2)])] + [box(.8, .7, .6, (x, 3.1, 10.2)) for x in np.arange(-8.8, 9, 1.7)]), ST, flags=2); s.put(box(2.8, 3.6, .12, (0, 0, 10.35)), WOODP)
        s.put(join([box(1.0, 1.3, .1, (x, 3.1, -3.0)) for x in (-6.7, 0, 6.5)]), mat('flat', '#ffc26a', '#d98a3a', black=-3, glow=.25)); s.put(join([box(.05, 1.3, .05, (x + d, 3.1, -2.75)) for x in (-6.7, 0, 6.5) for d in (-.25, 0, .25)]), IRONP); q = np.random.default_rng(6)
        T_ = [(-24, 34, 17), (-9, 46, 22), (13, 40, 19), (30, 30, 16), (44, 52, 24), (-46, 50, 21)]; s.put(join([cyl(2.6, h, (x, 0, z), 14, r2=2.2) for x, z, h in T_] + [move(cyl(2.9, .5, n=22), (x, h + 3.0, z), r=RY(np.degrees(np.arctan2(-x, -z))) @ RX(78)) for x, z, h in T_] + [box(q.uniform(4, 8), q.uniform(4, 8.5), 5, (x, 0, 24 + q.uniform(-3, 5)), q.uniform(-8, 8)) for x in np.arange(-44, 46, 6.2)]), mat('flat', '#1d2a55', '#131c3c', rim=0, line=1.1), flags=2); s.put(join([box(.9, 1.2, .1, (x, y, 20.2)) for x, y in ((-17, 3.4), (-5.5, 4.2), (7.4, 3.0), (20, 3.8), (31, 3.2))]), mat('light', '#ffcf80', glow=.5))
        B, F = gabbia(); s.BAR = np.concatenate([B + [x, 0, 0] for x in s.X_]); s.bar = cyl(.0115, 2.25, n=7); s.put(join([move(F, (x, 0, 0)) for x in s.X_]), IRONP); s.luc = lucchetto(); [s.put(s.luc, [mat('metal', '#7a5a2c', '#e8c070', '#b0823c', '#2d1b10', p=(.3, .8, .4, 0, 0)), mat('flat', '#1a1210')], xf=X4((x + .86, 1.10, 1.115))) for x in s.X_]; s.put(join([box(1.0, .10, .8, (x - .5, 0, -.5)) for x in s.X_]), mat('blades', '#a8904a', '#c9b064', p=(8., 1.2, .8, .3)))
        a, b, c = palma(); X = X4((6.3, 0, 5.2), 205); s.put(a, mat('wood', '#6d5240', '#4d3830', p=(.12, 0, .6, .006)), xf=X); s.put(b, [mat('flat', '#3c5a44', '#1f3530', two=1), mat('flat', '#4a7552', '#264538', two=1, line=1.1)], xf=X); s.put(c, WOODP, xf=X); s.palma = X[:3, 3] + X[:3, :3] @ np.array([.42, 5.0, 0]); t = s.TOR; s.put(join([cyl(.045, 2.0, (t[0], 0, t[2]), 8)]), WOODP); s.put(join([cyl(.05, .30, (t[0], 1.90, t[2]), 8, r2=.13)] + [cyl(.010, .34, (t[0] + np.cos(a_) * .12, 2.0, t[2] + np.sin(a_) * .12), 5) for a_ in np.arange(6) * 1.047]), IRONP)
    def anim(s, C):
        pg, t = C.pg, C.tt; s.stelle(C); f = 1 - .55 * s.frigge(C.t); B = s.BAR; w = C.x.get('volto') or C.x.get('who'); w = w.split(':')[0] if isinstance(w, str) else None
        if w in C.ev and C.x['kind'] != 'ins': # a bar may frame a face, never cross it
            h = C.ev[w]['X'][C.i][I['head']]; e = np.asarray(C.eye, float); d = (h - e)[[0, 2]]; L = np.linalg.norm(d); d /= L; q = B[:, :2] - e[[0, 2]]; u = q @ d; k = np.abs(q[:, 0] * d[1] - q[:, 1] * d[0]) * L / np.maximum(u, .05); B = B[~((u > .02) & (u < L + .05) & (k < .135))]
        M = np.zeros((len(B), 3, 4), 'f4'); M[:, 0, 0] = M[:, 2, 2] = B[:, 2]; M[:, 1, 1] = 1; M[:, 0, 3], M[:, 2, 3] = B[:, 0], B[:, 1]; pg.many(s.bar, IRONP, M, step=0); P_ = s.TOR + np.array([[0, .30, 0], [.03, .24, .02], [-.03, .22, -.02]]); FX.cards(C, P_, .46 * f, .80 * f, FX.FLAME(t), base=True); FX.cards(C, s.TOR[None] + [0, .30, 0], 2.8, None, FX.GLOW('#ffc070', '#ff7a20', .30 * f, .6))
        if s.frigge(C.t) > .05: q = np.random.default_rng(3); u = np.mod(t * 1.6 + q.random(14), 1); FX.cards(C, s.TOR + np.c_[q.normal(0, .25, 14) * u, .3 + u * 1.1, q.normal(0, .25, 14) * u], .035, .035, FX.GLOW('#fff2c0', '#ff8a30', 1., .9))
        P_ = np.stack([np.array([34., 6., 46.]) + [i * 5.5 - 2 * np.sin(i), i * 1.9 + .5 * np.sin(t * .2 + i), 0] for i in range(9)]); s.fuma and FX.cards(C, P_, 26., 9., FX.SMOKE(t * .12, '#8a8fa8', '#646a8c', '#454c70', a=.75, ink=.4, soft=.7), seed=np.arange(9) * 1.7, alpha=.8)
    def luci(s, C): return [(s.TOR + [0, .42, 0], (1.12, .62, .26), 7.4, dict(verso=(0., .9, 0.), cono=150, tremola=.07 + .3 * s.frigge(C.t)))]
def volume(h=.34, w=.055, d=.26): return join([box(w, h, d, (0, 0, 0)), box(w + .004, .012, d + .004, (0, h * .16, 0), g=1), box(w + .004, .012, d + .004, (0, h * .80, 0), g=1), box(w * .62, h * .16, .004, (0, h * .44, d / 2 + .001), g=2)])
class Studio(Luogo):
    """a room made of registers, one lamp. x = 20: the doorway of a child's room, on the same floor"""
    suolo, sala, hmax, viso = 'legno', 'studio', 9, 0; LAM = np.array([.60, 1.16, -.10])
    sty = dict(line=1.8, hb=.60, hbk=.86, tb=-.06, fw=.38, hk=1., dot=.40, dotpx=6.5, shade=(.44, .30, .40), mid=(.86, .70, .62), light=(1.08, .98, .84), rim='#86a4e6', rimdir=(-.7, .4, -.3), rimthr=.66, fogmax=0, vig=.34, sat=1.02, con=1.12, grain=.05); cielo = dict(zenith='#0f1838', horizon='#31498a', ground='#120f1c', clouds=0); sole = (-.80, .42, -.10); colsole = (.30, .42, .80)
    def __init__(s): super().__init__(); s.fill = .34; s.room = lambda p: (abs(p[0]) < 2.62 and -2.2 < p[2] < 2.9 and .1 < p[1] < 3.6) if p[0] < 9 else (17.2 < p[0] < 23.4 and -3.4 < p[2] < 2.6 and .05 < p[1] < 2.8); s.lume = lambda t: 1.; s.mano = lambda C: None
    def floor(s, x, z): return 0.
    def build(s):
        WD = mat('wood', '#6e4630', '#543423', p=(.22, 0, .6, .004), rim=0); DK = mat('wood', '#5a3626', '#43271c', p=(.30, 0, .7, .003), rim=0); s.put(box(6.4, .2, 6.4, (0, -.2, .2)), WD, flags=2); q = np.random.default_rng(9); BK = []; I_ = []; SH = []
        def scaffale(p0, yw, W, n=9): # shelves to the ceiling, books shoulder to shoulder
            X = X4(p0, yw); M_ = [box(W, .035, .34, (0, .10 + .43 * k, 0)) for k in range(n + 1)] + [box(.05, .10 + .43 * n, .36, (x, 0, 0)) for x in np.linspace(-W / 2, W / 2, max(2, int(W / 1.05) + 1))]; SH.append(join([move(m) for m in M_]).xf(X))
            for k in range(n):
                x = -W / 2 + .05
                while x < W / 2 - .07:
                    w = q.uniform(.042, .078); hh = q.uniform(.27, .37)
                    if q.random() < .035: x += .10; continue
                    I_.append((X @ X4((x + w / 2, .135 + .43 * k, .02 + q.uniform(-.012, .012)), 0, RZ(q.normal(0, .8)), s=np.array([w / .055, hh / .34, 1])))[:3]); BK.append(q.choice(4, p=[.42, .28, .20, .10])); x += w + .002
        scaffale((0, 0, -2.72), 0, 5.9); scaffale((2.95, 0, .1), -90, 5.4); scaffale((-2.95, 0, -1.65), 90, 2.0); scaffale((-2.95, 0, 2.05), 90, 1.8); s.put(join(SH), DK, flags=2); s.lib = np.stack(I_); s.lk = np.array(BK); s.vol = volume(); s.BC = [[mat('flat', a, b, rim=0), mat('flat', '#c9a45a', '#7e5c2c', rim=0, line=0), mat('flat', '#e6d9b8', '#a8977c', rim=0, line=0)] for a, b in (('#7a3a30', '#4a201f'), ('#8a6a44', '#573e2c'), ('#4a4f5e', '#2c2f3e'), ('#5a6a4c', '#36402f'))]
        ST = mat('stone', '#a65a48', '#8c4a40', '#bf7a5c', p=(.62, 1.25, .022, 1., .35, 0, 0, .4), rim=0, black=-3); s.put(wall((-3.15, 3.3), (-3.15, -3), 4.4, .3, [(2.55, 3.75, .95, 3.0, .6)]), ST, flags=2); s.put(join([wall((3.3, 3.2), (-3.3, 3.2), 4.4, .3), box(6.6, .3, 6.6, (0, 4.1, .2))]), ST, flags=2); s.put(join([box(.05, 2.3, .05, (-3.10, .95, .15 + d)) for d in (-.3, 0, .3)] + [box(.05, .05, 1.2, (-3.10, y, .15)) for y in (1.6, 2.3)]), IRONP)
        s.put(join([box(1.75, .06, .86, (0, .72, 0)), box(1.60, .12, .72, (0, .60, 0))] + [box(.09, .62, .09, (sx * .76, 0, sz * .32)) for sx in (-1, 1) for sz in (-1, 1)]), DK); s.put(join([box(.46, .05, .44, (0, .44, 0)), box(.46, .75, .05, (0, .48, -.21))] + [box(.05, .46, .05, (sx * .2, 0, sz * .19)) for sx in (-1, 1) for sz in (-1, 1)]), DK, xf=X4((0, 0, -.98))); s.put(join([box(.46, .05, .44, (0, .44, 0)), box(.46, .60, .05, (0, .48, -.21))] + [box(.05, .46, .05, (sx * .2, 0, sz * .19)) for sx in (-1, 1) for sz in (-1, 1)]), DK, xf=X4((-.04, 0, .98), 180))
        L_ = s.LAM; s.put(join([turned([(0, 0), (.085, 0), (.080, .02), (.03, .05), (.022, .16), (.06, .22), (.075, .27), (.03, .33), (0, .33)], (L_[0], .78, L_[2]), n=24)]), mat('metal', '#8a5f2c', '#f0c878', '#c08c44', '#2d1b10', p=(.35, .9, .4, 0, 0))); s.put(join([box(.30, .05, .22, (-.58, .78, -.12), 12), box(.27, .045, .20, (-.57, .83, -.11), -4), box(.40, .012, .30, (-.05, .78, -.20), 3)]), mat('flat', '#d9c79c', '#8f7a60')); s.put(cyl(.004, .20, (.12, .80, -.18), 6, rot=RZ(74)), mat('flat', '#e9e2d2', '#a79c90'))
        s.bic = turned([(0, .006), (.030, 0), (.034, .004), (.038, .105), (.0355, .105), (.032, .012), (0, .012)], n=26); s.acq = turned([(0, .012), (.0322, .012), (.0350, .078), (0, .078)], n=24)
        # a doorpost, seven cuts, seven dates; a bed, a window
        PL = mat('marble', '#c98a6c', '#a86a56', '#b97a5e', p=(.5, .2, .5, 0, 0), rim=0); s.put(box(7, .2, 6.6, (20.2, -.2, -.4)), WD, flags=2); s.put(join([wall((16.6, 0), (24, 0), 3.2, .22, [(2.90, 3.90, 0, 2.12)]), wall((17, -3.6), (17, 0), 3.2, .2), wall((24, -3.6), (16.6, -3.6), 3.2, .2, [(1.6, 2.7, .95, 2.4, .5)]), wall((23.6, 0), (23.6, -3.6), 3.2, .2), box(7.2, .2, 4, (20.2, 3.2, -1.8))]), PL, flags=2)
        PW = mat('wood', '#8a5a3a', '#734628', p=(.40, 1, .55, .003), rim=0); s.put(join([box(.115, 2.18, .30, (19.52, 0, .0)), box(.115, 2.18, .30, (20.50, 0, 0)), box(1.10, .12, .30, (20.0, 2.12, 0))]), PW); s.TAC = np.array([1.18, 1.10, 1.035, .965, .90, .82, .73]); N_ = []; W_ = []
        for i, y in enumerate(s.TAC): N_.append(prism([(-.0040, -.040), (.0040, -.040), (.0040, .040), (-.0040, .040)], .006, (19.579, y - .003, .085))); W_.append(flat(np.array([[19.5785, y - .010, .045], [19.5785, y - .010, .125], [19.5785, y + .010, .125], [19.5785, y + .010, .045]]), [(0, 1, 2, 3)]))
        s.put(join(W_), mat('flat', '#f3dfb8', '#cfae82', two=1, line=.8, gloss=.30, gpow=22)); s.put(join(N_), mat('flat', '#5e3a22', '#3c2216')); s.date = [picture(scritta([d], 420, 110, fg=(58, 34, 22), size=64, font='Inter-Medium.otf'), .105, .0275, (19.5795, y - .013, .0), 90) for y, d in zip(s.TAC, ('VII · maggio', 'VI · maggio', 'V · maggio', 'IV · giugno', 'III · maggio', 'II · maggio', 'I · maggio'))]; [s.put(d, PIC, flags=16 | 32) for d in s.date]
        s.put(join([box(1.05, .30, 2.0, (21.9, .12, -2.35)), box(1.05, .62, .07, (21.9, .12, -3.36)), box(1.05, .42, .07, (21.9, .12, -1.35))]), DK); s.put(move(land(np.linspace(-.50, .50, 14), np.linspace(-.95, .95, 22), lambda x, z: .47 + .19 * np.exp(-((x + .02) / .20) ** 2) * st_((z + .52) / .16) * (1 - .45 * st_((z - .1) / .8)) - .30 * st_((np.abs(x) - .47) / .03)), (21.9, 0, -2.30)), mat('flat', '#6f86b8', '#3f4f86', two=1, hatch=1.)); s.put(move(ball_((0, 0, 0), 1), (21.9, .50, -3.08), s=np.array([.32, .09, .20])), mat('flat', '#eae6da', '#a9a6bc')); s.put(join([ball_((23.0, .07, -1.0), .07), move(crate_((0, 0, 0)), (23.05, 0, -2.9), 14)]), mat('flat', '#b8472e', '#6d2a26'))
    def anim(s, C):
        pg, t = C.pg, C.tt
        if C.eye[0] < 9:
            [pg.many(s.vol, s.BC[k], s.lib[s.lk == k], step=0, flags=_c.STATIC) for k in range(4)]; FX.cards(C, s.LAM[None] - [0, .04, 0], .060, .125, FX.FLAME(t), base=True); (lambda q: q > .02 and FX.cards(C, s.LAM[None], .9, None, FX.GLOW('#ffdc9a', '#ff9a3c', .42 * q, .7)))(float(np.clip((np.linalg.norm(np.asarray(C.eye) - s.LAM) - .75) / 1.1, 0, 1)))
        else: s.mano(C)
    def luci(s, C):
        if C.eye[0] < 9: return [(s.LAM + [0, .05, 0], (1.30, .86, .44), 5.2, dict(verso=(0., .5, 0.), cono=165, tremola=.035))]
        k = s.lume(C.t); p = C.hand('zemo', 'L')[:3, 3] + [0, .16, 0] if C.on('zemo') else np.array([20, 1.2, .5]); return [(p, (1.15 * k, .74 * k, .38 * k), 3.8, dict(tremola=.05))] if k > .02 else [((21.9, 1.8, -3.2), (.16, .24, .5), 4.5)]
# ================================================================ the top of the Tower: bare stone, and no parapet
class Cima(Lu.Torre):
    """a round terrace over the river of candles. He stands on the edge (+z); down there, in the square, people are at y = Y"""
    Y = -92.; R = 6.2; hmax = 18
    sty = dict(Lu.Torre.sty, hb=.50, hbk=.78, tb=-.14, vig=.32, fog0=90, fog1=640)
    def __init__(s): super().__init__(); s.verde = lambda t: 0.; s.cr = None
    def floor(s, x, z): r = np.hypot(x, z); return np.where(r < s.R + .3, 0., s.Y) if np.ndim(r) else (0. if r < s.R + .3 else s.Y)
    def build(s):
        ST = mat('stone', '#cfd6e4', '#aeb8d0', '#e6ebf4', p=(1.1, 2.2, .020, .8, .18, 0, 0, 0), rim=0); PV = mat('stone', '#c6cfe0', '#a3aec8', '#dfe5f0', p=(1.25, 1.25, .014, .7, .18, 0, 0, 0), rim=0)
        s.put(cyl(s.R, .5, (0, -.5, 0), 60), PV); s.put(join([cyl(s.R + .22, .34, (0, -.62, 0), 60), cyl(s.R + .02, .5, (0, -1.1, 0), 60), cyl(s.R - .5, 92, (0, -93, 0), 48)] + [box(.55, 1.5, 1.0, (np.sin(a) * (s.R - .15), -2.4, np.cos(a) * (s.R - .15)), np.degrees(a)) for a in np.arange(24) * 2 * np.pi / 24]), ST)
        # the little house of the stairs, and its warm door
        s.put(join([wall((-1.9, -4.1), (1.9, -4.1), 3.5, .6, [(1.2, 2.6, 0, 2.3, .7)]), box(3.8, 3.5, 1.6, (0, 0, -5.3)), box(4.2, .28, 2.6, (0, 3.5, -4.9)), prism([(-2.0, -6.0), (2.0, -6.0), (2.0, -3.8), (-2.0, -3.8)], 2.6, (0, 3.78, 0), top=.05, g=1)]), ST); s.put(box(1.3, 2.9, .06, (0, 0, -4.46)), mat('light', '#c98d4c', glow=.25, line=0)); s.citta()
    def candele(s, C, k=1.):
        if C.pg.eye[1] > s.Y + 14: return Lu.Torre.anim(s, C)
        # from among the people: every candle is a flame, and none is born in front of the lens
        pg, t = C.pg, C.tt; s.stelle(C); d = np.linalg.norm(s.can - pg.eye, axis=1); m = d > 7.5; p, d, ph = s.can[m], d[m], s.cph[m]; M = np.zeros((len(d), 3, 4), 'f4'); z = (.16 + d / 260) * (.85 + .3 * np.sin(t * 7 + ph)); M[:, 0, 0] = M[:, 2, 2] = z; M[:, 1, 1] = z * 1.8; M[:, :, 3] = p; pg.many(s.cand, mat('light', '#ffd27a', glow=.7, line=0), M, step=0)
    def anim(s, C):
        s.candele(C); v = s.verde(C.tt); t = C.tt; s.gente(C)
        if v <= 0: return
        # the Veil: it goes up from the Tower, and runs both ways to the ends of the sky
        n = 90; u = np.linspace(-1, 1, n); W = 900 * min(1, v) ** 1.6 + 4
        for j, (z0, y0, h, a, sd) in enumerate(((330, 92, 260, .80, 0.), (420, 150, 330, .62, 40.), (250, 60, 170, .45, 90.))):
            x = u * W * (1 - .10 * j); P = np.stack([x, y0 + 46 * np.sin(x * .0045 + sd + t * .06) + .10 * np.abs(x) * (j == 1) - .05 * np.abs(x), z0 + 60 * np.sin(x * .009 + sd + t * .13) + 26 * np.sin(x * .023 - t * .21 + sd)], 1); FX.curtain(C, P, h * min(1, v * 1.5) * (1 - .55 * np.abs(u) ** 3), FX.CURTAIN(t + sd, '#0b7a3c', '#35e07a', '#eafff0', a * min(1, v * 1.4), .35), sd)
    def gente(s, C):
        """the square, only when somebody is looking at it from close by"""
        if C.pg.eye[1] > s.Y + 14: return
        from .crowd import Crowd
        if s.cr is None: q = np.random.default_rng(21); P = np.stack([q.uniform(-11, 11, 210), np.full(210, s.Y), 34 + q.uniform(1.2, 17, 210)], 1); P = P[P[:, 2] > 35.4]; s.cr = Crowd([f'doomstadt-{i}{c}' for i, c in enumerate('mfkmfmfk')], do=['attesa', 'fermo', 'giunte', 'attesa', 'guarda'], n=8).place(P, 180 + q.normal(0, 9, len(P)), seed=5)
        s.cr.draw(C, near=5., far=60, t=C.tt * .8)
    def luci(s, C):
        v = min(1, s.verde(C.tt)); L = [((0, 1.5, -3.3), (.36, .22, .11), 4.2), ((0, -7., 11.), (.50, .31, .15), 14.)]
        if C.pg.eye[1] < s.Y + 14: L = [((x, s.Y + 1.3, z), (.42, .26, .12), 5.5) for x, z in ((-1.7, 32.2), (1.9, 32.5), (.2, 36.8))]; L += [((0, s.Y + 9, 26), (.10, .75, .34), 26.)] if v > .02 else []; return L
        return L + ([((0, 7., 9.), (.06 * v, .46 * v, .22 * v), 19.)] if v > .02 else [])
