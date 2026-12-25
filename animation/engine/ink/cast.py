"""The cast: how each character of the series is built. Same recipe, same face, every episode."""
import numpy as np
from .core import *; from .body import *; from .rig import *; from .actor import Actor, mul, mixc; from . import salon as S, face as Fc
from .face import *; from .wear import *; from .masks import *; from .cloth import Sheet, layers; from .wardrobe import *; from .wardrobe import _midz; from .wear import _X
CAST = {}
KID = 'eye-scale .55 nose-scale-vert -.45 nose-volume -.5 nose-point-up .35 nose-scale-horiz -.3 chin-height -.35 chin-prominent -.2 mouth-scale-horiz -.25 cheek-volume .35 head-round .25 eyebrows-trans-up .2'
def role(f): CAST[f.__name__] = f; return f
_made = {}
from .wear import sotto as _sotto
def cast(name):
    """'tony' or 'tony.sacco': the part after the dot is the state of the costume"""
    if name not in _made: n, _, v = name.partition('.'); a = CAST[n](v) if v else CAST[n](); a.finish(); _sotto(a); a.sheets = getattr(a, 'sheets', []); a.role = name; _made[name] = a
    return _made[name]
_ix, _lp = {}, []
def mf(t):
    """'chin-width .4 nose-hump -.3' -> morph weights; one-sided names are applied to both sides"""
    if not _ix:
        for q in MN: _ix.setdefault(q.split('/')[-1], []).append(q)
        _lp.extend(sorted(q for q in _ix if q.startswith('l-')))
    from bisect import bisect_left as bl; r = {}; w = t.split()
    for n, k in zip(w[::2], map(float, w[1::2])):
        i = bl(_lp, 'l-' + n)
        for s in (('l-' + n, 'r-' + n) if i < len(_lp) and _lp[i].startswith('l-' + n) else (n,)): f = _ix.get(s) or _ix.get(s + ('-incr' if k > 0 else '-decr')); assert f, n; r.update({q: abs(k) for q in f})
    return r
from . import volti as _v; _v.load(mf); _v.BUILD.update({k_: (b_[0], mf(b_[1])) for k_, b_ in _v.BUILD.items()}); from . import actor as _act; _act.DEFM.update(mf('eyebrows-trans-backward .28 eye-scale .18 cheek-inner .22 chin-triangle -.25'))
IVORY, IVORY2 = '#ece6d8', '#c9c3bd'
@role
def doom(v=''):
    if v in ('faccia', 'nudo'): # half the mask has fallen, or all of it: the face underneath is Tony's
        a = Actor('tony', dict(sex=1, age=.665, muscle=.92, weight=.62, height=.70, ideal=1., head=.93, shoulders=.022, scale=1.0, morphs=mf('head-oval .3 chin-prominent .2 nose-hump .35 nose-scale-vert .25 cheek-volume -.35 eye-bag .3 forehead-temple .2')), skin='#d19a78', eyes='#5b3d26', hair='#33241d', browc='#241812', brow=1.25, lidw=.95, stubble=.75, lines=dict(naso=.5, bag=.6, fore=.45, frown=.25, crow=.55, hollow=.35), browp=[(10.5, 46.5), (15, 48.8), (22, 50.8), (30, 52.6), (38, 51.8), (45, 48.0), (50.5, 43.6)], scars=[([(31, 58), (33.5, 52), (35.5, 46.5)], [.2, 1.1, .3])], hairdo=saga.goatee(.008, 420, .0017), scalp=False)
    else: a = Actor('doom', dict(sex=1, age=.55, muscle=.92, weight=.62, height=.70, ideal=1., head=.93, shoulders=.022, scale=1.0), skin='#b98a72', eyes='#8a6844', hair='#2a211d', brow=.7, scalp=False); shade_eyes(a, .32)
    white = cloth(IVORY, fold=.95, foldf=8, rim=.8); inn = cloth('#8f8a96', fold=.5); steel = STEEL(); wsteel = mat('metal', '#7b8090', '#fbf8f0', '#d9d9dc', '#4a4c5a', p=(.25, .8, 0, 26., .55), rim=1.1); gold = GOLD()
    put(a, shell(a, zone(torso=(-.12, 1.05), arms=.62), .017, 10, folds=.012, foldf=.8, joints=1.6), white, 1); put(a, shell(a, zone(arms=1.95, arm0=.2), .020, 4), wsteel, 2); 
    if v != 'mani': put(a, shell(a, zone(arms=9, arm0=1.86, hands=True), .0035, 1, joints=0), steel, 3)
    else: # what is under the gauntlets: the hands of one who has held a roof
        X_ = a.X; w_ = np.abs(X_[:, 0]) > np.abs(a.b.h[BN['wrist.L']][0]) - .02; q_ = np.sin(X_[:, 0] * 420 + 9 * np.sin(X_[:, 2] * 160)) * np.sin(X_[:, 2] * 330 + 4 * np.sin(X_[:, 0] * 120)); a.A[w_, 4:7] = a.A[w_, 4:7] * np.where(q_[w_] > .55, 1.22, np.where(q_[w_] < -.72, .70, .95))[:, None] * [1., .93, .92]
    put(a, shell(a, zone(torso=(-.5, .34), legs=1.3), .010, 6, folds=.006), cloth('#5b5a68'), 4); boots(a, mat('metal', '#7b8090', '#fbf8f0', '#d9d9dc', '#4a4c5a', p=(.25, .8, 0, 15., .5)), 1.02, .016, '#8d909c', joints=.2)
    for t in (.42, 1.0, 1.86): limb(a, steel, t, .020, .017, .008, oid=21)
    limb(a, steel, 1.05, .024, .022, .008, leg=True, oid=22); belt(a, .30, gold, .030, .010, .026, oid=23, buckle=(.045, .036, FE()), davanti=.42)
    sh = cloth(IVORY, fold=0, rim=.8); a.sheets = [skirt(a, sh, inn, v=.27, L=.72, arc=(-44, 44), nv=26, flare=1.3, off=.026, oid=10, pleats=5), skirt(a, sh, inn, v=.27, L=.62, arc=(56, 304), nv=44, flare=1.1, off=.024, oid=11, pleats=9), cape(a, sh, inn, L=1.42, flare=1.38, depth=.022, spread=146, thick=.022, fat=1.40, bend=.6, over=True)]
    cowl(a, white, oid=8, folds=.006, r0=.070, r1=.118, drop=.035, y=.012, iron=14); hood(a, white, inn, front=90, wide=1.04, up=1.02, peak=1.)
    if v != 'nudo':
        doom_mask(a, steel, half=v == 'faccia'); a.A[(a.X[:, 1] > a.b.h[BN['neck01']][1] - .07) & (ISHEAD <= .5), 4:7] = .06 # no skin between the mask and the collar
    st = cloth(IVORY2, fold=.3); X = a.sheets[2].X0.reshape(30, 66, 3)
    for g in (1, -1): strap(a, [(g * .070, .90), (g * .062, .75), (g * .050, .5), (g * .046, .31)], st, .026, .004, .021)
    for j in (3, 62): c = X[3, j]; n = nz(np.array([c[0] * 1.2, .45, .16])); d = place(lathe([(0, .012), (.018, .012), (.022, .008), (.033, .008), (.037, .003), (.037, -.004), (0, -.004)], 28, 'z'), c + n * .012, qmq(n)); a.add(d, *near(a, np.repeat(c[None], len(d.P), 0)), gold, 24)
    return a

# ================================================================ Helios
def _wraps(a, m, n=5, a0=1.25, a1=1.92, off=.012, oid=30):
    """a bracer with its laces"""
    put(a, shell(a, zone(arms=a1, arm0=a0), off, 4, cover=False), m, oid)
@role
def steve(v=''):
    a = Actor('steve', dict(sex=1, age=.60, muscle=.97, weight=.58, height=.595, ideal=.9, head=.93, shoulders=.012, morphs=mf('head-square .35 chin-width .35 chin-prominent .35 measure-neck-circ .5 nose-hump .25 nose-greek .3 eyebrows-trans-down .5 cheek-bones .3')), skin='#d99a76', eyes='#4f86b8', hair='#8d6a42', browc='#5d4426', brow=1.15, lidw=.85,
              browp=[(9.5, 45.2), (15, 46.6), (22, 48.6), (30, 50.6), (38, 50.4), (45, 47.4), (50.5, 43.2)], lines=dict(naso=.45, bag=.4, fore=.3, frown=.45, crow=.2), scars=[([(34, 58), (37, 50), (38.5, 45)], [.1, .8, .2]), ([(-40, 14), (-46, 4), (-48, -4)], [.1, .8, .1])], blush=.25,
              hairdo=S.several(S.short(S.back(.75, .12), L=.040, n=300, height=.013), fullbeard(.017, 620, .0030)))
    lea = LEATHER('#6f452b', '#3f2619'); dk = LEATHER('#3b2a22'); ir = IRON(); cl = cloth('#4a4247')
    pants(a, cl, off=.007, fold=.007); boots(a, dk, 1.38, .013, '#1f1a18'); belt(a, .22, dk, .030, .008, .017, oid=9, buckle=(.030, .032, FE())); limb(a, LEATHER('#523626'), 1.42, .034, .016, .008, leg=True, oid=31)
    if v == 'fasce': anatomy(a, skip=(.30, .70)); bands(a, cloth('#d8cdb8', '#a79a8a', fold=.4), .36, .66, 7, .004, .021); return a
    if v == 'camicia': top(a, cloth('#b9a88a', fold=1.), -.05, 1.0, .013, .010, vee=(.70, .05)); bands(a, cloth('#d8cdb8', fold=.4), .36, .66, 6, .004, .021); return a
    if v == 'casa': top(a, cloth('#e4ded0', fold=.8), -.06, 1.0, .014, .009, vee=(.74, .045)); return a
    top(a, lea, -.09, .16, .017, .004, soft=9, joints=.5, neck=(1.04, .09))
    for g in (1, -1): seam(a, [(g * .060, .98), (g * .075, .72), (g * .055, .42), (g * .050, .24)], .0016, .018); seam(a, [(g * .02, .60), (g * .09, .57), (g * .14, .62)], .0014, .018); seam(a, [(g * .08, .98), (g * .10, .6), (g * .08, .3)], .0014, .018, side=-1)
    strap(a, [(-.12, .93), (-.03, .66), (.07, .44), (.135, .28)], dk, .021, .006, .020, oid=11); strap(a, [(.12, .93), (.03, .66), (-.07, .44), (-.135, .28)], dk, .021, .006, .021, oid=12); strap(a, [(-.12, .95), (.0, .62), (.13, .28)], dk, .021, .006, .020, side=-1, oid=11)
    P_, N = path_on(a, [(0, .575), (0, .56)], None, .030); rg = place(lathe([(.021, -.004), (.033, -.004), (.036, 0), (.033, .005), (.021, .005), (.018, 0), (.021, -.004)], 24, 'z'), P_[0], qmq(N[0])); a.add(rg, *near(a, np.repeat(P_[:1], len(rg.P), 0)), ir, 13)
    pads(a, LEATHER('#5b3825', gloss=.5), .092, (1.05, .72, 1.05), .030, .012, oid=14, n=3, sides=(1,)); _wraps(a, dk)
    for t in (1.34, 1.58, 1.82): limb(a, lea, t, .013, .015, .005, oid=32)
    scarf(a, cloth('#51688a', '#33445f', fold=.9), .070, .020, .004, 2); return a

