"""Fights in few words. Every blow has a moment, and at that moment the hand IS where it lands; whoever receives it moves because of it, and pays.
L = Lotta(R); L.colpo('sam', 'steve', 'pugno', esito='schiva'); L.colpo('ben', 'hulk', 'gancio', esito='vola', d=4, a='torso')"""
from .regista import *
from .rig import fk, qr; from .moves import qy, yaw_of
# name: clip, moment of contact (s), limb, how far before it starts, how long after, speed
MOSSE = dict(pugno=('boxe', .83, 'R', .52, .42, 1.15), diretto=('boxe', 7.75, 'R', .50, .45, 1.2), gancio=('boxe', 13.42, 'R', .55, .5, 1.15), sinistro=('pugni', 1.38, 'L', .45, .40, 1.25), destro=('pugni', 2.12, 'R', .45, .42, 1.25), montante=('pugni', 5.29, 'R', .45, .45, 1.2), calcio=('calcio', 2.12, 'PR', .60, .75, 1.15), calcio2=('calcio', 3.83, 'PL', .55, .75, 1.15), ascia=('ascia', 2.38, 'R', .85, .45, 1.1), mazza=('mazza', 2.04, 'R', .60, .6, 1.25), affondo=('affondi', 1.29, 'R', .55, .6, 1.2), lancio=('lancia', 1.72, 'R', .95, .45, 1.3), spinta=('spinge', .60, 'R', .45, .6, 1.3))
_mis = {}
def misura(b, m):
    """where the striking limb is at the contact, from the hips at the start of the move, in the frame of who strikes: right, up, ahead (metres)"""
    c, tc, S, pre, post, sp = MOSSE[m]; k = (id(b), m)
    if k not in _mis:
        q = clip(c); Q, P_ = q.at(np.array([(tc - pre) * 24, tc * 24])); P_ = P_ * b.leg; G, X = fk(Q, P_, b.off); R_ = qy(-yaw_of(Q[0, 0])); X = qr(np.asarray(R_)[None, None], X - X[0, 0] * [1, 0, 1]); j = {'R': 'handR', 'L': 'handL', 'PR': 'footR', 'PL': 'footL'}[S]; _mis[k] = X[1, I[j]]
    return _mis[k]
