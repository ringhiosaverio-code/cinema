"""Episode 2, second part: a fire that eats books, a courtyard in two seasons, forty hives, a glass office, the roofs, a yellow kitchen"""
from .ep2 import *
from .town import table, lampion, wheel, basket
from .props import bowl, bucket
from .mondi import fronda
zero = lambda x, z: np.zeros(np.broadcast(np.asarray(x), np.asarray(z)).shape) if np.ndim(x) or np.ndim(z) else 0.
WOOD = lambda a='#8a5f3c', b='#6a4228', k=.10: mat('wood', a, b, p=(k, 0, .9, .004), rim=0)
FERRO = lambda a='#4a4f5c', b='#c0c8d0': mat('metal', a, b, '#7c8694', '#1c1f28', p=(.3, .8, .3, 0, 0))
LIBRI = ['#7a2f2c', '#2f4a6a', '#4a5a36', '#8a6a34', '#5a3a5c', '#e6dcc4']
def LM(): return [mat('flat', c, '#%02x%02x%02x' % tuple(int(int(c[i:i + 2], 16) * .62) for i in (1, 3, 5)), rim=0) for c in LIBRI]
def libro(w=.17, h=.24, s=.04, g=0): # lying flat, spine at -x; the cover, the pages
    return join([box(w, .004, h, (0, 0, 0), g=g), box(w, .004, h, (0, s - .004, 0), g=g), box(.005, s, h, (-w / 2, 0, 0), g=g), box(w - .012, s - .008, h - .014, (.001, .004, 0), g=5)])
def pila(at, n, seed=0, sp=.10):
    q = np.random.default_rng(seed); M = []; y = 0.
    for i in range(n): s = q.uniform(.025, .060); M.append(move(libro(q.uniform(.15, .22), q.uniform(.20, .30), s, int(q.integers(5))), (at[0] + q.normal(0, .02), at[1] + y, at[2] + q.normal(0, .02)), q.uniform(-22, 22) + 90 * q.integers(2))); y += s + .001
    return join(M)
def mucchio(at, n, r, h, seed=0): # a heap, thrown: books at any angle on a cone
    q = np.random.default_rng(seed); M = []
    for i in range(n): u = np.sqrt(q.random()); a = q.uniform(0, 2 * np.pi); y = h * (1 - u) ** 1.2; M.append(move(libro(q.uniform(.15, .22), q.uniform(.20, .30), q.uniform(.025, .055), int(q.integers(5))), (at[0] + r * u * np.cos(a), at[1] + y + .01, at[2] + r * u * np.sin(a)), q.uniform(0, 360), r=RX(q.uniform(-34, 34)) @ RZ(q.uniform(-34, 34)) @ RY(q.uniform(0, 360))))
    return join(M)
def sedia(at=(0, 0, 0), yaw=0, g=0, h=.46): return move(join([box(.40, .035, .40, (0, h - .035, 0), g=g)] + [box(.034, h - .03, .034, (a * .175, 0, b * .175), g=g) for a in (-1, 1) for b in (-1, 1)] + [box(.034, .46, .030, (a * .175, h, -.182), g=g, r=RX(-5)) for a in (-1, 1)] + [box(.35, .10, .022, (0, h + .33, -.212), g=g, r=RX(-5)), box(.35, .05, .020, (0, h + .18, -.200), g=g, r=RX(-5))]), at, yaw) # looks to +z
def palazzo(x, z, w, d, h, seed=0, lit=.34, y0=-60., p=1.9, q_=2.7, lati='NSEW'): # a block with its lit windows: (body, windows)
    q = np.random.default_rng(seed); B = [box(w, h - y0, d, (x, y0, z)), box(w + .5, .5, d + .5, (x, h - .35, z))]; W_ = []
    if h > 14 and q.random() < .5: B.append(box(w * .4, q.uniform(2, 5), d * .4, (x + q.uniform(-.2, .2) * w, h, z + q.uniform(-.2, .2) * d)))
    for s, L_, f in (('N', w, lambda u, v: (x - w / 2 + u, v, z - d / 2 - .06)), ('S', w, lambda u, v: (x - w / 2 + u, v, z + d / 2 + .06)), ('W', d, lambda u, v: (x - w / 2 - .06, v, z - d / 2 + u)), ('E', d, lambda u, v: (x + w / 2 + .06, v, z - d / 2 + u))):
        if s not in lati: continue
        n = max(1, int(L_ / p)); o = (L_ - (n - 1) * p) / 2; m = int(min(26, (h - max(y0, h - 60)) / q_)); on = q.random((n, m)) < lit
        for i in range(n):
            for k in range(m):
                if on[i, k]: a, b = o + i * p - .42, h - 1.6 - k * q_; W_.append([f(a, b), f(a + .84, b), f(a + .84, b - 1.3), f(a, b - 1.3)])
    return join(B), W_
def luci_(W_, k=0): # all the windows of a town in one sheet of light, both sides
    P_ = np.array(W_, float).reshape(-1, 3); n = len(W_); return flat(P_, [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)] + [(4 * i + 3, 4 * i + 2, 4 * i + 1, 4 * i) for i in range(n)])