FURW, FURW2 = '#d9d3c8', '#8f8a8c'
@role
def mbaku(v=''):
    a = Actor('mbaku', dict(sex=1, age=.62, muscle=1., weight=.80, height=.70, ideal=.75, race=(1, 0, 0), head=.92, shoulders=.020, morphs=mf('head-round .25 chin-width .4 measure-neck-circ .9 nose-width2 .4 nose-point-width .4 cheek-bones .5 mouth-scale-horiz .2')), skin='#6d4632', eyes='#3a2415', hair='#1c1517', brow=1.35, lines=dict(naso=.35, bag=.2, fore=.2, hollow=0), blush=.12,
              hairdo=S.several(lambda a: a.A.__setitem__((slice(None), slice(4, 7)), a.A[:, 4:7]), fullbeard(.013, 520, .0033, dark=.8)), lips='#5a2c28')
    dk = LEATHER('#3a2820'); lea = LEATHER('#5c3a26'); ir = IRON('#50555e')
    pants(a, cloth('#4b3a33', fold=.9), .30, 1.55, .012, .010); boots(a, dk, 1.30, .015, '#1d1715'); belt(a, .235, lea, .040, .010, .016, oid=9, buckle=(.050, .046, FE()))
    a.sheets = [skirt(a, LEATHER('#6a4630', fold=0), LEATHER('#3f2a1f', fold=0), v=.20, L=.36, arc=(-34, 34), nv=16, flare=1.15, off=.022, oid=10, pleats=2, depth=.006), skirt(a, LEATHER('#6a4630', fold=0), LEATHER('#3f2a1f', fold=0), v=.20, L=.36, arc=(146, 214), nv=16, flare=1.15, off=.022, oid=11, pleats=2, depth=.006)]
    anatomy(a, 1.1, abs_=.8)
    if v != 'nudo':
        strap(a, [(-.17, .90), (-.05, .62), (.08, .42), (.16, .26)], lea, .026, .007, .006, oid=11); strap(a, [(-.17, .92), (.0, .6), (.16, .28)], lea, .026, .007, .006, side=-1, oid=11)
        g = shell(a, zone(torso=(.80, 1.3), arms=.42, neck=.03), .030, 14, cover=False); put(a, g, cloth(FURW, FURW2, fold=0), 12); fur(a, g.mesh, FURW, '#fbf6ec', 1500, .075, .0095, .7, .5, 13, out=.55, height=.02); fur(a, g.mesh, '#b9b2ab', FURW, 500, .10, .011, .8, .3, 14, out=.8, where=lambda p, n: (p[:, 1] > np.percentile(p[:, 1], 74)))
    limb(a, ir, .62, .022, .003, .007, oid=15)
    _wraps(a, dk); fur(a, shell(a, zone(arms=1.35, arm0=1.12), .016, 3, cover=False).mesh, FURW, '#fbf6ec', 260, .045, .008, .7, .4, 16, out=.4); fur(a, shell(a, zone(legs=1.42, leg0=1.22), .020, 3, cover=False).mesh, FURW, '#fbf6ec', 420, .06, .009, .7, .5, 17, out=.4); return a

@role
def tony(v=''):
    a = Actor('tony', dict(sex=1, age=.665, muscle=.60, weight=.52, height=.50, ideal=.6, head=.97, morphs=mf('head-oval .3 chin-prominent .2 nose-hump .35 nose-scale-vert .25 cheek-volume -.35 eye-bag .3 forehead-temple .2')), skin='#d19a78', eyes='#5b3d26', hair='#33241d', browc='#241812', brow=1.25, lidw=.95, stubble=.75, lines=dict(naso=.5, bag=.6, fore=.45, frown=.25, crow=.55, hollow=.35),
              browp=[(10.5, 46.5), (15, 48.8), (22, 50.8), (30, 52.6), (38, 51.8), (45, 48.0), (50.5, 43.6)], scars=[([(31, 58), (33.5, 52), (35.5, 46.5)], [.2, 1.1, .3])], hairdo=S.several(S.short(S.back(.95, .25), L=.050, n=270, w=.0078, height=.020, jitter=.45, wander=.32) if v != 'berretto' else S.short(S.back(-.75, .1), L=.036, n=150, w=.0078, height=.007, jitter=.35, wander=.3, mask=np.where(MAP[:, 1] > 50, -9, HAIRM)), fullbeard(.0078, 1050, .00095, dark=1.02, paint=.50) if v != 'foto' else saga.goatee(.008, 420, .0017)))
    m = cloth('#66788a', '#404d5e', fold=1.) if v != 'foto' else cloth('#a2483c', '#6c2c30', fold=1.); dk = LEATHER('#3b302b'); a.body0 = m
    t = top(a, m, -.05, 1.90, .013, .010, vee=(.78, .038)); top(a, cloth('#d9d2c4', fold=.3), .5, .1, .005, 0, oid=2, neck=(1.05, .09)); boots(a, dk, 1.62, .009, '#1c1716'); pants(a, m, .30, 2.02, .019, .010, hem=.002); collar(a, m, .030, .040, 16, .026, off=.014); seam(a, [(0, .86), (0, .6), (0, .3), (0, .1)], .0014, .015, t); belt(a, .27, LEATHER('#4b3627'), .019, .005, .018, oid=9, buckle=(.019, .021, FE()))
    for g in (1, -1): seam(a, [(g * .13, .84), (g * .07, .80), (g * .02, .82)], .0011, .015, t)
    if v == 'foto': return a
    a.pocket = pocket(a, .072, .70, .040, .165, m, .016, t, True, FE(), oid=19)            # the chest pocket: it is always buttoned
    pocket(a, -.072, .70, .040, .165, m, .016, t, True, FE(), oid=19)
    if v == 'giacca':
        j = top(a, cloth('#8f4030', '#5a2320', fold=1.), .06, 1.86, .030, .012, oid=3, open=(.085, .070, .058), soft=9, cover=False, band=cloth('#6d2f26')); collar(a, cloth('#6d2f26'), .034, .052, 24, .030, off=.030, oid=20); pocket(a, .125, .66, .028, .055, cloth('#e2dccf'), .036, j, False, None, oid=21); limb(a, cloth('#6d2f26'), 1.84, .024, .022, .006, oid=22)
        P_, N = path_on(a, [(.125, .674), (.125, .646)], j, .041); a.badge = (P_, N)
    if v in ('sacco', 'berretto'): sack(a, v == 'berretto')
    if v == 'coperta': a.sheets = [cape(a, cloth('#8a7a63', '#5b4f45', fold=0), cloth('#6b5e50', fold=0), L=.86, flare=1.25, spread=158, depth=.018, pleats=9, thick=.02, fat=1.12)]
    return a
def sack(a, up=False, oid=26):
    """a potato sack over the head; rolled up it becomes a cap"""
    if not up: a.parts = [q for q in a.parts if q[1][0] != KIND['hair']]; a.blind = True; a.brow = []; a.lines = dict(crease=0, wing=0, nostril=0, under=0) # hair and beard stay under the cloth
    h, k = headframe(a); y0, y1 = (62, 178) if up else (-112, 172); n = 48; prof = []
    for i, t in enumerate(np.linspace(0, 1, 17)): y = y0 + (y1 - y0) * t; r = (92 if up else 98) * np.clip(1 - max(0, (y - 70) / 108) ** 2.6, 0, 1) ** .5 * (1 if y > -70 else .80 + .2 * (y + 112) / 42); prof.append((max(2, r), y))
    g = np.linspace(0, 2 * np.pi, n, endpoint=False); X = np.zeros((17, n, 3))
    for i, (r, y) in enumerate(prof): w = 1 + .045 * np.sin(g * 5 + y * .03) + .03 * np.sin(g * 9 - y * .05) * (1 if y < 60 else .5); X[i] = np.stack([np.sin(g) * r * .86 * w, np.full(n, y) + 3 * np.sin(g * 4 + 1) * (min(1, r / 46) ** 2 if up else 1), np.cos(g) * r * 1.02 * w + 12], 1)
    X = h + X / 1000 * k; m0 = grid(X, closed_v=True); S_ = Sub(m0.q, len(m0.P)); Y = S_.smooth(m0.P); full, _ = solid(Y, S_.Q if ((normals(f4(Y), i4(tri2(S_.Q))) * (Y - h - [0, .03, 0])).sum() > 0) else S_.Q[:, ::-1], .003); full.A[:, 7] = .9; full.A[:, 0] = f4((full.P[:, 1] - h[1])); full.A[:, 2] = 1; m = cloth('#a98d62', '#6f5a40', fold=1., foldf=12, tex=.5); a.onhead(full, m, oid)
    if up: P_ = h + np.stack([np.sin(g) * 92 * .86, 62 + 3 * np.sin(g * 4 + 1), np.cos(g) * 92 * 1.02 + 12], 1) / 1000 * k; P_ = np.vstack([P_, P_[:1]]); r = tube(P_, .013 * k * (1 + .2 * np.sin(np.linspace(0, 40, n + 1))), 10); a.onhead(r, m, oid + 1)
    else: P_ = h + np.stack([np.sin(g) * 70, -86 + 0 * g, np.cos(g) * 78 + 8], 1) / 1000 * k; P_ = np.vstack([P_, P_[:1]]); a.onhead(tube(P_, .006 * k, 8), cloth('#c7b48c'), oid + 1); a.masked = True; a.hide |= (ISHEAD > .5) & (MAP[:, 1] > -70)
    if up: a.hide |= (ISHEAD > .5) & (MAP[:, 1] > 71); a.parts = [p for p in a.parts if p[2] != 1 or p[1][0] != KIND['hair']] if False else a.parts

@role
def zemo(v=''):
    a = Actor('zemo', dict(sex=1, age=.69, muscle=.55, weight=.46, height=.54, ideal=.7, head=.95, morphs=mf('head-rectangular .4 chin-prominent .2 nose-hump .5 nose-scale-depth .3 nose-point-width -.3 cheek-volume -.5 cheek-bones .4 mouth-scale-vert -.3 forehead-scale-vert .4')), skin='#d8ab8c', eyes='#6b6f5a', hair='#3d3130', browc='#2c2120', brow=1., lines=dict(naso=.55, bag=.45, fore=.35, hollow=.65, crow=.35, frown=.3), blush=.18, lidw=.9,
              browp=[(10, 45.6), (15, 48.4), (22, 51), (30, 52.8), (38, 51), (45, 47), (50.5, 42.6)], stubble=.35, hairdo=S.short(S.part_at(24, .25, .45), L=.044, n=300, w=.0072, height=.008, cling=1.3, hi='#8b8486'))
    pl = cloth('#5a3350', '#35203a', fold=.8); vio = cloth('#7a4a68', '#4a2b45', fold=.5); g = GOLD(); dk = LEATHER('#2c2226')
    pants(a, cloth('#3a2f38', fold=.8), .30, 1.7, .010, .007)
    if v == 'scalzo': top(a, cloth('#d8cfc2', '#9b8f92', fold=1.), -.05, 1.9, .014, .010, vee=(.70, .045)); return a
    boots(a, dk, 1.05, .012, '#161214'); top(a, vio, .02, .1, .010, .002, oid=2, neck=(1.04, .06)); buttons(a, 0, .34, .84, 6, g, off=.016); j = top(a, pl, .04, 1.90, .020, .008, oid=3, open=(.092, .078, .060), soft=9)
    for q in (1, -1): seam(a, [(q * .062, .98), (q * .078, .6), (q * .092, .2)], .0022, .024, col=(.75, .55, .22)); strap(a, [(q * .083, .93), (q * .088, .55), (q * .096, .16)], g, .004, .003, .024, oid=6)
    limb(a, vio, 1.82, .040, .018, .006, oid=22); limb(a, g, 1.66, .005, .020, .006, oid=23); belt(a, .19, dk, .020, .006, .024, oid=9, buckle=(.022, .024, g)); scarf(a, cloth('#d9cfc4', fold=.6), .058, .013, -.016, 2, oid=24, giu=.034)
    a.sheets = [skirt(a, cloth('#5a3350', '#35203a', fold=0), cloth('#8a6a44', fold=0), v=.17, L=.66, arc=(24, 336), nv=50, flare=1.45, off=.020, oid=10, pleats=9, depth=.014)]
    s = shell(a, zone(torso=(.84, 1.3), arms=.10, neck=.035), .026, 12, cover=False); s2 = s.mesh; f = notch(np.ones(len(_X), bool), .05, .0, 2.); put(a, s, cloth('#6e5642', fold=0), 12); fur(a, s2, '#7a5d44', '#c9a883', 1300, .055, .0075, .7, .3, 13, out=.6)
    c = P_ = path_on(a, [(.115, .17), (.115, .15)], None, .046)[0][0]; keys(a, c); return a
def keys(a, c, oid=27, bone=None):
    """iron keys on a ring with a sun engraved on it"""
    ir = IRON('#4c4f57'); ms = []; ring_ = lathe([(.024, -.003), (.031, -.003), (.033, 0), (.031, .003), (.024, .003), (.022, 0), (.024, -.003)], 24, 'z'); ms.append(place(ring_, (0, 0, 0)))
    for i, r in enumerate((-26, -9, 8, 24)): k = join([tube([(0, 0, 0), (0, -.075 - .006 * (i % 2), 0)], .0035, 6), box((.008, -.070, 0), (.008, .004, .002)), box((.008, -.056, 0), (.006, .003, .002)), place(lathe([(.006, -.002), (.011, -.002), (.011, .002), (.006, .002), (.006, -.002)], 12, 'z'), (0, .006, 0))]); ms.append(place(k, (.024 * np.sin(np.radians(r)), -.026, .004 * i - .006), qe(0, 0, r)))
    m = place(join(ms), c); a.add(m, *near(a, np.repeat(np.asarray(c)[None], len(m.P), 0)), ir, oid)
