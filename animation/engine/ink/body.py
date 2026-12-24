"""The human body: one CC0 mesh, 698 morphs, 163 bones. Every character of the series is cast from here."""
import numpy as np, os
from .core import Mesh, normals, skin, f4, i4, hexc, L, P, drape, memo
from .rig import *
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data'); _b = np.load(f'{DATA}/body.npz'); D = {k: _b[k] for k in _b.files}; _m = np.load(f'{DATA}/morphs.npz'); MN = {n: i for i, n in enumerate(_m['names'].tolist())}; MS = _m['start']; MI = np.cumsum(_m['idx']); MD = np.stack([_m['dx'], _m['dy'], _m['dz']], 1)
GR = {n: i for i, n in enumerate(D['groups'].tolist())}; BN = {n: i for i, n in enumerate(D['bones'].tolist())}; BP = D['parent']; NB = len(BP); FU = {n: i for i, n in enumerate(D['fnames'].tolist())}; NV = len(D['V'])
def quads(g): return D['F'][D['G'] == GR[g]]
def tris(q): return np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
def tri2(q):  # keep the two halves of a quad together
    t = np.empty((len(q) * 2, 3), 'i4'); t[0::2] = q[:, [0, 1, 2]]; t[1::2] = q[:, [0, 2, 3]]; return t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]

def macro(sex=1., age=.5, muscle=.5, weight=.5, height=.5, ideal=.5, race=(0, 0, 1), cup=.5):
    """weights of the big morphs: sex 0 woman 1 man; age 0 newborn .1875 child of ten .5 twenty-five 1 ninety"""
    S = {'male': sex, 'female': 1 - sex}
    if age < .5: y = max(0, (age - .1875) * 3.2); b = max(0, 1 - age * 5.3333); A = {'baby': b, 'young': y, 'child': max(0, min(1, 5.3333 * age) - y), 'old': 0}
    else: o = max(0, age * 2 - 1); A = {'baby': 0, 'child': 0, 'old': o, 'young': 1 - o}
    def three(v, n): hi, lo = max(0, v * 2 - 1), max(0, 1 - v * 2); return {'max' + n: hi, 'min' + n: lo, 'average' + n: 1 - hi - lo}
    U, W = three(muscle, 'muscle'), three(weight, 'weight'); H = {'maxheight': max(0, height * 2 - 1), 'minheight': max(0, 1 - height * 2)}; Q = {'idealproportions': max(0, ideal * 2 - 1), 'uncommonproportions': max(0, 1 - ideal * 2)}; r = {}
    for s, ws in S.items():
        for a, wa in A.items():
            k = ws * wa
            if k <= 0: continue
            for n, wr in zip(('african', 'asian', 'caucasian'), race): r[f'macrodetails/{n}-{s}-{a}'] = k * wr
            for u, wu in U.items():
                for w, ww in W.items():
                    r[f'macrodetails/universal-{s}-{a}-{u}-{w}'] = k * wu * ww
                    for h, wh in H.items(): n = f'macrodetails/height/{s}-{a}-{u}-averageweight-{h}'; r[n] = r.get(n, 0) + k * wu * ww * wh
                    for h, wh in Q.items(): n = f'macrodetails/proportions/{s}-{a}-{u}-averageweight-{h}'; r[n] = r.get(n, 0) + k * wu * ww * wh
            if s == 'female' and a in ('young', 'old'):
                for c, wc in three(cup, 'cup').items(): r[f'breast/female-{a}-averagemuscle-averageweight-{c}-averagefirmness'] = k * wc
    return {k: v for k, v in r.items() if v > 1e-4 and k in MN}   # a few are empty by design

def _find(n):
    if n in MN: return [n]
    c = [k for k in MN if k.split('/')[-1] == n] or [k for k in MN if k.split('/')[-1] in ('l-' + n, 'r-' + n)] or [k for k in MN if n in k]
    assert c, n; return c[:2] if len(c) <= 2 else [min(c, key=len)]
