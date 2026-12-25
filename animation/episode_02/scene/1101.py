"""1101 — tutti. Le pietre si staccano e restano li'; una mano tesa che non viene presa; una parola sulla lavagna; le Bocche; un libro di nomi"""
from ink.regista import *; from ink.ep2i import *; from ink.ep2g import Terrazza, Forno
from ink.ep2h import Mare
from ink.ep2b import Villette
from ink.luoghi import Sala
from ink.town import bocca
from ink import sets as S

LETTERE = {'L': [[(0, 1), (0, 0), (.55, 0)]], 'u': [[(0, .62), (0, .14), (.14, 0), (.36, 0), (.50, .14)], [(.50, .62), (.50, 0)]], 'i': [[(.05, .62), (.05, 0)], [(.05, .82), (.05, .90)]], 't': [[(.14, .90), (.14, .12), (.26, 0), (.42, .05)], [(0, .62), (.36, .62)]]}
def scritta(testo, cx, y, h, z):
    tratti = []; x = 0.
    for c in testo:
        for l in LETTERE[c]: tratti.append([(x + a, b) for a, b in l])
        x += .72 if c != 'i' else .34
    W = x - .14
    return [[np.array([cx + (a - W / 2) * h, y + b * h, z]) for a, b in l] for l in tratti]
def fino(tratti, k): # the strokes as far as fraction k of the whole, and where the chalk is
    L = [sum(np.linalg.norm(l[i + 1] - l[i]) for i in range(len(l) - 1)) for l in tratti]; resta = k * sum(L); out = []; punta = tratti[0][0]
    for l, n in zip(tratti, L):
        if resta <= 0: break
        p = [l[0]]
        for i in range(len(l) - 1):
            d = np.linalg.norm(l[i + 1] - l[i]); u = min(1., resta / max(d, 1e-9)); p.append(l[i] + (l[i + 1] - l[i]) * u); resta -= d
            if u < 1: break
        out.append(p); punta = p[-1]
    return out, punta

