"""Quaternions, the actor's skeleton (22 joints in a canonical T-pose), inverse kinematics, motion capture."""
import numpy as np, os
J = ['hips', 'low', 'mid', 'chest', 'neck', 'head', 'clavL', 'armL', 'foreL', 'handL', 'clavR', 'armR', 'foreR', 'handR', 'legL', 'shinL', 'footL', 'toeL', 'legR', 'shinR', 'footR', 'toeR']
PA = [-1, 0, 1, 2, 3, 4, 3, 6, 7, 8, 3, 10, 11, 12, 0, 14, 15, 16, 0, 18, 19, 20]; I = {n: i for i, n in enumerate(J)}; NJ = len(J)
MIRROR = [I[n[:-1] + {'L': 'R', 'R': 'L'}[n[-1]]] if n[-1] in 'LR' else i for i, n in enumerate(J)]

# ---- quaternions (w x y z), any leading shape
def qn(q): return q / np.maximum(1e-12, np.linalg.norm(q, axis=-1, keepdims=True))
def qm(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float); aw, ax, ay, az = np.moveaxis(a, -1, 0); bw, bx, by, bz = np.moveaxis(b, -1, 0)
    return np.stack([aw * bw - ax * bx - ay * by - az * bz, aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw], -1)
def qc(q): return np.asarray(q) * np.array([1., -1, -1, -1])
def qr(q, v): q = np.asarray(q, float); v = np.asarray(v, float); u = q[..., 1:]; t = 2 * np.cross(u, v); return v + q[..., :1] * t + np.cross(u, t)
def qa(axis, deg): a = np.asarray(axis, float); a = a / np.linalg.norm(a); h = np.radians(np.asarray(deg, float)) / 2; return np.concatenate([np.cos(h)[..., None], np.sin(h)[..., None] * a], -1)
def qe(x=0, y=0, z=0): return qm(qa((0, 1, 0), y), qm(qa((1, 0, 0), x), qa((0, 0, 1), z)))                        # turn, nod, tilt (degrees)
def qv(a, b):
    a, b = np.broadcast_arrays(np.asarray(a, float), np.asarray(b, float)); a = a / np.maximum(1e-12, np.linalg.norm(a, axis=-1, keepdims=True)); b = b / np.maximum(1e-12, np.linalg.norm(b, axis=-1, keepdims=True)); d = (a * b).sum(-1, keepdims=True); c = np.cross(a, b); q = np.concatenate([1 + d, c], -1); bad = d[..., 0] < -0.999999
    if np.any(bad): p = np.cross(a, [1., 0, 0]); p = np.where(np.linalg.norm(p, axis=-1, keepdims=True) < .1, np.cross(a, [0, 0, 1.]), p); q = np.where(bad[..., None], np.concatenate([0 * d, p], -1), q)
    return qn(q)
def qmat(q): w, x, y, z = np.moveaxis(qn(np.asarray(q, float)), -1, 0); return np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y), 2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x), 2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)], -1).reshape(*np.shape(w), 3, 3)
def matq(m):
    m = np.asarray(m, float); t = np.stack([m[..., 0, 0] + m[..., 1, 1] + m[..., 2, 2], m[..., 0, 0] - m[..., 1, 1] - m[..., 2, 2], m[..., 1, 1] - m[..., 0, 0] - m[..., 2, 2], m[..., 2, 2] - m[..., 0, 0] - m[..., 1, 1]], -1); k = t.argmax(-1); a, b, c = m[..., 2, 1] - m[..., 1, 2], m[..., 0, 2] - m[..., 2, 0], m[..., 1, 0] - m[..., 0, 1]; d, e, f = m[..., 1, 0] + m[..., 0, 1], m[..., 0, 2] + m[..., 2, 0], m[..., 2, 1] + m[..., 1, 2]; o = np.stack([np.stack([1 + t[..., 0], a, b, c], -1), np.stack([a, 1 + t[..., 1], d, e], -1), np.stack([b, d, 1 + t[..., 2], f], -1), np.stack([c, e, f, 1 + t[..., 3]], -1)], -2); return qn(np.take_along_axis(o, k[..., None, None].repeat(4, -1), -2)[..., 0, :])
def slerp(a, b, t):
    a, b = np.broadcast_arrays(np.asarray(a, float), np.asarray(b, float)); t = np.asarray(t, float)[..., None] if np.ndim(t) or True else t; d = (a * b).sum(-1, keepdims=True); b = np.where(d < 0, -b, b); d = np.clip(np.abs(d), 0, 1); th = np.arccos(d); s = np.sin(th); k = s < 1e-5; s = np.where(k, 1, s); return qn(np.where(k, a + (b - a) * t, (np.sin((1 - t) * th) * a + np.sin(t * th) * b) / s))