def morph(w):
    d = np.zeros((NV, 3))
    for n, k in w.items():
        for f in (_find(n) if n not in MN else [n]) if k else []: i = MN[f]; a, b = MS[i], MS[i + 1]; np.add.at(d, MI[a:b], MD[a:b] * (k * 1e-4))
    return d
def joints(V): s, v = D['jstart'], D['jverts']; c = np.concatenate([[[0, 0, 0]], np.cumsum(V[v], 0)]); return (c[s[1:]] - c[s[:-1]]) / (s[1:] - s[:-1])[:, None]

# which actor joint drives each of the 163 bones
def _drive():
    r = {}
    for n in BN:
        S = n[-1] if n[-2:] in ('.L', '.R') else ''; b = n[:-2] if S else n
        if b in ('root', 'pelvis'): j = ('hips', None, 0)
        elif b == 'spine05': j = ('hips', 'low', .5)
        elif b == 'spine04': j = ('low', None, 0)
        elif b == 'spine03': j = ('mid', None, 0)
        elif b in ('spine02', 'spine01', 'breast'): j = ('chest', None, 0)
        elif b == 'neck01': j = ('neck', None, 0)
        elif b == 'neck02': j = ('neck', 'head', .33)
        elif b == 'neck03': j = ('neck', 'head', .66)
        elif b == 'clavicle': j = ('clav' + S, None, 0)
        elif b == 'shoulder01': j = ('clav' + S, None, 0)
        elif b in ('upperarm01', 'upperarm02'): j = ('arm' + S, None, 0)
        elif b in ('lowerarm01', 'lowerarm02'): j = ('fore' + S, None, 0)
        elif b in ('wrist',) or b.startswith(('metacarpal', 'finger')): j = ('hand' + S, None, 0)
        elif b.startswith('upperleg'): j = ('leg' + S, None, 0)
        elif b.startswith('lowerleg'): j = ('shin' + S, None, 0)
        elif b == 'foot': j = ('foot' + S, None, 0)
        elif b.startswith('toe'): j = ('toe' + S, None, 0)
        else: j = ('head', None, 0)
        r[BN[n]] = j
    return r
DRV = _drive(); D1 = np.array([I[DRV[b][0]] for b in range(NB)]); FACEB = [b for b in range(NB) if DRV[b][0] == 'head' and b != BN['head']]
ANCH = dict(hips='root', low='spine04', mid='spine03', chest='spine02', neck='neck01', head='head', clavL='clavicle.L', armL='upperarm01.L', foreL='lowerarm01.L', handL='wrist.L', clavR='clavicle.R', armR='upperarm01.R', foreR='lowerarm01.R', handR='wrist.R', legL='upperleg01.L', shinL='lowerleg01.L', footL='foot.L', toeL='toe1-1.L', legR='upperleg01.R', shinR='lowerleg01.R', footR='foot.R', toeR='toe1-1.R')
def fr(a, b): a = a / np.linalg.norm(a); b = b - a * (a @ b); b = b / np.linalg.norm(b); return np.stack([a, b, np.cross(a, b)], 1)

def relief(V, k, sex):
    """what the chisel does: every muscle stands out from its neighbours and the limb keeps its size"""
    q = quads('body'); vi = np.unique(q); mp = np.full(len(V), -1); mp[vi] = np.arange(len(vi)); T = tris(mp[q]); X = V[vi]; r = np.ones(NB); r[[b for b in range(NB) if DRV[b][0].startswith(('head', 'neck', 'hand', 'foot', 'toe'))]] = 0
    if sex < .5: r[[BN[n] for n in BN if n.startswith('breast')]] = -3
    w = np.clip((r[D['wi'][vi]] * D['ww'][vi]).sum(1), 0, 1); w = laplace(w[:, None], T, 6, .5)[:, 0]; N = np.asarray(normals(f4(X), i4(T)), float); d = ((X - laplace(X, T, 26, .5)) * N).sum(1); d = np.clip(d - laplace(d[:, None], T, 90, .5)[:, 0], -.0075, .0095); V = V.copy(); V[vi] = X + N * (k * d * w)[:, None]; return V
