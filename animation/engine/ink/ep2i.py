"""episodio 2, parte 6: the castle courtyard at night and the sky that comes down on it; the iron bridge over the white"""
from .film import *; from .regista import *; from .ep2e import Luogo
from . import fx as FX
from .fx import st_
from .build import join, box, cyl, turned, rope, prism, flat, move, X4, Y4, rock

from .luoghi import Torre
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

def anello(C, c, R, u=1., n=64, col=('#ffd880', '#ff7a18'), tilt=0., yaw=0., w=.13, seed=0, mosso=.0):
    """a ring of sparks drawn in the air: c centre, R radius, u how much of it is drawn; mosso: how much the hand that drew it shook"""
    if u <= 0: return
    a = np.linspace(0, 2 * np.pi * min(1., u), max(3, int(n * min(1., u)))) + 1.57
    q = np.random.default_rng(seed); r = R * (1 + mosso * (.09 * np.sin(3 * a + seed) + .05 * np.sin(7 * a + 2 * seed))) ; P_ = np.stack([np.cos(a) * r, np.sin(a) * r, 0 * a], 1)
    ct, st_t = np.cos(np.radians(yaw)), np.sin(np.radians(yaw)); P_ = np.stack([P_[:, 0] * ct, P_[:, 1], -P_[:, 0] * st_t], 1) + np.asarray(c, float)
    j = .018 * np.stack([np.sin(C.tt * 37 + 5 * a), np.cos(C.tt * 41 + 3 * a), 0 * a], 1)
    FX.cards(C, P_ + j, w, w, FX.GLOW(col[0], col[1], .95, .5))
    FX.cards(C, P_[::4] - j[::4] * 3, w * 2.6, w * 2.6, FX.GLOW(col[1], col[1], .30, .6))

class Serratura(Luogo):
    """the small lock, seen by somebody one centimetre tall: a bronze wall, a keyhole like a doorway at x = 0, the ledge she walks on"""
    suolo, sala, hmax, viso = 'pietra', 'grotta', 8, .5; colsole = (.80, .84, 1.0); sole = (-.5, .6, -.5)
    sty = dict(line=1.8, hb=.34, hbk=.6, tb=-.1, fw=.4, dot=.30, dotpx=6.5, shade=(.36, .34, .56), mid=(.74, .72, .86), light=(1.10, 1.02, .94), rim='#8fd8ff', rimdir=(.6, .5, -.4), rimthr=.58, fog0=20, fog1=80, fog='#101624', fogmax=.6, vig=.5, sat=1.0, con=1.08, grain=.05)
    cielo = dict(zenith='#04060c', horizon='#101624', ground='#080a10', clouds=0., clight='#000000', cshade='#000000')
    def __init__(s): super().__init__(); s.fill = .55; s.room = None
    def floor(s, x, z): return np.zeros(np.broadcast(np.asarray(x), np.asarray(z)).shape) if np.ndim(x) or np.ndim(z) else 0.
    def build(s):
        BR = mat('metal', '#8a6030', '#ffdc98', '#b4864a', '#321c08', p=(.3, .8, .25, 0, 0), rim=.4); q = np.random.default_rng(31)
        s.put(box(14, .5, 4.0, (0, -.5, .4)), BR, flags=2)
        arc = lambda y0, r: [(r * np.cos(a), y0 + r * np.sin(a)) for a in np.linspace(-.9, np.pi + .9, 30)]
        P_ = arc(2.5, 1.05) + [(-.45, 1.75), (-.75, 0.), (.75, 0.), (.45, 1.75)]
        s.put(join([box(5.0, 8, .6, (-3.55, 0, -1.2)), box(5.0, 8, .6, (3.55, 0, -1.2)), box(2.1, 4.6, .6, (0, 3.45, -1.2))]), BR)
        s.put(join([rope([(x, y, -.86) for x, y in P_ + P_[:1]], .13, 8)] + [turned([(0, 0), (.20, .02), (.14, .13), (0, .17)], (x, y, -.90), 16, rot=RX(90)) for x in (-2.6, 2.6) for y in (.7, 3.0, 5.3)] + [rope([(x, .2 + i * .9, -.89), (x + .9 * np.sign(x), .2 + i * .9, -.89)], .018, 5) for x in (-2.2, 2.2) for i in range(6)]), BR)
        s.put(box(2.6, 4.5, .1, (0, 0, -1.8)), mat('flat', '#05060a', '#020204', rim=0, line=0))
    def anim(s, C): FX.cards(C, np.array([[0, 1.3, -1.5]]), 1.6, 3.0, FX.GLOW('#8fd8ff', '#2a5a9a', .30, .7))

