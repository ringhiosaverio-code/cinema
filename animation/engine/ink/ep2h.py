"""Episode 2, part 5: the three lighthouses (a carrier beached in the jungle, a roof with a fire in a lamp, a sea that is about to boil)"""
from .film import *; from .regista import *; from .ep2e import Luogo
from . import fx as FX
from .fx import st_
from .build import join, box, cyl, turned, rope, prism, flat, move, X4, rock
from .luoghi import land

def faro(h=5.0, r=.62):
    """a lighthouse: (stone, red bands, iron, glass). The lamp itself is lume(h): lit or not"""
    st = [turned([(0, 0), (r * 1.25, 0), (r * 1.2, .22), (r, .24), (r * .66, h), (0, h)], (0, 0, 0), 22)]; R_ = lambda y: r - (r * .34) * (y - .24) / (h - .24)
    red = join([turned([(R_(y) + .008, y), (R_(y + h * .11) + .008, y + h * .11)], (0, 0, 0), 22) for y in (h * .24, h * .58)])
    iron = join([cyl(r * .98, .09, (0, h, 0), 22), cyl(r * .72, .08, (0, h + .84, 0), 22), turned([(r * .78, h + .9), (r * .36, h + 1.22), (.05, h + 1.34), (0, h + 1.5)], (0, 0, 0), 20)] + [rope([(r * .5 * np.cos(a), h + .09, r * .5 * np.sin(a)), (r * .5 * np.cos(a), h + .85, r * .5 * np.sin(a))], .022, 6) for a in np.arange(8) * np.pi / 4] + [rope([(r * .9 * np.cos(a), h + .09, r * .9 * np.sin(a)), (r * .9 * np.cos(a), h + .40, r * .9 * np.sin(a))], .016, 5) for a in np.arange(14) * np.pi / 7] + [turned([(r * .9, h + .39), (r * .93, h + .42), (r * .9, h + .45)], (0, 0, 0), 22), box(.42, .9, .08, (0, .02, -r * 1.16))])
    return join(st), red, iron

def disegna_faro(C, F, at, on=True, h=5.0, r=.62, col=('#b8ffc8', '#2fe070')):
    X = X4(at, 0); st, red, iron = F
    C.pg.draw(st, mat('stone', '#d8d2c4', '#b4aca0', '#ece6da', p=(.6, .4, .01, .5, .2, 0, 0, 0), rim=.3), xf=X); C.pg.draw(red, mat('flat', '#a8383c', '#74242c', rim=.3), xf=X); C.pg.draw(iron, mat('metal', '#3a3e48', '#a8b0bc', '#646a76', '#16181f', p=(.35, .8, .35, 0, 0)), xf=X)
    p = np.array(at, float) + [0, h + .46, 0]
    if on:
        C.pg.draw(once('lume_faro_', lambda: cyl(1., 1., (0, -.5, 0), 14)), mat('light', '#8fffb0', glow=1.0, line=0), xf=X4(p, 0, s=(r * .34, .52, r * .34)))
        FX.cards(C, p[None], 3.4, 3.4, FX.GLOW(col[0], col[1], .42, .45))
    else: C.pg.draw(once('lume_faro_', lambda: cyl(1., 1., (0, -.5, 0), 14)), mat('flat', '#2a3a34', '#182420', rim=.2), xf=X4(p, 0, s=(r * .34, .52, r * .34)))