class Body:
    def __init__(s, sex=1., age=.5, muscle=.5, weight=.5, height=.5, ideal=.5, race=(0, 0, 1), cup=.5, morphs=None, head=1., hands=1., scale=1., neck=1., legs=1., shoulders=0., sculpt=0.):
        V = D['V'].astype(float) + morph({**macro(sex, age, muscle, weight, height, ideal, race, cup), **(morphs or {})}); wi, ww = D['wi'], D['ww']; HB = np.zeros(NB); HB[[b for b in range(NB) if DRV[b][0] == 'head']] = 1; HB[BN['neck03']] = .55; HB[BN['neck02']] = .2
        def region(names, k, about):
            r = np.zeros(NB); r[names] = 1; w = (r[wi] * ww).sum(1)[:, None]; return w * (k - 1) * (V - about)
        s.regions = {}; J0 = joints(V); hd = J0[D['head']]
        if head != 1: w = (HB[wi] * ww).sum(1)[:, None]; w = np.maximum(w, 0); c = hd[BN['head']] + [0, .0, 0]; V = V + w * (head - 1) * (V - c)
        J0 = joints(V); hd = J0[D['head']]
        if hands != 1:
            for S in 'LR': V = V + region([b for b in range(NB) if DRV[b][0] == 'hand' + S], hands, hd[BN['wrist.' + S]])
        if shoulders:
            for S, g in (('L', 1), ('R', -1)): r = np.zeros(NB); r[[b for b in range(NB) if DRV[b][0] in ('arm' + S, 'fore' + S, 'hand' + S)]] = 1; r[BN['shoulder01.' + S]] = .9; r[BN['clavicle.' + S]] = .4; V = V + (r[wi] * ww).sum(1)[:, None] * np.array([g * shoulders, 0, 0])
        if legs != 1:
            hy = joints(V)[D['head'][BN['upperleg01.L']], 1]; w = np.clip((hy + .02 - V[:, 1]) / .12, 0, 1); V[:, 1] = np.where(V[:, 1] < hy, hy + (V[:, 1] - hy) * legs, V[:, 1])
        if sculpt: V = relief(V, sculpt, sex)
        V *= scale; bv = np.unique(quads('body')); V[:, 1] -= V[bv, 1].min(); V[:, 2] -= joints(V)[D['head'][BN['root']], 2]; s.V = V; s.J = joints(V); s.h = s.J[D['head']]; s.t = s.J[D['tail']]; s.height = V[bv, 1].max(); s._align()
    def _align(s):
        h = s.h; g = lambda n: h[BN[n]]; A = {j: ID for j in J}
        for S, x in (('L', 1.), ('R', -1.)):
            X = np.array([x, 0, 0]); A['arm' + S] = qv(g('lowerarm01.' + S) - g('upperarm01.' + S), X); A['fore' + S] = qv(g('wrist.' + S) - g('lowerarm01.' + S), X)
            k = g('finger3-1.' + S) - g('wrist.' + S); ac = g('finger2-1.' + S) - g('finger5-1.' + S); A['hand' + S] = matq(fr(X, np.array([0, 0, 1.])) @ fr(k, ac).T); A['leg' + S] = qv(g('lowerleg01.' + S) - g('upperleg01.' + S), [0, -1, 0]); A['shin' + S] = qv(g('foot.' + S) - g('lowerleg01.' + S), [0, -1, 0])
            f = g('toe1-1.' + S) + g('toe5-1.' + S) if 'toe5-1.' + S in BN else 2 * g('toe1-1.' + S); f = f / 2 - g('foot.' + S); f[1] = 0; A['foot' + S] = qv(f, [0, 0, 1]); A['toe' + S] = A['foot' + S]
        s.A = np.array([A[j] for j in J]); an = np.array([h[BN[ANCH[j]]] for j in J]); s.an = an; s.off = np.zeros((NJ, 3))
        for j in range(1, NJ): s.off[j] = qr(s.A[PA[j]], an[j] - an[PA[j]])
        s.leg = np.linalg.norm(s.off[I['shinL']]) + np.linalg.norm(s.off[I['footL']]); s.arm = np.linalg.norm(s.off[I['foreL']]) + np.linalg.norm(s.off[I['handL']]); s.midhip = (s.off[I['legL']] + s.off[I['legR']]) / 2; s.ankle = an[I['footL'], 1]
        s.rest = np.tile(ID, (NJ, 1)); s.stand = np.array([0, s.leg + s.ankle - s.midhip[1], 0]) + [0, 0, 0]
    # ---- the pose becomes 163 bone matrices, for one drawing or for a whole take
    def bones(s, q, p, face=None, fingers=None, Gx=None):
        """q (..., 22, 4) local rotations, p (..., 3) root; face and fingers: {bone: quat (..., 4)}. -> (..., 163, 3, 4)"""
        q, p = np.asarray(q, float), np.asarray(p, float); G, X = fk(q, p, s.off); GA = qm(G, s.A); Rb = GA[..., D1, :].copy()
        def mixb(n, a, c, k): Rb[..., BN[n], :] = slerp(G[..., I[a], :], G[..., I[c], :], k)
        mixb('spine05', 'hips', 'low', .5); mixb('neck02', 'neck', 'head', .33); mixb('neck03', 'neck', 'head', .66)
        for S, x in (('L', 1.), ('R', -1.)):
            ax = np.array([x, 0, 0]); a_, f_, c_, h_, l_ = (I[n + S] for n in ('arm', 'fore', 'clav', 'hand', 'leg')); sw, tw = swing_twist(q[..., a_, :], ax); Rb[..., BN['upperarm01.' + S], :] = qm(qm(G[..., c_, :], qm(sw, powq(tw, .45))), s.A[a_]); Rb[..., BN['shoulder01.' + S], :] = qm(G[..., c_, :], powq(sw, .22))
            _, th = swing_twist(q[..., h_, :], ax); Rb[..., BN['lowerarm02.' + S], :] = qm(qm(G[..., f_, :], powq(th, .6)), s.A[f_]); Rb[..., BN['lowerarm01.' + S], :] = qm(qm(G[..., f_, :], powq(th, .12)), s.A[f_])
            sw, tw = swing_twist(q[..., l_, :], np.array([0, -1., 0])); Rb[..., BN['upperleg01.' + S], :] = qm(qm(G[..., 0, :], qm(sw, powq(tw, .5))), s.A[l_])
        loc = {**(fingers or {}), **(face or {})}; ex = {}; Rf = Rb.copy(); Xb = np.empty((*q.shape[:-2], NB, 3)); dh = s.h - np.where(BP[:, None] >= 0, s.h[np.maximum(BP, 0)], s.h[0])
        for b in range(NB):
            a = BP[b]
            if a >= 0 and D1[b] == D1[a] and (a in ex or b in loc): Rf[..., b, :] = qm(qm(Rf[..., a, :], qc(Rb[..., a, :])), Rb[..., b, :]); ex[b] = 1
            if b in loc: Rf[..., b, :] = qm(Rf[..., b, :], loc[b]); ex[b] = 1
            Xb[..., b, :] = X[..., _AN[b], :] if b in _AN else p + qr(G[..., 0, :], dh[b]) if a < 0 else Xb[..., a, :] + qr(Rf[..., a, :], dh[b]) # joints stay exactly where the skeleton has them: a hand touches what it touches
        for S, x in (('L', 1.), ('R', -1.)): # an arm that hangs: the cap of the shoulder slides down over the joint, it does not turn with the arm
            ax = np.array([x, 0, 0]); a_, c_ = I['arm' + S], I['clav' + S]; b = BN['upperarm01.' + S]; sw, tw = swing_twist(q[..., a_, :], ax); e = np.arcsin(np.clip(qr(sw, ax)[..., 1], -1, 1)) - np.arcsin(np.clip(qr(s.A[a_], ax)[1], -1, 1)); k = np.clip(-e / .62, 0, 1); k = k * k * (3 - 2 * k); r_ = qm(qm(sw, powq(tw, .45)), s.A[a_])
            Rf[..., b, :] = qm(G[..., c_, :], slerp(r_, np.broadcast_to(ID, r_.shape), .50 * k)); Xb[..., b, :] += qr(G[..., c_, :], np.stack([-x * .004 * k, -.008 * k, 0 * k], -1) * (s.height / 1.75))
        R3 = qmat(Rf); M = np.empty((*q.shape[:-2], NB, 3, 4), 'f4'); M[..., :3] = R3; M[..., 3] = Xb - np.einsum('...bij,bj->...bi', R3, s.h); s.G, s.X, s.Rf, s.Xb = G, X, Rf, Xb; return np.ascontiguousarray(M)

