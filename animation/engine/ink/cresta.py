"""The ridge above Helios at sunset and the camp that has always been there (17), the same camp at night (19), the Table in the evening (17, 18)."""
from .luoghi import *; from .luoghi import st_, stelle, land, peak, ribbon
from . import fx as FX, luoghi as Lu, town
from .props import WOODP, IRONP, once
from .crowd import Crowd
from .notte import NIGHT
from .town import ball_
HC, RC = np.array([0., -245., -1400.]), 215.
mix = lambda a, b, k: {n: (tuple(np.asarray(hexc(a[n])) * (1 - k) + np.asarray(hexc(b[n])) * k) if isinstance(a[n], (str, tuple, list)) and not (isinstance(a[n], tuple) and len(a[n]) < 3) else a[n] * (1 - k) + b[n] * k if isinstance(a[n], (int, float)) else a[n]) for n in a}
def citta(seed=5):
    """Helios, whole: the ring of the walls, the streets like rays, the arena, the discs. (stone, roofs, discs, windows)"""
    q = np.random.default_rng(seed); R = RC; A = np.arange(18) * 2 * np.pi / 18 + .1; P = lambda r, a: (np.cos(a) * r, 0, np.sin(a) * r)
    S_ = [turned([(R - 5, 0), (R - 5, 26), (R - 1, 29), (R, 26), (R + 4, 0)], n=72), turned([(33, 2), (57, 31), (63, 33), (65, 30), (68, 0)], n=48)] + [cyl(9, 41, P(R, a), 10, r2=7.4) for a in A] + [box(26, 46, 20, P(R, a), 90 - np.degrees(a)) for a in np.arange(4) * np.pi / 2]; T_, W_ = [], []
    for r in np.arange(82, R - 13, 17.):
        n = int(2 * np.pi * r / 16.5)
        for i in range(n):
            a = 2 * np.pi * (i + .5) / n + q.uniform(-.02, .02); d = r * abs((a + np.pi / 8) % (np.pi / 4) - np.pi / 8)
            if d < 7.5: continue
            h, w = q.uniform(9, 21) * (1.35 - .55 * r / R), q.uniform(10.5, 14.5); p = P(r + q.uniform(-1.5, 1.5), a); yw = 90 - np.degrees(a) + q.uniform(-7, 7); S_.append(box(w, h, q.uniform(10, 13.5), p, yw))
            if q.random() < .16: T_.append(turned([(w * .46, 0), (w * .43, 2.4), (w * .30, 4.8), (0, 6.)], (p[0], h, p[2]), 12))
            if p[2] > -120: W_ += [(p[0] + q.uniform(-4, 4), h * q.uniform(.35, .8), p[2] + 7.6) for _ in range(int(q.integers(0, 3)))]
    TW = [(98, .5, 74), (102, 1.7, 88), (96, 2.9, 70), (104, 4.2, 82), (100, 5.5, 92), (160, .15, 60), (164, 1.1, 66), (158, 2.2, 58), (166, 3.4, 64), (160, 4.8, 70), (165, 5.9, 60)]; S_ += [cyl(6.4, h, P(r, a), 10, r2=4.6) for r, a, h in TW]
    D_ = join([move(cyl(13., 2.4, n=26), (P(r, a)[0], h + 13, P(r, a)[2]), r=RY(8 + 9 * np.sin(i * 2.)) @ RX(74)) for i, (r, a, h) in enumerate(TW)]); return join(S_), join(T_), D_, np.array(W_)
def tenda(w=3., d=4., h=2.15):
    """a ridge tent, open in front (+z): 0 cloth 1 poles 2 what is seen of the inside"""
    M = [sheet([(0, h, -d / 2), (0, h, d / 2), (sg * w / 2, .06, d / 2), (sg * w / 2, .06, -d / 2)], (6, 5), bulge=-.10 * sg) for sg in (1, -1)] + [flat(np.array([(-w / 2, .06, -d / 2), (w / 2, .06, -d / 2), (0, h, -d / 2)]), [(0, 1, 2)])] + [sheet([(0, h, d / 2), (sg * .02, h - .02, d / 2), (sg * (w / 2 + .10), .03, d / 2 + .42), (sg * w / 2, .06, d / 2)], (4, 5), bulge=.05) for sg in (1, -1)]
    return join(M + [cyl(.028, h + .16, (0, 0, z_), 7, g=1) for z_ in (-d / 2, d / 2)] + [rope([(0, h, z_ * d / 2), (0, h * .55, z_ * (d / 2 + .62)), (0, 0, z_ * (d / 2 + 1.25))], .010, 5, g=1) for z_ in (-1, 1)] + [box(w * .8, .02, d * .9, (0, .01, 0), g=2)])