class Camera(Luogo):
    """a room with a tall window on the +x side. which = 'chirurgo' (white tiles, a steel table with the knives in a row, at z = -.4) or 'torre' (pale stone, a great blackboard on the -z wall)"""
    suolo, sala, hmax, viso = 'marmo', 'stanza', 8, .5
    def __init__(s, which='torre'):
        super().__init__(); s.which = which; ch = which == 'chirurgo'; s.fill = .52 if ch else .72; s.room = None; s.colsole = (.62, .70, .92) if ch else (1.18, 1.06, .88); s.sole = (.66, .6, .42)
        s.sty = dict(line=1.7, hb=.20, hbk=.38, tb=-.14, fw=.40, dot=.24, dotpx=6.5, shade=(.36, .38, .60) if ch else (.58, .50, .66), mid=(.70, .74, .90) if ch else (.96, .88, .88), light=(.98, 1.0, 1.02) if ch else (1.10, 1.04, .96), rim='#dfeaff', rimdir=(.6, .5, -.4), rimthr=.60, fog0=26, fog1=120, fog='#3a4658' if ch else '#e0d4c0', fogmax=.4, vig=.34, sat=1.0, con=1.06, grain=.05)
        s.cielo = dict(zenith='#2a3458', horizon='#e8a878', ground='#40405a', clouds=.3, clight='#ffd8b0', cshade='#605878') if ch else dict(zenith='#6aa0e0', horizon='#fff0d0', ground='#b0a890', clouds=.35, clight='#ffffff', cshade='#b0a8b8')
    def floor(s, x, z): return np.zeros(np.broadcast(np.asarray(x), np.asarray(z)).shape) if np.ndim(x) or np.ndim(z) else 0.
    def build(s):
        ch = s.which == 'chirurgo'; W = mat('sand', '#5a7280', '#465c6a', '#364854', p=(.03, 1.4, .2, .3), rim=0) if ch else mat('stone', '#cfc0a4', '#b4a48a', '#e0d4bc', p=(1.1, .55, .014, .8, .3, 0, 0, 0), rim=0)
        s.put(box(10, .3, 12, (0, -.3, 0)), mat('stone', '#4a545e', '#3a424c', '#5e6872', p=(.8, .8, .012, 1., .3, 0, 0, 0), rim=0) if ch else mat('wood', '#8a6a4c', '#624632', p=(.14, 0, .9, .004), rim=0), flags=2)
        s.put(join([box(10, 4.4, .3, (0, 0, -4.6)), box(10, 4.4, .3, (0, 0, 6.2)), box(.3, 4.4, 12, (-4.8, 0, 0)), box(.3, .7, 12, (4.8, 0, 0)), box(.3, .7, 12, (4.8, 3.7, 0))] + [box(.3, 3.0, 1.5, (4.8, .7, z)) for z in (-4.0, -.9, 2.2, 5.3)]), W)
        s.put(join([box(.10, 3.0, .07, (4.72, .7, z)) for z in (-2.45, .65, 3.75)] + [box(.10, .07, 11, (4.72, 2.2, 0))]), mat('metal', '#3a3e48', '#a8b0bc', '#646a76', '#16181f', p=(.35, .8, .35, 0, 0)))
        if ch:
            ST = mat('metal', '#8a94a4', '#f4f8ff', '#b8c2d0', '#303844', p=(.3, .9, .3, 0, 0), rim=.5)
            s.put(join([box(1.7, .05, .75, (0, .86, -.4))] + [cyl(.028, .86, (a * .78, 0, -.4 + b * .30), 8) for a in (-1, 1) for b in (-1, 1)]), ST)
            s.put(box(1.2, .006, .50, (0, .91, -.4)), mat('flat', '#eef2f6', '#c0c8d4', rim=0))
            s.put(join([p for i in range(9) for p in [box(.014, .008, .11, (-.44 + .11 * i, .918, -.44)), box(.024, .005, .06, (-.44 + .11 * i, .920, -.35), taper=.3)]]), ST)
            s.put(join([turned([(.05, 0), (.34, -.04), (.30, -.14), (0, -.16)], (0, 3.1, -.4), 24), cyl(.03, 1.3, (0, 3.1, -.4), 8)]), ST)
        else:
            s.put(box(4.4, 2.1, .08, (-.6, .95, -4.42)), mat('flat', '#2e4640', '#1c2e2a', rim=0))
            s.put(join([box(4.6, .09, .14, (-.6, y, -4.38)) for y in (.88, 3.05)] + [box(.09, 2.26, .14, (-.6 + a * 2.3, .88, -4.38)) for a in (-1, 1)]), mat('wood', '#6a4630', '#482e1e', p=(.12, 0, .9, .004), rim=0))
    def anim(s, C): FX.cards(C, np.array([[4.6, 2.2, z] for z in (-2.45, .65, 3.75)], float), 2.6, 3.2, FX.GLOW('#fff4d8', '#ffc080' if s.which == 'chirurgo' else '#ffe8b0', .14 if s.which == 'chirurgo' else .30, .6))

