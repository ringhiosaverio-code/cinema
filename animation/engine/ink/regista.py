"""The assistant director (episode 2): people, words, walks and looks in few words; the cutter in auto.py does the rest.
R = Regia(102, Lu.Sala(), 'navata', letto='mare .35'); d, r = R.cast('doom 0 3 0; reed -9 4 60 +libro'); R('1-8 9/cu:ira+.4'); R.largo(2); R.fine()"""
import re
from .film import *; from .auto import Parla; from .props import *; from . import fx as FX, luoghi as Lu
from .core import normals, f4, i4
from .camera import yv
V = V3
def st_01(x, a=0., b=1.): x = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
# how somebody stands, walks and speaks when nobody says otherwise: do, gait, talk clips and their weight, arms at rest, camera pitch, mood
_T = lambda *c, w=.2: (c, w)
CHI = dict(doom=('fermo', 'solenne', _T('parla3', w=.14), None, -5, 'serio'), reed=('fermo', 'cammina', _T('parla3', 'parla2', w=.18), None, 0, 'calmo'), sue=('fermo', 'fiero', _T('parla2', w=.18), None, 0, 'vuoto'), emerald=('fermo', 'solenne', _T('parla2', w=.18), 'sciolte', 2, 'calmo'), ben=('forte', 'lento', _T('parla3', w=.15), None, -6, 'vuoto'), johnny=('fermo', 'svelto', _T('parla2', 'parla5', w=.35), None, 0, 'sorriso'),
  steve=('fermo', 'cammina', _T('parla3', w=.14), None, 0, 'serio'), tony=('fermo', 'cammina', _T('parla2', 'parla5', w=.38), None, 0, 'mezzo'), mbaku=('forte', 'fiero', _T('parla5', 'parla1', w=.40), None, -4, 'calmo'), zemo=('fermo', 'cammina', _T('parla3', 'parla4', w=.2), None, 0, 'serio'), carl=('fermo', 'bimbo', _T('parla4', w=.25), None, 6, 'calmo'), kristoff=('fermo', 'bimbo', _T('parla4', w=.18), None, 6, 'calmo'), franklin=('fermo', 'bimbo', _T('parla4', 'parla2', w=.3), None, 6, 'sorriso'), bimbo=('fermo', 'bimbo', _T('parla5', 'parla4', w=.4), None, 6, 'sorriso'),
  magneto=('fermo', 'lento', _T('parla3', w=.16), None, -2, 'stanco'), ross=('forte', 'marcia', _T('parla5', 'lite', w=.35), None, -4, 'duro'), fisk=('forte', 'lento', _T('parla3', 'parla4', w=.22), None, -5, 'mezzo'), shuri=('fermo', 'signora', _T('parla2', 'parla4', w=.28), None, 0, 'mezzo'), namor=('forte', 'fiero', _T('parla3', w=.18), 'conserte', -3, 'duro'), strange=('fermo', 'fiero', _T('parla4', 'parla3', w=.25), None, 0, 'serio'), rogue=('fianchi', 'signora', _T('parla2', 'parla4', w=.25), None, 0, 'stanco'), sam=('fermo', 'cammina', _T('parla2', 'parla4', w=.32), None, 0, 'calmo'), torres=('fermo', 'svelto', _T('parla5', 'parla2', w=.35), None, 0, 'calmo'), logan=('curvo', 'lento', _T('parla3', w=.14), None, -3, 'duro'),
  zora=('fermo', 'signora', _T('parla2', 'parla4', w=.35), None, 0, 'calmo'), danil=('fermo', 'cammina', _T('parla3', w=.25), None, 0, 'calmo'), vecchio=('fermo', 'vecchio', _T('parla4', 'parla2', w=.3), None, 0, 'calmo'), osk=('fermo', 'lento', _T('parla3', w=.12), None, 0, 'serio'), donna=('giunte', 'signora', _T('triste', w=.2), None, 0, 'paura'))
