"""1106 — cenere. Il ragazzo corre; le luci, una dopo l'altra; tutti; e la mattina dopo, nel forno, la cenere"""
from ink.regista import *; from ink.ep2i import *; from ink import sets as S; from ink.props import shovel, WOODP, IRONP, axis
from ink.ep2b import _ball
from ink.ep2b import Villette, Valle; from ink.ep2g import Molo, Alba

def scene():
    st = S.LowerTown(); al = Alba(); mo = Molo(); va = Valle(); vl = Villette(); vn = Villette(); au = Aula()
    R = Regia(1106, st, 'bottega', ['strada .10'], 'il_mattino', dentro=.8, kk=dict(zora=dict(pitch=2)), far=3.2); sc, M = R.sc, R.M; sc.saldo = 1; R.fov_ = dict(cu=30, mcu=38, ms=46); V = np.array; D = dict
    st.sunturn = lambda t: 12.; st.room = lambda p: abs(p[0]) < 2.75 and -5.6 < p[2] < -.25 and p[1] < 2.9
    mo.cielo = dict(zenith='#6c98d0', horizon='#ffd8b0', ground='#6a5c78', clouds=.35, clight='#fff0dc', cshade='#a890b0', haze=.6, hazedir=(-.6, .8), hazew=.9, hazecol='#ffc090'); al.forni = 1e9
    T = lambda k: M.get(k, 1e9)
    for k in ('corre', 'foto', 'quaranta', 'monta', 'forno', 'cenere'): M[k] = 1e9
    zo, da = R.cast('zora .35 -1.55 90 fermo +no; danil 1.12 -1.55 270 fermo +no')
    fr, re = R.cast('franklin -.15 4.55 0 fermo +no; reed .75 4.2 340 fermo +no')
    mg, to = R.cast('morgan .0 6.4 180 fermo +no; tony .0 1.0 0 in_ginocchio +no')
    sm = R.cast('sam.camicia .0 .9 0 fermo +no')
    me, b1, b2, b3 = R.cast('maestro .0 -2.0 0 fermo +no; bimbo -.75 -1.45 20 fermo +no; bimba .72 -1.35 340 fermo +no; luka -1.45 -2.1 35 fermo +no')
    ro, bi, xa, ma = R.cast('rogue.mano -1.25 -2.55 90 fermo +no =rog; bimba -.60 -2.55 270 fermo +no =bi; xavier .98 -3.2 90 seduto +no @.45; magneto 2.82 -3.2 270 seduto +no @.45')
    mi = R.cast('miles 7.0 6.6 270 fermo +no')
    mj, pk = R.cast('mj 7.55 -6.0 270 fermo +no; parker.casa 6.55 -6.0 90 fermo +no =pk')
    sv, pe, kr = R.cast('steve.casa 6.2 -5.55 250 fermo +no =sv; peggy 6.2 -6.35 290 fermo +no; kristoff 0 -2 0 seduto +no @.2')
    tutti = (zo, da, fr, re, mg, to, sm, me, b1, b2, b3, ro, bi, xa, ma, mi, mj, pk, sv, pe, kr)
    for r in tutti: r.leave(0)
    def stanza(set_, chi, t):
        sc.su(set_)
        for r in tutti:
            if r not in chi: r.leave(t)
        for r in chi: r.enter(t)
    def dice(k, who, az, dopo=.35, fov=30, kind='cu', **kw):
        a = sc.say(f'1106.{k}', gest=0, look=False); sc.cut(kind, who, t=a['t0'] - .08, az=az, fov=fov, **kw); sc.t = a['t1'] + dopo; return a
    # ---------------------------------------------------------- the oven, the apron
    zo.enter(0); da.enter(0); zo.look('danil', t=-1, head=1.0); da.look('zora', t=-1, head=1.0); da.mood('paura', .6, t=-1); zo.mood('triste', .5, t=-1)
    for S_, q in (('R', 1), ('L', -1)): zo.reach(S_, lambda tt, q=q: np.stack(np.broadcast_arrays(.55 + .012 * q * np.sin(np.asarray(tt, float) * 4.2), .98 - .10 * np.abs(np.sin(np.asarray(tt, float) * 2.1 + q)), -1.55 + q * .08), -1), t=-1, dur=3.6, fade=.01, point=(.2, -1, 0), palm=(-1, 0, 0))
    sc.sfx('fruscio', t=.5, gain=.6); sc.sfx('fruscio', t=1.6, gain=.5, seed=2)
    sc.cut('free', t=0, eye=(-.35, 1.55, -3.6), at=(.7, 1.15, -1.3), eye2=(-.2, 1.5, -3.2), fov=44); sc.wait(2.6)
    dice(1, 'danil', 300, push=.06, hide=('zora',))
    t = sc.t; zo.reach('R', ('danil:head', (.078, -.035, .075)), t=t, dur=4.4, fade=.55, rel=True, point=(1, .5, 0), palm=(0, 0, -1)); da.blink(t + 1.1, .5); zo.mood('dolce', .9, t=t + .3); da.mood('calmo', .8, t=t + .8)
    sc.cut('free', t=t, eye=(.45, 1.5, -2.6), at=(.85, 1.55, -1.55), eye2=(.55, 1.5, -2.4), fov=34); sc.wait(1.4)
    a = dice(2, 'zora', 122, dopo=.5, push=.07, hide=('danil',))
    # he runs
    t = sc.t; M['corre'] = t; st.door = lambda tt, t=t: float(st_((tt - t) / .35)); zo.release(t=t, fade=.4); da.mood('sorriso', .9, t=t); da.look(None, t=t); da.go((1.9, -.75), (1.95, .6), (1.2, 3.2), t=t + .15, speed=2.7, yaw=0); zo.look('danil', t=t + .3); zo.mood('sorriso', .5, t=t + .8)
    sc.sfx('porta', t=t + .1, gain=.6); sc.sfx('passi_corsa', t=t + .2, gain=.8, d=1.8) if False else None
    sc.cut('free', t=t, eye=(-.9, 1.55, -3.7), at=(1.5, 1.05, -.6), eye2=(-.8, 1.55, -3.5), fov=48); sc.wait(2.0)
    # the nail
    t = sc.t; M['foto'] = t + .5; sc.sfx('clic', t=t + .5, gain=.6); zo.at(.55, -1.6, 0, t=t, do='fermo')
    FOTO = join([box(.34, .44, .022, (0, 0, 0))]); CARTA = box(.28, .38, .006, (0, .03, -.014)); disco = lambda x, y, rx, ry, z, mezzo=False: flat(np.array([(x, y, z)] + [(x + rx * np.cos(a_), y + ry * np.sin(a_), z) for a_ in np.linspace(0, np.pi if mezzo else 2 * np.pi, 20)], float), [(0, i + 1, i) for i in range(1, 20)]); TESTE = join([disco(-.05, .29, .040, .050, -.021), disco(.06, .22, .032, .040, -.022)]); SPALLE = join([disco(-.05, .075, .085, .165, -.019, True), disco(.06, .072, .062, .11, -.0205, True)])
    def foto(C):
        if C.sc.stage is not st or C.t < T('foto'): return
        X = X4((.42, 1.415, -.146)); C.pg.draw(FOTO, mat('wood', '#6a4630', '#46301e', p=(.1, 0, .9, .003)), xf=X); C.pg.draw(CARTA, mat('flat', '#e0c898', '#b89c74', rim=0), xf=X); C.pg.draw(SPALLE, mat('flat', '#8a5c40', '#6a4430', two=1, rim=0, line=.4), xf=X); C.pg.draw(TESTE, mat('flat', '#a87450', '#845838', two=1, rim=0, line=.4), xf=X)
        u = C.t - T('foto')
        if u < 1.2: FX.cards(C, V([[.42, 1.64, -.19]]), .8, .8, FX.GLOW('#fff8e0', '#ffd070', .5 * (1 - u / 1.2), .7))
    sc.draw(foto)
    sc.cut('free', t=t, eye=(.62, 1.70, -1.60), at=(.42, 1.68, -.13), eye2=(.55, 1.68, -1.2), fov=40, hide=('zora',)); sc.wait(2.4)
    # the window has a street again; the street, a city
    t = sc.t; stanza(st, (), t); sc.sfx('mari', t=t, gain=.0) if False else None
    sc.cut('free', t=t, eye=(-8.2, 4.9, 6.1), at=(.8, .2, 3.0), eye2=(-7.6, 7.4, 6.1), at2=(3.5, -.5, 3.0), fov=64); sc.wait(2.8)
    # ---------------------------------------------------------- forty-three
    t = sc.t; stanza(al, (fr, re), t); M['quaranta'] = t + .2; al.forni = t + .1
    q = np.random.default_rng(43); LUCI = np.c_[q.uniform(-30, 30, 43), q.uniform(2.5, 22, 43), q.uniform(48, 70, 43)]; ORD = q.permutation(43)
    def luci(C):
        if C.sc.stage is not al: return
        u = C.t - T('quaranta'); n = int(np.clip(u / .062, 0, 43))
        if n: P_ = LUCI[ORD[:n]]; k = np.clip((u - .062 * np.arange(n)) / .5, 0, 1); FX.cards(C, P_, 1.5 + 2.2 * (1 - k), 1.5 + 2.2 * (1 - k), FX.GLOW('#ffffff', '#ffd890', .95, .5), seed=np.arange(n))
    sc.draw(luci); [sc.sfx('clic', t=t + .25 + .34 * i, gain=.35, seed=i) for i in range(8)]
    fr.look((2, 9, 60), t=t, head=1.0); re.look((0, 8, 60), t=t, head=1.0); fr.mood('stupore', .9, t=t); re.mood('stupore', .6, t=t + .8)
    sc.cut('free', t=t, eye=(.45, 1.5, 1.6), at=(.15, 2.0, 9.), eye2=(.35, 1.45, 2.2), fov=56); sc.wait(2.6)
    fr.mood('ride', .8, t=sc.t); a = sc.say('1106.3', gest=0, look=False); tm = (a['t0'] + a['t1']) / 2
    sc.cut('cu', 'franklin', t=a['t0'] - .08, az=26, fov=32, push=.06, hide=('reed',)); fr.look('reed:head', t=tm, head=1.0); re.look('franklin:head', t=tm + .1, head=1.0); re.mood('sorriso', .9, t=tm + .3)
    sc.cut('free', t=tm + .25, eye=(-1.0, 1.6, 6.6), at=(.3, 1.25, 4.4), eye2=(-.9, 1.55, 6.3), fov=40); sc.t = a['t1'] + .7
    # ---------------------------------------------------------- everybody
    M['monta'] = sc.t
    # the pier
    t = sc.t; stanza(mo, (mg, to), t); mg.go((0, 1.55), t=t + .1, speed=2.6, yaw=180); mg.mood('ride', 1., t=t); to.mood('dolce', 1., t=t); to.look('morgan', t=t, head=1.0); mg.look('tony', t=t, head=1.0)
    for S_, q_ in (('R', -1), ('L', 1)): to.reach(S_, (q_ * .30, .74, 1.42), t=t + .7, dur=4.0, fade=.6, point=(-q_ * .4, 0, 1), palm=(-q_, 0, 0))
    sc.sfx('mari', t=t, gain=.3, d=3.4)
    sc.cut('free', t=t, eye=(2.7, 1.3, -.4), at=(0, .85, 2.3), eye2=(2.4, 1.2, -.3), at2=(0, .85, 1.3), fov=44); sc.wait(3.2)
    # the valley
    t = sc.t; stanza(va, (sm,), t); sm.mood('ride', .7, t=t); sm.look((.5, 1.9, 2.5), t=t, head=.7); sm.look((-.6, 1.6, 2.5), t=t + 1.4, head=.7)
    SC_, SM_ = scudo(); Cosa(R, SC_, SM_).braccio('sam', 'L', t=t)
    sm.reach('L', (.42, 1.14, 1.12), t=t, dur=20, fade=.01, point=(-.6, .1, .8), palm=(-1, 0, 0)); sm.reach('R', lambda tt: np.stack(np.broadcast_arrays(-.36 + .10 * np.sin(np.asarray(tt, float) * 7), 1.45 + .08 * np.sin(np.asarray(tt, float) * 11), 1.16), -1), t=t, dur=20, fade=.01, point=(0, .5, 1), palm=(1, 0, 0))
    FALDA = turned([(.11, .0), (.235, -.012), (.24, -.004), (.11, .012)], (0, 0, 0), 26); COPPA = turned([(.11, 0), (.10, .07), (.06, .10), (0, .11)], (0, 0, 0), 22)
    VELO = join([rope([(.225 * np.sin(a_), -.008, .225 * np.cos(a_)), (.215 * np.sin(a_), -.33, .215 * np.cos(a_))], .0012, 3) for a_ in np.linspace(0, 2 * np.pi, 44, endpoint=False)] + [rope([(.22 * np.sin(a_), y, .22 * np.cos(a_)) for a_ in np.linspace(0, 2 * np.pi, 30)], .0016, 3) for y in (-.16, -.33)])
    def velo(C):
        if C.sc.stage is not va or not C.on('sam'): return
        p = np.asarray(C.ev['sam']['X'][C.i][I['head']], float); X = X4(tuple(p + [.015, .175, .01]), 0, RZ(17) @ RX(-8))
        C.pg.draw(FALDA, mat('flat', '#e8d8a8', '#b8a070', two=1, rim=.5), xf=X); C.pg.draw(COPPA, mat('flat', '#e8d8a8', '#b8a070', rim=.5), xf=X); C.pg.draw(VELO, mat('flat', '#f4f4ec', '#c8c8c0', line=0, rim=0), xf=X)
        q_ = np.random.default_rng(12)
        for i in range(26):
            a_, r_, w_, y_ = q_.uniform(0, 6.28), q_.uniform(.28, .75), q_.uniform(1.6, 3.4) * (1 if i % 2 else -1), q_.uniform(-.45, .30); b_ = a_ + w_ * C.tt
            va.ape(C, X4(tuple(p + [r_ * np.cos(b_), y_ + .06 * np.sin(3 * b_), r_ * .6 * np.sin(b_)]), float(np.degrees(np.arctan2(-np.sin(b_) * np.sign(w_), .6 * np.cos(b_) * np.sign(w_))))), .013)
    sc.draw(velo); sc.sfx('api', t=t, gain=.7, d=3.6) if False else sc.sfx('ronzio', t=t, gain=.3, d=3.4)
    sc.cut('free', t=t, eye=(.75, 1.75, 3.9), at=(.05, 1.55, .9), eye2=(.5, 1.73, 3.3), fov=40); sc.wait(3.4)
    # Ingram Street, the even side
    vn.cielo = D(zenith='#05061a', horizon='#2c2248', ground='#0c0a14', clouds=0., clight='#000000', cshade='#000000'); vn.fill = .50; vn.colsole = (.60, .66, .98)
    vn.sty = D(vn.sty, shade=(.24, .22, .42), mid=(.56, .52, .68), light=(1.06, .94, .82), rim='#cfe0ff', fog='#181430', fog0=30, fog1=260)
    from ink.crowd import Crowd
    kids = Crowd(['bimbo', 'bimba', 'luka'], do='fermo', n=3, cells=(.02, .05)).place(V([[x, 0, z] for x, z in ((-2.2, -3.2), (-.9, -3.5), (.5, -3.4), (1.9, -3.0), (-1.7, -.7), (1.6, -.6), (2.3, -1.9), (-2.6, -1.8), (.2, -4.3))]), [15, 0, 355, 340, 35, 325, 310, 45, 5], seed=3)
    FILI = [(V([x, 2.55, z0]), V([x, 2.55, z0 + 5.])) for x in (-4.6, 4.6) for z0 in (-12., -7., -2., 3.)] + [(V([-4.6, 3.1, z]), V([4.6, 3.1, z])) for z in (-6.5, -1.5)]
    lamp_ = [a_ + (b_ - a_) * u + [0, -.28 * np.sin(np.pi * u), 0] for a_, b_ in FILI for u in np.linspace(0, 1, 13)]; LP = [V(lamp_[i::4]) for i in range(4)]
    ST_W = join([rope([tuple(a_ + (b_ - a_) * u + [0, -.28 * np.sin(np.pi * u), 0]) for u in np.linspace(0, 1, 13)], .006, 3) for a_, b_ in FILI])
    MASCHERA = join([rope([(0, 0, 0), (.015, -.07, .01), (.0, -.15, .0)], .030, 8), rope([(.015, -.02, .02), (.035, -.09, .03)], .018, 6)])
    def natale(C):
        if C.sc.stage is not vn: return
        kids.draw(C, near=30.); C.pg.draw(ST_W, mat('flat', '#2c3c30', rim=0))
        for i, (c1, c2) in enumerate((('#fff0c0', '#ff3020'), ('#e0ffe0', '#20d850'), ('#e0f0ff', '#2880ff'), ('#fff8d0', '#ffb020'))):
            FX.cards(C, LP[i], .30, .30, FX.GLOW(c1, c2, .9 * (.75 + .25 * np.sin(C.tt * 3.1 + i * 1.7)), .55), seed=np.arange(len(LP[i])))
        if C.on('maestro'):
            h = np.asarray(C.ev['maestro']['X'][C.i][I['hips']], float); C.pg.draw(MASCHERA, mat('flat', '#c8242c', '#8a141c', rim=.6), xf=X4(tuple(h + [-.19, .0, .06])))
    sc.draw(natale)
    t = sc.t; stanza(vn, (me, b1, b2, b3), t); me.mood('sorriso', .8, t=t); [r.mood('ride', .8, t=t) for r in (b1, b2, b3)]; [r.look('maestro:head', t=t, head=.8) for r in (b1, b2, b3)]; me.look('bimbo:head', t=t, head=.7); me.look('bimba:head', t=t + 1.6, head=.7)
    sc.cut('free', t=t, eye=(1.4, 1.9, 2.4), at=(-.1, 1.25, -2.0), eye2=(.9, 1.75, 1.7), fov=50); sc.wait(3.4)
    # the school that was not there yesterday
    t = sc.t; stanza(au, (ro, bi, xa, ma), t); ro.look('bi:head', t=t, head=1.0); bi.look('rog:head', t=t, head=1.0); ro.mood('dolce', 1., t=t); bi.mood('stupore', .6, t=t); bi.mood('sorriso', .9, t=t + 1.5)
    ro.reach('R', (-.925, .80, -2.48), t=t + .5, dur=9, fade=.6, point=(1, -.2, 0), palm=(0, 1, 0)); bi.reach('L', (-.90, .825, -2.48), t=t + .8, dur=9, fade=.6, point=(-1, -.2, 0), palm=(0, -1, 0))
    xa.look('magneto:head', t=t, head=1.0); ma.look('xavier:head', t=t, head=1.0); xa.mood('sorriso', .7, t=t); ma.mood('dubbio', .5, t=t); ma.mood('sorriso', .6, t=t + 2.6)
    sc.cut('free', t=t, eye=(-.7, 1.55, -4.3), at=(-.95, .95, -2.5), eye2=(-.78, 1.45, -4.05), fov=50, hide=('xavier', 'magneto')); sc.wait(2.8)
    t = sc.t; xa.reach('R', (1.87, .99, -3.06), t=t + .25, dur=8, fade=.55, point=(1, .1, 0), palm=(0, 0, 1)); ma.reach('R', (1.93, .99, -3.04), t=t + .5, dur=8, fade=.55, point=(-1, .1, 0), palm=(0, 0, -1)); sc.sfx('fruscio', t=t + .9, gain=.5, seed=4)
    sc.cut('free', t=t, eye=(1.9, 1.75, -4.38), at=(1.9, .92, -3.1), eye2=(1.9, 1.66, -4.3), fov=62, hide=('rog', 'bi')); sc.wait(2.6)
    SEDIE = join([p_ for x_, d_ in ((.98, -1), (2.82, 1)) for p_ in [box(.44, .05, .44, (x_, .40, -3.2))] + [box(.05, .40, .05, (x_ + a_ * .19, 0, -3.2 + b_ * .19)) for a_ in (1, -1) for b_ in (1, -1)] + [box(.05, .50, .44, (x_ + d_ * .21, .45, -3.2))]])
    sc.draw(lambda C: C.sc.stage is au and C.pg.draw(SEDIE, mat('wood', '#9a7450', '#6e4e34', p=(.12, 0, .9, .004), rim=.3)))
    # a spider on the back of his hand
    t = sc.t; stanza(vl, (mi,), t); mi.mood('stupore', .8, t=t); mi.look('miles:handR', t=t, head=1.0)
    MANO = V([6.62, 1.20, 6.78]); mi.reach('R', tuple(MANO), t=t - .5, dur=12, fade=.01, point=(-1, .1, -.25), palm=(0, -1, 0))
    CORPO = join([_ball((0, .012, 0), 1., 10, (.014, .010, .019)), _ball((0, .012, .022), 1., 8, (.008, .007, .008))]); ZAMPE = join([rope([(0, .012, z0), (g * .022, .024, z0 * 2.0), (g * .040, .001, z0 * 3.0)], .0016, 4) for g in (1, -1) for z0 in (-.012, -.004, .005, .012)])
    def ragno(C):
        if C.sc.stage is not vl or not C.on('miles'): return
        H = np.asarray(C.hand('miles', 'R'), float); p = H[:3, 3] * .45 + np.asarray(C.ev['miles']['X'][C.i][I['handR']], float) * .55; u = .018 * np.sin((C.t - t) * 1.6); X = X4(tuple(p + [-.02 + u, .016, 0]), -90, s=1.0)
        C.pg.draw(CORPO, mat('flat', '#1c1420', '#0c080e', rim=.7, gloss=.5), xf=X); C.pg.draw(ZAMPE, mat('flat', '#1c1420', rim=.4), xf=X); C.pg.draw(once('macchia', lambda: _ball((0, .022, -.004), 1., 8, (.005, .003, .008))), mat('flat', '#d8242c', rim=0), xf=X)
    sc.draw(ragno)
    sc.cut('free', t=t, eye=(6.15, 1.55, 6.3), at=(6.6, 1.19, 6.8), eye2=(6.25, 1.45, 6.4), fov=30, near=.05); sc.wait(1.8); sc.cut('cu', 'miles', t=sc.t, az=300, fov=32, push=.05); sc.wait(1.4)
    # the door
    t = sc.t; stanza(vl, (pk,), t); pk.look((7.6, 1.6, -6.0), t=t, head=1.0); pk.mood('sorriso', .4, t=t); pk.reach('R', (7.22, 1.38, -6.08), t=t + .25, dur=1.1, fade=.3, point=(1, .2, 0), palm=(0, 0, 1))
    [sc.sfx('tonfo', t=t + .62 + .28 * i, gain=.3, seed=i) for i in range(3)]
    PORTA = box(.06, 2.15, .95, (7.62, .26, -6.0)); sc.draw(lambda C: C.sc.stage is vl and T('porta') <= C.t < T('aperta') and C.pg.draw(PORTA, mat('flat', '#d8483a', '#9a2f2c', rim=0)))
    M['porta'] = t; M['aperta'] = t + 1.7
    sc.cut('free', t=t, eye=(4.6, 1.65, -8.3), at=(6.9, 1.3, -6.0), eye2=(4.8, 1.6, -8.1), fov=42); sc.wait(1.7)
    t = sc.t; mj.enter(t); mj.look('pk:head', t=t, head=1.0); pk.release(t=t, fade=.3); pk.look('mj:head', t=t, head=1.0); mj.mood('dubbio', .7, t=t)
    dice(4, 'mj', 300, dopo=.3, push=.05, hide=('pk',)); pk.mood('dolce', .9, t=sc.t); a = dice(5, 'pk', 62, dopo=.2, push=.08, hide=('mj',))
    mj.mood('sorriso', .8, t=sc.t); sc.cut('cu', 'mj', t=sc.t, az=300, fov=28, push=.06, hide=('pk',)); sc.wait(1.3)
    # a garden; the bicycle; the empty jar in the sun
    t = sc.t; stanza(vl, (sv, pe, kr), t); sv.mood('sorriso', .9, t=t); pe.mood('sorriso', .8, t=t)
    tk = t
    Y_B = .76
    bx = lambda tt: .5 + .42 * np.sin((np.asarray(tt, float) - tk) * 2.3); bz = lambda tt: -9.0 + 1.35 * (np.asarray(tt, float) - tk); by = lambda tt: np.degrees(np.arctan(.42 * 2.3 * np.cos((np.asarray(tt, float) - tk) * 2.3) / 1.35))
    kr.fly((bx(t), Y_B, bz(t) - .12), 12., t=t, c='seduto', p0=(bx(t), Y_B, bz(t) - .12), via=lambda tt: np.stack(np.broadcast_arrays(bx(tt), Y_B, bz(tt) - .12), -1)) if False else kr.fly((.5, Y_B, -9.0 + 1.35 * 12), 12., t=t, c='seduto', p0=(.5, Y_B, -9.0 - .12), via=lambda tt: np.stack(np.broadcast_arrays(bx(tt), Y_B, bz(tt) - .12), -1), yaw=0)
    for S_, q_ in (('R', -1), ('L', 1)): kr.reach(S_, lambda tt, q_=q_: np.stack(np.broadcast_arrays(bx(tt) + q_ * .22, .82, bz(tt) + .20), -1), t=t, dur=20, fade=.01, point=(0, -.2, 1), palm=(0, -1, 0))
    def bici(C):
        if C.sc.stage is not vl or not T('bici') <= C.t < T('forno'): return
        M_ = X4((float(bx(C.t)), .0, float(bz(C.t))), float(by(C.t)), RZ(6 * np.sin((C.t - tk) * 2.3))); C.pg.draw(vl.bici, [mat('flat', '#d8443a', '#5a2430', rim=0), mat('flat', '#2a2430', rim=0)], xf=M_)
        [C.pg.draw(vl.ruota, mat('flat', '#2c2c34', '#17171c', rim=0), xf=M_ @ X4((0, .275, zz), 0, RX(np.degrees(1.35 * (C.t - tk) / .275)))) for zz in (.42, -.42)]
    sc.draw(bici); M['bici'] = t; kr.mood('ride', 1., t=t); sv.look('kristoff', t=t, head=1.0); pe.look('kristoff', t=t, head=1.0)
    sc.sfx('canticchia', t=t + .1, gain=1.0, seed=1)
    sc.cut('free', t=t, eye=(1.6, 1.35, -6.1), at=(.45, 1.0, -8.9), eye2=(1.8, 1.35, -2.4), at2=(.5, 1.0, -5.2), fov=40); sc.wait(2.8)
    t2 = sc.t; sc.cut('free', t=t2, eye=(3.2, 1.6, -7.4), at=(6.3, 1.3, -5.9), eye2=(3.5, 1.55, -7.2), fov=38); sv.look((.5, 1.2, -4.0), t=t2, head=1.0); pe.look('sv:head', t=t2 + 1.2, head=1.0); sv.look('peggy:head', t=t2 + 1.6, head=1.0); sc.wait(2.6)
    DAV = V([7.30, 1.02, -2.9]); ASSE = join([box(.20, .045, .62, (0, -.045, 0))])
    VAS = turned([(0, 0), (.046, 0), (.052, .012), (.052, .095), (.040, .108), (.040, .118), (.046, .120), (.046, .132), (.036, .132), (.036, .108)], (0, 0, 0), 22)
    def vaso(C):
        if C.sc.stage is not vl or not T('vaso') <= C.t < T('forno'): return
        C.pg.draw(ASSE, mat('flat', '#fbf8f0', '#c8c8d4', rim=0), xf=X4(tuple(DAV))); C.pg.draw(VAS, mat('flat', '#9cc8d8', '#6c94ac', gloss=.8, gpow=30, rim=1.2), xf=X4(tuple(DAV)))
        C.pg.light(lamp(DAV + [-.5, .5, -.2], V([1.0, .80, .45]) * .8, 2.), None); FX.cards(C, (DAV + [-.055, .10, -.01])[None], .035, .035, FX.GLOW('#ffffff', '#ffe8a0', .9 * (.7 + .3 * np.sin(C.tt * 2)), .4))
    sc.draw(vaso); M['vaso'] = sc.t
    t = sc.t; sc.cut('free', t=t, eye=(6.55, 1.25, -3.2), at=(7.30, 1.09, -2.9), eye2=(6.7, 1.2, -3.12), fov=30, near=.05); sc.wait(2.6)
    # ---------------------------------------------------------- the morning after
    t = sc.t; M['forno'] = t; st.door = lambda tt: 0.; stanza(st, (zo,), t); hearth = 1.022
    zo.release(t=t, fade=.01); zo.at(.10, -4.95, 180, t=t, do='fermo'); zo.lean(x=13, t=t, fade=.01); zo.hands('presa', 'presa', t=t, fade=.01); zo.look((0, 1.0, -7), t=t); zo.mood('calmo', .8, t=t)
    tf = t
    zb = lambda tt: np.interp(np.asarray(tt, float) - tf, [0, .5, 1.35, 1.75, 2.55, 3.4, 4.4], [-7.05, -7.05, -6.45, -7.0, -6.55, -6.55, -5.45]); yb = lambda tt: hearth + np.interp(np.asarray(tt, float) - tf, [1.35, 1.5, 1.62, 1.75, 3.4, 3.7, 4.4], [0, .05, .05, 0, 0, .09, .12]); dr = nz(V([.10, .10, 1.]))
    grab = lambda L_: (lambda tt: np.stack(np.broadcast_arrays(.13 + dr[0] * L_, yb(tt) + dr[1] * L_, zb(tt) + dr[2] * L_), -1))
    zo.reach('R', grab(1.42), t=t, dur=30, fade=.01, point=(.6, -.3, -.7), palm=(-.5, .1, -.8), pole=(.7, -.7, -.3)); zo.reach('L', grab(.98), t=t, dur=30, fade=.01, point=(-.7, -.2, -.7), palm=(.5, .1, -.8), pole=(.5, -.8, -.2))
    PALA = shovel(); q_ = np.random.default_rng(4); CENERE = join([_ball((q_.normal(0, .030), .007 + abs(q_.normal(0, .004)), q_.uniform(.03, .27)), 1., 7, (q_.uniform(.004, .014), q_.uniform(.002, .007), q_.uniform(.004, .014))) for i in range(340)] + [_ball((0, .006, .15), 1., 12, (.055, .016, .10))])
    def pala(C):
        if C.sc.stage is not st or not T('forno') <= C.t < T('cenere'): return
        a_ = V([.13, float(yb(C.t)), float(zb(C.t))]); X = axis(tuple(a_), tuple(a_ + dr)); C.pg.draw(PALA, [WOODP, IRONP], xf=X)
        if C.t - T('forno') > 1.7: C.pg.draw(CENERE, mat('flat', '#8e8886', '#5c5658', rim=.2, line=.3), xf=X)
        if 3.4 < C.t - T('forno') < 5.2: FX.dust(C, T('forno') + 3.4, tuple(a_ + [0, .03, .12]), size=.06, n=8, spread=.18, dur=1.8, seed=5, col='#b8b4b4', a=.6)
    sc.draw(pala); sc.sfx('raschio', t=t + .5); sc.sfx('raschio', t=t + 1.75, gain=.9); sc.sfx('pala', t=t + 3.5, gain=.6)
    sc.cut('free', t=t, eye=(.16, 1.17, -7.72), at=(.02, 1.33, -5.2), eye2=(.10, 1.18, -7.30), fov=56, near=.05); sc.wait(3.3)
    t = sc.t; zo.look((.20, 1.18, -5.3), t=t, head=1.0); zo.mood('stupore', .6, t=t + .5)
    sc.cut('free', t=t, eye=(-.62, 1.62, -4.75), at=(.15, 1.06, -5.34), eye2=(-.48, 1.52, -4.9), fov=34, near=.05); sc.wait(2.2)
    t = sc.t; M['cenere'] = t; zo.release(t=t, fade=.01); zo.lean(x=2, t=t, fade=.01); zo.hands('relax' if False else 'open', 'open', t=t, fade=.01) if False else None
    zo.look((-.6, 1.55, -5.6), t=t, head=1.0); zo.mood('dolce', 1., t=t); zo.blink(t + 1.3, .6)
    sc.cut('free', t=t, eye=(-.62, 1.50, -5.50), at=(.09, 1.38, -5.10), eye2=(-.50, 1.47, -5.46), fov=34, near=.05); sc.wait(3.6)
    return R.fine(.4, 1.8)
