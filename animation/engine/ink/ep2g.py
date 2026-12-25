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

# ================================================================ 602 · the Vigil: four places in one scene, far enough apart never to see each other
from .ep2 import Barattoli, barattolo, VASO
from . import notte as No, luoghi as Lu
from .cresta import lanterna
from .ep2e import Luogo
from .luoghi import land

def _calotta(w, th, n=20, m=128, R_=870.):
    """a piece of the sky that has gone white: a cap round the direction w, with an edge that is not a circle"""
    w = nz(np.asarray(w, float)); u = nz(np.cross(w, (0, 1, 0))); v = np.cross(u, w); a = np.linspace(0, 1, n); f = np.linspace(0, 2 * np.pi, m, endpoint=False)
    edge = 1 + .022 * np.sin(5 * f + .7) + .012 * np.sin(11 * f + 2.) + .007 * np.sin(29 * f); ang = a[:, None] * th * edge[None, :]
    d = np.cos(ang)[..., None] * w + np.sin(ang)[..., None] * (np.cos(f)[None, :, None] * u + np.sin(f)[None, :, None] * v); d[..., 1] = np.maximum(d[..., 1], .006); d /= np.linalg.norm(d, axis=2, keepdims=True)
    F = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m)]
    return flat((d * R_).reshape(-1, 3), F)

def bianco(C, k, w=(.45, .12, 1.), top=1.25, key='b'):
    if k <= .002: return
    q = int(round(float(np.clip(k, 0, 1)) * 90)); th = max(.01, q / 90. * top); m = once(f'calotta_{key}_{q}', lambda: _calotta(w, th)); o = once(f'orlo_{key}_{q}', lambda: _calotta(w, th * 1.05, R_=878.))
    C.pg.draw(o, mat('light', '#8f9cd0', glow=.05, line=0, two=1), xf=X4(C.pg.eye, 0)); C.pg.draw(m, mat('light', '#f6f8ff', glow=.14, line=0, two=1), xf=X4(C.pg.eye, 0))

class Terrazza(No.Cima):
    """the same terrace, with a low balustrade of stone, and a sky that can go white"""
    def __init__(s): super().__init__(); s.bianco = lambda t: 0.
    def build(s):
        super().build(); ST = mat('stone', '#cfd6e4', '#aeb8d0', '#e6ebf4', p=(1.1, 2.2, .020, .8, .18, 0, 0, 0), rim=0); R_ = s.R - .22
        a = np.radians(np.arange(0, 360, 5.6)); s.put(join([turned([(.07, 0), (.045, .10), (.085, .34), (.04, .66), (.07, .80)], (R_ * np.sin(q), 0, R_ * np.cos(q)), 10) for q in a if R_ * np.cos(q) > -3.6]), ST)
        s.put(turned([(R_ - .14, .80), (R_ + .14, .80), (R_ + .14, .92), (R_ - .14, .92), (R_ - .14, .80)], (0, 0, 0), 90), ST)
    def anim(s, C): super().anim(C); bianco(C, s.bianco(C.tt), (.45, -.30, 1.), 1.7, 't')