class Regia:
    def __init__(s, n, st, room=None, letto=None, musica=None, dentro=.6, side=1, far=4.4, sizes=None, kk=None, tone=None, nero=0.):
        s.n = n; s.st = st; s.sc = sc = Scene(str(n), st); s.M = sc.marks; s.k = 0; s.V = V3
        if dentro: sc.fade(0, 1, dentro, t=nero)
        room and sc.room(room, 0); [sc.bed(a.split()[0], 0, None, float(a.split()[1])) for a in ([letto] if isinstance(letto, str) else letto or [])]; musica and sc.score(musica, 0, marks=sc.marks)
        s.p = Parla(sc, side=side, far=far, kk=dict(kk or {}), tone=tone, **({} if sizes is None else dict(sizes=sizes)))
    def cast(s, spec, t=None):
        """'name[.state] x z yaw [clip] [+arms] [:mood] [~gait] [@y] [-]; ...'  (- : not there yet)"""
        o = []
        for q in spec.split(';'):
            w = q.split()
            if not w: continue
            n = w[0].split('.')[0]; n = next((x[1:] for x in w[4:] if x[0] == '=' and x[1:] in CHI), n); d = CHI.get(n, ('fermo', 'cammina', _T('parla2', 'parla4'), None, 0, 'calmo')); do = d[0]; arms = d[3]; mood = d[5]; g = d[1]; y = 0.; off = False; al = None
            for x in w[4:]:
                if x[0] == '+': arms = x[1:]
                elif x[0] == ':': mood = x[1:]
                elif x[0] == '~': g = x[1:]
                elif x[0] == '@': y = float(x[1:])
                elif x[0] == '=': al = x[1:]
                elif x == '-': off = True
                else: do = x
            r = s.sc.role(w[0], at=(float(w[1]), float(w[2])), yaw=float(w[3]), do=do, gait=g, talk=d[2], y=y, alias=al, twos=n not in ('doom', 'ben')); arms and arms != 'no' and r.arms(arms, t=-1); r.mood(mood, .7, t=-1); off and r.leave(-1); s.p.cast.append(r.name); s.p.kk.setdefault(r.name, dict(pitch=d[4])); o.append(r); s.__dict__.setdefault('chi', {})[r.name] = r
        return o if len(o) > 1 else o[0]
    def __call__(s, txt, **k):
        """'1-8 9/cu:ira+.4 10~': numbers of this scene, ranges welcome"""
        l = None
        for tok in txt.split():
            m = re.match(r'(\d+)-(\d+)(.*)', tok)
            for q in ([f'{i}{m.group(3)}' for i in range(int(m.group(1)), int(m.group(2)) + 1)] if m else [tok]): l = s.p(f'{s.n}.{q}', **k)
        return l
    @property
    def t(s): return s.sc.t
    def wait(s, d): s.sc.wait(d); return s
    def qui(s, nomi=None, t=None): # who is there now
        t = s.sc.t if t is None else t; return [r for n, r in s.sc.roles.items() if (nomi is None or n in nomi) and r.on(t)]
    def largo(s, dur, az=0., alt=12., nomi=None, stretto=1., az2=None, fov=46, dy=0., t=None, lato=0., vic=1., **k):
        """everybody in the picture, seen from az (0: from +z) and alt degrees up; az2: where the camera drifts to"""
        P_ = np.array([r.pos + [0, r.b.height * .55, 0] for r in s.qui(nomi.split() if isinstance(nomi, str) else nomi)]); c = (P_.max(0) + P_.min(0)) / 2; R_ = max(1.1, np.linalg.norm((P_ - c) * [1, .3, 1], axis=1).max() + .55) * stretto; D = R_ / np.tan(np.radians(fov) / 2) * 1.04 + .3 * R_
        def eye(a, D): e = np.radians([a, alt]); return c + D * np.array([np.sin(e[0]) * np.cos(e[1]), np.sin(e[1]), np.cos(e[0]) * np.cos(e[1])]) + [0, .35, 0]
        r_ = np.array([np.cos(np.radians(az)), 0, -np.sin(np.radians(az))]) * lato; at = c + [0, dy + .12, 0] + r_
        s.sc.cut('free', t=t, eye=tuple(eye(az, D) + r_), at=tuple(at), eye2=tuple(eye(az + 5 if az2 is None else az2, D * .94 * vic) + r_), fov=fov, **k); t is None and s.sc.wait(dur); return s
    def ins(s, who, dur, size=.45, yaw=30, pitch=14, push=.05, **k): s.sc.cut('ins', who, size=size, yaw=yaw, pitch=pitch, push=push, **k); s.sc.wait(dur); return s
    def dice(s, k, *tg, dopo=.08, gest=0, look=True, **o):
        """line k of this scene, and who is seen while it runs: (share of the line, who, az[, kind[, options]]) or (share, 'free', options)"""
        a = s.sc.say(f'{s.n}.{k}', gest=gest, look=look, **o); D = a['t1'] - a['t0']
        for q in tg:
            t = a['t0'] + q[0] * D - (.06 if q[0] < .02 else 0)
            if q[1] == 'free': s.sc.cut('free', t=t, **q[2]); continue
            kind = q[3] if len(q) > 3 else 'cu'; x = dict(q[4]) if len(q) > 4 else {}; f = getattr(s, 'fov_', {}).get(kind); f and x.setdefault('fov', f); s.sc.cut(kind, q[1], t=t, az=q[2], **x)
        s.sc.t = a['t1'] + dopo; return a
    def su(s, chi, dur, kind='cu', mood=None, a=None, **k): s.p.re(chi, a, kind, dur, mood, **k); return s # a face, and nobody speaks
    def va(s, chi, *pts, yaw=None, cam=None, dur=None, fine='fermo', **k):
        """somebody walks. cam: a kind of shot that goes with them (then time passes), None: it just happens. Returns the seconds"""
        r = s.sc.roles[chi]; T = r.go(*pts, yaw=yaw, end=fine, **{q: v for q, v in k.items() if q in ('t', 'speed', 'gait', 'back')})
        if cam: s.sc.cut(cam, chi, None, **{**dict(track='follow'), **{q: v for q, v in k.items() if q not in ('t', 'speed', 'gait', 'back')}}); s.sc.wait(dur or T)
        return T
    def guarda(s, chi, dove, t=None, head=.75):
        for n in chi.split(): s.sc.roles[n].look(dove, t=(s.sc.t if t is None else t) + .07 * s.k % .3, head=head); s.k += 1
        return s
    def scrive(s, chi, W, n, su, t=None, dur=2., S='R', out=.02, fade=.25):
        """a hand that writes: W(tt) -> where the tip is (n x 3), n: into the surface, su: which way is up on it. The tool: Cosa.penna(chi, S, t, out)"""
        r = s.sc.roles[chi]; k = r.b.height / 1.867; q = 1 if S == 'R' else -1; n, su = nz(V3(*n)), nz(V3(*su)); ds = np.cross(n, su) * q; f = nz(su * .62 + n * .52 - ds * .30); p = n * .80 - su * .45 - ds * .15; p = nz(p - f * (p @ f)); z = np.cross(f, p) * q; o = ((.095 + .30 * out) * f + (.068 + .93 * out) * p + (.050 - .10 * out) * z) * k
        r.hands(*((None, 'penna') if S == 'R' else ('penna', None)), t=t); r.reach(S, lambda tt: np.asarray(W(np.atleast_1d(tt)), float) - o, t=t, dur=dur, fade=fade, point=tuple(f), palm=tuple(p)); return s
    def tiene(s, chi, t=None, dur=60, p=(0, -.14, .25), w=.054, fade=.35, alza=.15, mano='coppa'):
        """both hands around a thing half as wide as w, at p from the chest (left, up, ahead). The thing: Cosa.due(chi, t, off=(0, -half its height, 0))"""
        r = s.sc.roles[chi]; k = r.b.height / 1.867; r.hands(mano, mano, t=t)
        for S, q in (('L', 1), ('R', -1)): r.reach(S, (f'{r.name}:chest', (q * (w + .024 * k) + p[0], p[1] - .02 * k, p[2] - .085 * k)), t=t, dur=dur, fade=fade, rel=True, point=(-q * .12, alza, 1), palm=(-q, 0, 0))
        return s
    def fine(s, dur=.6, nero=.5, col=(0, 0, 0)): s.sc.wait(dur); nero and s.sc.fade(1, 0, nero, t=s.sc.t - nero, col=col); return s.sc
