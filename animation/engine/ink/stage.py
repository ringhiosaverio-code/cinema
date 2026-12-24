"""The stage: people who act, speak and look; a camera that cuts between them. One scene, one timeline."""
import numpy as np, json, os
from scipy.signal import lfilter
from .core import *; from .rig import *; from .moves import *; from .cast import cast; from .face import MOOD, VIS, blend, LR; from .body import BN, D, NB; from .cloth import layers; from .hair import nz
FPS = 24; HERE = os.path.dirname(os.path.abspath(__file__)); CORE = os.path.normpath(os.path.join(HERE, '..', '..'))
def st(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def ramp(t, a, d): return st((t - a) / max(1e-6, d)) if d > 0 else (np.asarray(t) >= a).astype(float)
def V3(*a): return np.array(a, float)

# ---------------------------------------------------------------- hands
def _fingers():
    from .face import _nb as b
    r = {}
    for S, sx in (('L', 1), ('R', -1)):
        h = lambda n: b.h[BN[f'{n}.{S}']]; k = nz(h('finger3-1') - h('wrist')); ac = nz(h('finger2-1') - h('finger5-1')); pn = nz(np.cross(k, ac)); pn = pn if pn[1] < 0 else -pn; pc = (h('finger3-1') + h('wrist')) / 2 + pn * .03
        for f in range(1, 6):
            for i in range(1, 4):
                n = BN[f'finger{f}-{i}.{S}']; d = nz(b.t[n] - b.h[n]); ax = np.cross(d, pn if f > 1 else nz(pc - b.h[n])); r[S, f, i] = (n, nz(ax), nz(pn if f > 1 else np.cross(d, ac)))
    return r
# curl of thumb, index, middle, ring, little (degrees at the knuckles) and spread
HAND = dict(molle=((8, 14, 18, 20, 22), 0), aperta=((0, 2, 0, 2, 4), 7), tesa=((0, 0, 0, 0, 0), 0), pugno=((38, 78, 80, 80, 78), -2), presa=((30, 58, 60, 60, 58), 0), punta=((34, 2, 74, 78, 78), 0), pizzico=((26, 42, 40, 30, 24), 0), penna=((26, 40, 46, 58, 62), 0), coppa=((16, 26, 28, 30, 30), -2), artiglio=((14, 38, 38, 38, 38), 8), due=((36, 2, 2, 76, 78), 6), palmo=((4, 6, 5, 6, 8), 3))
_FB = None
def fingers(L='molle', R='molle'):
    """names, or (name, name, mix array) for a change in time -> {bone: rotation}"""
    global _FB
    if _FB is None: _FB = _fingers()
    o = {}
    for S, v in (('L', L), ('R', R)):
        def one(n):
            c, sp = HAND[n]; r = {}
            for f in range(1, 6):
                for i in range(1, 4): b, ax, pn = _FB[S, f, i]; a = c[f - 1] * (1. if f > 1 else (.55, .8, 1.)[i - 1]) * (.92 if i == 1 else 1.05 if i == 2 else .8); r[b] = (ax, a, pn, (sp * (3 - f) * .5 * (1 if S == 'L' else -1) if i == 1 and f > 1 else 0))
            return r
        A = one(v[0] if isinstance(v, tuple) else v); B = one(v[1]) if isinstance(v, tuple) else A; m = np.asarray(v[2], float) if isinstance(v, tuple) else 0.
        for b in A: ax, a, pn, sp = A[b]; a2, sp2 = B[b][1], B[b][3]; q = qa(ax, a + (a2 - a) * m); o[b] = qm(q, qa(pn, sp + (sp2 - sp) * m)) if sp or sp2 else q
    return o

# ---------------------------------------------------------------- arms set by hand: wrist places in statures from the middle of the shoulders
def arm(b, S, wrist, point, palm, pole=(.55, -.8, -.25), shrug=0):
    """wrist: (out, up, forward) from the middle of the shoulders, in statures; point: where the fingers go; palm: where the palm looks. x is outwards"""
    x = 1 if S == 'L' else -1; k = b.height; m = lambda v: np.asarray(v, float) * [x, 1, 1]; off = b.off; q = np.tile(ID, (NJ, 1)); q[I['clav' + S]] = qe(0, 0, x * shrug); G, X = fk(q, np.zeros(3), off); mid = (X[I['armL']] + X[I['armR']]) / 2 if not shrug else (X[I['armL']] + X[I['armR']]) / 2; tgt = mid + m(wrist) * k
    G, X = ik2(G, X, off, (f'arm{S}', f'fore{S}', f'hand{S}'), tgt, m(pole)); f = nz(m(point)); pl = m(palm); pl = nz(pl - f * (f @ pl)); A = np.stack([[x, 0, 0], [0, -1, 0], np.cross([x, 0, 0], [0, -1, 0])], 1); B = np.stack([f, pl, np.cross(f, pl)], 1); G[I['hand' + S]] = matq(B @ A.T); L_ = tolocal(G); return {I[n + S]: L_[I[n + S]] for n in ('clav', 'arm', 'fore', 'hand')}
FW, UP_, DN, IN, OUT, BK = (0, 0, 1), (0, 1, 0), (0, -1, 0), (-1, 0, 0), (1, 0, 0), (0, 0, -1)
ARMSET = dict( # L and R: wrist, fingers, palm, elbow
    giu=dict(L=((.135, -.335, .015), (.04, -1, .12), IN), R=((.135, -.335, .015), (.04, -1, .12), IN)), sciolte=dict(L=((.150, -.315, .045), (0, -1, .35), IN), R=((.150, -.315, .045), (0, -1, .35), IN)),
    aperte=dict(L=((.215, -.285, .035), (.35, -1, .2), (-.6, 0, .4)), R=((.215, -.285, .035), (.35, -1, .2), (-.6, 0, .4))), conserte=dict(L=((-.030, -.120, .135), (-1, .15, -.1), (0, -.2, -1), (.6, -.7, .2)), R=((-.045, -.150, .150), (-1, .1, -.2), (0, -.2, -1), (.6, -.7, .2))),
    dietro=dict(L=((.030, -.270, -.095), (-.9, -.3, -.1), (0, 0, -1), (.8, -.2, -.6)), R=((.020, -.285, -.105), (-.9, -.3, -.1), (0, 0, -1), (.8, -.2, -.6))), giunte=dict(L=((.030, -.235, .125), (-.8, -.45, .3), (0, .2, -1), (.8, -.4, 0)), R=((.045, -.225, .135), (-.8, -.45, .3), (0, .2, -1), (.8, -.4, 0))),
    libro=dict(L=((.085, -.150, .165), (-.5, .05, .9), (-.1, 1, -.3)), R=((.055, -.100, .185), (-.7, -.35, .6), (-.2, -.9, -.2))), fianchi=dict(L=((.115, -.235, .030), (-.5, -.5, .8), (-.6, 0, -.6), (1, 0, -.35)), R=((.115, -.235, .030), (-.5, -.5, .8), (-.6, 0, -.6), (1, 0, -.35))),
    petto=dict(R=((-.015, -.095, .105), (-.9, .25, .1), (0, 0, -1), (.7, -.7, .1))), stomaco=dict(R=((.010, -.205, .110), (-1, 0, .1), (0, 0, -1), (.8, -.5, 0))), costole=dict(L=((.050, -.195, .100), (-.9, -.1, .2), (-.2, 0, -1), (.8, -.5, -.1))),
    mento=dict(R=((.012, -.010, .125), (-.35, 1, -.15), (-.2, 0, -1), (.4, -.9, .3))), occhi=dict(R=((.075, .125, .110), (-1, .25, -.1), (0, -.2, -1), (.7, -.4, .3))), indica=dict(R=((.095, -.035, .285), FW, (-.4, -1, 0), (.7, -.6, 0))), alt=dict(R=((.095, .015, .215), (0, 1, .15), (0, 0, 1), (.6, -.8, 0))), offre=dict(R=((.060, -.105, .230), (0, .05, 1), (-.1, 1, .1), (.5, -.9, 0))),
    offre2=dict(L=((.110, -.105, .200), (.15, .05, 1), (-.2, 1, .1), (.5, -.9, 0)), R=((.110, -.105, .200), (.15, .05, 1), (-.2, 1, .1), (.5, -.9, 0))), spalanca=dict(L=((.330, -.045, .080), (1, .1, .3), (0, .6, .8), (.3, -1, -.2)), R=((.330, -.045, .080), (1, .1, .3), (0, .6, .8), (.3, -1, -.2))),
    trono=dict(L=((.160, -.215, .150), (0, -.15, 1), DN), R=((.160, -.215, .150), (0, -.15, 1), DN)), ginocchia=dict(L=((.090, -.285, .215), (-.3, -.5, .8), DN), R=((.090, -.285, .215), (-.3, -.5, .8), DN)), alza=dict(R=((.120, .240, .030), (0, 1, .1), (0, 0, 1), (.8, -.3, .3))), alza2=dict(L=((.120, .235, .030), (0, 1, .1), (0, 0, 1), (.8, -.3, .3)), R=((.120, .240, .030), (0, 1, .1), (0, 0, 1), (.8, -.3, .3))),
    vassoio=dict(L=((.125, -.215, .165), (-.15, .05, 1), (-.1, 1, 0), (.8, -.7, -.3)), R=((.125, -.215, .165), (-.15, .05, 1), (-.1, 1, 0), (.8, -.7, -.3))),
    spallucce=dict(L=((.175, -.200, .110), (.55, .10, .8), (-.1, 1, 0), (.6, -.8, -.4), 14), R=((.175, -.200, .110), (.55, .10, .8), (-.1, 1, 0), (.6, -.8, -.4), 14)),
    scudo=dict(L=((.020, -.045, .200), (-.9, .1, .1), (0, 0, -1), (.9, -.3, .3))), secchio=dict(L=((.060, -.235, .165), (-.2, -.2, 1), (-.7, .6, 0)), R=((.060, -.235, .165), (-.2, -.2, 1), (-.7, .6, 0))), bastone=dict(R=((.130, -.180, .120), (-.1, -.25, 1), IN, (.6, -.7, -.4))), asta=dict(R=((.130, -.060, .150), (-.3, 0, 1), IN, (.8, -.5, -.2))), pugni=dict(L=((.055, -.035, .185), (-.1, .7, .6), IN, (.7, -.8, .1)), R=((.075, -.045, .140), (-.1, .7, .5), IN, (.7, -.8, .1))),
    collo=dict(R=((.020, .015, .060), (-.5, .6, -.7), (-.5, 0, -.8), (.7, -.4, .5))), catena=dict(L=((.110, -.330, .080), (0, -1, .2), IN), R=((.060, -.330, .090), (0, -1, .2), IN)), spalla=dict(R=((.115, -.050, .150), (-1, .12, 0), (0, -.77, -.62), (.7, -.8, .1))))
_arm = {}
def armpose(b, name, flip=False):
    k = (id(b), name, flip)
    if k not in _arm:
        r = {}
        for S, v in ARMSET[name].items(): S2 = {'L': 'R', 'R': 'L'}[S] if flip else S; r.update(arm(b, S2, *v))
        _arm[k] = r
    return _arm[k]

# ---------------------------------------------------------------- a person on stage
class Role:
    def __init__(s, sc, name, at=(0, 0), yaw=0, do='fermo', gait='cammina', talk=(('parla2', 'parla1', 'parla4'), .45), twos=True, alias=None, seed=0, phase=0., y=0.):
        s.sc, s.name, s.look_ = sc, alias or name.split('.')[0], name; s.costume = [(-1e9, name)]; s.base = []; s.over = []; s.gaze = []; s.moods = []; s.hand = []; s.reach_ = []; s.stagew = []; s.leans = []; s.twos = twos; s.gait = gait; s.talk = talk; s.rng = np.random.default_rng(abs(hash_(s.name)) % 9999 + seed); s.pos = V3(at[0], y, at[1]); s.yaw = yaw; s.visc = []; s.winds = []; s.fx = []; s.lift = []; s._plan = None; s.blinks = []; s.eyemat = None; s.heads = []; s.skins = []; s.breath = 1.
        s.base.append(dict(t=-1e9, k='do', c=do, f0=phase * FPS + s.rng.uniform(0, 40) * (phase == 0), sp=1., loop='pp', fade=0, pos=s.pos.copy(), yaw=yaw)); s.on_ = [(-1e9, True)]; sc.roles[s.name] = s
    @property
    def b(s): return cast(s.costume[0][1]).b
    def _t(s, t): return s.sc.t if t is None else t
    def dress(s, name, t=None): s.costume.append((s._t(t), name)); return s
    def enter(s, t=None): s.on_.append((s._t(t), True)); return s
    def leave(s, t=None): s.on_.append((s._t(t), False)); return s
    def at(s, x, z, yaw=None, t=None, y=None, do=None): # jump there (between shots)
        s.pos = V3(x, s.pos[1] if y is None else y, z); s.yaw = s.yaw if yaw is None else yaw; l = s.base[-1]; s.base.append(dict(t=s._t(t), k='do', c=do or (l['c'] if l['k'] == 'do' else 'fermo'), f0=l.get('f0', 0), sp=1., loop='pp', fade=0, pos=s.pos.copy(), yaw=s.yaw)); return s
    def do(s, c, f0=None, sp=1., loop=None, fade=.35, yaw=None, t=None, hold=True, amp=1., stop=None):
        """a move, where we stand. loop: 'pp' to and fro, 'no' once, 'si' round. f0 in seconds"""
        q = clip(c); loop = loop or ('pp' if c.rstrip('~') in IDLE else 'no'); s.yaw = s.yaw if yaw is None else yaw; f0 = (s.rng.uniform(0, q.n * .6) if loop == 'pp' else 0) if f0 is None else f0 * FPS; s.base.append(dict(t=s._t(t), k='do', c=c, f0=f0, sp=sp, loop=loop, fade=fade, pos=s.pos.copy(), yaw=s.yaw, amp=amp, stop=None if stop is None else stop * FPS))
        if loop == 'no': # where it leaves us
            d = clip(c); fe = (0 if sp < 0 else d.n - 1) if stop is None else stop * FPS; qe, pe = d.at([fe]); e = pe[0] - d.at([f0])[1][0]; R = qy(np.radians(s.yaw) - yaw_of(d.at([f0])[0][0, 0])); s._end = (s.pos + qr(R, e * [1, 0, 1]) * s.b.leg * amp, s.yaw + np.degrees(yaw_of(qe[0, 0]) - yaw_of(d.at([f0])[0][0, 0]))); s._len = abs(fe - f0) / FPS / abs(sp)
        return s
    def fly(s, p1, T, h=0., c='affanno', f0=.5, f1=None, yaw=None, r0=(0, 0, 0), r1=(0, 0, 0), p0=None, t=None, fade=.08, lin=False):
        """the hips go from p0 to p1 (their height included) in T seconds through an arc h high, while the body turns from r0 to r1 (pitch, yaw, roll in degrees: pitch < 0 falls on the back)"""
        t = s._t(t); s.yaw = s.yaw if yaw is None else yaw; p0 = V3(s.pos[0], .95 * s.b.leg if p0 is None else 0, s.pos[2]) if p0 is None else np.asarray(p0, float); p1 = np.asarray(p1, float); s.base.append(dict(t=t, k='fly', c=c, f0=f0 * FPS, f1=(f0 if f1 is None else f1) * FPS, T=T, h=h, p0=p0, p1=p1, r0=r0, r1=r1, yaw=s.yaw, fade=fade, pos=p1 * [1, 0, 1], lin=lin)); s.pos = p1 * [1, 0, 1] + [0, s.pos[1], 0]; return T
    def both(s, t=None, dur=None, d=-.26, fade=.12, S='L'):
        """the other hand takes the same handle, d metres along it"""
        b = s.b; O = 'R' if S == 'L' else 'L'; h = lambda n: b.h[BN[f'{n}.{O}']]; f = nz(h('finger3-1') - h('wrist')); ac = nz(h('finger2-1') - h('finger5-1')); pn = nz(np.cross(f, ac)); pn = pn if pn[1] < 0 else -pn; z = nz(ac - pn * (ac @ pn)); k = .034 * b.height / 1.75; return s.reach(S, (f'{s.name}:hand{O}', tuple(z * d + pn * 2 * k)), t=t, dur=dur, fade=fade, rel=True, point=tuple(f), palm=tuple(-pn))
    def then(s, c='fermo', fade=.45, t=None, **k):
        """after a move that travels: stay where it brought us"""
        l = s.base[-1]; s.pos, s.yaw = s._end[0].copy(), s._end[1]; return s.do(c, fade=fade, t=(l['t'] + s._len - fade) if t is None else t, **k)
    def go(s, *pts, gait=None, speed=None, yaw=None, t=None, fade=.35, end='fermo', back=False):
        """walk through points; yaw: how we end up facing. Returns the seconds it takes"""
        t = s._t(t); g = gait or s.gait; c = clip(g); d = library_d(g) * s.b.leg; v = d / (c.n / FPS) if speed is None else speed; P_ = np.array([s.pos[[0, 2]]] + [np.asarray(p, float)[:2] if len(p) == 2 else np.asarray(p, float)[[0, 2]] for p in pts]); 
        if len(P_) > 2: P_ = catmull(P_, 10)
        L_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))]); D_ = L_[-1]; T_ = D_ / max(1e-6, v) + .5; dirs = np.diff(P_, axis=0); y1 = np.degrees(np.arctan2(dirs[-1, 0], dirs[-1, 1])) + (180 if back else 0); s.base.append(dict(t=t, k='go', c=g, P=P_, L=L_, D=D_, T=T_, v=v, d=d, fade=fade, yaw=s.yaw, y=s.pos[1], back=back, ph=s.rng.uniform(0, 1))); s.pos = V3(P_[-1, 0], s.pos[1], P_[-1, 1]); s.yaw = y1
        if end: s.base.append(dict(t=t + T_ - .12, k='do', c=end, f0=s.rng.uniform(0, 30), sp=1., loop='pp', fade=.5, pos=s.pos.copy(), yaw=y1 if yaw is None else yaw)); s.yaw = y1 if yaw is None else yaw
        return T_
    def turn(s, yaw, t=None, fade=.7, do=None): l = s.base[-1]; s.yaw = s.ang(yaw, t) if not np.isscalar(yaw) else yaw; s.base.append({**l, 't': s._t(t), 'yaw': s.yaw, 'fade': fade, 'k': 'do', 'c': do or (l['c'] if l['k'] == 'do' else 'fermo'), 'pos': s.pos.copy(), 'f0': l.get('f0', 0) if not do else 0, 'cont': do is None, 'sp': l.get('sp', 1.), 'loop': l.get('loop', 'pp')}); return s
    def ang(s, who, t=None): p = s.sc.point(who); return np.degrees(np.arctan2(p[0] - s.pos[0], p[2] - s.pos[2]))
    def face(s, who, t=None, fade=.7): return s.turn(s.ang(who), t, fade)
    def arms(s, name=None, w=1., fade=.4, t=None, flip=False, side=None, spine=.0): s.over.append(dict(t=s._t(t), n=name, w=w, fade=fade, flip=flip, side=side, spine=spine)); return s
    def look(s, who, t=None, head=.75, dt=.28): s.gaze.append((s._t(t), who, head, dt)); return s
    def mood(s, n, k=1., fade=.3, t=None): s.moods.append((s._t(t), n, k, fade)); return s
    def hands(s, L=None, R=None, fade=.25, t=None): s.hand.append((s._t(t), L, R, fade)); return s
    def reach(s, S, p, dur=None, fade=.35, t=None, point=None, palm=None, pole=None, rel=None):
        """the hand goes to a point (or role part 'steve:head', or a function of time) and stays until release or dur"""
        s.reach_.append(dict(t=s._t(t), S=S, p=p, dur=dur, fade=fade, point=point, palm=palm, pole=pole, rel=rel)); return s
    def release(s, S='LR', t=None, fade=.35):
        t = s._t(t)
        for r in s.reach_:
            if r['S'] in S and r['t'] < t and (r['dur'] is None or r['t'] + r['dur'] > t): r['dur'] = t - r['t']; r['out'] = fade
        return s
    def lean(s, x=0, y=0, z=0, w=1., fade=.5, t=None, hips=0., drop=0.): s.leans.append((s._t(t), V3(x, y, z), fade, hips, drop)); return s
    def nod(s, k=9, t=None, n=1, dt=.32): s.heads.append((s._t(t), 'x', k, n, dt)); return s
    def shake(s, k=11, t=None, n=2, dt=.32): s.heads.append((s._t(t), 'y', k, n, dt)); return s
    def tilt(s, k=9, t=None, dt=1.4): s.heads.append((s._t(t), 'z', k, 1, dt)); return s
    def blink(s, t=None, dur=.18): s.blinks.append((s._t(t), dur)); return s
    def close(s, t=None, dur=1.): s.blinks.append((s._t(t), dur, 1)); return s
    # ------------------------------------------------------------ evaluation of the whole scene
    def costume_at(s, t): return [c for a, c in s.costume if a <= t + 1e-6][-1]
    def on(s, t): return [c for a, c in s.on_ if a <= t + 1e-6][-1]
    def _seg(s, g, tt):
        b = s.b; c = clip(g['c']); t0 = g['t'] if g['t'] > -1e8 else 0.
        if g['k'] == 'do':
            f = g['f0'] + (tt - t0) * FPS * g['sp']; n = c.n - 1
            if g['loop'] == 'pp': m = max(1., n - 2); f = np.mod(f, 2 * m); f = np.where(f > m, 2 * m - f, f); f = f + 1; e = 9.; f = np.where(f < e, e / 2 + f * f / (2 * e), f); f = np.where(f > n - e, n - e / 2 - (n - f) ** 2 / (2 * e), f)
            elif g['loop'] == 'si': f = np.mod(f, n)
            elif g.get('stop') is not None: f = np.minimum(f, g['stop']) if g['sp'] > 0 else np.maximum(f, g['stop'])
            q, p = c.at(f); a = g.get('amp', 1.); f0 = 0 if g['loop'] == 'pp' else g['f0']; q0, p0 = c.at([f0]); R = qy(np.radians(g['yaw']) - (yaw_of(q0[0, 0]) if g['loop'] != 'pp' else np.median(np.unwrap(yaw_of(c.q[:, 0]))))); q = q.copy(); q[:, 0] = qm(R, q[:, 0]); c0 = p0[0] if g['loop'] != 'pp' else c.p.mean(0); dp = qr(R, (p - c0) * [1, 0, 1]) * b.leg * a; h = p[:, 1] * b.leg + b.ankle - ANK_ * b.leg; root = g['pos'] + dp; root[:, 1] = g['pos'][1] + h; return q, root
        if g['k'] == 'fly':
            u = np.clip((tt - g['t']) / g['T'], 0, 1); f = g['f0'] + (g['f1'] - g['f0']) * u; q, p = c.at(f); q = q.copy(); q[:, 0] = qm(qy(np.radians(g['yaw']) - yaw_of(c.at([g['f0']])[0][0, 0])), q[:, 0]); w = u if g['lin'] else st(u); A = np.asarray(g['r0'], float) * (1 - w[:, None]) + np.asarray(g['r1'], float) * w[:, None]; Y = qa((0, 1, 0), g['yaw'] + A[:, 1]); q[:, 0] = qm(qm(Y, qm(qa((1, 0, 0), A[:, 0]), qa((0, 0, 1), A[:, 2]))), qm(qa((0, 1, 0), -g['yaw'] + 0 * u), q[:, 0])); root = g['p0'] * (1 - u[:, None]) + g['p1'] * u[:, None]; root[:, 1] += 4 * g['h'] * u * (1 - u); return q, root
        u = np.clip(tt - g['t'], 0, g['T']); a_ = .5; T_ = g['T']; v = g['v']; sd = np.where(u < a_, v * u * u / (2 * a_), np.where(u > T_ - a_, g['D'] - v * (T_ - u) ** 2 / (2 * a_), v * (u - a_ / 2))) if T_ > 2 * a_ else g['D'] * st(u / T_); ph = np.mod(sd / g['d'] + g['ph'], 1.) * (-1 if g['back'] else 1); f = np.mod(ph, 1.) * c.n; i = np.floor(f).astype(int) % c.n; j = (i + 1) % c.n; w = (f - np.floor(f)); q = slerp(c.q[i], c.q[j], w[:, None].repeat(NJ, 1)); p = c.p[i] * (1 - w)[:, None] + c.p[j] * w[:, None]
        x = np.interp(sd, g['L'], g['P'][:, 0]); z = np.interp(sd, g['L'], g['P'][:, 1]); e = .35; x2, z2 = (np.interp(np.clip(sd + e, 0, g['D']), g['L'], g['P'][:, k]) for k in (0, 1)); x1, z1 = (np.interp(np.clip(sd - e, 0, g['D']), g['L'], g['P'][:, k]) for k in (0, 1)); yw = np.unwrap(np.arctan2(x2 - x1, z2 - z1)) + (np.pi if g['back'] else 0); R = qy(yw); q = q.copy(); q[:, 0] = qm(R, q[:, 0]); root = np.stack([x, np.full(len(x), g['y']), z], 1) + qr(R, p * [1, 0, 1]) * b.leg; root[:, 1] = g['y'] + p[:, 1] * b.leg + b.ankle - ANK_ * b.leg; return q, root
    def play(s, tt):
        """body for the frames tt (seconds): q, p in the world, before gaze"""
        n = len(tt); q = np.tile(ID, (n, NJ, 1)); p = np.zeros((n, 3)); B = sorted(s.base, key=lambda g: g['t'])
        for i, g in enumerate(B):
            a = g['t']; e = B[i + 1]['t'] + B[i + 1]['fade'] if i + 1 < len(B) else 1e9; m = (tt >= a) & (tt <= e + .1)
            if not m.any(): continue
            qq, pp = s._seg(g, tt[m]); w = ramp(tt[m], a, g['fade']) if g['fade'] else np.ones(m.sum()); q[m] = slerp(q[m], qq, w[:, None].repeat(NJ, 1)) if g['fade'] else qq; p[m] = p[m] * (1 - w[:, None]) + pp * w[:, None]
        fl = s.sc.floor if not getattr(s, 'air', False) else None
        if fl: p[:, 1] += smooth(np.array([fl(x, z) for x, z in p[:, [0, 2]]])[:, None], 2)[:, 0]
        q = s._overlays(q, tt); q = s._lean(q, p, tt)
        G, X = fk(q, p, s.b.off); s._off = np.zeros(n, bool)
        for i, g in enumerate(B):
            if g['k'] == 'fly' or g.get('c', '').rstrip('~') in DOWN: s._off |= (tt >= g['t'] - .05) & (tt < (B[i + 1]['t'] + .1 if i + 1 < len(B) else 1e9))
        q, G, X = s._feet(q, p, G, X, tt); rd = getattr(s, 'ride', None)
        if rd is not None: d = np.asarray(rd(tt), float); p = p + d; X = X + d[:, None]
        return q, p, G, X
    def _overlays(s, q, tt):
        # talking with the hands
        for l in s.sc.lines:
            if l['who'] != s.name or l.get('gest') == 0: continue
            cs, amp = s.talk; amp = amp if l.get('gest') is None else l['gest']; a, e = l['t0'] - .15, l['t1'] + .1; m = (tt > a - .4) & (tt < e + .6)
            if not m.any() or amp <= 0: continue
            r = np.random.default_rng(hash_(l['id'])); c = clip(cs[int(r.integers(len(cs)))] + ('~' if r.random() < .35 else '')); f = np.mod(r.uniform(0, max(1, c.n - 60)) + (tt[m] - a) * FPS * .92, 2 * (c.n - 1)); f = np.where(f > c.n - 1, 2 * (c.n - 1) - f, f); qq, _ = c.at(f); w = st((tt[m] - a) / .45) * st((e + .5 - tt[m]) / .55) * amp; w2 = np.zeros((m.sum(), NJ)); w2[:, ARMS] = w[:, None]; w2[:, SPINE] = w[:, None] * .5; w2[:, HEAD] = w[:, None] * .5; q[m] = slerp(q[m], qq, w2)
        O = sorted(s.over, key=lambda o: o['t'])
        for S in 'LR':
            js = [I[n + S] for n in ('clav', 'arm', 'fore', 'hand')]; cur = q[:, js].copy(); prev = cur
            for o in O:
                if o['side'] and o['side'] != S: continue
                nm = o['n']; src = q[:, js]
                if nm is None: tgt = src
                elif nm in ARMSET:
                    d = armpose(s.b, nm, o['flip'])
                    if js[1] not in d: continue
                    tgt = np.stack([d[j] for j in js])[None].repeat(len(tt), 0)
                else: c = clip(nm); m_ = max(1, c.n - 2); f = np.mod((tt - max(0, o['t'])) * FPS, 2 * m_); f = np.where(f > m_, 2 * m_ - f, f); tgt = c.at(f)[0][:, js]
                w = ramp(tt, o['t'], o['fade']); prev = slerp(prev, slerp(src, tgt, np.full(prev.shape[:2], o['w'])), w[:, None].repeat(4, 1))
            q[:, js] = prev
        # breath
        br = np.sin(tt * 2 * np.pi * .24 + s.rng.integers(100)) * s.breath; q[:, I['chest']] = qm(q[:, I['chest']], qa((1, 0, 0), -br * .9)); return q
    def _lean(s, q, p, tt):
        if s.leans:
            v = np.zeros((len(tt), 3)); h = np.zeros(len(tt)); dr = np.zeros(len(tt))
            for t, a, f, hp, d in sorted(s.leans, key=lambda x: x[0]): w = ramp(tt, t, f); v = v * (1 - w[:, None]) + a * w[:, None]; h = h * (1 - w) + hp * w; dr = dr * (1 - w) + d * w
            for j in SPINE: q[:, j] = qm(qe_(v / 3), q[:, j])
            q[:, 0] = qm(q[:, 0], qa((1, 0, 0), h)); p[:, 1] -= dr
        return q
    def _feet(s, q, p, G, X, tt):
        b = s.b; fl = s.sc.floor if not getattr(s, 'air', False) else None; dt = 1 / FPS
        if len(tt) < 6: return q, G, X
        ch = False
        for S in 'LR':
            f, t = I['foot' + S], I['toe' + S]; A, T_ = X[:, f], X[:, t]; y0 = (np.array([fl(x, z) for x, z in A[:, [0, 2]]]) if fl else 0) + s._ground(tt); v = np.linalg.norm(np.gradient(smooth((A + T_) / 2, 1), axis=0), axis=1) / dt; hr = b.an[I['toe' + S], 1]; con = (T_[:, 1] - y0 < hr + .045) & (v < .42); con &= A[:, 1] - y0 < b.ankle + .13; idx = np.nonzero(np.diff(np.concatenate([[0], con.astype(int), [0]])))[0].reshape(-1, 2); D_ = np.zeros((len(tt), 3)); W = np.zeros(len(tt))
            for a, e in idx:
                if e - a < 3: continue
                m = slice(a, e); tg = np.median(A[m], 0); ty = np.maximum(b.ankle, np.minimum(A[m][:, 1] - (y0[m] if np.ndim(y0) else y0), 9)); g = tg - A[m]; g[:, 1] = (y0[m] if np.ndim(y0) else y0) + ty - A[m][:, 1]; D_[m] = g; W[m] = 1
            if W.any(): # carry the correction smoothly between contacts
                k = np.nonzero(W)[0]; ii = np.arange(len(tt)); D2 = np.stack([np.interp(ii, k, D_[k, c]) for c in range(3)], 1); near_ = np.minimum(np.abs(ii[:, None] - k[None]).min(1), 9) / 9.; D2 *= (1 - st(near_) * (1 - W))[:, None]
            else: D2 = D_
            D2 = np.where(s._off[:, None], 0, D2); low = (y0 + b.ankle * .55) - (A[:, 1] + D2[:, 1]); D2[:, 1] += np.maximum(0, low)
            if np.abs(D2).max() > 1e-3: hq = G[:, f].copy(); G, X = ik2(G, X, b.off, (f'leg{S}', f'shin{S}', f'foot{S}'), A + D2, None, hq); ch = True
        return (tolocal(G) if ch else q), G, X
    def _ground(s, tt): return s.base[0]['pos'][1] if not s.lift else s.base[0]['pos'][1]
def qe_(v): return qm(qa((0, 1, 0), v[..., 1]), qm(qa((1, 0, 0), v[..., 0]), qa((0, 0, 1), v[..., 2])))
def hash_(x):
    h = 5381
    for c in str(x): h = (h * 33 + ord(c)) & 0x7fffffff
    return h
DOWN = {'rialza', 'rialza2', 'a_terra', 'capriola', 'sdraiato', 'gomito', 'fianco'}
IDLE = {'fermo', 'forte', 'attesa', 'dama', 'curvo', 'fianchi', 'giunte', 'affanno', 'freddo', 'seduto', 'seduto2', 'accovacciato', 'in_ginocchio', 'a_terra', 'triste', 'piange', 'culla', 'parla1', 'parla2', 'parla3', 'parla4', 'parla5', 'guarda', 'impasta', 'scrive', 'scopa', 'scava', 'spavento', 'esulta', 'esulta2', 'boxe', 'pugno_tavolo', 'terra', 'terra2', 'terra3', 'sdraiato', 'gomito', 'fianco'}
def library_d(n):
    z = np.load(FILE); return float(z['d:' + n.rstrip('~')])
from .face import _nb as _nb0, catmull
ANK_ = _nb0.ankle / _nb0.leg
