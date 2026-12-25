"""1003 — otto ore. Una porta che si chiude solo da questa parte, un vasetto, cento uomini che sorridono e una cosa che non si muove"""
from ink.regista import *; from ink.ep2i import *; from ink.ep2 import Volta

def scene():
    st = Volta(); st.lampade = [((-.9, 2.9, 3.9), '#b88858', 4.2), ((1.0, 2.6, 3.9), '#b88858', 3.6)]; R = Regia(1003, st, 'grotta', ['vento .05'], 'otto_ore', dentro=.55, side=1, far=2.6); sc, M = R.sc, R.M; sc.saldo = 1; D = dict; R.fov_ = dict(cu=30, mcu=40, ms=48)
    T = lambda k: M.get(k, 1e9)
    for k in ('porta', 'prova', 'fermi', 'braccio', 'chiude', 'dato'): M[k] = 1e9
    Z = 5.25
    steve, bucky = R.cast('steve .45 -5.5 0 fermo +no; bucky -.45 -5.0 0 fermo +no')
    CAS = [(-1.1, -10.0), (0., -10.4), (1.1, -10.0), (-.6, -11.6), (.6, -11.6), (-1.2, -12.8), (0., -13.2), (1.2, -12.8)]
    C_ = [sc.role('corretto', alias=f'c{i}', at=p, yaw=0, do='fermo', talk=(('parla1',), .0)) for i, p in enumerate(CAS)]
    for i, r in enumerate(C_): r.mood('sorriso', 1., t=-1)
    MANO = lambda C, n, S: np.asarray(C.hand(n, S), float)[:3, 3]
    # ---------------------------------------------------------- the door and what is in the hand
    BR = mat('metal', '#b08850', '#fff0c0', '#d8b070', '#543a18', p=(.35, .8, .45, 0, 0), rim=.5); FE_ = mat('metal', '#3c424e', '#b8c4d0', '#66707e', '#12151c', p=(.3, .8, .3, 0, 0))
    anta = join([box(1.45, 3.7, .16, (.725, 0, 0))] + [box(1.30, .11, .22, (.725, y, 0)) for y in (.25, 1.0, 2.0, 3.0, 3.5)] + [box(.10, 3.6, .22, (x, .05, 0)) for x in (.10, 1.36)])
    anello_m = rope([(.115 * np.cos(a), .115 * np.sin(a), 0) for a in np.linspace(0, 2 * np.pi, 33)], .026, 8)
    def porta(C):
        if C.sc.stage is not st: return
        a = 76 * (1 - float(st_((C.t - T('chiude')) / .8)))
        C.pg.draw(anta, BR, xf=Y4((-1.45, 0, Z), 0)); C.pg.draw(anta, BR, xf=Y4((1.45, 0, Z), 180 + a))
        C.pg.draw(once('stip', lambda: join([box(.45, 4.0, .4, (x, 0, Z)) for x in (-1.72, 1.72)] + [box(3.9, .4, .4, (0, 3.7, Z))] + [box(.9, 4.0, .3, (x, 0, Z)) for x in (-2.35, 2.35)])), mat('stone', '#4a5266', '#3a4154', '#626c84', p=(.8, .5, .014, .8, .3, 0, 0, 0), rim=.2))
        for x, q in ((-.17, 1), (.17, -1)):
            if q > 0: C.pg.draw(anello_m, FE_, xf=X4((x, 1.28, Z - .14)))
            else: C.pg.draw(anello_m, FE_, xf=Y4((1.45, 0, Z), 180 + a) @ np.vstack([np.c_[np.eye(3), [1.45 - x, 1.28, .14]], [0, 0, 0, 1]]) if False else Y4((1.45, 0, Z), 180 + a) @ np.array([[1, 0, 0, 1.28], [0, 1, 0, 1.28], [0, 0, 1, .14], [0, 0, 0, 1]], float))
    sc.draw(porta)
    sc.draw(lambda C: C.sc.stage is st and FX.cards(C, np.array([[-1.9, 2.9, 4.8], [1.9, 2.9, 4.8]], float), 1.6, 1.6, FX.GLOW('#ffe0a0', '#ff9030', .30, .7)))
    vaso = cyl(.055, .11, (0, -.055, 0), 18); coper = cyl(.060, .022, (0, .055, 0), 18)
    def vasetto(C):
        who = 'bucky' if C.t < T('dato') else 'steve'
        if not C.on(who) or T('dato') > 1e8 and C.t < T('porta') + 3: return
        p = MANO(C, who, 'R') + [0, .05, 0]; C.pg.draw(vaso, mat('flat', '#d8f2f8', '#9cc8d8', rim=1.), xf=X4(p)); C.pg.draw(coper, mat('flat', '#c8a050', '#8a6a2c', rim=.5), xf=X4(p))
    sc.draw(vasetto)
    # the arm that goes under the wall like water
    def braccio(C):
        u = C.t - T('braccio')
        if u < 0 or C.sc.stage is not st: return
        k = float(st_(u / 3.0)); CR = np.array([-1.98, .52, Z - .22]); via_ = np.array([CR, CR + [.10, -.20, -.28], (-1.62, .10, 4.55), (-1.05, .07, 4.35), (-.85, .07, 3.75), (-1.35, .07, 3.25), (-1.15, .07, 2.6)])
        q = np.linspace(0, k * (len(via_) - 1), 60); P_ = np.stack([np.interp(q, np.arange(len(via_)), via_[:, j]) for j in range(3)], 1); P_[:, 0] += .05 * np.sin(q * 7 - u * 6) * np.clip(q, 0, 1)
        C.pg.draw(once('crepa_m', lambda: rope([(-2.02, .30, Z - .21), (-1.96, .46, Z - .215), (-2.00, .55, Z - .21), (-1.93, .74, Z - .215)], .012, 5)), mat('flat', '#05060a', '#020204', line=0, rim=0))
        C.pg.draw(rope(list(P_), .034, 8), mat('flat', '#243a6a', '#101c3c', rim=1.2))
        tip = P_[-1]; d = P_[-1] - P_[-3]; d = d / max(np.linalg.norm(d), 1e-6); n_ = np.array([-d[2], 0, d[0]])
        for j in range(4): C.pg.draw(rope([tip, tip + d * .10 + n_ * (j - 1.5) * .030, tip + d * (.20 - .02 * abs(j - 1.5)) + n_ * (j - 1.5) * .050], .010, 5), mat('flat', '#c8ccd8', '#808898', rim=.8))
    sc.draw(braccio)
    def parla(k, who, az, dopo=.35, fov=30, kind='cu', **kw):
        a = sc.say(f'1003.{k}', gest=0, look=False); (k == 6) and sc.lines[-1].update(also=tuple(f'c{i}' for i in range(8))); sc.cut(kind, who, t=a['t0'] - .08, az=az, fov=fov, **kw); sc.t = a['t1'] + dopo
    # ---------------------------------------------------------- they run; behind them, all the same, the steps
    steve.go((.45, 3.9), t=.1, speed=3.6, gait='corsetta', yaw=0, end='fermo'); bucky.go((-.45, 4.2), t=.25, speed=3.55, gait='corsetta', yaw=0, end='fermo')
    for i, r in enumerate(C_): r.go((CAS[i][0], CAS[i][1] + 11.0), t=.1, speed=1.25, yaw=0, end='fermo'); r.look((0, 1.6, Z), t=-1, head=.5)
    steve.hands('presa', 'presa', t=0); bucky.hands('presa', None, t=0)
    [sc.sfx('tonfo', t=.3 + .52 * i, gain=.3, seed=i % 3) for i in range(9)]
    sc.cut('free', t=0, eye=(.2, 1.7, 4.6), at=(.0, 1.1, -5.0), eye2=(.1, 1.65, 4.9), fov=50); sc.wait(2.4)
    sc.cut('free', t=sc.t, eye=(2.2, 1.5, .6), at=(.0, 1.15, 2.4), eye2=(2.2, 1.5, 3.0), at2=(.0, 1.15, 4.2), fov=50); sc.wait(1.9)
    # ---------------------------------------------------------- the door
    t = sc.t; M['porta'] = t; bucky.turn(72, t=t, fade=.35); steve.turn(288, t=t + .2, fade=.35); bucky.look('steve:head', t=t, head=1.0); steve.look('bucky:head', t=t + .2, head=1.0); bucky.mood('calmo', .8, t=t); steve.mood('serio', 1., t=t)
    parla(1, 'bucky', 40, push=.05, hide=('steve',)); steve.mood('duro', .8, t=sc.t); parla(2, 'steve', 322, dopo=.15, push=.05, hide=('bucky',))
    bucky.mood('sorriso', .5, t=sc.t + .6); parla(3, 'bucky', 56, dopo=.4, push=.08, kind='mcu', fov=40, hide=('steve',))
    t = sc.t; bucky.reach('R', (-.05, 1.12, 4.12), t=t, dur=1.9, fade=.4, point=(1, 0, -.2), palm=(0, 1, 0)); steve.reach('R', (.09, 1.08, 4.08), t=t + .2, dur=3.6, fade=.45, point=(-1, 0, -.2), palm=(0, 1, 0)); M['dato'] = t + .9; steve.look((0, 1.1, 4.1), t=t + .3, head=1.0)
    sc.cut('free', t=t, eye=(.05, 1.45, 3.1), at=(.02, 1.12, 4.12), eye2=(.05, 1.40, 3.3), fov=32); sc.sfx('goccia', t=t + .95, gain=.35); sc.wait(2.0)
    steve.look('bucky:head', t=sc.t - .2, head=1.0); steve.mood('triste', 1., t=sc.t)
    parla(4, 'bucky', 52, dopo=.45, push=.05, hide=('steve',)); parla(5, 'steve', 318, dopo=.6, push=.07, hide=('bucky',))
    # he goes through; the other one stays
    t = sc.t; steve.release(t=t, fade=.4); steve.go((.75, 4.6), (.7, 5.85), t=t + .1, speed=1.4, yaw=0, end='fermo'); steve.leave(t + 2.0); bucky.release(t=t, fade=.4); bucky.look((.7, 1.6, 6.0), t=t + .3, head=1.0); M['chiude'] = t + 1.95
    bucky.turn(0, t=t + 1.5, fade=.5); sc.sfx('porta', t=t + 2.1, gain=1.0); sc.sfx('tonfo', t=t + 2.75, gain=.9, seed=5)
    sc.cut('free', t=t, eye=(-1.7, 1.75, 2.6), at=(.25, 1.35, 5.1), eye2=(-1.5, 1.7, 2.8), fov=46); sc.wait(3.0)
    # the iron arm through both handles, and he turns round
    t = sc.t; bucky.at(-.02, 4.93, 180, t=t, do='solenne'); bucky.look((0, 1.6, -4.0), t=t, head=.9); bucky.mood('duro', .7, t=t)
    bucky.reach('L', (-.22, 1.28, 5.13), t=t, dur=600, fade=.01, point=(-1, 0, .25), palm=(0, 0, 1)); bucky.lean(x=-5, t=t)
    sc.sfx('metallo_vibra', t=t + .1, gain=.7, seed=3)
    sc.cut('free', t=t, eye=(-1.55, 1.55, 4.45), at=(-.12, 1.25, 5.08), eye2=(-1.35, 1.50, 4.60), fov=36); sc.wait(1.8)
    # ---------------------------------------------------------- "good morning!"
    PRIMI = [(-.55, 3.75), (.15, 3.6), (.85, 3.8), (-1.0, 2.9), (.45, 2.7), (-.3, 2.3), (1.15, 2.6), (-1.35, 1.9)]
    t = sc.t
    for i, r in enumerate(C_): x, z = PRIMI[i]; r.at(x, z - 1.2, 0, t=t); r.go((x, z), t=t + .05 * (i % 3), speed=1.1, yaw=0 if i > 2 else float(np.degrees(np.arctan2(-x, 4.93 - z))), end='fermo'); r.look('bucky:head', t=t, head=.9)
    a_t = sc.t; parla(6, 'c1', 6, dopo=.3, push=.06, hide=('bucky', 'c3', 'c4', 'c5', 'c6', 'c7'))
    bucky.mood('sorriso', .6, t=sc.t); bucky.look('c1:head', t=sc.t, head=1.0); parla(7, 'bucky', 168, dopo=.6, push=.09, fov=28, hide=('c0', 'c1', 'c2', 'c3', 'c4', 'c5', 'c6', 'c7'))
    # ---------------------------------------------------------- they try
    t = sc.t; M['prova'] = t; bucky.mood('sforzo', 1., t=t); bucky.look((0, 1.5, 0), t=t, head=.8)
    def spingi(i, t0, x, z, dur=.7):
        r = C_[i]; yw = float(np.degrees(np.arctan2(-x, 4.93 - z))); r.at(x, z, yw, t=t0); r.look('bucky:head', t=t0, head=.9); r.lean(x=16, t=t0 + .1, fade=.2)
        r.reach('R', ('bucky:chest', (.10, .02, -.12)), t=t0 + .05, dur=dur, fade=.14, point=(0, 0, 1), palm=(1, 0, 0)); r.reach('L', ('bucky:chest', (-.10, -.06, -.12)), t=t0 + .12, dur=dur, fade=.14, point=(0, 0, 1), palm=(-1, 0, 0)); sc.sfx('corpo', t=t0 + .22, gain=.7, seed=i)
    def via(i, t0, x, z):
        r = C_[i]; r.release(t=t0, fade=.15); r.lean(x=-14, t=t0, fade=.2); r.go((x, z), t=t0 + .05, speed=2.0, back=True, yaw=float(np.degrees(np.arctan2(-x, 4.93 - z))), end='fermo'); r.lean(x=0, t=t0 + .6, fade=.4)
    spingi(1, t + .05, .10, 4.32); bucky.lean(x=-9, t=t + .2, fade=.15); bucky.lean(x=-4, t=t + .7, fade=.4)
    sc.cut('free', t=t, eye=(2.0, 1.45, 3.9), at=(.0, 1.3, 4.7), eye2=(1.8, 1.45, 4.0), fov=44, hide=('c6',)); sc.wait(1.25)
    t = sc.t; via(1, t, .6, 2.6); spingi(0, t + .25, -.42, 4.34); spingi(2, t + .4, .46, 4.36)
    sc.cut('free', t=t, eye=(-1.9, 1.9, 3.2), at=(.1, 1.2, 4.6), eye2=(-1.7, 1.85, 3.3), fov=46, hide=('c3',)); sc.wait(1.35)
    t = sc.t; via(0, t, -1.3, 3.0); via(2, t + .1, 1.4, 3.0); spingi(3, t + .3, -.2, 4.34); spingi(4, t + .45, .35, 4.3); spingi(5, t + .6, -.62, 4.2)
    sc.cut('free', t=t, eye=(.25, 3.1, .4), at=(.0, 1.0, 4.4), eye2=(.2, 2.8, .9), fov=50); sc.wait(1.6)
    bucky.blink(sc.t + .3, .5)
    sc.cut('cu', 'bucky', t=sc.t, az=196, fov=28, push=.10, hide=tuple(f'c{i}' for i in range(8))); sc.sfx('cuore', t=sc.t + .2, gain=.8); sc.sfx('cuore', t=sc.t + 1.0, gain=.6); sc.wait(1.7)
    t = sc.t; via(3, t, -.9, 2.2); via(4, t + .1, .9, 2.3); via(5, t + .15, -1.4, 2.0); spingi(6, t + .35, .12, 4.32, .6); spingi(7, t + .75, -.34, 4.34, .6)
    sc.cut('free', t=t, eye=(2.4, 1.5, 2.3), at=(-.1, 1.2, 4.7), eye2=(2.2, 1.45, 2.5), fov=48); sc.wait(1.9)
    # ---------------------------------------------------------- the last one stops
    t = sc.t; M['fermi'] = t; via(6, t, .5, 2.6); via(7, t + .5, -.55, 3.0)
    for i, r in enumerate(C_): r.mood('serio', 1., t=t + .6); r.look((0, 1.0, 4.9), t=t + .8, head=.5)
    bucky.mood('calmo', 1., t=t); bucky.lean(x=3, t=t + .4, fade=.8); bucky.look((0, .9, 3.6), t=t + .4, head=.8); bucky.blink(t + .8, 600)
    sc.cut('free', t=t, eye=(.15, 1.65, -.3), at=(.0, 1.15, 4.8), eye2=(.1, 1.55, .9), fov=44); sc.wait(3.0)
    sc.cut('cu', 'bucky', t=sc.t, az=180, fov=28, push=.07, hide=tuple(f'c{i}' for i in range(8))); sc.wait(2.6)
    # ---------------------------------------------------------- in the wall, beside the door
    t = sc.t; M['braccio'] = t + .2; sc.sfx('goccia', t=t + .3, gain=.5, seed=2); sc.sfx('fruscio', t=t + .8, gain=.8, seed=11)
    sc.cut('free', t=t, eye=(-.55, .75, 2.9), at=(-1.55, .28, 4.7), eye2=(-.45, .80, 2.5), at2=(-1.30, .15, 4.1), fov=44, hide=('bucky',) + tuple(f'c{i}' for i in range(8))); sc.wait(3.6)
    return R.fine(.4, 1.4)
