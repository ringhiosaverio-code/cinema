"""803 — senza maniglia. La stessa lavagna, un gesso che scrive da solo, e un uomo che riconosce la mano di chi lo ha chiuso dietro una porta"""
from ink.regista import *; from ink.ep2b import Monastero; from ink.ep2g import *
from ink.build import picture
from ink import luoghi as Lu
from ink import fx as FX

RIGHE = 14
def lavagna(n):
    from PIL import Image, ImageDraw
    im = Image.new('RGBA', (640, 420), (38, 52, 50, 255)); d = ImageDraw.Draw(im); q = np.random.default_rng(3); CH = (226, 230, 220, 255)
    for i, (x, y) in enumerate(((70, 80), (170, 60), (265, 105), (90, 185), (195, 165), (75, 300), (180, 275), (265, 215), (260, 330))):
        P = [(x + (44 + q.uniform(-9, 9)) * np.cos(a), y + (40 + q.uniform(-9, 9)) * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 11)[:-1]]
        d.polygon(P, fill=(244, 246, 240, 255) if i in (2, 5) else None); d.line(P + P[:1], fill=CH, width=5)
    d.line([(335, 30), (335, 390)], fill=CH, width=4); r = np.random.default_rng(9)
    for k in range(n): # rows, tight and perfect
        y = 44 + k * 25; u = 356
        while u < 610:
            w = r.integers(8, 15); d.line([(u, y), (u + w * .4, y - 9), (u + w * .7, y), (u + w, y - 6)], fill=CH, width=2); u += w + int(r.integers(3, 9))
    return im

