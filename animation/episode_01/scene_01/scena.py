"""Scena 1 — Doomstadt, città bassa, alba. Nessuna cenere nel forno: è il primo mattino del mondo, e non lo sa nessuno."""
from ink.film import *; from ink import sets as S; from ink.props import *
def scene():
    st = S.LowerTown(); sc = Scene('01', st); sc.ritmo = .80; hearth = 1.022
    z = sc.role('zora', at=(.10, -5.18), yaw=180, gait='signora', talk=(('parla2', 'parla4'), .35)); d = sc.role('danil', at=(1.45, -1.2), yaw=0, gait='cammina', talk=(('parla3',), .25)); d.leave(-1)
    z.lean(x=14, t=-1); z.look((.02, 1.03, -7.0), t=-1); z.mood('calmo', t=-1); z.hands('presa', 'presa', t=-1); sc.fade(0, 0, 1.5, t=0); sc.fade(0, 1, .5, t=1.55)
    # the iron shovel: two strokes, then it stops
    zb = lambda t: np.interp(t, [0, .5, 1.35, 1.75, 2.55, 3.4, 4.1], [-7.05, -7.05, -6.45, -7.0, -6.5, -6.5, -4.6]); yb = lambda t: hearth + np.interp(t, [1.35, 1.5, 1.62, 1.75, 3.4, 3.7, 4.1], [0, .05, .05, 0, 0, .06, -.35]); dr = nz(np.array([.10, .10, 1.]))
    def grab(L_): return lambda tt: np.stack([.13 + 0 * tt + dr[0] * L_, yb(tt) + dr[1] * L_, zb(tt) + dr[2] * L_], 1)
    z.reach('R', grab(1.42), t=-1, dur=4.6, fade=.01, point=(.6, -.3, -.7), palm=(-.5, .1, -.8), pole=(.7, -.7, -.3)); z.reach('L', grab(.98), t=-1, dur=4.5, fade=.01, point=(-.7, -.2, -.7), palm=(.5, .1, -.8), pole=(.5, -.8, -.2)); sh = shovel()
    def shov(C): t = C.tt; C.pg.draw(sh, [WOODP, IRONP], xf=axis((.13, yb(t), zb(t)), (.13 + dr[0], yb(t) + dr[1], zb(t) + dr[2])))
    sc.draw(shov, None, 4.1); sc.sfx('raschio', t=.5); sc.sfx('raschio', t=1.75, gain=.9); sc.cut('free', t=0, eye=(.16, 1.17, -7.72), at=(.02, 1.33, -5.2), eye2=(.10, 1.18, -7.30), fov=56, near=.05)
    # a finger over the hot stone: clean
    z.lean(x=24, t=3.9, fade=.7); z.hands(None, 'punta', t=4.1); fx = lambda tt: np.stack([np.interp(tt, [4.4, 5.1, 6.1, 6.4], [.20, .16, -.02, -.02]), np.interp(tt, [4.4, 5.1, 6.1, 6.4], [1.35, hearth + .088, hearth + .088, 1.2]), np.interp(tt, [4.4, 5.1, 6.1, 6.4], [-5.75, -6.02, -6.02, -5.8])], 1); z.reach('R', fx, t=4.2, dur=2.0, fade=.5, point=(-.10, -.38, -1), palm=(0, -1, .3), pole=(.8, -.4, 0)); z.lean(x=5, t=6.1, fade=.7)
    look = (.03, 1.45, -5.47); z.reach('R', look, t=6.3, dur=7.8, fade=.55, point=(.10, 1, .05), palm=(.1, .0, 1.), pole=(.7, -.8, 0)); z.look('zora:handR', t=6.3); sc.sfx('fruscio', t=5.0, gain=.5)
    sc.t = 6.9; sc.cut('mcu', 'zora', abs=180, yaw=98, side=1, pitch=3, push=.06); sc.t = 8.0; z.look((-3, 1.7, -2.4), t=8.0, head=.8); sc.say('1.1', to=(-3, 1.7, -2.4), mood='dubbio', gest=0); sc.cut('ins', (.03, 1.585, -5.47), size=.30, yaw=-74, pitch=4, push=.08); z.look('zora:handR', t=sc.t - .1); sc.wait(.35); sc.say('1.2', off=True, look=False); sc.wait(.7)
    # she thinks about it as one does of a dripping tap; then the loaves
    sc.cut('ms', 'zora', abs=180, yaw=108, side=1, push=.05); z.look((-.3, 1.2, -6.4), t=sc.t); z.mood('dubbio', t=sc.t); sc.wait(1.3); t1 = sc.t; z.mood('calmo', t=t1 + .5); z.lean(x=-3, t=t1, fade=.25); z.arms('spallucce', t=t1 - .05, fade=.25); z.arms(None, t=t1 + .75, fade=.35); z.tilt(7, t=t1, dt=.9); z.release(t=t1 - .4); z.hands('molle', 'molle', t=t1); sc.wait(1.5)
    t2 = sc.t; z.at(.10, -4.95, 180, t=t2, do='fermo'); z.lean(x=13, t=t2 - .01, fade=.01); z.hands('presa', 'presa', t=t2 - .01, fade=.01); z.look((0, 1.1, -7), t=t2 - .1); sc.cut('free', t=t2, eye=(.05, 1.21, -7.86), at=(.05, 1.28, -5.4), fov=60, near=.05)
    zp = lambda t: np.interp(t - t2, [0, .25, 1.15, 1.5, 1.85, 2.4], [-5.35, -5.35, -6.62, -6.62, -6.62 + .5, -4.6]); py = lambda t: hearth + np.interp(t - t2, [0, .7, 1.1, 1.5, 1.9], [.10, .05, .02, .02, .03]); lz = lambda t: np.interp(t - t2, [0, .25, 1.15, 1.5], [-5.62, -5.62, -6.89, -6.93]); pl = peel(); lf = [loaf((x, 0, k), .30, .085, a) for x, k, a in ((-.10, -.08, 80), (.09, .02, 98))]; dp = nz(np.array([.02, .10, 1.]))
    z.reach('R', lambda tt: np.stack([.03 + dp[0] * 1.35 + 0 * tt, py(tt) + dp[1] * 1.35, zp(tt) + 1.35], 1), t=t2 - .02, dur=2.25, fade=.01, point=(-.6, -.2, -.7), palm=(-.5, .2, -.8)); z.reach('L', lambda tt: np.stack([.03 + dp[0] * .85 + 0 * tt, py(tt) + dp[1] * .85, zp(tt) + .85], 1), t=t2 - .02, dur=2.15, fade=.01, point=(.6, -.2, -.7), palm=(.5, .3, -.8))
    def bake(C):
        t = C.tt; C.pg.draw(pl, WOODP, xf=axis((.03, py(t), zp(t)), (.03 + dp[0], py(t) + dp[1], zp(t) + dp[2]))) if t < t2 + 2.35 else None
        for l in lf: C.pg.draw(l, BREADP, xf=X4((0, hearth + (py(t) - hearth + .014 if t < t2 + 1.55 else 0), lz(t))))
    sc.draw(bake, t2, None); sc.sfx('pala', t=t2 + .3); sc.sfx('pala', t=t2 + 1.6, gain=.7); sc.wait(2.5)
    # the camera leaves the oven with the heat and crosses the shop behind her
    t3 = sc.t; z.release(t=t3 - .3); z.lean(0, t=t3 - .3); z.hands('molle', 'molle', t=t3 - .2); z.look('avanti', t=t3 - .1); z.pos[:] = (.10, 0, -4.95); z.go((.55, -4.2), (.98, -2.2), (.94, -.66), t=t3 - .35, yaw=2, speed=1.12)
    sc.cut('free', t=t3, eye=[(0, (.05, 1.21, -7.86)), (.22, (.04, 1.29, -6.35)), (.55, (-.35, 1.56, -4.1)), (1, (-.42, 1.60, -2.35))], at=[(0, (.05, 1.28, -5.4)), (.22, (.12, 1.36, -4.2)), (.55, (.85, 1.38, -1.4)), (1, (.92, 1.42, -.30))], fov=60, fov2=46, near=.05); sc.wait(4.6)
    # her hand rests on the pale rectangle while the other lifts the bar. She does not see it
    t4 = sc.t; z.at(.86, -.52, 6, t=t4 - .9, do='fermo'); z.look((1.5, 1.1, -.1), t=t4 - .8); z.lean(x=8, z=0, t=t4 - .8); z.reach('R', (.44, 1.565, -.155), t=t4 - .7, dur=2.9, fade=.5, point=(-.12, 1, .05), palm=(0, 0, 1), pole=(1, -.3, -.2)); z.hands('presa', 'palmo', t=t4 - .7); z.reach('L', lambda tt: np.stack([1.24 + 0 * tt, np.interp(tt, [t4 + .7, t4 + 1.4], [1.10, 1.36]), -.20 + 0 * tt], 1), t=t4 - .5, dur=2.3, fade=.5, point=(0, .3, 1), palm=(0, 1, 0))
    sc.cut('ins', (.44, 1.70, -.14), t=t4 - .2, size=.62, yaw=196, pitch=2, push=.06); st.door = lambda t: st_01(t, t4 + .8, t4 + 2.6); sc.sfx('paletto', t=t4 + .75); sc.wait(1.9)
    # outside
    t5 = sc.t; z.release(t=t5 - .1); z.lean(0, t=t5 - .1); z.hands('molle', 'molle', t=t5); z.at(1.45, -.5, 0, t=t5 - .02, do='fermo'); z.go((1.45, 1.05), t=t5, yaw=-52, speed=.95); z.look((-14, 6, 3), t=t5 + 1.2); street(sc, t5, st); sc.sfx('porta', t=t4 + 1.0); sc.sfx('campane', t=t5 + .3, gain=.5); sc.sfx('persiane', t=t5 + .4)
    sc.cut('free', t=t5, eye=(6.4, .55, 3.6), at=(-9, 6.6, 3.4), eye2=(5.0, .95, 3.4), at2=(-9, 6.0, 3.4), fov=62, ease=1); sc.wait(3.4)
    a = sc.say('1.3', off=True, look=False, gap=.12); q = a['t0']; D_ = a['t1'] - q; mp = st.mouths[0][0]
    sc.cut('ins', (mp[0], mp[1], mp[2] + .1), t=q - .25, size=1.75, yaw=34, pitch=-26, push=.14, near=.1); sc.cut('mls', 'lat', t=q + D_ * .27, abs=-90, yaw=38, side=1, track='follow', pitch=-3); sc.cut('free', t=q + D_ * .48, eye=(-15.5, 6.9, 5.2), at=(-40, 11.4, 2.6), eye2=(-16.4, 7.3, 5.2), at2=(-41, 12.6, 2.4), fov=58); sc.cut('ms', 'scopa', t=q + D_ * .70, yaw=30, side=-1); sc.cut('mcu', 'nonno', t=q + D_ * .85, yaw=30, side=1, push=.05)
    sc.cut('free', t=sc.t - .1, eye=(-3.4, 2.05, 5.6), at=(4.2, .75, 1.6), eye2=(-3.0, 1.95, 5.5), fov=60); sc.say('1.4', who='coro', also=('cesta', 'comare', 'comare2', 'scopa', 'lat', 'nonno'), look=False, gap=.5)
    # Danil and the first tray
    t6 = sc.t; d.enter(t6 - .5); d.at(1.50, -1.0, 0, t=t6 - .5); d.arms('vassoio', t=t6 - .5, fade=.01); d.hands('presa', 'presa', t=t6 - .5, fade=.01); d.look('zora', t=t6 + .5); d.mood('calmo', t=t6 - .5); z.at(.66, 1.06, 74, t=t6 - .5, do='fermo'); d.go((1.40, 1.06), t=t6 - .4, yaw=-86, speed=1.0); z.look('danil', t=t6 + .2); z.mood('dolce', t=t6 + .6)
    tr, rl = tray(), rolls()
    def teglia(C):
        if C.on('danil') and C.sc.roles['danil'].on(C.t): m, w = between(C, 'danil'); m = m @ X4((0, .035, -.05)); C.pg.draw(tr, IRONP, xf=m); C.pg.draw(rl, BREADP, xf=m @ X4((0, .01, 0)))
    sc.draw(teglia, t6 - .5, None); sc.cut('free', t=t6, eye=(1.02, 1.42, 4.25), at=(1.02, 1.20, 1.0), eye2=(1.02, 1.42, 3.95), fov=39); sc.wait(1.7)
    t7 = sc.t; ch = ('danil:head', (.094, -.100, .128)); z.lean(x=6, t=t7 - .2); d.lean(x=6, t=t7 - .2); z.reach('R', ch, t=t7, dur=9, fade=.55, rel=True, point=(-.05, .82, -.57), palm=(-1, 0, -.10), pole=(.9, -.55, 0)); z.hands(None, 'palmo', t=t7); d.look('zora', t=t7 + .2); sc.cut('cu', 'danil', 'zora', t=t7 + .35, yaw=64, side=1); sc.wait(1.5); d.dress('danil.pulito', t=sc.t + .02); sc.cut('cu', 'zora', 'danil', yaw=60, side=1, push=.05); sc.wait(.55); sc.say('1.5', to='danil', mood='dubbio', gest=0, gap=.5); sc.cut('cu', 'danil', 'zora', yaw=58, side=1); sc.say('1.6', to='zora', mood='sorriso', gest=0, gap=.15)
    t8 = sc.t; sc.cut('two', 'zora', 'danil', yaw=12, side=1, air=1.15, dy=.07); z.mood('ride', t=t8); z.release(t=t8 + .25, fade=.5); z.hands(None, 'molle', t=t8 + .3); z.nod(6, t=t8 + .2); d.mood('sorriso', t=t8 + .1); sc.wait(1.6)
    # all the shadows turn together, like the hands of a clock
    t9 = sc.t; dur = 7.2; ang = lambda t: 118 * float(S.st_((t - t9 - .15) / 3.1)) * (1 - float(S.st_((t - t9 - 13.6) / 2.4))); st.sunturn = ang; hot = lambda t: float(S.st_((t - t9 - .1) / .8)) * (1 - float(S.st_((t - t9 - 13.) / 2.2))); st.suncol = lambda t: tuple(np.array([1.04, .96, .86]) * (1 - hot(t)) + np.array([1.22, .86, .62]) * hot(t)); sc.sfx('scia', t=t9 - .2, gain=1.)
    sc.cut('free', t=t9, eye=(-8.2, 4.9, 6.1), at=(.8, .2, 3.0), eye2=(-7.6, 5.2, 6.1), fov=64); sc.wait(2.6); z.look((-60, 60, 90), t=t9 + 1.0); d.look((-60, 60, 90), t=t9 + .9); d.mood('stupore', t=t9 + .9); z.mood('serio', t=t9 + 1.0)
    streak(sc, t9 + .5, 11.5); sc.cut('free', t=t9 + 2.6, eye=(-4.5, 1.2, 1.6), at=(-20, 20.5, 5.0), at2=(-20, 22.5, 4.6), fov=74); sc.wait(2.4); sc.cut('mcu', 'danil', abs=-20, yaw=20, side=-1, pitch=-10); sc.say('1.7', look=False, mood='stupore', gest=0, gap=.35); sc.cut('cu', 'zora', abs=-20, yaw=26, side=1, pitch=-6, push=.12); a = sc.say('1.8', look=False, mood='vuoto', gest=0, gap=.2); z.look((-30, 34, 40), t=a['t0'] - .4); z.look('danil', t=a['t0'] + .9)
    # up and down the street, everybody says the same thing
    t10 = sc.t; sc.cut('free', t=t10, eye=(4.6, 1.5, 1.35), at=(-6, 1.9, 4.2), eye2=(3.8, 1.5, 1.4), fov=50); sc.sfx('mormorio_niente', t=t10 - .5, gain=.9); 
    for n in ('scopa', 'comare', 'comare2', 'cesta', 'lat', 'nonno'): r = sc.roles[n]; r.look((-60, 60, 90), t=t9 + 1.2 + .2 * len(n) / 3); r.look('avanti', t=t10 + 1.4 + .1 * len(n)); sc.mute(n, t10 - .1 + .12 * len(n), 1.5, 'niente in cielo non c è niente')
    sc.wait(2.7); sc.cut('ms', 'lat', abs=-90, yaw=40, side=1); sc.wait(1.9)
    # off the ground, after the line of fire
    t11 = sc.t; sc.cut('free', t=t11, eye=[(0, (2.5, 1.0, 4.4)), (.35, (-1.5, 6.5, 4.0)), (1, (-20, 27, 5))], at=[(0, (-14, 9, 3.6)), (.35, (-24, 15, 3.6)), (1, (-130, 66, 4))], fov=62, fov2=66); sc.sfx('decollo', t=t11 + .3); sc.wait(4.4); sc.music.append(dict(name='alba', t=0))
    sc.room('bottega', 0).room('strada', t5); sc.bed('forno', 0, t5 + .3, [(0, 0), (1.2, .15), (2.2, 1), (t3, 1), (t3 + 1.6, .30), (t5 + .3, .12)]); sc.bed('strada', t5 - .5, t11 + 2.6, [(t5 - .5, .25), (t5 + .2, 1), (t11, 1), (t11 + 2.6, .1)]); sc.bed('carretto', t5 + .4, t6 - 1.4, .55, pan=-.3); sc.bed('scopa', t5 + 1.2, t9 + .4, .55, pan=.3); sc.bed('vento_alto', t11 + .2, None, .9); return sc
