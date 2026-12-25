"""1102 — quanto vi serve. Un bottone, un nome, un conto rifatto, una risata; e sul crinale la montagna si alza"""
from ink.regista import *; from ink.ep2i import *; from ink.ep2g import Terrazza; from ink.ep2e import Monte
from ink.props import bucket
from ink.crowd import Crowd

def scene():
    st = Terrazza(); mo = Monte(); mo.build(); mo.made = True
    R = Regia(1102, st, 'aperto', ['vento .10'], 'undici_ancora', dentro=.7, side=1, far=4.0); sc, M = R.sc, R.M; sc.saldo = 1; D = dict; R.fov_ = dict(cu=30, mcu=38, ms=46); V = np.array
    ultimo_giorno(sc, st)
    T = lambda k: M.get(k, 1e9)
    for k in ('nome', 'conto', 'risata', 'monte', 'bottone', 'occhio'): M[k] = 1e9
    doom, kr, steve, reed, em = R.cast('doom.nudo 0 0 270 fermo +no =doom; kristoff -.99 .02 90 fermo +no; steve -2.3 -.55 72 fermo +no; reed 1.25 -.85 308 fermo +no; emerald 2.05 .55 255 fermo +no')
    doom.look('kristoff:head', t=-1, head=1.0); kr.look('doom:head', t=-1, head=1.0); steve.look('kristoff:head', t=-1, head=.8); reed.look('doom:head', t=-1, head=.8); em.look('doom:head', t=-1, head=.8)
    doom.mood('dolce', .8, t=-1); kr.mood('calmo', 1., t=-1); steve.mood('dolce', .6, t=-1); reed.mood('serio', .8, t=-1); em.mood('serio', .6, t=-1)
    MANO = lambda C, n, S_='R': np.asarray(C.hand(n, S_), float)[:3, 3]
    SE = [mat('wood', '#8a6a4c', '#624632', p=(.12, 0, .9, .004), rim=.3), mat('metal', '#5c6474', '#d0dae4', '#8c98a8', '#1b1f2a', p=(.3, .8, .3, 0, 0)), mat('water', '#5a7a8c', '#8ab0c0', '#dcecf4', '#4a6074', p=(.02,), scale=8)]
    secchio = Cosa(R, bucket(), SE); secchio.due('kristoff', 0, off=(0, -.03, .02)); kr.arms('vassoio', t=0, fade=.01)
    oro = mat('metal', '#c8a050', '#fff0b0', '#e0c070', '#5a3c10', p=(.3, .9, .4, 0, 0)); tondo = turned([(.0, -.004), (.014, -.003), (.014, .003), (.0, .005)], (0, 0, 0), 14, rot=RX(90))
    def bottone(C):
        if C.sc.stage is not st or not C.on('kristoff'): return
        X_ = np.asarray(C.ev['kristoff']['X'][C.i], float); h = X_[I['head']]; c = X_[I['chest']] if 'chest' in I else h - [0, .30, 0]; yw = np.radians(kr.yaw); f = V([np.sin(yw), 0, np.cos(yw)])
        C.pg.draw(tondo, oro, xf=X4(tuple(c + (h - c) * .42 + f * .085), kr.yaw))
    sc.draw(bottone)
    def parla(k, who, az, dopo=.4, fov=30, kind='cu', **kw):
        a = sc.say(f'1102.{k}', gest=0, look=False); sc.cut(kind, who, t=a['t0'] - .08, az=az, fov=fov, **kw); sc.t = a['t1'] + dopo
    # ---------------------------------------------------------- the man without a mask
    doom.do('in_ginocchio', t=0); doom.lean(x=4, t=0)
    sc.cut('free', t=0, eye=(.4, 1.55, 4.0), at=(-.3, 1.0, -.2), eye2=(.2, 1.45, 3.3), fov=44); sc.wait(2.6)
    parla(1, 'doom', 318, push=.06, hide=('kristoff', 'steve'))
    kr.mood('dubbio', .5, t=sc.t); parla(2, 'kr', 52, dopo=.6, push=.05, hide=('doom',)) if False else parla(2, 'kristoff', 52, dopo=.6, push=.05, hide=('doom',))
    t = sc.t; M['bottone'] = t
    for S_, q in (('R', -1), ('L', 1)): doom.reach(S_, ('kristoff:head', (-.06 * q, -.17, .13)), t=t, dur=2.2, fade=.6, point=(-1, .1, -q * .25), palm=(0, -.3, -q))
    doom.look('kristoff:head', t=t, head=.6); sc.sfx('fruscio', t=t + .8, gain=.5, seed=2)
    sc.cut('free', t=t, eye=(-.62, 1.18, -1.75), at=(-.56, 1.0, .0), eye2=(-.62, 1.15, -1.55), fov=36, hide=('steve', 'reed', 'emerald')); sc.wait(2.6)
    t = sc.t; doom.reach('R', ('kristoff:head', (.02, -.26, -.14)), t=t, dur=1.6, fade=.5, point=(-1, 0, 0), palm=(-1, 0, 0))
    kr.go((-1.62, -.30), t=t + .3, speed=.6, yaw=82, end='fermo'); steve.look('kristoff:head', t=t, head=1.0); doom.look('kristoff:head', t=t, head=1.0); kr.look('steve:head', t=t + .5, head=1.0); doom.mood('triste', .7, t=t + .6)
    sc.cut('free', t=t, eye=(-.55, 1.45, 2.4), at=(-.95, .95, -.25), eye2=(-.7, 1.42, 2.2), fov=42); sc.wait(2.2)
    # ---------------------------------------------------------- "he was asking for you"
    t = sc.t; doom.do('fermo', t=t); doom.lean(x=0, t=t, fade=.8); doom.look('steve:head', t=t + .4, head=1.0)
    for S_, q in (('R', -1), ('L', 1)): steve.reach(S_, ('kristoff:head', (.14 * q, -.19, -.03)), t=t, dur=4., fade=.7, point=(1, -.3, 0), palm=(0, -1, 0))
    steve.look('doom:head', t=t + .5, head=1.0); sc.cut('free', t=t, eye=(1.1, 1.6, 2.3), at=(-.9, 1.25, -.25), eye2=(.9, 1.6, 2.15), fov=40, hide=('emerald',)); sc.wait(1.4)
    parla(3, 'doom', 300, dopo=.7, push=.07, hide=('emerald', 'reed'))
    # ---------------------------------------------------------- the name
    t = sc.t; M['nome'] = t; reed.go((.78, -.55), t=t, speed=.55, yaw=300, end='fermo'); reed.mood('dolce', .9, t=t); doom.turn(62, t=t + .1, fade=.5); doom.look('reed:head', t=t + .2, head=1.0); doom.mood('calmo', .6, t=t)
    parla(4, 'reed', 290, dopo=.4, push=.07, hide=('emerald',))
    t = sc.t; doom.turn(8, t=t + .4, fade=1.2); doom.look((2.0, 9.0, 30.), t=t + .5, head=1.0); doom.mood('triste', .8, t=t + .8); doom.blink(t + 2.0, .7)
    sc.cut('cu', 'doom', t=t, az=34, fov=30, push=.05, hide=('reed', 'emerald', 'steve', 'kristoff')); sc.wait(1.8)
    sc.cut('free', t=sc.t, eye=(-.5, 1.5, -2.6), at=(.4, 2.6, 2.0), eye2=(-.4, 1.5, -2.3), fov=56, hide=('steve', 'kristoff')); sc.wait(2.2)
    t = sc.t; doom.turn(58, t=t, fade=.6); doom.look('reed:head', t=t + .2, head=1.0); doom.mood('serio', .8, t=t); parla(5, 'doom', 92, dopo=.3, push=.06, hide=('reed', 'emerald'))
    # ---------------------------------------------------------- the sum, and the sum again
    t = sc.t; M['conto'] = t; reed.look((.35, .3, -.2), t=t, head=.9); reed.mood('sforzo', .5, t=t)
    reed.reach('R', lambda tt, t=t: np.stack(np.broadcast_arrays(.62 + .045 * np.sin((np.asarray(tt, float) - t) * 9), 1.24 + .02 * np.sin((np.asarray(tt, float) - t) * 14), -.42 + .03 * np.cos((np.asarray(tt, float) - t) * 9)), -1), t=t, dur=3.6, fade=.4, point=(-.6, .7, .3), palm=(-.4, 0, .9))
    sc.cut('free', t=t, eye=(-.75, 1.70, .65), at=(.88, 1.58, -.66), eye2=(-.6, 1.68, .52), fov=34, hide=('doom', 'steve', 'kristoff', 'emerald')); sc.wait(1.7)
    reed.blink(sc.t, .4); reed.mood('stupore', .8, t=sc.t + .3); sc.cut('free', t=sc.t, eye=(-.2, 1.48, -.05), at=(.86, 1.66, -.62), eye2=(-.08, 1.50, -.1), fov=30, hide=('doom', 'steve', 'kristoff', 'emerald')); sc.wait(1.8)
    reed.mood('triste', .7, t=sc.t); reed.look('doom:head', t=sc.t, head=1.0); parla(6, 'reed', 306, dopo=.9, push=.08, hide=('emerald',))
    # ---------------------------------------------------------- the laugh
    t = sc.t; M['risata'] = t; doom.mood('stupore', 1., t=t); sc.cut('cu', 'doom', t=t, az=82, fov=30, push=.03, hide=('reed', 'emerald')); sc.wait(.9)
    t = sc.t; doom.mood('ride', 1., t=t); sc.sfx('risata_doom', t=t + .05, gain=1.0); doom.blink(t + .2, 1.4)
    for i in range(7): doom.lean(x=(-9, -3)[i % 2], t=t + .16 * i, fade=.14)
    doom.lean(x=0, t=t + 1.3, fade=.5); doom.look((.9, 2.6, -.6), t=t + .1, head=.8); doom.look('reed:head', t=t + 1.4, head=1.0)
    sc.cut('cu', 'doom', t=t, az=74, fov=34, push=.04, hide=('reed', 'emerald')); sc.wait(2.1)
    t = sc.t; doom.mood('sorriso', .9, t=t); em.go((2.5, .80), t=t + .05, speed=1.0, back=True, yaw=255, end='fermo'); em.mood('stupore', 1., t=t); sc.sfx('fruscio', t=t + .1, gain=.6, seed=7)
    sc.cut('free', t=t, eye=(.7, 1.6, 2.9), at=(2.0, 1.2, .2), eye2=(.6, 1.6, 2.7), fov=42, hide=('steve', 'kristoff')); sc.wait(1.8)
    # ---------------------------------------------------------- the ridge
    sh = R.cast('shalla 0 0 0 fermo +no')
    PER = 4.6; mo.respiro = lambda q: float(np.sin(2 * np.pi * q / PER) * (1 - float(st_((q - T('occhio') - 1.) / .6)))); mo.apre = lambda q: float(st_((q - T('occhio')) / 2.2))
    y0 = float(mo.quota(0, 0)) + .55; sh.leave(0)
    sc.su(mo); t = sc.t
    for r in (doom, kr, steve, reed, em): r.leave(t)
    sh.enter(t); sh.at(0, 0, 20, t=t); P1 = (0, y0, 0); sh.fly(P1, 60., t=t, c='fermo', f0=0, f1=60., yaw=20, p0=P1, fade=.01, via=lambda tt: np.stack([0 * np.asarray(tt, float) + P1[0], P1[1] + .09 * np.sin(2 * np.pi * np.asarray(tt, float) / PER), 0 * np.asarray(tt, float) + P1[2]], -1)); sh.arms('aperte', .35, t=t, fade=.01); sh.mood('calmo', .6, t=t); sh.look((6, y0 + 1.4, 20), t=t)
    M['occhio'] = t + 1.9; sc.bed('vento_alto', t, t + 14, .5) if False else sc.sfx('vento_alto', t=t, gain=.45, d=6.)
    sc.sfx('canticchia', t=t + .1, gain=.35, seed=2)
    sc.cut('free', t=t, eye=(4.6, y0 - .6, 7.6), at=(-.4, y0 + 1.2, 0), eye2=(4.1, y0 - .5, 7.0), fov=44); sc.wait(1.9)
    t = sc.t; sh.mood('serio', .9, t=t); sh.look((0, 30, 30), t=t); sc.sfx('mano_pietra', t=t + .2, gain=.9); sc.sfx('boato', t=t + .3, gain=.7, seed=3)
    sc.cut('free', t=t, eye=(-34, 58, 70), at=(0, 40, 14), eye2=(-30, 56, 66), fov=50); sc.wait(2.6)
    t = sc.t; sh.arms(None, t=t, fade=.3); sh.reach('R', (1.2, y0 + 1.9, -3.0), t=t + .1, dur=60, fade=.45, point=(.25, .15, -1), palm=(0, -1, 0)); sh.look((3, y0 + 4, -40), t=t)
    sc.cut('free', t=t, eye=(3.6, y0 + .6, 3.4), at=(.2, y0 + 1.25, -.4), eye2=(3.2, y0 + .65, 3.1), fov=38); sc.wait(1.3)
    a = sc.say('1102.7', gest=0, look=False); sh.mood('duro', .8, t=a['t0']); sc.cut('cu', 'shalla', t=a['t0'] - .08, az=54, fov=30, push=.08); sc.t = a['t1'] + .7
    # and the mountain stands up
    t = sc.t; M['monte'] = t; K = 62.; gb = cast('galactus').b; hy = float(gb.h[BN['head']][1]) * K
    folla = Crowd(['galactus'], do='fermo', n=1, cells=(.009, .016)).place(np.array([[20., 0, 80.]]), 180., kind=[0], phase=0, scale=K); folla.tint = np.array([[2.6, 2.7, 3.4, 0.]])
    def colosso(C, t=t):
        if C.sc.stage is not mo or C.t < t: return
        y = -.62 * hy * (1 - float(st_((C.t - t - .3) / 4.5))) - 6.
        folla.draw(C, X=np.array([[20., y, 80.]]), near=1e9, keep=np.array([True]))
        for q_ in (-1, 1): p = np.array([20. + q_ * .032 * K, y + hy + .065 * K, 80. - .105 * K]); FX.cards(C, p[None], 4.6, 2.2, FX.GLOW('#ffffff', '#8fb4ff', .9, .5)); FX.cards(C, p[None], 17., 11., FX.GLOW('#cfe0ff', '#4a70d0', .25, .8))
    sc.draw(colosso)
    sc.sfx('crollo', t=t + .2, gain=1.0, seed=2); sc.sfx('boato', t=t + 1.2, gain=1.0, seed=5); sc.sfx('boato', t=t + 3.6, gain=.9, seed=8); sc.sfx('mano_pietra', t=t + 2.2, gain=.8, seed=3)
    sc.draw(lambda C, t=t: C.sc.stage is mo and C.t > t and FX.dust(C, t + .4, (20, float(mo.quota(20, 25)), 45), size=9., n=34, spread=42., dur=6.5, seed=19, col='#e8eefc', a=.75))
    sc.cut('free', t=t, eye=(-46, y0 - 4, -62), at=(14, y0 + 30, 80), eye2=(-52, y0 - 8, -70), at2=(16, y0 + 55, 100), fov=62); sc.wait(3.6)
    sh.look((22, y0 + 40, 120), t=sc.t); sh.release(t=sc.t, fade=.5); sc.cut('free', t=sc.t, eye=(-10, y0 + 3, -58), at=(16, y0 + 40, 80), eye2=(-9, y0 + 2.6, -50), at2=(18, y0 + 52, 80), fov=58); sc.wait(3.2)
    return R.fine(.4, 1.3)
