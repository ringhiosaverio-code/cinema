"""Episode 2, the places that were not there before. Small, and each with one thing that nobody else has"""
from .cresta import *
from .crowd import Crowd
from . import cresta as Cr
SABB = lambda: mat('sand', '#d99a62', '#c98450', '#a5623c', p=(.07, 1.5, .35, 1.2), rim=0)
ROSSA = lambda k=1.: mat('rock', '#b5583c', '#97452f', '#d27a56', '#3a1a1a', p=(0, 0, 0, 0, 0, .10), scale=.55 * k, rim=0, black=-3)
PIETRA = lambda c='#b9ab98', d='#9a8b80', e='#d2c6b4', k=(.62, 1.15): mat('stone', c, d, e, p=(*k, .020, 1., .30, 0, 0, 0), rim=0, black=-3)
def folla(n, x0, x1, z0, z1, seed=0, r=.55):
    q = np.random.default_rng(seed); P_ = []
    for _ in range(n * 40):
        a = (q.uniform(x0, x1), q.uniform(z0, z1))
        if len(P_) < n and all((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 > r * r for b in P_[-90:]): P_.append(a)
    return np.array(P_)
# ================================================================ 105 · the ridge: two thousand people in a line, towards +x
class Marcia(Luogo):
    """everything walks at V. x_(t) is where the head of the line is"""
    suolo, sala, hmax, viso, V = 'sabbia', 'aperto', 22, .46, 1.05; colsole = (1.22, 1.10, .92); sole = (-.42, .62, .62)
    sty = dict(line=1.75, hb=.36, hbk=.62, tb=-.18, fw=.40, dot=.32, dotpx=6.5, reg=1.4, shade=(.52, .40, .60), mid=(.95, .80, .74), light=(1.1, 1.02, .92), rim='#ffe0b0', rimdir=(-.6, .4, -.5), rimthr=.7, fog0=60, fog1=1500, fog='#eebc90', fogmax=.80, sat=1.06, con=1.06, vig=.20)
    cielo = dict(zenith='#3f7fb4', horizon='#f7d9ae', ground='#d99a62', clouds=.22, cscale=1.2, clight='#fff0d8', cshade='#c8a8a0', cline=.4, haze=.4, hazedir=(1, .2), hazew=.9, hazecol='#ffd9a0')
    def __init__(s): super().__init__(); s.fill = .70
    def floor(s, x, z):
        X, Z = np.asarray(x, float), np.asarray(z, float); w = Z - 1.6 * np.sin(.021 * X); y = .05 * np.sin(.7 * X + .3) * np.cos(.6 * Z) - 5.2 * (1 - np.exp(-(w / 11.) ** 2)) + st_((np.abs(w) - 12) / 40) * (3.2 * np.sin(.045 * X + .03 * Z) + 1.8 * np.sin(.09 * X - .05 * Z + 1)); return y if np.ndim(x) or np.ndim(z) else float(y)
    def testa(s, t): return s.V * t
    def build(s):
        f = s.floor; q = np.random.default_rng(5); s.put(land(np.arange(-330, 300, 1.6), np.r_[-np.geomspace(260, 13, 26), np.linspace(-12, 12, 33), np.geomspace(13, 260, 26)], f), SABB(), flags=2)
        s.put(land(np.r_[-np.geomspace(9000, 331, 16), np.linspace(-300, 300, 9), np.geomspace(331, 9000, 16)], np.r_[-np.geomspace(9000, 261, 20), np.geomspace(261, 9000, 20)], lambda X, Z: -9 + 6 * np.sin(.004 * X + .3) * np.sin(.005 * Z)), SABB(), flags=2)
        M_ = [move(peak(r, h, i), (x, -12, z)) for i, (x, z, r, h) in enumerate(((900, -1500, 420, 190), (1900, -900, 520, 240), (-700, -1900, 600, 210), (2600, 700, 620, 260), (300, -2600, 700, 280), (1500, 1700, 560, 220), (-1500, 1500, 640, 230)))]; s.put(join(M_), mat('flat', '#c0705a', '#8f5468', rim=0, line=1.), flags=2)
        s.put(join([rock(q.uniform(.08, .34), i, (x, f(x, z) - .04, z), .7) for i, (x, z) in enumerate(zip(q.uniform(-60, 170, 120), np.r_[q.uniform(-9, -2.6, 60), q.uniform(2.6, 9, 60)]))]), ROSSA())
    def prepare(s, sc=None):
        nm = [f'helios-{a}' for a in ('31m', '32f', '33m', '34f', '36m', '37f', '38m', '39f', '40m', '41f')]; P_ = folla(760, -262, -6.6, -1.75, 1.75, 3, .80); s.P_ = P_; s.dz = P_[:, 1]; s.cw = Crowd(nm, gait='cammina', n=12, cells=(.022, .055)).place(np.c_[P_[:, 0], 0 * P_[:, 0], P_[:, 1]], 90, seed=3); s.car = [(-10.5 - 9.5 * i, (-1) ** i * .75) for i in range(18)]
        for x, z in s.car: s.P_ = s.P_ + np.where((np.abs(s.P_[:, :1] - x) < 1.7) & (np.abs(s.P_[:, 1:] - z) < 1.05), [[0, 2.0 * np.sign(-z)]], 0)
    def anim(s, C):
        if not hasattr(s, 'cw'): s.prepare()
        if C.x.get('nocrowd'): return
        pg, t, T = C.pg, C.tt, C.t; h = s.testa(T); X = s.P_[:, 0] + h; Z = s.P_[:, 1] + 1.6 * np.sin(.021 * X); G = np.stack([X, s.floor(X, Z), Z], 1); e = np.asarray(pg.eye, float); d = np.linalg.norm(G - e, axis=1); a = np.asarray(pg.Rc[2]); clear = getattr(s, 'libero', 1.3)
        w = C.x.get('at') if isinstance(C.x.get('at'), tuple) else None; k = d > clear; L = np.asarray(C.at, float) - e; n = np.linalg.norm(L); u = ((G + [0, 1.2, 0] - e) @ L) / n; off = np.linalg.norm(G + [0, 1.2, 0] - e - u[:, None] * L / n, axis=1); k &= ~((u > 0) & (u < n - .3) & (off < .42)) # nobody between the lens and the face
        s.cw.draw(C, X=G, yaw=90, near=9., keep=k)
        CA, WH = once('carro_', town.cart), once('ruota_', lambda: town.wheel(.56, 10, .075)); TIN = mat('metal', '#6f7680', '#d8dde2', '#a0a8b2', '#2b2f38', p=(.3, .7, .4, 0, 0)); SK = once('sacchi_', lambda: join([town.sack((.0, .74, -.55), .8, 0, 1), town.sack((-.3, .74, .0), .75, 0, 2), town.sack((.3, .74, -.05), .7, 0, 3)]))
        for i, (x, z) in enumerate(s.car):
            x = x + h; z = z + 1.6 * np.sin(.021 * x)
            if np.hypot(x - e[0], z - e[2]) < 2.2: continue
            Y = X4((x, float(s.floor(x, z)), z), 90 + 2 * np.sin(x * .3)); pg.draw(CA, [WOODP, TIN], xf=Y); pg.draw(SK, mat('flat', '#b39668', '#7a6248', fold=.5, rim=0), xf=Y); [pg.draw(WH, WOODP, xf=Y @ Y4((sg * .70, .56, -.1), 90, RZ(-np.degrees(x / .56)))) for sg in (1, -1)]
        i = np.arange(0, len(G), 5); u = np.mod(t * .35 + i * .37, 1); FX.cards(C, G[i] + np.stack([-.3 - .9 * u, .10 + .55 * u, .3 * np.sin(i)], 1), .55 + .9 * u, .40 + .6 * u, FX.SMOKE(t * .5, '#f0c898', '#d09a70', '#a87050', a=.26, ink=0, soft=.9), seed=i * 1.)
class Testa: # the seven who walk in front: where each one is, in the moving frame
    def __init__(s, R, **q): s.R = R; [R.sc.roles[n].go((x + 400, z), t=-1, speed=Marcia.V, yaw=90) for n, (x, z) in q.items()]
# ================================================================ 106 · Franklin's room: a round wall of shelves, and in every jar something that breathes
def mondino(k):
    """a world as large as a walnut. Groups: 0 the body 1 the light 2 what goes round it"""
    q = np.random.default_rng(k); B = turned([(.0, -.034), (.020, -.029), (.032, -.014), (.035, 0), (.032, .014), (.020, .029), (0, .034)], (0, 0, 0), 14); k = k % 6
    if k == 0: return join([B, turned([(.046, -.001), (.064, 0), (.046, .001)], (0, 0, 0), 24, g=2)]) # with a ring
    if k == 1: return join([turned([(0, -.02), (.05, -.012), (.052, -.004), (0, 0)], (0, 0, 0), 16)] + [box(.007, h, .007, (x, 0, z), g=1) for x, z, h in zip(q.uniform(-.034, .034, 12), q.uniform(-.034, .034, 12), q.uniform(.012, .046, 12))]) # a town with its lights on
    if k == 2: return join([turned([(0, -.022), (.05, -.012), (.053, 0), (0, .002)], (0, 0, 0), 20, g=2), extrude([(-.012, 0), (.012, 0), (.007, -.006), (-.007, -.006)], .008, (.006, .008, 0)), cyl(.0009, .022, (.006, .006, 0), 5), box(.0045, .0045, .0045, (.015, .014, 0), g=1)]) # a sea, a boat, a lantern
    if k == 3: return join([B] + [box(.003, .010, .003, (x, .05 + .012 * np.sin(i), z), g=2) for i, (x, z) in enumerate(zip(q.uniform(-.03, .03, 9), q.uniform(-.03, .03, 9)))]) # where it rains
    if k == 4: return join([turned([(0, -.03), (.018, -.02), (.044, -.004), (.046, 0), (0, .001)], (0, 0, 0), 14), cyl(.004, .03, (0, 0, 0), 6), turned([(0, .02), (.022, .028), (.014, .046), (0, .054)], (0, 0, 0), 10, g=2)]) # one tree
    return join([B, turned([(0, -.036), (.0365, 0), (0, .036)], (0, 0, 0), 5, g=2, a1=200)])
VASO = lambda: once('vaso_', lambda: join([turned([(.040, .0), (.050, .004), (.052, .02), (.052, .108), (.044, .122), (.040, .126)], (0, 0, 0), 18)])); TAPPO = lambda: once('tappo_', lambda: join([cyl(.043, .018, (0, .126, 0), 18), cyl(.046, .006, (0, .124, 0), 18)]))
VETRO = mat('light', '#cfe8f4', glow=.12, line=.5); COL = (('#d08a5c', '#8a4e3e', '#ffd890', '#f0dcb0'), ('#8a7a8e', '#4c4360', '#ffe08a', '#c8b8d0'), ('#7a5a40', '#4a342c', '#ffcf6a', '#4f9ac8'), ('#5a86b0', '#34507e', '#bfe6ff', '#a8d0f0'), ('#7f9a5a', '#4a6340', '#ffe8a0', '#5fa050'), ('#b05a6a', '#6a3050', '#ffc0b0', '#e8a0a8'))
def barattolo(pg, X, k, t=0., s=1.):
    """a jar with its world, wherever it is"""
    a, b, l, r = COL[k % 6]; Y = X @ X4((0, .062 + .003 * np.sin(t * 1.1 + k), 0), t * 14 + k * 50, s=1.); pg.draw(once(f'mondo_{k}', lambda: mondino(k)), [mat('flat', a, b, line=.6, rim=0), mat('light', l, glow=1.5, line=0), mat('flat', r, b, line=.4, rim=0)], xf=Y); pg.draw(TAPPO(), mat('metal', '#a8adb8', '#f0f3f6', '#c9cfd8', '#4a505c', p=(.3, .7, .3, 0, 0)), xf=X)
    pg.draw(once('spigoli_', lambda: join([turned([(.0525, .003), (.054, .006), (.0525, .009)], (0, 0, 0), 20), turned([(.0525, .104), (.054, .107), (.0525, .110)], (0, 0, 0), 20)] + [rope([(.0530 * np.cos(a_), .02, .0530 * np.sin(a_)), (.0530 * np.cos(a_), .09, .0530 * np.sin(a_))], .0009, 4) for a_ in (.6, 2.2, 3.9)])), mat('light', '#dff4ff', glow=.35, line=0), xf=X)
class Barattoli(Luogo):
    """a round room, sunset, a window towards +x; forty-three jars alight, and the empty places of the others"""
    suolo, sala, hmax, viso, RR = 'marmo', 'stanza', 7, .5, 3.7; colsole = (1.25, .82, .50); sole = (.86, .34, .30)
    sty = dict(line=1.6, hb=.46, hbk=.72, tb=-.12, fw=.40, dot=.30, dotpx=6., shade=(.33, .27, .52), mid=(.76, .61, .62), light=(.98, .83, .70), rim='#ffcf90', rimdir=(.7, .3, -.5), rimthr=.62, fog0=30, fog1=200, fog='#6a4a6a', fogmax=.4, vig=.34, sat=1.06, con=1.06); cielo = dict(zenith='#4a4a86', horizon='#ffb070', ground='#8a5a5a', clouds=.45, clight='#ffc890', cshade='#8a5a86', haze=.6, hazedir=(1, 0), hazew=.9, hazecol='#ff9a50')
    N = 43
    def __init__(s): super().__init__(); s.fill = .60; s.room = lambda p: np.hypot(p[0], p[2]) < s.RR - .45 and p[1] < 3.3; s.tolti = set()
    def floor(s, x, z): return np.zeros(np.broadcast(np.asarray(x), np.asarray(z)).shape) if np.ndim(x) or np.ndim(z) else 0.
    def build(s):
        R_ = s.RR; W_ = PIETRA('#c6b8ae', '#9c8d92', '#d9cdc2', (.9, 1.6)); LG = mat('wood', '#8a5a38', '#6c4228', p=(.10, 0, .9, .004), rim=0); a = np.radians(np.arange(108, 433, 12)); A = np.stack([np.sin(a), np.cos(a)], 1) * (R_ + .36) # the opening is towards +x (90)
        s.put(join([turned([(0, 0), (R_ + .5, 0)], (0, 0, 0), 48), turned([(1.55, .004), (1.60, .004)], (0, 0, 0), 48, g=1), turned([(1.95, .004), (2.02, .004)], (0, 0, 0), 48, g=1)]), [mat('marble', '#dcd3c6', '#b9a9a4', '#efe8dc', '#a08f94', **dict(p=(.42, .35, .22, 1.15, .55, .012, .5), line=.9)), mat('flat', '#b58a4a', rim=0)])
        s.put(join([wall(tuple(A[i]), tuple(A[i + 1]), 5.2, .16) for i in range(len(A) - 1)]), W_); s.put(join([turned([(R_ + .5, 5.0), (R_ * .8, 5.7), (0, 6.2)], (0, 0, 0), 32)]), mat('flat', '#4a4468', '#2c2a48', rim=0, two=1)); wx = float(A[0][0]); z0, z1 = float(A[-1][1]), float(A[0][1])
        s.put(join([box(.30, .55, abs(z1 - z0) + .1, (wx + .05, 0, 0)), box(.34, .06, abs(z1 - z0) + .2, (wx, .55, 0)), box(.30, 1.4, abs(z1 - z0) + .1, (wx + .05, 3.8, 0)), box(.06, 3.3, .06, (wx + .1, .55, 0)), box(.06, .06, abs(z1 - z0), (wx + .1, 2.2, 0))]), W_); q = np.random.default_rng(4); S_, s.posti = [], []
        for i in range(len(A) - 1):
            m = (A[i] + A[i + 1]) / 2; n = -m / np.linalg.norm(m); yw = np.degrees(np.arctan2(n[0], n[1])); L = np.linalg.norm(A[i + 1] - A[i]) - .02; c = m + n * .22
            if i in (13,): continue # the door
            for j, h in enumerate(np.arange(.10, 4.4, .335)):
                S_.append(box(L, .028, .25, (c[0], h, c[1]), yw)); tg = np.array([n[1], -n[0]])
                for u in (-.27, 0, .27): s.posti.append((c[0] + tg[0] * u + n[0] * .02, h + .028, c[1] + tg[1] * u + n[1] * .02, yw))
            S_.append(box(.03, 4.4, .25, (float((A[i] + n * .22)[0]), .0, float((A[i] + n * .22)[1])), yw))
        s.put(join(S_), LG); P_ = np.array(s.posti); d = np.abs(P_[:, 1] - 1.35) + .22 * q.random(len(P_)) * 6 + .55 * (1 + P_[:, 2] / np.hypot(P_[:, 0], P_[:, 2])); near = np.argsort(d); s.pieni = sorted(near[:s.N * 2 + 40][q.permutation(s.N * 2 + 40)[:s.N]]); vu = [i for i in near[:340] if i not in s.pieni]; s.put(join([cyl(.046, .003, (P_[i][0], P_[i][1] + .001, P_[i][2]), 12) for i in vu]), mat('flat', '#4a2c1c', rim=0, line=0)) # the ring that a jar leaves
        s.put(join([turned([(0, 0), (1.35, 0), (1.35, .012), (0, .014)], (-.35, .003, .1), 40)]), mat('bands', '#7a2f3c', '#a84a4a', p=(5, .5), rim=0)); s.put(join([box(.86, .34, 1.8, (-2.2, .10, 1.65), -38), box(.82, .12, 1.7, (-2.2, .44, 1.65), -38, g=1), box(.60, .10, .36, (-2.72, .54, 2.22), -38, g=2)]), [LG, mat('flat', '#5f7fae', '#3c5480', fold=.6, rim=0), mat('flat', '#efe9dc', '#c4b8b8', fold=.5, rim=0)])
    luci = lambda s, C: [((0, 2.9, -1.6), '#8f6c48', 4.6), ((-2.5, 2.6, -1.5), '#3c5076', 3.4)]
    def anim(s, C):
        for k, i in enumerate(s.pieni):
            if k in s.tolti: continue
            x, y, z, yw = s.posti[i]; barattolo(C.pg, X4((x, y, z), yw), k, C.tt)
        P_ = np.array([s.posti[i][:3] for k, i in enumerate(s.pieni) if k not in s.tolti]); FX.cards(C, P_ + [0, .06, 0], .34, .34, FX.GLOW('#ffe6b0', '#ffb060', .20, .8))
# ================================================================ 107 · the courtyard of the Wings
class Cortile(Luogo):
    """stone, an arch towards -z, a hook with a shield, a bush that has caught something, white cloths in the last sun (from -x)"""
    suolo, sala, hmax, viso = 'pietra', 'cortile', 13, .46; colsole = (1.24, .86, .56); sole = (-.80, .40, .46)
    sty = dict(line=1.7, hb=.42, hbk=.68, tb=-.14, fw=.40, dot=.32, dotpx=6.5, shade=(.42, .34, .60), mid=(.92, .76, .72), light=(1.12, 1., .86), rim='#ffd29a', rimdir=(-.7, .3, -.5), rimthr=.65, fog0=40, fog1=700, fog='#e0a088', fogmax=.7, vig=.24, sat=1.06, con=1.06); cielo = dict(zenith='#4d6aa8', horizon='#ffc48a', ground='#8f8078', clouds=.40, clight='#ffd8b0', cshade='#a07898', cline=.5, haze=.6, hazedir=(-1, .4), hazew=.9, hazecol='#ff9e58')
    G = np.array([-2.9, 1.62, -6.17]); C_ = np.array([3.55, 0, -.6]) # the hook; the bush
    def __init__(s): super().__init__(); s.fill = .64; s.scudo = lambda t: True; s.room = lambda p: abs(p[0]) < 8.2 and -5.7 < p[2] < 9 and p[1] < 6
    def floor(s, x, z): return np.zeros(np.broadcast(np.asarray(x), np.asarray(z)).shape) if np.ndim(x) or np.ndim(z) else 0.
    def build(s):
        W_ = PIETRA('#cdbda8', '#a8978c', '#e2d6c4'); q = np.random.default_rng(3); s.put(land(np.linspace(-14, 14, 15), np.linspace(-12, 16, 15), lambda X, Z: 0 * X), mat('stone', '#a3978c', '#857a78', '#bcb0a2', p=(.55, .55, .016, 1., .35, 0, 0, 0), rim=0, black=-3), flags=2)
        s.put(join([wall((-8.8, -6.8), (8.8, -6.8), 6.2, .9, [(7.2, 10.4, 0, 3.3, 1.6)]), wall((8.8, -6.8), (8.8, 11), 5.2, .9, [(4, 5.4, 1.4, 3.2, .7), (8, 9.4, 1.4, 3.2, .7)]), wall((-8.8, 11), (-8.8, -6.8), 3.4, .9)]), W_); s.put(join([box(18.4, .30, 1.2, (0, 6.2, -6.8)), box(1.2, .30, 18, (8.8, 5.2, 2)), box(1.2, .24, 18, (-8.8, 3.4, 2))]), PIETRA('#ded2c0', '#b8aa9e', '#efe6d6', (3., 9.)))
        s.put(box(3.4, 3.6, .3, (0, 0, -9.6)), mat('flat', '#3a3350', '#241f38', rim=0)); H_ = mat('metal', '#5a5f6c', '#c8d0d8', '#8a93a0', '#23262e', p=(.3, .8, .3, 0, 0)); g = s.G; s.put(join([rope([(g[0], g[1] + .34, g[2] + .24), (g[0], g[1] + .36, g[2] + .40), (g[0], g[1] + .26, g[2] + .44), (g[0], g[1] + .24, g[2] + .34)], .014, 7), cyl(.05, .03, (g[0], g[1] + .34, g[2] + .26), 12, rot=RX(90))]), H_)
        BT = mat('wood', '#8a5f3c', '#6a4228', p=(.10, 0, .9, .004), rim=0); s.put(join([turned([(.30, 0), (.37, .25), (.39, .45), (.37, .68), (.31, .92), (.28, .92), (.28, .86), (0, .86)], (x, 0, z), 16) for x, z in ((-6.9, -5.1), (-6.0, -5.35), (-7.3, -4.2))] + [box(1.8, .08, .46, (5.9, .46, -5.5)), box(.10, .46, .40, (5.2, 0, -5.5)), box(.10, .46, .40, (6.6, 0, -5.5))]), BT); s.put(join([box(.62, .14, .46, (5.9 + .02 * i, .54 + .14 * i, -5.5), 4 * i) for i in range(5)]), mat('flat', '#e8e0d2', '#b8a8b4', fold=.5, rim=0))
        s.put(join([turned([(.62, 0), (.66, .06), (.66, .36), (.58, .40), (.54, .34), (0, .34)], s.C_, 20)]), W_); L_ = []; c = s.C_ + [0, .72, 0] # the bush: leaves on a ball
        for i in range(420): d = nz(q.normal(size=3) * [1, .8, 1]); r = .50 + .10 * np.sin(5 * d[0] + 3 * d[1]) * np.cos(4 * d[2]); L_.append(move(flat([(-.032, 0, 0), (0, .075, .012), (.032, 0, 0), (0, -.03, .006)], [(0, 1, 2, 3)]), tuple(c + d * r * [1, .80, 1]), q.uniform(0, 360), r=RX(q.uniform(-70, 20)) @ RZ(q.uniform(-60, 60))))
        s.put(join(L_), mat('flat', '#5f8a4a', '#2f5440', two=1, rim=0, line=.5)); s.put(rock(.46, 4, tuple(c - [0, .10, 0]), .8), mat('flat', '#2d5038', '#1c3830', rim=0)); s.put(join([rope([(-8.3, 3.2, z), (0, 2.75, z + .4), (8.3, 3.5, z)], .010, 6) for z in (6.4,)]), mat('flat', '#5a4a40', rim=0))
        t0 = tower(); s.put(move(t0, (46, -30, -190)), [mat('flat', '#f0d8c4', '#b48aa0', rim=0, line=.8), mat('flat', '#6a6a94', '#3c3a66', rim=0), mat('flat', '#e8c8a8', rim=0)], flags=2) if False else None; s.sc_ = None
    def prepare(s, sc=None):
        from .cast import cast
        cast('sam')
    def anim(s, C):
        t = C.tt; pg = C.pg
        for i in range(6): # the white cloths, one of them a coat of arms with wings
            x = -6.6 + 2.35 * i; z = 6.4 + .4 * (1 - abs(x) / 8.3); y = 2.75 + .45 * (abs(x) / 8.3) ** 1.3; w = .9 + .3 * np.sin(i * 2.); h = 1.1 + .35 * np.sin(i * 3.3); u, v = np.meshgrid(np.linspace(0, 1, 9), np.linspace(0, 1, 9)); P_ = np.stack([x + w * u, y - h * v, z + .16 * v * np.sin(t * 1.5 + 3 * u + i) + .05 * np.sin(9 * u + 2 * v)], -1).reshape(-1, 3); T_ = [(r * 9 + c, r * 9 + c + 1, r * 9 + c + 10, r * 9 + c + 9) for r in range(8) for c in range(8)]; pg.draw(flat(P_, T_), mat('flat', '#f3eee4', '#b9aec4', two=1, rim=0, fold=.4))
def pelle(us, vs, F, flip=False, g=0):
    """any surface: F(u, v) -> (x, y, z)"""
    m = land(us, vs, lambda U, V: 0 * U, g); U, V = np.meshgrid(np.asarray(us, float), np.asarray(vs, float), indexing='ij'); P_ = np.stack(np.broadcast_arrays(*F(U, V)), -1).reshape(-1, 3); T_ = np.asarray(m.T); return Mesh(P_, T_[:, ::-1] if flip else T_)
def sgombra(C, G, clear=1.3, off=.42): # nobody between the lens and what it looks at, nobody on the lens
    e = np.asarray(C.pg.eye, float); L = np.asarray(C.at, float) - e; n = np.linalg.norm(L); H_ = G + [0, 1.2, 0] - e; u = (H_ @ L) / n; o = np.linalg.norm(H_ - u[:, None] * L / n, axis=1); return (np.linalg.norm(G - e, axis=1) > clear) & ~((u > 0) & (u < n - .3) & (o < off + .10 * u / n))
HEL = [f'helios-{a}' for a in ('31m', '32f', '33m', '34f', '36m', '37f', '38m', '39f', '40m', '41f')]
# ================================================================ 110 · the red gorge, and at the end of it two worlds badly sewn
class Gola(Luogo):
    """people come from +z and go to -z; the seam is at z = S. via(): when they start to pass; chiusa(t): the seam is rock again; ali: {role: t -> (how open, flap)}"""
    suolo, sala, hmax, viso, S = 'sabbia', 'aperto', 20, .44, -15.4; colsole = (1.30, .94, .66); sole = (.10, .42, .90)
    sty = dict(line=1.75, hb=.40, hbk=.66, tb=-.14, fw=.40, dot=.32, dotpx=6.5, shade=(.46, .32, .56), mid=(.94, .72, .66), light=(1.12, 1., .86), rim='#ffd09a', rimdir=(.4, .4, .8), rimthr=.66, fog0=22, fog1=300, fog='#e8a488', fogmax=.66, vig=.24, sat=1.07, con=1.07); cielo = dict(zenith='#4a78b8', horizon='#ffcf9a', ground='#b5583c', clouds=.30, clight='#ffe2c0', cshade='#b08aa0', cline=.5, haze=.6, hazedir=(.1, 1), hazew=.9, hazecol='#ffb070', sunsize=.030, suncol='#fff0c8')
    def __init__(s): super().__init__(); s.fill = .74; s.via = None; s.chiusa = lambda t: False; s.ali = {}; s.gente = lambda t: True; s.room = lambda p: abs(p[0]) < s.w(p[2]) - .4 and p[2] > s.S + .5
    def w(s, z): z = np.asarray(z, float); return 4.7 + .7 * np.sin(.31 * z + .6) + .35 * np.sin(.83 * z) + 3.2 * st_((z - 9) / 16) - 2.9 * st_((-7.5 - z) / 7)
    def floor(s, x, z): X, Z = np.asarray(x, float), np.asarray(z, float); y = .045 * np.sin(1.1 * X + .5) * np.cos(.8 * Z) + .03 * np.sin(2.3 * Z + X); return y if np.ndim(x) or np.ndim(z) else float(y)
    def build(s):
        q = np.random.default_rng(7); f = s.floor; n_ = lambda z, y, k=0.: .34 * np.sin(.9 * z + 1.1 * np.sin(.7 * y + k)) * np.cos(.42 * y + k) + .20 * np.sin(2.1 * z + .8 * y + 2 * k) + .13 * np.sign(np.sin(2.3 * y + .4 * np.sin(.5 * z))) + .10 * y + .8 * st_((y - 6) / 5) - .9 * st_((y - 13) / 3)
        s.put(land(np.linspace(-13, 13, 53), np.linspace(s.S, 46, 124), f), SABB(), flags=2); ys = np.r_[np.linspace(-.3, 9, 32), np.linspace(9.6, 27, 24)]; zs = np.linspace(s.S, 48, 128)
        for sg in (1, -1): s.put(pelle(zs, ys, lambda Z, Y, sg=sg: (sg * (s.w(Z) + n_(Z, Y, sg)), Y, Z), flip=sg < 0), ROSSA(), flags=2)
        s.put(join([rock(q.uniform(.12, .55), i, (sg * (float(s.w(z)) - q.uniform(.0, .7)), -.05, z), .75) for i, (z, sg) in enumerate(zip(q.uniform(s.S + 2, 34, 60), q.choice([-1, 1], 60)))] + [rock(q.uniform(.03, .10), 80 + i, (q.uniform(-4, 4), -.01, z), .7) for i, z in enumerate(q.uniform(-12, 20, 50))]), ROSSA())
        # the other side: snow, blue rock, somebody else's noon
        N_ = mat('rock', '#7f8fb4', '#5b6890', '#b4c4e0', '#20243c', scale=.45, rim=0, black=-3); zb = np.linspace(-62, s.S, 60); s.oltre = [(land(np.linspace(-9, 9, 30), zb, lambda X, Z: .10 * np.sin(1.3 * X) * np.cos(.6 * Z) + .012 * (s.S - Z)), mat('flat', '#eef3fa', '#b4c4e4', rim=0, line=.6))] + [(pelle(zb, ys, lambda Z, Y, sg=sg: (sg * (1.75 + .10 * (s.S - Z) + n_(Z, Y, 3 + sg)), Y, Z), flip=sg < 0), N_) for sg in (1, -1)] + [(join([peak(9, 15, 2, (-5, -1, -74)), peak(11, 19, 5, (7, -1, -84))]), mat('flat', '#c4d2ea', '#8d9fc4', rim=0))]
        s.tappo = pelle(np.linspace(-3.2, 3.2, 30), ys, lambda X, Y: (X, Y, s.S + .25 + .7 * n_(X * 1.7, Y, 5) - .10 * Y - .5 * (np.abs(X) / 3) ** 2), flip=True); s.cuc = [(-1.62 + .11 * np.sin(5 * y), y, s.S + .16) for y in np.linspace(.2, 7, 24)]
    def prepare(s, sc=None):
        q = np.random.default_rng(12); n = 56; k = dict(n=12, cells=(.022, .05)); P_ = folla(n, -3.4, 3.9, 5.2, 16.5, 9, .74); P_ = P_[np.argsort(P_[:, 1] + 1.2 * q.random(n))]; s.P0 = P_; s.cf = Crowd(HEL, do=['attesa', 'fermo', 'giunte', 'guarda', 'freddo'], **{**k, 'n': 8}).place(np.c_[P_[:, 0], s.floor(P_[:, 0], P_[:, 1]), P_[:, 1]], 180 + q.normal(0, 14, n), seed=5); s.cw = Crowd(HEL, gait='cammina', **k).place(np.c_[P_[:, 0], 0 * P_[:, 0], P_[:, 1]], 180, seed=5); s.PY = 180 + q.normal(0, 14, n)
        s.RT = []
        for x, z in P_: W = np.array([(x, z), (2.7 + .25 * np.sin(z * 9), min(z - 1.5, 3.4)), (3.0, -3.), (1.7, -9.5), (.35 + .3 * np.sin(z * 5), -14.), (.3 + .3 * np.sin(z * 5), -18.)]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(W, axis=0), axis=1))]; s.RT.append((W, L))
    PASSO, FILA = 1.6, .33 # metres a second; seconds between one and the next
    def ultimo(s): return s.via + s.FILA * (len(s.P0) - 1) + s.RT[-1][1][-1] / s.PASSO # when the last one is on the other side
    def passo(s, T):
        n = len(s.P0); X = np.zeros((n, 3)); yw = s.PY.copy(); go = np.zeros(n, bool); al = np.ones(n, bool)
        for i, (W, L) in enumerate(s.RT):
            u = max(0., (T - s.via - s.FILA * i) * s.PASSO) if s.via is not None else 0.; x, z = np.interp(u, L, W[:, 0]), np.interp(u, L, W[:, 1]); X[i] = (x, 0, z)
            if u > 0: a, b = max(0, u - .4), min(L[-1], u + .4); d = np.array([np.interp(b, L, W[:, 0]) - np.interp(a, L, W[:, 0]), np.interp(b, L, W[:, 1]) - np.interp(a, L, W[:, 1])]); yw[i] = np.degrees(np.arctan2(d[0], d[1])); go[i] = True; al[i] = u < L[-1] - .05
        X[:, 1] = s.floor(X[:, 0], X[:, 2]); return X, yw, go, al
    def anim(s, C):
        if not hasattr(s, 'cw'): s.prepare()
        t, T, pg = C.tt, C.t, C.pg
        ch = s.chiusa(T)
        if ch: pg.draw(s.tappo, ROSSA())
        else:
            [pg.draw(m, mt, flags=2) for m, mt in s.oltre]; k = s.tremolio(T) if hasattr(s, 'tremolio') else 1.
            for j, (x0, a) in enumerate(((-.9, .34), (.0, .30), (.9, .34))): z = np.linspace(-1.05, 1.05, 14); FX.curtain(C, np.stack([x0 + z * .62, 0 * z + .02, s.S + .10 + .05 * j + .09 * np.sin(3.1 * z + 2.3 * t + 2 * j)], 1), 6.4, FX.CURTAIN(t * 1.3 + 9 * j, '#7fd8c0', '#d8fff0', '#ffffff', a * k, .5), 11. * j)
            P_ = np.array(s.cuc) * [1, 1, 1]; P2 = P_ * [-1, 1, 1]; [FX.cards(C, Q + [0, 0, .02], .30, .10, FX.GLOW('#ffffff', '#8fe8d0', .75 * k, .7), seed=np.arange(len(Q)) + i) for i, Q in enumerate((P_, P2))]
        if s.gente(T) and not C.x.get('nocrowd'):
            X, yw, go, al = s.passo(T); k = sgombra(C, X) & al
            (k & ~go).any() and s.cf.draw(C, X=X, yaw=yw, near=9., rate=.10, keep=k & ~go); (k & go).any() and s.cw.draw(C, X=X, yaw=yw, near=9., keep=k & go); s.bestie(C, X, yw, go, al, T)
    def bestie(s, C, X, yw, go, al, T): # four goats, and the last cart
        from .cresta import bestia
        from . import town
        pg = C.pg; G_ = once('capra_', bestia); CO = (('#e2d8c6', '#9c8f86'), ('#8a6a52', '#54403a'), ('#d2c0a4', '#8a7a70'), ('#5c4a42', '#352a2c')); e = np.asarray(pg.eye, float)
        for j, i in enumerate((2, 3, 5, 6)):
            if not al[i]: continue
            y_ = np.radians(yw[i]); p = X[i] + np.array([np.cos(y_), 0, -np.sin(y_)]) * (.62 if j % 2 else -.62) - np.array([np.sin(y_), 0, np.cos(y_)]) * .45
            if np.linalg.norm(p - e) < 1.1: continue
            u = T * (8.2 if go[i] else 1.1) + j * 1.7; p[1] = s.floor(p[0], p[2]) + (.018 * abs(np.sin(u)) if go[i] else 0); Y = Y4(p, yw[i] + (3 * np.sin(u * .5) if go[i] else 14 * np.sin(j * 2.1)), RX(2.2 * np.sin(u)) if go[i] else None, s=.92 + .1 * np.sin(j * 3)); m = [mat('flat', *CO[j], rim=0, hatch=.6), mat('flat', '#3a2c28', rim=0)]; pg.draw(G_[0], m, xf=Y); pg.draw(G_[1], m, xf=Y @ Y4(G_[2], 9 * np.sin(u * .37 + j), RX(7 * np.sin(u * .9) + (0 if go[i] or j % 2 else 38))))
        i = len(X) - 1; W, L = s.RT[i]; u = ((T - s.via - s.FILA * i) * s.PASSO if s.via is not None else 0.) - 1.95 # it follows who pulls it
        if u < L[-1] - 1.4:
            z0 = W[0, 1]; f_ = lambda q: np.array([np.interp(q, L, W[:, 0]), np.interp(q, L, W[:, 1]) - min(0., max(q, -1.95))]); a, b = f_(max(u, -1.95) - .35), f_(max(u, -1.95) + .35); c = (a + b) / 2; d = b - a; Y = X4((c[0], s.floor(c[0], c[1]), c[1]), float(np.degrees(np.arctan2(d[0], d[1]))))
            if np.hypot(c[0] - e[0], c[1] - e[2]) > 2.: TIN = mat('metal', '#6f7680', '#d8dde2', '#a0a8b2', '#2b2f38', p=(.3, .7, .4, 0, 0)); pg.draw(once('carro_', town.cart), [WOODP, TIN], xf=Y); pg.draw(once('sacchi_', lambda: join([town.sack((.0, .74, -.55), .8, 0, 1), town.sack((-.3, .74, .0), .75, 0, 2), town.sack((.3, .74, -.05), .7, 0, 3)])), mat('flat', '#b39668', '#7a6248', fold=.5, rim=0), xf=Y); [pg.draw(once('ruota_', lambda: town.wheel(.56, 10, .075)), WOODP, xf=Y @ Y4((sg * .70, .56, -.1), 90, RZ(-np.degrees(max(u, -1.95) / .56)))) for sg in (1, -1)]