# ================================================================ Terra Selvaggia
class Selva(Luogo):
    """mud (y 0); the carrier lies across +z, its keel at y 0 and its deck at y 6.2; the lighthouse stands on the deck.
    s.alza(t): metres the ship is off the ground; s.va(t): where it has moved to (x, y, z); s.luce(t): the lamp; s.tempio(t): 0..1 the lighthouse coming apart; s.piega(t): the trees behind Banner bend"""
    suolo, sala, hmax, viso = 'terra', 'aperto', 16, .6; sole, colsole = (.55, .60, -.55), (1.18, 1.06, .80)
    sty = dict(line=1.7, hb=.42, hbk=.68, tb=-.14, shade=(.34, .36, .52), mid=(.82, .86, .76), light=(1.06, 1.02, .90), rim='#fff0b8', rimdir=(.6, .4, .5), rimthr=.66, fog0=14, fog1=190, fog='#a8c2a0', fogmax=.82, vig=.34, sat=1.08, con=1.05)
    cielo = dict(zenith='#4a86a0', horizon='#cfe0b8', ground='#6a7a58', clouds=.55, clight='#f4f8e0', cshade='#8aa090', haze=.85, hazedir=(.4, .9), hazew=1., hazecol='#e8f0c0')
    def __init__(s): super().__init__(); s.fill = .62; s.room = None; s.alza = lambda t: 0.; s.va = lambda t: (0., 0., 0.); s.luce = lambda t: True; s.tempio = lambda t: 0.; s.faro_a = None; s.nave_via = False; s.piega = lambda t: 0.; s.nebbia = lambda t: 1.
    def floor(s, x, z):
        X, Z = np.asarray(x, float), np.asarray(z, float); y = .03 * np.sin(1.3 * X + .4) * np.cos(.9 * Z) - .03
        return y if np.ndim(x) or np.ndim(z) else float(y)
    def build(s):
        q = np.random.default_rng(21); ax = np.r_[-np.geomspace(300, 31, 14), np.linspace(-30, 30, 61), np.geomspace(31, 300, 14)]
        s.put(land(ax, ax, s.floor), mat('sand', '#6a5a3a', '#54482e', '#3c3422', p=(.09, 1.7, .5, 1.0), rim=0), flags=2)
        # ferns and tufts
        fo = []
        for i in range(260):
            x, z = q.uniform(-26, 26), q.uniform(-24, 34)
            if abs(x) < 7.5 and -8 < z < 13: continue
            for a in q.uniform(0, 6.3, 6): L_ = q.uniform(.5, 1.1); fo.append(prism([(0, 0), (.09, L_ * .5), (0, L_), (-.09, L_ * .5)], .012, (0, 0, 0), top=1.) if False else flat([(x, -.05, z), (x + .45 * L_ * np.cos(a) - .09 * np.sin(a), .42 * L_, z + .45 * L_ * np.sin(a) + .09 * np.cos(a)), (x + L_ * np.cos(a), .24 * L_, z + L_ * np.sin(a)), (x + .45 * L_ * np.cos(a) + .09 * np.sin(a), .42 * L_, z + .45 * L_ * np.sin(a) - .09 * np.cos(a))], [(0, 1, 2), (0, 2, 3)]))
        s.put(join(fo), mat('flat', '#4a7a34', '#2c5224', two=1, rim=.4))
        # trees: a ring of them, and a wall of them behind the ship
        trunk, leaf = [], [[], [], []]; s.alberi = []
        P_ = [(x, z) for x, z in zip(q.uniform(-42, 42, 150), q.uniform(-34, 66, 150)) if not (abs(x) < 12 and -16 < z < 40) and not (abs(x) < 34 and 12 < z < 34)]
        for x, z in P_:
            h = q.uniform(6., 13.); trunk.append(rope([(x, -.2, z), (x + q.uniform(-.5, .5), h * .55, z), (x + q.uniform(-.9, .9), h, z + q.uniform(-.5, .5))], q.uniform(.16, .34), 7))
            for k in range(3): leaf[int(q.integers(3))].append(rock(q.uniform(1.3, 2.6), int(q.integers(999)), (x + q.uniform(-1.6, 1.6), h + q.uniform(-.8, 1.0), z + q.uniform(-1.6, 1.6)), (1., .48, 1.), k=.45, cut=9))
        s.put(join(trunk), mat('wood', '#5a4632', '#3a2c20', p=(.2, 0, .9, .004), rim=0))
        for L_, c in zip(leaf, (('#3f7434', '#254a22'), ('#56883a', '#335a26'), ('#2f6040', '#1c3c2a'))): L_ and s.put(join(L_), mat('flat', *c, rim=.35, hatch=.35))
        # the trees behind Banner: separate, so that they can bend
        s.pieg = [(x, z, q.uniform(4.5, 6.5), join([rope([(0, -.2, 0), (0, 2.4, 0), (.1, 4.8, 0)], .17, 7)]), join([rock(1.3, 40 + i + k, (q.uniform(-.7, .7), 4.9 + q.uniform(-.4, .6), q.uniform(-.7, .7)), (1., .5, 1.), k=.45, cut=9) for k in range(3)])) for i, (x, z) in enumerate(((-14.2, -3.), (-12.8, .5), (-15.0, 3.2), (-13.4, 6.4), (-14.8, -7.0)))]
        # the ship: hull, deck, island, ribs
        HU = [flat([(-27, 0, 17.6), (25, 0, 17.6), (31, 6.0, 15.0), (-29, 6.0, 15.0)], [(0, 1, 2), (0, 2, 3)]), flat([(25, 0, 17.6), (25, 0, 25), (31, 6.0, 28), (31, 6.0, 15)], [(0, 1, 2), (0, 2, 3)]), flat([(-27, 0, 25), (-27, 0, 17.6), (-29, 6.0, 15), (-29, 6.0, 28)], [(0, 1, 2), (0, 2, 3)]), flat([(25, 0, 25), (-27, 0, 25), (-29, 6.0, 28), (31, 6.0, 28)], [(0, 1, 2), (0, 2, 3)]), flat([(-27, 0, 17.6), (-27, 0, 25), (25, 0, 25), (25, 0, 17.6)], [(0, 1, 2), (0, 2, 3)])]
        s.scafo = join(HU); s.ponte = join([box(60.4, .24, 13.2, (1.0, 5.9, 21.5))]); s.isola = join([box(5.4, 3.4, 3.2, (14, 6.1, 23)), box(3.8, 1.6, 2.4, (14, 9.5, 23)), rope([(14, 11.1, 23), (14, 15, 23)], .08, 7), rope([(12.6, 13.4, 23), (15.4, 13.4, 23)], .05, 6), cyl(.5, 1.3, (17.4, 6.1, 23.6), 12)])
        s.coste = join([box(.20, .14, .14, (0, 0, 0))] + [rope([(x, .15, 17.5), (x * 1.09, 5.7, 15.12)], .07, 6) for x in np.arange(-24, 25, 4.0)] + [rope([(-28.6, 4.0, 15.6), (29.6, 4.0, 15.9)], .06, 6)])
        s.oblo = join([box(.55, .22, .05, (x, 4.7, 15.47)) for x in np.arange(-25, 26, 2.1)] + [box(.5, .26, .05, (x, 10.2, 21.78)) for x in np.arange(12.6, 15.6, .7)])
        s.F = faro(5.0, .72); s.FA = (-5.0, 6.14, 18.6)
    def nave(s, C):
        t = C.t; X = X4(np.asarray(s.va(t), float) + [0, float(s.alza(t)), 0], 0); pg = C.pg
        pg.draw(s.scafo, mat('metal', '#5d6670', '#b8c4cc', '#7d8894', '#2a2e38', p=(.4, .8, .4, 0, 0), rim=.4), xf=X); pg.draw(s.ponte, mat('flat', '#4a4c52', '#303238', rim=.3), xf=X); pg.draw(s.isola, mat('metal', '#77808a', '#d0d8de', '#98a2ac', '#343842', p=(.35, .8, .35, 0, 0)), xf=X); pg.draw(s.coste, mat('flat', '#3c424c', '#262a32', rim=.3), xf=X); pg.draw(s.oblo, mat('flat', '#1c2030', '#10121c', gloss=.5, rim=0), xf=X)
        a = float(s.alza(t))
        if a > .02 and abs(s.va(t)[2]) < 1: FX.cards(C, np.stack([np.linspace(-24, 22, 24), np.full(24, a * .45), np.full(24, 17.4)], 1), 3.2, min(a, .5) * 1.6 + .1, FX.GLOW('#fffbe0', '#ffd870', .85 * min(1, a * 6), .8))
        return X
    def anim(s, C):
        t = C.t; X = s.nave(C); k = float(np.clip(s.tempio(t), 0, 1)); at = (X @ np.r_[np.asarray(s.FA, float), 1.])[:3]
        if t >= C.sc.marks.get('passa', 1e9) and s.faro_a is not None: u = float(np.clip((t - C.sc.marks.get('crolla', 1e9)) / 3.5, 0, 1)); u = u * u * (3 - 2 * u); at = np.asarray(s.FA, float) * (1 - u) + np.asarray(s.faro_a, float) * u # the ship is gone, the lighthouse stays where it was, then comes down
        if k <= .001: disegna_faro(C, s.F, at, on=s.luce(t), h=5.0, r=.72)
        else: # the deck goes from under it: it leans and sinks into itself
            T = np.eye(4); T[:3, :3] = RZ(14 * k); T[:3, 3] = at + [0, -3.4 * k * k, 0]; st, red, iron = s.F
            C.pg.draw(st, mat('stone', '#d8d2c4', '#b4aca0', '#ece6da', p=(.6, .4, .01, .5, .2, 0, 0, 0), rim=.3), xf=T); C.pg.draw(red, mat('flat', '#a8383c', '#74242c', rim=.3), xf=T); C.pg.draw(iron, mat('metal', '#3a3e48', '#a8b0bc', '#646a76', '#16181f', p=(.35, .8, .35, 0, 0)), xf=T)
            if s.luce(t): p = (T @ np.array([0, 5.46, 0, 1.]))[:3]; FX.cards(C, p[None], 3.0, 3.0, FX.GLOW('#b8ffc8', '#2fe070', .6, .5))
        g = float(s.piega(t))
        for i, (x, z, h, tr, lv) in enumerate(s.pieg):
            M_ = X4((x, -.05, z), 0, RZ(-(4 + 30 * g) * (1 + .12 * np.sin(C.tt * 7 + i)) if g else 1.4 * np.sin(C.tt * .8 + i))); C.pg.draw(tr, mat('wood', '#5a4632', '#3a2c20', p=(.2, 0, .9, .004), rim=0), xf=M_); C.pg.draw(lv, mat('flat', '#56883a', '#335a26', rim=.35, hatch=.35), xf=M_)
        n = float(s.nebbia(t))
        if n > .01:
            q = np.random.default_rng(4); P_ = np.stack([q.uniform(-18, 18, 22) + .5 * np.sin(C.tt * .2 + np.arange(22)), q.uniform(.3, 1.3, 22), q.uniform(10.5, 14.5, 22)], 1); FX.cards(C, P_, 4.2, 1.7, FX.SMOKE(C.tt * .12, '#f4f8ec', '#d8e4d0', '#b0c4b0', a=.30 * n, ink=0.), seed=np.arange(22.))