class Paese:
    """a village in a jar: a lake, lanterns, a band that is out of tune, and everybody who lives there"""
    O = np.array([2000., 0., 0.]); suolo, sala, viso, hmax, sole, colsole = 'pietra', 'aperto', .4, 14, (.35, .75, -.55), (.30, .36, .66)
    sty = dict(line=1.6, hb=.34, hbk=.62, tb=-.20, fw=.40, dot=.30, dotpx=6.5, shade=(.30, .26, .50), mid=(.82, .68, .66), light=(1.06, .98, .88), rim='#ffc070', rimdir=(.2, .3, -.9), rimthr=.6, fog0=30, fog1=200, fog='#2a2a50', fogmax=.45, vig=.32, sat=1.1, con=1.05)
    cielo = dict(zenith='#141a3e', horizon='#3c3a6a', ground='#1a1830', clouds=.12, clight='#585890', cshade='#20224a')
    def __init__(s):
        q = np.random.default_rng(12); s.stelle = Lu.stelle(); s.bianco = lambda t: 0.; s.bianche = lambda t: 0.; L = []
        for a, b, n, y in (((-7.5, -4.0), (7.5, -4.5), 17, 3.5), ((-7.5, -4.0), (-6.5, 4.8), 11, 3.3), ((7.5, -4.5), (6.5, 4.8), 11, 3.3), ((-6.5, 4.8), (6.5, 4.8), 15, 3.1)):
            for i in range(n):
                u = (i + .5) / n; L.append((a[0] + (b[0] - a[0]) * u, y - .55 * 4 * u * (1 - u), a[1] + (b[1] - a[1]) * u))
        s.lanterne = np.array(L); s.ordine = q.permutation(len(L))
    def build(s, S_):
        O = s.O; q = np.random.default_rng(3); P = PIETRA('#6a6478', '#55506a', '#80788e', (.9, .9)); WO = mat('wood', '#8a5e3c', '#64422c', p=(.12, 0, .9, .004), rim=0); ROOF = mat('flat', '#7a3f3a', '#502a30', rim=.3)
        S_(box(36, .3, 20, (0, -.3, -3.4)), P, 2)
        S_(box(36, .02, 70, (0, -.42, 41.6)), mat('flat', '#232f58', '#161f40', gloss=.5, rim=0), 2) # the lake
        S_(join([box(36, .12, .22, (0, -.14, 6.55))] + [cyl(.11, .9, (x, -.5, 6.7), 8) for x in np.arange(-15, 16, 2.5)]), WO)
        for i, (x, z, w, h) in enumerate(((-11.5, -9.5, 3.4, 2.9), (-7.4, -11., 3.0, 3.6), (-3.4, -10., 3.6, 2.7), (.9, -11.5, 3.0, 3.9), (4.8, -10., 3.4, 2.8), (9.0, -10.8, 3.2, 3.3), (13.0, -9., 3.0, 2.6), (-12.6, -3., 2.8, 2.7), (12.6, -2.5, 2.8, 3.0), (-12.4, 3., 2.6, 2.4))):
            S_(box(w, h, 2.6, (x, 0, z)), mat('flat', ('#8a7a86', '#7a6e84', '#94827e')[i % 3], '#514866', rim=.2))
            S_(prism([(-w / 2 - .25, -1.6), (w / 2 + .25, -1.6), (w / 2 + .25, 1.6), (-w / 2 - .25, 1.6)], 1.2, (x, h, z), top=.06), ROOF)
            fr = z + 1.31 if abs(x) < 12 else z
            if abs(x) < 12: S_(join([box(.42, .55, .04, (x + dx * w, yy, z + 1.31)) for dx in (-.27, .27) for yy in (.8, 1.9) if q.random() < .8 and yy + .6 < h]), mat('light', '#ffc870', glow=.45, line=1.))
            if abs(x) < 12: S_(box(.7, 1.5, .05, (x, 0, z + 1.31)), mat('wood', '#4a3226', '#35221c', p=(.1, 0, .9, .004), rim=0))
            else: S_(join([box(.04, .55, .42, (x - np.sign(x) * (w / 2 + .01), yy, z + dz)) for dz in (-.6, .6) for yy in (.8, 1.7)]), mat('light', '#ffc870', glow=.45, line=1.))
        # poles and their ropes
        for x, z, y in ((-7.5, -4.0, 3.5), (7.5, -4.5, 3.5), (-6.5, 4.8, 3.3), (6.5, 4.8, 3.3)): S_(cyl(.075, y + .15, (x, 0, z), 10), WO)
        for a, b, y in (((-7.5, -4.0), (7.5, -4.5), 3.5), ((-7.5, -4.0), (-6.5, 4.8), 3.3), ((7.5, -4.5), (6.5, 4.8), 3.3), ((-6.5, 4.8), (6.5, 4.8), 3.1)):
            S_(rope([(a[0] + (b[0] - a[0]) * u, y - .55 * 4 * u * (1 - u) + .02, a[1] + (b[1] - a[1]) * u) for u in np.linspace(0, 1, 20)], .008, 4), mat('flat', '#2a2430', rim=0))
        # the bandstand, the stall of sweets, a bench
        S_(join([box(3.4, .26, 2.0, (-4.6, 0, -2.6)), box(3.6, .06, 2.2, (-4.6, .26, -2.6))]), WO)
        S_(join([box(1.3, .08, .7, (4.3, .72, -1.9))] + [box(.08, .72, .08, (4.3 + a * .55, 0, -1.9 + b * .27)) for a in (1, -1) for b in (1, -1)]), WO)
        S_(join([box(1.5, .07, .46, (3.4, .42, 2.2))] + [box(.08, .42, .4, (3.4 + a * .65, 0, 2.2)) for a in (1, -1)]), WO)
        S_(join([cyl(.14, .03, (4.3 + a, .80, -1.9 + b), 12) for a, b in ((-.3, .05), (.28, -.05))]), mat('flat', '#d8d2c4', rim=.3))
        for i in range(14): a, b = q.uniform(-.44, -.16) if i % 2 else q.uniform(.14, .42), q.uniform(-.09, .09); S_(box(.055, .04, .055, (4.3 + a, .83, -1.9 + b), q.uniform(0, 90)), mat('flat', ('#e8a0b0', '#f0c860', '#a8d898')[i % 3], rim=.3))
    def anim(s, C):
        t = C.tt; O = s.O; s.stelle(C, .55); k = s.bianche(t); n = len(s.lanterne); W_ = mat('light', '#ffb860', glow=.9, line=.8); B_ = mat('light', '#f8faff', glow=1.25, line=.8); D_ = mat('flat', '#3a2c2a', rim=0)
        for i, p in enumerate(s.lanterne):
            white = (s.ordine[i] + .5) / n < k; sw = 3. * np.sin(t * 1.3 + i * 1.7); C.pg.draw(lanterna(), [D_, B_ if white else W_], xf=X4(O + p, i * 37, RX(sw)))
        P = O + s.lanterne - [0, .13, 0]; m = (s.ordine + .5) / n < k
        if (~m).any(): FX.cards(C, P[~m], .46, .46, FX.GLOW('#ffd890', '#ff8a30', .30, .6))
        if m.any(): FX.cards(C, P[m], .55, .55, FX.GLOW('#ffffff', '#c8dcff', .45, .7))
        # the lanterns in the water: long broken lights
        q = np.random.default_rng(5); xs = O[0] + q.uniform(-7, 7, 46); zs = q.uniform(7.2, 24, 46); ph = q.uniform(0, 6.3, 46)
        for j in range(46):
            w = .08 + .16 * q.random(); C.pg.draw(once('riflesso_', lambda: box(1, .005, 1, (0, 0, 0))), mat('light', '#e8eefc' if j / 46. < k else '#d8883c', glow=.35, line=0), xf=X4((xs[j] + .09 * np.sin(t * 1.7 + ph[j]), -.395, zs[j]), 0, s=(w * (1 + .25 * np.sin(t * 2.3 + ph[j])), 1., .05 + .002 * zs[j])))
        bianco(C, s.bianco(t), (.05, .55, .83), 1.15, 'p')
    def luci(s, C):
        k = s.bianche(C.tt); c = np.array([1., .72, .38]) * (1 - k) + np.array([.80, .86, 1.0]) * k
        return [(tuple(s.O + p), tuple(c * v), r) for p, v, r in (((0, 3.3, .6), .70, 9.), ((-4.6, 2.6, -1.4), .50, 5.), ((4.2, 2.4, -.8), .44, 5.), ((0, 3.0, 4.6), .34, 7.), ((-3.5, 2.6, -6.5), .24, 6.), ((5, 2.6, -6.5), .24, 6.))]

