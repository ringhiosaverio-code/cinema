"""604 — due posti. Una cella grande come una piazza, qualcuno di spalle, e un metro di panca"""
from ink.regista import *; from ink.ep2g import *
def scene():
    ce = Cella(); ce.build(); ce.made = True
    R = Regia(604, ce, 'grotta', ['vuoto .10'], 'posti', dentro=.5, side=1, far=4.); sc, M = R.sc, R.M; sc.saldo = 1; R.fov_ = dict(cu=32, mcu=38, ms=46); D = dict
    hu, ba = R.cast('hulk .35 -2.0 180 fermo +no; banner .0 8.1 180 fermo +no')
    h = sedile(hu.b); hb = sedile(ba.b)
    # the block is as high as the big one needs; the small one gets a step of stone on it
    ce.put(box(1.1, max(.05, hb - .46), 1.0, (.1 + 1.15, .46, -2.05)) if hb > .48 else box(.01, .01, .01, (0, -1, 0)), PIETRA('#59627a', '#454c66', '#77819c', (.5, .3)))
    hu.at(.35, -2.0, 180, t=-1, do='seduto', y=.46 - h); hu.lean(x=12, t=-1, fade=.01); hu.mood('triste', .5, t=-1)
    sc.cut('free', t=0, eye=(.95, 2.02, 9.75), at=(.1, 1.40, -2.0), eye2=(.8, 2.0, 9.3), fov=44); ba.go((.0, 6.8), t=.4, speed=.6, end='fermo'); sc.wait(2.9)
    sc.cut('free', eye=(2.6, 1.9, 1.6), at=(.2, 1.35, -2.1), eye2=(2.2, 1.85, 1.2), fov=44); sc.wait(1.6)
    t = sc.t; ba.at(.0, 6.8, 180, t=t); hu.turn(128, t=t, fade=1.0); hu.look('banner', t=t + .3)
    R.dice(1, (0, 'free', D(eye=(1.05, 1.95, 1.0), at=(.30, 1.60, -2.0), eye2=(.95, 1.92, .7), fov=36)), look=False, dopo=.35)
    ba.look('hulk', t=sc.t - .3); ba.mood('serio', .5, t=sc.t); R.dice(2, (0, 'free', D(eye=(.35, 1.72, 4.8), at=(0, 1.60, 6.8), eye2=(.3, 1.70, 5.1), fov=32)), look=False, dopo=.5)
    # he thinks about it. He moves along by a metre
    hu.look((-.3, .6, -4), t=sc.t); hu.mood('dubbio', .7, t=sc.t); hu.look((-.6, 1.2, 1.5), t=sc.t + 1.0); sc.cut('cu', 'hulk', az=142, fov=30, push=.05, luce=.35); sc.wait(2.2)
    t = sc.t; M['sposta'] = t; hu.turn(180, t=t, fade=.5)
    for k in range(1, 29): u = k / 28.; hu.at(.35 - 1.0 * u * u * (3 - 2 * u), -2.0, 180, t=t + .5 + k / 24., do='seduto', y=.46 - h)
    sc.sfx('trave', t=t + .55, gain=.35); ba.go((.55, 2.0), (1.15, -1.0), t=t + .4, speed=1.5, end='fermo')
    sc.cut('free', t=t, eye=(.9, 1.7, 2.6), at=(.25, 1.15, -2.0), eye2=(.85, 1.68, 2.3), fov=46); sc.wait(3.6)
    t = sc.t; ba.at(1.20, -1.95, 180, t=t, do='seduto', y=max(0, .46 - hb)); ba.look((1.2, 1.0, -8), t=t); hu.look((-.2, 1.2, -8), t=t); hu.mood('calmo', 1., t=t)
    sc.sfx('mantello', t=t + .05, gain=.3); sc.cut('free', t=t, eye=(.55, 1.65, 2.6), at=(.25, 1.15, -2.0), eye2=(.45, 2.1, 5.2), fov=46); sc.wait(1.2)
    hu.look('banner', t=sc.t); sc.wait(1.0); ba.look('hulk', t=sc.t - .4); sc.wait(1.6)
    return R.fine(.3, 1.2)
