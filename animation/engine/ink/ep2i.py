"""episodio 2, parte 6: the castle courtyard at night and the sky that comes down on it; the iron bridge over the white"""
from .film import *; from .regista import *; from .ep2e import Luogo
from . import fx as FX
from .fx import st_
from .build import join, box, cyl, turned, rope, prism, flat, move, X4, Y4, rock

def bianco(C, y, x=(-120, 120), z=(-120, 120), n=420, seed=5):
    """the white, seen from below: a sheet at height y and the fume that hangs from it"""
    C.pg.draw(once(f'bianco_{x}_{z}', lambda: flat(np.array([[x[0], 0, z[0]], [x[1], 0, z[0]], [x[1], 0, z[1]], [x[0], 0, z[1]]], float), [(0, 1, 2, 3)])), mat('light', '#eef2ff', glow=.35, line=0), xf=X4((0, y, 0)), flags=2)
    q = np.random.default_rng(seed); t = C.tt; P_ = np.stack([q.uniform(x[0], x[1], n) * .7 + .4 * np.sin(.4 * t + np.arange(n)), y - q.uniform(.1, .9, n), q.uniform(z[0], z[1], n) * .7], 1)
    FX.cards(C, P_, 4.2, 1.5, FX.SMOKE(t * .25, '#ffffff', '#dfe4f6', '#aab4d8', a=.55, e=.3, ink=0.), seed=np.arange(n) * 1.3)

