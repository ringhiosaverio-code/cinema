"""503 — la finestra. Un dio entra senza bussare, un uomo che trema lo ferma con una frase"""
from ink.regista import *; from ink.ep2f import *
def scene():
    ca = CasaMuta(); ca.build(); ca.made = True
    R = Regia(503, ca, 'grotta', ['vuoto .10'], 'finestra', dentro=.4, side=1, far=3.); sc, M = R.sc, R.M; sc.saldo = 1; R.fov_ = dict(cu=32, mcu=38, ms=46); D = dict
    S_ = lambda a, b, tt: st_((np.asarray(tt, float) - a) / (b - a))
    V = lambda *c: np.stack(np.broadcast_arrays(*c), -1)
    st, to, sh, na, ow, dm = R.cast('steve 29.0 .9 90 fermo +no; tony 29.4 2.2 75 fermo +no; shangchi 28.3 2.1 80 fermo +no; natasha 28.6 2.9 85 fermo +no; owen 29.6 -1.5 60 fermo +no; doom 31.9 .2 268 fermo +no')
    tutti = (st, to, sh, na)
    def P_(r, x, z, yaw, t, do_='fermo'): r.release(t=t); r.at(x, z, yaw, t=t, do=do_)
    [r.look('doom', t=-1) for r in (st, to, sh, na, ow)]; st.mood('serio', .8, t=-1); dm.look('owen', t=-1)
    sc.sfx('vetro_tic', t=.1, gain=.9); sc.sfx('vetri', t=.3, gain=.5); sc.cut('free', t=0, eye=(27.2, 2.3, 3.0), at=(31.0, 1.05, -.8), eye2=(27.5, 2.2, 2.75), fov=58); sc.wait(1.9)
    R.dice(1, (0, 'doom', 295, 'cu', D(push=.05)), look=False, dopo=.3); st.look('doom', t=sc.t); R.dice(2, (0, 'steve', 66, 'cu', D(push=.04)), look=False, dopo=.25); dm.look('steve', t=sc.t); R.dice(3, (0, 'doom', 240, 'cu', D(push=.05)), look=False, dopo=.35)
    # ---------------------------------------------- the floor becomes water
    t = sc.t; M['acqua'] = t; P_(ow, 30.3, .35, 82, t); ow.mood('paura', .7, t=t); ow.look('doom', t=t); dm.look('owen', t=t)
    ca.acqua = lambda q: float(S_(M['acqua'] + .35, M['acqua'] + 2.0, q) * (1 - S_(M.get('giu', 1e8), M.get('giu', 1e8) + 1.5, q)))
    dm.reach('R', (31.5, 1.55, .0), t=t + .1, dur=9, fade=.6, point=(-1, .2, 0), palm=(-.3, -1, 0)); sc.sfx('acqua_via', t=t + .5, gain=.7); sc.sfx('mari', t=t + .6, gain=.4)
    sc.cut('free', t=t, eye=(27.4, 2.6, 2.9), at=(30.6, .7, -.3), eye2=(27.7, 2.45, 2.65), fov=56); sc.wait(2.7); ow.shake(3, t=sc.t, n=6)
    R.dice(4, (0, 'owen', 118, 'cu', D(push=.05, style=D(hk=0.))), look=False, dopo=.25); ow.shake(3, t=sc.t, n=4); R.dice(5, (0, 'doom', 238, 'cu', D(push=.05)), look=False, dopo=.25); ow.shake(3, t=sc.t, n=4); R.dice(6, (0, 'owen', 116, 'cu', D(push=.07, style=D(hk=0.))), look=False, dopo=.5)
    t = sc.t; M['giu'] = t; dm.release(t=t + .4, fade=1.1); sc.cut('free', t=t, eye=(30.35, 1.60, -2.15), at=(31.55, 1.28, .05), eye2=(30.5, 1.55, -1.95), fov=46); sc.wait(2.4)
    R.dice(7, (0, 'owen', 108, 'cu', D(push=.04, style=D(hk=0.))), look=False, dopo=.35)
    # ---------------------------------------------- he goes
    t = sc.t; ow.release(t=t, fade=.3); ow.go((29.75, .95), t=t, speed=.6, yaw=250, end='fermo'); st.look('owen', t=t); sc.cut('free', t=t, eye=(30.9, 1.9, 3.0), at=(29.3, 1.05, .6), eye2=(30.7, 1.82, 2.8), fov=46, hide=('natasha',)); sc.wait(2.4)
    P_(ow, 29.75, .95, 262, sc.t); ow.look('steve', t=sc.t); ow.mood('triste', .6, t=sc.t); R.dice(8, (0, 'owen', 228, 'cu', D(push=.06, hide=('doom',), style=D(hk=0.))), look=False, dopo=.55)
    t = sc.t; ow.leave(t); dm.leave(t); sc.sfx('vuoto', t=t, gain=.6); G_ = [r.look((29.7, 1.5, .95), t=t) for r in tutti]; sc.cut('free', t=t, eye=(32.9, 2.5, 3.0), at=(28.9, .8, -.4), eye2=(33.1, 2.6, 3.15), fov=60); sc.wait(3.0)
    # ---------------------------------------------- the thread, and who holds it
    P_(st, 29.3, -.2, 40, sc.t); P_(sh, 28.4, .5, 60, sc.t); P_(to, 30.3, .9, 300, sc.t); sh.look('steve', t=sc.t); st.look((26.3, 1.0, -.4), t=sc.t); st.mood('serio', .6, t=sc.t)
    R.dice(9, (0, 'shangchi', 92, 'cu'), look=False, dopo=.25); st.look('shangchi', t=sc.t); R.dice(10, (0, 'steve', 8, 'cu', D(push=.05)), look=False, dopo=.35); to.look('steve', t=sc.t); R.dice(11, (0, 'tony', 272, 'cu'), look=False, dopo=.3); st.look('tony', t=sc.t); R.dice(12, (0, 'steve', 72, 'cu', D(push=.07)), look=False, dopo=.45)
    # ---------------------------------------------- he closes the window
    t = sc.t; M['chiude'] = t; P_(st, 29.72, -2.82, 184, t); st.look((29.9, 1.45, -3.6), t=t); P_(to, 30.9, 0, 200, t); P_(sh, 28.2, .2, 160, t)
    ca.anta = lambda q: 1 - float(S_(M['chiude'] + .9, M['chiude'] + 2.1, q))
    st.reach('R', lambda q: V(29.62 + .26 * S_(M['chiude'] + .9, M['chiude'] + 2.1, q), 1.46, -3.30 - .10 * S_(M['chiude'] + .9, M['chiude'] + 2.1, q)), t=t + .25, dur=2.4, fade=.45, point=(0, .3, -1), palm=(.6, 0, -.6))
    sc.sfx('porta', t=t + 2.05, gain=.7); sc.cut('free', t=t, eye=(31.3, 1.75, -1.25), at=(29.7, 1.40, -3.45), eye2=(31.1, 1.70, -1.4), fov=46, hide=('tony', 'shangchi', 'natasha')); sc.wait(2.6)
    sc.cut('free', eye=(30.2, 1.8, 1.6), at=(29.8, 1.35, -3.4), eye2=(30.1, 1.7, .9), fov=46); sc.wait(2.6)
    return R.fine(.3, 1.2)
