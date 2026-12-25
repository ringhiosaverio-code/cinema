"""102 — il Consiglio dei Baroni. Sette sedie, sei baroni, e un mondo grande come un pavimento"""
from ink.regista import *; from ink.core import mat
FERRO = mat('metal', '#6f7b8a', '#dfe7ee', '#98a5b4', '#2c3440', p=(.6, .8, .3, 0, 0), rim=.6); CUSC = mat('flat', '#7a2a34', '#40141f', rim=0); PELO = mat('flat', '#8a5a34', '#4c2f22', rim=0, hatch=1.2)
def sedia(h, w=.66): # tall, iron, made by somebody who does not sit: h is the height of the seat
    s = w / 2; return join([box(w, .07, .60, (0, h - .11, 0)), box(w - .06, .05, .54, (0, h - .045, .01), g=1), extrude([(-s, 0), (s, 0), (s * .94, 1.32), (0, 1.62), (-s * .94, 1.32)], .05, (0, h - .08, -.31))] + [box(.06, h, .06, (x, 0, z)) for x in (-s + .04, s - .04) for z in (-.27, .27)] + [m for x in (-s - .02, s + .02) for m in (box(.07, .05, .50, (x, h + .21, .0)), box(.05, .26, .05, (x, h - .05, .22)))])
def consiglio(R, dopo=False):
    """who sits where: seven chairs on the edge of the world, five metres of sea in front"""
    sc = R.sc; N = ['ross', 'ingegnere', 'fisk', None, 'magneto', 'shuri', 'namor']; ang = [-39, -26, -13, 0, 13, 26, 39]; o = {}; X = []
    for n, a in zip(N, ang):
        t = np.radians(a); x, z = 11.0 * np.sin(t), 11.0 * np.cos(t); yw = a + 180; h = .46
        if n:
            if not dopo: o[n] = R.cast(f'{n} {x - .02 * np.sin(t):.3f} {z:.3f} {yw} seduto +trono'); h = sedile(o[n].b); o[n].do_seduto = (x, z, yw)
            else: h = .47
        X.append((sedia(h + .02, .66 if n not in ('ross', 'fisk') else .98), X4((x + .06 * np.sin(t), .07, z + .06 * np.cos(t)), yw), h, n))
    ciuffo = join([move(cyl(.004, .05 + .02 * np.sin(i), (0, 0, 0), 5), (.012 * np.cos(i * 2.4), 0, .014 * np.sin(i * 1.7)), r=RX(24 * np.sin(i * 3.)) @ RZ(30 * np.cos(i * 2.1))) for i in range(14)])
    def disegna(C):
        for m, M_, h, n in X:
            C.pg.draw(m, [FERRO, CUSC], xf=M_)
            if n is None: C.pg.draw(ciuffo, PELO, xf=M_ @ X4((-.35, h + .27, .10))) # a tuft of fur on the arm of the chair, and nobody's
    sc.draw(disegna); o['vuota'] = X[3][1]; return o
