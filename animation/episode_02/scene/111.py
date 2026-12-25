"""111 — nove nomi. Un passero, una crepa, e qualcuno che dietro un vetro ha aperto gli occhi"""
from ink.regista import *; from ink.ep2 import *; from ink.film import bone
from ink.wear import ball, grid
def B(c, r, q=(1, 1, 1), g=0): m = ball(c, r, 7, q); m.R = m.P.copy(); m.G[:] = g; return m
def passero(): # body, head, two wings; looks to +z, stands on the origin
    z_ = [rope([(x, .030, .002), (x * 1.15, .012, .006), (x * 1.15, .002, .000)], .0016, 5, g=2) for x in (.010, -.010)] + [rope([(x * 1.15 + d, .001, a), (x * 1.15, .002, .0)], .0012, 4, g=2) for x in (.010, -.010) for d, a in ((-.005, .012), (0, .014), (.005, .012), (0, -.010))]
    corpo = join([B((0, .044, 0), .0235, (.90, .92, 1.25)), B((0, .040, .010), .0215, (.86, .90, 1.05), 1), move(flat([(-.007, 0, 0), (.007, 0, 0), (.010, .002, -.048), (-.010, .002, -.048)], [(0, 1, 2, 3)]), (0, .044, -.022), r=RX(12))] + z_); testa = join([B((0, 0, 0), .0162, (1, .96, 1.04)), B((0, -.004, .004), .0140, (.92, .8, 1.0), 1), move(turned([(.0042, 0), (.0026, .007), (0, .012)], (0, 0, 0), 8, g=3), (0, -.001, .014), r=RX(90)), B((.0118, .003, .0085), .0026, (.7, 1, 1), 2), B((-.0118, .003, .0085), .0026, (.7, 1, 1), 2)]); ala = lambda q: move(flat([(0, .010, .016), (0, .004, -.040), (0, -.012, -.012), (0, -.008, .012)], [(0, 1, 2, 3)]), (0, 0, 0)); return corpo, testa, ala(1)
