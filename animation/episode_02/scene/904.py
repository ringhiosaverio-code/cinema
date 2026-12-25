"""904 — capaci di notte. Quello che sembra un sole è una donna in piedi; una sconosciuta le chiede di smettere"""
from ink.regista import *; from ink.ep2i import *; from ink.luoghi import Torre

def scene():
    lu = Luce(); bu = Buio(); to = Torre(); R = Regia(904, lu, None, ['vento .08'], 'quiete9', dentro=.6, side=1, far=2.8); sc, M = R.sc, R.M; sc.saldo = 1; D = dict; R.fov_ = dict(cu=30, mcu=38, ms=46); V = V3
    T = lambda k: M.get(k, 1e9)
    ca, pg = R.cast('carol .0 .0 323 fermo +no; peggy -3.0 1.7 120 fermo +no')
    pg.leave(0); M.update(cerchio=1e9, trema=1e9, trema_fine=1e9, paese=1e9, altra=1e9)
    ca.mood('sforzo', .5, t=-1); ca.look((0, 3.0, 12), t=-1, head=.7)
    def jit(tt):
        tt = np.atleast_1d(np.asarray(tt, float)); k = np.clip((tt - T('trema')) / .3, 0, 1) * np.clip((T('trema_fine') - tt) / .3, 0, 1); return np.stack([.014 * np.sin(tt * 53) * k, .004 * np.sin(tt * 61) * k, .010 * np.sin(tt * 47) * k], -1)
    ca.ride = jit
    def sole(C):
        if C.sc.stage is not lu: return
        d = float(np.linalg.norm(np.asarray(C.eye) - [0, 1.3, 0])); k = float(np.clip((T('trema_fine') - C.t) / .3, 0, 1) * np.clip((C.t - T('trema')) / .3, 0, 1)); fl = 1 - k * (.55 + .45 * np.sin(C.tt * 31) * np.sin(C.tt * 17))
        spento = float(st_((C.t - T('dorme')) / 1.6)); a = (1 - spento) * fl
        if a <= 0: return
        sz = float(np.clip((d - 2.0) * .22, 1.6, 4.2)); back = np.asarray([0, 1.3, 0]) - np.asarray(C.eye, float); back = back / np.linalg.norm(back)
        FX.cards(C, np.array([np.array([0, 1.3, 0]) + back * .9]), sz * 1.25, sz * 1.25, FX.GLOW('#ffffff', '#ffc840', .80 * a, .7))
        far_ = float(np.clip((d - 5) / 8, 0, 1))
        if far_ > 0: FX.cards(C, np.array([np.array([0, 1.3, 0]) - back * .6]), sz * .5, sz * .5, FX.GLOW('#ffffff', '#ffd860', .95 * far_ * a, .5))
        q = np.random.default_rng(9); n = 46; an = q.uniform(0, 6.283, n); u = np.mod(q.random(n) + C.tt * .55, 1); P_ = np.array([0, 1.25, -.25]) + np.c_[np.cos(an), np.sin(an), .0 * an] * (.45 + 1.1 * u)[:, None]
        FX.cards(C, P_, .03, .09, FX.GLOW('#ffffff', '#ffd040', .8 * a, .4))
    sc.draw(sole)
    def cerchio(C):
        u = C.t - T('cerchio')
        if C.sc.stage is not lu or not 0 <= u < 4.2: return
        anello(C, (-3.05, 1.15, 1.72), .95 * float(st_((4.2 - u) / .5)), u=float(st_(u / .8)), yaw=118, mosso=1.7, seed=5, w=.09)
    sc.draw(cerchio)
    M['dorme'] = 1e9
    # ---------------------------------------------------------- not a sun
    sc.cut('free', t=0, eye=(3.0, 2.2, 24), at=(0, 1.3, 0), eye2=(1.2, 1.6, 6.0), fov=40); sc.sfx('vento_alto', t=.1, gain=.6, dur=4.); sc.wait(4.6)
    sc.cut('mcu', 'carol', az=332, t=sc.t, push=.06, fov=34, hide=('peggy',)); sc.wait(1.9)
    t = sc.t; M['cerchio'] = t; pg.enter(t + .6); pg.at(-3.0, 1.7, 120, t=t + .6); pg.go((-1.05, 1.25), t=t + .65, speed=1.2, yaw=140, end='fermo'); sc.sfx('metallo_vibra', t=t + .1, gain=.6, seed=3)
    pg.reach('R', lambda tt: np.stack([np.interp(tt, [t + .6, t + 2.3], [-2.92, -.98]), 1.0 + 0 * tt + .62, np.interp(tt, [t + .6, t + 2.3], [1.62, 1.14])], -1), t=t + .6, dur=300, fade=.3, point=(1, .15, -.2), palm=(0, -1, .2))
    sc.cut('free', t=t, eye=(1.6, 1.65, 4.4), at=(-1.6, 1.15, 1.0), eye2=(1.3, 1.6, 4.0), fov=44); sc.wait(2.7)
    ca.look('peggy:head', t=sc.t - .2, head=1.0); ca.mood('triste', .8, t=sc.t); pg.look('carol:head', t=sc.t - .2, head=1.0)
    R.dice(1, (0, 'carol', 318, 'cu', D(push=.05, hide=('peggy',))), look=False, dopo=.3)
    pg.mood('calmo', .9, t=sc.t)
    R.dice(2, (0, 'peggy', 134, 'cu', D(push=.05, hide=('carol',))), look=False, dopo=.3)
    t = sc.t; M['trema'] = t; ca.mood('sforzo', 1., t=t); sc.sfx('cuore', t=t + .2, gain=.7); sc.sfx('metallo_vibra', t=t + .4, gain=.3, seed=6)
    sc.cut('free', t=t, eye=(2.4, 1.3, 6.5), at=(-.3, 1.3, 0), eye2=(2.3, 1.3, 6.2), fov=40); sc.wait(2.3)
    M['trema_fine'] = sc.t + 2.0
    R.dice(3, (0, 'carol', 328, 'cu', D(push=.06, hide=('peggy',))), look=False, dopo=.35)
    pg.release(t=sc.t - .4, fade=.6); pg.mood('calmo', 1., t=sc.t)
    R.dice(4, (0, 'peggy', 144, 'cu', D(push=.07, hide=('carol',))), look=False, dopo=.6)
    # she looks down; then she lets herself fall
    t = sc.t; ca.look((-.5, -1.0, 1.0), t=t, head=1.0); ca.mood('stanco', 1., t=t)
    sc.cut('cu', 'carol', az=300, t=t, push=.04, fov=30, hide=('peggy',)); sc.wait(1.7)
    t = sc.t; pg.go((.95, .3), (.22, -.72), t=t - 1.4, speed=1.9, yaw=323, end='fermo'); pg.look('carol:head', t=t, head=1.0)
    ca.blink(t=t + .35, dur=300); ca.mood('calmo', 1., t=t + .4)
    h = .95 * ca.b.leg; ca.air = True; ca.fly((.16, h - .30, -.20), 1.25, c='fermo', p0=(0, h, 0), r0=(0, 0, 0), r1=(-48, 0, 0), t=t + .25, fade=.25, lin=False)
    for S_, q in (('R', -1), ('L', 1)): pg.reach(S_, ('carol:chest', (q * .17, -.05, -.02)), t=t + .2, dur=300, fade=.6, point=(-q * .5, .1, 1), palm=(-q, .3, 0))
    pg.lean(x=10, t=t + .9, fade=.7, drop=.22); sc.sfx('fruscio', t=t + .4, gain=.8); sc.sfx('tonfo', t=t + 1.45, gain=.3, seed=2)
    sc.cut('free', t=t, eye=(3.4, 1.35, 1.2), at=(.0, 1.05, -.3), eye2=(3.1, 1.32, 1.1), fov=36); sc.wait(2.6)
    t = sc.t; M['dorme'] = t + .5; pg.mood('triste', .7, t=t)
    sc.cut('free', t=t, eye=(1.9, 1.75, .9), at=(.12, 1.22, -.4), eye2=(1.7, 1.7, .8), fov=32); sc.wait(2.6)
    # ---------------------------------------------------------- dark. An oven, a window, a candle, another, a whole town
    sc.su(bu); t = sc.t; [r.leave(t) for r in (ca, pg)]
    sc.cut('free', t=t, eye=(.4, 1.25, 2.9), at=(0, 1.05, -.3), eye2=(.3, 1.22, 2.5), fov=36); sc.sfx('tonfo', t=t + .05, gain=.25, seed=5); sc.wait(1.7)
    t = sc.t; sc.cut('free', t=t, eye=(6.5, 1.5, 3.2), at=(6, 1.5, -.3), eye2=(6.35, 1.5, 2.8), fov=36); sc.wait(1.6)
    t = sc.t; bu.seconda = lambda tt, t=t: float(np.clip((tt - t - 1.0) / .25, 0, 1)); sc.cut('free', t=t, eye=(12.15, 1.35, 1.5), at=(12, 1.02, 0), eye2=(12.1, 1.33, 1.3), fov=34); sc.sfx('gessetto', t=t + .95, gain=.35, seed=4); sc.wait(2.4)
    sc.su(to); t = sc.t; to.acc = lambda tt, t=t: float(.03 + .97 * st_((tt - t - .2) / 3.2))
    sc.cut('free', t=t, eye=(0, 2.6, 2.5), at=(0, -58, 80), eye2=(0, 6.0, 6.0), fov=56, under=True); sc.wait(4.4)
    return R.fine(.4, 1.6)
