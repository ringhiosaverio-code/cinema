"""Episode 2, segment 5: a house where nothing is heard (x = 0), a child's room (x = 12), a burnt laboratory that remembers how it was (x = 30)"""
from .film import *; from .regista import *; from .ep2e import *
from . import fx as FX
XB, XL = 12., 30.
def _f(pts, z): return flat([(x, y, z) for x, y in pts], [tuple(range(len(pts)))])
def _disco(cx, cy, rx, ry, z, a0=0, a1=360, n=36): return _f([(cx + rx * np.cos(a), cy + ry * np.sin(a)) for a in np.radians(np.linspace(a0, a1, n, endpoint=(a1 - a0) < 360))], z)
def _tratto(pts, z, r=.004): return rope([(x, y, z) for x, y in pts], r, 6)
LET = dict(M=[[(0, 0), (0, 1), (.5, .45), (1, 1), (1, 0)]], A=[[(0, 0), (.5, 1), (1, 0)], [(.2, .4), (.8, .4)]], L=[[(0, 1), (0, 0), (.9, 0)]], C=[[(1, .85), (.6, 1), (.1, .8), (0, .5), (.1, .2), (.6, 0), (1, .15)]],
           H=[[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(0, .5), (1, .5)]], I=[[(.5, 0), (.5, 1)]])
def _firma(x, y, z, h=.05, sghembo=.12):
    out, u = [], x
    for n, c in enumerate('MALACHI'):
        w = h * (.25 if c == 'I' else .62); dy = h * sghembo * np.sin(2.3 * n)
        out += [_tratto([(u + a * w, y + b * h + dy + a * h * .1) for a, b in s], z, .0035) for s in LET[c]]; u += w + h * .22
    return join(out)