class Corte(Luogo):
    """the inner court of the castle (y 0), walls 6 high at x = +-13 and z = -15, 17; the gate to the Sutures at x = +13. s.taglio(t) 0..1: the white line opens over the roofs; s.cima(t): the tall towers still have their tops; s.cielo_y(t): height of the fallen sky, or None"""
    suolo, sala, hmax, viso = 'pietra', 'aperto', 30, .55; colsole = (.66, .74, 1.10); sole = (-.5, .72, .28)
    sty = dict(line=1.8, hb=.06, hbk=.08, tb=-.14, fw=.40, dot=.26, dotpx=6.5, shade=(.50, .52, .80), mid=(.76, .78, .98), light=(1.06, 1.02, 1.0), rim='#c8d4ff', rimdir=(-.4, .5, .6), rimthr=.62, fog0=40, fog1=300, fog='#3a3c68', fogmax=.6, vig=.34, sat=1.06, con=1.08, grain=.04)
    cielo = dict(zenith='#0e1438', horizon='#3a3c70', ground='#221e38', clouds=.22, clight='#8a8ab8', cshade='#2a2a52', haze=.4, hazedir=(.0, -1.), hazew=.8, hazecol='#5a5890')
    def __init__(s): super().__init__(); s.fill = .80; s.room = None; s.taglio = lambda t: 0.; s.cima = lambda t: True; s.cielo_y = lambda t: None
    def floor(s, x, z): return np.zeros(np.broadcast(np.asarray(x), np.asarray(z)).shape) if np.ndim(x) or np.ndim(z) else 0.
    def build(s):
        q = np.random.default_rng(61); ST = lambda a, b: mat('stone', a, b, '#c4c4cc', p=(.9, .5, .012, .8, .25, 0, 0, 0), rim=0)
        s.put(box(34, .3, 40, (0, -.3, 1)), ST('#6e6a7c', '#565266'), flags=2)
        W = ST('#8a8698', '#6a667a')
        s.put(join([box(26, 6, 1.0, (0, 0, -15.5)), box(26, 6, 1.0, (0, 0, 17.5)), box(1.0, 6, 34, (-13.5, 0, 1)), box(1.0, 6, 14, (13.5, 0, -9)), box(1.0, 6, 16, (13.5, 0, 10)), box(1.0, 1.8, 4, (13.5, 4.2, 0))]), W)
        s.put(join([box(.7, .55, 1.15, (sg * 13.5, 6, z)) for sg in (1, -1) for z in np.arange(-14, 17, 2.3)] + [box(.7, .55, 1.15, (x, 6, z), 90) for z in (-15.5, 17.5) for x in np.arange(-12, 13, 2.3)]), W)
        s.put(join([box(.95, 1.5, .1, (x, 2.2 + 1.9 * j, z)) for z in (-14.98, 16.98) for j in (0, 1) for x in np.arange(-10, 11, 4.0)] + [box(.1, 1.5, .95, (-12.98, 2.2 + 1.9 * j, z)) for j in (0, 1) for z in np.arange(-11, 15, 4.2)]), mat('light', '#e8a850', glow=.5))
        s.put(join([box(1.9, 3.0, .14, (x, 0, -14.95)) for x in (-3.6, 3.6)]), mat('wood', '#4a3426', '#2e2018', p=(.12, 0, .9, .004), rim=0))
        # the towers: what stays, and what the white takes
        RF = mat('stone', '#4a4a6a', '#343450', '#5c5c80', p=(.7, .5, .04), rim=.3); s.TOR = [(-13.5, -15.5, 2.4, 11.), (13.5, -15.5, 2.4, 10.), (-5.0, -20.5, 3.0, 14.), (6.0, -21.5, 2.6, 16.)]
        s.put(join([cyl(r, h * .72, (x, 0, z), 18) for x, z, r, h in s.TOR]), W)
        s.CIME = [(once(f'cima_c{i}', lambda x=x, z=z, r=r, h=h: cyl(r * .98, h * .28, (x, h * .72, z), 18)), once(f'cima_t{i}', lambda x=x, z=z, r=r, h=h: turned([(r * 1.25, h), (.05, h + r * 2.0)], (x, 0, z), 18)), once(f'cima_f{i}', lambda x=x, z=z, r=r, h=h: join([box(.45, .7, .12, (x, h - 1.3, z + r * .98)), box(.45, .7, .12, (x + r * .98, h - 1.3, z), 90)]))) for i, (x, z, r, h) in enumerate(s.TOR)]
        s.W_, s.RF_ = W, RF
        s.LA = [(x, 2.6, z) for x, z in ((-12.7, -6), (-12.7, 6), (12.7, -6), (12.7, 6), (-7, -14.6), (7, -14.6), (-7, 16.6), (7, 16.6))]
        s.put(join([box(.22, .34, .22, p) for p in s.LA]), mat('light', '#ffc870', glow=1.0, line=0))
        s.put(join([box(1.1, .8, .8, (x, 0, z), a) for x, z, a in ((-10.5, -10, 12), (-9.3, -10.6, -20), (10.8, 12, 8), (-11, 13, 30))] + [cyl(.45, 1.0, (x, 0, z), 12) for x, z in ((10.2, -11.5), (11.2, -10.6), (-11.4, -3))]), mat('wood', '#6a5040', '#46342a', p=(.12, 0, .9, .004), rim=.2))
    def anim(s, C):
        t = C.t; y = s.cielo_y(t)
        for i, (c, k, f) in enumerate(s.CIME):
            if s.cima(t): C.pg.draw(c, s.W_); C.pg.draw(k, s.RF_); C.pg.draw(f, mat('light', '#e8a850', glow=.5))
        FX.cards(C, np.array(s.LA, float) + [0, .18, 0], 1.0, 1.0, FX.GLOW('#ffd890', '#ff8a30', .34, .5))
        u = float(s.taglio(t))
        if u > .001: # a white line above the castle, that opens like a cut
            L = 46 * min(1, u * 2.2); H = .12 + 5.5 * max(0, u - .35) ** 1.5; P_ = np.array([[-L, -H * .1, 0], [0, -H, 0], [L, -H * .1, 0], [0, H, 0]], float)
            C.pg.draw(flat(P_, [(0, 1, 2, 3)]), mat('light', '#ffffff', glow=1.0, line=0), xf=X4((0, 23, -34)), flags=2); FX.cards(C, np.stack([np.linspace(-L, L, 9), np.full(9, 23.), np.full(9, -33.5)], 1), 9., 1.6 + H, FX.GLOW('#ffffff', '#b8c8ff', .55, .8))
        if y is not None: bianco(C, float(y))

