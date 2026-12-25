"""901 — chi abbiamo. Due serrature, una chiave con un sole, e una donna che dietro un vetro aveva già la domanda pronta"""
from ink.regista import *; from ink.ep2 import Volta; from ink.ep2i import *
from ink.build import picture
from ink import luoghi as Lu

def targa(nome):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGBA', (512, 96), (58, 44, 24, 255)); d = ImageDraw.Draw(im); f = ImageFont.load_default(size=58); d.rectangle((5, 5, 506, 90), outline=(214, 180, 110, 255), width=4)
    w = d.textlength(nome, font=f); d.text(((512 - w) / 2, 18), nome, font=f, fill=(248, 226, 170, 255)); return im

def scene():
    vo = Volta(); ser = Serratura(); vo.lampade = [((.3, 2.5, 2.0), '#cfe8ff', 3.4), ((.0, 2.5, 4.4), '#ffdcaa', 4.2), ((-1.5, 2.4, -.8), '#a8c8ff', 4.0)]
    R = Regia(901, vo, 'grotta', ['dormienti .20'], 'quiete9', dentro=.4, side=1, far=2.6); sc, M = R.sc, R.M; sc.saldo = 1; D = dict; R.fov_ = dict(cu=30, mcu=38, ms=46); V = V3
    T = lambda k: M.get(k, 1e9)
    ze, st = R.cast('zemo .42 5.05 0 fermo +no; steve -1.0 3.6 14 fermo +no')
    ze.mood('calmo', .8, t=-1); st.mood('serio', .8, t=-1); ze.look((.35, 1.0, 5.8), t=-1, head=.6); st.look('zemo:head', t=-1, head=.7)
    ho = sc.role('hope', at=(.0, 1.7), yaw=180, do='fermo', talk=(('parla1',), .0)); ho.leave(0)
    pg = sc.role('peggy', at=(2.12, 1.0), yaw=270, do='fermo', talk=(('parla2',), .0)); pg.mood('calmo', .6, t=-1)
    wk = sc.role('walker', at=(-2.12, 1.0), yaw=90, do='fermo', talk=(('parla4',), .0)); av = sc.role('ava', at=(-2.12, -.55), yaw=90, do='fermo', talk=(('parla1',), .0)); al = sc.role('alexei', at=(-2.12, -2.1), yaw=90, do='fermo', talk=(('parla2', 'parla4'), .0))
    for r in (wk, av, al): r.look((0, 1.6, r.pos[2]), t=-1, head=.3); r.mood('stanco', .9, t=-1)
    pg.look((0, .9, 1.0), t=-1, head=.6)
    M['chiave'] = 1e9; M['apre'] = 1e9; M['fuori'] = 1e9
    # the two locks on the bronze door, and the key with a sun
    OT = lambda: mat('metal', '#a8762c', '#ffe0a0', '#c89848', '#3a2408', p=(.3, .85, .3, 0, 0), rim=.5)
    pia = join([box(.34, .46, .07, (.35, .80, 5.75)), box(.14, .18, .06, (-.30, .98, 5.76))]); buchi = join([cyl(.03, .02, (.35, 1.08, 5.70), 10), box(.022, .10, .02, (.35, .96, 5.70)), cyl(.011, .02, (-.30, 1.09, 5.72), 8)])
    sc.draw(lambda C: C.sc.stage is vo and (C.pg.draw(pia, OT()), C.pg.draw(buchi, mat('flat', '#0a0806', '#000000', rim=0))))
    chiave = once('chiave901', lambda: join([cyl(.016, .20, (0, -.02, 0), 8), turned([(.0, 0), (.075, .004), (.0, .012)], (0, -.04, 0), 20)] + [rope([(np.cos(a) * .08, -.035, np.sin(a) * .08), (np.cos(a) * .125, -.035, np.sin(a) * .125)], .008, 5) for a in np.linspace(0, 2 * np.pi, 13)[:-1]]))
    def chiave_(C):
        if C.sc.stage is not vo or not C.on('zemo'): return
        p = np.asarray(C.hand('zemo', 'R'), float)[:3, 3]; g = 90. * float(st_((C.t - T('chiave')) / .7))
        C.pg.draw(chiave, OT(), xf=Y4(p + [0, .01, .03], 0, RZ(g) @ RX(90)))
    sc.draw(chiave_)
    # a name on a plate, and the glass that is in the way
    tg = picture(Lu.tx(targa('PEGGY CARTER')), .92, .17, (1.77, 2.14, 1.0), 270)
    sc.draw(lambda C: C.sc.stage is vo and C.pg.draw(tg, Lu.PIC, flags=16 | 32))
    cornice = join([box(.07, 2.05, .07, (1.82, .02, 1.0 + d)) for d in (-.50, .50)] + [box(.07, .07, 1.07, (1.82, 2.05, 1.0))])
    sc.draw(lambda C: C.sc.stage is vo and C.pg.draw(cornice, mat('metal', '#6a7488', '#e0ecf8', '#98a6ba', '#20242e', p=(.3, .9, .3, 0, 0), rim=.6)))
    qg = np.random.default_rng(5); FR = np.stack([np.full(34, 1.80), qg.uniform(.15, 1.95, 34), 1.0 + qg.uniform(-.45, .45, 34)], 1)
    def vetro(C):
        if C.sc.stage is not vo: return
        k = 1. - float(st_((C.t - T('apre')) / 1.1))
        if k > .01: FX.cards(C, FR + [0, 1.6 * (1 - k), 0], .46, .46, FX.SMOKE(C.tt * .05, '#d8f0ff', '#90c0e8', '#5080b0', a=.20 * k, e=.3, ink=0.), seed=np.arange(len(FR)) * 2.1)
        u = (C.t - T('apre')) / 1.3
        if 0 <= u <= 1: FX.cards(C, np.array([[1.82, 1.1, 1.0]]), 1.6, 2.5, FX.GLOW('#eaf8ff', '#60a8ff', .7 * np.sin(np.pi * u), .8))
        for j, z in enumerate((1.0, -.55, -2.1)):
            u = (C.t - T('fuori') - .35 * j) / 1.0
            if 0 <= u <= 1: FX.cards(C, np.array([[-2.0, 1.1, z]]), 1.5, 2.6, FX.GLOW('#eaf8ff', '#60a8ff', .65 * np.sin(np.pi * u), .8))
    sc.draw(vetro)
    # ---------------------------------------------------------- the door
    sc.cut('free', t=0, eye=(-1.9, 1.75, 1.6), at=(.1, 1.15, 5.6), eye2=(-1.6, 1.68, 2.3), fov=44); sc.sfx('metallo_vibra', t=.6, gain=.5); sc.wait(2.6)
    ze.reach('R', (.35, 1.06, 5.55), t=sc.t - 1.0, dur=300, fade=.7, point=(0, 0, 1), palm=(-1, 0, 0))
    # one centimetre
    sc.su(ser); t = sc.t; ho.enter(t); ho.look((0, 1.2, -3), t=t, head=.8); ho.go((0, -.35), (0, -2.6), t=t + .2, speed=.95, end=None); sc.sfx('passi_corsa', t=t + .3, gain=.2, dur=2.0)
    sc.cut('free', t=t, eye=(1.7, 1.25, 3.6), at=(0, 1.35, -.6), eye2=(1.1, 1.2, 2.9), fov=44, hide=('zemo', 'steve', 'peggy', 'walker', 'ava', 'alexei')); sc.wait(3.2)
    sc.su(None); t = sc.t; ho.leave(t)
    ze.turn(222, t=t - .5, fade=.45); ze.release(t=t - .5, fade=.4); ze.look('steve:head', t=t, head=.9); ze.mood('mezzo', .8, t=t)
    R.dice(1, (0, 'zemo', 228, 'cu', D(push=.05, hide=('steve',))), look=False, dopo=.35)
    t = sc.t; ze.turn(0, t=t - .2, fade=.4); ze.look((.35, 1.05, 5.8), t=t, head=.7); ze.reach('R', (.35, 1.06, 5.55), t=t, dur=300, fade=.45, point=(0, 0, 1), palm=(-1, 0, 0)); M['chiave'] = t + .65
    sc.cut('free', t=t, eye=(-.85, 1.36, 4.55), at=(.33, 1.04, 5.65), eye2=(-.7, 1.3, 4.7), fov=32, hide=('steve',)); sc.sfx('metallo_taglio', t=t + .55, gain=.7); sc.sfx('tonfo', t=t + 1.15, gain=.8); sc.sfx('boato', t=t + 1.25, gain=.45, seed=2); sc.wait(1.9)
    # ---------------------------------------------------------- rows of glass, faces that sleep
    for r in (ze,): r.look('peggy:head', t=sc.t, head=.6)
    sc.cut('free', t=sc.t, eye=(.5, 1.7, 3.6), at=(-.3, 1.3, -8.0), eye2=(.1, 1.6, .2), fov=52, hide=('zemo', 'steve')); sc.sfx('vento_alto', t=sc.t, gain=.25, dur=3.0); sc.wait(3.0)
    sc.cut('free', t=sc.t, eye=(-.45, 1.9, 1.9), at=(1.8, 2.12, 1.0), eye2=(-.2, 1.9, 1.65), fov=30, hide=('steve', 'zemo')); sc.wait(1.9)
    st.at(-.2, 1.9, 120, t=sc.t); st.go((1.05, 1.18), t=sc.t, speed=.9, yaw=92, end='fermo'); st.look('peggy:head', t=sc.t, head=1.0); st.mood('triste', .7, t=sc.t)
    sc.cut('free', t=sc.t, eye=(-.5, 1.6, 3.4), at=(1.6, 1.25, 1.0), eye2=(-.25, 1.55, 3.0), fov=40, hide=('zemo',)); sc.wait(1.7)
    t = sc.t; st.reach('R', (1.76, 1.42, 1.22), t=t, dur=2.6, fade=.6, point=(.2, 1, 0), palm=(1, 0, 0)); M['apre'] = t + 1.0
    sc.cut('free', t=t, eye=(.55, 1.62, 2.55), at=(1.85, 1.38, 1.05), eye2=(.7, 1.58, 2.35), fov=36, hide=('zemo',)); sc.sfx('ferro_stretto', t=t + 1.0, gain=.6); sc.sfx('fruscio', t=t + 1.1, gain=.8); sc.wait(2.5)
    pg.look('steve:head', t=sc.t - .7, head=.9); pg.mood('sorriso', .6, t=sc.t - .4)
    R.dice(2, (0, 'peggy', 250, 'cu', D(push=.05, hide=('steve',))), look=False, dopo=.4)
    st.mood('mezzo', .8, t=sc.t); R.dice(3, (0, 'steve', 108, 'cu', D(push=.05, hide=('peggy',))), look=False, dopo=.6)
    pg.look((-.2, .9, 2.0), t=sc.t - .4, head=.9); pg.mood('paura', .9, t=sc.t - .2)
    R.dice(4, (0, 'peggy', 286, 'cu', D(push=.06, hide=('steve', 'zemo'))), look=False, dopo=.35)
    st.look((1.6, .95, 1.1), t=sc.t, head=.5); st.mood('triste', 1., t=sc.t)
    R.dice(5, (0, 'steve', 78, 'cu', D(push=.07, hide=('peggy',))), look=False, dopo=.4)
    # one breath
    t = sc.t; pg.look((1.4, .9, 1.0), t=t, head=.7); pg.mood('triste', 1., t=t); sc.cut('cu', 'peggy', az=262, fov=26, push=.06, hide=('steve',)); sc.sfx('cuore', t=t + .3, gain=.5); sc.wait(1.5)
    pg.look('steve:head', t=sc.t, head=1.0); pg.mood('duro', .9, t=sc.t + .1); sc.wait(.7)
    st.look('peggy:head', t=sc.t, head=1.0)
    R.dice(6, (0, 'peggy', 250, 'cu', D(push=.04, hide=('steve',))), look=False, dopo=.3)
    # ---------------------------------------------------------- they come out of the glass, dazed
    t = sc.t; M['fuori'] = t + .1
    for j, (r, z) in enumerate(((wk, 1.0), (av, -.55), (al, -2.1))): r.go((-.95 + .15 * j, z + .2), t=t + .45 * j, speed=.65, yaw=(70, 55, 40)[j], end='fermo'); r.look('peggy:head', t=t + 1.0 + .3 * j, head=.9); r.mood(('serio', 'dubbio', 'stupore')[j], .8, t=t + .8)
    pg.go((1.0, .75), t=t + .2, speed=.8, yaw=268, end='fermo'); st.go((.9, 1.9), t=t + .3, speed=.8, yaw=215, end='fermo'); pg.look('walker:head', t=t + 1.4, head=.9)
    sc.sfx('fruscio', t=t + .2, gain=.7); sc.sfx('fruscio', t=t + .9, gain=.6, seed=3)
    sc.cut('free', t=t, eye=(1.1, 1.85, 4.9), at=(-.6, 1.05, -.3), eye2=(.9, 1.8, 4.5), fov=48, hide=('zemo',)); sc.wait(1.25); sc.cut('mcu', 'ava', az=38, t=sc.t, push=.04, hide=('zemo', 'steve', 'peggy', 'walker')); sc.wait(1.75)
    wk.mood('sorriso', .4, t=sc.t)
    R.dice(7, (0, 'walker', 76, 'cu', D(push=.04, hide=('steve', 'zemo', 'ava'))), look=False, dopo=.15)
    R.dice(8, (0, 'peggy', 274, 'cu', D(push=.04, hide=('steve',))), look=False, dopo=.35)
    wk.mood('dubbio', .8, t=sc.t - .1); al.go((.0, -.9), t=sc.t - .4, speed=1.2, yaw=58, end='fermo'); al.mood('ride', .8, t=sc.t); al.reach('R', (.35, 1.55, -.55), t=sc.t + .2, dur=2.0, fade=.4, point=(.3, 1, .2), palm=(1, 0, 0))
    R.dice(9, (0, 'alexei', 52, 'cu', D(push=.05, hide=('walker', 'steve', 'zemo'))), look=False, dopo=.25)
    pg.look('alexei:head', t=sc.t - .2, head=1.0); pg.mood('sorriso', .7, t=sc.t)
    R.dice(10, (0, 'peggy', 246, 'cu', D(push=.07, hide=('steve',))), look=False, dopo=.7)
    sc.cut('free', t=sc.t, eye=(1.3, 2.0, 5.0), at=(-.2, 1.1, .2), eye2=(1.5, 2.3, 5.4), fov=48); sc.wait(1.6)
    return R.fine(.3, 1.0)
