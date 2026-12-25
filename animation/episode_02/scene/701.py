"""701 — un voto in due. Una lavagna con tre croci, un secondo di troppo, e un molo largo due uomini"""
from ink.regista import *; from ink.ep2b import Monastero; from ink.ep2g import *
from ink.build import picture
from ink import luoghi as Lu

def lavagna():
    from PIL import Image, ImageDraw
    im = Image.new('RGBA', (640, 420), (38, 52, 50, 255)); d = ImageDraw.Draw(im); q = np.random.default_rng(3); CH = (226, 230, 220, 255)
    def linea(a, b, w=7): P = [(a[0] + (b[0] - a[0]) * u + q.uniform(-2, 2), a[1] + (b[1] - a[1]) * u + q.uniform(-2, 2)) for u in np.linspace(0, 1, 14)]; d.line(P, fill=CH, width=w)
    for i, x in enumerate((120, 320, 520)):
        linea((x - 34, 70), (x + 34, 138)); linea((x + 34, 70), (x - 34, 138))
        linea((x - 26, 340), (x - 14, 220)); linea((x + 26, 340), (x + 14, 220)); linea((x - 26, 340), (x + 26, 340)); linea((x - 22, 220), (x + 22, 220)); linea((x - 16, 220), (x, 190), 6); linea((x + 16, 220), (x, 190), 6)
        for a in (-1, 1): linea((x + a * 24, 205), (x + a * 66, 188), 4); linea((x + a * 24, 214), (x + a * 68, 216), 4)
        linea((x, 148), (x, 178), 4)
    linea((60, 385), (580, 385), 4)
    return im

