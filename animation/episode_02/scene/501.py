"""501 — il posto di Scott. Una tavola fatta di porte nella cisterna, un posto apparecchiato davanti a una sedia vuota, una parola detta piano, e una donna alta un centimetro"""
from ink.regista import *; from ink.ep2b import *; from ink.ep2b import _B; from ink import core as _c; from ink.ep2c import coltello; from ink.luoghi import crate_, branda; from ink.sets import Set; from ink.film import Ctx; from ink.cast import cast, _made; from ink.suits import Wings; import copy

TY = .63 # the top of the doors
PC = V3(.82, TY, .15) # Scott's plate
RR, RY_ = .109, .018 # where one walks on its rim, how high it is
def rim(a): return PC + V3(RR * np.sin(np.radians(a)), RY_, RR * np.cos(np.radians(a)))
KG, O = 150., V3(60., 0., 0.) # the small world: 150 times larger, so that 1.69 m are 1.1 cm
PH = rim(112.) # where she stops: the origin of the small world
KM = np.eye(4); KM[:3, :3] *= KG; KM[:3, 3] = O - KG * PH # the world -> the small world
def mac(p): return O + (np.asarray(p, float) - PH) * KG
def mic(p): return PH + (np.asarray(p, float) - O) / KG

class Scala:
    """the page, seen through a glass that makes things larger (or smaller): meshes and pen strokes go through K"""
    def __init__(s, pg, K):
        s.pg, s.K, s.k = pg, K, float(np.linalg.norm(K[:3, 0])); s.eye = (np.linalg.inv(K) @ np.r_[pg.eye, 1.])[:3]; s.f, s.W = pg.f, pg.W
    def newid(s): return s.pg.newid()
    def draw(s, m, mt, oid=None, flags=0, xf=None, tint=None, tex=None):
        X = np.eye(4)
        if xf is not None: X[:3] = np.asarray(xf, float).reshape(-1)[:12].reshape(3, 4)
        def uno(q):
            if q[0] == _c.KIND['eye']: q = q.copy(); q[25:28] = s.K[:3, :3] @ q[25:28] + s.K[:3, 3]; q[28] *= s.k # the eye is painted about its own centre
            if s.k > 1 and np.abs(q[4:7] - _c.hexc('#99a1a9')).max() < .01: q = mat('flat', '#453c38', '#2a2428', rim=.2) # a buckle as wide as a door must not glare like a sheet of paper
            return q
        mt = [uno(q) for q in mt] if isinstance(mt, list) else uno(mt)
        return s.pg.draw(m, mt, oid=oid, flags=flags, xf=s.K @ X, tint=tint, tex=tex)
    def stroke(s, pts, w, col=None, alpha=1, bias=.002, wmax=99, glow=0):
        P_ = np.asarray(pts, float) @ s.K[:3, :3].T + s.K[:3, 3]; w = np.asarray(w, float); s.pg.stroke(P_, np.where(w > 0, w * s.k, w), col=col, alpha=alpha, bias=bias * s.k, wmax=wmax if wmax >= 99 else wmax * s.k, glow=glow)