def swing_twist(q, axis): q = np.asarray(q, float); ax = np.asarray(axis, float); p = (q[..., 1:] * ax).sum(-1, keepdims=True); tw = qn(np.concatenate([q[..., :1], p * ax], -1)); tw = np.where(np.abs(tw).sum(-1, keepdims=True) < 1e-6, np.array([1., 0, 0, 0]), tw); return qm(q, qc(tw)), tw
def powq(q, k): return slerp(np.array([1., 0, 0, 0]), q, np.asarray(k, float))
ID = np.array([1., 0, 0, 0])

def _below(k, j):
    while k >= 0:
        k = PA[k]
        if k == j: return True
    return False
def fk(q, p, off):
    """local rotations (..., 22, 4), root (..., 3), offsets (22, 3) -> global rotations and positions"""
    G = [None] * NJ; X = [None] * NJ
    for j in range(NJ):
        a = PA[j]
        if a < 0: G[j] = q[..., j, :]; X[j] = np.asarray(p, float)
        else: G[j] = qm(G[a], q[..., j, :]); X[j] = X[a] + qr(G[a], off[j])
    return np.stack(G, -2), np.stack(X, -2)
def local(G): q = G.copy(); 
def tolocal(G): return np.stack([G[..., j, :] if PA[j] < 0 else qm(qc(G[..., PA[j], :]), G[..., j, :]) for j in range(NJ)], -2)

def ik2(G, X, off, chain, target, pole=None, handq=None, k=1.):
    """bend a limb (upper, lower, end) so the end reaches target. Works on whole takes. pole: direction the elbow or knee points to"""
    a, b, c = (I[n] for n in chain); L1, L2 = np.linalg.norm(off[b]), np.linalg.norm(off[c]); pa = X[..., a, :]; cur = X[..., c, :]; T = cur + (np.asarray(target, float) - cur) * np.asarray(k, float)[..., None] if np.ndim(k) else cur + (np.asarray(target, float) - cur) * k
    d = T - pa; D = np.linalg.norm(d, axis=-1, keepdims=True); D2 = np.clip(D, np.sqrt(L1 * L1 + L2 * L2 - 2 * L1 * L2 * .899), (L1 + L2) * .9985); u = d / np.maximum(1e-9, D); T = pa + u * D2
    if pole is None: m = X[..., b, :] - pa
    else: m = np.broadcast_to(np.asarray(pole, float), u.shape)
    m = m - u * (m * u).sum(-1, keepdims=True); n = np.linalg.norm(m, axis=-1, keepdims=True); m = np.where(n < 1e-4, np.cross(u, [0, 0, 1.]), m / np.maximum(1e-9, n)); m = m / np.maximum(1e-9, np.linalg.norm(m, axis=-1, keepdims=True))
    ca = np.clip((L1 * L1 + D2 * D2 - L2 * L2) / (2 * L1 * D2), -1, 1); sa = np.sqrt(1 - ca * ca); kn = pa + u * L1 * ca + m * L1 * sa; G = G.copy(); X = X.copy()
    r1 = qv(qr(G[..., a, :], off[b]), kn - pa); G[..., a, :] = qm(r1, G[..., a, :]); g2 = qm(r1, G[..., b, :]); r2 = qv(qr(g2, off[c]), T - kn); G[..., b, :] = qm(r2, g2); X[..., b, :] = kn; X[..., c, :] = T
    if handq is not None: G[..., c, :] = handq if np.ndim(k) == 0 and k == 1 else slerp(G[..., c, :], handq, k)
    else: G[..., c, :] = G[..., c, :]
    for j in range(c + 1, NJ):
        if PA[j] >= c and PA[j] in (c,): X[..., j, :] = X[..., c, :] + qr(G[..., c, :], off[j])
    return G, X

def ginocchia(G, X, off):
    """a knee bends one way only: where a capture bends it backwards, it goes to the other side of the straight line, the foot where it was"""
    for S in 'LR':
        a, b, c = I['leg' + S], I['shin' + S], I['foot' + S]; t = X[:, b] - X[:, a]; t = t / np.linalg.norm(t, axis=1)[:, None]; s = X[:, c] - X[:, b]; s = s / np.linalg.norm(s, axis=1)[:, None]; fw = qr(G[:, a], np.array([0., 0, 1])); fw = fw - t * (fw * t).sum(1)[:, None]; fw = fw / np.maximum(1e-6, np.linalg.norm(fw, axis=1))[:, None]; bad = (s * fw).sum(1) > 0
        if not bad.any(): continue
        G2, X2 = ik2(G, X, off, (f'leg{S}', f'shin{S}', f'foot{S}'), X[:, c], fw, G[:, c]); toe = I['toe' + S]; G2[:, toe] = G[:, toe]; G = np.where(bad[:, None, None], G2, G); X = np.where(bad[:, None, None], X2, X)
    return G, X
