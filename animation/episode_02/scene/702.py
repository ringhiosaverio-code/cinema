"""702 — mezzogiorno. Tre Fari, nello stesso momento: una nave che si alza di un palmo, un elenco che cade nel fuoco, uno che abbraccia chi brucia"""
from ink.regista import *; from ink.ep2h import *; from ink.ep2b import aliante, VERDI, tela, _B
from ink.lotta import Lotta
from ink.build import join, box, cyl, rope, turned, move, X4
from ink.cresta import bestia, zampe
from ink.build import Y4
from ink.ep2g import st_

def scene():
    se, te, ma = Selva(), Tetto(), Mare(); R = Regia(702, se, 'aperto', ['vento .16'], 'mezzogiorno', dentro=.0, side=1, far=2.8); sc, M = R.sc, R.M; sc.saldo = 1; D = dict; R.fov_ = dict(cu=30, mcu=38, ms=46); V = V3
    T = lambda k: M.get(k, 1e9)
    # ------------------------------------------------------------ who is where, at the carrier
    rs, mg, ga, rg, st_o = R.cast('ross 1.5 2.4 344 fermo +no; magneto -.9 6.2 164 solenne +no; gambit -5.3 11.6 140 fermo +no; rogue -4.2 12.4 140 fermo +no; storm -6.6 12.8 140 fermo +no')
    leg = [sc.role('legionario', alias=f'leg{i}', at=(14 + 3.4 * i, 10.5 + .5 * (i % 2)), yaw=270, do='seduto', talk=(('parla1',), .0)) for i in range(4)]
    for r in leg: r.mood('duro', 1., t=-1)
    rs.look('magneto', t=-1); mg.look('ross', t=-1); rs.mood('duro', 1., t=-1); mg.mood('calmo', .8, t=-1); ga.look((3, 1.5, 6), t=-1); rg.look((3, 1.5, 6), t=-1); st_o.look((3, 1.5, 6), t=-1)
    # the beasts: a body, a head, horns that no beast of ours has
    BM = lambda c, d: [mat('flat', c, d, rim=.3, hatch=.6), mat('flat', '#2a1c1e')]; B_, H_, P_ = bestia('corsa'); CORNA = once('corna702_', lambda: join([rope([(sg * .08, .16, .10), (sg * .34, .30, .12), (sg * .42, .56, .30)], .045, 8) for sg in (1, -1)]))
    def belva(C, pos, yaw, k=1.5, roll=0., head=0., fase=0., ampio=34.):
        X = Y4(pos, yaw, RZ(roll), s=(k * 1.22, k * 1.12, k)); zampe(C, X, BM('#6a4438', '#402824'), fase, ampio); C.pg.draw(B_, BM('#6a4438', '#402824'), xf=X); Xh = X @ X4(P_, 0, RX(14 + head)); C.pg.draw(H_, BM('#6a4438', '#402824'), xf=Xh); C.pg.draw(CORNA, mat('flat', '#e8d8b0', '#a89070'), xf=Xh)
    corsa = lambda i, t0: V(14. + 3.4 * i - max(0., C_t[0] - t0) * 6.2, 0., 10.5 + .5 * (i % 2)); C_t = [0.]
    M['carica'] = 1e9; M['botta'] = 1e9; M['fine_legione'] = 1e9
    def legione(C):
        if C.sc.stage is not se or C.t >= T('fine_legione'): return
        C_t[0] = C.tt
        for i in range(4):
            x = 14. + 3.4 * i - max(0., C.tt - .3) * 5.6; bob = .08 * abs(np.sin(C.tt * 6.9 + i * 1.3))
            belva(C, (x - .06, bob, 10.5 + .5 * (i % 2)), 270, 1.02, 4 * np.sin(C.tt * 13.8 + 2.6 * i), fase=C.tt * 13.8 + 2.6 * i)
    sc.draw(legione)
    for i, r in enumerate(leg): # astride: the hips on the saddle cloth, one foot each side, and the whole rider carried with the beast
        x0, z0 = 14 + 3.4 * i, 10.5 + .5 * (i % 2); r.at(x0, z0, 270, t=0, y=1.50 - sedile(r.b), do='seduto'); r.air = True
        for S_, sg in (('R', -1), ('L', 1)): r.piede(S_, (x0 - .26, .86, z0 + sg * .43), t=0)
        r.ride = lambda tt, i=i: np.stack([-np.maximum(0, tt - .3) * 5.6, .08 * np.abs(np.sin(tt * 6.9 + i * 1.3)), 0 * tt], 1)
    sc.cut('free', t=0, eye=(-3.5, 3.2, -11.5), at=(-.5, 3.6, 16), eye2=(-3.0, 2.8, -10.0), fov=54); sc.sfx('passi_corsa', t=.2, gain=.55, dur=3.5); sc.sfx('bestia', t=.9, gain=.45); sc.sfx('bestia', t=2.4, gain=.35, seed=4); sc.wait(3.6)
    # out of the mist, the X-Men
    t = sc.t; M['nebbia'] = t
    for r, x, z, d in ((ga, -4.3, 5.2, 0.), (rg, -3.0, 5.8, .25), (st_o, -5.6, 6.4, .45)): r.go((x, z), t=t + d, gait='solenne', yaw=110, end='fermo')
    sc.cut('free', t=t, eye=(-1.0, 1.3, 2.4), at=(-5.0, 1.25, 10.0), eye2=(-1.3, 1.3, 3.0), fov=40); sc.wait(2.4)
    M['fine_legione'] = sc.t
    for r in leg: r.leave(sc.t)
    R.dice(1, (0, 'free', D(eye=(-.1, 2.12, 5.1), at=(1.52, 2.30, 2.4), eye2=(.0, 2.10, 4.8), fov=34, hide=('magneto', 'gambit', 'rogue', 'storm'))), look=False, dopo=.15)
    R.dice(2, (0, 'magneto', 148, 'cu', D(push=.05)), look=False, dopo=.2)
    # ------------------------------------------------ a hand opens: the ship comes up a palm, and the light goes under
    t = sc.t; M['su'] = t + .45; se.alza = lambda t_: float(.34 * st_((t_ - T('su')) / 1.6) + .06 * np.sin(max(0, t_ - T('su') - 1.6) * 1.4) * (t_ > T('su') + 1.6) * (t_ < T('peso')) + .30 * st_((t_ - T('peso')) / 1.0)); M['peso'] = 1e9
    mg.look((-.9, 3.5, 17), t=t); mg.reach('R', (-.50, 1.55, 6.55), t=t + .05, dur=60, fade=.6, point=(.1, .5, 1), palm=(0, 1, 0))
    sc.cut('free', t=t, eye=(1.0, 1.55, 3.2), at=(-.9, 1.55, 6.3), eye2=(.8, 1.55, 3.6), fov=36, hide=('ross',)); sc.sfx('metallo_vibra', t=t + .4, gain=.6); sc.wait(1.2)
    sc.cut('free', eye=(9.0, .35, 9.6), at=(-6.0, 1.4, 17.6), eye2=(7.6, .38, 9.8), fov=50, hide=('ross', 'magneto')); sc.sfx('boato', t=sc.t - .1, gain=.5); sc.wait(2.6)
    # ------------------------------------------------ a beast charges; a card on the wrong side; a punch
    t = sc.t; M['carica'] = t; rg.turn(96, t=t, fade=.3); ga.look((9, 1.4, 4.6), t=t); rg.look('gambit', t=t, head=.6); ga.at(-4.6, 3.9, 80, t=t); rg.at(-3.0, 5.8, 150, t=t)
    def bx(tt): # the beast: it runs at her, stops on her fist, goes back the way it came, on its back
        if tt < T('botta'): u = float(np.clip((tt - T('carica')) / max(.1, T('botta') - T('carica')), 0, 1)); return V(8.0 - 8.75 * u, .12 * abs(np.sin(tt * 10)) * (u < 1), 5.7), 0., u
        u = (tt - T('botta')) / .9; return V(-.75 + 6.4 * min(u, 1) + .6 * max(0, min(u - 1, .4)), 2.6 * np.sin(np.pi * np.clip(u, 0, 1)) + .55 * np.clip(u, 0, 1), 5.7), 165 * float(np.clip(u, 0, 1)), 1.
    def carica(C):
        if C.sc.stage is not se or not (T('carica') <= C.t < T('botta') + 3.2): return
        p, roll, u = bx(C.tt); belva(C, p, 270, 1.12, roll, 22. if C.t < T('botta') else -10., fase=C.tt * 13.8 if C.t < T('botta') else T('botta') * 13.8 + 2.2 * (C.tt - T('botta')), ampio=34. if C.t < T('botta') else 26.)
        if 0 <= C.t - T('botta') < 1.2: FX.dust(C, T('botta') + .75, (5.6, .1, 5.7), size=1.7, n=8, spread=1.3, dur=1.6, seed=3)
    sc.draw(carica); sc.sfx('passi_corsa', t=t, gain=.6, dur=2.6); sc.sfx('bestia', t=t + .1, gain=.6, seed=2)
    M['carta'] = t + .9; ga.reach('R', (-4.0, 1.45, 3.6), t=t + .7, dur=.5, fade=.18, point=(1, .1, -.5), palm=(0, 0, 1))
    def carta(C):
        u = (C.t - T('carta')) / .7
        if C.sc.stage is se and 0 <= u <= 1: p = V(-4.0, 1.45, 3.6) + V(3.6, .25, -2.6) * u; C.pg.draw(once('carta_', lambda: box(.10, .15, .006, (0, -.075, 0))), mat('light', '#ffd0e8', glow=.6), xf=X4(p, 900 * u)); FX.cards(C, p[None], .45, .45, FX.GLOW('#ffc0f0', '#c040ff', .7, .7))
    sc.draw(carta); sc.sfx('carte_gioco', t=t + .9, gain=.6)
    sc.cut('free', t=t, eye=(-7.0, 1.6, 1.0), at=(-2.2, 1.2, 5.2), eye2=(-6.6, 1.55, 1.3), fov=50, hide=('ross', 'magneto')); sc.wait(1.7)
    ga.look('rogue', t=sc.t); ga.mood('paura', .6, t=sc.t)
    R.dice(3, (0, 'gambit', 118, 'cu', D(push=.04, hide=('rogue',))), look=False, dopo=.0)
    t = sc.t; rg.turn(96, t=t - .1, fade=.2); rg.look((2, 1.2, 5.7), t=t - .1); M['botta'] = t + .55; rg.mood('duro', 1., t=t); rg.hands(None, 'pugno', t=t)
    rg.reach('R', (-3.3, 1.45, 5.5), t=t + .05, dur=.3, fade=.16, point=(-1, 0, 0), palm=(0, 0, 1)); rg.reach('R', (-2.05, 1.40, 5.68), t=t + .42, dur=.45, fade=.12, point=(1, 0, 0), palm=(0, -1, 0))
    sc.cut('free', t=t, eye=(-2.6, 1.35, 1.0), at=(-1.5, 1.35, 5.7), eye2=(-2.4, 1.35, 1.3), fov=48, hide=('ross', 'magneto')); sc.sfx('colpo_corpo', t=t + .55, gain=1.); sc.sfx('bestia', t=t + .65, gain=.55, seed=7); sc.sfx('tonfo', t=t + 1.35, gain=.8); sc.wait(1.8)
    rg.look('gambit', t=sc.t - .2); rg.turn(232, t=sc.t - .2, fade=.5); rg.hands(None, None, t=sc.t); rg.mood('dubbio', .8, t=sc.t)
    R.dice(4, (0, 'rogue', 262, 'cu', D(push=.04, hide=('gambit',))), look=False, dopo=.25)
    ga.mood('mezzo', 1., t=sc.t); ga.look('rogue', t=sc.t)
    R.dice(5, (0, 'gambit', 70, 'cu', D(push=.04, hide=('rogue',))), look=False, dopo=.35)

    # ================================================================ the Five Streets, the roof
    t = sc.t; M['tetto'] = t; sc.su(te); sc.bed('strada', t, None, .10)
    for r in (rs, mg, ga, rg, st_o): r.leave(t)
    os_, fi = R.cast('osborn -.75 .6 90 fermo +no -; fisk.mani .78 .6 270 fermo +no -'); os_.enter(t); fi.enter(t); os_.look('fisk', t=t); fi.look('osborn', t=t); os_.mood('duro', .8, t=t); fi.mood('mezzo', .6, t=t)
    CASSA = mat('wood', '#7a5436', '#573a26', p=(.10, 0, .9, .004), rim=.3)
    sc.draw(lambda C: C.sc.stage is te and (C.pg.draw(once('cassa702_', lambda: box(.55, .72, .45, (0, 0, .6))), CASSA), C.pg.draw(once('scatola_', lambda: join([box(.34, .20, .26, (0, .72, .6)), box(.36, .035, .28, (0, .92, .6))])), mat('metal', '#3a3430', '#b09870', '#6a5a48', '#14100e', p=(.3, .8, .3, 0, 0)))))
    fi.reach('R', (.20, .98, .62), t=t, dur=12, fade=.01, point=(-1, 0, 0), palm=(0, -1, 0)); fi.reach('L', (.24, .98, .48), t=t, dur=12, fade=.01, point=(-1, 0, .2), palm=(0, -1, 0))
    sc.cut('free', t=t, eye=(-3.4, 2.5, -6.2), at=(.6, 1.4, 2.0), eye2=(-3.0, 2.3, -5.6), fov=46); sc.wait(2.6)
    R.dice(6, (0, 'free', D(eye=(.55, 1.72, -1.15), at=(-.72, 1.55, .6), eye2=(.48, 1.70, -.95), fov=30)), look=False, dopo=.2)
    R.dice(7, (0, 'fisk', 322, 'cu', D(push=.04)), look=False, dopo=.35)
    # three windows, three of them
    t = sc.t; M['salto'] = t
    pk = sc.role('parker.ragno', at=(-2.1, 4.6), yaw=180, do='fermo', talk=(('parla2',), .0)); fl = sc.role('filo.ragno', at=(-1.1, 4.6), yaw=180, do='fermo', talk=(('parla4',), .0)); ms = sc.role('maestro.ragno', at=(2.0, 4.6), yaw=180, do='fermo', talk=(('parla2',), .0))
    for r, x0, x1, z1, d in ((pk, -2.1, -2.3, 2.3, .15), (fl, -1.1, -.6, 2.9, .40), (ms, 2.0, 1.9, 2.4, .65)):
        r.leave(0); r.enter(t + d); r.at(x0, 4.7, 180, t=t + d, y=.95); r.fly((x1, 0., z1), .6, h=.55, c='accovacciato', t=t + d + .02, yaw=180); r.look('osborn', t=t + d); sc.sfx('mantello', t=t + d, gain=.5, seed=int(d * 10)); sc.sfx('tonfo', t=t + d + .62, gain=.35, seed=int(d * 20))
    os_.turn(14, t=t + .2, fade=.5); os_.look('filo', t=t + .3); fi.look('parker', t=t + .3); os_.mood('paura', .5, t=t + .5)
    sc.cut('free', t=t, eye=(-.6, 1.5, -4.6), at=(.0, 1.2, 3.6), eye2=(-.5, 1.5, -4.2), fov=50); sc.wait(1.9)
    # a glider, two threads, a punch, and a right hand that pulls harder than its owner wanted
    t = sc.t; M['lotta'] = t; AL = aliante()
    def volo(C):
        u = (C.t - T('lotta')) / 1.8
        if C.sc.stage is te and 0 <= u <= 1: p = V(-9 + 16 * u, 3.3 - 2.6 * np.sin(np.pi * u) * .5, -1.5 + 3.0 * u); [C.pg.draw(q, VERDI()[i] if i < 3 else VERDI()[0], xf=X4(p, 66)) for i, q in enumerate(())] if False else C.pg.draw(AL, VERDI(), xf=Y4(p, 66, RZ(-18 + 36 * u), s=1.15))
    sc.draw(volo); sc.sfx('aliante', t=t + .1, gain=.7, dur=1.8)
    pk.go((-1.6, 1.3), t=t + .05, gait='corsa', yaw=130, end='fermo'); pk.look('osborn', t=t); ms.go((1.0, 1.7), t=t + .1, gait='corsa', yaw=225, end='fermo'); ms.look('osborn', t=t)
    for r, S_ in ((pk, 'R'), (ms, 'L')): r.reach(S_, ('osborn:handR', (0, 0, 0)), t=t + .7, dur=30, fade=.22, rel=False) if False else r.reach(S_, (r.pos[0] + (.55 if S_ == 'R' else -.55), 1.35, r.pos[2] - .35), t=t + .75, dur=3.0, fade=.2, point=((1, 0, -.6) if S_ == 'R' else (-1, 0, -.6)), palm=(0, -1, 0))
    def fili(C):
        if C.sc.stage is not te or not (T('lotta') + .95 <= C.t < T('strappo') + 1.6) or not (C.on('parker') and C.on('osborn')): return
        h = C.hand('osborn', 'R')[:3, 3]
        for nm, S_ in (('parker', 'R'), ('maestro', 'L')): C.on(nm) and tela(C, C.hand(nm, S_)[:3, 3], h, r=.008, cala=.02)
    M['strappo'] = 1e9; sc.draw(fili); sc.sfx('tela', t=t + .95, gain=.7); sc.sfx('tela', t=t + 1.05, gain=.6, seed=5)
    os_.at(-.55, .7, 40, t=t); os_.look('parker', t=t); os_.mood('duro', 1., t=t); os_.hands(None, 'pugno', t=t)
    os_.reach('R', (-.95, 1.45, .95), t=t + .9, dur=.35, fade=.2, point=(-.6, 0, .8), palm=(1, 0, 0)); os_.reach('R', (-1.35, 1.40, 1.30), t=t + 1.3, dur=.45, fade=.10, point=(-.7, 0, .7), palm=(0, -1, 0))
    pk.at(-1.6, 1.3, 130, t=t + 1.25, do='accovacciato') if False else pk.lean(z=-24, t=t + 1.3, fade=.15); pk.lean(z=0, t=t + 2.3, fade=.4); sc.sfx('mazza_fende', t=t + 1.3, gain=.6)
    os_.go((-1.05, 1.05), t=t + 1.45, speed=1.6, gait='zoppo', yaw=300, end='fermo'); os_.look('osborn:handR', t=t + 2.0, head=1.0); os_.mood('paura', .8, t=t + 2.0); fi.mood('paura', .5, t=t + 1.2)
    sc.cut('free', t=t, eye=(1.9, 1.7, -3.6), at=(-.6, 1.35, 1.2), eye2=(1.6, 1.65, -3.2), fov=46); sc.wait(2.7)
    fl.go((-.1, 2.3), t=sc.t - .4, gait='corsa', yaw=240, end='fermo'); fl.look('maestro', t=sc.t); fl.reach('R', ('osborn:handR', (0, 0, 0)), t=sc.t + .1, dur=2.0, fade=.25, rel=False) if False else fl.reach('R', (-.75, 1.30, 1.45), t=sc.t + .1, dur=2.0, fade=.25, point=(-.8, .0, -.5), palm=(0, -1, 0))
    R.dice(8, (0, 'filo', 214, 'cu', D(push=.05, hide=('osborn', 'parker'))), look=False, dopo=.3); M['strappo'] = sc.t - 1.6

    # ================================================================ the Two Waters
    t = sc.t; M['mare'] = t; sc.su(ma); sc.bed('acqua', t, None, .28); sc.bed('fiamma', t, None, .0) if False else None
    for r in (os_, fi, pk, fl, ms): r.leave(t)
    tn, sh = R.cast('tony.coperta .0 3.5 0 fermo +no -; shuri -.85 2.6 24 fermo +no -'); fu = sc.role('johnny.fuoco', at=(1.2, 15), yaw=184, do='fermo', talk=(('parla2',), .0))
    for r in (tn, sh, fu): r.leave(0); r.enter(t)
    M['fine_mare1'] = 1e9
    fu.at(1.2, 15, 184, t=t, y=4.6, do='fermo'); [fu.at(1.2 + .25 * np.sin(k), 15, 184, t=t + k * .8, y=4.6 + .28 * np.sin(k * 1.7), do='fermo') for k in range(1, 14)]
    ma.sale = lambda t_: float(st_((t_ - T('mare') - .2) / 4.0)) if t_ < T('mare2') else 1.; M['mare2'] = 1e9
    tn.look('johnny', t=t); sh.look('tony', t=t); tn.mood('duro', .6, t=t); sh.mood('duro', .9, t=t)
    def fiamme(C):
        if C.sc.stage is not ma or not C.on('johnny'): return
        X = C.ev['johnny']['X'][C.i]; G = lambda n: X[I[n]]
        P_ = [G('head') + V(0, .14, 0), G('neck'), G('chest'), G('mid'), G('hips')]; W = [.20, .22, .30, .24, .24]
        for S_ in 'LR':
            for a_, b_, w in (('arm', 'fore', .12), ('fore', 'hand', .11), ('leg', 'shin', .15), ('shin', 'foot', .12)): P_ += [G(a_ + S_), (G(a_ + S_) + G(b_ + S_)) / 2]; W += [w, w]
            P_.append(G('hand' + S_)); W.append(.12)
        P_ = np.array(P_); W = np.array(W); back = -C.pg.Rc[2] * -.12; n = len(P_)
        FX.cards(C, P_ + back, W * 1.15, W * 2.6, FX.FLAME(C.tt * 1.5, c1='#ffd040', c2='#ff7a1a', c3='#c02808', a=.92), seed=np.arange(n) * 1.3, base=True)
        FX.cards(C, G('chest')[None], 1.9, 1.9, FX.GLOW('#ffd890', '#ff6a18', .45, .6))
    sc.draw(fiamme); sc.sfx('boato', t=t + .2, gain=.45); sc.sfx('mare', t=t, gain=.4, dur=9.); sc.sfx('fiamma_arriva', t=t + .6, gain=.5)
    sc.cut('free', t=t, eye=(2.6, 2.6, -6.6), at=(0, 3.0, 18), eye2=(2.2, 2.4, -5.6), fov=54); sc.wait(3.6)
    R.dice(9, (0, 'free', D(eye=(.55, 1.68, 4.35), at=(-.8, 1.55, 2.6), eye2=(.48, 1.66, 4.2), fov=34)), look=False, dopo=.15)
    tn.look('shuri', t=sc.t - .2); tn.mood('mezzo', .8, t=sc.t)
    R.dice(10, (0, 'tony', 328, 'cu', D(push=.05, hide=('shuri',))), look=False, dopo=.3)

    # ================================================================ back in the mud: the second dose
    t = sc.t; M['dose'] = t; sc.su(se)
    for r in (tn, sh, fu): r.leave(t)
    bn = sc.role('banner', at=(-1.9, 1.4), yaw=82, do='fermo', talk=(('parla2',), .0)); gr = sc.role('ross.gonfio', alias='rossone', at=(1.9, 2.4), yaw=262, do='fermo', talk=(('parla4',), .0)); hk = sc.role('hulk', at=(-5.2, .6), yaw=84, do='fermo', talk=(('parla4',), .0))
    for r in (bn, gr, hk): r.leave(0)
    rs.enter(t); rs.at(1.6, 2.4, 262, t=t); mg.enter(t); mg.at(-.9, 6.2, 190, t=t); bn.enter(t); M['peso'] = t + .3; M['gonfia'] = t + 1.7; gr.enter(M['gonfia']); rs.leave(M['gonfia'])
    for S_, sg in (('R', -1), ('L', 1)): mg.reach(S_, (-.9 - sg * .42, 2.05, 6.3), t=t + .2, dur=200, fade=.5, point=(0, 1, .2), palm=(0, 1, .3))
    mg.mood('sforzo', 1., t=t + .3); mg.look((-.9, 4, 17), t=t); bn.look('rossone', t=t); rs.look('banner', t=t); bn.mood('duro', .8, t=t); gr.look('banner', t=t); gr.mood('duro', 1., t=t)
    rs.reach('R', (1.0, 1.55, 2.0), t=t + .15, dur=.5, fade=.25, point=(-.4, .2, -.9), palm=(0, 0, 1))
    def siringa(C):
        if C.sc.stage is not se: return
        u = C.t - T('dose') - .7
        if 0 <= u < 1.4: p = V(1.0, 1.55, 2.0) + V(-1.3 * u, 2.0 * u - 4.9 * u * u, -.9 * u); p[1] = max(.03, p[1]); C.pg.draw(once('siringa_', lambda: join([cyl(.024, .17, (0, -.085, 0), 10), cyl(.003, .07, (0, .085, 0), 6), cyl(.012, .05, (0, -.135, 0), 8)])), mat('metal', '#c8d0d8', '#ffffff', '#e0e8ee', '#4a525a', p=(.3, .9, .4, 0, 0)), xf=X4(p, 40, RX(500 * min(u, .55))))
        g = (C.t - T('gonfia') + .6) / 1.2
        if 0 <= g <= 1: FX.cards(C, np.array([[1.75, 1.5, 2.4]]), 2.0 + 2.0 * g, 2.8 + 1.4 * g, FX.GLOW('#ff9060', '#c01808', .9 * np.sin(np.pi * g), .8))
    sc.draw(siringa); sc.sfx('cuore', t=t + .9, gain=.7); sc.sfx('cuore', t=t + 1.35, gain=.8); sc.sfx('boato', t=t + 1.7, gain=.6); sc.sfx('saluto_gola', t=t + 1.9, gain=.6) if False else sc.sfx('sforzo', t=t + 1.8, gain=.8)
    sc.cut('free', t=t, eye=(-1.6, 1.6, -1.8), at=(1.5, 1.7, 2.5), eye2=(-1.3, 1.6, -1.5), fov=44, hide=('banner',)); sc.wait(3.0)
    sc.cut('free', eye=(1.2, .5, 2.2), at=(-.9, 2.4, 8.0), eye2=(1.0, .55, 2.6), fov=50, hide=('rossone', 'banner')); sc.sfx('metallo_vibra', t=sc.t, gain=.7); sc.wait(1.5)
    R.dice(11, (0, 'banner', 112, 'cu', D(push=.05)), look=False, dopo=.25)
    # behind him the trees bend
    t = sc.t; M['piega'] = t; se.piega = lambda t_: float(st_((t_ - T('piega')) / .7) * (1 - st_((t_ - T('piega') - 2.6) / 1.2)))
    hk.enter(t + .5); hk.go((-3.6, 1.1), t=t + .55, speed=1.6, yaw=84, end='fermo'); bn.turn(268, t=t + .7, fade=.6); bn.look('hulk:head', t=t + .7); hk.look('banner:head', t=t + .8); hk.mood('duro', .5, t=t + .6); bn.mood('calmo', .8, t=t + 1.2)
    sc.sfx('legno_geme', t=t, gain=.8); sc.sfx('passo_gigante', t=t + .7, gain=.7); sc.sfx('passo_gigante', t=t + 1.3, gain=.8, seed=3)
    sc.cut('free', t=t, eye=(2.4, 1.5, -.9), at=(-4.6, 1.9, 1.3), eye2=(2.2, 1.45, -.6), fov=46, hide=('rossone',)); sc.wait(2.2)
    R.dice(12, (0, 'free', D(eye=(-1.6, 1.6, -.5), at=(-3.6, 2.25, 1.1), eye2=(-1.7, 1.62, -.4), fov=34, hide=('rossone', 'banner'))), look=False, dopo=.2)
    R.dice(13, (0, 'free', D(eye=(-3.0, 2.2, -.6), at=(-1.9, 1.6, 1.4), eye2=(-2.9, 2.15, -.4), fov=34, hide=('rossone', 'hulk'))), look=False, dopo=.25)
    # they run together, and half way there is one of them
    t = sc.t; M['uno'] = t + .95; bn.turn(84, t=t, fade=.25); hk.look('rossone', t=t); bn.look('rossone', t=t)
    bn.go((-.55, 2.1), t=t + .15, speed=2.6, gait='corsa', end=None); hk.go((-.9, 2.0), t=t + .15, speed=3.2, gait='corsa', end=None); bn.leave(M['uno'])
    def uno(C):
        g = (C.t - T('uno') + .35) / .9
        if C.sc.stage is se and 0 <= g <= 1: FX.cards(C, np.array([[-.8, 1.3, 2.05]]), 3.0 * np.sin(np.pi * g) + .3, 3.4 * np.sin(np.pi * g) + .3, FX.GLOW('#eaffd0', '#40d040', .95 * np.sin(np.pi * g), .8))
    sc.draw(uno); sc.cut('free', t=t, eye=(-.4, 1.7, -3.6), at=(-.8, 1.45, 2.1), eye2=(-.4, 1.65, -3.2), fov=44); sc.sfx('passo_gigante', t=t + .4, gain=.7, seed=5); sc.sfx('boato', t=t + .95, gain=.55); sc.wait(1.35)
    L = Lotta(R, forza=1.0); gr.look('hulk', t=sc.t - .3); gr.mood('paura', .5, t=sc.t - .2)
    t = sc.t; T1 = L.colpo('hulk', 'rossone', 'pugno', t=t + .75, a_='testa', esito='vola', suono='corpo', forza=1.3, d=3.4); M['pugno'] = T1
    sc.cut('free', t=t, eye=(1.2, 1.5, -3.6), at=(1.7, 1.5, 2.4), eye2=(1.3, 1.45, -3.3), fov=48); sc.sfx('granito', t=T1, gain=.8); sc.wait(2.0)
    # the red comes off him like a crust
    t = sc.t; M['crosta'] = t; gr.leave(t)
    old = sc.role('ross.uomo', alias='rossv', at=(3.9, 2.6), yaw=262, do='a_terra', talk=(('parla2',), .0)); old.leave(0); old.enter(t); old.mood('triste', .8, t=t); hk.go((2.2, 2.4), t=t + .5, speed=1.0, yaw=84, end='fermo') if False else None
    def crosta(C):
        u = C.t - T('crosta')
        if C.sc.stage is not se or not (0 <= u < 2.4): return
        q = np.random.default_rng(12); n = 90; p0 = np.array([3.9, .5, 2.6]) + q.normal(0, .35, (n, 3)) * [1, .6, 1]; v = q.normal(0, 1.1, (n, 3)) + [0, 1.6, 0]; p = p0 + v * u + [0, -2.4 * u * u, 0]; p[:, 1] = np.maximum(p[:, 1], .03)
        for j in range(n): C.pg.draw(once('scaglia_', lambda: rock(1., 3, (0, 0, 0), (1, .25, 1), k=.5, cut=6)), mat('flat', '#a83c30', '#6a1c18', rim=.5), xf=X4(p[j], 40 * j + 200 * min(u, .7), RX(30 * j), s=.035 + .045 * q.random()))
    sc.draw(crosta); sc.sfx('sacco', t=t + .05, gain=.7); sc.sfx('coccio', t=t + .2, gain=.45)
    sc.cut('free', t=t, eye=(1.2, 1.9, -.6), at=(3.9, .45, 2.6), eye2=(1.6, 1.8, -.3), fov=40, hide=('hulk',)); sc.wait(2.8)

    # ================================================================ the roof: the street opens
    t = sc.t; M['porte'] = t; sc.su(te); te.porta = lambda t_: float(np.clip((t_ - T('porte') - .2) / .7, 0, 1)) if t_ < T('lancio') else 1.; M['lancio'] = 1e9
    for r in (mg, hk, old): r.leave(t)
    for r in (os_, pk, fl, ms): r.enter(t)
    os_.at(-.4, -1.6, 20, t=t); pk.at(-4.2, 1.0, 120, t=t); fl.at(3.6, -1.0, 290, t=t); ms.at(2.4, -2.4, 318, t=t); fi.enter(t); fi.at(-3.0, -2.8, 40, t=t)
    PAR = (('vecchio', 'vecchio2', -.55, 1.4, 0.0), ('doomstadt-19f', 'sarta2', .55, 1.9, .9), ('bimbo', 'bimbo2', -.2, 2.9, 1.8)); folla = []
    for nm, al, x, z, d in PAR:
        for k, nn in enumerate((None, al)):
            r = sc.role(nm, alias=nn, at=(-.22 + .44 * k, 5.6), yaw=180, do='fermo', talk=(('parla2',), .0)) if nn else sc.role(nm, at=(-.22, 5.6), yaw=180, do='fermo', talk=(('parla4',), .0))
            r.leave(0); r.enter(t + d + .5); r.go((-.20 + .40 * k, 4.2), (x + .5 * k, z), t=t + d + .55, speed=1.25, yaw=186, end='fermo'); r.look('osborn', t=t + d + 1.2); r.mood('calmo', .8, t=t); folla.append(r)
    os_.turn(354, t=t + .4, fade=.6); os_.look('vecchio', t=t + 1.6)
    sc.sfx('porta', t=t + .25, gain=.8); sc.sfx('passi', t=t + 1.0, gain=.4, dur=3.2)
    sc.cut('free', t=t, eye=(-3.0, 2.3, -4.6), at=(.1, 1.0, 3.6), eye2=(-2.6, 2.1, -4.0), fov=46); sc.wait(4.2)
    R.dice(14, (0, 'free', D(eye=(-.7, 1.62, -.75), at=(-.35, 1.45, 1.4), eye2=(-.65, 1.60, -.55), fov=34, hide=('osborn',))), look=False, dopo=.2)
    R.dice(15, (0, 'free', D(eye=(-.1, 1.66, -1.3), at=(-.30, 1.42, 1.4), eye2=(-.1, 1.64, -1.05), fov=38, hide=('osborn',))), look=False, dopo=.35)
    sc.lines[-1]['also'] = ('vecchio',)
    # the list, and the page before theirs
    t = sc.t; M['elenco'] = t; os_.at(-.4, -1.6, 354, t=t); LIB = once('registro_', lambda: join([box(.20, .018, .27, (-.102, 0, 0)), box(.20, .018, .27, (.102, 0, 0))])); RIGHE = once('righe_', lambda: join([box(.15 - .05 * ((i * 7 + k) % 3 == 0), .002, .006, (sg * .102 - .012 * ((i * 7 + k) % 3 == 0), .0185, -.105 + .019 * i)) for k, sg in enumerate((-1, 1)) for i in range(12)]))
    os_.reach('L', (-.24, 1.14, -1.24), t=t, dur=200, fade=.3, point=(.5, -.1, 1), palm=(0, 1, 0)); os_.reach('R', (-.56, 1.14, -1.24), t=t, dur=2.0, fade=.3, point=(-.5, -.1, 1), palm=(0, 1, 0)); M['cade'] = 1e9; M['vola_su'] = 1e9
    def elenco(C):
        if C.sc.stage is not te or C.t < T('elenco'): return
        u = C.t - T('cade')
        if u < 0 and C.on('osborn'): p = (C.hand('osborn', 'L')[:3, 3] + C.hand('osborn', 'R')[:3, 3]) / 2 + V(0, .045, .05); yw, rx = 174, -22
        else:
            k = float(np.clip(u / 1.0, 0, 1)); p0 = V(-.40, 1.16, -1.15); p1 = V(4.4, 2.45, 2.4); p = p0 * (1 - k) + p1 * k + V(0, 1.6 * np.sin(np.pi * k), 0); yw, rx = 174 + 500 * k, -22 + 260 * k
            if u > 1.6: return
        C.pg.draw(LIB, mat('flat', '#e8dcc0', '#a89a80', rim=.3), xf=Y4(p, yw, RX(rx))); C.pg.draw(RIGHE, mat('flat', '#3a3030', '#241c1c'), xf=Y4(p, yw, RX(rx)))
    sc.draw(elenco); os_.look((-.40, .9, -1.0), t=t, head=1.0); os_.mood('dubbio', .7, t=t)
    sc.cut('free', t=t, eye=(-.45, 2.35, -.35), at=(-.40, 1.20, -1.28), eye2=(-.45, 2.30, -.45), fov=44, hide=('vecchio', 'vecchio2', 'doomstadt-19f', 'sarta2', 'bimbo', 'bimbo2')); sc.sfx('libro', t=t + .4, gain=.6); sc.wait(1.8)
    os_.mood('paura', .9, t=sc.t)
    R.dice(16, (0, 'osborn', 338, 'cu', D(push=.07, hide=('vecchio', 'vecchio2', 'bimbo', 'bimbo2'))), look=False, dopo=.35)
    t = sc.t; M['cade'] = t + .75; os_.hands(None, 'aperta', t=t + .3) if False else None; os_.reach('R', (-.05, 1.30, -1.05), t=t + .25, dur=1.6, fade=.3, point=(.6, .3, 1), palm=(0, 1, 0)); os_.look('osborn:handR', t=t, head=1.0)
    sc.cut('free', t=t, eye=(-2.2, 1.9, -3.4), at=(.9, 1.6, .2), eye2=(-2.0, 1.85, -3.1), fov=50); sc.sfx('carte_gioco', t=t + .8, gain=.4); sc.sfx('fiamma_arriva', t=t + 1.75, gain=.55); sc.wait(2.6)
    ms.go((.55, -1.2), t=sc.t - 1.2, speed=1.4, yaw=292, end='fermo'); ms.look('osborn', t=sc.t); os_.look('maestro', t=sc.t); os_.turn(68, t=sc.t, fade=.6); os_.mood('triste', 1., t=sc.t - .1)
    R.dice(17, (0, 'osborn', 40, 'cu', D(push=.04)), look=False, dopo=.4); os_.mood('triste', 1., t=sc.lines[-1]['t0'] + .02)
    R.dice(18, (0, 'maestro', 310, 'cu', D(push=.04)), look=False, dopo=.6)
    # he sits down on the edge, and does not get up
    t = sc.t; M['seduto'] = t; os_.at(-1.2, -8.22, 0, t=t, y=.71 - sedile(os_.b), do='seduto'); os_.look((-1.2, .2, -6.4), t=t, head=.8); os_.mood('triste', 1., t=t); os_.hands(None, None, t=t)
    os_.release(t=t, fade=.01); ms.at(.6, -.4, 180, t=t)
    for r in folla: r.leave(t)
    fi.leave(t)
    sc.cut('free', t=t, eye=(1.6, 1.5, -5.4), at=(-1.2, 1.05, -8.2), eye2=(1.2, 1.45, -5.8), fov=38); sc.wait(2.6)
    # the mirror of the lamp, a thread each
    t = sc.t; M['specchio'] = t; M['adesso'] = 1e9
    pk.at(2.6, .6, 30, t=t); fl.at(3.0, 4.3, 140, t=t); ms.at(6.4, .9, 300, t=t)
    SP = V(4.4, 2.72, 2.4); SPM = once('specchio_', lambda: join([cyl(.30, .04, (0, -.02, 0), 24)]))
    def specchio(C):
        if C.sc.stage is not te or C.t < T('specchio'): return
        u = C.t - T('adesso'); p = SP + (V(0, 0, 0) if u < 0 else V(-1.6 * min(u, 1.0), 1.0 * np.sin(np.pi * min(u / 1.0, 1)) - 2.0 * np.clip(u - .4, 0, .8), -1.9 * min(u, 1.0))); p[1] = max(.05, p[1])
        C.pg.draw(SPM, mat('metal', '#c8e8d8', '#ffffff', '#e8fff4', '#3a6a52', p=(.2, 1., .5, 0, 0)), xf=Y4(p, 215, RX(90 if u < .6 else 90 - 90 * min(1, (u - .6) / .4))))
        if T('luce_via') > C.t: FX.cards(C, p[None], 1.0, 1.0, FX.GLOW('#eafff0', '#40e080', .5, .6))
        for nm, S_ in (('parker', 'R'), ('filo', 'L'), ('maestro', 'R')):
            if C.on(nm) and u < .9: tela(C, C.hand(nm, S_)[:3, 3], p, r=.007, cala=.06 if u < 0 else .0)
    M['luce_via'] = 1e9; sc.draw(specchio); te.luce = lambda t_: t_ < T('luce_via')
    for r, S_ in ((pk, 'R'), (fl, 'L'), (ms, 'R')):
        d_ = SP - V(r.pos[0], SP[1], r.pos[2]); d_ = d_ / np.linalg.norm(d_); r.look(tuple(SP), t=t); r.reach(S_, tuple(V(r.pos[0], 1.42, r.pos[2]) + d_ * .50), t=t + .05, dur=60, fade=.3, point=tuple(d_ + [0, .3, 0]), palm=(0, -1, 0))
    sc.sfx('tela', t=t + .2, gain=.6); sc.sfx('tela', t=t + .35, gain=.5, seed=8)
    sc.cut('free', t=t, eye=(1.0, 2.5, -3.2), at=(4.2, 1.9, 2.4), eye2=(1.3, 2.4, -2.8), fov=46); sc.wait(1.3)
    pk.look('filo', t=sc.t); fl.look('parker', t=sc.t)
    R.dice(19, (0, 'parker', 34, 'cu', D(push=.04, hide=('maestro',))), look=False, dopo=.05)
    ms.look('parker', t=sc.t - .1); R.dice(20, (0, 'maestro', 252, 'cu', D(push=.02)), look=False, dopo=.05)
    t = sc.t; M['adesso'] = t + .2
    for r, S_ in ((pk, 'R'), (fl, 'L'), (ms, 'R')): d_ = SP - V(r.pos[0], SP[1], r.pos[2]); d_ = d_ / np.linalg.norm(d_); r.reach(S_, tuple(V(r.pos[0], 1.25, r.pos[2]) + d_ * .08), t=t + .15, dur=1.5, fade=.16, point=tuple(d_), palm=(0, -1, 0)); r.lean(x=-10, t=t + .15, fade=.18)
    sc.cut('free', t=t, eye=(1.0, 2.5, -3.2), at=(3.8, 1.8, 2.0), eye2=(1.1, 2.45, -3.0), fov=48); sc.sfx('strappo_su', t=t + .2, gain=.8); sc.sfx('coccio_gira', t=t + .9, gain=.5); sc.wait(1.6)

    # ================================================================ the sea: the boy who burns
    t = sc.t; M['mare2'] = t; sc.su(ma)
    for r in (os_, pk, fl, ms): r.leave(t)
    tn.enter(t); fu.enter(t)
    fu.at(1.2, 15, 184, t=t, y=4.6, do='fermo'); [fu.at(1.2, 15, 184, t=t + k * .8, y=4.6 + .2 * np.sin(k * 1.7), do='fermo') for k in range(1, 12)]
    tn.at(1.0, 6.5, 0, t=t, y=3.2, do='fermo'); M['volo'] = t
    tn.fly((1.2, 4.6, 13.7), 2.4, h=1.0, c='affanno', t=t + .05, yaw=0); tn.look('johnny', t=t); tn.mood('calmo', .9, t=t)
    sc.sfx('mantello', t=t, gain=.8, dur=2.4); sc.sfx('mare', t=t, gain=.35, dur=8.)
    sc.cut('free', t=t, eye=(-6.0, 4.0, 5.0), at=(1.2, 4.9, 11.5), eye2=(-5.2, 4.4, 7.0), fov=46); sc.wait(2.4)
    tn.at(1.2, 13.75, 0, t=t + 2.45, y=4.6, do='fermo'); fu.look('tony', t=sc.t - .5); fu.mood('paura', 1., t=sc.t - .5)
    R.dice(21, (0, 'free', D(eye=(-.6, 6.35, 12.3), at=(1.2, 6.15, 15), eye2=(-.45, 6.3, 12.6), fov=34, hide=('tony',))), look=False, dopo=.15)
    R.dice(22, (0, 'free', D(eye=(2.9, 6.3, 16.0), at=(1.2, 6.05, 13.75), eye2=(2.75, 6.28, 15.8), fov=34, hide=('johnny',))), look=False, dopo=.2)
    # he holds him; they fall together
    t = sc.t; M['presa'] = t + .5; fu.look('tony', t=t); tn.at(1.2, 13.75, 0, t=t, y=4.6, do='fermo')
    tn.go if False else None; tn.fly((1.2, 4.6, 14.52), .5, c='affanno', t=t, yaw=0)
    for S_, sg in (('R', -1), ('L', 1)): tn.reach(S_, (1.2 - sg * .14, 4.6 + 1.20, 15.14), t=t + .2, dur=100, fade=.35, point=(sg, 0, .3), palm=(0, 0, -1))
    sc.cut('free', t=t, eye=(-3.4, 5.6, 12.4), at=(1.2, 5.85, 14.8), eye2=(-3.0, 5.6, 12.8), fov=38); sc.sfx('mantello', t=t + .2, gain=.6); sc.wait(1.5)
    t = sc.t; M['cade_mare'] = t
    tn.air = True; fu.air = True
    fu.fly((1.2, -3.4, 15.0), 1.05, c='affanno', t=t, yaw=184); tn.fly((1.2, -3.4, 14.52), 1.05, c='affanno', t=t, yaw=0)
    M['splash'] = t + .72
    def vapore(C):
        u = C.t - T('splash')
        if C.sc.stage is not ma or u < 0 or u > 6: return
        q = np.random.default_rng(9)
        if u < 1.0: n = 60; a = q.uniform(0, 6.28, n); r_ = q.uniform(.2, 1.0, n); vy = q.uniform(3., 7.5, n); P_ = np.stack([1.2 + r_ * np.cos(a) * (1 + 2.4 * u), -1.3 + vy * u - 7. * u * u, 14.8 + r_ * np.sin(a) * (1 + 2.4 * u)], 1); P_ = P_[P_[:, 1] > -1.35]; len(P_) and FX.cards(C, P_, .42, .42, FX.GLOW('#ffffff', '#c0e8e0', .7, .9))
        n = 26; a = q.uniform(0, 6.28, n); r_ = q.uniform(.0, 2.6, n); ph = q.uniform(0, 1, n); w = np.mod(u * .45 + ph, 1.); P_ = np.stack([1.2 + r_ * np.cos(a), -1.2 + 3.2 * w, 14.8 + r_ * np.sin(a)], 1); fade = float(np.clip(1 - (u - 2.5) / 3.0, 0, 1)); FX.cards(C, P_, 1.9, 1.9, FX.SMOKE(C.tt * .2, '#ffffff', '#dce8e4', '#b0c4c4', a=.55 * fade, ink=0.), seed=np.arange(n) * 1.7)
    sc.draw(vapore); ma.verde = lambda t_: float(st_((t_ - T('splash')) / 1.8))
    sc.sfx('vento_alto', t=t, gain=.5, dur=1.); sc.sfx('tuffo', t=t + .72, gain=1.); sc.sfx('vapore', t=t + .8, gain=.8, dur=3.)
    sc.cut('free', t=t, eye=(-8.5, 2.2, 6.0), at=(1.2, 1.6, 14.8), eye2=(-8.0, 1.8, 6.6), at2=(1.2, -.4, 14.8), fov=50); sc.wait(4.0)
    # they come up, two of them, under one blanket
    t = sc.t; M['su2'] = t; tn.leave(t); fu.leave(t); tb = sc.role('tony.coperta', alias='tonyb', at=(.84, 13.6), yaw=64, do='fermo', talk=(('parla2',), .0)); jo = sc.role('johnny', alias='johnny2', at=(1.34, 13.85), yaw=232, do='fermo', talk=(('parla4',), .0))
    for r, x, z, yw, y in ((tb, .86, 13.6, 62, -2.62), (jo, 1.38, 13.86, 236, -2.40)):
        r.air = True; r.leave(0); r.enter(t); r.at(x, z, yw, t=t, y=y - .5); [r.at(x, z, yw, t=t + .1 * k, y=y - .5 + .5 * st_(k / 8) + .03 * np.sin(k * .7), do='fermo') for k in range(1, 60)]
    jo.mood('paura', .4, t=t); jo.look((.86, -.55, 13.6), t=t, head=.5); tb.look('johnny2', t=t); tb.mood('mezzo', .8, t=t)
    sc.cut('free', t=t, eye=(2.55, -.42, 11.5), at=(1.12, -.92, 13.72), eye2=(2.40, -.46, 11.75), fov=32); sc.sfx('tuffo', t=t + .1, gain=.35); sc.wait(1.8)
    R.dice(23, (0, 'free', D(eye=(-.15, -.90, 12.55), at=(1.36, -.82, 13.86), eye2=(-.08, -.90, 12.7), fov=30, hide=('tonyb',))), look=False, dopo=.25); sc.lines[-1]['also'] = ('johnny2',)
    R.dice(24, (0, 'free', D(eye=(2.3, -.70, 12.55), at=(.90, -.96, 13.6), eye2=(2.2, -.72, 12.7), fov=30, hide=('johnny2',))), look=False, dopo=.6); sc.lines[-1]['also'] = ('tonyb',)

    # ================================================================ the ship goes down to the sea
    t = sc.t; M['passa'] = t; sc.su(se)
    for r in (tb, jo): r.leave(t)
    al0, va0, nb0 = se.alza, se.va, se.nebbia
    se.alza = lambda t_: al0(t_) + float(9.2 * st_((t_ - T('passa')) / 3.0)) * (t_ >= T('passa')); se.va = lambda t_: (-46. * st_((t_ - T('passa') - .3) / 7.0), 0., -30. * st_((t_ - T('passa') - .3) / 6.0)) if t_ >= T('passa') else va0(t_); se.nebbia = lambda t_: nb0(t_) if t_ < T('passa') else .5
    faro_qui = (-3.0, 0., 16.0)
    lg = [sc.role('legionario.nudo', alias=f'capo{i}', at=(x, z), yaw=y, do='fermo', talk=(('parla1',), .0)) for i, (x, z, y) in enumerate(((-3.2, 3.6, 70), (-4.4, 5.2, 90), (5.0, 4.0, 280), (-2.6, 6.8, 110)))]
    for r in lg: r.leave(0); r.enter(t); r.look((-4, 9, 8), t=t, head=1.0); r.mood('calmo', 1., t=t)
    old.enter(t); old.at(1.9, 4.6, 270, t=t, do='fermo'); old.look((-4, 8, 6), t=t); mg.enter(t); mg.at(-.6, 7.6, 130, t=t); mg.release(t=t, fade=.01); mg.look((-6, 8, 8), t=t); mg.mood('stanco', .8, t=t); hk.enter(t); hk.at(6.8, 7.0, 260, t=t)
    sc.sfx('metallo_vibra', t=t, gain=.7); sc.sfx('boato', t=t + .2, gain=.5); sc.sfx('vento_alto', t=t + .4, gain=.45, dur=5.)
    sc.cut('free', t=t, eye=(4.5, 1.0, -7.0), at=(-3.0, 7.0, 10), eye2=(4.3, 1.0, -6.6), at2=(-12.0, 9.0, 0), fov=58); sc.wait(4.6)
    # soldiers who had never seen it take off their helmets, and put down their arms
    t = sc.t; M['posa'] = t; se.nave_via = True
    LA = once('lancia_', lambda: join([cyl(.020, 2.4, (0, -1.2, 0), 8), turned([(0, 1.2), (.06, 1.28), (0, 1.55)], (0, 0, 0), 8)])); EL = once('elmo_', lambda: join([turned([(.17, 0), (.165, .08), (.11, .16), (.0, .19)], (0, 0, 0), 16), rope([(0, .06, .17), (0, .24, .02), (0, .10, -.17)], .022, 6)]))
    def armi(C):
        if C.sc.stage is not se or C.t < T('posa'): return
        for i, r in enumerate(lg):
            k = float(np.clip((C.t - T('posa') - .5 - .35 * i) / .9, 0, 1)); n_ = f'capo{i}'
            if not C.on(n_): continue
            p0 = C.hand(n_, 'R')[:3, 3]; h0 = C.ev[n_]['X'][C.i][I['head']] + V(0, .09, 0); fw_ = V(np.sin(np.radians(r.yaw)), 0, np.cos(np.radians(r.yaw))); p = p0 * (1 - k) + (V(r.pos[0], .03, r.pos[2]) + fw_ * .75) * k
            C.pg.draw(LA, mat('wood', '#5a3a26', '#2e1c14', p=(.1, 0, .9, .004), rim=.3), xf=Y4(p, r.yaw + 90, RZ(2 + 88 * k)))
            C.pg.draw(EL, mat('metal', '#b08a3c', '#ffe8a0', '#d0aa58', '#4a3414', p=(.3, .85, .35, 0, 0)), xf=X4(h0 * (1 - k) + (V(r.pos[0], .02, r.pos[2]) + fw_ * .55 + [.25, 0, .1]) * k + [0, .5 * np.sin(np.pi * k), 0], 40 * i + 90 * k, s=1.2))
    sc.draw(armi)
    for i, r in enumerate(lg): r.look((r.pos[0] + 2, .1, r.pos[2]), t=t + .4 + .3 * i, head=.8); r.lean(x=30, t=t + .5 + .35 * i, fade=.5); r.lean(x=0, t=t + 1.5 + .35 * i, fade=.6); r.look((-20, 3, -10), t=t + 2.0 + .3 * i)
    sc.sfx('ferro_stretto', t=t + 1.2, gain=.5); sc.sfx('metallo_taglio', t=t + 1.8, gain=.25); sc.sfx('coperchio', t=t + 2.4, gain=.3)
    sc.cut('free', t=t, eye=(1.2, 1.5, -.6), at=(-3.4, 1.1, 5.0), eye2=(.9, 1.45, -.2), fov=50, hide=('ross',)); sc.wait(3.2)
    old.look('capo0', t=sc.t); old.mood('duro', 1., t=sc.t)
    R.dice(25, (0, 'free', D(eye=(-.1, 1.66, 3.9), at=(1.9, 1.56, 4.6), eye2=(.05, 1.65, 3.95), fov=36)), look=False, dopo=.5); sc.lines[-1]['also'] = ('rossv',)
    # nobody. The lighthouse, with no deck under it any more, begins to go
    t = sc.t; M['crolla'] = t; se.faro_a = faro_qui; se.tempio = lambda t_: float(.0 if t_ < T('crolla') else .34 * st_((t_ - T('crolla')) / 4.0))
    old.look((-3, 4, 16), t=t + .3); old.turn(344, t=t + .2, fade=.8); mg.go((.8, 6.0), t=t + .4, speed=1.1, yaw=210, end='fermo'); mg.look('ross', t=t + .6)
    for r in lg: r.look((-3, 4, 16), t=t)
    sc.sfx('crollo', t=t + .3, gain=.5); sc.sfx('legno_geme', t=t + 1.2, gain=.6)
    sc.cut('free', t=t, eye=(3.4, 1.4, 1.2), at=(-3.0, 3.6, 16), eye2=(3.0, 1.5, 2.0), fov=44); sc.wait(2.6)
    R.dice(26, (0, 'magneto', 214, 'cu', D(push=.04)), look=False, dopo=.3); sc.lines[-1]['also'] = ('magneto',)
    old.turn(30, t=sc.t - .1, fade=.6); old.look('magneto', t=sc.t); old.mood('triste', .8, t=sc.t)
    R.dice(27, (0, 'free', D(eye=(2.9, 1.66, 6.0), at=(1.9, 1.58, 4.6), eye2=(2.8, 1.65, 5.85), fov=32)), look=False, dopo=.6); sc.lines[-1]['also'] = ('rossv',)
    # he goes back into the lighthouse. He straightens his jacket
    t = sc.t; M['rientra'] = t; old.go((-2.4, 14.6), t=t + .2, speed=1.5, yaw=344, end='fermo'); old.look((-3, 3, 16), t=t)
    sc.cut('free', t=t, eye=(2.2, 2.0, 3.4), at=(-1.2, 1.3, 11), eye2=(1.8, 1.9, 4.4), fov=40, hide=('magneto', 'hulk')); sc.wait(2.6)
    t = sc.t; old.at(-2.7, 14.9, 164, t=t, do='fermo'); old.look((0, 1.6, 6), t=t); old.reach('R', (-2.80, 1.02, 14.70), t=t + .15, dur=.9, fade=.3, point=(.3, .2, -.2), palm=(0, 0, 1)); old.reach('L', (-2.58, 1.02, 14.68), t=t + .15, dur=.9, fade=.3, point=(-.3, .2, -.2), palm=(0, 0, 1))
    sc.cut('free', t=t, eye=(-2.3, 1.55, 12.3), at=(-2.72, 1.32, 14.9), eye2=(-2.35, 1.53, 12.55), fov=32, hide=('magneto', 'hulk')); sc.sfx('fruscio', t=t + .4, gain=.5); sc.wait(2.2)
    # three green lights go out at the same instant
    t = sc.t; M['spegne'] = t; se.luce = lambda t_: t_ < T('spegne') + .7; M['luce_via'] = t + 1.9; ma.luce = lambda t_: t_ < T('spegne') + 3.1
    for r in (old,): r.leave(t)
    sc.cut('free', t=t, eye=(1.0, 2.0, 5.0), at=(-3.0, 4.4, 16), fov=34, hide=('magneto', 'hulk')); sc.sfx('clic', t=t + .7, gain=1.); sc.wait(1.2)
    sc.su(te); sc.cut('free', eye=(1.2, 2.2, -2.6), at=(4.4, 2.4, 2.4), fov=34); sc.sfx('clic', t=t + 1.9, gain=1.); sc.wait(1.2)
    sc.su(ma); sc.cut('free', eye=(2.4, 2.6, -2.0), at=(0, 6.0, 30), fov=34); sc.sfx('clic', t=t + 3.1, gain=1.); sc.wait(2.4)
    return R.fine(.3, 1.)