_AN = {BN[v]: I[k] for k, v in ANCH.items() if v in BN and k != 'hips'}
_wi8 = i4(D['wi']); _ww = f4(D['ww'])
def flow(b, vi):
    """a coordinate that runs along the limbs: contour lines and folds follow it"""
    d = b.t - b.h; L_ = np.maximum(1e-6, np.linalg.norm(d, axis=1)); d = d / L_[:, None]; st = np.zeros(NB)
    for i in range(NB):
        a = BP[i]
        if a >= 0: st[i] = st[a] + (b.h[i] - b.h[a]) @ d[a]
    for i in range(NB):
        if DRV[i][0] == 'head': d[i] = d[BN['head']]; st[i] = st[BN['head']] + (b.h[i] - b.h[BN['head']]) @ d[i]
    v = b.V[vi]; w = D['ww'][vi]; k = D['wi'][vi]; c = np.zeros(len(vi)); 
    for q in range(k.shape[1]): c += w[:, q] * (st[k[:, q]] + ((v - b.h[k[:, q]]) * d[k[:, q]]).sum(1))
    return c
@memo
def laplace(P_, T, n, k=.5, w=None):
    e = np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0); m = len(P_); deg = np.bincount(e.ravel(), minlength=m).astype(float); X = np.asarray(P_, float).copy(); kk = k if w is None else (k * w)[:, None]
    for _ in range(int(n)):
        s = np.empty_like(X)
        for c in range(X.shape[1]): s[:, c] = np.bincount(e[:, 0], X[e[:, 1], c], m) + np.bincount(e[:, 1], X[e[:, 0], c], m)
        X += kk * (s / np.maximum(1, deg)[:, None] - X)
    return X