def bestia(k='capra'):
    """a goat, a mule: (body, head), looking to +z; the head turns round its own origin. 0 coat 1 dark. 'corsa': the mule without legs, for zampe() to move them"""
    B = lambda c, r, sq, g=0: move(ball_((0, 0, 0), 1, g), c, s=np.array([r * a for a in sq])); L = lambda x, z, h, r: [turned([(r * .46, .05), (r * .42, h * .30), (r * .56, h * .46), (r * .46, h * .52), (r, h * .92), (r * 1.05, h)], (x, 0, z), 8), turned([(r * .62, 0), (r * .50, .055)], (x, 0, z), 8, g=1)]
    if k == 'capra': return join([B((0, .55, 0), .19, (.84, .92, 1.75)), B((0, .58, .25), .150, (.95, 1.1, 1.)), B((0, .56, -.26), .158, (.98, 1.05, 1.)), B((0, .70, -.44), .045, (.6, 1.5, .7)), rope([(0, .60, .30), (0, .74, .43), (0, .88, .50)], .066, 8)] + sum((L(x, z, .48, .046) for x in (.095, -.095) for z in (.27, -.29)), [])), join([B((0, .02, .03), .072, (.82, .95, 1.2)), B((0, -.04, .13), .046, (.85, .85, 1.7)), B((.085, .02, -.01), .048, (1.4, .32, .6)), B((-.085, .02, -.01), .048, (1.4, .32, .6)), rope([(.03, .07, .0), (.05, .17, -.05), (.07, .20, -.15)], .012, 6, g=1), rope([(-.03, .07, .0), (-.05, .17, -.05), (-.07, .20, -.15)], .012, 6, g=1), B((0, -.12, .13), .028, (.5, 1.8, .5))]), np.array([0, .90, .50])
    return join([B((0, 1.02, 0), .33, (.84, .92, 1.85)), B((0, 1.06, .46), .27, (.86, 1.05, 1.)), B((0, 1.05, -.48), .29, (.95, 1.0, 1.)), rope([(0, 1.12, .55), (0, 1.36, .82), (0, 1.55, .95)], .135, 9), rope([(0, 1.12, -.74), (0, .92, -.84), (0, .60, -.86)], .030, 6, g=1), box(.52, .30, .70, (0, 1.30, -.12), g=1) if k != 'corsa' else box(.50, .05, .56, (0, 1.32, -.10), g=1)] + ([] if k == 'corsa' else sum((L(x, z, .92, .078) for x in (.17, -.17) for z in (.48, -.50)), []))), join([B((0, 0, .02), .125, (.80, 1., 1.2)), B((0, -.13, .20), .085, (.85, .9, 2.0)), B((.075, .20, -.04), .040, (.8, 4.0, .5)), B((-.075, .20, -.04), .040, (.8, 4.0, .5))]), np.array([0, 1.55, .97])
def zampe(C, X, mt, fase, ampio=34.):
    """the four legs of bestia('corsa') in a gallop: each swings from its hip, and shortens while it comes forward. fase in radians; ampio 0: standing"""
    z = once('zampa_mulo', lambda: join([turned([(.036, -.87), (.033, -.644), (.044, -.497), (.036, -.442), (.078, -.074), (.082, 0)], (0, 0, 0), 8), turned([(.048, -.92), (.039, -.865)], (0, 0, 0), 8, g=1)]))
    for x, hz, f in ((.17, .48, 0.), (-.17, .48, .7), (.17, -.50, 3.14), (-.17, -.50, 3.84)):
        H = np.eye(4); H[:3, 3] = (x, .92, hz); R = np.eye(4); R[:3, :3] = RX(-ampio * np.sin(fase + f)); R[1, :] *= 1.; S = np.diag([1., 1. - .16 * max(0., np.cos(fase + f)) * (ampio > 0), 1., 1.]); C.pg.draw(z, mt, xf=X @ H @ R @ S)
