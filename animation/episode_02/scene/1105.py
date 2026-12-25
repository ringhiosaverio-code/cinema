"""1105 — l'ultima storia. Una sedia; un uomo che non ha piu' mondi da dare; il Bianco che si china; e all'alba la sedia e' vuota"""
from ink.regista import *; from ink.ep2i import *; from ink.ep2g import Terrazza, Alba, _calotta

def scene():
    st = Terrazza(); al = Alba(); lu = Luce()
    R = Regia(1105, st, 'aperto', ['vento .06'], 'ultima_storia', dentro=.7, side=1, far=4.0); sc, M = R.sc, R.M; sc.saldo = 1; D = dict; R.fov_ = dict(cu=30, mcu=38, ms=46); V = np.array
    ultimo_giorno(sc, st, luce=.7); st.sty = dict(st.sty, fogmax=.04) # or the night swallows the White
    T = lambda k: M.get(k, 1e9)
    for k in ('storia', 'fermo', 'chino', 'sbaglio', 'vuoto'): M[k] = 1e9
    doom, em = R.cast('doom.nudo .0 0 0 fermo +no =doom; emerald 2.3 -.9 300 fermo +no - =em')
    doom.mood('stanco', .6, t=-1); doom.look((.72, .5, -.1), t=-1, head=.9)
    H = .50
    SEDIA = join([box(.48, .05, .46, (0, H - .05, 0))] + [box(.045, H - .05, .045, (a * .21, 0, b * .20)) for a in (-1, 1) for b in (-1, 1)] + [box(.045, .60, .045, (a * .21, H, -.20)) for a in (-1, 1)] + [box(.46, .09, .03, (0, y, -.20)) for y in (H + .25, H + .45)])
    LEGNO = mat('wood', '#7a5438', '#523622', p=(.12, 0, .9, .004), rim=.4)
    DOVE = V([.78, 0, -.10]) # where he puts it down
    sc.draw(lambda C: C.sc.stage in (st, al) and C.pg.draw(SEDIA, LEGNO, xf=X4(tuple(DOVE if C.t < T('siede') else (0, 0, -.04)), -14 if C.t < T('siede') else 0)))
    M['siede'] = 1e9
    # ---------------------------------------------------------- the White, one step away
    def bianco_k(t): return .50 + .10 * float(st_(min(t, T('fermo')) / 9.0))
    def bianco(C, k, w, top, key): # here the White is a wall of light, not a grey sky
        if k <= .002: return
        q_ = int(round(float(np.clip(k, 0, 1)) * 90)); th = max(.01, q_ / 90. * top)
        C.pg.draw(once(f'orlo5_{key}_{q_}', lambda: _calotta(w, th * 1.06, R_=878.)), mat('light', '#b8c4f0', glow=.45, line=0, two=1), xf=X4(C.pg.eye, 0)); C.pg.draw(once(f'calotta5_{key}_{q_}', lambda: _calotta(w, th)), mat('light', '#ffffff', glow=.92, line=0, two=1), xf=X4(C.pg.eye, 0))
    def il_bianco(C):
        if C.sc.stage is not st or C.t >= T('vuoto'): return
        bianco(C, bianco_k(C.tt), (0., .02, 1.), 1.25, 'u')
        k = float(st_((C.t - T('chino')) / 5.0))
        if k > 0: bianco(C, .16 + .22 * k, (0., 1.05 - .55 * k, .45 + .25 * k), 1.25, 'c')
        tt = min(C.tt, T('fermo')); q = np.random.default_rng(3); P_ = np.c_[q.uniform(-7, 7, 90), np.mod(q.uniform(0, 5, 90) + .25 * tt, 5), q.uniform(3.5, 7.5, 90)]
        P_[:, 2] -= .12 * np.mod(tt + q.uniform(0, 9, 90), 9); FX.cards(C, P_, .035, .035, FX.GLOW('#ffffff', '#cfd8ff', .85, .5), seed=np.arange(90))
    sc.draw(il_bianco)
    def parla(k, who, az, dopo=.5, fov=30, kind='cu', **kw):
        a = sc.say(f'1105.{k}', gest=0, look=False); sc.cut(kind, who, t=a['t0'] - .1, az=az, fov=fov, **kw); sc.t = a['t1'] + dopo; return a
    # ---------------------------------------------------------- the chair
    em.leave(0)
    sc.sfx('vento_alto', t=.2, gain=.4, d=6.)
    sc.cut('free', t=0, eye=(-2.6, 2.2, -4.4), at=(.1, 1.1, 1.4), eye2=(-2.2, 2.0, -3.7), fov=56); sc.wait(3.4)
    sc.cut('free', t=sc.t, eye=(-1.1, 1.6, 3.3), at=(.35, 1.12, -.05), eye2=(-.95, 1.55, 2.9), fov=44); sc.wait(2.2)
    t = sc.t; M['siede'] = t + .05; doom.do('seduto', t=t + .6, fade=.55); doom.at(0, 0, 0, t=t + .6, y=H - sedile(doom.b) + .02, do='seduto') if False else None
    doom.look((0, 1.2, 4.0), t=t + 1.0, head=.8)
    sc.t = t
    doom.lift.append((t + .6, t + 900, H - sedile(doom.b))) if False else None
    doom.do('fermo', t=t, fade=.2); doom.at(0, -.06, 0, t=t + .05, do='seduto', y=H - sedile(doom.b) + .01)
    for S_, q in (('R', -1), ('L', 1)): doom.reach(S_, (q * -.13 if False else (.13 if S_ == 'L' else -.13), H + .14, .20), t=t + .1, dur=900, fade=.5, point=(0, -.2, 1), palm=(0, -1, 0))
    sc.sfx('legno_geme', t=t + .2, gain=.6); sc.cut('free', t=t, eye=(2.4, 1.35, 1.9), at=(0, .82, -.02), eye2=(2.1, 1.3, 1.7), fov=40); sc.wait(2.6)
    doom.mood('calmo', .8, t=sc.t); doom.look((0, 1.35, 5.0), t=sc.t, head=1.0)
    parla(1, 'doom', 22, push=.07)
    t = sc.t; M['fermo'] = t - .4; M['storia'] = t; sc.sfx('tonfo', t=t, gain=.25)
    sc.cut('free', t=t, eye=(-1.5, 1.9, -3.0), at=(0, 1.2, 2.0), eye2=(-1.45, 1.88, -2.9), fov=50); sc.wait(2.2)
    # ---------------------------------------------------------- the house by the wood
    ORO_T = V([[.42, .24, .12, 1.]])
    ma = sagome(['sue'], [[-.55, 0, .2]], [70]); fi = sagome(['luka'], [[.45, 0, .35]], [285]); uo = sagome(['doom.nudo'], [[.0, 0, -.1]], [20])
    for f in (ma, fi, uo): f.tint = ORO_T; f.mt = [mat('flat', '#ffffff', line=.8, rim=.9), mat('flat', '#ffffff', line=.5, rim=.8)]
    FILO_ORO = mat('light', '#c87818', glow=.2, line=0); ROSSO = mat('light', '#ff3020', glow=.9, line=0)
    CASA = join([rope([(-1.1, 0, -2.2), (-1.1, 1.5, -2.2), (0, 2.35, -2.2), (1.1, 1.5, -2.2), (1.1, 0, -2.2)], .012, 5), rope([(-.25, 0, -2.2), (-.25, .95, -2.2), (.25, .95, -2.2), (.25, 0, -2.2)], .01, 4), rope([(.5, .75, -2.2), (.85, .75, -2.2), (.85, 1.1, -2.2), (.5, 1.1, -2.2), (.5, .75, -2.2)], .009, 4)])
    BOSCO = join([rope([(x, 0, z), (x, .5, z)], .014, 4) for x, z in ((-2.6, -2.9), (-2.0, -3.4), (2.1, -3.0), (2.8, -3.6))] + [rope([(x - .42, .5, z), (x, 1.9, z), (x + .42, .5, z), (x - .42, .5, z)], .011, 4) for x, z in ((-2.6, -2.9), (-2.0, -3.4), (2.1, -3.0), (2.8, -3.6))])
    TAV = join([box(1.3, .05, .65, (0, .86, .45))] + [box(.05, .86, .05, (a * .6, 0, .45 + b * .27)) for a in (-1, 1) for b in (-1, 1)])
    AMPOLLE = join([turned([(0, 0), (.055, 0), (.07, .07), (.022, .14), (.02, .19), (0, .19)], (x, .91, .45), 14) for x in (-.45, -.28)])
    def ricordo(C):
        if C.sc.stage is not lu: return
        if C.t < T('lab'):
            ma.draw(C, near=60.); fi.draw(C, near=60.); C.pg.draw(CASA, FILO_ORO); C.pg.draw(BOSCO, FILO_ORO)
            C.pg.draw(once('dentini', lambda: join([box(.022, .03, .015, (.34 - .035 * i, .02, .72)) for i in range(5)])), mat('light', '#ffffff', glow=.5, line=0))
        else:
            uo.draw(C, near=60.); C.pg.draw(TAV, FILO_ORO); C.pg.draw(AMPOLLE, mat('light', '#ffd870', glow=.25, line=0))
            C.pg.draw(once('spia', lambda: join([box(.20, .09, .14, (.36, .91, .45))])), mat('flat', '#3a3238', '#241e24', rim=.6))
            on = np.sin(C.tt * 4.2) > -.55; C.pg.draw(once('bulbo', lambda: cyl(.028, .035, (.36, 1.0, .45), 12)), ROSSO if on else mat('flat', '#601810', '#401008'))
            if on: FX.cards(C, V([[.36, 1.04, .45]]), .42, .42, FX.GLOW('#ffffff', '#ff2010', .7, .6))
    sc.draw(ricordo); M['lab'] = 1e9
    sc.su(lu)
    a = sc.say('1105.2', gest=0, look=False); t = a['t0'] - .1; doom.leave(t); sc.sfx('canticchia', t=t + .9, gain=.6, seed=1)
    sc.cut('free', t=t, eye=(.1, 1.35, 4.4), at=(0, 1.1, -.4), eye2=(.0, 1.3, 3.7), fov=44); sc.t = a['t1'] - 2.3; sc.cut('free', t=sc.t, eye=(1.35, .95, 2.0), at=(.15, .7, .3), eye2=(1.2, .9, 1.8), fov=40); sc.t = a['t1'] + .4
    a = sc.say('1105.3', gest=0, look=False); t = a['t0'] - .1; M['lab'] = t; sc.sfx('clic', t=t + 1.2, gain=.7); sc.sfx('ronzio', t=t + .2, gain=.25, d=5.)
    mid = (a['t0'] + a['t1']) / 2; sc.cut('free', t=t, eye=(-.9, 1.55, 3.0), at=(.1, 1.1, .2), eye2=(-.7, 1.5, 2.6), fov=44); sc.cut('free', t=mid + .6, eye=(1.15, 1.35, 1.6), at=(.34, 1.02, .45), eye2=(.9, 1.22, 1.3), fov=34); sc.t = a['t1'] + .7
    # ---------------------------------------------------------- she stands beside him
    sc.su(st); t = sc.t; doom.enter(t); em.enter(t); em.at(2.1, -.75, 300, t=t); em.go((.66, -.14), t=t + .1, speed=.75, yaw=340, end='fermo'); em.mood('triste', .8, t=t); em.look('doom:head', t=t, head=1.0); doom.look((1.6, 1.4, -.4), t=t + .7, head=.8)
    sc.sfx('fruscio', t=t + .4, gain=.5, seed=2); sc.cut('free', t=t, eye=(-1.7, 1.55, 2.2), at=(.4, 1.0, -.2), eye2=(-1.55, 1.5, 2.0), fov=44); sc.wait(2.4)
    doom.look('em:head', t=sc.t, head=1.0); em.mood('dolce', .9, t=sc.t); parla(4, 'em', 318, push=.07); doom.mood('triste', .7, t=sc.t)
    doom.look((0, .9, 4.0), t=sc.t + .3, head=.9); em.look((0, 1.6, 5.0), t=sc.t + .8, head=.9)
    a = sc.say('1105.5', gest=0, look=False); t = a['t0'] - .1; sc.cut('cu', 'doom', t=t, az=34, fov=30, push=.10, hide=('em',))
    mid = a['t0'] + (a['t1'] - a['t0']) * .48; M['chino'] = mid; doom.mood('dolore', .5, t=mid); doom.blink(mid + .3, .6)
    sc.cut('free', t=mid, eye=(-1.9, 1.35, -3.3), at=(.1, 1.7, 2.0), eye2=(-1.7, 1.2, -2.9), at2=(.1, 2.1, 2.0), fov=54); sc.cut('cu', 'doom', t=a['t1'] - 2.2, az=14, fov=28, push=.08, hide=('em',)); sc.t = a['t1'] + .6
    # ---------------------------------------------------------- the eleventh minute
    t = sc.t; sc.sfx('mano_pietra', t=t + .2, gain=.4); sc.cut('free', t=t, eye=(2.6, 1.0, -2.6), at=(-.1, 1.5, 1.4), eye2=(2.4, .95, -2.4), fov=50); sc.wait(2.4)
    doom.mood('stanco', 1., t=sc.t); doom.look((0, 1.25, 2.0), t=sc.t, head=.9); M['sbaglio'] = sc.t; sc.wait(.8); a = parla(6, 'doom', 4, dopo=.6, fov=28, push=.12, hide=('em',))
    t = sc.t; doom.mood('calmo', 1., t=t); doom.blink(t + .5, 1.6); sc.cut('cu', 'doom', t=t, az=4, fov=34, push=-.02, hide=('em',)); sc.wait(2.6)
    t = sc.t; M['vuoto'] = t + 1.6; sc.sfx('boato', t=t + .1, gain=.35, seed=9)
    def lampo(C):
        u = C.t - T('vuoto')
        if -1.6 < u < 1.8 and C.sc.stage in (st, al): k = float(st_((u + 1.6) / 1.6)) * (1 - float(st_(u / 1.8))); FX.cards(C, (C.pg.eye + C.pg.Rc[2] * 1.2)[None], 4.5, 3.0, FX.GLOW('#ffffff', '#f4f6ff', min(1., 1.05 * k), .25))
    sc.draw(lampo)
    sc.cut('free', t=t, eye=(-1.9, 1.7, 3.4), at=(.15, 1.0, -.1), eye2=(-2.0, 1.75, 3.6), fov=44); sc.wait(1.6)
    # ---------------------------------------------------------- empty
    sc.su(al); t = sc.t; doom.leave(t); em.leave(t); sc.sfx('vento_alto', t=t, gain=.3, d=7.)
    sc.cut('free', t=t, eye=(-1.9, 1.7, 3.4), at=(.15, 1.0, -.1), eye2=(-2.0, 1.75, 3.6), fov=44); sc.wait(3.0)
    sc.cut('free', t=sc.t, eye=(1.5, 1.05, 1.5), at=(0, .6, -.05), eye2=(1.35, 1.0, 1.35), fov=36); sc.wait(2.6)
    sc.cut('free', t=sc.t, eye=(-3.4, 2.4, 4.6), at=(.6, 1.9, -2.0), eye2=(-4.2, 3.2, 5.6), at2=(1.0, 3.6, -5.0), fov=56); sc.wait(3.8)
    return R.fine(.4, 1.8)
