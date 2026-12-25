"""905 — un minuto. Nella terra dei morti un uomo grande seduto su una pietra dice come è andata; e un altro, che non è chi sembra, gli fa compagnia"""
from ink.regista import *; from ink.ep2i import *; from ink.cresta import porta_lume

def scene():
    gr = Grigio(); R = Regia(905, gr, None, ['vento .10'], 'quiete9', dentro=.7, side=1, far=2.8); sc, M = R.sc, R.M; sc.saldo = 1; D = dict; R.fov_ = dict(cu=30, mcu=38, ms=46); V = V3
    T = lambda k: M.get(k, 1e9)
    th, lo, wa, cs = R.cast('thor.mani .0 -.05 0 fermo +no; logan 1.3 7.0 190 fermo +no; deadpool -.6 7.4 180 fermo +no =wade; cantastorie 5.0 -9.0 340 fermo +no')
    cs.leave(0); h = .53
    th.at(.0, .02, 0, t=-1, y=h - sedile(th.b), do='seduto'); th.mood('triste', .9, t=-1); th.look((.1, .2, 1.6), t=-1, head=.9); th.lean(x=14, t=-1, fade=.1)
    for S_, q in (('L', 1), ('R', -1)): th.reach(S_, (q * .10, .66, .42), t=-1, dur=300, fade=.01, point=(-q * .7, -.3, .7), palm=(-q, 0, 0))
    # the lantern in Logan's left hand, held a little forward
    def mano(C):
        if C.sc.stage is not gr or not C.on('logan'): return None
        return np.asarray(C.hand('logan', 'L'), float)[:3, 3]
    sc.draw(lambda C: mano(C) is not None and porta_lume(C, X4(mano(C) + [0, -.012, 0], 20, RX(5 * np.sin(C.tt * 3.1))), C.tt))
    lo.go((.78, 1.55), t=.2, speed=1.25, yaw=204, end='fermo'); wa.go((-.82, 1.72), t=.25, speed=1.28, yaw=156, end='fermo')
    lo.mood('serio', .8, t=-1); lo.look('thor:head', t=-1, head=.8); wa.look('thor:head', t=-1, head=.9)
    sc.cut('free', t=0, eye=(.3, 3.2, 11.0), at=(.0, .8, 1.0), eye2=(.0, 2.5, 6.2), fov=44); sc.sfx('vento_alto', t=.1, gain=.5, dur=5.); sc.wait(5.0)
    sc.cut('free', t=sc.t, eye=(1.3, 1.25, 2.7), at=(.0, .92, .0), eye2=(1.1, 1.22, 2.4), fov=34, hide=('wade', 'logan')); sc.wait(2.0)
    R.dice(1, (0, 'wade', 140, 'cu', D(push=.04, hide=('logan',))), look=False, dopo=.5)
    t = sc.t; th.look('wade:head', t=t + .2, head=1.0); th.lean(x=4, t=t + .2, fade=.8)
    sc.cut('cu', 'thor', az=346, t=t, push=.06, fov=30, hide=('wade', 'logan')); sc.wait(1.7)
    lo.mood('serio', 1., t=sc.t)
    R.dice(2, (0, 'logan', 214, 'cu', D(push=.04, hide=('wade',))), look=False, dopo=.3)
    th.look('logan:head', t=sc.t - .4, head=.8)
    R.dice(3, (0, 'thor', 16, 'cu', D(push=.05, hide=('wade', 'logan'))), (.34, 'thor', 48, 'cu', D(push=.06, hide=('wade', 'logan'))), (.62, 'thor', 352, 'cu', D(push=.12, hide=('wade', 'logan'))), look=False, dopo=.35)
    th.look((.1, .3, 1.6), t=sc.t - .3, head=.9); th.lean(x=12, t=sc.t - .3, fade=.8)
    R.dice(4, (0, 'thor', 340, 'cu', D(push=.05, hide=('wade', 'logan'))), look=False, dopo=.8)
    lo.look('thor:head', t=sc.t, head=.9); lo.mood('dubbio', .9, t=sc.t)
    R.dice(5, (0, 'logan', 196, 'cu', D(push=.03, hide=('wade',))), look=False, dopo=.3)
    th.look('logan:head', t=sc.t, head=1.0); th.lean(x=4, t=sc.t, fade=.8); th.mood('calmo', 1., t=sc.t)
    R.dice(6, (0, 'thor', 20, 'cu', D(push=.07, hide=('wade', 'logan'))), (.6, 'free', D(eye=(-2.6, 1.7, -1.9), at=(.4, 1.0, 1.0), eye2=(-2.4, 1.65, -1.8), fov=40)), look=False, dopo=.6)
    # ---------------------------------------------------------- out of the grey, a thin man
    t = sc.t; cs.enter(t); cs.at(4.4, -8.0, 330, t=t, do='fermo'); cs.go((1.55, -.55), t=t + .1, speed=1.15, yaw=285, end='fermo'); cs.mood('calmo', .9, t=t); cs.look('thor:head', t=t, head=.8)
    sc.cut('free', t=t, eye=(-2.9, 1.65, 1.9), at=(2.0, 1.0, -3.6), eye2=(-2.7, 1.58, 1.6), fov=40, hide=('logan', 'wade')); sc.sfx('metallo_vibra', t=t + .5, gain=.18, seed=8); sc.wait(3.6)
    sc.cut('cu', 'cantastorie', az=320, t=sc.t, push=.05, fov=30, hide=('thor', 'logan', 'wade')); sc.wait(2.6)
    t = sc.t; th.release(t=t, fade=.4); th.lean(x=0, t=t, fade=.5); th.at(.0, .12, 0, t=t, y=0, do='fermo'); th.turn(80, t=t + .2, fade=.9); th.look('cantastorie:head', t=t, head=1.0); th.mood('stupore', .9, t=t)
    lo.look('cantastorie:head', t=t, head=.9); wa.look('cantastorie:head', t=t, head=.9)
    sc.cut('free', t=t, eye=(1.2, 1.5, 3.9), at=(.6, 1.25, -.2), eye2=(1.1, 1.55, 3.6), fov=40, hide=('logan', 'wade')); sc.sfx('fruscio', t=t + .1, gain=.8); sc.sfx('tonfo', t=t + .3, gain=.25, seed=7); sc.wait(1.9)
    th.mood('triste', .8, t=sc.t)
    R.dice(7, (0, 'thor', 66, 'cu', D(push=.06, hide=('cantastorie', 'logan', 'wade'))), look=False, dopo=.5)
    cs.mood('triste', .7, t=sc.t)
    R.dice(8, (0, 'cantastorie', 292, 'cu', D(push=.06, hide=('thor', 'logan', 'wade'))), look=False, dopo=.6)
    # he makes room on the stone
    t = sc.t; th.at(-.36, .02, 8, t=t, y=h - sedile(th.b), do='seduto'); th.look('cantastorie:head', t=t, head=.9); th.mood('sorriso', .7, t=t + .4)
    th.reach('L', (.30, .60, .02), t=t + .2, dur=1.6, fade=.5, point=(1, -.3, .1), palm=(0, -1, 0))
    cs.at(1.2, .25, 290, t=t, do='fermo'); cs.look('thor:head', t=t, head=.9); cs.mood('sorriso', .6, t=t + .5)
    lo.look('thor:head', t=t, head=.9); wa.look('thor:head', t=t, head=.9)
    sc.cut('free', t=t, eye=(.5, 1.35, 3.0), at=(.2, .85, .0), eye2=(.45, 1.32, 2.8), fov=42, hide=('logan', 'wade')); sc.wait(2.1)
    t = sc.t; cs.at(.50, .04, 352, t=t, y=h - sedile(cs.b), do='seduto'); cs.look((.2, .7, 3.0), t=t + .6, head=.7); th.release(t=t, fade=.5); th.look((-.2, .7, 3.0), t=t + .8, head=.7)
    lo.look('cantastorie:head', t=t, head=.8)
    sc.cut('free', t=t, eye=(.1, 1.45, 3.5), at=(.05, .95, .0), eye2=(.5, 2.4, 7.8), fov=44); sc.sfx('tonfo', t=t + .1, gain=.3, seed=2); sc.wait(4.2)
    return R.fine(.4, 1.2)
