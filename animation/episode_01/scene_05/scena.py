"""Scena 5 — il grano di Vrasna. Un'ombra con le spalle e un cappuccio, e nessuno che alzi gli occhi"""
from ink.film import *; from ink.props import *; from ink.auto import Parla; from ink import luoghi as Lu, fx as FX
from ink.crowd import Crowd
def scythe(): return join([cyl(.014, 1.55, (0, 0, -.45), 8, rot=RX(90)), box(.02, .02, .14, (0, 0, .15), g=0), extrude([(0, 0), (.10, .012), (.36, .008), (.62, -.075), (.40, -.055), (.08, -.05)], .006, (0, 0, 1.08), g=1)])
def cappello(): return turned([(.17, 0), (.172, .008), (.095, .012), (.092, .075), (.075, .098), (0, .102)], n=22)
def scene():
    st = Lu.Grano(); sc = Scene('05', st); names = ['vrasna-1m', 'vrasna-2m', 'vecchio', 'vrasna-3f', 'vrasna-4m']; xs = (-4.4, -2.1, .3, 2.6, 4.9); R = []; q = np.random.default_rng(5); sc.fade(0, 1, .3, t=0)
    for n, x in zip(names, xs): r = sc.role(n, alias=n.replace('-', '_'), at=(x, .1 + .12 * q.normal()), yaw=180 + q.uniform(-8, 8), do='scopa'); r.lean(x=14, t=-1); r.mood('stanco', t=-1); r.look((x, .2, -1.2), t=-1); r.hands('presa', 'presa', t=-1); R.append(r)
    fal, hat_ = scythe(), cappello(); T1 = 2.1; T2 = 4.7
    st.dogs = [((1.5, 1.7), 200, 0), ((-3.1, 2.0), 150, 1), ((3.9, 1.5), 230, 2)]
    def props(C):
        t = C.tt
        for (x, z), yw, k in st.dogs: u = float(np.clip((t - 1.0 - .35 * k) / .5, 0, 1)); C.pg.draw(st.dog, st.dogm[k], xf=X4((x, .30 * (1 - u) * 0 - .02, z), yw, s=np.array([1, 1.18 - .18 * u, 1])))
        for i, r in enumerate(R):
            if not C.on(r.name): continue
            th = T1 + .16 * i; m = C.hand(r.name, 'R'); C.pg.draw(fal, [WOODP, IRONP], xf=m) if t < th else C.pg.draw(fal, [WOODP, IRONP], xf=X4((r.pos[0] + .62, .02, r.pos[2] - .1), 90 + 9 * i, RX(4)))
            h = bone(C.ev[r.name], C.i, 'head'); b = r.b.h[BN['head']]; C.pg.draw(hat_, [mat('flat', '#d9b564', '#a07c3c', two=1, line=1.1)], xf=h @ X4(b + np.array([0, .122, -.012]) * r.b.height / 1.75, 0, RX(-8), 1.02)) if t < th + .1 else C.pg.draw(hat_, [mat('flat', '#d9b564', '#a07c3c', two=1, line=1.1)], xf=C.hand(r.name, 'R') @ X4((0, .02, .10), 0, RX(90)))
    sc.draw(props)
    for i, r in enumerate(R): th = T1 + .16 * i; r.do('fermo', t=th, fade=.35); r.arms('petto', side='R', t=th, fade=.35); r.look((r.pos[0], 0, .7), t=th - .2); r.lean(x=20, t=th, fade=.4); r.mood('paura', t=th); r.turn(8 * (i - 2), t=th - .1, fade=.5) if False else None
    # the light goes, and there is no cloud
    st.sun_ = lambda t: 1.; sc.room('campo', 0); sc.bed('vento', 0, None, .6); sc.sfx('scopa', t=.2, gain=.6); sc.sfx('scopa', t=1.2, gain=.6)
    u_ = V3(-.731, 0, .682); st.ombra = lambda t: (u_ * (11. * (t - 1.7) - 55), 3.6, 313, 2.6 * t); st.gust = lambda t: float(np.exp(-((t - 3.2) / 1.2) ** 2) + .8 * np.exp(-((t - 6.4) / 1.3) ** 2))
    sc.cut('free', t=0, eye=(-7.6, .95, 3.4), at=(1.2, .85, -.6), eye2=(-6.9, 1.0, 3.6), fov=56); sc.sfx('ombra', t=1.0, gain=.8); sc.t = T1
    sc.cut('free', eye=(12, 86, 44), at=(5, 0, -5), eye2=(8, 88, 42), fov=50, style=dict(fogmax=.25)); sc.t = T2 - .1
    sc.cut('mcu', 'vecchio', abs=180, yaw=36, pitch=-8, push=.08); sc.wait(.35); sc.say('5.1', look=False, mood='paura', gest=0, gap=.15); sc.cut('free', eye=(6.2, .42, 2.6), at=(-1.6, 1.15, -.2), fov=50, eye2=(6.0, .42, 2.4)); sc.wait(1.35); return sc
