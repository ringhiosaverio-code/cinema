"""903 — uno in più. Tre fogli con lo stesso risultato; intorno a una donna la luce si piega, e un uomo si ricorda di una cucina"""
from ink.regista import *; from ink.ep2i import *

def scene():
    to = Camera('torre'); lu = Luce(); R = Regia(903, to, None, ['vento .05'], 'quiete9', dentro=.6, side=1, far=2.8); sc, M = R.sc, R.M; sc.saldo = 1; D = dict; R.fov_ = dict(cu=30, mcu=38, ms=46); V = V3
    T = lambda k: M.get(k, 1e9)
    re, su, em = R.cast('reed -.6 -3.45 180 fermo +no; sue 3.6 -.8 80 fermo +no; emerald .3 2.2 184 fermo +no')
    dm = sc.role('doom', at=(-2.4, 5.6), yaw=180, do='solenne', talk=(('parla4',), .0)); dm.leave(0)
    re.mood('serio', .8, t=-1); su.mood('triste', .6, t=-1); em.mood('calmo', .8, t=-1)
    su.look((8, 1.6, -.6), t=-1, head=.6); em.look('reed:head', t=-1, head=.8); re.look((-.6, 1.6, -4.4), t=-1, head=.5)
    M.update(piega=1e9, gesso=0., polvere=1e9, fine_scrive=4.0)
    # the door, the sheets, the chalk
    porta = join([box(1.4, 2.4, .10, (-2.4, 0, 6.02))] + [box(.12, 2.55, .16, (-2.4 + a * .76, 0, 5.98)) for a in (-1, 1)] + [box(1.64, .12, .16, (-2.4, 2.45, 5.98))])
    sc.draw(lambda C: C.sc.stage is to and C.pg.draw(porta, mat('wood', '#5a3c28', '#3c261a', p=(.12, 0, .9, .004), rim=0)))
    foglio = once('foglio903', lambda: join([box(.21, .002, .29, (0, .0, 0)), box(.21, .002, .29, (.035, .006, .012), 8), box(.21, .002, .29, (-.03, .012, -.008), -10)]))
    def fogli(C):
        if C.sc.stage is not to or not C.on('reed'): return
        p = np.asarray(C.hand('reed', 'L'), float)[:3, 3]; C.pg.draw(foglio, mat('flat', '#f8f6ee', '#d0ccc0', two=1, rim=.4), xf=X4(p + [0, .02, -.02]))
        q = np.asarray(C.hand('reed', 'R'), float)[:3, 3]
        if C.t < T('polvere'): C.pg.draw(once('g903', lambda: cyl(.011, .08, (0, -.04, 0), 7)), mat('flat', '#f4f4ec', '#d8d8d0', rim=.6), xf=X4(q + [0, .03, -.03]))
        u = C.t - T('polvere')
        if 0 <= u < 2.0:
            rg = np.random.default_rng(3); n = 130; P_ = q + np.stack([rg.normal(0, .045, n) * (1 + u), -rg.uniform(0, 1, n) * .9 * u * u - .02, rg.normal(0, .045, n) * (1 + u)], 1)
            FX.cards(C, P_, .016, .016, FX.SMOKE(C.tt, '#ffffff', '#e0e0d8', '#c0c0b8', a=.8 * float(np.clip(1 - u / 2, 0, 1)), ink=0.), seed=np.arange(n) * 1.3)
    sc.draw(fogli)
    def piega(C):
        if C.sc.stage is not to or not C.on('sue'): return
        a = float(st_((C.t - T('piega')) / 1.2)) * float(C.t < T('piega_fine'))
        if a <= 0: return
        h = C.ev['sue']['X'][C.i][I['low']]; d = (np.asarray(C.eye) - h) * [1, 0, 1]; d = d / max(1e-6, np.linalg.norm(d)); c = h + d * .24 + [0, .10, 0]; FX.cards(C, np.array([c - d * .03]), .42, .42, FX.GLOW('#d8ecff', '#4a98ff', .16 * a, .6)); yaw = float(np.degrees(np.arctan2(d[0], d[2])))
        th = np.linspace(0, 2 * np.pi, 49); ct, sn = np.cos(np.radians(yaw)), np.sin(np.radians(yaw))
        for k in range(3): # thin ripples, as if the air bent there
            w = (C.tt * .45 + k / 3) % 1; q = (.07 + .22 * w) * (1 + .05 * np.sin(3 * th + C.tt * 2 + k)); P_ = c + np.c_[q * np.cos(th) * ct, q * np.sin(th), -q * np.cos(th) * sn]
            C.pg.draw(rope(list(P_), .0016 + .0045 * a * (1 - w), 6), mat('light', '#8fc8ff', glow=.55 * a * (1 - w) + .1, line=0))
    sc.draw(piega)
    scrive = lambda a, b: [re.reach('R', (-.95 + .09 * i + .03 * (i % 2), 1.72 - .025 * (i % 3), -4.28), t=a + .3 * i, dur=.45, fade=.18, point=(0, .2, -1), palm=(0, -1, 0)) for i in range(int((b - a) / .3))]
    re.reach('L', (-.52, 1.18, -3.66), t=-1, dur=300, fade=.01, point=(.2, 0, -1), palm=(0, 1, 0))
    # ---------------------------------------------------------- the morning's figure
    scrive(.1, 2.6); sc.cut('free', t=0, eye=(2.3, 2.0, 1.6), at=(-.4, 1.5, -3.6), eye2=(1.9, 1.95, .9), fov=46); [sc.sfx('gessetto', t=.3 + .5 * i, gain=.45, seed=i) for i in range(5)]; sc.wait(3.0)
    R.dice(1, (0, 'emerald', 190, 'cu', D(push=.04)), look=False, dopo=.3)
    re.turn(12, t=sc.t - .3, fade=.6); re.reach('R', (-.55, 1.02, -3.25), t=sc.t - .3, dur=300, fade=.4, point=(.2, -.3, 1), palm=(-1, 0, 0)); re.reach('L', (-.42, 1.25, -3.08), t=sc.t - .3, dur=300, fade=.4, point=(-.3, .2, 1), palm=(0, 1, 0))
    re.look((-.45, 1.2, -3.0), t=sc.t, head=.5); re.mood('stupore', .5, t=sc.t)
    R.dice(2, (0, 'reed', 18, 'cu', D(push=.06)), look=False, dopo=.35)
    R.dice(3, (0, 'emerald', 172, 'cu', D(push=.05)), look=False, dopo=.2)
    t = sc.t; em.go((-1.4, 4.6), (-2.4, 7.0), t=t, speed=1.3, end=None); em.look((-2.4, 1.4, 7), t=t); em.leave(t + 3.0); sc.sfx('passi_corsa', t=t + .2, gain=.12, dur=2.2)
    sc.cut('free', t=t, eye=(2.6, 1.9, -1.6), at=(-1.6, 1.2, 4.6), eye2=(2.4, 1.9, -1.4), fov=48); sc.wait(2.4)
    re.turn(180, t=sc.t - .5, fade=.6); re.release(t=sc.t - .4, fade=.3); re.reach('L', (-.52, 1.18, -3.66), t=sc.t, dur=300, fade=.4, point=(.2, 0, -1), palm=(0, 1, 0)); scrive(sc.t + .3, sc.t + 2.1)
    sc.cut('free', t=sc.t, eye=(1.0, 1.75, -1.7), at=(-.7, 1.6, -4.3), eye2=(.85, 1.72, -1.95), fov=36); [sc.sfx('gessetto', t=sc.t + .4 + .45 * i, gain=.45, seed=9 + i) for i in range(4)]; sc.wait(2.2)
    # ---------------------------------------------------------- the light bends around her
    t = sc.t; su.reach('R', (3.80, 1.06, -.73), t=t, dur=300, fade=.8, point=(0, -.2, -1), palm=(-1, 0, 0)); M['piega'] = t + .8
    sc.cut('free', t=t, eye=(4.2, 1.42, 1.5), at=(3.6, 1.26, -.8), eye2=(4.18, 1.38, 1.25), fov=55); sc.sfx('metallo_vibra', t=t + .9, gain=.25, seed=4); sc.wait(3.4)
    t = sc.t; re.release(t=t, fade=.3); re.turn(70, t=t, fade=.6); re.look('sue:head', t=t + .2, head=1.0); re.mood('stupore', .9, t=t + .3)
    sc.cut('cu', 'reed', az=78, t=t, push=.09, fov=28); sc.sfx('cuore', t=t + .7, gain=.6); sc.wait(1.8)
    # a wedding, a kitchen, a child with a jar, two cloaks buttoned wrong
    sc.su(lu); t = sc.t
    for r in (re, su): r.leave(t)
    r2 = sc.role('reed', alias='sposo', at=(-.36, 0), yaw=90, do='fermo', talk=(('parla1',), .0)); s2 = sc.role('sue', alias='sposa', at=(.36, 0), yaw=270, do='fermo', talk=(('parla1',), .0)); fr = sc.role('franklin', at=(3.0, .2), yaw=8, do='fermo', talk=(('parla1',), .0))
    for r in (r2, s2, fr): r.leave(0)
    r2.enter(t); s2.enter(t); fr.enter(t); r2.look('sposa:head', t=t, head=1.0); s2.look('sposo:head', t=t, head=1.0); r2.mood('sorriso', 1., t=t); s2.mood('sorriso', 1., t=t); fr.mood('sorriso', .9, t=t); fr.look((3.3, 1.2, 3), t=t, head=.7)
    for r, sg in ((r2, -1), (s2, 1)):
        for S_ in ('R', 'L'): r.reach(S_, (sg * .05, 1.12, .09 if (S_ == 'L') == (sg < 0) else -.09), t=t, dur=30, fade=.01, point=(-sg, .1, 0), palm=(0, 1 if sg < 0 else -1, 0))
    for S_, q in (('R', -1), ('L', 1)): fr.reach(S_, (3.0 + q * .10, .86, .45), t=t, dur=30, fade=.01, point=(-q * .6, 0, 1), palm=(-q, 0, 0))
    vaso = once('vaso903', lambda: cyl(.085, .18, (0, -.09, 0), 18)); coper = once('cop903', lambda: cyl(.09, .03, (0, .09, 0), 18))
    sc.draw(lambda C: C.sc.stage is lu and C.on('franklin') and (C.pg.draw(vaso, mat('flat', '#d8f2f8', '#9cc8d8', rim=1.), xf=X4((3.02, .88, .46))), C.pg.draw(coper, mat('flat', '#c8503c', '#8a2c22', rim=.5), xf=X4((3.02, .88, .46)))))
    def mantelli(C):
        if C.sc.stage is not lu: return
        for x, col, col2, storto in ((-3.4, '#2a5ab8', '#1a3a80', 8), (-2.6, '#b83040', '#801c28', -6)):
            C.pg.draw(once('palo903', lambda: join([cyl(.02, 1.25, (0, 0, 0), 8), rope([(-.22, 1.22, 0), (0, 1.27, 0), (.22, 1.22, 0)], .016, 6)])), mat('wood', '#8a6a4c', '#624632', p=(.12, 0, .9, .004), rim=0), xf=X4((x, 0, 0)))
            C.pg.draw(once('mant903', lambda: turned([(.30, .35), (.26, .70), (.22, 1.05), (.20, 1.22), (.06, 1.27)], (0, 0, 0), 26)), mat('flat', col, col2, rim=.6, two=1), xf=X4((x, 0, 0)))
            for i in range(4): C.pg.draw(once('bott903', lambda: cyl(.022, .012, (0, 0, 0), 10)), mat('metal', '#c8a050', '#fff0b0', '#e0c070', '#5a3c10', p=(.3, .9, .4, 0, 0)), xf=X4((x + (.035 if i > 0 else -.02) + storto * .002 * i, 1.12 - .14 * i - (.06 if i > 0 else 0), .225 + .02 * i), 0, RX(90)))
    sc.draw(mantelli)
    cuc = once('cucina903', lambda: (join([box(3.2, .90, .55, (.6, 0, -1.3))] + [box(.9, .75, .32, (x, 1.75, -1.42)) for x in (-.3, .7, 1.7)]), box(3.3, .05, .62, (.6, .90, -1.3)), join([cyl(.13, .18, (x, .95, -1.25), 16) for x in (-.4, .05)] + [cyl(.06, .26, (x, .95, -1.3), 12) for x in (1.2, 1.38, 1.56)])))
    sc.draw(lambda C: C.sc.stage is lu and C.t < M.get('mant', 1e9) and (C.pg.draw(cuc[0], mat('wood', '#c89868', '#96704a', p=(.1, 0, .9, .004), rim=0)), C.pg.draw(cuc[1], mat('flat', '#f2ece0', '#c8c0b0', rim=0)), C.pg.draw(cuc[2], mat('flat', '#c8503c', '#8a2c22', rim=.5))))
    sc.cut('free', t=t, eye=(.0, 1.55, 2.4), at=(.0, 1.44, 0), eye2=(.15, 1.55, 2.15), fov=37, hide=('franklin',)); [sc.sfx('goccia', t=t + .1 + 1.15 * i, gain=.3, seed=i) for i in range(3)]; sc.wait(1.25)
    sc.cut('free', t=sc.t, eye=(3.45, 1.15, 2.1), at=(3.0, .95, .25), eye2=(3.3, 1.12, 1.85), fov=36, hide=('sposo', 'sposa')); sc.wait(1.15)
    M['mant'] = sc.t; sc.cut('free', t=sc.t, eye=(-3.0, 1.2, 3.0), at=(-3.0, .92, 0), eye2=(-3.0, 1.18, 2.7), fov=36, hide=('sposo', 'sposa', 'franklin')); sc.wait(1.2)
    sc.su(None); t = sc.t
    for r in (r2, s2, fr): r.leave(t)
    re.enter(t); su.enter(t); re.mood('triste', 1., t=t); su.look('reed:head', t=t + .3, head=.9)
    R.dice(4, (0, 'reed', 82, 'cu', D(push=.07)), look=False, dopo=.5)
    su.turn(292, t=sc.t - .5, fade=.6); su.release(t=sc.t - .6, fade=.4); su.mood('paura', .6, t=sc.t)
    R.dice(5, (0, 'sue', 296, 'cu', D(push=.05)), look=False, dopo=.5)
    # ---------------------------------------------------------- the door
    t = sc.t; M['piega_fine'] = t; dm.enter(t + .3); dm.go((-2.0, 3.0), (-1.4, .4), t=t + .35, speed=1.7, yaw=170, end='solenne'); sc.sfx('porta', t=t + .15, gain=.8); re.turn(180, t=t + .5, fade=.5); re.look((-.6, 1.7, -4.4), t=t + .6, head=.6); re.mood('paura', .7, t=t + .2); su.turn(84, t=t + .7, fade=.6); su.look((8, 1.6, -.6), t=t + .8, head=.6)
    re.reach('R', (-.7, 1.70, -4.28), t=t + 1.5, dur=300, fade=.6, point=(0, .2, -1), palm=(0, -1, 0))
    sc.cut('free', t=t, eye=(1.7, 1.75, -3.3), at=(-2.2, 1.45, 3.4), eye2=(1.55, 1.73, -3.0), fov=44); sc.wait(3.1)
    dm.look('reed:head', t=sc.t, head=.9)
    R.dice(6, (0, 'doom', 188, 'cu', D(push=.05, hide=('reed',))), look=False, dopo=.6)
    re.turn(2, t=sc.t - .4, fade=.6); re.release(t=sc.t - .5, fade=.4); re.look('doom:head', t=sc.t - .2, head=1.0); re.mood('calmo', .8, t=sc.t)
    re.reach('R', (-.30, 1.02, -3.28), t=sc.t - .4, dur=300, fade=.5, point=(.1, -.2, 1), palm=(-1, 0, 0))
    R.dice(7, (0, 'reed', 6, 'cu', D(push=.04)), look=False, dopo=.6)
    t = sc.t; dm.mood('dubbio', .8, t=t); sc.cut('cu', 'doom', az=196, t=t, push=.07, fov=28, hide=('reed',)); sc.wait(2.0)
    t = sc.t; dm.go((-2.0, 3.0), (-2.4, 7.0), t=t, speed=1.6, end=None); dm.leave(t + 3.2); sc.sfx('passi_corsa', t=t + .2, gain=.14, dur=2.4); sc.sfx('porta', t=t + 2.9, gain=.7)
    sc.cut('free', t=t, eye=(1.7, 1.75, -3.3), at=(-2.2, 1.3, 3.0), eye2=(1.6, 1.74, -3.2), fov=44); sc.wait(3.2)
    t = sc.t; M['polvere'] = t + .7; re.mood('duro', 1., t=t + .4); re.hands(None, 'presa', t=t)
    re.reach('R', (-.34, 1.12, -3.22), t=t, dur=300, fade=.5, point=(.1, .1, 1), palm=(-1, 0, 0))
    sc.cut('free', t=t, eye=(-1.05, 1.34, -2.25), at=(-.36, 1.08, -3.25), eye2=(-.97, 1.31, -2.37), fov=36); sc.sfx('crepa', t=t + .7, gain=.55); sc.wait(2.8)
    return R.fine(.4, 1.0)