@role
def heike(v=''):
    a = Actor('heike', dict(sex=0, age=.62, muscle=.4, weight=.45, height=.50, ideal=.9, cup=.5, head=.95, morphs=mf('head-oval .5 chin-prominent .15 nose-point-width -.3 cheek-bones .35')), skin='#e0b194', lips='#a8433f', eyes='#55724f', hair='#6b4426', brow=.8, lidw=1.25, lines=dict(naso=.12, bag=.15), hairdo=S.several(S.short(S.back(.45, .05), L=.070, n=300, height=.012, cling=1.), bun('#6b4426')))
    d = cloth('#7a2e3f', '#4a1b30', fold=.8); g = GOLD(); top(a, d, .0, 1.90, .009, .006, neck=(1.03, .16)); belt(a, .30, g, .012, .004, .012, oid=9); a.sheets = [skirt(a, cloth('#7a2e3f', '#4a1b30', fold=0), None, v=.24, L=.98, nv=60, flare=2.0, off=.012, oid=10, pleats=13, depth=.022)]; shoes(a, LEATHER('#3d2023'), .006); shawl(a, cloth('#c9a25e', '#8f6b3c', fold=.6)); return a
def bun(c, p=(0, 92, -92), r=.036, n=90, hi=None):
    def f(a): h, k = headframe(a); b = ball((0, 0, 0), r * k, 10, (1.05, .95, .85)); c0 = h + np.array(p) / 1000 * k; ax = nz(np.array([0, .45, -.9])); rng = np.random.default_rng(4); X, N, _, _ = seeds(b.P, b.N, b.T, np.ones(len(b.P)), n, rng, .7); C, O = grow(X, N, lambda q, s: np.cross(ax, nz(q)) + 0 * N, .045 * k, None, 6, .05, 0, .004, 0, rng=rng, wander=.05); C = nz(C) * (r * k * 1.02); O = nz(C); m = tubes(C, O, .006, .5, 6, 1.6, rid=rng.random(len(X))); a.onhead(place(m, c0), S.hairmat(c, hi), 1); a.onhead(place(ball((0, 0, 0), r * k * .97, 8), c0), mat('flat', mul(hexc(c), .5)), 1)
    return f
def shawl(a, m, oid=25, v0=.72, arms=.55, off=.034, hole=(.098, 0, .14), **k): return put(a, shell(a, zone(torso=(v0 - .12, 1.3), arms=arms + .22, neck=.04), off, 18, folds=.010, foldf=1.3, cover=False, joints=1.6, cut=trim(hem=v0, sl=arms, hole=hole), **k), m, oid)

# ================================================================ the Court
def hem(n): return n
@role
def emerald(v=''):
    a = Actor('emerald', dict(sex=0, age=.64, muscle=.45, weight=.40, height=.60, ideal=.9, cup=.45, head=.93, morphs=mf('head-oval .4 cheek-bones .55 cheek-volume -.3 nose-scale-vert .25 nose-hump .15 chin-triangle .4 chin-prominent .2 eyes/l-eye-corner2-up .4' .replace('eyes/l-eye-corner2-up .4', 'eye-corner2-up .5'))), skin='#e2bfa6', lips='#7d2c3a', eyes='#3f8f5a', hair='#241a20', brow=.85, lidw=1.45, lines=dict(naso=.12, hollow=.35), blush=.12,
              browp=[(11, 46.8), (15, 49), (22, 52.0), (30, 54.8), (38, 54.2), (45, 50.0), (51, 44.5)], hairdo=S.several(S.short(S.back(.35, .03), L=.080, n=340, w=.0075, height=.010, cling=1.1, hi='#4d5a52'), bun('#241a20', (0, 70, -96), .046, 110, '#4d5a52')))
    g = cloth('#1f6a48', '#103f35', fold=.8, rim=.9); g0 = cloth('#1f6a48', '#103f35', fold=0, rim=.9); k = cloth('#1d1d25', '#0f0f18', fold=.5); gd = GOLD()
    top(a, k, .5, 1.93, .007, .004, oid=2, neck=(1.06, .07)); top(a, g, .0, .60, .011, .005, joints=1.2, neck=(1.0, .10)); collar(a, g, .075, .02, 34, 0, off=.012, flare=.030, oid=15, v=1.0, stand=True, tilt=30); belt(a, .30, gd, .014, .004, .014, oid=9); limb(a, gd, 1.86, .010, .009, .004, oid=21)
    a.sheets = [skirt(a, g0, k, v=.26, L=1.06, nv=64, flare=2.1, off=.013, oid=10, pleats=13, depth=.024), cape(a, cloth('#17513c', '#0d332d', fold=0, rim=.9), cloth('#0e2a26', fold=0), L=1.44, flare=1.55, spread=118, depth=.024, thick=.02, fat=1.15, over=True)]; shoes(a, LEATHER('#17171d'), .006)
    P_, N = path_on(a, [(0, .80), (0, .79)], None, .018); c, n = P_[0], N[0]; q = qmq(n); br = lathe([(0, .006), (.034, .006), (.038, .002), (.038, -.003), (0, -.003)], 28, 'z'); br.P = f4(br.P * [1.25, .8, 1]); d = place(br, c, q); a.add(d, *near(a, np.repeat(c[None], len(d.P), 0)), gd, 24)
    for i, (x, col) in enumerate(((-.026, '#2b2f33'), (0, '#59ffa0'), (.026, '#2b2f33'))): s = place(ball((0, 0, 0), .0095, 7, (1, 1, .6)), c + qr(q, [x, 0, .009]), q); a.add(s, *near(a, np.repeat(c[None], len(s.P), 0)), mat('light', col, glow=.8) if i == 1 else mat('flat', col, gloss=.7, gpow=20), 25 + i)
    return a
@role
def reed(v=''):
    hw = '#d9d6d2'; a = Actor('reed', dict(sex=1, age=.64, muscle=.55, weight=.36, height=.56, ideal=.7, head=.95, legs=1.02, morphs=mf('head-rectangular .4 head-oval .2 chin-height .3 nose-scale-vert .3 nose-hump .3 nose-scale-horiz -.2 cheek-volume -.45 forehead-scale-vert .35')), skin='#dcb091', eyes='#6c5a44', hair='#4b382c', brow=.95, lines=dict(naso=.45, bag=.4, fore=.45, hollow=.4, crow=.35), blush=.15,
              hairdo=S.several(S.short(S.part_at(26, .3, .45), L=.046, n=260, w=.0076, height=.012, mask=np.where((np.abs(MAP[:, 0]) > 54) & (MAP[:, 1] < 78) & (MAP[:, 2] > -45), -9, HAIRM)), lambda a: S.locks(a, S.back(.1, .02), 130, .036, .0066, height=.008, cling=1., mask=np.where((np.abs(MAP[:, 0]) > 50) & (MAP[:, 1] < 84) & (MAP[:, 2] > -52), HAIRM, -9), col=hw, hi='#ffffff', seed=3), lambda a: S.beard(L=.0060, n=300, w=.0019, mask=np.full(len(MAP), -9.))(a)), stubble=.42)
    p = cloth('#aeb4bd', '#737a8c', fold=.8); p0 = cloth('#aeb4bd', '#737a8c', fold=0); n = cloth('#27324e', '#151b33', fold=0, rim=.9); sil = FE('#c3c8cf')
    top(a, p, .0, 1.92, .012, .007); collar(a, cloth('#27324e', '#151b33'), .027, .02, 10, 0, off=.012, flare=.008, stand=True, v=.985); buttons(a, 0, .34, .92, 8, sil, .006, .016); belt(a, .27, LEATHER('#2b2c3a'), .017, .005, .016, oid=9, buckle=(.018, .019, sil)); limb(a, cloth('#27324e', '#151b33'), 1.82, .034, .014, .005, oid=22)
    a.sheets = [skirt(a, p0, None, v=.24, L=.98, nv=60, flare=1.55, off=.013, oid=10, pleats=9, depth=.018), cape(a, n, cloth('#4a5570', fold=0), L=1.36, flare=1.35, spread=138 if v != 'storto' else 142, depth=.020, thick=.022, fat=1.2, over=True)]; boots(a, LEATHER('#22232e'), 1.5, .010, '#14141b')
    X = a.sheets[1].X0.reshape(a.sheets[1].nu, a.sheets[1].nv, 3); lo = 5 if v == 'storto' else 3; pl = (X[lo, 1] + X[3, -2]) / 2; mid = (X[lo, 2] + X[3, -3]) / 2; st = tube(catmull(np.array([X[lo, 2], X[lo, 2] * .72 + mid * .28 + [0, -.022, .012], mid + [0, -.034, .022], X[3, -3] * .72 + mid * .28 + [0, -.022, .012], X[3, -3]]), 5), .0055, 8); a.add(st, *near(a, st.P), sil, 24)
    for c in (X[lo, 2], X[3, -3]): b = ball(c, .014, 8, (1, 1, .7)); a.add(b, *near(a, np.repeat(c[None], len(b.P), 0)), sil, 25)
    return a
@role
def sue(v=''):
    a = Actor('sue', dict(sex=0, age=.60, muscle=.62, weight=.38, height=.62, ideal=1., cup=.42, head=.93, morphs=mf('head-oval .4 cheek-bones .45 chin-prominent .25 nose-point-up .2 nose-point-width -.3')), skin='#e8c0a4', lips='#b3605a', eyes='#5b8fc0', hair='#d9c08d', browc='#86693c', brow=.85, lidw=1.3, lines=dict(naso=.08, frown=.1), blush=.2, hairdo=S.several(S.short(S.back(.25, .02), L=.072, n=360, w=.0066, height=.007, cling=1.4, hi='#fff2cf'), bun('#d9c08d', (0, 34, -98), .036, 90, '#fff2cf')))
    ice = cloth('#a9b9c6', '#64748c', fold=.6, rim=1.); dk = cloth('#3b4657', '#222a3a', fold=.6); sil = FE('#cdd5dc'); top(a, ice, .0, 1.92, .008, .004); collar(a, dk, .036, .02, 6, 0, off=.009, flare=.005, stand=True, v=1.0); pants(a, dk, .32, 1.6, .007, .004); boots(a, LEATHER('#2a3040'), 1.12, .010, '#171b26')
    for g in (1, -1): seam(a, [(g * .02, .96), (g * .075, .72), (g * .06, .40), (g * .075, .1)], .0014, .010); strap(a, [(g * .14, .93), (g * .10, .80), (g * .012, .74)], sil, .005, .003, .012, oid=6)
    seam(a, [(0, .96), (0, .3)], .0012, .010); belt(a, .27, LEATHER('#2a3040'), .018, .005, .012, oid=9, buckle=(.018, .018, sil)); limb(a, dk, 1.7, .050, .010, .005, oid=22); limb(a, sil, 1.56, .006, .012, .005, oid=23)
    a.sheets = [skirt(a, cloth('#a9b9c6', '#64748c', fold=0, rim=1.), dk, v=.25, L=.74, arc=(30, 330), nv=48, flare=1.35, off=.013, oid=10, pleats=7, depth=.014)]; return a

