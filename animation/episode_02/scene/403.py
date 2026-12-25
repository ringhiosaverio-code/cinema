"""403 — il cambio. Dieci posti, una ragazza; e una discesa in cui un dio accorcia il passo"""
from ink.regista import *; from ink.ep2e import *
def scene():
    na, di = Stiva(), Discesa(); [(x.build(), setattr(x, 'made', True)) for x in (na, di)]; R = Regia(403, na, 'capsula', ['ronzio .10'], 'cambio', dentro=.5, side=1, far=3.); sc, M = R.sc, R.M; sc.saldo = 1; R.fov_ = dict(cu=34, mcu=40, ms=46); D = dict
    i, d = R.cast('ines 1.22 -.2 270 seduto2 +ginocchia @.02; doom 0 60 0 fermo -'); i.mood('paura', .35, t=-1); i.look((-1.3, .9, -1.2), t=-1)
    def P_(r, x, z, yaw, t, do='fermo'): r.release(t=t); r.at(x, z, yaw, t=t, do=do)
    sc.cut('free', t=0, eye=(-.75, 1.75, 2.95), at=(.35, .75, -.9), eye2=(-.62, 1.68, 2.75), fov=66); sc.wait(3.0); i.look((-1.35, .8, .9), t=sc.t - .2); sc.cut('mcu', 'ines', az=292, push=.08); sc.wait(1.9)
    t = sc.t; M['giu'] = t; sc.su(di); sc.room('galleria', t=t); sc.bed('vuoto', t, t + 60, .16); d.enter(t)
    def coppia(z, t, T=6.): P_(d, -.55, z, 0, t); P_(i, .50, z + .10, 0, t); i.arms(None, t=t, fade=.01); d.go((-.55, z + .86 * T), t=t, speed=.86, yaw=0, end='fermo'); i.go((.50, z + .10 + .86 * T), t=t, speed=.86, yaw=0, end='fermo'); [r.look((0, di.SL * 24 + .8, 24), t=t) for r in (d, i)]
    coppia(3.2, t, 9); sc.cut('free', t=t, eye=(.15, 2.25, .3), at=(0, -1.6, 14), eye2=(.12, 2.15, .8), fov=60); sc.wait(2.6)
    t = sc.t; coppia(6.0, t); [sc.sfx('passo_ferro', t=t + .12 + .62 * k, gain=.35) for k in range(3)]; sc.cut('free', t=t, eye=(1.05, di.SL * 9.6 + .42, 9.6), at=(-.05, di.SL * 7.2 + .28, 7.2), eye2=(1.05, di.SL * 11 + .42, 11.), at2=(-.05, di.SL * 8.6 + .28, 8.6), fov=48); sc.t = t + 1.7
    t = sc.t; coppia(7.6, t, 14); i.look('doom', t=t); i.mood('paura', .4, t=t); R.dice(1, (0, 'ines', 330, 'mcu', D(track='follow', lag=1, hide=('doom',))), look=False, dopo=.3); d.look('ines', t=sc.t - .2); R.dice(2, (0, 'doom', 30, 'cu', D(track='follow', lag=1, hide=('ines',))), look=False, dopo=.55); i.look((0, di.SL * 24 + .8, 24), t=sc.t); i.mood('dubbio', .4, t=sc.t)
    R.dice(3, (0, 'free', D(eye=(-.2, di.SL * 18 + 1.35, 18.4), at=(0, di.SL * 13 + 1.25, 12.6), eye2=(-.2, di.SL * 19 + 1.35, 19.2), at2=(0, di.SL * 14 + 1.25, 13.8), fov=44)), look=False, dopo=.5); d.look((0, di.SL * 24, 24), t=sc.t); a = R.dice(4, (0, 'doom', 348, 'cu', D(track='follow', lag=1, push=.05, hide=('ines',))), look=False, dopo=.5)
    t = sc.t; M['filo'] = t; P_(d, -.55, 21.0, 0, t); P_(i, .50, 21.1, 0, t); d.go((-.55, 22.5), t=t, speed=.8, yaw=0, end='fermo'); i.go((.50, 22.6), t=t, speed=.8, yaw=0, end='fermo'); [r.look((0, di.SL * 24, 24), t=t) for r in (d, i)]; sc.sfx('filo', t=t + 1.2, gain=.22); y = di.SL * 24; sc.cut('free', t=t, eye=(.25, y + 1.75, 18.4), at=(0, y + 1.05, 24.2), eye2=(.15, y + 1.55, 19.4), at2=(0, y + .85, 24.2), fov=60); sc.t = t + 3.0
    i.look((.5, di.SL * 22.6 + 1.15, 25.0), t=sc.t - .3); i.mood('stupore', .4, t=sc.t); sc.cut('cu', 'ines', az=18, push=.08, hide=('doom',), luce=.3); sc.wait(1.8)
    return R.fine(.3, .5)