PC = [mat('flat', '#8a5a3a', '#54342a', rim=.6, hatch=.5), mat('flat', '#d8c8b0', '#a08e8a', rim=0), mat('flat', '#241a1a', rim=0, gloss=.5), mat('flat', '#4a4038', rim=0)]; AL_ = mat('flat', '#5f3d2c', '#38231f', two=1, rim=0)
def scene():
    st = Volta(); st.lampade = [((1.5, 2.3, 3.1), '#cfe8ff', 4.6)]; R = Regia(111, st, 'grotta', ['dormienti .22', 'eco_doom .06'], 'nomi', dentro=1.1, side=1, far=2.6, kk=dict(ben=dict(pitch=-4))); sc, M = R.sc, R.M; b = R.cast('ben 0 5.02 180 seduto_largo +no'); CR = V3(.066, .012, .118) # where the cheek is broken: from the head, left up ahead
    corpo, testa, ala = passero(); PH = {'p': [(-1e9, 'mano')]}; bocc = [] # hops and pecks
    sg = join([box(.95, .42, .62, (0, .0, 5.18)), box(1.05, .10, .72, (0, .42, 5.18))]); sc.draw(lambda C: C.pg.draw(sg, PIETRA('#5a6478', '#475066', '#7c88a0', (1.2, 1.2))))
    def mano(C): X = C.hand('ben', 'R'); m = X4((0, 0, 0)); m[:3, 3] = X[:3, 3] - X[:3, 1] * -.005 + [0, .030, 0]; return m
    def guancia(C): e = C.ev['ben']; H_ = bone(e, C.i, 'head'); h = e['a'].b.h[BN['head']]; return H_, h
    def uccello(C):
        if not C.on('ben') or C.t > M.get('via', 1e9) + 2.2: return
        t = C.tt; k = 0.; hop = 0.; B = mano(C); y0 = 205.
        su = M.get('sale', 1e9)
        if C.t >= su: # three hops: wrist, forearm, shoulder; and then it is next to the crack
            H_, h = guancia(C); SP = C.ev['ben']['X'][C.i][I['armR']] + [-.02, .125, -.05]; W_ = C.ev['ben']['X'][C.i][I['foreR']] + [0, .10, 0]; P_ = [B[:3, 3], W_, SP]; u = np.clip((C.t - su) / .42, 0, 2.); i = min(int(u), 1); w = min(1., u - i); w = w * w * (3 - 2 * w); p = P_[i] * (1 - w) + P_[i + 1] * w + [0, .16 * w * (1 - w) * 4 * (.6 + .4 * i), 0]; B = B.copy(); B[:3, 3] = p; y0 = 205. + (262. - 205.) * min(1, u / 2)
        vi = M.get('via', 1e9)
        if C.t >= vi: w = (C.t - vi) / 1.1; B[:3, 3] = B[:3, 3] + np.array([-.6 * w, 1.1 * w + .25 * np.sin(6 * w), -2.6 * w]); y0 = 190.
        be = max([np.exp(-((C.t - q) / .055) ** 2) for q in bocc] or [0.]); sal = abs(np.sin(t * 2.1)) ** 14; Y = Y4(B[:3, 3] + [0, .012 * sal, 0], y0 + 22 * np.sign(np.sin(t * .9)) * (C.t < su), RX(26 * be)); C.pg.draw(corpo, PC, xf=Y); gi = 26 * np.sign(np.sin(t * 1.7 + 1)) + 14 * np.sign(np.sin(t * 3.1)); C.pg.draw(testa, PC, xf=Y @ Y4((0, .068, .022), gi * (be < .1), RX(8 + 30 * be))); fl = 70 * np.sin(C.t * 62) if C.t >= vi or (su <= C.t < su + .84) else 0.
        [C.pg.draw(ala, AL_, xf=Y @ X4((q * .0205, .050, -.002), 0, RZ(q * (fl + 40) if fl else 0))) for q in (1, -1)]
    sc.draw(uccello)
    # the crack: a thread of fire in black stone, and one crumb less
    cr = [rope([(.0, .030, .004), (.010, .018, .008), (.004, .006, .006), (.016, -.006, .008), (.010, -.022, .002)], .0030, 6), rope([(.010, .018, .008), (.024, .022, -.002)], .0022, 5), rope([(.016, -.006, .008), (.030, -.012, -.004)], .0022, 5)]
    def crepa(C):
        if not C.on('ben'): return
        H_, h = guancia(C); q = 1. + .5 * max([np.exp(-((C.t - a) / .16) ** 2) for a in bocc] or [0.]); [C.pg.draw(m, mat('light', '#ff8a34', glow=1.1 * q, line=.3), xf=H_ @ X4(h + CRV)) for m in cr]; p = (H_ @ np.append(h + CRV, 1))[:3]; FX.cards(C, p[None] + [0, 0, 0], .10 * q, .10 * q, FX.GLOW('#ffc080', '#ff7a20', .28 * q, .8)); [FX.grit(C, a, tuple(p), 9, .55, .45, seed=i, col='#ff9a4a', w=.0022) for i, a in enumerate(bocc)]
    CRV = V3(-.066, .012, .118); sc.draw(crepa)
    b.arms('ginocchia', side='L', t=-1); b.reach('R', (.40, 1.00, 4.44), t=-1, dur=60, fade=.01, point=(-.15, .1, -1), palm=(0, 1, 0)); b.hands(None, 'coppa', t=-1); b.look('ben:handR', t=-1, head=.95); b.mood('calmo', t=-1)
    sc.cut('free', t=0, eye=(.3, 2.2, -13.0), at=(0, 1.3, 4.5), eye2=(.2, 1.9, -7.4), fov=46, ease=0); [sc.sfx('goccia', t=.8 + 1.7 * i, gain=.3) for i in range(3)]; sc.wait(4.2); sc.cut('free', eye=(1.12, 1.34, 3.30), at=(.30, 1.20, 4.62), eye2=(1.00, 1.32, 3.44), fov=36, luce=.6); [sc.sfx('passero', t=sc.t + q, gain=.35) for q in (.2, 1.1)]; sc.wait(1.4); R('1/mcu*0', az=150, luce=.6)
    # up to the crack. It pecks
    t = sc.t; M['sale'] = t; bocc += [t + 1.35, t + 1.62, t + 2.05]; b.look((-.5, 1.6, 4.0), t=t + .3, head=.7); [sc.sfx('ali_piccole', t=t + q, gain=.3) for q in (0, .42)]; [sc.sfx('legno_pollice', t=q, gain=.16) for q in bocc]; sc.cut('free', eye=(.98, 1.62, 3.98), at=(.20, 1.42, 4.80), eye2=(.88, 1.60, 4.08), fov=38, luce=.7); sc.wait(2.05); b.mood('dolore', .8, t=t + 2.08); b.mood('stupore', .8, t=t + 2.75); b.shake(5, t=t + 2.1, n=1, dt=.3); b.blink(t + 2.08, .3); sc.wait(.15); R('2/cu*0', az=156, luce=.7); M['via'] = sc.t - .3; sc.sfx('ali_piccole', t=M['via'], gain=.35); b.release(t=sc.t); b.reach('R', ('ben:head', (-.165, -.17, .175)), t=sc.t, dur=2.6, fade=.6, point=(.45, .85, -.05), palm=(.6, .1, -.75), rel=True); b.hands(None, 'due', t=sc.t); b.look((0, 1.2, 1.5), t=sc.t + .3); R.su('ben', 1.7, 'cu', az=148, luce=.7); R('3/cu*0+.5', az=172, push=.08, luce=.7)
    # nobody answers. Then, from the rows, a voice that is not talking to him
    st.sveglio = 11; ZL = float(3.4 - st.DZ * 11); VX = st.X_ - .01; l = R.cast(f'logan {VX + .52} {ZL} 270 fermo +no'); l.hands('pugno', 'pugno', t=-1); l.look('avanti', t=-1); M['apre'] = 1e6
    sc.cut('free', eye=(-.5, 1.5, 3.6), at=(.25, 1.35, -14), eye2=(-.45, 1.5, 3.2), fov=52, hide=('ben',)); sc.wait(1.0); R('4!*0', look=False); b.look((.4, 1.5, -8), t=sc.t - 1.6); R.su('ben', 1.2, 'cu', 'stupore', az=158, luce=.7)
    t = sc.t; b.do('si_alza', t=t, sp=1.2); b.do('fermo', t=t + 1.5, fade=.4, yaw=180); sc.sfx('passo_gigante', t=t + 1.0, gain=.8); sc.__dict__.setdefault('scosse', []).append((t + 1.0, .02)); sc.cut('free', eye=(1.35, .55, 2.6), at=(0, 1.35, 4.9), eye2=(1.3, .6, 2.3), fov=54, luce=.5); sc.wait(1.75)
    t = sc.t; b.at(.25, ZL + 6.6, 180, t=t, do='fermo'); b.go((.45, ZL + 1.7), t=t, speed=1.15, yaw=180, gait='solenne', end='fermo'); [(sc.sfx('passo_gigante', t=t + .35 + .72 * i, gain=.5), sc.scosse.append((t + .35 + .72 * i, .008))) for i in range(6)]
    a = sc.say('111.5', gest=0, look=False, over=True); sc.cut('free', eye=(-.6, 1.55, ZL - 3.2), at=(.2, 1.35, ZL + 6), eye2=(-.5, 1.5, ZL - 2.6), fov=44, luce=.5, hide=('logan',)); T = a['t0'] + .55 * (a['t1'] - a['t0']); b.look((VX, 1.6, ZL), t=T - .3); sc.cut('free', t=T, eye=(-1.4, 1.65, ZL + 4.4), at=(1.6, 1.4, ZL - .4), eye2=(-1.3, 1.6, ZL + 4.0), fov=46, hide=('logan',)); sc.t = a['t1'] + .2; R('6/cu*0+.2', az=150)
    # a pane that has misted over. He lifts his big hand to wipe it
    t = sc.t; b.at(.45, ZL + 1.7, 180, t=t, do='fermo'); b.go((1.42, ZL + .10), t=t, speed=1.35, yaw=92, end='fermo'); b.look((VX, 1.6, ZL), t=t); b.reach('R', (VX - .24, 1.66, ZL + .06), t=t + 1.25, dur=20, fade=.7, point=(.12, 1, 0), palm=(1, 0, 0)); b.hands(None, 'aperta', t=t + 1.2); sc.cut('free', eye=(-1.5, 1.6, ZL + 2.1), at=(1.7, 1.45, ZL - .1), eye2=(-1.3, 1.6, ZL + 1.9), fov=48, luce=.4, hide=('logan',)); sc.wait(1.45)
    sc.cut('free', eye=(VX + 1.02, 1.62, ZL + .34), at=(VX - 1.1, 1.66, ZL + .04), eye2=(VX + .94, 1.62, ZL + .30), fov=50, hide=('logan',)); sc.wait(1.35)
    # three points of metal come out of the steam, and lean on the glass one by one
    k_ = .06; l.reach('R', (VX + .285, 1.44, ZL + .02), t=t, dur=60, fade=.01, point=(-1, .0, 0), palm=(0, -.1, -1)); TIC = [sc.t + .35 + .42 * i for i in range(3)]; s_ = np.linspace(0, 1, 12); wd = .0072 * np.sqrt(np.clip(1 - s_ ** 3.2, 0, 1)) + .0003; ce = np.c_[(1 - s_) * .24, 0 * s_, 0 * s_]; LA = grid(np.stack([ce + [0, 1, 0] * wd[:, None], ce + [0, 0, .0014], ce - [0, 1, 0] * wd[:, None], ce - [0, 0, .0014]], 1), closed_v=True)
    def lame(C):
        if not C.on('logan') or C.t < TIC[0] - .4: return
        H = C.hand('logan', 'R'); y = float(H[1, 3])
        for i, q in enumerate(TIC):
            w = np.clip((C.t - q + .16) / .16, 0, 1); x = VX + .125 * (1 - w * w * (3 - 2 * w)) + .003
            if C.t < q - .16: continue
            z = ZL + .0; p = (x, y + .021 * (1 - i), float(H[2, 3])); C.pg.draw(LA, mat('metal', '#8c98a8', '#f4fbff', '#c4d2e0', '#2b2f38', p=(.2, .9, .4, 0, 0)), xf=X4(p)); a_ = np.exp(-max(0., C.t - q) / .22) * (C.t >= q); a_ > .02 and FX.cards(C, np.array([[VX - .004, p[1], p[2]]]), .012 + .016 * (1 - a_), .012 + .016 * (1 - a_), FX.GLOW('#ffffff', '#9fdcff', .7 * a_, .8))
    sc.draw(lame); [sc.sfx('vetro_tic', t=q, gain=.8) for q in TIC]; sc.cut('free', eye=(VX - .34, 1.53, ZL + .24), at=(VX + .02, 1.445, ZL + .02), eye2=(VX - .30, 1.52, ZL + .21), fov=38, ease=0, nebbia=.35); sc.t = TIC[2] + .55; b.mood('stupore', t=TIC[1]); b.look((VX, 1.44, ZL), t=TIC[0]); sc.cut('cu', 'ben', az=52, push=.06); sc.wait(.9)
    t = sc.t; M['apre'] = t + .85; l.close(t=-1, dur=M['apre'] + 1.); l.mood('duro', .6, t=t); l.lean(x=-3, t=M['apre'], fade=.1); sc.cut('cu', 'logan', az=262, size=.31, push=.10, nebbia=.45, hide=('ben',)); sc.sfx('cuore', t=t + .1, gain=.5); sc.t = M['apre'] + .75; return R.fine(.05, .06)