class Luce(Luogo):
    """where the day is born: nothing but light, and a floor of cloud to stand on. s.buio(t) 0..1"""
    suolo, sala, hmax, viso = 'marmo', 'aperto', 20, .5; colsole = (1.5, 1.30, .90); sole = (-.4, .6, .5)
    sty = dict(line=1.7, hb=.12, hbk=.24, tb=-.2, fw=.40, dot=.18, dotpx=6.5, shade=(.86, .60, .42), mid=(1.06, .88, .62), light=(1.18, 1.10, .90), rim='#ffffff', rimdir=(.0, .3, -1.0), rimthr=.40, fog0=24, fog1=90, fog='#f0b860', fogmax=.8, vig=.10, sat=1.04, con=1.0, grain=.03)
    cielo = dict(zenith='#a85c20', horizon='#ffd878', ground='#d89848', clouds=.45, clight='#fff4c8', cshade='#c87830')
    def __init__(s): super().__init__(); s.fill = 1.1; s.room = None
    def floor(s, x, z): return np.zeros(np.broadcast(np.asarray(x), np.asarray(z)).shape) if np.ndim(x) or np.ndim(z) else 0.
    def build(s): pass
    def anim(s, C):
        q = np.random.default_rng(3); n = 90; a = q.uniform(0, 2 * np.pi, n); r = q.uniform(1.0, 12, n); t = C.tt
        P_ = np.stack([np.cos(a) * r, -.25 - q.uniform(0, .5, n), np.sin(a) * r], 1); FX.cards(C, P_, 4.0, 1.1, FX.SMOKE(t * .2, '#fff6d8', '#f4c878', '#c88838', a=.7, e=.3, ink=0.), seed=np.arange(n) * 1.3)
        n = 60; P_ = np.stack([q.uniform(-6, 6, n), (q.uniform(0, 5, n) + t * q.uniform(.2, .6, n)) % 5, q.uniform(-6, 4, n)], 1); FX.cards(C, P_, .07, .07, FX.GLOW('#ffffff', '#ffd860', .8, .5))

class Sotto(Torre):
    """the floor gone clear: the whole city a long way down, and nothing but a thin grid to say where to put a foot"""
    def build(s):
        s.citta(); g = join([box(.014, .004, 40, (x, -.006, 2)) for x in range(-20, 21, 2)] + [box(40, .004, .014, (0, -.006, z)) for z in range(-18, 23, 2)])
        s.put(g, mat('light', '#8fb8ee', glow=.3, line=0))
    def floor(s, x, z): return np.zeros(np.broadcast(np.asarray(x), np.asarray(z)).shape) if np.ndim(x) or np.ndim(z) else 0.

