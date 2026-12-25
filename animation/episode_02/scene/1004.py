"""1004 — li ho trovati. Due candele, un uomo seduto a terra; una porta chiara; poi due uomini dalla stessa parte della lavagna"""
from ink.regista import *; from ink.ep2i import *

def scene():
    st = Studio(); lu = Luce(); R = Regia(1004, st, 'stanza', ['vento .04'], 'li_ho_trovati', dentro=.5, side=1, far=2.6); sc, M = R.sc, R.M; sc.saldo = 1; D = dict; R.fov_ = dict(cu=30, mcu=38, ms=46)
    T = lambda k: M.get(k, 1e9)
    for k in ('casa', 'porta', 'apre', 'rosso', 'insieme'): M[k] = 1e9
    reed, doom = R.cast('reed -1.3 -2.6 55 seduto +no; doom .55 -2.25 222 fermo +no')
    reed.look('doom:head', t=-1, head=.9); reed.mood('serio', .8, t=-1); doom.look((-.3, 1.6, -3.8), t=-1, head=.9); doom.mood('serio', .6, t=-1)
    lav, tel, righe = lavagna_pezzi(); Z = -3.82
    reed.at(-1.3, -2.6, 55, t=0, do='seduto', y=.05 - sedile(reed.b)); F = np.array([np.sin(np.radians(55)), 0, np.cos(np.radians(55))]); L_ = np.array([F[2], 0, -F[0]])
    for S_, q in (('R', -1), ('L', 1)): reed.piede(S_, tuple(np.array([-1.3, .085, -2.6]) + F * (.52 + .05 * q) + L_ * q * .17), t=0, dur=600, fade=.01)
    def lavagna(C):
        if C.sc.stage is not st: return
        X = X4((0, 0, Z)); C.pg.draw(lav, mat('flat', '#22362e', '#14221e', rim=0), xf=X); C.pg.draw(tel, mat('wood', '#6a4630', '#482e1e', p=(.12, 0, .9, .004), rim=.3), xf=X)
        for i, r in enumerate(righe):
            if i != 3: C.pg.draw(r, mat('light', '#e8ece4', glow=.34, line=0), xf=X)
    sc.draw(lavagna)
    st.fiamme = lambda t: .72
    # ---------------------------------------------------------- the house, in the light
    def mem(role, alias, at, yaw, do='fermo'):
        r = sc.role(role, alias=alias, at=at, yaw=yaw, do=do, talk=(('parla1',), .0)); r.leave(0); return r
    va = mem('valeria', 'va', (6.0, -.35), 30); bi = mem('bimbo', 'bi', (7.45, .15), 290); to = mem('tony', 'to', (4.55, -.55), 20); dk = mem('doom', 'dk', (.22, .78), 186)
    legno = mat('wood', '#c89868', '#96704a', p=(.1, 0, .9, .004), rim=0); bianco = mat('flat', '#f2ece0', '#c8c0b0', rim=0); rosso = mat('flat', '#c8503c', '#8a2c22', rim=.5)
    banco = join([box(2.2, .90, .55, (4.7, 0, -1.3)), box(1.0, .72, .75, (6.7, 0, .15))]); piani = join([box(2.3, .05, .62, (4.7, .90, -1.3)), box(1.2, .05, .9, (6.7, .72, .15))])
    pentole = join([cyl(.13, .14, (4.35, .95, -1.2), 16), cyl(.10, .06, (6.55, .77, .2), 16), cyl(.06, .12, (6.95, .77, .0), 12)])
    telaio_p = join([box(.14, 2.45, .16, (x, 0, 0)) for x in (-.68, .68)] + [box(1.50, .16, .18, (0, 2.45, 0))] + [box(1.7, .10, .5, (0, -.06, 0))])
    anta = join([box(1.22, 2.42, .09, (.61, 0, 0))] + [box(.40, .70, .11, (x, y, 0)) for x in (.34, .88) for y in (.35, 1.45)])
    def casa(C):
        if C.sc.stage is not lu: return
        C.pg.draw(banco, legno); C.pg.draw(piani, bianco); C.pg.draw(pentole, rosso)
        u = C.tt; q = np.linspace(0, 1, 14); P_ = np.stack([4.35 + .12 * np.sin(q * 7 + u * 2) * q, 1.12 + 1.15 * ((q + u * .35) % 1), -1.2 + 0 * q], 1); FX.cards(C, P_, .16 + .30 * ((q + u * .35) % 1), .16 + .30 * ((q + u * .35) % 1), FX.SMOKE(u * .1, '#8a8278', '#5a544c', '#34302c', a=.75), seed=np.arange(14) * .9)
        C.pg.draw(telaio_p, bianco); a = 108 * float(st_((C.t - T('apre')) / .9)); C.pg.draw(anta, mat('flat', '#e4eef4', '#a8bccc', rim=.6), xf=Y4((-.61, 0, 0), a))
    sc.draw(casa)
    # what happens to that sky
    qc = np.random.default_rng(12); CREPE = []
    for i in range(7):
        p = np.array([qc.uniform(-1, 1), qc.uniform(3.2, 4.6), -14.]); pts = [p.copy()]
        for k in range(6): p = p + [qc.uniform(-1.6, 1.6), qc.uniform(-.8, .5), 0]; pts.append(p.copy())
        CREPE.append(pts)
    def fine(C):
        if C.sc.stage is not lu: return
        u = C.t - T('rosso')
        if u < 0: return
        k = float(st_(u / 1.6)); P0 = np.stack(np.broadcast_arrays(np.tile(np.linspace(-13, 13, 9), 4), np.repeat([.3, 2.6, 4.9, 7.2], 9), -16.), -1); FX.cards(C, P0, 6.5, 5.0, FX.SMOKE(C.tt * .08, '#c83820', '#8a1a14', '#4a0c10', a=.92 * k, e=.4, ink=0.), seed=np.arange(36) * 1.3)
        for i, c in enumerate(CREPE):
            n = int(np.clip((u - .5 - .18 * i) / .12, 0, len(c) - 1))
            if n: C.pg.draw(rope(c[:n + 1], .07, 5), mat('light', '#ffffff', glow=1.1, line=0))
        w = float(st_((u - 3.2) / .35) * (1 - st_((u - 3.6) / .6)))
        if w > 0: FX.cards(C, np.array([[0, 1.4, -.9]], float), 7 * w + .1, 5 * w + .1, FX.GLOW('#ffffff', '#fff0d0', .8 * w, .6))
    sc.draw(fine)
    def parla(k, who, az, dopo=.4, fov=30, kind='cu', **kw):
        a = sc.say(f'1004.{k}', gest=0, look=False); sc.cut(kind, who, t=a['t0'] - .08, az=az, fov=fov, **kw); sc.t = a['t1'] + dopo
    # ---------------------------------------------------------- the question
    sc.cut('free', t=0, eye=(.4, 1.25, 1.9), at=(-.35, 1.05, -2.9), eye2=(.3, 1.2, 1.4), fov=46); sc.wait(2.2)
    reed.mood('triste', .6, t=sc.t); parla(1, 'reed', 62, dopo=.5, push=.07, kind='mcu', fov=38, hide=('doom',))
    t = sc.t; doom.blink(t + 1.3, .3)
    sc.cut('free', t=t, eye=(1.75, 1.7, -.2), at=(-.1, 1.5, -3.4), eye2=(1.55, 1.7, -.5), fov=42, hide=('reed',)); sc.wait(2.8)
    parla(2, 'doom', 262, dopo=.3, push=.06, fov=28, hide=('reed',))
    sc.cut('cu', 'reed', t=sc.t, az=60, fov=30, push=.03, hide=('doom',)); sc.wait(1.6)
    # ---------------------------------------------------------- the memory: a house
    a = sc.say('1004.3', gest=0, look=False); d = a['t1'] - a['t0']; t0 = a['t0']
    sc.su(lu); t = t0 - .1; M['casa'] = t
    for r in (reed, doom): r.leave(t)
    for r in (va, bi, to): r.enter(t)
    va.mood('sorriso', 1., t=t); bi.mood('sorriso', 1., t=t); to.mood('dubbio', .8, t=t); va.look('bi:head', t=t, head=.8); bi.look('va:head', t=t, head=.8); to.look((4.35, .9, -1.2), t=t, head=.9); va.turn(62, t=t, fade=.01)
    to.reach('R', lambda tt: np.stack(np.broadcast_arrays(4.35 + .07 * np.cos(np.asarray(tt, float) * 6), 1.17, -1.2 + .07 * np.sin(np.asarray(tt, float) * 6)), -1), t=t, dur=60, fade=.01, point=(0, -.4, -1), palm=(1, 0, 0))
    bi.reach('R', (7.05, .90, .22), t=t, dur=60, fade=.01, point=(-1, -.3, .2), palm=(0, -1, 0))
    sc.cut('free', t=t, eye=(6.15, 1.75, 4.1), at=(6.0, 1.05, -.5), eye2=(6.05, 1.7, 3.6), fov=46)
    sc.cut('cu', 'va', t=t0 + d * .25, az=50, fov=30, push=.06, hide=('bi', 'to'))
    sc.cut('cu', 'bi', t=t0 + d * .38, az=318, fov=32, push=.06, hide=('va', 'to'))
    sc.cut('free', t=t0 + d * .62, eye=(5.7, 1.65, 1.0), at=(4.5, 1.4, -.7), eye2=(5.5, 1.62, .8), fov=38, hide=('va', 'bi'))
    sc.t = a['t1'] + .7
    # ---------------------------------------------------------- the knock
    for r in (va, bi, to): r.leave(sc.t)
    t = sc.t; M['porta'] = t; dk.enter(t); dk.look((0, 1.6, -.5), t=t, head=1.0); va.enter(t); va.at(-.02, -.72, 4, t=t); va.mood('sorriso', 1., t=t); va.look('dk:head', t=t, head=1.0)
    K = lambda tt, t=t: (lambda u: np.stack(np.broadcast_arrays(.20, 1.45, .10 + .14 * np.where((u > .5) & (u < 2.0), np.abs(np.sin((u - .5) * np.pi / .5)), 1.0)), -1))(np.asarray(tt, float) - t)
    dk.reach('R', K, t=t + .05, dur=2.3, fade=.3, point=(0, .3, -1), palm=(-1, 0, 0))
    b = sc.say('1004.4', gest=0, look=False)
    for i in range(3): sc.sfx('tonfo', t=t + .5 + .5 * i, gain=.45, seed=i + 3)
    sc.cut('free', t=t, eye=(1.35, 1.5, .55), at=(.12, 1.43, .12), eye2=(1.2, 1.5, .5), fov=30); sc.t = max(b['t1'] + .5, t + 2.3)
    t = sc.t; M['apre'] = t + .1; dk.release(t=t, fade=.4); sc.sfx('porta', t=t + .15, gain=.7); sc.sfx('riso_pianto', t=t + .9, gain=.0) if False else None
    sc.cut('free', t=t, eye=(-1.35, 1.72, 2.4), at=(.04, 1.45, -.5), eye2=(-1.1, 1.68, 2.0), fov=34); sc.wait(2.0)
    sc.cut('cu', 'va', t=sc.t, az=12, fov=28, push=.07, hide=('dk',)); sc.wait(1.6)
    # eleven minutes later
    a = sc.say('1004.5', gest=0, look=False); t = a['t0'] - .1; M['rosso'] = t + .2; bi.enter(t); bi.at(.42, -.95, 0, t=t); to.enter(t); to.at(-.55, -1.15, 6, t=t); dk.leave(t)
    for r in (va, bi, to): r.look((0, 3.5, 3.0), t=t + 1.0, head=.9); r.mood('stupore', .9, t=t + .9)
    va.turn(20, t=t + 1.2, fade=.8); to.reach('R', ('bi:chest', (-.05, .12, .05)), t=t + 1.3, dur=60, fade=.8, point=(1, -.3, 0), palm=(0, -1, 0))
    sc.sfx('boato', t=t + .3, gain=.6, seed=7); sc.sfx('boato', t=t + 2.0, gain=.9, seed=8)
    sc.cut('free', t=t, eye=(.15, 1.2, 3.6), at=(.0, 1.6, -1.0), eye2=(.1, 1.15, 3.0), fov=46); sc.cut('free', t=t + 3.7, eye=(1.2, 1.5, 4.2), at=(.0, 1.6, -1.0), eye2=(.8, 1.45, 3.4), fov=40); sc.t = max(a['t1'] + .4, t + 4.2)
    t = sc.t
    for r in (va, bi, to): r.leave(M['rosso'] + 3.45)
    sc.wait(2.0); sc.sfx('vento_alto', t=t + .5, gain=.4, dur=1.5)
    # ---------------------------------------------------------- "the second time it was me"
    sc.su(st); t = sc.t; reed.enter(t); doom.enter(t); doom.turn(236, t=t, fade=.01); doom.look((-.9, .9, -2.4), t=t + .6, head=.8); doom.mood('triste', 1., t=t); reed.look('doom:head', t=t, head=1.0); reed.mood('triste', .9, t=t)
    M['insieme'] = 1e9
    parla(6, 'doom', 252, dopo=1.2, push=.12, kind='cu', fov=28, hide=('reed',))
    t = sc.t; reed.mood('stupore', .9, t=t); sc.cut('cu', 'reed', t=t, az=64, fov=28, push=.05, hide=('doom',)); sc.wait(1.3); reed.mood('triste', 1., t=sc.t); sc.wait(1.1)
    t = sc.t; M['insieme'] = t; reed.release(t=t, fade=.5); reed.at(-1.05, -2.45, 55, t=t + .05, do='in_ginocchio', y=0.); reed.do('fermo', t=t + 1.1); sc.sfx('fruscio', t=t + .3, gain=.8, seed=2)
    doom.look((-.35, 1.6, -3.8), t=t, head=.9)
    sc.cut('free', t=t, eye=(1.9, 1.4, .1), at=(-.55, 1.0, -2.5), eye2=(1.75, 1.45, -.1), fov=44); sc.wait(2.2)
    reed.go((-.28, -2.22), t=sc.t - .2, speed=.75, yaw=182, end='fermo'); doom.turn(178, t=sc.t + 1.0, fade=1.0); reed.look((-.2, 1.65, -3.8), t=sc.t + .8, head=.9); reed.mood('serio', .8, t=sc.t + 1.0)
    sc.wait(2.4)
    sc.cut('free', t=sc.t, eye=(.45, 1.75, .9), at=(.0, 1.3, -3.2), eye2=(.3, 1.7, 1.5), fov=42); sc.wait(2.0)
    t = sc.t; st.vento = lambda tt, t=t: float(.6 * st_((tt - t - .2) / .2) * (1 - st_((tt - t - 1.6) / .8)) * np.sin(tt * 9)); sc.sfx('boato', t=t + .2, gain=.55, seed=9); sc.sfx('metallo_vibra', t=t + .4, gain=.35, seed=6)
    sc.draw(lambda C, t=t: C.sc.stage is st and FX.dust(C, t + .3, (.15, .03, -2.3), size=.22, n=10, spread=1.4, dur=1.6, seed=11, col='#8a7a6a', a=.35))
    reed.look((-.1, 0, -1.9), t=t + .8, head=.8); doom.look((.3, 0, -1.9), t=t + 1.0, head=.7)
    sc.cut('free', t=t, eye=(1.3, .35, -.4), at=(.1, .45, -2.4), eye2=(1.2, .33, -.55), fov=44); sc.wait(2.4)
    return R.fine(.4, 1.3)