def sedile(b): # how high the seat is for this body, sitting with the feet on the floor
    q, p = clip('seduto').at([0]); return float(p[0, 1]) * b.leg - .098 * b.height / 1.75
def BRA(S, giu, fuori): m = np.eye(4); m[:3, :3] = np.array([[-1., 0, 0], [0, 0, 1], [0, 1, 0]]); m[:3, 3] = (giu if S == 'R' else -giu, fuori, 0); return m
def graffio(): return rope([(.02, .20, .056), (.07, .235, .049), (.125, .30, .026)], .0022, 5) # the scratch on the round shield: always the same one
class Cosa:
    """a thing that somebody holds, and then leaves somewhere: c = Cosa(R, mesh, mats, at=(x, y, z)); c.mano('doom', 'R', t); c.qui((x, y, z), yaw, t)"""
    def __init__(s, R, m, mt, at=None, yaw=0., s_=1., a=None, b=None):
        s.R, s.m, s.mt, s.k = R, m, mt if isinstance(mt, list) else [mt], s_; s.K = [(-1e9, 'p', X4(at, yaw, s=s_) if at is not None else None)]; R.sc.draw(s.disegna, a, b)
    def _t(s, t): return s.R.sc.t if t is None else t
    def mano(s, chi, S='R', t=None, off=(0, 0, 0), r=None, yaw=0.): s.K.append((s._t(t), 'h', chi, S, X4(off, yaw, r, s.k))); s.K.sort(key=lambda x: x[0]); return s
    def due(s, chi, t=None, off=(0, .05, .02), yaw=0.): s.K.append((s._t(t), 'b', chi, None, X4(off, yaw, s=s.k))); s.K.sort(key=lambda x: x[0]); return s
    def penna(s, chi, S='R', t=None, out=.02): # a thin thing, its tip at the origin and the rest along y, in the pinch of thumb and index
        q = 1 if S == 'R' else -1; k = s.R.sc.roles[chi].b.height / 1.867; up = nz(V3(.30 * q, .93, .10)); z = nz(np.cross([1, 0, 0], up)); m = np.eye(4); m[:3, :3] = np.stack([np.cross(up, z), up, z], 1) * s.k; m[:3, 3] = (V3(-.007 * q, -.032, .027) - up * out) * k; s.K.append((s._t(t), 'h', chi, S, m)); s.K.sort(key=lambda x: x[0]); return s
    def braccio(s, chi, S='L', t=None, giu=.10, fuori=.055, r=None): # strapped to the forearm: its front (z) looks out from the back of the arm, its top is on the side of the thumb
        k = s.R.sc.roles[chi].b.height / 1.867; m = np.eye(4); m[:3, :3] = np.array([[-1., 0, 0], [0, 0, 1], [0, 1, 0]]); m[:3, 3] = ((giu if S == 'R' else -giu) * k, fuori * k, 0); s.K.append((s._t(t), 'h', chi, S, m @ X4((0, 0, 0), 0, r, s.k))); s.K.sort(key=lambda x: x[0]); return s
    def palmo(s, chi, S='R', t=None, off=(0, 0, 0), yaw=0.): # standing on an open palm that looks up
        s.K.append((s._t(t), 'h', chi, S, X4((off[0], .016 - off[1], off[2]), 0, RX(180)) @ X4((0, 0, 0), yaw, s=s.k))); s.K.sort(key=lambda x: x[0]); return s
    def qui(s, at, yaw=0., t=None, r=None): s.K.append((s._t(t), 'p', None if at is None else X4(at, yaw, r, s.k))); s.K.sort(key=lambda x: x[0]); return s
    def vola(s, at, dur, t=None, h=.5, yaw=0., r=None, giri=(0, 0, 0), bra=False):
        """thrown: from wherever it is now to a place (or a hand: at='sam:R'), h metres of arc, giri: turns about x y z on the way"""
        s.K.append((s._t(t), 'v', at if isinstance(at, str) else X4(at, yaw, r, s.k), dur, h, giri, bra)); s.K.sort(key=lambda x: x[0]); return s
    def dove(s, C, t, _k=None): # its matrix now
        K = [q for q in s.K if q[0] <= t + 1e-6] if _k is None else s.K[:_k]; k = K[-1]
        if k[1] == 'p': return k[2]
        if k[1] == 'v':
            A = s.dove(C, t, len(K) - 1); u = float(np.clip((t - k[0]) / k[3], 0, 1)); B = k[2]
            if isinstance(B, str): n, S = B.split(':'); B = (C.hand(n, S) @ (BRA(S, 0., .06) if k[6] else np.eye(4))) if C.on(n) else A
            key = (id(k), 'da'); s.__dict__.setdefault('_da', {}); A = s._da.setdefault(key, A) if A is not None else s._da.get(key, B); M_ = np.array(B, float).copy(); M_[:3, 3] = A[:3, 3] + (B[:3, 3] - A[:3, 3]) * u + [0, 4 * k[4] * u * (1 - u), 0]
            if u < 1: w = u * u * (3 - 2 * u); Rr = lambda a, m: X4((0, 0, 0), 0, m(360 * a * u)); Q = (A[:3, :3] * (1 - w) + B[:3, :3] * w) if not any(k[5]) else A[:3, :3]; q, _ = np.linalg.qr(Q); q = q * np.sign((q * Q).sum(0)); M_[:3, :3] = q * s.k @ (Rr(k[5][0], RX) @ Rr(k[5][1], RY) @ Rr(k[5][2], RZ))[:3, :3]
            return M_
        if not C.on(k[2]): return None
        return (C.hand(k[2], k[3]) if k[1] == 'h' else between(C, k[2])[0]) @ k[4]
    def disegna(s, C):
        k = ([q for q in s.K if q[0] <= C.t + 1e-6] or [(0, 'p')])[-1]
        if k[1] in 'hb' and k[2] in C.x.get('hide', ()): return # what a hidden hand holds is hidden too
        X = s.dove(C, C.t)
        if X is not None: s.m(C, X) if callable(s.m) else C.pg.draw(s.m, s.mt, xf=X)