class Buio(Luogo):
    """the night, one light at a time: a baker's oven at x = 0, a window at x = 6, a table with two candles at x = 12"""
    suolo, sala, hmax, viso = 'marmo', 'aperto', 20, .4; colsole = (.20, .22, .36); sole = (.3, .7, .6)
    sty = dict(line=1.8, hb=.40, hbk=.66, tb=-.10, fw=.4, dot=.28, dotpx=6.5, shade=(.30, .28, .46), mid=(.66, .60, .66), light=(1.12, .96, .80), rim='#ffb060', rimdir=(.0, .3, 1.0), rimthr=.55, fog0=9, fog1=40, fog='#080a14', fogmax=.9, vig=.55)
    cielo = dict(zenith='#03040a', horizon='#0a0c18', ground='#050608', clouds=0., clight='#000000', cshade='#000000')
    def __init__(s): super().__init__(); s.fill = .42; s.room = None; s.seconda = lambda t: 0.
    def floor(s, x, z): return np.zeros(np.broadcast(np.asarray(x), np.asarray(z)).shape) if np.ndim(x) or np.ndim(z) else 0.
    def build(s):
        s.put(box(40, .2, 20, (6, -.2, 0)), mat('stone', '#3a3440', '#2c2832', '#48424e', p=(.7, .4, .014, .8, .3, 0, 0, 0), rim=0), flags=2)
        BR = mat('stone', '#8a5a44', '#6a4030', '#a06e54', p=(.34, .16, .012, .8, .3, 0, 0, 0), rim=.3)
        s.put(join([box(.55, 1.5, .8, (a * .75, 0, -.2)) for a in (-1, 1)] + [box(2.05, .45, .8, (0, 1.5, -.2)), box(.95, .55, .8, (0, 0, -.2)), box(2.3, .1, .95, (0, 1.95, -.2))]), BR)
        s.put(box(.95, .95, .1, (0, .55, -.55)), mat('flat', '#2a1408', '#140a04', rim=0))
        WD = mat('wood', '#5a3c28', '#3c261a', p=(.12, 0, .9, .004), rim=.2)
        s.put(join([box(2.2, 3.2, .25, (4.4, 0, -.3)), box(2.2, 3.2, .25, (7.6, 0, -.3)), box(1.0, .9, .25, (6, 0, -.3)), box(1.0, 1.1, .25, (6, 2.1, -.3))]), mat('stone', '#4a4456', '#38333f', '#585264', p=(1.0, .5, .012, .8, .3, 0, 0, 0), rim=0))
        s.put(box(1.0, 1.2, .04, (6, .9, -.34)), mat('light', '#ffc870', glow=.45, line=0))
        s.put(join([box(.05, 1.2, .08, (6 + d, .9, -.2)) for d in (-.5, 0, .5)] + [box(1.1, .06, .08, (6, y, -.2)) for y in (.9, 1.5, 2.1)] + [box(1.2, .08, .22, (6, .84, -.16))]), WD)
        s.put(join([box(1.4, .06, .6, (12, .8, 0))] + [box(.06, .8, .06, (12 + a * .62, 0, b * .23)) for a in (-1, 1) for b in (-1, 1)]), WD)
        s.put(join([cyl(.035, .22, (11.8, .86, 0), 10), cyl(.035, .16, (12.22, .86, .06), 10), cyl(.07, .02, (11.8, .86, 0), 16), cyl(.07, .02, (12.22, .86, .06), 16)]), mat('flat', '#f4ecd8', '#c8bca0', rim=.6))
    def anim(s, C):
        t = C.tt; f = .9 + .1 * np.sin(t * 13) * np.sin(t * 7.3)
        FX.cards(C, np.array([[0, .98, -.35], [-.18, .88, -.30], [.2, .86, -.32]], float), .34, .62, FX.FLAME(t, 1.7, .5), seed=np.array([1., 2.4, 4.1]))
        FX.cards(C, np.array([[0, 1.0, .25]], float), 2.6, 2.2, FX.GLOW('#ffd080', '#ff6010', .30 * f, .7))
        FX.cards(C, np.array([[6, 1.5, .05]], float), 2.4, 2.4, FX.GLOW('#ffe0a0', '#ff9030', .18, .7))
        for i, (x, y, z, k) in enumerate(((11.8, 1.11, 0, 1.), (12.22, 1.05, .06, float(s.seconda(t))))):
            if k <= 0: continue
            FX.cards(C, np.array([[x, y + .03, z]], float), .05 * k, .11 * k, FX.GLOW('#ffffff', '#ffb020', 1., .3)); FX.cards(C, np.array([[x, y + .02, z + .02]], float), .9 * k, .9 * k, FX.GLOW('#ffd890', '#ff7018', .32 * f * k, .7))

def lavagna_pezzi(seed=8, righe=8):
    """a blackboard two metres and a half wide, as separate things: the slate, the frame, and what is written, row by row (so that a sleeve can take one away)"""
    lav = box(3.2, 1.7, .08, (0, .95, 0))
    tel = join([box(3.4, .09, .14, (0, y, .02)) for y in (.9, 2.65)] + [box(.09, 1.84, .14, (a * 1.66, .9, .02)) for a in (-1, 1)] + [box(.08, .9, .08, (a * 1.5, 0, 0)) for a in (-1, 1)] + [box(.5, .06, .7, (a * 1.5, 0, 0)) for a in (-1, 1)])
    q = np.random.default_rng(seed); R_ = []
    for r in range(righe):
        x = -1.45; segni = []
        while x < 1.3:
            y = 2.42 - (1.4 / righe) * r + q.uniform(-.012, .012)
            for _ in range(int(q.integers(1, 5))):
                segni.append(rope([(x + q.uniform(0, .032), y + q.uniform(-.034, .034), .05) for _k in range(int(q.integers(3, 6)))], .0032, 3)); x += .044
            x += q.uniform(.03, .09)
        R_.append(join(segni))
    return lav, tel, R_
