"""404 — dormi. Una nota tiene giu' una montagna; quando si spezza, la montagna guarda"""
from ink.regista import *; from ink.ep2b import *; from ink.ep2e import *
def scene():
    mo = Monte(); mo.build(); mo.made = True; R = Regia(404, mo, 'aperto', ['vento_alto .14'], 'dormi', dentro=.6, side=1, far=4.); sc, M = R.sc, R.M; sc.saldo = 1; sc.__dict__.setdefault('scosse', []); T_ = lambda k: M.get(k, 1e9); S_ = lambda a, b, q: st_((np.asarray(q, float) - a) / (b - a)); F_ = lambda q: np.asarray(q, float); V = lambda *c: np.stack(np.broadcast_arrays(*c), -1); D = dict; R.fov_ = dict(cu=32, mcu=38, ms=44)
    sh, g = R.cast('shalla 0 0 0 fermo +no; galactus 0 -120 0 fermo +no -'); PER = 4.6; mo.respiro = lambda q: float(np.sin(2 * np.pi * q / PER) * (1 - S_(T_('spezza'), T_('spezza') + .3, q) + S_(T_('canta'), T_('canta') + 3, q))); mo.apre = lambda q: float(S_(T_('occhio') + .25, T_('occhio') + 2.6, q) * (1 - S_(T_('canta') + 1.0, T_('canta') + 3.6, q))); mo.guarda = lambda q: (3.2 * (1 - float(S_(T_('occhio') + 2.4, T_('occhio') + 3.0, q))), .6)
    y0 = float(mo.quota(0, 0)) + .55
    def sta(t, p, yaw, T=30.): sh.fly(p, T, t=t, c='fermo', f0=0, f1=T, yaw=yaw, p0=p, fade=.01, via=lambda q, p=p: V(p[0] + .05 * np.sin(1.1 * F_(q)), p[1] + .09 * np.sin(2 * np.pi * F_(q) / PER), p[2] + 0 * F_(q))); sh.lean(x=0, t=t)
    P1 = (0, y0, 0); sta(0, P1, 20); sh.arms('aperte', .35, t=-1, fade=.01); sh.mood('calmo', .5, t=-1); sh.look((6, y0 + 1.4, 20), t=-1); TA = tavola_(); TM = mat('metal', '#8f9cb4', '#f4f9ff', '#c4d0e4', '#39435c', p=(.25, .85, .3, 0, 0), rim=1.3)
    def tavola(C):
        if C.on('shalla'): e = C.ev['shalla']['X'][C.i]; a, b = e[I['toeL']], e[I['toeR']]; c = (a + b) / 2; c = np.array([c[0], min(a[1], b[1]) - .03, c[2]]) - .06 * np.array([np.sin(np.radians(sh.yaw)), 0, np.cos(np.radians(sh.yaw))]); C.pg.draw(TA, TM, xf=X4(tuple(c), 68 if C.t < T_('davanti') else 100))
    sc.draw(tavola); sc.draw(lambda C: C.P is not None and FX.snow(C, tuple((float(C.P[k]) - r, float(C.P[k]) + r) for k, r in ((0, 14), (1, 8), (2, 14))), 260, 4, .016, .9, (.7, 0, .2), sway=.5) if hasattr(C, 'P') and C.t < T_('tetti') else None)
    sc.cut('free', t=0, eye=(4.6, y0 - .6, 7.6), at=(-.4, y0 + 1.2, 0), eye2=(4.1, y0 - .5, 7.0), fov=44); sc.wait(3.2)
    sc.cut('free', t=sc.t, eye=(58, 62, 120), at=(0, 40, 14), eye2=(54, 60, 112), fov=48); sc.wait(3.2); sh.mood('triste', .3, t=sc.t); sc.cut('cu', 'shalla', az=38, push=.05); sc.wait(1.9)
    t = sc.t; M['spezza'] = t; sh.mood('paura', .5, t=t); sh.look((2, 30, 30), t=t + .2); sc.sfx('crepa', t=t + .05, gain=.8); sc.sfx('crollo', t=t + .3, gain=.8); sc.scosse += [(t + .1, .02), (t + .6, .03)]; MA = [rock(1.2 + 1.5 * k, 200 + int(10 * k), (0, 0, 0), .8) for k in (.1, .9, .4, .7, .2, .55, .8)]
    def frana(C): # a piece of the crest goes
        u = C.t - T_('spezza') - .1
        if not 0 < u < 3.2: return
        q = np.random.default_rng(3)
        for i, m in enumerate(MA): a, b, v = q.uniform(-10, -4), q.uniform(1, 4), q.uniform(5, 9); w = max(0, u - .07 * i); z = b + v * w + 2.5 * w * w; y = float(mo.quota(a + .8 * w, z)) + .8 + abs(np.sin(w * 5 + i)) * .9; C.pg.draw(m, mo.RO, xf=X4((a + .8 * w, y, z), 0, RX(170 * w) @ RZ(40 * i))); i % 2 or FX.dust(C, T_('spezza') + .3 + .22 * i, (a, y, z), 2.4, 8, 2.6, 1.7, i, 1., ('#f4f8ff', '#c4d0e8', '#8a9ac0'))
    sc.draw(frana); sc.cut('free', t=t, eye=(7.6, y0 + 2.4, -3.6), at=(-5, y0 - 3.6, 7), eye2=(7.2, y0 + 2.6, -3.9), fov=56); sc.t = t + 1.9
    t = sc.t; M['occhio'] = t; sc.sfx('monte_dentro', t=t, gain=.6) if False else sc.sfx('mano_pietra', t=t + .2, gain=.9); sc.sfx('boato', t=t + .3, gain=.8); sc.scosse += [(t + .3, .02), (t + 1.2, .02)]; sc.cut('free', t=t, eye=(-34, 58, 84), at=(0, 33, 26), eye2=(-30, 55, 78), at2=(0, 32, 28), fov=50); sc.t = t + 3.4
    t = sc.t; M['davanti'] = t; P2 = tuple(mo.loc(7.5, 1.6, 6.5) - [0, 1.0, 0]); sta(t, P2, 200); sh.arms(None, t=t, fade=.01); sh.look(tuple(mo.loc(0, .6, 0)), t=t); eye = mo.loc(17., 4.0, 17.); R.dice(1, (0, 'free', D(eye=tuple(eye), at=tuple(mo.loc(1.5, .4, 0)), eye2=tuple(mo.loc(16., 3.8, 16.)), fov=56)), look=False, dopo=1.0)
    sh.mood('dolce', .3, t=sc.t); R.dice(2, (0, 'shalla', 236, 'cu', D(push=.06)), look=False, dopo=.6)
    t = sc.t; M['canta'] = t; sh.arms('aperte', .4, t=t, fade=.8); sh.close(t=t + .5, dur=4); sh.mood('calmo', .5, t=t); sc.sfx('mano_pietra', t=t + 1.4, gain=.6); sc.cut('free', t=t, eye=tuple(mo.loc(26, 9, 30)), at=tuple(mo.loc(1, 1, 0)), eye2=tuple(mo.loc(27, 10, 33)), fov=52); sc.t = t + 3.8
    t = sc.t; M['tetti'] = t; mo.cade = lambda q: float(q - T_('tetti') - .35); sc.sfx('tonfo', t=t + 1.45, gain=.5); sc.sfx('tonfo', t=t + 1.9, gain=.4); sc.sfx('tonfo', t=t + 2.4, gain=.35); sc.cut('free', t=t, eye=(385.2, 2.1, 7.4), at=(400, 3.2, 6.6), eye2=(385.7, 2.1, 7.4), fov=62); sc.t = t + 3.4
    return R.fine(.3, .8)