def scene():
    mo, pier = Monastero('sera'), Molo(); R = Regia(701, mo, 'aperto', ['vento .18', 'sutura .06'], 'voto', dentro=.6, side=1, far=2.8); sc, M = R.sc, R.M; sc.saldo = 1; D = dict; R.fov_ = dict(cu=30, mcu=38, ms=46)
    st, sam, shc, won, buk, gam, mba, nat, sh, na, ra = R.cast('steve -.95 5.15 6 fermo +no; sam -2.45 7.25 172 fermo; shangchi -1.35 7.75 182 fermo; wong -3.55 6.65 144 fermo; bucky -.20 7.55 196 fermo; gambit .65 6.75 222 fermo; mbaku -4.25 5.55 112 fermo; natasha -3.05 8.30 166 fermo; '
        'shuri -.62 1.0 90 fermo - +no; namor .62 1.0 270 fermo - +no; ramonda .0 .72 0 fermo - +no')
    # the board on its legs, and the little machine that speaks
    mo.put(join([box(1.42, .96, .05, (-2.35, .86, 4.72), 8)] + [rope([(-2.35 + a * .64, 1.0, 4.70), (-2.35 + a * .80, 0, 4.95)], .030, 7) for a in (1, -1)] + [rope([(-2.35, 1.6, 4.68), (-2.35, 0, 4.15)], .030, 7)]), mat('wood', '#7a5436', '#573a26', p=(.10, 0, .9, .004), rim=0))
    lv = picture(Lu.tx(lavagna()), 1.30, .84, (-2.346, .92, 4.752), 8); sc.draw(lambda C: C.sc.stage is mo and C.pg.draw(lv, Lu.PIC, flags=16 | 32))
    mo.put(join([box(.46, .05, .46, (.35, .72, 5.55))] + [box(.04, .72, .04, (.35 + a * .18, 0, 5.55 + b * .18)) for a in (1, -1) for b in (1, -1)]), mat('wood', '#6a4630', '#492e20', p=(.10, 0, .9, .004), rim=0))
    mo.put(box(.30, .12, .30, (.35, .77, 5.55)), mat('wood', '#4a2c20', '#2e1c14', p=(.08, 0, .9, .004), rim=.3))
    disco = join([cyl(.125, .008, (0, 0, 0), 28), cyl(.042, .010, (0, 0, 0), 16, g=1), box(.02, .012, .07, (0, 0, .07), g=1)]); corno = join([rope([(.10, .90, 5.45), (.14, 1.00, 5.50), (.12, 1.06, 5.62)], .016, 8), turned([(.018, 0), (.030, .08), (.065, .15), (.14, .20)], (.12, 1.06, 5.62), 20, rot=RX(62))])
    mo.put(corno, mat('metal', '#c89a48', '#ffe8a8', '#e0b868', '#5a3c18', p=(.3, .9, .4, 0, 0)))
    M['voce'] = 1e9; sc.draw(lambda C: C.sc.stage is mo and C.pg.draw(disco, [mat('metal', '#20202a', '#8890a0', '#40404c', '#101014', p=(.4, .9, .3, 0, 0)), mat('flat', '#b0403a', rim=0)], xf=X4((.35, .895, 5.55), 260. * max(0., C.tt - M['voce']))))
    for r in (sam, shc, won, buk, gam, mba, nat): r.look('steve', t=-1, head=.85); r.mood('serio', .6, t=-1)
    mba.arms('conserte', t=-1, fade=.01); won.arms('dietro', t=-1, fade=.01); st.look((-2.3, 1.3, 4.7), t=-1, head=.8); st.mood('stanco', .7, t=-1)
    sc.cut('free', t=0, eye=(1.9, 2.5, 11.4), at=(-2.0, 1.15, 5.6), eye2=(1.4, 2.3, 10.6), fov=48); sc.wait(2.6)
    sc.cut('free', eye=(-2.05, 1.45, 6.6), at=(-2.35, 1.33, 4.72), eye2=(-2.12, 1.42, 6.25), fov=40, hide=('sam', 'shangchi', 'natasha', 'wong', 'mbaku', 'bucky', 'gambit', 'steve')); sc.wait(2.0)
    st.look('sam', t=sc.t + .3); R.dice(1, (0, 'sam', 160, 'cu', D(push=.04)), look=False, dopo=.15)
    # one second too long
    st.look('sam', t=sc.t); st.mood('triste', .6, t=sc.t); sc.cut('cu', 'steve', az=8, fov=30, push=.06); sc.sfx('cuore', t=sc.t + .4, gain=.3); sc.wait(1.5)
    st.look((-1.6, .9, 6.6), t=sc.t); R.dice(2, (0, 'steve', 2, 'cu', D(push=.03)), look=False, dopo=.35)
    sam.mood('dubbio', .6, t=sc.t); sc.cut('cu', 'sam', az=158, fov=28, push=.05); sc.wait(1.3)
    st.look((-2.35, 1.35, 4.72), t=sc.t); st.turn(-62, t=sc.t + .1, fade=.8); sc.cut('free', eye=(.55, 1.70, 6.9), at=(-1.6, 1.30, 4.9), eye2=(.45, 1.68, 6.75), fov=40); sc.wait(1.5)
    # the voice on the record
    t = sc.t; M['voce'] = t; sc.sfx('disco_graffio', t=t + .05, gain=.35) if False else sc.sfx('scintilla', t=t + .02, gain=.12)
    for r in (sam, shc, won, buk, gam, mba, nat, st): r.look((.35, 1.0, 5.55), t=t + .15 + .08 * sc.roles.__len__() % 3, head=.7)
    R.dice(3, (0, 'free', D(eye=(1.25, 1.38, 6.85), at=(.20, .98, 5.50), eye2=(1.12, 1.34, 6.65), fov=34)), look=False, dopo=.2)
    sc.cut('free', eye=(1.6, 1.75, 4.6), at=(-2.2, 1.25, 7.0), eye2=(1.3, 1.72, 4.7), fov=52); sc.wait(1.6)
    # ------------------------------------------------ the pier, two men wide
    t = sc.t; M['molo'] = t; sc.su(pier); sc.bed('acqua', t, None, .25)
    for r in (st, sam, shc, won, buk, gam, mba, nat): r.leave(t)
    for r in (sh, na, ra): r.enter(t)
    sh.look('namor', t=t); na.look((.3, .4, 30), t=t, head=.5); ra.look('shuri', t=t); sh.mood('serio', .7, t=t); na.mood('duro', .5, t=t); ra.mood('calmo', 1., t=t); na.arms('conserte', t=t, fade=.01)
    ra.reach('R', (-.17, .96, 1.02), t=t, dur=200, fade=.01, point=(.6, 0, .8), palm=(1, 0, 0)); ra.reach('L', (.17, .96, 1.02), t=t, dur=200, fade=.01, point=(-.6, 0, .8), palm=(-1, 0, 0))
    PENT = join([turned([(0, 0), (.13, .005), (.15, .04), (.148, .15), (.16, .16), (.150, .17), (.14, .165)], (0, 0, 0), 24), rope([(.15, .12, 0), (.20, .135, 0), (.15, .15, 0)], .011, 6), rope([(-.15, .12, 0), (-.20, .135, 0), (-.15, .15, 0)], .011, 6)]); CIBO = join([cyl(.138, .01, (0, .14, 0), 20)])
    M['dona'] = 1e9
    def pentola(C):
        if C.sc.stage is not pier: return
        if C.t < M['dona']: p = (C.hand('ramonda', 'R')[:3, 3] + C.hand('ramonda', 'L')[:3, 3]) / 2 + [0, -.075, .02]
        else: p = (C.hand('namor', 'R')[:3, 3] + C.hand('namor', 'L')[:3, 3]) / 2 + [0, -.075, 0]
        C.pg.draw(PENT, mat('metal', '#5c6474', '#d0dae4', '#8c98a8', '#1b1f2a', p=(.3, .8, .3, 0, 0)), xf=X4(p, 0)); C.pg.draw(CIBO, mat('flat', '#c89a52', '#9a6a30', rim=0), xf=X4(p, 0))
        FX.cards(C, np.stack([p + [.02 * np.sin(C.tt * 2 + j), .20 + .05 * ((C.tt * .5 + j / 3.) % 1) * 3, 0] for j in range(3)]), .08, .08, FX.GLOW('#ffffff', '#d8d0d8', .08, .2))
    sc.draw(pentola)
    sc.cut('free', t=t, eye=(1.7, 2.3, -6.2), at=(0, 1.2, 4.0), eye2=(1.2, 2.1, -5.2), fov=46); sc.wait(2.6)
    R.dice(4, (0, 'free', D(eye=(.75, 1.66, -1.5), at=(-.28, 1.52, 1.0), eye2=(.65, 1.64, -1.25), fov=36)), look=False, dopo=.3)
    na.look('shuri', t=sc.t); R.dice(5, (0, 'free', D(eye=(-.75, 1.68, -1.5), at=(.30, 1.56, 1.0), eye2=(-.65, 1.66, -1.3), fov=36)), look=False, dopo=.3)
    ra.look('namor', t=sc.t); ra.turn(-42, t=sc.t, fade=.5) if False else ra.turn(48, t=sc.t + 1.9, fade=.5); ra.mood('mezzo', 1., t=sc.t)
    R.dice(6, (0, 'free', D(eye=(-.62, 1.52, 2.75), at=(.02, 1.42, .78), eye2=(-.56, 1.50, 2.55), fov=30)), look=False, dopo=.3)
    # he takes the pot
    t = sc.t; na.arms(None, t=t, fade=.4); na.look('ramonda:handR', t=t, head=.9); na.reach('R', (.33, 1.02, .86), t=t + .1, dur=60, fade=.5, point=(-.9, 0, .4), palm=(0, 1, 0)); na.reach('L', (.33, 1.02, 1.12), t=t + .1, dur=60, fade=.5, point=(-.9, 0, -.4), palm=(0, 1, 0))
    ra.reach('R', (.20, 1.0, .84), t=t + .2, dur=1.1, fade=.45, point=(1, 0, .2), palm=(0, 0, 1)); ra.reach('L', (.20, 1.0, 1.10), t=t + .2, dur=1.1, fade=.45, point=(1, 0, -.2), palm=(0, 0, -1)); M['dona'] = t + .85; na.mood('mezzo', .8, t=t + 1.0)
    sc.cut('free', t=t, eye=(.05, 1.75, -2.0), at=(.22, 1.12, 1.0), eye2=(.08, 1.72, -1.8), fov=38); sc.sfx('ferro_stretto', t=t + .85, gain=.2); sc.wait(2.2)
    # behind them, without a word from anybody, the Fleet turns its bows
    t = sc.t; M['prua'] = t; pier.gira = lambda t_: float(np.clip((t_ - t - .2) / 3.6, 0, 1)); sc.sfx('corno_nave' if False else 'vento_alto', t=t + .1, gain=.3, dur=4.)
    sc.cut('free', t=t, eye=(.3, 2.5, -3.6), at=(0, 1.6, 20.), eye2=(.25, 2.9, -4.2), at2=(0, 1.2, 24.), fov=52); sc.wait(2.4); na.look((0, 1.5, 30), t=sc.t - .3); sh.look((-3, 1.5, 30), t=sc.t - .2); sc.wait(2.2)
    return R.fine(.3, 1.)