class Telaio(Luogo):
    """under the world: a dark stone floor and nothing else; the threads are the light, and whoever staged the scene draws them"""
    suolo, sala, hmax, viso = 'marmo', 'grotta', 14, .5; colsole = (.62, .70, .92); sole = (.25, .7, .65)
    sty = dict(line=1.7, hb=.30, hbk=.56, tb=-.14, fw=.40, dot=.24, dotpx=6.5, shade=(.24, .27, .46), mid=(.52, .58, .76), light=(.96, .99, 1.08), rim='#cfe4ff', rimdir=(.0, .5, -.9), rimthr=.50, fog='#04060e')
    cielo = dict(zenith='#000003', horizon='#03050c', ground='#010104', clouds=0., clight='#000000', cshade='#000000')
    def __init__(s): super().__init__(); s.fill = .46; s.room = None
    def floor(s, x, z): return np.zeros(np.broadcast(np.asarray(x), np.asarray(z)).shape) if np.ndim(x) or np.ndim(z) else 0.
    def build(s): s.put(cyl(16, .2, (0, -.2, 0), 64), mat('stone', '#1c2030', '#141724', '#262b40', p=(1.6, .5, .010, .8, .3, 0, 0, 0), rim=0), flags=2)
    def luci(s, C): return [((0, 2.2, 1.2), (.55, .66, .95), 4.5), ((-2.6, 1.8, -1.0), (.30, .38, .62), 4.)]

def neonata():
    """the child of 1002: a bundle, a head, two closed eyes; returns draw(C, who) that puts her in the arms of whoever holds her"""
    fascia = turned([(.0, -.17), (.055, -.14), (.085, -.05), (.088, .05), (.07, .12), (.045, .15), (.0, .16)], (0, 0, 0), 20, rot=RZ(90)); testa = turned([(0, -.058), (.040, -.043), (.057, 0), (.050, .036), (0, .060)], (0, 0, 0), 18); occhio = rope([(-.010, .004, .056), (0, -.001, .058), (.010, .004, .056)], .0016, 4)
    def draw(C, who):
        if not C.on(who): return
        a, b = np.asarray(C.hand(who, 'R'), float)[:3, 3], np.asarray(C.hand(who, 'L'), float)[:3, 3]; p = (a + b) / 2 + [0, .06, 0]; e = np.asarray(C.pg.eye, float) - p; yw = float(np.degrees(np.arctan2(e[0], e[2]))); l = np.array([np.cos(np.radians(yw)), 0, -np.sin(np.radians(yw))])
        C.pg.draw(fascia, mat('flat', '#f4dcd2', '#c0a098', rim=.8), xf=X4(p, yw)); h = p + [.0, .045, 0] - l * .13
        C.pg.draw(testa, mat('flat', '#e8b098', '#b87864', rim=.8), xf=X4(h, yw))
        for q in (-1, 1): C.pg.draw(occhio, mat('flat', '#5a342c', '#3a201c', line=0), xf=X4(h + q * .020 * l, yw))
    return draw