SUONO = dict(corpo='colpo_corpo', osso='colpo_osso', ferro='colpo_ferro', scudo='scudo_urta', legno='legno_spacca')
class Lotta:
    def __init__(s, R, forza=1., pol=1.): s.R, s.sc, s.k, s.pol = R, R.sc, forza, pol; s.n = 0; s.colpi = []; s.sc.draw(s.segni)
    def loc(s, b, v): y = np.radians(s.sc.roles[b].yaw); f = np.array([np.sin(y), 0, np.cos(y)]); return (float(v @ np.array([f[2], 0, -f[0]])), float(v[1]), float(v @ f)) # in the frame of a joint: left, up, ahead
    def dir(s, a, b): d = (s.sc.roles[b].pos - s.sc.roles[a].pos) * [1, 0, 1]; n = np.linalg.norm(d); return d / max(n, 1e-6), n
    def colpo(s, a, b, m='pugno', t=None, a_='testa', esito='incassa', forza=1., d=None, scatto=True, suono='corpo', fine='forte', passo=None, piega=None, yaw=None):
        """a strikes b with the move m. t: the moment of contact (None: as soon as possible). a_: testa petto fianco gamba. esito: incassa, schiva, para, arretra, cade, vola, prende, niente. Returns the moment of contact; time passes up to it"""
        sc, R = s.sc, s.R; A, B = sc.roles[a], sc.roles[b]; c, tc, S, pre, post, sp = MOSSE[m]; o = misura(A.b, m); u, n = s.dir(a, b); T = t if t is not None else sc.t + pre / sp + .05; t0 = T - pre / sp; yb = float(np.degrees(np.arctan2(u[0], u[2]))); piede = S[0] == 'P'; S_ = S[-1]
        J = dict(testa='head', petto='chest', fianco='mid', gamba='shinL')[a_]; hB = B.b.height; r = dict(testa=.10, petto=.15, fianco=.16, gamba=.06)[a_] * hB / 1.75; reach = o[2] + (0 if piede else .06); D = reach + r - .02 # so far from b's axis the striker must stand
        P0 = B.pos - u * D - np.array([u[2], 0, -u[0]]) * (o[0] * -1) * .6 if passo is None else np.asarray(passo, float); go = (P0 - A.pos) * [1, 0, 1]; L_ = float(np.linalg.norm(go))
        yA = yb if yaw is None else yaw
        if L_ > .12: # he gets there while he loads: one step, or a run
            dur = max(.18, L_ / 5.2); A.go((float(P0[0]), float(P0[2])), t=t0 - dur + .05, speed=L_ / dur, gait='corsa' if L_ > 1.6 else None, yaw=yA, end=None)
        A.pos = np.array([P0[0], A.pos[1], P0[2]]); A.do(c, f0=tc - pre, sp=sp, t=t0, fade=.12, yaw=yA, stop=tc + post); A.look(f'{b}:{J}', t=t0 - .1, head=.8); A.mood('sforzo', t=t0); sc.sfx('sforzo', t=t0 + .04, gain=.35 * forza) if forza > .8 else None
        if not piede: A.hands(*(('pugno', None) if S_ == 'L' else (None, 'pugno')) if m not in ('ascia', 'mazza', 'lancio', 'spinta') else (None, None), t=t0)
        tgt = {'incassa': 1, 'arretra': 1, 'cade': 1, 'vola': 1, 'para': 1}.get(esito, 0)
        if tgt and not piede and m not in ('ascia', 'mazza', 'lancio'): A.reach(S_, (f'{b}:{J}', s.loc(b, -u * r * .95)), t=T - .11, dur=.17, fade=.10, rel=False) # the last centimetres are never left to chance
        A.do(fine, t=T + post / sp - .10, fade=.32, yaw=yA); s.reazione(b, u, T, esito, a_, forza, d, piega)
        q = {'incassa': SUONO[suono], 'arretra': SUONO[suono], 'cade': SUONO[suono], 'vola': SUONO[suono], 'para': 'scudo_urta' if suono == 'corpo' else SUONO[suono]}.get(esito); sc.sfx('mazza_fende', t=T - .16, gain=.30 * forza); q and sc.sfx(q, t=T, gain=min(1.3, .7 * forza + .25))
        if tgt: s.colpi.append((T, a, b, J, S, forza, u)); sc.shots and s.scossa(T, .012 + .022 * forza)
        sc.t = max(sc.t, T); return T
    def scossa(s, T, k): # the camera feels it, whatever shot will be on at that moment
        s.sc.__dict__.setdefault('scosse', []).append((T, k * s.k))
    def reazione(s, b, u, T, esito, a_='testa', forza=1., d=None, piega=None):
        sc = s.sc; B = sc.roles[b]; f = np.array([np.sin(np.radians(B.yaw)), 0, np.cos(np.radians(B.yaw))]); l = np.array([f[2], 0, -f[0]]); av, la = float(u @ f), float(u @ l); k = forza
        if esito in ('incassa', 'arretra', 'para'):
            alto = {'testa': 1., 'petto': .75, 'fianco': -.5, 'gamba': .3}[a_]; B.lean(x=float(np.clip(13 * av * alto * k, -26, 26)) if esito != 'para' else 5 * k, z=float(np.clip(-11 * la * k, -20, 20)), t=T - .01, fade=.07); B.lean(0, t=T + .16, fade=.38); B.mood('dolore' if esito != 'para' else 'sforzo', t=T); B.blink(T - .02, .22)
            if esito == 'incassa' and a_ == 'testa': B.shake(k=8 * k, t=T, n=1, dt=.24)
            dd = d if d is not None else (.10 if esito == 'incassa' else .22 if esito == 'para' else .55) * k; q = B.pos + u * dd
            if dd > .06: B.go((float(q[0]), float(q[2])), t=T + .03, speed=max(1.2, dd / .34), back=av < .2, yaw=B.yaw, end='forte')
            esito == 'para' and B.arms('scudo', side='L', t=T - .28, fade=.16)
            sc.sfx('sforzo', t=T + .03, gain=.45 * k) if esito != 'para' and k > .7 else None
        elif esito == 'schiva': # he was already somewhere else
            S_ = 1 if (piega or (1 if s.n % 2 else -1)) > 0 else -1; s.n += 1; B.lean(x=-5, z=17 * S_, y=20 * S_, hips=-.0, drop=.13, t=T - .30, fade=.22); B.lean(0, t=T + .12, fade=.38); q = B.pos + np.array([u[2], 0, -u[0]]) * S_ * (d or .30); B.go((float(q[0]), float(q[2])), t=T - .32, speed=(d or .30) / .30, yaw=B.yaw, end='forte')
        elif esito == 'abbassa': B.lean(x=30, drop=.42, t=T - .26, fade=.20); B.lean(0, t=T + .20, fade=.40)
        elif esito in ('cade', 'vola'):
            dd = d if d is not None else (1.1 if esito == 'cade' else 3.4) * k; Q_ = B.pos + u * dd; y = float(sc.floor(Q_[0], Q_[2])) if sc.floor else 0.; T2 = .42 + .075 * dd; h = .12 + .11 * dd; dietro = av > -.2; pit = -78 if not (av > .3) else 78
            B.release(t=T); B.lean(0, t=T, fade=.05); B.fly((float(Q_[0]), y + .20, float(Q_[2])), T2, h=h, c='affanno', yaw=B.yaw, r1=(-74 if av < .3 else 70, 10 * np.sign(la + .01), 14 * la), t=T); B.do('a_terra', t=T + T2 - .04, fade=.14, yaw=B.yaw) if av < .3 else B.do('terra', t=T + T2 - .04, fade=.16, yaw=B.yaw); B.mood('dolore', t=T); s.colpi.append((T + T2, b, None, None, None, k, u)); sc.sfx('tonfo', t=T + T2, gain=.8 * k); s.scossa(T + T2, .02 * k); s.giu = T + T2
        elif esito == 'prende': pass
    def polvere(s, p, t, k=1.): s.colpi.append((t, None, None, tuple(p), None, k, None)); return s
    def segni(s, C): # the drawing of a blow: two frames of lines, grit, and dust where a body lands
        for i, (T, a, b, J, S, k, u) in enumerate(s.colpi):
            if not (T - .02 <= C.t < T + 1.7): continue
            if b and b in C.ev:
                p = C.ev[b]['X'][C.i][I[J]] if J else None
                if p is not None and C.t < T + .55:
                    if C.t < T + .13: FX.speed(C, int(26 + 20 * k), i * 7 + int(C.t * 12), k=.8 * k, c=tuple(np.clip(_ndc(C, p), .2, .8)))
                    FX.grit(C, T, tuple(p - (u if u is not None else 0) * .08), int(10 + 12 * k), 3.2 + 2 * k, .5, seed=i)
            elif b is None:
                p = np.asarray(J, float) if isinstance(J, tuple) else C.ev[a]['X'][C.i][I['hips']] if a in C.ev else None
                if p is not None: p = np.array([p[0], (C.sc.floor(p[0], p[2]) if C.sc.floor else 0.) + .05, p[2]]); FX.dust(C, T, tuple(p), .9 * k * s.pol, 11, 1.5, 1.6, seed=i); FX.grit(C, T, tuple(p), 20, 4., seed=i)
    def rialza(s, a, t=None, fine='forte', yaw=None):
        """up again, from the back"""
        A = s.sc.roles[a]; t = s.sc.t if t is None else t; A.do('rialza2', t=t, fade=.35, sp=1.5, yaw=A.yaw if yaw is None else yaw); A.then(fine); return t + A._len if hasattr(A, '_len') else t + 2.6
def _ndc(C, p):
    u, v, z = C.pg.project(np.asarray(p, float)); return (float(u) / C.pg.W, float(v) / C.pg.H)
