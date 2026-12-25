"""602 — la Veglia. Una stella che manca, un paese di lanterne che dura una notte, e il nome di un vecchio"""
from ink.regista import *; from ink.ep2g import *; from ink import luoghi as Lu
from ink.build import picture
from ink.stage import I

def pagina(k):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGBA', (370, 510), (222, 212, 190, 255)); d = ImageDraw.Draw(im); f = lambda z: ImageFont.truetype(Lu.carattere('/usr/share/fonts/truetype/freefont/FreeSerifItalic.ttf'), z); ink = (44, 42, 66, 255); q = np.random.default_rng(6)
    for i, r in enumerate(('∑ stelle(n) = stelle(n−1) − 1', 'barattoli: 43 … 42 …', 'ρ(t) = ρ₀ · e^(−t/τ)', 'chi le accende?')): d.text((24 + q.uniform(-3, 3), 36 + 36 * i), r, fill=ink, font=f(25))
    d.text((30, 226), 'E(cielo)  =', fill=ink, font=f(34)); d.rectangle((208, 214, 340, 276), outline=(110, 100, 112, 255), width=2)
    for i in range(3): d.line([(26, 330 + 26 * i), (26 + q.uniform(130, 300), 330 + 26 * i + q.uniform(-2, 2))], fill=(128, 120, 134, 255), width=2)
    if k: d.text((274, 244), 'Lui', fill=ink, font=f(52), anchor='mm')
    return im

X = 2000.; XS = -2000.
def V(*c): return np.stack(np.broadcast_arrays(*c), -1)