def ultimo_giorno(sc, st, luce=1.):
    """the terrace on the last day, as in 1101: night sky torn from side to side, stones that nobody holds, and one man burning above. Call it on a Terrazza"""
    st.sty = dict(st.sty, shade=(.22, .20, .36), mid=(.50, .42, .52), light=(1.04, .80, .60), rim='#ffb050', fog='#140c14'); st.colsole = (.90, .56, .30); st.sole = (.25, .75, .60); st.fill = .34
    st.cielo = dict(zenith='#020108', horizon='#1a0c18', ground='#08060c', clouds=0., clight='#000000', cshade='#000000'); st.luci = lambda C: [((0, 3.4, 1.4), (1.05 * luce, .55 * luce, .18 * luce), 10.)]
    q = np.random.default_rng(31); SASSI = []
    for i in range(46):
        a = q.uniform(0, 2 * np.pi); r = q.uniform(2.6, 6.4); SASSI.append((np.array([r * np.sin(a), 0, r * np.cos(a)]), q.uniform(.05, .26), q.uniform(.25, 3.6), q.uniform(0, 3.), q.uniform(0, 360), i))
    SASSO = [rock(1., 40 + k, (0, 0, 0), (1.2, .7, 1.), k=.3, cut=6) for k in range(4)]
    g = np.random.default_rng(12); FERITA = [np.array([420 * u + 14 * g.uniform(-1, 1), 215 - 180 * u * u + 16 * g.uniform(-1, 1), 330 * u + 25 + 14 * g.uniform(-1, 1)]) for u in np.linspace(-1, 1, 46)]
    RAMI = [[FERITA[i], FERITA[i] + g.uniform(-30, 30, 3) + [0, -18, 30], FERITA[i] + g.uniform(-50, 50, 3) + [0, -34, 55]] for i in range(3, 44, 4)]
    def draw(C):
        if C.sc.stage is not st: return
        for p, s_, h, ritardo, a, i in SASSI:
            u = float(st_((C.tt + 14. - ritardo) / 9.)); C.pg.draw(SASSO[i % 4], mat('stone', '#aeb4c8', '#8c92aa', '#c8cede', p=(.4, .5, .02, .7, .3, 0, 0, 0)), xf=X4(p + [0, h * u + .03 * np.sin(C.tt * .9 + i) * u + s_ * .4, 0], a + C.tt * 6 * u * ((i % 3) - 1), s=s_))
        C.pg.draw(once('ferita', lambda: join([rope(FERITA, 3.4, 5)] + [rope(r, 1.1, 4) for r in RAMI])), mat('light', '#f4f6ff', glow=.5, line=0))
        FX.cards(C, np.array(FERITA[::2]), 70., 46., FX.GLOW('#c8d4ff', '#6070c0', .16, .9))
        p = np.array([.3 * np.sin(C.tt * .7), 4.0 + .15 * np.sin(C.tt * 1.3), 1.4]); n_ = 60; rg = np.random.default_rng(5); k = np.mod(rg.random(n_) + C.tt * 1.6, 1.); P_ = p + rg.normal(0, .12, (n_, 3)) * [1, 2.2, 1] + np.c_[0 * k, .6 * k, 0 * k]
        FX.cards(C, P_, .42 * (1 - .6 * k), .75 * (1 - .5 * k), FX.FLAME(C.tt * 1.4, c1='#ffd850', c2='#ff7a1a', c3='#b82808', a=.9), seed=rg.uniform(0, 9, n_), base=True)
        FX.cards(C, p[None], 3.4, 3.4, FX.GLOW('#ffe4a0', '#ff7a18', .42 * luce, .65)); FX.cards(C, p[None], .7, 1.0, FX.GLOW('#ffffff', '#ffc848', .9, .4))
    sc.draw(draw)

def ferita(sc, st, k=1.):
    """the sky torn from side to side (as in 1101), without the rest"""
    g = np.random.default_rng(12); F = [np.array([420 * u + 14 * g.uniform(-1, 1), 215 - 180 * u * u + 16 * g.uniform(-1, 1), 330 * u + 25 + 14 * g.uniform(-1, 1)]) for u in np.linspace(-1, 1, 46)]
    RAMI = [[F[i], F[i] + g.uniform(-30, 30, 3) + [0, -18, 30], F[i] + g.uniform(-50, 50, 3) + [0, -34, 55]] for i in range(3, 44, 4)]
    def draw(C):
        if C.sc.stage is not st: return
        C.pg.draw(once('ferita', lambda: join([rope(F, 3.4, 5)] + [rope(r, 1.1, 4) for r in RAMI])), mat('light', '#f4f6ff', glow=.5 * k, line=0))
        FX.cards(C, np.array(F[::2]), 70., 46., FX.GLOW('#c8d4ff', '#6070c0', .16 * k, .9))
    sc.draw(draw)
def sagome(names, X, yaw, scale=1.):
    """people with no face and no colour: a crowd printed dark. Returns the Crowd; draw it with .draw(C, X=..., near=14.)"""
    from .crowd import Crowd
    f = Crowd(list(names), do='fermo', n=4, cells=(.02, .05)).place(np.asarray(X, float), yaw, seed=5, scale=scale)
    f.tint = np.tile(np.array([[.16, .14, .34, 1.]]), (len(f.X), 1)); f.mt = [mat('flat', '#ffffff', line=.8, rim=2.6), mat('flat', '#ffffff', line=.5, rim=2.0)]
    return f