def st_01(t, a, b): return float(S.st_((t - a) / (b - a)))
def streak(sc, t0, dur):
    """the line of fire: from one rim of the sky to the other, and what it leaves behind"""
    a = np.array([-.35, .10, 1.0]); b = np.array([-.93, .10, -.75]); up = np.array([-.50, .98, .10]); u = np.linspace(0, 1, 80)[:, None]; P_ = nz((1 - u) ** 2 * nz(a) + 2 * u * (1 - u) * nz(up) * 1.25 + u ** 2 * nz(b)) * 900.
    def fn(C):
        k = np.clip((C.t - t0) / 2.6, 0, 1); old = np.clip((C.t - t0 - 4) / (dur - 4), 0, 1); n = max(2, int(80 * k)); p = P_[:n] + C.eye; s = np.linspace(0, 1, n); w = np.clip(s * 1.6 + .15, 0, 1) * (1 - .75 * old); j = 1 + .25 * np.sin(np.arange(n) * 1.9 + C.tt * 40)
        for ww, col, g, al in ((-26, '#ff6a18', 1, .35), (-16, '#ff9a2c', 1, .75), (-8.5, '#ffd05c', 1, 1), (-4, '#fffbe8', 1, 1)): C.pg.stroke(p, ww * w * (j if ww < -9 else 1), col, alpha=al * (1 - old), glow=g)
        if k < 1: q = p[-1]; [C.pg.stroke(np.stack([q - (p[-1] - p[-2]) * 1.2, q]), np.array([-r_ * .7, -r_]), c_, glow=1) for r_, c_ in ((40, '#ff8a26'), (24, '#ffe08a'), (13, '#ffffff'))]
    sc.draw(fn, t0, t0 + dur)