class CasaMuta(Luogo):
    """three rooms along x. ricordo(t): 0 the laboratory is ash, 1 it is whole again (bottom first). acqua(t): the floor gives way. anta(t): the shutter of its window, 1 open"""
    suolo, sala, hmax, viso, sole = 'legno', 'casa', 4, .35, (.55, .50, .66); colsole = (1.0, .98, .94)
    sty = dict(line=1.8, hb=.32, hbk=.64, tb=-.15, fw=.40, dot=.24, dotpx=6.5, shade=(.46, .48, .56), mid=(.86, .86, .86), light=(1.08, 1.06, 1.02), rim='#f4ecdc', rimdir=(.6, .4, -.5), rimthr=.62, fog0=14, fog1=90, fog='#cfd0ce', fogmax=.45, vig=.28, sat=.90, con=1.04); cielo = Avalon.cielo
    def __init__(s): super().__init__(); s.fill = .66; s.ricordo = lambda t: 0.; s.acqua = lambda t: 0.; s.anta = lambda t: 1.; s.porta = lambda t: 0.; s.spia = lambda t: 1.; s.filo = lambda t: 0.; s.storto = lambda t: 0.; s.bullone = lambda t: 0.; s.room = lambda p: True
    def luci(s, C=None): return [((0, 2.5, .6), np.array([.34, .32, .28]), 5.5), ((XB, 2.2, .4), np.array([.34, .30, .26]), 5.), ((XL - 1.5, 2.6, .8), np.array([.30, .30, .34]), 6.5), ((XL + 2.2, 1.8, -2.2), np.array([.46, .40, .32]), 5.)]
    def floor(s, x, z): return np.zeros(np.broadcast(x, z).shape) if np.ndim(x) or np.ndim(z) else 0.
    def build(s):
        IN = PIETRA('#cfcabc', '#a6a296', '#ded9cc', (1.1, .9)); LE = WOOD('#9a7a5c', '#6c503c'); SC = WOOD('#6e5444', '#48362e'); BI = mat('flat', '#eeeae0', '#b8b6c0', rim=.3); NERO = mat('flat', '#26222a', '#141218', rim=0)
        def stanza(cx, w, d, mur, fin=True):
            s.put(box(w, .1, d, (cx, -.1, 0)), SC, flags=2)
            s.put(join([box(w, .12, d, (cx, 3.0, 0))]), LE)
            if mur is None: return
            L = [box(w, 3.0, .2, (cx, 0, -d / 2 - .1)), box(.2, 3.0, d, (cx - w / 2 - .1, 0, 0))]
            if fin: L += [box(.2, 3.0, (d - 1.2) / 2, (cx + w / 2 + .1, 0, g * (d + 1.2) / 4)) for g in (1, -1)] + [box(.2, 1.0, 1.2, (cx + w / 2 + .1, 0, 0)), box(.2, .8, 1.2, (cx + w / 2 + .1, 2.2, 0))]
            else: L += [box(.2, 3.0, d, (cx + w / 2 + .1, 0, 0))]
            L += [box((w - 1.3) / 2, 3.0, .2, (cx + g * (w + 1.3) / 4, 0, d / 2 + .1)) for g in (1, -1)] + [box(1.3, .8, .2, (cx, 2.2, d / 2 + .1))]
            s.put(join(L), mur)
        def fumo_fuori(x): s.put(box(.1, 3.4, 4.0, (x, -.2, 0)), mat('flat', '#8c8884', '#6e6a68', rim=0, line=0)); s.put(box(.08, .34, 4.0, (x - .02, 1.42, 0)), mat('light', '#e8a860', glow=.35, line=0))
        # ------------------------------------------------ the house: a table for three
        stanza(0, 6.4, 5.8, IN); fumo_fuori(4.4)
        s.put(join([box(1.5, .06, .95, (0, .72, 0))] + [box(.07, .72, .07, (a * .66, 0, b * .38)) for a in (1, -1) for b in (1, -1)]), LE)
        for x, z, back in ((-.95, 0, (-1, 0)), (.95, 0, (1, 0)), (0, -.72, (0, -1))):
            s.put(join([box(.44, .05, .44, (x, .43, z))] + [box(.05, .43, .05, (x + a * .19, 0, z + b * .19)) for a in (1, -1) for b in (1, -1)] + [box(.05 + .39 * abs(back[1]), .55, .05 + .39 * abs(back[0]), (x + back[0] * .20, .46, z + back[1] * .20))]), LE)
        for x, z in ((-.48, .02), (.48, .02), (0, -.24)):
            s.put(turned([(0, .006), (.07, .006), (.11, .018), (.12, .016), (.08, .0), (0, .0)], (x, .78, z), 40), BI)
            s.put(join([cyl(.03, .09, (x + .19, .78, z - .1), 16, r2=.036)]), mat('glass', '#dce8f0', '#ffffff', p=(6., .2, .4, .1), alpha=.2))
        s.put(box(3.4, 3.2, .1, (0, -.2, 3.75)), mat('light', '#9a9692', glow=.02, line=0)); s.put(box(3.4, .12, .9, (0, -.12, 3.4)), PIETRA('#77726e', '#5c5856', '#8a8480', (.6, .4))) # outside: smoke and a stone step
        # the portrait of a woman who laughs, on the far wall
        Z = -2.885; s.put(box(.96, 1.16, .04, (-1.25, 1.12, Z - .02)), WOOD('#a8843c', '#6c5426')); s.put(_f([(-1.67, 1.18), (-.83, 1.18), (-.83, 2.22), (-1.67, 2.22)], Z + .004), mat('flat', '#7c96a0', rim=0)); s.put(_disco(-1.12, 1.86, .40, .34, Z + .005), mat('flat', '#98acb0', rim=0, line=0))
        s.put(_f([(-1.32, 1.46), (-1.18, 1.46), (-1.19, 1.62), (-1.31, 1.62)], Z + .009), mat('flat', '#d8a888', rim=0, line=0))
        s.put(_disco(-1.25, 1.78, .27, .30, Z + .006), mat('flat', '#8a5030', rim=0)); s.put(_f([(-1.50, 1.18), (-1.00, 1.18), (-1.06, 1.46), (-1.20, 1.54), (-1.30, 1.54), (-1.44, 1.46)], Z + .008), mat('flat', '#c87868', rim=0))
        s.put(_disco(-1.25, 1.74, .17, .22, Z + .010), mat('flat', '#ecc4a4', rim=0)); s.put(_disco(-1.25, 1.92, .18, .09, Z + .012, 0, 180), mat('flat', '#8a5030', rim=0))
        s.put(_disco(-1.165, 1.72, .07, .17, Z + .0105, -90, 90), mat('flat', '#dcaa8a', rim=0, line=0)); s.put(join([_disco(-1.25 + g * .095, 1.70, .033, .022, Z + .011) for g in (1, -1)]), mat('flat', '#e29c8c', rim=0, line=0))
        s.put(join([_tratto([(-1.25 + g * (.035 + .085 * u), 1.838 + .020 * np.sin(np.pi * u)) for u in np.linspace(0, 1, 7)], Z + .0145, .005) for g in (1, -1)] + [_tratto([(-1.24, 1.79), (-1.228, 1.725), (-1.258, 1.718)], Z + .0145, .0028)]), mat('flat', '#7a4830', rim=0))
        s.put(join([_tratto([(-1.25 + g * (.20 + .03 * np.sin(5 * u)), 1.96 - .42 * u) for u in np.linspace(0, 1, 12)], Z + .0118, .006) for g in (1, -1)] + [_tratto([(-1.40 + .30 * u, 1.99 + .045 * np.sin(np.pi * u)) for u in np.linspace(0, 1, 10)], Z + .0128, .006)]), mat('flat', '#b47048', rim=0, line=0))
        s.put(join([_tratto([(-1.34 + g * .15 + .045 * u, 1.785 + .022 * (1 - u * u)) for u in np.linspace(-1, 1, 7)], Z + .015) for g in (0, 1.2)]), NERO)
        s.put(_disco(-1.25, 1.66, .075, .055, Z + .013, 180, 360), mat('flat', '#7a2c30', rim=0)); s.put(_f([(-1.315, 1.66), (-1.185, 1.66), (-1.20, 1.643), (-1.30, 1.643)], Z + .015), BI)
        # ------------------------------------------------ a child's room, and a drawing
        stanza(XB, 4.6, 5.0, IN, False)
        s.put(join([box(.95, .28, 1.75, (XB - 1.6, .12, -1.45)), box(1.0, .75, .07, (XB - 1.6, 0, -2.38)), box(1.0, .48, .07, (XB - 1.6, 0, -.54))]), LE); s.put(join([box(.9, .14, 1.68, (XB - 1.6, .38, -1.45)), box(.55, .12, .34, (XB - 1.6, .50, -2.05))]), mat('flat', '#7c94b4', '#566c90', rim=.3))
        s.disegno = []; dis = lambda m, mt: s.disegno.append((m, mt))
        Z = -2.49; X = XB + .45; dis(_f([(X - .55, 1.02), (X + .55, 1.04), (X + .53, 1.82), (X - .56, 1.80)], Z), mat('flat', '#f4f0e2', '#c8c4bc', rim=0))
        dis(join([_tratto([(X - .46, 1.14), (X - .46, 1.44), (X - .31, 1.60), (X - .16, 1.44), (X - .16, 1.14), (X - .46, 1.14)], Z + .006), _tratto([(X - .46, 1.44), (X - .16, 1.44)], Z + .006), _tratto([(X - .35, 1.14), (X - .35, 1.28), (X - .27, 1.28), (X - .27, 1.14)], Z + .006)]), NERO)
        def figura(x, h, z): y = 1.14; return [_tratto([(x - h * .16, y), (x, y + h * .42), (x + h * .16, y)], z), _tratto([(x, y + h * .42), (x, y + h * .74)], z), _tratto([(x - h * .2, y + h * .5), (x, y + h * .66), (x + h * .2, y + h * .5)], z), _tratto([(x + h * .11 * np.cos(a), y + h * .86 + h * .11 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 18)], z)]
        dis(_f([(X + .27, 1.55), (X + .12, 1.16), (X + .46, 1.17), (X + .33, 1.55)], Z + .003), mat('flat', '#3c8c50', '#28603a', rim=0))
        dis(join(figura(X - .02, .26, Z + .008) + figura(X + .14, .34, Z + .008) + figura(X + .30, .50, Z + .008)), NERO)
        s.DIS = (X, 1.43, Z); dis(_firma(X + .04, 1.70, Z + .008, .055), mat('flat', '#2c3c8c', rim=0))
        dis(join([box(.012, .012, .006, (X + g * .52, 1.79, Z + .004)) for g in (1, -1)]), mat('flat', '#b84038', rim=0))
        # ------------------------------------------------ the laboratory: shell
        stanza(XL, 8.0, 7.0, None)
        IG = PIETRA('#bfc4c4', '#8e949a', '#d4d8d6', (1.6, 1.2)); CE = PIETRA('#4a4448', '#2a262c', '#5e585a', (1.1, .8)); PV = mat('flat', '#ece8dc', '#b4b0b4', rim=.2)
        MU = [box(8.0, 1.0, .2, (XL, y, -3.6)) for y in (0, 2.0)] + [box(3.4, 1.0, .2, (XL + g * 2.3, 1.0, -3.6)) for g in (1, -1)]
        lati = [box(.2, 1.0, 7.0, (XL + g * 4.1, y, 0)) for g in (1, -1) for y in (0, 1.0, 2.0)] + [box(3.35, 1.0, .2, (XL + g * 2.32, y, 3.6)) for g in (1, -1) for y in (0, 1.0, 2.0)] + [box(1.3, .8, .2, (XL, 2.2, 3.6))]
        s.cose = [] # (height, ash mesh, ash material, whole mesh, whole material)
        def due(y, cenere, m0, intero, m1): s.cose.append((y, cenere, m0, intero, m1))
        for m in MU + lati: due(float(m.P[:, 1].min()) + .5, m, CE, m, IG)
        q = np.random.default_rng(21)
        due(.8, join([box(2.6, .09, .8, (XL, .86, -1.4), 4)] + [box(.09, .86, .09, (XL + a * 1.2, 0, -1.4 + b * .32)) for a in (1, -1) for b in (1, -1)]), mat('flat', '#2c2628', '#181418', rim=0), join([box(2.6, .07, .8, (XL, .9, -1.4))] + [box(.08, .9, .08, (XL + a * 1.2, 0, -1.4 + b * .32)) for a in (1, -1) for b in (1, -1)]), WOOD('#b08458', '#7c5838'))
        due(1.15, join([box(q.uniform(.06, .2), q.uniform(.02, .09), q.uniform(.05, .16), (XL + q.uniform(-1.1, 1.1), .95, -1.4 + q.uniform(-.25, .25)), q.uniform(0, 180)) for _ in range(14)]), mat('flat', '#3a3438', '#201c22', rim=.2), join([cyl(.05 + .02 * (i % 3), .16 + .05 * (i % 4), (XL - .95 + .38 * i, .97, -1.5), 18, r2=.03) for i in range(6)]), mat('glass', '#9cd4e8', '#f0fcff', p=(7., .2, .4, .1), alpha=.3))
        PAN = (XL + 2.3, -3.42); s.PAN = PAN
        due(1.6, join([box(1.3, .9, .16, (PAN[0], .72, PAN[1]), 3), box(1.34, .72, .2, (PAN[0] - .1, 0, PAN[1]))]), mat('flat', '#383034', '#1e181c', rim=0), join([box(1.3, .95, .16, (PAN[0], .85, PAN[1])), box(1.34, .85, .2, (PAN[0], 0, PAN[1]))]), mat('flat', '#8c96a0', '#5c646e', rim=.4, gloss=.4))
        due(1.45, join([box(.02, .02, .02, (PAN[0], 1.3, PAN[1] + .1))]), NERO, join([box(.16, .11, .02, (PAN[0] - .42 + .28 * i, y, PAN[1] + .09)) for i in range(4) for y in (1.0, 1.28)]), mat('light', '#bfe8ff', glow=.25, line=.6))
        due(2.3, join([box(q.uniform(.08, .5), .05, q.uniform(.08, .4), (XL + q.uniform(-3.4, 3.4), .0, q.uniform(-3, 2.6)), q.uniform(0, 180)) for _ in range(40)]), mat('flat', '#343036', '#1c1a20', rim=0), join([box(1.3, .06, .2, (XL + g * 1.6, 2.92, z)) for g in (1, -1) for z in (-1.6, .9)]), mat('light', '#fff8e4', glow=.5, line=.4))
        s.put(box(.3, .05, .5, (XL - 3.85, .88, -.95)), WOOD('#5a4438', '#362a24'))
        s.TEL = (XL + 1.05, .97, -1.2)
        s.put(join([box(.16, .04, .10, (s.TEL[0], .97, s.TEL[2])), rope([(s.TEL[0] - .07, 1.03, s.TEL[2]), (s.TEL[0], 1.045, s.TEL[2]), (s.TEL[0] + .07, 1.03, s.TEL[2])], .018, 8)]), mat('flat', '#7a2830', '#4a161e', rim=.4, gloss=.4))
        s.put(join([box(.07, 1.3, .07, (XL + g * .66, .97, -3.5)) for g in (1, -1)] + [box(1.4, .07, .07, (XL, y, -3.5)) for y in (.95, 2.0)]), PV)
        s.ANTA = join([box(1.16, .06, .05, (0, y, 0)) for y in (0, .48, .97)] + [box(.06, 1.02, .05, (g * .58, 0, 0)) for g in (1, -1)])
        s.VETRO = box(1.12, .98, .008, (0, .03, 0))
        s.put(box(4.0, 2.4, .1, (XL, .4, -4.3)), mat('flat', '#8c8884', '#6e6a68', rim=0, line=0)); s.put(box(4.0, .28, .08, (XL, 1.36, -4.24)), mat('light', '#e8a860', glow=.35, line=0))
        s.q = q.uniform(-1, 1, (160, 3))
    def anim(s, C):
        T_ = np.eye(4); T_[:3, 3] = s.DIS; X = T_ @ X4(r=RZ(float(s.storto(C.t)))) @ np.linalg.inv(T_)
        for m, mt in s.disegno: C.pg.draw(m, mt, xf=X)
        b = float(np.clip(s.bullone(C.t), 0, 1)) # a bolt that melts, thinks again, is a bolt
        C.pg.draw(join([cyl(.022, .05, (0, 0, 0), 14), cyl(.038, .022, (0, .05, 0), 6)]), mat('metal', '#8a92a0', '#f0f8ff', '#b0b8c4', '#30343c', p=(.4, .8, .4, 0, 0)), xf=X4((XL - 3.86, .93, -.95), s=(1 + 1.6 * b, 1 - .86 * b, 1 + 1.6 * b)))
        k = float(np.clip(s.ricordo(C.t), 0, 1)); h = 3.3 * k
        for y, c, m0, i_, m1 in s.cose: C.pg.draw(i_ if y < h else c, m1 if y < h else m0)
        if .02 < k < .98:
            t = C.tt; P_ = np.c_[XL + s.q[:, 0] * 3.8, h + s.q[:, 1] * .14, s.q[:, 2] * 3.3]; FX.cards(C, P_[::2], .11, .11, FX.GLOW('#fff4d0', '#ffb060', .5, .8))
        a = float(s.anta(C.t)); X = X4((XL - .58, .98, -3.44)) @ X4((0, 0, 0), 100. * a) @ X4((.58, 0, 0))
        C.pg.draw(s.ANTA, mat('flat', '#d8d4c8', '#a09ca4', rim=.3), xf=X); C.pg.draw(s.VETRO, mat('glass', '#cfe0ec', '#ffffff', p=(6., .2, .4, .1), alpha=.14), xf=X)
        C.pg.draw(cyl(.035, .02, (s.PAN[0] + .5, 1.55, s.PAN[1] + .09), 18, rot=RX(90)), mat('light', '#ff3a24', glow=1.3 if s.spia(C.t) > .5 else .0, line=.6) if k > .5 and s.spia(C.t) > .5 else mat('flat', '#4a1c1a', rim=0))
        w = float(np.clip(s.filo(C.t), 0, 1))
        if w > .01:
            P_ = [(XL - 3.99, 1.32, -.55), (XL - 3.2, 1.0, -.30), (XL - 2.55, .5, -.05), (XL - 2.10, -.05, .15)]; n = 2 + int(30 * w); u = np.linspace(0, w, n) * 3; pts = [np.array(P_[min(int(v), 2)]) + (np.array(P_[min(int(v), 2) + 1]) - np.array(P_[min(int(v), 2)])) * (v - min(int(v), 2)) for v in u]
            C.pg.draw(rope(pts, .006, 6), mat('light', '#ffffff', glow=1.0, line=.35))
        a = float(np.clip(s.acqua(C.t), 0, 1))
        if a > .02:
            C.pg.draw(box(7.9, .012, 6.9, (XL, .004, 0)), mat('water', '#3c6478', '#9cc8d8', '#24445c', p=(1.4, 3., .7, .3), rim=0))
            t = C.tt
            for q_ in range(6):
                u = (t * .42 + q_ / 6.) % 1.; c_ = (XL + s.q[100 + q_, 0] * 2.6, s.q[100 + q_, 2] * 2.4)
                if u > .04: C.pg.draw(rope([(c_[0] + (.08 + .75 * u) * np.cos(v), .014, c_[1] + (.08 + .75 * u) * np.sin(v)) for v in np.linspace(0, 2 * np.pi, 33)], .018 * (1 - u) * a, 5), mat('light', '#c8ecf4', glow=.15, line=0))
            n = 90; r = s.q[:n]; side = (np.arange(n) % 3); P_ = np.c_[np.where(side == 0, XL + r[:, 0] * 3.9, XL + np.where(side == 1, -3.9, 3.9)), .2 + (r[:, 1] * .5 + .5) * 2.6 * a, np.where(side == 0, -3.4, r[:, 2] * 3.3)]; P_[:, 1] += .12 * np.sin(2.2 * t + 9 * r[:, 2])
            W_ = (.7 + .5 * r[:, 0] ** 2) * a; FX.cards(C, P_, W_, W_ * .8, FX.SMOKE(t * .5, '#e8ecec', '#aab4b8', '#6c767c', a=.55, e=.3, ink=.0, l=(.5, .8)), seed=np.arange(n))
