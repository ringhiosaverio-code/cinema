"""801 — la Notte Bianca. Nessuna cortina: una riga bianca sopra il castello, e un uomo solo che alza le braccia e ferma il cielo sui tetti. Poi qualcuno lo chiama per nome"""
from ink.regista import *; from ink.ep2i import *

def scene():
    ct = Corte(); R = Regia(801, ct, 'aperto', ['vento .20'], 'notte_bianca', dentro=.0, side=1, far=3.0); sc, M = R.sc, R.M; sc.saldo = 1; D = dict; R.fov_ = dict(cu=30, mcu=38, ms=46); V = V3
    T = lambda k: M.get(k, 1e9)
    st_o, mg, sm, sv, gd = R.cast('storm 9.6 3.4 262 fermo +no; magneto 2.6 4.4 224 solenne +no; sam -5.6 6.4 118 fermo +no; steve -4.6 7.4 122 fermo +no; guardia -3.5 8.2 128 fermo +no')
    dm = sc.role('doom', at=(-.4, 2.2), yaw=40, do='solenne', talk=(('parla4',), .0)); dm.leave(0)
    myst = sc.role('mystica', at=(-3.5, 8.2), yaw=128, do='fermo', talk=(('parla2',), .0)); myst.leave(0)
    val = sc.role('valeria', at=(-.3, 4.2), yaw=180, do='fermo', talk=(('parla2',), .0)); val.leave(0)
    kids = [sc.role(n, alias=a, at=(x, z), yaw=80, do='fermo', talk=(('parla1',), .0)) for n, a, x, z in (('bimbo', None, 1.5, -5.6), ('bimba', None, 2.8, -4.4), ('helios-7k', 'k3', .2, -6.6), ('helios-12k', 'k4', 3.6, -6.0), ('doomstadt-5k', 'k5', -1.2, -5.2))]
    mg.mood('calmo', .7, t=-1); st_o.mood('duro', 1., t=-1); sm.mood('serio', 1., t=-1); sv.mood('serio', 1., t=-1)
    M['taglio'] = 1.2; M['via_cime'] = 1e9; M['scende'] = 1e9; M['fermo'] = 1e9; M['cade'] = 1e9; M['valeria_via'] = 1e9; M['riferma'] = 1e9
    ct.taglio = lambda t: float(st_((t - T('taglio')) / 3.2)); ct.cima = lambda t: t < T('via_cime')
    def cy(t):
        if t < T('scende'): return None
        y = 30. - (30. - 7.7) * float(st_((t - T('scende')) / max(.1, T('fermo') - T('scende'))))
        if t >= T('cade'): y -= 1.6 * float(st_((t - T('cade')) / 1.1)) * (1 - float(st_((t - T('riferma')) / .9)))
        return y
    ct.cielo_y = cy
    for r in (st_o, mg, sm, sv, gd): r.look((0, 22, -30), t=T('taglio') + .3, head=1.0)
    for i, k in enumerate(kids): k.look((0, 22, -30), t=1.4 + .1 * i, head=1.0); k.mood('paura', 1., t=1.5)
    # ---------------------------------------------------------- the line, and the towers that are not there any more
    sc.cut('free', t=0, eye=(2.0, 1.7, 15.0), at=(-1.0, 9.0, -18), eye2=(1.6, 1.7, 13.6), fov=56); sc.sfx('vento_alto', t=.6, gain=.45, dur=6.); sc.sfx('metallo_taglio', t=1.25, gain=.7); sc.sfx('boato', t=2.6, gain=.7); sc.wait(3.4)
    M['via_cime'] = sc.t + .15; t = sc.t
    def lampo(C):
        u = (C.t - T('via_cime') + .15) / .55
        if 0 <= u <= 1: FX.cards(C, np.array([[x, h * .95, z] for x, z, r, h in C.sc.stage.TOR] if C.sc.stage is not None else [[x, h * .95, z] for x, z, r, h in ct.TOR]), 9., 12., FX.GLOW('#ffffff', '#c8d4ff', .95 * np.sin(np.pi * u), .9))
    sc.draw(lampo); sc.sfx('crepa', t=t + .12, gain=.8); sc.wait(1.8)
    # ---------------------------------------------------------- the little ones first
    t = sc.t; M['corsa'] = t
    for i, k in enumerate(kids): k.go((7.5 + .5 * i, -.9 + .45 * (i % 3)), (12.6, -.4 + .3 * (i % 3)), (16.5, 0), t=t + .12 * i, gait='corsa', end=None); k.look((13, 1, 0), t=t)
    st_o.look((2, .8, -5), t=t); st_o.reach('R', (8.9, 2.0, 2.4), t=t + .1, dur=2.6, fade=.3, point=(-.3, .5, -1), palm=(0, -1, 0))
    sc.sfx('corsa_folla', t=t, gain=.55, dur=4.5); sc.sfx('passi_corsa', t=t + .3, gain=.4, dur=3.5)
    R.dice(1, (0, 'storm', 248, 'cu', D(push=.04)), look=False, dopo=.1)
    sc.cut('free', t=sc.t, eye=(12.2, 2.0, 4.8), at=(5.5, .9, -2.4), eye2=(12.0, 2.0, 4.4), fov=50); sc.wait(1.7)
    # ---------------------------------------------------------- he comes down alone, both arms up
    t = sc.t; M['scende'] = t - 1.2; M['fermo'] = t + 2.6; dm.enter(t); dm.at(-.4, 2.2, 14, t=t)
    dm.fly((-.4, .98, 2.2), 1.1, h=0., c='affanno', p0=(-.4, 11., 2.2), t=t + .05, yaw=14); dm.do('solenne', t=t + 1.2, fade=.3)
    for r in (mg, sm, sv, gd, st_o): r.look('doom:head', t=t + .6, head=.9)
    sc.sfx('mantello', t=t, gain=.9, dur=1.4); sc.sfx('tonfo', t=t + 1.15, gain=.9); sc.sfx('boato', t=t + 1.6, gain=.6, seed=3)
    sc.cut('free', t=t, eye=(2.4, .7, 8.4), at=(-.5, 3.2, 2.0), eye2=(2.0, .7, 7.6), at2=(-.4, 1.9, 2.2), fov=54); sc.wait(1.6)
    def braccia(t_, dur=200.):
        c, s_ = np.cos(np.radians(14)), np.sin(np.radians(14))
        for S_, sg in (('R', -1), ('L', 1)): dm.reach(S_, (-.4 + sg * .50 * c + .10 * s_, 2.34, 2.2 - sg * .50 * s_ + .10 * c), t=t_, dur=dur, fade=.6, point=(.15 * sg, 1, .1), palm=(.0, .2, 1.))
    braccia(sc.t); dm.look((-.4, 12, 6), t=sc.t, head=.7); dm.mood('sforzo', 1., t=sc.t + .3)
    sc.cut('free', t=sc.t, eye=(1.3, 1.1, 7.2), at=(-.4, 2.3, 2.2), eye2=(1.1, 1.15, 6.6), fov=44); sc.sfx('metallo_vibra', t=sc.t + .5, gain=.8); sc.wait(1.6)
    sc.cut('free', t=sc.t, eye=(-9.0, 2.0, 14.0), at=(2.0, 6.0, -6), eye2=(-8.2, 2.0, 13.0), fov=56); sc.wait(2.0)
    mg.go((1.7, 3.6), t=sc.t - 1.6, speed=1.2, yaw=244, end='fermo'); mg.look('doom:head', t=sc.t); dm.look('magneto:head', t=sc.t, head=.6)
    R.dice(2, (0, 'free', D(eye=(1.5, 1.95, 4.9), at=(-.45, 1.80, 2.2), eye2=(1.38, 1.93, 4.7), fov=36, hide=('magneto',))), look=False, dopo=.2)
    R.dice(3, (0, 'magneto', 232, 'cu', D(push=.04, hide=('doom',))), look=False, dopo=.15)
    R.dice(4, (0, 'free', D(eye=(.75, 1.9, 4.0), at=(-.45, 1.82, 2.2), eye2=(.70, 1.9, 3.85), fov=34, hide=('magneto',))), look=False, dopo=.35)
    mg.turn(20, t=sc.t - .2, fade=.8)
    # ---------------------------------------------------------- you knew
    sm.turn(70, t=sc.t - .4, fade=.6); sm.look('steve', t=sc.t)
    R.dice(5, (0, 'sam', 140, 'cu', D(push=.04, hide=('guardia',))), look=False, dopo=.3)
    sv.look((-.4, 2.2, 2.2), t=sc.t - .5); sv.mood('triste', 1., t=sc.t - .3)
    sc.cut('cu', 'steve', az=124, t=sc.t, push=.05, fov=30); sc.wait(1.4)
    t = sc.t; M['elmo'] = t + .9; M['donna'] = 1e9
    gd.look('steve', t=t); gd.reach('R', (-3.55, 1.72, 8.28), t=t + .15, dur=.8, fade=.3, point=(.3, 1, -.2), palm=(.8, 0, .3)); gd.reach('L', (-3.33, 1.72, 8.08), t=t + .15, dur=.8, fade=.3, point=(-.3, 1, .2), palm=(-.8, 0, -.3))
    M['muta'] = t + 1.1; gd.leave(M['muta']); myst.enter(M['muta']); myst.look('steve', t=M['muta']); myst.mood('duro', .7, t=M['muta'])
    def muta(C):
        for t0, p in ((T('muta'), (-3.5, 1.25, 8.2)), (T('donna'), None)):
            u = (C.t - t0 + .3) / .7
            if 0 <= u <= 1:
                if p is None: p = tuple(C.ev['mystica' if C.t < T('donna') else 'valeria']['X'][C.i][I['chest']]) if C.on('mystica') or C.on('valeria') else None
                if p is not None: FX.cards(C, np.array([p], float), 1.5, 2.3, FX.GLOW('#d8e8ff', '#6a7ce0', .95 * np.sin(np.pi * u), .8))
    sc.draw(muta); sc.sfx('ferro_stretto', t=t + .5, gain=.6); sc.sfx('fruscio', t=t + 1.0, gain=.8)
    sc.cut('free', t=t, eye=(-2.0, 1.7, 6.0), at=(-3.9, 1.45, 7.9), eye2=(-2.2, 1.68, 6.2), fov=38); sc.wait(1.9)
    sv.turn(56, t=sc.t - .4, fade=.5); sv.look('mystica', t=sc.t - .4); myst.turn(286, t=sc.t - .5, fade=.5)
    R.dice(6, (0, 'mystica', 262, 'cu', D(push=.04, hide=('steve', 'sam'))), look=False, dopo=.15)
    sv.mood('paura', 1., t=sc.t); R.dice(7, (0, 'steve', 82, 'cu', D(push=.06, hide=('mystica',))), look=False, dopo=.05)
    # ---------------------------------------------------------- she is already in the middle of the court
    t = sc.t; myst.go((-1.2, 5.6), (-.35, 4.25), t=t - .35, speed=3.4, gait='corsa', end='fermo'); M['donna'] = t + 1.25; myst.leave(M['donna']); val.enter(M['donna']); val.look('doom:head', t=M['donna']); val.mood('dolce' if False else 'sorriso', .5, t=M['donna'])
    sv.go((-3.6, 6.8), t=t + .1, speed=1.6, yaw=124, end='fermo'); sv.reach('R', (-2.6, 1.35, 5.9), t=t + .5, dur=3.2, fade=.3, point=(.8, 0, -.6), palm=(0, -1, 0))
    sc.sfx('passi_corsa', t=t - .2, gain=.7, dur=1.4); sc.sfx('fruscio', t=t + 1.2, gain=.6)
    sc.cut('free', t=t, eye=(3.6, 1.9, 8.6), at=(-1.4, 1.2, 4.4), eye2=(3.2, 1.85, 8.0), fov=46); sc.wait(2.3)
    R.dice(8, (0, 'free', D(eye=(.55, 1.52, 2.75), at=(-.32, 1.42, 4.22), eye2=(.50, 1.51, 2.9), fov=32, hide=('doom',))), look=False, dopo=.5)
    # he turns. It lasts a second
    t = sc.t; dm.look('valeria:head', t=t, head=1.0); dm.mood('stupore', 1., t=t + .1)
    R.dice(9, (0, 'free', D(eye=(.35, 1.92, 4.45), at=(-.42, 1.88, 2.2), eye2=(.28, 1.91, 4.3), fov=32, hide=('valeria',))), look=False, dopo=.3)
    # ---------------------------------------------------------- the sky falls
    t = sc.t; M['cade'] = t; M['valeria_via'] = t + 1.55; val.mood('paura', 1.5, t=t + .3); val.look((-1.5, 5, 8), t=t + .3, head=.8); val.leave(M['valeria_via'])
    def colonna(C):
        u = C.t - T('cade')
        if not (0 <= u < 3.0): return
        q = np.random.default_rng(3); n = 46; k = float(st_(u / 1.4)); P_ = np.stack([-.3 + q.normal(0, .7, n), 8.0 - 7.2 * k + q.uniform(-.2, 3.0, n) * (1 - .5 * k), 6.9 - 1.5 * k + q.normal(0, .3, n)], 1); fade = float(np.clip(1 - (u - 1.6) / .6, 0, 1))
        FX.cards(C, P_, 1.3, 1.3, FX.SMOKE(C.tt * .7, '#ffffff', '#eef0ff', '#c0c8ec', a=.55 * fade, ink=0.), seed=np.arange(n) * 1.9)
        g = (u - 1.42) / .5
        if 0 <= g <= 1: FX.cards(C, np.array([[-.3, 1.3, 4.3]]), 4.5, 5.5, FX.GLOW('#ffffff', '#dce4ff', .85 * float(np.sin(np.pi * g)), .9))
    sc.draw(colonna); sc.sfx('vento_alto', t=t, gain=.9, dur=1.6); sc.sfx('boato', t=t + 1.35, gain=1.0, seed=5)
    sc.cut('free', t=t, eye=(1.5, 1.6, 2.0), at=(-.45, 1.45, 4.6), eye2=(1.3, 1.6, 2.3), fov=44, hide=('doom', 'magneto')); sc.wait(.7)
    sc.cut('free', t=sc.t, eye=(.15, 1.48, 2.95), at=(-.31, 1.44, 4.22), eye2=(.10, 1.47, 3.15), fov=28, hide=('doom', 'magneto')); sc.wait(.85)
    M['riferma'] = t + 2.4
    sc.cut('free', t=sc.t, eye=(3.6, 1.2, 8.2), at=(-.4, 1.6, 3.2), eye2=(3.3, 1.25, 7.6), fov=46); sc.wait(.8)
    t = sc.t; dm.release(t=t, fade=.35); dm.do('in_ginocchio', t=t, fade=.5, f0=None) if False else dm.at(-.4, 2.6, 8, t=t + .05, do='in_ginocchio'); dm.look((-.3, 1.0, 4.4), t=t, head=1.0); dm.mood('triste', 1., t=t)
    dm.reach('R', (-.52, 1.02, 3.55), t=t + .1, dur=200, fade=.45, point=(-.1, -.1, 1), palm=(0, -.4, 1)); dm.reach('L', (.16, 1.75, 2.8), t=t + .1, dur=200, fade=.45, point=(.2, 1, .3), palm=(0, 1, .2))
    mg.turn(350, t=t, fade=.3); mg.look((-.4, 14, 4), t=t, head=1.0); mg.mood('sforzo', 1., t=t)
    for S_, sg in (('R', -1), ('L', 1)): mg.reach(S_, (1.7 - sg * .46, 2.12, 3.75), t=t + .5, dur=200, fade=.6, point=(-sg * .15, 1, .1), palm=(0, .2, 1))
    sc.sfx('tonfo', t=t + .25, gain=.7); sc.sfx('metallo_vibra', t=t + 1.0, gain=.9); sc.sfx('cuore', t=t + .6, gain=.6)
    sc.cut('free', t=t, eye=(1.5, .95, 5.5), at=(-.35, .95, 2.85), eye2=(1.3, .98, 5.2), fov=42, hide=('magneto',)); sc.wait(2.6)
    sc.cut('free', t=sc.t, eye=(-7.6, 3.4, 12.6), at=(1.0, 3.2, -1.0), eye2=(-6.8, 3.2, 11.6), fov=52); sc.sfx('metallo_vibra', t=sc.t, gain=.7, seed=4); sc.wait(2.8)
    st_o.go((4.2, 5.6), t=sc.t - 2.2, speed=1.8, yaw=300, end='fermo'); st_o.look('magneto:head', t=sc.t); mg.look('storm:head', t=sc.t, head=.8); st_o.mood('triste', .7, t=sc.t)
    R.dice(10, (0, 'magneto', 24, 'cu', D(push=.06, hide=('storm', 'doom'))), look=False, dopo=1.0)
    return R.fine(.4, 1.2)
