"""1001 — la telefonata. Una stanza, due candele, una lavagna. L'unico duello fra i due: ognuno finisce la mossa dell'altro"""
from ink.regista import *; from ink.ep2i import *

def scene():
    st = Studio(); R = Regia(1001, st, 'stanza', ['vento .04'], 'undici_minuti', dentro=.5, side=1, far=2.6); sc, M = R.sc, R.M; sc.saldo = 1; D = dict; R.fov_ = dict(cu=30, mcu=38, ms=46)
    T = lambda k: M.get(k, 1e9)
    for k in ('telefono', 'duello', 'fermo', 'bimbo', 'raggio', 'cancella', 'crollo', 'segno', 'cadono', 'coperta'): M[k] = 1e9
    reed, doom, kr, d2 = R.cast('reed -.95 -2.4 62 fermo +no; doom .95 -2.4 298 solenne +no; kristoff 13.9 0 270 seduto +no; doom 13.1 .25 100 fermo +no - =doom_b')
    d2.leave(0)
    reed.look('doom:head', t=-1, head=.9); doom.look('reed:head', t=-1, head=.7); reed.mood('serio', .8, t=-1); doom.mood('duro', .5, t=-1)
    kr.at(13.9, 0, 270, t=0, do='seduto', y=.48 - sedile(kr.b)); kr.look((12.0, .9, 0), t=-1, head=.3)
    lav, tel, righe = lavagna_pezzi(); Z = -3.82
    def lavagna(C):
        X = X4((0, 0, Z)); C.pg.draw(lav, mat('flat', '#22362e', '#14221e', rim=0), xf=X); C.pg.draw(tel, mat('wood', '#6a4630', '#482e1e', p=(.12, 0, .9, .004), rim=.3), xf=X)
        for i, r in enumerate(righe):
            if i == 3 and C.t > T('cancella'): continue
            C.pg.draw(r, mat('light', '#e8ece4', glow=.34, line=0), xf=X)
        if 0 <= C.t - T('cancella') < 1.2: FX.dust(C, T('cancella'), (-1.0, 1.85, -3.6), size=.35, n=10, spread=.9, dur=1.2, seed=3, col='#e8ece4', a=.7)
    sc.draw(lavagna)
    gesso = box(.022, .09, .022, (0, -.045, 0))
    def in_mano(C):
        for n, fino in (('reed', T('duello')),):
            if C.on(n) and C.t < fino: p = np.asarray(C.hand(n, 'R'), float)[:3, 3]; C.pg.draw(gesso, mat('flat', '#f4f4ec', '#c8c8c0'), xf=X4(p + [0, .01, 0], 20, RZ(35)))
    sc.draw(in_mano)
    # ---------------------------------------------------------- the duel
    MANO = lambda C, n, S='R': np.asarray(C.hand(n, S), float)[:3, 3]
    VERDE = ('#d8ffd8', '#1fae58')
    def raggio(C):
        u = C.t - T('raggio')
        if not 0 <= u < .75 or not C.on('doom'): return
        a = MANO(C, 'doom'); b = np.array([-1.0, 1.55, -3.4]); k = float(st_(u / .22)); q = np.linspace(0, k, 22)[:, None]; P_ = a + (b - a) * q + np.c_[0 * q, .05 * np.sin(q * 26 - u * 40) * (q > 0), .05 * np.cos(q * 19 - u * 33)]
        C.pg.draw(rope(list(P_), .022 * (1 - max(0, u - .45) / .3) + .003, 8), mat('light', '#8effb0', glow=.9, line=0)); FX.cards(C, P_[::2], .22, .22, FX.GLOW(*VERDE, .5, .6))
        if u > .22: FX.cards(C, b[None], 1.0, 1.0, FX.GLOW('#ffffff', '#40ff80', .7 * max(0, 1 - (u - .22) / .5), .9)); FX.dust(C, T('raggio') + .22, b, size=.3, n=9, spread=1.0, dur=1.0, seed=5, col='#b8c8b8', a=.6)
    sc.draw(raggio)
    # the floor that the row on the board was holding up
    BUCO = np.array([.95, .0, -2.4]); q_ = np.random.default_rng(4)
    ASSI = [(q_.uniform(-.55, .55), q_.uniform(-.5, .5), q_.uniform(0, 180), q_.uniform(.25, .55), q_.uniform(-25, 25)) for _ in range(16)]
    asse = box(1., .05, .13, (0, -.025, 0))
    def crollo(C):
        u = C.t - T('crollo')
        if u < 0: return
        risale = float(st_((C.t - T('segno')) / .8))
        k = float(st_(u / .3)) * (1 - risale)
        if k > .01:
            C.pg.draw(once('buco', lambda: cyl(.78, .004, (0, 0, 0), 28)), mat('flat', '#05040a', '#020104', line=0, rim=0), xf=X4(BUCO + [0, .012, 0], 0, s=max(.05, k)))
            C.pg.draw(once('bordo', lambda: rope([(.80 * np.cos(a) * (1 + .12 * np.sin(5 * a)), .02, .80 * np.sin(a) * (1 + .12 * np.sin(5 * a))) for a in np.linspace(0, 2 * np.pi, 41)], .02, 6)), mat('light', '#8effb0' if False else '#e8ece4', glow=.5, line=0), xf=X4(BUCO, 0, s=max(.05, k)))
        for i, (x, z, a, L, tilt) in enumerate(ASSI):
            fall = max(0., u - .03 * i); y = -2.5 * fall * fall * (1 - risale)
            if y > -2.2: C.pg.draw(asse, mat('wood', '#6a4c38', '#4a3426', p=(.16, 0, .9, .004)), xf=X4(BUCO + [x, y + .03, z], a, RZ(tilt * min(1, fall * 3) * (1 - risale))) @ np.diag([L, 1, 1, 1.]))
        FX.dust(C, T('crollo') + .05, BUCO + [0, .1, 0], size=.28, n=8, spread=1.6, dur=1.0, seed=6, col='#8a7a6a', a=.4)
    sc.draw(crollo)
    # a sign written on the air, and the arm that stays in the wall
    SEGNO = [(.52, 1.55, -2.05), (.30, 1.80, -2.05), (.12, 1.50, -2.05), (.36, 1.42, -2.05), (.44, 1.72, -2.05), (.06, 1.70, -2.05)]
    def segno(C):
        u = C.t - T('segno')
        if not 0 <= u < 1.3: return
        n = len(SEGNO) - 1; k = min(n - 1e-3, u / .14); i = int(k); P_ = SEGNO[:i + 1] + [tuple(np.array(SEGNO[i]) + (np.array(SEGNO[i + 1]) - SEGNO[i]) * (k - i))]
        if len(P_) > 1: C.pg.draw(rope(P_, .014, 6), mat('light', '#8effb0', glow=1.0, line=0)); FX.cards(C, np.array(P_, float), .24, .24, FX.GLOW(*VERDE, .3, .6))
    sc.draw(segno)
    MURO = np.array([-2.55, 1.45, -3.93])
    def braccio(C):
        u = C.t - T('segno') - .75
        if u < 0 or C.t > T('cadono') or not C.on('reed'): return
        a = MANO(C, 'reed'); k = float(st_(u / .3)); q = np.linspace(0, k, 16)[:, None]; P_ = a + (MURO - a) * q + np.c_[0 * q, -.10 * np.sin(np.pi * q / max(k, 1e-3)), 0 * q]
        C.pg.draw(rope(list(P_), .045, 10), mat('flat', '#2e3f6a', '#1a2440', rim=.8))
        if k > .95: C.pg.draw(once('stretta', lambda: join([rope([(MURO[0] + r * np.cos(a_), MURO[1] + r * np.sin(a_), -3.93) for a_ in np.linspace(0, 2 * np.pi, 33)], .016, 6) for r in (.10, .17)])), mat('light', '#8effb0', glow=.8, line=0))
    sc.draw(braccio)
    # everything stops: the chalk hangs in the air, then drops
    qg = np.random.default_rng(9); NG = 60
    PEZZI = np.c_[qg.uniform(-1.9, 1.9, NG), qg.uniform(.6, 2.5, NG), qg.uniform(-3.4, -1.2, NG)]; ANG = qg.uniform(0, 360, NG); ANG2 = qg.uniform(0, 180, NG); LEN = qg.uniform(.35, 1.0, NG)
    def gessi(C):
        u = C.t - T('fermo')
        if u < -.35: return
        vola = float(st_((C.t - T('fermo') + .35) / .35)); d = max(0., C.t - T('cadono'))
        for i in range(NG):
            p = PEZZI[i] * vola + np.array([-.3, 1.7, -3.5]) * (1 - vola); y = max(.02, p[1] - 4.9 * d * d); z = p[2]
            C.pg.draw(gesso, mat('flat', '#f4f4ec', '#c8c8c0'), xf=X4((p[0], y, z), ANG[i], RZ(ANG2[i] if y > .03 else 90)) @ np.diag([1, LEN[i], 1, 1.]))
    sc.draw(gessi)
    # the blanket, in the memory
    def coperta(C):
        k = float(st_((C.t - T('coperta')) / 1.6)); x0 = 13.30; x1 = x0 + .12 + .56 * k
        C.pg.draw(once('cop_k%d' % int(k * 40), lambda: join([box(x1 - x0, .075, .70, ((x0 + x1) / 2, .50, 0)), box(.10, .10, .72, (x1, .50, 0))])), mat('flat', '#8a3a34', '#5a221e', rim=.4))
    sc.draw(coperta)

    doom.ride = lambda tt: np.stack([0 * np.asarray(tt, float), -.62 * st_((np.asarray(tt, float) - T('crollo')) / .3) * (1 - st_((np.asarray(tt, float) - T('segno') - .75) / .7)), 0 * np.asarray(tt, float)], -1)
    def parla(k, who, az, dopo=.4, fov=30, kind='cu', **kw):
        a = sc.say(f'1001.{k}', gest=0, look=False); sc.cut(kind, who, t=a['t0'] - .08, az=az, fov=fov, **kw); sc.t = a['t1'] + dopo
    # ---------------------------------------------------------- two men at a blackboard
    sc.cut('free', t=0, eye=(.2, 1.55, 2.9), at=(0, 1.45, -2.8), eye2=(.15, 1.55, 2.2), fov=46); sc.sfx('gessetto', t=.5, gain=.5); sc.wait(2.2)
    parla(1, 'reed', 58, push=.05, kind='mcu', fov=34)
    parla(2, 'doom', 312, push=.05)
    reed.mood('duro', .7, t=sc.t); parla(3, 'reed', 44, push=.05, fov=28)
    parla(4, 'doom', 305, dopo=.55, push=.06, fov=28)
    reed.mood('triste', .8, t=sc.t + .2); reed.look((-.5, .2, -1.0), t=sc.t + .2, head=.7); parla(5, 'reed', 52, dopo=.6, push=.08)
    reed.look('doom:head', t=sc.t + .4, head=.8); doom.look((.3, 1.3, -1.0), t=sc.t + .3, head=.5); doom.mood('triste', .6, t=sc.t + .3)
    sc.cut('cu', 'doom', t=sc.t, az=292, fov=27, push=.10); sc.sfx('cuore', t=sc.t + .7, gain=.6); sc.wait(2.1)
    # ---------------------------------------------------------- "one night I called you"
    M['telefono'] = sc.t; reed.mood('serio', 1., t=sc.t); parla(6, 'reed', 40, dopo=.2, push=.06, kind='mcu', fov=34)
    t = sc.t; st.vento = lambda tt, a=t: float(np.clip((tt - a) / .25, 0, 1) * np.clip((a + 1.6 - tt) / .4, 0, 1)); doom.look('reed:head', t=t + .5, head=1.0); doom.mood('duro', 1., t=t + .5)
    sc.cut('free', t=t, eye=(-1.0, 1.6, -1.1), at=(-2.15, 1.40, -2.9), eye2=(-1.25, 1.56, -1.5), fov=30, hide=('reed',)); sc.sfx('vento_alto', t=t, gain=.6, dur=1.6); sc.wait(1.3)
    # ---------------------------------------------------------- the only fight
    t = sc.t; M['duello'] = t; st.fiamme = lambda tt: 1.
    doom.release(t=t); doom.reach('R', (.20, 1.55, -2.55), t=t + .05, dur=.95, fade=.14, point=(-1, .1, -.3), palm=(0, -1, 0)); doom.lean(x=10, t=t + .05, fade=.15); M['raggio'] = t + .25
    reed.lean(z=-24, x=-8, t=t + .15, fade=.18); reed.go((-1.15, -2.05), t=t + .2, speed=1.6, yaw=62, end='fermo'); reed.mood('sforzo', 1., t=t); reed.hands('presa', 'presa', t=t)
    sc.sfx('metallo_vibra', t=t + .25, gain=.9, seed=2); sc.sfx('boato', t=t + .47, gain=.5, seed=3)
    sc.cut('free', t=t, eye=(.1, 1.45, 1.1), at=(-.1, 1.4, -2.8), eye2=(.0, 1.45, .8), fov=50); sc.wait(1.1)
    t = sc.t; reed.lean(z=0, x=0, t=t, fade=.15); reed.turn(180 - 6, t=t, fade=.25)
    reed.reach('L', (-1.35, 1.78, -3.55), t=t + .2, dur=.22, fade=.15, point=(.6, .2, -1), palm=(0, 0, -1)); reed.reach('L', (-.35, 1.78, -3.55), t=t + .46, dur=.35, fade=.12, point=(.6, .2, -1), palm=(0, 0, -1)); M['cancella'] = t + .62
    sc.sfx('fruscio', t=t + .4, gain=1.0); sc.sfx('gessetto', t=t + .45, gain=.9, seed=5)
    sc.cut('free', t=t, eye=(.45, 1.9, -1.3), at=(-.75, 1.8, -3.8), eye2=(.3, 1.88, -1.5), fov=42, hide=('doom',)); sc.wait(1.05)
    t = sc.t; M['crollo'] = t + .1; reed.turn(62, t=t, fade=.3); doom.release(t=t); doom.mood('stupore', 1., t=t + .2)
    doom.do('solenne', t=t + .1, fade=.1); doom.lean(x=14, z=12, t=t + .15, fade=.2, drop=.55); doom.reach('L', (1.75, .25, -2.0), t=t + .25, dur=.9, fade=.15, point=(1, -.3, 0), palm=(0, -1, 0))
    sc.sfx('crepa', t=t + .1, gain=1.0); sc.sfx('tonfo', t=t + .4, gain=.9, seed=4)
    sc.cut('free', t=t, eye=(1.7, 1.05, .5), at=(.8, .75, -2.4), eye2=(1.6, 1.0, .3), fov=46); sc.wait(1.05)
    t = sc.t; M['segno'] = t + .1; doom.release('R', t=t, fade=.1)
    for i, p in enumerate(SEGNO): doom.reach('R', (p[0] + .02, p[1] - .04, p[2] - .06), t=t + .08 + .14 * i, dur=.16, fade=.08, point=(0, .4, 1), palm=(-1, 0, 0))
    sc.sfx('metallo_taglio', t=t + .15, gain=.6, seed=6)
    sc.cut('free', t=t, eye=(-.15, 1.68, -.45), at=(.55, 1.45, -2.2), eye2=(-.1, 1.66, -.6), fov=36, hide=('reed',)); sc.wait(.95)
    t = sc.t; doom.release(t=t, fade=.4); doom.lean(x=0, z=0, t=t + .1, fade=.5, drop=0.); reed.release(t=t - .05, fade=.1); reed.reach('R', (-1.75, 1.45, -3.35), t=t - .2, dur=300, fade=.2, point=(-1, 0, -.6), palm=(0, 0, -1)); reed.turn(34, t=t, fade=.3); reed.lean(z=8, t=t, fade=.3)
    sc.sfx('corpo', t=t + .1, gain=.9, seed=7); sc.sfx('crepa', t=t + .2, gain=.5, seed=8)
    sc.cut('free', t=t, eye=(-.2, 1.6, .9), at=(-1.5, 1.4, -3.2), eye2=(-.4, 1.58, .65), fov=46); sc.wait(1.25)
    # ---------------------------------------------------------- "did you say you were sure"
    reed.look('doom:head', t=sc.t - .2, head=1.0); reed.mood('duro', 1., t=sc.t); doom.mood('duro', 1., t=sc.t); doom.look('reed:head', t=sc.t, head=1.0)
    parla(7, 'reed', 62, dopo=.15, push=.05, fov=30)
    parla(8, 'doom', 300, dopo=.2, push=.07, fov=28)
    reed.mood('paura', .4, t=sc.t); reed.lean(x=12, z=4, t=sc.t, fade=.2); parla(9, 'reed', 56, dopo=.25, push=.12, fov=28)
    # ---------------------------------------------------------- everything stops
    t = sc.t; M['fermo'] = t + .1; reed.lean(x=0, z=8, t=t, fade=.4); doom.blink(t + .5, .5)
    sc.sfx('boato', t=t - .1, gain=.35, seed=9)
    sc.cut('free', t=t, eye=(-.5, 1.7, 2.3), at=(-.1, 1.45, -2.7), eye2=(.9, 1.6, 1.9), fov=48); sc.wait(2.4)
    doom.mood('triste', 1., t=sc.t); doom.look((-.2, .9, -1.2), t=sc.t, head=.5); parla(10, 'doom', 318, dopo=.5, push=.07, fov=28)
    reed.mood('triste', 1., t=sc.t); parla(11, 'reed', 48, dopo=.5, push=.06)
    doom.look('reed:head', t=sc.t, head=.9); parla(12, 'doom', 302, dopo=.5, push=.08, fov=27)
    t = sc.t; M['cadono'] = t + .2; reed.release(t=t + .2, fade=.8); reed.lean(z=0, t=t + .2, fade=.8); reed.look((-.2, .1, -1.5), t=t + .3, head=.7); doom.look((.2, .1, -1.5), t=t + .3, head=.7)
    [sc.sfx('goccia', t=t + .55 + .11 * i, gain=.25, seed=i) for i in range(12)]
    sc.cut('free', t=t, eye=(.3, .45, .9), at=(-.1, .75, -2.6), eye2=(.25, .45, .7), fov=52); sc.wait(2.6)
    reed.turn(74, t=sc.t - .5, fade=.8); reed.look('doom:head', t=sc.t, head=.9); reed.mood('serio', .8, t=sc.t); parla(13, 'reed', 46, dopo=.3, push=.05, kind='mcu', fov=34)
    # ---------------------------------------------------------- the first night
    a = sc.say('1001.14', gest=0, look=False); t = a['t0']; M['bimbo'] = t + 1.6; doom.mood('triste', 1., t=t); doom.look((.4, .4, -1.2), t=t, head=.6)
    sc.cut('cu', 'doom', t=t - .1, az=312, fov=30, push=.05); sc.wait(2.2)
    t = sc.t; doom.leave(t); d2.enter(t); d2.at(13.05, .55, 118, t=t); d2.look('kristoff:head', t=t, head=.9); d2.mood('triste', .9, t=t); kr.blink(t, 1.0); kr.look((12.0, .5, .0), t=t, head=.1)
    kr.mood('serio', .4, t=t)
    sc.cut('free', t=t, eye=(12.5, 1.25, -1.6), at=(13.75, .9, .05), eye2=(12.65, 1.2, -1.4), fov=40); sc.wait(2.6)
    kr.look((11.4, 1.2, -1.2), t=sc.t, head=.8); kr.mood('stupore', .45, t=sc.t)
    sc.cut('cu', 'kristoff', t=sc.t, az=238, fov=28, push=.08); sc.wait(3.2)
    d2.look((13.4, .3, .3), t=sc.t, head=.7)
    sc.cut('cu', 'doom_b', t=sc.t, az=150, fov=28, push=.06, hide=('kristoff',)); sc.t = max(sc.t + 2.0, a['t1'] + .5)
    reed.look('doom:head', t=sc.t, head=.9)
    d2.leave(sc.t); doom.enter(sc.t)
    parla(15, 'reed', 50, dopo=.5, push=.06)
    a = sc.say('1001.16', gest=0, look=False); t = a['t0']
    sc.cut('cu', 'doom', t=t - .08, az=310, fov=28, push=.05); sc.wait(1.6)
    t = sc.t; doom.leave(t); d2.enter(t); d2.at(13.45, .62, 165, t=t); d2.lean(x=34, t=t, fade=.01, drop=.18); d2.look((13.6, .5, 0), t=t, head=1.0); d2.mood('calmo', 1., t=t)
    d2.reach('R', lambda tt: np.stack([13.45 + .50 * st_((np.asarray(tt, float) - t - .2) / 1.6), .60 + 0 * np.asarray(tt, float), .18 + 0 * np.asarray(tt, float)], -1), t=t, dur=300, fade=.01, point=(.4, -.5, -1), palm=(0, -1, 0))
    M['coperta'] = t + .2; kr.lean(x=-26, t=t, fade=.01); kr.blink(t + 1.2, 300); kr.mood('calmo', 1., t=t); kr.look((13.0, .5, 0), t=t, head=.4)
    sc.sfx('fruscio', t=t + .4, gain=.6, seed=9)
    sc.cut('free', t=t, eye=(12.55, 1.35, -1.55), at=(13.6, .72, .1), eye2=(12.7, 1.3, -1.35), fov=40); sc.t = max(a['t1'] + 1.2, t + 3.2)
    return R.fine(.4, 1.4)