# ================================================================ 111 · the Vault: glass, as far as there is light
class Volta(Luogo):
    """an aisle towards -z; the bronze door is behind, at z = 6; behind every pane somebody who sleeps standing"""
    suolo, sala, hmax, viso, X_, DZ = 'pietra', 'grotta', 9, .34, 2.6, 2.4; colsole = (.34, .46, .66); sole = (.15, .92, .35)
    sty = dict(line=1.7, hb=.58, hbk=.84, tb=-.04, fw=.42, dot=.42, dotpx=6.5, shade=(.16, .24, .46), mid=(.46, .62, .86), light=(.98, 1., 1.02), rim='#8fd8ff', rimdir=(.2, .6, -.7), rimthr=.55, fog0=9, fog1=62, fog='#0d1a30', fogmax=.96, vig=.42, sat=1.05, con=1.10, grain=.05); cielo = dict(zenith='#060a16', horizon='#0d1a30', ground='#0a1020')
    def __init__(s): super().__init__(); s.fill = .34; s.room = lambda p: abs(p[0]) < s.X_ - .15 and p[2] < 5.7 and p[1] < 4.2; s.sveglio = None; s.lampade = []
    def floor(s, x, z): return np.zeros(np.broadcast(np.asarray(x), np.asarray(z)).shape) if np.ndim(x) or np.ndim(z) else 0.
    def build(s):
        W_ = PIETRA('#5a6478', '#475066', '#7c88a0', (1.2, 1.2)); s.zc = 3.4 - s.DZ * np.arange(26); X = s.X_; FE_ = mat('metal', '#5c6474', '#d0dae4', '#8c98a8', '#1b1f2a', p=(.3, .8, .3, 0, 0)); BR = mat('metal', '#7a5a34', '#f0cf90', '#b08a50', '#2a1c14', p=(.35, .8, .3, 0, 0))
        s.put(box(2 * X + 5, .2, 76, (0, -.2, -30)), W_); s.put(join([pelle(np.linspace(0, np.pi, 17), np.linspace(-68, 6, 50), lambda A, Z: (-(X + .25) * np.cos(A), 3.1 + 1.9 * np.sin(A), Z))]), W_); s.put(join([box(.62, 3.3, .62, (sg * (X + .18), 0, z + s.DZ / 2)) for sg in (1, -1) for z in s.zc] + [box(.7, .34, 76, (sg * (X + .18), 2.9, -30)) for sg in (1, -1)] + [box(.5, .22, 76, (sg * (X + .05), 0, -30)) for sg in (1, -1)]), W_)
        s.put(join([box(.06, 2.75, .05, (sg * (X - .02), .2, z + d)) for sg in (1, -1) for z in s.zc for d in (-.86, .86)] + [box(.06, .06, 1.76, (sg * (X - .02), y, z)) for sg in (1, -1) for z in s.zc for y in (.2, 2.86)]), FE_); s.put(join([box(.10, 3.0, 1.9, (sg * (X + 1.25), .1, z)) for sg in (1, -1) for z in s.zc]), mat('flat', '#101a30', '#070b16', rim=0))
        s.put(box(2 * X + 1, 5, .3, (0, 0, 6.2)), W_); s.put(join([turned([(1.25, 0), (1.32, .05), (1.32, .16), (1.18, .20), (0, .22)], (0, 1.55, 6.0), 40, rot=RX(-90))] + [box(.10, 2.3, .06, (x, .4, 5.78)) for x in (-.6, 0, .6)] + [turned([(.05, 0), (.05, .03), (0, .05)], (1.05 * np.cos(a), 1.55 + 1.05 * np.sin(a), 5.80), 10, rot=RX(-90)) for a in np.arange(12) * np.pi / 6]), BR); s.luce_ = box(.5, .03, .05, (0, 0, 0)); q = np.random.default_rng(6)
        s.ly = np.array([(sg * (X + .55), 3.02, z) for sg in (1, -1) for z in s.zc]); s.on = q.random(len(s.ly)) > .12
    def prepare(s, sc=None):
        q = np.random.default_rng(8); nm = ['helios-34f', 'vrasna-41m', 'doomstadt-29f', 'helios-52m', 'vrasna-37f', 'doomstadt-45m', 'helios-26f', 'arena-3']; P_ = np.array([(sg * (s.X_ + .62), .12, z) for sg in (1, -1) for z in s.zc]); s.dor = Crowd(nm, do=['dorme_in_piedi' if False else 'fermo'], n=4, cells=(.018, .05)).place(P_, np.where(P_[:, 0] > 0, 270, 90), kind=np.r_[np.arange(26) % 8, (np.arange(26) * 3 + 2) % 8], seed=2)
    @property
    def luci(s): return lambda C: list(s.lampade) + [(tuple(p + [-.35 * np.sign(p[0]), -.12, 0]), C.x.get('lampade', '#8fd0ff'), 3.4) for p in s.ly[np.argsort(np.linalg.norm(s.ly - np.asarray(C.at, float), axis=1))[:7 - len(s.lampade)]]]
    def anim(s, C):
        if not hasattr(s, 'dor'): s.prepare()
        t = C.tt; e = np.asarray(C.pg.eye, float); keep = np.ones(len(s.dor.X), bool)
        if s.sveglio is not None: keep[s.sveglio] = False
        for i in getattr(s, 'vuote', ()): keep[i] = False
        s.dor.draw(C, near=7., rate=.05, keep=keep); [C.pg.draw(s.luce_, mat('light', '#bfe8ff', glow=1.3, line=0), xf=X4(p, 90)) for p, o in zip(s.ly, s.on) if o]; FX.cards(C, s.ly[s.on] + [0, -.05, 0], 1.1, .9, FX.GLOW('#bfe8ff', '#3f8fd0', .20, .8))
        z = s.zc; n = len(z)
        for sg in (1, -1): # breath on the glass, higher or lower with the breath
            u = .5 + .5 * np.sin(t * 1.1 + np.arange(n) * 1.9 + sg); P_ = np.stack([np.full(n, sg * (s.X_ - .01)), 1.62 + .02 * np.sin(np.arange(n)), z], 1); FX.cards(C, P_, .34 + .10 * u, .24 + .08 * u, FX.SMOKE(t * .05, '#dff2ff', '#a8c8e8', '#6f94c0', a=.42, ink=0, soft=1.), seed=np.arange(n) * 1.3 + 40 * sg)
        if s.sveglio is not None: i = s.sveglio; sg = 1 if i < n else -1; u = .5 + .5 * np.sin(t * .9); FX.cards(C, np.array([[sg * (s.X_ - .02), 1.50, z[i % n]], [sg * (s.X_ - .02), 1.12, z[i % n] + .16], [sg * (s.X_ - .02), 1.80, z[i % n] - .14]]), .66 + .06 * u, .56 + .05 * u, FX.SMOKE(t * .04, '#dff2ff', '#a8c8e8', '#6f94c0', a=.46 * C.x.get('nebbia', 1.), ink=0, soft=1.), seed=np.arange(3) * 2.1) # this one breathes harder
        q = np.random.default_rng(5); FX.cards(C, np.c_[q.uniform(-2, 2, 40), q.uniform(.2, 3.4, 40), q.uniform(-26, 5, 40)] + np.stack([.2 * np.sin(t * .3 + np.arange(40)), .15 * np.sin(t * .2 + np.arange(40) * 2), 0 * np.arange(40)], 1), .014, .014, FX.GLOW('#dff4ff', '#8fc8f0', .5, .8))
