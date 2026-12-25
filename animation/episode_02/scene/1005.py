"""1005 — il Telaio. Un figlio di spalle che tiene i fili del mare; una ninna nanna sbagliata; un braccio; e due mani senza magia"""
from ink.regista import *; from ink.ep2i import *; from ink.ep2b import Villette

def scene():
    st = Telaio(); vi = Villette(); R = Regia(1005, st, 'grotta', ['vento .04'], 'il_telaio', dentro=.6, side=1, far=2.8); sc, M = R.sc, R.M; sc.saldo = 1; D = dict; R.fov_ = dict(cu=30, mcu=38, ms=46); V = np.array
    T = lambda k: M.get(k, 1e9)
    for k in ('applauso', 'trafitto', 'muro', 'fine', 'filo', 'braccia', 'victor'): M[k] = 1e9
    ja, ow, ines, steve, mk, doom, reed = R.cast('james 0 0 0 fermo +no; owen 1.02 .12 278 fermo +no; ines -1.35 -.75 70 a_terra +no; steve .5 -2.4 345 fermo +no; maker -2.5 -1.3 62 fermo +no - ; doom -.3 -4.5 0 fermo +no - ; reed -1.6 -4.6 15 fermo +no -')
    o = [sc.role('owen', alias=f'o{i}', at=(0, 4.0 * i), yaw=25, do='fermo', talk=(('parla1',), .0)) for i in range(3)]
    for r in [mk, doom, reed] + o: r.leave(0)
    MANO = lambda C, n, S='R': np.asarray(C.hand(n, S), float)[:3, 3]
    HJ = {'R': V([-.24, 1.00, .34]), 'L': V([.24, 1.00, .34])}; HO = {'R': V([.56, .94, .34]), 'L': V([.58, .90, -.06])}
    for S_, q in (('R', -1), ('L', 1)):
        ja.reach(S_, lambda tt, p=HJ[S_], q=q: p + np.c_[0 * np.atleast_1d(tt), .014 * np.sin(np.atleast_1d(tt) * 2.3 + q), 0 * np.atleast_1d(tt)] if np.ndim(tt) else p + [0, .014 * np.sin(tt * 2.3 + q), 0], t=0, dur=900, fade=.01, point=(-q * .25, .05, 1), palm=(0, 1, 0))
        ow.reach(S_, tuple(HO[S_]), t=0, dur=900, fade=.01, point=(-1, 0, .1), palm=(0, 1, 0))
    ow.look((0, 1.1, .3), t=-1, head=.8); ow.mood('dolce', .8, t=-1); ja.mood('sforzo', .35, t=-1); ja.look((0, .9, 1.6), t=-1, head=.5)
    ines.blink(0, 900); steve.look('james:head', t=-1, head=1.0); steve.mood('stupore', .7, t=-1)
    # ---------------------------------------------------------- the threads
    g = np.random.default_rng(17); ALTO = []
    VIE = []
    def filo(a, p, b): # from far away, through the fingers, to somewhere else far away
        u = np.linspace(0, 1, 5)[:, None]; A_ = a + (p - a) * u - np.c_[0 * u, .22 * np.sin(np.pi * u), 0 * u]; B_ = p + (b - p) * u - np.c_[0 * u, .22 * np.sin(np.pi * u), 0 * u]
        P_ = np.vstack([A_[:-1], B_]); VIE.append(np.vstack([P_[i] + (P_[i + 1] - P_[i]) * np.linspace(0, 1, 24)[:, None] for i in range(len(P_) - 1)])); return rope(list(P_), .0011, 3)
    def mazzo(p, q, n, off):
        out = []; i0 = len(VIE)
        for i in range(n):
            a = V([q * g.uniform(3.5, 13), g.uniform(2.2, 9), g.uniform(-9, 9)]); b = V([q * g.uniform(1.6, 9), g.uniform(-.1, .3), g.uniform(-9, 9)])
            out.append(filo(a, p + g.normal(0, off, 3), b))
        return out, np.stack(VIE[i0:])
    FIL = [mazzo(HJ['R'], -1, 70, .030), mazzo(HJ['L'], 1, 70, .030), mazzo(HO['R'], 1, 12, .020), mazzo(HO['L'], 1, 12, .020)]
    lontani = join([rope([(g.uniform(-16, 16), 10, z0), (g.uniform(-16, 16), g.uniform(1, 4), z0 + g.uniform(-2, 2)), (g.uniform(-16, 16), 0, z0 + g.uniform(-3, 3))], .006, 3) for z0 in g.uniform(-16, -6, 130)])
    BIANCO = mat('light', '#c4d4f8', glow=.06, line=0); FIOCO = mat('light', '#5c6c98', glow=.02, line=0)
    def fili(C):
        if C.sc.stage is not st: return
        C.pg.draw(lontani, FIOCO)
        eye = np.asarray(C.pg.eye, float)
        for i, (mm, vie) in enumerate(FIL):
            jit = .006 * np.sin(C.tt * 13 + i * 2) * float(st_((C.t - T('fine')) / 1.0)); vicini = np.linalg.norm(vie - eye, axis=2).min(1) < .75
            for m, via_no in zip(mm, vicini):
                if not via_no: C.pg.draw(m, BIANCO, xf=X4((0, jit, 0)))
        for k, p in enumerate((HJ['R'], HJ['L'])):
            FX.cards(C, p[None], .16, .16, FX.GLOW('#ffffff', '#88b0ff', .14, .8))
        q = np.random.default_rng(2); P_ = np.c_[q.uniform(-9, 9, 90), q.uniform(.2, 8, 90), q.uniform(-12, 4, 90)]; FX.cards(C, P_, .05, .05, FX.GLOW('#ffffff', '#a8c8ff', .8, .5), seed=np.arange(90))
    sc.draw(fili)
    # the one Thread: brighter, between the two hands of the boy
    IL_FILO = rope([tuple(HJ['R'] + V([-.02, .005, 0])), (-.08, .985, .36), (0, .975, .37), (.08, .985, .36), tuple(HJ['L'] + V([.02, .005, 0]))], .005, 6)
    def il_filo(C):
        e_ = np.asarray(C.pg.eye, float)
        if C.sc.stage is st and not (e_[2] < .2 and e_[1] < 1.9 and C.on('steve') and T('applauso') > C.t > 4): C.pg.draw(IL_FILO, mat('light', '#ffe890', glow=.45, line=0)); FX.cards(C, V([[0, .98, .37], [-.13, .99, .36], [.13, .99, .36]]), .11, .09, FX.GLOW('#fff8d8', '#ffb830', .22, .7))
    sc.draw(il_filo)
    # ---------------------------------------------------------- the arm across the room
    SCURO = mat('flat', '#283450', '#141c30', rim=1.3)
    def braccio(C):
        u = C.t - T('trafitto')
        if u < 0 or C.sc.stage is not st or not C.on('maker') or C.t > T('filo') - .1 or not C.on('owen'): return
        a = MANO(C, 'maker'); X_ = np.asarray(C.ev['owen']['X'][C.i], float); c = X_[I['chest']] if 'chest' in I else (MANO(C, 'owen') + [0, .25, 0])
        via_ = V([a, (-1.2, 1.45, -1.0), (0., 1.40, -.55), (.66, 1.18, -.15), c, c + (c - V([.66, 1.18, -.15])) * .45])
        k = float(st_(u / .28)); q = np.linspace(0, k * (len(via_) - 1), 50); P_ = np.stack([np.interp(q, np.arange(len(via_)), via_[:, j]) for j in range(3)], 1)
        C.pg.draw(rope(list(P_), .034, 8), SCURO)
        if k > .95: FX.cards(C, c[None], .5, .5, FX.GLOW('#ffffff', '#ffc060', .6 * max(.25, 1 - (u - .3)), .7))
    sc.draw(braccio)
    def strette(C): # two more arms, to keep a father where he is
        u = C.t - T('braccia')
        if u < 0 or C.t > T('muro') + .5 or C.sc.stage is not st or not C.on('steve') or not C.on('maker'): return
        X_ = np.asarray(C.ev['steve']['X'][C.i], float); c = X_[I['chest']] if 'chest' in I else (MANO(C, 'steve') + [0, .3, 0]); k = float(st_(u / .35)); a0 = np.asarray(C.ev['maker']['X'][C.i], float)[I['chest']] if 'chest' in I else MANO(C, 'maker')
        for j, (dy, r_) in enumerate(((.10, .24), (-.14, .22))):
            ang = np.linspace(0, 2.1 * np.pi, 30); giro = np.stack([c[0] + r_ * np.cos(ang + j * 2), c[1] + dy + .03 * np.sin(2 * ang), c[2] + r_ * .8 * np.sin(ang + j * 2)], 1)
            P_ = np.vstack([a0 + (giro[0] - a0) * np.linspace(0, 1, 10)[:, None] + np.c_[np.zeros(10), .25 * np.sin(np.pi * np.linspace(0, 1, 10)), np.zeros(10)], giro]); n_ = max(2, int(len(P_) * k)); C.pg.draw(rope(list(P_[:n_]), .030, 8), SCURO)
    sc.draw(strette)
    # the wall, and then no wall
    qm_ = np.random.default_rng(6); MURO = [(x + (.18 if j % 2 else 0), .17 + .34 * j, qm_.uniform(-1, 1, 3)) for j in range(9) for x in np.arange(-3.6, 3.2, .72)]
    concio = box(.70, .32, .35, (0, -.16, 0))
    def muro(C):
        if C.sc.stage is not st: return
        u = C.t - T('muro'); m_ = mat('stone', '#3a4258', '#2a3044', '#4a5470', p=(.6, .5, .012, .8, .3, 0, 0, 0), rim=.3)
        for x, y, r in MURO:
            z = -3.6; rot = 0.
            d = np.hypot(x + .3, (y - 1.2) * .8)
            if u > 0 and d < 1.9:
                v = V([(x + .3) * 1.6 + r[0] * .5, 1.6 + r[1], 2.4 + r[2]]) * (1.2 - .35 * d); p = V([x, y, z]) + v * u + V([0, -4.9, 0]) * u * u
                if p[1] < .16: tl = float((v[1] + np.sqrt(max(0, v[1] ** 2 + 19.6 * (y - .16)))) / 9.8); p = V([x, y, z]) + v * tl + V([0, -4.9, 0]) * tl * tl; p[1] = .16
                C.pg.draw(concio, m_, xf=X4(tuple(p), r[0] * 90 * min(u, .8), RZ(r[1] * 120 * min(u, .8))))
            else: C.pg.draw(concio, m_, xf=X4((x, y, z)))
        if 0 < u < 2: FX.dust(C, T('muro'), (-.3, 1.0, -3.4), size=.55, n=22, spread=2.2, dur=2.0, seed=8, col='#8890a8', a=.55)
    sc.draw(muro)
    # ---------------------------------------------------------- the world puts things down
    cose = [box(1.7, .14, .14, (0, -.07, 0)), box(.30, .14, .16, (0, -.07, 0)), turned([(.0, -.06), (.09, -.055), (.14, .02), (.15, .055), (.13, .05), (.0, -.02)], (0, 0, 0), 24)]
    CM = [mat('wood', '#c89868', '#96704a', p=(.1, 0, .9, .004)), mat('stone', '#c87858', '#a05a40', '#e09870', p=(.3, .4, .02, .6, .3, 0, 0, 0)), mat('flat', '#f2ece0', '#c8c0b0', rim=.6)]
    OT = [1e9] * 3
    def cosa(C):
        if C.sc.stage is not vi: return
        for i in range(3):
            if not C.on(f'o{i}'): continue
            a, b = MANO(C, f'o{i}', 'R'), MANO(C, f'o{i}', 'L'); p = (a + b) / 2 + [0, .05 if i != 0 else .08, 0]; e = b - a; yw = float(np.degrees(np.arctan2(-e[2], e[0])))
            if C.t > OT[i] + 1.0: p = V([p[0], max(p[1], .10 if i < 2 else .08), p[2]])
            C.pg.draw(cose[i], CM[i], xf=X4(tuple(p), yw))
    sc.draw(cosa)
    def parla(k, who, az, dopo=.4, fov=30, kind='cu', **kw):
        a = sc.say(f'1005.{k}', gest=0, look=False); sc.cut(kind, who, t=a['t0'] - .08, az=az, fov=fov, **kw); sc.t = a['t1'] + dopo
    OGGI = ('maker', 'doom', 'reed')
    # ---------------------------------------------------------- the boy seen from behind
    sc.sfx('metallo_vibra', t=.4, gain=.25, seed=1)
    sc.cut('free', t=0, eye=(.35, 2.4, -3.3), at=(.0, 1.05, .4), eye2=(.25, 1.95, -2.5), fov=52, hide=('steve',)); sc.wait(3.4)
    sc.cut('free', t=sc.t, eye=(.75, 1.30, 1.25), at=(.05, 1.0, .25), eye2=(.55, 1.28, 1.15), fov=36, hide=('owen', 'steve')); sc.wait(1.8)
    sc.cut('free', t=sc.t, eye=(-.2, 1.1, 1.0), at=(-1.35, .25, -.75), eye2=(-.3, 1.0, .9), fov=44, hide=('owen', 'steve', 'james')); sc.wait(1.6)
    steve.mood('dolce', .7, t=sc.t); parla(1, 'steve', 328, dopo=.5, push=.05, hide=('james', 'owen'))
    ja.mood('stupore', .8, t=sc.t - .3); ja.blink(sc.t + .2, .2); parla(2, 'james', 12, dopo=.4, push=.06, hide=('owen', 'steve'))
    ja.mood('sforzo', .4, t=sc.t + .5)
    a = sc.say('1005.3', gest=0, look=False); sc.cut('free', t=a['t0'] - .08, eye=(2.3, 1.7, -2.6), at=(.0, 1.05, .1), eye2=(2.6, 1.65, -.9), at2=(.0, 1.0, .5), fov=46, hide=('owen',))
    t = a['t1'] - .2; steve.go((.95, -.75), (.95, .85), (.10, 1.02), t=t, speed=1.15, yaw=182, end='fermo'); sc.t = t + 3.2
    t = sc.t; steve.do('in_ginocchio', t=t); steve.look('james:head', t=t, head=1.0); ja.look('steve:head', t=t + .3, head=1.0); ja.mood('stupore', .5, t=t)
    sc.cut('free', t=t, eye=(2.2, 1.15, 1.6), at=(.0, .95, .5), eye2=(1.9, 1.15, 1.5), fov=42, hide=('owen',)); sc.wait(1.7)
    ja.mood('dubbio', .7, t=sc.t); parla(4, 'james', 20, dopo=.5, push=.05, hide=('steve', 'owen'))
    steve.mood('sorriso', .7, t=sc.t); parla(5, 'steve', 204, dopo=.4, push=.05, hide=('james', 'owen'))
    ja.mood('sorriso', .45, t=sc.t + .3); parla(6, 'james', 14, dopo=.7, push=.07, fov=28, hide=('steve', 'owen'))
    # ---------------------------------------------------------- he hums, to keep time
    t = sc.t; ja.mood('dolce', 1., t=t); sc.sfx('canticchia', t=t + .15, gain=1.0); sc.lines
    sc.cut('free', t=t, eye=(-.75, 1.05, 1.0), at=(.0, .99, .33), eye2=(-.55, 1.05, .9), fov=34, hide=('steve', 'owen')); sc.wait(2.3)
    sc.cut('cu', 'james', t=sc.t, az=340, fov=28, push=.06, hide=('steve', 'owen')); sc.wait(1.9)
    steve.mood('triste', .5, t=sc.t); sc.cut('cu', 'steve', t=sc.t, az=160, fov=30, push=.05, hide=('james', 'owen')); sc.wait(1.8)
    steve.mood('dolce', 1., t=sc.t); parla(7, 'steve', 200, dopo=.4, push=.06, hide=('james', 'owen'))
    ja.mood('sorriso', .7, t=sc.t); parla(8, 'james', 346, dopo=.9, push=.07, hide=('steve', 'owen'))
    # ---------------------------------------------------------- applause
    t = sc.t; M['applauso'] = t; mk.enter(t); mk.look('james:head', t=t, head=1.0); mk.mood('sorriso', .5, t=t)
    for S_, q in (('R', -1), ('L', 1)):
        fwd = V([np.sin(np.radians(62)), 0, np.cos(np.radians(62))]); lat = V([fwd[2], 0, -fwd[0]])
        mk.reach(S_, lambda tt, q=q, fwd=fwd, lat=lat, t=t: np.asarray([-2.5, 1.36, -1.3]) + fwd * .30 + lat * q * (.02 + .13 * np.abs(np.sin(np.pi * (np.asarray(tt, float) - t - .05))))[..., None] if np.ndim(tt) else np.asarray([-2.5, 1.36, -1.3]) + fwd * .30 + lat * q * (.02 + .13 * abs(np.sin(np.pi * (tt - t - .05)))), t=t, dur=4.9, fade=.3, point=tuple(fwd + [0, .6, 0]), palm=tuple(-lat * q))
    sc.sfx('applauso', t=t, gain=1.0); steve.look('maker:head', t=t + .6, head=1.0); steve.mood('duro', 1., t=t + .6); ow.look('maker:head', t=t + .5, head=1.0); ow.mood('serio', .8, t=t + .5); ja.mood('paura', .7, t=t + .6); ja.look((-2.5, 1.6, -1.3), t=t + .8, head=.6)
    sc.cut('free', t=t, eye=(-1.0, 1.55, .9), at=(-2.45, 1.4, -1.25), eye2=(-1.2, 1.55, .6), fov=40, hide=('steve', 'james', 'ines')); sc.wait(2.6)
    parla(9, 'maker', 68, dopo=.5, push=.07, fov=34, kind='mcu', hide=('james',))
    ow.mood('duro', .6, t=sc.t); parla(10, 'owen', 286, dopo=.3, push=.05, hide=('james', 'steve'))
    mk.look('owen:head', t=sc.t, head=1.0); parla(11, 'maker', 56, dopo=.3, push=.09, fov=28, hide=('james',))
    # ---------------------------------------------------------- the arm
    t = sc.t; M['trafitto'] = t + .1; mk.release(t=t, fade=.2); mk.reach('R', (-1.75, 1.40, -1.08), t=t, dur=600, fade=.15, point=(1, 0, .4), palm=(0, -1, 0))
    sc.sfx('fruscio', t=t + .05, gain=1.0, seed=3); sc.sfx('tonfo', t=t + .34, gain=.7, seed=2); ja.mood('paura', 1., t=t + .4); ja.look('owen:head', t=t + .4, head=1.0); steve.look('owen:head', t=t + .3, head=1.0)
    sc.cut('free', t=t, eye=(.35, 2.1, 3.1), at=(-.35, 1.1, -.4), eye2=(.3, 2.0, 2.8), fov=52); sc.wait(1.5)
    ow.look((.5, .2, .2), t=sc.t, head=.9); ow.mood('stupore', .8, t=sc.t)
    sc.cut('cu', 'owen', t=sc.t, az=300, fov=32, push=.06, hide=('james', 'steve')); sc.wait(1.4); ow.mood('sorriso', 1., t=sc.t); sc.wait(1.6)
    # all over the world, a man in overalls puts down what he is holding
    for i, az_ in enumerate((0, 1, 2)):
        sc.su(vi); t = sc.t
        for r in (ja, ow, ines, steve, mk): r.leave(t)
        r = o[i]; r.enter(t); x, z = (0.0, 4.0 * i); r.at(x, z, 25, t=t); r.look((x + .2, .1, z + .5), t=t, head=.9); r.mood('calmo', 1., t=t)
        f_ = V([np.sin(np.radians(25)), 0, np.cos(np.radians(25))]); l_ = V([f_[2], 0, -f_[0]]); wid = (.27, .12, .11)[i]; OT[i] = t + .25
        for S_, q in (('R', -1), ('L', 1)): r.reach(S_, lambda tt, q=q, t=t, x=x, z=z, f_=f_, l_=l_, wid=wid: (V([x, 0, z]) + f_ * .36 + l_ * q * wid + np.stack(np.broadcast_arrays(0, 1.12 - .60 * st_((np.asarray(tt, float) - t - .25) / 1.0), 0), -1)), t=t, dur=600, fade=.01, point=tuple(f_), palm=tuple(-l_ * q) if i == 2 else (0, 1, 0))
        r.lean(x=34, t=t + .25, fade=1.0, drop=.22)
        sc.sfx('corpo', t=t + 1.3, gain=.4, seed=i)
        sc.cut('free', t=t, eye=(x + 2.0, 1.25, z + 2.4), at=(x + .15, .75, z + .2), eye2=(x + 1.8, 1.2, z + 2.2), fov=42); sc.wait(1.7)
        r.leave(sc.t)
    # ---------------------------------------------------------- "there. Nobody has been hurt"
    sc.su(st); t = sc.t
    for r in (ja, ow, ines, steve, mk): r.enter(t)
    ow.release(t=t - .1, fade=.01); ow.at(1.02, .12, 278, t=t, do='in_ginocchio'); ow.look((0, 1.0, .3), t=t, head=.9); ow.mood('sorriso', .8, t=t)
    for S_, q in (('R', -1), ('L', 1)): ow.reach(S_, lambda tt, q=q, t=t: np.stack(np.broadcast_arrays(.62 + 0 * np.asarray(tt, float), .80 - .42 * st_((np.asarray(tt, float) - t - .6) / 3.0), .12 - .17 * q), -1), t=t, dur=600, fade=.01, point=(-1, -.1, 0), palm=(0, 1, 0))
    ow.lean(x=18, t=t + 1.0, fade=3.0, drop=.08); steve.look('owen:head', t=t, head=1.0); steve.mood('triste', 1., t=t); ja.look('owen:head', t=t, head=1.0); ja.mood('triste', 1., t=t)
    a = sc.say('1005.12', gest=0, look=False); sc.cut('free', t=t, eye=(-.45, 1.2, .9), at=(.95, .90, .1), eye2=(-.30, 1.1, .75), at2=(.92, .72, .1), fov=40, hide=('james', 'steve'))
    ow.blink(a['t1'] + .5, 900); sc.t = a['t1'] + 1.3
    # the Maker is already on the Thread
    t = sc.t; M['filo'] = t; M['braccia'] = t + 1.1; mk.at(-.02, -.36, 0, t=t); mk.look((0, 1.0, .5), t=t, head=1.0); mk.mood('sorriso', .8, t=t); mk.lean(x=20, t=t, fade=.3)
    mk.release(t=t, fade=.01)
    for S_, q in (('R', -1), ('L', 1)): mk.reach(S_, tuple(HJ[S_] + V([q * .02, .05, -.02])), t=t + .1, dur=600, fade=.35, point=(-q * .3, -.3, 1), palm=(0, -1, 0))
    ja.mood('sforzo', 1., t=t + .6); ja.look((0, 2.2, -.6), t=t + .7, head=.7); sc.sfx('metallo_vibra', t=t + .6, gain=.9, seed=4); sc.sfx('metallo_vibra', t=t + 1.5, gain=.7, seed=7)
    steve.do('fermo', t=t + .5); steve.look('james:head', t=t + .5, head=1.0); steve.mood('paura', 1., t=t + .5); steve.turn(184, t=t + .5, fade=.3)
    for S_, q in (('R', -1), ('L', 1)): steve.reach(S_, ('james:head', (q * .12, -.25, .12)), t=t + 1.0, dur=600, fade=.5, point=(0, 0, -1), palm=(-q, 0, 0))
    steve.lean(x=14, t=t + 1.1, fade=.5)
    sc.cut('free', t=t, eye=(.65, 1.25, 1.75), at=(-.02, 1.08, .15), eye2=(.5, 1.2, 1.6), fov=38, hide=('steve', 'owen')); sc.wait(2.0)
    sc.cut('free', t=sc.t, eye=(2.5, 1.5, 1.4), at=(.0, 1.05, .3), eye2=(2.3, 1.45, 1.3), fov=46, hide=('owen',)); sc.wait(1.7)
    # ---------------------------------------------------------- no more wall
    t = sc.t; M['muro'] = t + .15; doom.enter(t); doom.look('maker:head', t=t, head=1.0); doom.mood('duro', 1., t=t); reed.enter(t); reed.look('doom:head', t=t, head=1.0); reed.mood('stupore', 1., t=t)
    doom.go((-.3, -2.2), (-.15, -1.05), t=t + .45, speed=3.0, gait='corsetta', yaw=4, end='fermo'); sc.sfx('boato', t=t + .15, gain=1.0, seed=5); sc.sfx('granito', t=t + .2, gain=.5, seed=2)
    mk.look((-.3, 1.5, -3.3), t=t + .3, head=1.0); mk.mood('stupore', 1., t=t + .3); steve.look('doom:head', t=t + .5, head=1.0); ja.look((-.3, 1.4, -3.3), t=t + .5, head=.6)
    sc.cut('free', t=t, eye=(1.3, 1.35, 1.9), at=(-.3, 1.3, -2.4), eye2=(1.2, 1.3, 1.7), fov=50, hide=('owen', 'steve', 'james')); sc.wait(1.35)
    a = sc.say('1005.13', gest=0, look=False); sc.cut('cu', 'doom', t=a['t0'] - .08, az=8, fov=30, push=.10, hide=('maker', 'james', 'steve', 'owen')); sc.t = a['t1'] + .2
    # only the hands
    t = sc.t; mk.release(t=t, fade=.2); mk.lean(x=0, t=t, fade=.3); M['braccia'] = 1e9; steve.release(t=t + .1, fade=.4)
    mk.go((-.75, -.95), t=t + .1, speed=2.2, back=True, yaw=96, end='fermo'); doom.go((-.14, -.92), t=t, speed=1.8, yaw=276, end='fermo'); mk.look('doom:head', t=t, head=1.0); mk.mood('paura', .8, t=t)
    doom.reach('L', ('maker:chest', (.04, .08, .08)), t=t + .3, dur=2.3, fade=.2, point=(-1, .1, 0), palm=(0, 0, -1))
    B = [t + .75, t + 1.45, t + 2.1]
    def pugno(tt, B=B):
        tt = np.asarray(tt, float); near = sum(np.clip(1 - np.abs(tt - b) / .30, 0, 1) ** 2 for b in B)
        return np.stack(np.broadcast_arrays(-.18 - .50 * near, 1.48 + .12 * near, -.62 - .30 * near), -1)
    doom.reach('R', pugno, t=t + .45, dur=2.1, fade=.2, point=(-1, 0, -.2), palm=(0, -1, 0)); doom.hands(None, 'presa', t=t)
    for i, b in enumerate(B): sc.sfx('colpo_corpo', t=b, gain=.95, seed=i + 1); mk.lean(x=-10 - 7 * i, t=b - .02, fade=.12)
    sc.cut('free', t=t, eye=(-.35, .75, 1.35), at=(-.45, 1.3, -.9), eye2=(-.4, .8, 1.15), fov=46, hide=('owen', 'steve', 'james', 'ines')); sc.wait(1.05)
    sc.cut('cu', 'doom', t=sc.t, az=318, fov=34, push=.05, hide=('maker', 'james', 'steve', 'owen')); sc.wait(.75)
    reed.mood('paura', .9, t=sc.t); sc.cut('cu', 'reed', t=sc.t, az=26, fov=30, push=.07); sc.wait(1.0)
    t = sc.t; mk.lean(x=0, t=t, fade=.2); mk.do('cade', t=t - .15); sc.sfx('tonfo', t=t + .6, gain=.9, seed=4)
    sc.cut('free', t=t, eye=(1.0, 2.4, 1.3), at=(-.7, .5, -1.1), eye2=(.9, 2.3, 1.1), fov=46, hide=('owen', 'steve', 'james')); sc.wait(1.6)
    # ---------------------------------------------------------- "Victor."
    reed.go((-1.0, -2.6), t=sc.t - .4, speed=.8, yaw=25, end='fermo'); reed.mood('triste', .9, t=sc.t); parla(14, 'reed', 30, dopo=.5, push=.06, hide=('maker',))
    t = sc.t; M['victor'] = t; doom.release(t=t - .2, fade=.5); doom.turn(350, t=t, fade=.8); doom.mood('stupore', .6, t=t)
    f_ = V([np.sin(np.radians(350)), 0, np.cos(np.radians(350))]); l_ = V([f_[2], 0, -f_[0]])
    for S_, q in (('R', -1), ('L', 1)): doom.reach(S_, tuple(V([-.14, 1.22, -.92]) + f_ * .32 + l_ * q * .12), t=t + .4, dur=600, fade=.8, point=tuple(f_ + [0, .5, 0]), palm=(0, 1, 0))
    doom.look('doom:handR', t=t + .6, head=.9); doom.lean(x=6, t=t + .6, fade=.8)
    sc.cut('free', t=t, eye=(.35, 1.75, .45), at=(-.16, 1.28, -.72), eye2=(.25, 1.68, .25), fov=34, hide=('owen', 'steve', 'james', 'reed', 'maker')); sc.wait(3.2)
    # "my hands are getting tired"
    t = sc.t; M['fine'] = t; steve.at(.10, .98, 182, t=t, do='in_ginocchio'); steve.look('james:head', t=t, head=1.0); steve.mood('triste', 1., t=t); steve.lean(x=0, t=t, fade=.01); ja.look('steve:head', t=t, head=1.0); ja.mood('triste', 1., t=t)
    parla(15, 'james', 10, dopo=1.0, push=.10, fov=30, hide=('steve', 'owen', 'maker', 'doom', 'reed'))
    t = sc.t
    for S_, q in (('R', -1), ('L', 1)): ja.reach(S_, lambda tt, p=HJ[S_], q=q, t=t: p + np.stack(np.broadcast_arrays(0, -.035 * st_((np.asarray(tt, float) - t) / 1.6) + .012 * np.sin(np.asarray(tt, float) * 23 + q), 0), -1), t=t, dur=600, fade=.2, point=(-q * .25, .05, 1), palm=(0, 1, 0))
    sc.sfx('metallo_vibra', t=t + .3, gain=.45, seed=9); sc.sfx('cuore', t=t + .4, gain=.6); sc.sfx('cuore', t=t + 1.5, gain=.5)
    sc.cut('free', t=t, eye=(.05, 1.55, 1.75), at=(.0, 1.12, .2), eye2=(.03, 1.45, 1.50), fov=40, hide=('steve', 'owen', 'maker', 'doom', 'reed')); sc.wait(3.0)
    return R.fine(.4, 1.5)