class Ponte(Luogo):
    """the iron bridge: the deck (y 0, 2.4 wide) runs along z from -16 to 16, over the white; the far bank starts at z = 16, the near one ends at -16. s.giu(t): metres the deck has gone down; s.storto(t) degrees it leans; s.fili(t)"""
    suolo, sala, hmax, viso = 'legno', 'aperto', 20, .55; colsole = (.78, .84, 1.12); sole = (.62, .66, -.12)
    sty = dict(line=1.8, hb=.36, hbk=.66, tb=-.14, fw=.40, dot=.24, dotpx=6.5, shade=(.36, .40, .62), mid=(.74, .78, .96), light=(1.06, 1.04, 1.02), rim='#e8f0ff', rimdir=(-.5, .4, .5), rimthr=.62, fog0=24, fog1=130, fog='#c8d0e8', fogmax=.9, vig=.30, sat=1.0, con=1.06, grain=.04)
    cielo = dict(zenith='#1c2450', horizon='#c8d0e8', ground='#e8ecf8', clouds=.5, clight='#ffffff', cshade='#8890b8', haze=.8, hazedir=(.0, 1.), hazew=1., hazecol='#eef0ff')
    def __init__(s): super().__init__(); s.fill = .84; s.room = None; s.giu = lambda t: 0.; s.storto = lambda t: 0.; s.trema = lambda t: 1.
    def floor(s, x, z): return np.zeros(np.broadcast(np.asarray(x), np.asarray(z)).shape) if np.ndim(x) or np.ndim(z) else 0.
    def build(s):
        IR = lambda: None
        s.PI = join([box(2.4, .16, .46, (0, -.16, z)) for z in np.arange(-15.75, 16, .5)])
        s.TR = join([box(.22, .42, 32, (sg * 1.18, -.60, 0)) for sg in (1, -1)] + [rope([(sg * 1.18, -.5, z), (sg * 1.18, -1.9, z + 2), (sg * 1.18, -.5, z + 4)], .07, 6) for sg in (1, -1) for z in np.arange(-16, 16, 4.0)] + [rope([(-1.18, -1.9, z + 2), (1.18, -1.9, z + 2)], .07, 6) for z in np.arange(-16, 16, 4.0)])
        s.RI = join([rope([(sg * 1.16, 1.02, -16), (sg * 1.16, 1.02, 16)], .035, 8) for sg in (1, -1)] + [rope([(sg * 1.16, .55, -16), (sg * 1.16, .55, 16)], .022, 6) for sg in (1, -1)] + [cyl(.028, 1.04, (sg * 1.16, 0, z), 6) for sg in (1, -1) for z in np.arange(-16, 16.1, 1.6)])
        s.BU = join([cyl(.045, .05, (sg * 1.18, -.22, z), 6) for sg in (1, -1) for z in np.arange(-15.5, 16, 1.0)])
        RO = mat('stone', '#8a8494', '#6a6478', '#a8a2b0', p=(.5, .5, .03, .6, .3, 0, 0, 0), rim=.3)
        for sg in (1, -1):
            s.put(box(16, 1.0, 14, (0, -1.0, sg * 23.0)), RO, flags=2); s.put(join([rock(1.6 + .25 * (i % 3), 80 + i, (x, -3.6, sg * (17.6 + .8 * (i % 2))), (1.3, 1.3, .8), k=.5, cut=8) for i, x in enumerate(np.arange(-7, 8, 2.8))]), RO)
        s.put(join([cyl(.34, 14, (sg * 1.5, -13.6, 0), 10) for sg in (1, -1)]), mat('metal', '#3a3e48', '#a8b0bc', '#646a76', '#16181f', p=(.35, .8, .35, 0, 0)))
    def x_n(s, t): return {}
    def anim(s, C):
        t = C.t; d = float(s.giu(t)); a = float(s.storto(t)); tr = float(s.trema(t))
        j = .006 * tr * np.sin(C.tt * 31); X = X4((0, -d + j, 0), 0, RZ(a)); pg = C.pg
        IRON = mat('metal', '#4a4e58', '#b8c0cc', '#747a86', '#1c1e26', p=(.35, .8, .35, 0, 0), rim=.4)
        pg.draw(s.PI, mat('wood', '#7a5a42', '#523a2a', p=(.12, 0, .9, .004), rim=.3), xf=X); pg.draw(s.TR, IRON, xf=X); pg.draw(s.RI, IRON, xf=X); pg.draw(s.BU, mat('metal', '#8a7a5a', '#f0e0b0', '#b0a070', '#3a3020', p=(.3, .9, .4, 0, 0)), xf=X)
        q = np.random.default_rng(8); n = 150; P_ = np.stack([q.uniform(-30, 30, n) + 1.2 * np.sin(.15 * C.tt + np.arange(n)), q.uniform(-11, -5.5, n), q.uniform(-34, 34, n)], 1); FX.cards(C, P_, 7.0, 2.6, FX.SMOKE(C.tt * .1, '#ffffff', '#e0e6f8', '#b8c0dc', a=.75, e=.3, ink=0.), seed=np.arange(n) * 1.7)