def anello(): return turned([(.058, -.022), (.074, -.022), (.078, 0), (.074, .022), (.058, .022), (.056, 0), (.058, -.022)], (0, 0, 0), 26, rot=RX(90))

class Veglia(Luogo):
    """terrace (x near 0), village (x 2000), the round room with the jars (x -2000), the rack of the ten rings (x -4000)"""
    suolo, sala, hmax, viso = 'pietra', 'aperto', 18, .4
    AN = [np.array([-4000 + x, y - .062, -.675]) for y in (1.50, 1.10) for x in np.linspace(-.6, .6, 5)]
    def __init__(s):
        super().__init__(); s.terr = Terrazza(); s.paese = Paese(); s.studio = Barattoli(); s.studio.tolti = {0, 7}; s.suona = lambda t: 0.; s.room = None; s.fill = .55
    def floor(s, x, z):
        X, Z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); y = np.where((np.abs(X) < 1000) & (np.hypot(X, Z) >= s.terr.R + .3), s.terr.Y, 0.); return y if y.ndim else float(y)
    def build(s):
        s.terr.build(); s.items += s.terr.items
        def S_(m, mt, fl=0, o=s.paese.O): s.items.append((m, mt, fl, X4(o, 0), None))
        s.paese.build(S_)
        st = s.studio; st.build(); O = np.array([-2000., 0, 0])
        for m, mt, fl, xf, ti in st.items: s.items.append((m, mt, fl, _sposta(xf, O), ti))
        st.posti = [(x - 2000, y, z, yw) for x, y, z, yw in st.posti]
        SC = mat('wood', '#6a4630', '#492e20', p=(.10, 0, .9, .004), rim=0); R4 = np.array([-4000., 0, 0])
        S_(join([box(.07, 1.62, .07, (g * .80, 0, -.75)) for g in (1, -1)] + [box(.07, .06, .55, (g * .80, 0, -.75)) for g in (1, -1)] + [box(1.78, .07, .06, (0, y, -.75)) for y in (1.52, 1.12)] + [cyl(.012, .09, (x, y - .005, -.73), 7, rot=RX(80)) for x in np.linspace(-.6, .6, 5) for y in (1.50, 1.10)]), SC, 0, R4)
        S_(box(14, .2, 14, (0, -.2, 0)), PIETRA('#474e62', '#383e52', '#5e667c', (1.0, 1.0)), 2, R4); S_(box(14, 6, .3, (0, 0, -2.6)), PIETRA('#59627a', '#454c66', '#77819c', (1.2, 1.1)), 0, R4)
    def zona(s, x): return 'terr' if abs(x) < 1000 else 'paese' if x > 1000 else 'studio' if x > -3000 else 'anelli'
    def look(s, C):
        z = s.zona(float(C.at[0]))
        if z == 'terr':
            t_ = s.terr; s.sty = dict(t_.sty, fogmax=.22); s.cielo = t_.cielo; s.sole = t_.sole; s.colsole = t_.colsole; s.viso = t_.viso; s.hmax = 18; s.anim = lambda C: t_.anim(C); s.luci = lambda C: t_.luci(C)
        elif z == 'paese':
            p = s.paese; s.sty = p.sty; s.cielo = p.cielo; s.sole = p.sole; s.colsole = p.colsole; s.viso = p.viso; s.hmax = 14; s.anim = p.anim; s.luci = p.luci
        elif z == 'studio':
            st = s.studio; O = np.array([-2000., 0, 0]); s.sty = dict(st.sty, shade=(.22, .22, .46), mid=(.66, .58, .70), light=(1.0, .90, .76), fog='#20203c', rim='#9ab8ff'); s.cielo = dict(zenith='#0c1230', horizon='#28305c', ground='#141428', clouds=.08, clight='#404878', cshade='#181c40')
            s.sole = (.86, .5, .30); s.colsole = (.20, .26, .50); s.viso = .4; s.hmax = 7; st.stelle_ = getattr(st, 'stelle_', None) or Lu.stelle()
            s.anim = lambda C: (st.stelle_(C, 2.6), st.anim(C)); L = st.luci(C) if callable(st.luci) else st.luci; s.luci = lambda C: [(tuple(np.asarray(l[0]) + O), l[1], l[2], *l[3:]) for l in L]
        else:
            def anim(C):
                t = C.tt; k = float(s.suona(t)); R_ = once('anello_602', anello)
                for i, p in enumerate(s.AN):
                    w = k * (.75 + .25 * np.sin(23 * t + 1.7 * i)); d = .006 * k * np.array([np.sin(61 * t + i), np.sin(73 * t + 2 * i), 0]); C.pg.draw(R_, mat('metal', '#5a86b8', '#cfe8ff', '#8ab0d8', '#24324a', p=(.2, .9, .4, 0, 0)) if w < .15 else mat('light', '#9fdcff', glow=.25 + .5 * w, line=.9), xf=X4(p + d, 0, RX(-10 + 2.5 * k * np.sin(37 * t + i))))
                if k > .05: FX.cards(C, np.array(s.AN) + [0, 0, .05], .30 + .08 * k, .30 + .08 * k, FX.GLOW('#c8ecff', '#4aa8ff', .20 * k, .8))
            s.anim = anim; s.sty = dict(Cella.sty, fog0=20, fog1=60); s.cielo = dict(zenith='#0a1028', horizon='#202850', ground='#101020', clouds=0); s.sole = (.2, .8, .55); s.colsole = (.28, .36, .60); s.viso = 0; s.hmax = 6
            s.luci = lambda C: [((-4000., 1.6, .5), np.array([.35, .48, .80]) * (1 + 1.2 * float(s.suona(C.tt))), 3.5)]
        return Luogo.look(s, C)