@memo
def cavity(P_, N, T, n=1):
    e = np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0); d = P_[e[:, 1]] - P_[e[:, 0]]; l = np.maximum(1e-6, np.linalg.norm(d, axis=1)); m = len(P_); a = (N[e[:, 0]] * d).sum(1) / l; b = -(N[e[:, 1]] * d).sum(1) / l; c = np.bincount(e[:, 0], a, m) + np.bincount(e[:, 1], b, m); deg = np.maximum(1, np.bincount(e.ravel(), minlength=m)); c = (c / deg)[:, None]
    return laplace(c, T, n)[:, 0]

class Part:
    """a piece of a character: rest mesh + bones that move it"""
    def __init__(s, mesh, wi, ww, vi=None): s.m, s.wi, s.ww, s.vi = mesh, i4(wi), f4(ww), vi
    folds = bordo = None
    def pose(s, M):
        p, n = skin(s.m.P, s.m.N, s.wi, s.ww, M); m = Mesh.__new__(Mesh); A = s.m.A if s.folds is None else drape(p, n, s.m.R, s.m.A, s.m.T, s.folds); m.P, m.N, m.T, m.R, m.A, m.G = p, n, s.m.T, s.m.R, A, s.m.G; return m
def part(b, q, soft=0, normal_soft=0, face=None):
    """cut a part of the body out of its quads. soft: how much the shading forgets small anatomy"""
    vi = np.unique(q); mp = np.full(NV, -1); mp[vi] = np.arange(len(vi)); T = tri2(mp[q]); X = b.V[vi]
    if soft: X = laplace(X, T, soft)
    N = normals(f4(X), i4(T)); cv = cavity(X, N, T)
    if normal_soft: N2 = normals(f4(laplace(X, T, normal_soft)), i4(T)); w = np.ones(len(vi)) if face is None else face[vi]; N = N * (1 - w[:, None]) + N2 * w[:, None]; N /= np.linalg.norm(N, axis=1, keepdims=True)
    A = np.zeros((len(vi), 8), 'f4'); A[:, 0] = flow(b, vi); A[:, 2] = 1; A[:, 3] = 0; A[:, 4:7] = 1; m = Mesh(X, T, N, X, A); m.cav = cv; return Part(m, _wi8[vi], _ww[vi], vi)