# ================================================================ the roof of the Watch
class Tetto(Luogo):
    """a flat roof (y 0) over the Five Streets; the stair house stands at z 5 with its door and three windows; the lighthouse at (4.4, 2.4) has a fire in place of the lamp. s.porta(t) 0..1: the door; s.luce(t)"""
    suolo, sala, hmax, viso = 'pietra', 'aperto', 14, .6; sole, colsole = (-.45, .60, -.66), (1.20, 1.02, .86)
    sty = dict(line=1.7, hb=.42, hbk=.68, tb=-.14, shade=(.40, .36, .58), mid=(.90, .84, .84), light=(1.06, 1.0, .94), rim='#fff0d0', rimdir=(-.6, .4, .5), rimthr=.66, fog0=30, fog1=300, fog='#d8c4b8', fogmax=.8, vig=.30, sat=1.06, con=1.05)
    cielo = dict(zenith='#4a72a8', horizon='#f0d8c0', ground='#8a7a80', clouds=.5, clight='#fff0e0', cshade='#a898b8', haze=.8, hazedir=(.2, -.98), hazew=.9, hazecol='#ffd8a8')
    def __init__(s): super().__init__(); s.fill = .66; s.room = None; s.porta = lambda t: 0.; s.luce = lambda t: True; s.lampo = lambda t: 0.
    def floor(s, x, z): return np.zeros(np.broadcast(np.asarray(x), np.asarray(z)).shape) if np.ndim(x) or np.ndim(z) else 0.
    def build(s):
        q = np.random.default_rng(33); ST = lambda a, b: mat('stone', a, b, '#c8b8b0', p=(.9, .5, .012, .8, .25, 0, 0, 0), rim=0)
        s.put(box(18, .3, 17, (0, -.3, 0)), ST('#8a7a80', '#706270'), flags=2)
        s.put(join([box(18, .62, .34, (0, 0, -8.4)), box(.34, .62, 17, (-8.9, 0, 0)), box(.34, .62, 17, (8.9, 0, 0)), box(18, .62, .34, (0, 0, 8.4))]), ST('#a89488', '#8a766c'))
        s.put(join([box(18.3, .09, .50, (0, .62, sg * 8.4)) for sg in (1, -1)] + [box(.50, .09, 17.3, (sg * 8.9, .62, 0)) for sg in (1, -1)]), ST('#c8b4a4', '#a89484'))
        # the stair house: a doorway in the middle, three windows
        W = ST('#b8907a', '#946e60')
        s.put(join([box(2.35, 2.9, .24, (-1.73, 0, 5.0)), box(2.35, 2.9, .24, (1.73, 0, 5.0)), box(1.12, .75, .24, (0, 2.15, 5.0)), box(.24, 2.9, 2.0, (-2.9, 0, 6.1)), box(.24, 2.9, 2.0, (2.9, 0, 6.1)), box(5.8, 2.9, .24, (0, 0, 7.1)), box(6.3, .16, 2.6, (0, 2.9, 6.05))]), W)
        s.put(box(1.12, 2.15, .05, (0, 0, 5.9)), mat('flat', '#0e0a12', line=0, black=1))
        s.put(join([box(.80, .92, .06, (x, 1.12, 4.86)) for x in (-2.1, -1.1, 2.0)]), mat('flat', '#232a44', '#141a30', gloss=.6, rim=0))
        s.put(join([p for x in (-2.1, -1.1, 2.0) for p in (box(.94, .08, .14, (x, 1.04, 4.84)), box(.94, .08, .14, (x, 2.04, 4.84)), box(.06, .92, .10, (x, 1.12, 4.83)), box(.07, 1.0, .12, (x - .43, 1.08, 4.84)), box(.07, 1.0, .12, (x + .43, 1.08, 4.84)))] + [box(.07, 2.2, .14, (sg * .60, 0, 4.86)) for sg in (1, -1)]), mat('wood', '#e8dcc8', '#b8a890', p=(.1, 0, .9, .004), rim=.3))
        s.DO = box(1.08, 2.12, .07, (.54, 0, 0))
        # tanks, chimneys, the city
        s.put(join([cyl(.9, 1.5, (-6.6, .7, 3.8), 18), turned([(1.0, 2.2), (.1, 2.75)], (-6.6, 0, 3.8), 18)] + [rope([(-6.6 + a, 0, 3.8 + b), (-6.6 + a, .8, 3.8 + b)], .07, 6) for a in (-.6, .6) for b in (-.6, .6)]), mat('wood', '#7a5c48', '#543e30', p=(.14, 0, .9, .004), rim=.3))
        s.put(join([box(.6, 1.1, .6, (x, 0, z)) for x, z in ((-4.6, 6.8), (7.4, -5.6), (6.2, 6.6))]), ST('#a86a58', '#844e42'))
        cit = [[], [], []]; wn = []
        for i in range(150):
            a = q.uniform(0, 2 * np.pi); R_ = q.uniform(34, 120); x, z = R_ * np.cos(a), R_ * np.sin(a); w, d, h = q.uniform(6, 14), q.uniform(6, 14), q.uniform(6, 24); y0 = -20.
            cit[i % 3].append(box(w, h + 8, d, (x, y0, z), q.uniform(0, 30)))
            if i % 2 == 0: cit[(i + 1) % 3].append(turned([(min(w, d) * .35, y0 + h + 8), (.1, y0 + h + 8 + q.uniform(1, 4))], (x, 0, z), 10))
        for L_, c in zip(cit, (('#8a7a9a', '#685a7c'), ('#a88a94', '#846a7a'), ('#6a6a92', '#4e4e74'))): s.put(join(L_), mat('flat', *c, rim=0, line=.6))
        s.F = faro(2.3, .50); s.FA = (4.4, 0., 2.4)
    def anim(s, C):
        t = C.t; u = float(np.clip(s.porta(t), 0, 1)); C.pg.draw(s.DO, mat('wood', '#6a3a30', '#462420', p=(.12, 0, .9, .004), rim=.3), xf=X4((-.54, 0, 4.90), 104 * st_(u)))
        disegna_faro(C, s.F, s.FA, on=False, h=2.3, r=.50)
        if s.luce(t): p = np.array(s.FA) + [0, 2.42, 0]; P_ = p + np.array([[0, 0, 0], [.10, .0, .04], [-.09, 0, -.03]]); FX.cards(C, P_, [.46, .34, .36], [.80, .56, .62], FX.FLAME(C.tt * 1.4, c1='#c8ffb0', c2='#3fe06a', c3='#127a3a'), seed=np.arange(3) + 2., base=True); FX.cards(C, p[None] + [0, .25, 0], 2.6, 2.6, FX.GLOW('#b8ffc8', '#2fe070', .45, .45))

