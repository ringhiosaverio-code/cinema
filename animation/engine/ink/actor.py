"""An actor: body, skin, face, hair and clothes that move together."""
import numpy as np
from scipy.spatial import cKDTree
from .core import *; from .body import *; from .rig import *; from . import face as Fc, hair as Hr
from .face import MAP, SKQ, SKV, SUB, FT_, ISHEAD, LIPS, HAIRM, BEARD, LN, LIDU, LIDL, units, blend, MOOD, ss
_W = packw(SUB.linear(unpackw(D['wi'][SKV], D['ww'][SKV]))); _E = {k: np.unique(quads(f'helper-{k}-eye')) for k in 'lr'}
HEADONLY = lambda p, k=BN['head']: (np.full((len(p), 1), k, 'i4'), np.ones((len(p), 1), 'f4'))
def lum(c): return .3 * c[0] + .59 * c[1] + .11 * c[2]
def mul(c, k): return tuple(min(1, x * k) for x in c)
def mixc(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))

DEFM = {} # what every face has a little of: open eyes, a brow that does not hang over them, full cheeks, a round chin (filled in by cast.py)
OPP = lambda q: q.replace('-incr', '-dEcr').replace('-decr', '-incr').replace('-dEcr', '-decr') if ('-incr' in q or '-decr' in q) else q.replace('backward', 'fOrward').replace('forward', 'backward').replace('fOrward', 'forward')
from .volti import FACES, BUILD, WHO
class Actor:
    def __init__(s, name, body, skin='#d9a184', lips=None, eyes='#5a7f9c', hair='#4a3526', brow=1., browc=None, stubble=0., wear=None, hairdo=None, lines=None, soft=.45, scars=(), browp=None, lidw=1., scalp=True, detail=True, seed=1, blush=.35, masked=False):
        F_ = FACES.get(name); s.rest = F_['rest'] if F_ else None
        if F_: face_ = lambda q: q.split('/')[-1].replace('l-', '', 1).replace('r-', '', 1).split('-')[0] in ('head', 'forehead', 'eye', 'eyebrows', 'cheek', 'chin', 'mouth', 'nose') and 'neck' not in q; body = dict(body, morphs={**{q: v for q, v in (body.get('morphs') or {}).items() if not face_(q)}, **F_['morphs']}); browp = F_['browp'] if browp is None or name in ('tony', 'stark') else browp; brow = F_['brow'] if brow else brow
        pt_ = (F_ or {}).get('paint') or {}; blush = pt_.get('blush', blush); lips = pt_.get('lips') or lips; lidw = pt_.get('lidw', lidw)
        s.sculpt = 0; s.old = 1.; s.kid = False
        if isinstance(body, dict):
            s.old = float(np.clip((body.get('age', .5) - .5) / .14, 0, 1)) * .65 + .35; s.kid = body.get('age', .5) < .30
            if name in WHO: B_ = BUILD[WHO[name]]; m0 = body.get('morphs') or {}; s.sculpt = B_[0]['sculpt']; body = dict({k_: v_ for k_, v_ in body.items() if k_ not in ('shoulders',)}, **B_[0], morphs={**B_[1], **{q: v for q, v in m0.items() if OPP(q) not in B_[1] or q in B_[1]}})
        if isinstance(body, dict): m0 = body.get('morphs') or {}; body = dict(body, morphs={**{q: v for q, v in DEFM.items() if q not in m0 and OPP(q) not in m0}, **m0})
        s.name = name; s.b = b = body if isinstance(body, Body) else Body(**body); s.rng = np.random.default_rng(seed); sk = hexc(skin); s.skinc = sk; hc = hexc(hair) if hair else None; s.hairc = hc
        X = SUB.smooth(b.V[SKV]); T = FT_; N = normals(f4(X), i4(T)); N2 = normals(f4(laplace(X, T, 10, .5)), i4(T)); hw = (soft * (ISHEAD > .3) + soft * .5 * (ISHEAD <= .3)) * (1 - .55 * np.exp(-((MAP[:, 0] / 17) ** 2 + ((MAP[:, 1] + 1) / 15) ** 2)) * (ISHEAD > .5)); N = Hr.nz(N * (1 - hw[:, None]) + N2 * hw[:, None])
        # sockets and cheeks take the light like the front of a face, not like holes in it
        ax_, y_, z_ = np.abs(MAP[:, 0]), MAP[:, 1], MAP[:, 2]; s.full = e_ = (ISHEAD > .5) * ss(6, 28, z_) * np.maximum(np.exp(-((ax_ - 31) / 27) ** 2 - ((y_ - 34) / 21) ** 2), .7 * np.exp(-((ax_ - 40) / 22) ** 2 - ((y_ + 10) / 26) ** 2)); TH = T[(ISHEAD[T] > .3).all(1)]; NF = normals(f4(laplace(X, TH, 130, .6)), i4(T)); N = Hr.nz(N * (1 - .85 * e_[:, None]) + NF * .85 * e_[:, None]); s.X, s.N = X, N; cv = cavity(X, N, T, 2)
        A = np.zeros((len(X), 8), 'f4'); A[:, 0] = SUB.linear(flow(b, SKV)[:, None])[:, 0]; a = ao(X, N, T, 80, 640, .003); s.ao = a; A[:, 2] = np.maximum(ss(.05, .75, a), np.clip(s.full * 1.5, 0, 1) * .84); A[:, 3] = ss(.10, .34, cv) * .6 * (ISHEAD < .4); A[:, 4:7] = 1; A[:, 7] = LIPS
        # blood under the skin: cheeks, nose, ears, knuckles
        cheek = np.exp(-(((np.abs(MAP[:, 0]) - 42) / 15) ** 2 + ((MAP[:, 1] - 6) / 12) ** 2)) * (MAP[:, 2] > 40) + .8 * np.exp(-((MAP[:, 0] / 11) ** 2 + ((MAP[:, 1] + 3) / 10) ** 2)) * (MAP[:, 2] > 90); A[:, 7] = np.maximum(A[:, 7], cheek * blush * (ISHEAD > .5))
        if hc and scalp: m = ss(-3, 3, HAIRM)[:, None]; A[:, 4:7] = A[:, 4:7] * (1 - m) + np.array([h / max(.05, c) for h, c in zip(mul(hc, .55), sk)]) * m; s.hairmask = m[:, 0]
        if stubble: m = ss(0, 7, BEARD) * stubble * (1 - LIPS); A[:, 7] = np.where(m > .02, -m, A[:, 7])
        man = (body if isinstance(body, dict) else {}).get('sex', 1) > .5; s.wing = pt_.get('wing', .2 if man else .45); s.lipc = hexc(lips) if lips else mixc(sk, (.72 * sk[0] + .06, .36 * sk[1] + .02, .36 * sk[2] + .03), .30 if man else .55); s.skin = mat('skin', sk, s.lipc, mixc(sk, mul(hc or (.25, .2, .2), .8), .62), gloss=0., **(dict(black=-.55) if s.kid else {})) # a child's face is drawn with less ink
        s.hide = np.zeros(len(X), bool); s.parts = []; s.hairparts = []; s.stk = []; s.eyec = hexc(eyes); s.seed = seed; s.wear_ = wear; s.extra = []
        br = Fc.BROWP.copy() if browp is None else np.asarray(browp, float); s.brow = Fc.both(br, Fc.BROWW * brow); s.browc = hexc(browc) if browc else mul(hc or (.2, .15, .12), .42); yb = float(np.dot(s.browc, (.3, .59, .11))); s.browc = mul(s.browc, .165 / yb) if .165 < yb < .52 else s.browc; # a drawn line is not lit: a fair brow has to be darker than the skin in shadow
        s.lines = {'crease': 1, 'wing': 1, 'nostril': 1, 'under': 1, **(lines or {})}; s.lidw = lidw; s.masked = masked; s.scars = [Fc.Line(*c[:2]) if not isinstance(c, Fc.Line) else c for c in scars]
        s.eyes = {k: Part(Mesh(b.V[v], tri2(np.searchsorted(v, quads(f'helper-{k}-eye')))), D['wi'][v], D['ww'][v]) for k, v in _E.items()}; s.eyec0 = {k: b.V[v].mean(0) for k, v in _E.items()}; s.eyer = {k: float(np.linalg.norm(b.V[v] - s.eyec0[k], axis=1).mean()) for k, v in _E.items()}
        s.mouth = [(Part(Mesh(b.V[v], tri2(np.searchsorted(v, quads(g)))), D['wi'][v], D['ww'][v]), m) for g, m in (('helper-upper-teeth', mat('flat', '#efe9dc', black=-3, line=.5)), ('helper-lower-teeth', mat('flat', '#e2dacb', black=-3, line=.5)), ('helper-tongue', mat('flat', '#a8484a', black=-1, line=.6))) for v in [np.unique(quads(g))]]
        if s.kid: # milk teeth: smaller and further in, or they come out through the lower lip when a child laughs
            for (pt, _), (k, dz, dy) in zip(s.mouth, ((.90, -.0025, .0010), (.80, -.0075, -.0010), (.90, -.0040, 0.))): P0 = np.asarray(pt.m.P, float); c = P0.mean(0); pt.m.P = f4(c + (P0 - c) * k + [0, dy, dz])
        hd = np.concatenate([b.V[LIDU[0]], b.V[LIDU[1]], b.V[LIDL[0]], b.V[LIDL[1]]]); ids = np.array(LIDU[0] + LIDU[1] + LIDL[0] + LIDL[1]); s.lid = (f4(hd), i4(D['wi'][ids]), f4(D['ww'][ids])); s.surf = (cKDTree(X[ISHEAD > .2]), X[ISHEAD > .2], N[ISHEAD > .2]); s.hatN = N; s.A = A
        if hairdo: hairdo(s)
        if wear: wear(s)
        s.finish()
        # inside of the mouth: anything seen between the lips is dark
        s.fing = {}
    def finish(s):
        from scipy.spatial import cKDTree
        for p in s.parts: # skin that lies under a garment, away from its hems, is never drawn: it cannot come through when the body bends
            g = p[0]
            if getattr(g, 'bordo', None) is None or not len(g.bordo): continue
            R1, N1 = g.m.R[:g.n0], g.m.N[:g.n0]; d_, i_ = cKDTree(R1).query(s.X, distance_upper_bound=.030); q = np.isfinite(d_); ins = np.zeros(len(s.X), bool); ins[q] = ((s.X[q] - R1[i_[q]]) * N1[i_[q]]).sum(1) < -.001; s.hide |= ins & (cKDTree(g.bordo).query(s.X)[0] > .035)
        keep = ~s.hide[FT_].all(1); T_ = FT_[keep]
        if len(T_) < len(FT_): # crumbs of skin left alone under the clothes: nobody must ever see them come through
            from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
            g = coo_matrix((np.ones(len(T_) * 2), (np.r_[T_[:, 0], T_[:, 1]], np.r_[T_[:, 1], T_[:, 2]])), shape=(len(s.X),) * 2); lab = connected_components(g, False)[1][T_[:, 0]]; keep[np.nonzero(keep)[0][np.bincount(lab)[lab] < 90]] = False
        s.body = Part(Mesh(s.X, FT_[keep], s.N, s.X, s.A), *_W); return s
    def add(s, mesh, wi, ww, m, oid=0, **k): s.parts.append((Part(mesh, wi, ww), m, oid, k)); return s
    def onhead(s, mesh, m, oid=1, bone='head'): s.parts.append((Part(mesh, *HEADONLY(mesh.P, BN[bone])), m, oid, {})); return s
    # ---- a take: everything that can be known before drawing
    def plan(s, q, p, face=None, gaze=None, blink=0., fingers=None):
        """q (T, 22, 4), p (T, 3); face {unit: amount (T,)}; gaze (T, 3) or None; blink (T,); fingers {bone: (T, 4) or (4,)}"""
        b = s.b; q = np.asarray(q, float); p = np.asarray(p, float); u = dict(face or {}); r_ = getattr(s, 'rest', None); u.update({k_: u.get(k_, 0) + v_ * r_[1] for k_, v_ in Fc.MOOD[r_[0]].items()} if r_ else {}); G, X = fk(q, p, b.off); T_ = len(q); hq = G[:, I['head']]; hx = X[:, I['head']]; g = {}; pit = np.zeros(T_); al = np.zeros(T_)
        for k in 'lr':
            c = hx + qr(hq, s.eyec0[k] - b.h[BN['head']]); d = qr(qc(hq), Hr.nz(np.asarray(gaze, float) - c)) if gaze is not None else np.tile([0, 0, 1.], (T_, 1)); d = d[:, :2] / np.maximum(d[:, 2:], .30); e_ = np.maximum(1, np.hypot(d[:, 0] / .44, d[:, 1] / np.where(d[:, 1] > 0, .17, .27))); d = np.c_[d / e_[:, None], np.ones(T_)]; pit += d[:, 1] / 2; d[:, 1] -= .10; g[k] = qr(hq, Hr.nz(d))   # past these the iris would go under the lids: the head must turn
        u = blend((u, 1), (Fc.LR('UpperLidClosed', np.minimum(.30, np.maximum(0, -pit * 1.1))), 1), (Fc.LR('UpperLidOpen', np.minimum(.45, np.maximum(0, pit * 2.4))), 1)); u = {k: v + al for k, v in u.items()}; bl = np.clip(np.asarray(blink, float) + al, 0, 1)
        for S in ('Left', 'Right'): c = u[f'{S}UpperLidClosed']; u[f'{S}UpperLidClosed'] = c + (1.12 - c) * bl; u[f'{S}UpperLidOpen'] = u[f'{S}UpperLidOpen'] * (1 - bl)
        M = b.bones(q, p, units(u), fingers or s.fing); return dict(M=M, u=u, g=g, hq=hq, hx=hx, bl=bl, G=G, X=X, T=T_)
    def draw(s, pg, q, p, face=None, gaze=None, blink=0., fingers=None, oid=None, flags=0, eyemat=None, **k): return s.ink(pg, s.plan(np.asarray(q)[None], np.asarray(p)[None], face, None if gaze is None else np.asarray(gaze, float)[None], blink, fingers), 0, oid, flags, eyemat)
    def dietro(s, d, m, fwd, up, hx):
        """teeth stay behind the lips: when a laugh pulls the skin back over them, they give way"""
        if getattr(s, 'boc', None) is None: r = s.body.m; c = np.asarray(s.mouth[0][0].m.P, float).mean(0); s.boc = np.nonzero((np.abs(np.asarray(r.P, float) - c) < [.050, .050, .070]).all(1) & (np.asarray(r.N)[:, 2] > .05) & (np.asarray(r.P)[:, 2] > c[2] - .012))[0]
        if not len(s.boc): return d
        F = np.stack([np.cross(up, fwd), up, fwd], 1); Q = (np.asarray(m.P[s.boc], float) - hx) @ F; Q = Q[(np.asarray(m.N[s.boc], float) @ fwd) > .15]
        if len(Q) < 4: return d
        T = (np.asarray(d.P, float) - hx) @ F; k, i = cKDTree(Q[:, :2]).query(T[:, :2], k=3, distance_upper_bound=.0048); ok = np.isfinite(k).all(1); v = np.where(ok, T[:, 2] - Q[np.minimum(i, len(Q) - 1), 2].min(1) + .0016, 0.); v = np.clip(v, 0, .030); d.P = f4(np.asarray(d.P, float) - v[:, None] * fwd); return d
    def ciocche(s, d, m, pt, sh):
        """long hair and the neck, when the head turns: a lock lies on the skin; if it goes deep it stays behind, and does not come out again at the throat"""
        n, k, q = sh; X = np.asarray(d.P, float).reshape(n, k, q, 3)
        if getattr(s, 'gola', None) is None: r = np.asarray(s.body.m.P, float); h = s.b.h[BN['head']]; s.gola = np.nonzero((r[:, 1] < h[1] + .13) & (r[:, 1] > h[1] - .34) & (np.abs(r[:, 0]) < .23))[0]
        if not hasattr(pt, 'bassi'): pt.bassi = np.asarray(pt.m.P, float).reshape(n, k, q, 3).mean(2)[..., 1] < s.b.h[BN['head']][1] + .10; pt.bassi[:, :1] = False
        lo = pt.bassi; C = X.mean(2); P_, N_ = np.asarray(m.P[s.gola], float), np.asarray(m.N[s.gola], float); e, i = cKDTree(P_).query(C[lo], distance_upper_bound=.085); ok = np.isfinite(e); i = np.minimum(i, len(P_) - 1); u = np.where(ok, -((C[lo] - P_[i]) * N_[i]).sum(1), -1.); dep = np.full((n, k), -1.); dep[lo] = u; V = np.zeros((n, k, 3)); V[lo] = N_[i]
        V *= np.where(dep > -.0020, np.minimum(dep + .0020, .012), 0.)[..., None]; X = X + V[:, :, None]; giu = dep > .010
        lung = lo[:, 1:] & (np.linalg.norm(np.diff(C, axis=1), axis=2) > .022); A_, B_ = C[:, :-1][lung], C[:, 1:][lung] # a long step of the lock may cross the neck between two rings
        if len(A_): S = np.concatenate([A_ + (B_ - A_) * t for t in (.25, .5, .75)]); e, i = cKDTree(P_).query(S, distance_upper_bound=.085); ok = np.isfinite(e); i = np.minimum(i, len(P_) - 1); u = np.where(ok, -((S - P_[i]) * N_[i]).sum(1), -1.).reshape(3, -1).max(0); g = np.zeros(lung.shape, bool); g[lung] = u > .005; giu[:, 1:] |= g; C = np.where((np.pad(g, ((0, 0), (1, 0))))[..., None], np.pad(C, ((0, 0), (1, 0), (0, 0)), mode='edge')[:, :-1], C)
        hit = giu.any(1)
        if hit.any():
            j = np.where(hit, np.argmax(giu, 1), k); c0 = C[np.arange(n), np.minimum(j, k - 1)]; via = np.arange(k)[None] >= j[:, None]; X = np.where(via[..., None, None], c0[:, None, None], X)
        d.P = f4(X.reshape(-1, 3)); return d
    # ---- one drawing
    def ink(s, pg, pl, i, oid=None, flags=0, eyemat=None, skin_=None):
        M = pl['M'][i]; u = {k: float(v[i]) for k, v in pl['u'].items()}; bl = float(pl['bl'][i]); g = {k: v[i] for k, v in pl['g'].items()}; hq = pl['hq'][i]; hx = pl['hx'][i]; oid = pg.newid() if oid is None else oid; s.M = M; s.b.X, s.b.G = pl['X'][i], pl['G'][i]; sm = skin_ or s.skin; dist = float(np.linalg.norm(hx - pg.eye)); px = dist / pg.f * (pg.W / 1920); m = s.body.pose(M); m.N = m.N.copy()
        pg.draw(m, sm, oid=oid, flags=flags); s.P = m.P
        fwd = qr(hq, [0, 0, 1.]); up = qr(hq, [0, 1., 0]); face_on = (pg.eye - hx) @ fwd > -.12
        blind = getattr(s, 'blind', False)
        if face_on and dist < 60 and not (blind and s.masked):
            for k, S in (('l', 'Left'), ('r', 'Right')) if not blind else ():
                e = s.eyes[k].pose(M); c = e.P.mean(0); r = s.eyer[k]; x_ = getattr(s, 'eyefx', {}); em = eyemat(k) if eyemat else mat('eye', x_.get('sclera', '#efece6'), mul(s.eyec, 1.25), mul(s.eyec, .8), mul(s.eyec, .22), p=(*c, r, *g[k], x_.get('iris', .40), x_.get('pupil', .40), x_.get('spec', 1.), .10, *up, .45, .55), line=0, glow=x_.get('glow', 0)); pg.draw(e, em, oid=oid, flags=flags)
            if u.get('JawDrop', 0) + u.get('lowerLipDown', 0) + u.get('UpperLipUp', 0) + u.get('JawDropStretched', 0) > .08:
                for pt, mm in s.mouth: pg.draw(s.dietro(pt.pose(M), m, fwd, up, hx), mm, oid=oid, flags=flags)
            P_ = m.P; ml = lambda w, k=.5, mx=2.4: np.maximum(w, np.minimum(k * px, mx * np.maximum(w, 1e-5)))
            lp, _ = skin(s.lid[0], s.lid[0], s.lid[1], s.lid[2], M); nU, nL = len(LIDU[0]), len(LIDL[0]); wu = np.array([.35, .5, .7, .95, 1.15, 1.25, 1.3, 1.3, 1.3, 1.35, 1.4, 1.4, 1.3, 1.0 * (.45 + .55 * s.wing), .6 * s.wing, .05]) / 1000 * s.lidw; wl = np.array([.05, .15, .25, .3, .35, .4, .5, .55, .6, .5, .3]) / 1000
            tow = Hr.nz(pg.eye - hx) * .0008
            if not blind: pg.stroke(lp[:nU] + tow, ml(wu, .75)); pg.stroke(lp[nU:2 * nU] + tow, ml(wu, .75)); pg.stroke(lp[2 * nU:2 * nU + nL] + tow, wl); pg.stroke(lp[2 * nU + nL:] + tow, wl)
            if not s.masked: s.facelines(pg, P_, tow, ml, u, bl)
        for pt, mt, o, k in s.parts: d = pt.pose(M); pg.draw(s.ciocche(d, m, pt, k['ciocche']) if 'ciocche' in k and dist < 9 else d, mt, oid=oid + o * 1000, flags=flags | k.get('flags', 0), tex=k.get('tex'))
        s.u, s.shut = u, bl
        for f in s.extra: f(s, pg, M, oid, flags)
        return M
    def facelines(s, pg, P_, tow, ml, u, bl):
        def ln(L_, k=1., a=1., col=None, mn=.0): pg.stroke(L_.on(P_) + tow, ml(L_.w * k, mn) if mn else L_.w * k, col=col, alpha=a)
        for L_ in s.brow: ln(L_, 1, 1, s.browc, .8)
        W = s.lines; half = getattr(s, 'half', False)                 # half: a cowl hides everything above the cheeks
        if half: W = {**W, 'crease': 0, 'under': 0, 'wing': W['wing'] * half.get('wing', 0), 'nostril': W['nostril'] * half.get('wing', 0), 'bag': 0, 'crow': 0, 'fore': 0, 'frown': 0, 'hollow': W.get('hollow', 0) * .6}; u = {k: v for k, v in u.items() if 'Brow' not in k}
        jaw = u.get('JawDrop', 0); smile = max(0, u.get('MouthLeftPullUp', 0) + u.get('MouthRightPullUp', 0)) / 2; frown = max(0, u.get('LeftBrowDown', 0) + u.get('RightBrowDown', 0)) / 2; up_ = max(0, u.get('LeftInnerBrowUp', 0) + u.get('LeftOuterBrowUp', 0) + u.get('RightOuterBrowUp', 0) + u.get('RightInnerBrowUp', 0)) / 4; sad = max(0, u.get('MouthLeftPullDown', 0) + u.get('MouthRightPullDown', 0)) / 2
        ln(LN['lipu'], 1.1, 1, None, .55); ln(LN['lipl'], .8, min(1., .15 + jaw * 3))
        for L_ in LN['crease']: ln(L_, .9 * W['crease'], .9 * (1 - bl * .5))
        for L_ in LN['wing']: ln(L_, .9 * W['wing'], .95)
        for L_ in LN['nostril']: ln(L_, .85 * W['nostril'], 1)
        ln(LN['under'], .8 * W['under'], .75)
        for key, amt in (('naso', (W.get('naso', 0) + smile * 1.1 * (.2 if s.kid else 1) + sad * .4) * s.old + u.get('NoseWrinkler', 0) * .5), ('frown', W.get('frown', 0) + frown * .95), ('bag', W.get('bag', 0)), ('crow1', W.get('crow', 0) + smile * .5 * (not half) * (not s.kid)), ('crow2', W.get('crow', 0) + smile * .5 * (not half) * (not s.kid)), ('crow3', W.get('crow', 0) * .8 + smile * .4 * (not half) * (not s.kid)), ('hollow', W.get('hollow', 0)), ('corner', W.get('corner', 0) + sad * .6)):
            if amt > .12:
                for L_ in LN[key]: ln(L_, min(1.35, .35 + amt * .8), min(1., amt * 1.3))
        fo = W.get('fore', 0) + up_ * (.15 if s.kid else .9)
        if fo > .2: ln(LN['fore1'], min(1.2, .3 + fo * .7), min(1., fo)); ln(LN['fore2'], min(1.2, .3 + fo * .6), min(1., fo * .9)); ln(LN['fore3'], min(1.2, .2 + fo * .5), min(1., fo * .7))
        for L_ in s.scars: ln(L_, 1, 1)
