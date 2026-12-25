"""Episode 2, segment 6: the baker's shop by night, the cell as large as a square"""
from .film import *; from .regista import *; from .ep2e import *
from . import sets as S
from .town import sack
from . import fx as FX

class Forno(S.LowerTown):
    """the same shop, after dark: the oven, a candle among the sacks, the moon through the door"""
    candela = (1.15, 1.12, -4.75)
    def build(s):
        super().build(); c = s.candela
        s.items = [(it[0], mat('flat', '#c9a690', '#a8887c', line=.6, rim=0) if len(it[0].P) == 4 and abs(float(it[0].P[:, 2].mean()) + .135) < .005 else it[1], *it[2:]) for it in s.items] # by night the pale rectangle is pale, not lit
        s.put(box(.34, .5, .34, (c[0], 0, c[2])), mat('wood', '#7d5030', '#5c3a22', p=(.14, 0, .9, .006)))
        s.put(cyl(.028, .14, (c[0], .5, c[2]), 14), mat('flat', '#f2e8d0', '#c8b898', rim=.2))
    def look(s, C):
        st, sk = super().look(C); c = s.candela
        L = C.pg.lights; L[:] = [q for q in L if q[0]['type'] != 0]; fl = 1 + .08 * np.sin(C.tt * 13) + .05 * np.sin(C.tt * 31)
        C.pg.light(sun(np.array([.62, .62, .55]), np.array([.17, .23, .46])), (None, 1))
        C.pg.light(lamp((c[0] - .06, c[1] - .42, c[2]), np.array([.80, .48, .22]) * fl, 4.6))
        C.pg.light(lamp((.4, 2.5, -2.6), np.array([.20, .20, .34]), 6.))
        st = style(line=1.5, shade=(.24, .22, .42), mid=(.74, .64, .68), rim='#ffb870', rimdir=(.1, .25, -1), rimthr=.62, amb=.20, vig=.34, hb=.26, hbk=.56, tb=-.36, grain=.035, fogmax=0)
        return st, sky(zenith='#0a1028', horizon='#2a3660', ground='#181c34', clouds=.2, clight='#4a5a8a', cshade='#141c3a')
    def anim(s, C):
        super().anim(C); c = s.candela; FX.cards(C, np.array([[c[0], .68, c[2]]]), .05, .09, FX.GLOW('#fff2c0', '#ff8a30', 1., .9))

class Cella(Luogo):
    """a cell as large as a square: a door of light behind (z = 9), and very far in, a block of stone where somebody huge sits"""
    suolo, sala, hmax, viso = 'pietra', 'grotta', 14, .34; colsole = (.34, .46, .66); sole = (.12, .95, .25)
    sty = dict(line=1.8, hb=.52, hbk=.80, tb=-.08, fw=.40, dot=.34, dotpx=6.5, shade=(.18, .25, .44), mid=(.52, .66, .86), light=(.98, 1., 1.02), rim='#8fd8ff', rimdir=(.2, .6, -.7), rimthr=.55, fog0=10, fog1=70, fog='#0d1a30', fogmax=.92, vig=.40, sat=1.02, con=1.05)
    def __init__(s): super().__init__(); s.fill = .36; s.room = lambda p: abs(p[0]) < 10.5 and -10.5 < p[2] < 11 and .1 < p[1] < 13
    def floor(s, x, z): return np.zeros(np.broadcast(x, z).shape) if np.ndim(x) or np.ndim(z) else 0.
    def luci(s, C=None): return [((-.3, 4.6, -1.6), np.array([.62, .78, 1.0]) * .95, 8.5), ((0, 2.2, 9.6), np.array([.90, .66, .40]), 7.), ((-6, 5., -7), np.array([.14, .24, .44]), 11.), ((6, 5., 3), np.array([.14, .24, .44]), 11.)]
    def build(s):
        P = PIETRA('#59627a', '#454c66', '#77819c', (1.6, 1.5)); FL = PIETRA('#474e62', '#383e52', '#5e667c', (1.3, 1.3)); FE_ = mat('metal', '#5c6474', '#d0dae4', '#8c98a8', '#1b1f2a', p=(.3, .8, .3, 0, 0))
        s.put(box(24, .2, 24, (0, -.2, 0)), FL, flags=2)
        s.put(join([box(24, 14, .6, (0, 0, -11.3)), box(.6, 14, 24, (-11.3, 0, 0)), box(.6, 14, 24, (11.3, 0, 0)), box(10.9, 14, .6, (-6.55, 0, 10)), box(10.9, 14, .6, (6.55, 0, 10)), box(2.2, 11.2, .6, (0, 2.8, 10))]), P)
        s.put(join([box(1.1, 14, 1.1, (x, 0, -10.6)) for x in (-9, -4.5, 0, 4.5, 9)] + [box(1.1, 14, 1.1, (sg * 10.6, 0, z)) for sg in (1, -1) for z in (-6, 0, 6)]), P)
        s.put(box(2.4, 2.9, .1, (0, 0, 10.6)), mat('light', '#ffd8a0', glow=.55, line=0))
        s.put(join([box(.3, 3.1, .7, (sg * 1.25, 0, 10)) for sg in (1, -1)] + [box(2.8, .35, .7, (0, 2.9, 10))]), FE_)
        s.put(join([box(3.6, .46, 1.0, (.1, 0, -2.05))]), PIETRA('#59627a', '#454c66', '#77819c', (.8, .5)))
    def anim(s, C):
        q = np.random.default_rng(9); t = C.tt; P_ = np.c_[q.normal(-.2, .9, 60), q.uniform(.2, 9, 60), q.normal(-1.8, .9, 60)] + np.stack([.12 * np.sin(t * .3 + np.arange(60)), .10 * np.sin(t * .2 + 2 * np.arange(60)), 0 * np.arange(60)], 1)
        FX.cards(C, P_, .014, .014, FX.GLOW('#cfe8ff', '#5f9fd0', .7, .8))
