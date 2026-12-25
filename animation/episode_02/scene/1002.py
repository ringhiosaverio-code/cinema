"""1002 — al buio. Due mani di pietra, un uovo; un nome; e uno che decide che non nascerà al buio"""
from ink.regista import *; from ink.ep2i import *; from ink.luoghi import Torre

def stanza(notte):
    st = Camera('torre')
    if notte:
        st.sty = dict(st.sty, shade=(.27, .26, .45), mid=(.46, .43, .60), light=(.98, .82, .68), fog='#0a0c18'); st.colsole = (.32, .34, .56); st.fill = .38
        st.cielo = dict(zenith='#010205', horizon='#06080f', ground='#030405', clouds=0., clight='#000000', cshade='#000000')
    else: st.fill = .8
    return st

def scene():
    st = stanza(True); fuori = Torre(); giorno = stanza(False)
    fuori.fill = .5; fuori.acc = lambda t: .5
    R = Regia(1002, st, 'stanza', ['vento .05'], 'due_mani', dentro=.6, side=1, far=2.4); sc, M = R.sc, R.M; sc.saldo = 1; D = dict; R.fov_ = dict(cu=30, mcu=40, ms=48); V = V3
    T = lambda k: M.get(k, 1e9)
    for k in ('nata', 'presa', 'spegni', 'apre', 'brucia', 'vola', 'alba'): M[k] = 1e9
    LETTO = .52
    su, ben, strange, jo, fr, jf = R.cast('sue .0 -1.08 0 seduto +no; ben -.86 -.62 122 fermo +no; strange .98 -.45 236 fermo +no; johnny 2.55 -.05 248 fermo +no; franklin -4.25 .9 92 fermo +no; johnny.fuoco 3.9 .6 90 fermo +no - =jf')
    jf.leave(0)
    su.at(.0, -1.08, 0, t=0, do='seduto', y=LETTO - sedile(su.b)); su.look('ben:handR', t=-1, head=.7); su.mood('stanco', 1., t=-1); su.lean(x=-9, t=-1)
    ben.look('strange:handR', t=-1, head=.7); ben.mood('dubbio', .7, t=-1); strange.look('strange:handR', t=-1, head=.8); strange.mood('triste', .7, t=-1); jo.look('sue:head', t=-1, head=.8); jo.mood('serio', .8, t=-1); fr.look('sue:head', t=-1, head=.9); fr.mood('dubbio', .7, t=-1)
    MANO = lambda C, n, S: np.asarray(C.hand(n, S), float)[:3, 3]
    # ---------------------------------------------------------- the things of the room
    legno = mat('wood', '#6a4c38', '#4a3426', p=(.16, 0, .9, .004), rim=.2); lenz = mat('flat', '#e8e2d4', '#b8b0a4', rim=.3)
    def arredo(C):
        if C.sc.stage not in (st, giorno): return
        C.pg.draw(once('letto_s', lambda: join([box(2.3, .36, 1.05, (0, 0, -1.55)), box(2.3, .75, .10, (0, 0, -2.12))])), legno)
        C.pg.draw(once('mat_s', lambda: box(2.22, .14, .98, (0, .36, -1.53))), lenz)
        C.pg.draw(once('cuscino_s', lambda: rock(.28, 3, (-.82, .58, -1.7), (1.3, .45, .9), k=.06, cut=4)), lenz)
        C.pg.draw(once('tavolino_s', lambda: join([box(.55, .05, .45, (-1.75, .72, -1.85))] + [box(.05, .72, .05, (-1.75 + a * .22, 0, -1.85 + b * .17)) for a in (-1, 1) for b in (-1, 1)])), legno)
        C.pg.draw(once('lume_s', lambda: join([turned([(.10, .77), (.03, .80), (.025, .95), (.07, 1.0)], (-1.75, 0, -1.85), 14), turned([(.14, .99), (.09, 1.17), (.075, 1.18)], (-1.75, 0, -1.85), 18)])), mat('flat', '#d8b878', '#8a6a3c', rim=.5))
        # the door, ajar, on the far side
        C.pg.draw(once('vano_s', lambda: box(.04, 2.3, 1.0, (-4.64, 0, .9))), mat('flat', '#05060a', '#020204', line=0, rim=0))
        C.pg.draw(once('stipiti_s', lambda: join([box(.12, 2.42, .09, (-4.6, 0, z)) for z in (.36, 1.44)] + [box(.12, .10, 1.17, (-4.6, 2.3, .9))])), legno)
        C.pg.draw(box(.06, 2.28, .96, (.0, 0, .48)), legno, xf=Y4((-4.58, 0, .42), 62))
        if C.sc.stage is st and C.t < T('spegni'): f = .92 + .08 * np.sin(C.tt * 9); FX.cards(C, np.array([[-1.75, 1.10, -1.80]], float), 1.6 * f, 1.6 * f, FX.GLOW('#ffe0a0', '#ff8a30', .30, .7)); FX.cards(C, np.array([[-1.75, 1.08, -1.74]], float), .10, .14, FX.GLOW('#ffffff', '#ffc040', 1., .3))
        # the window that opens
        a = 100 * float(st_((C.t - T('apre')) / .7))
        anta = once('anta_s', lambda: join([box(.05, 3.0, .06, (0, .7, z)) for z in (0, 1.5)] + [box(.05, .07, 1.56, (0, y, .75)) for y in (.7, 2.2, 3.66)]))
        C.pg.draw(anta, mat('metal', '#3a3e48', '#a8b0bc', '#646a76', '#16181f', p=(.35, .8, .35, 0, 0)), xf=Y4((4.68, 0, -.10), -a))
    sc.draw(arredo)
    # the child: a small bundle, a head, two closed eyes
    fascia = turned([(.0, -.17), (.055, -.14), (.085, -.05), (.088, .05), (.07, .12), (.045, .15), (.0, .16)], (0, 0, 0), 20, rot=RZ(90)); testa = turned([(0, -.058), (.040, -.043), (.057, 0), (.050, .036), (0, .060)], (0, 0, 0), 18)
    occhio = rope([(-.010, .004, .056), (0, -.001, .058), (.010, .004, .056)], .0016, 4)
    def bimba(C):
        if C.t < T('nata') or C.sc.stage not in (st, giorno): return
        who = 'ben' if C.t < T('presa') else 'sue'
        if not C.on(who): return
        a, b = MANO(C, who, 'R'), MANO(C, who, 'L'); p = (a + b) / 2 + [0, .06, 0]; e = np.asarray(C.pg.eye, float) - p; yw = float(np.degrees(np.arctan2(e[0], e[2])))
        C.pg.draw(fascia, mat('flat', '#f4dcd2', '#c0a098', rim=.8), xf=X4(p, yw)); h = p + [.0, .045, 0]; off = np.array([np.cos(np.radians(yw)), 0, -np.sin(np.radians(yw))]) * -.13
        C.pg.draw(testa, mat('flat', '#e8b098', '#b87864', rim=.8), xf=X4(h + off, yw))
        for q in (-1, 1): C.pg.draw(occhio, mat('flat', '#5a342c', '#3a201c', line=0), xf=X4(h + off + q * .020 * np.array([np.cos(np.radians(yw)), 0, -np.sin(np.radians(yw))]), yw))
    sc.draw(bimba)
    # outside: the city with few candles, a man who climbs the sky burning, and the light that comes
    def cielo(C):
        if C.sc.stage is not fuori: return
        u = C.t - T('vola')
        if u >= 0:
            k = float(st_(u / 3.2)); A = np.array([6., 1.0, 9.]); B = np.array([-6., 22., 150.]); p = A + (B - A) * k + [0, 9 * np.sin(np.pi * k), 0]
            if k < .995:
                q = np.linspace(max(0, k - .16), k, 46); tr = A + (B - A) * q[:, None] + np.c_[0 * q, 9 * np.sin(np.pi * q), 0 * q]; g = np.linspace(.1, 1, 46)
                FX.cards(C, tr, .15 + 1.1 * g, .15 + 1.1 * g, FX.FLAME(C.tt * 2, 2.0, .5), seed=np.arange(46) * .7); FX.cards(C, p[None], 5.0, 5.0, FX.GLOW('#ffffff', '#ffb030', .9, .6))
        v = float(st_((C.t - T('alba')) / 3.5))
        if v > 0:
            o = np.array([-6., 16. + 10 * v, 170.]); FX.cards(C, o[None], 10 + 34 * v, 10 + 34 * v, FX.GLOW('#ffffff', '#ffd060', .85, .5)); FX.cards(C, o[None] + [0, 0, -2], 60 + 150 * v, 45 + 100 * v, FX.GLOW('#ffd890', '#ff6a20', .30 * v + .10, .8))
            FX.cards(C, np.array([[0, -20., 120.]]), 260., 70., FX.GLOW('#ffe0a0', '#ff8a30', .22 * v, .7))
    sc.draw(cielo)
    def parla(k, who, az, dopo=.35, fov=30, kind='cu', **kw):
        a = sc.say(f'1002.{k}', gest=0, look=False); sc.cut(kind, who, t=a['t0'] - .08, az=az, fov=fov, **kw); sc.t = a['t1'] + dopo
    # ---------------------------------------------------------- the surgeon's hands
    tremo = lambda t0, t1: (lambda tt: .012 * np.clip((np.asarray(tt, float) - t0) * 3, 0, 1) * np.clip((t1 - np.asarray(tt, float)) * 3, 0, 1) * np.sin(np.asarray(tt, float) * 41))
    for S_, q in (('R', -1), ('L', 1)):
        w = tremo(0, 3.4); strange.reach(S_, lambda tt, q=q, w=w: np.stack(np.broadcast_arrays(.72 + .10 * q * .55 + w(tt), 1.16 + w(np.asarray(tt, float) + .07), -.60 - .10 * q * .84), -1), t=0, dur=3.4, fade=.25, point=(-.8, .15, -.6), palm=(0, 1, 0))
    sc.cut('free', t=0, eye=(.35, 1.75, 3.3), at=(.0, 1.05, -1.2), eye2=(.3, 1.7, 2.8), fov=54); sc.wait(2.1)
    sc.cut('free', t=sc.t, eye=(-.15, 1.5, .25), at=(.74, 1.16, -.62), eye2=(-.05, 1.46, .1), fov=34, hide=('ben', 'sue')); sc.sfx('cuore', t=sc.t + .2, gain=.5); sc.wait(1.5)
    strange.release(t=3.4, fade=.6)
    strange.look('ben:head', t=sc.t - .2, head=1.0)
    for S_, q in (('R', -1), ('L', 1)): strange.reach(S_, ('strange:low', (q * .13, -.02, .06)), t=sc.t + .2, dur=300, fade=.4, point=(0, -1, 0), palm=(-q, 0, 0))
    parla(1, 'strange', 214, kind='mcu', fov=38, push=.04, hide=('ben',))
    # ---------------------------------------------------------- "these?"
    for S_, q in (('R', -1), ('L', 1)):
        d = np.array([np.sin(np.radians(122)), 0, np.cos(np.radians(122))]); l = np.array([d[2], 0, -d[0]])
        ben.reach(S_, tuple(np.array([-.86, 1.38, -.62]) + d * .36 + l * q * .24), t=sc.t - .2, dur=300, fade=.35, point=(.2, 1, 0), palm=(-l[0] * q, 0, -l[2] * q))
    ben.look('ben:handR', t=sc.t, head=.8); parla(2, 'ben', 146, kind='mcu', fov=48, push=.05, hide=('strange', 'johnny'))
    ben.look('sue:low', t=sc.t + .3, head=.9); strange.look('ben:handR', t=sc.t, head=.9); ben.mood('paura', .7, t=sc.t)
    su.mood('sforzo', 1., t=sc.t + .3); su.lean(x=-16, t=sc.t + .3, fade=.5)
    ben.go((-.80, -.44), t=sc.t + .2, speed=.6, yaw=128, end='fermo'); ben.lean(x=15, t=sc.t + 1.0, fade=1.4, drop=.36)
    for S_, q in (('R', -1), ('L', 1)): ben.reach(S_, (-.30 + .09 * q, .74, -.66 + .06 * q), t=sc.t + 1.2, dur=300, fade=1.6, point=(.7, -.2, -.2), palm=(0, 1, .2))
    a = sc.say('1002.3', gest=0, look=False); sc.cut('cu', 'strange', t=a['t0'] - .08, az=228, fov=30, push=.05, hide=('ben',)); sc.t = a['t0'] + 1.7
    sc.cut('free', t=sc.t, eye=(.55, 1.75, .25), at=(-.30, .76, -.68), eye2=(.42, 1.60, .10), fov=28, hide=('strange', 'johnny')); sc.t = a['t1'] + 1.0
    # ---------------------------------------------------------- the first cry
    t = sc.t; M['nata'] = t; sc.sfx('vagito', t=t + .15, gain=1.0, d=2.6); su.mood('sorriso', .8, t=t + .3); su.lean(x=-6, t=t + .3, fade=.8); su.look('ben:handR', t=t, head=1.0); strange.mood('calmo', 1., t=t + .4); jo.mood('sorriso', .8, t=t + .4); jo.look('ben:handR', t=t, head=1.0); fr.look('ben:handR', t=t, head=1.0)
    ben.lean(x=6, t=t + .3, fade=1.2, drop=.14)
    for S_, q in (('R', -1), ('L', 1)):
        d = np.array([np.sin(np.radians(128)), 0, np.cos(np.radians(128))]); l = np.array([d[2], 0, -d[0]])
        ben.reach(S_, tuple(np.array([-.80, 1.18, -.44]) + d * .50 + l * q * .085), t=t + .2, dur=300, fade=.9, point=(d[0], .1, d[2]), palm=(-l[0] * q * .4, 1, -l[2] * q * .4))
    ben.look('ben:handR', t=t + .3, head=1.0); ben.mood('stupore', .8, t=t + .3)
    sc.cut('free', t=t, eye=(1.05, 1.95, .30), at=(-.34, 1.12, -.80), eye2=(.82, 1.82, .10), fov=36, hide=('strange', 'johnny')); sc.wait(2.6)
    ben.mood('dolce', 1., t=sc.t); parla(4, 'ben', 98, dopo=.9, push=.07, fov=40, kind='mcu', hide=('strange', 'johnny'))
    # ---------------------------------------------------------- she takes her
    t = sc.t
    for S_, q in (('R', -1), ('L', 1)): su.reach(S_, (.0 + q * .085, .97, -.74), t=t, dur=300, fade=.7, point=(-q * .5, 0, .9), palm=(-q * .4, 1, 0))
    su.lean(x=4, t=t, fade=.8); su.look('sue:handR', t=t + .4, head=1.0)
    for S_, q in (('R', -1), ('L', 1)):
        d = np.array([np.sin(np.radians(128)), 0, np.cos(np.radians(128))]); l = np.array([d[2], 0, -d[0]])
        ben.reach(S_, (-.22 - .085 * q, .99, -.72), t=t + .1, dur=1.2, fade=.6, point=(d[0], 0, d[2]), palm=(0, 1, 0))
    M['presa'] = t + 1.05; ben.release(t=t + 1.35, fade=.7); ben.lean(x=0, t=t + 1.3, fade=.8, drop=0.); sc.sfx('fruscio', t=t + .6, gain=.6)
    sc.cut('free', t=t, eye=(1.40, 1.70, .10), at=(-.22, 1.02, -.82), eye2=(1.22, 1.64, .00), fov=36, hide=('strange', 'johnny')); sc.wait(1.6)
    su.mood('dolce', 1., t=sc.t); parla(5, 'sue', 14, dopo=.7, push=.09, fov=30, hide=('johnny',))
    t = sc.t; sc.sfx('boato', t=t + .1, gain=.35, seed=2); sc.sfx('boato', t=t + .9, gain=.25, seed=4); su.look((4.8, 2.0, .5), t=t + .2, head=.6); fr.go((-3.1, .5), t=t + .1, speed=1.0, yaw=108, end='fermo'); fr.look('sue:handR', t=t + .5, head=1.0); fr.mood('stupore', .6, t=t)
    sc.cut('free', t=t, eye=(-1.6, 1.35, 1.7), at=(-3.8, 1.0, .75), eye2=(-1.9, 1.3, 1.5), fov=40); sc.wait(1.4)
    su.look('franklin:head', t=sc.t, head=.8); parla(6, 'franklin', 92, dopo=.6, push=.05, fov=30)
    # ---------------------------------------------------------- the lamp goes out
    t = sc.t; M['spegni'] = t + .2; sc.sfx('goccia', t=t + .2, gain=.4); st.fill = st.fill; su.look('johnny:head', t=t + .6, head=.8); su.mood('paura', .6, t=t + .5); jo.look('sue:handR', t=t, head=1.0); jo.mood('triste', .7, t=t + .3)
    jo.look((5.5, 2.2, 1.0), t=t + 1.2, head=1.0); jo.mood('duro', .8, t=t + 1.4)
    sc.cut('cu', 'johnny', t=t, az=262, fov=30, push=.06, hide=('strange',)); sc.wait(2.4)
    parla(7, 'johnny', 236, push=.05, hide=('strange',)); su.mood('paura', .9, t=sc.t); parla(8, 'sue', 18, push=.06, fov=28, hide=('johnny',))
    jo.look('sue:head', t=sc.t - .2, head=1.0); jo.mood('sorriso', .6, t=sc.t); parla(9, 'johnny', 252, dopo=.6, push=.07, fov=28, hide=('strange',))
    # ---------------------------------------------------------- the window
    t = sc.t; jo.look((5.5, 1.8, .6), t=t, head=1.0); jo.go((4.0, .55), t=t + .1, speed=1.5, yaw=92, end='fermo'); strange.look('johnny:head', t=t, head=.8); su.look('johnny:head', t=t, head=1.0)
    M['apre'] = t + 1.25; jo.reach('R', (4.62, 1.45, .55), t=t + 1.0, dur=1.0, fade=.25, point=(1, 0, 0), palm=(0, -1, 0)); sc.sfx('porta', t=t + 1.3, gain=.7); sc.sfx('vento_alto', t=t + 1.6, gain=.9, dur=3.5)
    sc.cut('free', t=t, eye=(.9, 1.75, 2.9), at=(3.9, 1.35, .3), eye2=(1.2, 1.7, 2.5), fov=44); sc.wait(2.6)
    t = sc.t; jo.leave(t); jf.enter(t); jf.at(4.05, .55, 92, t=t); jf.look((9, 3.0, 1), t=t, head=1.0); M['brucia'] = t
    jf.fly((7.6, 3.4, .9), 1.1, t=t + .55); sc.sfx('fiamma_arriva', t=t + .05, gain=1.0); sc.sfx('boato', t=t + .7, gain=.6, seed=6)
    def fiamme(C):
        if C.sc.stage not in (st, giorno) or not C.on('jf'): return
        X_ = np.asarray(C.ev['jf']['X'][C.i], float); n = len(X_); rg = np.random.default_rng(41); k = np.mod(rg.random(3 * n) + C.tt * 2.2, 1.); P_ = np.tile(X_, (3, 1)) + rg.normal(0, .035, (3 * n, 3)) + np.c_[0 * k, .16 * k, 0 * k]
        FX.cards(C, P_, .11 * (1 - .5 * k), .26 * (1 - .4 * k), FX.FLAME(C.tt * 1.6, c1='#ffd040', c2='#ff7a1a', c3='#c02808', a=.85), seed=rg.uniform(0, 9, 3 * n), base=True)
        FX.cards(C, X_[::6], 1.3, 1.3, FX.GLOW('#ffd488', '#ff6a14', .14, .6))
    sc.draw(fiamme)
    sc.cut('free', t=t, eye=(1.4, 1.4, 2.3), at=(4.5, 1.9, .5), eye2=(1.6, 1.4, 2.1), fov=48); sc.wait(1.65)
    # ---------------------------------------------------------- the world, slowly, comes light
    sc.su(fuori); t = sc.t; M['vola'] = t; M['alba'] = t + 2.6; fuori.acc = lambda tt, t=t: float(.35 + .65 * st_((tt - t - 3.0) / 3.0)); sc.bed('fiamma', t, t + 3.0, .25) if False else None; sc.sfx('fiamma_arriva', t=t + .1, gain=.6, seed=3)
    sc.cut('free', t=t, eye=(0, 2.6, 2.5), at=(0, -14, 90), eye2=(0, 4.5, 4.5), fov=56, under=True); sc.wait(6.2)
    sc.su(giorno); t = sc.t
    for r in (strange, jf): r.leave(t)
    su.mood('sorriso', .9, t=t); su.look('sue:handR', t=t, head=1.0); ben.at(-.72, -.55, 122, t=t); ben.look('sue:handR', t=t, head=1.0); ben.mood('dolce', 1., t=t); fr.at(.72, -.62, 248, t=t); fr.look('sue:handR', t=t, head=1.0); fr.mood('sorriso', .9, t=t)
    sc.sfx('vagito', t=t + .8, gain=.35, d=1.2, seed=4)
    sc.cut('free', t=t, eye=(.5, 1.5, 1.9), at=(-.02, .98, -1.05), eye2=(.4, 1.42, 1.35), fov=42); sc.wait(3.6)
    return R.fine(.4, 1.2)
