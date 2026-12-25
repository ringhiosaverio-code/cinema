"""802 — lato dispari. Un ponte di ferro sul bianco, una classe in fila per due, e un uomo che regala un'intera classe perché non può portarla dove va"""
from ink.regista import *; from ink.ep2i import *

def scene():
    po = Ponte(); ct = Corte(); au = Aula(); R = Regia(802, po, None, ['vento_alto .22'], 'lato_dispari', dentro=.0, side=1, far=3.0); sc, M = R.sc, R.M; sc.saldo = 1; D = dict; R.fov_ = dict(cu=30, mcu=38, ms=46); V = V3
    T = lambda k: M.get(k, 1e9)
    M.update(salta=1e9, fili=1e9, piove=1e9, giu=1e9, aula=1e9)
    ct.cielo_y = lambda t: 7.4
    ct.taglio = lambda t: 1.
    ct.cima = lambda t: False
    giu = lambda t: (0. if t < T('salta') else .55 * float(st_((t - T('salta')) / .7))) + (0. if t < T('giu') else 7.5 * float(st_((t - T('giu')) / 8.0)))
    po.giu = giu; po.storto = lambda t: 0. if t < T('salta') else 7. * float(st_((t - T('salta')) / .8)) * (1 - .5 * float(st_((t - T('giu')) / 3.)))
    po.trema = lambda t: 1. if t < T('salta') else 2.4
    # ---------------------------------------------------------- the class, two by two, and the teacher last
    nomi = ('bimbo', 'bimba', 'helios-7k', 'helios-12k', 'doomstadt-5k')
    kids = []
    for i in range(12):
        x, z = (-.42 if i % 2 == 0 else .42), 5.6 - 1.05 * (i // 2)
        k = sc.role(nomi[i % 5], alias=nomi[i] if i < 2 else f'k{i}', at=(x, z), yaw=0, do='fermo', talk=(('parla1',), .0)); k.mood('paura', .7, t=-1); kids.append(k)
    bo, ba = kids[0], kids[1]
    ma = sc.role('maestro', at=(.0, -2.4), yaw=0, do='fermo', talk=(('parla2',), .0)); ma.mood('calmo', .8, t=-1)
    pa = sc.role('parker.volto', alias='parker', at=(.75, 17.2), yaw=184, do='fermo', talk=(('parla3',), .0))
    fi = sc.role('filo.volto', alias='filo', at=(-.75, 17.3), yaw=176, do='fermo', talk=(('parla3',), .0))
    pa.look((0, 0, 0), t=0); fi.look((0, 0, 0), t=0); pa.mood('paura', .8, t=-1); fi.mood('paura', .8, t=-1)
    start = [(-.42 if i % 2 == 0 else .42, 5.6 - 1.05 * (i // 2)) for i in range(12)]; start[0] = (.42, -1.2); start[1] = (-.42, 5.6)
    for i, k in enumerate(kids):
        x, z = start[i]; k.at(x, z, 0, t=0); k.go((x, 17.6 if i else 19.0), (x * 5, 19.5 + .25 * i), t=.05 + .06 * (i % 4), speed=.85, end='fermo')
    ma.go((0, 4.6), t=.3, speed=.55, end='fermo'); bo.look('maestro:head', t=1.0, head=1.0)
    sc.cut('free', t=0, eye=(10.5, 2.6, -4.5), at=(.0, .1, 4.5), eye2=(9.6, 2.5, -3.2), fov=50); sc.sfx('metallo_vibra', t=.4, gain=.8); sc.sfx('passi_corsa', t=.2, gain=.18, dur=3.0); sc.wait(2.6)
    R.dice(1, (0, 'maestro', 14, 'cu', D(push=.04)), look=False, dopo=.15)
    R.dice(2, (0, 'free', D(eye=(-.55, 1.55, 3.6), at=(.42, 1.12, 1.6), eye2=(-.5, 1.5, 3.7), fov=40)), look=False, dopo=.2)
    sc.cut('free', t=sc.t, eye=(-2.6, 1.3, 7.6), at=(.2, .2, 5.0), eye2=(-2.5, 1.2, 7.9), fov=46); sc.sfx('metallo_vibra', t=sc.t, gain=.7, seed=2); sc.wait(1.6)
    pa.look('filo:head', t=sc.t - .2, head=.8)
    R.dice(3, (0, 'parker', 196, 'cu', D(push=.04, hide=('filo',))), look=False, dopo=.35)
    # ---------------------------------------------------------- Avalon: the castle is empty
    sc.su(ct); t = sc.t; M['avalon'] = t
    for r in (*kids, ma, pa, fi): r.leave(t)
    mg = sc.role('magneto', at=(0, 1.0), yaw=20, do='solenne', talk=(('parla4',), .0)); mg.leave(0); mg.enter(t); mg.mood('stanco', 1., t=t); mg.look((-.6, 9, 4), t=t, head=.8)
    def braccio(S_, sg, t_, dur=300.):
        c, s_ = np.cos(np.radians(20)), np.sin(np.radians(20)); mg.reach(S_, (sg * .46 * c + .10 * s_, 2.12, 1.0 - sg * .46 * s_ + .10 * c), t=t_, dur=dur, fade=.5, point=(.15 * sg, 1, .1), palm=(.0, .2, 1.))
    braccio('R', -1, t - .7); braccio('L', 1, t - .7)
    ro = sc.role('rogue', at=(6.0, 4.6), yaw=236, do='fermo', talk=(('parla2',), .0)); ro.leave(0); ro.enter(t); ro.mood('triste', .8, t=t)
    sc.cut('free', t=t, eye=(-5.6, 3.6, 11.0), at=(.8, 1.8, .5), eye2=(-5.0, 3.3, 10.2), fov=50); sc.sfx('metallo_vibra', t=t + .2, gain=.9, seed=3); ro.go((.95, 2.1), t=t + .2, speed=2.6, gait='corsa', yaw=216, end='fermo'); ro.look('magneto:head', t=t); sc.sfx('passi_corsa', t=t + .3, gain=.5, dur=1.8); sc.wait(2.6)
    mg.look('rogue:head', t=sc.t - .2, head=.7)
    R.dice(4, (0, 'rogue', 214, 'cu', D(push=.04, hide=('magneto',))), look=False, dopo=.2)
    R.dice(5, (0, 'magneto', 34, 'cu', D(push=.06, hide=('rogue',))), look=False, dopo=.2)
    R.dice(6, (0, 'free', D(eye=(-1.0, 1.56, 2.3), at=(.95, 1.36, 2.1), eye2=(-.9, 1.55, 2.3), fov=34, hide=('magneto',))), look=False, dopo=.2)
    mg.look((0, 9, 3), t=sc.t, head=.6)
    R.dice(7, (0, 'magneto', 14, 'cu', D(push=.08, hide=('rogue',))), look=False, dopo=.35)
    # the glove, with his teeth
    t = sc.t; M['guanto'] = t; mg.look('rogue:head', t=t, head=.9)
    mg.reach('L', (.08, 1.47, 1.23), t=t, dur=1.1, fade=.45, point=(-.4, .6, -.3), palm=(0, 0, -1))
    sc.cut('free', t=t, eye=(-1.25, 1.75, 2.9), at=(0, 1.66, 1.05), eye2=(-1.12, 1.74, 2.75), fov=34, hide=('rogue',)); sc.sfx('fruscio', t=t + .6, gain=.8); sc.wait(1.35)
    t = sc.t; mg.reach('L', (.45, 1.36, 1.52), t=t, dur=300, fade=.5, point=(.6, 0, .75), palm=(0, 1, 0)); ro.look((.42, 1.36, 1.52), t=t + .2, head=1.0); ro.mood('paura', .9, t=t + .3)
    sc.cut('free', t=t, eye=(2.5, 1.55, .2), at=(.35, 1.45, 1.65), eye2=(2.35, 1.53, .35), fov=38); sc.wait(1.3)
    R.dice(8, (0, 'rogue', 250, 'cu', D(push=.04, hide=('magneto',))), look=False, dopo=.25)
    ro.look('magneto:head', t=sc.t)
    R.dice(9, (0, 'magneto', 352, 'cu', D(push=.07, hide=('rogue',))), look=False, dopo=.4)
    # she takes the hand
    t = sc.t; M['presa'] = t + .9; ro.reach('R', (.50, 1.40, 1.55), t=t, dur=300, fade=.9, point=(-.7, 0, -.7), palm=(0, -1, 0)); ro.mood('triste', 1., t=t)
    sc.cut('free', t=t, eye=(1.75, 1.6, .6), at=(.45, 1.36, 1.55), eye2=(1.35, 1.52, .9), fov=30)
    def tocco(C):
        u = (C.t - T('presa')) / .9
        if 0 <= u <= 1: FX.cards(C, np.array([[.45, 1.37, 1.54]]), .9 + 3.5 * u * u, .9 + 3.5 * u * u, FX.GLOW('#fff4d8', '#ffc060', .95 * u, .8))
    sc.draw(tocco); sc.sfx('cuore', t=t + .7, gain=.8); sc.wait(1.85)
    # ---------------------------------------------------------- the memory
    sc.su(au); t = sc.t; M['aula'] = t; seduti = []; mg.leave(t); ro.leave(t)
    for i, (x, z) in enumerate(au.BANCHI):
        if i in (3, 8): continue
        k = sc.role(nomi[(i * 2 + 1) % 5], alias=f'al{i}', at=(x, z), yaw=180, do='fermo', talk=(('parla1',), .0)); k.leave(0); k.enter(t); k.air = True
        k.at(x, z + .04, 180, t=t, y=.46 - sedile(k.b), do='seduto'); k.mood(('sorriso', 'calmo', 'paura', 'ride', 'serio')[i % 5], .8, t=t); k.look((0, 1.6, -4.4), t=t, head=.6); seduti.append((i, k))
    di = dict(seduti)
    sc.cut('free', t=t, eye=(2.9, 2.5, -4.2), at=(-.5, .7, .4), eye2=(2.2, 2.3, -3.9), fov=52); sc.sfx('gessetto', t=t + .3, gain=.3); sc.wait(1.5)
    di[5].look((3.0, 2.2, -1.0), t=sc.t, head=.9); di[1].look('al2:head', t=sc.t + .8, head=1.0)
    R.dice(10, (0, 'free', D(eye=(-.2, 1.25, -2.9), at=(-.7, .92, .1), eye2=(-.3, 1.23, -2.6), fov=36)), (.34, 'free', D(eye=(.0, 1.2, -1.2), at=(2.3, .92, 1.6), eye2=(.2, 1.2, -1.0), fov=32)), (.68, 'free', D(eye=(3.0, 1.45, -2.0), at=(1.9, .88, -3.2), eye2=(2.75, 1.38, -2.3), fov=32)), look=False, dopo=.5)
    # ---------------------------------------------------------- now they are comfortable; and the metal of a whole country falls
    sc.su(ct); t = sc.t; [k.leave(t) for _, k in seduti]; mg.enter(t); ro.enter(t); mg.mood('stanco', 1., t=t); mg.look('rogue:head', t=t, head=.8); ro.mood('triste', 1., t=t)
    R.dice(11, (0, 'magneto', 354, 'cu', D(push=.07, hide=('rogue',))), look=False, dopo=.5)
    t = sc.t; M['piove'] = t + .25; mg.release(t=t + .2, fade=.9); ro.release(t=t + .5, fade=.8); mg.at(0, 1.0, 20, t=t + .35, do='in_ginocchio'); mg.look((0, 0, 2), t=t + .4, head=.9); ro.look('magneto:head', t=t + .6)
    q = np.random.default_rng(9); NP = 190; P0 = np.stack([q.uniform(-11, 11, NP), q.uniform(5.0, 12.0, NP), q.uniform(-13, 9, NP)], 1); tipo = q.integers(0, 3, NP); rot = q.uniform(-3, 3, (NP, 2)); dl = q.uniform(0, 1.6, NP)
    pezzi = [once('p802_a', lambda: box(.55, .05, .12, (0, -.025, 0))), once('p802_b', lambda: rope([(.16 * np.cos(a), 0, .16 * np.sin(a)) for a in np.linspace(0, 6.3, 13)], .028, 6)), once('p802_c', lambda: box(.20, .14, .03, (0, -.07, 0)))]
    def pioggia(C):
        u = C.t - T('piove')
        if u < 0 or u > 6 or C.t >= T('salta') - .45: return
        IRON = mat('metal', '#6a707c', '#d8e0ec', '#98a0ae', '#22242c', p=(.35, .8, .35, 0, 0), rim=.5)
        for i in range(NP):
            a = max(0., u - dl[i]); y = P0[i, 1] - 4.9 * a * a; fermo = y <= .05; a_ = min(a, np.sqrt(max(P0[i, 1] - .05, 0) / 4.9))
            C.pg.draw(pezzi[tipo[i]], IRON, xf=Y4((P0[i, 0], max(y, .05), P0[i, 2]), rot[i, 0] * 3, RZ(0 if fermo else rot[i, 1] * a_ * 90)))
    sc.draw(pioggia); sc.sfx('tonfo', t=t + .5, gain=.6)
    for j in range(16): sc.sfx('metallo_taglio' if j % 3 == 0 else 'ferro_stretto', t=t + 1.0 + .13 * j, gain=.42, seed=j)
    sc.cut('free', t=t, eye=(-6.8, 2.6, 9.6), at=(.5, 1.9, -1.0), eye2=(-6.4, 2.4, 9.1), fov=54); sc.wait(2.5)
    # ---------------------------------------------------------- on the bridge, the same instant: the bolts
    sc.su(po); t = sc.t; M['salta'] = t + .45; M['fili'] = t + 1.15
    mg.leave(t); ro.leave(t); ma.enter(t); pa.enter(t); fi.enter(t)
    ult = sc.role('bimba', alias='ultima', at=(0, 12.0), yaw=0, do='fermo', talk=(('parla1',), .0)); ult.leave(0); ult.enter(t); ult.mood('paura', 1., t=t); ult.air = True
    qb = np.random.default_rng(4); BP = np.array([(sg * 1.18, -.2, z) for sg in (1, -1) for z in np.arange(-8, 12, 1.0)], float); BV = np.stack([np.sign(BP[:, 0]) * qb.uniform(1, 3.5, len(BP)), qb.uniform(1.0, 4.5, len(BP)), qb.uniform(-1, 1, len(BP))], 1); bd = qb.uniform(0, .5, len(BP))
    bul = once('bul802_', lambda: cyl(.075, .13, (0, -.065, 0), 8))
    def bulloni(C):
        u = C.t - T('salta')
        if u < 0 or u > 3: return
        m_ = mat('metal', '#8a7a5a', '#f0e0b0', '#b0a070', '#3a3020', p=(.3, .9, .4, 0, 0))
        for p, v, d in zip(BP, BV, bd):
            a = u - d
            if a > 0: C.pg.draw(bul, m_, xf=Y4(p + v * a + [0, -4.9 * a * a, 0], 0, RZ(a * 700)))
    sc.draw(bulloni)
    sc.cut('free', t=t, eye=(3.4, .5, 4.6), at=(.6, -.3, .4), eye2=(3.1, .5, 4.2), fov=48); [sc.sfx('crepa', t=t + .45 + .09 * j, gain=.6, seed=j) for j in range(7)]; sc.sfx('boato', t=t + .7, gain=.7); sc.wait(1.15)
    # three threads, three men
    ma.at(.42, .0, 90, t=t, y=-3.25); ma.air = True
    ma.piede('R', (1.17, -2.98, -.14), t=t, dur=300); ma.piede('L', (1.17, -2.72, .16), t=t, dur=300)
    pa.at(.75, 16.7, 186, t=t); fi.at(-.75, 16.8, 174, t=t)
    for r, x in ((pa, .75), (fi, -.75)):
        r.reach('R', (x - .12, 1.22, 16.22), t=t, dur=300, fade=.01, point=(0, -.2, -1), palm=(0, -1, 0)); r.reach('L', (x + .12, 1.14, 16.34), t=t, dur=300, fade=.01, point=(0, -.2, -1), palm=(0, -1, 0)); r.lean(-10, t=t, fade=.01) if hasattr(r, 'lean') else None
    for S_, dx in (('R', -.06), ('L', .06)): ma.reach(S_, (.14 + dx * .5, -1.36, .0 + dx * 2.2), t=t, dur=300, fade=.01, point=(-.3, 1, 0), palm=(1, 0, 0))
    def fili(C):
        u = float(st_((C.t - T('fili')) / .35))
        if u <= 0 or C.t > T('stacca'): return
        d = giu(C.t)
        for who, S_, fine in (('parker', 'R', (.9, -.05 - d, 3.4)), ('filo', 'R', (-.9, -.05 - d, 3.0)), ('maestro', 'R', (-.2, -.45 - d, -1.6))):
            if not C.on(who): continue
            h = np.asarray(C.hand(who, S_), float)[:3, 3]; f = h + (np.array(fine, float) - h) * u
            C.pg.draw(rope([h, (h + f) / 2 + [0, -.04, 0], f], .0065, 5), mat('flat', '#e8e8e4', line=.3, rim=.8))
    sc.draw(fili); M['stacca'] = 1e9; sc.sfx('fruscio', t=t + 1.15, gain=1.0); sc.sfx('metallo_vibra', t=t + 1.5, gain=1.0, seed=5)
    ma.mood('sforzo', 1., t=t); pa.mood('sforzo', 1., t=t); fi.mood('sforzo', 1., t=t); ma.look((.14, -1.0, 0), t=t, head=.8); pa.look((0, -1, 0), t=t); fi.look((0, -1, 0), t=t)
    sc.cut('free', t=sc.t, eye=(9.0, 1.2, 19.5), at=(-.3, -.3, 7.0), eye2=(8.6, 1.2, 19.0), fov=50); sc.wait(1.9)
    sc.cut('free', t=sc.t, eye=(-2.7, -2.5, 2.3), at=(.45, -2.05, .0), eye2=(-2.5, -2.45, 2.1), fov=46, under=True); sc.wait(1.9)
    R.dice(12, (0, 'parker', 160, 'cu', D(push=.05, hide=('filo',))), look=False, dopo=.2)
    ma.look((1.0, -.6, 12), t=sc.t, head=.9)
    R.dice(13, (0, 'free', D(eye=(-.55, -1.75, 1.75), at=(.38, -1.85, .0), eye2=(-.5, -1.75, 1.65), fov=40, under=True)), look=False, dopo=.3)
    fi.mood('paura', 1., t=sc.t)
    R.dice(14, (0, 'filo', 196, 'cu', D(push=.06, hide=('parker',))), look=False, dopo=.25)
    ma.mood('calmo', 1., t=sc.t)
    R.dice(15, (0, 'free', D(eye=(-.2, -1.68, 1.35), at=(.36, -1.76, .0), eye2=(-.18, -1.69, 1.25), fov=34, under=True)), look=False, dopo=.25)
    # the last girl steps on the other bank
    t = sc.t; ult.at(0, 14.2, 0, t=t); ult.go((0, 16.9), t=t, speed=1.35, end='fermo'); ult.ride = lambda tt, t0=t: np.array([[0., -giu(x) * min(1., max(0., (16.2 - 14.2 - 1.35 * (x - t0)) / .6)), 0.] for x in tt])
    sc.cut('free', t=t, eye=(2.4, .55, 17.6), at=(0, .35, 15.7), eye2=(2.2, .5, 17.5), fov=40, hide=('parker', 'filo')); sc.sfx('metallo_vibra', t=t, gain=.6, seed=7); sc.wait(2.1)
    ma.mood('sorriso', .8, t=sc.t)
    R.dice(16, (0, 'free', D(eye=(.0, -1.66, 1.2), at=(.36, -1.74, .0), eye2=(.0, -1.67, 1.1), fov=32, under=True)), look=False, dopo=.6)
    # ---------------------------------------------------------- the two threads let go; the bridge goes down slowly, and he with it, as on the tram
    t = sc.t; M['stacca'] = t + .9; M['giu'] = t + 1.0
    for r in (pa, fi): r.release(t=t + .9, fade=.8); r.mood('triste', 1., t=t + 1.0); r.look((0, -2, 0), t=t + .9)
    sc.cut('free', t=t, eye=(8.2, 1.6, 9.0), at=(.0, -.4, 1.0), eye2=(8.0, 1.5, 8.6), fov=46); sc.sfx('fruscio', t=t + .9, gain=.9); sc.wait(1.3)
    t = sc.t
    ma2 = sc.role('maestro', alias='maestro2', at=(.62, .2), yaw=270, do='fermo', talk=(('parla2',), .0)); ma2.leave(0); ma.leave(t); ma2.enter(t); ma2.air = True
    ma2.ride = lambda tt: np.tile([0., 0., 0.], (len(tt), 1)) - np.stack([0 * tt, np.array([giu(x) for x in tt]), 0 * tt], 1); ma2.mood('calmo', 1., t=t)
    ma2.at(-.82, .2, 270, t=t); ma2.look((-6, -.2, .2), t=t, head=.5)
    ma2.reach('R', (-1.14, 1.04, .42), t=t, dur=1.6, fade=.01, point=(-1, 0, 0), palm=(0, -1, 0)); ma2.reach('L', (-1.14, 1.04, -.02), t=t, dur=1.6, fade=.01, point=(-1, 0, 0), palm=(0, -1, 0))
    sc.sfx('metallo_vibra', t=t, gain=.8, seed=8); sc.sfx('vento_alto', t=t, gain=.6, dur=5.)
    sc.cut('free', t=t, eye=(-4.6, .9, 3.4), at=(-.6, .2, .1), eye2=(-4.8, 1.3, 3.6), at2=(-.6, -.6, .1), fov=42); sc.wait(2.6)
    sc.cut('free', t=sc.t, eye=(-7.5, 4.5, 9.0), at=(-.4, -2.5, .0), eye2=(-7.6, 4.8, 9.2), at2=(-.4, -5.0, .0), fov=46); sc.wait(3.0)
    # ---------------------------------------------------------- the other bank: twelve on the ground, nobody cries
    t = sc.t; M['riva'] = t; ma2.leave(t); ult.leave(t); pa.leave(t); fi.leave(t)
    riva = []
    for i in range(12):
        a = -1.15 + .21 * i; x, z = 3.0 * np.sin(a) * 1.25, 19.2 + 1.9 * np.cos(a) + .35 * (i % 2)
        k = sc.role(nomi[i % 5], alias=f'r{i}', at=(x, z), yaw=180 + np.degrees(np.arctan2(x, z - 17.0)) * -1, do='seduto', talk=(('parla1',), .0)); k.leave(0); k.enter(t); k.air = True; a_ = np.radians(k.yaw if hasattr(k, 'yaw') else 180); fw = np.array([np.sin(a_), 0, np.cos(a_)]); sd = np.array([np.cos(a_), 0, -np.sin(a_)]); k.at(x, z, None, t=t, y=.11 - sedile(k.b), do='seduto'); [k.piede(S_, tuple(np.array([x, .07, z]) + fw * (.50 * k.b.leg / .95) + sd * g), t=t, dur=300) for S_, g in (('R', -.11), ('L', .11))]; k.mood('triste', .9, t=t); k.look((0, .3, 17.0), t=t, head=.7); riva.append(k)
    ragazza, ragazzo = riva[5], riva[6]
    wm = sc.role('deadpool', alias='maschera', at=(-1.7, 19.6), yaw=150, do='fermo', talk=(('parla2',), .0)); wm.leave(0); wm.enter(t)
    wm.look('r5:head', t=t + .5, head=1.0)
    sc.cut('free', t=t, eye=(4.6, 2.6, 15.6), at=(-.1, .4, 20.2), eye2=(4.0, 2.4, 15.9), fov=50); sc.wait(2.6)
    a17 = sc.say('802.17', gest=0, look=False); sc.lines[-1]['also'] = ('r5',); ragazza.mood('triste', 1., t=a17['t0'])
    sc.cut('cu', 'r5', az=190, t=a17['t0'] - .06, push=.05, fov=30); sc.t = a17['t1'] + .5
    t = sc.t; wm.reach('R', (-1.66, 1.68, 19.55), t=t, dur=1.0, fade=.4, point=(.2, 1, 0), palm=(-.6, 0, .4)); wm.reach('L', (-1.80, 1.68, 19.40), t=t, dur=1.0, fade=.4, point=(-.2, 1, 0), palm=(.6, 0, -.4))
    sc.cut('cu', 'maschera', az=165, t=t, push=.04, fov=34, hide=('r3', 'r4')); sc.sfx('fruscio', t=t + .5, gain=.7); sc.wait(1.15)
    t = sc.t; wm.leave(t); wv = sc.role('deadpool.volto', alias='wade', at=(-1.7, 19.6), yaw=150, do='fermo', talk=(('parla2',), .0)); wv.leave(0); wv.enter(t); wv.mood('triste', .8, t=t); wv.look('r5:head', t=t, head=1.0)
    R.dice(18, (0, 'wade', 160, 'cu', D(push=.06)), look=False, dopo=.4)
    ragazzo.look((-1.7, 1.0, 19.6), t=sc.t, head=.4)
    a19 = sc.say('802.19', gest=0, look=False); sc.lines[-1]['also'] = ('r6',); ragazzo.mood('stupore', .8, t=a19['t0']); sc.cut('cu', 'r6', az=196, t=a19['t0'] - .06, push=.04, fov=30); sc.t = a19['t1'] + .3
    wv.look('r6:head', t=sc.t, head=1.0); wv.mood('mezzo', .7, t=sc.t)
    R.dice(20, (0, 'wade', 168, 'cu', D(push=.06)), look=False, dopo=1.0)
    sc.cut('free', t=sc.t, eye=(-4.4, 2.2, 23.4), at=(.0, .4, 18.0), eye2=(-4.6, 2.6, 23.8), fov=48); sc.wait(2.2)
    return R.fine(.4, 1.2)