def scene():
    st = Veglia(); R = Regia(602, st, 'casa', ['notte .10'], 'festa', dentro=.6, side=1, far=2.4, kk=dict(franklin=dict(pitch=5), reed=dict(pitch=3))); sc, M = R.sc, R.M; sc.saldo = 1; D = dict; R.fov_ = dict(cu=32, mcu=38, ms=46)
    fr, rd, doom, sv, dn, ve, bm, kd, b1, b2, b3, b4, k1, k2 = R.cast(f'franklin {XS + 2.55} -.20 90 fermo +no; reed {XS - .62} .62 160 seduto_largo +ginocchia; doom 0 5.55 0 fermo - +no; steve -3.93 5.12 142 fermo - +no; '
        f'doomstadt-19f {X - .28} 0 90 fermo =donna - +no; vecchio {X + .28} 0 270 fermo - +no; doomstadt-5k {X + 3.75} 2.2 180 fermo =bimba - +no; doomstadt-53k {X + 4.3} -1.15 180 fermo - +no; '
        f'doomstadt-2m {X - 5.75} -2.7 8 fermo - +no; doomstadt-7m {X - 4.95} -2.35 0 fermo - +no; doomstadt-11m {X - 4.15} -2.75 -6 fermo - +no; doomstadt-23f {X - 3.35} -2.4 -14 fermo - +no; doomstadt-31m {X - 5.75} -4.55 90 fermo - +no; doomstadt-33f {X - 5.37} -4.55 270 fermo - +no')
    name = {n: r for n, r in sc.roles.items()}
    # ------------------------------------------------ the round room: the boy counts, the father keeps the register
    fr.look((XS + 6., 2.9, .5), t=-1, head=.9); fr.mood('dubbio', .5, t=-1); rd.look((XS - .46, .73, .28), t=-1, head=.9)
    conta = lambda q: V(XS + 3.15 + 0 * q, 1.74 + .05 * np.sin(q * 3.3), .24 + .16 * np.sin(q * 1.25) + .035 * np.sin(q * 6.6))
    fr.reach('R', conta, t=-1, dur=40, fade=.01, point=(1, .7, .1), palm=(0, -1, 0))
    lib = join([box(.20, .012, .27, (0, 0, 0)), box(.185, .010, .255, (0, .012, 0), g=1)]); Cosa(R, lib, [mat('flat', '#7a3b34', '#4a2028', rim=0), mat('flat', '#cfc4ae', '#a0948e', rim=0)]).qui((XS - .46, .73, .28), 160, t=-1)
    pag = [picture(Lu.tx(pagina(k)), .185, .255, (0, -.1275, 0), 0) for k in (0, 1)]; XP = X4((XS - .46, .7535, .28), 340, RX(-90)); M['lui'] = 1e9
    sc.draw(lambda C: C.pg.draw(pag[C.t > M['lui']], Lu.PIC, xf=XP, flags=16 | 32))
    pn = Cosa(R, cyl(.0042, .14, (0, 0, 0), 6), mat('flat', '#2a2a36', rim=0)); rd.reach('L', (XS - .60, .70, .33), t=-1, dur=60, fade=.01, palm=(0, 1, 0), point=(.6, 0, -.8)); pn.penna('reed', 'R', t=-1, out=.035)
    sc.cut('free', t=0, eye=(XS + .2, 1.55, -1.75), at=(XS + 3.0, 1.75, .35), eye2=(XS + .5, 1.55, -1.55), fov=52); st.stelle_k = 2.6; sc.wait(1.6)
    R.dice(1, (0, 'franklin', 40, 'cu', D(push=.04, style=D(hk=0.))), look=False, dopo=.35)
    rd.look((XS + 2.55, 1.6, -.2), t=sc.t - .2); R.dice(2, (0, 'reed', 176, 'cu', D(push=.03, style=D(hk=0.))), look=False, dopo=.25)
    fr.release(t=sc.t, fade=.5); fr.turn(250, t=sc.t, fade=.6); fr.look('reed', t=sc.t + .1); fr.mood('serio', .6, t=sc.t); rd.look((XS - .46, .73, .28), t=sc.t + 1.6, head=.95)
    R.dice(3, (0, 'franklin', 300, 'cu', D(push=.04, style=D(hk=0.))), look=False, dopo=.3)
    # no answer. On the page, in the empty space, one word
    t = sc.t; fw, rg = np.array([.342, 0, -.940]), np.array([.940, 0, .342]); rd.look((XS - .46, .73, .28), t=t, head=.95)
    R.scrive('reed', lambda tt, t=t: (lambda u: np.array([XS - .46, .7545, .28]) + rg * (.022 + .040 * np.clip(u / .9, 0, 1) + .004 * np.sin(u * 21))[:, None] + fw * (-.006 + .009 * np.sin(u * 17))[:, None] + np.array([0, 1., 0]) * (.05 * np.clip((u - 1.1) / .3, 0, 1))[:, None])(np.asarray(tt) - t - .35), (0, -1, 0), tuple(fw), t=t - .1, dur=3.0, out=.035, fade=.3)
    rd.hands('aperta', None, t=t); sc.sfx('scrive', t=t + .5); M['lui'] = t + 1.25; sc.cut('free', t=t, eye=(XS - .32, 1.15, -.02), at=(XS - .455, .75, .29), eye2=(XS - .34, 1.10, .01), fov=40, roll=180); sc.wait(2.9)
    # ------------------------------------------------ the terrace
    t = sc.t; M['terrazza'] = t; fr.leave(t); rd.leave(t); doom.enter(t); sv.enter(t); sc.room('aperto', t); sc.bed('vento', t, None, .35)
    JAR = (-.20, 1.30, 5.93)
    doom.look((2.5, 6., 30), t=t, head=.7); doom.reach('R', (-.24, 1.17, 5.86), t=t, dur=400, fade=.01, point=(.15, .1, 1), palm=(.3, 1, 0)); doom.hands('molle', None, t=t)
    sv.reach('R', (-3.73, -.25, 5.18), t=t, dur=400, fade=.01, point=(.61, .25, -.79), palm=(0, -1, 0)); sv.reach('L', (-4.03, -.25, 4.95), t=t, dur=400, fade=.01, point=(.61, .25, -.79), palm=(0, -1, 0)); sv.at(-3.93, 5.12, 142, t=t, y=-2.38); sv.look('doom', t=t, head=.8); sv.mood('paura', .35, t=t)
    M['aperto'] = 1e9; vaso = lambda C, X_: barattolo(C.pg, X_, 3, C.tt) if C.t < M['aperto'] + 1.1 else (C.pg.draw(VASO(), mat('light', '#8fb0c4', glow=.06, line=1.1), xf=X_))
    jar = Cosa(R, vaso, None).mano('doom', 'R', t=t, off=(0, -.02, 0))
    st.terr.bianco = lambda t_: float(.20 + .48 * st_((t_ - M.get('spegne', 1e9)) / 8.0)) if M.get('spegne', 1e9) <= t_ < M.get('ritorno', 1e9) else 0.
    M['spegne'] = t + 2.2
    sc.cut('free', t=t, eye=(7.2, .9, 9.6), at=(-1.1, .1, 5.2), eye2=(6.6, .9, 9.0), fov=48); sc.wait(2.2)
    sc.sfx('vento_alto', t=sc.t, gain=.25, dur=5.)
    sc.cut('free', eye=(3.6, 1.55, 3.6), at=(7.0, 4.6, 16.), eye2=(3.5, 1.55, 3.8), at2=(8.0, 5.0, 16.), fov=62, hide=('doom',)); sc.wait(3.2)
    sc.cut('free', eye=(-9.0, -1.35, 6.6), at=(-3.9, -1.0, 5.1), eye2=(-8.4, -1.2, 6.5), fov=44); sv.look((8., 8., 30.), t=sc.t + .5, head=.8); sc.wait(2.2)
    doom.look((3., 5., 30), t=sc.t, head=.7); R.dice(4, (0, 'free', D(eye=(-1.45, 1.80, 7.45), at=(-.22, 1.72, 5.6), eye2=(-1.3, 1.80, 7.2), fov=31)), look=False, dopo=.3)
    # the jar opens in the sky
    t = sc.t; M['aperto'] = t + .5; jp = np.array(JAR)
    def scoppio(C):
        u = C.t - M['aperto']
        if not -.2 < u < 2.6 or C.at[0] > 1000: return
        k = max(0., u); n = 90; q = np.random.default_rng(31); a = q.uniform(0, 6.3, n); v = q.uniform(.3, 1., n); h = k * (1.4 + 5.0 * v) + .3 * k * k * 2
        P = jp + np.stack([np.cos(a) * (.03 + .22 * v * k) + .5 * k * k * .3, h, np.sin(a) * (.03 + .22 * v * k) + .9 * k * k], 1); FX.cards(C, P, .05, .05, FX.GLOW('#fff2c0', '#ffa040', .8 * max(0., 1 - u / 2.6), .7)); FX.cards(C, jp[None, :] + [0, .06, 0], .24 + .3 * min(k, .5), .24 + .3 * min(k, .5), FX.GLOW('#fff0c8', '#ff9830', .45 * max(0., 1 - u / 1.6), .8))
    sc.draw(scoppio); sc.sfx('scintilla', t=t + .45, gain=.7); sc.sfx('vento_alto', t=t + .5, gain=.3, dur=2.2)
    sc.cut('free', t=t, eye=(-1.45, 1.45, 7.35), at=(-.24, 1.28, 5.90), eye2=(-1.35, 1.48, 7.20), at2=(-.18, 1.85, 6.0), fov=44); sc.wait(2.3)
    # ------------------------------------------------ the village of lanterns
    t = sc.t; M['banda'] = t; doom.leave(t); sv.leave(t)
    for r in (dn, ve, b1, b2, b3, b4, k1, k2, kd, bm): r.enter(t)
    pz = st.paese; pz.bianco = lambda t_: float(.30 + .22 * st_((t_ - t) / 14.) + .26 * st_((t_ - M.get('china', 1e9)) / 3.5) + .22 * st_((t_ - M.get('bianche', 1e9)) / 6.)); pz.bianche = lambda t_: float(np.clip((t_ - M.get('bianche', 1e9)) / 5.0, 0, 1))
    sc.bed('notte', t, None, .12); sc.sfx('risate', t=t + 1.2, gain=.20); sc.sfx('risate', t=t + 9., gain=.14)
    # the two old ones dance: one hand joined, hers on his shoulder, his on her back
    pari = lambda ph, a: (lambda q: V(X + a[0] + .055 * np.sin(q * 2.1 + ph), a[1] + .012 * np.sin(q * 4.2), a[2] + .03 * np.cos(q * 2.1 + ph)))
    dn.look('vecchio', t=t, head=.7); ve.look('donna', t=t, head=.7); dn.mood('sorriso', .5, t=t); ve.mood('sorriso', .6, t=t)
    dn.reach('R', pari(0, (0, 1.26, .34)), t=t, dur=120, fade=.01, point=(1, .3, 0), palm=(0, 0, -1)); ve.reach('L', pari(0, (.04, 1.26, .36)), t=t, dur=120, fade=.01, point=(-1, .3, 0), palm=(0, 0, -1))
    dn.reach('L', pari(0, (.15, 1.37, -.21)), t=t, dur=120, fade=.01, point=(1, -.25, .1), palm=(0, -.5, 1)); ve.reach('R', pari(0, (-.22, 1.12, -.18)), t=t, dur=120, fade=.01, point=(-.6, -.05, .8), palm=(.8, 0, .6))
    for i in range(24): dn.lean(z=5 * (-1) ** i, t=t + .72 * i, fade=.7); ve.lean(z=-5 * (-1) ** i, t=t + .72 * i, fade=.7)
    # the band, out of tune: a cornet, a tuba, a drum, a clarinet
    OT = mat('metal', '#c89a48', '#ffe8a8', '#e0b868', '#5a3c18', p=(.3, .9, .4, 0, 0)); LG = mat('wood', '#6a3c28', '#442418', p=(.08, 0, .9, .004), rim=0); PE = mat('flat', '#e8e0cc', '#b0a690', rim=.2); NE = mat('flat', '#1c1a22', rim=.3)
    CORNO = join([rope([(0, 0, 0), (0, -.005, .22)], .012, 8), turned([(.012, 0), (.018, .05), (.040, .09), (.075, .11)], (0, -.005, .21), 16, rot=RX(90))])
    TUBA = join([rope([(0, .14, .06), (.02, -.06, .02), (.14, -.20, .04), (.24, -.08, .02), (.22, .16, 0), (.20, .30, -.02)], .032, 10), turned([(.034, 0), (.052, .09), (.10, .17), (.17, .20)], (.20, .29, -.02), 18, rot=RX(-6))])
    CASSA = join([turned([(0, -.09), (.20, -.09), (.20, .09), (0, .09)], (0, 0, 0), 22, rot=RX(90))]); ORLO = join([turned([(.195, -.095), (.212, -.085), (.195, -.075)], (0, 0, 0), 22, rot=RX(90)), turned([(.195, .075), (.212, .085), (.195, .095)], (0, 0, 0), 22, rot=RX(90))])
    CLAR = join([rope([(0, 0, 0), (0, -.20, .12), (0, -.34, .20)], .016, 8), turned([(.018, 0), (.040, -.06)], (0, -.34, .20), 12, rot=RX(-30))])
    def banda(C):
        if C.at[0] < 1000: return
        for n, mesh, off, mt, lato in (('doomstadt-2m', CORNO, (0, -.085, .085), OT, 0), ('doomstadt-7m', TUBA, (-.06, -.46, .20), OT, 1), ('doomstadt-23f', CLAR, (0, -.085, .09), NE, 3)):
            if not C.on(n): continue
            h = C.ev[n]['X'][C.i][I['head']]; f_ = C.ev[n]['fw'][C.i]; yw = np.degrees(np.arctan2(f_[0], f_[2])); b = .012 * np.sin(C.tt * 7.1 + lato)
            C.pg.draw(mesh, mt, xf=X4(h + RY(yw) @ np.array(off) + [0, b, 0], yw))
        if not C.on('doomstadt-11m'): return
        h = C.ev['doomstadt-11m']['X'][C.i][I['head']]; f_ = C.ev['doomstadt-11m']['fw'][C.i]; yw = np.degrees(np.arctan2(f_[0], f_[2])); q = X4(h + RY(yw) @ np.array((0, -.66, .30)), yw); C.pg.draw(CASSA, PE, xf=q); C.pg.draw(ORLO, LG, xf=q)
    sc.draw(banda)
    def mani(n, x, z, yw, qa, qb, pa=(0, -1, 0)):
        r = name[n]; Y_ = RY(yw); o = np.array([x, .32, z]); r.at(x, z, yw, t=t, y=.32)
        for S, a in (('R', qa), ('L', qb)): p = o + Y_ @ np.array(a[:3]); w = a[3] if len(a) > 3 else 0.; r.reach(S, (lambda p, w: (lambda q: V(p[0] + 0 * q, p[1] + w * np.maximum(0, np.sin(q * 4.55)), p[2] + 0 * q)))(p, w), t=t, dur=200, fade=.01, point=tuple(Y_ @ np.array((0, .2, 1.))), palm=tuple(Y_ @ np.array((1. if S == 'R' else -1., 0, 0))))
        r.mood('sorriso', .4, t=t)
    mani('doomstadt-2m', X - 5.75, -2.7, 8, (-.05, 1.50, .24), (.05, 1.46, .34)); mani('doomstadt-7m', X - 4.95, -2.35, 0, (-.12, 1.18, .30), (.16, 1.10, .26)); mani('doomstadt-11m', X - 4.15, -2.75, -6, (-.24, .98, .42, .10), (.24, .98, .42, .07)); mani('doomstadt-23f', X - 3.35, -2.4, -14, (-.04, 1.32, .25), (.05, 1.22, .28))
    # two kissing behind the band
    hk = (k1.b, k2.b); k1.reach('R', (X - 5.45, 1.18, -4.72), t=t, dur=200, fade=.01, point=(1, 0, .2), palm=(0, 0, 1)); k2.reach('L', (X - 5.70, 1.34, -4.72), t=t, dur=200, fade=.01, point=(-1, .2, .2), palm=(0, 0, 1))
    k1.lean(x=10, t=t, fade=.01); k2.lean(x=8, t=t, fade=.01); k1.look('doomstadt-33f', t=t, head=1.); k2.look('doomstadt-31m', t=t, head=1.); k1.mood('sorriso', .4, t=t); k2.mood('sorriso', .4, t=t)
    sc.cut('free', t=t, eye=(X + 3.2, 4.3, -13.2 + 2.2), at=(X - .6, 2.1, 3.5), eye2=(X + 2.6, 3.7, -9.6), fov=56); sc.wait(3.4)
    sc.cut('free', eye=(X - 2.4, 1.55, .9), at=(X - 4.55, 1.55, -2.6), eye2=(X - 2.9, 1.55, .6), fov=44); sc.wait(2.6)
    sc.cut('free', eye=(X + .15, 1.58, -2.7), at=(X, 1.34, 0), eye2=(X - .1, 1.56, -2.5), fov=40); sc.wait(1.0)
    R.dice(5, (0, 'free', D(eye=(X + .65, 1.62, -1.25), at=(X - .2, 1.48, 0), eye2=(X + .6, 1.61, -1.2), fov=36)), look=False, dopo=.35)
    ve.mood('sorriso', .8, t=sc.t); R.dice(6, (0, 'free', D(eye=(X - .65, 1.62, -1.25), at=(X + .2, 1.52, 0), eye2=(X - .6, 1.61, -1.2), fov=36)), look=False, dopo=.2)
    dn.look((X + .1, .0, .05), t=sc.t, head=.9); sc.cut('free', eye=(X + .5, 1.62, -1.7), at=(X - .05, 1.3, 0), eye2=(X + .45, 1.6, -1.6), fov=38); sc.wait(1.3); dn.look('vecchio', t=sc.t)
    # a child steals a sweet
    t = sc.t; M['dolce'] = t; kd.mood('sorriso', .5, t=t); kd.look((X + 4.6, .84, -1.85), t=t, head=.9)
    dolce = Cosa(R, box(.055, .04, .055, (0, 0, 0)), mat('flat', '#e8a0b0', rim=.3)).qui((X + 4.62, .84, -1.72), 20, t=t - 8.)
    kd.lean(x=14, t=t + .3, fade=.4); kd.reach('R', (X + 4.60, .90, -1.72), t=t + .5, dur=.9, fade=.45, point=(.1, -.2, -1), palm=(0, -1, 0)); dolce.mano('doomstadt-53k', 'R', t=t + 1.25, off=(0, .03, 0))
    kd.look((X - 1, 1.4, 0), t=t + 1.35, head=.8); kd.lean(0, t=t + 1.5, fade=.3); kd.go((X + 5.3, -.2), (X + 7.2, 1.6), t=t + 1.7, speed=2.2, end='fermo')
    sc.cut('free', t=t, eye=(X + 2.6, 1.42, -.55), at=(X + 4.55, .95, -1.55), eye2=(X + 2.75, 1.40, -.65), fov=44); sc.wait(2.7)
    sc.cut('free', eye=(X - 5.0, 1.62, -6.7), at=(X - 5.56, 1.45, -4.55), eye2=(X - 5.2, 1.60, -6.35), fov=40); sc.wait(2.2)
    # the dance turns; above them the White has stopped: it bends, like somebody reading
    t = sc.t; M['china'] = t + .4; sc.cut('free', t=t, eye=(X + 3.6, 1.5, -6.2), at=(X - .8, 2.6, 3.0), eye2=(X + 2.4, 1.4, -5.6), at2=(X - .4, 4.6, 5.0), fov=62); sc.wait(3.8)
    # grandfather and grandchild on the bench
    t = sc.t; bm.at(X + 3.75, 2.2, 180, t=t, y=.49 - sedile(bm.b), do='seduto'); ve.release(t=t, fade=.01); ve.lean(0, t=t, fade=.01); ve.at(X + 3.05, 2.22, 180, t=t, y=.49 - sedile(ve.b), do='seduto'); ve.look('bimba', t=t, head=.8)
    dn.release(t=t, fade=.01); dn.lean(0, t=t, fade=.01); dn.at(X + 1.3, .4, 90, t=t)
    bm.look((X + 2., 8., 14.), t=t, head=.9); bm.mood('stupore', .7, t=t)
    R.dice(7, (0, 'free', D(eye=(X + 3.35, 1.20, .40), at=(X + 3.42, 1.04, 2.2), eye2=(X + 3.35, 1.18, .55), fov=44)), look=False, dopo=.25)
    ve.look((X + 2., 9., 14.), t=sc.t, head=.85); ve.mood('calmo', 1., t=sc.t); ve.reach('L', (X + 3.93, .98, 2.32), t=sc.t + .3, dur=30, fade=.9, point=(1, -.3, -.3), palm=(0, 0, 1))
    R.dice(8, (0, 'free', D(eye=(X + 2.55, 1.30, .55), at=(X + 3.2, 1.18, 2.2), eye2=(X + 2.65, 1.28, .72), fov=36)), look=False, dopo=.5)
    # the lanterns turn white, one by one. The band ends its piece. Then nothing
    t = sc.t; M['bianche'] = t; sc.cut('free', t=t, eye=(X - 1.5, 2.6, -10.4), at=(X - .2, 2.3, 2.5), eye2=(X - .6, 3.4, -11.6), fov=54); sc.wait(3.6); M['fine_banda'] = sc.t + .4
    ve.look('bimba', t=sc.t); bm.look((X + 3.4, 3.3, 5.), t=sc.t); sc.cut('free', eye=(X + 3.4, 1.28, .5), at=(X + 3.4, 1.05, 2.2), eye2=(X + 3.4, 1.26, .7), fov=40); sc.wait(1.6)
    t = sc.t; sc.fade(1, 0, 1.2, t=t + .1, col=(1, 1, 1)); M['niente'] = t + 1.3; sc.wait(2.2)
    # ------------------------------------------------ far away, ten rings ring together
    t = sc.t; M['anelli'] = t
    for r in (dn, ve, b1, b2, b3, b4, k1, k2, kd, bm): r.leave(t)
    st.suona = lambda t_: float(np.clip((t_ - M['anelli'] - .7) / .15, 0, 1) * np.clip((M['anelli'] + 3.4 - t_) / .5, 0, 1))
    sc.fade(0, 1, .5, t=t, col=(1, 1, 1))
    for i in range(10): sc.sfx('anello', t=t + .72 + .006 * i, gain=.22, seed=i)
    sc.cut('free', t=t, eye=(-4000.0 + .55, 1.42, 1.55), at=(-4000.0, 1.22, -.72), eye2=(-4000.0 + .40, 1.40, 1.25), fov=46); sc.wait(3.3)
    # ------------------------------------------------ the terrace again, and the sky is in its place
    t = sc.t; M['ritorno'] = t; doom.enter(t); sv.enter(t); sc.cut('free', t=t, eye=(-3.1, 2.2, 1.8), at=(.6, 2.0, 7.5), eye2=(-2.9, 2.2, 2.1), fov=54); doom.look((0, .9, 6.6), t=t, head=.8); doom.lean(x=7, t=t, fade=.01); sc.wait(2.0)
    R.dice(9, (0, 'free', D(eye=(-1.35, 1.72, 7.6), at=(.0, 1.66, 5.6), eye2=(-1.15, 1.70, 7.35), fov=36)), look=False, dopo=.5)
    sc.cut('free', eye=(5.6, 1.6, 10.2), at=(-.6, .9, 5.4), eye2=(6.2, 1.8, 10.8), fov=46); sc.wait(2.2)
    return R.fine(.3, .9)