def _sposta(xf, O):
    if xf is None: return X4(O, 0)
    M = np.array(xf, 'f4').copy(); M[:3, 3] += O; return M

class Alba(Terrazza):
    """the same terrace at daybreak; far down the ovens are lit, one after another"""
    sty = dict(Terrazza.sty, shade=(.36, .28, .52), mid=(.82, .66, .66), light=(1.08, .94, .80), rim='#ffc890', rimdir=(.9, .25, .2), rimthr=.6, fog0=60, fog1=600, fog='#c08a98', fogmax=.5, hb=.40, hbk=.68, vig=.30, sat=1.08)
    cielo = dict(zenith='#4a5a9a', horizon='#ffb884', ground='#6a5070', clouds=.35, clight='#ffd0a0', cshade='#a0709a', haze=.6, hazedir=(1, 0), hazew=.9, hazecol='#ff9a60')
    sole, colsole = (.92, .30, .26), (1.20, .80, .54)
    def __init__(s): super().__init__(); s.forni = 1e9
    def build(s): super().build(); s.stelle = lambda C, k=1.: None; s.can = s.can[::9]; s.cph = s.cph[::9] # by daylight most of the candles are out
    def anim(s, C):
        super().anim(C); t = C.tt - s.forni
        if t < 0 or not hasattr(s, 'can'): return
        q = np.random.default_rng(61); n = 80; a = q.uniform(-.95, .95, n); r = 34 + 130 * q.random(n) ** .9; A = np.stack([r * np.sin(a), np.full(n, s.Y + 9.), r * np.cos(a)], 1); when = np.sort(q.uniform(0, 3.6, n))
        on = when < t
        if on.any():
            P = A[on]; z = 3.0 + P[:, 2].clip(0) * .014; FX.cards(C, P, z, z, FX.GLOW('#ffd890', '#ff6a18', .90, 1.0)); u = np.minimum(1, (t - when[on]) / 4.)
            for j in range(3): FX.cards(C, P + np.stack([.6 * j + 0 * u, (2.5 + 4 * j) * u, 0 * u], 1), 2.4 + 1.6 * j, 2.4 + 1.6 * j, FX.GLOW('#e8d8e0', '#b098b0', .30 - .07 * j, .2))

