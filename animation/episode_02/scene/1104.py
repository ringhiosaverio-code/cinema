"""1104 — le mani. Troppo per uno; un martello che non si era mai mosso; cinque stanze con un filo a mezz'aria; e l'ultima nota va su"""
from ink.regista import *; from ink.ep2i import *; from ink.ep2b import Villette, Cucina; from ink.ep2c import TavolaCalda; from ink.ep2g import Molo
from ink.saga import extrude8

def scene():
    st = Telaio(); sb = Sabbia(); vl = Villette(); cu = Cucina(); mo = Molo(); ta = TavolaCalda()
    notte = dict(zenith='#05061a', horizon='#2c2248', ground='#0c0a14', clouds=0., clight='#000000', cshade='#000000'); vl.cielo = notte; vl.fill = .46
    vl.sty = dict(vl.sty, shade=(.24, .22, .42), mid=(.56, .52, .68), light=(1.06, .94, .82), rim='#cfe0ff', fog='#181430', fog0=30, fog1=260); vl.colsole = (.60, .66, .98)
    R = Regia(1104, st, 'grotta', ['vento .04'], 'le_mani', dentro=.6, side=1, far=3.0); sc, M = R.sc, R.M; sc.saldo = 1; D = dict; R.fov_ = dict(cu=30, mcu=38, ms=46); V = np.array
    T = lambda k: M.get(k, 1e9)
    for k in ('passa', 'martello', 'avvolge', 'case', 'mani', 'sonno', 'vuoto', 'grembiule', 'spegne', 'volo', 'arriva'): M[k] = 1e9
    MANO = lambda C, n, S='R': np.asarray(C.hand(n, S), float)[:3, 3]
    ja, peg, steve = R.cast('james 0 -.1 0 fermo +no; peggy -1.12 .12 90 fermo +no; steve 1.12 .22 270 fermo +no')
    HJ = {'R': V([-.24, 1.00, .26]), 'L': V([.24, 1.00, .26])}
    for S_, q in (('R', -1), ('L', 1)): ja.reach(S_, tuple(HJ[S_]), t=0, dur=900, fade=.01, point=(-q * .25, .05, 1), palm=(0, 1, 0))
    ja.mood('sforzo', .5, t=-1); ja.look((0, .9, 1.6), t=-1, head=.5); peg.look('james:head', t=-1, head=1.0); steve.look('james:head', t=-1, head=1.0); peg.mood('triste', .6, t=-1); steve.mood('serio', .9, t=-1)
    # ---------------------------------------------------------- the threads
    g = np.random.default_rng(17); VIE = []
    def filo(a, p, b):
        u = np.linspace(0, 1, 5)[:, None]; A_ = a + (p - a) * u - np.c_[0 * u, .22 * np.sin(np.pi * u), 0 * u]; B_ = p + (b - p) * u - np.c_[0 * u, .22 * np.sin(np.pi * u), 0 * u]
        P_ = np.vstack([A_[:-1], B_]); VIE.append(np.vstack([P_[i] + (P_[i + 1] - P_[i]) * np.linspace(0, 1, 24)[:, None] for i in range(len(P_) - 1)])); return rope(list(P_), .0011, 3)
    def mazzo(p, q, n, off):
        out = []; i0 = len(VIE)
        for i in range(n): out.append(filo(V([q * g.uniform(3.5, 13), g.uniform(2.2, 9), g.uniform(-9, 9)]), p + g.normal(0, off, 3), V([q * g.uniform(1.6, 9), g.uniform(-.1, .3), g.uniform(-9, 9)])))
        return out, np.stack(VIE[i0:])
    FIL = [mazzo(HJ['R'], -1, 70, .030), mazzo(HJ['L'], 1, 70, .030)]
    lontani = join([rope([(g.uniform(-16, 16), 10, z0), (g.uniform(-16, 16), g.uniform(1, 4), z0 + g.uniform(-2, 2)), (g.uniform(-16, 16), 0, z0 + g.uniform(-3, 3))], .006, 3) for z0 in g.uniform(-16, -6, 130)])
    BIANCO = mat('light', '#c4d4f8', glow=.06, line=0); FIOCO = mat('light', '#5c6c98', glow=.02, line=0); ORO = mat('light', '#ffe890', glow=.65, line=0)
    def capi(C): # where the bundle and the one Thread are held, now
        k = float(st_((C.t - T('passa')) / 1.3))
        a = [HJ['R'] + [0, 0, 0], HJ['L'] + [0, 0, 0]]
        if k > 0 and C.on('steve'): a = [a[0] + (MANO(C, 'steve', 'L') + [0, .02, 0] - a[0]) * k, a[1] + (MANO(C, 'steve', 'R') + [0, .02, 0] - a[1]) * k]
        return a
    def fili(C):
        if C.sc.stage is not st: return
        C.pg.draw(lontani, FIOCO); eye = np.asarray(C.pg.eye, float); P_ = capi(C)
        for i, (mm, vie) in enumerate(FIL):
            off = P_[i] - HJ['RL'[i]]; vicini = np.linalg.norm(vie + off - eye, axis=2).min(1) < .75
            for m, via_no in zip(mm, vicini):
                if not via_no: C.pg.draw(m, BIANCO, xf=X4(tuple(off)))
            FX.cards(C, P_[i][None], .16, .16, FX.GLOW('#ffffff', '#88b0ff', .14, .8))
        q = np.random.default_rng(2); Q = np.c_[q.uniform(-9, 9, 90), q.uniform(.2, 8, 90), q.uniform(-12, 4, 90)]; FX.cards(C, Q, .05, .05, FX.GLOW('#ffffff', '#a8c8ff', .8, .5), seed=np.arange(90))
        # the light that runs from his fingers
        if C.t < T('passa') + .6:
            rg = np.random.default_rng(6); u = np.mod(rg.random(14) + C.tt * .9, 1.); base = np.array([HJ['R' if i % 2 else 'L'] + [rg.uniform(-.05, .05), -.02, rg.uniform(.02, .12)] for i in range(14)])
            FX.cards(C, base - np.c_[0 * u, .75 * u ** 2, 0 * u], .016, .045, FX.GLOW('#ffffff', '#ffd860', .85, .5), seed=np.arange(14))
    sc.draw(fili)
    def il_filo(C): # the one Thread: between the hands that hold it, whoever they are by now
        if C.sc.stage is not st: return
        k = float(st_((C.t - T('passa')) / 1.3)); a, b = capi(C)
        if T('passa') + 2.6 < C.t and C.on('peggy') and C.on('steve'): a = a; b = MANO(C, 'peggy', 'R') + [0, .02, 0]; a = MANO(C, 'steve', 'L') + [0, .02, 0]
        u = np.linspace(0, 1, 9)[:, None]; P_ = a + (b - a) * u - np.c_[0 * u, .09 * np.sin(np.pi * u), 0 * u]
        C.pg.draw(rope(list(P_), .0045, 5), ORO)
    sc.draw(il_filo)
    # ---------------------------------------------------------- the hammer
    MART = join([move(extrude8(.125, .078, .072), (0, .36, 0)), cyl(.026, .34, (0, -.02, 0), 14, g=1), cyl(.031, .03, (0, -.04, 0), 14, g=1)])
    FERRO = mat('metal', '#8a94a8', '#f4f9ff', '#c4d0e4', '#39435c', p=(.25, .85, .3, 0, 0), rim=1.2); CUOIO = mat('flat', '#6a4630', '#46301e', rim=.3)
    FERMO = V([.55, .92, .46])
    def martello(C):
        if C.sc.stage is sb:
            u = max(0., C.t - T('martello')); trema = .012 * np.sin(C.tt * 46) * float(st_(u / .8)) * (u < 2.0); su = float(st_((u - 1.9) / .7)); y = .08 + 1.9 * su + 26 * max(0, u - 2.7) ** 2
            C.pg.draw(MART, [FERRO, CUOIO], xf=X4((trema, y, 0), 25, RZ(82 * (1 - su))))
            if u > 1.9: FX.dust(C, T('martello') + 1.9, (0, .1, 0), size=.55, n=16, spread=1.6, dur=1.6, seed=9, col='#c8b08c', a=.85)
        elif C.sc.stage is st and C.t > T('volo'):
            u = float(np.clip((C.t - T('volo')) / (T('arriva') - T('volo')), 0, 1)); e = 1 - (1 - u) ** 3; a = V([-7.0, 4.6, 7.0]); p = a + (FERMO - a) * e + [0, 1.2 * np.sin(np.pi * e) * (1 - e), 0]
            p = p + [0, .22 * float(st_((C.t - T('mani') - 8.) / 2.0)), 0]; C.pg.draw(MART, [FERRO, CUOIO], xf=X4(tuple(p), 30, RZ(70 * (1 - e))))
            if u < 1: FX.cards(C, np.array([p + (a - p) * .03 * i + [0, .2, 0] for i in range(1, 9)]), .22, .22, FX.GLOW('#ffffff', '#88b0ff', .4, .6))
            else: FX.cards(C, (p + [0, .34, 0])[None], .7, .7, FX.GLOW('#ffffff', '#88b0ff', .22, .7))
            k = float(np.clip((C.t - T('avvolge')) / 2.0, 0, 1))
            if k > 0:
                a_ = np.linspace(0, 6 * np.pi * k, max(4, int(90 * k))); H = np.stack([p[0] + .033 * np.cos(a_), p[1] + .04 + .22 * a_ / (6 * np.pi), p[2] + .033 * np.sin(a_)], 1)
                C.pg.draw(rope([tuple(MANO(C, 'steve', 'L') + [0, .02, 0])] + [tuple(h) for h in H], .0045, 5), ORO)
    sc.draw(martello)
    def dice(k, who, az, dopo=.35, fov=30, kind='cu', **kw):
        a = sc.say(f'1104.{k}', gest=0, look=False); sc.cut(kind, who, t=a['t0'] - .08, az=az, fov=fov, **kw); sc.t = a['t1'] + dopo; return a
    # ---------------------------------------------------------- 1. from behind
    sc.sfx('ronzio', t=.1, gain=.3, d=3.)
    sc.cut('free', t=0, eye=(.35, 1.75, -2.5), at=(0, 1.02, .2), eye2=(.3, 1.68, -2.0), fov=46); sc.wait(2.8)
    sc.cut('free', t=sc.t, eye=(-.55, 1.35, 1.15), at=(.0, 1.0, .26), eye2=(-.48, 1.32, 1.0), fov=34); sc.sfx('cuore', t=sc.t + .3, gain=.5); sc.wait(1.6)
    ja.look('steve:head', t=sc.t, head=.9); ja.mood('paura', .8, t=sc.t); dice(1, 'james', 24, push=.07, hide=('steve',))
    peg.look('james:head', t=sc.t, head=1.0); peg.mood('dolce', .9, t=sc.t); ja.look('peggy:head', t=sc.t + .4, head=.9); steve.look('james:head', t=sc.t, head=1.0)
    dice(2, 'peggy', 62, push=.06, hide=('james',)); ja.look('steve:head', t=sc.t, head=1.0); ja.mood('stupore', .5, t=sc.t)
    steve.mood('dolce', .9, t=sc.t); dice(3, 'steve', 300, dopo=.4, push=.08, hide=('james',))
    # he lets go
    t = sc.t; M['passa'] = t + .5; ja.hands('open', 'open', t=t + .35) if False else None; ja.release(t=t + .9, fade=1.0); ja.mood('stanco', .9, t=t + .9); ja.go((-.06, -.62), t=t + 1.0, speed=.45, back=True, yaw=0, end='fermo')
    for S_, q in (('R', -1), ('L', 1)): steve.reach(S_, (.56, 1.02, .22 + q * .17), t=t, dur=900, fade=.7, point=(-1, .1, q * .15), palm=(0, 1, 0))
    steve.go((.92, .22), t=t, speed=.6, yaw=270, end='in_ginocchio'); steve.do('in_ginocchio', t=t + 1.7, fade=.45); steve.mood('sforzo', 1., t=t + 1.2); steve.look((.3, .9, .3), t=t + 1.4, head=.9)
    sc.sfx('corpo', t=t + 1.9, gain=.7); sc.sfx('boato', t=t + 1.7, gain=.4, seed=4)
    sc.cut('free', t=t, eye=(.1, 1.5, 2.9), at=(.15, .95, .1), eye2=(.1, 1.4, 2.5), fov=46); sc.wait(3.0)
    t = sc.t; peg.go((-.28, .30), t=t, speed=.9, yaw=90, end='accovacciato'); peg.reach('R', (.05, .90, .30), t=t + .5, dur=900, fade=.5, point=(1, 0, 0), palm=(0, 1, 0)); peg.mood('sforzo', .9, t=t + .9); peg.look('steve:head', t=t + .6, head=1.0); steve.mood('dubbio', .9, t=t + 1.2)
    sc.cut('free', t=t, eye=(.25, 1.45, 2.4), at=(.25, .85, .2), eye2=(.2, 1.35, 2.1), fov=44); sc.sfx('corpo', t=t + 1.6, gain=.55, seed=2); sc.wait(2.4)
    # ---------------------------------------------------------- the hammer, in the sand
    sc.su(sb); t = sc.t
    for r in (ja, peg, steve): r.leave(t)
    M['martello'] = t + .5; sc.sfx('vento_alto', t=t, gain=.35, d=4.); sc.sfx('metallo_vibra', t=t + .8, gain=.6); sc.sfx('mano_pietra', t=t + 2.3, gain=.6); sc.sfx('mazza_fende', t=t + 3.3, gain=.9)
    sc.cut('free', t=t, eye=(.9, .55, 1.6), at=(0, .25, 0), eye2=(.75, .5, 1.35), fov=40); sc.wait(2.1)
    sc.cut('free', t=sc.t, eye=(2.6, .7, 4.6), at=(0, 1.6, 0), eye2=(2.6, .7, 4.6), at2=(0, 4.5, 0), fov=52); sc.wait(1.9)
    sc.su(st); t = sc.t
    for r in (ja, peg, steve): r.enter(t)
    M['volo'] = t + .2; M['arriva'] = t + 2.0; sc.sfx('mazza_fende', t=t + .5, gain=.8, seed=2); sc.sfx('metallo_vibra', t=t + 2.0, gain=.7, seed=2)
    steve.look(lambda tt: FERMO + [0, .3, 0], t=t + 1.2, head=1.0); steve.mood('stupore', .8, t=t + 1.6); ja.look((.55, 1.2, .46), t=t + 1.4, head=.9); peg.look((.55, 1.2, .46), t=t + 1.4, head=.9)
    sc.cut('free', t=t, eye=(-.9, 1.9, -2.6), at=(.4, 1.3, 1.6), eye2=(-.75, 1.8, -2.4), fov=50); sc.wait(2.2)
    t = sc.t; M['avvolge'] = t + .4; steve.mood('sforzo', .7, t=t); steve.look((.55, 1.05, .46), t=t, head=1.0)
    steve.reach('R', lambda tt, t=t: np.stack(np.broadcast_arrays(.58 + .085 * np.cos((np.asarray(tt, float) - t - .4) * 9.4), 1.03 + .02 * (np.asarray(tt, float) - t), .46 + .085 * np.sin((np.asarray(tt, float) - t - .4) * 9.4)), -1), t=t, dur=2.6, fade=.3, point=(-1, 0, 0), palm=(0, 0, 1))
    [sc.sfx('fruscio', t=t + .5 + .66 * i, gain=.6, seed=i) for i in range(3)]
    sc.cut('free', t=t, eye=(.05, 1.45, 1.75), at=(.58, 1.08, .42), eye2=(.1, 1.4, 1.55), fov=36); sc.wait(2.8)
    # ---------------------------------------------------------- five rooms
    M['case'] = sc.t
    he, ca_, ze = R.cast('heike 7.45 -5.55 270 fermo +no; carl 7.45 -6.45 270 fermo +no; zemo 5.95 -6.0 90 fermo +no')
    may, pk = R.cast('may -.92 -.95 55 fermo +no; parker.casa .98 0 270 seduto +no @-.04 =pk')
    ra, sh = R.cast('ramonda -.46 1.0 90 fermo +no; shuri .46 1.0 270 fermo +no')
    na, ye = R.cast('natasha -.4 -.62 168 seduto +no @.385 =na; yelena .6 -.62 200 seduto +no @.395 =ye')
    wa = R.cast('wanda -7.52 -8.80 66 fermo +no @.26')
    he.__dict__; tutti = (he, ca_, ze, may, pk, ra, sh, na, ye, wa)
    for r in tutti: r.leave(0)
    def stanza(set_, chi, t):
        sc.su(set_)
        for r in (ja, peg, steve) + tutti:
            if r not in chi: r.leave(t)
        for r in chi: r.enter(t)
    # the door with the shoes on
    t = sc.t; stanza(vl, (he, ca_, ze), t)
    ze.look('carl:head', t=t, head=1.0); ca_.look('zemo:head', t=t, head=1.0); he.look('zemo:head', t=t, head=.8); ze.mood('triste', .7, t=t); ca_.mood('dolce', .8, t=t); he.mood('dolce', .7, t=t)
    sc.draw(lambda C: C.sc.stage is vl and abs(C.eye[2] + 6) < 6 and (C.pg.light(lamp(V([6.7, 2.0, -7.0]), V([1.0, .76, .46]) * 1.1, 4.), None), FX.cards(C, V([[7.9, 1.55, -4.6], [7.9, 1.55, -7.4]]), .9, 1.1, FX.GLOW('#ffe8b0', '#ffa838', .5, .7))))
    sc.cut('free', t=t, eye=(3.1, 1.75, -8.4), at=(6.9, 1.25, -5.9), eye2=(3.4, 1.7, -8.1), fov=44); sc.wait(1.2)
    dice(4, 'zemo', 62, dopo=.2, hide=('heike',)); dice(5, 'carl', 298, dopo=.3, push=.05); ze.mood('sorriso', .5, t=sc.t); dice(6, 'zemo', 66, dopo=.6, hide=('heike',))
    # the apron
    t = sc.t; stanza(cu, (may, pk), t); may.look('parker:head', t=t, head=1.0); pk.look('may:head', t=t, head=1.0); may.mood('sorriso', .6, t=t); pk.mood('dolce', .7, t=t)
    GANCIO = V([-1.62, 1.55, -1.60]); PANNO = join([box(.34, .46, .012, (0, -.46, 0)), box(.20, .14, .014, (0, -.02, 0), g=1), rope([(-.17, -.02, 0), (0, .10, 0), (.17, -.02, 0)], .008, 5, g=1)])
    def grembiule(C):
        if C.sc.stage is not cu: return
        C.pg.draw(once('gancio', lambda: cyl(.014, .05, (0, -.02, 0), 8)), mat('metal', '#5c6474', '#d0dae4', '#8c98a8', '#1b1f2a', p=(.3, .8, .3, 0, 0)), xf=X4(tuple(GANCIO + [0, .10, -.03])))
        k = float(st_((C.t - T('grembiule')) / .9)); f = V([np.sin(np.radians(may.yaw)), 0, np.cos(np.radians(may.yaw))])
        q0 = np.asarray(C.ev['may']['X'][C.i][I['hips']], float) + f * .14 + [0, .12, 0] if C.on('may') else GANCIO
        p = q0 + (GANCIO - q0) * k + [0, .25 * np.sin(np.pi * k), 0]; C.pg.draw(PANNO, [mat('flat', '#d8584a', '#9a3a34', two=1, rim=.3), mat('flat', '#f4ecd8', '#cabf9e', two=1, rim=.3)], xf=X4(tuple(p), may.yaw * (1 - k)))
    sc.draw(grembiule)
    M['grembiule'] = t + .5; may.reach('R', (-1.55, 1.52, -1.50), t=t + .5, dur=1.0, fade=.35); sc.sfx('fruscio', t=t + .55, gain=.7, seed=5)
    sc.cut('free', t=t, eye=(.7, 1.6, 1.5), at=(-.75, 1.15, -.9), eye2=(.55, 1.58, 1.3), fov=46); sc.wait(1.6)
    dice(7, 'may', 36, dopo=.25, push=.04); dice(8, 'pk', 312, dopo=.6, push=.05)
    # the pier
    t = sc.t; stanza(mo, (ra, sh), t); ra.look('shuri:head', t=t, head=1.0); sh.look('ramonda:head', t=t, head=1.0); ra.mood('dolce', .9, t=t); sh.mood('triste', .5, t=t)
    sc.sfx('mari', t=t, gain=.3, d=5.)
    sc.cut('free', t=t, eye=(.5, 1.65, -2.4), at=(0, 1.35, 1.0), eye2=(.3, 1.6, -2.0), fov=40); sc.wait(1.0)
    dice(9, 'ramonda', 122, dopo=.25, hide=('shuri',)); sh.mood('sorriso', .7, t=sc.t + .6); dice(10, 'shuri', 238, dopo=.6, push=.06, hide=('ramonda',))
    # half a diner
    t = sc.t; stanza(ta, (na, ye), t); na.look('ye:head', t=t, head=1.0); ye.look('na:head', t=t, head=1.0); na.mood('dolce', .7, t=t); ye.mood('mezzo', .8, t=t)
    UOVA = join([turned([(.0, .006), (.075, .006), (.12, .02), (.122, .022), (.07, .012), (0, .012)], (0, 0, 0), 20)]); TUORLI = join([turned([(.0, .030), (.018, .024), (.022, .012), (0, .012)], (a, 0, b), 12) for a, b in ((-.035, .02), (.04, -.02))])
    def piatti(C):
        if C.sc.stage is not ta: return
        for x, pieno in ((-.34, False), (.52, True)):
            C.pg.draw(UOVA, mat('flat', '#f8f4ec', '#c8c0b4', rim=.3), xf=X4((x, .775, -1.02)))
            if pieno: C.pg.draw(TUORLI, mat('flat', '#ffb830', '#d07818', gloss=.4), xf=X4((x, .777, -1.02)))
    sc.draw(piatti)
    sc.cut('free', t=t, eye=(.45, 2.15, -3.5), at=(.1, 1.0, -.7), eye2=(.3, 1.98, -3.05), fov=44); sc.wait(1.1)
    dice(11, 'ye', 226, dopo=.3, push=.04); na.mood('sorriso', .5, t=sc.t); dice(12, 'na', 136, dopo=.7, push=.06)
    # the porch light
    t = sc.t; stanza(vl, (wa,), t); wa.mood('triste', .6, t=t); wa.look((-3.5, 1.4, -7.0), t=t, head=.9)
    LUCE = V([-7.15, 2.30, -9.35])
    def portico(C):
        if C.sc.stage is not vl or abs(C.eye[2] + 8) > 7: return
        if C.t < T('spegne'): C.pg.light(lamp(LUCE + [.4, -.2, .3], V([1.0, .78, .44]) * .55, 4.), None); FX.cards(C, LUCE[None], 1.1, 1.1, FX.GLOW('#fff4cc', '#ffb040', .8, .6))
        for (x, z, yw, c) in ((-5.5, -7.9, 40, '#d8443a'), (-5.6, -9.0, -35, '#3a78c8')):
            X = X4((x, .10, z), yw, RZ(86)); C.pg.draw(vl.bici, [mat('flat', c, '#5a2430', rim=0), mat('flat', '#2a2430', rim=0)], xf=X); [C.pg.draw(vl.ruota, mat('flat', '#2c2c34', '#17171c', rim=0), xf=X @ X4((0, .275, zz))) for zz in (.42, -.42)]
    sc.draw(portico)
    wa.reach('R', (-7.92, 1.45, -8.62), t=t + 1.4, dur=1.1, fade=.45)
    sc.cut('free', t=t, eye=(-3.6, 1.7, -5.4), at=(-7.1, 1.0, -8.2), eye2=(-3.9, 1.65, -5.7), fov=46); sc.wait(1.3)
    a = sc.say('1104.13', gest=0, look=False); M['spegne'] = a['t1'] + .35; sc.cut('cu', 'wanda', t=a['t0'] - .08, az=70, fov=30, push=.05); sc.t = a['t1'] + .1
    t = sc.t; sc.sfx('clic', t=M['spegne'], gain=.9); sc.cut('free', t=t, eye=(-3.9, 1.65, -5.7), at=(-7.1, 1.2, -8.4), fov=46); sc.wait(1.1)
    # ---------------------------------------------------------- in every one of those rooms, a thread
    t = sc.t; M['mani'] = t; ARIA = mat('light', '#f4f8ff', glow=.75, line=0)
    def aria(set_, c, asse, t0, t1):
        a = V(c) - V(asse); b = V(c) + V(asse)
        def draw(C):
            if C.sc.stage is not set_ or not t0 <= C.t < t1: return
            u = np.linspace(0, 1, 15)[:, None]; P_ = a + (b - a) * u - np.c_[0 * u, .035 * np.sin(np.pi * u) + .006 * np.sin(C.tt * 6 + u * 14), 0 * u]
            C.pg.draw(rope(list(P_), .0055, 5), ARIA); FX.cards(C, V([c]), .35, .35, FX.GLOW('#ffffff', '#a8c8ff', .3, .7))
        sc.draw(draw)
    def presa(set_, chi, who, punto, asse, eye, at, fov=34, mano='R'):
        t = sc.t; stanza(set_, chi, t); aria(set_, punto, asse, t, t + 1.5)
        who.reach(mano, tuple(V(punto) + [0, -.035, 0]), t=t + .15, dur=1.6, fade=.45, palm=(0, 1, 0)); who.look(tuple(punto), t=t, head=1.0); who.mood('serio', .7, t=t)
        sc.sfx('ronzio', t=t + .6, gain=.22, d=.8); sc.cut('free', t=t, eye=eye, at=at, fov=fov, hide=tuple(r.name for r in chi if r is not who and r.name != who.name) if False else ()); sc.wait(1.35)
    presa(vl, (he, ca_, ze), ca_, (6.95, 1.28, -6.55), (0, .05, 2.0), (4.3, 1.6, -8.0), (6.9, 1.3, -6.3), 36)
    presa(cu, (may, pk), may, (-.55, 1.30, -.62), (1.5, .03, -.4), (.35, 1.55, .75), (-.7, 1.25, -.8), 40)
    presa(mo, (ra, sh), sh, (.10, 1.30, .86), (0, .04, 1.5), (-.15, 1.6, -1.5), (.15, 1.3, .95), 36, 'L')
    presa(ta, (na, ye), ye, (.42, 1.12, -.98), (1.8, .03, 0), (-.5, 1.45, -2.4), (.35, 1.32, -.85), 38)
    presa(vl, (wa,), wa, (-7.12, 1.55, -8.55), (.7, .03, -1.6), (-4.6, 1.7, -6.6), (-7.2, 1.45, -8.6), 36, 'L')
    # ---------------------------------------------------------- he gets up
    t = sc.t; stanza(st, (ja, peg, steve), t); ja.at(-.05, -.42, 0, t=t, do='fermo'); peg.at(-.72, .22, 90, t=t, do='fermo'); steve.at(.82, .22, 270, t=t, do='in_ginocchio')
    steve.do('fermo', t=t + .7, fade=1.0); steve.mood('serio', 1., t=t); steve.mood('dolce', .6, t=t + 2.0); peg.mood('dolce', .8, t=t)
    steve.release(t=t, fade=.01); peg.release(t=t, fade=.01)
    for S_, q in (('R', -1), ('L', 1)): steve.reach(S_, lambda tt, t=t, q=q: np.stack(np.broadcast_arrays(.46, .98 + .24 * st_((np.asarray(tt, float) - t - .7) / 1.2), .22 + q * .17), -1), t=t, dur=900, fade=.01, point=(-1, .1, q * .15), palm=(0, 1, 0))
    peg.reach('R', (-.36, 1.12, .28), t=t, dur=900, fade=.01, point=(1, 0, 0), palm=(0, 1, 0))
    ja.look('steve:head', t=t, head=1.0); ja.mood('stanco', 1., t=t); peg.look('steve:head', t=t, head=1.0); steve.look((0, 1.6, 2.0), t=t, head=.8); steve.look('james:head', t=t + 2.2, head=1.0); peg.look('james:head', t=t + 2.4, head=1.0)
    sc.sfx('boato', t=t + .9, gain=.35, seed=7)
    sc.cut('free', t=t, eye=(.2, 1.3, 3.0), at=(.05, 1.1, .1), eye2=(.2, 1.45, 3.6), at2=(.05, 1.35, .1), fov=48); sc.wait(3.2)
    t = sc.t; ja.mood('dolce', .6, t=t); ja.blink(t + .3, .5); a = dice(14, 'james', 20, dopo=.4, push=.07, hide=('peggy', 'steve')); steve.mood('dolce', 1., t=sc.t); dice(15, 'steve', 298, dopo=.5, push=.06, hide=('james',))
    # the last note goes up
    t = sc.t; M['sonno'] = t; sc.sfx('canticchia', t=t + .2, gain=1.0, seed=1); ja.blink(t + .2, 900); ja.look((0, 1.0, 1.0), t=t, head=.5)
    sc.cut('cu', 'james', t=t, az=28, fov=32, push=.09, hide=('peggy', 'steve')); sc.wait(3.4)
    t = sc.t; M['vuoto'] = t + 1.0; ja.leave(t + 1.0)
    sc.draw(lambda C: C.sc.stage is st and 0 <= C.t - T('vuoto') + .25 < 2.6 and FX.cards(C, V([[-.05, 1.15, -.42]]), .9 + (C.t - T('vuoto')) * .4, 2.0 + (C.t - T('vuoto')) * .5, FX.GLOW('#fff8e0', '#ffd070', .5 * max(0., 1 - abs(C.t - T('vuoto') - .2) / 1.6), .8)))
    peg.look((-.05, 1.3, -.42), t=t, head=1.0); steve.look((-.05, 1.3, -.42), t=t, head=1.0); peg.mood('triste', 1., t=t + 1.4); steve.mood('triste', .9, t=t + 1.4)
    sc.cut('free', t=t, eye=(.1, 1.55, 2.5), at=(.02, 1.15, .05), eye2=(.1, 1.6, 2.9), fov=46); sc.wait(3.6)
    sc.cut('free', t=sc.t, eye=(.9, 1.7, -2.6), at=(0, 1.1, .2), eye2=(1.2, 2.0, -3.2), fov=48); sc.wait(2.6)
    return R.fine(.4, 1.6)
