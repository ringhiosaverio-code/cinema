"""703 — neve sulla sabbia. Uno toglie, l'altro arriva lo stesso. Poi la cortina si ritira, e quello che ha vinto non ride"""
from ink.regista import *; from ink.ep2g import *; from ink.build import turned; from ink.rig import qr, I

def scene():
    st = Dune(); R = Regia(703, st, 'aperto', ['vento .26'], 'resta', dentro=.0, side=1, far=2.8); sc, M = R.sc, R.M; sc.saldo = 1; D = dict; R.fov_ = dict(cu=30, mcu=38, ms=46)
    do, lo, ste, wd = R.cast('doom 0 6.4 180 fermo +no; logan.artigli .2 -1.6 0 fermo +no; steve 2.5 -4.6 -14 in_ginocchio +no; deadpool 1.5 -8.0 0 cammina +no - =wade')
    T = lambda k: M.get(k, 1e9); wd.leave(0)
    do.look('logan', t=-1); lo.look('doom', t=-1); ste.look('doom', t=-1); lo.mood('duro', 1., t=-1); ste.mood('stanco', .8, t=-1); do.arms('dietro', t=-1, fade=.01)
    sc.cut('free', t=0, eye=(13.0, 2.6, -.5), at=(0, 1.3, 1.6), eye2=(11.4, 2.3, .2), fov=46); sc.wait(3.2)
    sc.cut('free', eye=(.6, 1.9, 9.6), at=(.4, 1.0, -2.4), eye2=(.5, 1.8, 9.1), fov=40); sc.wait(1.6)
    R.dice(1, (0, 'free', D(eye=(1.7, 1.72, 2.7), at=(0, 1.72, 6.4), eye2=(1.55, 1.70, 3.0), fov=30)), look=False, dopo=.15)
    R.dice(2, (0, 'logan', 24, 'cu', D(push=.04)), look=False, dopo=.25)
    # ------------------------------------------------ three blows: speed, breath, healing
    def lampo(t0, chi='logan'): # what is taken from him goes away in green
        sc.sfx('scintilla', t=t0, gain=.45); sc.sfx('cuore', t=t0 + .08, gain=.35)
        def fn(C):
            u = (C.t - t0) / .9
            if not (0 <= u <= 1) or not C.on(chi): return
            p = C.ev[chi]['X'][C.i][I['chest']]; FX.cards(C, p[None], 1.7 * (1 - u * .4), 2.0, FX.GLOW('#b8ffc8', '#2fe070', .30 * (1 - u), .5))
            k = np.arange(14); q = p + np.stack([.5 * np.cos(k * 2.4) * (1 - u) + (do.pos[0] - p[0]) * u * u * .8, .4 * np.sin(k * 1.7) + .5 * u, .5 * np.sin(k * 2.4) * (1 - u) + (do.pos[2] - p[2]) * u * u * .8], 1); q = q[np.linalg.norm(q - C.pg.eye, axis=1) > 2.4]; len(q) and FX.cards(C, q, .06 * (1 - u) + .02, .06 * (1 - u) + .02, FX.GLOW('#d0ffd8', '#2fd060', .7 * (1 - u), .7), seed=k[:len(q)])
        sc.draw(fn)
    t = sc.t; lo.go((.1, 2.0), gait='corsa', t=t, end='fermo'); sc.sfx('passi', t=t + .1, gain=.4, dur=1.2)
    sc.cut('free', t=t, eye=(6.4, 1.7, 1.2), at=(0, 1.15, 2.0), eye2=(5.8, 1.6, 1.8), fov=44); do.arms(None, t=t + .1, fade=.3)
    do.reach('R', (-.30, 1.30, 5.85), t=t + .35, dur=.8, fade=.25, point=(0, -.1, -1), palm=(0, -1, 0)); sc.wait(.75); lampo(sc.t); sc.wait(.35)
    lo.go((.05, 3.2), gait='lento', t=sc.t, end='affanno'); sc.wait(1.6)
    t = sc.t; sc.cut('free', t=t, eye=(-2.3, 1.55, 5.4), at=(0, 1.15, 3.2), eye2=(-2.15, 1.5, 5.2), fov=36); do.reach('R', (-.34, 1.18, 5.80), t=t + .1, dur=.7, fade=.25, point=(0, -.3, -1), palm=(0, -1, 0)); sc.wait(.55); lampo(sc.t); lo.mood('triste', .5, t=sc.t); sc.sfx('respiro', t=sc.t + .2, gain=.6); sc.wait(1.9)
    lo.look('logan:handR', t=sc.t); lo.reach('R', (-.10, 1.12, 3.55), t=sc.t, dur=1.5, fade=.3, point=(0, .4, .9), palm=(0, 1, 0))
    t = sc.t; sc.cut('mcu', 'logan', az=-34, fov=34, push=.05); sc.wait(.6); do.reach('R', (-.30, 1.34, 5.85), t=sc.t, dur=.6, fade=.2, point=(0, 0, -1), palm=(0, -1, 0)); lampo(sc.t + .25); sc.wait(1.2)
    lo.look('doom:head', t=sc.t); lo.mood('duro', 1., t=sc.t); lo.go((.02, 5.86), gait='zoppo', t=sc.t, end='fermo'); sc.sfx('passi', t=sc.t + .1, gain=.35, dur=2.2); sc.cut('free', eye=(4.6, 1.5, 6.2), at=(0, 1.25, 4.6), eye2=(3.9, 1.5, 6.0), fov=42); sc.wait(2.5); do.arms('dietro', t=sc.t - .8, fade=.4)
    # the claw
    t = sc.t; M['graffio'] = t + .55; sc.cut('free', t=t, eye=(-1.75, 1.82, 5.55), at=(0, 1.66, 6.02), eye2=(-1.55, 1.80, 5.75), fov=36)
    lo.reach('R', ('doom:head', (-.11, .13, .15)), t=t + .15, dur=.5, fade=.3, point=(-.3, .3, 1), palm=(1, 0, 0), rel=True); lo.reach('R', ('doom:head', (.12, -.02, .17)), t=t + .65, dur=.35, fade=.18, point=(-.3, .3, 1), palm=(1, 0, 0), rel=True); sc.sfx('ferro_stretto', t=t + .58, gain=.6)
    def graffio(C):
        if C.t < T('graffio') or not C.on('doom'): return
        H_ = C.ev['doom']['X'][C.i][I['head']]; G_ = C.ev['doom']['G'][C.i][I['head']]; ax = [qr(G_, V3(*v)) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]; A = np.eye(4); A[:3, 0], A[:3, 1], A[:3, 2] = ax
        o = H_ + ax[0] * -.036 + ax[1] * .030 + ax[2] * .108
        for k in range(3): B = A.copy(); B[:3, 3] = o + ax[0] * (.013 * k - .013) + ax[1] * .004 * k; C.pg.draw(once('sfregio_', lambda: box(.0045, .062, .006, (0, -.031, 0))), mat('light', '#fff2d8', glow=.55, line=0), xf=B @ X4((0, 0, 0), 0, RZ(-34)))
        u = (C.t - T('graffio')) / .35
        if u < 1: FX.cards(C, o[None], .28 * u + .05, .28 * u + .05, FX.GLOW('#fff4d0', '#ffb040', .9 * (1 - u), .8))
    sc.draw(graffio); sc.wait(1.5); do.look('logan', t=sc.t)
    do.look('logan', t=sc.t - .2, head=.5); sc.cut('cu', 'doom', az=196, fov=26, push=.05, hide=('logan',)); sc.wait(1.3)
    R.dice(3, (0, 'logan', -26, 'cu', D(push=.04, hide=('doom',))), look=False, dopo=.2)
    R.dice(4, (0, 'free', D(eye=(-.75, 1.74, 4.55), at=(0, 1.74, 6.4), eye2=(-.68, 1.73, 4.75), fov=30)), look=False, dopo=.45)
    # ------------------------------------------------ one finger
    t = sc.t; M['dito'] = t + 1.15; do.arms(None, t=t, fade=.3); do.reach('R', (-.42, 1.52, 5.60), t=t + .2, dur=1.6, fade=.45, point=(-.15, .1, -1), palm=(0, -1, 0)); do.hands('presa', None, t=t) if False else None
    sc.cut('free', t=t, eye=(-.85, 1.85, 9.0), at=(.2, 3.4, -20.), eye2=(-.8, 1.85, 8.7), fov=46); st.duna = lambda t_: t_ < T('dito'); sc.sfx('scudo_urta', t=M['dito'], gain=.55); sc.sfx('vento_alto', t=M['dito'], gain=.5, dur=3.)
    sc.draw(lambda C: 0 <= C.t - T('dito') < 3.2 and [FX.dust(C, T('dito') + .02 * (k % 5), st.cresta[k] * [1, .35 + .65 * (k % 3) / 2, 1], size=3.6, n=6, spread=1.2, dur=2.9, seed=k, up=.5) for k in range(0, 26, 2)]); sc.wait(4.2)
    sc.cut('free', eye=(1.5, 1.6, 8.6), at=(0, 1.35, 4.8), eye2=(1.4, 1.58, 8.3), fov=38); sc.wait(1.6)
    R.dice(5, (0, 'logan', 20, 'cu', D(push=.04, hide=('doom',))), look=False, dopo=.35)
    do.look('logan', t=sc.t); R.dice(6, (0, 'free', D(eye=(.75, 1.74, 4.5), at=(0, 1.74, 6.4), eye2=(.68, 1.73, 4.75), fov=30)), look=False, dopo=.6)
    # ------------------------------------------------ the sky changes colour
    t = sc.t; M['cielo'] = t + .5; st.libero = lambda t_: float(np.clip((t_ - T('cielo')) / 6.5, 0, 1)); sc.sfx('vento_alto', t=t + .4, gain=.45, dur=6.)
    sc.cut('free', t=t, eye=(2.2, 1.1, 10.5), at=(-2.0, 9.0, -30.), eye2=(2.0, 1.2, 10.0), at2=(-2.0, 10.0, -30.), fov=56); sc.wait(4.2)
    do.arms(None, t=sc.t); do.release('R', t=sc.t) if hasattr(do, 'release') else None; do.look((-1.5, 6.0, -14), t=sc.t + .1, head=1.0); lo.look((0, 6.0, -10), t=sc.t + .9); ste.look((0, 7.0, -10), t=sc.t + .6)
    sc.cut('cu', 'doom', az=196, fov=28, push=.07, t=sc.t); sc.sfx('cuore', t=sc.t + .3, gain=.45); sc.wait(2.4)
    do.go((0, 7.0), t=sc.t, gait='lento', yaw=180, back=True); do.look('steve', t=sc.t + .2, head=1.0)
    R.dice(7, (0, 'free', D(eye=(-.95, 1.72, 4.4), at=(0, 1.70, 6.9), eye2=(-.85, 1.71, 4.7), fov=32)), look=False, dopo=.4)
    # he is not there any more
    t = sc.t; M['via'] = t + .55; sc.cut('free', t=t, eye=(2.6, 1.6, 2.6), at=(0, 1.2, 6.6), eye2=(2.5, 1.6, 2.7), fov=42)
    def svanisce(C):
        u = (C.t - T('via') + .25) / .8
        if 0 <= u <= 1: p = np.array([do.pos[0], st.floor(do.pos[0], 7.0) + 1.0, 7.0]); FX.cards(C, p[None], 1.1 * (1 - abs(u - .35)), 2.6, FX.GLOW('#d8ffe0', '#20d060', .95 * np.sin(np.pi * u), .8))
    sc.draw(svanisce); sc.sfx('scintilla', t=M['via'] - .1, gain=.55); do.leave(M['via']); sc.wait(2.6); lo.look((0, 1.0, 7.0), t=sc.t - 1.6); ste.look((0, 1.0, 7.0), t=sc.t - 1.4)
    # ------------------------------------------------ voices from the dunes, hats in the air
    t = sc.t; M['festa'] = t; sc.sfx('folla_esulta' if False else 'risate', t=t + .1, gain=.4); sc.bed('folla', t, None, .35)
    def cappelli(C):
        if C.t < T('festa'): return
        q = np.random.default_rng(5); n = 22; x = q.uniform(-13, 13, n); z = q.uniform(-24, -17, n); ph = q.uniform(0, 2.2, n); v = q.uniform(5., 8., n)
        for k in range(n):
            u = C.t - T('festa') - ph[k] * .5
            if u < 0: continue
            u = u % 2.2; y = st.floor(x[k], z[k]) + 1.9 + v[k] * u - 4.9 * u * u
            if y > st.floor(x[k], z[k]) + 1.4: C.pg.draw(once('cappello_', lambda: turned([(0, .0), (.30, .0), (.31, .03), (.15, .05), (.13, .17), (0, .19)], (0, 0, 0), 14)), mat('flat', ('#5a3a2a', '#3a4a6a', '#8a2f2a', '#c8a860')[k % 4], rim=.2), xf=X4((x[k], y, z[k]), 90 * u + k * 40, RX(40 * np.sin(u * 4 + k)), s=1.25))
    sc.draw(cappelli)
    G_ = [sc.role(nm, alias=f'h{i}', at=(x, z), yaw=y, do='attesa', talk=(('parla1',), .0)) for i, (nm, x, z, y) in enumerate((('helios-31m', -7.5, -19.5, 8), ('helios-32f', -4.4, -21.0, 4), ('helios-33m', -1.8, -18.6, 0), ('helios-34f', 4.6, -20.2, -5), ('helios-36m', 7.4, -18.8, -10), ('helios-37f', 10.0, -21.5, -14)))]
    for i, r in enumerate(G_):
        r.leave(0); r.enter(t); r.mood('sorriso', 1., t=t); r.reach('R', (r.pos[0] - .35, st.floor(r.pos[0], r.pos[2]) + 2.15, r.pos[2] + .1), t=t + .1 + .17 * i, dur=60, fade=.35, point=(0, 1, 0), palm=(0, 0, 1))
        if i % 2 == 0: r.reach('L', (r.pos[0] + .35, st.floor(r.pos[0], r.pos[2]) + 2.15, r.pos[2] + .1), t=t + .3 + .13 * i, dur=60, fade=.35, point=(0, 1, 0), palm=(0, 0, 1))
    sc.cut('free', t=t, eye=(.5, 1.3, -6.0), at=(0, 2.6, -22.), eye2=(.45, 1.35, -6.6), fov=54); sc.wait(2.8)
    # Wade, arms wide
    t = sc.t; wd.enter(t); wd.at(1.5, -2.6, 0, t=t); wd.go((.9, .4), t=t + .05, speed=1.6, yaw=0, end='fermo'); wd.look('logan', t=t + 1.0)
    for S_, sg in (('R', -1), ('L', 1)): wd.reach(S_, (.9 + sg * .78, 1.62, .45), t=t + .2, dur=60, fade=.5, point=(sg, .25, 0), palm=(0, 0, 1))
    sc.cut('free', t=t, eye=(.2, 1.55, 4.6), at=(1.0, 1.35, -1.4), eye2=(.3, 1.55, 4.3), fov=46); sc.wait(1.9); lo.turn(166, t=sc.t - .6, fade=.8); lo.look('wade', t=sc.t - .3); lo.mood('stanco', .8, t=sc.t)
    R.dice(8, (0, 'free', D(eye=(-.3, 1.65, 3.4), at=(.75, 1.45, .2), eye2=(-.2, 1.63, 3.1), fov=38)), (.62, 'free', D(eye=(.0, 1.70, 2.7), at=(.85, 1.55, .3), eye2=(.02, 1.69, 2.55), fov=32)), look=False, dopo=.5)
    wd.look((0, 1.6, 7.0), t=sc.t - 1.0)
    # Steve looks at the sky
    t = sc.t; ste.look((-.5, 14.0, 10.0), t=t, head=1.0); ste.mood('dubbio', .7, t=t)
    sc.cut('cu', 'steve', az=20, fov=30, push=.05, t=t); sc.wait(2.2)
    sc.cut('free', eye=(3.6, .7, -6.6), at=(1.6, 2.6, 0.), eye2=(3.7, .75, -6.9), at2=(.8, 9.0, 10.), fov=50); sc.wait(3.6)
    return R.fine(.3, 1.)