@role
def ben(v=''):
    crack = 1. if v == 'crepa' else 0.
    a = Actor('ben', dict(sex=1, age=.55, muscle=1., weight=1., height=.66, ideal=.4, head=.98, hands=1.22, scale=1.0, shoulders=.075, morphs=mf('head-square .9 chin-width .9 chin-prominent .5 measure-neck-circ 1. nose-scale-vert -.5 nose-scale-horiz .6 eyebrows-trans-down .6 upperarm-muscle .8 lowerarm-muscle 1. upperarm-scale-horiz .5 lowerarm-scale-horiz .7 lowerarm-scale-depth .7 upperleg-scale-horiz .3 hand-fingers-diameter .9')), skin='#33363f', eyes='#6f8fb0', hair=None, brow=0, soft=.05, scalp=False, blush=0, lines=dict(crease=0, wing=0, nostril=0, under=0), lidw=1.4)
    a.rockskin = lambda P_: mat('rock', '#3a3e4b', '#22242e', '#d9722c', '#a34a1c', p=(crack, 0, 0, 0, .028), scale=17, line=1.5, black=.12, rim=1.6, gloss=.35, gpow=16); zc = MAP - np.array([43, 17, 78]); zc = np.where(MAP[:, 2] > 30, np.linalg.norm(zc, axis=1), 1e6); zc = a.X[int(np.argmin(zc))]; a.rockskin = lambda P_: mat('rock', '#3a3e4b', '#22242e', '#e07a2e', '#a8481a', p=(crack, *zc, .031), scale=17, line=1.5, black=.12, rim=1.6, gloss=.35, gpow=16); a.skin = a.rockskin(None); a.crack = crack; a.eyec = hexc('#5b8fd0' if crack else '#4a4f5c')
    if v == 'arancio': # the black stone has fallen off: underneath he is what he was
        a.skin = mat('rock', '#de7a30', '#a85020', '#5a2408', '#321404', p=(0., *zc, .031), scale=17, line=1.5, black=.08, rim=1.5, gloss=.25, gpow=16); a.rockskin = lambda P_, m=a.skin: m; a.eyec = hexc('#5b8fd0')
    a.lines = dict(crease=0, wing=0, nostril=0, under=0); a.masked = True
    dk = LEATHER('#4a3a30', '#2a201c'); pants(a, cloth('#23262f', '#12141b', fold=.7), .28, 1.08, .016, .008); belt(a, .24, LEATHER('#4a3a30', '#2a201c', rim=0, gloss=.06), .052, .014, .018, oid=9, buckle=(.062, .058, FE('#7c838c'))); strap(a, [(-.17, .95), (-.03, .62), (.13, .30)], dk, .038, .009, .010, oid=11); strap(a, [(-.17, .95), (.0, .62), (.14, .30)], dk, .038, .009, .010, side=-1, oid=11); return a

@role
def johnny(v=''):
    """the boy: seen for a few seconds, bare arms, freezing"""
    a = Actor('johnny', dict(sex=1, age=.475, muscle=.66, weight=.40, height=.56, ideal=1., head=.98, shoulders=-.013, morphs=mf('head-oval .3 chin-prominent .3 chin-cleft .5 nose-point-up .2 cheek-bones .3')), skin='#e3b08c', eyes='#4f8fc8', hair='#c99a52', browc='#6e4e26', brow=1.15, blush=.4 if v != 'fuoco' else 0, hairdo=S.short(S.part_at(-14, .9, .5), L=.066, n=230, w=.0088, height=.026, jitter=.45, curl=.008, freq=1.3, wander=.25, hi='#ffe2a0') if v not in ('fuoco', 'blu') else None, scalp=v not in ('fuoco', 'blu'))
    if v == 'fuoco': return flameon(a)
    if v == 'blu': flameon(a, True); a.skin = mat('fire', '#eaf6ff', '#7fc4ff', '#2f6fd8', '#142a6a', p=(1., .35, .5, .5), line=0, glow=.35); return a
    m = cloth('#4a5f86', '#2b3658', fold=.7); top(a, m, -.05, .42, .007, .004, neck=(1.03, .08)); pants(a, m, .3, 2.02, .008, .005); shoes(a, LEATHER('#2a2f42'), .006); belt(a, .27, LEATHER('#2a2f42'), .014, .004, .010, oid=9); anatomy(a, .7, front=False, back=False); giubba(a) if v == 'giacca' else None; return a
def giubba(a): j = top(a, cloth('#8f4030', '#5a2320', fold=1.), .06, 1.86, .034, .012, oid=3, open=(.085, .070, .058), soft=9, cover=False, band=cloth('#6d2f26')); collar(a, cloth('#6d2f26'), .034, .052, 24, .030, off=.034, oid=20)
def flameon(a, blu=False):
    a.skin = mat('fire', '#ffe6a0', '#ffab2c', '#e6561a', '#7a160c', p=(1., .35, .5, .8), line=0, glow=.26); f2 = mat('fire', '#cfe8ff', '#5fa8f0', '#2458b8', '#0f1f58', p=(1., .35, .5, .5), line=1.1, glow=.2) if blu else mat('fire', '#ffd488', '#ff9524', '#d64614', '#5a1008', p=(1., .35, .5, .8), line=1.1, glow=.2); top(a, f2, -.05, .42, .007, .004, neck=(1.03, .08)); pants(a, f2, .3, 2.02, .008, .005); shoes(a, f2, .006); belt(a, .27, f2); a.fire = True; a.eyec = hexc('#fffbe8'); a.browc = hexc('#7a1c0c'); a.lines = dict(crease=.8, wing=.8, nostril=.8, under=.6); return a

# ================================================================ the ones nobody watches
@role
def kristoff(v=''):
    a = Actor('kristoff', dict(sex=1, age=.168, muscle=.45, weight=.40, height=.52, ideal=.6, head=1.07, morphs=mf(KID + ' ear-wing .5')), skin='#d8a27d', eyes='#5d6f52', hair='#5b3f2a', brow=.75, blush=.45, lidw=.95, lines=dict(wing=.6, under=.45, crease=.7), hairdo=S.short(S.crown((8, 140, -30), .55), L=.052, n=280, w=.0078, height=.014, jitter=.35, wander=.3))
    t = cloth('#c9a878', '#8f6f55', fold=1.); r = cloth('#a9573a', '#6d3429', fold=.8); top(a, t, .0, .95, .012, .007, foldf=1.4); belt(a, .26, cloth('#7a5a3c'), .010, .005, .014, oid=9); pants(a, cloth('#8a6a4e', '#5a4238', fold=1.), .28, 1.25, .013, .007, foldf=1.4); scarf(a, r, .052, .017, .018, 1); a.sheets = [skirt(a, cloth('#c9a878', '#8f6f55', fold=0), None, v=.22, L=.26, nv=40, nu=8, flare=1.3, off=.014, oid=10, pleats=7, depth=.010)]
    shoes(a, LEATHER('#6b4a32'), .004, '#3b2a20'); limb(a, LEATHER('#6b4a32'), 1.86, .008, .004, .004, leg=True, oid=33); return a
@role
def owen(v=''):
    a = Actor('owen', dict(sex=1, age=.70, muscle=.35, weight=.58, height=.44, ideal=.3, head=1.0, morphs=mf('head-round .4 chin-prominent -.35 cheek-volume .3 nose-scale-horiz .25 nose-point-width .3 eye-bag .4 forehead-scale-vert .35')), skin='#dcab8c', eyes='#7c8a93', hair='#a08a6c', browc='#5f4c38', brow=.9, lidw=.8, lines=dict(naso=.6, bag=.8, fore=.6, crow=.35), browp=[(12, 49), (15, 50.4), (22, 51.2), (30, 50.8), (38, 48.8), (45, 45.6), (50.5, 41.8)], hairdo=S.short(S.part_at(-30, .3, .25), L=.040, n=230, w=.0062, height=.010, jitter=.4, wander=.25, mask=HAIRM - 9 * (MAP[:, 2] > 20)))
    w = cloth('#a88a45', '#6e5a3a', fold=.9, tex=0); br = LEATHER('#6b4630'); top(a, w, -.04, 1.90, .017, .011, joints=1.3, band=w, vee=(.84, .030)); collar(a, cloth('#d6d8d2', '#9aa0a8'), .024, .036, 15, .022, off=.012); pants(a, cloth('#5b4a3f', '#3a2f2c', fold=1.), .30, 2.03, .014, .010); shoes(a, LEATHER('#4a3426'), .008)
    limb(a, w, 1.88, .016, .017, .005, oid=22); b = a.b                                              # elbow patches
    for g in (1, -1): c = b.h[BN[f'lowerarm01.{"L" if g > 0 else "R"}']]; T_ = FT_; d, i = cKDTree(a.X).query(c + np.array([g * .01, -.02, -.055])); n = a.N[i]; k = np.linalg.norm(a.X - a.X[i], axis=1) < .048; q = T_[k[T_].all(1)]; vv, inv = np.unique(q, return_inverse=True); P_ = laplace(a.X[vv], inv.reshape(-1, 3), 6, .5) + a.N[vv] * .026; m = Mesh(P_, inv.reshape(-1, 3)); a.add(m, *near(a, m.P), br, 23)
    return a
@role
def cantastorie(v=''):
    a = Actor('cantastorie', dict(sex=1, age=.62, muscle=.45, weight=.28, height=.56, ideal=.8, head=.95, morphs=mf('head-oval .3 head-triangular .2 cheek-bones .6 cheek-volume -.6 nose-scale-vert .3 nose-point-width -.35 chin-triangle .35 mouth-scale-horiz .2')), skin='#e0bda4', eyes='#5f9a78', hair='#15131a', brow=.85, lidw=1.15, lines=dict(naso=.35, bag=.35, hollow=.5, crow=.3), blush=.1,
              browp=[(10.5, 49.5), (15, 51.5), (22, 52.6), (30, 52.6), (38, 50.8), (45, 47.4), (50.5, 43.0)], hairdo=lambda a: S.locks(a, S.back(.30, .04), 460, lambda q: .27 if q[1] > 60 else .22, .0086, height=.010, cling=.8, grav=.75, seg=10, hi='#4a4d68', back_bone='spine01', wander=.10))
    sh = cloth('#ddd3bd', '#a29a94', fold=1.); t = top(a, sh, -.06, 1.80, .015, .012, vee=(.62, .055), joints=1.5); collar(a, sh, .022, .045, 30, .03, off=.008, flare=.010); limb(a, sh, 1.78, .014, .016, .005, oid=22); pants(a, cloth('#2d2a33', fold=.9), .30, 2.0, .010, .008); belt(a, .26, LEATHER('#3a2c28'), .012, .004, .017, oid=9)
    P_, N = path_on(a, [(.040, .66), (.052, .52), (.058, .36)], t, .0165); bi, bw = near(a, P_)                      # a palm's length of green thread, patient and unskilled
    def stitch(s, pg, M, oid, flags):
        X, Nn = skin(f4(P_), f4(N), bi, bw, M); t_ = nz(np.gradient(X, axis=0)); sd = nz(np.cross(t_, Nn)); pg.stroke(X + Nn * .001, np.full(len(X), .0011), col=(.10, .42, .24)); r = np.random.default_rng(2)
        for i in range(0, len(X)): j = r.uniform(.0062, .0105); q = r.uniform(-.004, .004); pg.stroke(np.array([X[i] - sd[i] * j + t_[i] * q, X[i] + Nn[i] * .002, X[i] + sd[i] * j - t_[i] * q]) + Nn[i] * .002, np.full(3, .0013), col=(.12, .55, .30))
    a.extra.append(stitch); return a
@role
def zora(v=''):
    a = Actor('zora', dict(sex=0, age=.77, muscle=.62, weight=.66, height=.44, ideal=.4, cup=.62, head=.98, morphs=mf('head-round .4 cheek-volume .3 nose-scale-horiz .2 nose-point-width .3 lowerarm-muscle .9 lowerarm-scale-horiz .35 chin-prominent .1')), skin='#d79f7e', lips='#a85a4c', eyes='#6a4a30', hair='#8d8580', browc='#4c403c', brow=.95, lines=dict(naso=.6, bag=.55, fore=.45, crow=.7, frown=.15), blush=.7, hairdo=S.short(S.back(.4, .05), L=.058, n=260, height=.010, hi='#d5cfca'))
    d = cloth('#6f7f95', '#454f6b', fold=1.); top(a, d, .0, 1.02, .011, .008); rolled(a, d, 1.02); collar(a, cloth('#ddd6ca'), .018, .034, 14, .018, off=.010); ap = cloth('#d9ccb4', '#a79a92', fold=0); sk = skirt(a, cloth('#6f7f95', '#454f6b', fold=0), None, v=.24, L=.92, nv=54, flare=1.6, off=.014, oid=10, pleats=11, depth=.018); a.sheets = [sk, apron(a, ap, None, v=.27, L=.66, w=62, off=.030, host=sk)]; shoes(a, LEATHER('#4a3830'), .006); kerchief(a, cloth('#a94f3a', '#6f3230', fold=.7), hi='#d5cfca'); return a