def scene():
    mo = Monastero('mattino'); R = Regia(803, mo, 'aperto', ['vento .12'], 'senza_maniglia', dentro=.5, side=1, far=2.8); sc, M = R.sc, R.M; sc.saldo = 1; D = dict; R.fov_ = dict(cu=30, mcu=38, ms=46); V = V3
    T = lambda k: M.get(k, 1e9)
    st, sam, nam, sto, ton, log, won, nat, yel, shu = R.cast('steve -1.05 5.35 10 fermo +no; sam -1.95 7.3 176 fermo +no; namor .15 7.5 212 fermo +no; storm -3.35 6.9 138 fermo +no; tony 1.15 6.15 232 fermo +no; logan -4.15 5.7 116 fermo +no; wong -3.0 8.35 150 fermo +no; natasha 1.75 8.05 208 fermo +no; yelena 2.55 7.55 236 fermo +no; shuri .95 8.55 196 fermo +no')
    carl = sc.role('carl', at=(2.6, 5.5), yaw=262, do='fermo', talk=(('parla1',), .0)); carl.look('tony:head', t=-1, head=.7)
    # the board, the bowls turned over, the little machine
    mo.put(join([box(1.42, .96, .05, (-2.35, .86, 4.72), 8)] + [rope([(-2.35 + a * .64, 1.0, 4.70), (-2.35 + a * .80, 0, 4.95)], .030, 7) for a in (1, -1)] + [rope([(-2.35, 1.6, 4.68), (-2.35, 0, 4.15)], .030, 7)]), mat('wood', '#7a5436', '#573a26', p=(.10, 0, .9, .004), rim=0))
    LV = [picture(Lu.tx(lavagna(k)), 1.30, .84, (-2.346, .92, 4.752), 8) for k in range(RIGHE + 1)]
    M['gesso'] = 1e9; M['voce'] = 1e9
    riga = lambda t: int(np.clip((t - T('gesso')) / 4.6 * RIGHE, 0, RIGHE))
    sc.draw(lambda C: C.sc.stage is mo and C.pg.draw(LV[riga(C.t)], Lu.PIC, flags=16 | 32))
    def gesso(C):
        u = (C.t - T('gesso')) / 4.6 * RIGHE
        if not 0 <= u < RIGHE: return
        k = int(u); f = u - k; px = 356 + 254 * f; py = 44 + k * 25 - 6 + 3 * np.sin(C.tt * 40)
        x = (px / 640 - .5) * 1.30; y = .92 + .84 * (1 - py / 420); c, s_ = np.cos(np.radians(8)), np.sin(np.radians(8))
        C.pg.draw(once('gesso803', lambda: rope([(0, 0, 0), (.035, -.02, .05)], .011, 7)), mat('flat', '#f4f4ec', '#d8d8d0', rim=.6), xf=X4((-2.346 + x * c + .02 * s_, y, 4.752 - x * s_ + .02 * c)))
        FX.cards(C, np.array([[-2.346 + x * c + .03 * s_, y - .02, 4.752 - x * s_ + .03 * c]]), .10, .10, FX.GLOW('#ffffff', '#c0d8ff', .7, .5))
    sc.draw(gesso)
    mo.put(join([turned([(.135, 0), (.12, .045), (.08, .085), (.045, .09), (.05, .11), (0, .112)], (x, .06, z), 20) for x, z in ((-1.45, 4.55), (-1.05, 4.62), (-.62, 4.58), (-.22, 4.68), (-1.25, 4.20))]), mat('metal', '#8a5a3a', '#f0c890', '#b07a50', '#3a2414', p=(.35, .85, .35, 0, 0)))
    mo.put(join([box(.46, .05, .46, (.35, .72, 5.55))] + [box(.04, .72, .04, (.35 + a * .18, 0, 5.55 + b * .18)) for a in (1, -1) for b in (1, -1)]), mat('wood', '#6a4630', '#492e20', p=(.10, 0, .9, .004), rim=0))
    mo.put(box(.30, .12, .30, (.35, .77, 5.55)), mat('wood', '#4a2c20', '#2e1c14', p=(.08, 0, .9, .004), rim=.3))
    disco = join([cyl(.125, .008, (0, 0, 0), 28), cyl(.042, .010, (0, 0, 0), 16, g=1), box(.02, .012, .07, (0, 0, .07), g=1)])
    mo.put(join([rope([(.10, .90, 5.45), (.14, 1.00, 5.50), (.12, 1.06, 5.62)], .016, 8), turned([(.018, 0), (.030, .08), (.065, .15), (.14, .20)], (.12, 1.06, 5.62), 20, rot=RX(62))]), mat('metal', '#c89a48', '#ffe8a8', '#e0b868', '#5a3c18', p=(.3, .9, .4, 0, 0)))
    sc.draw(lambda C: C.sc.stage is mo and C.pg.draw(disco, [mat('metal', '#20202a', '#8890a0', '#40404c', '#101014', p=(.4, .9, .3, 0, 0)), mat('flat', '#b0403a', rim=0)], xf=X4((.35, .895, 5.55), 260. * max(0., C.tt - T('voce')))))
    tutti = (st, sam, nam, sto, ton, log, won, nat, yel, shu)
    for r in tutti[1:]: r.look('steve:head', t=-1, head=.8); r.mood('serio', .7, t=-1)
    st.look((-1.2, .1, 4.4), t=-1, head=.8); st.mood('stanco', .8, t=-1); log.arms('conserte', t=-1, fade=.01)
    # ---------------------------------------------------------- the same board; two of them are white
    sc.cut('free', t=0, eye=(-1.55, 1.55, 6.4), at=(-2.35, 1.33, 4.72), eye2=(-1.85, 1.5, 6.1), fov=40, hide=('steve', 'sam', 'storm', 'logan', 'wong', 'namor')); sc.wait(1.8)
    sc.cut('free', t=sc.t, eye=(1.0, .75, 3.0), at=(-1.15, .15, 4.6), eye2=(.8, .72, 3.1), fov=40); sc.wait(1.5)
    sc.cut('free', t=sc.t, eye=(3.2, 2.9, 12.0), at=(-1.3, 1.0, 6.0), eye2=(2.6, 2.7, 11.3), fov=46); sc.wait(1.6)
    R.dice(1, (0, 'namor', 206, 'cu', D(push=.04)), look=False, dopo=.3)
    sam.look('steve:head', t=sc.t - .2)
    R.dice(2, (0, 'sam', 168, 'cu', D(push=.04)), look=False, dopo=.35)
    st.look((-1.4, 1.5, 7.3), t=sc.t, head=.9); st.mood('triste', .9, t=sc.t)
    R.dice(3, (0, 'steve', 6, 'cu', D(push=.04)), (.36, 'free', D(eye=(-.55, 1.85, 2.9), at=(-1.3, 1.2, 7.0), eye2=(-.6, 1.8, 3.15), fov=52)), (.70, 'steve', 14, 'cu', D(push=.07)), look=False, dopo=.5)
    sto.look('steve:head', t=sc.t - .3); sto.mood('duro', .9, t=sc.t - .3); st.look('storm:head', t=sc.t)
    R.dice(4, (0, 'storm', 130, 'cu', D(push=.04)), look=False, dopo=.3)
    R.dice(5, (0, 'steve', 318, 'cu', D(push=.03, hide=('logan', 'storm'))), look=False, dopo=.3)
    R.dice(6, (0, 'storm', 122, 'cu', D(push=.08)), look=False, dopo=.2)
    st.look((-1.3, .1, 5.0), t=sc.t, head=1.0); st.mood('triste', 1., t=sc.t); sc.cut('free', t=sc.t, eye=(-4.9, 1.65, 9.6), at=(-.9, 1.3, 5.9), eye2=(-4.6, 1.62, 9.2), fov=44); sc.wait(1.9)
    nam.mood('duro', .8, t=sc.t); ton.look('namor:head', t=sc.t + 1.0)
    R.dice(7, (0, 'namor', 222, 'cu', D(push=.05, hide=('tony',))), look=False, dopo=.3)
    ton.mood('triste', 1., t=sc.t); R.dice(8, (0, 'tony', 246, 'cu', D(push=.05)), look=False, dopo=.35)
    log.look('tony:head', t=sc.t - .2); R.dice(9, (0, 'logan', 112, 'cu', D(push=.04)), look=False, dopo=.2)
    t = sc.t; [r.look('wong:head', t=t + .05 * i, head=1.0) for i, r in enumerate(tutti) if r is not won]; carl.look('wong:head', t=t, head=1.0)
    sc.cut('free', t=t, eye=(-1.2, 1.9, 4.0), at=(-2.6, 1.35, 8.0), eye2=(-1.3, 1.88, 4.3), fov=48); sc.wait(1.5)
    R.dice(10, (0, 'wong', 156, 'cu', D(push=.06)), look=False, dopo=.5)
    # ---------------------------------------------------------- the voice, and the chalk that writes by itself
    t = sc.t; M['voce'] = t - .2; [r.look((.35, .9, 5.55), t=t + .2 + .04 * i, head=1.0) for i, r in enumerate(tutti)]
    R.dice(11, (0, 'free', D(eye=(1.35, 1.55, 6.55), at=(.25, .95, 5.55), eye2=(1.1, 1.45, 6.3), fov=34, hide=('tony', 'natasha', 'yelena', 'carl'))), look=False, dopo=.2)
    t = sc.t; M['gesso'] = t + .1; [r.look((-2.35, 1.35, 4.75), t=t + .2 + .05 * i, head=1.0) for i, r in enumerate(tutti)]; carl.look((-2.35, 1.35, 4.75), t=t, head=1.0); [r.mood('stupore', .8, t=t + .6) for r in (sam, sto, nam, yel, shu)]
    sc.cut('free', t=t, eye=(-1.55, 1.5, 6.1), at=(-2.2, 1.34, 4.75), eye2=(-1.75, 1.46, 5.75), fov=36, hide=('steve', 'sam', 'storm', 'logan', 'wong', 'namor', 'tony')); [sc.sfx('gessetto', t=t + .15 + .42 * i, gain=.6, seed=i) for i in range(11)]; sc.wait(4.7)
    R.dice(12, (0, 'free', D(eye=(-3.4, 1.55, 5.9), at=(-2.2, 1.35, 4.75), eye2=(-3.2, 1.52, 5.75), fov=40, hide=('logan', 'storm', 'steve'))), look=False, dopo=.3)
    nam.mood('paura', 1., t=sc.t); sc.cut('cu', 'namor', az=214, fov=30, push=.06, hide=('tony',)); sc.wait(1.6)
    # ---------------------------------------------------------- only one writes that in four minutes
    ton.turn(276, t=sc.t - .3, fade=.6); ton.look((.35, 1.5, 5.55), t=sc.t, head=.7); ton.mood('dubbio', .8, t=sc.t); ton.go((1.05, 5.95), t=sc.t, speed=.6, yaw=278, end='fermo')
    R.dice(13, (0, 'tony', 262, 'cu', D(push=.04)), look=False, dopo=.4)
    ton.mood('duro', 1., t=sc.t); ton.look((.35, 1.5, 5.55), t=sc.t - .3, head=.7)
    ing = sc.role('ingegnere', at=(10.3, 5.2), yaw=270, do='fermo', talk=(('parla4',), .0)); ing.leave(0)
    ing.look('tony:head', t=0, head=.7)
    L14 = sc.t; a14 = sc.say('803.14', gest=0, look=False); D14 = a14['t1'] - a14['t0']
    sc.cut('cu', 'tony', az=270, t=L14 - .06, push=.05, fov=30); sc.cut('free', t=L14 + .34 * D14, eye=(1.7, 1.6, 7.6), at=(.4, 1.1, 5.55), eye2=(1.55, 1.55, 7.2), fov=40, hide=('natasha', 'yelena', 'shuri')); sc.cut('cu', 'tony', az=286, t=L14 + .58 * D14, push=.09, fov=28)
    sc.t = a14['t1'] + .5
    # ---------------------------------------------------------- the pressed suit comes through the wall
    t = sc.t; M['muro'] = t + .25; ing.enter(t + .25); ing.at(10.35, 5.3, 270, t=t + .25); ing.go((3.55, 5.55), t=t + .3, speed=2.3, yaw=274, end='fermo')
    for i, r in enumerate(tutti): r.look('ingegnere:head', t=t + .4 + .05 * i, head=.9)
    carl.look('ingegnere:head', t=t + .3, head=1.0); ton.turn(90, t=t + .5, fade=.8)
    def muro(C):
        u = (C.t - T('muro') + .25) / .9
        if 0 <= u <= 1: FX.cards(C, np.array([[10.35, 1.2, 5.3]]), 2.2, 2.8, FX.GLOW('#d8e8ff', '#5a6ce0', .9 * np.sin(np.pi * u), .8))
        v = (C.t - T('apre') + .25) / .7
        if 0 <= v <= 1: FX.cards(C, np.array([[3.5, 1.25, 5.55]]), 1.9, 2.9, FX.GLOW('#e8f0ff', '#6a80ff', .95 * np.sin(np.pi * v), .85))
        w = (C.t - T('via') + .2) / .6
        if 0 <= w <= 1: FX.cards(C, np.array([[3.5, 1.25, 5.55]]), 2.6 * (1 - .7 * w), 3.4, FX.GLOW('#ffffff', '#6a80ff', np.sin(np.pi * w), .95))
    M['apre'] = 1e9; M['via'] = 1e9; sc.draw(muro); sc.sfx('metallo_vibra', t=t + .25, gain=.8); sc.sfx('boato', t=t + .3, gain=.45)
    sc.cut('free', t=t, eye=(6.2, 1.55, 9.0), at=(9.0, 1.2, 5.2), eye2=(5.6, 1.55, 8.6), at2=(4.6, 1.2, 5.5), fov=46); sc.wait(3.3)
    t = sc.t; M['apre'] = t + .5; ing.leave(M['apre']); mk = sc.role('maker', at=(3.55, 5.55), yaw=274, do='fermo', talk=(('parla4',), .0)); mk.leave(0); mk.enter(M['apre']); mk.look('tony:head', t=M['apre'], head=.9)
    sc.cut('free', t=t, eye=(1.2, 1.55, 6.9), at=(3.55, 1.25, 5.55), eye2=(1.35, 1.6, 6.6), fov=42, hide=('tony', 'natasha', 'yelena', 'carl', 'shuri')); sc.sfx('ferro_stretto', t=t + .3, gain=.9); sc.sfx('metallo_taglio', t=t + .5, gain=.6); sc.wait(1.9)
    ton.look('maker:head', t=sc.t, head=1.0)
    R.dice(15, (0, 'maker', 262, 'cu', D(push=.05, hide=('tony', 'carl'))), look=False, dopo=.3)
    st.turn(62, t=sc.t - .4, fade=.6); st.look('maker:head', t=sc.t - .3, head=1.0); st.mood('duro', 1., t=sc.t)
    R.dice(16, (0, 'steve', 68, 'cu', D(push=.05, hide=('tony',))), look=False, dopo=.25)
    mk.look('steve:head', t=sc.t - .2, head=.9)
    R.dice(17, (0, 'maker', 270, 'cu', D(push=.03, hide=('tony', 'carl'))), (.42, 'free', D(eye=(1.0, 1.15, 7.4), at=(3.4, 1.35, 5.55), eye2=(1.15, 1.1, 7.0), fov=40, hide=('natasha', 'yelena', 'shuri', 'carl'))), (.74, 'maker', 282, 'cu', D(push=.10, hide=('tony', 'carl'))), look=False, dopo=.35)
    t = sc.t; M['via'] = t + .35; mk.leave(M['via']); sc.sfx('tonfo', t=t + .4, gain=.7); sc.sfx('vento_alto', t=t + .35, gain=.5, dur=2.0)
    sc.cut('free', t=t, eye=(1.0, 1.6, 8.0), at=(3.5, 1.2, 5.55), eye2=(.9, 1.6, 8.2), fov=42, hide=('natasha', 'yelena', 'shuri')); sc.wait(1.3)
    sc.cut('free', t=sc.t, eye=(-1.9, 1.45, 5.9), at=(-2.2, 1.34, 4.75), eye2=(-2.0, 1.43, 5.6), fov=34, hide=('steve', 'sam', 'storm', 'logan', 'wong', 'namor', 'tony')); sc.wait(1.4)
    # ---------------------------------------------------------- they go: Storm first, then Namor without looking at Shuri
    t = sc.t; st.turn(12, t=t, fade=.6); st.look((-1.2, .2, 6.6), t=t, head=.9); st.mood('triste', 1., t=t)
    for r, dt, x, v in ((sto, .0, -.9, 1.25), (nam, 1.5, .5, 1.2), (log, 3.0, -1.5, 1.3), (won, 3.5, -.4, 1.1), (shu, 4.4, 1.0, 1.05), (sam, 5.6, -.2, 1.0)):
        r.go((x * 1.4, 9.8), (x * .6, 14.4), (x * .5, 22.0), t=t + dt, speed=v, end=None); r.look((x * .4, 1.4, 20), t=t + dt, head=.8); r.mood('triste', .7, t=t + dt)
    nam.look((-.5, 1.3, 20), t=t + 1.3, head=1.0); shu.look('namor:head', t=t + 1.6, head=1.0)
    sc.sfx('passi_corsa', t=t + .3, gain=.14, dur=5.0)
    sc.cut('free', t=t, eye=(-4.8, 2.4, 4.2), at=(.2, 1.0, 10.0), eye2=(-4.4, 2.3, 4.6), fov=50); sc.wait(3.4)
    sc.cut('free', t=sc.t, eye=(.4, 1.6, 12.6), at=(.3, 1.35, 8.0), eye2=(.3, 1.6, 13.2), fov=44); sc.wait(3.2)
    # two sisters
    for r in (sto, nam, log, won, shu, sam): r.leave(sc.t)
    nat.turn(120, t=sc.t - .6, fade=.5); yel.turn(300, t=sc.t - .6, fade=.5); nat.look('yelena:head', t=sc.t, head=.9); yel.look((0, 1.2, 14), t=sc.t, head=.6); nat.mood('calmo', .7, t=sc.t); yel.mood('triste', .7, t=sc.t)
    R.dice(18, (0, 'natasha', 98, 'cu', D(push=.04, hide=('yelena', 'carl'))), look=False, dopo=.25)
    yel.look('natasha:head', t=sc.t - .2, head=.8); yel.mood('sorriso', .5, t=sc.t)
    R.dice(19, (0, 'yelena', 322, 'cu', D(push=.05, hide=('natasha', 'carl', 'tony'))), look=False, dopo=.5)
    nat.go((.6, 10.5), (.1, 15.2), (0, 22), t=sc.t, speed=1.15, end=None)
    # the boy
    ton.turn(62, t=sc.t - .8, fade=.6); ton.go((1.75, 5.8), t=sc.t - .7, speed=.8, yaw=104, end='fermo'); ton.look((.4, 1.5, 14), t=sc.t, head=.5); ton.mood('triste', .9, t=sc.t)
    ton.look((2.6, 1.3, 5.5), t=sc.t, head=.6); t = sc.t; ton.reach('R', (1.66, 1.45, 5.62), t=t + .3, dur=1.6, fade=.6, point=(.2, .3, -1), palm=(-1, 0, 0)); carl.look('tony:head', t=t, head=1.0)
    sc.cut('free', t=t, eye=(2.9, 1.5, 8.2), at=(1.9, 1.15, 5.7), eye2=(2.8, 1.48, 7.9), fov=40); sc.sfx('mantello', t=t + .4, gain=.6, dur=.8); sc.wait(1.6)
    carl.mood('paura', .7, t=sc.t)
    R.dice(20, (0, 'carl', 286, 'cu', D(push=.05, hide=('tony', 'yelena'))), look=False, dopo=.15)
    t = sc.t; ton.look((2.6, 1.3, 5.5), t=t, head=.6); ton.mood('stupore', 1., t=t + .1); sc.cut('cu', 'tony', az=88, fov=28, push=.08, hide=('carl',)); sc.sfx('cuore', t=t + .2, gain=.8); sc.wait(1.5)
    R.dice(21, (0, 'tony', 96, 'cu', D(push=.04, hide=('carl',))), look=False, dopo=.4)
    carl.mood('dubbio', .9, t=sc.t)
    R.dice(22, (0, 'carl', 274, 'cu', D(push=.06, hide=('tony', 'yelena'))), look=False, dopo=.9)
    # ---------------------------------------------------------- at the gate, on foot, a man with an iron arm and a jar
    t = sc.t; yel.leave(t); nat.leave(t)
    bk = sc.role('bucky', at=(0, 16.4), yaw=180, do='fermo', talk=(('parla2',), .0)); bk.leave(0); bk.enter(t); bk.go((0, 14.2), t=t, speed=.9, yaw=180, end='fermo'); bk.look('steve:head', t=t, head=.9); bk.mood('calmo', .7, t=t)
    st.turn(2, t=t - .2, fade=.5); st.go((-.1, 12.6), t=t - 2.2, speed=2.2, yaw=0, end='fermo'); st.look('bucky:head', t=t, head=1.0); st.mood('stupore', .9, t=t)
    vaso = once('vaso803', lambda: cyl(.055, .12, (0, -.06, 0), 16)); tappo = once('tappo803', lambda: cyl(.058, .022, (0, .06, 0), 16))
    def vasetto(C):
        if not C.on('bucky') or C.t < T('porta'): return
        p = np.asarray(C.hand('bucky', 'R'), float)[:3, 3]
        C.pg.draw(vaso, mat('metal', '#d8931c', '#ffe8a0', '#f0b040', '#6a3c08', p=(.3, .9, .4, 0, 0), rim=1.), xf=X4(p + [0, .02, -.04])); C.pg.draw(tappo, mat('flat', '#8a8e96', '#5a5e66', rim=.5), xf=X4(p + [0, .02, -.04]))
    M['porta'] = t; sc.draw(vasetto); bk.reach('R', (-.17, 1.17, 13.9), t=t + .9, dur=300, fade=.7, point=(.2, .1, -1), palm=(.3, 1, 0))
    sc.cut('free', t=t, eye=(1.5, 1.6, 8.4), at=(0, 1.25, 14.4), eye2=(1.1, 1.55, 9.8), fov=40, hide=('carl', 'tony')); sc.sfx('passi_corsa', t=t + .2, gain=.12, dur=2.0); sc.wait(2.8)
    R.dice(23, (0, 'bucky', 204, 'cu', D(push=.04, hide=('steve',))), look=False, dopo=.3)
    st.mood('triste', 1., t=sc.t); R.dice(24, (0, 'steve', 24, 'cu', D(push=.07, hide=('bucky',))), look=False, dopo=.35)
    bk.mood('mezzo', .8, t=sc.t)
    R.dice(25, (0, 'bucky', 156, 'cu', D(push=.05, hide=('steve',))), (.62, 'free', D(eye=(2.6, 1.55, 13.4), at=(-.05, 1.25, 13.4), eye2=(2.45, 1.52, 13.4), fov=40, hide=('tony', 'carl'))), look=False, dopo=1.0)
    sc.cut('free', t=sc.t, eye=(-6.2, 4.6, 3.2), at=(.2, .8, 12.0), eye2=(-6.6, 5.0, 2.6), fov=48); sc.wait(2.2)
    return R.fine(.4, 1.4)