# ---------------------------------------------------------------- finer skin: one step of Catmull-Clark, attributes included
class Sub:
    """subdivision as a recipe: applies to positions, weights, anything"""
    def __init__(s, q, n):
        q = np.asarray(q); m = len(q); E = np.stack([q, np.roll(q, -1, 1)], 2).reshape(-1, 2); S = np.sort(E, 1); u, inv = np.unique(S, axis=0, return_inverse=True); inv = inv.ravel(); ne = len(u); s.q, s.n, s.m, s.u, s.ne = q, n, m, u, ne; s.fe = inv.reshape(m, 4); cnt = np.bincount(inv, minlength=ne); s.bd = cnt == 1; s.ef = [np.repeat(np.arange(m), 4), inv, cnt]
        bv = np.zeros(n, bool); bv[u[s.bd].ravel()] = True; s.bv = bv; s.val = np.maximum(1, np.bincount(u.ravel(), minlength=n)); s.fv = np.maximum(1, np.bincount(q.ravel(), minlength=n)); k = n + ne; f = n + ne + np.arange(m); e = n + s.fe; s.Q = np.stack([np.stack([q[:, i], e[:, i], f, e[:, i - 1]], 1) for i in range(4)], 1).reshape(-1, 4); s.N = n + ne + m
    def linear(s, X): X = np.asarray(X, float); return np.concatenate([X, X[s.u].mean(1), X[s.q].mean(1)])
    def smooth(s, X):
        X = np.asarray(X, float); F_ = X[s.q].mean(1); M_ = X[s.u].mean(1); d = X.shape[1]; add = lambda i, v, n: np.stack([np.bincount(i, v[:, c], n) for c in range(d)], 1); Ef = add(s.ef[1], F_[s.ef[0]], s.ne) / s.ef[2][:, None]; Ep = np.where(s.bd[:, None], M_, (M_ + Ef) / 2)
        Fv = add(s.q.ravel(), np.repeat(F_, 4, 0), s.n) / s.fv[:, None]; R_ = add(s.u.ravel(), np.repeat(M_, 2, 0), s.n) / s.val[:, None]; v = s.val[:, None]; Vp = (Fv + 2 * R_ + (v - 3) * X) / v; bm = add(s.u[s.bd].ravel(), np.repeat(M_[s.bd], 2, 0), s.n) / np.maximum(1, np.bincount(s.u[s.bd].ravel(), minlength=s.n))[:, None] if s.bd.any() else X; Vp = np.where(s.bv[:, None], (X + bm) / 2, Vp); return np.concatenate([Vp, Ep, F_])
def packw(W, K=6): i = np.argsort(-W, 1)[:, :K]; w = np.take_along_axis(W, i, 1); w[w < .004] = 0; return i4(i), f4(w / np.maximum(1e-9, w.sum(1, keepdims=True)))
def unpackw(wi, ww): W = np.zeros((len(wi), NB), 'f4'); np.put_along_axis(W, np.asarray(wi, int), 0, 1); r = np.arange(len(wi))[:, None]; np.add.at(W, (np.broadcast_to(r, wi.shape), wi), ww); return W