# ================================================================ 201 · behind the wrong door
class Villette(Luogo):
    """a street that is always a Saturday morning: two lawns, a white fence, a sprinkler. Too clean"""
    suolo, sala, hmax, viso = 'terra', 'aperto', 22, .5; colsole = (1.16, 1.08, .92); sole = (.30, .74, .60)
    sty = dict(line=1.6, hb=.30, hbk=.60, tb=-.20, fw=.36, dot=.20, dotpx=6.5, shade=(.50, .58, .78), mid=(.96, .96, .98), light=(1.10, 1.06, .98), rim='#fff2d0', rimdir=(.6, .4, -.6), rimthr=.65, fog0=60, fog1=500, fog='#cfe4f4', fogmax=.6, vig=.14, sat=1.16, con=1.02); cielo = dict(zenith='#4f9fe0', horizon='#cfeaf8', ground='#8fb070', clouds=.34, clight='#ffffff', cshade='#a8c4e0', cline=.5)
    floor = staticmethod(zero)
    def __init__(s): super().__init__(); s.fill = .92; s.corse = [] # [(fn(t) -> x, z, yaw, metres done), colour]: bicycles
    def build(s):
        s.put(ground(-60, 60, -60, 60, None, (4, 4)), mat('sand', '#7fc05a', '#69a84c', '#54903f', p=(.06, 1.6, .22, .5), rim=0), flags=2); s.put(box(5.4, .02, 120, (0, .004, 0)), mat('stone', '#8d9098', '#7d8088', '#9ea2aa', p=(6., 30., .004, .4, .1, 0, 0, 0), rim=0, black=-3)); s.put(join([box(1.5, .09, 120, (g * 3.6, 0, 0)) for g in (1, -1)]), PIETRA('#e2ddd2', '#cfc8bc', '#f2eee4', (1.5, 1.5)))
        def casa(x, z, yw, k): return move(join([box(9, 5.2, 7, (0, 0, 0), g=0), prism([(-5, -4), (5, -4), (5, 4), (-5, 4)], 2.6, (0, 5.2, 0), top=.30, g=1), box(1.1, 2.2, .10, (0, .3, 3.52), g=2), box(2.6, .3, 1.3, (0, 0, 4.1), g=3), box(3.0, .12, 1.5, (0, 2.75, 4.2), g=3)] + [box(.10, 2.5, .10, (a, .3, 4.8), g=3) for a in (-1.3, 1.3)] + [q for a in (-2.9, 2.9) for y in (1.0, 3.4) for q in (box(1.3, 1.25, .08, (a, y, 3.50), g=4), box(1.5, .10, .16, (a, y - .06, 3.54), g=3), box(1.5, .10, .16, (a, y + 1.24, 3.54), g=3), box(.05, 1.25, .12, (a, y, 3.52), g=3))]), (x, 0, z), yw)
        CO = (('#bfe0ea', '#8fb4c8'), ('#f4e2a8', '#c8b07a'), ('#f2c4b8', '#c89488'), ('#c8e4b8', '#98b888'))
        for i, (x, z, yw) in enumerate([(g * 11.5, z, -90 * g) for z in (-32, -19, -6, 7, 20) for g in (1, -1)]): a, b = CO[(i * 3 + i // 2) % 4]; s.put(casa(x, z, yw, i), [mat('flat', a, b, rim=0, black=-3), mat('flat', '#a8584a', '#7a3c3a', rim=0, black=-3), mat('flat', '#d8483a', '#9a2f2c', rim=0, black=-3), mat('flat', '#fbf8f0', '#c8c8d4', rim=0, black=-3), mat('flat', '#3c5a78', '#24384e', gloss=.7, rim=0, black=-3)])
        s.put(join([box(.07, .82, .025, (g * 5.0, 0, z)) for g in (1, -1) for z in np.arange(-40, 28, .30) if abs((z + 6) % 13 - 6.5) > 1.0 or True] + [box(.03, .06, 70, (g * 5.02, h, -6)) for g in (1, -1) for h in (.25, .58)]), mat('flat', '#ffffff', '#c4cce0', rim=0)); L_ = [fronda(i) for i in range(3)]; V_ = mat('flat', '#5c9a48', '#3a7040', rim=0)
        for i, (x, z) in enumerate(((7.2, -13), (-7.4, -1), (7.4, 13), (-7.2, -26), (7.2, -38))): s.put(cyl(.17, 3.3, (x, 0, z), 8, r2=.11), WOOD()); s.put(L_[i % 3], V_, xf=X4((x, -.1, z), 40 * i, s=.235))
        s.ruota = join([turned([(.255, -.012), (.275, 0), (.255, .012), (.248, 0), (.255, -.012)], n=22, rot=RZ(90))] + [box(.004, .50, .004, (0, -.25, 0), r=RX(a), base=True) for a in range(0, 180, 30)]); s.bici = join([rope([(0, .27, .42), (0, .62, .30), (0, .30, -.02), (0, .58, -.12), (0, .27, -.42)], .016, 7), rope([(0, .62, .30), (0, .58, -.12)], .016, 7), rope([(0, .30, -.02), (0, .27, -.42)], .012, 6), rope([(-.24, .80, .20), (0, .74, .30), (.24, .80, .20)], .012, 6), rope([(0, .62, .30), (0, .76, .30)], .013, 6), box(.10, .04, .20, (0, .62, -.15), g=1)])
    def anim(s, C):
        t = C.t; q = np.random.default_rng(2); n = 90; u = np.mod(q.random(n) + t * 1.1, 1); a = np.radians(60 * np.sin(t * 1.4)) + q.normal(0, .10, n) # the sprinkler
        P0 = np.array([-7.6, .1, -8.]); P_ = P0 + np.c_[3.6 * u * np.sin(a), 2.2 * u * (1 - u) * 2, 3.6 * u * np.cos(a)]; FX.cards(C, P_, .035, .05, FX.GLOW('#ffffff', '#cfeaff', .55, .3)) if hasattr(FX, 'cards') else None
        if not hasattr(s, 'ruota'): return
        for f, c in s.corse:
            x, z, yw, d = f(t); M = X4((x, 0, z), yw); C.pg.draw(s.bici, [mat('flat', c, '#5a2430', rim=0), mat('flat', '#2a2430', rim=0)], xf=M); [C.pg.draw(s.ruota, mat('flat', '#2c2c34', '#17171c', rim=0), xf=M @ X4((0, .275, zz), 0, RX(np.degrees(d / .275)))) for zz in (.42, -.42)]

# ================================================================ 202 · where the books go
class Rogo(Luogo):
    """a yard without windows; the mouth of the furnace towards -z, the chute on the right, the gate behind"""
    suolo, sala, hmax, viso = 'pietra', 'cortile', 10, .30; colsole = (.30, .38, .62); sole = (.62, .72, .40); FO = np.array([0., 1.25, -5.0])
    sty = dict(line=1.7, hb=.52, hbk=.80, tb=-.06, fw=.40, dot=.38, dotpx=6.5, shade=(.20, .18, .36), mid=(.62, .56, .70), light=(1.10, .96, .78), rim='#ff9a4a', rimdir=(0, .1, -1.), rimthr=.52, fog0=14, fog1=120, fog='#2a1c30', fogmax=.85, vig=.36, sat=1.08, con=1.10, grain=.04); cielo = dict(zenith='#0c1030', horizon='#3a2648', ground='#1c1626', clouds=.30, clight='#6a4a5c', cshade='#1c1836', cline=.4)
    floor = staticmethod(zero)
    def __init__(s): super().__init__(); s.fill = .46; s.room = lambda p: abs(p[0]) < 5.8 and -4.4 < p[2] < 6.6 and p[1] < 6; s.vampa = lambda t: 0.; s.carro = lambda t: ((-3.1, 0, 1.0), 0.); s.cancello = lambda t: 0.; s.colmo = lambda t: 1.
    @property
    def luci(s): return lambda C: [((0, 1.5, -3.6), np.array([1.5, .78, .34]) * (1 + .5 * s.vampa(C.t) + .07 * np.sin(C.tt * 9) + .05 * np.sin(C.tt * 23)), 12.), ((3.0, 3.6, 5.2), '#ffcf8a', 5.), ((-1.6, 3.4, 9.5), '#8fb0ff', 7.)]
    def build(s):
        W_ = PIETRA('#5c6066', '#484b54', '#787c82'); q = np.random.default_rng(1); s.put(box(16, .2, 26, (0, -.2, 3)), PIETRA('#51555c', '#3e414a', '#6a6e76', (.8, .8))); s.put(join([wall((6.2, -5.2), (-6.2, -5.2), 8, .8, [(4.9, 7.5, .55, 2.35, .9)]), wall((6.2, 7), (6.2, -5.2), 8, .8, [(4.7, 6.1, 1.6, 2.7, .3)]), wall((-6.2, 7), (6.2, 7), 6.2, .8, [(4.4, 8.0, 0, 3.5, 1.2)]), wall((-6.2, -5.2), (-6.2, 7), 8, .8)]), W_)
        BR = mat('stone', '#7c4a3e', '#5f3632', '#9a6250', p=(.34, .15, .012, 1., .3, 0, 0, 0), rim=0, black=-3); s.put(join([box(1.0, 5.2, 1.0, (g * 1.95, 0, -5.0)) for g in (1, -1)] + [box(5.0, 2.6, 1.0, (0, 2.75, -5.0)), box(3.4, 3.4, .9, (0, 5.3, -5.1)), box(2.8, .55, 1.2, (0, 0, -4.85))]), BR); s.put(join([rope([(1.36 * np.cos(a), 1.55 + 1.05 * np.sin(a), -4.44) for a in np.linspace(0, np.pi, 15)], .07, 7), box(.10, 1.1, .10, (1.36, .5, -4.44)), box(.10, 1.1, .10, (-1.36, .5, -4.44)), box(3.2, .10, .30, (0, .55, -4.35))]), FERRO()); s.put(box(2.8, 2.4, .1, (0, .5, -6.1)), mat('light', '#c84a18', glow=.35, line=0))
        s.put(join([box(.9, .06, 2.9, (5.25, 1.12, 1.62), r=RZ(34) @ RY(90), base=True)]), FERRO('#5a5660')); s.put(join([box(.06, .22, 2.9, (5.25, 1.14, 1.62 + g * .45), r=RZ(34) @ RY(90), base=True) for g in (1, -1)]), FERRO('#4c4854')); MU = [mucchio((3.0, 0, 1.6), 150, 1.35, .75, 3), mucchio((-1.9, 0, -3.3), 50, .7, .5, 4)] + [pila((x, 0, z), n, 7 + i) for i, (x, z, n) in enumerate(((-4.9, -4.2, 26), (-5.3, -3.6, 18), (-4.4, -3.7, 12), (2.4, -4.0, 22), (3.0, -3.7, 13), (5.2, -4.2, 30), (4.6, -4.4, 20), (5.4, 4.9, 24), (-5.3, 5.2, 15), (1.45, -2.9, 9)))]; s.put(join(MU), LM())
        s.anta = join([box(.06, 3.0, .06, (x, 0, 0)) for x in np.arange(.08, 1.80, .19)] + [box(1.80, .08, .08, (.9, y, 0)) for y in (.10, 1.4, 2.9)]); s.legno = join([box(1.15, .07, 2.0, (0, .62, 0))] + [box(.05, .50, 2.0, (g * .56, .66, 0), r=RZ(-g * 8)) for g in (1, -1)] + [box(1.15, .50, .05, (0, .66, g * .98), r=RX(g * 6)) for g in (1, -1)] + [box(.06, .06, 1.5, (g * .40, .60, 1.65)) for g in (1, -1)]); s.ruota = wheel(.50, 10, .06); c = np.random.default_rng(9)
        x, z = np.meshgrid(np.linspace(-.50, .50, 13), np.linspace(-.90, .90, 21)); s.cen = lambda k: ground_(x, 1.00 + k * .30 * np.maximum(0, 1 - (x / .56) ** 2) * np.maximum(0, 1 - (z / 1.0) ** 4) + .03 * np.sin(9 * x + 2) * np.cos(7 * z), z); s.scala = None
        s.put(join([lampion((3.0, 0, 6.2), 3.6)]), [FERRO('#3a3440'), WARML, FERRO('#3a3440')][:2] + [FERRO('#3a3440')]) if False else None; s.put(join([box(.3, .42, .3, (3.0, 3.35, 5.9))]), WARML); s.put(box(60, .1, 30, (0, -.12, 24)), PIETRA('#4c4a62', '#3c3a52', '#62607c')); s.put(join([box(6, h, 6, (x, 0, 24 + 2 * (i % 2))) for i, (x, h) in enumerate(((-13, 9), (-6.6, 12), (0, 8), (6.4, 13), (13, 10)))]), PIETRA('#4a4866', '#38364f', '#605e80'))
    def anim(s, C):
        t = C.tt; pg = C.pg; v = float(s.vampa(C.t)); E = np.asarray(C.x['cam_'][0], float)[C.i]; lon = float(np.clip((np.linalg.norm(E - [0, 1.5, -4.2]) - 2.2) / 3.5, 0, 1))
        n = 8; x = np.linspace(-1.12, 1.12, n); FX.cards(C, np.c_[x, np.full(n, .50), np.full(n, -5.25)], .72 + .2 * v, 1.75 + .8 * v + .30 * np.sin(np.arange(n) * 2.3 + t * 2.2), FX.FLAME(t * 1.1, c0='#ffcf58', c1='#ff9a2c', c2='#e0541a', c3='#8c2012'), seed=np.arange(n) * 1.7, base=True)
        n = 13; x = np.linspace(-1.18, 1.18, n); FX.cards(C, np.c_[x, np.full(n, .56), -4.98 + .10 * np.sin(np.arange(n) * 4.1)], .40 + .14 * v, .72 + .7 * v + .28 * np.sin(np.arange(n) * 1.9 + t * 3.1), FX.FLAME(t * 1.4 + 3, c0='#fff0b0', c1='#ffc23e', c2='#ff7a1e', c3='#c23a14'), seed=5 + np.arange(n) * 2.3, base=True)
        if lon > .02: FX.cards(C, np.array([[0, 1.5, -4.2]]), 6.5, 5.2, FX.GLOW('#ffb060', '#ff6a1c', (.26 + .03 * np.sin(t * 7) + .16 * v) * lon, .6))
        q = np.random.default_rng(5); m = 90; u = np.mod(q.random(m) + t * (.10 + .10 * q.random(m)), 1); P_ = np.c_[q.normal(0, 1.1, m) + 2.4 * u * np.sin(q.uniform(0, 6, m) + t * .3), 1.4 + 6.5 * u, -4.2 + 6.5 * u * q.random(m)]; FX.cards(C, P_, .018, .018, FX.GLOW('#ffd890', '#ff7a20', .95, .9), alpha=np.sin(np.pi * u) ** .6); w = q.random(m); w = np.mod(w + t * .035, 1); P2 = np.c_[q.uniform(-6, 6, m), 6.5 * (1 - w), q.uniform(-4, 6, m)] + np.c_[.3 * np.sin(t * .5 + np.arange(m)), 0 * w, .3 * np.cos(t * .4 + np.arange(m))]; FX.cards(C, P2, .026, .014, mat('flat', '#8f8a94', '#5a5662', two=1, line=0, rim=0))
        g = float(s.cancello(C.t)); [pg.draw(s.anta, FERRO('#3c3e4a'), xf=X4((sg * 1.80, 0, 6.95), (180 if sg > 0 else 0) + sg * g)) for sg in (1, -1)]; (at, yw) = s.carro(C.t); M = X4(at, yw); k = float(s.colmo(C.t)); pg.draw(s.legno, WOOD('#6a4a38', '#4c3230'), xf=M); a = np.degrees((at[0] * np.sin(np.radians(yw)) + at[2] * np.cos(np.radians(yw))) / .5); [pg.draw(s.ruota, WOOD('#5a3e32', '#40291f'), xf=M @ X4((sg * .66, .50, -.1), 0, RY(90) @ RZ(-a if True else a))) for sg in (1, -1)]; pg.draw(s.cen(k), mat('sand', '#8f8a92', '#77727c', '#a6a1a8', p=(.05, 2., .5, 2.), rim=0), xf=M)
def ground_(x, y, z): # a small patch of anything that lies in a heap
    n, m = x.shape; P_ = np.stack([x, y, z], -1).reshape(-1, 3); T_ = [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(n - 1) for j in range(m - 1)]; T = np.array([[a, b, c] for a, b, c, d in T_] + [[a, c, d] for a, b, c, d in T_]); N = np.zeros_like(P_); F = np.cross(P_[T[:, 1]] - P_[T[:, 0]], P_[T[:, 2]] - P_[T[:, 0]]); [np.add.at(N, T[:, k], F) for k in range(3)]; N = nz(N); s_ = np.sign(N[:, 1].mean()) or 1.; T = T if s_ > 0 else T[:, ::-1]; return Mesh(P_, T, N * s_)

# ================================================================ 203 · half autumn, half snow
def foglia(q, r=.05): a = q.uniform(0, 2 * np.pi); return [(0, 0, r), (r * .5, .004, 0), (0, 0, -r), (-r * .5, .006, 0)]
def foglie(n, dove, seed=0, r=.05, piano=True): # n leaves, one mesh; dove(q, n) -> points
    q = np.random.default_rng(seed); P0 = dove(q, n); a = q.uniform(0, 2 * np.pi, n); k = r * q.uniform(.7, 1.35, n); b = q.uniform(-.5, .5, (n, 2)) if piano else q.uniform(-1.3, 1.3, (n, 2)); V = []
    for u, v in ((0, 1), (.55, .1), (0, -1), (-.55, .1)): x, z = u * k, v * k; V.append(P0 + np.c_[x * np.cos(a) + z * np.sin(a), x * b[:, 0] + z * b[:, 1] + .008, -x * np.sin(a) + z * np.cos(a)])
    m = flat(np.stack(V, 1).reshape(-1, 3), [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)], g=0); m.G = np.repeat(q.integers(0, 3, n), len(m.G) // n).astype(m.G.dtype) if len(m.G) % n == 0 else m.G; return m
FOGLIE = lambda: [mat('flat', a, b, two=1, rim=0) for a, b in (('#e07a2c', '#a84a22'), ('#c84a26', '#8a2c22'), ('#e8b03a', '#b07a28'))]
def volano(C, P_, r, t, cols=(('#e07a2c', '#a84a22'), ('#c84a26', '#8a2c22'), ('#e8b03a', '#b07a28'))): # leaves in the air, each turning on itself
    n = len(P_); i = np.arange(n); a, b = 1.7 * t + 2.1 * i, 2.3 * t + 1.3 * i; U = np.c_[np.cos(a), .5 * np.sin(b), np.sin(a)]; V_ = np.c_[-np.sin(a) * np.cos(b), np.sin(b), np.cos(a) * np.cos(b)]; V_ = V_ / np.linalg.norm(V_, axis=1)[:, None]
    for k, (c, d) in enumerate(cols):
        m = i % 3 == k; p, u, v = P_[m], U[m] * r * .55, V_[m] * r; q = np.stack([p + v, p + u * 1.0 + v * .1, p - v, p - u + v * .1], 1).reshape(-1, 3); j = 4 * np.arange(m.sum())[:, None]; T = np.concatenate([j + [0, 1, 2], j + [0, 2, 3]]).reshape(-1, 3); C.pg.draw(Mesh(q, T), mat('flat', c, d, two=1, rim=0, line=.5))
def libera(C, dove, r=1.7, lar=.62, prima=.75, fino=3.6):
    """who would stand between the camera and what it looks at is not there, for the whole shot. dove(t) -> n x 2 (x, z)"""
    E, A = (np.asarray(v, float) for v in C.x['cam_'][:2]); N = len(E); ok = True
    for i in np.unique(np.linspace(0, N - 1, 5).astype(int)): P_ = np.asarray(dove((C.x['f0'] + i) / 24), float); e, d = E[i][[0, 2]], (A[i] - E[i])[[0, 2]]; L = np.hypot(*d); d = d / max(1e-6, L); q = P_ - e; u = q @ d; ok = ok & (np.hypot(*q.T) > r) & ~((u > 0) & (u < min(L - prima if L > 1.6 else L + .1, fino)) & (np.abs(q[:, 0] * d[1] - q[:, 1] * d[0]) < lar))
    return ok
class Monastero(Luogo):
    """x < 0 is October, x > 0 is January, and the tree stands on the line. The temple is towards -z, the gate towards +z"""
    suolo, sala, hmax, viso = 'pietra', 'aperto', 20, .5
    ORE = dict(sera=dict(sole=(-.72, .34, .52), col=(1.24, .82, .56), z='#4a4a86', h='#f0a070', g='#6a4a5a', fog='#c89a98', shade=(.44, .34, .58), mid=(.92, .74, .72), light=(1.14, .98, .84), fill=.70), notte=dict(sole=(.45, .72, .40), col=(.44, .54, .86), z='#0a1034', h='#28305e', g='#1a1c38', fog='#232a56', shade=(.18, .20, .42), mid=(.42, .45, .72), light=(.68, .70, .90), fill=.42), mattino=dict(sole=(.55, .52, .50), col=(1.18, 1.06, .90), z='#6aa0d8', h='#f8e0c0', g='#8a8a90', fog='#d8dce8', shade=(.52, .52, .74), mid=(.94, .92, .94), light=(1.10, 1.05, .98), fill=.84))
    RK = np.array([0., 0., -.75]) # the rack with the ten rings
    def __init__(s, ora='sera'):
        super().__init__(); s.bordo = lambda z: .16 * np.sin(2.3 * np.asarray(z)) + .10 * np.sin(5.9 * np.asarray(z) + 1) + .05 * np.sin(13. * np.asarray(z)); s.lam = []; s.fila = None; s.capre = []; s.dorm = s.gruppo = False; s.ora = ora; o = s.ORE[ora]; s.sole = o['sole']; s.colsole = o['col']; s.fill = o['fill']; s.sty = dict(line=1.75, hb=.36, hbk=.66, tb=-.14, fw=.38, dot=.30, dotpx=6.5, shade=o['shade'], mid=o['mid'], light=o['light'], rim='#ffd8a8' if ora != 'notte' else '#a8c4ff', rimdir=(-.6, .4, -.5), rimthr=.62, fog0=24, fog1=260, fog=o['fog'], fogmax=.72, vig=.24, sat=1.08, con=1.05); s.cielo = dict(zenith=o['z'], horizon=o['h'], ground=o['g'], clouds=.34, clight='#fff0dc' if ora != 'notte' else '#4a5488', cshade='#a890a8' if ora != 'notte' else '#20264c', cline=.5)
        s.room = lambda p: abs(p[0]) < 10.4 and -8.6 < p[2] < 15; s.suona = lambda t: 0.; s.anelli = True; s.lume = 1.
    def floor(s, x, z):
        X, z = np.asarray(x, float), np.asarray(z, float); y = np.where(z > -5., s.alta(X, z), np.where(z < -7.4, 1.02, np.ceil(np.clip((-5. - z) / .4, 0, 6)) * .17)); return y if np.ndim(x) or z.ndim else float(y)
    def alta(s, x, z): b = s.bordo(z); k = np.clip((x - b) / ((11. - b) / 14), 0, 1); return np.maximum(0., k * (.055 + .05 * np.sin(1.3 * x + .6) * np.cos(1.1 * z) + .02 * np.sin(4 * x + 3 * z)) - .010) # the snow has a thickness: who walks on it stands on it
    @property
    def luci(s):
        n = s.ora == 'notte'
        def f(C): k = float(s.suona(C.t)); return [(q, c, r) for a, b, p, c, r in s.lam if a <= C.t < b for q in [p(C) if callable(p) else p] if q is not None] + ([((-4.2, 3.0, -7.0), np.array([1., .69, .38]) * (.44 if n else 1.), 7.5, dict(tremola=.06)), ((4.2, 3.0, -7.0), np.array([1., .78, .56]) * (.44 if n else 1.), 7.5, dict(tremola=.06))] if s.ora != 'mattino' else []) + ([((0, 1.35, -.45), np.array([.17, .26, .37]) * k, 5.0)] if k > .03 else [])
        return f
    def build(s):
        q = np.random.default_rng(4); ST = PIETRA('#a89a8a', '#8a7c74', '#c4b6a4', (.95, .95)); s.bordo = lambda z: .16 * np.sin(2.3 * np.asarray(z)) + .10 * np.sin(5.9 * np.asarray(z) + 1) + .05 * np.sin(13. * np.asarray(z))
        s.put(box(22, .3, 22, (0, -.3, 6)), ST, flags=2); zs = np.linspace(-5, 15, 121); X = np.stack([s.bordo(zs), np.full(121, 11.)]); k = np.linspace(0, 1, 15)[:, None]; xx = X[0] * (1 - k) + X[1] * k; yy = .055 + .05 * np.sin(1.3 * xx + .6) * np.cos(1.1 * zs) + .02 * np.sin(4 * xx + 3 * zs); yy[0] = .004; NEVE_ = mat('sand', '#eef2fb', '#c4cfe8', '#9fb0d6', p=(.03, 1.6, .2, .6), rim=0); s.put(ground_(xx, yy, np.broadcast_to(zs, xx.shape)), NEVE_, flags=2); s.neve = NEVE_
        s.put(foglie(1500, lambda q, n: (lambda z: np.c_[s.bordo(z) - .02 - 10.6 * q.random(n) ** 1.7, np.full(n, .004), z])(q.uniform(-4.9, 14.5, n)), 2, .055), FOGLIE(), flags=2); s.put(foglie(240, lambda q, n: (lambda z: np.c_[-.1 - 9. * q.random(n), s.floor(0, z) + .004, z])(q.uniform(-8.4, -5.0, n)), 3, .055), FOGLIE(), flags=2)
        s.put(join([stairs(11, 6, .17, .4, (0, 0, -5.0)), box(22, 1.02, 6.0, (0, 0, -10.4)), box(5.5, 1.02, 2.4, (-8.25, 0, -6.2)), box(5.5, 1.02, 2.4, (8.25, 0, -6.2))]), ST, flags=2); s.put(join([box(11, .05, .36, (5.5 * 1, .17 * (i + 1), -5.2 - .4 * i)) if False else box(5.3, .045, .34, (2.72, .17 * (i + 1), -5.2 - .4 * i)) for i in range(6)] + [box(10.6, .06, 2.0, (5.6, 1.02, -8.4)), box(5.4, .06, 2.3, (8.25, 1.02, -6.2))]), NEVE_, flags=2)
        s.put(join([box(3.4, .5, 60, (0, -.5, 45)), box(.35, .9, 60, (1.9, -.5, 45)), box(.35, .9, 60, (-1.9, -.5, 45))]), ST, flags=2)
        # the temple: red columns, a low door, two roofs that turn up at the corners
        RO = mat('wood', '#a8362c', '#7a2428', p=(.09, 0, .9, .004), rim=0); SC = mat('wood', '#5a3a30', '#3c2628', p=(.10, 0, .9, .004), rim=0); BI = mat('sand', '#e8d8b8', '#cdb894', '#b09a7c', p=(.03, 1.4, .2, .3), rim=0); TE = mat('stone', '#3f5a5c', '#2e4448', '#587678', p=(.34, .30, .02, 1., .4, 0, 0, 0), rim=0, black=-3)
        s.put(join([wall((8.6, -9.6), (-8.6, -9.6), 3.6, .3, [(7.4, 9.8, 0, 2.5), (2.6, 4.4, .7, 2.2), (12.8, 14.6, .7, 2.2)], y0=0)]).xf(X4((0, 1.02, 0))), BI); s.put(join([cyl(.17, 3.4, (x, 1.02, -8.7), 12) for x in (-8, -5.2, -2.1, 2.1, 5.2, 8)] + [box(17.2, .26, .24, (0, 4.24, -8.7)), box(17.2, .16, .20, (0, 3.80, -8.7))]), RO); s.put(join([box(1.16, 2.44, .08, (g * .60, 1.02, -9.72)) for g in (1, -1)] + [box(.05, 1.5, .05, (x, 1.72, -9.62)) for x in np.r_[np.linspace(-6.0, -4.2, 8), np.linspace(4.2, 6.0, 8)]] + [box(1.9, .05, .05, (g * 5.1, y, -9.62)) for g in (1, -1) for y in (2.1, 2.7)]), SC)
        def tetto(w, d, y, h, cur=.55): # sides that sag, corners that rise
            u = np.linspace(-1, 1, 29); v = np.linspace(0, 1, 9); U, V_ = np.meshgrid(u, v, indexing='ij'); M = []
            for g in (1, -1): X = U * (w / 2) * (1 - .30 * V_); Z = g * (d / 2) * (1 - V_); Y = y + h * V_ ** 1.35 + cur * np.abs(U) ** 5 * (1 - V_) ** 1.5; M.append(ground_(X, Y, Z))
            for g in (1, -1): a = np.linspace(-1, 1, 15); A, B = np.meshgrid(a, v, indexing='ij'); M.append(ground_(g * (w / 2) * (1 - .30 * B), y + h * B ** 1.35 + cur * (1 - B) ** 1.5 * np.abs(A) ** 3, A * (d / 2) * (1 - B)))
            return join(M + [rope([(x, y + h + .04 + .22 * (abs(x) / (w * .35)) ** 6, 0) for x in np.linspace(-w * .35, w * .35, 15)], .13, 8)])
        for w, d, y, h in ((20.4, 6.6, 4.5, 1.9), (12.6, 4.4, 7.7, 2.0)): T_ = tetto(w, d, y, h); s.put(T_, TE, xf=X4((0, 0, -10.6))); T2 = T_.copy(); f = T2.P[T2.T].mean(1); T2.T = T2.T[f[:, 0] > .02]; T2.G = T2.G[f[:, 0] > .02]; T2.P = (T2.P + [0, .07, 0]).astype('f4'); s.put(T2, NEVE_, xf=X4((0, 0, -10.6)))
        s.put(box(10.4, 1.9, 2.6, (0, 5.9, -10.7)), BI); s.put(join([cyl(.12, 1.5, (x, 6.2, -9.3), 10) for x in np.linspace(-4.9, 4.9, 6)]), RO); LA = join([turned([(.02, 0), (.13, .03), (.18, .16), (.13, .30), (.02, .33)], (x, 3.05, -8.2), 12, g=0) for x in (-4.2, 4.2)] + [rope([(x, 3.38, -8.2), (x, 3.85, -8.3)], .008, 5, g=1) for x in (-4.2, 4.2)]); s.put(LA, [mat('light', '#ff9a4a', glow=.9, line=.5) if s.ora != 'mattino' else mat('flat', '#d8703a', '#a84a2c', rim=0), SC])
        s.put(join([wall((10.7, 15), (10.7, -5), 2.9, .5), wall((-10.7, -5), (-10.7, 15), 2.9, .5), wall((-10.7, 15), (-1.7, 15), 2.9, .5), wall((1.7, 15), (10.7, 15), 2.9, .5)]), BI); s.put(join([box(1.1, .22, 20.6, (g * 10.95, 2.9, 5), taper=.5) for g in (1, -1)] + [box(9.4, .22, 1.1, (g * 6.4, 2.9, 15.25), taper=.6) for g in (1, -1)]), TE); s.put(join([cyl(.2, 4.2, (g * 1.8, 0, 15.2), 12) for g in (1, -1)] + [box(5.0, .28, .34, (0, 3.7, 15.2)), box(4.2, .2, .26, (0, 3.1, 15.2))]), RO)
        # the tree: leaves on one side only
        BA = mat('wood', '#5c4238', '#3e2c2c', p=(.05, 1, .9, .01), rim=0); s.TR = np.array([0., 0., -2.5]); RA = []; PU = []
        def ramo(p, d, l, r, k):
            n = 5; pts = [p]; 
            for i in range(n): d = nz(d + q.normal(0, .16, 3) + np.array([0, .10, 0])); pts.append(pts[-1] + d * l / n)
            RA.append(move(__import__('ink.wear', fromlist=['tube']).tube(np.array(pts), np.linspace(r, r * .55, n + 1), 7), (0, 0, 0))); PU.extend(pts[2:] if k > 1 else [])
            if k < 3: [ramo(pts[-1 - (j % 2)], nz(d + q.normal(0, .62, 3) * [1, .55, 1] + [.18 * np.sign(pts[-1][0] or 1), .08, 0]), l * .72, r * .55, k + 1) for j in range(3)]
        T0 = [np.array(p, float) for p in ((0, -.1, -2.5), (.06, .7, -2.46), (-.05, 1.5, -2.5), (.04, 2.3, -2.55))]; RA.append(__import__('ink.wear', fromlist=['tube']).tube(np.array(T0), np.array([.30, .23, .20, .19]), 10)); [ramo(T0[-1 - (j % 2)], nz(np.array(d, float)), 1.55, .13, 0) for j, d in enumerate(((-1, .55, .3), (1, .5, .2), (-.6, .8, -.5), (.7, .85, -.4), (-.3, .9, .6), (.35, .8, .6)))]; s.put(join([m for m in RA]), BA); PU = np.array(PU); L_ = PU[PU[:, 0] < -.05]; R_ = PU[PU[:, 0] > .10]; s.put(foglie(2600, lambda q, n: L_[q.integers(0, len(L_), n)] + q.normal(0, .17, (n, 3)), 6, .075, False), FOGLIE()); s.put(join([move(ball_((0, 0, 0), 1), tuple(p + [0, .05, 0]), 0, s=np.array([.17, .05, .12]) * k) for p, k in zip(R_[::2], q.uniform(.7, 1.3, len(R_)))]), NEVE_); s.chioma = L_
        # the rack
        s.put(join([box(.07, 1.62, .07, (g * .80, 0, s.RK[2])) for g in (1, -1)] + [box(.07, .06, .55, (g * .80, 0, s.RK[2])) for g in (1, -1)] + [box(1.78, .07, .06, (0, y, s.RK[2])) for y in (1.52, 1.12)] + [cyl(.012, .09, (x, y - .005, s.RK[2] + .02), 7, rot=RX(80)) for x in np.linspace(-.6, .6, 5) for y in (1.50, 1.10)]), SC); s.an = turned([(.058, -.022), (.074, -.022), (.078, 0), (.074, .022), (.058, .022), (.056, 0), (.058, -.022)], (0, 0, 0), 26, rot=RX(90)); s.PA = [np.array([x, y - .062, s.RK[2] + .075]) for y in (1.50, 1.10) for x in np.linspace(-.6, .6, 5)]
        for i, (x, z, r, h) in enumerate(((-70, -95, 46, 44), (-28, -120, 52, 60), (22, -118, 50, 66), (66, -96, 44, 48), (-105, -40, 44, 40), (104, -44, 46, 46), (96, 40, 44, 38), (-98, 44, 44, 34), (0, 120, 60, 36))): s.put(peak(r, h, 20 + i, (x, -14, z)), mat('rock', *(('#b0683c', '#8a4a34', '#d08a50', '#4a2a2a') if x < -10 else ('#d8e0f0', '#a8b6d8', '#f4f8ff', '#5a6488')), scale=5., rim=0))
        G_ = lambda x, z: -9. - .0 * x; s.put(ground(-160, 160, -160, 160, G_, (4, 4)), mat('sand', '#b8a8a0', '#9a8c90', '#7c7078', p=(.05, 1.4, .25, .4), rim=0), flags=2)
        s.put(join([move(bowl(), (2.05 + .22 * (i % 2), s.floor(0, -5.2) * 0 + .17 * 1 + .034 * (j) + .005, -5.24 + .20 * (i // 2)), 30 * j) for i, n in enumerate((7, 9)) for j in range(n)]), mat('flat', '#d8cdb8', '#a89a90', rim=0)) if s.ora != 'mattino' else None
    def persone(s, C):
        q = np.random.default_rng(21); t = C.t; nm = [f'{a}-{b}' for a, b in (('helios', '31m'), ('vrasna', '32f'), ('helios', '45m'), ('doomstadt', '34f'), ('helios', '28f'), ('vrasna', '52m'), ('doomstadt', '41m'), ('helios', '60f'))]; k = dict(cells=(.009, .020, .05)); VI = (3.6, 8.5)
        if s.fila is not None: # two thousand people, one behind the other: round the tree on the side of the leaves, up the steps, in
            n = 96; c = once('fila_203', lambda: Crowd(nm, gait='cammina', n=12, **k)); z0 = 1.0 + .66 * np.arange(n) + q.uniform(-.12, .12, n); x0 = q.uniform(-.55, .55, n); v = .86; z = z0 - v * (t - s.fila); st_ = lambda a, b, w: (lambda u: u * u * (3 - 2 * u))(np.clip((w - a) / (b - a), 0, 1)); X_ = lambda z: x0 * (1 - .4 * w_(z)) - 1.75 * w_(z) - .5 * st_(-3.6, -5.2, z); w_ = lambda z: st_(3.6, 1.2, z) * (1 - st_(-3.4, -5.0, z)); x = X_(z); x2 = X_(z - .2); ok = (z > -9.5) & (z < 58) & libera(C, lambda T: (lambda z_: np.c_[X_(z_), z_])(z0 - v * (T - s.fila)))
            c.__dict__.get('phase') is None and c.place(np.c_[x, 0 * x, z], 180, seed=6); c.draw(C, X=np.c_[x, np.where(z > 15, 0, s.floor(0 * z, z)), z], yaw=np.degrees(np.arctan2(x2 - x, -.2)), near=VI, keep=ok)
        if s.dorm: # asleep along the walls
            n = 22; c = once('dorm_203', lambda: Crowd(nm[:5], do=['dorme'], n=2, **k)); z = np.r_[np.linspace(1.2, 13.4, 11), np.linspace(1.6, 13.0, 11)]; x = np.r_[np.full(11, -9.2), np.full(11, 9.2)] + q.uniform(-.5, .3, n); c.place(np.c_[x, 0 * x + .03, z], np.r_[np.full(11, 88.), np.full(11, 268.)] + q.normal(0, 9, n), seed=2); c.draw(C, near=VI, rate=.08); [C.pg.draw(once('coperta_', lambda: ground_(*(lambda a, b: (a, .30 * np.cos(a / .62 * np.pi / 2) ** .6 * (.75 + .25 * np.cos(3 * b)), b))(*np.meshgrid(np.linspace(-.62, .62, 11), np.linspace(-.85, .85, 9), indexing='ij')))), mat('flat', *(('#7a5a4a', '#4c3a3e'), ('#5a6a7a', '#38445a'), ('#8a7a5a', '#564a44'))[i % 3], rim=0, two=1, hatch=.6), xf=X4((x[i] + (.75 if x[i] < 0 else -.75), 0, z[i]), 90)) for i in range(n)]
        if s.gruppo: # the morning turn: bowls, blankets, breath
            n = 34; c = once('gruppo_203', lambda: Crowd(nm, do=['fermo', 'giunte', 'attesa', 'guarda', 'freddo', 'fermo', 'spalle' if False else 'attesa', 'giunte'], n=8, **k)); x = np.r_[q.uniform(-9, -3.4, 17), q.uniform(3.2, 9, 17)]; z = q.uniform(-3.4, 13, n); c.place(np.c_[x, 0 * x, z], q.uniform(-180, 180, n), seed=9); c.draw(C, near=VI, rate=.10, keep=libera(C, lambda T: np.c_[x, z]))
        if s.capre:
            G_ = once('capra_', lambda: __import__('ink.cresta', fromlist=['bestia']).bestia()); CO = (('#e2d8c6', '#9c8f86'), ('#8a6a52', '#54403a'), ('#d2c0a4', '#8a7a70'), ('#5c4a42', '#352a2c'))
            for j, (x, z, y_) in enumerate(s.capre): u = C.tt * 1.1 + j * 1.7; Y = Y4((x, s.floor(x, z) + (.05 if x > .2 else 0), z), y_ + 3 * np.sin(u * .5), None, s=.92 + .1 * np.sin(j * 3)); m = [mat('flat', *CO[j % 4], rim=0, hatch=.6), mat('flat', '#3a2c28', rim=0)]; C.pg.draw(G_[0], m, xf=Y); C.pg.draw(G_[1], m, xf=Y @ Y4(G_[2], 16 * np.sin(u * .37 + j), RX(7 * np.sin(u * .9) + (0 if j % 2 else 38))))
    def anim(s, C):
        s.persone(C); t = C.tt; q = np.random.default_rng(8); n = 70; v = .5 * (.7 + .6 * q.random(n)); H = 5.2; T_ = np.mod(q.random(n) * H + v * t, H); P_ = np.c_[-9.5 * q.random(n) ** 1.2 - .1 + .5 * np.sin(1.1 * t + 7 * q.random(n)), H - T_, q.uniform(-4.5, 11, n) + .4 * np.cos(.9 * t + 9 * q.random(n))]; volano(C, P_, .055, t); FX.snow(C, (.15, 10.5, 0, 6, -5, 13), 420, 3, .013, .75, (.10, 0, .06))
        k = float(s.suona(C.t))
        if s.anelli:
            for i, p in enumerate(s.PA): w = k * (.75 + .25 * np.sin(23 * t + 1.7 * i)); d = .006 * k * np.array([np.sin(61 * t + i), np.sin(73 * t + 2 * i), 0]); C.pg.draw(s.an, mat('metal', '#5a86b8', '#cfe8ff', '#8ab0d8', '#24324a', p=(.2, .9, .4, 0, 0)) if w < .15 else mat('light', '#9fdcff', glow=.25 + .5 * w, line=.9), xf=X4(p + d, 0, RX(-10 + 2.5 * k * np.sin(37 * t + i))))
            if k > .05: FX.cards(C, np.array(s.PA) + [0, 0, .05], .30 + .08 * k, .30 + .08 * k, FX.GLOW('#c8ecff', '#4aa8ff', .20 * k, .8))

# ================================================================ 204 · forty hives
def arnia(g=0): # on its feet; two handles; groups 0 wood 1 roof 2 dark 3 iron
    return join([box(.50, .27, .42, (0, .12, 0), g=0), box(.50, .20, .42, (0, .395, 0), g=0), box(.52, .02, .44, (0, .385, 0), g=3), box(.60, .055, .54, (0, .60, 0), g=1), box(.36, .020, .05, (0, .125, .21), g=2), box(.42, .02, .12, (0, .10, .25), g=0)] + [box(.05, .12, .05, (a * .21, 0, b * .17), g=0) for a in (1, -1) for b in (1, -1)] + [rope([(a * .25, .42, -.12), (a * .345, .43, -.11), (a * .345, .43, .11), (a * .25, .42, .12)], .016, 7, g=3) for a in (1, -1)])
ARN = lambda c='#e8d8b0', d='#b8a078': [mat('wood', c, d, p=(.10, 0, .9, .004), rim=0), mat('flat', '#8a95a4', '#5e6878', rim=.3), mat('flat', '#1c1618', rim=0), FERRO('#6a7080')]
def ape(): # a bee a hand high: body along +z; groups 0 yellow 1 dark 2 wing
    from .wear import ball
    def B(c, r, q, g): m = ball(c, r, 7, q); m.R = m.P.copy(); m.G[:] = g; return m
    return join([B((0, 0, -.55), .30, (1, .92, 1.5), 0)] + [turned([(.302 * np.sqrt(max(.05, 1 - (z / .45) ** 2)), -.04), (.312 * np.sqrt(max(.05, 1 - (z / .45) ** 2)), .0), (.302 * np.sqrt(max(.05, 1 - (z / .45) ** 2)), .04)], (0, 0, -.55 + z), 16, g=1, rot=RX(90)) for z in (-.28, -.10, .08)] + [B((0, .03, .02), .26, (1, .95, 1), 0), B((0, 0, .36), .17, (1, .95, .85), 1)] + [rope([(a * .06, .10, .48), (a * .14, .24, .62)], .014, 5, g=1) for a in (1, -1)] + [rope([(a * .18, -.10, z), (a * .42, -.12, z * 1.4), (a * .52, -.34, z * 1.7)], .022, 5, g=1) for a in (1, -1) for z in (.14, 0, -.14)]), flat([(0, 0, 0), (.62, .10, -.26), (.78, .10, -.52), (.58, .08, -.72), (.18, .02, -.34)], [(0, 1, 2, 3, 4), (4, 3, 2, 1, 0)])
class Valle(Luogo):
    """a green place between two worlds that have not noticed it. The gate is towards +z; forty hives in five rows; a dog"""
    suolo, sala, hmax, viso = 'erba', 'aperto', 20, .55; colsole = (1.26, 1.10, .84); sole = (.60, .50, .58)
    sty = dict(line=1.7, hb=.30, hbk=.62, tb=-.18, fw=.38, dot=.24, dotpx=6.5, shade=(.44, .50, .68), mid=(.94, .92, .86), light=(1.14, 1.06, .92), rim='#ffe8b0', rimdir=(.6, .4, .5), rimthr=.64, fog0=30, fog1=340, fog='#e8e4c8', fogmax=.6, vig=.20, sat=1.10, con=1.04); cielo = dict(zenith='#5aa4dc', horizon='#fbeecb', ground='#7a9a58', clouds=.34, clight='#ffffff', cshade='#b8c4d8', cline=.5, haze=.5, hazedir=(.6, .6), hazew=.9, hazecol='#ffe8b0')
    COL = (-8.6, -6.2, -3.8, -1.6, 1.6, 3.8, 6.2, 8.6); FILE = (-1.5, -4.3, -7.1, -9.9, -12.7); NUOVA = (3.8, .9) # the hive that must be moved goes there
    def __init__(s): super().__init__(); s.fill = .86; s.cancello = lambda t: 0.; s.cane = None; s.mossa = (1.6, -1.5); s.arnia = lambda C: None
    def floor(s, x, z):
        X, Z = np.asarray(x, float), np.asarray(z, float); r = np.sqrt(X ** 2 * .8 + (Z + 4) ** 2); y = .02 * np.sin(1.7 * X) * np.cos(1.3 * Z) + 5.5 * st_((r - 22) / 46) ** 1.4 * (1 + .35 * np.sin(.11 * X + 1) * np.cos(.09 * Z)); return y if np.ndim(x) or np.ndim(z) else float(y)
    def build(s):
        q = np.random.default_rng(3); V_ = mat('sand', '#86ac50', '#6a9244', '#4f7638', p=(.07, 1.6, .35, 1.1), rim=0); xs = fan(-120, 120, 60, 14) if False else np.unique(np.r_[np.linspace(-120, -16, 27), np.linspace(-16, 16, 49), np.linspace(16, 120, 27)]); zs = np.unique(np.r_[np.linspace(-120, -20, 27), np.linspace(-20, 14, 53), np.linspace(14, 110, 25)]); s.put(land(xs, zs, s.floor), V_, flags=2); s.put(land(np.linspace(-.75, .75, 7), np.linspace(-15, 40, 90), lambda x, z: s.floor(x, z) + .012 + .075 * st_((z - 11) / 4)), mat('sand', '#c8a870', '#ac8c5c', '#8a6e48', p=(.06, 1.6, .3, .8), rim=0), flags=2)
        CO = (('#e8d8b0', '#b8a078'), ('#a8c4c8', '#7c9aa4'), ('#e0b46a', '#b08648'), ('#d8a088', '#a87464')); s.CO = CO
        for i, z in enumerate(s.FILE):
            for j, x in enumerate(s.COL):
                if (x, z) != s.mossa: s.put(arnia(), ARN(*CO[(i * 3 + j) % 4]), xf=X4((x, s.floor(x, z), z), q.uniform(-5, 5)))
        W_ = WOOD('#a88a64', '#7c6248'); P_ = [x for x in np.arange(-15, 15.1, 1.5) if abs(x) > 1.0]; s.put(join([box(.11, 1.12, .11, (x, s.floor(x, 6.) - .05, 6.), q.uniform(-4, 4)) for x in P_] + [box(1.58, .085, .035, ((a + b) / 2, h + q.uniform(-.02, .02), 6.05), r=RZ(q.uniform(-1.2, 1.2))) for a, b in zip(P_, P_[1:]) if b - a < 1.6 for h in (.38, .80)] + [box(.15, 1.45, .15, (g * .95, -.05, 6.)) for g in (1, -1)]), W_); s.anta = join([box(1.66, .09, .04, (.83, h, 0)) for h in (.22, .62, 1.0)] + [box(.09, .92, .045, (x, .16, .01)) for x in (.05, .83, 1.61)] + [box(.08, 1.72, .035, (.83, .58, .03), r=RZ(62), base=True) if False else rope([(.06, .22, .03), (1.6, 1.04, .03)], .034, 5)])
        s.put(join([crate_((2.15, 0, 4.75), 8, .62), crate_((2.75, 0, 4.9), -6, .56)]), W_); s.vas = turned([(0, 0), (.042, 0), (.046, .01), (.046, .085), (.036, .098), (.036, .104)], (0, 0, 0), 18); s.tappo = cyl(.040, .022, (0, .098, 0), 18); s.MV = [mat('flat', '#f0a828', '#c0701c', gloss=.8, rim=.4), mat('flat', '#d8c4a0', '#a08a70', rim=0)]; [s.put(s.vas if k == 0 else s.tappo, s.MV[k], xf=X4((2.0 + .12 * (i % 3), .56, 4.68 + .12 * (i // 3)))) for i in range(6) for k in (0, 1)]
        s.put(join([box(5.2, 2.6, 4.2, (-13.5, -.1, -17)), prism([(-3.0, -2.6), (3.0, -2.6), (3.0, 2.6), (-3.0, 2.6)], 1.7, (-13.5, 2.5, -17), top=.12)]), PIETRA('#d0c0a4', '#b0a08a', '#e4d8bc', (.5, .3))); s.put(join([box(.95, 1.95, .1, (-12.6, -.1, -14.87)), box(.7, .7, .1, (-14.6, .95, -14.87))]), WOOD('#5c7a8a', '#3e5664')); F_ = [fronda(i) for i in range(3)]; VE = mat('flat', '#6a9c44', '#46743a', rim=0, hatch=.4); VF = mat('flat', '#d8dce0', '#a0a8bc', rim=0)
        for i, (x, z, k) in enumerate(((-18, -12, .34), (17, -17, .40), (21, -3, .32), (-21, 2, .30), (-9, -24, .38), (8, -26, .36), (-26, -22, .5), (28, -24, .5), (14, 14, .30), (-15, 15, .32))): y = s.floor(x, z); s.put(cyl(.9 * k, 13 * k, (x, y - .2, z), 9, r2=.4 * k), WOOD('#7a5a44', '#543c34')); s.put(F_[i % 3], VE, xf=X4((x, y - .6, z), 50 * i, s=k))
        FI = [( .9, .72, .20), (.95, .95, .92), (.62, .42, .80)]; n = 900; x, z = q.uniform(-16, 16, n), q.uniform(-20, 14, n); m = np.abs(x) > 1.0; x, z = x[m], z[m]; H_ = q.uniform(.16, .34, len(x)); s.erba = flat(np.stack([np.stack([x - .012, s.floor(x, z), z], 1), np.stack([x + .012, s.floor(x, z), z], 1), np.stack([x + q.normal(0, .05, len(x)), s.floor(x, z) + H_, z + q.normal(0, .05, len(x))], 1)], 1).reshape(-1, 3), [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(x))]); s.put(s.erba, mat('flat', '#5c8a3c', '#416a34', two=1, rim=0, line=0)); s.fior = np.r_[np.c_[x, s.floor(x, z) + H_, z][::3], (lambda c, d: np.c_[c[:, 0] + d[:, 0], s.floor(c[:, 0] + d[:, 0], c[:, 1] + d[:, 1]) + q.uniform(.06, .20, len(c)), c[:, 1] + d[:, 1]])(np.repeat(np.c_[q.uniform(-14, 14, 34), q.uniform(-14, 12, 34)], 18, 0), q.normal(0, .55, (34 * 18, 2)))]; s.fior = s.fior[np.abs(s.fior[:, 0]) > .95]; QF = []
        for i, p in enumerate(s.fior): # five petals and a heart, each looking somewhere else
            r = RZ(q.uniform(-28, 28)) @ RX(q.uniform(-28, 28)); k = q.uniform(.028, .046); a0 = q.uniform(0, 72); c_ = np.radians(a0 + 72 * np.arange(5)); P5 = [p + r @ (k * np.array(v)) for A in c_ for v in ((.18 * np.cos(A), 0, .18 * np.sin(A)), (.75 * np.cos(A - .42), .12, .75 * np.sin(A - .42)), (1.05 * np.cos(A), .16, 1.05 * np.sin(A)), (.75 * np.cos(A + .42), .12, .75 * np.sin(A + .42)))]; m = flat(P5 + [p + r @ (k * np.array([.30 * np.cos(b), .06, .30 * np.sin(b)])) for b in np.arange(6) * np.pi / 3], [(4 * j, 4 * j + 1, 4 * j + 2, 4 * j + 3) for j in range(5)] + [(20, 21, 22, 23), (20, 23, 24, 25)]); m.G[:] = i % 3; m.G[-4:] = 3; QF.append(m)
        s.put(join(QF), [mat('flat', '#f6d23c', '#c8942c', two=1, rim=0, line=.5), mat('flat', '#fbfaf4', '#c0c4d8', two=1, rim=0, line=.5), mat('flat', '#a878d0', '#6c4c9c', two=1, rim=0, line=.5), mat('flat', '#e8a02c', '#a8641c', two=1, rim=0, line=0)])
        s.apina, s.apala = ape(); s.A = [mat('flat', '#f0b428', '#b07a1c', rim=.4), mat('flat', '#241a18', rim=.3), None]
        for i, (x, z, r, h) in enumerate(((-150, -120, 80, 46), (-60, -190, 90, 60), (70, -190, 95, 56), (165, -110, 80, 48), (190, 40, 80, 40), (-190, 30, 80, 42))): s.put(peak(r, h, 40 + i, (x, -6, z)), mat('rock', '#8aa87c', '#6c8a6a', '#a8c494', '#3c4c44', scale=9., rim=0))
    def ape(s, C, X, sc=.012, ali=True): # one bee on a finger or in the air: X (4x4), sc = half its length in metres
        C.pg.draw(s.apina, [s.A[0], s.A[1], s.A[1]], xf=X @ X4((0, 0, 0), s=sc)); f = 24 * np.sin(C.tt * 60) * ali; [C.pg.draw(s.apala, mat('glass' if False else 'flat', '#e8f0ff', '#c8d4ec', two=1, rim=0, line=.4), xf=X @ X4((a * .10 * sc, .26 * sc, .05 * sc), 0, (np.diag([a, 1., 1.]) @ RZ(18 + f)), s=sc)) for a in (1, -1)]
    def anim(s, C):
        t = C.tt; q = np.random.default_rng(6); H = np.array([(x, z) for z in s.FILE for x in s.COL]); n = 420; h = H[q.integers(0, len(H), n)]; a, r, w, y0 = q.uniform(0, 6.28, n), .25 + 1.3 * q.random(n) ** 1.6, q.uniform(1.2, 3.4, n) * np.sign(q.random(n) - .5), q.uniform(.15, 1.5, n); P_ = np.c_[h[:, 0] + r * np.cos(a + w * t) + .10 * np.sin(7 * t + a), y0 + .16 * np.sin(2.1 * w * t + a), h[:, 1] + r * np.sin(a + w * t) * .8 + .10 * np.cos(6 * t + a)]; dd = np.linalg.norm(P_ - C.eye, axis=1); FX.cards(C, P_[dd > 3.2], .013, .010, mat('flat', '#8a5a14', '#4a3010', two=1, line=0, rim=0))
        for i in np.nonzero((dd <= 3.2) & (dd > .55))[0]: b_ = a[i] + w[i] * t; X_ = X4(tuple(P_[i]), float(np.degrees(np.arctan2(-np.sin(b_) * np.sign(w[i]), .8 * np.cos(b_) * np.sign(w[i]))))); s.ape(C, X_, .0085)
       
        g = float(s.cancello(C.t)); C.pg.draw(s.anta, WOOD('#a88a64', '#7c6248'), xf=X4((-.86, 0, 6.0), g))
        if s.cane: cane_(C, s)
CANE = [mat('flat', '#a9713e', '#74482c', rim=.5, hatch=.7), mat('flat', '#f2e8d8', '#b8a898', rim=.3, hatch=.5), mat('flat', '#5a3828', '#38221c', rim=.3, hatch=.6), mat('flat', '#1c1416', rim=0, gloss=.6), mat('flat', '#b8403a', '#7a2628', rim=0)] # 0 coat 1 white 2 ears 3 nose, eyes 4 collar
def cane_parti(): # a shepherd's dog, pieces that turn round their own origin; the snout towards +z
    from .wear import tube
    B = lambda c, r, q=(1, 1, 1), g=0: _B(c, r, q, g); T = lambda P_, R_, g=0: (lambda m: (m.G.__setitem__(slice(None), g), m)[1])(tube(np.array(P_, float), np.array(R_, float), 11))
    corpo = join([T([(0, .00, -.36), (0, .015, -.28), (0, .00, -.12), (0, -.01, .06), (0, .005, .20), (0, .03, .30), (0, .05, .345)], [.045, .105, .108, .124, .138, .112, .060]), B((0, -.055, .235), .098, (.92, 1.05, .95), 1)] + [B((g * .058, .0, -.265), .082, (.72, 1.12, 1.0)) for g in (1, -1)] + [B((g * .070, .0, .205), .074, (.62, 1.3, .95)) for g in (1, -1)] + [T([(0, .05, .27), (0, .13, .35), (0, .20, .405)], [.092, .078, .068]), T([(0, .085, .325), (0, .092, .33)], [.090, .089], 4)])
    testa = join([B((0, .015, .02), .076, (.94, .92, 1.08)), T([(0, .005, .06), (0, -.010, .115), (0, -.016, .165)], [.050, .036, .026], 1), B((0, -.004, .176), .0165, (1.1, .85, .8), 3), T([(0, .062, .04), (0, .045, .085), (0, .020, .12)], [.013, .011, .007], 1)] + [B((g * .0345, .030, .078), .0105, (1, 1.1, .7), 3) for g in (1, -1)]); orecchio = lambda g: sheet([(0, .0, .024), (0, .0, -.034), (g * .046, -.088, -.018), (g * .044, -.088, .018)], (5, 5), 2, .010)
    su = lambda r0, r1, L: T([(0, 0, 0), (0, -L * .5, 0), (0, -L, 0)], [r0, (r0 + r1) * .5, r1]); zampa = join([T([(0, 0, 0), (0, -.10, 0), (0, -.205, 0)], [.024, .019, .018]), B((0, -.212, .018), .026, (.95, .62, 1.35), 1)]); return dict(corpo=corpo, testa=testa, orecchi=[orecchio(1), orecchio(-1)], ant=su(.043, .025, .215), post=su(.062, .028, .205), zampa=zampa, coda=[T([(0, 0, 0), (0, .03, -.06), (0, .075, -.11)], [.022, .030, .032]), T([(0, 0, 0), (0, .055, -.035), (0, .105, -.03)], [.032, .030, .010], 1)])
def cane_(C, s):
    """s.cane(t) -> dict(x, z, yaw, stato: corsa sta seduto giace, testa=(yaw, pitch), coda=degrees, y)"""
    d = s.cane(C.t)
    if d is None: return
    P_ = once('cane_', cane_parti); t = C.tt; e = d.get('stato', 'sta'); W = X4((d['x'], s.floor(d['x'], d['z']) + d.get('y', 0), d['z']), d['yaw']); pg = C.pg; w = 2 * np.pi * 2.6 * t; H, pit = .455, 0.
    if e == 'corsa': H += .045 * np.sin(w + .6); pit = 7 * np.sin(w - .4)
    if e == 'seduto': H, pit = .300, -47.
    if e == 'giace': H, pit = .150, 0.
    B_ = W @ X4((0, H, -.10 if e == 'seduto' else 0), 0, RX(pit)); br = 1 + .012 * np.sin(2.6 * t * (3 if e != 'giace' else 1)); pg.draw(P_['corpo'], CANE, xf=B_ @ np.diag([br, br, 1, 1])); hy, hp = d.get('testa', (0, 0)); N_ = B_ @ X4((0, .225, .425)); N_[:3, :3] = W[:3, :3] @ RY(hy) @ RX(hp + (4 * np.sin(w) if e == 'corsa' else 1.5 * np.sin(2.6 * t))); pg.draw(P_['testa'], CANE, xf=N_)
    for g, m in zip((1, -1), P_['orecchi']): pg.draw(m, CANE, xf=N_ @ X4((g * .058, .062, .0), 0, RZ(g * (10 + (16 * np.sin(w + 1) if e == 'corsa' else 2 * np.sin(3 * t))))))
    c = d.get('coda', 20) * np.sin(2 * np.pi * 2.9 * t); K = B_ @ X4((0, .035, -.355), 0, RX(-pit * .9) @ RY(c)); pg.draw(P_['coda'][0], CANE, xf=K); pg.draw(P_['coda'][1], CANE, xf=K @ X4((0, .075, -.11), 0, RY(c * .7)))
    for i, (g, zz, m) in enumerate(((1, .20, 'ant'), (-1, .20, 'ant'), (1, -.255, 'post'), (-1, -.255, 'post'))):
        r = (B_ @ np.array([g * .078, -.045, zz, 1.]))[:3]; f = zz > 0
        if e == 'corsa': u = w + (0 if f else 2.5) + .45 * (g > 0); a, b = 44 * np.sin(u) - (4 if f else -6), (34 * np.clip(np.sin(u + 1.9), 0, 1) if f else -40 * np.clip(np.sin(u + 1.7), 0, 1) - 12)
        elif e == 'seduto': a, b = (3, 0) if f else (-82, 96)
        elif e == 'giace': a, b = (-66, -22) if f else (-78, 150)
        else: a, b = (2, -2) if f else (14, -26)
        U = np.eye(4); U[:3, :3] = W[:3, :3] @ RX(a); U[:3, 3] = r; L = .215 if f else .205; V = np.eye(4); V[:3, :3] = W[:3, :3] @ RX(a + b); V[:3, 3] = (U @ np.array([0, -L, 0, 1.]))[:3]
        if e in ('sta', 'seduto') and (f or e == 'sta'): V[1, 3] = max(V[1, 3], .232 * np.cos(np.radians(a + b)) + W[1, 3])
        pg.draw(P_[m], CANE, xf=U); pg.draw(P_['zampa'], CANE, xf=V)

# ================================================================ 205 · an office made of glass, above everybody
class Vetro(Luogo):
    """Fisk stands with his back to the city (-z), whoever wants something stands in front. A lamp, a box of cards"""
    suolo, sala, hmax, viso = 'legno', 'studio', 9, 0.; sole = (-.45, .50, -.62); colsole = (.30, .36, .66)
    sty = dict(line=1.75, hb=.56, hbk=.82, tb=-.04, fw=.40, dot=.40, dotpx=6.5, shade=(.17, .19, .36), mid=(.60, .58, .72), light=(1.12, 1.0, .84), rim='#7fb0ff', rimdir=(-.5, .4, -.7), rimthr=.50, fog0=60, fog1=620, fog='#2c2a5a', fogmax=.80, vig=.32, sat=1.10, con=1.10); cielo = dict(zenith='#0e1238', horizon='#7a4a78', ground='#1c1c40', clouds=.36, clight='#a0688a', cshade='#2c2850', cline=.5)
    floor = staticmethod(zero)
    def __init__(s): super().__init__(); s.fill = .46; s.room = lambda p: abs(p[0]) < 4.8 and -3.9 < p[2] < 4.6 and p[1] < 3.2; s.scatola = True
    @property
    def luci(s): return lambda C: [((.72, 1.45, -1.50), '#ffd49a', 5.6), ((0, 3.0, 1.6), '#8a7aa8', 5.5), ((-3.6, 2.4, -3.0), '#6a8aff', 6.)]
    def build(s):
        s.put(box(10.4, .3, 9.4, (0, -.3, .3)), mat('stone', '#2a2c3c', '#232534', '#363a4e', p=(1.3, 1.3, .006, .4, .1, 0, 0, 0), rim=0, black=-3, gloss=.8), flags=2); s.put(box(5.6, .012, 4.0, (0, 0, -.6)), mat('flat', '#5c2430', '#401a28', rim=0), flags=2); s.put(box(10.4, .3, 9.4, (0, 3.45, .3)), mat('flat', '#3a3850', '#28273c', rim=0)); T_ = mat('metal', '#23242e', '#7c88a8', '#4a5068', '#101118', p=(.3, .8, .3, 0, 0))
        s.put(join([box(.07, 3.45, .12, (x, 0, -4.35)) for x in np.linspace(-5.1, 5.1, 7)] + [box(.12, 3.45, .07, (g * 5.15, 0, z)) for g in (1, -1) for z in np.linspace(-4.3, 4.9, 6)] + [box(10.3, .10, .14, (0, y, -4.35)) for y in (.0, 3.36)] + [box(.14, .10, 9.3, (g * 5.15, y, .3)) for g in (1, -1) for y in (.0, 3.36)] + [box(10.3, .05, .06, (0, 1.02, -4.35))]), T_); s.put(join([wall((5.2, 5.0), (-5.2, 5.0), 3.5, .2, [(4.3, 6.1, 0, 2.7)])]).xf(X4((0, 0, 0))), mat('wood', '#5a3c34', '#3e2a2c', p=(.6, 1, .9, .004), rim=0)); s.put(box(1.8, 2.7, .1, (0, 0, 5.05)), WOOD('#3c2a2c', '#2a1e24'))
        LE = mat('wood', '#6a3c2c', '#472826', p=(.24, 0, .9, .004), rim=.3, gloss=.5); s.put(join([box(2.5, .07, 1.10, (0, .74, -1.45)), box(.62, .74, .96, (-.88, 0, -1.45)), box(.62, .74, .96, (.88, 0, -1.45)), box(1.2, .52, .04, (0, .20, -1.02))]), LE); s.put(join([box(2.56, .02, 1.16, (0, .805, -1.45))]), mat('flat', '#2c3a34', '#1e2826', gloss=.5, rim=0)); s.put(join([cyl(.09, .02, (.86, .825, -1.62), 14), cyl(.012, .30, (.86, .84, -1.62), 8), turned([(.16, 0), (.10, .12), (.03, .15)], (.86, 1.10, -1.62), 16)]), mat('metal', '#a8803c', '#ffe8a0', '#d8b060', '#3a2a1c', p=(.3, .9, .3, 0, 0))); s.put(turned([(.0, 0), (.15, 0)], (.86, 1.102, -1.62), 16), WARML)
        s.put(join([box(1.05, .16, .85, (0, .40, -2.85)), box(1.05, 1.0, .18, (0, .55, -3.28), r=RX(-6)), box(.16, .28, .80, (.52, .50, -2.85)), box(.16, .28, .80, (-.52, .50, -2.85)), box(.7, .40, .6, (0, 0, -2.9))]), mat('flat', '#3c2630', '#281a24', rim=.3))
        s.sc_ = join([box(.46, .012, .26, (0, 0, 0)), box(.46, .13, .012, (0, 0, .125)), box(.46, .13, .012, (0, 0, -.125)), box(.012, .13, .26, (.225, 0, 0)), box(.012, .13, .26, (-.225, 0, 0))]); q = np.random.default_rng(2); s.schede = join([box(.0022, .125 + .010 * (i % 7 == 0) + q.uniform(-.002, .003), .225, (-.205 + .0052 * i, .012, q.uniform(-.004, .004)), g=int(i % 7 == 0), r=RZ(q.uniform(-7, -3)), base=False) for i in range(78)]); s.SP = np.array([-.34, .826, -1.36])
        # the city, lit; five streets that meet under the window
        B, W_ = [], []; k = 0
        for x in np.arange(-190, 191, 24.):
            for z in np.arange(-300, 40, 26.):
                if abs(x) < 16 and z > -60 and z > -20 or (abs(x) < 13 and z > -40): continue
                if min(abs(x - .45 * (z + 60)), abs(x + .5 * (z + 60)), abs(x)) < 8.5 and z < -30: continue
                h = q.uniform(-34, -6) + (z < -110) * q.uniform(0, 34) + (abs(x) > 60) * q.uniform(0, 12); b, w = palazzo(x + q.uniform(-2, 2), z + q.uniform(-2, 2), q.uniform(14, 20), q.uniform(14, 20), h, k, .36, -92, 2.6, 3.4, 'SWE' if True else ''); B.append(b); W_ += w; k += 1
        s.put(join(B), mat('stone', '#39365e', '#2c2a4c', '#4a4876', p=(2.6, 3.4, .06, .5, .1, 0, 0, 0), rim=0, black=-3)); W_ = np.array(W_); i = q.random(len(W_)); s.put(luci_(W_[i < .72]), mat('light', '#ffcf80', glow=.75, line=0)); s.put(luci_(W_[(i >= .72) & (i < .92)]), mat('light', '#ffe8c0', glow=.8, line=0)); s.put(luci_(W_[i >= .92]), mat('light', '#8fd0ff', glow=.8, line=0)); s.put(ground(-320, 320, -420, 200, lambda x, z: 0 * x - 92, (4, 4)), mat('flat', '#2a2646', '#1e1c38', rim=0, line=0)); ST_ = []
        for a, b in ((.45, 1), (-.5, 1), (0, 1)): ST_ += [[(a * (z + 60) + g * 3.4 - .5, -91.5, z), (a * (z + 60) + g * 3.4 + .5, -91.5, z), (a * (z + 60) + g * 3.4 + .5, -91.5, z - 1.6), (a * (z + 60) + g * 3.4 - .5, -91.5, z - 1.6)] for z in np.arange(-30, -400, -5.) for g in (1, -1)]
        s.put(luci_(ST_), mat('light', '#ffa850', glow=.9, line=0))
    def anim(s, C):
        if s.scatola: X = X4(s.SP, 6); C.pg.draw(s.sc_, WOOD('#7a5638', '#543a2c'), xf=X); C.pg.draw(s.schede, [mat('flat', '#e8dcc0', '#b8a890', rim=0), mat('flat', '#c8503c', '#8c3430', rim=0)], xf=X)
        pg = C.pg; pg.draw(once('vetro_f', lambda: join([box(10.2, 3.3, .01, (0, .06, -4.37))])), mat('flat', '#8fb0e0', '#6a88c0', alpha=.06, line=0, rim=0)) if False else None

# ================================================================ 206 · inside a water tank, over the roofs, down an alley
CITTA = dict(sty=dict(line=1.75, hb=.46, hbk=.76, tb=-.10, fw=.40, dot=.36, dotpx=6.5, shade=(.56, .44, .78), mid=(.92, .76, .90), light=(1.18, 1.00, .92), rim='#ff9ac0', rimdir=(-.6, .4, -.5), rimthr=.56, fog0=26, fog1=260, fog='#6a4a86', fogmax=.80, vig=.28, sat=1.14, con=1.08), cielo=dict(zenith='#2a2a68', horizon='#f0807a', ground='#3a2a58', clouds=.40, clight='#ffb0a0', cshade='#5a4488', cline=.5, haze=.6, hazedir=(-1, -.3), hazew=.9, hazecol='#ff9a78'))
MATT = lambda k=0: PIETRA(*(('#8a5a5e', '#6c444e', '#a87274'), ('#7a6c8c', '#5e5274', '#968aa8'), ('#a08a7c', '#7c6a68', '#bca696'), ('#5e6a8c', '#465070', '#7c88a8'))[k % 4], (.62, .30))
class Cisterna(Luogo):
    """round, of wood, empty: three camp beds, a hanging lamp, a hatch in the lid, the mouth of a pipe in the floor"""
    suolo, sala, hmax, viso, RA, H = 'legno', 'cabina', 6, 0., 2.75, 3.05; sole = (.12, .98, .10); colsole = (.42, .36, .62)
    sty = {**CITTA['sty'], 'fog0': 9, 'fog1': 80, 'fog': '#2a2038', 'rimdir': (.2, .9, -.2), 'vig': .36}; cielo = CITTA['cielo']; BUCO, TUBO = (.35, -.30), (1.55, -1.35)
    floor = staticmethod(zero)
    def __init__(s): super().__init__(); s.fill = .50; s.room = lambda p: p[0] ** 2 + p[2] ** 2 < 2.45 ** 2 and .1 < p[1] < 2.95; s.dondola = lambda t: 0.; s.botola = lambda t: 0.; s.rotta = lambda t: False
    def lume(s, t): a = np.radians(float(s.dondola(t))); return np.array([-.55 + .95 * np.sin(a), 3.02 - .95 * np.cos(a), .15 + .25 * np.sin(a * .7)])
    @property
    def luci(s): return lambda C: [(tuple(s.lume(C.t) - [0, .10, 0]), np.array([.66, .50, .31]), 6.2, dict(tremola=.03)), ((s.BUCO[0], 2.75, s.BUCO[1]), '#b88ad8', 3.6)]
    def build(s):
        n = 26; a = np.linspace(0, 2 * np.pi, n + 1); LE = mat('wood', '#8a5c44', '#5e3c36', p=(.09, 1, .9, .006), rim=0); D_ = []; r = s.RA
        for i in range(n): p0, p1 = (r * np.cos(a[i + 1]), r * np.sin(a[i + 1])), (r * np.cos(a[i]), r * np.sin(a[i])); D_.append(wall(p0, p1, s.H, .06))
        s.put(join(D_), LE); s.put(join([rope([(r * .992 * np.cos(q), h, r * .992 * np.sin(q)) for q in np.linspace(0, 2 * np.pi, 40)], .022, 6) for h in (.42, 1.35, 2.35)]), FERRO('#5a5460')); s.put(join([box(.27, .05, 6.0, (x, -.05, 0)) for x in np.arange(-2.84, 2.9, .28)]), mat('wood', '#745040', '#50363a', p=(.28, 0, .9, .004), rim=0), flags=2)
        b = np.linspace(0, 2 * np.pi, 33); hx, hz = s.BUCO; O_ = np.c_[(r + .1) * np.cos(b), np.full(33, s.H), (r + .1) * np.sin(b)][:-1]; I_ = np.c_[hx + .43 * np.cos(b), np.full(33, s.H), hz + .43 * np.sin(b)][:-1]; I2 = I_ + [0, .10, 0]; s.put(flat(np.r_[O_, I_, I2], [(i, (i + 1) % 32, 32 + (i + 1) % 32, 32 + i) for i in range(32)] + [(32 + i, 32 + (i + 1) % 32, 64 + (i + 1) % 32, 64 + i) for i in range(32)]), mat('wood', '#6a4838', '#48302f', p=(.30, 1, .9, .004), rim=0, two=1)); s.put(join([box(.12, .16, 5.2, (x, s.H - .16, 0)) for x in (-1.35, 1.45)]), LE); s.lid = join([cyl(.47, .05, (0, 0, .47), 20), box(.08, .04, .7, (0, .05, .47))])
        tx_, tz = s.TUBO; s.put(join([turned([(.50, 0), (.50, .30), (.44, .34), (.40, .30), (.40, .02)], (tx_, 0, tz), 24), rope([(tx_ - .50, .16, tz), (tx_ - .62, .16, tz)], .05, 6)]), FERRO('#6a5c5c', '#d8b89a')); s.put(cyl(.40, .004, (tx_, .03, tz), 20), BLACK); s.coper = join([cyl(.50, .05, (0, 0, 0), 22), rope([(-.16, .05, 0), (-.10, .14, 0), (.10, .14, 0), (.16, .05, 0)], .018, 6)])
        BR = [mat('wood', '#7a5442', '#523638', p=(.1, 0, .9, .004), rim=0), mat('flat', '#8a92b0', '#5e6488', rim=0), mat('flat', '#b8a080', '#86705e', rim=0)]; [s.put(branda(at, yw, i, 0), BR) for i, (at, yw) in enumerate((((-1.75, 0, -1.25), 40), ((-1.90, 0, 1.05), 118), ((1.95, 0, .95), 62)))]; s.TAV = np.array([-.55, 0, .15]); s.put(join([crate_((-.55, 0, .15), 12, .62)]), WOOD('#a87a4c', '#7a5438')); s.SEDI = ((-.55, -.62, 0.), (-.55, .92, 180.)); [s.put(cyl(.19, .42, (x, 0, z), 14, r2=.17), FERRO('#7a6a5a')) for x, z, _ in s.SEDI]; s.put(join([ball_((.95 + .09 * i, .05, .35 + .07 * (i % 2)), .045) for i in range(3)]), mat('flat', '#f0902c', '#c0601c', rim=.3))
        W_ = MATT(1); s.put(join([box(.24, 1.9, .24, (0, 0, 0))]).xf(X4((60, 0, 60))), W_)
        s.lampada = join([turned([(.15, 0), (.06, .11), (.02, .14)], (0, 0, 0), 16, g=0), cyl(.045, .07, (0, -.05, 0), 10, g=1)]); s.put(box(9, .1, 9, (0, 9, 0)), mat('flat', '#8a5a9a', '#6a4488', rim=0, line=0)) if False else None
    def anim(s, C):
        L_ = s.lume(C.t); a = -float(s.dondola(C.t)); C.pg.draw(s.lampada, [FERRO('#4a5a5c'), mat('light', '#ffe2a0', glow=1.1, line=.5)], xf=X4(L_, 0, RZ(-a))); C.pg.draw(rope([tuple(L_ + [0, .13, 0]), (-.55, 3.04, .15)], .009, 6), SOOT); FX.cards(C, (L_ - [0, .04, 0])[None], .9, .9, FX.GLOW('#ffe0a0', '#ff9a3c', .40, .7)); b = float(s.botola(C.t)); s.rotta(C.t) or C.pg.draw(s.lid, WOOD('#7a5442', '#523638'), xf=X4((s.BUCO[0], s.H + .12, s.BUCO[1] - .47), 0, RX(-b))); q = np.random.default_rng(3); m = 40; P_ = np.c_[s.BUCO[0] + q.normal(0, .22, m), np.mod(q.uniform(0, 3, m) - .06 * C.tt, 3.), s.BUCO[1] + q.normal(0, .22, m)]; FX.cards(C, P_, .006, .006, mat('light', '#e8d0ff', line=0), alpha=.6)

def cisterna_(): # the same tank seen from outside, on its legs: 0 wood 1 iron
    r, h = 2.9, 3.2; return join([turned([(r, 1.5), (r, 1.5 + h)], n=36, g=0), turned([(r + .16, 1.5 + h), (.55, 1.5 + h + .55), (.55, 1.5 + h + .62)], n=30, g=0)] + [rope([((r + .01) * np.cos(q), 1.5 + y, (r + .01) * np.sin(q)) for q in np.linspace(0, 2 * np.pi, 40)], .035, 6, g=1) for y in (.35, 1.3, 2.3, 3.0)] + [box(.18, 1.5, .18, (x, 0, z), g=1) for x in (-1.9, 1.9) for z in (-1.9, 1.9)] + [box(4.6, .16, .16, (0, 1.36, z), g=1) for z in (-1.9, 1.9)] + [box(.16, .16, 4.6, (x, 1.36, 0), g=1) for x in (-1.9, 1.9)] + [rope([(-1.9, .1, z), (1.9, 1.3, z)], .025, 5, g=1) for z in (-1.9, 1.9)])
def aliante(): # a green wing one stands on: 0 green 1 dark 2 light
    P_ = [(0, .95), (.22, .62), (1.35, -.35), (1.22, -.62), (.50, -.30), (.30, -.62), (.0, -.48)]; P_ = P_ + [(-x, z) for x, z in P_[::-1][1:-1]]; m = prism(P_, .055, (0, 0, 0), g=0); w = join([m, box(.30, .05, .70, (0, .055, -.02), g=1), box(.10, .06, .22, (.15, .09, .05), g=1), box(.10, .06, .22, (-.15, .09, .05), g=1), cyl(.10, .34, (.17, .0, -.35), 12, g=1, rot=RX(-90)), cyl(.10, .34, (-.17, .0, -.35), 12, g=1, rot=RX(-90)), box(.10, .03, .06, (1.18, .02, -.36), g=2), box(.10, .03, .06, (-1.18, .02, -.36), g=2), box(.12, .03, .05, (0, .045, .80), g=2)]); up = np.abs(w.P[:, 0]) ** 1.7 * .10; w.P = (w.P + np.c_[0 * up, up, 0 * up]).astype('f4'); w.R = w.P.copy(); return w
VERDI = lambda: [mat('metal', '#3f7a54', '#c8ffd8', '#6fb088', '#16281e', p=(.3, .85, .35, 0, 0)), mat('metal', '#2c2f38', '#9aa4b0', '#505866', '#101218', p=(.3, .8, .3, 0, 0)), mat('light', '#5cff9a', glow=1.1, line=.4)]
def scarpa(g=0): # a canvas shoe, toe to +z, a sole that is white: 0 cloth 1 rubber 2 lace
    from .wear import tube
    z = np.linspace(-.13, .15, 9); w = np.array([.028, .034, .035, .034, .038, .044, .046, .040, .018]); h = np.array([.075, .088, .086, .078, .066, .056, .050, .040, .022]); a = np.linspace(0, np.pi, 11); P_ = np.stack([np.stack([w[i] * np.cos(a), .022 + h[i] * np.sin(a) ** .8, np.full(11, z[i])], 1) for i in range(9)]); F = [(i * 11 + j, i * 11 + j + 1, (i + 1) * 11 + j + 1, (i + 1) * 11 + j) for i in range(9 - 1) for j in range(10)]; up = flat(P_.reshape(-1, 3), F, g=0, sm=None); so = prism([(x * k * 1.12, zz) for k, r in ((1, range(9)), (-1, range(8, -1, -1))) for x, zz in ((w[i], z[i] * 1.04) for i in r)], .026, (0, 0, 0), g=1); return join([up, so, box(.050, .030, .004, (0, .060, -.128), g=1)] + [rope([(-.022, .082 - .010 * i, .01 + .028 * i), (.022, .086 - .010 * i, .02 + .028 * i)], .0032, 5, g=2) for i in range(4)])
ROSSE = lambda c='#d8302c', d='#8a1c28': [mat('flat', c, d, two=1, rim=.4), mat('flat', '#f4ece0', '#b8b0b8', rim=0), mat('flat', '#fbf6ea', '#c4bcc4', rim=0)]
def tela(C, a, b, r=.012, cala=0., n=8): # a white thread
    a, b = np.asarray(a, float), np.asarray(b, float); u = np.linspace(0, 1, n)[:, None]; p = a * (1 - u) + b * u - np.array([0, 1, 0]) * cala * 4 * u * (1 - u); C.pg.draw(rope([tuple(v) for v in p], r, 6), mat('flat', '#fbfcff', '#c8d0ec', rim=0, line=.8))
class Tetti(Luogo):
    """z is the street, six floors below (y = 0); the roof with the tank is on the left (x < -4.2, y = 19), a taller wall on the right (x > 4.2). An alley opens at z = -42"""
    suolo, sala, hmax, viso, Y = 'pietra', 'aperto', 26, .5, 19.; sole = (-.62, .26, -.52); colsole = (1.24, .74, .66); sty = CITTA['sty']; cielo = CITTA['cielo']
    CAVO = np.array([0., 11.4, -27.]) # where the red shoes hang
    def __init__(s): super().__init__(); s.fill = 1.02; s.intera = lambda t: True; s.scarpe = lambda t: True; s.panni = {}; s.lum = (); s.strappo = lambda t: 0.; s.TK = np.array([-9.4, s.Y, -1.5])
    luci = property(lambda s: s.lum)
    def floor(s, x, z): X, Z = np.asarray(x, float), np.asarray(z, float); y = np.where((X < -4.2) & (Z > -14) & (Z < 12), s.Y, 0.); return y if np.ndim(x) or np.ndim(z) else float(y)
    def build(s):
        q = np.random.default_rng(5); s.put(box(9.4, .2, 170, (0, -.2, -40)), mat('stone', '#4c4664', '#3c3654', '#605a78', p=(6., 40., .004, .4, .1, 0, 0, 0), rim=0, black=-3), flags=2); s.put(join([box(1.3, .14, 170, (g * 3.6, 0, -40)) for g in (1, -1)]), PIETRA('#6c6480', '#565070', '#847c98', (1.4, 1.4))); W_ = []; CO = [mat('flat', '#6a3c4c', '#4a2a3c', rim=0), mat('flat', '#e8dcc8', '#b0a0b0', rim=0)]
        def facciata(x, z0, z1, h, k, sg): # a real wall with real windows, sg = where the street is
            L_ = z1 - z0; n = int(L_ / 2.5); H_ = []; fl = int((h - 3.6) / 3.05)
            for i in range(n):
                for j in range(fl): u = (L_ - (n - 1) * 2.5) / 2 + i * 2.5; H_.append((u - .55, u + .55, 4.2 + j * 3.05, 5.9 + j * 3.05))
            p0, p1 = ((x, z1), (x, z0)) if sg < 0 else ((x, z0), (x, z1)); H2 = [(L_ - b, L_ - a, c, d) for a, b, c, d in H_] if sg < 0 else H_; s.put(wall(p0, p1, h, .35, H2, back=False), MATT(k)); B = []; f = lambda u: z0 + u
            for a, b, c, d in H_:
                zc = f((a + b) / 2); B += [box(.16, .10, 1.30, (x + sg * .05, c - .10, zc), g=1), box(.12, .12, 1.30, (x + sg * .03, d, zc), g=1), box(.05, .045, 1.10, (x - sg * .14, (c + d) / 2, zc), g=0), box(.05, d - c, .045, (x - sg * .14, c, zc), g=0)]; on = q.random() < .46; (W_ if on else BU).append([(x - sg * .2, d, zc - .55), (x - sg * .2, d, zc + .55), (x - sg * .2, c, zc + .55), (x - sg * .2, c, zc - .55)])
            s.put(join(B + [box(.34, .34, L_, (x + sg * .10, h - .3, (z0 + z1) / 2), g=1), box(.2, .16, L_, (x + sg * .06, 3.7, (z0 + z1) / 2), g=1)]), CO)
        BU = []
        for i, (z0, z1, h, k) in enumerate(((-14, 12, s.Y, 0), (-40, -14.2, 21.5, 2), (-66, -45.5, 18, 1), (12.2, 40, 23, 3))): facciata(-4.2, z0, z1, h, k, 1); s.put(box(13.4, .4, z1 - z0, (-11.0, h - .42, (z0 + z1) / 2)), PIETRA('#5c5470', '#484260', '#746c88', (1.6, 1.6)), flags=2); s.put(box(13.4, h, .3, (-11.0, 0, z0 + .16)), MATT(k)); s.put(box(13.4, h, .3, (-11.0, 0, z1 - .16)), MATT(k))
        for i, (z0, z1, h, k) in enumerate(((-24, 14, 26, 1), (-52, -24.2, 20.5, 0), (-80, -52.2, 24, 3), (14.2, 40, 19, 2))): facciata(4.2, z0, z1, h, k, -1); s.put(box(13.4, .4, z1 - z0, (11.0, h - .42, (z0 + z1) / 2)), PIETRA('#5c5470', '#484260', '#746c88', (1.6, 1.6))); s.put(box(13.4, h, .3, (11.0, 0, z0 + .16)), MATT(k)); s.put(box(13.4, h, .3, (11.0, 0, z1 - .16)), MATT(k))
        s.put(luci_(np.array(W_)), mat('light', '#ffc878', glow=.55, line=0)); s.put(luci_(np.array(BU)), mat('flat', '#3a3864', '#2a2a50', gloss=.6, rim=0, line=0)); s.put(join([box(.30, .75, 26, (-4.25, s.Y - .02, -1)), box(.30, .75, 25.8, (-4.25, 21.5, -27.1)), box(13, .75, .30, (-11, s.Y - .02, 11.9))]), MATT(0)); s.tank = cisterna_(); s.TK = np.array([-9.4, s.Y, -1.5])
        s.put(join([crate_((-6.2, s.Y, 4.6), 14, .8), box(1.6, 1.5, 1.2, (-13.5, s.Y, 5)), cyl(.22, 1.8, (-6.0, s.Y, -9.5), 10), cyl(.30, .16, (-6.0, s.Y + 1.8, -9.5), 10), box(1.0, .9, 2.4, (-14.5, s.Y, -9))]), FERRO('#5c5870', '#c8b0c0')); s.put(join([rope([(-14 + 1.7 * i, s.Y + 2.0, 8.6), (-14 + 1.7 * (i + 1), s.Y + 2.0, 8.6)], .008, 5, sag=.06) for i in range(5)] + [cyl(.05, 2.1, (x, s.Y, 8.6), 8) for x in (-14, -5.5)]), SOOT)
        # what crosses the street: cables, washing, the shoes; what stops a fall: an awning, a stair, boxes
        CA = [((-4.2, 12.6, -27), (4.2, 12.6, -27)), ((-4.2, 15.6, -9), (4.2, 16.4, -12)), ((-4.2, 9.2, -36), (4.2, 10.0, -33)), ((-4.2, 14.4, 6), (4.2, 13.4, 3)), ((-4.2, 8.6, -50), (4.2, 9.2, -50))]; s.put(join([rope([a, b], .020, 6, sag=.055) for a, b in CA]), SOOT); s.linee = CA; ST = (('#e8dcc8', '#b0a0b0'), ('#d8584a', '#98343c'), ('#6a9ac8', '#466a98'), ('#e8b85a', '#b08040'), ('#8ab890', '#5c8870')); s.STO = ST
        s.lenz = []
        for j, (a, b) in enumerate((CA[1], CA[2], CA[4])):
            a, b = np.array(a), np.array(b); u = .14
            while u < .84: w = q.uniform(.9, 1.7); h = w * q.uniform(.75, 1.1); s.lenz.append((a, b, u, w / 8.4, h, int(q.integers(5)), q.uniform(0, 6))); u += w / 8.4 + .03
        s.TT = np.array([-2.9, 5.6, -44.2]); s.put(join([box(.06, 7.2, 1.2, (-4.1, 0, z)) for z in ()] + [box(1.6, .05, 5.4, (-5.2, y, -42.7)) for y in (3.4, 6.45)] + [rope([(-4.45, y + h, -45.2), (-4.45, y + h, -40.2)], .018, 5) for y in (3.4, 6.45) for h in (.5, .95)] + [box(.05, 1.0, .05, (-4.45, y, z)) for y in (3.4, 6.45) for z in (-45.2, -42.7, -40.2)] + [rope([(-4.6, 3.45, -44.6), (-4.6, 6.45, -41.4)], .03, 5), rope([(-5.3, 3.45, -44.6), (-5.3, 6.45, -41.4)], .03, 5)] + [box(.7, .03, .16, (-4.95, 3.45 + .30 * i, -44.6 + .32 * i)) for i in range(10)]), FERRO('#4a4458', '#b0a0b8'))
        s.put(join([cyl(.03, 3.2, (x, 0, z), 7) for x, z in ((-1.0, -43.2), (1.6, -43.2), (-1.0, -45.2), (1.6, -45.2))]), FERRO('#4a4458')); s.put(join([crate_((x, y, z), yw, .62) for x, y, z, yw in ((2.6, 0, -42.6, 10), (3.2, 0, -43.5, -14), (2.5, 0, -44.0, 30), (2.8, .56, -43.2, 48), (1.9, 0, -43.3, -20))]), WOOD('#a87a4c', '#7a5438'))
        for i, (x, z, w, d, h) in enumerate([(sg * q.uniform(34, 60), z, q.uniform(14, 20), q.uniform(14, 20), q.uniform(18, 48)) for z in np.arange(-150, 60, 25) for sg in (1, -1)] + [(x, z_ + (14 if z_ > 0 else -14) * abs(i_ - 2), 18, 18, h * (1 if z_ < 0 else .72)) for z_ in (-170, 74) for i_, (x, h) in enumerate(((-44, 44), (-21, 60), (0, 78), (22, 56), (45, 42)))]): b, w_ = palazzo(x, z, w, d, h, 50 + i, .36, 0, 2.6, 3.4); s.put(b, mat('stone', *(('#6a4a78', '#54385f', '#84608f') if i % 2 else ('#54487c', '#403664', '#6c6094')), p=(2.6, 3.4, .06, .5, .1, 0, 0, 0), rim=0, black=-3)); w_ and s.put(luci_(w_), mat('light', '#ffc878', glow=.7, line=0))
        s.scar = scarpa(); s.lac = 1
    def paio(s, C, X, k=1., cala=.34, dondola=0.): # two shoes tied by their laces, hanging from X (4x4)
        for g in (1, -1): a = np.radians(dondola + g * 7); p = np.array([g * .05 + cala * np.sin(a), -cala, 0]); C.pg.draw(rope([(0, 0, 0), tuple(p * .5 + [g * .02, 0, 0]), tuple(p)], .005, 5), mat('flat', '#fbf6ea', '#c4bcc4', rim=0), xf=X); C.pg.draw(s.scar, ROSSE(), xf=X @ X4(p + [0, -.10, .0], 18 * g, RX(62), s=k * 1.12))
    def anim(s, C):
        t = C.t; tt = C.tt; pg = C.pg
        if s.intera(t): pg.draw(s.tank, [mat('wood', '#7a4a44', '#523036', p=(.16, 1, .9, .006), rim=0), FERRO('#4a4458', '#b0a0b8')], xf=X4(s.TK))
        for i, (a, b, u, w, h, k, f) in enumerate(s.lenz):
            g = s.panni.get(i, lambda t: 0.)(t) if s.panni else 0.
            if g is None: continue
            n = 7; U = np.linspace(u, u + w, n); top = a + (b - a) * U[:, None]; top[:, 1] -= .055 * 8.4 * 4 * U * (1 - U); V = np.linspace(0, 1, 6); X = np.stack([top - [0, 1, 0] * np.array(v * h) + np.array([0, 0, 1.]) * (v ** 1.5 * (.16 * np.sin(1.6 * tt + f + 3 * U) + g))[:, None] for v in V]); m = ground_(X[..., 0], X[..., 1], X[..., 2]); c, d = s.STO[k]; pg.draw(m, mat('flat', c, d, two=1, rim=0))
        if s.scarpe(t): s.paio(C, X4(s.CAVO + [0, .74, 0], 180), 1., .34, 6 * np.sin(1.3 * tt))
        k = float(s.strappo(t)); TE = mat('flat', '#c8543c', '#8a343a', two=1, rim=0)
        if k <= 0: pg.draw(once('tettoia_', lambda: sheet([(-1.0, 3.3, -45.2), (1.6, 3.3, -45.2), (1.6, 2.7, -43.2), (-1.0, 2.7, -43.2)], (10, 6), bulge=-.10)), TE)
        else: # torn down the middle: two halves that whip down and hang from their own poles
            for g, x0 in ((1, -1.0), (-1, 1.6)):
                u = np.linspace(0, 1, 9); W = np.linspace(0, 1, 7); X = np.stack([np.stack([x0 + g * 1.25 * u * (1 - .80 * k * u) + .05 * np.sin(9 * w + 4 * u) * k, 3.3 - .6 * w - .10 * np.sin(np.pi * w) - 1.15 * k * u ** 1.2 * (1 + .18 * np.sin(11 * w + 2)) + .05 * np.sin(5 * tt + 6 * u) * u * np.exp(-k * 2), -45.2 + 2.0 * w + .10 * np.sin(7 * u + 3 * w) * k * u], -1) for w in W]); pg.draw(ground_(X[..., 0], X[..., 1], X[..., 2]), TE)

# ================================================================ 207 · a yellow kitchen, four chairs
def impronta_(): # what a right palm leaves: in the plane x z, fingers to +z, the thumb at +x, 2 mm thick
    ov = lambda x, z, w, l, g=0., n=16: prism([(x + w * np.cos(t) * np.cos(g) - l * np.sin(t) * np.sin(g), z + w * np.cos(t) * np.sin(g) + l * np.sin(t) * np.cos(g)) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)], .002); from scipy.interpolate import CubicSpline; pa = [(.038, .040), (.022, .049), (.000, .050), (-.020, .047), (-.037, .036), (-.042, .010), (-.039, -.022), (-.028, -.045), (-.010, -.050), (.004, -.040), (.012, -.046), (.030, -.044), (.044, -.022), (.045, .012)]; P_ = [prism([tuple(q) for q in CubicSpline(np.arange(len(pa) + 1), pa + pa[:1], bc_type='periodic')(np.linspace(0, len(pa), 57)[:-1])], .002)]
    for x, l, w, g in ((.029, .068, .0088, -4), (.0095, .077, .0092, 0), (-.0105, .071, .0088, 4), (-.0295, .054, .0076, 11)):
        g = np.radians(g)
        for a, b in ((.03, .34), (.40, .64), (.71, 1.0)): c = (a + b) / 2 * l + .054; P_.append(ov(x - np.sin(g) * (c - .05), .0 + np.cos(g) * (c - .05) + .05, w, (b - a) / 2 * l, g))
    g = np.radians(-46); return join(P_ + [ov(.045 + .022, -.006 + .021, .0098, .0155, g), ov(.045 + .049, -.006 + .047, .0104, .0165, g)])
class Cucina(Luogo):
    """the table is at the origin; the window towards -z; the door to the landing on the right (x = 2.3); past it the stairs go down towards -z"""
    suolo, sala, hmax, viso = 'legno', 'cabina', 8, 0.
    sty = dict(line=1.7, hb=.34, hbk=.66, tb=-.14, fw=.38, dot=.28, dotpx=6.5, shade=(.62, .50, .58), mid=(.93, .83, .77), light=(1.05, .99, .88), rim='#ffe0a0', rimdir=(-.3, .8, -.3), rimthr=.60, fog0=20, fog1=200, fog='#4a3a68', fogmax=.6, vig=.24, sat=1.10, con=1.04); cielo = dict(zenith='#1c1c50', horizon='#b05a7a', ground='#2a2048', clouds=.30, clight='#e08a98', cshade='#3a3068', cline=.5)
    SED = ((0, -.82, 0.), (0, .82, 180.), (-.98, 0, 90.), (.98, 0, -90.)); PO = np.array([2.32, 0., 1.05]) # chairs; the hinge side of the door
    def __init__(s, bassa=False): # bassa: the big light is out, only the lamp over the table
        super().__init__(); s.fill = .80; s.bassa = bassa; s.verde = lambda t: 0.; s.finestra = lambda t: True; s.vicino = lambda t: 0.; s.posv = lambda t: (.25, 1.75, -2.35); s.riga = lambda t: None
        if bassa: s.fill = .34; s.sty = dict(Cucina.sty, shade=(.30, .27, .44), mid=(.72, .60, .58), light=(1.04, .93, .76), fog='#241c40', vig=.42, con=1.08)
        s.porta = lambda t: 0.; s.palma = lambda t: False; s.pieg = lambda C: None; s.room = lambda p: (-2.25 < p[0] < 2.2 and -1.85 < p[2] < 2.0 and p[1] < 2.55) or (2.5 < p[0] < 4.7 and -4.8 < p[2] < 2.0); s.verdi = lambda t: 0.; s.sedie = (0, 1, 2, 3); s.scala_ = True; s.PAL = (1.345, -.30)
    @property
    def luci(s): return lambda C: (([((0, 1.84, 0), np.array([1., .80, .50]), 3.5), ((-.2, 1.25, .1), np.array([.30, .20, .10]), 4.5)] if s.bassa else [((0, 1.90, 0), '#ffe2a8', 9.), ((1.2, 2.3, 1.2), np.array([.22, .20, .15]), 5.)]) + ([(s.posv(C.t), np.array([.10, .95, .42]) * float(s.verde(C.t)), 5.5)] if float(s.verde(C.t)) > .02 else []) + s.lume_(C) if C.eye[0] < 2.45 and C.at[0] < 2.6 else [((3.55, 2.45, .55), '#ffd8a8', 9.), ((3.5, .3, -3.9), np.array([.20, .24, .46]), 4.2), ((.9, 1.75, .35), np.array([1., .84, .56]) * min(1., abs(float(s.porta(C.t))) / 60.), 3.4)])
    def lume_(s, C): k = C.x.get('lume', 0.); return [((float(C.eye[0]), float(C.eye[1]) + .45, float(C.eye[2])), np.array([1., .80, .56]) * k, 2.6)] if k else [] # a little of the lamp thrown back on a face
    def PALM_(s): m = np.eye(4); m[:3, :3] = np.array([[0, -1., 0], [0, 0, 1.], [-1., 0, 0]]); m[:3, 3] = (-.0315, s.PAL[0], s.PAL[1]); return m # fingers up, the thumb towards the lock
    def floor(s, x, z):
        X, Z = np.asarray(x, float), np.asarray(z, float); y = np.where((X > 2.5) & (Z < -.4), -.18 / .28 * np.clip(-.4 - Z, 0, 3.36), 0.); return y if np.ndim(x) or np.ndim(z) else float(y)
    def build(s):
        GI = mat('flat', '#f6d066', '#e4b850', rim=0); s.put(box(4.8, .12, 4.2, (0, -.12, .05)), mat('stone', '#c8b49a', '#a08a80', '#e4d6c0', p=(.42, .42, .010, .3, .1, 0, 0, 0), rim=0, black=-3), flags=2); s.put(join([wall((2.4, -2.0), (-2.4, -2.0), 2.7, .16, [(1.5, 2.8, 1.0, 2.15)]), wall((-2.4, -2.0), (-2.4, 2.15), 2.7, .16), wall((-2.4, 2.15), (2.4, 2.15), 2.7, .16), wall((2.4, 2.15), (2.4, -2.0), 2.7, .16, [(1.1, 2.0, 0, 2.08)])]), GI); s.put(box(5.0, .1, 4.4, (0, 2.7, .05)), mat('flat', '#f8ecd0', '#cdbca8', rim=0)); LE = WOOD('#b07a4c', '#805238'); BI = mat('flat', '#f8f0dc', '#c4b8b4', rim=0)
        s.put(join([box(1.42, .07, .10, (.25, 2.15, -1.98)), box(1.42, .06, .20, (.25, .96, -1.95)), box(.06, 1.2, .08, (-.43, .98, -1.98)), box(.06, 1.2, .08, (.93, .98, -1.98)), box(.045, 1.15, .05, (.25, 1.0, -2.02)), box(1.3, .045, .05, (.25, 1.60, -2.02))] + [box(.07, 2.14, .10, (2.36, 0, z)) for z in (.12, 1.08)] + [box(.10, .08, 1.06, (2.36, 2.08, .60))] + [box(4.8, .10, .03, (0, 0, -1.985)), box(.03, .10, 4.1, (-2.385, 0, .07))]), BI)
        s.put(join([sheet([(g * .72 + .25, 2.12, -1.90), (g * .36 + .25, 2.12, -1.90), (g * .46 + .25, 1.0, -1.88), (g * .72 + .25, 1.0, -1.88)], (8, 6), bulge=.05) for g in (1, -1)]), mat('flat', '#f0885a', '#c8604a', two=1, rim=0)); s.put(join([table(1.45, .92, .76, (0, 0, 0))]), LE); s.put(join([box(1.50, .010, .60, (0, .762, 0))]), mat('flat', '#e8eef4', '#b0b8cc', rim=0)); s.put(join([box(1.50, .011, .05, (0, .763, g * .22)) for g in (1, -1)]), mat('flat', '#d85a4c', '#a03c40', rim=0)); s.sedia = sedia()
        s.put(join([box(2.0, .86, .60, (-1.38, 0, -1.68)), box(.62, .88, .60, (1.55, 0, -1.68)), box(2.0, .62, .34, (-1.38, 1.55, -1.80))]), mat('flat', '#7fb8a8', '#54887e', rim=0)); s.put(join([box(2.06, .05, .64, (-1.38, .86, -1.67))]), LE); s.put(join([box(.60, .03, .5, (1.55, .88, -1.68), g=0)] + [cyl(.09, .02, (1.55 + a * .15, .91, -1.68 + b * .12), 12, g=1) for a in (1, -1) for b in (1, -1)]), [BI, SOOT]); s.put(join([turned([(.13, 0), (.14, .01), (.14, .15), (.15, .16)], (1.42, .93, -1.58), 18), rope([(1.56, 1.03, -1.58), (1.75, 1.05, -1.5)], .012, 5)]), FERRO('#6a7a8a')); s.put(join([box(.62, 1.75, .62, (-2.02, 0, .95), g=0), box(.03, .30, .03, (-1.69, 1.1, 1.18), g=1)]), [mat('flat', '#f2ece0', '#b8b0b8', gloss=.4, rim=0), SOOT]); q = np.random.default_rng(1); s.put(join([box(.012, .15, .11, (-1.70, .80 + .22 * i + q.uniform(-.03, .03), .78 + .16 * (i % 3)), g=i % 3) for i in range(4)]), [mat('flat', c, d, rim=0) for c, d in (('#e8584a', '#a0343c'), ('#5a9ad8', '#3c6aa0'), ('#f8e08a', '#c0a050'))])
        s.put(join([box(.90, 2.0, .06, (-1.2, 0, 2.12)), box(.05, .05, .05, (-.86, 1.0, 2.06))]), BI); s.put(join([box(.40, .50, .02, (1.25, 1.35, -1.985)), box(.34, .015, .025, (1.25, 1.70, -1.98), g=1)] + [box(.034, .030, .024, (1.11 + .047 * (i % 7), 1.60 - .045 * (i // 7), -1.98), g=1) for i in range(28)]), [BI, mat('flat', '#c84a40', '#8a2c34', rim=0)]); s.put(join([turned([(.0, .10), (.19, .0), (.20, .01), (.03, .16), (.03, .20)], (0, 1.98, 0), 20, g=0), rope([(0, 2.16, 0), (0, 2.70, 0)], .008, 5, g=1)]), [mat('flat', '#d8584a', '#98343c', two=1, rim=.3), SOOT]); s.put(cyl(.05, .07, (0, 1.96, 0), 12), WARML)
        piatto = lambda x, z: turned([(.0, .004), (.07, .004), (.115, .016), (.118, .018), (.07, .010), (0, .010)], (x, .775, z), 20); s.PI = ((0, -.29), (0, .29), (-.50, 0), (.50, 0)); s.put(join([piatto(x, z) for x, z in s.PI]), BI); s.put(join([turned([(.028, 0), (.034, .10), (.031, .10), (.026, .006), (0, .006)], (x + a, .775, z + b), 14) for (x, z), (a, b) in zip(s.PI, ((.17, .0), (-.17, 0), (0, -.17), (0, .17)))]), mat('flat', '#a8d4e0', '#7ca0b8', gloss=.8, rim=.3)); s.put(box(.30, .02, .19, (.02, .775, 0)), BI); s.fette = join([box(.018, .080, .098, (-.075 - .026 * i, .795, .004 * i), r=RZ(18 + 9 * i), taper=.9) for i in range(2)]); s.pane_ = box(.20, .085, .10, (0, -.0425, 0), taper=.86); s.CARNE = mat('flat', '#5c3428', '#3a201e', rim=0); s.polp = lambda t: True
        # the landing, the shaft, the steps
        MU = mat('flat', '#8fa298', '#74868a', rim=0); s.put(join([box(2.36, .12, 2.6, (3.66, -.12, .86)), stairs(2.2, 11, .18, .28, (3.6, -2.16, -.4 - .28 * 12), 180) if False else join([box(1.10, .18, .28, (3.05, -.18 * (i + 1) - .0, -.4 - .28 * (i + .5))) for i in range(11)])]), PIETRA('#b8aca0', '#948a88', '#d0c6ba', (.9, .6)), flags=2); s.put(join([wall((4.8, 2.15), (4.8, -5.4), 5.4, .16, y0=-2.4), wall((2.5, 2.15), (4.8, 2.15), 3.0, .16), wall((2.52, -2.0), (2.52, -5.4), 5.4, .16, y0=-2.4) if False else wall((2.48, -5.4), (2.48, -2.0), 5.4, .16, y0=-2.4), wall((4.8, -5.4), (2.4, -5.4), 5.4, .16, [(.6, 1.8, 2.5, 4.2)], y0=-2.4)]), MU); s.put(join([wall((2.49, -2.0), (2.49, 2.15), 2.72, .02, [(2.15, 3.05, 0, 2.08)], back=False), wall((2.49, -2.0), (2.49, 2.15), 2.36, .02, y0=-2.4, back=False)]), MU); s.put(box(2.5, .1, 3.9, (3.65, 2.72, .2)), mat('flat', '#e4dccc', '#a8a0a8', rim=0)); s.put(join([rope([(3.66, .95, -.35), (3.66, -1.05, -3.45)], .030, 7, g=0), rope([(3.66, .95, -.35), (4.72, .95, -.35)], .030, 7, g=0)] + [box(.025, .95, .025, (3.66, -.18 * i - .18 + .02, -.4 - .28 * (i + .5)), g=1) for i in range(11)] + [box(.025, .95, .025, (x, 0, -.35), g=1) for x in np.linspace(3.66, 4.7, 8)] + [box(.07, 1.05, .07, (3.66, 0, -.35), g=0)]), [LE, SOOT]); s.put(box(1.2, .12, 1.7, (4.2, -2.12, -4.5)), PIETRA('#b8aca0', '#948a88', '#d0c6ba', (.9, .6))); s.put(box(2.4, .12, 2.0, (3.6, -2.16, -4.5)), PIETRA('#b8aca0', '#948a88', '#d0c6ba', (.9, .6)))
        s.put(box(.05, 5.6, 3.38, (2.285, -2.4, -3.87)), mat('stone', '#4a3f70', '#383058', '#5e5284', p=(1.7, 2.6, .06, .5, .1, 0, 0, 0), rim=0, black=-3)); s.put(join([box(1.34, .07, .12, (3.6, 1.80, -5.36)), box(1.36, .06, .22, (3.6, .04, -5.31)), box(.045, 1.70, .05, (3.6, .10, -5.40)), box(1.2, .04, .05, (3.6, .94, -5.40))] + [box(.07, 1.76, .10, (x, .06, -5.36)) for x in (2.97, 4.23)]), BI); s.put(join([turned([(.0, .0), (.14, .02), (.16, .06), (.05, .08)], (3.5, 2.60, .7), 16)]), WARML); s.orme = [np.array([x, 2.712, z, a]) for x, z, a in ((2.86, 1.30, 160), (3.12, .92, 168), (3.02, .42, 184), (3.34, .06, 172), (3.30, -.44, 188), (3.62, -.84, 176))]; s.orma = join([prism([(.040, .13), (.046, .06), (.034, -.01), (.036, -.09), (.024, -.13), (-.024, -.13), (-.034, -.09), (-.030, -.01), (-.040, .06), (-.030, .13), (0, .145)], .003, (0, 0, 0))]); FN = mat('flat', '#3a2e2c', '#2c2224', rim=0, line=.4); [s.put(s.orma, FN, xf=X4((p[0] + g * .10, p[1] - .004, p[2] + g * .06), p[3])) for p in s.orme for g in ((1, -1) if p[2] > 1 else (1 if int(p[2] * 10) % 2 else -1,))]
        s.anta = join([box(.05, 2.05, .93, (0, 0, -.465), g=0)] + [box(.062, .72, .34, (0, y, z), g=1) for y in (.16, 1.12) for z in (-.25, -.68)] + [cyl(.028, .07, (0, 1.0, -.86), 10, g=2, rot=RZ(90)), cyl(.028, .07, (0, 1.0, -.86), 10, g=2, rot=RZ(-90))]); s.n_ = picture(scritta(['20 · 4'], 256, 128, (240, 230, 210), size=70), .22, .11, (.034, 1.62, -.465), 90)
        B, W_ = [], []
        for i, (x, z, w, d, h) in enumerate(((-9, -17, 9, 8, 5), (3, -19, 9, 8, 1.6), (14, -18, 9, 8, 3), (-20, -30, 12, 10, 15), (-4, -34, 12, 10, 18), (12, -33, 12, 10, 14), (28, -32, 12, 10, 20), (6, -14, 7, 6, -3), (-2, -52, 16, 12, 28), (22, -54, 16, 12, 30))): b, w_ = palazzo(x, z, w, d, h, 80 + i, .40, -20, 1.7, 2.6, 'S'); B.append(b); W_ += w_
        s.put(join(B), mat('stone', '#4a3f70', '#383058', '#5e5284', p=(1.7, 2.6, .06, .5, .1, 0, 0, 0), rim=0, black=-3)); s.put(luci_(W_), mat('light', '#ffca7c', glow=.7, line=0))
        s.mano_ = impronta_()
    def anim(s, C):
        a = float(s.porta(C.t)); X = X4(s.PO, a); C.pg.draw(s.anta, [mat('wood', '#9c4a3c', '#6c302f', p=(.93, 1, .9, .004), rim=0), mat('wood', '#a85444', '#783634', p=(.4, 1, .9, .004), rim=0), mat('metal', '#a8803c', '#ffe8a0', '#d8b060', '#3a2a1c', p=(.3, .9, .3, 0, 0))], xf=X); s.palma(C.t) and C.pg.draw(s.mano_, mat('wood', '#d8a878', '#b0805c', p=(.05, 1, .9, .004), rim=0), xf=X @ s.PALM_()); [C.pg.draw(s.sedia, WOOD('#c88a54', '#94603c'), xf=X4((s.SED[i][0], 0, s.SED[i][1]), s.SED[i][2])) for i in s.sedie]; C.pg.draw(s.fette, s.CARNE); s.polp(C.t) and C.pg.draw(s.pane_, s.CARNE, xf=X4((.05, .8375, 0)))
        k = float(s.verdi(C.t))
        va = float(s.vicino(C.t))
        if k > 0: P_ = np.array([((.9 + 1.62 * i) * (1 - .45 * va), 8.7 - 5.2 * va + .7 * (i % 2) * (1 - .5 * va) + .2 * np.sin(C.tt + i), (-26 + 1.2 * (i % 3)) * (1 - .58 * va)) for i in range(6)]); q = np.clip(k * 6 - np.arange(6), 0, 1); FX.cards(C, P_, 1.15 * q + .01, 1.15 * q + .01, FX.GLOW('#d8ffe4', '#3cff8a', .8, .9)); [C.pg.draw(ball_(tuple(p), .17 * float(v)), GREENL) for p, v in zip(P_, q) if v > .02]

        g = s.riga(C.t) # a disc of green light that reads the houses across the street, brick by brick
        if g is not None: x, y, z = g; [FX.cards(C, np.array([[x, y, z + d]]), w, w * .8, FX.GLOW('#eafff0' if d else '#7dffb4', '#3cff8a', .55, .9)) for d, w in ((0, 5.4), (.1, 2.1))]

# ================================================================ 201 · the vault, when somebody gets out
from .wear import ball as _ball; from .body import BN; V3 = lambda *a: np.array(a, float)
def _B(c, r, q=(1, 1, 1), g=0): m = _ball(c, r, 7, q); m.R = m.P.copy(); m.G[:] = g; return m
def passero(): # the sparrow of 111: body, head, wing; looks to +z, stands on the origin
    z_ = [rope([(x, .030, .002), (x * 1.15, .012, .006), (x * 1.15, .002, .000)], .0016, 5, g=2) for x in (.010, -.010)] + [rope([(x * 1.15 + d, .001, a), (x * 1.15, .002, .0)], .0012, 4, g=2) for x in (.010, -.010) for d, a in ((-.005, .012), (0, .014), (.005, .012), (0, -.010))]
    return join([_B((0, .044, 0), .0235, (.90, .92, 1.25)), _B((0, .040, .010), .0215, (.86, .90, 1.05), 1), move(flat([(-.007, 0, 0), (.007, 0, 0), (.010, .002, -.048), (-.010, .002, -.048)], [(0, 1, 2, 3)]), (0, .044, -.022), r=RX(12))] + z_), join([_B((0, 0, 0), .0162, (1, .96, 1.04)), _B((0, -.004, .004), .0140, (.92, .8, 1.0), 1), move(turned([(.0042, 0), (.0026, .007), (0, .012)], (0, 0, 0), 8, g=3), (0, -.001, .014), r=RX(90)), _B((.0118, .003, .0085), .0026, (.7, 1, 1), 2), _B((-.0118, .003, .0085), .0026, (.7, 1, 1), 2)]), flat([(0, .010, .016), (0, .004, -.040), (0, -.012, -.012), (0, -.008, .012)], [(0, 1, 2, 3)])
PASS = [mat('flat', '#8a5a3a', '#54342a', rim=.6, hatch=.5), mat('flat', '#d8c8b0', '#a08e8a', rim=0), mat('flat', '#241a1a', rim=0, gloss=.5), mat('flat', '#4a4038', rim=0)]; PALA = mat('flat', '#5f3d2c', '#38231f', two=1, rim=0)
def uccellino(R, dove, vola=lambda t: False): # dove(C) -> 4x4 or None
    p = passero()
    def f(C):
        X = dove(C)
        if X is None: return
        t = C.tt; Y = X @ X4((0, .012 * abs(np.sin(t * 2.1)) ** 14, 0), 22 * np.sign(np.sin(t * .9)) * (not vola(C.t))); C.pg.draw(p[0], PASS, xf=Y); C.pg.draw(p[1], PASS, xf=Y @ X4((0, .068, .022), 26 * np.sign(np.sin(t * 1.7 + 1)) + 14 * np.sign(np.sin(t * 3.1)), RX(8))); k = 40 + 70 * np.sin(C.t * 62) if vola(C.t) else 0.; [C.pg.draw(p[2], PALA, xf=Y @ X4((q * .0205, .050, -.002), 0, RZ(q * k))) for q in (1, -1)]
    R.sc.draw(f)
def lancia_(): return join([cyl(.014, 1.95, (0, 0, -.95), 9, g=0, rot=RX(90)), flat([(0, 0, 1.38), (.036, 0, 1.10), (0, .010, 1.12), (-.036, 0, 1.10), (0, -.010, 1.12), (0, 0, .98)], [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1), (5, 2, 1), (5, 3, 2), (5, 4, 3), (5, 1, 4)], g=1), cyl(.022, .10, (0, 0, .92), 9, g=1, rot=RX(90)), cyl(.018, .05, (0, 0, -1.0), 9, g=1, rot=RX(90))]) # its point towards +z
LANC = lambda: [mat('wood', '#3c3844', '#24222e', p=(.02, 0, .9, .002), rim=.4), mat('metal', '#8c98a8', '#f4fbff', '#c4d2e0', '#2b2f38', p=(.2, .9, .4, 0, 0))]
def alito(C, n, k=1., d=.1265, y=.036): # a mirror that has misted over: there is breath behind it. Two patches that lie ON the glass
    from .film import bone
    e = C.ev.get(n)
    if e is None or not C.on(n): return
    X = bone(e, C.i, 'head') @ X4(e['a'].b.h[BN['head']] + V3(0, y, d)); u = (C.tt * .30) % 1; g = float(st_(u / .22) * (1 - st_((u - .30) / .70)))
    for r, q, a_, z in ((.041, 1.02 + .16 * g, .34, .0), (.028, .70 + .42 * g, .40, .0012)): m = once(('fiato_', r), lambda: turned([(r, -.0032 * (r / .041) ** 2), (r * .7, -.0014 * (r / .041) ** 2), (0, 0)][::-1], (0, 0, 0), 26, rot=RX(90))); C.pg.draw(m, mat('glass', '#f4faff', '#dce8f2', p=(1., 0, 0, 0), alpha=a_ * (.55 + .45 * g), line=0), xf=X @ X4((0, 0, z), 0, None) @ np.diag([q * k, 1.12 * q * k, 1., 1.]))
def graffi(C, n, seed=0, d=.128, y=.05): # three points went across this mirror
    from .film import bone
    if n not in C.ev or not C.on(n): return
    e = C.ev[n]; H_ = bone(e, C.i, 'head'); h = e['a'].b.h[BN['head']]; q = np.random.default_rng(seed); a = q.uniform(-28, 28)
    for i in (-1, 0, 1): r = RZ(a) @ np.array([.018 * i, .085, 0]); s_ = RZ(a) @ np.array([.018 * i + .008, -.085, 0]); C.pg.draw(rope([tuple(r), tuple((r + s_) / 2 + [.003, 0, .010]), tuple(s_)], .0024, 5), mat('flat', '#17181f', rim=0, line=0), xf=H_ @ X4(h + V3(0, y, d))); C.pg.draw(rope([tuple(r + [.004, 0, .001]), tuple((r + s_) / 2 + [.007, 0, .011]), tuple(s_ + [.004, 0, .001])], .0012, 4), mat('light', '#e8f4ff', glow=.3, line=0), xf=H_ @ X4(h + V3(0, y, d)))
def fotografia(): # nine people and a cake, folded in four
    from PIL import Image, ImageDraw
    w, h = 720, 540; im = Image.new('RGB', (w, h), (244, 238, 222)); d = ImageDraw.Draw(im); d.rectangle((26, 26, w - 26, h - 26), fill=(226, 172, 112)); d.rectangle((26, 330, w - 26, h - 26), fill=(150, 88, 66)); q = np.random.default_rng(4)
    CO = [((196, 40, 46), (236, 190, 160), (60, 40, 34)), ((60, 90, 150), (150, 100, 74), (28, 22, 24)), ((240, 238, 230), (238, 196, 168), (222, 176, 90)), ((70, 120, 84), (120, 78, 56), (30, 24, 26)), ((130, 80, 140), (244, 204, 178), (150, 70, 40)), ((236, 180, 60), (210, 150, 116), (40, 30, 30)), ((40, 44, 58), (246, 210, 190), (236, 232, 226)), ((214, 110, 80), (182, 124, 92), (70, 44, 36)), ((92, 160, 176), (240, 198, 172), (110, 66, 40))]
    for i, (v, p, c) in enumerate(CO):
        r = 0 if i < 5 else 1; x = (92 + 134 * i) if r == 0 else (150 + 140 * (i - 5)); y = (170 if r == 0 else 268) + int(q.integers(-14, 14)); k = 1.; d.rounded_rectangle((x - 54, y + 40, x + 54, y + 260), 30, fill=v, outline=(30, 20, 24), width=4); d.ellipse((x - 34, y - 42, x + 34, y + 46), fill=c, outline=(30, 20, 24), width=4); d.ellipse((x - 27, y - 24, x + 27, y + 42), fill=p); d.arc((x - 13, y + 6, x + 13, y + 28), 10, 170, fill=(60, 24, 26), width=4); [d.ellipse((x + g * 11 - 3, y + 2, x + g * 11 + 3, y + 9), fill=(30, 20, 24)) for g in (-1, 1)]
    d.rounded_rectangle((250, 420, 470, 508), 14, fill=(250, 240, 230), outline=(30, 20, 24), width=4); d.rectangle((254, 452, 466, 466), fill=(220, 80, 96)); [(d.rectangle((280 + 32 * i, 396, 286 + 32 * i, 422), fill=(120, 170, 220)), d.ellipse((277 + 32 * i, 380, 289 + 32 * i, 398), fill=(255, 220, 90))) for i in range(6)]; a = np.asarray(im).astype(float); X, Y = np.meshgrid(np.arange(w), np.arange(h)); f = 1 - .34 * np.exp(-((X - w / 2) / 3.) ** 2) - .34 * np.exp(-((Y - h / 2) / 3.) ** 2) + .10 * np.exp(-((X - w / 2 - 7) / 4.) ** 2); a = np.clip(a * f[..., None], 0, 255); return tx(np.dstack([a, np.full((h, w), 255.)]))
def foto_(): return once('foto9', lambda: picture(fotografia(), .150, .112, (0, .0, 0)))
class Fuori(Volta):
    """the vault from 111, walked through: a round hole in one pane, a pipe that bursts, a side passage, an empty cell that is warm, two doors at the end"""
    L_, W_, A_, C_, ZP = 11, 13, 26 + 18, 20, -50.2
    def __init__(s): super().__init__(); s.sveglio = None; s.vuote = (11, 13, 26 + 18, 20); s.apre = lambda t: 0.; s.vap = 1e9; s.tubo = np.array([-2.36, 2.22, -26.6]); s.lam = []
    @property
    def luci(s):
        def f(C):
            q_ = C.x.get('lam', 1.); L = [(p, c if q_ == 1 else np.array(hexc(c) if isinstance(c, str) else c, float) * q_, r) for a, b, p, c, r in s.lam if a <= C.t < b]; k = float(np.clip(s.apre(C.t) / 60, 0, 1)); L = ([((1.19, 1.35, s.ZP + .45), np.array([.98, 1.02, .92]) * k, 3.8)] if k > .02 else []) + L; q = s.ly[np.argsort(np.linalg.norm(s.ly - np.asarray(C.at, float), axis=1))[:max(1, 7 - len(L))]]; return L + [(tuple(p + [-.35 * np.sign(p[0]), -.12, 0]), '#8fd0ff', 3.4) for p in q]
        return f
    def build(s):
        super().build(); W_ = PIETRA('#5a6478', '#475066', '#7c88a0', (1.2, 1.2)); FE_ = mat('metal', '#5c6474', '#d0dae4', '#8c98a8', '#1b1f2a', p=(.3, .8, .3, 0, 0)); X = s.X_; zp = float(s.zc[15]); s.PASS = np.array([-X, 0, zp])
        s.put(join([box(.10, 2.45, 1.50, (-X + .02, 0, zp), g=0)]), mat('flat', '#05070d', rim=0, line=.6)); s.put(join([box(.16, 2.6, .16, (-X + .06, 0, zp + g * .82)) for g in (1, -1)] + [box(.16, .18, 1.8, (-X + .06, 2.5, zp))]), W_)
        s.put(join([rope([(-X + .16, .0, s.tubo[2]), (-X + .16, 2.78, s.tubo[2]), (-X + .30, 2.98, s.tubo[2])], .065, 9)] + [cyl(.085, .05, (-X + .16, y, s.tubo[2]), 12) for y in (.5, 1.2, 2.3)] + [rope([(-X + .30, 2.98, 5), (-X + .30, 2.98, -48)], .06, 8)]), FE_)
        for i, t in ((s.C_, 'CAROL DANVERS'), (s.A_, '')): t and s.put(picture(scritta([t], 1024, 220, (238, 232, 214), (38, 46, 62, 255), 104), .56, .12, (X - .150, 1.52, float(s.zc[i]) + 1.2), 270), PIC); t and s.put(box(.012, .15, .60, (X - .142, 1.505, float(s.zc[i]) + 1.2)), FE_)
        z = s.ZP; s.put(join([box(1.05, 5, .3, (0, 0, z)), box(1.1, 5, .3, (-2.4, 0, z)), box(1.1, 5, .3, (2.4, 0, z)), box(1.34, 2.9, .3, (-1.19, 2.14, z)), box(1.34, 2.9, .3, (1.19, 2.14, z))]), W_); s.put(join([box(.10, 2.14, .36, (g * 1.19 + h * .66, 0, z)) for g in (1, -1) for h in (1, -1)] + [box(1.42, .10, .36, (g * 1.19, 2.12, z)) for g in (1, -1)]), FE_); s.leaf = join([box(1.20, 2.10, .06, (.60, 0, 0)), box(1.0, .06, .02, (.60, 1.35, .03)), box(1.0, .06, .02, (.60, .55, .03)), cyl(.03, .07, (1.08, 1.02, .02), 10, rot=RX(90)), rope([(1.08, 1.02, .09), (.94, 1.02, .09)], .014, 6)])
        a = np.linspace(0, 2 * np.pi, 41); r, yc = .74, .98; x0 = s.X_ - .010; Y0, Y1 = .22, 2.84; Z0 = .84; I_ = np.c_[np.full(41, x0), yc + r * np.cos(a), r * np.sin(a)][:-1]; O_ = []
        for q in a[:-1]: c, d = np.cos(q), np.sin(q); k = min((Y1 - yc) / c if c > 1e-6 else 1e9, (Y0 - yc) / c if c < -1e-6 else 1e9, Z0 / abs(d) if abs(d) > 1e-6 else 1e9); O_.append([x0, yc + max(k, r) * c, max(k, r) * d])
        s.RR, s.YC = r, yc; s.bucata = flat(np.r_[np.array(O_), I_], [(i, (i + 1) % 40, 40 + (i + 1) % 40, 40 + i) for i in range(40)]); s.piena = flat([(x0, Y0, -Z0), (x0, Y1, -Z0), (x0, Y1, Z0), (x0, Y0, Z0)], [(0, 1, 2, 3)]); s.VE = mat('glass', '#7fb4e8', '#f2fbff', p=(5., .16, .40, .07), alpha=.10); s.bordo = rope([tuple(p) for p in np.r_[I_, I_[:1]]], .0055, 6)
        s.disco = cyl(r, .014, (.007, 0, 0), 44, rot=RZ(90)); s.orlo = join([rope([(0, r * np.cos(q), r * np.sin(q)) for q in a], .010, 6), rope([(.010, .30, -.42), (.010, .46, -.22)], .006, 5), rope([(.010, .18, -.50), (.010, .24, -.44)], .006, 5)])
    def tondo(s, C, X): C.pg.draw(s.disco, mat('glass', '#8fc4f0', '#f2fbff', p=(6., .16, .40, .10), alpha=.12), xf=X); C.pg.draw(s.orlo, mat('light', '#e8f8ff', glow=.35, line=.5), xf=X)
    def anim(s, C):
        super().anim(C); pg = C.pg; t = C.t; z = s.ZP
        if C.eye[2] < -30 or C.at[2] < -34:
            pg.draw(s.leaf, [mat('wood', '#5c6c88', '#404c68', p=(.16, 1, .9, .004), rim=.4)], xf=X4((-1.79, 0, z + .02), 0)); pg.draw(s.leaf, [mat('wood', '#96705c', '#684a48', p=(.16, 1, .9, .004), rim=.4)], xf=X4((.59, 0, z + .02), -float(s.apre(t)))); k = float(np.clip(s.apre(t) / 60, 0, 1))
            if k > .02 and C.eye[2] > z + .1: # a day is behind this one
                pg.draw(once('giorno_', lambda: box(1.30, 2.10, .02, (0, 0, 0))), mat('light', '#cfeeff', glow=.8 * k, line=0), xf=X4((1.19, 0, z - .13))); FX.cards(C, np.array([[1.19, 1.05, z + .10]]), 1.5, 2.0, FX.GLOW('#eafaff', '#9fd8ff', .50 * k, .8)); pg.draw(once('lama_', lambda: flat([(-.60, .012, .2), (.60, .012, .2), (1.05, .012, 3.1), (-1.25, .012, 3.1)], [(0, 1, 2, 3)])), mat('light', '#dff4ff', glow=.22 * k, line=0, alpha=.34 * k), xf=X4((1.19, 0, z)))
        if s.vap < 1e8 and t > s.vap: # steam: a jet first, then everywhere
            u = t - s.vap; q = np.random.default_rng(12); n = 26; a = np.mod(q.random(n) + u * 1.1, 1); d = nz(np.array([1., .05, -.35])); P_ = s.tubo + d * (a * 3.0)[:, None] + q.normal(0, .5, (n, 3)) * a[:, None]; dove = 1.05; FX.cards(C, P_ + 1e4 * (np.linalg.norm(P_ - np.asarray(C.eye), axis=1) < dove)[:, None], .25 + 1.5 * a, .22 + 1.3 * a, FX.SMOKE(C.tt * .5, '#c4d8f0', '#86a6cc', '#4f6f9c', a=.62 * max(0., 1 - max(0., u - 6) / 8), ink=.12, soft=1.), seed=q.uniform(0, 9, n), alpha=np.sin(np.pi * a) ** .7)
            m = 54; k = np.clip((u - .15) / 2.0, 0, 1) * np.clip(1 - (u - 9) / 9, .25, 1); P2 = np.c_[q.uniform(-2.5, 2.5, m), q.uniform(.1, 3.2, m), s.tubo[2] - 3.5 + q.uniform(-6.5, 6.5, m) * min(1, .25 + u * .5)] + np.c_[.3 * np.sin(C.tt * .4 + np.arange(m)), .15 * np.sin(C.tt * .3 + np.arange(m)), .3 * np.cos(C.tt * .35 + np.arange(m))]; D = np.linalg.norm(P2 - np.asarray(C.eye), axis=1); b = D > max(1.7, float(np.linalg.norm(np.asarray(C.at) - np.asarray(C.eye))) + .25); b.any() and FX.cards(C, P2[b], 1.9, 1.5, FX.SMOKE(C.tt * .18, '#a8c4e4', '#6d8fbc', '#40608e', a=.34 * k, ink=.06, soft=1.), seed=(np.arange(m) * 1.7)[b])

def schegge(C, T, p, n=26, v=(0, 0, 0), sp=1.6, box_=(.3, .4, .3), r=.075, seed=0, y0=0., dur=9., col='#9fd0f4'):
    """splinters of glass: they fly, turn, fall, and stay on the floor"""
    u = C.t - T
    if not 0 <= u < dur: return
    q = np.random.default_rng(seed); P0 = np.asarray(p, float) + q.uniform(-1, 1, (n, 3)) * box_; V = np.asarray(v, float) + q.normal(0, sp, (n, 3)) * [1, .8, 1]; h = P0[:, 1] - y0 - .006; tf = (V[:, 1] + np.sqrt(np.maximum(V[:, 1] ** 2 + 19.6 * np.maximum(h, 0), 0))) / 9.8; k = np.minimum(u, tf); P_ = P0 + V * k[:, None]; P_[:, 1] -= 4.9 * k * k; sl = np.clip(u - tf, 0, .35); P_[:, [0, 2]] += V[:, [0, 2]] * (sl * (1 - sl / .7))[:, None] * .35
    a = q.uniform(0, 6.28, (n, 3)) + np.sort(q.uniform(1.6, 2.6, (n, 3)), 1).cumsum(1) * .55; L = r * q.uniform(.35, 1.2, (n, 3)); E = np.stack([L * np.cos(a), 0 * a, L * np.sin(a)], 2); w = q.normal(0, 11, (n, 2)); z = np.where(u < tf, 1., np.clip(1 - (u - tf) / .10, 0, 1)); A = w[:, 0] * k * z; B = w[:, 1] * k * z; cA, sA, cB, sB = np.cos(A)[:, None], np.sin(A)[:, None], np.cos(B)[:, None], np.sin(B)[:, None]; X, Y, Z = E[..., 0], E[..., 1], E[..., 2]; Y, Z = Y * cA - Z * sA, Y * sA + Z * cA; X, Y = X * cB - Y * sB, X * sB + Y * cB; Q = P_[:, None] + np.stack([X, Y, Z], 2)
    g = np.arange(n) % 3 == 0; F_ = lambda m: flat(Q[m].reshape(-1, 3), [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(int(m.sum()))]); C.pg.draw(F_(~g), mat('glass', col, '#ffffff', p=(9., .3, .5, .35), alpha=.45)); C.pg.draw(F_(g), mat('light', '#eaf8ff', glow=.10, line=.7))
def foglio(R, mesh, mats, chi, S='L', t0=-1, t1=1e9, su=.05, verso=None, giro=None, fn=None):
    """a thin thing held by its lower edge between thumb and index, its face turned to the eyes of whoever reads it"""
    def f(C):
        if not t0 <= C.t < (t1() if callable(t1) else t1) or not C.on(chi): return
        q = 1 if S == 'R' else -1; k = C.ev[chi]['a'].b.height / 1.867; p = (C.hand(chi, S) @ np.array([-.007 * q * k, -.032 * k, .027 * k, 1.]))[:3]; h = C.ev[verso or chi]['X'][C.i][I['head']] + [0, .06, 0] if (verso or chi) in C.ev and C.on(verso or chi) else np.asarray(C.eye, float); n = nz(h - p); up = nz(V3(0, 1, 0) - n * n[1]); m = np.eye(4); m[:3, :3] = np.stack([np.cross(up, n), up, n], 1); m[:3, 3] = p + up * su; m = m if giro is None else m @ X4((0, 0, 0), float(giro(C.t))); fn(C, m) if fn else C.pg.draw(mesh, mats, xf=m)
    R.sc.draw(f)
def crepa_(R, chi='ben', da=-1.): # what 111 did to his cheek
    from .film import bone
    cr = [rope([(.0, .030, .004), (.010, .018, .008), (.004, .006, .006), (.016, -.006, .008), (.010, -.022, .002)], .0030, 6), rope([(.010, .018, .008), (.024, .022, -.002)], .0022, 5), rope([(.016, -.006, .008), (.030, -.012, -.004)], .0022, 5)]; V_ = V3(-.066, .012, .118)
    def f(C):
        if C.t < da or chi not in C.ev or not C.on(chi) or chi in (C.x.get('hide') or ()): return
        e = C.ev[chi]; H_ = bone(e, C.i, 'head'); h = e['a'].b.h[BN['head']]; [C.pg.draw(m, mat('light', '#ff8a34', glow=1.0, line=.3), xf=H_ @ X4(h + V_)) for m in cr]; p = (H_ @ np.append(h + V_, 1))[:3]; FX.cards(C, p[None], .10, .10, FX.GLOW('#ffc080', '#ff7a20', .24, .8))
    R.sc.draw(f)
def bovindo(x, z, yaw=90): # a bay window with a room behind it: somebody can stand in it. Its back is on the wall, it looks along yaw
    w, d = .95, .78; T_ = X4((x, 0, z), yaw); BI, PAN, VE, PA_ = mat('flat', '#fbf8f0', '#c8c8d4', rim=0, black=-3), mat('flat', '#c89a72', '#94664e', rim=0, black=-3), mat('glass', '#a8d4f0', '#ffffff', p=(2., .10, .22, .07), alpha=.03), mat('flat', '#d8483a', '#9a2f2c', rim=0, black=-3)
    a = [(join([box(2 * w + .12, .98, .10, (0, 0, d)), box(2 * w + .12, .30, .10, (0, 2.32, d))] + [box(.10, .98, d, (g * (w + .01), 0, d / 2)) for g in (1, -1)] + [box(.10, .30, d, (g * (w + .01), 2.32, d / 2)) for g in (1, -1)] + [box(.07, 1.36, .07, (x_, .97, d)) for x_ in (-w, w)] + [box(2 * w + .30, .06, d + .22, (0, .96, d / 2 + .06)), box(.05, .05, d, (w, 1.66, d / 2)), box(.05, .05, d, (-w, 1.66, d / 2))]), BI), (box(2 * w, 2.5, .03, (0, 0, .14)), PAN), (box(2 * w + .5, .10, d + .32, (0, 2.62, d / 2 + .06), taper=.8), PA_), (join([rope([(g * .80 + .05 * np.sin(5 * y), 1.02 + y, .10 + .02 * np.cos(9 * y)) for y in np.linspace(0, 1.3, 9)], .10, 7) for g in (1, -1)]), mat('flat', '#fff4e0', '#e0c8b0', rim=0, black=-3))]
    b = flat([(-w, 1.0, d), (w, 1.0, d), (w, 2.32, d), (-w, 2.32, d)], [(0, 1, 2, 3)]); return lambda C: ([C.pg.draw(m, k, xf=T_) for m, k in a], C.pg.draw(b, VE, xf=T_))

def taglio(R, chi, osso, dire, da, punti=((-.045, .055), (-.010, .012), (.020, -.040)), off=.013, r=.0055, col='#e0303c'):
    """a cut on the cloth: it stays with the skin of that bone. dire: from the joint outwards; punti: (across, up) on the surface. dire = 'palmo:L': on the palm of that hand, punti = (towards the fingers, towards the thumb)"""
    from .film import bone
    o = {}
    def f(C):
        if C.t < da or not C.on(chi): return
        e = C.ev[chi]; a = e['a']
        if id(a) not in o:
            J = a.b.h[BN[osso]]
            if isinstance(dire, str): B_ = bone(e, C.i, osso)[:3, :3].T; H_ = C.hand(chi, dire[-1])[:3, :3]; n, up, lt = nz(B_ @ -H_[:, 1]), nz(B_ @ H_[:, 2]), nz(B_ @ H_[:, 0]) * (1 if dire[-1] == 'L' else -1)
            else: n = nz(np.array(dire, float)); up = nz(V3(0, 1, 0) - n * n[1]); lt = np.cross(up, n)
            D = a.X - J; k = np.linalg.norm(D, axis=1) < .20; Q = []
            for x, y in punti: q = lt * x + up * y; w = D[k] - q; h = w @ n; m = np.linalg.norm(w - h[:, None] * n, axis=1) + .02 * (h < 0); g = np.argsort(m)[:6]; Q.append(J + q + n * (h[g].max() + off))
            o[id(a)] = join([rope([tuple(p) for p in Q], r, 6), rope([tuple(Q[1]), tuple(Q[1] * .5 + Q[2] * .5 + lt * .012)], r * .7, 5)])
        C.pg.draw(o[id(a)], mat('flat', col, '#8c1420', rim=0, gloss=.5, gpow=30), xf=bone(e, C.i, osso))
    R.sc.draw(f)

# ================================================================ 203 · small things
def regina(): # the queen of hearts, without a face
    from PIL import Image, ImageDraw, ImageFont
    from .luoghi import carattere, _F
    w, h = 420, 600; im = Image.new('RGB', (w, h), (248, 242, 228)); d = ImageDraw.Draw(im); K = (32, 24, 34); d.rounded_rectangle((26, 26, w - 26, h - 26), 16, outline=(176, 34, 48), width=5); F = ImageFont.truetype(carattere(_F + 'InterDisplay-Black.otf'), 74); half = Image.new('RGBA', (w, h // 2), (0, 0, 0, 0)); g = ImageDraw.Draw(half); c = w // 2
    g.polygon([(70, 300), (92, 214), (150, 186), (270, 186), (328, 214), (350, 300)], fill=(182, 36, 52, 255), outline=K); [g.polygon([(x, 300), (x + 18, 300), (c + (x - c) * .5 + 9, 190), (c + (x - c) * .5, 190)], fill=(232, 184, 84, 255), outline=K) for x in (96, 150, 252, 306)]; g.ellipse((116, 50, 304, 236), fill=(120, 62, 34, 255), outline=K, width=4); g.ellipse((150, 74, 270, 214), fill=(244, 214, 188, 255), outline=K, width=4)
    g.polygon([(136, 82), (130, 34), (166, 58), (188, 22), (210, 54), (232, 22), (254, 58), (290, 34), (284, 82)], fill=(236, 190, 80, 255), outline=K); [g.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(190, 40, 56, 255), outline=K) for x, y in ((130, 32), (188, 20), (232, 20), (290, 32))]; im.paste(half, (0, 0), half); q = half.rotate(180); im.paste(q, (0, h // 2), q); d.line((32, h // 2, w - 32, h // 2), fill=K, width=4)
    cr = Image.new('RGBA', (92, 150), (0, 0, 0, 0)); e = ImageDraw.Draw(cr); e.text((46, 40), 'Q', font=F, fill=(176, 34, 48, 255), anchor='mm'); e.polygon([(46, 136), (14, 104), (14, 92), (24, 82), (36, 82), (46, 94), (56, 82), (68, 82), (78, 92), (78, 104)], fill=(176, 34, 48, 255)); im.paste(cr, (34, 34), cr); r = cr.rotate(180); im.paste(r, (w - 126, h - 184), r); return tx(np.dstack([np.asarray(im).astype(float), np.full((h, w), 255.)]))
def carta_(C, X): # a playing card: 0 the queen, behind a pattern
    C.pg.draw(once('regina_', lambda: picture(regina(), .064, .091, (0, 0, .0006))), PIC, xf=X); C.pg.draw(once('dorso_', lambda: box(.064, .091, .0008, (0, 0, -.0006))), mat('flat', '#7a2438', '#4a1626', rim=0, line=.7), xf=X)
def straccio(): u = np.linspace(-.13, .13, 11); a, b = np.meshgrid(u, u, indexing='ij'); return ground_(a, .018 * np.sin(31 * a + 2) * np.cos(27 * b) - 1.9 * (a * a + b * b), b)
def sandali(): # two soles of straw and a strap each, toes towards +z
    s_ = lambda x: [turned([(.010, 0), (.040, .001), (.046, .008), (.040, .014), (0, .015)], (0, 0, 0), 18)]; O_ = []
    for x in (-.065, .065): m = s_(x)[0]; m = move(m, (x, 0, 0), s=np.array([1.05, 1, 2.75])); O_ += [m] + [rope([(x + .044 * np.cos(a), .016, .118 * np.sin(a) + .0) for a in np.linspace(0, 2 * np.pi, 25)], .0045, 5, g=1), rope([(x - .040, .014, .000), (x - .022, .044, .030), (x, .036, .066), (x + .022, .044, .030), (x + .040, .014, .000)], .0060, 6, g=1), rope([(x - .038, .014, -.055), (x - .030, .050, -.080), (x, .060, -.100), (x + .030, .050, -.080), (x + .038, .014, -.055)], .0050, 6, g=1)]
    return join(O_)
PAGLIA = lambda: [mat('flat', '#d8b468', '#a07c48', rim=0, hatch=.7), mat('flat', '#b48a48', '#7c5a38', rim=0)]
def fetta(): return join([extr_(.055, .040, .016), extr_(.050, .036, .004, .010, 1)])
def extr_(a, b, d, z=0., g=0): q = np.linspace(0, 2 * np.pi, 25)[:-1]; P_ = np.c_[a * np.sign(np.cos(q)) * np.abs(np.cos(q)) ** .7, b * np.sign(np.sin(q)) * np.abs(np.sin(q)) ** .7]; m = prism(P_, d); m = move(m, (0, z, 0)); m.G[:] = g; return m
SEGN_T, SEGN_P = (0., .40, .80, 1.40, 1.70, 2.30), 4.0 # what the rings say every night, and how long before they say it again (the sound is `segnale`)
NEV = lambda st, x, z: .055 + .05 * np.sin(1.3 * x + .6) * np.cos(1.1 * z) + .02 * np.sin(4 * x + 3 * z) if x > st.bordo(z) + .15 else .004 # how deep the snow is in 203
# ================================================================ 204 · a bag
def borsa(): # an open leather bag; inside, a rolled thing of metal. Returns fn(C, X)
    q = np.linspace(0, 2 * np.pi, 33); w, d = .19, .12; ov = lambda k, y: [(w * k * np.sign(np.cos(a)) * abs(np.cos(a)) ** .6, y, d * k * np.sign(np.sin(a)) * abs(np.sin(a)) ** .6) for a in q[:-1]]; R_ = [ov(.92, .0), ov(1.04, .10), ov(1.0, .22), ov(.90, .235), ov(.94, .10), ov(.84, .02)]; n = 32; V = np.array([p for r in R_ for p in r]); F_ = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(5) for j in range(n)]; F_ = [f[::-1] for f in F_]; m = flat(V, F_); f_ = flat(np.array(ov(.86, .02)), [tuple(range(j, j + 1)) + (j + 1, j + 2) for j in range(0, 1)]); fondo = move(prism(np.array(ov(.86, 0))[:, [0, 2]], .02), (0, .004, 0))
    cil = join([cyl(.040, .27, (-.085, .055, .0), 16, rot=RZ(8)), cyl(.044, .02, (-.088, .11, .0), 16, g=1, rot=RZ(8)), cyl(.044, .02, (-.106, .24, .0), 16, g=1, rot=RZ(8))]); man = rope([(-.17, .20, .0), (-.23, .30, -.06), (-.10, .40, -.16), (.10, .40, -.16), (.23, .30, -.06), (.17, .20, .0)], .011, 7); CU = mat('flat', '#7a4e34', '#4c2f28', rim=.4, two=1)
    return lambda C, X: (C.pg.draw(m, CU, xf=X), C.pg.draw(fondo, mat('flat', '#4a3026', '#2c1c1c', rim=0), xf=X), C.pg.draw(cil, [mat('metal', '#56606e', '#e0e8f0', '#9aa4b2', '#1b1f28', p=(.2, .85, .3, 0, 0)), mat('flat', '#d8a848', '#94682c', rim=0)], xf=X), C.pg.draw(man, CU, xf=X))
# ================================================================ 205 · cards, a glass
def scheda(nome='PARKER', riga='TERZA STRADA, 20 - 4o PIANO', n=3): # a card from the box: a name, an address, n little frames with somebody in them
    from PIL import Image, ImageDraw, ImageFont
    w, h = 900, 600; im = Image.new('RGB', (w, h), (238, 226, 198)); d = ImageDraw.Draw(im); f = lambda z: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', z); d.rectangle((14, 14, w - 14, h - 14), outline=(120, 96, 84), width=5); d.rectangle((14, 14, w - 14, 74), fill=(150, 52, 48)); d.text((40, 100), nome, font=f(84), fill=(38, 32, 40)); d.line((40, 208, w - 40, 208), fill=(120, 96, 84), width=5); d.text((40, 222), riga, font=f(34), fill=(70, 60, 66)); L_ = 236; g = 34; x0 = (w - n * L_ - (n - 1) * g) / 2
    for i in range(n): x = x0 + i * (L_ + g); d.rectangle((x, 290, x + L_, 566), fill=((176, 186, 200), (200, 184, 170), (178, 196, 180))[i % 3], outline=(60, 52, 60), width=6); d.ellipse((x + 58, 408 - 72, x + L_ - 58, 408 + 74), fill=(74, 66, 80)); d.pieslice((x + 14, 470, x + L_ - 14, 720), 180, 360, fill=(74, 66, 80)); d.rectangle((x + 3, 566, x + L_ - 3, 582), fill=(238, 226, 198))
    d.line((14, h - 14, w - 14, h - 14), fill=(120, 96, 84), width=5); return picture(tx(np.dstack([np.asarray(im, float), np.full((h, w), 255.)])), .150, .100, (0, 0, 0))
def retro_(): # its back: plain cardboard, a stamp
    q = np.random.default_rng(2); im = np.full((200, 300, 3), (224., 208., 176.)) + q.normal(0, 3, (200, 300, 1)); y, x = np.mgrid[:200, :300]; r = np.hypot(x - 226, y - 142); im[(abs(r - 34) < 2.4) | (abs(r - 25) < 1.4)] = (150, 92, 84); im[:4] = im[-4:] = (150, 128, 112); im[:, :4] = im[:, -4:] = (150, 128, 112); return picture(tx(np.dstack([im, np.full((200, 300), 255.)])), .150, .100, (0, 0, -.0022), 180)
def scheda_(C, X): # the same card, with its back
    C.pg.draw(once('sch205', scheda), PIC, xf=X); C.pg.draw(once('sch205r', retro_), PIC, xf=X)
def bicchiere(pieno=.5): # a heavy tumbler. Returns fn(C, X); X at the middle of its base, y up
    v = turned([(0, .004), (.034, .004), (.039, .012), (.041, .092), (.038, .092), (.035, .016), (0, .014)], (0, 0, 0), 20); li = join([cyl(.0345, .001 + .070 * pieno, (0, .016, 0), 20)]); bo = rope([(.0395 * np.cos(a), .092, .0395 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 25)], .0014, 5)
    return lambda C, X: (C.pg.draw(li, mat('flat', '#c87a2c', '#8c4a1c', rim=.3, gloss=.5), xf=X), C.pg.draw(v, mat('glass', '#dcecff', '#9fc0e8', p=(1., .3, .8, .5), alpha=.16), xf=X), C.pg.draw(bo, mat('flat', '#f2f8ff', '#b8cce4', rim=0, line=.5), xf=X))
def _goccia(): return turned([(0, -.005), (.004, -.003), (.0045, .0), (.0025, .005), (0, .011)], (0, 0, 0), 9)
# ================================================================ 206 · things that fly
def assi(C, T, p, n=22, v=(0, 0, 0), sp=2.4, box_=(.5, 1.2, .9), L=(.45, 1.5), seed=0, y0=0., dur=6., mats=None):
    """the staves of a tank, all at once: they leave, turn in the air, clatter down and lie there"""
    u = C.t - T
    if not 0 <= u < dur: return
    q = np.random.default_rng(seed); M = mat('wood', '#a8745a', '#74504a', p=(.09, 1, .9, .006), rim=.6, black=-3) if mats is None else mats
    for i in range(n):
        l = q.uniform(*L); m = once(('asse_', round(l, 1)), lambda: box(.17, .034, round(l, 1), (0, -.017, 0))); P0 = np.asarray(p, float) + q.uniform(-1, 1, 3) * box_; V = np.asarray(v, float) * q.uniform(.55, 1.25) + q.normal(0, sp, 3) * [1, .7, 1]; h = max(0., P0[1] - y0 - .03); tf = (V[1] + np.sqrt(max(0., V[1] ** 2 + 19.6 * h))) / 9.8; k = min(u, tf); P_ = P0 + V * k; P_[1] -= 4.9 * k * k; sl = min(max(0., u - tf), .4); P_[[0, 2]] += V[[0, 2]] * (sl * (1 - sl / .8)) * .30; z = float(np.clip(1 - (u - tf) / .14, 0, 1)); w = q.normal(0, 460, 2); C.pg.draw(m, M, xf=X4(tuple(P_), q.uniform(0, 360) + w[0] * .35 * k, RX(q.uniform(-60, 60) * z + w[0] * k * z) @ RZ(w[1] * k * z)))
def arancia(k=0): # 0 whole 1 half, its flesh up
    if k == 0: return join([_B((0, 0, 0), .040, (1, .94, 1), 0), cyl(.005, .006, (0, .036, 0), 7, g=2)])
    m = turned([(0, -.038), (.018, -.034), (.031, -.023), (.039, -.008), (.040, 0), (.036, .0008), (0, .001)], (0, 0, 0), 20); c = m.P[m.T].mean(1); m.G[:] = np.where(c[:, 1] > -.0006, np.where(np.hypot(c[:, 0], c[:, 2]) > .032, 3, 1), 0); return join([m] + [box(.0016, .0012, .033, (.0165 * np.sin(a), .0008, .0165 * np.cos(a)), float(np.degrees(a)), g=3) for a in np.arange(8) * np.pi / 4])
ARA = lambda: [mat('flat', '#f0902c', '#c0601c', rim=.4), mat('flat', '#ffb450', '#e08a30', rim=0, gloss=.5), mat('flat', '#5a7a3c', '#3c5a2c', rim=0), mat('flat', '#fff0d0', '#dcc4a0', rim=0, line=.5)]
def sacchetto(): # a paper bag full of oranges, held by its neck: origin where the hand is
    m = turned([(.0, -.30), (.075, -.298), (.100, -.27), (.108, -.20), (.092, -.12), (.050, -.05), (.028, .0), (.045, .045), (.052, .05)], (0, 0, 0), 15, g=0); q = np.random.default_rng(3); m.P = (m.P * (1 + .10 * np.sin(5 * np.arctan2(m.P[:, 2], m.P[:, 0]) + 30 * m.P[:, 1])[:, None] * [1, 0, 1])).astype('f4'); m.R = m.P.copy(); return m
def ventaglio(n=5): # a hand of cards, from their lower corner
    P_ = []
    for i in range(n): a = (i - (n - 1) / 2) * 15; m = move(join([box(.052, .080, .0006, (0, .0, 0)), box(.040, .066, .0010, (0, .007, 0), g=1)]), (0, .012, .0012 * i)).xf(X4((0, 0, 0), 0, RZ(-a))[:3]); P_.append(m)
    return join(P_)
CARTE = lambda: [mat('flat', '#f6eedc', '#c8baa8', rim=0, two=1), mat('flat', '#b8403c', '#7c2830', rim=0, two=1)]
def rete(C, p, r, giro=0., q=None): # a net that opens as it flies; p its middle, r how wide it is by now
    m = once('rete_', lambda: join([rope([(np.cos(a) * k, .16 * (1 - k * k), np.sin(a) * k) for k in np.linspace(.05, 1, 6)], .012, 4) for a in np.arange(10) * np.pi / 5] + [rope([(np.cos(a) * k, .16 * (1 - k * k), np.sin(a) * k) for a in np.linspace(0, 2 * np.pi, 31)], .010, 4) for k in (.28, .52, .76, 1.)] + [_B((np.cos(a), 0, np.sin(a)), .05, (1, 1, 1), 1) for a in np.arange(10) * np.pi / 5])); C.pg.draw(m, [mat('flat', '#d8e4d0', '#8aa08c', rim=0, line=.8), mat('metal', '#3f7a54', '#c8ffd8', '#6fb088', '#16281e', p=(.3, .85, .35, 0, 0))], xf=X4(tuple(p), giro, q, s=r))
def alianti_(C, chi, spento=()): # the wing goes where its rider's feet go, and leans with him
    for n in chi:
        if not C.on(n) or n in spento: continue
        e = C.ev[n]; X = e['X'][C.i]; ft = (X[I['footL']] + X[I['footR']]) / 2; up = nz(X[I['hips']] - ft + [0, .35, 0]); f = nz(e['fw'][C.i]); f = nz(f - up * (f @ up)); M = np.eye(4); M[:3, :3] = np.stack([np.cross(up, f), up, f], 1); M[:3, 3] = ft - up * .185; C.pg.draw(once('aliante_', aliante), once('verdi_', VERDI), xf=M)
        for g in (1, -1): p = (M @ np.array([g * .17, 0, -.42, 1.]))[:3]; FX.cards(C, p[None], .26, .26, FX.GLOW('#c8ffd8', '#3fe07a', .75, .9)); C.pg.draw(once('getto_', lambda: turned([(0, -.62), (.030, -.34), (.052, -.10), (.040, 0)], (0, 0, 0), 9, rot=RX(90))), mat('light', '#b8ffcc', glow=.8, line=0), xf=M @ X4((g * .17, 0, -.38), 0, None, s=.8 + .25 * np.sin(C.tt * 41 + g)))
# ================================================================ 207 · small things
def forchetta(): return join([box(.010, .0028, .125, (0, 0, -.045)), box(.024, .0028, .022, (0, 0, .028))] + [box(.0032, .0026, .036, (x, 0, .056)) for x in (-.0098, -.0033, .0033, .0098)])
def paletta(): return join([cyl(.007, .16, (0, 0, -.16), 8, rot=RX(90)), box(.075, .003, .115, (0, -.004, .055))])
def pieghevole(): # a folding chair, shut: 0 iron 1 canvas. Its feet at y = 0
    f = lambda p, r=.011: rope([tuple(q) for q in p], r, 7, g=0); return join([f([(x, 0, .03), (x, .84, -.02)]) for x in (-.20, .20)] + [f([(x, .0, -.05), (x, .62, .035)]) for x in (-.17, .17)] + [f([(-.20, .84, -.02), (.20, .84, -.02)]), f([(-.17, .10, -.035), (.17, .10, -.035)]), f([(-.17, .60, .032), (.17, .60, .032)]), box(.37, .17, .014, (0, .64, -.010), g=1), box(.35, .36, .018, (0, .18, .020), g=1)])
def peli(R, chi, S, t0, salita=.55, n=240, L=.0105): # the hair on a forearm stands up, a wave from the wrist to the elbow
    from .film import bone
    o = {}
    def f(C):
        if C.t < t0 - 1. or not C.on(chi): return
        e = C.ev[chi]; a = e['a']; j = f'lowerarm02.{S}'
        if id(a) not in o:
            A, B = a.b.h[BN[f'lowerarm01.{S}']], a.b.h[BN[f'wrist.{S}']]; d = nz(B - A); Le = np.linalg.norm(B - A); D = a.X - A; u = D @ d / Le; P = D - (D @ d)[:, None] * d; r = np.linalg.norm(P, axis=1); k = np.nonzero((u > .34) & (u < .90) & (r < .058) & (r > .015))[0]; q = np.random.default_rng(4); k = q.choice(k, min(n, len(k)), False); o[id(a)] = (a.X[k] - P[k] / r[k][:, None] * .0008, P[k] / r[k][:, None], d, (.90 - u[k]) / .56 * salita + q.uniform(0, .12, len(k)), q.normal(0, .22, (len(k), 3)), q.uniform(.7, 1.25, len(k)))
        X, N, d, dl, J, l = o[id(a)]; w = st_(np.clip((C.t - t0 - dl) / .16, 0, 1))[:, None]; v = nz(d * (1 - w) + N * (.10 + 1.0 * w) + J * (.35 + .4 * w)); T = X + v * (L * l)[:, None]; s_ = nz(np.cross(v, N + J * .3 + [.01, .02, .03])) * .00042; Q = np.stack([X - s_, X + s_, T], 1).reshape(-1, 3); C.pg.draw(flat(Q, [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(X))]), mat('flat', '#5d3d28', '#38241c', two=1, rim=0, line=0), xf=bone(e, C.i, j))
    R.sc.draw(f)
def vernice_mano(R, chi, S, da, a, col=('#9c4a3c', '#6c302f')): # the paint of a door on a palm
    pa = join([prism([(.034 * np.cos(t), .038 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 20, endpoint=False)], .0012)] + [prism([(x + .0075 * np.cos(t), z + (l / 2) * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 12, endpoint=False)], .0012) for x, z, l in ((-.026, .066, .034), (-.008, .074, .040), (.010, .072, .038), (.027, .060, .030))]); q = 1 if S == 'R' else -1; m = np.eye(4); m[:3, :3] = np.stack([V3(0, 0, -1) * q, V3(0, -1, 0), V3(-q, 0, 0)], 1); m[:3, 3] = (q * .018, .0085, 0)
    R.sc.draw(lambda C: C.on(chi) and da <= C.t < (a() if callable(a) else a) and C.pg.draw(pa, mat('wood', *col, p=(.4, 1, .9, .004), rim=0, two=1), xf=C.hand(chi, S) @ m))
def scaglie(C, T, p, v=(0, 0, 0), n=14, col=('#a85444', '#6c302f'), seed=1, y0=0., r=.007): # flakes of paint, they waver down
    u = C.t - T
    if not 0 <= u < 4: return
    q = np.random.default_rng(seed); P0 = np.asarray(p, float) + q.uniform(-1, 1, (n, 3)) * [.006, .06, .05]; V = np.asarray(v, float) + q.normal(0, .18, (n, 3)); k = np.minimum(u, 1.8); P_ = P0 + V * (1 - np.exp(-3 * k)) / 3 + np.stack([.02 * np.sin(5 * u + q.uniform(0, 6, n)), -np.minimum(.72 * k + 0 * P0[:, 1] - .2 * (1 - np.exp(-4 * k)), P0[:, 1] - y0 - .004), .02 * np.cos(4 * u + q.uniform(0, 6, n))], 1); a = q.uniform(0, 6, n) + u * q.uniform(4, 9, n); b = q.uniform(0, 6, n) + u * q.uniform(3, 7, n); A = np.stack([np.cos(a), np.sin(a) * np.cos(b), np.sin(a) * np.sin(b)], 1) * r * q.uniform(.5, 1.4, (n, 1)); B = np.stack([-np.sin(a), np.cos(a) * np.cos(b), np.cos(a) * np.sin(b)], 1) * r * q.uniform(.4, 1.1, (n, 1)); Q = np.stack([P_ - A - B, P_ + A - B * .6, P_ + A * .7 + B, P_ - A * .8 + B * .7], 1).reshape(-1, 3); C.pg.draw(flat(Q, [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)]), mat('flat', *col, two=1, rim=0, line=.6))