class Sabbia(Luogo):
    """far away: sand at night, and a thing that has never moved"""
    suolo, sala, hmax, viso = 'terra', 'aperto', 14, .4; sole, colsole = (-.55, .42, .62), (.62, .72, 1.05)
    sty = dict(line=1.7, hb=.40, hbk=.72, tb=-.08, shade=(.24, .26, .46), mid=(.66, .66, .82), light=(1.04, 1.02, 1.04), rim='#cfe0ff', rimdir=(-.5, .5, .4), rimthr=.60, fog0=20, fog1=260, fog='#141830', fogmax=.8, vig=.30, sat=1.05)
    cielo = dict(zenith='#03040c', horizon='#1c2448', ground='#0c0c18', clouds=0., clight='#000000', cshade='#000000')
    def __init__(s): super().__init__(); s.fill = .5; s.room = None
    def floor(s, x, z): return np.zeros(np.broadcast(np.asarray(x), np.asarray(z)).shape) if np.ndim(x) or np.ndim(z) else 0.
    def build(s):
        S_ = mat('sand', '#c8b08c', '#a8906c', '#887050', p=(.06, 1.6, .20, .8), rim=0); s.put(flat(np.array([(-90, 0, -90), (-90, 0, 90), (90, 0, 90), (90, 0, -90)], float), [(0, 1, 2, 3)]), S_, flags=2)
        q = np.random.default_rng(8); [s.put(rock(1., 80 + i, (0, 0, 0), (5., .45, 2.2), k=.2, cut=4), S_, xf=X4((q.uniform(-24, 24), -.15, q.uniform(6, 34)), q.uniform(0, 180))) for i in range(14)]

class Studio(Luogo):
    """a bare room at night: a blackboard against the wall at z = -3.6, two candles on iron stands, a cot far off at x = 14"""
    suolo, sala, hmax, viso = 'marmo', 'stanza', 8, .45; colsole = (.30, .30, .48); sole = (.3, .7, .6)
    sty = dict(line=1.8, hb=.36, hbk=.62, tb=-.12, fw=.4, dot=.26, dotpx=6.5, shade=(.27, .25, .43), mid=(.42, .38, .54), light=(.82, .68, .58), rim='#ffb060', rimdir=(.0, .3, 1.0), rimthr=.55, fog0=10, fog1=40, fog='#0a0b16', fogmax=.9, vig=.52)
    cielo = dict(zenith='#03040a', horizon='#0a0c18', ground='#050608', clouds=0., clight='#000000', cshade='#000000')
    CANDELE = ((-2.15, -2.9), (2.15, -2.9))
    def __init__(s): super().__init__(); s.fill = .34; s.room = None; s.vento = lambda t: 0.; s.fiamme = lambda t: 1.
    def floor(s, x, z): return np.zeros(np.broadcast(np.asarray(x), np.asarray(z)).shape) if np.ndim(x) or np.ndim(z) else 0.
    def build(s):
        WD = mat('wood', '#6a4c38', '#4a3426', p=(.16, 0, .9, .004), rim=.2)
        s.put(box(9, .3, 10, (0, -.3, 0)), WD, flags=2)
        W = mat('stone', '#55505e', '#423e4a', '#645e6e', p=(1.0, .5, .012, .8, .3, 0, 0, 0), rim=0)
        s.put(join([box(9, 4.2, .3, (0, 0, -4.1)), box(.3, 4.2, 10, (-4.4, 0, 0)), box(.3, 4.2, 10, (4.4, 0, 0))]), W)
        IR = mat('metal', '#3a3430', '#b8a890', '#6a5e50', '#141008', p=(.3, .8, .3, 0, 0))
        s.put(join([join([cyl(.024, 1.15, (x, 0, z), 8), cyl(.17, .03, (x, 0, z), 16), cyl(.09, .02, (x, 1.14, z), 16)]) for x, z in s.CANDELE]), IR)
        s.put(join([cyl(.034, .24, (x, 1.16, z), 10) for x, z in s.CANDELE]), mat('flat', '#f4ecd8', '#c8bca0', rim=.6))
        # the cot
        s.put(join([box(1.5, .12, .8, (14, .30, 0))] + [box(.07, .30, .07, (14 + a * .68, 0, b * .34)) for a in (-1, 1) for b in (-1, 1)] + [box(.07, .55, .8, (14.75, .3, 0))]), WD)
        s.put(box(1.42, .08, .74, (14, .42, 0)), mat('flat', '#c8c4b8', '#908c80', rim=.3))
        s.put(join([cyl(.03, .2, (15.05, .62, -.35), 10), box(.34, .62, .34, (15.05, 0, -.35))]), mat('flat', '#d8ccb0', '#a89c80', rim=.4))
    def anim(s, C):
        t = C.tt; k = float(s.fiamme(t)); v = float(s.vento(t)); f = .9 + .1 * np.sin(t * 13) * np.sin(t * 7.3)
        for i, (x, z) in enumerate(s.CANDELE + ((15.05, -.35),)):
            y = 1.44 if i < 2 else .86; dx = v * (.035 + .008 * np.sin(t * 31 + i)) * (1 if i < 2 else 0)
            FX.cards(C, np.array([[x + dx, y - .3 * abs(dx), z]], float), .06 * k, .13 * k * (1 - 5 * abs(dx)), FX.FLAME(t * 1.6 + i, 1.4, .45), seed=np.array([1.3 * i]))
            FX.cards(C, np.array([[x + .5 * dx, y, z + .01]], float), .045 * k, .075 * k * (1 - 5 * abs(dx)), FX.GLOW('#ffffff', '#ffb020', 1., .3))
            FX.cards(C, np.array([[x + .5 * dx, y, z + .03]], float), 1.3 * k, 1.3 * k, FX.GLOW('#ffd890', '#ff7018', .20 * f * k, .7))
    def luci(s, C): return [((-2.15, 1.5, -2.6), (.85, .52, .24), 4.), ((2.15, 1.5, -2.6), (.85, .52, .24), 4.)]

