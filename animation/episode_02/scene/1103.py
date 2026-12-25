"""1103 — i nomi. Scendono senza faccia e niente li ferma; poi uno viene chiamato per nome"""
from ink.regista import *; from ink.ep2i import *; from ink.ep2b import Villette

def scene():
    lt = Villette(); vl = lt # one street for all of it; Walt's door is further up
    notte = dict(zenith='#04030c', horizon='#2a1638', ground='#0c0810', clouds=0., clight='#000000', cshade='#000000'); lt.cielo = notte
    lt.sty = dict(lt.sty, shade=(.22, .20, .38), mid=(.54, .50, .68), light=(1.04, .94, .86), rim='#cfe0ff', fog='#140c24', fog0=30, fog1=260); lt.colsole = (.74, .72, .96); lt.fill = .5
    R = Regia(1103, lt, 'aperto', ['vento .16'], 'i_nomi', dentro=.7, side=1, far=4.); sc, M = R.sc, R.M; sc.saldo = 1; D = dict; R.fov_ = dict(cu=30, mcu=38, ms=46); V = np.array
    T = lambda k: M.get(k, 1e9)
    for k in ('ruta', 'chiamate', 'scudo', 'artigli', 'cassie', 'storm', 'filo', 'sam', 'shuri', 'dragan', 'cappello'): M[k] = 1e9
    ferita(sc, lt)
    MANO = lambda C, n, S_='R': np.asarray(C.hand(n, S_), float)[:3, 3]
    CHI = ['vecchio', 'may', 'zora', 'walt', 'ruta']
    # ---------------------------------------------------------- thousands, coming down
    q = np.random.default_rng(41); N = 520
    P0 = np.c_[q.uniform(-16, 14, N), q.uniform(0, 1, N) ** .7 * 34 + 1.5, q.uniform(-1, 40, N)]; YAW = q.uniform(150, 210, N)
    cielo_ = sagome(CHI, P0, YAW)
    def piovono(C):
        if C.sc.stage is not lt or C.t >= T('ruta') - 4.0: return
        X = P0.copy(); u = C.tt + 1.0; y = P0[:, 1] - 3.4 * u; a = y <= 0; X[:, 1] = np.maximum(y, 0.); X[a, 2] -= np.minimum(.55 * np.maximum(0, -y[a] / 3.4), np.maximum(0, P0[a, 2] - 1.5))
        cielo_.draw(C, X=X, near=13.)
    sc.draw(piovono)
    # ---------------------------------------------------------- the shield goes through; the claws too
    sm, lo = R.cast('sam.ali 2.1 -3.6 -10 fermo +no =sam; logan.artigli -2.6 -1.9 20 fermo +no =logan')
    BERS = V([[1.4, 0, -.4], [2.1, 0, .7], [-2.2, 0, -.7], [-3.0, 0, .1]]); bers = sagome(CHI[:4], BERS, [190, 175, 160, 195])
    sc.draw(lambda C: C.sc.stage is lt and C.t < T('ruta') - 4.0 and bers.draw(C, near=40.))
    SC_, SM_ = scudo()
    def volo(C):
        u = (C.t - T('scudo')) / .9
        if not 0 <= u <= 1.5 or C.sc.stage is not lt: return
        a_, b_ = V([2.0, 1.45, -3.0]), V([1.5, 1.15, 2.6]); p = a_ + (b_ - a_) * min(u, 1.3) + [0, .25 * np.sin(np.pi * min(u, 1)), 0]
        C.pg.draw(SC_, SM_, xf=X4(tuple(p), 0, RX(78) @ RY(u * 900)))
        for i, (bx, bz) in enumerate(((1.4, -.4), (2.1, .7))):
            tb = T('scudo') + .9 * (bz + 3.0) / 5.6
            if 0 <= C.t - tb < .7: FX.cards(C, V([[bx, 1.25, bz]]) + q_[i] * (C.t - tb), .5 + (C.t - tb), .5 + (C.t - tb), FX.SMOKE(C.tt, '#2a2050', '#181030', '#0c0820', a=.8 * (1 - (C.t - tb) / .7), e=.5, ink=0.))
    q_ = np.random.default_rng(2).normal(0, .35, (2, 8, 3))
    sc.draw(volo)
    def graffi(C):
        u = C.t - T('artigli')
        if not 0 <= u < .8 or C.sc.stage is not lt: return
        for j in range(3):
            v_ = np.linspace(-.9, .9, 14); P_ = np.stack([-2.2 + .45 * v_, 1.25 - .5 * v_ - .11 * j, -.75 + .1 * v_], 1); k = max(0., 1 - u / .8)
            C.pg.draw(rope(list(P_[: max(2, int(14 * min(1, u / .18)))]), .014 * k + .001, 4), mat('light', '#eef4ff', glow=.8, line=0))
    sc.draw(graffi)
    # ---------------------------------------------------------- Ruta
    to, ru = R.cast('tony -.95 -2.7 0 fermo +no -; ruta.grembiule -.85 -1.1 180 fermo +no - =ru')
    omb = sagome(['ruta.grembiule'], [[-.85, 0, -1.1]], [180]); omb.tint = V([[.16, .14, .34, 1.]])
    sc.draw(lambda C: C.sc.stage is lt and T('ruta') - 4.2 < C.t < T('ruta') + .25 and omb.draw(C, near=60.))
    def luce_nome(C, t0, p, k=1.):
        u = C.t - t0
        if 0 <= u < 1.8: FX.cards(C, V([p]), 1.1 * k + u, 2.2 * k + u, FX.GLOW('#fff6d8', '#ffc060', .75 * max(0, 1 - u / 1.8) * k, .7))
    sc.draw(lambda C: C.sc.stage is lt and luce_nome(C, T('ruta'), (-.85, 1.05, -1.0), .6))
    CIL = join([turned([(.0, -.055), (.028, -.055), (.028, .055), (.0, .055)], (0, 0, 0), 18)] + [turned([(.0282, y - .002), (.0295, y), (.0282, y + .002)], (0, 0, 0), 18) for y in np.linspace(-.042, .042, 8)])
    def cilindro(C):
        if C.on('tony') and C.t > T('ruta') - 3.0: C.pg.draw(CIL, mat('metal', '#c8a050', '#fff0b0', '#e0c070', '#5a3c10', p=(.3, .9, .4, 0, 0)), xf=X4(MANO(C, 'tony') + [.03, .03, 0], C.tt * 70 if C.t > T('chiamate') else 20, RZ(14)))
    sc.draw(cilindro)
    # ---------------------------------------------------------- 1. the sky
    sc.sfx('boato', t=.2, gain=.7, seed=1); sc.sfx('vento_alto', t=.2, gain=.4, d=8.); sc.sfx('boato', t=2.4, gain=.45, seed=6)
    sc.cut('free', t=0, eye=(1.0, 1.2, -9.0), at=(-1., 14., 12.), eye2=(.8, 1.2, -8.5), fov=62); sc.wait(2.8)
    sc.cut('free', t=sc.t, eye=(1.5, 3.6, -9.5), at=(-.5, 1.6, 3.), eye2=(1.1, 3.0, -8.4), fov=50); sc.wait(2.4)
    t = sc.t; M['scudo'] = t + .25; sm.reach('R', (1.95, 1.45, -3.0), t=t, dur=.55, fade=.2); sm.look((1.6, 1.2, .5), t=t, head=.9); sm.mood('sforzo', .7, t=t); sc.sfx('mazza_fende', t=t + .25, gain=.8)
    sc.cut('free', t=t, eye=(5.9, 1.6, -1.6), at=(1.7, 1.25, -1.2), eye2=(5.6, 1.6, -1.3), fov=46); sc.wait(1.9)
    t = sc.t; M['artigli'] = t + .35; lo.mood('ira', .8, t=t)
    lo.reach('R', lambda tt, t=t: np.stack(np.broadcast_arrays(-2.55 + .6 * st_((np.asarray(tt, float) - t - .25) / .22), 1.6 - .8 * st_((np.asarray(tt, float) - t - .25) / .22), -1.0 + .25 * st_((np.asarray(tt, float) - t - .25) / .22)), -1), t=t, dur=1.6, fade=.2)
    lo.go((-2.45, -1.35), t=t, speed=2.2, yaw=20, end='fermo'); lo.look((-2.2, 1.3, -.7), t=t, head=.9); sc.sfx('metallo_taglio', t=t + .38, gain=.7); sc.cut('free', t=t, eye=(-.2, 1.7, -3.6), at=(-2.35, 1.2, -1.0), eye2=(-.35, 1.65, -3.35), fov=42); sc.wait(1.7)
    def parla(k, who, az, dopo=.35, fov=30, kind='cu', **kw):
        a = sc.say(f'1103.{k}', gest=0, look=False); sc.cut(kind, who, t=a['t0'] - .08, az=az, fov=fov, **kw); sc.t = a['t1'] + dopo
        return a
    sm.look((0., 4., 6.), t=sc.t, head=.9); sm.mood('paura', .6, t=sc.t); parla(1, 'sam', -28, push=.06)
    # ---------------------------------------------------------- Ruta
    t = sc.t; M['ruta'] = t + 4.0; sm.leave(t); lo.leave(t); to.enter(t); to.at(-.95, -2.2, 0, t=t); to.go((-.95, -2.7), t=t + .2, speed=.7, back=True, yaw=0, end='fermo'); to.mood('paura', .7, t=t); to.look((-.85, 1.2, -1.1), t=t, head=1.0)
    to.reach('R', (-.82, .98, -2.62), t=t, dur=1.5, fade=.4); sc.sfx('fruscio', t=t + .2, gain=.6)
    sc.cut('free', t=t, eye=(-2.6, 1.7, -3.9), at=(-.85, 1.15, -1.7), eye2=(-2.45, 1.65, -3.7), fov=44); sc.wait(2.2)
    to.reach('R', (-.92, 1.22, -2.4), t=t + 1.9, dur=900, fade=.6, palm=(0, 1, 0), point=(0, 0, 1))
    sc.t = M['ruta'] - .6; a = sc.say('1103.2', gest=0, look=False); sc.cut('cu', 'tony', t=a['t0'] - .7, az=28, fov=30, push=.05, hide=('ru',)); M['ruta'] = a['t1'] + .15; sc.t = M['ruta'] - .05
    t = sc.t; sc.sfx('applauso', t=t, gain=0.) if False else sc.sfx('ronzio', t=t, gain=.25, d=1.2); ru.enter(t + .25); ru.at(-.85, -1.1, 180, t=t + .25); ru.look('tony:head', t=t, head=1.0); ru.mood('vuoto', .8, t=t); ru.mood('sorriso', 1., t=t + .9); ru.blink(t + 1.5, .4)
    for S_, q2 in (('R', 1), ('L', -1)): ru.reach(S_, (-.85 - .09 * q2, 1.02, -1.48), t=t + .25, dur=900, fade=.05, point=(0, .1, -1), palm=(0, 1, 0))
    sc.cut('free', t=t, eye=(.8, 1.5, -2.5), at=(-.85, 1.1, -1.35), eye2=(.6, 1.48, -2.3), fov=40); sc.wait(1.4)
    sc.cut('cu', 'ru', t=sc.t, az=154, fov=30, push=.08, hide=('tony',)); sc.wait(2.0)
    t = sc.t; M['chiamate'] = t; to.mood('stupore', .8, t=t); to.look((3., 2.5, 2.), t=t + .3, head=.9); to.turn(28, t=t + .2, fade=.5); parla(3, 'tony', 16, dopo=.3, push=.06, hide=('ru',))
    # ---------------------------------------------------------- the whole line
    LINEA = [('cassie', 'ca', .9), ('storm', 'st', 2.0), ('filo', 'fi', 3.1), ('sam', 'sm2', 4.2), ('shuri', 'sh', 5.3)]
    rr = [sc.role(n, alias=al, at=(z - 3.3, -2.4), yaw=0, do='fermo', talk=(('parla1',), .0)) for n, al, z in LINEA]
    altri = [sc.role(n, alias=f'x{i}', at=p_, yaw=0, do='fermo', talk=(('parla1',), .0)) for i, (n, p_) in enumerate((('wong', (-3.3, -3.4)), ('gambit', (-2.0, -3.3)), ('ramonda', (-.6, -3.5)), ('shangchi', (1.1, -3.4)), ('zora', (2.8, -3.3)), ('rogue', (2.9, -2.6))))]
    for r in rr + altri: r.leave(0)
    davanti = V([[z - 3.3, 0, -.6] for _, _, z in LINEA]); dietro = V([[x_, 0, z_] for x_, z_ in zip(q.uniform(-3.7, 3.5, 26), q.uniform(.4, 3.5, 26))]); F_ = sagome(CHI, np.r_[davanti, dietro], 180)
    ORDINE = ('cassie', 'storm', 'filo', 'sam', 'shuri')
    def avanzano(C):
        if C.sc.stage is not lt or C.t < T('chiamate') + .5: return
        X = F_.X.copy(); u = C.tt - T('chiamate')
        for i in range(len(X)): tt_ = min(u, (T(ORDINE[i]) - T('chiamate')) if i < 5 else (T('shuri') - T('chiamate'))); X[i, 2] -= min(.055 * tt_, .7)
        F_.draw(C, X=X, near=18.)
        for i, k in enumerate(ORDINE): luce_nome(C, T(k), (X[i, 0], 1.15, X[i, 2] - .12), .8)
    sc.draw(avanzano)
    t = sc.t; sc.t = t; ru.leave(t); to.at(-3.6, -2.6, 20, t=t)
    for r in rr + altri: r.enter(t); r.look((r.pos[0], 1.55, -.6), t=t, head=1.0); r.mood('serio', .9, t=t)
    sc.cut('free', t=t, eye=(-5.9, 2.6, -6.2), at=(.1, 1.0, -1.6), eye2=(-5.1, 2.3, -5.6), fov=50); sc.wait(2.6)
    for i, (k, al) in enumerate(zip((4, 5, 6, 7, 8), ('ca', 'st', 'fi', 'sm2', 'sh'))):
        r = rr[i]; t = sc.t; r.mood('dolce', .8, t=t); sc.t = t + .15; a = sc.say(f'1103.{k}', gest=0, look=False); M[ORDINE[i]] = a['t1'] - .1
        sc.cut('cu', al, t=t, az=(28, -26, 24, -24, 22)[i], fov=30, push=.07, hide=tuple(x for x in ('ca', 'st', 'fi', 'sm2', 'sh') if x != al)); sc.t = a['t1'] + .15; sc.sfx('ronzio', t=a['t1'], gain=.18, d=.9, seed=i)
        if i in (1, 4): sc.cut('free', t=sc.t, eye=(LINEA[i][2] - .7, 2.3, -3.9), at=(LINEA[i][2] - 3.6, 1.05, -.9), eye2=(LINEA[i][2] - .9, 2.2, -3.7), fov=42); sc.wait(1.1)
    # ---------------------------------------------------------- Vrasna: a man with a pitchfork at his own door
    wa, dg = R.cast('walt -6.9 20 90 fermo +no - =wa; dragan -5.35 20 270 fermo +no - =dg')
    om2 = sagome(['dragan'], [[-5.35, 0, 20]], [270]); om2.tint = V([[.16, .14, .34, 1.]])
    sc.draw(lambda C: C.sc.stage is vl and C.t < T('dragan') + .2 and om2.draw(C, near=60.))
    sc.draw(lambda C: C.sc.stage is vl and luce_nome(C, T('dragan'), (-5.2, 1.1, 20.05), .5))
    FORCA = join([rope([(0, -1.0, 0), (0, .75, 0)], .018, 7)] + [rope([(-.14, .75, 0), (.14, .75, 0)], .014, 6)] + [rope([(x, .75, 0), (x, 1.02, 0)], .010, 5) for x in (-.14, 0, .14)])
    sc.draw(lambda C: C.sc.stage is vl and C.on('wa') and C.pg.draw(FORCA, mat('wood', '#8a6a4c', '#624632', p=(.12, 0, .9, .004), rim=.3), xf=X4(MANO(C, 'wa') + [0, -.02, 0])))
    CAP = join([turned([(.0, .085), (.075, .08), (.092, .05), (.098, -.01), (.16, -.018), (.16, -.028), (.09, -.028)], (0, 0, 0), 26)])
    def cappello(C):
        if C.sc.stage is not vl or C.t < T('cappello') - .09: return
        if not C.on('dg'): return
        C.pg.draw(CAP, mat('wood', '#3c3430', '#241e1c', p=(.12, 0, .9, .004), rim=.6), xf=X4(MANO(C, 'dg') + [0, .03, -.02], 0, RX(-25)))
    sc.draw(cappello)
    t = sc.t
    for r in rr + altri + [to]: r.leave(t)
    wa.enter(t); wa.at(-6.9, 20, 90, t=t); wa.look((-5.35, 1.6, 20), t=t, head=1.0); wa.mood('dubbio', .9, t=t)
    wa.reach('R', (-6.62, 1.05, 20.24), t=t, dur=900, fade=.01, point=(1, 0, 0), palm=(0, 0, 1)); wa.hands('presa', 'pugno', t=t)
    sc.cut('free', t=t, eye=(-4.4, 1.7, 17.2), at=(-6.2, 1.2, 20), eye2=(-4.6, 1.65, 17.5), fov=44); sc.wait(1.8)
    a = sc.say('1103.9', gest=0, look=False); wa.mood('serio', .7, t=a['t0']); sc.cut('cu', 'wa', t=a['t0'] - .08, az=62, fov=30, push=.08, hide=('dg',)); sc.t = a['t1'] + .25
    M['dragan'] = a['t1'] - .3; t = M['dragan']; dg.enter(t + .2); dg.at(-5.35, 20, 270, t=t + .2); dg.look('wa:head', t=t + .2, head=1.0); dg.mood('vuoto', .7, t=t + .2); dg.mood('sorriso', .8, t=t + 1.2)
    t = sc.t; wa.mood('dolce', .9, t=t + .6)
    dg.reach('R', (-5.46, 1.72, 20.02), t=t, dur=.9, fade=.45); M['cappello'] = t + 1.1; dg.dress('dragan.capo', t=t + 1.05)
    dg.reach('R', (-5.62, 1.12, 20.12), t=t + 1.05, dur=900, fade=.5, point=(-1, 0, 0), palm=(0, 0, -1)); sc.sfx('fruscio', t=t + 1.0, gain=.5, seed=4)
    sc.cut('free', t=t, eye=(-4.2, 1.6, 22.4), at=(-5.5, 1.42, 20), eye2=(-4.33, 1.59, 22.27), fov=40); sc.wait(1.05)
    sc.cut('free', t=sc.t, eye=(-5.9, 1.55, 17.9), at=(-5.45, 1.35, 20), eye2=(-5.95, 1.5, 18.2), fov=40); sc.wait(2.0)
    sc.cut('free', t=sc.t, eye=(-2.4, 2.1, 16.6), at=(-6.2, 1.1, 20), eye2=(-1.8, 2.4, 16.0), fov=46); sc.wait(1.8)
    return R.fine(.4, 1.2)