def porta(x0, x1, z0, z1, y, seed=0): # a door laid flat, its face up: 0 paint 1 paint in the sunk panels 2 brass
    cx, cz, w, d = (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0; M_ = [box(w, .052, d, (cx, y - .052, cz), g=0)]
    for a, b in ((x0 + .11, x0 + w * .46), (x0 + w * .56, x1 - .11)):
        c, L_, D_ = (a + b) / 2, b - a, d - .20; M_ += [box(L_ - .03, .0012, D_ - .03, (c, y, cz), g=1)] + [box(L_, .005, .020, (c, y, cz + g * D_ / 2), g=0) for g in (1, -1)] + [box(.020, .005, D_, (c + g * L_ / 2, y, cz), g=0) for g in (1, -1)]
    kx = x0 + w * .51; g_ = 1 if seed % 2 else -1; M_ += [ball_((kx, y + .030, cz + g_ * (d / 2 - .075)), .024, g=2), cyl(.008, .024, (kx, y, cz + g_ * (d / 2 - .075)), 10, g=2), cyl(.034, .004, (kx, y, cz + g_ * (d / 2 - .075)), 16, g=2)]
    M_ += [box(.085, .004, .030, (a, y - .001, cz - g_ * (d / 2 - .020)), g=2) for a in (x0 + .22, cx, x1 - .22)]; return join(M_)

PROF_P = [(0, .006), (.070, .006), (.098, .018), (.120, .018), (.122, .014), (.078, .001), (0, .001)] # a plate with a flat rim: one can walk on it
def piatto(r=1.): return turned([(a * r, b) for a, b in PROF_P], (0, 0, 0), 56)

def davanti(C, p, m): return float(np.dot(np.asarray(p, float) - C.eye, nz(np.asarray(C.at, float) - C.eye))) > m # a glow behind the lens turns into a pale square

class Cena(Cisterna):
    """the same tank, the camp beds pushed to the wall, and in the middle a table made of doors"""
    def anim(s, C):
        if davanti(C, s.lume(C.t), .55): super().anim(C)
    def build(s):
        super().build()
        def via(it): # what stood in the middle of the empty tank
            m, xf = it[0], it[3]
            if xf is not None: return False
            a, b = m.P.min(0), m.P.max(0); c = (a + b) / 2
            return b[1] < .62 and a[1] > -.01 and np.hypot(c[0] - s.TUBO[0], c[2] - s.TUBO[1]) > .3
        s.items = [it for it in s.items if not via(it)]
        BR = [mat('wood', '#7a5442', '#523638', p=(.1, 0, .9, .004), rim=0), mat('flat', '#8a92b0', '#5e6488', rim=0), mat('flat', '#b8a080', '#86705e', rim=0)]
        [s.put(branda(at, yw, i, 0), BR) for i, (at, yw) in enumerate((((.10, 0, 2.17), 2), ((-2.05, 0, -1.35), 56)))]
        s.put(join([crate_((-1.20, 0, .06), 8, .60), crate_((.52, 0, .05), -10, .60), box(.52, .032, .40, (-1.20, .545, .06), 8), box(.52, .032, .40, (.52, .545, .05), -10)]), WOOD('#a87a4c', '#7a5438'))
        OT = mat('metal', '#a8803c', '#ffe8a0', '#d8b060', '#3a2a1c', p=(.3, .9, .3, 0, 0))
        s.put(porta(-1.62, -.32, -.35, .45, TY, 1), [mat('wood', '#4f8a7e', '#356058', p=(.09, 0, .9, .003), rim=0), mat('wood', '#437a70', '#2e544e', p=(.09, 0, .9, .003), rim=0), OT])
        s.put(porta(-.30, 1.02, -.37, .43, TY - .002, 2), [mat('wood', '#b8763c', '#86502e', p=(.09, 0, .9, .003), rim=0), mat('wood', '#a4672f', '#784626', p=(.09, 0, .9, .003), rim=0), OT])
        TE = mat('flat', '#e8dcc4', '#b4a494', rim=0); ST = mat('flat', '#8a4a28', '#5c2e1c', rim=0); PA = mat('flat', '#d8a860', '#a87840', rim=0)
        s.posti = [(-1.18, -.18), (-.46, -.19), (.28, -.19), (-1.18, .27), (-.46, .26), (.26, .26), (-1.44, .04)]
        for i, (x, z) in enumerate(s.posti):
            y = TY; s.put(piatto(.86), TE, xf=X4((x, y, z), 37 * i)); s.put(cyl(.052, .003, (x, y + .005, z), 18), ST)
            s.put(join([cyl(.028, .070, (0, 0, 0), 14, r2=.033), cyl(.030, .002, (0, .070, 0), 14, g=1)]), [mat('flat', ('#8ab0c8', '#c8704c', '#d8c070', '#8aa86a')[i % 4], rim=0), BLACK], xf=X4((x + (.13 if i < 6 else .02), y, z + (.02 if i < 6 else -.14))))
            s.put(join([box(.008, .003, .095, (0, 0, -.01)), box(.022, .004, .032, (0, 0, .05))]), SOOT, xf=X4((x - (.12 if i < 6 else 0), y, z + (0 if i < 6 else .13)), 4 * i - 8 + (0 if i < 6 else 90)))
        s.put(join([_B((-.10, TY + .032, .05), .055, (1.5, .6, .85)), _B((-.02, TY + .026, -.03), .040, (1.2, .65, 1))]), PA)
        # Scott's place: the plate, the stew, a fork on the left (the knife is laid tonight, in front of us)
        s.put(piatto(1.), mat('flat', '#b4aa9a', '#867c76', rim=0, gloss=.1), xf=X4(tuple(PC)))
        q = np.random.default_rng(8); s.put(cyl(.064, .0035, (0, .004, 0), 30), ST, xf=X4(tuple(PC)))
        s.put(join([_B((x, .0085, z), r, (1, .55, 1)) for x, z, r in zip(q.uniform(-.04, .04, 9), q.uniform(-.04, .04, 9), q.uniform(.008, .016, 9))]), mat('flat', '#6a3220', '#46201a', rim=0), xf=X4(tuple(PC)))
        s.put(join([_B((x, .0090, z), .0085, (1, .6, 1)) for x, z in zip(q.uniform(-.045, .045, 7), q.uniform(-.045, .045, 7))]), mat('flat', '#e8902c', '#b86420', rim=0), xf=X4(tuple(PC)))
        s.put(forchetta(), mat('metal', '#b0b8c4', '#ffffff', '#d0d8e0', '#4a5060', p=(.3, .8, .4, 0, 0)), xf=X4((.84, TY + .002, .30), 90))
        s.put(join([cyl(.033, .088, (0, 0, 0), 16, r2=.038)]), mat('flat', '#c8543c', '#8a343a', rim=.3), xf=X4((.66, TY, .32)))

class Piccolo(Set):
    """the same room for somebody one centimetre tall"""
    live = False; sole = Cisterna.sole; hmax = 40; viso = .25; floor = staticmethod(zero)
    def __init__(s, base): super().__init__(); s.base = base; s.fill = .80; s.room = None; s.made = True; s.luce_ = lambda C: []
    def dress(s, C):
        P2 = Scala(C.pg, KM)
        for m, mt, fl, xf, ti in s.base.items: P2.draw(m, mt, flags=fl, xf=xf, tint=ti)
        return s.look(C)
    def look(s, C):
        pg = C.pg; d = nz(np.asarray(s.base.sole, float)); a = np.asarray(C.at, float); sh = pg.shadow_sun(d, a, 9., size=3072, depth=60); pg.light(sun(d, np.asarray(hexc(s.base.colsole)) * .85), (sh, 1))
        for i, l in enumerate(s.base.luci(C)):
            p, c, r = l[:3]; pg.light(lamp(tuple(mac(p)), np.asarray(hexc(c) if isinstance(c, str) else c, float), r * KG), None)
        pg.light(lamp(tuple(O + [-2.2, 3.4, -2.6]), np.array([.55, .40, .26]), 9.), None); pg.light(lamp(tuple(O + [3.0, 2.2, 1.5]), np.array([.22, .16, .34]), 8.), None)
        if float(np.linalg.norm(np.asarray(C.eye, float) - C.at)) < 3.: pg.light(lamp(tuple(np.asarray(C.eye, float) + [0, -.35, 0]), np.array([.34, .28, .24]), 4.5), None) # close on her: a soft light by the lens
        return style(**{**s.base.sty, 'fog0': 90, 'fog1': 1500}), sky(**s.base.cielo)

def spicchio(r=.0105): # a slice of orange, standing on its straight edge: 0 peel 1 pith 2 flesh
    def half(rr, t, g, y0=0.): a = np.linspace(0, np.pi, 25); return prism([(rr * np.cos(q), rr * np.sin(q)) for q in a], t, (0, -t / 2, y0), g=g)
    M_ = [half(r, .0052, 0), half(r * .86, .0057, 1), half(r * .77, .0061, 2)]
    for q in np.linspace(0, np.pi, 6)[1:-1]: M_ += [box(r * .76, .0064, r * .035, (r * .38 * np.cos(q), -.0032, r * .38 * np.sin(q)), -float(np.degrees(q)), g=1)]
    return join(M_)
ARANCIO = lambda: [mat('flat', '#f0801c', '#b85010', rim=.6), mat('flat', '#fff0cc', '#e0c49c', rim=0), mat('flat', '#ffae3c', '#e8801c', rim=.3, gloss=.5)]

def a_tavola(n, base): # indoors they take the wings off: the same uniform, without them
    if n not in _made: a = copy.copy(cast(base)); a.extra = [f for f in a.extra if not isinstance(getattr(f, '__self__', None), Wings)]; a.role = n; _made[n] = a

def scene():
    a_tavola('sam.tavola', 'sam.senza'); a_tavola('torres.tavola', 'torres'); st = Cena(); st.build(); st.made = True; R = Regia(501, st, 'cabina', ['ronzio .08'], 'posto', dentro=.5); sc, M = R.sc, R.M; sc.saldo = 1; T_ = lambda k: M.get(k, 1e9); D = dict; A_ = lambda *a: np.array(a, float)
    V = lambda *c: np.stack(np.broadcast_arrays(*c), -1); S_ = lambda a, b, tt: st_((np.asarray(tt, float) - a) / (b - a)); R.fov_ = dict(cu=32, mcu=38, ms=44)
    pc = Piccolo(st)
    may, ca, s, ka, kt, sm, sh, to, ye, na, ho = R.cast('may .72 .76 172 fermo +no; cassie 1.10 -.50 335 fermo +no; steve 1.62 .72 228 fermo +no; kamala .26 .95 180 seduto +no; kate -.46 .93 180 seduto +no; sam.tavola .30 -.87 0 seduto +no; shangchi -.46 -.88 0 seduto +no; torres.tavola -1.18 -.86 0 seduto +no; yelena -2.12 .04 90 seduto +no; natasha -1.18 .95 180 seduto +no; hope 60 0 190 fermo +no -')
    SED = [ka, kt, sm, sh, to, ye, na]; AZ = {}
    for r in SED: r.arms('ginocchia', .55, t=-1, fade=.01); r.lean(x=7, t=-1, fade=.01)
    # ------------------------------------------------ chairs: one for each, none like another
    SEDIE = dict(kamala=(.26, .95, 180, 'sgabello', '#c8704c'), kate=(-.46, .93, 180, 'cassa', '#a87a4c'), sam=(.30, -.87, 0, 'sgabello', '#6a8a8a'), shangchi=(-.46, -.88, 0, 'sedia', '#8a5c44'), torres=(-1.18, -.86, 0, 'cassa', '#94603c'), yelena=(-2.12, .04, 90, 'sedia', '#b88a50'), natasha=(-1.18, .95, 180, 'sedia', '#7a5442'), steve=(1.60, .15, 270, 'sedia', '#d8a434'))
    def mobile(kind, h):
        if kind == 'sedia': return sedia(h=h)
        if kind == 'cassa': return crate_((0, 0, 0), 6, h / .914)
        return join([cyl(.17, .045, (0, h - .045, 0), 18)] + [rope([(a * .15, 0, b * .15), (a * .09, h - .03, b * .09)], .022, 7) for a in (1, -1) for b in (1, -1)])
    CH = {n: (mobile(k, sedile(R.chi[n].b)), WOOD(c, _c.mix(c, '#20101c', .35)), x, z, yw) for n, (x, z, yw, k, c) in SEDIE.items()}
    def sedie_(pg, t):
        for n, (m, mt, x, z, yw) in CH.items():
            u = float(S_(T_('su_' + n) - .05, T_('su_' + n) + .55, t)); f = yv(yw); p = V3(x, 0, z) - f * (.025 + .27 * u); pg.draw(m, mt, xf=X4(tuple(p), yw + (7 if n in ('sam', 'yelena', 'torres') else -9) * u))
    # ------------------------------------------------ what is on the table and moves
    INO = mat('metal', '#b0b8c4', '#ffffff', '#d0d8e0', '#4a5060', p=(.3, .8, .4, 0, 0)); MAN = mat('flat', '#5a3a2a', '#321f18', rim=0)
    KN = Cosa(R, coltello(), [INO, MAN]).mano('cassie', 'R', -1, off=(-.045, -.034, .026), r=RY(-90))
    FER = mat('metal', '#4a5058', '#c8d0dc', '#6a7280', '#1c1e26', p=(.3, .8, .4, 0, 0))
    PEN = join([turned([(0, 0), (.090, .004), (.112, .045), (.110, .120), (.116, .128), (.105, .128), (.100, .050), (0, .030)], (0, 0, 0), 28), rope([(-.114, .118, 0), (-.085, .185, 0), (0, .205, 0), (.085, .185, 0), (.114, .118, 0)], .0055, 7)]); BRO = cyl(.101, .002, (0, .095, 0), 26)
    MES = join([turned([(0, -.022), (.022, -.018), (.033, 0), (.030, 0), (.018, -.013), (0, -.016)], (0, 0, 0), 16), rope([(.030, 0, 0), (.070, .050, 0), (.115, .140, 0)], .006, 7)])
    FY = yv(172.); LF = V3(FY[2], 0, -FY[0]); PP = V3(.72, .90, .76) + FY * .27 + LF * .15 # the pot, on May's left
    may.reach('L', tuple(PP + LF * .075 + V3(0, .175, 0) - FY * .05), t=-1, dur=60, fade=.01, point=tuple(FY * .6 - LF * .8), palm=(0, -1, 0)); may.hands('presa', 'presa', t=-1)
    W0 = PP + V3(0, .30, 0) - LF * .06; W1 = V3(.82, .90, .34)
    def ramaiolo(tt): # up from the pot, over the plate, back
        t = np.asarray(tt, float); u = (S_(.5, 1.5, t) - S_(2.7, 3.8, t))[..., None]; return W0 + (W1 - W0) * u + np.stack([0 * t, .08 * np.sin(np.pi * np.clip(u[..., 0], 0, 1)), 0 * t], -1)
    may.reach('R', ramaiolo, t=-1, dur=60, fade=.01, point=(-.25, -.45, -.85), palm=(.8, -.5, 0)); may.lean(x=20, t=-1, fade=.01); may.look(tuple(PC), t=-1); may.mood('serio', .3, t=-1)
    def pentola_(pg, C):
        if not C.on('may') or C.t >= T_('posata'): return
        pg.draw(PEN, FER, xf=X4(tuple(PP), 82)); pg.draw(BRO, mat('flat', '#8a4a28', '#5c2e1c', rim=0), xf=X4(tuple(PP)))
        e = C.ev['may']; h = (C.hand('may', 'R') @ np.array([0, 0, 0, 1.]))[:3]; pg.draw(MES, INO, xf=X4(tuple(h + FY * .045 + V3(-.02, -.11, 0)), 80, None))
        u = float(S_(1.35, 1.7, C.t) - S_(2.5, 2.9, C.t))
        if u > .05: a = h + FY * .075 + V3(-.02, -.125, 0); pg.draw(rope([tuple(a), tuple(a + [.004, -.07, -.008]), (.822, TY + .02, .165)], .0045 * u, 6), mat('flat', '#9a5a30', '#6a3420', rim=0))
    def pentola_posata(pg, C):
        if C.t >= T_('posata'): pg.draw(PEN, FER, xf=X4((-.78, TY, .02), 30)); pg.draw(BRO, mat('flat', '#8a4a28', '#5c2e1c', rim=0), xf=X4((-.78, TY, .02))); pg.draw(MES, INO, xf=X4((-.79, TY + .12, .02), 200))
    def fumo(pg, C): # it gets cold: three threads of steam, fewer and fewer
        k = 1. - .7 * float(S_(6, 60, C.t))
        for i in range(3):
            h = np.linspace(0, 1, 14); x = PC[0] + (i - 1) * .030 + .012 * np.sin(7 * h - 2.2 * C.tt + 2 * i) * h; z = PC[2] + .02 * (i % 2) + .009 * np.cos(6 * h - 1.7 * C.tt + i) * h; y = PC[1] + .022 + h * (.11 + .02 * i); w = .0024 * np.sin(np.pi * np.clip(h * .92 + .05, 0, 1)) * (.6 + .4 * np.sin(5 * h - 3 * C.tt + i)); pg.stroke(np.stack([x, y, z], 1), np.maximum(w, .0002) * k, col='#fff2dc', alpha=.34 * k)
    CAND = [(-.86, .08), (.02, .06)]
    def candele(pg, C):
        for i, (x, z) in enumerate(CAND):
            pg.draw(join([cyl(.030, .006, (0, 0, 0), 14, g=1), cyl(.014, .085, (0, .006, 0), 12)]), [mat('flat', '#f4ead0', '#d0bc98', rim=.5), FER], xf=X4((x, TY, z)))
    def fiamme(C):
        if C.sc.stage is st and C.x['kind'] in ('cu', 'mcu'): return
        if C.sc.stage is st:
            for i, (x, z) in enumerate(CAND): p = V3(x, TY + .092, z); FX.cards(C, p[None], .030, .065, FX.FLAME(C.tt + i), seed=1. + i, base=True); FX.cards(C, (p + [0, .03, 0])[None], .30, .30, FX.GLOW('#ffd890', '#ff8a30', .24, .5))
        else:
            for i, (x, z) in enumerate(CAND):
                p = mac(V3(x, TY + .092, z))
                if not davanti(C, p, .2 * KG): continue
                FX.cards(C, p[None], .030 * KG, .065 * KG, FX.FLAME(C.tt + i), seed=1. + i, base=True); FX.cards(C, (p + [0, .03 * KG, 0])[None], .26 * KG, .26 * KG, FX.GLOW('#ffd890', '#ff8a30', .22, .5))
            L_ = st.lume(C.t)
            if davanti(C, mac(L_), .55 * KG): FX.cards(C, mac(L_ - [0, .04, 0])[None], .9 * KG, .9 * KG, FX.GLOW('#ffe0a0', '#ff9a3c', .40, .7))
    # ------------------------------------------------ the slice, and who carries it
    SP = spicchio()
    def fetta(C):
        """where the slice is, in the small world (4x4), or None"""
        if not C.on('hope'): return None
        e = C.ev['hope']; i = C.i; f = e['fw'][i] * [1, 0, 1]; f = nz(f); yw = float(np.degrees(np.arctan2(f[0], f[2]))); h = (C.hand('hope', 'L')[:3, 3] + C.hand('hope', 'R')[:3, 3]) / 2
        su_ = h + V3(0, .07, 0); u = float(S_(T_('posa') + .1, T_('posa') + 1.0, C.t))
        if C.t < T_('posa') + .1: p, a = su_, 0.
        else: p = su_ * (1 - u) + M['qui'] * u; a = u
        return p, yw, a
    def fetta_(pg, C, K):
        q = fetta(C)
        if q is None: return
        p, yw, a = q
        if C.t >= T_('posa') + 1.0: p, yw, a = M['qui'], M['yaw_qui'], 1.
        X = X4(tuple(p), yw, RY(yw) @ RX(-90 + 90 * a), s=KG); Pg = pg if K is None else Scala(pg, K); Pg.draw(SP, ARANCIO(), xf=X)
    def persone(pg, C, K, chi):
        P2 = Scala(pg, K); old = pg.fig; pg.fig = 128
        for n in chi:
            e = C.ev.get(n)
            if e is None or not e['r'].on(C.t): continue
            e['a'].ink(P2, e['pl'], C.i, oid=P2.newid(), eyemat=e['r'].eyemat)
        pg.fig = old
    def mondo(C):
        big = C.sc.stage is pc; pg = Scala(C.pg, KM) if big else C.pg
        sedie_(pg, C.t); candele(pg, C); pentola_(pg, C); pentola_posata(pg, C)
        if big:
            persone(C.pg, C, KM, [n for n in C.ev if n != 'hope'])
            C2 = Ctx(**{**C.__dict__, 'pg': pg}); KN.disegna(C2); fetta_(C.pg, C, None)
        else:
            fumo(pg, C)
            Ki = np.linalg.inv(KM); persone(C.pg, C, Ki, ['hope']); fetta_(C.pg, C, Ki)
        fiamme(C)
    sc.draw(mondo)
    def seduto_(r, x, z, yaw, t): r.pos = V3(x, 0, z); r.yaw = yaw; r.do('seduto', t=t, fade=.55, loop='pp')
    # ================================================= a table made of doors
    sc.sfx('versa', t=1.3, gain=.45); sc.sfx('piatti', t=.3, gain=.18); sc.sfx('piatti', t=3.9, gain=.2)
    ca.look(tuple(PC), t=-1); s.look(tuple(PC), t=-1); s.mood('stanco', .35, t=-1); ca.mood('calmo', t=-1); ka.look('may', t=-1); kt.look('cassie', t=-1); sm.look('steve', t=-1); sh.look('shangchi:low', t=-1); to.look('sam', t=-1); ye.look('natasha', t=-1); na.look('may', t=-1)
    # Cassie has a knife, and leans in to lay it
    TP = M['coltello'] = 5.35; PK = V3(.80, TY + .010, .005); W_ = PK + V3(.075, .055, -.055)
    ca.lean(x=13, t=-1, fade=.01); ca.lean(x=36, t=TP - 1.25, fade=.9); ca.lean(x=8, t=TP + .65, fade=.8)
    def coltello_via(tt):
        t = np.asarray(tt, float); u = (S_(TP - 1.1, TP - .1, t))[..., None]; v = (S_(TP + .35, TP + 1.1, t))[..., None]; a = V3(.98, .96, -.27); return a + (W_ - a) * u + (V3(1.02, .90, -.33) - W_) * v + np.stack([0 * t, .07 * np.sin(np.pi * u[..., 0]) * (1 - v[..., 0]), 0 * t], -1)
    ca.reach('R', coltello_via, t=-1, dur=TP + 2.3, fade=.01, point=(-.55, -.45, .70), palm=(-.1, -1, -.1)); ca.hands(None, 'pizzico', t=-1); ca.hands(None, 'molle', t=TP + .2)
    KN.qui(tuple(PK), 262, t=TP); sc.sfx('metallo_vibra', t=TP, gain=.12); sc.sfx('piatti', t=TP + .02, gain=.22)
    sc.cut('free', t=0, eye=(-2.45, 1.98, -.95), at=(.20, .72, .20), eye2=(-2.20, 1.86, -.86), fov=60); sc.wait(3.9)
    s.look('cassie:handR', t=sc.t + .1)
    sc.cut('free', eye=(.12, 1.20, -.34), at=(.98, .74, .06), eye2=(.18, 1.14, -.30), fov=54); sc.wait(2.75)
    # ---- May serves
    t = sc.t; may.release(S='R', t=t - .5); may.reach('R', tuple(PP - LF * .08 + V3(0, .175, 0) - FY * .04), t=t - .5, dur=30, fade=.5, point=tuple(FY * .6 + LF * .8), palm=(0, -1, 0)); may.lean(x=4, t=t - .5, fade=.6); may.turn(92, t=t - .2, fade=.5); M['posata'] = t; may.release(t=t); may.arms('fianchi', .9, t=t, fade=.01, side='L'); may.hands('molle', 'molle', t=t)
    may.at(.74, .80, 100, t=t, do='fermo'); may.look((1.60, 1.38, .70), t=t, head=.6); s.look('may', t=t + .3); ca.lean(x=4, t=t - .4, fade=.3); ca.look('steve', t=t + .2)
    R.dice(1, (0, 'may', 138, 'mcu', D(push=.05, hide=('steve',))), look=False, dopo=.30)
    s.look((.70, 1.20, .10), t=sc.t - .15, head=.35); s.mood('triste', .45, t=sc.t - .2); may.look((1.60, 1.38, .70), t=sc.t, head=.6)
    R.dice(2, (0, 'steve', 196, 'cu', D(push=.04)), look=False, dopo=.55)
    # ---- it is her father's
    t = sc.t; ca.release(t=t - .5); ca.at(1.28, -.55, 8, t=t - .02, do='fermo'); ca.lean(x=0, t=t, fade=.01); ca.look('steve', t=t); ca.mood('dolce', .5, t=t); may.look('cassie', t=t + .3)
    a = R.dice(3, (0, 'cassie', 338, 'cu', D(push=.07, hide=('may',), style=D(hk=0.))), look=False, dopo=.15); L3 = a['t1'] - a['t0']; s.look('cassie', t=a['t0'] + .25); s.mood('stupore', .25, t=a['t0'] + .4); ca.look((1.60, .60, .15), t=a['t0'] + .30 * L3, head=.6); ca.look('steve', t=a['t0'] + .70 * L3); ka.look('steve', t=a['t0']); na.look('steve', t=a['t0'] + .5); sm.look('cassie', t=a['t0'])
    s.look('cassie', t=sc.t - .2); s.mood('triste', .5, t=sc.t); sc.cut('cu', 'steve', az=196, fov=30, push=.05); sc.wait(1.0); s.look((.70, 1.20, .10), t=sc.t - .1, head=.35); s.nod(3, t=sc.t + .15, dt=.5); sc.wait(.85)
    # ================================================= Steve sits, as on a thing that might break
    t = sc.t; s.at(1.86, .57, 196, t=t, do='fermo'); s.look((1.80, .86, .28), t=t, head=1.); s.mood('serio', .25, t=t); ca.at(1.34, -.62, 8, t=t, do='fermo'); may.at(.78, .86, 212, t=t, do='fermo')
    HR = V3(1.815, .945, .305); s.reach('L', lambda q, t=t: V(HR[0] + .0 * np.asarray(q, float), HR[1] + .10 * (1 - S_(t + .15, t + 1.25, q)), HR[2] + .10 * (1 - S_(t + .15, t + 1.25, q))), t=t - .02, dur=8, fade=.01, point=(-.15, -.35, -.92), palm=(0, -1, .2)); s.hands('molle', 'molle', t=t); s.hands('coppa', None, t=t + 1.0, fade=.4); s.lean(x=10, t=t, fade=.01); sc.sfx('legno_geme', t=t + 1.25, gain=.18)
    sc.cut('free', t=t, eye=(2.40, 1.35, -.45), at=(1.72, .90, .30), eye2=(2.34, 1.30, -.38), fov=44, hide=('may', 'cassie')); sc.wait(2.1)
    t = sc.t; s.release(t=t); s.lean(0, t=t, fade=.01); s.at(1.14, .06, 270, t=t, do='fermo'); s.hands('molle', 'molle', t=t); s.look((.6, .4, .1), t=t); TS = M['siede'] = t + .35; s.do('siede', f0=0, sp=.68, t=TS, fade=.3, loop='no'); DS = 55 / 24 / .68
    s.look('cassie', t=TS + .5); s.look(tuple(PC), t=TS + DS - .5); seduto_(s, 1.60, .15, 270, TS + DS - .12); s.arms('ginocchia', .75, t=TS + .2, fade=1.6); s.lean(x=9, t=TS + DS, fade=.8); s.mood('triste', .35, t=TS)
    sc.sfx('legno_geme', t=TS + DS * .62, gain=.55); sc.sfx('legno_geme', t=TS + DS + .1, gain=.2); [r.look('steve', t=t + .1 * i) for i, r in enumerate((ca, may, ka, kt, sm, sh, to, ye, na))]
    sc.cut('free', t=t, eye=(1.72, 1.42, 1.90), at=(1.28, .88, .02), eye2=(1.62, 1.34, 1.72), fov=50, hide=('may',)); sc.wait(.35 + DS + .55)
    # ---- two minutes
    t = sc.t; s.look('cassie', t=t); s.mood('mezzo', .6, t=t + .2)
    s.reach('R', ('steve:chest', (-.14, -.10, .34)), t=t - .1, dur=8, fade=.5, point=(.15, .12, .98), palm=(1, 0, .1), rel=True); s.hands(None, 'molle', t=t)
    a = R.dice(4, (0, 'steve', 236, 'cu', D(push=.05, dy=.06)), look=False, dopo=.20); L4 = a['t1'] - a['t0']; s.look('steve:handR', t=a['t0'] + .42 * L4, head=.9); s.look('cassie', t=a['t0'] + .86 * L4, head=1.); s.mood('sorriso', .45, t=a['t0'] + .6 * L4); s.release(t=a['t1'] + .9, fade=.6)
    ca.mood('mezzo', .8, t=sc.t - .1); ca.look('steve', t=sc.t - .3); R.dice(5, (0, 'cassie', 2, 'cu', D(push=.04, hide=('may',))), look=False, dopo=.35); ca.mood('sorriso', .75, t=sc.t - .3); ca.tilt(6, t=sc.t - .4)
    s.mood('sorriso', .7, t=sc.t); s.look('cassie', t=sc.t, head=1.); R.su('steve', 1.35, 'cu', az=234, fov=30, push=.04)
    # ================================================= the word
    t = sc.t; ka.look('steve', t=t - .3); ka.mood('dubbio', .45, t=t - .2); ka.lean(x=13, t=t - .4, fade=.6); s.look('kamala', t=t + .4); s.mood('calmo', t=t + .5); ca.at(1.34, -.62, 340, t=t, do='fermo'); ca.look('kamala', t=t + .5)
    a = R.dice(6, (0, 'kamala', 146, 'cu', D(push=.07, hide=('may',))), look=False, dopo=.10); L6 = a['t1'] - a['t0']; kt.look('kamala', t=a['t0'] + .2); ka.look('kate', t=a['t0'] + .78 * L6); ka.look('steve', t=a['t0'] + .90 * L6)
    kt.mood('serio', .6, t=sc.t - .2); ka.look('kate', t=sc.t + .15); R.dice(7, (0, 'kate', 128, 'cu', D(style=D(hk=0.))), look=False, dopo=.55)
    t = sc.t; ka.look('steve', t=t - .35); s.look('kamala', t=t); ka.mood('dolce', .6, t=t)
    sc.cut('cu', 'kamala', t=t - .05, az=152, fov=28, push=.12); ka.look('kamala:low', t=t + .1, head=.45); ka.look((-.5, 1.05, -.2), t=t + .85); sc.wait(.95); a = R.dice(8, look=False, dopo=.0); ka.mood('sorriso', .25, t=a['t1'])
    sc.wait(.55)
    t = sc.t; [r.look('kamala', t=t - .3) for r in (kt, sm, sh, to, ye, na, may, ca)]; sc.cut('free', t=t, eye=(-2.42, 1.80, -.98), at=(.05, .90, .22), eye2=(-2.36, 1.78, -.95), fov=60); sc.wait(1.45)
    # a chair moves. Then another
    t = sc.t; M['su_sam'] = t + .25; M['su_shangchi'] = t + 1.30; M['su_torres'] = t + 2.05; M['su_yelena'] = t + 2.55; M['su_natasha'] = t + 2.95
    UP = dict(sam=sm, shangchi=sh, torres=to, yelena=ye, natasha=na); SU = 1.05; DU = 44 / 24 / SU
    for n, r in UP.items():
        T0 = M['su_' + n]; r.lean(0, t=T0 - .1, fade=.4); r.arms(None, t=T0, fade=.5); r.do('si_alza', f0=0, sp=SU, t=T0, fade=.25, loop='no'); r.then('fermo', fade=.5); r.mood('vuoto', .65, t=T0); r.look(tuple(rim(0) + [0, .2, 0]) if n != 'sam' else 'steve', t=T0 + .5, head=.5)
        sc.sfx('legno_geme', t=T0, gain=.55 if n in ('sam', 'shangchi') else .35); sc.sfx('scarpa', t=T0 + .5, gain=.25)
    sc.cut('free', t=t, eye=(1.82, 1.88, -1.76), at=(.15, .72, -.55), eye2=(1.74, 1.83, -1.69), fov=46, hide=('cassie', 'may', 'steve')); sc.wait(1.05)
    sc.cut('free', eye=(-.02, 1.95, -2.45), at=(-.45, .70, -.55), eye2=(-.05, 1.90, -2.34), fov=48, hide=('cassie',)); sc.wait(.80)
    t = sc.t; s.look('sam', t=t); s.mood('stupore', .6, t=t + .2); ka.look('sam', t=t); kt.look('shangchi', t=t + .2); ca.at(1.42, -.66, 318, t=t, do='fermo'); ca.look('sam', t=t); ca.mood('stupore', .7, t=t + .3); may.at(.92, .90, 222, t=t, do='fermo'); may.look('sam', t=t); may.mood('stupore', .6, t=t + .4)
    ka.lean(x=0, t=t, fade=.3); ka.mood('stupore', .85, t=t + .2); kt.mood('stupore', .5, t=t + .6); s.lean(x=0, t=t, fade=.5)
    sc.cut('free', t=t, eye=(2.34, 1.92, .60), at=(-.45, .95, .02), eye2=(2.22, 1.86, .56), fov=58, hide=('may',)); sc.wait(2.55)
    ka.look('natasha', t=sc.t - .2); sc.cut('cu', 'kamala', az=202, fov=34, pitch=-4, push=.04, hide=('natasha',)); sc.wait(1.05)
    s.look('sam', t=sc.t - .4, head=1.); s.look('natasha', t=sc.t + .75, head=1.); s.mood('stupore', .45, t=sc.t); sc.cut('cu', 'steve', az=252, fov=30, push=.06, pitch=-4, hide=('sam', 'shangchi')); sc.wait(1.45)
    t = sc.t; [r.look(q, t=t + d) for r, q, d in ((sm, 'steve', 0), (sh, 'sam', .1), (to, 'shangchi', .2))]
    sc.cut('free', t=t, eye=(.05, 2.12, -2.28), at=(-.72, .95, .18), eye2=(-.02, 2.05, -2.15), fov=62); sc.wait(1.75)
    # ---- why
    t = sc.t; na.look('natasha:low', t=t, head=.7); na.mood('dubbio', .7, t=t); ye.look('natasha', t=t + .3); sc.cut('cu', 'natasha', az=212, fov=32, push=.04, hide=('torres', 'yelena', 'steve'), style=D(hk=0.)); sc.wait(.55); na.look('yelena', t=sc.t)
    R.dice(9, look=False, dopo=.05); ye.mood('mezzo', .8, t=sc.t); ye.look('natasha', t=sc.t - .4)
    R.dice(10, (0, 'yelena', 58, 'cu', D(push=.04, style=D(hk=0.))), look=False, dopo=.20); ye.shake(5, t=sc.t - .35, n=1); na.mood('serio', .4, t=sc.t); ye.look('steve', t=sc.t + .5, head=.5); sc.wait(.75)
    # ================================================= a slice of orange that walks by itself
    t = sc.t; TH = M['hope'] = t; AA = (94., 100., 106., 112.); ho.enter(t); P0 = mac(rim(AA[0])); ho.at(P0[0], P0[2], AA[0] + 90, t=t - .02, do='fermo'); WT = ho.go(*[(mac(rim(a_))[0], mac(rim(a_))[2]) for a_ in AA[1:]], t=t - .35, speed=1.15, gait='cammina')
    TA = t - .35 + WT; TPo = M['posa'] = TA + .10; fy = 112. + 90.; M['yaw_qui'] = fy - 8.; M['qui'] = O + yv(fy) * .55 + V3(0, .46, 0)
    for S, q in (('L', 1), ('R', -1)):
        ho.reach(S, ('hope:chest', (q * .25, .50, .04)), t=t - 1.5, dur=TPo - t + 1.5, fade=.3, point=(-q * .25, .25, .93), palm=(0, 1, 0), rel=True)
    ho.hands('tesa', 'tesa', t=t - 1.5); ho.mood('calmo', t=t)
    [ho.reach(S, lambda q_, q=q, T=TPo: (lambda u: (O + yv(fy) * .48)[None] * u + (O + yv(fy) * .10)[None] * (1 - u) + yv(fy + 90)[None] * (q * .22) + V(0 * u[:, 0], 1.85 - 1.05 * u[:, 0], 0 * u[:, 0]))(S_(T + .1, T + 1.0, np.atleast_1d(q_))[:, None]), t=TPo, dur=1.35, fade=.12, point=tuple(yv(fy)), palm=(0, 1, 0)) for S, q in (('L', 1), ('R', -1))]
    ho.lean(x=24, t=TPo + .15, fade=.55, drop=.18); ho.lean(x=0, t=TPo + 1.15, fade=.5); ho.hands('molle', 'molle', t=TPo + 1.2)
    ca.lean(x=0, t=t, fade=.3); may.at(.90, .92, 200, t=t, do='fermo'); may.look(tuple(rim(100)), t=t + .8); s.look(tuple(rim(95)), t=t + .5, head=.9); s.mood('calmo', t=t); s.lean(x=16, t=t + .6, fade=1.2); ca.look(tuple(rim(105)), t=t + .9)
    for i in range(int(WT * 1.9)): sc.sfx('passo_nudo', t=t + .25 + i * .52, gain=.07)
    R_ = rim(100); sc.cut('free', t=t, eye=tuple(R_ + [.115, .098, -.136]), at=tuple(R_ + [.0, .010, -.004]), eye2=tuple(R_ + [.094, .080, -.111]), fov=40, tutti=True, near=.008); sc.wait(2.15)
    ALL = ('may', 'cassie', 'steve', 'kamala', 'kate', 'sam', 'shangchi', 'torres', 'yelena', 'natasha')
    def P_(x, y, z): return tuple(O + V3(x, y, z))
    def piccolo(**k):
        sc.su(pc); sc.cut(**{**dict(kind='free', set=pc, tutti=True, hide=ALL, near=.08), **k}); sc.su(None)
    f = yv(fy); l = yv(fy + 90)
    piccolo(eye=tuple(O + f * 4.4 - l * 2.4 + [0, 1.35, 0]), at=tuple(O - f * .8 + [0, 1.55, 0]), eye2=tuple(O + f * 3.7 - l * 2.0 + [0, 1.25, 0]), fov=52); sc.wait(max(1.7, TA - sc.t + .15))
    piccolo(eye=tuple(O + f * 1.6 + l * 4.5 + [0, 2.0, 0]), at=tuple(O + f * .75 + [0, .85, 0]), eye2=tuple(O + f * 1.5 + l * 4.1 + [0, 1.9, 0]), fov=50); sc.wait(1.75)
    # ---- smaller. Bigger
    t = sc.t; CH_ = mac(V3(1.14, 1.20, -.36)); ho.lean(0, t=t, fade=.01)
    ca.at(1.34, -.62, 318, t=t, do='fermo'); ca.lean(x=16, t=t, fade=.01); ca.look(tuple(rim(112) + [0, .012, 0]), t=t, head=.45); ca.mood('sorriso', .45, t=t); may.look('cassie', t=t + .4)
    ho.turn(float(np.degrees(np.arctan2(*(CH_ - O)[[0, 2]]))), t=t - .3, fade=.6); ho.look(tuple(CH_), t=t - .2, head=1.)
    sc.wait(.0); a = sc.say('501.11', look=False, gest=0); yc = float(np.degrees(np.arctan2(.92 - 1.14, .11 + .36))); sc.cut('cu', 'cassie', t=a['t0'] - .05, az=yc + 10, fov=32, pitch=-6, push=.06, hide=('may',), tutti=True, figura=.8, style=D(hk=0.)); sc.wait(.55)
    t = sc.t; ho.mood('sorriso', .7, t=t); hy = float(np.degrees(np.arctan2(*(CH_ - O)[[0, 2]])))
    sc.su(pc); R.dice(12, (0, 'hope', hy - 34, 'cu', D(push=.06, pitch=12, set=pc, tutti=True, hide=ALL, fov=32, style=D(hk=0.))), look=False, dopo=.55); sc.su(None); ho.nod(5, t=sc.t - .4)
    # ---- she looks at the place, and at who sits there
    t = sc.t; SH_ = mac(V3(1.52, 1.22, .15)); ca.lean(x=8, t=t, fade=.5); ca.look('steve', t=t + .4); s.lean(x=26, t=t - 1.0, fade=1.0); s.look(tuple(rim(112)), t=t - .5, head=1.); s.mood('dolce', .35, t=t)
    hs = float(np.degrees(np.arctan2(*(SH_ - O)[[0, 2]]))); ho.look(tuple(mac(PC + [-.03, .0, 0])), t=t - .1, head=1.); ho.turn(hs, t=t + .2, fade=.9); ho.mood('serio', .35, t=t)
    g = yv(hs); r_ = yv(hs - 90)
    piccolo(eye=tuple(O - g * 3.9 + r_ * 1.35 + [0, .80, 0]), at=tuple(O + g * 6.0 + [0, 3.5, 0]), eye2=tuple(O - g * 3.6 + r_ * 1.25 + [0, .80, 0]), at2=tuple(O + g * 6.0 + [0, 7.0, 0]), fov=66); ho.look(tuple(SH_), t=t + 1.0, head=1.); sc.wait(2.5)
    t = sc.t; sc.su(pc); sc.cut('cu', 'hope', az=hs - 26, fov=32, pitch=8, push=.05, set=pc, tutti=True, hide=ALL, style=D(hk=0.)); sc.su(None); ho.look(tuple(mac(PC)), t=t, head=.8); ho.look(tuple(SH_), t=t + .55, head=1.); ho.nod(13, t=t + 1.05, dt=.6); ho.mood('dolce', .6, t=t + .8); sc.wait(2.15)
    # ---- at night she sews the borders back
    t = sc.t; ho.mood('stanco', .45, t=t); s.lean(x=20, t=t, fade=.01); s.look(tuple(rim(112)), t=t, head=1.); s.mood('serio', .35, t=t)
    a = sc.say('501.13', look=False, gest=0, gap=.10); L13 = a['t1'] - a['t0']; a0 = a['t0']
    sc.su(pc); sc.cut('cu', 'hope', t=a0 - .06, az=hs + 30, fov=32, pitch=8, push=.07, set=pc, tutti=True, hide=ALL, style=D(hk=0.)); sc.su(None); ho.tilt(5, t=a0 + .15 * L13); ho.look(tuple(mac(V3(2.4, 1.1, 1.4))), t=a0 + .34 * L13, head=.55)
    s.look(tuple(rim(112)), t=a0 + .40 * L13); s.mood('triste', .45, t=a0 + .62 * L13)
    sc.su(pc); sc.cut('cu', 'hope', t=a0 + .55 * L13, az=hs - 8, fov=26, pitch=5, push=.10, set=pc, tutti=True, hide=ALL, style=D(hk=0.)); sc.su(None); ho.look(tuple(SH_), t=a0 + .56 * L13, head=1.); ho.mood('triste', .45, t=a0 + .6 * L13)
    sc.t = a['t1'] + .35; s.look(tuple(rim(112)), t=sc.t - .2); sc.cut('cu', 'steve', az=236, fov=28, push=.07, hide=('sam', 'shangchi', 'may')); sc.wait(1.5); s.look((-1.3, 1.2, .1), t=sc.t - .35, head=.8)
    t = sc.t; [r.look('steve', t=t - .4) for r in (sm, sh, to, ye, na, ka, kt, ca, may)]; sc.cut('free', t=t, eye=(-2.22, 2.02, -1.08), at=(.12, .72, .16), eye2=(-2.45, 2.20, -1.20), fov=60); sc.wait(2.6)
    for x in sc.shots:
        if x.get('set') is not pc: x['hide'] = tuple(x.get('hide', ())) + ('hope',); x.setdefault('tutti', True)
    return R.fine(.3, .5)