class Grigio(Luogo):
    """the land of the dead: a grey field, empty armours standing like trees, a stone at (0, 0)"""
    suolo, sala, hmax, viso = 'terra', 'aperto', 20, .45; colsole = (.80, .82, .90); sole = (.4, .7, .4)
    sty = dict(line=1.8, hb=.34, hbk=.62, tb=-.14, fw=.40, dot=.26, dotpx=6.5, shade=(.50, .50, .62), mid=(.82, .82, .90), light=(1.04, 1.02, 1.02), rim='#e8ecf8', rimdir=(-.5, .5, -.5), rimthr=.60, fog0=9, fog1=55, fog='#8c8e98', fogmax=.92, vig=.42, sat=.55, con=1.04, grain=.08)
    cielo = dict(zenith='#4a4c58', horizon='#9a9ca6', ground='#5a5a64', clouds=.5, clight='#b0b2bc', cshade='#54565f')
    def __init__(s): super().__init__(); s.fill = .78; s.room = None
    def floor(s, x, z): return np.zeros(np.broadcast(np.asarray(x), np.asarray(z)).shape) if np.ndim(x) or np.ndim(z) else 0.
    def build(s):
        s.put(box(120, .4, 120, (0, -.4, 0)), mat('sand', '#8a8a90', '#70707a', '#5a5a64', p=(.04, 1.6, .2, .5), rim=0), flags=2)
        MT = mat('metal', '#565a66', '#b8bcc8', '#7a7e8a', '#24262e', p=(.35, .7, .4, 0, 0), rim=.4); q = np.random.default_rng(17)
        def armatura(): return join([cyl(.035, .95, (.13, 0, 0), 8), cyl(.035, .95, (-.13, 0, 0), 8), turned([(.19, .92), (.17, 1.10), (.25, 1.42), (.22, 1.55), (.07, 1.60)], (0, 0, 0), 14), turned([(.10, 1.60), (.125, 1.72), (.10, 1.86), (0, 1.90)], (0, 0, 0), 14), rope([(-.27, 1.50, 0), (-.36, 1.18, .02), (-.34, .86, .05)], .055, 8), rope([(.27, 1.50, 0), (.36, 1.18, .02), (.34, .86, .05)], .055, 8), box(.56, .10, .22, (0, 1.44, 0))])
        A = armatura(); n = 0
        while n < 70:
            x, z = q.uniform(-26, 26), q.uniform(-30, 14)
            if x * x + z * z < 36 or (abs(x) < 4 and z > 0): continue
            n += 1; s.put(A, MT, xf=Y4((x, -.02 - .25 * q.random(), z), q.uniform(0, 360), RZ(q.uniform(-7, 7))))
        s.put(rock(.62, 4, (0, .24, -.05), (1.4, .55, 1.0), k=.14, cut=9), mat('stone', '#57505c', '#423c48', '#6e6674', p=(.5, .5, .03, .6, .3, 0, 0, 0), rim=.3))
    def anim(s, C):
        q = np.random.default_rng(5); n = 50; P_ = np.stack([q.uniform(-20, 20, n) + .6 * np.sin(.2 * C.tt + np.arange(n)), q.uniform(.1, .7, n), q.uniform(-22, 8, n)], 1); FX.cards(C, P_, 4.5, .9, FX.SMOKE(C.tt * .1, '#c8cad4', '#a0a2ac', '#7a7c86', a=.35, e=.1, ink=0.), seed=np.arange(n) * 1.7)