def scene():
    st = Terrazza(); sa = Sala(); fo = Forno(); ma = Mare(); vl = Villette(); lt = S.LowerTown()
    st.sty = dict(st.sty, shade=(.22, .20, .36), mid=(.50, .42, .52), light=(1.04, .80, .60), rim='#ffb050', fog='#140c14'); st.colsole = (.90, .56, .30); st.sole = (.25, .75, .60); st.fill = .34
    st.cielo = dict(zenith='#020108', horizon='#1a0c18', ground='#08060c', clouds=0., clight='#000000', cshade='#000000'); st.luci = lambda C: [((0, 3.4, 1.4), (1.05, .55, .18), 10.)]
    R = Regia(1101, st, 'aperto', ['vento .12'], 'un_po_per_uno', dentro=.7, side=1, far=4.0); sc, M = R.sc, R.M; sc.saldo = 1; D = dict; R.fov_ = dict(cu=30, mcu=38, ms=46); V = np.array
    T = lambda k: M.get(k, 1e9)
    for k in ('lavagna', 'bocche', 'libro', 'cancella', 'scrive', 'offre'): M[k] = 1e9
    reed, doom, su, fr, steve = R.cast('reed -.62 -.2 90 fermo +no; doom .72 -.2 270 solenne +no; sue -1.75 -.75 62 fermo +no; franklin -2.1 .15 80 fermo +no; steve 1.9 -.95 300 fermo +no')
    reed.look('doom:head', t=-1, head=1.0); doom.look('reed:head', t=-1, head=1.0); su.look('reed:head', t=-1, head=.8); fr.look('doom:head', t=-1, head=.8); steve.look('reed:head', t=-1, head=.8)
    reed.mood('serio', .8, t=-1); doom.mood('serio', .7, t=-1); su.mood('serio', .7, t=-1); fr.mood('paura', .5, t=-1); steve.mood('serio', .9, t=-1)
    MANO = lambda C, n, S_='R': np.asarray(C.hand(n, S_), float)[:3, 3]
    nata = neonata()
    for S_, q in (('R', -1), ('L', 1)):
        d = V([np.sin(np.radians(62)), 0, np.cos(np.radians(62))]); l = V([d[2], 0, -d[0]]); su.reach(S_, tuple(V([-1.75, 1.14, -.75]) + d * .27 + l * q * .085), t=0, dur=900, fade=.01, point=(d[0], .1, d[2]), palm=(-l[0] * q * .4, 1, -l[2] * q * .4))
    su.hands('presa', 'presa', t=0)
    sc.draw(lambda C: C.sc.stage is st and nata(C, 'sue'))
    # ---------------------------------------------------------- stones that nobody holds any more, and the sky open from side to side
    q = np.random.default_rng(31); SASSI = []
    for i in range(46):
        a = q.uniform(0, 2 * np.pi); r = q.uniform(2.6, 6.4); SASSI.append((V([r * np.sin(a), 0, r * np.cos(a)]), q.uniform(.05, .26), q.uniform(.25, 3.6), q.uniform(0, 3.), q.uniform(0, 360), i))
    SASSO = [rock(1., 40 + k, (0, 0, 0), (1.2, .7, 1.), k=.3, cut=6) for k in range(4)]
    PIETRE_ = mat('stone', '#aeb4c8', '#8c92aa', '#c8cede', p=(.4, .5, .02, .7, .3, 0, 0, 0))
    def sassi(C):
        if C.sc.stage is not st: return
        for p, s_, h, ritardo, a, i in SASSI:
            u = float(st_((C.tt + 2.5 - ritardo) / 9.)); y = h * u + .03 * np.sin(C.tt * .9 + i) * u
            C.pg.draw(SASSO[i % 4], PIETRE_, xf=X4(p + [0, y + s_ * .4, 0], a + C.tt * 6 * u * ((i % 3) - 1), s=s_))
    sc.draw(sassi)
    g = np.random.default_rng(12); FERITA = [V([420 * u + 14 * g.uniform(-1, 1), 215 - 180 * u * u + 16 * g.uniform(-1, 1), 330 * u + 25 + 14 * g.uniform(-1, 1)]) for u in np.linspace(-1, 1, 46)]
    RAMI = [[FERITA[i], FERITA[i] + g.uniform(-30, 30, 3) + [0, -18, 30], FERITA[i] + g.uniform(-50, 50, 3) + [0, -34, 55]] for i in range(3, 44, 4)]
    def cielo(C):
        if C.sc.stage is not st: return
        C.pg.draw(once('ferita', lambda: join([rope(FERITA, 3.4, 5)] + [rope(r, 1.1, 4) for r in RAMI])), mat('light', '#f4f6ff', glow=.5, line=0))
        FX.cards(C, np.array(FERITA[::2]), 70., 46., FX.GLOW('#c8d4ff', '#6070c0', .16, .9))
    sc.draw(cielo)
    # the only light left: a man burning, above them
    def johnny(C):
        if C.sc.stage is not st: return
        p = V([.3 * np.sin(C.tt * .7), 4.0 + .15 * np.sin(C.tt * 1.3), 1.4]); n_ = 60; rg = np.random.default_rng(5); k = np.mod(rg.random(n_) + C.tt * 1.6, 1.)
        P_ = p + rg.normal(0, .12, (n_, 3)) * [1, 2.2, 1] + np.c_[0 * k, .6 * k, 0 * k]
        FX.cards(C, P_, .42 * (1 - .6 * k), .75 * (1 - .5 * k), FX.FLAME(C.tt * 1.4, c1='#ffd850', c2='#ff7a1a', c3='#b82808', a=.9), seed=rg.uniform(0, 9, n_), base=True)
        FX.cards(C, p[None], 3.4, 3.4, FX.GLOW('#ffe4a0', '#ff7a18', .42, .65)); FX.cards(C, p[None], .7, 1.0, FX.GLOW('#ffffff', '#ffc848', .9, .4))
    sc.draw(johnny)
    # ---------------------------------------------------------- the board, and the word
    lav, tel, righe = lavagna_pezzi(); Z = -2.9; ZS = Z + .085
    LUI = scritta('Lui', .08, 1.40, .24, ZS); TUTTI = scritta('tutti', .08, 1.40, .22, ZS); GESSO = mat('light', '#eef2e8', glow=.42, line=0)
    def lavagna(C):
        if C.sc.stage is not st: return
        X = X4((0, 0, Z)); C.pg.draw(lav, mat('flat', '#22362e', '#14221e', rim=0), xf=X); C.pg.draw(tel, mat('wood', '#6a4630', '#482e1e', p=(.12, 0, .9, .004), rim=.3), xf=X)
        for r in righe[:4]: C.pg.draw(r, mat('light', '#e8ece4', glow=.30, line=0), xf=X)
        k = 1 - float(st_((C.t - T('cancella')) / .9))
        for l in fino(LUI, 1.)[0]:
            if k > .02: C.pg.draw(rope(l, .0125 * k, 5), GESSO)
        if 0 <= C.t - T('cancella') < 1.4: FX.dust(C, T('cancella') + .2, (0, 1.45, ZS), size=.14, n=9, spread=.5, dur=1.2, seed=4, col='#e8ece4', a=.6)
        u = float(np.clip((C.t - T('scrive')) / 1.9, 0, 1))
        if u > 0:
            for l in fino(TUTTI, u)[0]: C.pg.draw(rope(l, .0125, 5), GESSO)
    sc.draw(lavagna)
    gesso = box(.022, .09, .022, (0, -.045, 0))
    sc.draw(lambda C: C.sc.stage is st and T('scrive') - .4 < C.t < T('scrive') + 2.3 and C.on('reed') and C.pg.draw(gesso, mat('flat', '#f4f4ec', '#c8c8c0'), xf=X4(MANO(C, 'reed') + [0, .01, -.02], 20, RZ(35))))
    # the thread he holds out
    def offerta(C):
        u = C.t - T('offre')
        if u < 0 or C.t > T('lavagna') - .1 or C.sc.stage is not st or not C.on('doom'): return
        p = MANO(C, 'doom') + [0, .09, 0]; k = float(st_(u / .8)); a = np.linspace(0, 4.5 * np.pi, 90); r = .085 * (1 - .25 * np.sin(a * .5))
        P_ = p + np.stack([r * np.cos(a + C.tt * 2), .035 * np.sin(a * 1.3 + C.tt * 3), r * .8 * np.sin(a + C.tt * 2)], 1)
        C.pg.draw(rope(list(P_), .004 * k + .0005, 4), mat('light', '#ffe890', glow=.8, line=0)); FX.cards(C, p[None], .42 * k, .42 * k, FX.GLOW('#ffffff', '#ffc040', .22, .7))
    sc.draw(offerta)
    def parla(k, who, az, dopo=.4, fov=30, kind='cu', **kw):
        a = sc.say(f'1101.{k}', gest=0, look=False); sc.cut(kind, who, t=a['t0'] - .08, az=az, fov=fov, **kw); sc.t = a['t1'] + dopo
    # ---------------------------------------------------------- the last day
    sc.sfx('boato', t=.4, gain=.4, seed=3); sc.sfx('fiamma_arriva', t=.8, gain=.35, seed=2)
    sc.cut('free', t=0, eye=(4.6, .7, 3.6), at=(-.6, 1.8, -1.6), eye2=(4.2, 1.0, 3.3), fov=56); sc.wait(2.6)
    sc.cut('free', t=sc.t, eye=(.3, .5, -1.6), at=(-.2, 4.6, 2.6), eye2=(.2, .6, -1.3), fov=72, under=True); sc.wait(2.2)
    # the hand held out
    t = sc.t; M['offre'] = t + .3
    doom.reach('R', (.12, 1.20, -.12), t=t, dur=900, fade=.6, point=(-1, 0, .1), palm=(0, 1, 0))
    sc.cut('free', t=t, eye=(.45, 1.45, 1.75), at=(.05, 1.28, -.18), eye2=(.35, 1.42, 1.55), fov=36); sc.wait(1.0)
    parla(1, 'doom', 318, push=.06, hide=('reed',))
    reed.look('doom:handR', t=sc.t - .2, head=.9); sc.cut('free', t=sc.t, eye=(.05, 1.62, 2.15), at=(-.06, 1.30, -.18), eye2=(.05, 1.58, 1.9), fov=38, hide=('sue', 'franklin')); sc.wait(1.4)
    sc.cut('free', t=sc.t, eye=(1.0, 1.55, .9), at=(-1.55, 1.15, -.55), eye2=(.85, 1.52, .75), fov=40, hide=('doom', 'steve')); sc.wait(1.6)
    reed.look('doom:head', t=sc.t, head=1.0); reed.mood('dolce', .6, t=sc.t); parla(2, 'reed', 62, dopo=.5, push=.08, hide=('doom',))
    # to the board
    t = sc.t; doom.release(t=t + .5, fade=.8); M['lavagna'] = t; reed.turn(180, t=t, fade=.4); reed.go((-.50, -2.32), t=t + .2, speed=1.3, yaw=146, end='fermo'); reed.look((0, 1.5, -2.9), t=t, head=1.0); doom.look('reed:head', t=t, head=1.0); steve.look('reed:head', t=t, head=1.0)
    sc.cut('free', t=t, eye=(2.7, 1.8, 1.0), at=(-.1, 1.3, -2.2), eye2=(2.4, 1.75, .7), fov=44); sc.wait(2.3)
    sc.cut('free', t=sc.t, eye=(1.45, 1.70, -1.35), at=(-.12, 1.48, -2.75), eye2=(1.30, 1.68, -1.45), fov=34, hide=('doom', 'steve')); sc.wait(1.2)
    t = sc.t; M['cancella'] = t + .55; sc.sfx('gessetto', t=t + .5, gain=.5, seed=2)
    reed.reach('R', lambda tt, t=t: np.stack(np.broadcast_arrays(-.16 + .40 * st_((np.asarray(tt, float) - t - .45) / .9), 1.49 + .07 * np.sin((np.asarray(tt, float) - t) * 16), ZS + .08), -1), t=t, dur=1.6, fade=.35, point=(0, .3, -1), palm=(0, 0, -1))
    sc.cut('free', t=t, eye=(1.20, 1.66, -1.25), at=(-.05, 1.48, -2.85), eye2=(1.10, 1.64, -1.40), fov=32, hide=('doom', 'steve')); sc.wait(1.8)
    t = sc.t; M['scrive'] = t + .15
    penna = lambda tt, t=t: np.array([fino(TUTTI, float(np.clip((x - t - .15) / 1.9, 0, 1)))[1] for x in np.atleast_1d(tt)]) + [.015, -.03, .08]
    reed.reach('R', lambda tt, p=penna: p(tt) if np.ndim(tt) else p(tt)[0], t=t - .1, dur=2.4, fade=.2, point=(0, .3, -1), palm=(0, 0, -1)); [sc.sfx('gessetto', t=t + .2 + .42 * i, gain=.45, seed=3 + i) for i in range(4)]
    sc.cut('free', t=t, eye=(1.20, 1.62, -1.25), at=(-.05, 1.46, -2.85), eye2=(1.10, 1.60, -1.40), fov=34, hide=('doom', 'steve')); sc.wait(2.2)
    sc.cut('free', t=sc.t, eye=(.25, 1.55, -1.45), at=(.06, 1.50, -2.9), eye2=(.2, 1.53, -1.65), fov=34, hide=('doom', 'steve', 'reed')); sc.wait(1.3)
    reed.release(t=sc.t, fade=.4); reed.turn(28, t=sc.t, fade=.5); reed.look('doom:head', t=sc.t + .2, head=1.0); reed.mood('calmo', 1., t=sc.t)
    parla(3, 'reed', 18, dopo=.5, push=.06, kind='mcu', fov=40, hide=('doom', 'steve'))
    steve.mood('dolce', .7, t=sc.t); parla(4, 'steve', 318, dopo=.5, push=.06)
    doom.mood('duro', .9, t=sc.t); parla(5, 'doom', 232, dopo=.3, push=.05)
    reed.look('doom:head', t=sc.t, head=1.0); reed.mood('dolce', .8, t=sc.t); parla(6, 'reed', 44, dopo=.9, push=.08, hide=('doom', 'steve'))
    # ---------------------------------------------------------- the Mouths
    BR = mat('metal', '#8a6a3c', '#f0d498', '#a8844c', '#2c1c08', p=(.35, .8, .45, 0, 0), rim=.5); NE = mat('flat', '#06040a', '#020104', line=0, rim=0); PI = mat('stone', '#8a8478', '#6c675e', '#a8a296', p=(.5, .5, .02, .7, .3, 0, 0, 0))
    BOCCHE = []
    def mouth(set_, pos, yaw):
        BOCCHE.append((set_, V(pos, float), yaw))
    def bocche(C):
        for set_, p, yaw in BOCCHE:
            if C.sc.stage is not set_: continue
            k = .72 + .28 * abs(np.sin(C.tt * 9.3)) * abs(np.sin(C.tt * 3.1))
            C.pg.draw(once('palo_b', lambda: join([box(.34, 1.5, .26, (0, 0, -.16)), box(.6, .12, .5, (0, 0, -.14))])), PI, xf=X4(p, yaw))
            C.pg.draw(bocca(round(k * 6) / 6), [BR, NE, PI], xf=X4(p + [0, 1.9, 0], yaw))
    sc.draw(bocche)
    def gente(role, alias, at, yaw):
        r = sc.role(role, alias=alias, at=at, yaw=yaw, do='fermo', talk=(('parla1',), .0)); r.leave(0); return r
    # a square, a market, a ship, an oven
    LUOGHI = [(vl, (0, 0, 6.0), 180, [('vecchio', (-1.1, 3.6), 20), ('may', (.9, 3.3), 345), ('tommy', (.2, 4.2), 0)], 7),
              (lt, (-4.2, 0, 4.6), 250, [('vecchio', (-5.7, 3.8), 62), ('danil', (-5.4, 5.2), 96), ('zora', (-6.6, 4.6), 80)], 8),
              (ma, (0, 0, 4.4), 180, [('gambit', (-1.0, 2.1), 24), ('storm', (.9, 1.9), 336), ('rogue', (.25, 2.9), 355)], 8),
              (fo, (.55, 0, -.35), 200, [('zora', (1.25, -1.35), 340), ('danil', (-.35, -1.5), 24)], 9)]
    PIANI = []
    for i, (set_, pos, yaw, chi, _) in enumerate(LUOGHI):
        mouth(set_, pos, yaw); rr = [gente(n, f'g{i}{j}', at, a) for j, (n, at, a) in enumerate(chi)]; PIANI.append(rr)
    M['bocche'] = t0b = sc.t; righe_bocca = [sc.say(f'1101.{k}', gest=0, look=False) for k in (7, 8, 9)]
    A0, A1 = righe_bocca[0]['t0'], righe_bocca[-1]['t1']; passo = (A1 - A0) / 4
    for i, (set_, pos, yaw, chi, _) in enumerate(LUOGHI):
        t = A0 - .1 if i == 0 else A0 + passo * i; sc.su(set_)
        if i == 0:
            for r in (reed, doom, su, fr, steve): r.leave(t)
        else:
            for r in PIANI[i - 1]: r.leave(t)
        P_ = V(pos, float); d = V([np.sin(np.radians(yaw)), 0, np.cos(np.radians(yaw))]); l = V([d[2], 0, -d[0]])
        for r, (n, at, a) in zip(PIANI[i], chi):
            r.enter(t); r.at(at[0], at[1], a, t=t); r.look(tuple(P_ + [0, 1.9, 0]), t=t, head=.9); r.mood('stupore', .5, t=t)
        sc.sfx('bocca', t=t + .05, gain=.4, seed=i)
        sc.cut('free', t=t, eye=tuple(P_ + d * (5.2, 5.2, 5.2, 3.0)[i] + l * (1.5, 1.5, 1.5, .7)[i] + [0, 2.0, 0]), at=tuple(P_ + d * (1.0, 1.0, 1.0, .5)[i] + [0, (1.35, 1.35, 1.35, 1.5)[i], 0]), eye2=tuple(P_ + d * (4.2, 4.2, 4.2, 2.5)[i] + l * (1.2, 1.2, 1.2, .55)[i] + [0, 1.9, 0]), fov=(46, 46, 46, 56)[i])
    # "now check your neighbour"
    t = righe_bocca[2]['t0'] + .1; PIANI[3][0].look('g31:head', t=t + .3, head=1.0); PIANI[3][1].look('g30:head', t=t + .6, head=1.0)
    for r in PIANI[3]: r.mood('dolce', .8, t=t + .4)
    sc.t = A1 + 1.0
    # ---------------------------------------------------------- the book
    sc.su(sa); t = sc.t; M['libro'] = t
    for r in PIANI[3]: r.leave(t)
    wo = gente('wong', 'wo', (-.62, -.05), 74); ro = gente('rogue.mano', 'ro', (.55, .30), 250)
    wo.enter(t); ro.enter(t); wo.look((0, 1.05, .05), t=t, head=.9); ro.look((0, 1.05, .05), t=t, head=.9); wo.mood('serio', .9, t=t); ro.mood('triste', .6, t=t)
    B = V([.0, 1.06, .10]); carta = mat('flat', '#f4ecd8', '#cabf9e', rim=.3); inchiostro = mat('flat', '#2a2018', '#140e08', line=0, rim=0); cuoio = mat('flat', '#6a2c22', '#46180f', rim=.4)
    qn = np.random.default_rng(3); SEGNI = []
    for side in (-1, 1):
        for r_ in range(11):
            x = side * .03
            z = -.155 + .03 * r_
            if (r_ * 7 + side) % 5 == 0: continue
            while abs(x) < .25:
                L_ = qn.uniform(.012, .034); SEGNI.append(box(min(L_, .27 - abs(x)), .002, .007, (x + side * L_ / 2, .026, z))); x += side * (L_ + .008)
    LIBRO = join([box(.60, .018, .40, (0, -.006, 0))]); PAG = join([box(.28, .014, .36, (a * .142, .012, 0)) for a in (-1, 1)])
    def libro(C):
        if C.sc.stage is not sa: return
        C.pg.draw(once('leggio', lambda: join([cyl(.04, 1.0, (0, 0, .1), 14), cyl(.22, .05, (0, 0, .1), 20), box(.66, .04, .44, (0, 1.0, .1))])), mat('wood', '#7a5438', '#523622', p=(.12, 0, .9, .004), rim=.3))
        C.pg.draw(LIBRO, cuoio, xf=X4(B)); C.pg.draw(PAG, carta, xf=X4(B)); C.pg.draw(once('segni', lambda: join(SEGNI)), inchiostro, xf=X4(B))
    sc.draw(libro)
    for S_, x_ in (('R', -1), ('L', 1)): wo.reach(S_, (-.30, 1.05, .10 - x_ * .17), t=t, dur=900, fade=.01, point=(1, 0, 0), palm=(0, 1, 0))
    ro.reach('R', lambda tt, t=t: np.stack(np.broadcast_arrays(.20 - .10 * np.abs(np.mod((np.asarray(tt, float) - t) * .55, 2.) - 1.), 1.115, .00 + .04 * np.floor((np.asarray(tt, float) - t) * .55)), -1), t=t, dur=900, fade=.01, point=(-1, -.55, -.1), palm=(0, -1, 0))
    sc.cut('free', t=t, eye=(.25, 1.75, 1.35), at=(.0, 1.08, .06), eye2=(.2, 1.68, 1.1), fov=36); sc.sfx('fruscio', t=t + .2, gain=.4, seed=5); sc.wait(1.5)
    parla(10, 'wo', 40, dopo=.6, push=.06, hide=('ro',))
    ro.look((0, 1.6, 1.2), t=sc.t + .8, head=.6); ro.mood('dolce', .8, t=sc.t + .8); parla(11, 'ro', 330, dopo=.4, push=.07, hide=('wo',))
    sc.cut('free', t=sc.t, eye=(1.9, 2.1, 2.4), at=(.0, 1.1, .1), eye2=(2.2, 2.4, 2.9), fov=42); sc.wait(2.2)
    return R.fine(.4, 1.4)