def lanterna(): return once('lanterna_', lambda: join([cyl(.050, .014, (0, -.20, 0), 8), cyl(.054, .012, (0, -.075, 0), 8, r2=.02), cyl(.038, .112, (0, -.187, 0), 8, g=1), rope([(-.045, -.07, 0), (-.03, -.012, 0), (0, 0, 0), (.03, -.012, 0), (.045, -.07, 0)], .004, 5)] + [box(.006, .12, .006, (.044 * np.cos(a), -.19, .044 * np.sin(a))) for a in np.arange(4) * np.pi / 2 + .78]))
lontano = lambda C, p, a=.9, b=3.4: float(np.clip((np.linalg.norm(C.pg.eye - np.asarray(p)) - a) / b, .05, 1)) # a halo is seen from afar: from near it would only be a veil on the page
def porta_lume(C, X, t): C.pg.draw(lanterna(), [IRONP, mat('light', '#ffdf9a', glow=1.1, line=0)], xf=X); FX.cards(C, X[:3, 3][None] - [0, .13, 0], .85, .85, FX.GLOW('#ffd890', '#ff8a30', .34 * lontano(C, X[:3, 3]), .5))
TR = dict(line=1.8, hb=.50, hbk=.76, tb=-.10, fw=.38, hk=1., dot=.30, dotpx=6.5, shade=(.44, .27, .46), mid=(.92, .64, .60), light=(1.14, .90, .70), rim='#ffc080', rimdir=(-.6, .3, -.7), rimthr=.60, fog0=160, fog1=3600, fog='#d9785a', fogmax=.62, vig=.26, sat=1.08, con=1.10)
SE = dict(TR, shade=(.26, .28, .56), mid=(.60, .58, .88), light=(1.0, .90, .96), rim='#9fb0ff', fog0=60, fog1=1500, fog='#4c4680', fogmax=.70, con=1.10)
NO = dict(SE, shade=(.22, .28, .62), mid=(.56, .64, .96), light=(1.02, .98, .96), rim='#8fb0ff', dot=.45, hb=.60, hbk=.85, fog0=26, fog1=600, fog='#1d2a58', fogmax=.72, vig=.34, grain=.055)
CT = dict(zenith='#3d3a74', horizon='#ffa45c', ground='#a5583e', clouds=.42, cscale=1.1, clight='#ffb880', cshade='#7d4a76', cline=.6, haze=.75, hazedir=(-.62, -.78), hazew=.8, hazecol='#ff6f3a', suncol='#ffe2b0', sunsize=.030)
CS = dict(CT, zenith='#18245a', horizon='#7c6296', ground='#2f2c4c', clouds=.26, clight='#a07c9c', cshade='#383666', haze=.60, hazew=.55, hazecol='#d8764e', sunsize=0.)
class Cresta(Luogo):
    """Helios lies towards -z, eight kilometres of air away; the camp goes down the other slope, +z. The aqueduct comes out of the rock on the left (-x)"""
    suolo, sala, hmax, viso = 'sabbia', 'aperto', 34, .42; FU = np.array([(-5.6, 11.8), (3.6, 13.4), (9.8, 18.2), (-8.8, 19.4), (.8, 21.8), (-2.4, 30.5), (12.5, 27.)]); CA = (6.9, 8.6, 205)
    def __init__(s, notte=False): super().__init__(); s.notte = notte; s.fill = .62; s.helios = lambda t: not notte; s.campo = lambda t: notte; s.sera = None; s.velo = None; s.gente = lambda t: 1; s.va = None; s.stelle = stelle(); s.sty = NO if notte else TR; s.cielo = NIGHT if notte else CT; s.casa = 1.; s.lumi = []; s.piccolo = None; s.x_ = s.stato
    def floor(s, x, z):
        X, Z = np.asarray(x, float), np.asarray(z, float); d = np.maximum(0, -3.7 - Z); y = .035 * np.sin(.9 * X + .4) * np.cos(.7 * Z) + .02 * np.sin(2.1 * X + 1.3 * Z) - 245. * (1 - np.exp(-d * .66 / 245.)) + np.minimum(1, d / 40) * (4. * np.sin(.05 * X + .03 * Z) + 2. * np.sin(.13 * X - .07 * Z)); w = st_((d - 260) / 60); y = y * (1 - w) - 245. * w; y = y - .075 * np.maximum(0, Z - 8) + 3.6 * st_((np.abs(X + .5) - 13.5) / 9.) * (1 + .35 * np.sin(.5 * Z + .3 * X)) * st_((Z + 14) / 8); return y if np.ndim(x) or np.ndim(z) else float(y)
    def build(s):
        q = np.random.default_rng(12); f = s.floor; SB = mat('sand', '#cf8453', '#ba6f42', '#955336', p=(.07, 1.5, .35, 1.2), rim=0); SP = mat('sand', '#d98d5a', '#c67848', '#a86038', p=(.05, 1.3, .25, .7), rim=0); RO = mat('rock', '#a3543c', '#8c4434', '#c4745a', '#33181c', p=(0, 0, 0, 0, 0, .10), scale=.55, rim=0, black=-3); RL = mat('rock', '#a8583f', '#944a38', '#bd6c55', '#6a3230', p=(0, 0, 0, 0, 0, .05, .4), scale=.022, rim=0, black=-3)
        s.put(land(np.linspace(-30, 30, 101), np.r_[np.linspace(-13, 24, 62), np.geomspace(25, 90, 14)], f), SB, flags=2); s.put(land(np.r_[-np.geomspace(700, 31, 22), np.linspace(-30, 30, 31), np.geomspace(31, 700, 22)], np.r_[-np.geomspace(700, 13.2, 44), -13], lambda X, Z: f(X, Z) - .04), RL, flags=2)
        s.put(land(np.r_[-np.geomspace(14000, 60, 34), np.linspace(-50, 50, 9), np.geomspace(60, 14000, 34)], -np.geomspace(14000, 330, 70), lambda X, Z: -245 + 1.7 * np.sin(.011 * X + .7 * np.sin(.006 * Z)) * np.sin(.017 * Z) * st_((np.hypot(X, Z - HC[2]) - 230) / 200)), SP, flags=2); s.put(join([peak(r, h, i, (x, -250, z)) for i, (x, z, r, h) in enumerate(((-5200, -9000, 2400, 760), (-2500, -11000, 1900, 560), (4300, -9800, 2600, 700), (7400, -7600, 2200, 820), (900, -12500, 2600, 480)))]), mat('flat', '#8f5468', '#5a3c60', rim=0, line=1.), flags=2)
        s.put(join([rock(r, i, (x, f(x, z) - r * .25, z), sq) for i, (x, z, r, sq) in enumerate([(-14.5, 8.2, 3.4, .9), (-15.2, -2.8, 3.8, .8), (-16.5, 2.6, 4.6, 1.2), (-12.6, -4.6, 1.5, .8), (-11.6, 9.6, 1.2, .7), (14.6, -3.2, 2.4, .8), (16.8, 3.4, 3.4, .9), (12.2, -4.4, 1.0, .7), (9.4, -4.5, .62, .6), (-6.6, -4.4, .55, .6), (4.1, -4.3, .38, .6), (-9.2, 6.6, .42, .7), (10.8, 5.2, .5, .7), (-3.1, 9.6, .28, .7), (5.6, 3.9, .30, .6)])] + [rock(q.uniform(.06, .20), 40 + i, (x, f(x, z) - .02, z), .7) for i, (x, z) in enumerate(zip(q.uniform(-11, 13, 46), q.uniform(-4.4, 12, 46)))]), RO)
        ST = mat('stone', '#b06a4e', '#94543f', '#cb8766', p=(.42, .95, .020, 1., .30, 0, 0, 0), rim=0, black=-3); s.put(wall((-11.4, 6.6), (-11.4, -1.4), 4.3, 1.5, [(2.5, 5.5, 0, 2.55, 1.45)]), ST); s.put(box(.3, 4.2, 5.0, (-13.2, -.2, 2.6)), Lu.BLACK if hasattr(Lu, 'BLACK') else mat('flat', '#0a0709')); s.put(join([box(1.4, .14, 3.2, (-10.4, -.06, 2.6)), box(1.2, .10, 2.9, (-9.4, -.07, 2.6))]), ST)
        C_ = citta(); PIE = mat('flat', '#e08a62', '#9a4a48', rim=0, line=.55); s.cit = [(C_[0], PIE), (C_[1], mat('flat', '#f2b080', '#a85a50', rim=0, line=.5)), (C_[2], mat('light', '#ffd070', glow=.55, line=.9))]; s.fin = C_[3]; s.quad = flat([(-1.2, -1.6, 0), (1.2, -1.6, 0), (1.2, 1.6, 0), (-1.2, 1.6, 0)], [(0, 1, 2, 3)]); s.fumi = [(*(np.array([np.cos(a), 0, np.sin(a)]) * r), q.uniform(0, 9)) for a, r in zip(q.uniform(0, 6.28, 13), q.uniform(70, 190, 13))]
        # the camp
        TN = [(-9.4, 12.6, 128), (-3.2, 16.6, 170), (3.4, 18.6, 190), (8.9, 13.4, 236), (14.2, 18.6, 250), (-13.4, 19.6, 110), (-6.8, 23.4, 160), (-.6, 26.6, 178), (6.8, 25.0, 200), (12.6, 31.4, 214), (-11.6, 30.2, 140), (-5.2, 35.4, 168), (3.8, 36.2, 184), (10.4, 40.6, 200), (-15.4, 40.8, 150), (-1.6, 45.6, 175), (18.6, 27.5, 235), (-18.8, 28.5, 120)]; TI = (('#c9a267', '#8a6844'), ('#a9553f', '#6b3236'), ('#6f86a0', '#41526e')); s.camp = []
        for c in range(3): s.camp.append((join([move(tenda(q.uniform(2.7, 3.5), q.uniform(3.4, 4.6), q.uniform(1.95, 2.4)), (x, f(x, z) - .03, z), y) for i, (x, z, y) in enumerate(TN) if i % 3 == c]), [mat('flat', *TI[c], two=1, rim=0), WOODP, mat('flat', '#5a3c30', '#2c1c1e', rim=0)]))
        CR = [s.CA, (-10.4, 15.6, 60), (15.6, 13.6, 300), (5.4, 21.4, 20), (-8.4, 27.2, 95)]; TIN = mat('metal', '#6f7680', '#d8dde2', '#a0a8b2', '#2b2f38', p=(.3, .7, .4, 0, 0)); s.camp.append((join([move(town.cart(), (x, f(x, z), z), y) for x, z, y in CR]), [WOODP, TIN])); R_ = []
        for x, z, y in CR:
            for sg in (1, -1): R_.append(move(move(town.wheel(.56, 10, .075), (sg * .70, .56, -.1), 90), (x, f(x, z), z), y))
        s.camp.append((join(R_), WOODP)); s.camp.append((join([town.sack((x, f(x, z) - .01, z), k_, 0, i) for i, (x, z, k_) in enumerate(((5.6, 9.3, 1.), (5.2, 9.7, .9), (-6.9, 10.5, 1.), (-7.4, 10.9, .85), (7.4, 12.0, 1.), (2.2, 14.9, .9), (-1.6, 14.6, 1.), (8.3, 19.6, 1.), (-9.9, 18.0, .9)))]), mat('flat', '#b39668', '#7a6248', fold=.5, rim=0)))
        s.camp.append((join([cyl(.045, .62, (x + .26 * np.cos(a), f(x, z) + .03, z + .26 * np.sin(a)), 7, rot=RY(-np.degrees(a)) @ RX(90) @ RZ(0)) for x, z in s.FU for a in np.arange(5) * 1.2566] + [rock(.13, 60 + i, (x + .62 * np.cos(a), f(x, z) - .01, z + .62 * np.sin(a)), .7, ) for x, z in s.FU for i, a in enumerate(np.arange(9) * .698)]), [mat('flat', '#3a2620', '#1a1214', rim=0)]))
        G = bestia(); U = bestia('mulo'); s.bes = [(G, (x, z, y, .9 + .2 * np.sin(i * 3)), mat('flat', *c_, rim=0, hatch=.6), i) for i, (x, z, y, c_) in enumerate(((-2.4, 11.6, 60, ('#e2d8c6', '#9c8f86')), (-1.6, 12.4, 200, ('#8a6a52', '#54403a')), (7.8, 15.6, 140, ('#e2d8c6', '#9c8f86')), (11.8, 14.4, 310, ('#5c4a42', '#352a2c')), (-12.2, 15.4, 80, ('#d2c0a4', '#8a7a70')), (1.6, 24.6, 20, ('#e2d8c6', '#9c8f86'))))] + [(U, (9.2, 9.8, 160, 1.), mat('flat', '#75604f', '#443631', rim=0, hatch=.6), 9)]; s.mulo = (U, mat('flat', '#75604f', '#443631', rim=0, hatch=.6))
        # who comes out of the rock, and who has been here for hours
        n = 170; P_ = []
        while len(P_) < n:
            x, z = q.uniform(-8.6, 13), -3.1 + 11.5 * q.random() ** 1.25
            if abs(x) < 3.4 and -2.6 < z < 6.2 or (x < -5 and abs(z - 2.6) < 1.3): continue
            if all((x - a) ** 2 + (z - b) ** 2 > .56 ** 2 for a, b in P_): P_.append((x, z))
        P_ = np.array(P_); s.PG = np.stack([P_[:, 0], f(P_[:, 0], P_[:, 1]), P_[:, 1]], 1); s.PY = 180 + P_[:, 0] * 2.6 + q.normal(0, 13, n); Q_, Y_, K_ = [], [], []
        for x, z in s.FU:
            for a in np.linspace(0, 6.28, 9)[:-1] + q.uniform(0, 1): Q_.append((x + 1.55 * np.cos(a), z + 1.55 * np.sin(a))); Y_.append(np.degrees(np.arctan2(-np.cos(a), -np.sin(a)))); K_.append(0 if q.random() < .62 else 1)
        while len(Q_) < 190:
            x, z = q.uniform(-17, 17), q.uniform(9.6, 46)
            if min(np.hypot(x - a, z - b) for a, b, _ in TN) < 2.3 or min(np.hypot(x - a, z - b) for a, b, _ in CR) < 1.5 or min(np.hypot(x - a, z - b) for a, b in s.FU) < 2.2 or min(np.hypot(x - a, z - b) for a, b in Q_) < .9: continue
            Q_.append((x, z)); Y_.append(q.uniform(0, 360)); K_.append(1)
        Q_ = np.array(Q_); s.QG = np.stack([Q_[:, 0], f(Q_[:, 0], Q_[:, 1]), Q_[:, 1]], 1); s.QY = np.array(Y_); s.QK = np.array(K_)
        s.ham = join([cyl(.024, .30, (0, -.07, 0), 14), cyl(.031, .035, (0, .22, 0), 14, g=1), rope([(0, .25, 0), (.03, .31, 0), (.075, .28, .02), (.085, .19, .035), (.06, .12, .04)], .008, 6, g=2)]); s.duna = land(np.linspace(-9, 9, 70), np.linspace(-9, 9, 70), lambda x, z: .05 + .05 * np.sin(1.1 * x + .4 * z) * np.sin(.5 * x - .3 * z) + .035 * np.exp(-(x ** 2 + z ** 2) / .03)); s.SP = SP
    def prepare(s, sc=None):
        nm = [f'helios-{a}' for a in ('31m', '32f', '33m', '34f', '36m', '37f', '38m', '39f', '40m', '41f')]; k = dict(n=8, cells=(.022, .05))
        if not s.notte: s.cr = Crowd(nm, do=['guarda', 'fermo', 'attesa', 'giunte', 'freddo'], **k).place(s.PG, s.PY, seed=3); s.cw = Crowd(nm, gait='cammina', **k).place(s.PG, 0, seed=3)
        i = s.QK == 0; s.cs = Crowd(nm, do=['seduto_largo'], **k).place(s.QG[i], s.QY[i], seed=4); s.ct = Crowd(nm, do=['attesa', 'parla1', 'giunte', 'freddo', 'parla4', 'guarda'], **k).place(s.QG[~i], s.QY[~i], seed=6)
    def anim(s, C):
        pg, t, T, e = C.pg, C.tt, C.t, np.asarray(C.pg.eye, float); ca = s.campo(T); se = s.sera_(T)
        if not hasattr(s, 'cs'): s.prepare()
        s.sole, s.colsole = ((-.30, .80, .52), (.42, .55, .92)) if s.notte else (tuple(np.array([-.84, .17, -.44]) * (1 - se) + np.array([-.60, .42, -.68]) * se), tuple(np.array([1.34, .74, .44]) * (1 - se) + np.array([.40, .36, .62]) * se))
        if C.x.get('sole') is not None: s.sole = C.x['sole']
        if s.notte or se > .5: s.stelle(C, 1. if s.notte else .9 * (se - .5))
        if s.helios(T):
            X = X4(HC); [pg.draw(m, mt, xf=X, flags=2) for m, mt in s.cit]; M = np.zeros((len(s.fin), 3, 4), 'f4'); M[:, 0, 0] = M[:, 1, 1] = M[:, 2, 2] = 1.; M[:, :, 3] = s.fin + HC; pg.many(s.quad, mat('light', '#ffd590', glow=.8, line=0), M, step=0); P_ = np.array([[x + 9 * i + 5 * np.sin(i + ph), 26 + 17 * i, z] for x, _, z, ph in s.fumi for i in range(5)]) + HC; I_ = np.tile(np.arange(5), len(s.fumi)); FX.cards(C, P_, 13. + 7 * I_, 24., FX.SMOKE(t * .10, '#ffc8a0', '#c98a80', '#7c4c5c', a=.55, ink=.25, soft=.8), seed=np.repeat([f[3] for f in s.fumi], 5) + I_, alpha=.85 - .15 * I_)
        if not C.x.get('nocrowd'):
            i_ = s.QK == 0; va = s.va is not None and T > s.va and not ca; q_ = s.fuori(C, ca, va)
            if ca: s.cs.draw(C, X=s.QG[i_], yaw=s.QY[i_], near=9., rate=.10, keep=~q_[i_]); s.ct.draw(C, X=s.QG[~i_], yaw=s.QY[~i_], near=9., rate=.12, keep=~q_[~i_])
            elif va: X, w = s.passo(T); s.cw.draw(C, X=X, yaw=0 * X[:, 0], near=9., keep=~q_ & w); s.cr.draw(C, X=s.PG, yaw=s.PY, near=9., rate=.10, keep=~q_ & ~w); L_ = X[::7] + [.24, .92, .16]; ok = (w & ~q_)[::7]; ok.any() and FX.cards(C, L_[ok], .55, .55, FX.GLOW('#ffd890', '#ff8a30', .8, .8)); [pg.draw(lanterna(), [IRONP, mat('light', '#ffdf9a', glow=1.1, line=0)], xf=X4(p + [0, .13, 0])) for p in L_[ok] if np.linalg.norm(p - e) < 14]
            elif s.gente(T): s.cr.draw(C, X=s.PG, yaw=s.PY, near=9., rate=.10, keep=~q_)
        if ca:
            [pg.draw(m, mt) for m, mt in s.camp]
            for (B, H, p), (x, z, y, k), mt, i in s.bes: X = X4((x, s.floor(x, z), z), y, s=k); pg.draw(B, [mt, mat('flat', '#2a2022')], xf=X); g = .5 + .5 * np.sin(t * .5 + i * 1.7); pg.draw(H, [mt, mat('flat', '#2a2022')], xf=X @ X4(p, 16 * np.sin(t * .37 + i), RX(12 + 44 * g * g * (i < 8))))
            for i, (x, z) in enumerate(s.FU): P_ = np.array([x, s.floor(x, z) + .10, z]) + np.array([[0, 0, 0], [.12, -.02, .05], [-.11, -.02, -.04]]); FX.cards(C, P_, [.55, .38, .40], [.95, .62, .70], FX.FLAME(t + i * 2.3), seed=np.arange(3) + i * 3., base=True); FX.cards(C, P_[:1] + [0, .35, 0], 3.4, 3.4, FX.GLOW('#ffc070', '#ff7a20', .30 * lontano(C, P_[0], 1.2, 4.), .5)); FX.cards(C, P_[:1] + np.array([[.1 * j * j, 1.3 + .9 * j, .1 * j] for j in range(4)]), .5 + .35 * np.arange(4), 1.2, FX.SMOKE(t * .5, '#8f8aa0', '#625e80', '#3a3858', a=.40, ink=.2, soft=.8), seed=i * 4. + np.arange(4), alpha=.7 - .15 * np.arange(4))
        if s.piccolo is not None: # the small fire of the two who do not sleep
            x, z = s.piccolo; P_ = np.array([x, s.floor(x, z) + .06, z]) + np.array([[0, 0, 0], [.08, 0, .03], [-.07, 0, -.03]]); FX.cards(C, P_, [.34, .24, .25], [.56, .38, .42], FX.FLAME(t + 1.3), seed=np.arange(3) + 5., base=True); FX.cards(C, P_[:1] + [0, .2, 0], 2.2, 2.2, FX.GLOW('#ffc070', '#ff7a20', .26 * lontano(C, P_[0]), .5)); u = np.mod(t * .5 + np.random.default_rng(3).random(9), 1); q = np.random.default_rng(4); SP = P_[:1] + np.c_[q.normal(0, .16, 9) * u, .3 + 1.5 * u, q.normal(0, .16, 9) * u]; FX.cards(C, SP, .022, .022, FX.GLOW('#fff2c0', '#ff8a30', 1., .9), alpha=(1 - u) * np.clip((np.linalg.norm(SP - e, axis=1) - .8) / 1.4, 0, 1)); pg.draw(once('legna_', lambda: join([cyl(.032, .44, (.17 * np.cos(a), .02, .17 * np.sin(a)), 7, rot=RY(-np.degrees(a)) @ RX(78)) for a in np.arange(5) * 1.2566] + [rock(.075, 90 + i, (.34 * np.cos(a), -.01, .34 * np.sin(a)), .7, g=1) for i, a in enumerate(np.arange(9) * .698)])), [mat('flat', '#3a2620', '#1a1214', rim=0), mat('rock', '#8a5a4c', '#6d463e', '#a87664', '#2a181c', scale=.7, rim=0)], xf=X4((x, s.floor(x, z), z)))
        if np.linalg.norm(e - HC) < 90 and not s.helios(T): pg.draw(s.duna, s.SP, xf=X4(HC)); pg.draw(s.ham, [mat('bands', '#6a3f28', '#4a2a1c', p=(38, .22)), mat('metal', '#8a8d9a', '#c9d0dc', '#ffffff', '#2a2a36', p=(.05, .7, .1, 0, 0)), mat('flat', '#54301f')], xf=X4(HC + [0, .10, 0], 30, RX(5))); q = np.random.default_rng(8); u = np.mod(q.random(16) + t * .30, 1); FX.cards(C, HC + np.c_[-5 + 11 * u, .10 + .10 * q.random(16), q.uniform(-3, 3, 16)], 2.4, .24, FX.SMOKE(t * .8, '#ffd0a0', '#d99a70', '#a86848', a=.34, ink=0, soft=.9), seed=q.uniform(0, 9, 16), alpha=np.sin(np.pi * u))
        v = s.velo(t) if s.velo is not None else 0.
        if v > .01: # the Veil, seen from the desert: late, in jerks, paler than yesterday
            n = 90; u = np.linspace(-1, 1, n)
            for j, (z0, y0, h, a, sd) in enumerate(((640, 150, 330, .50, 0.), (780, 230, 420, .38, 40.), (520, 96, 230, .30, 90.))): x = u * 900 * (1 - .10 * j); FX.curtain(C, np.stack([x, y0 + 46 * np.sin(x * .0045 + sd + t * .10) - .05 * np.abs(x), z0 + 60 * np.sin(x * .009 + sd + t * .16) + 26 * np.sin(x * .023 - t * .24 + sd)], 1), h * min(1, v * 1.35) * np.clip(1 - np.abs(u) ** 2.4, 0, 1) ** .8, FX.CURTAIN(t + sd, '#1c7a4c', '#6fe6a0', '#f2fff6', a * min(1, v * 1.2), .35), sd)
        for f in s.lumi: f(C)
    def passo(s, T):
        """the row on the move at the moment T: where each one is, and who has already set off"""
        u = np.maximum(0, T - s.va - .10 * np.maximum(0, 9 - s.PG[:, 2]) - .35 * (np.arange(len(s.PG)) % 5)) * 1.05; Z = s.PG[:, 2] + u; X = np.stack([s.PG[:, 0] * np.clip(1 - u / 40, .35, 1) + 2.2 * np.clip(u / 14, 0, 1), 0 * Z, Z], 1); X[:, 1] = s.floor(X[:, 0], X[:, 2]); return X, u > .05
    def fuori(s, C, ca, va):
        """who has to stand aside for the whole of this shot: too near the lens, or between the lens and what it looks at. Decided once, so that nobody appears or vanishes halfway"""
        x = C.x; k = (x['n'], x['f0'], ca, va)
        if s.__dict__.get('_fk') == k: return s._fq
        E, A = (np.asarray(v, float) for v in x['cam_'][:2]); N = len(E); q = None
        for i in sorted({0, N // 4, N // 2, 3 * N // 4, N - 1}):
            P = s.QG if ca else s.passo((x['f0'] + i) / 24)[0] if va else s.PG; e, a = E[i], A[i]; d = (P - e)[:, [0, 2]]; f = (a - e)[[0, 2]]; L = max(.01, float(np.hypot(*f))); f = f / L; u = d @ f; l = np.abs(d[:, 0] * f[1] - d[:, 1] * f[0]); R = np.hypot(*d.T)
            h = (R < .95) | ((u > 0) & (u < min(L, 40) - .3) & (l < .45)) | ((u > 0) & (R < x.get('vicino', 2.0)) & (e[1] < 2.6)) | (np.hypot(*(P - a)[:, [0, 2]].T) < x.get('largo', 0.)); q = h if q is None else q | h
        s._fk, s._fq = k, q; return q
    def sera_(s, t): return 1. if s.notte else float(s.sera(t)) if s.sera else float(bool(s.campo(t)))
    def stato(s, t): return {} if s.notte else mix(TR, SE, s.sera_(t))
    def cielo_(s, t): return {} if s.notte else mix(CT, CS, s.sera_(t))
    def luci(s, C):
        L = []
        if s.piccolo is not None: x, z = s.piccolo; L.append(((x, s.floor(x, z) + .55, z), (1.15, .60, .25), 4.6, dict(tremola=.07)))
        if s.campo(C.t): a = np.asarray(C.at, float)[[0, 2]] if len(np.shape(C.at)) else np.zeros(2); o = np.argsort(np.hypot(*(s.FU - a).T))[:3 if s.piccolo is None else 2]; L += [((x, s.floor(x, z) + .75, z), (1.05, .56, .24), 6.5, dict(tremola=.06)) for x, z in s.FU[o]]
        return L + [l(C) for l in getattr(s, 'lampade', []) if l(C) is not None] + list(C.x.get('luci', ()))
# ================================================================ the Table, in the evening
G0 = dict(shade=(.36, .28, .52), mid=(.86, .64, .66), light=(1.16, .86, .64), rim='#ffb27a', fog='#d8a08c', fogmax=.34, vig=.28); G1 = dict(shade=(.15, .19, .42), mid=(.30, .37, .68), light=(.46, .54, .86), rim='#8fb0ff', fog='#161f40', fogmax=.60, vig=.42)
E0 = dict(zenith='#6a5a92', horizon='#ffa860', ground='#8a5a58', clight='#ffc090', cshade='#8f5a7c'); E1 = dict(zenith='#141f4c', horizon='#3a4c84', ground='#1a2348', clight='#4a5a90', cshade='#1f2a54')
class SalaSera(Lu.Sala):
    """Helios is as big as a coin. giu(t): how far the sun has gone; coin(t): whether the city is there; fila(t): how far up the mountain the first lamp is (nan: none)"""
    H = np.array([2.86, .085, 3.20]); M = np.array([2.60, 0, 2.70]); RD = .60; N = 24
    def __init__(s): super().__init__(); s.giu = lambda t: 0.; s.coin = lambda t: True; s.fila = lambda t: np.nan; s.sty = dict(Lu.Sala.sty, line=1.7, hb=.46, hbk=.72); s.candela = None; s.fogli = []; s.x_ = s.stato
    def monte(s, X, Z):
        a = np.array([.90, -.44]); u = (X - s.M[0]) * -a[1] + (Z - s.M[2]) * a[0]; v = (X - s.M[0]) * a[0] + (Z - s.M[2]) * a[1]; r = np.abs(np.sin(12.5 * v + 1. + .8 * np.sin(5 * v))); r2 = np.abs(np.sin(33 * v + 7 * u)); k = np.exp(-(np.abs(u + .015 * np.sin(17 * v)) / .125) ** 1.3); return .46 * k * st_((.62 - np.abs(v)) / .42) * (1.10 - .36 * r - .15 * r2 * (.4 + k))
    def terreno(s, X, Z): r = np.hypot(X - s.H[0], Z - s.H[2]); return .082 * st_((s.RD + .06 - r) / .06) - .06 * (r > s.RD + .06) + .0035 * np.sin(38 * X + 9 * Z) * np.sin(31 * Z) * (r > .09) * (r < s.RD) + s.monte(X, Z)
    def build(s):
        super().build(); H = s.H; g = np.linspace(-.98, .98, 170); s.put(land(H[0] + g, H[2] + g, lambda X, Z: s.terreno(X, Z) - s.monte(X, Z)), mat('sand', '#d9683c', '#c4552e', '#a04226', p=(.004, 1.5, .3, .8), scale=14., rim=0, line=.7)); s.put(land(s.M[0] + .82 * g, s.M[2] + .82 * g, lambda X, Z: np.where(s.monte(X, Z) > .012, s.terreno(X, Z), -.05)), mat('flat', '#b0664e', '#6d3c3c', rim=0, line=.9, hatch=.9)); C_ = citta(); s.cit = [(C_[0], mat('flat', '#f2b890', '#a55a50', rim=0, line=0)), (C_[1], mat('flat', '#f8cca0', '#b06a58', rim=0, line=0)), (C_[2], mat('light', '#ffd878', glow=.8, line=.6))]; s.XC = X4((H[0], H[1] - .004, H[2]), 200, s=.048 / RC)
        a = np.array([.90, -.44]); p0 = H[[0, 2]] + nz(s.M[[0, 2]] - H[[0, 2]]) * .055; p1 = s.M[[0, 2]] + a * .10; u = np.linspace(0, 1, 60); w = p0 + (p1 - p0) * u[:, None] + a * (.050 * np.sin(u * 11.) * u * (1.15 - u))[:, None]; s.via = np.c_[w[:, 0], s.terreno(w[:, 0], w[:, 1]) + .006, w[:, 1]]; s.lume = ball_((0, 0, 0), .0021)
        s.stelo = join([cyl(.016, .085, (0, 0, 0), 12), turned([(.045, -.012), (.050, 0), (.030, .004), (.018, .012)], n=16, g=1)])
    def anim(s, C):
        super().anim(C); pg, t = C.pg, C.tt
        if s.coin(C.t): [pg.draw(m, mt, xf=s.XC) for m, mt in s.cit]
        k = s.fila(C.t)
        if k == k:
            u = k - .042 * np.arange(s.N); ok = (u > 0) & (u < 1)
            if ok.any(): p = np.stack([np.interp(u[ok], np.linspace(0, 1, 60), s.via[:, j]) for j in range(3)], 1); M = np.zeros((len(p), 3, 4), 'f4'); M[:, 0, 0] = M[:, 1, 1] = M[:, 2, 2] = 1; M[:, :, 3] = p; pg.many(s.lume, mat('light', '#fff0c0', glow=1.4, line=0), M, step=0); FX.cards(C, p, .017, .017, FX.GLOW('#ffe6a8', '#ff9a3a', .60, .5), alpha=.75 + .25 * np.sin(t * 9 + np.arange(ok.sum()) * 1.9))
        if s.candela is not None:
            p, on = s.candela; f = on(C.t); pg.draw(s.stelo, [mat('flat', '#f2e6cc', '#c0a88c', rim=0), IRONP], xf=X4(p))
            if f > .02: q = np.asarray(p, float) + [0, .088, 0]; FX.cards(C, q[None], .034 * f, .085 * f, FX.FLAME(t), base=True); FX.cards(C, q[None] + [0, .03, 0], .9 * f, .9 * f, FX.GLOW('#ffd890', '#ff8a30', .36 * lontano(C, q, .8, 3.), .5))
        for f in s.fogli: f(C)
    def stato(s, t): return mix(G0, G1, float(s.giu(t)))
    def cielo_(s, t): return mix(E0, E1, float(s.giu(t)))
    def look(s, C): k = float(s.giu(C.t)); s.sole = (.95, .27 - .10 * k, -.068) if k < .55 else (.70, .66, -.10); s.sun_ = lambda t, k=k: 1. if k < .55 else 0.; s.colsole = tuple(np.array([1.30, .66, .36]) * (1 - k) ** 1.5); s.fill = .62 - .40 * k; k >= .55 and C.x.__setitem__('noshaft', True); return super().look(C)
    def luci(s, C):
        L = []
        if s.candela is not None: p, on = s.candela; f = on(C.t); f > .02 and L.append(((p[0], p[1] + .20, p[2]), tuple(np.array([1.10, .68, .31]) * f * C.x.get('lume', 1.)), 4.6, dict(tremola=.05)))
        if s.coin(C.t): k = float(s.giu(C.t)); L.append(((s.H[0], .20, s.H[2]), tuple(np.array([1.0, .66, .30]) * (.20 + .34 * k)), 1.25, dict(tremola=.03))) # the lights of a city, on iron
        L += list(C.x.get('luci', ()))
        return L