KC, KN, KE = np.array([0, 26., 0]), nz(np.array([0, .82, -.57])), nz(np.array([0, .57, .82]))
def orlo(front=15., n=420, w=.0082, hi=None, L=.046):
    """the hair one sees between the forehead and the cloth: combed back, it goes in under the edge"""
    def f(a):
        h, s = headframe(a); q = (a.X - h) / s * 1000 - KC; u = q / np.maximum(np.linalg.norm(q, axis=1), 1e-6)[:, None]; fr = ss(.15, .85, (u @ KE) / np.maximum(np.hypot(u @ KE, u[:, 0]), 1e-6)); in_ = np.degrees(np.arccos(np.clip(u @ KN, -1, 1))) > 86 - front * fr - 6; k = len(a.parts)
        S.locks(a, S.back(.25, .10), n, L, w, mask=np.where(in_ & (q[:, 2] > -30) & (HAIRM > -9), HAIRM, -9), height=.0045, hi=hi, lift=.25, cling=.75, grav=.05)
        for p in a.parts[k:]: p[0].m.orlo = 1
    return f
def kerchief(a, m, oid=26, low=0., vol=.010, front=15., hi=None):
    """a cloth tied over the hair: from the hairline over the ears to the nape, with pleats that run to the knot"""
    from scipy.spatial import cKDTree; m = m.copy(); m[41] = 0; orlo(front, hi=hi)(a)
    h, s = headframe(a); c = np.array([0, 26 - low, 0.]); n = nz(np.array([0, .82, -.57])); e2 = nz(np.array([0, .57, .82])); e1 = np.array([1., 0, 0]); k = (ISHEAD > .4) & (HAIRM > -9); V = (a.X[k] - h) / s * 1000 - c; rv = np.linalg.norm(V, axis=1); kd = cKDTree(V / rv[:, None]); nu, nv = 72, 24; th = np.linspace(0, 2 * np.pi, nu, endpoint=False); ed = 86 - front * ss(.15, .85, np.cos(th)); ph = np.radians(2 + np.linspace(0, 1, nv)[None] * (ed - 2)[:, None]); D_ = np.cos(ph)[..., None] * n + np.sin(ph)[..., None] * (np.sin(th)[:, None, None] * e1 + np.cos(th)[:, None, None] * e2)
    d, i = kd.query(D_.reshape(-1, 3), k=24); r = np.where((d < .14) | (np.arange(24) == 0), rv[i], 0).max(1).reshape(nu, nv)
    for _ in range(9): r = np.maximum(r, r * .4 + (np.roll(r, 1, 0) + np.roll(r, -1, 0)) * .15 + (np.c_[r[:, :1], r[:, :-1]] + np.c_[r[:, 1:], r[:, -1:]]) * .15)
    bk = np.clip(-np.cos(th), 0, 1)[:, None]; w = np.sin(ph); r = r + 1000 * vol * (.75 + .9 * bk * np.sin(np.pi * np.clip(ph / ph[:, -1:], 0, 1))) + 3.4 * bk ** .6 * w ** 1.5 * np.abs(np.sin(th[:, None] * 8.5 + .6 * np.sin(ph * 5))) + 1.1 * np.sin(th[:, None] * 5 + ph * 7) * w; r[:, -1] -= 4.; r[:, -2] += 1.2
    X = h + (c + D_ * r[..., None]) / 1000 * s; m0 = grid(X, closed_u=True) if 'closed_u' in grid.__code__.co_varnames else grid(np.concatenate([X, X[:1]])); m0 = m0 if ((m0.P - (h + c / 1000 * s)) * m0.N).sum(1).mean() > 0 else Mesh(m0.P, m0.T[:, ::-1]); m0.A[:, 2] = 1; m0.A[:, 7] = .5; m0.R = m0.P.copy(); kt = cKDTree(m0.P)
    for pt, mt, o, _ in a.parts:
        if not isinstance(mt, list) and mt[0] == 12: q = (pt.m.P - h) / s * 1000 - c; l = np.linalg.norm(q, axis=1); u_ = q / np.maximum(l, 1e-6)[:, None]; cp = u_ @ n; fr = ss(.15, .85, (u_ @ e2) / np.maximum(np.hypot(u_ @ e2, u_ @ e1), 1e-6)); ok_ = ~(cp > np.cos(np.radians(86 - front * fr - 4.5)) if getattr(pt.m, 'orlo', 0) else (cp > .03) | (q[:, 2] > -62))[pt.m.T].any(1); pt.m.T = i4(pt.m.T[ok_]); pt.m.G = pt.m.G[ok_] if len(np.atleast_1d(pt.m.G)) == len(ok_) else pt.m.G
    a.onhead(m0, m, oid); kn = h + (c + (-e2 * float(r[nu // 2, -1]) + n * 3)) / 1000 * s; tl = lambda q, w_: ribbon_(kn, [kn + np.array(v) * s for v in q], w_ * s)
    a.onhead(join([ball(kn, .014 * s, 6, (1.25, .9, .9)), tl([(.012, -.022, -.018), (.020, -.055, -.020), (.030, -.100, -.010)], .021), tl([(-.010, -.024, -.016), (-.020, -.060, -.022), (-.022, -.112, -.016)], .019)]), m, oid)
def ribbon_(p0, pts, w, th=.0022):
    """the loose end of a knot: a leaf of cloth, folded once"""
    Q = np.array([p0, *pts], float); t = np.linspace(0, len(Q) - 1, 12); P_ = np.stack([np.interp(t, np.arange(len(Q)), Q[:, k]) for k in range(3)], 1)
    for _ in range(2): P_[1:-1] = P_[1:-1] * .5 + (P_[:-2] + P_[2:]) * .25
    u = np.linspace(0, 1, 12); W = w * np.interp(u, [0, .15, .75, .93, 1], [.30, .7, 1., .8, .12]); d = nz(np.gradient(P_, axis=0)); sd = nz(np.cross(d, np.array([0, 0, 1.]))); nn = nz(np.cross(sd, d)); a = np.linspace(0, 2 * np.pi, 14, endpoint=False); X = P_[:, None] + sd[:, None] * (np.cos(a)[None, :, None] * W[:, None, None] * .5) + nn[:, None] * ((np.sin(a)[None, :] * th + (np.cos(2 * a) * .5)[None] * (W * .22)[:, None])[..., None]); m = grid(X, closed_v=True); c = X.mean(1).repeat(14, 0); return m if ((m.P[:len(c)] - c) * m.N[:len(c)]).sum(1).mean() > 0 else Mesh(m.P, m.T[:, ::-1])
@role
def danil(v=''):
    a = Actor('danil', dict(sex=1, age=.46, muscle=.55, weight=.42, height=.56, ideal=.7, head=.97, morphs=mf('head-oval .2 ear-wing .4 nose-scale-vert .2')), skin='#dca688', eyes='#6a4a30', hair='#3d2a20', brow=1., blush=.45, hairdo=S.short(S.crown((-6, 140, -36), .35), L=.050, n=270, w=.0078, height=.018, jitter=.45, wander=.35))
    sh = cloth('#ded6c6', '#a79fa3', fold=1.); top(a, sh, -.05, 1.0, .012, .010, vee=(.80, .032)); rolled(a, sh, 1.0); collar(a, sh, .020, .036, 20, .02, off=.012); pants(a, cloth('#5b5c66', '#383a48', fold=1.), .30, 2.02, .012, .009); shoes(a, LEATHER('#4a3830'), .007); ap = cloth('#cdbfa6', '#9a8d88', fold=0); a.sheets = [apron(a, ap, None, v=.27, L=.60, w=58, off=.024)]
    if v != 'pulito': # flour on one cheek until his mother wipes it off
        m = np.exp(-(((MAP[:, 0] - 37) / 16) ** 2 + ((MAP[:, 1] - 2) / 14) ** 2) * 1.) * (MAP[:, 2] > 30) * (ISHEAD > .5) * (.75 + .25 * np.sin(MAP[:, 0] * 1.3) * np.sin(MAP[:, 1] * 1.7)); m = ss(.30, .52, m)[:, None]; a.A[:, 4:7] = a.A[:, 4:7] * (1 - m) + np.array([min(1.5, .96 / c) for c in a.skinc]) * m; a.A[:, 7] *= 1 - m[:, 0]
    return a

# ================================================================ hats, plaits, blankets
def _crownpts(a, y, tilt=0, z=0, grow_=1.):
    h, s = headframe(a); return h + np.array([0, y, z]) / 1000 * s, s * grow_
def hat(a, m, r=.094, brim=.066, h=.095, y=92, tilt=-9, dip=.012, band=None, dent=0., oid=27, curl=.0):
    """a round hat: crown and brim"""
    c, s = _crownpts(a, y, z=-14); q = qa((1, 0, 0), tilt); up = qr(q, [0, 1., 0])
    for pt, mt, o, _ in a.parts: # the hair under a hat stays under the hat
        if not isinstance(mt, list) and mt[0] == 12: z_ = (pt.m.P - (c - up * .004)) @ up; ok_ = (z_[pt.m.T] < 0).all(1); pt.m.T = i4(pt.m.T[ok_]); pt.m.G = pt.m.G[ok_] if len(np.atleast_1d(pt.m.G)) == len(ok_) else pt.m.G
    L_ = lathe([(0, h), (r * .62, h * .985), (r * .88, h * .90), (r * .985, h * .55), (r, 0), (r * 1.005, -.002), (r + brim * .5, -.004 + curl * .3), (r + brim, -dip + curl), (r + brim, -dip - .004 + curl), (r + brim * .5, -.009 + curl * .3), (r * .98, -.008), (r * .96, h * .5)], 44, 'y'); L_.P = f4(L_.P * [.90 * s, s, 1.12 * s]); X = L_.P
    if dent: t = ss(h * .6 * s, h * s, X[:, 1]); X[:, 1] -= dent * t * np.exp(-(X[:, 0] / (.022 * s)) ** 2) * (X[:, 2] > -.08); X[:, 0] *= 1 - .22 * t * ss(0, .1, X[:, 2])
    L_.N = normals(L_.P, L_.T); L_.A[:, 0] = np.arctan2(X[:, 0], X[:, 2]) * r; a.onhead(place(L_, c, q), m, oid)
    if band is not None: b = lathe([(r * 1.0, .002), (r * 1.02, .003), (r * 1.015, .024), (r * .99, .025)], 44, 'y'); b.P = f4(b.P * [.90 * s, s, 1.12 * s]); a.onhead(place(b, c, q), band, oid + 1)
def plait(a, p0, p1, m, r=.013, n=9, oid=28, bone='head', bow=None):
    """a plait: beads of hair that hang from p0 to p1 (metres from the head joint, scaled)"""
    h, s = headframe(a); P0, P1 = h + np.array(p0) * s, h + np.array(p1) * s; ms = []
    for i in range(n): t = i / (n - 1); c = P0 + (P1 - P0) * t + np.array([0, 0, -.012 * np.sin(t * 3.14)]) * s; ms.append(place(ball((0, 0, 0), r * s * (1.05 - .45 * t), 7, (1.15, 1.25, .95)), c, qa((0, 0, 1), 24 if i % 2 else -24)))
    q = join(ms); a.onhead(q, m, oid)
    if bow is not None: a.onhead(place(ball((0, 0, 0), r * s * 1.1, 6, (1.7, .6, .8)), P1, ID), bow, oid + 1)
def longhair(a, L=.36, n=440, w=.0084, col=None, hi=None, dirs=None, **k): S.locks(a, dirs or S.fall(3), n, lambda q: L * (1. if q[2] < 20 else .92), w, height=.008, lift=.10, cling=1.05, grav=1.25, seg=11, back_bone='spine01', wander=.10, **{**dict(hi=hi), **k})
def mirrorface(a):
    """a mirror where the face should be"""
    h, s = headframe(a); L_ = lathe([(0, .010), (.050, .009), (.070, .004), (.074, -.002), (.070, -.010), (0, -.012)], 48, 'z'); L_.P = f4(L_.P * [1. * s, 1.34 * s, 1.5 * s]); L_.N = normals(L_.P, L_.T); L_.G[:] = (L_.P[L_.T].mean(1)[:, 2] < .004 * s); c = h + np.array([0, 24, 92]) / 1000 * s; front = L_.T[L_.G == 0]; rimt = L_.T[L_.G == 1]; g = L_.copy(); g.T = i4(front); g.G = i4(np.zeros(len(front))); r = L_.copy(); r.T = i4(rimt); r.G = i4(np.zeros(len(rimt)))
    a.onhead(place(g, c, ID), mat('mirror', '#b9c6d3', '#dfe8ef', '#7f8a99', '#2b303a', gloss=0, rim=0), 31); a.onhead(place(r, c, ID), FE('#6d747e'), 32); K = lathe([(.066, -.004), (.0735, -.010), (.079, -.026), (.084, -.052), (.0855, -.074), (.080, -.090)], 48, 'z'); K.P = f4(K.P * [1. * s, 1.34 * s, 1. * s]); K.N = normals(K.P, K.T); K.G = i4(np.zeros(len(K.T))); a.onhead(place(K, c, ID), cloth('#6f747c', '#434854', fold=0), 33); a.mirror = True; a.masked = True; a.hide |= (ISHEAD > .4) & (MAP[:, 2] > 25) & (MAP[:, 1] > -75); a.lines = dict(crease=0, wing=0, nostril=0, under=0)
def person(name, sex=1, age=.55, h=.5, w=.5, m=.5, skin='#d9a27e', hair='#4a3526', eyes='#5d4a35', face='', do=None, **k): return Actor(name, dict(sex=sex, age=age, muscle=m, weight=w, height=h, ideal=.6, head=k.pop('head', .97), morphs=mf(face) if face else {}, **{q: v for q, v in ((q, k.pop(q, None)) for q in ('race', 'cup', 'shoulders')) if v is not None}), skin=skin, hair=hair, eyes=eyes, hairdo=do, **k)
def dress(a, c, c1=None, L=.86, sl=1.9, apr=None, neck=(1.03, .12), belt_=None, col=None, flare=1.6, pleats=11, sw=None):
    d = cloth(c, c1, fold=1.); top(a, d, .0, sl, .011, .008, neck=neck); a.sheets = [skirt(a, cloth(c, c1, fold=0), None, v=.24, L=L, nv=50, flare=flare, off=.014, oid=10, pleats=pleats, depth=.018)]
    if sl < 1.3: rolled(a, d, sl)
    if col: collar(a, cloth(col), .018, .034, 14, .018, off=.010)
    if apr: ap = cloth(apr, fold=0); a.sheets.append(apron(a, ap, None, v=.27, L=L * .72, w=60, off=.030, host=a.sheets[0]))
    if belt_: belt(a, .27, LEATHER(belt_), .012, .005, .014, oid=9)
    return d
def suit(a, c, c1=None, shirt='#d9d2c6', trousers=None, L=.30, sl=1.92, wide=.05):
    """an old jacket over a shirt"""
    top(a, cloth(shirt, fold=.4), .1, .3, .006, 0, oid=2, neck=(1.05, .09)); j = top(a, cloth(c, c1, fold=1.), .0, sl, .022, .010, oid=3, open=(wide * .5, wide, wide * .8), soft=9, joints=1.2); pants(a, cloth(trousers or c, c1, fold=1.), .30, 2.03, .013, .010); collar(a, cloth(shirt), .026, .036, 12, .018, off=.010); tails(a, cloth(c, c1, fold=0), v=.10, L=L - .05, off=.0225, arc=12); return j

# ================================================================ the others with a name, or without
@role
def cameriera(v=''):
    """the night shift, on the state road"""
    a = person('cameriera', 0, .66, .44, .58, .4, '#d8a482', '#6a4632', '#5a4a3a', 'head-round .3 cheek-bones .3 nose-scale-horiz .2', lambda a: longhair(a, .26, 420, .0088, hi='#a07a5a'), cup=.5, lines=dict(naso=.45, bag=.55, crow=.35, fore=.25), blush=.3, lips='#b04a48')
    dress(a, '#c96a78', '#8a3c50', .72, 1.2, apr='#f2eee2', col='#f6f2e8'); shoes(a, LEATHER('#e8e2d6')); return a
@role
def uomo(v=''):
    """a man dressed in white, who likes to be told things"""
    a = person('uomo', 1, .60, .56, .42, .4, '#e4bc9e', '#d8d4cc', '#8ea8c8', 'head-oval .4 cheek-bones .3 nose-scale-vert .25 chin-height .2', S.short(S.back(.45, .1), L=.060, n=300, w=.0075, height=.012, hi='#f4f2ec'), browc='#a8a49c', brow=.9, lines=dict(naso=.3, bag=.2, fore=.3))
    suit(a, '#f4f2ec', '#c0c0d0', shirt='#ffffff', sl=1.92); shoes(a, LEATHER('#e4e0d8', '#a8a4a0')); return a
@role
def valeria(v=''):
    """the laughing woman of the portrait: warm hair, a pale dress"""
    a = person('valeria', 0, .56, .50, .42, .45, '#e6b494', '#6a3a22', '#4a6a5a', 'head-oval .4 cheek-bones .3 mouth-angles-up .4 eye-scale .1', lambda a: longhair(a, .34, 440, .0086, hi='#a86a44'), cup=.45, blush=.3, browc='#4a2a1a', lips='#b4564e')
    dress(a, '#ece2c8', '#bcae90', .92, 1.9); return a
@role
def rossa(v=''):
    """the girl on the moor: her lips never move"""
    a = person('rossa', 0, .46, .50, .36, .45, '#ecc4a8', '#a8431f', '#5a8a6a', 'head-oval .4 cheek-bones .4 nose-point-up .25 eye-scale .15', lambda a: longhair(a, .40, 460, .0088, hi='#e58a4a'), cup=.4, blush=.35, browc='#8a3a1e', lips='#b0564a')
    dress(a, '#5e4a45', '#382b33', .92, 1.93); m = cloth('#6f2a26', '#3d1820', fold=0); a.sheets.append(cape(a, m, cloth('#45232a', fold=0), L=1.36, flare=1.7, spread=140, depth=.024, thick=.022, fat=1.2, over=True)); shoes(a, LEATHER('#3b2a24')); return a
@role
def bimbo(v=''):
    a = person('bimbo', 1, .125, .5, .4, .4, '#e6b797', '#9a5a30', '#6a7f5a', KID, S.short(S.crown((8, 140, -30), .5), L=.050, n=240, w=.008, height=.014, jitter=.35, wander=.3), head=1.08, blush=.4); top(a, cloth('#7a7a62', '#4c4b46', fold=1.), -.05, 1.9, .012, .008); pants(a, cloth('#564840', fold=1.), .3, 2.0, .010, .008); shoes(a, LEATHER('#4a382c')); return a
@role
def bimba(v=''):
    a = person('bimba', 0, .105, .5, .4, .4, '#ecc2a4', '#b06a38', '#5f86a0', KID, lambda a: longhair(a, .20, 330, .008, hi='#e0a060'), head=1.09, blush=.45); dress(a, '#8a7a58', '#5a4d44', .40, 1.9, flare=1.7); shoes(a, LEATHER('#4a382c')); return a
@role
def morgan(v=''): # five, out of bed
    a = person('morgan', 0, .098, .5, .4, .4, '#e8b99a', '#3a2620', '#4a3022', KID, lambda a: longhair(a, .22, 360, .008, hi='#6a4838'), head=1.09, blush=.45); top(a, cloth('#c9d6e8', '#8c98b8', fold=1.), -.05, 1.86, .014, .009); pants(a, cloth('#c9d6e8', '#8c98b8', fold=1.), .3, 1.92, .013, .009); return a
@role
def carl(v=''):
    a = person('carl', 1, .146, .5, .45, .4, '#e5b698', '#6a4a30', '#5f7f9a', KID + ' head-round .2', S.short(S.part_at(24, .4, .2), L=.036, n=260, w=.0076, height=.008, cling=1.3, hi='#b58a5a'), head=1.07, blush=.5)
    p = cloth('#59406a', '#33243f', fold=.8); top(a, p, -.02, 1.92, .013, .008); collar(a, cloth('#efe8da'), .024, .044, 12, .02, off=.010); buttons(a, 0, .1, .85, 5, GOLD(), .007, .018); limb(a, GOLD(), 1.80, .004, .015, .003, oid=22); pants(a, cloth('#3c3340', fold=.8), .3, 1.10, .012, .008); shoes(a, LEATHER('#2b2224')); limb(a, cloth('#e4ddd0'), 1.5, .050, .004, .002, leg=True, oid=33)
    if v == 'notte': a2 = a
    if v == 'zucchero': m = ss(.35, .55, np.exp(-(((MAP[:, 0] - 6) / 13) ** 2 + ((MAP[:, 1] + 52) / 8) ** 2)) * (MAP[:, 2] > 30) * (ISHEAD > .5) * (.8 + .2 * np.sin(MAP[:, 0] * 2.3)))[:, None]; a.A[:, 4:7] = a.A[:, 4:7] * (1 - m) + np.array([min(1.6, 1. / c) for c in a.skinc]) * m
    return a
@role
def vera(v=''):
    a = person('vera', 0, .78, .42, .55, .4, '#dcae90', '#9a9692', '#6a7078', 'head-round .3 cheek-volume -.2 nose-hump .3 chin-prominent -.1 nose-scale-vert .2', S.several(S.short(S.part_at(-20, .3, .3), L=.075, n=300, w=.0075, height=.012, cling=1., hi='#e0dedb')), cup=.55, lines=dict(naso=.6, bag=.6, fore=.4, crow=.6), browc='#77726e')
    dress(a, '#59646e', '#363d4c', .74, 1.9, col='#cfc7ba'); j = top(a, cloth('#8a7a68', '#574a48', fold=1.), .16, 1.86, .026, .011, oid=3, open=(.055, .045, .05), soft=9); shoes(a, LEATHER('#3a2e2a')); return a
@role
def nandi(v=''):
    a = person('nandi', 0, .104, .5, .4, .4, '#8a5a3e', '#1e1716', '#3a2418', KID, S.short(S.back(.45, .05), L=.040, n=260, w=.0072, height=.008, cling=1.5, hi='#4a3a34'), head=1.09, race=(1, 0, 0), blush=.25, browc='#1e1716'); h = S.hairmat('#1e1716', '#4a3a34')
    for g in (1, -1): plait(a, (g * .070, .070, -.050), (g * .104, -.060, -.030), h, .014, 8, 28, bow=cloth('#e2a23c'))
    dress(a, '#d9792f', '#9a4a2a', .36, .55, flare=1.8, neck=(1.03, .08)); shoes(a, LEATHER('#5a4030')); return a
@role
def banditore(v=''):
    a = person('banditore', 1, .80, .60, .28, .4, '#d8b093', '#c9c5bf', '#6a7480', 'head-rectangular .4 cheek-volume -.6 nose-scale-vert .5 nose-hump .5 chin-height .3 cheek-bones .5', S.several(S.short(S.back(.3, .1), L=.060, n=170, w=.007, height=.010, mask=HAIRM - 9 * (MAP[:, 1] > 96)), fullbeard(.030, 420, .0030, dark=.9)), lines=dict(naso=.7, bag=.7, fore=.7, hollow=.7, crow=.6), browc='#a8a39d')
    d = cloth('#8a3b2c', '#54222a', fold=1.); top(a, d, .0, 1.9, .014, .010); a.sheets = [skirt(a, cloth('#8a3b2c', '#54222a', fold=0), None, v=.24, L=.98, nv=54, flare=1.5, off=.016, oid=10, pleats=9, depth=.018)]; belt(a, .28, BRONZE(), .020, .005, .018, oid=9); shoes(a, LEATHER('#3b2a24'))
    st = cloth('#d9b35c', '#9a7236', fold=.3); [strap(a, [(g * .075, 1.0), (g * .065, .75), (g * .055, .5), (g * .05, .30)], st, .024, .004, .016) for g in (1, -1)]; limb(a, st, 1.8, .022, .018, .004, oid=22); return a
def _pes(i):
    r = np.random.default_rng(40 + i); sk = ['#d9a07c', '#a8714e', '#7a4c34', '#e0b090', '#c08a62', '#8f5d42'][i]; a = person(f'pesatore{i}', 1, .55 + .05 * r.random(), .60 + .06 * r.random(), .7 + .2 * r.random(), .9, sk, ['#3a2a20', '#2a1e1a', '#1c1517', '#7a5a38', '#8a8580', '#1e1a1c'][i], face=['head-square .5 chin-width .3', 'head-round .5 nose-scale-horiz .3', 'head-oval .3 nose-width2 .4', 'head-rectangular .4 nose-hump .4', 'head-square .3 cheek-volume .4', 'head-triangular .3 cheek-bones .4'][i], do=[None, fullbeard(.012, 420, .0032), None, S.short(S.back(.5, .2), L=.03, n=220), S.several(S.short(S.back(.3, .1), L=.025, n=200), fullbeard(.0080, 1000, .0011, dark=.9, paint=.6)), S.short(S.crown(), L=.02, n=240)][i], race=(1, 0, 0) if i in (2, 5) else None, lines=dict(naso=.4, bag=.4, fore=.4)); 
    if i in (0, 2): a.scalp = False
    pants(a, cloth('#4b4038', '#2e2830', fold=1.), .3, 1.6, .012, .009); boots(a, LEATHER('#33261f'), 1.45, .012, '#1b1614'); anatomy(a, .9, abs_=.4); m = LEATHER('#6b4a32', '#40291f', fold=0); a.sheets = [apron(a, m, None, v=.25, L=.62, w=62, off=.018)]; limb(a, LEATHER('#4a3226'), 1.72, .030, .006, .006, oid=32); return a
for _i in range(6): CAST[f'pesatore{_i}'] = (lambda i: lambda v='': _pes(i))(_i)
@role
def dragan(v=''):
    a = person('dragan', 1, .64, .48, .58, .5, '#dba684', '#2e2320', '#5a4430', 'head-round .3 nose-scale-horiz .3 nose-hump .3 chin-width .2 cheek-volume .2', S.several(S.short(S.part_at(20, .3, .3), L=.034, n=230, height=.009), lambda a: S.locks(a, lambda p, s: np.stack([np.sign(p[:, 0]) * 1.4, -.5 - 0 * p[:, 0], .2 + 0 * p[:, 0]], 1), 130, .024, .0036, height=.004, cling=.6, grav=.4, seg=6, mask=np.minimum(np.minimum(MAP[:, 1] + 27.5, -11 - MAP[:, 1]), 27 - np.abs(MAP[:, 0])))), lines=dict(naso=.5, bag=.5, fore=.4, crow=.5), browp=None)
    suit(a, '#3f3a40', '#25222b', '#e6dfd2'); top(a, cloth('#7a3a34', '#4f2428', fold=.4), .2, .2, .012, .002, oid=5, vee=(.72, .04), neck=(1.03, .1)); shoes(a, LEATHER('#1f1a1a')); v != 'capo' and hat(a, cloth('#1c1a20', '#0e0d12', fold=0, gloss=.25, gpow=20), .096, .060, .108, 80, -6, .006, cloth('#4a4650'), .016, curl=.006); return a
@role
def walt(v=''):
    a = person('walt', 1, .82, .46, .5, .45, '#dba27c', '#c4bfb8', '#6f8494', 'head-round .3 nose-point-width .4 nose-scale-horiz .3 cheek-volume -.2 ear-wing .4', S.several(S.short(S.back(.3, .1), L=.040, n=230 if v == 'capo' else 160, w=.007, height=.010, mask=HAIRM - (0 if v == 'capo' else 9) * (MAP[:, 1] > 92)), fullbeard(.0145, 430, .0044, col='#d8d2c8', dark=.90, paint=.9, line=.38, black=-3)), lines=dict(naso=.7, bag=.7, fore=.6, crow=.8), browc='#a29c94', stubble=.3)
    top(a, cloth('#b9a07a', '#7f6656', fold=1.), -.03, 1.0, .013, .010, vee=(.86, .02)); rolled(a, cloth('#b9a07a', '#7f6656'), 1.0); p = cloth('#4f5f74', '#303a50', fold=1.); pants(a, p, .34, 1.98, .015, .011)
    for g in (1, -1): strap(a, [(g * .075, .34), (g * .080, .6), (g * .085, 1.0)], cloth('#4a3a30'), .014, .003, .016, oid=11); strap(a, [(g * .055, .34), (g * .062, .6), (g * .085, 1.0)], cloth('#4a3a30'), .014, .003, .016, oid=11, side=-1)
    collar(a, cloth('#b9a07a', '#7f6656'), .018, .034, 16, .02, off=.012); shoes(a, LEATHER('#4a3626')); v != 'capo' and hat(a, mat('wood', '#dcb866', '#a87b3a', scale=26, rim=.8), .098, .105, .095, 80, -8, .018, cloth('#7a4a34'), .010); return a
@role
def irina(v=''):
    a = person('irina', 0, .57, .48, .36, .45, '#e2b294', '#5a3c2c', '#6a5a44', 'head-oval .4 cheek-volume -.4 cheek-bones .4 nose-scale-vert .15', lambda a: longhair(a, .30, 420, .0088, hi='#8f6a50'), cup=.45, lines=dict(naso=.35, bag=.55, fore=.25), blush=.3)
    dress(a, '#7d8a90', '#4d586a', .80, 1.9); return a
@role
def luka(v=''):
    a = person('luka', 1, .125, .48, .34, .35, '#e6b89c', '#4a3224', '#6a5a44', KID, S.short(S.crown((6, 140, -30), .5), L=.050, n=250, w=.008, height=.010, jitter=.3, wander=.25), head=1.09, blush=.35); top(a, cloth('#b8b4a4', '#7d7a80', fold=1.), -.10, 1.9, .012, .009); pants(a, cloth('#6a5a4c', fold=1.), .3, 1.7, .010, .008); return a
@role
def ruta(v=''):
    a = person('ruta', 0, .62, .46, .42, .6, '#d39a72', '#2c1f1c', '#4a3322', 'head-triangular .3 cheek-bones .5 nose-hump .35 chin-prominent .3', S.several(S.short(S.back(.3, .05), L=.07, n=300, height=.012, hi='#5a4038')), cup=.45, lines=dict(naso=.4, bag=.35, crow=.45, frown=.2))
    top(a, cloth('#8f8a5a', '#5a563f', fold=1.), -.02, 1.0, .010, .008); rolled(a, cloth('#8f8a5a', '#5a563f'), 1.0); j = top(a, LEATHER('#6a4632', '#3e2a24'), .02, .12, .020, .005, oid=3, open=(.05, .055, .06), soft=9); m = LEATHER('#7a553c')
    for g in (1, -1): pocket(a, g * .085, .30, .030, .15, m, .026, j, True, FE(), oid=19); pocket(a, g * .088, .62, .022, .10, m, .026, j, True, None, oid=23)
    pants(a, cloth('#4a4f5a', '#2f323f', fold=1.), .32, 1.6, .012, .010); boots(a, LEATHER('#3a2a22'), 1.45, .010); belt(a, .20, LEATHER('#4a3428'), .020, .006, .016, oid=9, buckle=(.022, .022, FE())); kerchief(a, cloth('#c0552f', '#7f332b', fold=.6), hi='#5a4038')
    if v == 'grembiule': a.sheets = [skirt(a, cloth('#e8e0cc', '#b8ac98', fold=0), None, v=.22, L=.52, arc=(-52, 52), nv=26, flare=1.15, off=.034, oid=12)]; belt(a, .23, cloth('#e8e0cc'), .016, .004, .030, oid=13)
    return a
@role
def osk(v=''):
    a = person('osk', 1, .60, .84, .92, .95, '#d6a07e', '#6a4a34', '#5a6a70', 'head-square .7 chin-width .6 measure-neck-circ .8 nose-scale-horiz .4', S.several(S.short(S.back(.5, .2), L=.018, n=240), fullbeard(.010, 460, .0030)), head=.90, shoulders=.03, lines=dict(naso=.4, bag=.5, fore=.5))
    top(a, cloth('#5b6a62', '#38433f', fold=1.), -.05, .40, .016, .012, neck=(1.04, .08)); pants(a, cloth('#5a4a3e', '#382e2c', fold=1.), .3, 1.6, .016, .012); boots(a, LEATHER('#33261f'), 1.45, .012); belt(a, .22, LEATHER('#4a3428'), .030, .007, .018, oid=9, buckle=(.034, .032, FE())); return a
@role
def mirela(v=''):
    a = person('mirela', 0, .60, .44, .44, .45, '#dfae8e', '#6a4732', '#5a6a4a', 'head-round .3 cheek-volume .2 nose-point-up .2', S.several(S.short(S.part_at(0, .3, .2), L=.080, n=320, height=.012, cling=1.1, hi='#9a6f50'), lambda a: bun(a, '#6a4732', (0, 40, -96), .036, 80, '#9a6f50')) if False else S.several(S.short(S.part_at(0, .3, .2), L=.080, n=320, height=.012, cling=1.1, hi='#9a6f50'), bun('#6a4732', (0, 40, -96), .036, 80, '#9a6f50')), cup=.5, lines=dict(naso=.3, bag=.35), blush=.35)
    dress(a, '#6f5a6a', '#443747', .79 if v else .88, 1.9); shawl(a, cloth('#e8b93a', '#b07a2a', fold=1.), v0=.60, arms=.75); v and put(a, shell(a, zone(legs=2.12, leg0=.55), .0035, 2, joints=0, shoe=False, cut=trim(leg=2.03)), cloth('#8a6a70', '#5a4450', fold=0), 4); [shoes(a, LEATHER('#4a342a') if not q else cloth('#d8302c', '#8a1c28', fold=.4), solo=S_, oid=5 + 2 * q, **(dict(sole='#f4ece0', off=.017, toe=.045, top=.060, soleh=.026) if q else {})) for q, S_ in {'': ((0, 'LR'),), 'una': ((0, 'R'),), 'mezza': ((0, 'R'), (1, 'L')), 'sola': ((1, 'L'),), 'rosse': ((1, 'LR'),)}[v]]; return a
@role
def guardia(v=''):
    a = person('guardia', 1, .55, .60, .5, .6, '#8f8b88', '#33343a', '#444444', '', None, scalp=False, brow=0); g = cloth('#7f858d', '#4b505e', fold=.6, rim=.9); top(a, g, .0, 1.93, .012, .006); collar(a, g, .048, .02, 5, 0, off=.010, flare=.002, stand=True, v=1.02); pants(a, cloth('#5a5f69', '#363a47', fold=.6), .3, 1.6, .010, .007); boots(a, LEATHER('#23252c'), 1.2, .011, '#121318'); belt(a, .26, LEATHER('#23252c'), .024, .006, .016, oid=9, buckle=(.024, .024, FE('#c3c8cf'))); buttons(a, 0, .34, .92, 6, FE('#c3c8cf'), .007, .017); strap(a, [(-.13, .93), (.0, .6), (.13, .29)], LEATHER('#23252c'), .016, .005, .017, oid=11)
    a.sheets = [skirt(a, cloth('#7f858d', '#4b505e', fold=0), cloth('#3a3e4a', fold=0), v=.22, L=.52, arc=(16, 344), nv=46, nu=12, flare=1.35, off=.016, oid=10, pleats=6, depth=.010)]
    put(a, shell(a, zone(arms=9, arm0=1.86, hands=True), .004, 1, joints=0), cloth('#e4e6e8', fold=0), 5); helm(a, g); mirrorface(a); return a
def helm(a, m, oid=29):
    """a close grey hood that hides the hair and the ears"""
    k = (ISHEAD > .4) & (MAP[:, 2] < 40) & (MAP[:, 1] > -95); T = FT_[k[FT_].all(1)]; vv, inv = np.unique(T, return_inverse=True); t = inv.reshape(-1, 3); P_ = laplace(a.X[vv], t, 26, .5) + nz(laplace(a.N[vv], t, 14, .5)) * .012; a.onhead(Mesh(P_, t), m, oid)
@role
def guercia(v=''):
    a = person('guercia', 0, .58, .62, .5, .92, '#c98f68', '#3a2620', '#4a6a50', 'head-square .3 cheek-bones .6 chin-width .2 nose-hump .4 nose-greek .3', S.short(S.back(1.2, .2), L=.055, n=280, w=.008, height=.022, jitter=.4, hi='#7a4a34', mask=np.where(np.abs(MAP[:, 0]) > 42, -9, HAIRM)), cup=.4, shoulders=.012, lines=dict(naso=.45, bag=.3, frown=.5, hollow=.35), scars=[([(30, 66), (31, 52), (30, 36), (26, 18)], [.3, 1.2, 1.2, .3])])
    top(a, LEATHER('#4a3a34', '#2b2226'), .05, .10, .014, .004, neck=(1.0, .16)); pants(a, cloth('#5b4038', '#36262a', fold=1.), .32, 1.6, .010, .008); boots(a, LEATHER('#33261f'), 1.25, .012); belt(a, .24, LEATHER('#6a4630'), .030, .008, .016, oid=9, buckle=(.034, .034, BRONZE())); pads(a, IRON('#5a5550'), .086, (1.05, .72, 1.05), .028, .010, oid=14, n=2, sides=(-1,)); strap(a, [(.12, .93), (.0, .62), (-.13, .30)], LEATHER('#6a4630'), .024, .006, .018, oid=11)
    for t in (1.40, 1.62, 1.84): limb(a, LEATHER('#6a4630'), t, .016, .004, .005, oid=32)
    h, s = headframe(a); e = lathe([(0, .004), (.017, .003), (.021, -.002), (0, -.004)], 20, 'z'); e.P = f4(e.P * [1.05, .9, 1] * s); a.onhead(place(e, h + np.array([29.3, 40, 97]) / 1000 * s, qa((0, 1, 0), 14)), LEATHER('#241c1c'), 30); g = np.linspace(0, 2 * np.pi, 60); r = np.stack([np.sin(g) * 78, 52 + 22 * np.cos(g - .5) * 0 + 18 * np.sin(g), np.cos(g) * 99 - 2], 1); d, i = cKDTree(a.X).query(h + r / 1000 * s); P_ = a.X[i] + a.N[i] * .004; P_ = laplace_line(P_, 6); a.onhead(tube(P_, .0028, 6), LEATHER('#241c1c'), 30); return a
def laplace_line(P_, n):
    P_ = P_.copy()
    for _ in range(n): P_ = P_ * .5 + (np.roll(P_, 1, 0) + np.roll(P_, -1, 0)) * .25
    return P_
@role
def cappotto(v=''):
    """the woman who holds a man's coat"""
    a = person('cappotto', 0, .58, .50, .42, .45, '#e0b092', '#3a2a24', '#5a6a80', 'head-oval .4 cheek-bones .3', S.short(S.part_at(-18, .3, .15), L=.095, n=320, w=.008, height=.013, cling=1., hi='#6a4d40'), cup=.45, lines=dict(naso=.3, bag=.45)); dress(a, '#7a8f8a', '#4b5a60', .80, 1.9, col='#e0d8c8'); shoes(a, LEATHER('#3a2e2a')); return a
@role
def vecchio(v=''):
    a = person('vecchio', 1, .86, .44, .40, .45, '#cf9670', '#cfcac3', '#6a7a80', 'head-round .2 cheek-volume -.6 nose-point-width .5 nose-scale-vert .3 chin-prominent .2 ear-wing .3', S.several(S.short(S.back(.3, .1), L=.045, n=150, height=.010, mask=HAIRM - 9 * (MAP[:, 1] > 92)), fullbeard(.022, 420, .0030, dark=.95)), lines=dict(naso=.7, bag=.8, fore=.8, crow=.9, hollow=.5), browc='#aca69e'); top(a, cloth('#a58f70', '#6c5a50', fold=1.), -.04, 1.0, .014, .011, vee=(.80, .03)); rolled(a, cloth('#a58f70', '#6c5a50'), 1.0); pants(a, cloth('#5b5048', '#3a3236', fold=1.), .32, 1.9, .015, .011); shoes(a, LEATHER('#4a3626')); belt(a, .25, LEATHER('#3a2c26'), .010, .005, .016, oid=9); a.sheets = [cape(a, cloth('#4a3b34', '#2f2627', fold=.6), cloth('#6b4a3a', fold=0), L=1.02, flare=1.12, spread=166, depth=.012, pleats=7, thick=.02, fat=1.14)] if v == 'cappotto' else getattr(a, 'sheets', []); v == 'cappotto' and collar(a, cloth('#3d302b', '#2a2122'), h=.050, fold=.062, gap=22, off=.024, flare=.03); return a

# ================================================================ people without a name: always different, always the same for the same number
SK = ['#e6b898', '#dba684', '#cf9468', '#b57a52', '#8f5d42', '#6f4632', '#e9c4a8', '#c98f68']; HR = ['#2a1f1c', '#4a3324', '#6a4a30', '#8d6a42', '#1c1719', '#8f8a86', '#a8683a', '#c9a868', '#5a4038', '#d0ccc6']
PALS = dict(doomstadt=['#6f7f95', '#8a7a68', '#a08a6c', '#7a5a52', '#5f6f62', '#8f8a96', '#b9a07a', '#59566a'], helios=['#a8482c', '#d9a24a', '#2f6f74', '#6a6a42', '#e6d3ae', '#5a3a44', '#c47a34', '#84402c', '#3f5a7a'], vrasna=['#a89a72', '#8f8260', '#7d6f5a', '#9a8a7a', '#6f7a62', '#b0a080'], jabari=['#8a5a3a', '#5f4030', '#b98a4a', '#6f4e3c', '#4f5a4a', '#a5623a'], sutura=['#5f6a7a', '#7a6a58', '#8a5a48', '#556a62', '#6a5a72', '#8a8468', '#4f5a68'])
def folk(v):
    """folk 'helios-12', 'doomstadt-3f', 'vrasna-5k' (k: a child), 'arena-4' (a gladiator)"""
    dom, _, n = v.partition('-'); sx = None; kid = n.endswith('k'); n = n.rstrip('k')
    if n and n[-1] in 'mf': sx = n[-1] == 'm'; n = n[:-1]
    r = np.random.default_rng(9000 + int(n) * 7 + sum(map(ord, dom))); man = bool(r.random() < .5) if sx is None else sx; U = r.uniform; C = lambda q: q[int(r.integers(len(q)))]; age = U(.104, .19) if kid else min(.92, .47 + r.exponential(.14)); old = age > .76; hc = C([5, 9]) if old else C([0, 1, 2, 3, 4, 6, 7, 8]); hc = HR[hc]; si = int(r.integers(len(SK))); fc = ' '.join(f'{q} {U(-.4, .6):.2f}' for q in r.permutation(['head-oval', 'head-round', 'head-square', 'nose-hump', 'nose-scale-vert', 'nose-scale-horiz', 'chin-prominent', 'cheek-volume', 'cheek-bones', 'chin-width'])[:6]); fc = ' '.join(f'{a_} {abs(float(b_)) if a_.startswith("head") else b_}' for a_, b_ in zip(fc.split()[::2], fc.split()[1::2])); fc = (KID if kid else fc)
    if dom == 'jabari': si = 4 + int(n) % 2; hc = '#1c1719'
    hc = ('#8f8a86', '#b9b4ae', '#6f6a68', '#d8d4cd')[int(n) % 4] if old > .70 else hc
    kinds = [S.short(S.part_at(U(-30, 30), .3, .2), L=U(.03, .05), n=230, w=.0078, height=.010, jitter=.3), S.short(S.back(U(.3, 1.), .15), L=U(.03, .06), n=230, w=.0078, height=.012, jitter=.3), S.short(S.crown((U(-8, 8), 140, -34), .4), L=.045, n=230, w=.008, height=.012, jitter=.4, wander=.3)] if man else [lambda a: longhair(a, U(.22, .36), 330, .0092), S.several(S.short(S.back(.4, .05), L=.07, n=240, w=.0085, height=.010), bun(hc, (0, U(20, 70), -94), .036, 60)), S.short(S.part_at(U(-20, 20), .3, .2), L=.085, n=260, w=.0088, height=.012, cling=1.)]
    do = kinds[int(r.integers(3))]; do = S.several(do, fullbeard(U(.006, .018), 320, .0032)) if man and not kid and r.random() < .45 else do
    a = person(v, int(man), age, U(.36, .62), U(.35, .75), U(.35, .7), SK[si], hc, C(['#5a4430', '#4a3322', '#6a7a80', '#5a7a5a']), fc, do, head=1.07 if kid else .97, race=(1, 0, 0) if si == 5 or dom == 'jabari' else None, lines=dict(naso=U(.1, .6) + .3 * old, bag=U(.1, .5) + .3 * old, fore=U(0, .4) + .4 * old, crow=.7 * old), blush=U(.1, .5), seed=int(n), **({} if man or kid else dict(cup=U(.35, .65)))); P_ = PALS.get(dom, PALS['doomstadt']); c = C(P_); c1 = C(P_); lt = LEATHER(C(['#4a3626', '#3a2c26', '#5a4030']))
    if dom == 'arena':
        a = person(v, int(man), U(.5, .66), U(.5, .7), U(.45, .7), U(.85, 1.), SK[si], hc, '#5a4430', fc, do, race=(1, 0, 0) if si == 5 else None, lines=dict(naso=.4, bag=.3, frown=.4), seed=int(n)); pants(a, cloth(C(['#5b4038', '#4a4a44', '#5a4a3a']), fold=1.), .30, 1.6, .012, .009); boots(a, LEATHER('#33261f'), U(1.2, 1.5), .012); belt(a, .23, lt, .032, .008, .016, oid=9, buckle=(.036, .034, FE())); lea = LEATHER(C(['#6f452b', '#5a4a40', '#7a3a2a', '#4a4440']))
        if man and r.random() < .4: anatomy(a, .9)
        else: top(a, lea, .0, .16, .016, .005, soft=9, neck=(1.02, .12))
        strap(a, [(-.13, .93), (.0, .62), (.13, .30)], LEATHER('#3b2a22'), .024, .006, .020, oid=11); pads(a, C([IRON('#5a5550'), LEATHER('#5b3825', gloss=.5), BRONZE()]), .088, (1.05, .72, 1.05), .028, .010, oid=14, n=int(r.integers(1, 4)), sides=C([(1,), (-1,), (1, -1)])); [limb(a, LEATHER('#5a3d2b'), t, .018, .005, .005, oid=32) for t in (1.4, 1.65, 1.86)]; return a
    if man or (kid and r.random() < .4):
        k = int(r.integers(3)) if not kid else 0
        if k == 0: m = cloth(c, fold=1.); top(a, m, -.05, C([1., 1.9, 1.9]), .017, .010, vee=(U(.74, .88), .03)); collar(a, m, .020, .034, 18, .02, off=.015); pants(a, cloth(c1, fold=1.), .10, 2.03, .010, .007); belt(a, .26, lt, .012, .005, .017, oid=9)
        elif k == 1: suit(a, c, None, C(['#d9d2c6', '#b9b2a8', '#8f9aa8']), c1, U(.18, .34))
        else: top(a, cloth('#c9c0b0', fold=1.), -.02, 1.0, .012, .010); rolled(a, cloth('#c9c0b0'), 1.0); top(a, cloth(c, fold=.8), .02, .12, .019, .006, oid=3, open=(.03, .04, .05), soft=8); pants(a, cloth(c1, fold=1.), .30, 2.0, .013, .010); collar(a, cloth('#c9c0b0'), .020, .034, 18, .02, off=.012)
        if (old or r.random() < .25) and dom not in ('jabari', 'arena') and not kid: hat(a, cloth(C(['#3a3436', '#5a4a3e', '#6a6050']), fold=0), .096, U(.03, .07), U(.07, .10), 80, -6, .006, None, .012)
    else:
        dress(a, c, None, U(.72, .92) if not kid else U(.34, .44), C([1., 1.9]), C([None, None, '#cfc5b0', '#b8ab98']) if not kid else None, col=C([None, '#ddd6ca']))
        if not kid and r.random() < .35: kerchief(a, cloth(C(['#a94f3a', '#d9d0c0', '#7a6a8a', '#c9a24a']), fold=.6))
        elif not kid and r.random() < .3: shawl(a, cloth(c1, fold=1.), v0=.62, arms=.6)
    if dom == 'jabari' and not kid: g = shell(a, zone(torso=(.90, 1.3), arms=.22, neck=.02), .024, 14, cover=False); put(a, g, cloth(FURW, FURW2, fold=0), 12); fur(a, g.mesh, FURW, '#fbf6ec', 420, .06, .010, .7, .5, 13, out=.5, height=.018)
    shoes(a, lt); return a
_cast0 = cast
def cast(name):
    d = name.split('-')[0]
    if d in PALS or d == 'arena':
        if name not in _made: a = folk(name); a.finish(); _sotto(a); a.sheets = getattr(a, 'sheets', []); a.role = name; _made[name] = a
        return _made[name]
    return _cast0(name)
from . import saga, xmen, forze  # everybody who arrives after the first episode
