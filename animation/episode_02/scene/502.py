"""502 — undici minuti. Una casa dove non si sente niente, un disegno storto, un laboratorio che si ricorda com'era"""
from ink.regista import *; from ink.ep2f import *; from ink.ep2b import _ball
def scene():
    ca = CasaMuta(); ca.build(); ca.made = True
    R = Regia(502, ca, 'muto', [], 'undici', dentro=.6, side=1, far=3.); sc, M = R.sc, R.M; sc.saldo = 1; R.fov_ = dict(cu=32, mcu=38, ms=46); D = dict
    S_ = lambda a, b, tt: st_((np.asarray(tt, float) - a) / (b - a))
    st, to, sh, na, ow = R.cast('steve -.35 2.55 180 fermo +no; tony .55 2.45 188 fermo +no; shangchi -1.0 2.5 172 fermo +no; natasha .0 2.2 182 fermo +no; owen 26.3 -.55 270 fermo +no -')
    vi, do, bi = R.cast('doomstadt-40m 32.3 -2.75 180 fermo +no -; doomstadt-31f 30 3.2 180 fermo +no -; vrasna-5k 30.2 3.0 180 fermo +no -')
    tutti = (st, to, sh, na)
    def P_(r, x, z, yaw, t, do_='fermo'): r.release(t=t); r.lean(0, t=t, fade=.01); r.at(x, z, yaw, t=t, do=do_)
    def G_(chi, dove, t): [r.look(dove, t=t + .07 * n) for n, r in enumerate(chi)]
    # ---------------------------------------------- a country without sound, and then a door
    G_(tutti, (0, 1.0, -1.0), -1); sc.cut('free', t=0, eye=(2.75, 2.25, -2.45), at=(-.3, .95, 1.1), eye2=(2.55, 2.15, -2.25), fov=60); sc.wait(2.6)
    t = sc.t; sc.room('casa', t=t); sc.bed('ronzio', t, t + 16, .10); sc.sfx('porta', t=t, gain=1.0)
    for n, (r, x, z) in enumerate(((st, -.2, 1.45), (to, .9, 1.25), (sh, -1.35, 1.35), (na, -1.55, .35))): r.go((x, z), t=t + .15 * n, speed=.8, end='fermo')
    sc.cut('free', t=t, eye=(.15, 2.05, -2.6), at=(-.1, .85, .7), eye2=(.12, 2.0, -2.45), fov=56); sc.wait(2.4)
    # ---------------------------------------------- a table for three
    t = sc.t; P_(st, -.2, 1.45, 180, t); P_(to, 1.5, .65, 250, t); P_(sh, -1.2, 1.5, 150, t); P_(na, -1.55, .15, 100, t); G_(tutti, (0, .78, -.1), t)
    sc.cut('free', t=t, eye=(1.15, 1.85, 1.55), at=(-.1, .72, -.25), eye2=(.98, 1.72, 1.32), fov=50, hide=('steve',)); sc.wait(2.0)
    t = sc.t; na.look((-1.25, 1.75, -2.9), t=t); sc.cut('free', t=t, eye=(-.55, 1.60, -.45), at=(-1.25, 1.68, -2.9), eye2=(-.80, 1.65, -1.05), fov=45, hide=('steve', 'tony', 'shangchi', 'natasha')); sc.wait(2.1)
    na.look('steve', t=sc.t - .2); R.dice(1, (0, 'natasha', 142, 'cu', D(push=.04)), look=False, dopo=.25); to.look((0, .8, 0), t=sc.t); R.dice(2, (0, 'tony', 222, 'cu', D(push=.04)), look=False, dopo=.45)
    # ---------------------------------------------- a drawing
    t = sc.t; M['disegno'] = t; P_(st, 13.34, -1.92, 228, t); st.look((12.45, 1.45, -2.49), t=t); st.mood('dubbio', .4, t=t); ca.storto = lambda q: -9. * (1 - float(S_(M['disegno'] + 3.0, M['disegno'] + 3.7, q)))
    sc.cut('free', t=t, eye=(11.6, 1.75, .25), at=(12.75, 1.2, -2.3), eye2=(11.75, 1.68, .0), fov=52); sc.wait(1.5)
    sc.cut('free', eye=(12.45, 1.50, -1.10), at=(12.45, 1.46, -2.49), eye2=(12.45, 1.49, -1.28), fov=50, hide=('steve',)); sc.wait(1.6)
    t = sc.t; st.reach('L', (12.95, 1.56, -2.42), t=t, dur=1.3, fade=.4, point=(.1, .2, -1), palm=(-1, 0, 0)); sc.sfx('fruscio', t=t + .35, gain=.5); sc.cut('free', t=t, eye=(11.35, 1.65, -.75), at=(12.95, 1.42, -2.3), eye2=(11.5, 1.63, -.9), fov=44); sc.wait(1.7)
    P_(st, 13.34, -1.92, 25, sc.t); st.look((15.0, 1.6, 2.0), t=sc.t - .1); st.mood('stupore', .3, t=sc.t); R.dice(3, (0, 'free', D(eye=(13.95, 1.70, -.55), at=(13.34, 1.68, -1.92), eye2=(13.9, 1.69, -.68), fov=36)), look=False, dopo=.35)
    # ---------------------------------------------- the burnt laboratory
    t = sc.t; M['lab'] = t; sc.room('grotta', t=t); sc.bed('vuoto', t, t + 30, .10); ow.enter(t); P_(ow, 26.36, -.55, 270, t); ow.lean(x=16, t=t, fade=.01); ow.mood('triste', .5, t=t)
    ow.reach('R', (26.18, 1.02, -.92), t=t, dur=12, fade=.01, point=(-1, -.2, -.2), palm=(0, -1, 0)); ca.bullone = lambda q: float(S_(M['lab'] + 2.2, M['lab'] + 3.1, q) * (1 - S_(M['lab'] + 3.9, M['lab'] + 4.7, q)))
    P_(st, 30.3, 1.9, 238, t); P_(to, 31.5, 2.1, 248, t); P_(sh, 29.5, 2.6, 250, t); P_(na, 30.8, 2.8, 244, t); G_(tutti, (26.3, 1.5, -.55), t)
    sc.cut('free', t=t, eye=(33.2, 2.45, 2.7), at=(28.2, .9, -.6), eye2=(32.9, 2.35, 2.55), fov=58); sc.wait(2.2)
    R.dice(4, (0, 'steve', 272, 'cu', D(push=.04)), look=False, dopo=.25); ow.lean(x=4, t=sc.t, fade=.8); ow.look('steve', t=sc.t); R.dice(5, (0, 'owen', 12, 'cu', D(push=.05, style=D(hk=0.))), look=False, dopo=.35)
    sc.cut('free', eye=(26.85, 1.40, -1.80), at=(26.16, .93, -.95), eye2=(26.74, 1.32, -1.68), fov=34); sc.wait(2.6)
    to.look('owen', t=sc.t); to.mood('serio', .5, t=sc.t); R.dice(6, (0, 'tony', 282, 'cu'), look=False, dopo=.25); ow.release(t=sc.t, fade=.4); P_(ow, 26.55, -.55, 345, sc.t); ow.look('steve', t=sc.t); R.dice(7, (0, 'owen', 34, 'cu', D(push=.04, style=D(hk=0.))), look=False, dopo=.3); sh.look('owen', t=sc.t); R.dice(8, (0, 'shangchi', 278, 'cu'), look=False, dopo=.35)
    # ---------------------------------------------- the room remembers
    t = sc.t; M['ricordo'] = t; ow.release(t=t, fade=.4); P_(ow, 29.3, -.55, 160, t); ow.look((29.8, .9, -1.4), t=t); ow.reach('R', (29.55, .95, -1.05), t=t + .1, dur=2.4, fade=.5, point=(.3, -.3, -1), palm=(0, -1, 0))
    P_(st, 30.9, 1.5, 200, t); P_(to, 32.2, 1.2, 210, t); P_(sh, 28.6, 2.0, 170, t); P_(na, 31.6, 2.4, 205, t); G_(tutti, (29.8, 1.0, -2.0), t)
    ca.ricordo = lambda q: float(S_(M['ricordo'] + .5, M['ricordo'] + 3.0, q) * (1 - S_(M.get('cenere', 1e8), M.get('cenere', 1e8) + 1.6, q)))
    sc.sfx('sussurri', t=t + .4, gain=.5); sc.cut('free', t=t, eye=(33.3, 2.2, 1.9), at=(29.5, .9, -1.6), eye2=(33.0, 2.1, 1.6), fov=60); sc.wait(3.4)
    vi.enter(sc.t); P_(vi, 32.3, -2.75, 180, sc.t); vi.reach('R', ('doomstadt-40m:head', (-.14, -.02, .04)), t=sc.t, dur=14, fade=.3, point=(.3, 1, 0), palm=(.9, 0, 0), rel=True)
    NERO_ = mat('flat', '#2a2630', '#16141a', rim=.4, gloss=.4); cornetta = Cosa(R, join([rope([(-.10, -.012, 0), (-.05, .012, 0), (.05, .012, 0), (.10, -.012, 0)], .019, 10), _ball((-.10, -.016, 0), 1., 10, (.030, .024, .030)), _ball((.10, -.016, 0), 1., 10, (.030, .024, .030))]), NERO_).mano('doomstadt-40m', 'R', t=sc.t, off=(-.06, .02, .0))
    Cosa(R, box(.20, .14, .05, (0, 0, 0)), NERO_).qui((31.82, 1.10, -3.33), t=sc.t)
    sc.cut('free', eye=(31.45, 1.80, -.85), at=(32.35, 1.42, -3.2), eye2=(31.6, 1.76, -1.15), fov=44); sc.wait(1.4)
    R.dice(9, (0, 'free', D(eye=(33.5, 1.75, -1.3), at=(32.25, 1.40, -2.85), eye2=(33.3, 1.72, -1.45), fov=40)), look=False, dopo=.35)
    t = sc.t; M['spia'] = t; sc.sfx('segnale', t=t, gain=.35); sc.cut('free', t=t, eye=(32.55, 1.62, -2.25), at=(32.8, 1.55, -3.35), eye2=(32.62, 1.60, -2.55), fov=34, hide=('doomstadt-40m',)); sc.wait(1.7)
    vi.look((32.8, 1.55, -3.35), t=sc.t - .2); sc.cut('free', eye=(31.5, 1.75, -1.0), at=(32.45, 1.35, -3.1), eye2=(31.6, 1.72, -1.15), fov=42); sc.wait(1.0); vi.release(t=sc.t, fade=.5); vi.reach('R', (31.85, 1.20, -3.25), t=sc.t, dur=1.0, fade=.45, point=(0, .2, -1), palm=(0, -1, 0)); cornetta.qui((31.82, 1.27, -3.30), t=sc.t + .75); sc.sfx('clic', t=sc.t + .75, gain=.8); sc.wait(1.4)
    vi.look(None, t=sc.t); ow.release(t=sc.t, fade=.4); P_(ow, 30.0, -.3, 40, sc.t); ow.look('steve', t=sc.t); R.dice(10, (0, 'owen', 70, 'cu', D(push=.06, style=D(hk=0.))), look=False, dopo=.5)
    # ---------------------------------------------- a woman in the door
    t = sc.t; M['porta'] = t; do.enter(t); bi.enter(t); P_(do, 30.0, 3.15, 180, t); P_(bi, 29.82, 2.98, 170, t); bi.at(29.82, 2.98, 170, t=t, do='seduto', y=.62)
    do.reach('L', (29.80, 1.02, 2.90), t=t, dur=4, fade=.01, point=(-1, 0, 0), palm=(0, 0, 1)); do.reach('R', (30.26, 1.09, 2.91), t=t, dur=4, fade=.01, point=(-.3, 0, -1), palm=(-.5, 1, 0))
    do.look('vrasna-5k', t=t); do.mood('sorriso', .9, t=t); bi.look('doomstadt-31f', t=t)
    Cosa(R, join([_ball((0, 0, 0), 1., 14, (.14, .058, .07)), _ball((.0, .022, 0), 1., 10, (.11, .048, .055))]), mat('flat', '#f0dcae', '#b89060', rim=.25)).qui((30.24, 1.16, 2.96), yaw=25., t=t)
    Cosa(R, join([rope([(x - .02, .066, -.035), (x, .074, 0), (x + .02, .066, .035)], .006, 6) for x in (-.055, 0, .055)]), mat('flat', '#b07c44', '#80582c', rim=0)).qui((30.24, 1.16, 2.96), yaw=25., t=t)
    for r in tutti: r.look((30, 1.3, 3.2), t=t)
    sc.sfx('risata_bimbo', t=t + .5, gain=.5); sc.cut('free', t=t, eye=(30.0, 1.58, .45), at=(30.02, 1.38, 3.1), eye2=(30.0, 1.54, .8), fov=41, hide=('steve', 'owen', 'tony', 'shangchi', 'natasha'), luce=1.3); sc.wait(3.2)
    # ---------------------------------------------- ash, and the window
    t = sc.t; M['cenere'] = t; do.leave(t + .9); bi.leave(t + .9); vi.leave(t + .9); P_(to, 29.55, -2.55, 180, t); to.look((30, 1.4, -5), t=t); to.mood('serio', .6, t=t); P_(st, 30.7, -1.7, 232, t); P_(ow, 28.4, -1.1, 70, t); P_(sh, 28.2, 1.6, 150, t); P_(na, 31.8, .8, 215, t); st.look('tony', t=t)
    sc.cut('free', t=t, eye=(31.6, 2.0, 1.2), at=(29.8, 1.25, -3.2), eye2=(31.2, 1.85, .5), fov=50); sc.wait(2.8)
    sc.cut('free', eye=(29.95, 1.68, -1.0), at=(30.05, 1.45, -3.9), eye2=(30.0, 1.64, -1.4), fov=42, hide=('steve',)); sc.wait(1.3)
    to.release(t=sc.t, fade=.4); P_(to, 29.55, -2.55, 100, sc.t); to.look('steve', t=sc.t); R.dice(11, (0, 'tony', 72, 'cu', D(push=.04, hide=('steve',))), look=False, dopo=.35)
    st.look((28.4, 1.5, -1.1), t=sc.t); P_(st, 30.5, -1.6, 285, sc.t); R.dice(12, (0, 'steve', 252, 'cu', D(push=.04, hide=('tony',))), look=False, dopo=.25); ow.look('steve', t=sc.t); R.dice(13, (0, 'owen', 100, 'cu', D(push=.05, style=D(hk=0.))), look=False, dopo=.55)
    # ---------------------------------------------- a white thread
    t = sc.t; M['filo'] = t; ca.filo = lambda q: float(S_(M['filo'] + .2, M['filo'] + 2.4, q)); sc.sfx('filo', t=t + .4, gain=.6); st.look((26.3, 1.1, -.4), t=t + .5); P_(st, 28.6, .7, 262, t); P_(ow, 27.7, -1.35, 40, t); ow.look((26.6, .7, -.2), t=t)
    sc.cut('free', t=t, eye=(28.7, 1.75, 1.35), at=(26.5, .75, -.25), eye2=(28.45, 1.6, 1.15), fov=50, hide=('steve', 'tony', 'shangchi', 'natasha')); sc.wait(2.8)
    st.look((27.0, 1.15, -.3), t=sc.t); R.dice(14, (0, 'steve', 244, 'cu', D(push=.04)), look=False, dopo=.25); ow.look('steve', t=sc.t); R.dice(15, (0, 'owen', 66, 'cu', D(push=.04, style=D(hk=0.))), look=False, dopo=.35)
    st.look('owen', t=sc.t); st.mood('paura', .35, t=sc.t); R.dice(16, (0, 'steve', 300, 'cu', D(push=.06)), look=False, dopo=.3); ow.mood('triste', .6, t=sc.t); R.dice(17, (0, 'owen', 70, 'cu', D(push=.06, style=D(hk=0.))), look=False, dopo=.5)
    st.mood('stupore', .7, t=sc.t); R.dice(18, (0, 'steve', 298, 'cu', D(push=.10)), look=False, dopo=.0); st.look((26.6, .4, -.2), t=sc.t + .7); st.mood('triste', .8, t=sc.t + .7)
    sc.cut('cu', 'steve', az=292, fov=24, push=.09); sc.wait(3.0); R.dice(19, (0, 'owen', 68, 'cu', D(push=.04, style=D(hk=0.))), look=False, dopo=1.4)
    return R.fine(.3, .9)