def scene():
    st = Lu.Sala(); st.sty = dict(st.sty, mid=(.80, .83, .90), light=(.93, .94, .96)); st.aperta = False; R = Regia(102, st, 'navata', ['mare .35', 'vento .12'], 'consiglio', far=2.2, side=1, sizes=('mcu', 'cu', 'mcu', 'ms', 'cu', 'mcu')); sc, M = R.sc, R.M; o = consiglio(R); ross, ing, fisk, mag, shuri, namor = (o[k] for k in ('ross', 'ingegnere', 'fisk', 'magneto', 'shuri', 'namor'))
    d, r, s, e = R.cast('doom .9 4.4 200 ; reed -8.9 6.6 118 +libro ; sue 10.4 3.2 250 ; emerald -10.4 1.2 80'); f = st.floor; vu = (0, 1.0, 10.9); B = 'ross ingegnere fisk magneto shuri namor'
    libro = Cosa(R, st.libro_, mat('flat', '#f4efe2', '#cfc6b8', line=1.), s_=.66); libro.due('reed', -1, off=(0, .03, .05)); namor.arms('conserte', t=-1); fisk.hands('presa', 'presa', t=-1); R.guarda(B, 'doom', t=-1); r.look((-8.2, 1.05, 6.3), t=-1); s.look('doom', t=-1); e.look('doom', t=-1)
    # a hand in the sea: he is mending a dyke
    mano = (1.05, .12, 3.55); d.do('ginocchio', t=-1); d.look(mano, t=-1, head=.9); d.lean(x=16, t=-1); d.reach('R', lambda tt: np.stack([mano[0] + .05 * np.sin(tt * 1.7), mano[1] + .02 * np.sin(tt * 2.3), mano[2] + .04 * np.cos(tt * 1.3)], 1), t=-1, dur=60, fade=.01, point=(.1, -.8, -.5), palm=(0, -.4, .9)); d.hands(None, 'artiglio', t=-1)
    sc.cut('free', t=0, eye=(2.3, .62, 2.35), at=(.9, .30, 3.75), eye2=(2.0, .55, 2.55), fov=44, near=.03); sc.sfx('goccia', t=.6); sc.wait(1.8); sc.cut('free', eye=(-1.4, 7.8, -7.6), at=(.2, .3, 7.6), eye2=(-.8, 6.9, -6.2), fov=62); sc.wait(2.6)
    r.look((-8.2, 1.05, 6.3), t=sc.t); R('1/ms*0+.05'); sc.cut('mcu', 'magneto', abs=193, yaw=26, side=1, pitch=-2); R('2!*0+.05'); R('3/cu*0+.05', abs=118, yaw=20); R('4/mcu*0+.05'); sc.say('102.5', off=True, look=False, gap=.1)
    # the suit answers with a sleeve
    t = sc.t; ing.arms('alza', side='R', t=t + .15, fade=.4); ing.arms('trono', t=t + 1.25, fade=.5); sc.cut('free', t=t - .55, eye=(-3.2, 1.45, 6.9), at=(-4.9, 1.0, 9.9), eye2=(-3.4, 1.42, 7.2), fov=44); sc.sfx('fruscio', t=t + .2); sc.wait(1.55)
    fisk.look('ingegnere', t=sc.t - .3); R('6>ross/cu'); ross.look('fisk', t=sc.t - .2); R('7>fisk/mcu+.2'); R('8/ms*0'); R('9/mcu'); R('10/cu*0+.05'); R('11/mcu'); R('12/mcu'); R('13>namor/mcu')
    # the blank, as wide as a name
    t = sc.t; r.mood('dubbio', t=t); pg_ = lambda C: None; sc.cut('mcu', 'reed', abs=118, yaw=-26, side=1, pitch=6, push=.10); r.look((-8.2, 1.05, 6.3), t=t, head=.95); sc.wait(.9); r.look((-6., 1.2, 9.), t=sc.t + .7); R('14!*0+.15'); R('15/cu*0', side=-1); R.guarda(B, vu, t=sc.t - .2); [x.look(vu, t=sc.t) for x in (r, s, e)]
    sc.cut('free', eye=(1.5, 1.75, 7.7), at=(-.02, .85, 10.95), eye2=(1.15, 1.6, 8.3), fov=40); sc.wait(2.0); sc.cut('ins', (.36, .84, 10.95), size=.46, yaw=205, pitch=22, push=.08); sc.wait(1.35); R('16/mcu*0'); R('17/cu*0+.2'); mag.look((2.3, .2, 8.2), t=sc.t, head=.9); mag.mood('triste', .7, t=sc.t); R.su('magneto', 1.5, 'cu', abs=193, yaw=24, side=1); fisk.look(vu, t=sc.t); R('18/mcu*0')
    # he has not raised his voice
    t = sc.t; R.guarda(B, 'doom', t=t + .3); d.look('fisk', t=t); d.release(t=t + 1.0); d.lean(0, t=t + 1.0); d.do('fermo', t=t + 1.05, fade=.8, yaw=6); d.look(vu, t=t + .4); sc.cut('mls', 'doom', abs=10, yaw=-22, side=1, pitch=8); sc.say('102.19', look=False, gest=0, gap=.2); sc.sfx('goccia', t=sc.t + .1); sc.sfx('passo_ferro', t=sc.t + .3); sc.wait(.7)
    d.go((-1.2, 5.9), t=sc.t, speed=.9, yaw=-32); d.look('ross', t=sc.t); R('20/ms*0', track='follow'); R('21/cu+.1'); R('22/cu*0+.05'); R('23/mcu+.05'); R('24/cu*0+.1'); R('25/mcu'); R('26/cu'); R('27/mcu*0+.3')
    # along the shore, down to a coast as large as a hand
    t = sc.t; T = d.go((-2.9, 5.2), (-4.0, 3.9), t=t, speed=.95, yaw=-18); d.look((-4.2, .3, 5.2), t=t + .4, head=.9); sc.cut('free', eye=(-6.6, 1.5, 1.6), at=(-3.2, 1.2, 5.0), eye2=(-6.9, 1.4, 2.2), at2=(-4.2, 1.2, 4.6), fov=52); [sc.sfx('passo_ferro', t=t + .5 + .75 * i, gain=.5) for i in range(3)]; sc.wait(2.5); d.look('ross', t=sc.t); R('28/mcu*0'); R('29/cu*0+.1'); R('30/cu*0+.25', pitch=-8)
    fisk.mood('ride', t=sc.t); R.su('fisk', .9, 'mcu', 'ride'); fisk.mood('serio', .6, t=sc.t - .15); R('31/mcu'); ross.look((-4, .2, 7), t=sc.t - .3); R.su('ross', 1.2, 'cu', 'triste')
    d.turn(38, t=sc.t - .1); R('32/mcu*0'); R('33/cu*0'); R('34/cu*0+.25', pitch=-7); shuri.mood('sorriso', t=sc.t); R.su('shuri', .8, 'cu', 'sorriso')
    # a pier: two fingers, a thread of rock
    t = sc.t; P0, P1 = np.array([-4.35, .42, 5.6]), np.array([-4.05, .12, 6.55]); d.at(-4.55, 4.75, 24, t=t); d.do('ginocchio', t=t, fade=.01); d.lean(x=20, t=t - .01, fade=.01); d.look((-4.2, .15, 6.0), t=t - .1, head=.95); d.hands(None, 'pizzico', t=t - .1)
    d.reach('R', lambda tt, t=t: np.stack([np.interp(tt, [t, t + .7, t + 1.7], [P0[0], P0[0], P1[0]]), np.interp(tt, [t, t + .6, t + 1.1, t + 1.8], [.52, .46, .62, .27]), np.interp(tt, [t, t + .7, t + 1.7], [P0[2], P0[2], P1[2]])], 1), t=t - .02, dur=3.2, fade=.02, point=(.1, -.85, .45), palm=(0, -.3, -.9)); molo = join([box(.034, .07, .44, (0, -.02, 0))] + [box(.007, .022, .007, (x, .05, z)) for x in (-.013, .013) for z in np.linspace(-.22, .22, 6)])
    m = Cosa(R, molo, mat('rock', '#a98f78', '#6f5a50', '#cdb49a', rim=0, scale=.2)); m.mano('doom', 'R', t + .62, off=(0, -.05, .05)); m.qui((-4.05, .10, 6.60), 18, t=t + 1.85); sc.cut('free', eye=(-3.0, .72, 5.2), at=(-4.2, .22, 6.1), eye2=(-3.2, .62, 5.4), fov=42, near=.03); sc.sfx('mano_pietra', t=t + .6, gain=.5); sc.sfx('goccia', t=t + 1.85); sc.wait(2.6)
    a = sc.say('102.35', look=False, gest=0, over=True); T = a['t0']; sc.cut('ms', 'doom', abs=24, yaw=-28, side=1, pitch=6, t=T); d.release(t=T + 1.6); d.lean(0, t=T + 1.6); d.do('fermo', t=T + 1.7, fade=.8); d.look('ross', t=T + 3.0); sc.cut('free', t=T + 2.6, eye=(-1.2, 2.3, 2.6), at=(-4.6, .9, 7.6), eye2=(-1.0, 2.2, 3.0), fov=54); sc.cut('cu', 'doom', abs=-12, yaw=20, side=-1, pitch=-6, t=T + 5.6); sc.t = a['t1'] + .2
    R('36>doom/cu'); R('37/cu*0+.3', pitch=-7); shuri.look('doom', t=sc.t - .2); R('38/mcu*0+.05'); R('39/cu*0+.05'); R('40/mcu+.1'); namor.look('shuri', t=sc.t - .4); R.su('namor', 1.3, 'cu', 'duro'); namor.look('doom', t=sc.t); R('41!*0+.25')
    # the suit knew already
    t = sc.t; ing.arms('offre', side='R', t=t, fade=.4); ing.hands(None, 'pizzico', t=t); big = Cosa(R, box(.11, .003, .07), mat('flat', '#f7f3e6', '#d8d0c0', rim=0)); big.mano('ingegnere', 'R', t - .1, off=(0, .05, .07), r=RX(-62)); r.go((-6.4, 7.7), (-5.35, 8.35), t=t - .2, yaw=28, speed=1.5); sc.cut('free', eye=(-3.3, 1.5, 7.2), at=(-5.2, 1.05, 9.4), eye2=(-3.45, 1.5, 7.4), fov=42); sc.sfx('fruscio', t=t + .1); sc.wait(1.5)
    t = sc.t; libro.due('reed', t=t + 99); r.arms(None, t=t); r.reach('R', 'ingegnere:handR', t=t, dur=.7, fade=.25, point=(0, 0, 1)); big.mano('reed', 'R', t + .55, off=(0, .01, .09)); r.arms('offre', side='R', t=t + .6, fade=.3); r.look('reed:handR', t=t, head=.9); sc.wait(1.0); ing.arms('trono', t=sc.t, fade=.4); r.look('reed:handR', t=sc.t); R('42/mcu*0+.1', abs=28, yaw=-24, side=1); R('43/cu'); d.look('ingegnere', t=sc.t - .2); R.su('doom', 1.4, 'cu', a='ingegnere', pitch=-3)
    R('44>fisk/ms*0'); R('45/cu'); R('46/mcu*0'); R('47/cu'); R('48/mcu*0'); R('49/cu+.15')
    # the man who fell
    d.go((-2.2, 4.0), (0.2, 4.6), t=sc.t, speed=.9, yaw=2); R.guarda(B, 'doom', t=sc.t + .2); e.look('doom', t=sc.t); R('50/ms*0+.1', track='follow'); sc.cut('free', eye=(5.6, 2.1, 2.2), at=(-1.5, 1.1, 9.6), eye2=(5.2, 2.0, 2.6), fov=60); sc.wait(1.6); R.su('emerald', 1.0, 'cu', 'serio', 'doom'); R('51/cu*0+.15'); R('52/mcu*0'); R('53/cu*0+.15'); R('54/cu*0'); R('55/cu*0+.2', pitch=-8); R('56/mcu'); R('57/cu*0+.25')
    # iron on marble
    t = sc.t
    for i, (x, (px, pz)) in enumerate(((ross, (-9.6, 13.5)), (fisk, (-3.8, 15.)), (shuri, (5.2, 14.)), (namor, (8.6, 13.0)))): u = t + .15 * i; x.arms(None, t=u); x.do('fermo', t=u, fade=.7); x.go((px, pz), t=u + .55, speed=1.25, end='fermo'); sc.sfx('colpo_ferro', t=u + .3, gain=.14)
    ing.do('fermo', t=t + .5, fade=.7); ing.arms(None, t=t + .4); ing.go((-6., 15), t=t + 1.1, speed=1.1); mag.look((2.3, .2, 8.2), t=t); sc.cut('free', eye=(0, 3.4, 2.4), at=(.2, .9, 11.5), eye2=(.4, 3.0, 3.2), fov=66); sc.wait(3.0); d.look('magneto', t=sc.t); mag.look('doom', t=sc.t + .1); a = sc.say('102.58', to='doom', gest=0, over=True); T = a['t0']; sc.cut('ots', 'magneto', 'doom', side=1, size='ms'); sc.cut('cu', 'magneto', 'doom', t=T + 2.6, yaw=20, side=1, push=.10); sc.t = a['t1'] + .2
    R('59/mcu*0'); R('60/cu*0+.3')
    # two fingers on the back of the seventh chair; under them the iron shivers
    t = sc.t; mag.arms(None, t=t); mag.do('fermo', t=t, fade=.8); mag.at(1.75, 11.35, 268, t=t + 1.6); mag.go((.70, 11.55), t=t + 1.6, speed=.75, yaw=236); mag.look((0, 1.9, 11.3), t=t + 1.7); sc.cut('ls', 'magneto', abs=193, yaw=16, side=1); sc.wait(1.6); u = sc.t; sp = (.16, 2.0, 11.27); mag.reach('R', sp, t=u + .9, dur=2.6, fade=.4, point=(-.9, -.3, -.2), palm=(0, -1, 0)); mag.hands(None, 'due', t=u + .8)
    X0 = o['vuota'].copy(); trema = lambda t: .006 * np.sin(t * 90) * float(np.clip((t - u - 1.35) * 4, 0, 1) * np.clip((u + 3.0 - t) * 3, 0, 1)); sc.draw(lambda C: o['vuota'].__setitem__((slice(0, 3), 3), X0[:3, 3] + [trema(C.t), 0, trema(C.t + .1)])); sc.cut('free', eye=(1.9, 1.75, 9.2), at=(.35, 1.45, 11.4), eye2=(1.7, 1.7, 9.5), fov=44); sc.sfx('metallo_vibra', t=u + 1.35, gain=.5); sc.wait(2.1); mag.turn(170, t=sc.t - .4, fade=.55); mag.release(t=sc.t - .1, fade=.5); mag.look((1.1, 1.45, 6), t=sc.t - .3); R('61/cu*0', az=146); return R.fine(.5, .7)
