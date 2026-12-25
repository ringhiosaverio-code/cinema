"""603 — o portalo. L'alba sulla terrazza, un uomo che combatte con una mano sola, e lo scudo che non si muove"""
from ink.regista import *; from ink.ep2g import *; from ink.ep2e import mezzo_scudo

def scene():
    st = Alba(); R = Regia(603, st, 'aperto', ['vento .25'], 'finestra', dentro=.6, side=1, far=2.6); sc, M = R.sc, R.M; sc.saldo = 1; D = dict; R.fov_ = dict(cu=30, mcu=38, ms=46)
    doom, sv = R.cast('doom 0 5.55 0 fermo +no; steve -3.93 5.12 142 fermo +no')
    M['acqua'] = 1e9; M['giu'] = 1e9
    SCU = Cosa(R, *mezzo_scudo()).braccio('steve', 'L', -1)
    # he still hangs where the night left him
    sv.reach('R', (-3.73, -.25, 5.18), t=-1, dur=60, fade=.01, point=(.61, .25, -.79), palm=(0, -1, 0)); sv.reach('L', (-4.03, -.25, 4.95), t=-1, dur=60, fade=.01, point=(.61, .25, -.79), palm=(0, -1, 0)); sv.at(-3.93, 5.12, 142, t=-1, y=-2.38); sv.look('doom', t=-1, head=.8); sv.mood('serio', .6, t=-1)
    doom.look((2., .5, 30.), t=-1, head=.6); doom.mood('calmo', .8, t=-1)
    # the hand that stays up: nobody is shown it until the fight is over
    LU = np.array([-.724, 0., .690]); MANO = (float(.42 * LU[0]), 2.38, float(5.55 + .42 * LU[2]))
    sc.cut('free', t=0, eye=(-9.0, -1.35, 6.6), at=(-3.9, -1.0, 5.1), eye2=(-8.4, -1.15, 6.5), fov=44); sc.wait(2.2)
    R.dice(1, (0, 'free', D(eye=(-1.15, 1.78, 7.2), at=(-.05, 1.72, 5.6), eye2=(-1.05, 1.77, 7.05), fov=30)), look=False, dopo=.2)
    # he hauls himself over
    t = sc.t; M['sale'] = t
    CO = ((-3.53, .93, 4.92), (-3.83, .93, 4.68))
    sv.reach('R', CO[0], t=t, dur=2.1, fade=.45, point=(.61, -.1, -.79), palm=(0, -1, 0)); sv.reach('L', CO[1], t=t + .25, dur=1.9, fade=.45, point=(.61, -.1, -.79), palm=(0, -1, 0))
    for k in range(1, 45): u = st_(k / 44.); sv.at(-3.93, 5.12, 142, t=t + .3 + k / 24., y=-2.05 + 1.35 * u)
    sc.sfx('fruscio', t=t + .4, gain=.6); sc.sfx('respiro', t=t + 1.3, gain=.5)
    sc.cut('free', t=t, eye=(-1.5, 1.70, 2.7), at=(-3.7, .75, 4.95), eye2=(-1.65, 1.68, 2.85), fov=44); sc.wait(2.4)
    t = sc.t; sv.release(t=t, fade=.01); sv.at(-2.75, 4.05, 75, t=t, y=0.); sv.go((-1.0, 4.45), t=t + .05, speed=1.0, yaw=44, end='fermo'); doom.turn(224, t=t + .3, fade=.9); doom.look('steve', t=t + .5, head=.8)
    doom.reach('L', MANO, t=t + .2, dur=500, fade=.9, point=(.0, 1, .1), palm=(-.3, 0, 1)); doom.hands('aperta', None, t=t + .3); sv.look('doom', t=t + .2)
    sc.cut('free', t=t, eye=(-3.9, 1.55, 1.7), at=(-1.3, 1.40, 4.6), eye2=(-3.6, 1.55, 1.9), fov=44, hide=('doom',)); sc.wait(1.9)
    R.dice(2, (0, 'steve', 76, 'cu', D(push=.04, hide=('doom',))), look=False, dopo=.3)
    R.dice(3, (0, 'doom', 195, 'cu', D(push=.04, hide=('steve',))), look=False, dopo=.35)
    sv.mood('duro', .5, t=sc.t); R.dice(4, (0, 'steve', 66, 'cu', D(push=.06, hide=('doom',))), look=False, dopo=.25)
    R.dice(5, (0, 'doom', 205, 'cu', D(push=.05, hide=('steve',))), look=False, dopo=.55)
    # Steve hits. Doom parries with one arm, late. One step, another, the balustrade
    t = sc.t; M['acqua'] = t; sv.mood('duro', 1., t=t); doom.mood('serio', .8, t=t)
    sv.arms('scudo', side='L', t=t - .1, fade=.15); sv.go((-.62, 4.90), t=t + .05, speed=2.4, yaw=44, end='fermo'); sv.reach('L', ('doom:head', (-.14, -.06, -.14)), t=t + .1, dur=.55, fade=.16, point=(.7, .2, .7), palm=(0, -1, 0)); sv.lean(x=12, t=t + .1, fade=.2)
    doom.reach('R', (-.12, 1.62, 5.14), t=t + .32, dur=.5, fade=.18, point=(-.2, 1, -.3), palm=(-.7, 0, -.7)); doom.go((.14, 5.62), t=t + .48, speed=1.1, yaw=224, end='fermo'); doom.lean(x=-9, t=t + .45, fade=.25)
    sc.sfx('mantello', t=t + .1, gain=.5); sc.sfx('scudo_urta', t=t + .46, gain=.45)
    sc.cut('free', t=t, eye=(2.7, 1.55, 3.1), at=(-.25, 1.45, 5.2), eye2=(2.6, 1.52, 3.3), fov=44); sc.wait(1.35)
    t = sc.t; sv.go((-.40, 5.14), t=t, speed=1.1, yaw=44, end='fermo'); doom.go((.28, 5.74), t=t + .05, speed=.7, yaw=224, end='fermo')
    sv.reach('L', ('doom:neck', (-.20, -.01, -.13)), t=t + .12, dur=400, fade=.25, point=(.72, .05, .70), palm=(0, -1, 0)); doom.lean(x=-17, t=t + .2, fade=.45); doom.reach('R', (.55, 1.02, 5.86), t=t + .25, dur=400, fade=.35, point=(.7, -.5, .4), palm=(0, -1, 0)); doom.look('steve', t=t + .3, head=.6)
    sc.sfx('mantello', t=t + .25, gain=.4); sc.cut('free', t=t, eye=(1.3, 1.50, 3.55), at=(-.05, 1.55, 5.45), eye2=(1.2, 1.50, 3.7), fov=40); sc.wait(1.7)
    doom.mood('calmo', 1., t=sc.t); sv.mood('duro', 1., t=sc.t); R.dice(6, (0, 'free', D(eye=(1.35, 1.74, 3.95), at=(-.02, 1.68, 5.45), eye2=(1.22, 1.73, 4.1), fov=28)), look=False, dopo=.5)
    # now Steve sees it
    t = sc.t; sv.look(MANO, t=t + .15, head=.9); sv.mood('stupore', .8, t=t + .5); sc.cut('mcu', 'steve', t=t, az=2, fov=34, push=.05, hide=('doom',)); sc.wait(1.8)
    sc.sfx('vento_alto', t=sc.t, gain=.35, dur=6.); sc.cut('free', eye=(3.9, .75, 2.3), at=(-.35, 1.75, 5.6), eye2=(4.9, .55, 1.5), fov=50); sc.wait(3.2)
    sc.cut('free', eye=(1.15, 2.05, 3.9), at=(-.30, 2.36, 5.84), eye2=(.98, 2.10, 4.1), fov=26); sc.wait(2.0)
    # far down, the ovens. The shield does not move
    t = sc.t; st.forni = t + .2; M['forni'] = t; sc.sfx('forno', t=t + 1., gain=.12, dur=6.)
    sc.cut('free', t=t, eye=(2.6, 3.4, 4.2), at=(-4., -40, 62), eye2=(2.2, 3.0, 4.8), fov=62, hide=('doom', 'steve')); sc.wait(3.6)
    sv.look('doom', t=sc.t); sv.mood('triste', .8, t=sc.t); R.dice(7, (0, 'steve', 6, 'cu', D(push=.04, hide=('doom',))), look=False, dopo=.5)
    doom.mood('triste', .5, t=sc.t); R.dice(8, (0, 'doom', 195, 'cu', D(push=.05, hide=('steve',))), look=False, dopo=.55)
    # he lowers the shield. The heaviest thing he has done
    t = sc.t; M['giu'] = t + .8; sv.release(t=t + .3, fade=2.2); sv.arms(None, t=t + .3, fade=2.2); sv.lean(x=0, t=t + .5, fade=1.6); doom.lean(x=0, t=t + 1.7, fade=1.4)
    sc.cut('free', t=t, eye=(1.75, 1.35, 3.35), at=(-.10, 1.30, 5.35), eye2=(1.65, 1.30, 3.5), fov=40); sc.wait(3.2)
    t = sc.t; sv.go((-.95, 4.55), t=t, speed=.6, yaw=44, end='fermo'); sv.mood('triste', 1., t=t); R.dice(9, (0, 'free', D(eye=(-1.55, 1.72, 3.9), at=(.18, 1.82, 5.65), eye2=(-1.40, 1.72, 4.05), fov=34, hide=('steve',))), look=False, dopo=.7)
    sc.cut('free', eye=(-4.6, 2.0, .9), at=(-.3, 1.55, 5.5), eye2=(-5.6, 2.5, -.3), fov=48); sc.wait(3.0)
    return R.fine(.4, 1.2)
