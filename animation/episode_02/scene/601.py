"""601 — quel chiodo. Un forno di notte, un medico che fischietta, un rettangolo chiaro sul muro"""
from ink.regista import *; from ink.ep2g import *; from ink.ep2b import _ball
from ink.town import loaf
def scene():
    fo = Forno(); R = Regia(601, fo, 'bottega', ['strada .06', 'forno .16'], 'chiodo', dentro=.7, side=1, far=2.8); sc, M = R.sc, R.M; sc.saldo = 1; R.fov_ = dict(cu=32, mcu=38, ms=46); D = dict
    S_ = lambda a, b, tt: st_((np.asarray(tt, float) - a) / (b - a)); V = lambda *c: np.stack(np.broadcast_arrays(*c), -1)
    st, zo, da, ba = R.cast('steve 1.45 .95 180 fermo +no; zora 1.00 -.85 8 fermo +no; danil -1.30 -1.35 0 fermo +no; banner 2.20 -2.80 180 fermo +no')
    fo.door = lambda t: float(S_(1.5, 2.3, t))
    h = sedile(st.b); hb = sedile(ba.b)
    for x, z, y, r in ((.45, -4.30, h, .19), (.40, -3.55, hb, .18)): fo.put(join([cyl(r, .06, (x, y - .06, z), 20), cyl(.05, y - .06, (x, 0, z), 10), cyl(.14, .03, (x, 0, z), 16)]), mat('wood', '#7d5030', '#5c3a22', p=(.14, 0, .9, .006)))
    fo.put(join([sack((1.15, 0, -5.35), 1.15, seed=7), sack((-.75, 0, -5.3), 1.0, seed=8), sack((-.2, 0, -5.45), 1.1, seed=9)]), mat('flat', '#e2d4b4', '#b8a080', rim=.2))
    # a hand on his side
    st.reach('L', ('steve:chest', (.19, -.14, .03)), t=-1, dur=30, fade=.01, rel=True, point=(-1, -.3, .4), palm=(-1, 0, 0)); st.lean(x=9, t=-1, fade=.01); st.mood('triste', .5, t=-1)
    sc.cut('free', t=0, eye=(.15, 1.62, 3.0), at=(1.40, 1.15, -.2), eye2=(.30, 1.60, 2.6), fov=46); sc.sfx('passi', t=.2, gain=0) if False else None; sc.wait(2.5)
    zo.look('steve', t=2.0)
    R.dice(1, (0, 'free', D(eye=(2.35, 1.66, 1.9), at=(1.10, 1.45, -.8), eye2=(2.22, 1.64, 1.7), fov=36)), look=False, dopo=.35)
    t = sc.t; st.go((1.35, -.35), (1.25, -1.15), t=t, speed=.7, end='fermo'); zo.go((.45, -1.05), (.25, -1.6), t=t, speed=.8, end='fermo'); da.look('steve', t=t + .2)
    sc.cut('free', t=t, eye=(-.55, 1.75, -3.7), at=(.85, 1.1, -.5), eye2=(-.4, 1.70, -3.5), fov=50); sc.wait(2.6)
    st.look('danil', t=sc.t); R.dice(2, (0, 'free', D(eye=(-.15, 1.62, -.30), at=(-1.30, 1.45, -1.38), eye2=(-.25, 1.60, -.40), fov=40)), look=False, dopo=.3)
    t = sc.t; zo.release(t=t); zo.at(.25, -1.6, 250, t=t); zo.look('danil', t=t); st.look('zora', t=t); R.dice(3, (0, 'zora', 232, 'cu', D(push=.04, style=D(hk=0.))), look=False, dopo=.6)
    # ---------------------------------------------- among the sacks, the doctor sews
    t = sc.t; M['cuce'] = t; st.release(t=t, fade=.01); st.lean(0, t=t, fade=.01); st.at(.45, -4.30, 270, t=t, do='seduto'); ba.at(.40, -3.55, 180, t=t, do='seduto'); zo.at(-.55, -2.2, 160, t=t); da.look(None, t=t)
    ba.lean(x=20, t=t, fade=.01); ba.look((.42, h + .25, -4.13), t=t, head=.9); st.mood('serio', .6, t=t); ba.mood('sorriso', .5, t=t)
    # the needle goes in and out, to the time of the tune
    cuci = lambda q: V(.34 + .035 * np.sin(q * 4.4), h + .24 + .03 * np.maximum(0, np.sin(q * 4.4)) + .0 * q, -4.08 + .10 * np.maximum(0, np.sin(q * 4.4)))
    ba.reach('R', cuci, t=t, dur=12, fade=.01, point=(-.2, -.2, -1), palm=(0, -1, 0))
    ba.reach('L', (.54, h + .17, -4.02), t=t, dur=12, fade=.01, point=(-.3, -.1, -1), palm=(.3, -1, 0))
    ago = Cosa(R, rope([(0, 0, 0), (0, -.012, .055), (0, -.03, .075)], .0032, 6), mat('metal', '#c8d0dc', '#ffffff', '#e8eef4', '#40444c', p=(.3, .8, .4, 0, 0))).mano('banner', 'R', t=t)
    sc.sfx('fischietta', t=t + .1, gain=1.0); sc.sfx('fischietta', t=t + 4.4, gain=.6)
    sc.cut('free', t=t, eye=(-1.45, 1.55, -3.0), at=(.45, .80, -3.95), eye2=(-1.25, 1.45, -3.2), fov=46); sc.wait(2.6)
    sc.cut('free', eye=(-.55, 1.75, -3.55), at=(.40, h + .22, -4.02), eye2=(-.45, 1.68, -3.62), fov=36); sc.wait(1.8)
    ba.look('steve', t=sc.t); R.dice(4, (0, 'free', D(eye=(-.70, 1.42, -4.55), at=(.38, 1.14, -3.60), eye2=(-.60, 1.40, -4.45), fov=38, hide=('steve',))), look=False, dopo=.45)
    # a plaster on the doctor's arm
    t = sc.t; toppa = Cosa(R, join([box(.055, .034, .006, (0, 0, 0))]), mat('flat', '#f4ead8', '#c8b498', rim=0)).braccio('banner', 'L', t=t, giu=.02, fuori=.040)
    st.look('banner', t=t); R.dice(5, (0, 'steve', 318, 'cu', D(push=.04, hide=('banner',))), look=False, dopo=.25)
    ba.mood('dubbio', .5, t=sc.t); R.dice(6, (0, 'free', D(eye=(-.75, 1.40, -4.45), at=(.38, 1.12, -3.60), eye2=(-.65, 1.38, -4.38), fov=34, hide=('steve',))), look=False, dopo=.55)
    # ---------------------------------------------- the bread, the wall, the nail
    t = sc.t; M['pane'] = t; ago.qui(None, t=t); ba.release(t=t, fade=.3); st.release(t=t, fade=.3); zo.at(-.75, -3.70, 115, t=t); zo.look('steve', t=t); st.look('zora', t=t)
    pane = Cosa(R, loaf((0, 0, 0), .24, .068, 0), BREADP).mano('zora', 'R', t=t, off=(0, .05, 0))
    zo.reach('R', (-.18, 1.12, -4.02), t=t + .2, dur=4.2, fade=.6, point=(1, 0, -.4), palm=(0, 1, 0))
    st.reach('R', (0.02, 1.08, -4.20), t=t + 1.3, dur=1.6, fade=.6, point=(-1, .1, .2), palm=(0, -.3, 1)); pane.mano('steve', 'R', t=t + 2.05, off=(0, .05, 0))
    sc.cut('free', t=t, eye=(.3, 1.60, -2.15), at=(-.15, 1.10, -4.05), eye2=(.2, 1.55, -2.35), fov=46, hide=('banner',)); sc.wait(2.8)
    t = sc.t; zo.release(t=t, fade=.6); zo.look((.42, 1.75, -.12), t=t + .2); zo.mood('triste', .5, t=t)
    sc.cut('free', t=t, eye=(-1.20, 1.72, -5.15), at=(-.05, 1.55, -1.5), eye2=(-1.10, 1.70, -4.90), fov=40, hide=('banner', 'steve')); sc.wait(1.2)
    R.dice(7, (0, 'free', D(eye=(-.45, 1.62, -1.9), at=(-.68, 1.55, -3.6), eye2=(-.48, 1.62, -2.1), fov=38, hide=('banner', 'steve'))), look=False, dopo=.3)
    sc.cut('free', eye=(.62, 1.70, -1.60), at=(.42, 1.74, -.13), eye2=(.55, 1.72, -1.35), fov=42, hide=('zora', 'steve', 'banner', 'danil')); sc.sfx('cuore', t=sc.t + .2, gain=.4); sc.wait(2.0)
    # he looks at the boy who kneads, at the nail, at her. He eats the bread
    da.look('zora:handR', t=sc.t, head=.9); da.lean(x=18, t=sc.t, fade=.01)
    impasta = lambda s_: lambda q: V(-1.30 + s_ * .11 + .02 * s_ * np.sin(q * 3.1), 1.045 + .035 * np.sin(q * 3.1 + s_), -.98 + .07 * np.cos(q * 3.1 + .6 * s_))
    da.reach('L', impasta(1), t=sc.t, dur=14, fade=.01, point=(0, -.4, 1), palm=(0, -1, 0)); da.reach('R', impasta(-1), t=sc.t, dur=14, fade=.01, point=(0, -.4, 1), palm=(0, -1, 0))
    Cosa(R, _ball((0, 0, 0), 1., 14, (.17, .05, .13)), mat('flat', '#f2e2bc', '#c8a878', rim=.2)).qui((-1.30, 1.04, -.95), t=sc.t)
    t = sc.t; st.look((-1.3, 1.25, -1.2), t=t); sc.cut('free', t=t, eye=(-.10, 1.72, -.55), at=(-1.30, 1.22, -1.15), eye2=(-.20, 1.68, -.62), fov=44); sc.sfx('pane', t=t + .5, gain=.25); sc.sfx('pane', t=t + 1.4, gain=.2); sc.wait(2.0)
    t = sc.t; st.look((.42, 1.75, -.12), t=t); st.mood('triste', .6, t=t); sc.cut('cu', 'steve', az=300, fov=28, push=.04, hide=('banner',)); sc.wait(1.5); st.look('zora', t=sc.t); zo.look('steve', t=sc.t); sc.wait(1.2)
    t = sc.t; st.release(t=t); st.reach('R', 'steve:mouth', t=t + .15, dur=1.5, fade=.5, rel=False) if False else st.reach('R', ('steve:head', (.04, -.11, .14)), t=t + .15, dur=1.6, fade=.55, rel=True, point=(.2, .8, -.4), palm=(0, 0, -1)); st.look((-.4, .9, -4.1), t=t)
    pane.qui((.06, 1.0, -4.55), 40, t=t); Cosa(R, _ball((0, 0, 0), 1., 12, (.048, .030, .038)), mat('flat', '#e8c088', '#a87840', rim=.25)).mano('steve', 'R', t=t, off=(0, .035, 0))
    sc.cut('mcu', 'steve', t=t, az=292, fov=36, push=.06, hide=('banner', 'zora')); sc.sfx('pane', t=t + .75, gain=.35); sc.wait(2.6)
    return R.fine(.3, .9)
