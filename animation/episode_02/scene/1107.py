"""1107 — e poi. Una tavola calda di notte, un uomo vestito di bianco, un caffe' intatto"""
from ink.regista import *; from ink.ep2i import *; from ink.ep2c import TavolaCalda; from ink.ep2b import _ball

def scene():
    ta = TavolaCalda(); V = np.array; D = dict
    ta.cielo = D(zenith='#030512', horizon='#141c3c', ground='#0a0a14', clouds=0., clight='#000000', cshade='#000000'); ta.colsole = (0., 0., 0.); ta.sole = (.02, -1., .02) # no sun at night: nothing may throw his shadow; ta.fill = .46
    ta.sty = D(ta.sty, shade=(.22, .22, .40), mid=(.58, .52, .62), light=(1.08, .96, .82), rim='#ffd8a8', fog='#101428', fog0=20, fog1=200, fogmax=.4, vig=.32)
    R = Regia(1107, ta, 'bottega', ['strada .02'], 'e_poi', dentro=.9, side=1, far=2.8); sc, M = R.sc, R.M; sc.saldo = 1; R.fov_ = dict(cu=30, mcu=38, ms=46)
    T = lambda k: M.get(k, 1e9)
    for k in ('alza', 'moneta', 'apre', 'esce', 'fuori', 'caffe'): M[k] = 1e9
    ta.porta = lambda t: float(st_((t - T('apre')) / .6) * (1 - st_((t - T('esce')) / .7)))
    ca, uo = R.cast('cameriera -1.15 -1.98 0 fermo +no; uomo -2.35 -.62 180 seduto +no @.385')
    ca.look((-1.2, .95, -1.3), t=-1, head=.8); uo.look((-2.35, 1.0, -1.4), t=-1, head=.8); uo.mood('calmo', .9, t=-1); ca.mood('stanco', .6, t=-1)
    # wiping the counter
    gira = lambda tt: np.stack(np.broadcast_arrays(-1.20 + .16 * np.cos(np.asarray(tt, float) * 3.6), 1.080, -1.46 + .09 * np.sin(np.asarray(tt, float) * 3.6)), -1)
    ca.reach('R', gira, t=-1, dur=4.4, fade=.01, point=(0, 0, 1), palm=(0, -1, 0)); sc.sfx('fruscio', t=.4, gain=.5); sc.sfx('fruscio', t=1.9, gain=.45, seed=2)
    PANNO = box(.19, .016, .15, (0, -.008, 0)); TAZZA = join([turned([(0, 0), (.034, 0), (.042, .085), (.037, .085), (.032, .012), (0, .012)], (0, 0, 0), 20), rope([(.040, .065, 0), (.062, .055, 0), (.058, .030, 0), (.038, .022, 0)], .006, 6)])
    CAFFE = cyl(.036, .004, (0, .068, 0), 18); PIATTINO = turned([(0, 0), (.05, 0), (.075, .012), (.07, .014), (.045, .006), (0, .006)], (0, 0, 0), 24)
    TZ = V([-2.27, 1.046, -1.22]); SOLDO = V([-2.55, 1.050, -1.14])
    MURO = join([box(9.6, 3.1, .08, (0, 0, -2.66))]); RIPIANI = join([box(3.6, .05, .26, (-1.6, y, -2.50)) for y in (1.55, 2.05)]); g_ = np.random.default_rng(8)
    ROBA = join([cyl(g_.uniform(.05, .085), g_.uniform(.14, .30), (x, y, -2.50), 12, g=int(g_.integers(0, 3))) for y in (1.60, 2.10) for x in np.arange(-3.2, .1, .24) if g_.random() < .8])
    def dietro(C):
        if C.sc.stage is not ta: return
        C.pg.draw(MURO, mat('flat', '#3c6a66', '#24403e', rim=.0)); C.pg.draw(RIPIANI, mat('flat', '#8a6244', '#5a3c2c', rim=.3)); C.pg.draw(ROBA, [mat('flat', c_, rim=.4, gloss=.4) for c_ in ('#d8a048', '#b8443c', '#d8d0bc')])
    sc.draw(dietro)
    def banco(C):
        if C.sc.stage is not ta: return
        for p_, c_, r_ in [((x, 2.2, .1), (.36, .25, .14), 4.4) for x in (-2.2, .4, 3.0)] + [((-1.2, 2.3, -2.1), (.18, .15, .14), 3.4), ((3.7, 3.0, 4.9), (.90, .76, .50), 4.6), ((2.0, 2.6, 6.2), (.14, .16, .28), 6.)]: C.pg.light(lamp(V(p_), V(c_), r_), None)
        if C.on('cameriera') and C.t < 4.2: h = np.asarray(C.hand('cameriera', 'R'), float); C.pg.draw(PANNO, mat('flat', '#e8e4d0', '#a8a490', rim=.3), xf=X4(tuple(h[:3, 3] + [0, -.022, .04]), 20))
        C.pg.draw(PIATTINO, mat('flat', '#fbf6ea', '#b8b0a4', gloss=.4, rim=.4), xf=X4(tuple(TZ))); C.pg.draw(TAZZA, mat('flat', '#fbf6ea', '#b8b0a4', gloss=.6, rim=.5, two=1), xf=X4(tuple(TZ + [0, .008, 0]))); C.pg.draw(CAFFE, mat('flat', '#3a2014', '#1c0e08', gloss=.8, rim=.2), xf=X4(tuple(TZ + [0, .008, 0])))
        if C.t >= T('moneta'):
            X = X4(tuple(SOLDO)); C.pg.draw(once('soldo', lambda: cyl(.024, .006, (0, 0, 0), 24)), mat('metal', '#b8902c', '#fff0b0', '#e8c860', '#4a3408', p=(.3, .9, .4, 0, 0)), xf=X)
            C.pg.draw(once('segno', lambda: join([rope([(.014 * np.cos(a_), .0075, .014 * np.sin(a_)) for a_ in np.linspace(0, 2 * np.pi, 24)], .0013, 4)] + [_ball((.006 * np.cos(a_), .007, .006 * np.sin(a_)), 1., 8, (.0022, .0018, .0022)) for a_ in (0, 2.1, 4.2)])), mat('flat', '#5a3c08', rim=0), xf=X)
        u = C.t - T('caffe')
        if u > 0:
            a_ = float(st_(u / 1.8))
            for w_, (dx, ph, h) in enumerate(((-.012, 0., .24), (.010, 2.1, .30), (.001, 4.0, .19))):
                k = np.linspace(0, 1, 16); P_ = TZ + V([dx, .085, 0]) + np.c_[.022 * k * np.sin(7 * k - 2.6 * C.tt + ph), h * a_ * k, .012 * k * np.cos(5 * k - 2.0 * C.tt + ph)]
                C.pg.draw(rope(list(P_), .0022, 4), mat('light', '#cfc8c0', glow=.05, line=0))
    sc.draw(banco)
    # outside: a lamp post, a bin and its shadow
    PALO = join([cyl(.055, 3.25, (4.55, -.02, 5.25), 10), rope([(4.55, 3.2, 5.25), (4.2, 3.35, 5.1), (3.75, 3.22, 4.92)], .028, 7), turned([(.03, .14), (.16, .02), (.17, 0), (.12, .02), (0, .08)], (3.72, 3.02, 4.9), 18)])
    BIDONE = join([cyl(.24, .72, (2.15, -.02, 4.95), 18), cyl(.27, .05, (2.15, .70, 4.95), 18)]); OMBRA = join([flat(np.array([(2.0, .004, 4.95)] + [(1.55 + .72 * np.cos(a_), .004, 4.98 + .25 * np.sin(a_)) for a_ in np.linspace(0, 2 * np.pi, 30)], float), [(0, i + 1, i) for i in range(1, 30)])])
    POZZA = flat(np.array([(3.6, .001, 4.9)] + [(3.6 + 1.25 * np.cos(a_), .001, 4.9 + 1.05 * np.sin(a_)) for a_ in np.linspace(0, 2 * np.pi, 48)], float), [(0, i + 1, i) for i in range(1, 48)])
    def strada(C):
        if C.sc.stage is not ta: return
        C.pg.draw(PALO, mat('flat', '#2a3040', '#141824', rim=.8)); C.pg.draw(BIDONE, mat('flat', '#4a6a72', '#22363e', rim=.6)); C.pg.draw(POZZA, mat('light', '#8a7450', glow=.02, line=0, two=1), flags=2); C.pg.draw(OMBRA, mat('flat', '#2a2430', two=1, rim=0, line=0), flags=2)
        FX.cards(C, V([[3.72, 3.02, 4.9]]), 1.1, 1.1, FX.GLOW('#fff4cc', '#ffb848', .85, .6))
    sc.draw(strada)
    def dice(k, who, az, dopo=.35, fov=30, kind='cu', **kw):
        a = sc.say(f'1107.{k}', gest=0, look=False); sc.cut(kind, who, t=a['t0'] - .08, az=az, fov=fov, **kw); sc.t = a['t1'] + dopo; return a
    sc.cut('free', t=0, eye=(.9, 1.85, 1.9), at=(-1.55, 1.1, -1.35), eye2=(.55, 1.75, 1.5), fov=48); sc.wait(2.2)
    ca.look('uomo:head', t=sc.t, head=1.0); a = sc.say('1107.1', gest=0, look=False); sc.cut('free', t=a['t0'] - .08, eye=(.3, 1.6, -.1), at=(-1.2, 1.45, -1.9), eye2=(.2, 1.58, -.2), fov=34); sc.t = a['t1'] + .5
    uo.look('cameriera:head', t=sc.t, head=1.0); dice(2, 'uomo', 138, dopo=.45, push=.05)
    ca.mood('mezzo', .8, t=sc.t); ca.release(t=sc.t); dice(3, 'cameriera', 38, dopo=.4, push=.03)
    uo.look((-2.0, 1.0, -1.3), t=sc.t, head=.7); uo.mood('triste', .5, t=sc.t); a = sc.say('1107.4', gest=0, look=False); mid = (a['t0'] + a['t1']) * .5 + .4
    sc.cut('cu', 'uomo', t=a['t0'] - .08, az=150, fov=30, push=.09); sc.cut('free', t=mid, eye=(-1.2, 1.55, -.35), at=(-2.38, 1.12, -1.05), eye2=(-1.3, 1.5, -.45), fov=36); uo.look('cameriera:head', t=mid + .5, head=1.0); sc.t = a['t1'] + .7
    # a coin that belongs to no country
    t = sc.t; M['moneta'] = t + 1.0; uo.look(tuple(SOLDO), t=t, head=1.0); uo.reach('R', tuple(SOLDO + [0, .035, .02]), t=t + .2, dur=1.3, fade=.4, point=(0, -.3, -1), palm=(0, -1, 0)); sc.sfx('clic', t=t + 1.0, gain=.9)
    sc.cut('free', t=t, eye=(-3.3, 1.5, -.9), at=(-2.45, 1.05, -1.1), eye2=(-3.2, 1.45, -.95), fov=40, near=.05); sc.wait(1.6); uo.release(t=sc.t - .1, fade=.4); sc.cut('free', t=sc.t, eye=(-2.92, 1.62, -1.42), at=(-2.54, 1.035, -1.14), eye2=(-2.86, 1.55, -1.38), fov=30, near=.05); sc.wait(1.7)
    # up, and to the door
    t = sc.t; M['alza'] = t; uo.release(t=t, fade=.3); uo.at(-2.35, -.40, 0, t=t, do='fermo'); uo.go((-1.6, .55), (1.9, .85), (3.45, 2.45), t=t + .2, speed=1.35, yaw=180); uo.mood('calmo', .8, t=t); ca.look('uomo:head', t=t, head=1.0)
    sc.sfx('legno_geme', t=t, gain=.3)
    sc.cut('free', t=t, eye=(-3.9, 2.0, .9), at=(.4, 1.0, 1.2), eye2=(-3.6, 1.95, 1.0), at2=(2.6, 1.15, 2.1), fov=50); sc.wait(4.6)
    t = sc.t; M['apre'] = t; sc.sfx('porta', t=t, gain=.6); uo.look((-1.2, 1.55, -1.9), t=t, head=1.0); uo.mood('mezzo', .9, t=t + .4); ca.mood('dubbio', .7, t=t + .5); sc.wait(.6)
    dice(5, 'uomo', 196, dopo=.6, push=.08); uo.mood('sorriso', .7, t=sc.t - .5)
    # out, under the lamp
    t = sc.t; M['fuori'] = t; uo.look(None, t=t); uo.go((3.45, 3.6), (3.5, 4.95), t=t, speed=1.3, yaw=0); M['esce'] = t + 2.1
    sc.cut('free', t=t, eye=(1.55, 1.65, .5), at=(3.45, 1.15, 3.2), eye2=(1.7, 1.62, .8), fov=42); sc.wait(1.9)
    t = sc.t; sc.cut('free', t=t, eye=(.7, 2.1, 9.0), at=(2.95, 1.15, 4.8), eye2=(1.0, 2.0, 8.6), fov=42); sc.wait(3.0)
    uo.go((3.3, 7.0), (1.5, 11.0), t=sc.t, speed=1.3); sc.wait(1.6)
    # the coffee begins to smoke again
    t = sc.t; M['caffe'] = t; uo.leave(t); ca.go((-1.9, -1.95), t=t, speed=.7, yaw=340); ca.look(tuple(TZ + [0, .1, 0]), t=t + .8, head=1.0); ca.mood('stupore', .7, t=t + 1.6)
    sc.cut('free', t=t, eye=(-1.65, 1.38, -.55), at=(-2.32, 1.09, -1.22), eye2=(-1.8, 1.32, -.72), fov=34, near=.05); sc.wait(2.6)
    sc.cut('free', t=sc.t, eye=(.3, 1.8, 1.4), at=(-1.9, 1.15, -1.5), eye2=(.6, 1.95, 2.0), fov=46); sc.wait(2.8)
    return R.fine(.4, 2.2)