# ================================================================ 701 · a pier two men wide, and a fleet that turns its bows
class Molo(Luogo):
    """the planks run towards +z into an evening sea (top at y 0); the fleet lies far out"""
    suolo, sala, hmax, viso = 'legno', 'aperto', 14, .5; sole, colsole = (-.62, .26, .74), (1.30, .80, .50)
    sty = dict(line=1.6, hb=.46, hbk=.72, tb=-.12, shade=(.34, .28, .52), mid=(.80, .64, .62), light=(1.08, .94, .80), rim='#ffc080', rimdir=(-.7, .3, .5), rimthr=.62, fog0=40, fog1=420, fog='#c89090', fogmax=.6, vig=.30, sat=1.08, con=1.05)
    cielo = dict(zenith='#46528a', horizon='#ffae78', ground='#5a4868', clouds=.40, clight='#ffca98', cshade='#986a92', haze=.7, hazedir=(-.6, .8), hazew=.9, hazecol='#ff9a58')
    def __init__(s): super().__init__(); s.fill = .55; s.room = None; s.gira = lambda t: 0.
    def floor(s, x, z): return np.zeros(np.broadcast(np.asarray(x), np.asarray(z)).shape) if np.ndim(x) or np.ndim(z) else 0.
    def build(s):
        WO = mat('wood', '#8a6244', '#64442e', p=(.12, 0, .9, .004), rim=0); q = np.random.default_rng(2)
        s.put(join([box(1.82, .10, .27, (q.uniform(-.02, .02), -.10 - q.uniform(0, .008), z), q.uniform(-1.2, 1.2)) for z in np.arange(-9., 8.2, .30)]), WO)
        s.put(join([cyl(.11, 1.9 if i % 3 == 0 else 1.55, (sg * .98, -1.5, z), 9) for sg in (1, -1) for i, z in enumerate(np.arange(-8.4, 8.6, 1.7))] + [box(.09, .12, 17.4, (sg * .80, -.23, -.4)) for sg in (1, -1)]), mat('wood', '#5a3e2c', '#3c2a20', p=(.12, 0, .9, .004), rim=0))
        s.put(box(400, .02, 400, (0, -1.02, 150)), mat('flat', '#48507e', '#2e3560', rim=0, hatch=.3), 2)
        s.put(join([box(60, 1.1, 14, (0, -1.3, -16.4))]), PIETRA('#8a7c80', '#6a5e6c', '#a89898', (1.4, .6)))
        CA = mat('flat', '#e8d8c0', '#a89090', rim=.3, two=1); HU = mat('wood', '#5c3c30', '#3a261e', p=(.2, 0, .9, .004), rim=.2)
        hull = lambda: join([prism([(-3.2, -.9), (2.6, -.9), (4.6, 0), (2.6, .9), (-3.2, .9)], 1.3, (0, -.2, 0), top=1.14), box(.16, 6.2, .16, (-.9, 1.0, 0)), box(.14, 4.8, .14, (1.7, 1.0, 0))])
        sail = lambda: join([flat([(-.9, 6.8, 0), (-.9, 2.0, 0), (1.3, 2.2, .35)], [(0, 1, 2)]), flat([(1.7, 5.5, 0), (1.7, 1.8, 0), (3.6, 1.9, .28)], [(0, 1, 2)]), flat([(-.9, 6.6, 0), (-.9, 2.4, 0), (-3.3, 2.0, -.3)], [(0, 1, 2)])])
        s.navi = [(x, z, y_, k) for x, z, y_, k in ((-13, 34, 8, 1.0), (7, 41, -6, 1.15), (24, 55, 12, 1.25), (-32, 58, -4, 1.2), (-4, 74, 3, 1.35), (41, 80, -10, 1.4))]; s.H, s.S, s.MT = hull(), sail(), (HU, CA)
    def anim(s, C):
        t = C.tt; g = float(s.gira(t))
        for i, (x, z, y_, k) in enumerate(s.navi):
            u = float(st_(np.clip(g * 1.5 - .09 * i, 0, 1))); X = X4((x, -1.0 + .09 * np.sin(t * .9 + i * 2), z), y_ + 90 * u, RX(1.2 * np.sin(t * .7 + i)) if False else None, s=k)
            C.pg.draw(s.H, s.MT[0], xf=X); C.pg.draw(s.S, s.MT[1], xf=X)
        q = np.random.default_rng(31); n = 90; xs = q.uniform(-30, 30, n); zs = q.uniform(-6, 70, n); ph = q.uniform(0, 6.3, n); xs = np.where(np.abs(xs) < 1.4, xs + 3 * np.sign(xs + .01), xs); b = once('riflesso_', lambda: box(1, .005, 1, (0, 0, 0)))
        for j in range(n): C.pg.draw(b, mat('light', '#ffc890', glow=.25, line=0), xf=X4((xs[j] + .18 * np.sin(t * 1.3 + ph[j]), -.995, zs[j]), 0, s=((.35 + .5 * q.random()) * (1 + .3 * np.sin(t * 2.1 + ph[j])), 1., .05 + .004 * max(0, zs[j]))))

