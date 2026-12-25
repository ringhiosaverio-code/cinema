"""101 — il terzo mattino. Chi conta il pane se ne accorge: ieri erano di più"""
from ink.regista import *; from ink import sets as S
def scene():
    R = Regia(101, S.LowerTown(), 'bottega', ['strada .18'], 'veglia', dentro=.8, kk=dict(zora=dict(pitch=2)), far=3.2); sc, M, st = R.sc, R.M, R.st; st.door = lambda t: 1.; st.sunturn = lambda t: 12.; st.room = lambda p: abs(p[0]) < 2.75 and -5.6 < p[2] < -.25 and p[1] < 2.9
    z, d = R.cast('zora -1.12 -2.55 -90 :calmo; danil .55 -1.95 -60 :calmo'); X0, Y0 = -1.86, .885
    P = [(X0 + dx, zz) for zz in (-2.98, -2.70, -2.42, -2.14) for dx in (.20, -.10)]; q = np.random.default_rng(5); L = [(loaf((0, 0, 0), .27, .075, 90 + q.uniform(-9, 9)), X4((x, Y0, k))) for x, k in P[:-1]]; ult = loaf((0, 0, 0), .27, .075, 84); M['ultimo'] = 1e9
    sc.draw(lambda C: [C.pg.draw(m, BREADP, xf=X) for m, X in L]); pane = Cosa(R, ult, BREADP)
    # two fingers, one loaf after the other
    z.lean(x=17, t=-1); z.hands('molle', 'due', t=-1); T0 = .5; dt = .52
    def dito(tt):
        u = np.clip((tt - T0) / dt, 0, len(P) - 2.001); i = u.astype(int); f = st_01(u - i, .35, 1.); A = np.array([(x, k) for x, k in P[:-1]]); p = A[i] * (1 - f[:, None]) + A[np.minimum(i + 1, len(A) - 1)] * f[:, None]; y = Y0 + .175 + .055 * np.sin(np.pi * f); return np.stack([p[:, 0] + .13, y, p[:, 1]], 1)
    z.reach('R', dito, t=-1, dur=T0 + 1 + dt * 5.2, fade=.01, point=(-.75, -.62, .1), palm=(.1, -.9, 0)); z.look('zora:handR', t=-1, head=.9)
    sc.cut('free', t=0, eye=(-1.62, 1.34, -1.35), at=(-1.80, .93, -2.72), eye2=(-1.50, 1.36, -1.55), fov=38, near=.05); [sc.sfx('pane', t=T0 + dt * i, gain=.25) for i in range(6)]; sc.t = 1.2
    a = sc.say('101.1', off=True, look=False, gap=.1); T = a['t0'] + (a['t1'] - a['t0']) * .52; sc.cut('mcu', 'zora', t=1.2 + 2.1, abs=-90, yaw=30, side=1, push=.08); sc.cut('ms', 'danil', t=1.2 + 4.6, abs=-60, yaw=28, side=-1); sc.cut('cu', 'zora', t=T, abs=-90, yaw=22, side=1, push=.10)
    # the finger stops in the air
    z.release('R', t=T - .2); z.reach('R', (-1.62, 1.16, -2.40), t=T - .15, dur=(a['t1'] - T) + 1.1, fade=.3, point=(-.75, -.35, .1), palm=(.1, -.9, 0)); z.look((-3, 1.75, 1.), t=T + .1, head=.85); z.mood('dubbio', t=T); z.lean(x=6, t=T, fade=.5)
    z.look('danil', t=sc.t - .15); z.turn(52, t=sc.t - .2); d.look('zora', t=sc.t); R('2/mcu 3/mcu 4/cu+.25'); d.go((-.42, -2.28), t=sc.t - .1, yaw=-112, speed=1.1); R('5/ms'); R('6/cu')
    # a kiss on the forehead, and he goes with the basket
    t = sc.t; z.mood('serio', t=t); d.at(-.60, -2.33, -112, t=t, do='fermo'); d.reach('L', 'zora:armR', t=t, dur=1.5, fade=.3, point=(-.6, .2, .6), palm=(-.3, -.8, 0)); d.lean(x=22, t=t + .05, fade=.35); d.close(t=t + .35, dur=.7); z.close(t=t + .5, dur=.55); d.mood('dolce', t=t); z.mood('mezzo', .5, t=t + .4); d.lean(0, t=t + 1.1, fade=.3)
    sc.cut('ots', 'danil', 'zora', t=t, side=1, size='mcu'); sc.wait(1.45); t = sc.t; d.release(t=t - .1); d.go((.9, -1.5), (1.45, -.2), (1.5, 1.2), t=t - .15, speed=1.25); d.leave(t + 3.4); z.look('danil', t=t); sc.cut('free', eye=(-2.55, 1.62, -3.6), at=(.2, 1.2, -1.6), eye2=(-2.45, 1.6, -3.5), fov=52); sc.sfx('porta', t=t + 1.9, gain=.5); sc.wait(2.3)
    # one more. For nobody
    t = sc.t; z.turn(-90, t=t - 1.0); z.look((X0, .9, -2.14), t=t - .3, head=.9); z.mood('triste', .5, t=t); x, k = P[-1]; u0 = t + .1; pos = lambda tt: np.stack([np.interp(tt, [u0, u0 + .75], [-1.45, x + .12]), np.interp(tt, [u0, u0 + .75, u0 + 1.0], [1.18, Y0 + .20, Y0 + .10]), np.interp(tt, [u0, u0 + .75], [-2.45, k])], 1); z.lean(x=17, t=t - .2, fade=.5); z.hands('molle', 'coppa', t=t - .3); z.reach('R', pos, t=t - .02, dur=1.35, fade=.02, point=(-.8, -.45, .2), palm=(0, -1, 0))
    pane.mano('zora', 'R', t - .02, off=(0, .055, .0)); pane.qui((x, Y0, k), 0, t=u0 + 1.02); sc.sfx('pane', t=u0 + 1.0, gain=.5); sc.cut('free', eye=(-1.45, 1.42, -1.42), at=(-1.88, .90, -2.45), eye2=(-1.62, 1.22, -1.52), fov=40, near=.05); z.release('R', t=u0 + 1.15); sc.wait(2.6); return R.fine(.1, .5)