class Aula(Luogo):
    """a memory: a classroom at morning, desks in two rows facing -z, the blackboard, a chessboard on the teacher's desk"""
    suolo, sala, hmax, viso = 'legno', 'stanza', 6, .62; colsole = (1.30, 1.08, .74); sole = (.7, .5, -.3)
    sty = dict(line=1.6, hb=.20, hbk=.40, tb=-.14, fw=.40, dot=.22, dotpx=6.5, shade=(.66, .48, .50), mid=(.98, .84, .70), light=(1.16, 1.06, .90), rim='#ffe8b0', rimdir=(.6, .4, .3), rimthr=.60, fog0=20, fog1=90, fog='#f8e0b0', fogmax=.5, vig=.62, sat=.86, con=1.0, grain=.07)
    cielo = dict(zenith='#8ab0e0', horizon='#ffe8c0', ground='#c0a880', clouds=.2, clight='#ffffff', cshade='#c0a8a0')
    def __init__(s): super().__init__(); s.fill = .95; s.room = None; s.BANCHI = [(x, z) for z in (-1.4, .1, 1.6) for x in (-2.2, -.7, .8, 2.3)]
    def floor(s, x, z): return np.zeros(np.broadcast(np.asarray(x), np.asarray(z)).shape) if np.ndim(x) or np.ndim(z) else 0.
    def build(s):
        WD = mat('wood', '#9a7450', '#6e4e34', p=(.12, 0, .9, .004), rim=.3); WL = mat('sand', '#e8d8b0', '#d0bc92', '#b8a478', p=(.03, 1.4, .2, .3), rim=0)
        s.put(box(10, .3, 11, (0, -.3, 0)), WD, flags=2); s.put(join([box(10, 4, .3, (0, 0, -4.6)), box(.3, 4, 11, (-4.8, 0, 0))]), WL); s.put(join([box(.3, 1.0, 11, (4.8, 0, 0))] + [box(.3, 3.0, .7, (4.8, 1.0, z)) for z in (-4.2, -1.4, 1.4, 4.2)] + [box(.3, .4, 11, (4.8, 3.6, 0))]), WL)
        s.put(box(4.6, 1.5, .06, (-.4, 1.1, -4.42)), mat('flat', '#2e4a3a', '#1e3228', rim=0)); s.put(join([box(4.8, .08, .10, (-.4, y, -4.40)) for y in (1.02, 2.60)]), WD)
        s.put(join([box(1.5, .06, .7, (1.9, .78, -3.2))] + [box(.08, .78, .08, (1.9 + a * .66, 0, -3.2 + b * .28)) for a in (-1, 1) for b in (-1, 1)]), WD)
        SQ = lambda k: join([box(.055, .012, .055, (1.9 - .1925 + .055 * i, .84, -3.2 - .1925 + .055 * j)) for i in range(8) for j in range(8) if (i + j) % 2 == k])
        s.put(SQ(0), mat('flat', '#f0e4c8', '#c8bc9c', rim=0)); s.put(SQ(1), mat('flat', '#3a2a24', '#241a18', rim=0)); q = np.random.default_rng(2)
        s.put(join([turned([(.022, 0), (.012, .03), (.008, .06), (.016, .075), (0, .09)], (1.9 - .1925 + .055 * i, .852, -3.2 - .1925 + .055 * j), 8) for i, j in ((0, 0), (1, 1), (3, 1), (4, 0), (6, 1), (2, 3))]), mat('flat', '#f4ecd8', '#c0b498'))
        s.put(join([turned([(.022, 0), (.012, .03), (.008, .06), (.016, .075), (0, .09)], (1.9 - .1925 + .055 * i, .852, -3.2 - .1925 + .055 * j), 8) for i, j in ((7, 7), (6, 6), (4, 6), (3, 4), (1, 6))]), mat('flat', '#2a2024', '#141014'))
        s.put(join([p for x, z in s.BANCHI for p in [box(.9, .05, .5, (x, .66, z - .42))] + [box(.05, .66, .05, (x + a * .4, 0, z - .42 + b * .2)) for a in (-1, 1) for b in (-1, 1)] + [box(.42, .04, .40, (x, .44, z + .08)), box(.42, .42, .04, (x, .48, z + .30))] + [box(.04, .44, .04, (x + a * .18, 0, z + .08 + b * .17)) for a in (-1, 1) for b in (-1, 1)]]), WD)
    def anim(s, C):
        FX.cards(C, np.array([[4.4, 2.3, z] for z in (-2.8, 0, 2.8)], float), 3.4, 3.4, FX.GLOW('#fff0c8', '#ffd080', .42, .6))
