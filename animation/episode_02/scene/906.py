"""906 — dove li ha già messi un altro. Una pietra che si crepa, tutti che tornano, il mondo sotto i piedi, mezza maschera, e un uomo alla lavagna"""
import importlib.util, os
from ink.regista import *; from ink.ep2i import *; from ink import luoghi as Lu
_s = importlib.util.spec_from_file_location('s102_', os.path.join(os.path.dirname(os.path.abspath(__file__)), '102.py')); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)

def scene():
    st = Lu.Sala(); st.sty = dict(st.sty, shade=(.56, .52, .74), mid=(.64, .59, .78), light=(1.06, .92, .78), rim='#ffc878', fog='#171428', vig=.45)
    st.cielo = dict(zenith='#04050c', horizon='#1c1a34', ground='#0c0c18', clouds=0., clight='#3a3458', cshade='#181430'); st.colsole = (.72, .62, .66)
    sot = Sotto(); sot.acc = lambda t: .42; R = Regia(906, st, 'navata', ['vento .06'], 'le_sue_orme', dentro=.5, side=1, far=2.8); sc, M = R.sc, R.M; sc.saldo = 1; D = dict; R.fov_ = dict(cu=30, mcu=38, ms=46); V = V3
    T = lambda k: M.get(k, 1e9)
    for k in ('porte', 'scudo', 'crollo', 'sulla', 'crepa', 'pezzi', 'via', 'attacco', 'attacco_fine', 'arrivi', 'vetro', 'cade', 'orme', 'colpo', 'mano', 'lavagna', 'famiglia', 'domande'): M[k] = 1e9
    # ---------------------------------------------------------- everybody, where they are when we meet them
    doom, em, ben, su, fr = R.cast('doom .0 7.6 180 solenne +no; emerald 2.2 7.5 196 fermo +no; ben -.7 4.5 180 fermo +no; sue 1.0 4.7 182 fermo +no; franklin 3.45 3.2 270 fermo +no')
    jo, re = R.cast('johnny .0 -12.5 0 fermo +no; reed .9 -13.5 0 fermo +no')
    b2, b3, jf, d2 = R.cast('ben.crepa 2.75 3.2 90 fermo +no - =ben2; ben.arancio 2.75 3.2 90 fermo +no - =ben3; johnny.fuoco -2.0 4.0 12 fermo +no - =jf; doom.faccia .0 7.3 180 solenne +no - =doom2')
    A = R.cast('steve -7.5 3.0 90 fermo +no -; sam -8.0 3.8 90 fermo +no -; bucky -8.2 2.2 90 fermo +no -; tony -7.6 2.4 90 fermo +no -')
    B = R.cast('hulk 7.8 3.6 270 fermo +no -; shangchi 7.4 2.4 270 fermo +no -; yelena 8.2 2.0 270 fermo +no -; natasha 8.0 2.8 270 fermo +no -')
    C_ = R.cast('storm -6.2 -4.2 45 fermo +no -; shuri -6.0 -5.0 45 fermo +no -; namor -6.8 -4.6 45 fermo +no -; mbaku -6.6 -5.4 45 fermo +no -')
    Dd = R.cast('parker.volto 6.0 -4.2 315 fermo +no -; filo 6.4 -5.0 315 fermo +no -; wanda 6.8 -4.4 315 fermo +no -; logan 6.6 -5.6 315 fermo +no -')
    st_v, sam, buc, ton = A; hu, sh, ye, na = B; sto, shu, nam, mb = C_; par, fil, wan, log = Dd
    for r in (b2, b3, jf, d2, *A, *B, *C_, *Dd): r.leave(0)
    FIN = {st_v: (-2.4, 3.7), sam: (-3.6, 4.4), buc: (-4.3, 3.2), ton: (-1.6, 2.7), hu: (4.8, 4.4), sh: (2.7, 2.3), ye: (3.8, 1.5), na: (4.7, 2.5), sto: (-3.2, .7), shu: (-2.1, .2), nam: (-4.5, 1.3), mb: (-3.9, -.7), par: (2.1, .1), fil: (3.1, -.4), wan: (4.2, .5), log: (1.1, -.8)}
    verso = lambda x, z, tx=0., tz=7.6: float(np.degrees(np.arctan2(tx - x, tz - z)))
    doom.look('ben:head', t=-1, head=.6); ben.mood('duro', .9, t=-1); su.mood('serio', .8, t=-1); ben.look((-.3, 1.5, -8), t=-1, head=.6); su.look((.0, 1.5, -8), t=-1, head=.6); em.mood('duro', .8, t=-1); fr.mood('calmo', .8, t=-1)
    # ---------------------------------------------------------- the set: the chair nobody sits in, candles, the doors
    sedia = _m.sedia(.47, .98); sc.draw(lambda C: C.sc.stage is st and C.pg.draw(sedia, [_m.FERRO, _m.CUSC], xf=X4((.0, .07, 6.9), 180)))
    PALI = [(-7.5, -6.5), (7.5, -6.5), (-9.0, .5), (9.0, .5), (-7.0, 7.5), (7.0, 7.5), (-2.4, 8.9), (2.4, 8.9), (-3.4, -9.2), (3.4, -9.2)]
    palo = join([cyl(.028, 1.35, (0, 0, 0), 8), cyl(.18, .03, (0, 0, 0), 16), rope([(-.24, 1.33, 0), (0, 1.30, 0), (.24, 1.33, 0)], .014, 6)]); cere = join([cyl(.028, .17, (x, y, 0), 8) for x, y in ((-.24, 1.33), (0, 1.40), (.24, 1.33))])
    def candele(C):
        if C.sc.stage is not st: return
        for i, (x, z) in enumerate(PALI):
            C.pg.draw(palo, mat('metal', '#6a5638', '#f0d8a0', '#a8905c', '#2c2008', p=(.3, .8, .3, 0, 0)), xf=X4((x, .06, z))); C.pg.draw(cere, mat('flat', '#f0e8d4', '#c4b898', rim=.6), xf=X4((x, .06, z)))
            P_ = np.array([(x - .24, 1.60, z), (x, 1.67, z), (x + .24, 1.60, z)], float); f = .88 + .12 * np.sin(C.tt * 11 + i * 2.1)
            FX.cards(C, P_, .05, .11, FX.GLOW('#ffffff', '#ffb428', 1., .3)); FX.cards(C, np.array([[x, 1.62, z]], float), 1.5, 1.5, FX.GLOW('#ffd488', '#ff6a14', .24 * f, .7))
    sc.draw(candele)
    anta = join([box(2.3, 4.6, .18, (1.15, 0, 0))] + [box(2.1, .14, .24, (1.15, y, 0)) for y in (.3, 1.6, 2.9, 4.3)])
    def porte(C):
        if C.sc.stage is not st: return
        a = 112 * float(st_((C.t - T('porte')) / .4)); W_ = mat('wood', '#5a3c28', '#3c261a', p=(.12, 0, .9, .004), rim=.3)
        C.pg.draw(anta, W_, xf=Y4((-2.3, .06, -10.6), -a)); C.pg.draw(anta, W_, xf=Y4((2.3, .06, -10.6), 180 + a))
        FX.dust(C, T('porte') + .15, (0, .2, -10.4), size=.9, n=10, spread=1.5, dur=1.6, seed=3, col='#c8b8a0', a=.5)
    sc.draw(porte)
    vaso = cyl(.075, .16, (0, -.08, 0), 18); coper = cyl(.08, .028, (0, .08, 0), 18)
    def barattolo(C):
        if C.sc.stage is not st or not C.on('franklin'): return
        p = (np.asarray(C.hand('franklin', 'R'), float)[:3, 3] + np.asarray(C.hand('franklin', 'L'), float)[:3, 3]) / 2 + [-.04, .02, 0]
        C.pg.draw(vaso, mat('flat', '#d8f2f8', '#9cc8d8', rim=1.), xf=X4(p)); C.pg.draw(coper, mat('flat', '#c8503c', '#8a2c22', rim=.5), xf=X4(p))
    sc.draw(barattolo)
    for S_, q in (('R', -1), ('L', 1)): fr.reach(S_, (3.14, .80, 3.2 - q * .10), t=0, dur=300, fade=.01, point=(-1, 0, -q * .5), palm=(0, 0, q))
    # a man who burns: tongues of it, at every joint
    def brucia(C):
        if C.sc.stage is not st or not C.on('jf'): return
        X_ = np.asarray(C.ev['jf']['X'][C.i], float); n = len(X_); rg = np.random.default_rng(41); k = np.mod(rg.random(3 * n) + C.tt * 2.2, 1.); P_ = np.tile(X_, (3, 1)) + rg.normal(0, .035, (3 * n, 3)) + np.c_[0 * k, .16 * k, 0 * k]
        FX.cards(C, P_, .11 * (1 - .5 * k), .26 * (1 - .4 * k), FX.FLAME(C.tt * 1.6, c1='#ffd040', c2='#ff7a1a', c3='#c02808', a=.8), seed=rg.uniform(0, 9, 3 * n), base=True)
        FX.cards(C, X_[::6], .7, .7, FX.GLOW('#ffd488', '#ff6a14', .10, .6))
    sc.draw(brucia)
    # the light Sue raises without knowing why
    def scudo_luce(C):
        u = C.t - T('scudo')
        if C.sc.stage is not st or not 0 <= u < 1.5: return
        a = float(np.clip(min(u / .15, (1.5 - u) / .4), 0, 1))
        for k in range(3): anello(C, (-.66, 1.35, 2.72), .62 - .17 * k, col=('#e0f4ff', '#4aa8ff'), yaw=-52., w=.05 * a + .006, seed=k)
        FX.cards(C, np.array([[-.66, 1.35, 2.75]]), 1.2, 1.3, FX.GLOW('#e8f8ff', '#3a90ff', .18 * a, .6))
        if .12 < u < .55: FX.cards(C, np.array([[-.66, 1.3, 2.8]]), 1.2, 1.2, FX.GLOW('#ffffff', '#b0e0ff', .40 * np.sin(np.pi * (u - .12) / .43), .9))
    sc.draw(scudo_luce)
    # the ceiling over the child
    lastra = rock(1.0, 11, (0, 0, 0), (1.25, .26, 1.0), k=.18, cut=8); sassi = rock(.09, 3, (0, 0, 0), (1, .8, 1), k=.3, cut=6); PIE = mat('stone', '#c8ccd8', '#a8acbc', '#dcdfe8', p=(.6, .4, .012, .8, .3, 0, 0, 0), rim=.2)
    nero = mat('rock', '#3a3e4b', '#22242e', '#d9722c', '#a34a1c', p=(0., 0, 0, 0, .028), scale=17, line=1.5, black=.12, rim=1.6, gloss=.35, gpow=16)
    SOPRA = np.array([3.02, 1.52, 3.2])
    def crollo(C):
        if C.sc.stage is not st: return
        u = C.t - T('crollo')
        if u < 0 or C.t > T('arrivi'): return
        if C.t < T('attacco'):
            if C.t < T('via'):
                k = min(1., u / 1.35); p = SOPRA + [0, (1 - k * k) * 5.5, 0]; j = .012 * np.sin(C.tt * 31) if C.t > T('crepa') else 0.
                C.pg.draw(lastra, PIE, xf=X4(p + [j, 0, 0], 20, RZ(-7)))
            else:
                v = C.t - T('via'); k = min(1., v / .8); p = SOPRA + np.array([1.9 * k, 1.6 * np.sin(np.pi * k) - 1.33 * k * k, -1.2 * k]); C.pg.draw(lastra, PIE, xf=X4(p, 20 + 120 * k, RZ(-7 - 60 * (k if k < 1 else 1))))
                FX.dust(C, T('via') + .8, (4.9, .1, 2.0), size=.9, n=8, spread=1.3, dur=1.4, seed=5, col='#c8ccd8', a=.55)
        q = np.random.default_rng(12); n = 26; x0 = SOPRA[0] + q.uniform(-1.3, 1.3, n); z0 = SOPRA[2] + q.uniform(-1.2, 1.2, n); y0 = q.uniform(3.5, 7.5, n); dl = q.uniform(0, .9, n)
        for i in range(n):
            uu = max(0., u - dl[i]); y = y0[i] - 4.9 * uu * uu
            if u < dl[i]: continue
            C.pg.draw(sassi, PIE, xf=X4((x0[i] + (.5 if abs(x0[i] - 3.0) < .7 else 0), max(.13, y), z0[i]), 37 * i, RX(200 * min(uu, (y0[i] / 4.9) ** .5))))
        FX.dust(C, T('crollo') + 1.25, (3.0, .2, 3.2), size=.8, n=9, spread=1.7, dur=1.6, seed=7, col='#c8ccd8', a=.45)
    sc.draw(crollo)
    # the black stone falls off him
    def pezzi(C):
        if C.sc.stage is not st: return
        a = float(st_((C.t - T('crepa')) / .9))
        if T('crepa') <= C.t < T('pezzi') + .5: FX.cards(C, np.array([[2.95, 1.15, 3.2]]), 1.8, 1.8, FX.GLOW('#ffd090', '#ff6a10', .55 * a * float(np.clip((T('pezzi') + .5 - C.t) / .5, 0, 1)), .7))
        v = C.t - T('pezzi')
        if not 0 <= v < 2.2: return
        q = np.random.default_rng(21); n = 46; o = np.array([2.9, 1.15, 3.2]) + q.normal(0, .22, (n, 3)); d = q.normal(0, 1, (n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; vel = d * q.uniform(1.2, 3.2, (n, 1)) + [0, 1.6, 0]
        for i in range(n):
            p = o[i] + vel[i] * v + [0, -4.9 * v * v, 0]
            C.pg.draw(sassi, nero, xf=X4((p[0], max(.12, p[1]), p[2]), 41 * i, RX(240 * min(v, .8))))
    sc.draw(pezzi)
    # four who have done it a thousand times
    BERS = np.array([.0, 1.55, 6.35])
    def quattro(C):
        u = C.t - T('attacco')
        if C.sc.stage is not st or u < 0 or C.t > T('attacco_fine'): return
        # doom's green ward
        a = float(np.clip(u / .25, 0, 1)) * float(np.clip((T('attacco_fine') - C.t) / .3, 0, 1)); hit = max(0., 1 - abs(u - 2.55) / .35)
        for k in range(3): anello(C, BERS + [0, 0, .02 * k], .95 - .26 * k + .2 * hit, col=('#d8ffd8', '#1fae58'), yaw=0., w=.04 * a + .008 + .05 * hit, seed=k + 4)
        FX.cards(C, BERS[None], 2.6 + 1.5 * hit, 2.6 + 1.5 * hit, FX.GLOW('#d0ffd8', '#10904a', .22 * a + .6 * hit, .7))
        if C.on('reed') and u < 2.9: # the arm that goes on
            p = np.asarray(C.hand('reed', 'R'), float)[:3, 3]; k = float(st_((u - .35) / .5)) * float(np.clip((2.9 - u) / .5, 0, 1))
            if k > .02:
                tip = p + (BERS + [.35, -.2, -.1] - p) * k; q = np.linspace(0, 1, 14)[:, None]; P_ = p + (tip - p) * q + np.c_[0 * q, .10 * np.sin(np.pi * q), 0 * q]
                C.pg.draw(rope(list(P_), .052, 10), mat('flat', '#2e3f6a', '#1a2440', rim=.8)); C.pg.draw(once('pugno_r', lambda: turned([(0, -.085), (.07, -.05), (.085, .0), (.07, .05), (0, .085)], (0, 0, 0), 14)), mat('flat', '#d8dde8', '#8a92a8', rim=.6), xf=X4(tip))
        if C.on('jf') and .4 < u < 2.8: # heat
            p = np.asarray(C.hand('jf', 'R'), float)[:3, 3]; n = 70; rg = np.random.default_rng(31); k = np.mod(rg.random(n) + C.tt * 1.7, 1.); reach_ = float(st_((u - .4) / .4)); P_ = p + (BERS + [-.3, .1, -.1] - p) * (k * reach_)[:, None] + rg.normal(0, .06, (n, 3)) * (.3 + 2 * k[:, None])
            FX.cards(C, P_, .16 + .22 * k, .22 + .28 * k, FX.FLAME(C.tt, 1.9, .5), seed=rg.uniform(0, 9, n))
        if 1.0 < u < 2.55: # she lifts, and throws
            k = float(st_((u - 1.0) / .9)); j = float(np.clip((u - 1.9) / .65, 0, 1)); p = np.array([2.9, .3, 2.6]) + k * np.array([-.9, 2.3, .4]); p = p + (BERS - p) * j * j
            C.pg.draw(lastra, PIE, xf=X4(p, 60 * u, RZ(25 * np.sin(u * 3))) @ np.diag([.55, .55, .55, 1.])); anello(C, p, .62, col=('#e0f4ff', '#4aa8ff'), yaw=30., w=.035, seed=8, mosso=.5)
        FX.dust(C, T('attacco') + 2.55, (0, .3, 6.0), size=.8, n=9, spread=1.7, dur=1.3, seed=9, col='#c8d8c8', a=.45)
        if hit > 0: FX.cards(C, (BERS - [0, 0, .3])[None], 3.0, 3.0, FX.GLOW('#ffffff', '#ffe0a0', .8 * hit, .9))
    sc.draw(quattro)
    # circles, windows, doors: everybody
    PORTALI = [(-7.7, 1.35, 3.0, 90), (7.9, 1.35, 2.8, 270), (-6.4, 1.35, -4.7, 45), (6.4, 1.35, -4.8, 315)]
    def cerchi(C):
        u = C.t - T('arrivi')
        if C.sc.stage is not st or u < 0 or C.t > T('vetro'): return
        for i, (x, y, z, yw) in enumerate(PORTALI):
            v = u - (0., 1.5, 3.0, 4.5)[i]
            if v > 0: anello(C, (x, y, z), 1.45, u=float(st_(v / .5)), yaw=yw, mosso=1.3, seed=i + 1, w=.11); FX.cards(C, np.array([[x, y, z]]), 3.0, 3.0, FX.GLOW('#ffe0a0', '#ff6a10', .22 * float(st_(v / .5)), .6))
    sc.draw(cerchi)
    # in his footsteps
    PASSI = [(.10, 6.9), (-.16, 6.25), (.14, 5.6), (-.18, 4.95), (.12, 4.3), (-.14, 3.65), (.10, 3.0)]
    orma = join([rope([(.075 * np.cos(a), .0, .14 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 25)], .022, 6)])
    def orme(C):
        u = C.t - T('orme')
        if u < 0 or C.t > T('mano'): return
        for i, (x, z) in enumerate(PASSI):
            v = u - .30 * i
            if v > 0: C.pg.draw(orma, mat('light', '#ffd870', glow=1.0, line=0), xf=X4((x, st.floor(x, z) + .02 if C.sc.stage is st else .02, z))); FX.cards(C, np.array([[x, .14, z]]), .55, .55, FX.GLOW('#ffe8a0', '#ff9a20', .5 * float(np.clip(v / .2, 0, 1)), .6))
    sc.draw(orme)
    # the shield that falls; the street that shakes, a thousand kilometres down
    sm, sm_m = scudo()
    def cade(C):
        u = C.t - T('cade')
        if C.sc.stage is not sot or u < 0 or u > 6: return
        fall = min(1., (u / .55) ** 2); y = 1.35 * (1 - fall) + .06; b = .16 * abs(np.sin((u - .55) * 9)) * np.exp(-(u - .55) * 3) if u > .55 else 0.
        C.pg.draw(sm, sm_m, xf=X4((-2.2, y + b, 5.0), 25, RX(-90 + 55 * (1 - fall) + 10 * np.sin(u * 14) * np.exp(-max(0, u - .55) * 4))))
        v = u - .55
        if 0 <= v < 1.3:
            for k in range(3):
                w = v - .18 * k
                if w > 0: C.pg.draw(rope([(-2.2 + (.3 + 1.5 * w) * np.cos(a), .02, 5.0 + (.3 + 1.5 * w) * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 49)], max(.002, .016 * (1 - w / 1.2)), 5), mat('light', '#a8d0ff', glow=.7, line=0))
        w = u - 1.5
        if 0 <= w < 2.2:
            q = np.random.default_rng(5); n = 90; P_ = np.array([-30., -60., 92.]) + np.c_[q.uniform(-16, 16, n), q.uniform(0, 2, n), q.uniform(-16, 16, n)] + .9 * np.c_[np.sin(C.tt * 40 + np.arange(n)), 0 * np.arange(n), np.cos(C.tt * 37 + np.arange(n))] * (1 - w / 2.2)
            FX.cards(C, P_, 2.0, 2.0, FX.GLOW('#ffffff', '#ffb040', .5 * (1 - w / 2.2), .5)); FX.cards(C, np.array([[-30., -58., 92.]]), 26., 26., FX.GLOW('#ffd080', '#ff5010', .28 * (1 - w / 2.2), .7))
    sc.draw(cade)
    # the blow, and half a face of iron on the floor
    scheggia = join([box(.055, .075, .010, (0, 0, 0)), box(.03, .04, .010, (.04, .05, 0), 30)])
    def rotta(C):
        v = C.t - T('colpo')
        if v < 0 or v > 30: return
        o = np.array([.09, 1.86, 7.16]); q = np.random.default_rng(14)
        if C.sc.stage is sot and v < .35: FX.cards(C, o[None] - [0, 0, .1], .6, .6, FX.GLOW('#ffffff', '#ffd880', .6 * np.sin(np.pi * v / .35), .9))
        for i in range(9):
            vel = np.array([q.uniform(.4, 1.6), q.uniform(.6, 1.8), q.uniform(-.6, .4)]); tt_ = (vel[1] + np.sqrt(vel[1] ** 2 + 19.6 * (o[1] - .04))) / 9.8; w = min(v, tt_)
            p = o + q.normal(0, .03, 3) + vel * w + [0, -4.9 * w * w, 0]
            C.pg.draw(scheggia, mat('metal', '#7b8090', '#fbf8f0', '#d9d9dc', '#4a4c5a', p=(.25, .8, 0, 26., .55)), xf=X4((p[0], max(.04, p[1]), p[2]), 53 * i, RX(90 if v > tt_ else 500 * w + 40 * i)))
    sc.draw(rotta)
    # the blackboard at the far end
    lav = join([box(3.2, 1.7, .08, (0, .95, 0))]); tel = join([box(3.4, .09, .14, (0, y, .02)) for y in (.9, 2.65)] + [box(.09, 1.84, .14, (a * 1.66, .9, .02)) for a in (-1, 1)] + [box(.08, .9, .08, (a * 1.5, 0, 0)) for a in (-1, 1)] + [box(.5, .06, .7, (a * 1.5, 0, 0)) for a in (-1, 1)])
    rg_ = np.random.default_rng(8); parole = []
    for r in range(8):
        x = -1.45
        while x < 1.3:
            y = 2.42 - .175 * r + rg_.uniform(-.012, .012)
            for _ in range(int(rg_.integers(1, 5))): # one sign: a few short strokes, never the same
                n = int(rg_.integers(3, 6)); parole.append(rope([(x + rg_.uniform(0, .032), y + rg_.uniform(-.034, .034), .05) for _k in range(n)], .0032, 3)); x += .044
            x += rg_.uniform(.03, .09)
    gessi = join(parole)
    def lavagna(C):
        if C.sc.stage is not sot or C.t < T('lavagna'): return
        X = X4((0, 0, -7.6)); C.pg.draw(lav, mat('flat', '#22362e', '#14221e', rim=0), xf=X); C.pg.draw(tel, mat('wood', '#6a4630', '#482e1e', p=(.12, 0, .9, .004), rim=.3), xf=X); C.pg.draw(gessi, mat('light', '#e8ece4', glow=.35, line=0), xf=X)
    sc.draw(lavagna)
    braccia_su = lambda t: [jo.reach(S, (-.5 + q * .34, 2.02, 2.02), t=t, dur=300, fade=.4, point=(0, 1, .15), palm=(0, 0, 1)) for S, q in (('R', -1), ('L', 1))]
    # ---------------------------------------------------------- the doors fly
    M['porte'] = .5; jo.go((.0, -9.0), (-.5, 1.9), t=.75, speed=3.9, gait='corsetta', yaw=2, end='fermo'); re.go((.9, -9.0), (.75, .7), t=1.0, speed=3.8, gait='corsetta', yaw=4, end='fermo')
    sc.sfx('boato', t=.5, gain=1.0); sc.sfx('porta', t=.55, gain=1.0); sc.sfx('metallo_vibra', t=.6, gain=.5)
    sc.cut('free', t=0, eye=(1.6, 1.8, -3.2), at=(-.2, 1.7, -10.4), eye2=(1.4, 1.75, -3.6), fov=50); sc.wait(2.4)
    braccia_su(3.3); jo.mood('sorriso', .9, t=3.0); ben.look('johnny:head', t=2.6, head=.9); su.look('johnny:head', t=2.8, head=.9); doom.look('johnny:head', t=3.0, head=.5); jo.look('ben:head', t=3.4, head=1.0)
    sc.cut('free', t=sc.t, eye=(-3.0, 2.7, -4.6), at=(.2, 1.1, 5.4), eye2=(-2.4, 2.4, -3.6), fov=46); sc.wait(2.7)
    R.dice(1, (0, 'johnny', 14, 'cu', D(push=.05)), look=False, dopo=.35)
    R.dice(2, (0, 'ben', 194, 'cu', D(push=.04, hide=('johnny', 'reed'))), look=False, dopo=.35)
    R.dice(3, (0, 'emerald', 204, 'cu', D(push=.04)), look=False, dopo=.25)
    # ---------------------------------------------------------- the punch, the light, the ceiling
    t = sc.t; jo.release(t=t + .5, fade=.3); ben.go((-.68, 3.25), t=t + .1, speed=2.4, yaw=178, end='fermo'); ben.mood('sforzo', 1., t=t); ben.hands(None, 'presa', t=t); ben.reach('R', (-.58, 1.42, 2.62), t=t + .65, dur=.55, fade=.18, point=(0, 0, -1), palm=(1, 0, 0))
    su.reach('R', (-.05, 1.45, 3.55), t=t + .45, dur=1.9, fade=.2, point=(-.7, .4, -.6), palm=(-.6, 0, -.8)); M['scudo'] = t + .95; jo.mood('stupore', 1., t=t + .9); ben.release(t=t + 1.3, fade=.2); ben.go((-.75, 3.85), t=t + 1.25, speed=1.7, back=True, yaw=178, end='fermo')
    sc.sfx('fruscio', t=t + .5, gain=1.0); sc.sfx('boato', t=t + 1.05, gain=.8); sc.sfx('metallo_vibra', t=t + 1.05, gain=.8, seed=4)
    sc.cut('free', t=t, eye=(-4.9, 1.6, 2.2), at=(-.3, 1.3, 3.0), eye2=(-4.4, 1.55, 2.3), fov=42, hide=('emerald',)); sc.wait(2.3)
    su.release(t=sc.t - .2, fade=.5); su.mood('stupore', 1., t=sc.t - .4); su.look('sue:handR', t=sc.t - .1, head=.8); su.reach('R', (.80, 1.22, 4.35), t=sc.t, dur=1.4, fade=.4, point=(0, .5, -1), palm=(0, 1, 0))
    sc.cut('cu', 'sue', az=204, t=sc.t, push=.07, fov=30, hide=('ben', 'emerald')); sc.wait(1.5)
    t = sc.t; M['crollo'] = t; sc.sfx('boato', t=t + .05, gain=.7, seed=2); sc.sfx('tonfo', t=t + 1.3, gain=1.0, seed=3); fr.look((3.1, 6.0, 3.2), t=t + .25, head=1.0); fr.mood('paura', 1., t=t + .3)
    ben.look('franklin:head', t=t, head=1.0); ben.go((2.72, 3.2), t=t + .12, speed=4.0, yaw=90, end='fermo'); ben.lean(x=40, t=t + 1.0, fade=.3, drop=.40); su.look('franklin:head', t=t + .3); jo.look('franklin:head', t=t + .3); doom.look('franklin:head', t=t + .5, head=.5)
    for S_, q in (('R', -1), ('L', 1)): ben.reach(S_, (3.45, .80, 3.2 - q * .42), t=t + 1.1, dur=300, fade=.2, point=(.3, -1, 0), palm=(-1, 0, 0))
    M['sulla'] = t + 1.35
    sc.cut('free', t=t, eye=(2.2, 1.9, -1.6), at=(2.7, 1.9, 3.6), eye2=(2.4, 1.6, -1.0), fov=50, hide=('emerald', 'johnny')); sc.wait(1.25)
    sc.cut('free', t=sc.t, eye=(5.6, .95, .7), at=(3.0, 1.0, 3.2), eye2=(5.3, .95, .85), fov=42, hide=('emerald', 'johnny', 'sue')); sc.wait(1.5)
    fr.look('ben:head', t=sc.t, head=1.0); ben.mood('sforzo', .8, t=sc.t)
    R.dice(4, (0, 'ben', 62, 'cu', D(push=.06, hide=('franklin', 'sue'))), look=False, dopo=.2)
    sc.cut('mcu', 'franklin', az=284, t=sc.t, push=.05, fov=34, hide=('ben',)); sc.wait(1.3)
    # ---------------------------------------------------------- under the black stone
    t = sc.t; M['crepa'] = t + .1; M['pezzi'] = t + 1.3; M['via'] = t + 1.75
    ben.leave(t + .15); b2.enter(t + .15); b2.at(2.72, 3.2, 90, t=t + .15); b2.lean(x=40, t=t + .15, fade=.01, drop=.40); b2.look('franklin:head', t=t + .15, head=1.0); b2.mood('sforzo', 1., t=t + .15)
    for S_, q in (('R', -1), ('L', 1)): b2.reach(S_, (3.45, .80, 3.2 - q * .42), t=t + .15, dur=300, fade=.01, point=(.3, -1, 0), palm=(-1, 0, 0))
    b2.leave(M['pezzi']); b3.enter(M['pezzi']); b3.at(2.72, 3.2, 90, t=M['pezzi']); b3.lean(x=40, t=M['pezzi'], fade=.01, drop=.40); b3.mood('sforzo', 1., t=M['pezzi']); b3.lean(x=0, t=t + 1.55, fade=.3, drop=0.)
    for S_, q in (('R', -1), ('L', 1)): b3.reach(S_, (3.45, .80, 3.2 - q * .42), t=M['pezzi'], dur=.2, fade=.01, point=(.3, -1, 0), palm=(-1, 0, 0)); b3.reach(S_, (3.0, 2.45, 3.2 - q * .55), t=t + 1.55, dur=.9, fade=.2, point=(.2, 1, 0), palm=(1, 0, 0))
    sc.sfx('crepa', t=t + .15, gain=1.0); sc.sfx('crepa', t=t + .7, gain=1.0, seed=2); sc.sfx('boato', t=t + 1.3, gain=.8, seed=5); sc.sfx('tonfo', t=t + 2.55, gain=.8, seed=6)
    sc.cut('free', t=t, eye=(4.9, 1.25, 1.2), at=(2.95, 1.05, 3.2), eye2=(4.6, 1.22, 1.45), fov=40, hide=('franklin', 'sue', 'emerald', 'johnny')); sc.wait(1.3)
    sc.cut('free', t=sc.t, eye=(6.6, 1.5, .2), at=(3.0, 1.35, 3.0), eye2=(6.2, 1.5, .5), fov=46, hide=('emerald', 'johnny')); sc.wait(1.9)
    b3.look('sue:head', t=sc.t, head=.8); b3.release(t=sc.t - .3, fade=.5)
    re.look('sue:head', t=sc.t - .4, head=1.0); re.mood('serio', 1., t=sc.t - .4)
    R.dice(5, (0, 'reed', 12, 'cu', D(push=.04)), look=False, dopo=.15)
    su.release(t=sc.t - 1.0, fade=.4); su.look('reed:head', t=sc.t - .5, head=1.0); su.mood('duro', 1., t=sc.t - .5)
    R.dice(6, (0, 'sue', 192, 'cu', D(push=.04, hide=('emerald',))), look=False, dopo=.2)
    # ---------------------------------------------------------- four who have done it a thousand times
    t = sc.t; M['attacco'] = t; M['attacco_fine'] = t + 3.6
    jo.leave(t); jf.enter(t); jf.at(-2.1, 3.9, 22, t=t); jf.look('doom:head', t=t, head=1.0); jf.mood('duro', 1., t=t); jf.reach('R', (-1.55, 1.65, 4.75), t=t + .2, dur=2.6, fade=.2, point=(.4, .1, 1), palm=(0, -1, 0))
    re.look('doom:head', t=t, head=1.0); re.reach('R', (.55, 1.45, 1.55), t=t + .2, dur=2.6, fade=.2, point=(-.1, 0, 1), palm=(1, 0, 0)); re.lean(x=12, t=t + .2)
    su.turn(-14, t=t, fade=.4); su.look('doom:head', t=t); su.reach('R', (1.45, 2.05, 4.85), t=t + .85, dur=1.1, fade=.2, point=(0, 1, .4), palm=(-1, 0, 0)); su.reach('L', (.45, 2.05, 4.85), t=t + .85, dur=1.1, fade=.2, point=(0, 1, .4), palm=(1, 0, 0)); su.reach('R', (.7, 1.55, 5.4), t=t + 1.95, dur=1.0, fade=.15, point=(-.3, .1, 1), palm=(0, 0, 1)); su.release('L', t=t + 1.95)
    b3.go((.75, 5.5), t=t + .5, speed=2.6, yaw=-22, end='fermo'); b3.hands(None, 'presa', t=t); b3.mood('duro', 1., t=t); b3.reach('R', (.15, 1.55, 6.2), t=t + 2.3, dur=.6, fade=.2, point=(-.5, 0, 1), palm=(1, 0, 0))
    doom.look('ben:head', t=t, head=.7); doom.mood('duro', 1., t=t); doom.reach('R', (-.05, 1.55, 6.85), t=t + .1, dur=2.7, fade=.3, point=(0, .3, -1), palm=(0, 0, -1)); doom.go((.0, 8.15), t=t + 2.6, speed=1.2, back=True, yaw=180, end='solenne'); em.leave(t)
    sc.sfx('metallo_vibra', t=t + .2, gain=.8); sc.sfx('vento_alto', t=t + .5, gain=.9, dur=2.0); sc.sfx('boato', t=t + 2.55, gain=1.0, seed=8)
    sc.cut('free', t=t, eye=(-9.0, 2.9, 1.2), at=(.2, 1.3, 4.6), eye2=(-8.0, 2.7, 1.5), fov=46); sc.wait(1.45)
    sc.cut('free', t=sc.t, eye=(2.7, 1.7, -1.3), at=(.1, 1.45, 5.6), eye2=(2.4, 1.65, -.6), fov=40, hide=('ben3',)); sc.wait(1.0)
    sc.cut('free', t=sc.t, eye=(-3.8, 1.3, 4.2), at=(.1, 1.55, 6.5), eye2=(-3.4, 1.3, 4.4), fov=44, hide=('jf',)); sc.wait(1.3)
    # they look at each other. Nothing else is needed
    t = sc.t; M['famiglia'] = t; M['attacco_fine'] = min(M['attacco_fine'], t); jf.leave(t); jo.enter(t); jo.release(t=t, fade=.01); jo.at(-1.25, 1.95, 62, t=t); jo.look('sue:head', t=t, head=.9); jo.mood('sorriso', .8, t=t)
    for r in (re, su): r.release(t=t, fade=.2); r.lean(x=0, t=t, fade=.2)
    re.at(-.36, 1.62, 82, t=t); su.at(.44, 1.66, 278, t=t); b3.release(t=t); b3.at(1.45, 2.05, 318, t=t); b3.look('sue:head', t=t, head=.9); b3.mood('calmo', 1., t=t)
    re.look('sue:head', t=t, head=1.0); su.look('reed:head', t=t, head=1.0); re.mood('dolce', .9, t=t); su.mood('dolce', .9, t=t)
    re.reach('R', lambda tt: np.stack([.24 + 0 * np.asarray(tt, float), 1.06 + 0 * np.asarray(tt, float), 1.55 + 0 * np.asarray(tt, float)], -1), t=t + .5, dur=300, fade=.6, point=(1, -.1, .2), palm=(0, 0, 1))
    su.reach('L', ('reed:head', (.09, -.03, .05)), t=t + 1.4, dur=300, fade=.6, point=(-.6, .7, 0), palm=(-1, 0, 0))
    sc.cut('free', t=t, eye=(.15, 1.75, 4.9), at=(.07, 1.40, 1.65), eye2=(.12, 1.7, 4.4), fov=42, hide=('doom', 'emerald')); sc.sfx('cuore', t=t + .8, gain=.6); sc.wait(3.3)
    R.dice(7, (0, 'sue', 322, 'cu', D(push=.07, hide=('ben3', 'doom'))), look=False, dopo=.5)
    # ---------------------------------------------------------- everybody
    t = sc.t; M['arrivi'] = t
    for r in (fr,): r.leave(t)
    for r in (re, su): r.release(t=t, fade=.3); r.look('doom:head', t=t + .2); r.turn(verso(*r.pos[[0, 2]]), t=t, fade=.5); r.mood('duro', .9, t=t)
    jo.turn(verso(-1.25, 1.95), t=t, fade=.5); b3.turn(verso(1.45, 2.05), t=t, fade=.5); jo.mood('duro', .8, t=t); jo.look('doom:head', t=t); b3.look('doom:head', t=t); doom.look((0, 1.5, -4), t=t, head=.5); doom.release(t=t)
    for i, G in enumerate((A, B, C_, Dd)):
        for k, r in enumerate(G):
            x, z = FIN[r]; t0 = t + (.1, 1.6, 3.1, 4.6)[i] + .16 * k; r.enter(t0); r.go((x, z), t=t0, speed=3.0, gait='corsetta', yaw=verso(x, z), end='fermo'); r.look('doom:head', t=t0 + .8, head=.8); r.mood(('duro', 'serio')[k % 2], .9, t=t0)
    [sc.sfx('metallo_vibra', t=t + 1.5 * i, gain=.45, seed=i) for i in range(4)]; sc.sfx('vento_alto', t=t, gain=.6, dur=3.0)
    sc.cut('free', t=t, eye=(-1.7, 1.55, 1.4), at=(-6.6, 1.25, 3.1), eye2=(-1.9, 1.55, 1.5), fov=48); sc.wait(1.7)
    sc.cut('free', t=sc.t, eye=(1.9, 1.6, .0), at=(6.4, 1.3, 3.0), eye2=(1.7, 1.6, .2), fov=48); sc.wait(1.6)
    sc.cut('free', t=sc.t, eye=(-1.2, 1.7, -1.6), at=(-4.6, 1.2, -2.6), eye2=(-1.0, 1.7, -1.4), fov=50); sc.wait(1.5)
    sc.cut('free', t=sc.t, eye=(1.2, 1.7, -1.6), at=(4.6, 1.2, -2.6), eye2=(1.0, 1.7, -1.4), fov=50); sc.wait(1.5)
    sc.cut('free', t=sc.t, eye=(.0, 7.2, -10.0), at=(.0, .4, 3.8), eye2=(.0, 6.2, -8.4), fov=50); sc.wait(2.8)
    # ---------------------------------------------------------- the floor goes clear
    t = sc.t; doom.piede('R', (-.12, .48, 7.98), t=t + .1, dur=.55, fade=.25); M['vetro'] = t + .95; doom.look('steve:head', t=t + 1.2, head=.9)
    sc.sfx('tonfo', t=t + .95, gain=1.0, seed=9); sc.sfx('metallo_vibra', t=t + 1.0, gain=.9, seed=2)
    sc.cut('free', t=t, eye=(-2.7, .8, 8.7), at=(.0, .5, 7.9), eye2=(-2.5, .8, 8.6), fov=40, hide=('emerald',)); sc.wait(1.1)
    sc.su(sot); sc.sfx('vento_alto', t=sc.t, gain=1.0, dur=4.)
    sc.cut('free', t=sc.t, eye=(.0, 8.5, -7.0), at=(.0, -6.0, 9.0), eye2=(.0, 9.6, -7.6), fov=54); sc.wait(3.0)
    st_v.look('doom:head', t=sc.t, head=1.0); doom.mood('duro', .9, t=sc.t)
    R.dice(8, (0, 'doom', 196, 'cu', D(push=.05, hide=('steve', 'tony', 'sue', 'reed'))), look=False, dopo=.2)
    t = sc.t; hu.look((4.5, 0, 4.6), t=t, head=1.0); hu.mood('stupore', 1., t=t); h0 = FIN[hu]; hy = verso(*h0); fx_, fz_ = np.sin(np.radians(hy)), np.cos(np.radians(hy))
    hu.piede('R', (h0[0] + .55 * fx_ - .22 * fz_, .62, h0[1] + .55 * fz_ + .22 * fx_), t=t, dur=300, fade=.35)
    sc.cut('free', t=t, eye=(h0[0] - 4.6, .9, h0[1] - 1.1), at=(h0[0], 1.15, h0[1]), eye2=(h0[0] - 4.3, .9, h0[1] - 1.0), fov=44, hide=('tony', 'steve', 'sue', 'reed', 'parker')); sc.wait(1.7)
    M['cade'] = sc.t + .1; sc.sfx('metallo_taglio', t=sc.t + .65, gain=1.0); sc.sfx('metallo_vibra', t=sc.t + .7, gain=1.0, seed=7); sc.sfx('boato', t=sc.t + 1.65, gain=.35, seed=3)
    sc.cut('free', t=sc.t, eye=(-.7, 1.1, 7.4), at=(-2.3, .45, 5.0), eye2=(-.8, 1.05, 7.2), fov=42, hide=('doom', 'emerald', 'ben3')); sc.wait(1.45)
    sc.cut('free', t=sc.t, eye=(-3.0, 4.5, 3.0), at=(-30, -60, 92), eye2=(-3.0, 3.2, 3.6), fov=34, under=True); sc.wait(1.7)
    # he moves on the world without waking it
    t = sc.t; M['orme'] = t + .2; doom.release(t=t); doom.look((0, 0, 3.0), t=t, head=.4); doom.go(*[(x, z) for x, z in PASSI[:6]], t=t + .2, speed=.95, yaw=180, end='solenne')
    sc.cut('free', t=t, eye=(-4.8, 3.3, 7.0), at=(.0, .7, 5.7), eye2=(-4.4, 3.0, 6.8), fov=52); sc.wait(2.9)
    # ---------------------------------------------------------- his footsteps
    ton.look('doom:head', t=sc.t - .2, head=1.0); ton.mood('sforzo', 1., t=sc.t - .2); ton.turn(verso(*FIN[ton], .0, 4.5), t=sc.t - .3, fade=.3)
    R.dice(9, (0, 'tony', verso(*FIN[ton], .0, 4.5) + 8, 'cu', D(push=.07)), look=False, dopo=.15)
    t = sc.t; doom.go((.0, 7.3), t=t + .7, speed=1.0, back=True, yaw=180, end='solenne'); doom.reach('R', (-.05, 1.5, 5.6), t=t + .2, dur=1.6, fade=.3, point=(0, .3, -1), palm=(0, 0, -1)); doom.mood('paura', .5, t=t + 1.4)
    for k, r in enumerate((st_v, par, ye)):
        x0, z0 = FIN[r]; r.go(PASSI[6], PASSI[5 - (k > 1)], (PASSI[4][0] + (.0, .55, -.6)[k], PASSI[4][1] + (.9, .0, -.1)[k]), t=t + .15 + .45 * k, speed=2.7, gait='corsetta', yaw=verso(.0, 4.3), end='fermo'); r.mood('sforzo', 1., t=t); r.look('doom:head', t=t, head=1.0); r.hands('presa', 'presa', t=t)
    for k, r in enumerate((st_v, par, ye)): r.reach('R', 'doom:chest', t=t + 1.5 + .3 * k, dur=.6, fade=.15, point=(0, 0, 1), palm=(1, 0, 0))
    [sc.sfx('tonfo', t=t + .3 + .24 * i, gain=.45, seed=i) for i in range(9)]; [sc.sfx('corpo', t=t + 1.65 + .3 * k, gain=.8, seed=k) for k in range(3)]
    sc.cut('free', t=t, eye=(-3.9, 1.0, 4.4), at=(.0, .85, 4.7), eye2=(-3.5, 1.0, 4.9), fov=54, hide=('ben3', 'johnny', 'reed', 'sue', 'sam', 'bucky', 'storm', 'namor', 'mbaku', 'shuri')); sc.wait(2.9)
    # one blow: half the mask
    t = sc.t
    for k, r in enumerate((st_v, par, ye)): r.release(t=t, fade=.3); r.go(((-1.5, 1.6, -2.3)[k], (4.7, 5.0, 4.3)[k]), t=t + .05, speed=2.4, back=True, yaw=verso((-1.5, 1.6, -2.3)[k], (4.7, 5.0, 4.3)[k], 0, 7.2), end='fermo')
    doom.release(t=t); ton.at(.0, 5.3, 0, t=t); ton.go((.0, 6.45), t=t + .05, speed=2.2, yaw=0, end='fermo'); ton.hands(None, 'presa', t=t); ton.reach('R', (.07, 1.82, 7.14), t=t + .72, dur=.3, fade=.16, point=(0, .1, 1), palm=(1, 0, 0)); ton.release(t=t + 1.1, fade=.4)
    M['colpo'] = t + .88; doom.lean(x=-16, t=t + .9, fade=.1); doom.leave(M['colpo'] + .04); d2.enter(M['colpo'] + .04); d2.at(.0, 7.3, 180, t=M['colpo'] + .04, do='solenne'); d2.lean(x=-14, t=M['colpo'] + .04, fade=.01); d2.lean(x=4, t=M['colpo'] + .7, fade=.8); d2.look('tony:head', t=M['colpo'] + .9, head=.9)
    sc.sfx('corpo', t=t + .88, gain=1.0); sc.sfx('metallo_taglio', t=t + .9, gain=1.0, seed=3); sc.sfx('metallo_vibra', t=t + 1.35, gain=.5, seed=8)
    sc.cut('free', t=t, eye=(-3.0, 1.65, 6.3), at=(.0, 1.5, 6.85), eye2=(-2.7, 1.62, 6.4), fov=38, hide=('emerald',)); sc.wait(2.1)
    ton.look('doom2:head', t=sc.t, head=1.0); ton.mood('stupore', 1., t=sc.t)
    sc.cut('cu', 'doom2', az=202, t=sc.t, push=.12, fov=27, hide=('tony', 'steve', 'parker', 'yelena')); d2.mood('triste', .9, t=sc.t + .4); sc.sfx('cuore', t=sc.t + .5, gain=.9); sc.sfx('cuore', t=sc.t + 1.5, gain=.9); sc.wait(2.4)
    # ---------------------------------------------------------- three questions
    M['domande'] = sc.t
    def parla(k, who, az, dopo=.35, fov=30, **kw):
        a = sc.say(f'906.{k}', gest=0, look=False)
        if who == 'doom2': sc.lines[-1]['also'] = ('doom2',)
        sc.cut('cu', who, t=a['t0'] - .06, az=az, fov=fov, **kw); sc.t = a['t1'] + dopo
    TV = ('steve', 'parker', 'yelena', 'emerald'); ton.mood('duro', .8, t=sc.t)
    parla(10, 'tony', 12, push=.05, hide=('doom2',) + TV)
    d2.mood('triste', 1., t=sc.t); parla(11, 'doom2', 198, push=.07, hide=('tony',) + TV, dopo=.3)
    ton.mood('duro', 1., t=sc.t); parla(12, 'tony', 348, push=.04, hide=('doom2',) + TV)
    parla(13, 'doom2', 204, push=.08, fov=28, hide=('tony',) + TV)
    ton.mood('dubbio', 1., t=sc.t); parla(14, 'tony', 6, push=.09, fov=28, hide=('doom2',) + TV)
    d2.mood('calmo', 1., t=sc.t); parla(15, 'doom2', 192, push=.10, fov=26, hide=('tony',) + TV, dopo=.8)
    ton.mood('triste', 1., t=sc.t - .8); sc.cut('cu', 'tony', az=20, t=sc.t, push=.08, fov=27, hide=('doom2',) + TV); sc.wait(1.6)
    # ---------------------------------------------------------- as children fall asleep
    t = sc.t; M['mano'] = t + .6
    d2.reach('R', (-.34, 1.55, 6.9), t=t, dur=1.9, fade=.5, point=(0, .4, -1), palm=(0, 0, -1)); d2.hands(None, 'presa', t=t + .7)
    sc.cut('free', t=t, eye=(-1.6, 1.65, 5.4), at=(-.3, 1.55, 7.0), eye2=(-1.45, 1.62, 5.6), fov=34, hide=('tony',)); sc.sfx('cuore', t=t + .8, gain=.7); sc.wait(1.9)
    t = sc.t; ORD = [ton, st_v, par, ye, su, jo, b3, sh, sam, na, sto, buc, fil, shu, hu, wan, nam, log, mb]
    for k, r in enumerate(ORD):
        ti = t + .1 + .26 * k; r.release(t=ti, fade=.5); r.mood('calmo', 1., t=ti); r.lean(x=10, t=ti, fade=.8); r.look((r.pos[0], 0, r.pos[2] + .5), t=ti, head=.5); r.blink(t=ti + .2, dur=300); r.do('inginocchia', t=ti + .35, sp=.7, fade=.6); r.do('a_terra', t=ti + 1.9, fade=1.1); r.lean(x=0, t=ti + 1.9, fade=.9)
        if k % 3 == 0: sc.sfx('tonfo', t=ti + 1.7, gain=.22, seed=k)
    sc.cut('free', t=t, eye=(1.4, 1.5, 9.6), at=(-.4, .9, 2.4), eye2=(1.8, 1.5, 9.4), fov=54, hide=('emerald',)); sc.wait(3.6)
    sc.cut('free', t=sc.t, eye=(.0, 6.0, -5.5), at=(.0, .0, 3.6), eye2=(.0, 7.4, -6.8), fov=52); d2.release(t=sc.t + .5, fade=.8); d2.turn(0, t=sc.t + 1.2, fade=1.2); d2.look((.0, .9, 9.0), t=sc.t + 1.2, head=.6); sc.wait(3.6)
    # ---------------------------------------------------------- a squeak of chalk
    t = sc.t; M['lavagna'] = t
    re.release(t=t, fade=.01); re.at(-.5, -6.95, 180, t=t, do='fermo'); re.lean(x=0, t=t, fade=.01); re.mood('serio', .8, t=t); re.look((-.5, 1.6, -7.6), t=t, head=.5)
    scrive = lambda a, b: [re.reach('R', (-.85 + .085 * i + .03 * (i % 2), 1.68 - .025 * (i % 3), -7.48), t=a + .3 * i, dur=.45, fade=.18, point=(0, .2, -1), palm=(0, -1, 0)) for i in range(int((b - a) / .3))]
    scrive(t + .2, t + 3.0); [sc.sfx('gessetto', t=t + .4 + .55 * i, gain=.55, seed=i) for i in range(5)]
    sc.cut('free', t=t, eye=(.9, 2.0, 9.4), at=(-.2, 1.4, -7.0), eye2=(.6, 1.9, 7.6), fov=30, hide=('doom2', 'emerald')); sc.wait(3.0)
    t = sc.t; re.turn(38, t=t, fade=.9); re.look('doom2:head', t=t + .3, head=1.0); re.release(t=t + .2, fade=.6); re.mood('calmo', 1., t=t)
    a = sc.say('906.16', gest=0, look=False); sc.cut('cu', 'reed', t=t, az=30, fov=30, push=.06); sc.t = a['t1'] + .2
    t = sc.t; sc.cut('free', t=t, eye=(1.3, 1.8, 9.2), at=(-.05, 1.55, 7.0), eye2=(1.2, 1.78, 8.9), fov=32, hide=('emerald',)); d2.look((1.6, 1.4, 4.0), t=t + 1.5, head=.8); d2.turn(180, t=t + 1.9, fade=1.4); d2.look('reed:head', t=t + 2.4, head=.8); d2.mood('stupore', .5, t=t + 2.4); sc.wait(3.6)
    parla(17, 'doom2', 200, push=.06, fov=28, hide=TV + ('tony',), dopo=.3)
    re.mood('dolce', .6, t=sc.t + .8); parla(18, 'reed', 32, push=.07, dopo=.9)
    t = sc.t; re.turn(180, t=t + 1.2, fade=1.0); re.look((-.5, 1.6, -7.6), t=t + 1.4, head=.5); scrive(t + 2.3, t + 4.2); [sc.sfx('gessetto', t=t + 2.5 + .6 * i, gain=.5, seed=7 + i) for i in range(3)]
    sc.cut('free', t=t, eye=(1.9, 2.5, 10.6), at=(-.3, .9, -4.0), eye2=(2.6, 3.7, 12.2), fov=44); sc.wait(4.4)
    return R.fine(.4, 1.8)