UPP = {j: [k for k in range(NJ) if k == I[j] or _below(k, I[j])] for j in ('low', 'mid', 'chest', 'clavL', 'clavR')}
def tendi(G, X, p, off, S, tg, k, lim=(14, 11, 9, 20)):
    """the arm alone is too short: the trunk goes with the hand, from the loins up, and the shoulder last. The head keeps looking where it looked"""
    L = np.linalg.norm(off[I['fore' + S]]) + np.linalg.norm(off[I['hand' + S]]); tg = np.asarray(tg, float); k = np.broadcast_to(np.asarray(k, float), X.shape[:1]); G = G.copy()
    for j, lm in zip(('low', 'mid', 'chest', 'clav' + S), lim):
        sh = X[:, I['arm' + S]]; d = tg - sh; D = np.linalg.norm(d, axis=1); far = np.clip((D - L - .30) / .30, 0, 1); need = np.clip(D - .965 * L, 0, None) * k * (1 - far)
        if need.max() < .004: break
        u = d / np.maximum(D, 1e-6)[:, None]; r = sh - X[:, I[j]]; ax = np.cross(r, u); e = np.linalg.norm(ax, axis=1); ax = ax / np.maximum(e, 1e-6)[:, None]; th = np.clip(need / np.maximum(e, .06), 0, np.radians(lm)) * np.clip(e / .05, 0, 1); th = lm * np.pi / 180 * np.tanh(th / (lm * np.pi / 180)) / np.tanh(1.) if False else th; q = np.concatenate([np.cos(th / 2)[:, None], np.sin(th / 2)[:, None] * ax], 1)
        for c in UPP[j]:
            if c == I['head']: continue
            G[:, c] = qm(slerp(ID, q, np.full(len(q), .5)) if c == I['neck'] else q, G[:, c])
        G, X = fk(tolocal(G), p, off)
    return G, X
# ---------------------------------------------------------------- motion capture
CMU = os.environ.get('CMU_MOCAP', '/home/user/una-dinosauria/cmu-mocap/data')
MAPB = dict(hips='Hips', low='LowerBack', mid='Spine', chest='Spine1', neck='Neck', head='Head', clavL='LeftShoulder', armL='LeftArm', foreL='LeftForeArm', handL='LeftHand', clavR='RightShoulder', armR='RightArm', foreR='RightForeArm', handR='RightHand', legL='LeftUpLeg', shinL='LeftLeg', footL='LeftFoot', toeL='LeftToeBase', legR='RightUpLeg', shinR='RightLeg', footR='RightFoot', toeR='RightToeBase')
def _axq(ax, deg): h = np.radians(deg) / 2; q = np.zeros((*h.shape, 4)); q[..., 0] = np.cos(h); q[..., 1 + 'XYZ'.index(ax)] = np.sin(h); return q
def bvh(path, fps=24, start=0, end=None):
    """-> local rotations T x 22 x 4 in the canonical T-pose, middle of the hip joints in leg lengths, T x 3"""
    L = open(path).read().split('\n'); names, off, par, chs, st = [], [], [], [], []; i = 0
    while not L[i].startswith('MOTION'):
        s = L[i].split(); i += 1
        if not s: continue
        if s[0] in ('ROOT', 'JOINT'): par.append(st[-1] if st else -1); st.append(len(names)); names.append(s[1]); off.append(None); chs.append([])
        elif s[0] == 'End': st.append(-9)
        elif s[0] == 'OFFSET':
            if st[-1] != -9: off[st[-1]] = [float(x) for x in s[1:4]]
        elif s[0] == 'CHANNELS': chs[st[-1]] = s[2:]
        elif s[0] == '}': st.pop()
    n = int(L[i + 1].split()[1]); dt = float(L[i + 2].split()[2]); step = 1 / fps / dt; idx = np.arange(start / dt, min(n - 1, (end / dt) if end else n - 1), step); idx = np.clip(np.round(idx).astype(int), 0, n - 1)
    D = np.array([np.fromstring(L[i + 3 + k], sep=' ') for k in idx]); off = np.array(off, float); c = 0; G = [None] * len(names); root = None
    for j, nm in enumerate(names):
        q = np.tile(ID, (len(D), 1))
        for ch in chs[j]:
            if ch.endswith('position'): root = np.zeros((len(D), 3)) if root is None else root; root[:, 'XYZ'.index(ch[0])] = D[:, c]
            else: q = qm(q, _axq(ch[0], D[:, c]))
            c += 1
        G[j] = q if par[j] < 0 else qm(G[par[j]], q)
    ix = {k: v for v, k in enumerate(names)}; hipl = off[ix['LeftUpLeg']]; hipr = off[ix['RightUpLeg']]; leg = np.linalg.norm(off[ix['LeftLeg']]) + np.linalg.norm(off[ix['LeftFoot']]); mid = root + qr(G[0], (hipl + hipr) / 2)
    R = []
    for nm in J:
        k = ix[MAPB[nm]]; g = G[k]
        if nm[:3] in ('leg', 'shi'): d0 = off[ix[{'legL': 'LeftLeg', 'shinL': 'LeftFoot', 'legR': 'RightLeg', 'shinR': 'RightFoot'}[nm]]]; g = qm(g, qv([0, -1, 0], d0))
        R.append(g)
    return tolocal(np.stack(R, 1)), mid / leg