class Orme:
    """the steps somebody has already made: under the feet of who, and before they get there"""
    def __init__(s, R, chi, mt, k=1.25, sopra=.004): s.chi, s.mt, s.k, s.h, s.R, s._ = chi, mt, k, sopra, R, {}; s.m = join([move(turned([(0, .003), (.040, .002), (.046, 0)], (0, 0, 0), 12), (0, 0, .055), s=(1.05, 1, 1.35)), move(turned([(0, .003), (.030, .002), (.036, 0)], (0, 0, 0), 10), (0, 0, -.075), s=(1., 1, 1.1))]); R.sc.draw(s.disegna)
    def disegna(s, C):
        if s.chi not in C.ev: return
        k = (C.x['n'], C.x['f0'])
        if k not in s._:
            X = C.ev[s.chi]['X']; P_ = []
            for a, b in (('toeL', 'footL'), ('toeR', 'footR')):
                q = X[:, I[a]]; v = np.linalg.norm(np.gradient(q[:, [0, 2]], axis=0), axis=1) * 24; ok = v < .28; i = 0
                while i < len(ok):
                    j = i
                    while j < len(ok) and ok[j]: j += 1
                    if j - i > 3: m = (i + j) // 2; d = nz((X[m, I[a]] - X[m, I[b]]) * [1, 0, 1]); p = (X[m, I[a]] + X[m, I[b]]) / 2; P_.append(X4((p[0], float(s.R.sc.floor(p[0], p[2])) + s.h, p[2]), float(np.degrees(np.arctan2(d[0], d[2]))), s=s.k))
                    i = max(j, i + 1)
            s._[k] = P_
        for Y in s._[k]: C.pg.draw(s.m, s.mt, xf=Y)

