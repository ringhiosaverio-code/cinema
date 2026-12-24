"""Scena 12 — chi ha paura guarda in alto. Una cortina verde da un orizzonte all'altro, e una stella che non l'ha spenta lui"""
from ink.film import *; from ink.props import *; from ink.auto import Parla; from ink import luoghi as Lu, notte as No, town as Tw, fx as FX
def cuscino(x, z, r, yaw): # a sack of flour that somebody has slept on
    from ink.core import normals, f4, i4
    from ink.wear import ball
    m = ball((0, 0, 0), 1., 20); P = np.asarray(m.P, float); P = np.sign(P) * np.abs(P) ** .72; P = (P * [r, .155, r * .70]) @ RY(yaw).T + [x, .15 + .02 * np.sin(x * 9), z]; m.P = f4(P); m.N = normals(m.P, i4(m.T)); m.R = m.P.copy(); return m
def scene():
    st = No.Cima(); sc = Scene('12', st); M = sc.marks; V = V3; Y = st.Y; sc.room('aperto', 0); sc.bed('vento', 0, None, .45); sc.score('veglia2', 0, marks=M); gab = No.Gabbie(); fos = Lu.Fosse(ora=1)
    d = sc.role('doom', at=(0, 5.45), yaw=0, do='fermo', gait='solenne', talk=(('parla3',), .12), twos=False); e = sc.role('emerald', at=(1.55, 2.35), yaw=-24, do='fermo', talk=(('parla2',), .18)); st.stelle.spenta = lambda t: float(np.clip((t - M.get('spegne', 1e9)) / .16, 0, 1)); st.verde = lambda t: float(np.clip((t - M.get('alza', 1e9)) / 2.0, 0, 1))
    d.look((0, -30, 60), t=-1, head=.6); d.arms('dietro', t=-1); d.mood('serio', .6, t=-1); e.look('doom', t=-1); e.arms('giunte', t=-1); e.mood('calmo', t=-1); P = Parla(sc, 'doom', 'emerald', side=1, far=99, kk=dict(doom=dict(pitch=-6), emerald=dict(pitch=3)))
    # bare stone and no parapet: the river of candles is a long way down
    sc.cut('free', t=0, eye=(6.6, 8.8, -5.8), at=(-1.2, -34, 34), eye2=(5.2, 7.2, -4.4), fov=66); sc.wait(1.1); sc.say('12.1', to='doom', look=False, gest=0, gap=.15)
    sc.cut('free', eye=(1.38, 1.60, 7.85), at=(.24, 1.50, 3.0), eye2=(1.32, 1.60, 7.75), fov=52); sc.say('12.2', look=False, gest=0, gap=.25); e.mood('mezzo', t=sc.t - .1); sc.say('12.3', look=False, gest=0, gap=.10)
    sc.cut('cu', 'doom', abs=0, yaw=-30, side=1, pitch=-6); d.mood('mezzo', .8, t=sc.t + .9); sc.say('12.4', look=False, gest=0, gap=.15); e.mood('serio', t=sc.t - .3); sc.cut('mcu', 'emerald', abs=-24, yaw=24, side=1, push=.05); L = sc.say('12.5', to='doom', look=False, gest=0, over=True); e.mood('dubbio', t=L['t0'] + 2.0); sc.t = L['t1'] + .10
    sc.cut('mcu', 'doom', abs=0, yaw=34, side=1, pitch=-9, push=.10); d.mood('serio', t=sc.t); d.look((8, -22, 60), t=sc.t, head=.6); sc.say('12.6', look=False, gest=0, gap=.05)
    # she waits for the rest. There is no rest
    t = sc.t; e.at(1.35, 2.35, 4, t=t, do='fermo'); e.look('doom', t=t - .1, head=.6); e.mood('dubbio', t=t); sc.cut('free', eye=(1.25, 1.56, 5.0), at=(1.32, 1.46, 2.3), eye2=(1.27, 1.56, 5.25), fov=64, volto='emerald'); sc.wait(.55); e.look((1.4, -14, 30), t=sc.t - .15, head=.7); L = sc.say('12.7', to='doom', look=False, gest=0, over=True); T = L['t0']; e.look('doom', t=T + .9, head=.7); e.arms('aperte', w=.5, t=T + 1.7, fade=.4); e.look((3.6, 1.5, 3.0), t=T + 1.95, head=1.); e.look((-1.0, 1.5, 2.9), t=T + 2.75, head=1.); e.mood('triste', .7, t=T + 2.9); e.arms('giunte', t=T + 3.2, fade=.5); e.look('doom', t=T + 3.7, head=.8); sc.t = L['t1'] + .25
    # who keeps watch
    L = sc.say('12.8', look=False, gest=0, over=True); T = L['t0']; t = sc.t; d.look((0, -30, 60), t=t, head=.6); sc.cut('cu', 'doom', abs=0, yaw=52, side=1, pitch=-4, t=t)
    zy = 32.9; Z = [('zora', None, -.62, zy + .15, 178), ('danil', None, .16, zy + .45, 184), ('bimbo', None, .82, zy - .05, 190)]; G = {}
    for n, al, x, z, yw in Z: g = sc.role(n, at=(x, z), yaw=yw, do='fermo', y=0.); G[n] = g; g.look((0, 6, 0), t=-1, head=1.); g.mood('paura' if n != 'bimbo' else 'stupore', .6, t=-1); g.arms('giunte', t=-1); g.hands('presa', 'presa', t=-1); g.leave(-1); g.enter(T + 2.4); g.leave(T + 5.02)
    cand = turned([(0, 0), (.016, 0), (.015, .15), (.004, .152), (.003, .172), (0, .172)], n=10); CER = mat('flat', '#f3e6c4', '#d1b98c', rim=0, black=-3)
    def candele(C):
        P_ = []
        for n in G:
            if not C.on(n): continue
            h = (C.hand(n, 'R')[:3, 3] + C.hand(n, 'L')[:3, 3]) / 2; f = C.ev[n]['fw'][C.i]; q = h + f * .03 + [0, -.05, 0]; C.pg.draw(cand, CER, xf=X4(q, 0)); P_.append(q + [0, .165, 0])
        if P_: P_ = np.array(P_); FX.cards(C, P_, .035, .085, FX.FLAME(C.tt), seed=np.arange(len(P_)) * 1., base=True); FX.cards(C, P_ + [0, .03, 0], .42, .42, FX.GLOW('#ffd890', '#ff8a30', .32, .5)); [C.pg.light(lamp(p + [0, .10, -.06], (.36, .23, .11), 1.3), None) for p in P_[:3]]
    sc.draw(candele); sc.cut('free', t=T + 2.5, eye=(-.95, Y + 1.12, zy - 2.35), at=(.10, Y + 1.62, zy + .5), eye2=(-.80, Y + 1.12, zy - 2.15), fov=50); sc.cut('free', t=T + 5.02, eye=(2.1, .85, .9), at=(-.35, 3.0, 8), eye2=(1.9, .75, 1.3), at2=(-.30, 3.5, 8), fov=62); d.look((0, 18, 40), t=T + 5.0, head=.7); d.arms(None, t=T + 5.0, fade=.01); e.at(-2.4, 1.2, 14, t=T + 5.02, do='fermo'); e.arms('giunte', t=T + 5.0)
    sc.cut('free', t=T + 9.45, eye=(-.35, .62, 8.35), at=(.02, 1.50, 5.4), eye2=(-.30, .60, 8.05), fov=46); d.look((0, -6, 40), t=T + 9.4, head=.6); e.at(1.55, 2.35, -24, t=T + 11.9, do='fermo'); e.look('doom', t=T + 11.8); e.mood('serio', t=T + 11.8); sc.cut('cu', 'emerald', abs=-24, yaw=-20, side=1, t=T + 11.9); sc.cut('cu', 'doom', abs=0, yaw=-14, side=1, pitch=-3, t=T + 14.05, push=.12); d.mood('mezzo', .7, t=T + 14.8); sc.t = L['t1'] + .30
    P.i = 0; e.mood('dubbio', t=sc.t - .2); sc.cut('mcu', 'emerald', abs=-24, yaw=16, side=1); sc.say('12.9', to='doom', look=False, gest=0, gap=.30); sc.cut('ecu', 'doom', abs=0, yaw=24, side=1, push=.10); d.mood('duro', t=sc.t - .1); d.look((0, 10, 60), t=sc.t, head=.5); L = sc.say('12.10', look=False, gest=0, gap=.12)
    # a splendid piece of theatre, and the director watches it with a certain detachment
    t = sc.t; M['alza'] = t + .55; d.arms(None, t=t - .1, fade=.3); d.reach('R', lambda tt: np.tile([-.62, 2.42, 5.98], (len(tt), 1)), t=t + .05, dur=9.2, fade=.75, point=(-.15, .9, .35), palm=(0, .1, 1)); d.hands('molle', 'tesa', t=t); d.mood('serio', t=t); d.look((2, 30, 60), t=t + .3, head=.8); e.at(2.7, 1.9, -20, t=t, do='fermo'); e.look((0, 40, 80), t=t + .8); sc.sfx('veglia', t=t + .5); sc.cut('free', eye=(-2.7, .55, 1.6), at=(.6, 5.2, 14), eye2=(-2.9, .5, 1.2), at2=(.6, 6.4, 14), fov=74); sc.wait(3.0)
    t = sc.t; [(g.enter(t), g.mood('stupore', t=t - .1), g.look((0, 60, -10), t=t - .1, head=1.), sc.mute(n, t + .55 + .04 * i, 1.0, 'aaa ooo aaa ooo', 1.), g.leave(t + 1.62)) for i, (n, g) in enumerate(G.items())]; sc.cut('free', eye=(.95, Y + 1.05, zy - 1.75), at=(-.05, Y + 1.66, zy + .4), eye2=(.88, Y + 1.05, zy - 1.6), fov=50); sc.sfx('fiato_pozzo', t=t + .05, gain=.6); sc.wait(1.6)
    # a man who cannot help counting
    t = sc.t; a = gab.X_[2]; tn = sc.role('tony.berretto', at=(a + .10, .55), yaw=8, do='fermo'); tn.leave(-1); tn.enter(t); tn.leave(t + 1.72); tn.look((a + 3, 22, 30), t=-1, head=.8); tn.look((a - 4, 22, 30), t=t + .7, head=.8); tn.mood('dubbio', t=-1); tn.reach('R', (a + .02, 1.80, 1.00), t=t - .3, dur=.95, fade=.2, point=(.1, .9, .5), palm=(0, .1, 1)); tn.reach('R', (a - .12, 1.84, .98), t=t + .55, dur=2, fade=.2, point=(-.1, .9, .5), palm=(0, .1, 1)); tn.hands('molle', 'punta', t=-1); sc.mute('tony', t + .15, .4, 'due', .4); sc.mute('tony', t + .85, .4, 'tre', .4)
    def lontano(C): # the same Veil, from the yard of the cages
        if C.x.get('set') is not gab: return
        x = np.linspace(-700, 700, 80); [FX.curtain(C, np.stack([x, 60 + 30 * np.sin(x * .006 + s_) - .03 * np.abs(x), 380 + 50 * np.sin(x * .011 + C.tt * .15 + s_)], 1), h_, FX.CURTAIN(C.tt + s_, '#0b7a3c', '#35e07a', '#eafff0', a_, .35), s_) for h_, a_, s_ in ((210, .70, 0.), (290, .5, 40.))]; C.pg.light(lamp((a, 7, 8), (.10, .55, .28), 15.), None)
    def raggio(C): # it starts from his hand
        if not (M.get('alza', 1e9) - .2 < C.t < M['alza'] + 2.6) or not C.on('doom') or C.pg.eye[1] < Y + 14: return
        h = C.hand('doom', 'R')[:3, 3]; k = min(1, max(0, (C.tt - M['alza'] + .2) / .5)); e_ = np.array([0, 150., 330.]); u = np.linspace(0, k, 24)[:, None]; Lu.ribbon(C, h + (e_ - h) * u ** 1.6, .05 + 26. * u[:, 0] ** 2, '#35e07a', '#eafff0', .4, .34); C.pg.light(lamp(h, (.15, .9, .42), 2.4), None)
    sc.draw(raggio); sc.draw(lontano); sc.su(gab); sc.cut('free', eye=(a + .72, 1.30, -.70), at=(a + .02, 2.35, 3.0), eye2=(a + .66, 1.28, -.62), fov=58, volto='tony', hide=('doom', 'emerald')); sc.wait(1.7)
    # another who counts the breaths of a child
    t = sc.t; ks = V(1.95, .30, 2.55); ste = sc.role('steve.fasce', at=(1.02, 2.12), yaw=62, do='terra2'); kr = sc.role('kristoff', at=(ks[0], ks[2]), yaw=172, do='fianco', y=.30); [(x.leave(-1), x.enter(t), x.leave(t + 2.02)) for x in (ste, kr)]; ste.look('kristoff:chest', t=-1, head=.9); ste.mood('dolce', .6, t=-1); kr.close(t=t - 1, dur=9); kr.mood('calmo', t=-1); sc.mute('steve', t + .5, .45, 'uno', .3); sc.mute('steve', t + 1.35, .45, 'due', .3)
    sacchi = join([cuscino(*q) for q in ((1.72, 1.92, .42, 70), (2.02, 2.55, .44, 95), (1.80, 3.14, .42, 60), (2.50, 2.10, .40, 20), (2.56, 2.95, .40, 110))]); SAC = mat('flat', '#a98a5e', '#7a5f42', two=1, hatch=.5); sk = once('secchio12', lambda: bucket())
    def fosse(C):
        if C.x.get('set') is not fos: return
        C.pg.draw(sacchi, SAC); C.pg.draw(sk, [WOODP, IRONP, mat('water', '#2b4a5c', '#4d7890', '#cfe4f4', '#28405a', p=(.02,), scale=8)], xf=X4((1.52, 0, 2.72), 30)); C.pg.light(lamp((.35, 2.9, -.35), (.05, .34, .16), 5.), None); C.pg.light(lamp((2.75, .55, 1.55), (.62, .38, .18), 3.2), None)
    sc.draw(fosse); sc.su(fos); sc.cut('free', eye=(2.95, 1.02, .78), at=(1.60, .52, 2.10), eye2=(2.88, .98, .84), fov=58, hide=('doom', 'emerald')); sc.sfx('respiro', t=t + .2, gain=.4); sc.wait(2.0); sc.su(None)
    # in the middle of all that green, a star goes out
    t = sc.t; M['spegne'] = t + .75; D = V(.30, .62, .72); D = D / np.linalg.norm(D); E0 = V(.4, 1.75, 5.9); sc.cut('free', eye=E0, at=E0 + D * 20, fov=30, fov2=24, hide=('doom', 'emerald')); sc.sfx('silenzio', t=t + .72); sc.wait(1.75)
    t = sc.t; d.look(tuple(V(0, 1.8, 5.5) + D * 40), t=t - .2, head=.9); d.mood('stupore', .55, t=t + .15); d.release('R', t=t + .55, fade=1.6); d.hands(None, 'molle', t=t + .5); sc.cut('mcu', 'doom', abs=0, yaw=28, side=1, pitch=-8, size=.85); sc.wait(1.9); t = sc.t; sc.cut('free', eye=E0, at=E0 + D * 20, fov=9, fov2=7.5, hide=('doom', 'emerald')); sc.wait(1.15)
    t = sc.t; e.at(1.55, 2.35, -18, t=t, do='fermo'); e.look(tuple(V(0, 1.8, 5.5) + D * 40), t=t - .2, head=.8); e.mood('paura', .7, t=t); e.look('doom', t=t + .5, head=.8); sc.cut('cu', 'emerald', abs=-18, yaw=18, side=1); sc.say('12.11', to='doom', look=False, gest=0, gap=.45, dt=.15)
    t = sc.t; d.mood('duro', t=t); d.look((0, -4, 60), t=t + .1, head=.5); sc.cut('free', eye=(-1.25, 1.30, 2.75), at=(.95, 2.75, 9.0), eye2=(-1.2, 1.30, 2.9), fov=54, hide=('emerald',)); sc.say('12.12', look=False, gest=0, gap=1.5); return sc