# ================================================================ the Two Waters
class Mare(Luogo):
    """the deck of the flagship runs towards +z (top at y 0), the sea is at y -1.3. The third lighthouse comes out of the water at z 30: s.sale(t) 0..1; s.luce(t); s.fuma(t) the sails smoke; s.verde(t) the water turns green"""
    suolo, sala, hmax, viso = 'legno', 'aperto', 16, .6; sole, colsole = (.35, .75, -.55), (1.30, .96, .72)
    sty = dict(line=1.7, hb=.42, hbk=.68, tb=-.12, shade=(.38, .32, .56), mid=(.90, .80, .76), light=(1.10, .98, .86), rim='#ffc890', rimdir=(.5, .5, .5), rimthr=.62, fog0=40, fog1=420, fog='#e8b898', fogmax=.7, vig=.30, sat=1.10, con=1.05)
    cielo = dict(zenith='#5a6aa0', horizon='#ffc890', ground='#5a5878', clouds=.45, clight='#ffdcb0', cshade='#a87890', haze=.8, hazedir=(.2, .98), hazew=1., hazecol='#ffa860')
    def __init__(s): super().__init__(); s.fill = .60; s.room = None; s.sale = lambda t: 1.; s.luce = lambda t: True; s.fuma = lambda t: 1.; s.verde = lambda t: 0.; s.ponte = lambda t: True
    def floor(s, x, z): return np.zeros(np.broadcast(np.asarray(x), np.asarray(z)).shape) if np.ndim(x) or np.ndim(z) else 0.
    def build(s):
        WO = mat('wood', '#8a6244', '#64442e', p=(.12, 0, .9, .004), rim=0); q = np.random.default_rng(7)
        s.P1 = join([box(2.6 - .55 * max(0, z - 1.0), .09, .25, (0, -.09 - q.uniform(0, .006), z), q.uniform(-.8, .8)) for z in np.arange(-7.5, 4.6, .27)])
        s.P2 = join([rope([(sg * 1.35, .78, -7.5), (sg * 1.35, .80, 1.0), (sg * .28, .86, 4.6)], .05, 7) for sg in (1, -1)] + [cyl(.05, .80, (sg * (1.35 if z <= 1 else 1.35 - (z - 1) * .297), 0, z), 8) for sg in (1, -1) for z in (-6.8, -5.4, -4.0, -2.6, -1.2, .2, 1.6, 3.0)] + [rope([(0, .0, 4.6), (0, 1.15, 6.0)], .09, 8)])
        s.P3 = join([prism([(-1.5, -8), (1.5, -8), (1.45, 1.2), (.30, 5.0), (-.30, 5.0), (-1.45, 1.2)], 1.3, (0, -1.45, 0), top=1.0), box(.22, 7.0, .22, (0, 0, -6.6))])
        s.VE = flat([(0, 7.0, -6.6), (0, 2.6, -6.6), (2.6, 2.9, -6.2), (0, 6.6, -6.6), (-2.4, 3.0, -6.3)], [(0, 1, 2), (3, 4, 1)])
        CA = mat('flat', '#e8d8c0', '#a89090', rim=.3, two=1); HU = mat('wood', '#5c3c30', '#3a261e', p=(.2, 0, .9, .004), rim=.2)
        s.H = join([prism([(-3.2, -.9), (2.6, -.9), (4.6, 0), (2.6, .9), (-3.2, .9)], 1.3, (0, -.2, 0), top=1.14), box(.16, 6.2, .16, (-.9, 1.0, 0)), box(.14, 4.8, .14, (1.7, 1.0, 0))])
        s.S = join([flat([(-.9, 6.8, 0), (-.9, 2.0, 0), (1.3, 2.2, .35)], [(0, 1, 2)]), flat([(1.7, 5.5, 0), (1.7, 1.8, 0), (3.6, 1.9, .28)], [(0, 1, 2)])]); s.MT = (HU, CA)
        s.navi = [(x, z, y, k) for x, z, y, k in ((-15, 12, 70, 1.0), (13, 18, 110, 1.1), (-22, 34, 80, 1.2), (21, 40, 100, 1.3), (-12, 52, 95, 1.1))]; s.F = faro(8.0, 1.3)
    def anim(s, C):
        t = C.t; tt = C.tt; pg = C.pg
        v = float(s.verde(t)); c0 = tuple(int(round(a * (1 - v) + b * v)) for a, b in zip((0x46, 0x52, 0x82), (0x2a, 0x8a, 0x6a))); c1 = tuple(int(x * .66) for x in c0)
        pg.draw(once('acqua2h_', lambda: box(600, .02, 600, (0, 0, 200))), mat('flat', '#%02x%02x%02x' % c0, '#%02x%02x%02x' % c1, rim=0, hatch=.3), xf=X4((0, -1.32, 0), 0), flags=2)
        q = np.random.default_rng(31); n = 150; xs = q.uniform(-40, 40, n); zs = q.uniform(-20, 80, n); ph = q.uniform(0, 6.3, n); b = once('riflesso_', lambda: box(1, .005, 1, (0, 0, 0)))
        for j in range(n):
            if abs(xs[j]) < 2.2 and -9 < zs[j] < 6: continue
            pg.draw(b, mat('light', '#ffd8a0' if v < .5 else '#c8ffd8', glow=.25, line=0), xf=X4((xs[j] + .18 * np.sin(tt * 1.3 + ph[j]), -1.29, zs[j]), 0, s=((.35 + .5 * q.random()) * (1 + .3 * np.sin(tt * 2.1 + ph[j])), 1., .05 + .003 * max(0, zs[j]))))
        if s.ponte(t): pg.draw(s.P1, mat('wood', '#8a6244', '#64442e', p=(.12, 0, .9, .004), rim=0)); pg.draw(s.P2, mat('wood', '#6a4630', '#492e20', p=(.10, 0, .9, .004), rim=.3)); pg.draw(s.P3, s.MT[0]); pg.draw(s.VE, s.MT[1])
        sm = float(s.fuma(t)); fumi = []
        if s.ponte(t) and sm > 0: fumi += [(1.2, 3.4, -6.4), (-1.0, 4.6, -6.5)]
        for i, (x, z, y, k) in enumerate(s.navi):
            X = X4((x, -1.3 + .09 * np.sin(tt * .9 + i * 2), z), y, s=k); pg.draw(s.H, s.MT[0], xf=X); pg.draw(s.S, s.MT[1], xf=X)
            if sm > 0: fumi += [(x, 4.6 * k, z), (x + .8, 3.2 * k, z + .3)]
        for i, p in enumerate(fumi): u = (tt * .42 + i * .137) % 1; P_ = np.array(p) + [.7 * u, 2.2 * u, .2 * u]; FX.cards(C, P_[None], .5 + 1.6 * u, .5 + 1.6 * u, FX.SMOKE(tt * .5, '#a89890', '#6a5a60', '#342830', a=.7 * sm * (1 - u * .8), ink=.3), seed=i * 3.)
        r = float(np.clip(s.sale(t), 0, 1)); y = -1.3 - 9.6 * (1 - r)
        disegna_faro(C, s.F, (0, y, 30), on=s.luce(t), h=8.0, r=1.3)
        if .01 < r < .995:
            a = np.arange(22) * .2856; u = np.mod(tt * 1.7 + a * 1.9, 1.); P_ = np.stack([1.9 * np.cos(a) * (1 + u * .6), -1.3 + 1.6 * np.sin(np.pi * u), 30 + 1.9 * np.sin(a) * (1 + u * .6)], 1); FX.cards(C, P_, .9, .9, FX.GLOW('#ffffff', '#bfe0e0', .5, .9))