def stella(r, k=.40): return [(np.sin(a) * (r if i % 2 == 0 else r * k), np.cos(a) * (r if i % 2 == 0 else r * k)) for i, a in enumerate(np.arange(10) * np.pi / 5)]
def scudo(R_=.36, col=('#a5333b', '#d8dce1', '#a5333b', '#355a92'), star='#e4e7ea', dome=.075):
    """the round shield as a thing by itself: axis z, the painted side towards +z"""
    z = lambda r: dome * (1 - (r / R_) ** 2); rr = [R_, R_ * .80, R_ * .60, R_ * .40, 0.]; m = [turned([(q, z(q)) for q in np.linspace(rr[i], rr[i + 1], 5)], (0, 0, 0), 48, g=i, rot=RX(90)) for i in range(4)] + [turned([(q, z(q) - .008) for q in np.linspace(0, R_, 7)], (0, 0, 0), 48, g=4, rot=RX(90)), turned([(R_, 0), (R_ + .005, -.004), (R_, -.009)], (0, 0, 0), 48, g=4, rot=RX(90)), extrude(stella(R_ * .385), .004, (0, 0, dome + .001), g=5), rope([(-.10, .02, .02), (-.10, .0, -.05), (-.10, -.10, .02)], .008, 6, g=6), rope([(.06, .10, .03), (.06, .0, -.045), (.06, -.10, .03)], .010, 6, g=6)]
    return join(m), [mat('flat', c, _c.mix(c, '#101020', .45), gloss=.55, gpow=22, rim=1.0, line=.8) for c in col] + [mat('metal', '#7d8590', '#e6ecf0', '#aab2bc', '#33383f', p=(.3, .8, .3, 0, 0)), mat('flat', star, gloss=.4, line=.6), mat('flat', '#3a2a22', rim=0)]
from . import core as _c
if not hasattr(_c, 'mix'):
    def _mix(a, b, k): h = lambda q: np.array([int(q[i:i + 2], 16) for i in (1, 3, 5)]); v = h(a) * (1 - k) + h(b) * k; return '#%02x%02x%02x' % tuple(int(x) for x in v)
    _c.mix = _mix
def guanto(S='R'):
    """Doom's steel hand without the man: drawn with bone(e, i, 'wrist.R') it is worn, moved along its own x it comes off"""
    from .cast import cast; from .wear import shell, zone
    c = shell(cast('doom'), zone(arms=9, arm0=1.86, hands=True), .0045, 1, joints=0, cover=False).mesh; q = -1 if S == 'R' else 1; ok = c.P[:, 0] * q > 0; mp = np.cumsum(ok) - 1; T = c.T[ok[c.T].all(1)]; return Mesh(c.P[ok], mp[T], c.N[ok], c.R[ok], c.A[ok])