# ================================================================ 703 · snow on the sand
class Dune(Luogo):
    """open dunes under a sky that is not its own colour. s.libero(t) 0..1: the green curtain goes out like a tide; s.duna(t): the great dune behind z<-20 is still there"""
    suolo, sala, hmax, viso = 'sabbia', 'aperto', 16, .6; sole, colsole = (-.55, .55, .62), (1.12, .98, .86)
    sty = dict(line=1.7, hb=.40, hbk=.66, tb=-.16, fw=.40, shade=(.40, .38, .62), mid=(.88, .82, .86), light=(1.04, 1.0, .96), rim='#e8f4ff', rimdir=(.5, .4, -.6), rimthr=.68, fog0=60, fog1=460, fog='#b8c4b8', fogmax=.75, vig=.30, sat=1.04, con=1.05)
    cielo = dict(zenith='#4a6a68', horizon='#b9cbb0', ground='#8a7a68', clouds=.55, clight='#d8e4cc', cshade='#6c8480', haze=.8, hazedir=(-.6, .8), hazew=.9, hazecol='#c8d8a8')
    def __init__(s): super().__init__(); s.fill = .62; s.room = None; s.libero = lambda t: 0.; s.duna = lambda t: True
    def floor(s, x, z):
        X, Z = np.asarray(x, float), np.asarray(z, float); d = np.maximum(0, np.hypot(X, Z) - 16.); y = .09 * np.sin(.23 * X + .5) * np.cos(.19 * Z) + .035 * np.sin(.71 * X + .43 * Z) + np.minimum(1., d / 40.) * (2.6 * np.sin(.045 * X + 1.3) * np.cos(.052 * Z) + 1.4 * np.sin(.083 * X - .06 * Z + .7))
        return y if np.ndim(x) or np.ndim(z) else float(y)
    def cielo_(s, t):
        g = float(np.clip(s.libero(t), 0, 1)); m = lambda a, b: '#%02x%02x%02x' % tuple(int(round(int(a[i:i + 2], 16) * (1 - g) + int(b[i:i + 2], 16) * g)) for i in (1, 3, 5))
        return dict(zenith=m('#4a6a68', '#4a7ab4'), horizon=m('#b9cbb0', '#f2dcc0'), clight=m('#d8e4cc', '#fff4e4'), cshade=m('#6c8480', '#a8a4c0'), hazecol=m('#c8d8a8', '#ffd8a0'))
    def build(s):
        f = s.floor; s.SB = mat('sand', '#cf9a6a', '#b8815a', '#94603f', p=(.07, 1.5, .35, 1.2), rim=0); ax = np.r_[-np.geomspace(600, 33, 24), np.linspace(-32, 32, 81), np.geomspace(33, 600, 24)]
        s.put(land(ax, ax, f), s.SB, flags=2)
        g = lambda X, Z: f(X, Z) - .25 + 15.5 * np.exp(-((X / 17.) ** 4 + ((Z + 36 - 2.5 * np.sin(.12 * X)) / np.where(Z + 36 > 0, 9., 5.)) ** 2))
        s.DU = land(np.linspace(-36, 36, 90), np.linspace(-58, -16, 70), g); s.cresta = np.stack([np.linspace(-19, 19, 26), np.full(26, 0.), np.full(26, -34.)], 1); s.cresta[:, 1] = g(s.cresta[:, 0], s.cresta[:, 2]); s.gd = g
    def anim(s, C):
        t = C.t
        if s.duna(t): C.pg.draw(s.DU, s.SB)
        g = float(np.clip(s.libero(t), 0, 1))
        if g < .995:
            u = g * g * (3 - 2 * g); R_ = 90. + 900. * u * u; a = np.linspace(0, 2 * np.pi, 97); P_ = np.stack([R_ * np.cos(a), np.full(97, -3.), R_ * np.sin(a)], 1)
            FX.curtain(C, P_, (46. + 8 * np.sin(a * 7 + C.tt * .6) + 5 * np.sin(a * 17 - C.tt * .9)) * (1 - .72 * u), FX.CURTAIN(C.tt, a=.72 * (1 - .5 * u)))
        FX.snow(C, (-15, 15, 0, 9, -17, 15), n=1100, seed=7, w=.018, v=.62, wind=(.18, 0, .06), near=2.2)
