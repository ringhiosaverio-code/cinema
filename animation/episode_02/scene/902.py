"""902 — due mani. Un chirurgo restituisce le mani perfette; e in una strada sempre uguale una donna spegne la radio"""
from ink.regista import *; from ink.ep2b import Villette, _B; from ink.ep2i import *; from ink.build import prism

def scene():
    ch = Camera('chirurgo'); vil = Villette(); R = Regia(902, ch, None, ['vento .06'], 'due_mani', dentro=.5, side=1, far=2.8); sc, M = R.sc, R.M; sc.saldo = 1; D = dict; R.fov_ = dict(cu=30, mcu=38, ms=46); V = V3
    T = lambda k: M.get(k, 1e9)
    st, dm = R.cast('strange .0 .30 180 fermo +no; doom .05 -1.20 0 solenne +no')
    st.mood('serio', .8, t=-1); st.look('doom:head', t=-1, head=.8); dm.look('strange:head', t=-1, head=.8)
    M.update(trema=1e9, pioggia=1e9, colpo=1e9, porte=1e9, chiude=1e9, spenta=1e9)
    # the ten doors
    PORTE = [(-4.55, 1.35, z, 90) for z in (-3.4, -2.0, -.6, .8)] + [(x, 1.35, -4.35, 0) for x in (-3.0, -1.5, 0.05, 1.6, 3.1)] + [(-4.55, 1.35, 2.3, 90)]
    ORDINE = (4, 0, 8, 1, 7, 2, 5, 3, 6) # the nine that close; the last one (index 9) stays
    def porte(C):
        if C.sc.stage is not ch: return
        u = C.t - T('porte')
        if u >= 0:
            for i, (x, y, z, yw) in enumerate(PORTE):
                k = ORDINE.index(i) if i in ORDINE else None; q = 0. if k is None else float(st_((C.t - T('chiude') - .24 * k) / .3))
                if q < 1: anello(C, (x, y, z), .62 * (1 - q), u=float(st_((u - .07 * i) / .55)), yaw=yw, mosso=.8, seed=i, w=.10)
                if 0 < q < 1: FX.cards(C, np.array([[x, y, z]]), 1.3, 1.3, FX.GLOW('#ffe0a0', '#ff6a10', .8 * np.sin(np.pi * q), .7))
        v = C.t - T('colpo')
        if 0 <= v < 1.6 and C.t < T('porte'): anello(C, (.0, 1.35, -.05), .50, u=float(st_(v / .7)), mosso=1.6, seed=3, yaw=48)
        if 0 <= v + .45 < .8: FX.cards(C, np.array([[.05, 1.35, -.55]]), 1.6, 1.6, FX.GLOW('#d8ffd0', '#20a050', .85 * np.sin(np.pi * (v + .45) / .8), .8))
    sc.draw(porte)
    def ricordo(C):
        u = C.t - T('pioggia')
        if C.sc.stage is not ch or not 0 <= u < 1.9: return
        q = np.random.default_rng(6); n = 130; P_ = np.stack([q.uniform(-1.0, 1.0, n), 2.4 - (q.uniform(0, 1.6, n) + u * 4.2) % 1.6, q.uniform(.25, 1.1, n)], 1); a = float(np.sin(np.pi * u / 1.9))
        FX.cards(C, P_, .012, .11, FX.GLOW('#d0e0ff', '#7090d0', .8 * a, .4))
        for t0, c in ((.35, '#fff0c0'), (1.05, '#c0d8ff')):
            w = (u - t0) / .3
            if 0 <= w <= 1: FX.cards(C, np.array([[.0, 1.5, -.3]]), 3.0, 2.4, FX.GLOW('#ffffff', c, .75 * np.sin(np.pi * w), .9))
    sc.draw(ricordo)
    # ---------------------------------------------------------- the knives in a row, and the ruined hand
    dm.reach('L', (.30, .945, -.62), t=-1, dur=300, fade=.01, point=(-.3, 0, 1), palm=(0, -1, 0))
    for k, x in enumerate((-.30, -.12, .06)):
        st.reach('R', (x, 1.02, -.34), t=.15 + .75 * k, dur=.45, fade=.25, point=(0, -.4, -1), palm=(0, -1, 0)); sc.sfx('ferro_stretto', t=.55 + .75 * k, gain=.25, seed=k)
    st.look((.0, .9, -.4), t=.1, head=.9)
    sc.cut('free', t=0, eye=(1.5, 1.75, .9), at=(.0, .93, -.45), eye2=(1.3, 1.62, .7), fov=40); sc.wait(2.7)
    st.release(t=sc.t - .1, fade=.4); st.look('doom:head', t=sc.t, head=1.0)
    R.dice(1, (0, 'strange', 188, 'cu', D(push=.04, hide=('doom',))), look=False, dopo=.35)
    R.dice(2, (0, 'doom', 344, 'cu', D(push=.04, hide=('strange',))), look=False, dopo=.35)
    t = sc.t; st.mood('triste', .9, t=t)
    for S_, q in (('R', -1), ('L', 1)): st.reach(S_, (-q * .16, 1.30, -.02), t=t + .1, dur=300, fade=.5, point=(q * .15, .3, -1), palm=(0, 1, 0))
    st.look((.0, 1.35, -.2), t=t + .2, head=.45)
    R.dice(3, (0, 'strange', 152, 'cu', D(push=.06, hide=('doom',))), (.55, 'free', D(eye=(.95, 1.62, -.75), at=(.0, 1.28, -.03), eye2=(.85, 1.58, -.65), fov=32, hide=('doom',))), look=False, dopo=.2)
    # the shaking; and with it everything comes back
    t = sc.t; M['trema'] = t; q = np.random.default_rng(8)
    for i in range(30):
        for S_, sg in (('R', -1), ('L', 1)): j = q.normal(0, .016, 3); st.reach(S_, (-sg * .16 + j[0], 1.30 + j[1], -.02 + j[2] * .5), t=t + .075 * i, dur=300, fade=.07, point=(sg * .15, .3, -1), palm=(0, 1, 0))
    sc.sfx('cuore', t=t + .1, gain=.8); sc.sfx('cuore', t=t + .9, gain=.9)
    sc.cut('free', t=t, eye=(.75, 1.55, -.95), at=(.0, 1.29, -.02), eye2=(.62, 1.50, -.80), fov=30, hide=('doom',)); sc.wait(1.2)
    M['pioggia'] = sc.t; st.mood('stupore', .8, t=sc.t); sc.sfx('acqua_filo', t=sc.t, gain=.9, dur=1.9); sc.cut('cu', 'strange', az=184, fov=28, push=.10, hide=('doom',)); sc.wait(1.9)
    # ---------------------------------------------------------- he strikes; one circle comes out crooked, a shaking hand draws ten
    t = sc.t; M['colpo'] = t + .6; st.mood('sforzo', 1., t=t + .5); st.look('doom:head', t=t, head=.9); dm.mood('duro', 1., t=t)
    dm.release(t=t, fade=.3); dm.reach('R', (.10, 1.36, -.66), t=t + .05, dur=1.3, fade=.3, point=(0, .1, 1), palm=(0, 0, 1))
    st.release(t=t + .3, fade=.2); st.go((.0, 1.15), t=t + .4, speed=2.0, back=True, yaw=180, end='fermo')
    for i in range(14):
        a = 1.57 + 2 * np.pi * i / 13; st.reach('R', (.0 + .40 * np.cos(a), 1.35 + .40 * np.sin(a) + .03 * (i % 2), .62), t=t + .65 + .07 * i, dur=.4, fade=.08, point=(0, 0, -1), palm=(0, 0, -1))
    sc.sfx('boato', t=t + .2, gain=.8); sc.sfx('vento_alto', t=t + .65, gain=.6, dur=1.2); sc.sfx('metallo_vibra', t=t + 1.2, gain=.7)
    sc.cut('free', t=t, eye=(3.4, 1.7, .5), at=(.0, 1.3, -.2), eye2=(3.1, 1.65, .6), fov=44); sc.wait(1.9)
    t = sc.t; M['porte'] = t; st.go((-.8, .6), t=t + .2, speed=1.4, yaw=236, end='fermo'); st.release(t=t + .2, fade=.3); dm.look((-4.5, 1.4, -1), t=t + .4, head=.9)
    sc.cut('free', t=t, eye=(3.9, 3.1, 4.9), at=(-1.4, 1.1, -1.6), eye2=(3.5, 2.8, 4.4), fov=56); [sc.sfx('metallo_taglio', t=t + .09 * i, gain=.25, seed=i) for i in range(10)]; sc.wait(2.3)
    t = sc.t; M['chiude'] = t + .3; dm.release(t=t, fade=.2); dm.turn(304, t=t, fade=.5)
    for k in range(9):
        x, y, z, yw = PORTE[ORDINE[k]]; dm.reach('R', (.05 + (x - .05) * .16, 1.45, -1.2 + (z + 1.2) * .16), t=t + .15 + .24 * k, dur=.3, fade=.12, point=(x - .05, .1, z + 1.2), palm=(0, -1, 0)); sc.sfx('tonfo', t=t + .5 + .24 * k, gain=.3, seed=k)
    sc.cut('free', t=t, eye=(2.4, 1.8, 1.8), at=(-1.8, 1.3, -2.4), eye2=(2.2, 1.75, 1.6), fov=50, hide=('strange',)); sc.wait(2.7)
    dm.turn(10, t=sc.t - .4, fade=.6); dm.look('strange:head', t=sc.t - .2, head=1.0); dm.release(t=sc.t - .3, fade=.4); st.look('doom:head', t=sc.t, head=1.0)
    R.dice(4, (0, 'doom', 20, 'cu', D(push=.04, hide=('strange',))), look=False, dopo=.25)
    st.mood('mezzo', 1., t=sc.t)
    R.dice(5, (0, 'strange', 214, 'cu', D(push=.06, hide=('doom',))), look=False, dopo=.35)
    t = sc.t; st.go((-3.0, 1.6), (-4.6, 2.3), t=t, speed=2.2, end=None); st.look((-4.5, 1.4, 2.3), t=t); st.leave(t + 1.75)
    def via(C):
        u = (C.t - t - 1.6) / .7
        if C.sc.stage is ch and 0 <= u <= 1: FX.cards(C, np.array([[-4.4, 1.3, 2.3]]), 2.0, 2.4, FX.GLOW('#ffe0a0', '#ff6a10', .9 * np.sin(np.pi * u), .8))
    sc.draw(via); sc.cut('free', t=t, eye=(1.0, 1.6, 4.6), at=(-3.6, 1.2, 2.0), eye2=(.7, 1.6, 4.3), fov=46, hide=('doom',)); sc.sfx('metallo_vibra', t=t + 1.6, gain=.7, seed=2); sc.wait(2.4)
    # ---------------------------------------------------------- the street where it is always Saturday
    sc.su(vil); t = sc.t; M['via_'] = t; dm.leave(t); sc.sfx('risata_bimbo', t=t + .4, gain=.35); sc.sfx('acqua_filo', t=t, gain=.25, dur=5.)
    B1, B2, wa = R.cast('billy -.7 -30 0 fermo +no -; tommy .75 -31 0 fermo +no -; wanda -7.52 -8.80 66 fermo +no @.26 -'); BV = bovindo(-8.0, -8.9, 90); sc.draw(lambda C: C.sc.stage is vil and BV(C)); [r.enter(t) for r in (B1, B2, wa)]; V0 = 2.6
    for r, x, z0, c in ((B1, -1.15, -17.0, '#3f7fc8'), (B2, .35, -19.0, '#4fa84a')):
        f = lambda tt, x=x, z0=z0, t=t: (x + .10 * np.sin(1.4 * tt + x), z0 + V0 * (tt - t), 0., V0 * (tt - t)); vil.corse.append((f, c)); h = .93 * r.b.leg; r.fly((x, .30 + h, z0 + V0 * 30), 30., h=0, c='corsetta', f0=0., f1=45., p0=(x, .30 + h, z0), yaw=0, r0=(8, 0, 0), r1=(8, 0, 0), t=t, lin=True, fade=0); [r.reach(S, (f'{r.name}:hips', (q * .22, .20, .36)), t=t, dur=40, fade=.01, point=(0, -.1, 1), palm=(0, -1, 0), rel=True) for S, q in (('L', 1), ('R', -1))]; r.hands('presa', 'presa', t=t); r.mood('ride', t=t)
    wa.look((-3.2, 1.62, -7.0), t=t); wa.mood('calmo', .8, t=t)
    # the radio on its little table
    RAD = (-7.05, 1.02, -9.55)
    mob = join([box(.46, .05, .36, (RAD[0], .92, RAD[2]))] + [box(.04, .92, .04, (RAD[0] + a * .19, 0, RAD[2] + b * .14)) for a in (-1, 1) for b in (-1, 1)]); cassa = box(.36, .22, .14, (RAD[0], .97, RAD[2]), 66); ant = rope([(RAD[0] - .08, 1.19, RAD[2]), (RAD[0] - .22, 1.55, RAD[2] - .05)], .006, 5)
    fa = np.radians(66); fx, fz = np.sin(fa), np.cos(fa)
    def radio(C):
        if C.sc.stage is not vil: return
        C.pg.draw(mob, mat('wood', '#8a6a4c', '#624632', p=(.12, 0, .9, .004), rim=0)); C.pg.draw(cassa, mat('flat', '#c8503c', '#8a2c22', rim=.4)); C.pg.draw(ant, mat('metal', '#8a94a4', '#f4f8ff', '#b8c2d0', '#303844', p=(.3, .9, .3, 0, 0)))
        C.pg.draw(cyl(.05, .012, (0, 0, 0), 16), mat('light', '#ffe8a0', glow=.9) if C.t < T('spenta') else mat('flat', '#5a5048', '#3a322c', rim=0), xf=X4((RAD[0] + fx * .075 - fz * .07, 1.07, RAD[2] + fz * .075 + fx * .07), 66, RX(90)))
    sc.draw(radio)
    st2 = sc.role('strange', alias='strange2', at=(-4.4, -7.3), yaw=240, do='fermo', talk=(('parla4',), .0)); st2.leave(0); st2.enter(t); st2.mood('serio', .8, t=t)
    def strada(C):
        u = (C.t - M['via_'] - 1.0) / .8
        if C.sc.stage is vil and 0 <= u <= 1: FX.cards(C, np.array([[-4.4, 1.2, -7.3]]), 1.8, 2.5, FX.GLOW('#ffe0a0', '#ff6a10', .8 * np.sin(np.pi * u), .8))
    sc.draw(strada)
    sc.cut('free', t=t, eye=(2.3, 1.55, -1.0), at=(-1.4, 1.0, -13), eye2=(2.2, 1.55, -1.4), fov=54); sc.wait(3.0)
    t = sc.t; st2.go((-6.55, -8.45), t=t - .2, speed=1.3, yaw=250, end='fermo'); st2.look('wanda:head', t=t, head=.9)
    sc.cut('free', t=t, eye=(-3.2, 1.75, -11.6), at=(-6.4, 1.15, -8.3), eye2=(-3.4, 1.72, -11.2), fov=46, hide=('billy', 'tommy')); sc.wait(2.0)
    t = sc.t
    for i in range(12): st2.reach('R', (-7.0 + (.10 if i % 2 else .0), 1.55 + .012 * (i % 3), -8.90), t=t + .14 * i, dur=.2, fade=.1, point=(-.9, .2, -.4), palm=(-.9, 0, -.4))
    [sc.sfx('tonfo', t=t + .28 + .24 * i, gain=.35, seed=i) for i in range(6)]
    sc.cut('free', t=t, eye=(-5.5, 1.7, -10.3), at=(-7.0, 1.5, -8.85), eye2=(-5.6, 1.68, -10.1), fov=36, hide=('billy', 'tommy')); sc.wait(1.9)
    st2.release(t=sc.t - .2, fade=.4); wa.look('strange2:head', t=sc.t - .6, head=1.0); wa.mood('duro', .8, t=sc.t - .4)
    def dice(k, who, az, **kw):
        a = sc.say(f'902.{k}', gest=0, look=False); sc.cut('cu', who, t=a['t0'] - .06, az=az, fov=kw.pop('fov', 30), **kw); return a
    a = dice(6, 'wanda', 70, push=.05, hide=('strange2',)); sc.t = a['t1'] + .35
    a = sc.say('902.7', gest=0, look=False); sc.lines[-1]['also'] = ('strange2',); sc.cut('cu', 'strange2', t=a['t0'] - .06, az=244, push=.04, fov=30, hide=('wanda',)); st2.mood('calmo', .9, t=a['t0']); sc.t = a['t1'] + .3
    wa.mood('triste', 1., t=sc.t)
    a = dice(8, 'wanda', 58, push=.08, hide=('strange2',)); sc.t = a['t1'] + .35
    st2.mood('calmo', 1., t=sc.t)
    a = sc.say('902.9', gest=0, look=False); sc.lines[-1]['also'] = ('strange2',); sc.cut('cu', 'strange2', t=a['t0'] - .06, az=252, push=.07, fov=28, hide=('wanda',)); sc.t = a['t1'] + .6
    # she looks at the bicycles. She switches the radio off
    t = sc.t; wa.look((.0, .9, 6.0), t=t, head=1.0); wa.turn(70, t=t, fade=.5)
    sc.cut('cu', 'wanda', az=62, t=t, push=.05, fov=30, hide=('strange2',)); sc.wait(1.6)
    sc.cut('free', t=sc.t, eye=(-5.0, 1.7, -7.0), at=(-.4, .8, 4.0), eye2=(-5.0, 1.7, -7.1), fov=44, hide=('strange2',)); sc.wait(1.7)
    t = sc.t; st2.go((-6.0, -7.2), t=t - .1, speed=1.0, back=True, yaw=250, end='fermo'); wa.turn(150, t=t, fade=.5); wa.look(RAD, t=t + .1, head=.9); wa.reach('R', (RAD[0] + .08, 1.22, RAD[2] + .10), t=t + .25, dur=1.2, fade=.5, point=(.2, -.5, -.8), palm=(0, -1, 0)); M['spenta'] = t + 1.1
    sc.cut('free', t=t, eye=(-5.6, 1.6, -10.7), at=(-7.2, 1.15, -9.35), eye2=(-5.75, 1.55, -10.55), fov=36, hide=('billy', 'tommy', 'strange2')); sc.sfx('tonfo', t=t + 1.1, gain=.5, seed=9); sc.wait(2.6)
    sc.cut('cu', 'wanda', az=145, t=sc.t, push=.07, fov=28, hide=('strange2',)); wa.look('strange2:head', t=sc.t + .3, head=1.0); wa.mood('duro', 1., t=sc.t + .4); sc.wait(1.8)
    return R.fine(.4, 1.0)

def bovindo(x, z, yaw): # the front of her house: a door frame and a window, the doorway she stands in
    T_ = mat('flat', '#f4f1ea', '#c8c4bc', rim=0); G_ = mat('light', '#cfe4f4', glow=.2)
    fr = join([box(.12, 2.5, .14, (x + .0, .26, z + d)) for d in (-.75, .75)] + [box(.14, .12, 1.65, (x, 2.76, z))] + [box(1.1, .26, 1.9, (x + .2, 0, z))] + [box(.10, 1.25, .09, (x - .05, 1.0, z - 1.55 + d)) for d in (-.6, 0, .6)] + [box(.10, .09, 1.3, (x - .05, y, z - 1.55)) for y in (1.0, 2.22)])
    wl = box(.10, 3.1, 4.2, (x - .25, 0, z - .2)); gl = box(.06, 1.15, 1.2, (x - .12, 1.05, z - 1.55))
    def draw(C): C.pg.draw(wl, mat('flat', '#f2c4b8', '#c89488', rim=0)); C.pg.draw(fr, T_); C.pg.draw(gl, G_)
    return draw
