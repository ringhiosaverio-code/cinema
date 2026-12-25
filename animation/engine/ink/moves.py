"""Movement: motion-captured takes cut into named moves, gaits that follow any path, hands, foot contacts."""
import numpy as np, os
from .rig import *
HERE = os.path.dirname(os.path.abspath(__file__)); FILE = os.path.join(HERE, '..', 'data', 'moves.npz')
LEG = ['legL', 'shinL', 'footL', 'toeL', 'legR', 'shinR', 'footR', 'toeR']; UPPER = [i for i, n in enumerate(J) if n not in LEG and n != 'hips']; ARMS = [i for i, n in enumerate(J) if n[:3] in ('cla', 'arm', 'for', 'han')]; SPINE = [I[n] for n in ('low', 'mid', 'chest')]; HEAD = [I['neck'], I['head']]
def yaw_of(q):
    """heading of the hips (radians), q (..., 4)"""
    f = qr(q, np.array([0, 0, 1.])); return np.arctan2(f[..., 0], f[..., 2])
def qy(a): a = np.asarray(a, float) / 2; z = np.zeros_like(a); return np.stack([np.cos(a), z, np.sin(a), z], -1)
def smooth(x, n):
    """gaussian over time, n frames"""
    if n <= 0: return x
    m = max(1, int(np.ceil(3 * n))); k = np.exp(-.5 * (np.arange(-m, m + 1) / n) ** 2); k /= k.sum(); y = np.concatenate([np.repeat(x[:1], m, 0), x, np.repeat(x[-1:], m, 0)]); return np.apply_along_axis(lambda c: np.convolve(c, k, 'valid'), 0, y)
def cont(q):
    """no sign flips along time"""
    q = q.copy(); d = np.sign((q[1:] * q[:-1]).sum(-1)); d[d == 0] = 1; q[1:] *= np.cumprod(d, 0)[..., None]; return q
VCOLLO = np.array([0., .93, .37]) # where a neck points at rest
def _collo(q, n):
    """the men of the takes held their necks to one side, or far out in front: whoever wears a take now keeps his own. The face goes on looking where it did"""
    if n == 'lancia': return q
    d = qr(q[:, I['neck']], VCOLLO); l, a = (float(np.degrees(np.median(np.arctan2(d[:, k], d[:, 1])))) for k in (0, 2)); dl, da = np.sign(l) * max(abs(l) - 2.5, 0.), -max(a - 30., 0.)
    if abs(dl) + abs(da) < .5: return q
    q = q.copy(); h = qm(q[:, I['neck']], q[:, I['head']]); q[:, I['neck']] = qm(qm(qa((0, 0, 1), dl), qa((1, 0, 0), da)), q[:, I['neck']]); q[:, I['head']] = qm(qc(q[:, I['neck']]), h); return q
class Clip:
    def __init__(s, q, p, name=''): s.q, s.p, s.name = q, p, name; s.n = len(q)
    def at(s, f):
        """pose at fractional frames f (clamped)"""
        f = np.clip(np.asarray(f, float), 0, s.n - 1); i = np.floor(f).astype(int); j = np.minimum(i + 1, s.n - 1); t = f - i; return slerp(s.q[i], s.q[j], t[..., None].repeat(NJ, -1)), s.p[i] * (1 - t)[..., None] + s.p[j] * t[..., None]
    def mirror(s): q = s.q[:, MIRROR] * np.array([1, 1, -1, -1.]); p = s.p * np.array([-1, 1, 1.]); return Clip(q, p, s.name + '~')
_lib = None
def library():
    global _lib
    if _lib is None:
        z = np.load(FILE); _lib = {}
        for k in z.files:
            if k.startswith('q:'): n = k[2:]; _lib[n] = Clip(cont(_collo(cont(qn(z[k].astype(float) / 32767)), n)), z['p:' + n].astype(float), n)
    return _lib
def clip(name):
    """'nome', 'nome~' (mirrored)"""
    m = name.endswith('~'); L_ = library(); 
    if name not in L_:
        if m: L_[name] = clip(name[:-1]).mirror()
        else: from .poses import pose; L_[name] = pose(name)
    return L_[name]

# ---------------------------------------------------------------- a normal skeleton to measure on
def _unit(off):
    k = np.linalg.norm(off[I['shinL']]) + np.linalg.norm(off[I['footL']]); return off / k
def settle(q, p, off, ankle):
    """height: the lowest foot of the take touches the floor"""
    _, X = fk(q, p * 0, off); y = np.minimum(X[:, I['footL'], 1], X[:, I['footR'], 1]) + p[:, 1]; return np.percentile(y, 4) - ankle
def cycle(q, p, lo=.7, hi=1.9, fps=24, still=.22):
    """the best closed loop in a take: one stride, both ends alike, no turning. -> q, p, stride vector"""
    n = len(q); y = np.unwrap(yaw_of(q[:, 0])); best = (1e9, 0, 0); w = np.ones(NJ); w[[I['handL'], I['handR'], I['head'], I['toeL'], I['toeR']]] = .2; w[[I['legL'], I['legR'], I['shinL'], I['shinR']]] = 2.5
    for d in range(int(lo * fps), int(hi * fps) + 1):
        if d >= n - 2: break
        a, b = q[:-d], q[d:]; ry = qy(-y); qa0 = a.copy(); qa0[:, 0] = qm(ry[:-d], a[:, 0]); qb0 = b.copy(); qb0[:, 0] = qm(ry[d:], b[:, 0]); e = ((1 - np.abs((qa0 * qb0).sum(-1))) * w).sum(1); e += np.abs(y[d:] - y[:-d]) * .25; v = np.linalg.norm((p[d:] - p[:-d])[:, [0, 2]], axis=1); e = e + (v < still * d / fps) * 9; k = int(np.argmin(e)); s = e[k] + .0004 * abs(d - 26)
        if s < best[0]: best = (s, k, d)
    s, k, d = best; Q, P_ = q[k:k + d].copy(), p[k:k + d].copy(); y0 = y[k:k + d]; st = p[k + d] - p[k]; hd = np.arctan2(st[0], st[2]); R = qy(-hd); Q[:, 0] = qm(R, Q[:, 0]); dist = np.hypot(st[0], st[2]); P_ = qr(R, P_ - p[k] * [1, 0, 1]); u = np.arange(d) / d; P_[:, 2] -= dist * u; P_[:, 0] -= P_[:, 0].mean(); P_[:, 2] -= P_[:, 2].mean()
    m = max(3, d // 5); nx = q[k + d:k + d + m].copy() if k + d + m <= n else None                       # what came after flows into the beginning
    if nx is not None:
        nx[:, 0] = qm(R, nx[:, 0]); t = .5 + .5 * np.arange(m) / m; t = t * t * (3 - 2 * t); Q[:m] = slerp(nx, Q[:m], t[:, None].repeat(NJ, 1)); pn = qr(R, p[k + d:k + d + m] - p[k + d] * [1, 0, 1]); pn[:, 2] -= dist * np.arange(m) / d; pn[:, 0] -= pn[:, 0].mean(); pn[:, 2] -= pn[:, 2].mean(); P_[:m] = P_[:m] * t[:, None] + pn * (1 - t[:, None])
    return cont(Q), P_, dist, best