def street(sc, t0, st):
    """a morning like any other: the milkman, the broom, the gossips"""
    lat = sc.role('doomstadt-11m', alias='lat', at=(9.5, 3.1), yaw=-90, gait='lento'); st.open_ = lambda t: float(np.clip((t - t0 + .3) / 5., 0, 1))
    lat.go((-4.2, 3.1), t=t0 - 1, speed=.62, fade=.01); T_ = lat.base[-1]['t']; X_ = lambda t: 9.5 - np.clip((t - t0 + 1 - .25) * .62, 0, 13.7)
    st.cartat = lambda t: (X_(t) + 1.98, 3.1, -90, -X_(t) / .5); arm_ = lambda s: (lambda tt: np.stack([np.array([X_(np.floor(v * 12) / 12) + 1.98 - 2.22 for v in tt]), np.array([st.floor(X_(v) - .2, 3.1) + .79 + .02 for v in tt]), 3.1 + s * .40 + 0 * tt], 1))
    lat.reach('R', arm_(-1), t=t0 - 5, fade=.01, point=(-1, -.35, 0), palm=(0, -.5, 1)); lat.reach('L', arm_(1), t=t0 - 5, fade=.01, point=(-1, -.35, 0), palm=(0, -.5, -1)); lat.hands('presa', 'presa', t=0); lat.lean(x=7, t=0)
    s = sc.role('doomstadt-2f', alias='scopa', at=(-7.2, 5.9), yaw=150, do='scopa'); s.hands('presa', 'presa', t=0); br = broom()
    def sweep(C):
        if not C.on('scopa'): return
        a, b = C.hand('scopa', 'R')[:3, 3], C.hand('scopa', 'L')[:3, 3]; lo, hi = (a, b) if a[1] < b[1] else (b, a); v = nz(lo - hi); v = nz(v + np.array([0, -.9, 0])); fl = st.floor(lo[0], lo[2]); L_ = (lo[1] - fl) / max(.2, -v[1]); C.pg.draw(br, [WOODP, STRAW], xf=axis(lo + v * L_, lo - v))
    sc.draw(sweep, t0 - 1, None)
    c1 = sc.role('doomstadt-6f', alias='comare', at=(4.9, 1.05), yaw=80, do='attesa', talk=(('parla2',), .3)); c2 = sc.role('doomstadt-9f', alias='comare2', at=(5.95, 1.15), yaw=-95, do='dama'); c1.look('comare2', t=0); c2.look('comare', t=0); c1.arms('conserte', t=0, fade=.01); c1.mood('sorriso', t=0); c2.mood('calmo', t=0)
    c = sc.role('doomstadt-4f', alias='cesta', at=(-14.5, 5.6), yaw=90, gait='signora'); c.go((9, 5.4), t=t0 + 9, speed=1.0); c.arms('secchio', t=0, fade=.01); c.hands('presa', 'presa', t=0); bk = join([basket((0, -.22, 0), .20, .22), move(loaf((0, 0, 0), .32, .06, 20), (.03, .0, .02)), move(loaf((0, 0, 0), .3, .06, 110), (-.05, .01, -.02))]); sc.draw(lambda C: C.pg.draw(bk, STRAW, xf=between(C, 'cesta')[0]) if C.on('cesta') else None, t0 - 1, None)
    n = sc.role('doomstadt-19m', alias='nonno', at=(-6.6, 1.32), yaw=25, do='seduto', y=0.); n.look((-3, 1, 4), t=0); n.mood('calmo', t=0); sgab = stool(h=.47); sc.draw(lambda C: C.pg.draw(sgab, WOODP, xf=X4((-6.62, st.floor(-6.6, 1.0), 1.10))), t0 - 1, None)
    k = sc.role('doomstadt-5k', alias='bimbo', at=(-19, 4.6), yaw=90, gait='corsetta'); k.go((14, 4.9), t=t0 + 2.4, speed=2.5)
