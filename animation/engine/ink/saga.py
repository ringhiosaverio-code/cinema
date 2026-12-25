"""The rest of the saga: everybody who arrives after the first episode. Same tailor, same faces, every episode."""
import numpy as np
from . import cast as _c
from .cast import *; from .cast import _wraps, role, mf, bun, longhair, person, dress, kerchief, shawl, hat, plait, helm, mirrorface
tailored, clad = suit, None                       # the old jacket of cast.py keeps its name here
from .suits import *; from .suits import _loop, _nb
from .wear import _X
PI2 = 2 * np.pi
YOUNG = 'eye-scale .5 nose-scale-vert -.3 nose-volume -.4 nose-point-up .3 nose-scale-horiz -.3 chin-height -.2 chin-prominent -.1 cheek-volume .18 head-round .2 eyebrows-trans-up .1'
def crop(comb, L=.044, side=.016, y=82, n=250, ns=320, w=.0070, height=.016, jitter=.2, wander=.2, col=None, hi=None, scol=None, shi=None, seed=0, sw=.0052, mask=None):
    """a man's haircut: long on top, short and close at the sides and at the nape"""
    line = np.interp(MAP[:, 2], [-110, -60, 0, 60], [34, 62, y, y + 6]); H = HAIRM if mask is None else mask; up, dn = np.minimum(H, MAP[:, 1] - line), np.minimum(H, line + 8 - MAP[:, 1])
    return S.several(lambda a: S.locks(a, S.back(.1, .02), ns, side, sw, height=.004, cling=1.5, mask=dn, seg=5, jitter=.2, col=scol or col, hi=shi or hi, seed=seed + 7), lambda a: S.locks(a, comb, n, L, w, height=height, jitter=jitter, wander=wander, mask=up, hi=hi, col=col, seed=seed))
def hoodie(a, m, cord='#d9d4c8', r=.036, drop=.050, oid=8, src=None, off=.022):
    """a hood lying on the shoulders: thick behind, thin in front, two cords"""
    b = a.b; k = b.height / 1.75; c = b.h[BN['neck01']] + np.array([0, .010, -.004]) * k; sh = (abs(b.h[BN['upperarm01.L'], 0]) / .188 / k) ** .5; g = np.linspace(-np.pi, np.pi, 61); f = (1 + np.cos(g)) / 2; P_ = c + np.stack([np.sin(g) * (.080 + .014 * (1 - f)) * sh, .020 * (1 - f) - drop * f ** 2.0, np.cos(g) * np.where(np.cos(g) > 0, .084, .086) - .014 * (1 - f)], 1) * k; rr = (r * (1 - f) + .012 * f) * k * (1 + .09 * np.sin(g * 5) + .06 * np.sin(g * 9 + 1)); d, i = cKDTree(a.X).query(P_); e = ((P_ - a.X[i]) * a.N[i]).sum(1); P_ = P_ + a.N[i] * np.maximum(0, rr * .92 + off * .6 - e)[:, None]
    for _ in range(4): P_[1:-1] = P_[1:-1] * .5 + (P_[2:] + P_[:-2]) * .25
    t = tube(P_, rr, 16); t.A[:, 7] = .6; t.A[:, 2] = ss(.02, .7, ao(np.concatenate([t.P, a.X]), np.concatenate([t.N, a.N]), np.concatenate([t.T, FT_ + len(t.P)]), 64, 512, .004)[:len(t.P)]); a.add(t, *near(a, t.P, 8), m, oid)
    if cord:
        for g_ in (1, -1): Q, N = path_on(a, [(g_ * .022, .90), (g_ * .030, .80), (g_ * .031, .70)], src, off * .8); q = tube(Q + N * .004, .0026 * k, 6); e = tube(np.array([Q[-1] + N[-1] * .004, Q[-1] + N[-1] * .004 - [0, .012 * k, 0]]), .0040 * k, 6); q = join([q, e]); a.add(q, *near(a, q.P), cloth(cord, fold=0), oid + 1)
def rolled_at(a, m, t, w=.030, th=.010, off=.014, sides=(1, -1), oid=23): limb(a, m, t, w, off, th, sides=sides, oid=oid, tilt=4)
def goatee(L=.006, n=220, w=.0022, col=None, wide=15., dark_=.9, moust=True, hi=None):
    """chin and moustache only"""
    M_ = np.where(MAP[:, 2] > 40, np.minimum(np.minimum(-41 - MAP[:, 1], wide - np.abs(MAP[:, 0])), MAP[:, 1] + 80), -9)
    def f(a):
        fullbeard(L, n, w, col, dark_, moust=False, mask=M_)(a)
        if moust: ms = np.where((np.abs(MAP[:, 0]) < 25) & (MAP[:, 2] > 60), np.minimum(MAP[:, 1] + 27.0, -12.5 - np.abs(MAP[:, 0]) * .20 - MAP[:, 1]), -9); S.locks(a, lambda p, s: np.stack([np.sign(p[:, 0]) * (.6 + np.abs(p[:, 0]) * .03), -.8 - 0 * p[:, 0], .25 + 0 * p[:, 0]], 1), 130, L * 1.5, w, mask=ms, lift=.35, height=L * .4, grav=.2, cling=.4, seg=4, sides=5, seed=6, col=col, wander=.2, gap=.7, hi=hi)
    return f
# ================================================================ the three men called Peter Parker
def web(belt=(.205, .275), front=([.27, .33, .52, .68, .80, .92], [.070, .072, .095, .135, .20, .30]), back=([.27, .33, .55, .75, .86, .95], [.050, .055, .080, .125, .20, .30]), glove=1.40, boot=1.24, arm=.010, cell=.024, na=12, nl=16):
    """the red of the suit and the web on it"""
    def f(o):
        hw = np.where(o.fr > 0, np.interp(o.v, *front), np.interp(o.v, *back)); t = np.minimum(hw - o.ax, (o.v - belt[0]) * H_); t = np.maximum(t, np.minimum(o.v - belt[0], belt[1] - o.v) * H_) if belt[1] > belt[0] else t
        a_ = np.maximum(o.ao_ + arm - .02 * np.clip(o.ta - .9, 0, 1), (o.ta - glove) * .25); l_ = (o.tl - boot) * .42 - .018 * np.clip(-o.lf / .05, -1, 1)
        return o.pick(t, a_, l_), o.pick(o.x / cell, np.arctan2(o.af, o.ao_) / PI2 * na, np.arctan2(o.lf, o.lo) / PI2 * nl), o.pick(o.y, o.al, o.ll) / cell
    return f, lambda o: np.where(o.arm, na, np.where(o.leg, nl, 0))
def webshoes(a, m, cell=.024, off=.0045, sole='#5e1318', oid=5):
    """feet in the same cloth as the rest: no toes, the web goes over them"""
    def p(mm, lat, down, along): mm.A[:, 4] = 1; mm.A[:, 5] = np.sign(lat) * (np.abs(lat) + np.maximum(0, down)) / cell + .5; mm.A[:, 6] = along / cell
    shoes(a, m, off, sole, oid, toe=.008, soleh=.007, paint=p)
CHIN = 1533.; _NK = 1545.
def seams(cell=.024, na=9, nl=14, glove=1.46, boot=1.22, arm=60.):
    """the pattern of the suit, the same for the three of them: red yoke, a panel that narrows down the belly, a strip outside the arm; and the wide seams that join them (millimetres on the neutral body)"""
    def f(o):
        x, y = o.ax * 1000, o.y * 1000; fr = o.fr > 0; near_ = lambda L: (lambda D, W: (np.take_along_axis(D, i := np.argmin(np.abs(D) - W, 0)[None], 0)[0], np.take_along_axis(W, i, 0)[0]))(np.stack([d for d, w in L]), np.stack([np.broadcast_to(w, L[0][0].shape).astype(float) for d, w in L]))
        yb = np.where(fr, np.interp(x, [0, 57, 110, 153, 175, 200], [1352, 1360, 1383, 1392, 1389, 1380]), np.interp(x, [0, 60, 110, 153, 175, 200], [1322, 1338, 1370, 1392, 1389, 1380])); yo = (y - yb) * .95
        hp = np.where(fr, np.interp(y, [1040, 1094, 1147, 1267, 1316, 1369, 1400], [52, 47, 50, 74, 105, 134, 160]), np.interp(y, [1040, 1094, 1147, 1230, 1290, 1340, 1400], [44, 40, 43, 62, 88, 118, 150])); pa = np.where(y > 1072, (hp - x) * .92, -99.); b0 = 1080 - 16 * np.exp(-(x / 46) ** 2) * fr; be = 16 - np.abs(y - b0)
        t = np.maximum(np.maximum(yo, pa), be); wy = np.interp(x, [0, 40, 60, 100, 140, 175], [-9, -9, 3.6, 5.6, 9.2, 10.5]); wp = np.interp(y, [1098, 1104, 1147, 1262, 1290, 1300], [-9, 4.6, 5.6, 5.6, 2.2, -9]); td, tw = near_([(yo, wy), (np.where(y > 1088, pa, 99.), wp), (b0 + 16 - y, np.where(x > hp - 3, 3.4, -9)), (y - b0 + 16, 3.4)])
        ph = np.degrees(np.abs(np.arctan2(o.af, o.ao_))); al = o.al * 1000; R = np.hypot(o.af, o.ao_) * 1000; ab = np.interp(ph, [0, 14, 50, 90, 120, 150, 180], [106, 92, 52, 12, -16, -25, -28]); ay = (ab - al) * .82; st = (arm - ph) / 57.3 * R; gl = (o.ta - glove) * 250 - 10 * np.cos(np.radians(ph * 2)); a_ = np.maximum(np.maximum(ay, st), gl); aw = np.interp(ph, [0, 60, 110, 180], [12.5, 11.5, 9.5, 9.5]); ad, aw = near_([(ay, aw), (np.where((al > ab) & (gl < 0), st, 99.), 2.6), (gl, 4.2)])
        l_ = (o.tl - boot) * 420 - 22 * np.clip(-o.lf / .05, -1, 1); q = o.arm & (al < ab + 4); th = np.arctan2(o.x * 1000, np.maximum(_NK - y, 1)); r = np.hypot(x, _NK - y); w = ss(1310, 1375, y); w = np.where(o.arm, 1., w); u = (th * 175 * w + o.x * 1000 * (1 - w)) / cell / 1000; v = (r * w + (_NK - y) * (1 - w)) / cell / 1000
        d, hw = o.pick(td, ad, l_) / 1000, o.pick(tw, aw, 4.6) / 1000; hw = np.where(np.abs(d) < .024, hw, -1.); return o.pick(t, a_, l_) / 1000, o.pick(u, np.where(q, u, np.arctan2(o.af, o.ao_) / PI2 * na), np.arctan2(o.lf, o.lo) / PI2 * nl), o.pick(v, np.where(q, v, o.al / cell), o.ll / cell), d, hw
    return f, lambda o: np.where(o.arm & (o.al > .11), na, np.where(o.leg, nl, 0))
def webshoes(a, m, cell=.024, off=.0045, sole='#5e1318', oid=5):
    """feet in the same cloth as the rest: no toes, the web goes over them"""
    def p(mm, lat, down, along): mm.A[:, 4] = 1; mm.A[:, 5] = np.sign(lat) * (np.abs(lat) + np.maximum(0, down)) / cell + .5; mm.A[:, 6] = along / cell
    shoes(a, m, off, sole, oid, toe=.008, soleh=.007, paint=p)
EGG = (np.array([-74.5, -73, -70, -65, -58, -50, -44, -30, -19, -2.6, 14., 30.7, 47.4, 64.1, 80.7, 97.4, 114., 130.7, 147.4, 153.]), np.array([6., 17, 27, 37, 45, 51.5, 55.5, 62.5, 66.5, 71.5, 75.5, 79., 80, 80, 80, 77.9, 72.5, 57.6, 32., 6.])) # height, half width of the head seen from the front
JAW = (np.array([-96., -72, -50, -30, -8, 20]), np.array([66., 44, 12, -12, -40, -90]))
def egg(X, Mg, h, k, off):
    """the head of the drawing: an egg. The cloth is stretched over brow, nose, cheekbones and chin, so it never sinks where the eyes are; broad temples, full cheeks, a round chin"""
    from scipy.spatial import ConvexHull
    o = off * 900; Q = (X - h) / k * 1000; fz = lambda Q: Q[..., 2] - np.interp(Q[..., 1], *JAW); f0 = fz(Q); C = np.array([0, 26., -4.]); E = ConvexHull(Q[f0 > -3]).equations; d = Q - C; den = d @ E[:, :3].T; t = np.where(den > 1e-6, -(E[:, :3] @ C + E[:, 3]) / np.maximum(den, 1e-6), 1e9).min(-1); f = ss(-2, 24, f0) * ss(-18, 24, Q[..., 2]); Q = C + d * (1 + (np.maximum(t, 1) - 1) * f * .94)[..., None]
    for _ in range(26): U = np.vstack([Q[:1] * 0 + Q[0].mean(0), Q[:-1]]); D_ = np.vstack([Q[1:], 2 * Q[-1:] - Q[-2:-1]]); Q = Q + (f * .8)[..., None] * ((U + D_ + np.roll(Q, 1, 1) + np.roll(Q, -1, 1)) / 4 - Q)
    x, y = Q[..., 0], Q[..., 1]; f1 = fz(Q); g = np.arange(-78, 154, 3.); fr = f1 > 0; w = np.array([np.abs(x)[(np.abs(y - q) < 4) & fr].max() if ((np.abs(y - q) < 4) & fr).any() else np.nan for q in g]); ok = ~np.isnan(w); w = np.interp(g, g[ok], w[ok]); w = np.convolve(np.pad(w, 1, 'edge'), [.25, .5, .25], 'valid'); r = np.clip(np.maximum(np.interp(g, *EGG) - o, 3) / w, .7, 1.4); Q[..., 0] = x * (1 + (np.interp(y, g, r) - 1) * ss(-14, 16, f1)); return h + Q * k / 1000
EYE = [(60.8, 55), (52, 51.8), (42.2, 46), (30, 37.2), (18.5, 23.6), (23.5, 17.4), (33.4, 14), (43, 15.6), (52.7, 25.8), (59, 40.7)]; EYE_RIM = [(69.5, 84), (58, 73), (40.4, 66), (23, 52.5), (7.2, 25.5), (17, 12), (31.6, 3), (47.5, 4.6), (61.5, 18.1), (68.6, 39), (70, 63)] # taken from the drawing the three suits come from
def bigspider(e=0., back=False):
    """the legs of the spider go on into the seams of the suit"""
    S_line = lambda q, a_, b_, f=globals()['S_line']: f(catmull(np.array(q, float), 6), a_, b_)
    if back: L_ = [S_oval((0, -30), 15 + e, 32 + e), S_oval((0, 15), 10 + e, 12 + e)] + [S_mir(S_line(q, a_ + e, b_ + e)) for q, a_, b_ in (([(6, 14), (30, 30), (52, 26), (66, 22)], 3, 3.8), ([(5, 20), (18, 40), (24, 66)], 2.6, 1), ([(6, 2), (44, -4), (78, -30), (92, -62)], 3.4, 1.4), ([(6, -8), (34, -34), (52, -78), (50, -118)], 3.4, 4))]
    else: L_ = [S_oval((0, -23), 16.5 + e, 34 + e), S_oval((0, 26), 9.5 + e, 12.5 + e), S_oval((0, 8), 8 + e, 10 + e)] + [S_mir(S_line(q, a_ + e, b_ + e)) for q, a_, b_ in (([(4, 14), (22, 17), (31, 27), (24, 38)], 2., 1.3), ([(4, 8), (30, 7), (62, 13), (78, 19)], 3., 4.6), ([(4, 2), (62, -5), (92, -24), (108, -52)], 3.6, 1.4), ([(4, -6), (46, -15), (80, -46), (73, -88)], 3.6, 5.), ([(12, -34), (34, -58), (44, -82)], 3., 1.))]
    return S_or(*L_)
def spidey(a, red, blue, thread='#16121a', w=.00066, raised=False, band='#1c1d26', edge=.93, glass='#eef2f4', rim=None, mask=True, spokes=20, rings=4.9, sag=.22, cell=.024, black=.10, **k):
    """one cut for the three of them, after the same drawing. Only the colours change"""
    F_, n = seams(cell=cell); r_ = 1 if raised else 0; h, q = headframe(a); c = h + np.array([0, .032, .010]) * q; K = dict(fold=.42, gloss=.16, gpow=26, rim=1.15, black=black); rim = rim or band
    s = suit(a, F_, suitm(blue, red, band, thread, p=(.0011, 1, w, cell, cell, sag, r_, 0, 0, 0, 0, 0, 0, 0, edge, .0013), **K), hands=True, legs=1.99, n=n, off=.0035, soft=2, neck=(1.09, .050)); webshoes(a, suitm(red, red, red, thread, p=(0, 1, w, cell, cell, sag, r_), **K), cell, sole=dark(red, .45)); lo, bm = mat('flat', '#%02x%02x%02x' % ((int(edge * 255),) * 3), line=.35), mat('flat', band, dark(band, .42), rim=.5, line=0, black=.2)
    for sd_, v_, bx in ((1, .734, (116, 96)), (-1, .690, (100, 124))): decal(a, s, bigspider(1.5, sd_ < 0), lo, at=(0, v_), side=sd_, box_=bx, step=1., off=.0010, th=.0008, oid=50); decal(a, s, bigspider(0, sd_ < 0), bm, at=(0, v_), side=sd_, box_=bx, step=.9, off=.0017, th=.0010, oid=51)
    anatomy(a, .75, abs_=.55, off=.0040, back=True, front=False); f_ = max(.6, abs(a.b.h[BN['upperarm01.L'], 0]) / .188 / q)
    for g in (1, -1): # brush strokes: the shadow under the chest and the ribs
        for pts, w_ in (([(.078, .562), (.104, .548), (.130, .575), (.150, .650)], 6.2), ([(.128, .74), (.150, .79), (.156, .85)], 2.4), ([(.090, .550), (.093, .512), (.088, .470)], 3.2), ([(.101, .548), (.106, .500), (.102, .452)], 4.4), ([(.113, .553), (.121, .508), (.118, .458)], 4.4), ([(.126, .566), (.136, .525), (.135, .482)], 3.6), ([(.156, .535), (.132, .455), (.100, .418)], 5.4), ([(.150, .450), (.124, .378), (.090, .345)], 5.4), ([(.140, .370), (.114, .305), (.080, .285)], 4.6), ([(.166, .66), (.163, .55), (.152, .44)], 5.), ([(.120, .20), (.092, .125), (.060, .05)], 2.2)): seam(a, [(g * x_ * q * f_, v_) for x_, v_ in pts], w_ / 1000, .0042)
    if mask:
        m = headwrap(a, .0056, m=suitm(red, red, red, thread, p=(0, 2, w, 0, 0, sag, r_, *c, .998, .07, spokes, rings), **K), shape=egg, nose=1.7, swell=lambda M: -4.4 * ss(26, 9, M[:, 1] + 106 - 13 * (1 - np.cos(np.arctan2(M[:, 0], M[:, 2]))))); a.brow = []
        lens(a, m, EYE, mat('flat', glass, gloss=.4, gpow=14, black=.2, line=.4), mat('flat', rim, '#0b0a10', line=.5, rim=.5, black=.3), 1, squeeze=.5, rimpts=EYE_RIM, off=1.0)
    anatomy(a, .75, abs_=.8, off=.0052)
    return s
NECK_ = ' neck-scale-vert -.45 neck-scale-horiz .55 eyebrows-trans-backward .55 forehead-trans-backward .25 eye-bag -.35 cheek-inner .45 cheek-volume .30 chin-triangle -.55 chin-width .35 chin-prominent -.35 chin-height -.15 eye-scale .30'; SPIDER = dict(sex=1, muscle=.80, weight=.36, height=.52, ideal=1., shoulders=-.004) # one body for the three
@role
def parker(v=''):
    """Peter, of the 616: nineteen, and somebody has given everything back to him"""
    a = Actor('parker', dict(SPIDER, age=.445, morphs=mf(YOUNG + ' ear-wing .25 head-round .2' + NECK_)), skin='#e8bb9d', eyes='#6e4d30', hair='#5d3d28', brow=1.05, blush=.4, lidw=1.05, lines=dict(crease=.8), scalp=v != 'ragno', hairdo=None if v == 'ragno' else crop(S.part_at(-26, .75, .25), L=.050, side=.020, y=76, height=.017, hi='#94653f'))
    if v and v != 'casa': spidey(a, '#e3303c', '#2f7898', mask=v == 'ragno'); return a
    h = cloth('#5f7690', '#39475f', fold=1.); j = cloth('#8a3b34', '#552330', fold=1.); top(a, cloth('#e4ddcf', fold=.6), .1, .2, .008, .004, oid=2, neck=(1.04, .06)); top(a, h, -.07, 1.93 if not v else 1.10, .018, .012, vee=(.66, .02), joints=1.2); v and rolled(a, h, 1.10); hoodie(a, h); pants(a, cloth('#3f4a63', '#272d42', fold=1.), .30, 2.0, .013, .010); shoes(a, cloth('#b9b2a8', fold=0), .010, '#e6e0d4')
    for g in (1, -1) if not v else (): strap(a, [(g * .085, 1.0), (g * .098, .82), (g * .105, .62)], LEATHER('#3b3440'), .019, .005, .024, oid=11)
    return a
@role
def maestro(v=''):
    """Peter, who teaches a city that is no longer there"""
    gr = '#a39c98'; W_ = np.where((np.abs(MAP[:, 0]) > 56) & (MAP[:, 1] < 74) & (MAP[:, 2] > -60), HAIRM, -9); a = Actor('maestro', dict(SPIDER, age=.665, morphs=mf('head-round .35 nose-scale-horiz .1 nose-hump .1' + NECK_)), skin='#e2b496', eyes='#64808f', hair='#4a372b', brow=1.05, blush=.25, lines=dict(naso=.28, bag=0, fore=.25, crow=.3), scalp=v != 'ragno',
              hairdo=None if v == 'ragno' else S.several(S.short(S.part_at(26, .35, .3), L=.046, n=290, w=.0074, height=.012, hi='#7a5f4c'), lambda a: S.locks(a, S.back(.1, .02), 110, .034, .0066, height=.008, cling=1., mask=W_, col=gr, hi='#d6d0ca', seed=3)))
    if v: spidey(a, '#8a1626', '#24305a', thread='#aeb3c0', raised=True, w=.0011, band='#a3a9b6', edge=.07, glass='#dfe8ee', rim='#3a3f4c', mask=v == 'ragno'); return a
    t = cloth('#7a6248', '#4d3c38', fold=1.); top(a, cloth('#d9dcd6', '#9aa2ac', fold=.7), .0, 1.95, .010, .006, oid=2); P_, N = path_on(a, [(0, 1.0), (.001, .88), (.002, .75), (.001, .60), (0, .42)], None, .0215); q = slab(P_, N, np.interp(np.linspace(0, 1, len(P_)), [0, .8, 1], [.011, .024, .004]), .005); a.add(q, *near(a, q.P), cloth('#7d2f36', '#4d1f2b', fold=0), 3)
    top(a, t, -.06, 1.88, .020, .011, oid=4, open=(.050, .055, .075), soft=8, band=None); buttons(a, .058, .02, .55, 4, LEATHER('#3b2a22'), .008, .024); collar(a, cloth('#d9dcd6', '#9aa2ac'), .030, .040, 14, .030, off=.012); pants(a, cloth('#5a5548', '#38363a', fold=1.), .30, 2.03, .013, .009); shoes(a, LEATHER('#4a3226'), .008)
    for g in (1, -1): P_, N = path_on(a, [(g * .09, .60), (g * .09, .30)], None, .024); pocket(a, g * .098, .16, .040, .16, t, .022, None, False)
    return a
@role
def filo(v=''):
    """Peter, the white thread over the roofs"""
    a = Actor('filo', dict(SPIDER, age=.60, morphs=mf('head-oval .35 nose-scale-vert .1 cheek-bones .2' + NECK_), scale=1.02), skin='#e4b698', eyes='#5c4531', hair='#5a3f2e', brow=1.15, blush=.2, lines=dict(naso=.12, bag=0, crow=.1), scalp=v != 'ragno', hairdo=None if v == 'ragno' else crop(S.back(1.05, .16), L=.056, side=.018, y=80, n=270, height=.026, hi='#94704e'))
    if v: spidey(a, '#ea4a2c', '#3344b0', band='#ece8de', edge=.06, rim='#1c1d26', mask=v == 'ragno'); return a
    d = cloth('#34373f', '#1e1f2a', fold=1.); h = cloth('#7f847f', '#4d5159', fold=1.); top(a, h, .0, 1.96, .012, .008, oid=2, vee=(.86, .012)); hoodie(a, h, '#4a4d52', off=.030); j = top(a, d, -.06, 1.80, .024, .012, oid=3, open=(.060, .060, .070), soft=9, band=cloth('#25272f')); pocket(a, .105, .70, .034, .075, d, .030, j, True, FE()); pants(a, cloth('#4f4a42', '#2e2b30', fold=1.), .30, 1.66, .014, .011); boots(a, LEATHER('#3a302a'), 1.52, .011, '#1b1716'); belt(a, .25, LEATHER('#2a2422'), .018, .005, .018, oid=9)
    th = mat('flat', '#f1efe8', line=.6, rim=.6)
    for t in (1.74, 1.78, 1.82, 1.86): limb(a, th, t, .0032, .010, .003, oid=33, sides=(-1,), tilt=6 if t in (1.74, 1.82) else -7)
    put(a, shell(a, zone(arms=2.12, arm0=1.88, hands=True), .005, 2, cover=False), LEATHER('#2b2628'), 34); return a

# ================================================================ Avengers
WHITEW = dict(fold=.55, gloss=.12, gpow=30, rim=1.2)
def flyer(a, trim_, accent, star=None, wings=0., glass='#b23a34', col='#dfe3e8'):
    """the uniform of the White Wings"""
    def f(o):
        hw = np.interp(o.v, [.0, .25, .55, .80, .95], [.050, .075, .100, .150, .22]); t = np.where(o.fr > -.02, o.ax - hw, o.ax - hw * .9); f1 = o.pick(t, -o.ao_ - .004, -o.lo - .014); return f1, -1., o.pick(-1., np.where(o.ta > 1.60, .02, -1), np.where(o.tl > 1.30, .02, -1))
    s = suit(a, f, suitm(col, trim_, accent, '#4a5563', line=.0008, pipe=(-.013, .0032, 2), **WHITEW), arms=1.95, legs=1.99, off=.006, soft=4, folds=.003, neck=(1.10, .035)); anatomy(a, .55, abs_=.4, off=.0085); gloves(a, LEATHER('#3b4350'), 1.60, .0075); boots(a, LEATHER('#3b4350'), 1.24, .011, '#20242c', joints=.3)
    hr = LEATHER('#39414d'); st = FE('#aab2bb')
    for g in (1, -1): strap(a, [(g * .095, 1.02), (g * .090, .80), (g * .082, .60)], hr, .017, .006, .009, oid=11); strap(a, [(g * .095, 1.02), (g * .100, .70), (g * .120, .50)], hr, .017, .006, .009, side=-1, oid=12); limb(a, st, 1.62, .010, .012, .005, sides=(g,), oid=32); limb(a, st, 1.26, .012, .016, .006, leg=True, sides=(g,), oid=33)
    belt(a, .585, hr, .015, .006, .010, oid=13); belt(a, .24, hr, .022, .007, .011, oid=9, buckle=(.024, .022, st)); pouches(a, .24, (48, 74, -48, -74), hr)
    if star: decal(a, s, S_star(43, k=.42), mat('flat', star, line=.8, gloss=.3, gpow=24), at=(0, .765), box_=48, step=1.1)
    b = a.b; k = b.height / 1.75; c = b.h[BN['neck01']] + np.array([0, -.16, -.118]) * k; pk = join([box(c, np.array([.090, .125, .028]) * k), box(c + np.array([0, .02, -.030]) * k, np.array([.050, .085, .016]) * k)] + [place(lathe([(.034, .0), (.034, .16), (.022, .185), (0, .19)], 18, 'y'), c + np.array([g * .062, -.10, -.030]) * k, ID, k) for g in (1, -1)]); a.add(flatmesh(pk) if False else pk, *near(a, np.repeat((c + [0, 0, .05])[None], len(pk.P), 0)), FE('#7f8994'), 14)
    Wings(a, FE('#8a949f'), mat('flat', col, '#8f9bb0', gloss=.35, gpow=20, rim=1.1, line=.8), mat('flat', accent, dark(accent, .6), gloss=.3, gpow=20, rim=1., line=.8), k=wings)
    # goggles: on the forehead on the ground, over the eyes in the air
    y0 = 37. if wings > .5 else 78.; z = front_depth(a, 7. if wings > .5 else 11.); h, q = headframe(a); L_ = _loop(np.array([(-60, y0 - 1), (-56, y0 + 13), (-28, y0 + 16), (0, y0 + 13), (28, y0 + 16), (56, y0 + 13), (60, y0 - 1), (50, y0 - 13), (24, y0 - 14), (0, y0 - 6), (-24, y0 - 14), (-50, y0 - 13)], float), 5)
    for w, mt, o, u in ((3.6, hr, 80, 0.), (0, mat('flat', glass, dark(glass, .55), gloss=.35, gpow=60, rim=.8), 81, 1.6)): R_ = ring_out(L_, w) if w else L_; p, f_, zz = sheet_of(lambda x, R_=R_: poly(x, R_), R_.min(0) - 2, R_.max(0) + 2, lambda x: z(x) + u, 1.6); full, _ = solid(h + np.c_[p, zz] / 1000 * q, f_, .003); a.onhead(full, mt, o)
    if wings > .5: a.blind = True
    g = np.linspace(0, 2 * np.pi, 49); P_ = h + np.stack([np.sin(g) * 77, y0 + 6 + 0 * g - (y0 - 40) * .35 * (1 - np.cos(g)) / 2, np.cos(g) * 96 + (4 if y0 < 60 else -2)], 1) / 1000 * q; f_ = np.cos(g) < .72; P_ = P_[f_ & (g > 0) & (g < 6.28)]; sl = slab(P_, nz((P_ - h) * [1, 0, 1]), .010 * q, .003); a.onhead(sl, hr, 82); return s
@role
def sam(v=''):
    """the commander of the White Wings: a shield, a people that loves him, and no memory of who gave it to him"""
    a = Actor('sam', dict(sex=1, age=.61, muscle=.86, weight=.44, height=.565, ideal=1., race=(1, 0, 0), head=.94, shoulders=.008, morphs=mf('head-oval .3 chin-prominent .2 nose-width2 .15 cheek-bones .35 mouth-scale-horiz .1')), skin='#7d5138', eyes='#3b2618', hair='#1a1416', brow=1.15, lines=dict(naso=.35, bag=.2, fore=.25), blush=.12, lips='#6a3630', hairdo=goatee(.0055, 230, .0022, '#1a1416', 17))
    if v == 'camicia': # an evening off
        sh = cloth('#e4ddd0', '#a9a0b0', fold=1.); top(a, sh, -.05, 1.0, .012, .010, vee=(.82, .030)); rolled(a, sh, 1.0); collar(a, sh, .022, .036, 18, .02, off=.012); pants(a, cloth('#3f4a60', '#262c42', fold=1.), .30, 1.95, .011, .008); belt(a, .24, LEATHER('#4a3428'), .016, .006, .012, oid=9, buckle=(.020, .018, FE('#aab2bb'))); boots(a, LEATHER('#3b4350'), 1.62, .010, '#1c1f26', joints=.4); return a
    flyer(a, '#2f4c7e', '#b0343a', '#2f4c7e', 1. if v in ('ali', 'volo') else 0.); v in ('senza', 'volo') or shield(a); return a
@role
def torres(v=''):
    a = Actor('torres', dict(sex=1, age=.50, muscle=.74, weight=.36, height=.50, ideal=1., head=.96, morphs=mf('head-oval .2 eye-scale .2 nose-scale-horiz .1 chin-prominent .1 cheek-volume .05')), skin='#c08a62', eyes='#4a2f1e', hair='#221a18', brow=1.1, blush=.25, lines=dict(naso=.12), hairdo=crop(S.part_at(18, .6, .3), L=.042, side=.012, hi='#5a463c'))
    flyer(a, '#2f6a52', '#2f6a52', None, 1. if v == 'ali' else 0., '#d9a13c'); return a
def uneven(base, t, side=1):
    """one sleeve shorter than the other"""
    return lambda x, s: np.minimum(base(x, s), np.where((x[:, 0] * side > 0) & ((s[:, 3] > .5) | (s[:, 0] > .02) & (s[:, 3] > .2)), (t - s[:, 0]) * .25, 9))
@role
def bucky(v=''):
    """he keeps bees in a valley between two seams, and sleeps well"""
    a = Actor('bucky', dict(sex=1, age=.60, muscle=.86, weight=.48, height=.565, ideal=.9, head=.95, shoulders=.008, morphs=mf('head-square .25 chin-cleft .5 chin-width .15 nose-point-down .1 cheek-bones .3 eye-corner2-down .15')), skin='#dba888', eyes='#6f8ea6', hair='#35261f', brow=1.15, lines=dict(naso=.35, bag=.45, hollow=.3, crow=.3, fore=.2), blush=.3, hairdo=S.several(S.short(S.part_at(4, .35, .5), L=.088, n=330, w=.0078, height=.012, cling=1., hi='#6d5342', wander=.16)), stubble=.6)
    m = cloth('#cfc3a4', '#8f8272', fold=1.); z = zone(torso=(-.05, 1.3), arms=1.4, neck=.10); t = put(a, shell(a, z, .012, 6, folds=.009, cut=uneven(trim(hem=.10, sl=1.04, neck=(1.05, .09), vee=(.70, .040)), .30)), m, 1); collar(a, m, .020, .02, 20, 0, off=.010, flare=.004, stand=True, v=1.02); rolled_at(a, m, 1.02, sides=(-1,)); rolled_at(a, m, .29, .020, .008, sides=(1,)); seam(a, [(0, .69), (0, .5), (0, .32)], .0012, .016, t); buttons(a, .004, .36, .62, 3, FE('#8a7a60'), .0055, .017)
    pants(a, cloth('#6a5f4c', '#433d3c', fold=1.), .28, 2.02, .018, .009); belt(a, .25, LEATHER('#5a3f2c'), .015, .005, .021, oid=9, buckle=(.017, .017, FE('#b59a5a'))); boots(a, LEATHER('#4a3729'), 1.58, .010, '#241c18')
    for g in (1, -1): strap(a, [(g * .085, 1.01), (g * .070, .70), (g * .072, .32)], LEATHER('#6e4c33'), .011, .004, .019, oid=11); strap(a, [(g * .070, 1.02), (g * .030, .62), (g * .055, .30)], LEATHER('#6e4c33'), .011, .004, .019, side=-1, oid=12)
    arm = mat('metal', '#343a45', '#c6ccd4', '#7b8492', '#14161d', p=(.3, .85, 0, 30., .6), rim=1.2, line=1.1); c = shell(a, zone(arms=9, arm0=.02, hands=True) & (_X[:, 0] > 0), .0042, 1, joints=0, cut=trim(arm0=.06)); put(a, c, arm, 35)
    for t_ in (.32, .62, .96, 1.12, 1.5, 1.86): limb(a, mat('flat', '#c79a45', gloss=.5, gpow=30, line=.6), t_, .0026, .0060, .002, sides=(1,), oid=36)
    if v == 'cappello':
        hat(a, cloth('#d8bd86', '#8f744c', fold=0, tex=.4), .100, .105, .085, 92, -3, .012, cloth('#5b4a3a'), .02); h, k = headframe(a); g = np.linspace(0, PI2, 65); up = h + np.stack([np.sin(g) * 178, 86 + 0 * g, np.cos(g) * 196 - 12], 1) / 1000 * k; lo = h + np.stack([np.sin(g) * 150, -150 + 5 * np.sin(g * 7), np.cos(g) * 160 - 6], 1) / 1000 * k
        def veil(s_, pg, M, oid, flags):
            B = M[BN['head']]; f = lambda X: X @ B[:, :3].T + B[:, 3]
            for i in range(0, 64, 2): t_ = np.linspace(0, 1, 6)[:, None]; pg.stroke(f(up[i] * (1 - t_) + lo[i] * t_), np.full(6, .00055), alpha=.55)
            for j in range(1, 14): t_ = j / 14; pg.stroke(f((up * (1 - t_) + lo * t_)), np.full(65, .00055), alpha=.55)
            pg.stroke(f(lo), np.full(65, .0018), alpha=.9)
        a.extra.append(veil)
    return a
@role
def banner(v=''):
    """a doctor of the low town: in his head, for once, silence"""
    a = Actor('banner', dict(sex=1, age=.70, muscle=.45, weight=.52, height=.46, ideal=.5, head=.99, morphs=mf('head-round .3 head-square .15 chin-prominent .1 nose-scale-horiz .15 cheek-volume .15 eye-bag .4')), skin='#d9a585', eyes='#5a4230', hair='#4a4140', browc='#2f2826', brow=1.2, stubble=.4, lines=dict(naso=.5, bag=.65, fore=.55, crow=.55, frown=.25), blush=.25, lidw=.85, hairdo=S.short(S.crown((6, 134, 0), .30), L=.044, n=330, w=.0072, height=.018, jitter=.3, curl=.006, freq=2, hi='#9a9292', wander=.4))
    w = cloth('#cdd3d6', '#8791a3', fold=1.); top(a, cloth('#6a4f80', '#402f58', fold=.8), .0, 1.93, .010, .006, oid=2, neck=(1.05, .07), vee=(.86, .022)); collar(a, cloth('#6a4f80', '#402f58'), .024, .036, 18, .024, off=.010); pants(a, cloth('#6d675b', '#45414a', fold=1.), .30, 2.03, .013, .010); shoes(a, LEATHER('#4a3629'), .008); j = top(a, w, .0, 1.82, .022, .011, oid=3, open=(.040, .046, .055), soft=9, joints=1.2)
    a.sheets = [skirt(a, cloth('#cdd3d6', '#8791a3', fold=0), None, v=.10, L=.52, arc=(16, 344), nv=48, flare=1.16, off=.024, oid=10, pleats=5, depth=.008)]; pocket(a, .100, .66, .034, .070, w, .029, j, False); P_, N = path_on(a, [(.090, .72), (.090, .60)], j, .036); q = slab(P_, N, .004, .004); a.add(q, *near(a, q.P), mat('flat', '#8a3434'), 24); P_, N = path_on(a, [(.104, .715), (.104, .60)], j, .036); q = slab(P_, N, .003, .004); a.add(q, *near(a, q.P), FE(), 25)
    g = [(-.060, .60), (-.066, .85), (-.045, 1.02), (0, 1.07)]; P1, N1 = path_on(a, g[:3], j, .030); P2 = P1.copy(); P2[:, 0] *= -1; N2 = N1 * [-1, 1, 1]; k = a.b.height / 1.75; nk = a.b.h[BN['neck01']]; arc = np.array([nk + np.array([np.sin(t) * .072, .024, -np.cos(t) * .078 + .006]) * k for t in np.linspace(-1.75, 1.75, 13)]); ln = np.vstack([P1 + N1 * .004, arc, (P2 + N2 * .004)[::-1]]); ln = catmull(ln[::3], 4); st = tube(ln, .0036, 7); a.add(st, *near(a, st.P), mat('flat', '#3a3f49', gloss=.3, gpow=20), 26); d = place(lathe([(0, .006), (.013, .005), (.015, .0), (.013, -.005), (0, -.006)], 20, 'z'), P1[0] + N1[0] * .006, qmq(N1[0])); a.add(d, *near(a, np.repeat(P1[:1], len(d.P), 0)), FE('#c3c9cf'), 27)
    glasses(a, mat('flat', '#3a322e', gloss=.3), r=(17.5, 13.5), sq=3.2, y=36); return a
GREEN = '#728f55'
def giant(name, skin, hair, eyes, brow='#1d2417', sc=1.20, h=.80, morphs='', lines=None, hairdo=None, age=.55, **k):
    """a body too big for the world around it"""
    return Actor(name, dict(sex=1, age=age, muscle=1., weight=.92, height=h, ideal=.55, head=.80, hands=1.12, scale=sc, shoulders=.055, neck=1., morphs=mf('head-square .7 chin-width .7 chin-prominent .5 chin-height .25 measure-neck-circ 1. nose-scale-horiz .55 nose-width2 .5 nose-volume .3 eyebrows-trans-down .7 eyebrows-trans-forward .6 forehead-scale-vert -.3 cheek-bones .5 mouth-scale-horiz .35 torso-muscle-pectoral .7 torso-muscle-dorsi .7 upperarm-muscle .8 lowerarm-muscle .9 upperleg-muscle .5 upperarm-shoulder-muscle .8 torso-vshape .3 upperarm-scale-horiz .35 lowerarm-scale-horiz .45 lowerarm-scale-depth .4 upperleg-scale-horiz .30 lowerleg-scale-horiz .35 lowerleg-scale-depth .3 head-scale-vert -.2 chin-jaw-drop .2 mouth-lowerlip-height .2 ' + morphs)), skin=skin, eyes=eyes, hair=hair, browc=brow, brow=1.7, lines={**dict(naso=.7, bag=.4, fore=.6, frown=.85, hollow=.4), **(lines or {})}, blush=.15, lidw=.95, hairdo=hairdo, **k)
@role
def hulk(v=''):
    """in the Vault, alone for the first time, and he does not like it"""
    a = giant('hulk', GREEN, '#1b2219', '#7fae4a', lips='#4f7340', hairdo=S.short(S.crown((10, 138, 10), .25), L=.050, n=300, w=.0085, height=.016, jitter=.35, hi='#46583c', wander=.35)); p = cloth('#5b4478', '#33254f', fold=1.); z = zone(torso=(-.8, .45), legs=1.6); put(a, shell(a, z, .012, 5, folds=.011, shoe=False, cut=lambda x, s_: np.minimum(trim(waist=.27)(x, s_), torn(trim(leg=1.30), .05)(x, s_))), p, 4); anatomy(a, 1.5); return a
@role
def strange(v=''):
    """the Surgeon of the Court: his hands do not shake"""
    gr = '#c9c6c4'; W_ = np.where((np.abs(MAP[:, 0]) > 50) & (MAP[:, 1] < 86) & (MAP[:, 2] > -46), HAIRM, -9); a = Actor('strange', dict(sex=1, age=.69, muscle=.58, weight=.38, height=.585, ideal=.8, head=.95, morphs=mf('head-rectangular .35 head-oval .2 chin-triangle .3 cheek-bones .6 cheek-volume -.45 nose-scale-vert .3 nose-hump .2 nose-point-width -.25 chin-height .2')), skin='#dcb096', eyes='#6f94a4', hair='#251d1f', browc='#1d1618', brow=1.1, lines=dict(naso=.45, bag=.35, fore=.4, hollow=.55, crow=.35, frown=.2), blush=.12, browp=[(10.5, 46.5), (15, 49), (22, 51.8), (30, 53.8), (38, 52.6), (45, 48.6), (50.5, 43.6)],
              hairdo=S.several(S.short(S.back(.65, .10), L=.050, n=300, w=.0070, height=.013, cling=1., hi='#6a5c5e', mask=np.where(W_ > 0, -9, HAIRM)), lambda a: S.locks(a, S.back(.12, .02), 300, .046, .0042, height=.003, cling=1.5, jitter=.15, wander=.06, mask=W_, col=gr, hi='#f2f0ee', seed=3), goatee(.0052, 170, .0016, '#3a2e30', 11, .7)))
    if v == 'stregone':
        b = cloth('#31507a', '#1c2f52', fold=1.); b0 = cloth('#31507a', '#1c2f52', fold=0); top(a, cloth('#22304c'), .5, 1.95, .008, .004, oid=2, neck=(1.06, .07)); top(a, b, .0, 1.55, .013, .008, vee=(.66, .050)); belt(a, .29, LEATHER('#5b4028'), .030, .007, .017, oid=9, buckle=(.030, .028, GOLD())); belt(a, .20, LEATHER('#6b4a2e'), .012, .005, .018, oid=8, tilt=5); a.sheets = [skirt(a, b0, None, v=.24, L=.60, arc=(20, 340), nv=48, flare=1.35, off=.016, oid=10, pleats=9, depth=.015)]
        pants(a, cloth('#22304c', '#141d33'), .3, 1.7, .009, .006); boots(a, LEATHER('#3f2f26'), 1.25, .012, '#1d1613'); r = cloth('#a92f35', '#5d1a28', fold=0, rim=1.); r2 = cloth('#c9862f', '#7d4a22', fold=0); a.sheets.append(cape(a, r, r2, L=1.32, flare=1.55, spread=140, depth=.026, thick=.024, fat=1.3, over=True)); collar(a, cloth('#a92f35', '#5d1a28', fold=.3), .125, .02, 46, 0, off=.020, flare=.052, oid=15, v=.99, stand=True, tilt=20)
        for t in (1.62, 1.70, 1.78, 1.86): limb(a, LEATHER('#6b4a2e'), t, .008, .012, .004, oid=32)
        P_, N = path_on(a, [(0, .84), (0, .83)], None, .020); c, n = P_[0], N[0]; q = qmq(n); am = join([lathe([(.012, .004), (.030, .004), (.033, 0), (.030, -.004), (.012, -.004), (.010, 0), (.012, .004)], 28, 'z')] + [tube(np.array([(np.sin(g) * .013, np.cos(g) * .013, .002), (np.sin(g + .5) * .030, np.cos(g + .5) * .030, .002)]), .0022, 6) for g in np.linspace(0, PI2, 6, endpoint=False)]); d = place(am, c, q); a.add(d, *near(a, np.repeat(c[None], len(d.P), 0)), GOLD(), 24); e = place(ball((0, 0, 0), .0105, 8, (1.25, .8, .6)), c + qr(q, [0, 0, .004]), q); a.add(e, *near(a, np.repeat(c[None], len(e.P), 0)), mat('light', '#6dffa0', glow=.7), 25); return a
    w = cloth('#c4ccd3', '#7c889c', fold=.9); n = cloth('#2c3b58', '#182238', fold=.7); top(a, n, .5, .2, .006, 0, oid=2, neck=(1.09, .035)); top(a, w, .0, 1.70, .012, .007, neck=(1.03, .05)); collar(a, n, .046, .02, 8, 0, off=.010, flare=.003, stand=True, v=1.01); P_, N = path_on(a, [(.052, .97), (.074, .78), (.070, .5), (.066, .30)], None, .0125); q = slab(P_, N, .006, .002); a.add(q, *near(a, q.P), n, 6); [buttons(a, x, vv, vv, 1, FE('#aab2ba'), .0055, .016) for x, vv in ((.074, .78), (.072, .62), (.070, .46), (.067, .32))]
    belt(a, .28, n, .026, .005, .014, oid=9); a.sheets = [skirt(a, cloth('#c4ccd3', '#7c889c', fold=0), None, v=.25, L=.78, arc=(8, 352), nv=52, flare=1.4, off=.014, oid=10, pleats=9, depth=.014)]; rolled_at(a, w, 1.66, .026, .008); pants(a, n, .3, 2.0, .010, .007); shoes(a, LEATHER('#23262f'), .008); gloves(a, mat('flat', '#8aa0ae', '#5a6f86', gloss=.45, gpow=22, fold=.4), 1.74, .0038); return a
@role
def wong(v=''):
    """the Censor: he burns the forbidden books, after learning them by heart"""
    a = Actor('wong', dict(sex=1, age=.69, muscle=.55, weight=.72, height=.54, ideal=.35, race=(0, 1, 0), head=1.0, shoulders=.006, morphs=mf('head-round .45 cheek-volume .3 chin-width .3 nose-scale-horiz .15 measure-neck-circ .5')), skin='#cf9e74', eyes='#33231a', hair='#221c1e', brow=1.0, lines=dict(naso=.55, bag=.45, fore=.35, frown=.35), blush=.15, scalp=True, hairdo=S.locks and (lambda a: S.locks(a, S.crown((0, 138, 0), .2), 560, .006, .0042, height=.003, cling=1.2, seg=4, jitter=.3, hi='#4a4244', wander=.3)))
    r = cloth('#6d2f35', '#3c1a2a', fold=1.); r0 = cloth('#6d2f35', '#3c1a2a', fold=0); d = cloth('#33262c', '#1c151d', fold=.8); top(a, d, .4, 1.95, .008, .004, oid=2, neck=(1.06, .05)); t = top(a, r, .0, 1.62, .015, .010, joints=1.4, vee=(.72, .045)); belt(a, .28, LEATHER('#3a2a22'), .034, .007, .019, oid=9, buckle=(.026, .030, FE('#8d8372'))); a.sheets = [skirt(a, r0, d, v=.25, L=.86, arc=(10, 350), nv=52, flare=1.5, off=.017, oid=10, pleats=9, depth=.018)]; pants(a, d, .3, 1.8, .010, .008); boots(a, LEATHER('#2c2220'), 1.4, .011, '#171210')
    for g in (1, -1): P_, N = path_on(a, [(g * .050, 1.00), (g * .046, .82), (g * .004, .70), (g * -.03, .50), (g * -.034, .32)], None, .0165 + (.003 if g > 0 else 0)); q = slab(P_, N, .016, .003); a.add(q, *near(a, q.P), cloth('#8a6a3c', '#54402a', fold=.2), 6 + (g > 0))
    put(a, shell(a, zone(arms=2.0, arm0=1.30), .010, 3, cover=False, cut=trim(arm0=1.44, sl=1.93)), LEATHER('#4a3428'), 30); P_, d_ = ring(a, v=.23, off=.022, n=120); i = int(np.argmin(np.abs(np.degrees(np.arctan2(d_[:, 0], d_[:, 2])) - 62))); c, n = P_[i], nz(d_[i] * [1, 0, 1]); R_ = np.stack([np.cross([0, 1., 0], n), [0, 1, 0], n], 1); k = a.b.height / 1.75; bk = box(c + n * .022 * k - [0, .055 * k, 0], (.046 * k, .064 * k, .015 * k), R_); pg_ = box(c + n * .022 * k - [0, .055 * k, 0] + R_[:, 0] * .003, (.0455 * k, .060 * k, .0115 * k), R_); a.add(bk, *near(a, np.repeat(c[None], len(bk.P), 0)), LEATHER('#5a2a24'), 26); a.add(pg_, *near(a, np.repeat(c[None], len(pg_.P), 0)), cloth('#d9cfb8', fold=0), 27); strap(a, [(-.05, .27), (-.05, .26)], LEATHER('#3a2a22'), .01, .003, .026, oid=28)
    m = (WZ_HAND(a) * (.55 + .45 * np.sin(a.X[:, 0] * 90) * np.sin(a.X[:, 1] * 120)))[:, None]; a.A[:, 4:7] = a.A[:, 4:7] * (1 - .45 * m); return a
def WZ_HAND(a): return fine(np.clip((WZ['hand'] - .3) * 1.6, 0, 1))
@role
def carol(v=''):
    """a cell in the Vault carries her name: it is empty"""
    a = Actor('carol', dict(sex=0, age=.585, muscle=.78, weight=.42, height=.63, ideal=1., cup=.42, head=.93, morphs=mf('head-square .45 chin-width .3 chin-prominent .4 cheek-bones .5 nose-greek .4 nose-point-width -.2 eye-height2 -.2 mouth-scale-horiz .2 eyebrows-trans-down .2')), skin='#eac4a8', eyes='#5f86a8', hair='#e0bd78', browc='#8f6c3a', brow=.95, lidw=1.2, lips='#b5605a', lines=dict(naso=.1), blush=.25, hairdo=S.short(S.part_at(24, .30, .50), L=.098, n=400, w=.0068, height=.012, jitter=.10, hi='#fff0c4', wander=.06, cling=1.15))
    def f(o):
        up = (o.v - np.interp(o.ax, [0, .05, .10, .16], [.735, .755, .80, .70])) * H_; bk = (o.v - .80) * H_; t = np.where(o.fr > -.03, up, bk); hip = .017 - np.abs(o.v - .235) * H_; t = np.maximum(t, hip); arm = np.maximum((.40 - o.ta) * .25, (o.ta - 1.42) * .25 + .010 * np.clip(o.af / .04, -1, 1)); leg = (o.tl - 1.12) * .42 + .030 * np.clip(o.lf / .06, -1, 1); f1 = o.pick(t, arm, leg); return f1, -1., -1.
    s = suit(a, f, suitm('#2a4a86', '#b9303a', '#d8a743', line=.0009, pipe=(-.001, .0050, 2), fold=.4, gloss=.16, gpow=30), hands=True, legs=1.99, off=.0045, neck=(1.10, .030)); shoes(a, mat('flat', '#b9303a', '#6d1a2a', gloss=.16, gpow=30), .006, '#4a1620'); gd = mat('flat', '#e3b550', '#94682c', gloss=.5, gpow=26, line=.8); decal(a, s, S_star(47, 8, .42) if False else S_star(44, 5, .40), gd, at=(0, .745), box_=50, step=1.); anatomy(a, .5, abs_=.4, off=.007)
    for g in (1, -1): seam(a, [(g * .045, .72), (g * .060, .55), (g * .052, .32)], .0011, .006); seam(a, [(g * .08, .75), (g * .06, .45), (g * .07, .28)], .0011, .006, side=-1)
    if v == 'luce': a.skin = mat('flat', '#ffe9a8', '#ffc65a', gloss=.6, gpow=10, rim=1.6, glow=.12, black=-3); a.fire = True; a.eyec = hexc('#ffffff')
    return a

# ---------------------------------------------------------------- the Two Waters, the Five Roads
def panther(a, line_='#c3a24c', dot='#b9c4d2', base='#23262f'):
    """black cloth that remembers every blow: gold lines, silver teeth"""
    def f(o):
        ch = np.abs(((o.v * H_ - o.ax * .55) / .042 + .5) % 1 - .5) * .042; z1 = (o.v > .56) & (o.v < .98); L1 = np.where(z1, ch, 9); L2 = np.abs(o.ax - np.interp(o.v, [.05, .3, .56], [.045, .070, .11])); L2 = np.where(o.v < .56, L2, 9); al = np.abs(((o.al + o.af * .9) / .052 + .5) % 1 - .5) * .052; al = np.where((o.ta < .75) | (o.ta > 1.25) & (o.ta < 1.9), al, 9); ll = np.where(o.tl < .85, np.abs(o.lf - .018), np.abs(((o.ll - o.lf * .8) / .060 + .5) % 1 - .5) * .060); ll = np.where(o.tl > 1.85, 9, ll); m = o.pick(np.minimum(L1, L2), al, ll); return -1., .0021 - m, o.pick(np.where(z1 & (np.abs(((o.ax) / .030) % 1 - .5) < .14), .0034 - ch, -1), -1., -1.)
    s = suit(a, f, suitm(base, base, line_, dot, line=0, fold=.35, gloss=.09, gpow=60, rim=1.6), hands=True, legs=1.99, off=.0045, neck=(1.10, .03)); shoes(a, mat('flat', base, gloss=.09, gpow=60, rim=1.6), .006, '#14161c'); anatomy(a, .8, abs_=.6, off=.006); fangs(a, FE('#c7ced8', gloss=.4), .13, 11, .036, off=.009, string=FE('#8d97a6')); return s
def catmask(a, base='#23262f', line_='#c3a24c', dot='#b9c4d2', glass='#dfe6ee'):
    def f(M_): x, y, z = np.abs(M_[:, 0]), M_[:, 1], M_[:, 2]; q = [np.abs(y - (64 + .55 * x)), np.abs(y - (82 + .55 * x)), np.abs(y - (-4 - .75 * x)), np.abs(y - (-22 - .75 * x)), np.abs(x - np.interp(y, [-10, 50, 130], [15, 11, 24]))]; q[0] = np.where(x < 62, q[0], 9e3); q[1] = np.where(x < 56, q[1], 9e3); q[2] = np.where((x > 18) & (x < 60), q[2], 9e3); q[3] = np.where((x > 18) & (x < 54), q[3], 9e3); q[4] = np.where((y > 48), q[4], 9e3); d = np.where(z > 0, np.minimum.reduce(q), 9e3); return -1., (2.0 - d) / 1000, -1.
    c = headwrap(a, .0062, nose=.8, m=suitm(base, base, line_, dot, line=0, fold=0, gloss=.12, gpow=50, rim=1.6)); paintwrap(c, f); a.brow = []; lens(a, c, [(12, 31), (24, 28.5), (40, 33), (50, 41.5), (42, 44), (26, 41.5), (15, 37)], mat('flat', glass, gloss=.5, gpow=14, line=.5), mat('flat', line_, gloss=.4, gpow=20, line=.5), 1.8, squeeze=.4)
    h, k = headframe(a)
    for g in (1, -1): P_ = np.array([(g * 46, 116, 4), (g * 56, 148, 0), (g * 62, 178, -6)], float) / 1000 * k + h; e = tube(P_, np.array([.0230, .0150, .0010]) * k, 10); e.P = f4((e.P - P_[0]) * [1, 1, .62] + P_[0]); e.N = normals(e.P, e.T); a.onhead(e, mat('flat', base, gloss=.3, gpow=24, rim=1.4), 43)
    return c
@role
def shuri(v=''):
    """she holds the Two Waters together with Namor; her mother scolds her because she does not eat"""
    m_ = v == 'pantera'; a = Actor('shuri', dict(sex=0, age=.53, muscle=.58, weight=.28, height=.50, ideal=.9, cup=.35, race=(1, 0, 0), head=.96, morphs=mf('head-oval .5 eye-scale .15 cheek-bones .5 nose-width2 -.2 nose-scale-horiz -.25 mouth-scale-horiz -.1 chin-triangle .2')), skin='#6e4530', eyes='#33211a', hair='#171214', brow=.95, lidw=1.35, lips='#7a3a3a', blush=.15, scalp=not m_, hairdo=None if m_ else S.several(lambda a: S.locks(a, S.crown((0, 142, -10), .1), 420, .030, .0085, height=.020, cling=.1, curl=.007, freq=3, jitter=.3, wander=.5, hi='#463a3c', mask=np.minimum(HAIRM, MAP[:, 1] - np.interp(MAP[:, 2], [-110, -40, 60], [58, 84, 92])))))
    if v: panther(a); catmask(a) if m_ else None; return a
    d = cloth('#24496b', '#142a48', fold=.8, rim=1.1); d0 = cloth('#24496b', '#142a48', fold=0, rim=1.1); w = cloth('#2c7f86', '#174b5c', fold=0, rim=1.1); g = mat('flat', '#b4bcc9', '#6c788d', gloss=.25, gpow=40, line=.8); top(a, d, .0, .22, .008, .004, neck=(1.03, .115)); belt(a, .32, g, .026, .006, .011, oid=9); neckrings(a, g, 6); fangs(a, mat('flat', '#d9704f', '#8f3b38', gloss=.4, gpow=20), .12, 13, .030, .0065, .092, .011); a.sheets = [skirt(a, d0, w, v=.28, L=1.02, nv=60, flare=1.7, off=.010, oid=10, pleats=13, depth=.020), cape(a, w, cloth('#1b3b58', fold=0), L=1.30, flare=1.45, spread=112, depth=.022, thick=.012, fat=1.05, over=True)]
    for t in (.52, 1.55, 1.66, 1.77): limb(a, g, t, .008, .006, .004, oid=21)
    shoes(a, LEATHER('#1f2f45'), .005); return a
def isicholo(a, m, r0=.090, r1=.142, h=.108, tilt=-22, y=66, band=None, oid=27):
    """the round flared hat of a queen"""
    c, s = _c._crownpts(a, y, z=-22); q = qa((1, 0, 0), tilt); up = qr(q, [0, 1., 0])
    for pt, mt, o, _ in a.parts:
        if not isinstance(mt, list) and mt[0] == 12: z_ = (pt.m.P - (c - up * .004)) @ up; ok_ = (z_[pt.m.T] < 0).all(1); pt.m.T = i4(pt.m.T[ok_]); pt.m.G = pt.m.G[ok_] if len(np.atleast_1d(pt.m.G)) == len(ok_) else pt.m.G
    L_ = lathe([(0, h * .92), (r1 * .80, h), (r1, h * .96), (r1 * .97, h * .80), (r0 * 1.14, h * .30), (r0, 0), (r0 * .95, -.004), (r0 * .92, h * .3)], 44, 'y'); L_.P = f4(L_.P * [.92 * s, s, 1.08 * s]); L_.N = normals(L_.P, L_.T); a.onhead(place(L_, c, q), m, oid)
    if band is not None: b = lathe([(r0 * 1.02, -.002), (r0 * 1.05, 0), (r0 * 1.09, .018), (r0 * 1.06, .020)], 44, 'y'); b.P = f4(b.P * [.92 * s, s, 1.08 * s]); a.onhead(place(b, c, q), band, oid + 1)
@role
def ramonda(v=''):
    """the queen mother, in the kitchen"""
    a = Actor('ramonda', dict(sex=0, age=.76, muscle=.45, weight=.44, height=.56, ideal=.7, cup=.5, race=(1, 0, 0), head=.95, morphs=mf('head-oval .3 cheek-bones .7 nose-scale-horiz -.1 chin-prominent .1 mouth-scale-horiz .1')), skin='#6b4330', eyes='#33201a', hair='#c9c4c0', browc='#4a3c3a', brow=.9, lidw=1.3, lips='#7d3238', lines=dict(naso=.45, bag=.35, fore=.25, crow=.4), blush=.15, hairdo=lambda a: S.locks(a, S.crown((0, 142, -10), .3), 380, .014, .0060, height=.006, cling=.6, curl=.004, freq=3, jitter=.25, wander=.4, hi='#f1eeec'))
    p = cloth('#6a2f5c', '#3a1a3e', fold=1.); p0 = cloth('#6a2f5c', '#3a1a3e', fold=0); g = GOLD(); top(a, p, .0, 1.10, .010, .007, neck=(1.03, .115)); rolled_at(a, cloth('#c9933c', '#7f5626'), 1.08, .022, .007, .013); sk = skirt(a, p0, None, v=.25, L=.96, nv=56, flare=1.6, off=.012, oid=10, pleats=11, depth=.018); a.sheets = [sk, apron(a, cloth('#d9c9a8', '#a08d78', fold=0), None, v=.28, L=.66, w=58, off=.028, host=sk)]; neckrings(a, g, 6); belt(a, .29, cloth('#c9933c', '#7f5626'), .020, .005, .014, oid=9); shoes(a, LEATHER('#4a2a30'), .006); isicholo(a, cloth('#5c2850', '#331638', fold=0, tex=.5, foldf=30), band=g)
    for x in (1.60, 1.70): limb(a, g, x, .006, .005, .004, oid=21)
    return a
def anklewings(a, m, oid=72):
    """a small white wing on each ankle"""
    b = a.b; k = b.height / 1.75
    for S_, g in (('L', 1), ('R', -1)):
        o = b.h[BN[f'foot.{S_}']] + np.array([g * .040, .050, -.020]) * k; ms = []
        for i, (an, ln) in enumerate(((78, .150), (56, .165), (34, .150), (12, .120), (-10, .085))): d = np.array([g * .34, np.sin(np.radians(an)), -np.cos(np.radians(an))]); d = nz(d); u = nz(np.cross(d, [g, 0, .3])); t = np.linspace(0, 1, 8)[:, None]; w = .023 * np.sin(np.clip(t * 2.8 + .28, 0, np.pi)) ** .7 * k; c = o + d * t * ln * k + np.array([g * .002 * i, 0, 0]); n = nz(np.cross(u, d)) * .0018 * k; X = np.stack([c + u * w, c + n, c - u * w, c - n], 1); ms.append(grid(X, closed_v=True))
        q = join(ms); q.A[:, 2] = 1; a.add(q, *near(a, np.repeat(b.h[BN[f'foot.{S_}']][None], len(q.P), 0)), m, oid)
@role
def namor(v=''):
    """half of a throne, half of a vote"""
    a = Actor('namor', dict(sex=1, age=.60, muscle=.93, weight=.42, height=.58, ideal=1., head=.94, shoulders=.010, morphs=mf('head-triangular .3 cheek-bones .6 chin-triangle .3 chin-prominent .2 nose-hump .3 nose-greek .3 eye-corner2-up .4 ear-shape-pointed 1 ear-scale-vert .7 ear-wing .15 eyebrows-angle-up .4')), skin='#c08a63', eyes='#3f5a4a', hair='#15151b', brow=1.25, lidw=1.15, lines=dict(naso=.3, hollow=.4, frown=.35), blush=.15, browp=[(10, 44.5), (15, 47.4), (22, 51.4), (30, 55.4), (38, 56.6), (46, 54.4), (54, 50.2)], hairdo=S.several(crop(S.back(.42, .02), L=.050, side=.013, y=74, n=300, height=.008, jitter=.12, wander=.06, hi='#4a5468', mask=np.where((np.abs(MAP[:, 0]) < 15) & (MAP[:, 2] > 40), np.minimum(HAIRM + 13 - np.abs(MAP[:, 0]) * .85, 20), HAIRM))), stubble=.38)
    g = mat('flat', '#d6a444', '#8a5a25', gloss=.55, gpow=24, line=.9, rim=1.1); j = mat('flat', '#2f9a74', '#155c50', gloss=.6, gpow=18, rim=1.2); sc = mat('flat', '#2a7a5c', '#134a42', fold=0, gloss=.35, gpow=20, tex=.6, rim=1.2); anatomy(a, 1.05)
    def f(o): return -1., np.arctan2(o.fr, np.where(o.leg, o.x - o.sd * .10, o.x)) / PI2 * np.where(o.leg, 26, 44), o.y / .020
    z = zone(torso=(-.8, .4), legs=.42); put(a, paint(shell(a, z, .0060, 3, folds=.001, shoe=False, cut=trim(waist=.23, leg=.16)), f), suitm('#2a7a5c', '#2a7a5c', '#174f45', line=0, scales=(.0011, .020, 0), gloss=.35, gpow=20, fold=0), 4); belt(a, .20, g, .024, .006, .010, oid=9, buckle=(.040, .040, j)); nc = _nb.h[BN['neck01']] + [0, -.012, -.020]; dn = lambda x: np.linalg.norm((x - nc) * [1, 1.15, 1.05], axis=1); neck_ = shell(a, zone(torso=(.55, 1.3), arms=.5, neck=.03), .009, 8, cover=False, cut=lambda x, s_: np.minimum(trim(neck=(1.02, .06))(x, s_), .172 - dn(x))); r_ = lambda o: dn(o.X); paint(neck_, lambda o: (np.where(np.abs(r_(o) - .128) < .013, .013 - np.abs(r_(o) - .128), -.001 - np.abs(np.abs(r_(o) - .128) - .013)), .0016 - np.abs(r_(o) - .100), -1.)); put(a, neck_, suitm('#d6a444', '#2f9a74', '#8a5a25', gloss=.35, gpow=30, fold=0, line=.0012), 12); [limb(a, g, t, w, .006, .005, oid=21) for t, w in ((.62, .012), (1.62, .030), (1.86, .008))]; limb(a, g, 1.80, .018, .006, .005, leg=True, oid=22); anklewings(a, mat('flat', '#e6e1d6', '#a9b0bd', line=.8, rim=1.2))
    h, k = headframe(a)
    for q in (1, -1): c = h + np.array([q * 80, 4, -8]) / 1000 * k; a.onhead(place(ball((0, 0, 0), .008 * k, 7), c), j, 30)
    if v == 'mantello': a.sheets = [cape(a, cloth('#1f6a5a', '#0f3d40', fold=0, rim=1.1), cloth('#c79440', fold=0), L=1.36, flare=1.5, spread=122, depth=.024, thick=.018, fat=1.15, over=True)]
    return a
def inkfingers(a, col='#a02a30', k=1.):
    """red under the nails: they do not talk about it, not even among themselves"""
    b = a.b; m = np.zeros(len(a.X))
    for S_ in 'LR':
        for i in (1, 2, 3): p, q = b.h[BN[f'finger{i}-3.{S_}']], b.t[BN[f'finger{i}-3.{S_}']]; f = nz(q - p); d = (a.X - p) @ f / np.linalg.norm(q - p); r = np.linalg.norm(a.X - p - np.outer((a.X - p) @ f, f), axis=1); m = np.maximum(m, ss(-.45, .15, d) * (r < .016) * (d < 1.8))
    m = (m * k * (.75 + .25 * np.sin(a.X[:, 0] * 700) * np.sin(a.X[:, 1] * 600)))[:, None]; a.A[:, 4:7] = a.A[:, 4:7] * (1 - m) + np.array([h / max(.05, c) for h, c in zip(hexc(col), a.skinc)]) * m; return a
@role
def cassie(v=''):
    """every morning she lays the table for her father"""
    a = Actor('cassie', dict(sex=0, age=.452, muscle=.5, weight=.36, height=.50, ideal=.8, cup=.35, head=.98, morphs=mf('eye-scale .6 nose-curve-concave .8 nose-point-up .5 nose-volume -.5 nose-scale-horiz -.35 nose-scale-vert -.2 chin-height -.25 cheek-volume .35 head-round .55 mouth-scale-horiz -.15 mouth-upperlip-volume .2 eyebrows-trans-up .2')), skin='#eec6ac', eyes='#5c86a0', hair='#5a3a28', brow=.9, lidw=1.2, lips='#bd6a62', blush=.45, lines=dict(naso=.05), hairdo=S.several(S.short(S.part_at(-16, .35, .3), L=.150, n=430, w=.0072, height=.012, cling=1.05, jitter=.10, wander=.08, hi='#9a6844', back_bone='neck01'), lambda a: S.locks(a, S.part_at(-16, .35, .3), 46, .150, .0072, height=.016, cling=1.0, jitter=.1, wander=.08, col='#7d4fa0', hi='#b98ad8', seed=9, mask=np.where((np.abs(MAP[:, 0]) > 34) & (MAP[:, 2] > -10), HAIRM, -9), back_bone='neck01')))
    if v:
        def f(o): hw = np.interp(o.v, [.0, .3, .55, .8, 1.], [.055, .062, .080, .10, .07]); t = hw - o.ax; f1 = o.pick(t, .010 - np.abs(o.af - .010) * .9 if False else -o.ao_ - .010, -o.lo - .018); return f1, -1., o.pick(.012 - np.abs(o.v - .27) * H_, (o.ta - 1.55) * .25, (o.tl - 1.30) * .42)
        s = suit(a, f, suitm('#5b3a8c', '#20222b', '#b9c2d0', '#3b414e', pipe=(.008, .0028, 2), fold=.4, gloss=.22, gpow=24), hands=True, legs=1.99, off=.0045, neck=(1.10, .03)); shoes(a, LEATHER('#3b414e'), .006, '#1c1f27'); anatomy(a, .45, abs_=.3, off=.006); decal(a, s, S_or(S_oval((0, 0), 17, 17)), mat('light', '#d8503e', glow=.35), at=(0, .74), box_=22, step=1., s=.62); decal(a, s, lambda p: np.minimum(20 - np.hypot(*p.T), np.hypot(*p.T) - 14.5), FE('#c3cad6'), at=(0, .74), box_=24, step=.9); return a
    t = cloth('#e3ded4', '#a5a3ab', fold=.6); top(a, t, -.02, .3, .008, .005, oid=2, neck=(1.0, .13)); d = cloth('#6a5a94', '#3f3563', fold=1.); j = top(a, d, .02, 1.94, .020, .012, oid=3, open=(.075, .065, .06), soft=9, band=cloth('#54467a')); hoodie(a, d, '#e3ded4', off=.026); pants(a, cloth('#454f68', '#2b3148', fold=1.), .28, 2.0, .009, .007); shoes(a, cloth('#d9d4cb', fold=0), .009, '#e6e0d6'); freckles(a); inkfingers(a); return a
@role
def kamala(v=''):
    a = Actor('kamala', dict(sex=0, age=.448, muscle=.45, weight=.36, height=.44, ideal=.8, cup=.32, head=.99, morphs=mf('eye-scale .55 nose-hump .35 nose-scale-vert .1 nose-scale-horiz -.1 nose-point-width .3 chin-height -.25 cheek-volume .4 head-round .5 mouth-scale-horiz .15 mouth-upperlip-volume .3 mouth-dimples-in .4')), skin='#bd8860', eyes='#3d2719', hair='#1f1718', brow=1.2, lidw=1.35, lips='#a5564e', blush=.35, lines=dict(naso=.06), hairdo=S.several(S.short(S.part_at(14, .3, .3), L=.23, n=460, w=.0076, height=.012, cling=1.0, jitter=.10, wander=.09, hi='#5c4440', back_bone='spine01', seg=10)))
    if v:
        def f(o): yo = np.maximum((o.v - .80 - .9 * np.maximum(0, .10 - o.ax)) * H_, .020 - np.abs(o.v - .02) * H_ * 0 - 9); t = np.maximum(yo, (.10 - o.v) * H_ * 0 - 9); f1 = o.pick(t, np.maximum((.36 - o.ta) * .25, (o.ta - 1.50) * .25), (o.tl - 1.18) * .42 + .02 * np.clip(o.lf / .05, -1, 1)); return f1, -1., -1.
        s = suit(a, f, suitm('#28528f', '#b52f38', '#dcae4b', pipe=(0., .0040, 2), fold=.6, gloss=.10, gpow=30), arms=1.95, legs=1.99, off=.0060, soft=3, folds=.003, neck=(1.08, .04)); shoes(a, mat('flat', '#b52f38', '#6d1a2a', gloss=.15, gpow=30), .006, '#4a1620'); gd = mat('flat', '#e3b550', '#94682c', gloss=.5, gpow=26, line=.8); decal(a, s, S_poly([(8, 46), (-16, 2), (-2, 4), (-10, -44), (18, 10), (3, 8), (20, 46)]), gd, at=(0, .56), box_=52, step=1., s=1.15); limb(a, gd, 1.70, .030, .010, .006, sides=(1,), oid=22); limb(a, mat('light', '#8fd0ff', glow=.5), 1.70, .008, .014, .004, sides=(1,), oid=23); belt(a, .235, cloth('#b52f38', '#75202e'), .016, .004, .013, oid=9); a.sheets = [skirt(a, cloth('#28528f', '#17305f', fold=0), cloth('#b52f38', fold=0), v=.225, L=.30, arc=(20, 340), nv=48, nu=10, flare=1.35, off=.009, oid=10, pleats=9, depth=.012)]; scarf(a, cloth('#c23a40', '#75202e', fold=.9), .064, .017, .016, 2); return a
    t = cloth('#d99a3c', '#93602a', fold=1.); top(a, t, .02, 1.60, .012, .008, vee=(.82, .020)); limb(a, cloth('#8a3a34'), 1.58, .012, .015, .004, oid=22); seam(a, [(0, .82), (0, .55)], .0016, .015, col=(.55, .2, .18)); a.sheets = [skirt(a, cloth('#d99a3c', '#93602a', fold=0), None, v=.235, L=.54, arc=(-68, 68), nv=26, flare=1.22, off=.0135, oid=10, pleats=5, depth=.010), skirt(a, cloth('#d99a3c', '#93602a', fold=0), None, v=.235, L=.54, arc=(74, 286), nv=36, flare=1.22, off=.0135, oid=11, pleats=6, depth=.010)]; pants(a, cloth('#3f5a78', '#28384f', fold=1.), .28, 2.0, .010, .008); shoes(a, cloth('#8a3a34', fold=0), .008, '#e6e0d4'); scarf(a, cloth('#8a4a78', '#4f2a52', fold=.9), .062, .015, .014, 2); limb(a, GOLD(), 1.84, .010, .006, .005, sides=(1,), oid=23); inkfingers(a); return a
def dritto(a, lo=.62, hi=.82):
    """a straight front from the ribs to the collarbones, for a jumper that hangs instead of clinging"""
    b = a.b; V = b.V = b.V.copy(); h = b.height; y, x = V[:, 1], np.abs(V[:, 0]); front = lambda f: V[(np.abs(y - f * h) < .012) & (x < .09), 2].max(); z0, z1 = front(lo), front(hi)
    cap = np.interp(y, [lo * h, hi * h], [z0, z1]); m = (y > lo * h) & (y < hi * h) & (x < .19) & (V[:, 2] > cap); V[m, 2] = cap[m] + (V[m, 2] - cap[m]) * .12
@role
def ines(v=''): # sixteen, sheep country, a jumper somebody else has worn before her
    a = Actor('ines', dict(sex=0, age=.425, muscle=.42, weight=.38, height=.40, ideal=.7, cup=.05, head=1.0, morphs=mf('head-round .4 eye-scale .45 nose-point-up .6 nose-scale-horiz .25 nose-volume .2 nose-scale-vert -.25 chin-height -.2 chin-prominent .2 cheek-volume .5 mouth-scale-horiz .1 mouth-upperlip-volume -.1 eyebrows-trans-up .25')), skin='#f0cdb4', eyes='#6f7f5a', hair='#b9803e', browc='#8a5c2c', brow=1.05, lidw=1.15, lips='#c07468', blush=.75, lines=dict(naso=.04), hairdo=S.several(S.short(S.part_at(4, .32, .3), L=.165, n=520, w=.0078, height=.026, cling=.86, jitter=.26, wander=.26, hi='#e8bc78', back_bone='neck01', seg=11)))
    if v == 'calzini': return a
    dritto(a); top(a, cloth('#5d7466', '#36493f', fold=1.1), -.04, 1.78, .022, .008, soft=12); limb(a, cloth('#e6dcc4', '#a89c8a'), 1.74, .016, .017, .005, oid=22); a.sheets = [skirt(a, cloth('#6c4636', '#43292a', fold=0), None, v=.225, L=.43, arc=(3, 357), nv=48, nu=10, flare=1.30, off=.012, oid=10, pleats=10, depth=.012)]; pants(a, cloth('#38405c', '#232740', fold=.5), .28, 2.0, .006, .006); shoes(a, LEATHER('#5a3a2a'), .010, '#2c1d18'); scarf(a, cloth('#d8c49a', '#9c8562', fold=.4), .063, .012, .014, 1); return a  # one low roll: two wobbling turns read as fingers at her throat
def quiver(a, m, fl='#7d4fa0', oid=68):
    """on the back, seven arrows"""
    b = a.b; k = b.height / 1.75; c = b.h[BN['spine01']] + np.array([-.04, -.06, -.135]) * k; q = qm(qa((0, 0, 1), -24), qa((1, 0, 0), -4)); w = lambda ms: place(join(ms), c, q, k); bk = np.repeat((c + [0, 0, .06])[None], 1, 0); tb = lathe([(0, -.24), (.040, -.24), (.046, .20), (.049, .205), (.049, .215), (.042, .215), (.040, .1), (0, .1)], 20, 'y'); sh, fe = [], []
    for i in range(7): x, z = .024 * np.cos(i * 2.4) * (i % 3 + .5) / 2, .024 * np.sin(i * 2.4) * (i % 3 + .5) / 2; h_ = .33 + .02 * (i % 3); sh.append(tube(np.array([(x, .1, z), (x, h_, z)]), .0028, 6)); fe += [box((x, h_ - .035, z), (.010, .030, .0008)), box((x, h_ - .035, z), (.0008, .030, .010))]
    for ms, mt, o in ((tb, m, 0), (join(sh), FE('#b9bfc8'), 1), (join(fe), cloth(fl, fold=0), 2)): r = place(ms, c, q, k); a.add(r, *near(a, np.repeat(bk, len(r.P), 0)), mt, oid + o)
    for sd in (1, -1): strap(a, [(-.115, .98), (-.02, .70), (.12, .40)], LEATHER('#2b2430'), .014, .004, .013, side=sd, oid=11)
@role
def kate(v=''):
    a = Actor('kate', dict(sex=0, age=.485, muscle=.58, weight=.34, height=.585, ideal=.95, cup=.38, head=.95, morphs=mf('eye-scale .3 nose-scale-horiz -.3 nose-hump .15 nose-point-width -.3 nose-scale-vert .2 head-oval .8 head-rectangular .2 cheek-bones .3 chin-prominent .2 chin-height .15 mouth-scale-horiz .3 mouth-upperlip-volume -.2 eye-corner2-up .2')), skin='#eac2a6', eyes='#6a8a9a', hair='#241a1e', brow=1.05, lidw=1.3, lips='#b55a58', blush=.35, lines=dict(naso=.06), hairdo=S.several(S.short(S.back(.5, .05), L=.080, n=380, w=.0070, height=.012, cling=1.15, jitter=.1, wander=.06, hi='#5c4a56'), lambda a: _c.plait(a, (0, .070, -.108), (.02, -.150, -.120), S.hairmat('#241a1e', '#5c4a56'), .026, 9)))
    if v:
        def f(o): hw = np.interp(o.v, [.0, .3, .6, .9], [.030, .040, .070, .13]); t = o.ax - hw; f1 = o.pick(t, .012 - np.abs(o.ao_ - .012), -o.lo - .012); return f1, -1., o.pick(-1., np.where(o.sd > 0, (o.ta - 1.18) * .25, (o.ta - 1.70) * .25), (o.tl - 1.22) * .42)
        s = suit(a, f, suitm('#6d3f98', '#1f1d27', '#c9b6e0', '#2c2834', pipe=(-.006, .0024, 2), fold=.4, gloss=.20, gpow=26), arms=1.95, legs=1.99, off=.0050, neck=(1.10, .03)); boots(a, LEATHER('#2c2834'), 1.30, .009, '#15131a', joints=.3); gloves(a, LEATHER('#2c2834'), 1.80, .006, sides=-1); anatomy(a, .45, abs_=.3, off=.0065); belt(a, .24, LEATHER('#2c2834'), .016, .006, .010, oid=9, buckle=(.020, .018, FE('#b9a7cf'))); quiver(a, LEATHER('#4a2c66', gloss=.3)); limb(a, LEATHER('#2c2834'), 1.45, .060, .012, .005, sides=(1,), oid=31); return a
    t = cloth('#7a5aa0', '#46345f', fold=1.); top(a, t, -.04, 1.96, .014, .011, joints=1.3, band=cloth('#634888'), neck=(1.05, .06)); neckband(a, cloth('#634888'), .015, .030); pants(a, cloth('#2f2d38', '#1b1922', fold=.8), .28, 2.0, .007, .005); boots(a, LEATHER('#3a2c2a'), 1.55, .010, '#1c1615'); inkfingers(a); return a
def insectwings(a, m, L=.62, oid=73, bone='spine01', spread=1.):
    """two pairs of wings, thin as breath"""
    b = a.b; k = b.height / 1.75; c = b.h[BN['spine01']] + np.array([0, .04, -.085]) * k; a.flap = 0.; W_ = []
    for g in (1, -1):
        for an, ln, wd in ((38, 1., .13), (-6, .74, .11)): t = np.linspace(0, 1, 15)[:, None]; an_ = np.radians(an * spread); d = nz(np.array([g * np.cos(an_), np.sin(an_), -.42])); u = nz(np.cross(d, [0, 0, 1.])) * g; w = wd * np.sin(np.clip(t ** .8 * np.pi, 0, np.pi)) ** .6; q = c + (d * t * L * ln + u * w * .15) * k; W_.append((g, q, u, w * k, d))
    def f(s_, pg, M, oid_, flags):
        B = M[BN[bone]]; p = lambda X: X @ B[:, :3].T + B[:, 3]
        for i, (g, q, u, w, d) in enumerate(W_):
            R_ = qmat(qa((0, 1, 0), g * s_.flap)); X = np.stack([q + u * w * .62, q + u * w * .2, q - u * w * .2, q - u * w * .62], 1); X = (X - c) @ R_.T + c; m_ = grid(p(X)); pg.draw(m_, m, oid=oid_ + (oid + i) * 1000, flags=FX); e = np.vstack([X[:, 0], X[::-1, 3]]); pg.stroke(p(e), np.full(len(e), .0011))
            for j in (1, 2): pg.stroke(p(X[:, j]), np.full(15, .0007), alpha=.8)
            for r in range(2, 14, 2): pg.stroke(p(np.linspace(X[r, 0], X[r, 3], 5)), np.full(5, .0005), alpha=.7)
    a.extra.append(f)
@role
def hope(v=''):
    """one centimetre tall: she mends the borders of the world, and every evening puts aside a slice of orange"""
    m_ = v == 'wasp'; a = Actor('hope', dict(sex=0, age=.60, muscle=.60, weight=.34, height=.56, ideal=1., cup=.38, head=.94, morphs=mf('head-triangular .3 head-oval .3 cheek-bones .45 cheek-volume -.1 nose-scale-horiz -.35 nose-hump .35 nose-scale-depth .2 chin-triangle .25 chin-prominent .2 eye-corner2-up .5 eye-height2 -.25 mouth-scale-horiz .1 mouth-lowerlip-volume .2')), skin='#e8c1a6', eyes='#6b8a5a', hair='#2a1e20', browc='#6a4c42', brow=.5, lidw=1.35, lips='#a8504e', lines=dict(naso=.12, bag=.1), blush=.2, scalp=not m_, hairdo=None if m_ else S.short(S.part_at(18, .28, .22), L=.118, n=430, w=.0068, height=.010, cling=1.1, jitter=.06, wander=.05, hi='#6a4e50'))
    def f(o): hw = np.interp(o.v, [.0, .3, .55, .8, 1.], [.030, .046, .075, .115, .10]); t = hw - o.ax; f1 = o.pick(t, o.ao_ - .010, o.lo - .020); return f1, -1., o.pick(.016 - np.abs(o.v - .25) * H_, (o.ta - 1.45) * .25, (o.tl - 1.20) * .42)
    s = suit(a, f, suitm('#2b2f3b', '#c8932f', '#8d2f36', '#3f4654', pipe=(0., .0026, 2), fold=.45, gloss=.25, gpow=24), hands=True, legs=1.99, off=.0050, neck=(1.10, .03)); shoes(a, LEATHER('#3f4654'), .006, '#1d2028'); anatomy(a, .45, abs_=.3, off=.0065); b = a.b; k = b.height / 1.75; dk = LEATHER('#5a4030')
    if m_:
        c = headwrap(a, .010, soft=8, m=suitm('#2b2f3b', '#c8932f', '#8d2f36', line=.0009, fold=0, gloss=.45, gpow=16, rim=1.4), swell=lambda M_: 5 * ss(-20, 60, M_[:, 1])); paintwrap(c, lambda M_: ((np.minimum(26 - np.abs(M_[:, 0]) * (1 + .012 * np.maximum(0, M_[:, 1])), M_[:, 1] + 62)) / 1000 * (M_[:, 2] > -200), -1., -1.)); a.brow = []; lens(a, c, [(12, 24), (26, 20), (44, 28), (55, 44), (48, 55), (30, 52), (15, 40)], mat('flat', '#d9b04a', '#8f6326', gloss=.6, gpow=12), mat('flat', '#1b1d26'), 2.6, squeeze=.3, off=3.4); insectwings(a, mat('glass', '#cfe3ea', '#f2fbff', alpha=.42)); return a
    belt(a, .23, dk, .020, .006, .011, oid=9, buckle=(.020, .020, FE('#b99a5a'))); pouches(a, .23, (56, -56, 80), dk, .022, .042, .020); q = qa((0, 0, 1), 28); c0 = b.h[BN['spine02']] + np.array([.02, .06, -.115]) * k; nd = join([tube(np.array([(0, -.42, 0), (0, .0, 0), (0, .40, 0)]) , np.array([.0006, .0052, .0062]), 8), place(lathe([(.010, -.0028), (.0165, -.0028), (.0165, .0028), (.010, .0028), (.010, -.0028)], 20, 'z'), (0, .415, 0), ID, (1., 1.7, 1.))]); r = place(nd, c0, q, k); a.add(r, *near(a, np.repeat((c0 + [0, 0, .06])[None], len(r.P), 0)), FE('#ccd3da', gloss=.8), 69); th = tube(np.array([c0 + qr(q, [0, .43, 0]) * k + np.array([np.sin(t * 5) * .02, -t * .30, -.012 - .02 * np.sin(t * 3)]) * k for t in np.linspace(0, 1, 22)]), .0016 * k, 5); a.add(th, *near(a, np.repeat((c0 + [0, 0, .06])[None], len(th.P), 0)), mat('flat', '#c43a3a', line=.5), 70)
    P_, d_ = ring(a, v=.23, off=.024, n=120); i = int(np.argmin(np.abs(np.degrees(np.arctan2(d_[:, 0], d_[:, 2])) + 34))); sp = place(join([lathe([(0, .022), (.016, .022), (.016, .017), (.009, .015), (.009, -.015), (.016, -.017), (.016, -.022), (0, -.022)], 18, 'y')]), P_[i] + [0, -.012, 0], ID, k); a.add(sp, *near(a, np.repeat(P_[i][None], len(sp.P), 0)), mat('flat', '#d9b98a'), 71); a.onhead(place(lathe([(.012, -.001), (.0135, 0), (.012, .001)], 8, 'y'), headframe(a)[0]), dk, 72) if False else None; return a

# ---------------------------------------------------------------- monasteries, resistances, stasis
def armrings(a, m, n=5, t0=1.12, t1=1.72, glow_=None, oid=74):
    """five rings on each forearm: at night they ring by themselves"""
    for i, t in enumerate(np.linspace(t0, t1, n)): limb(a, m, t, .010, .010, .009, oid=oid, tilt=3 * (-1) ** i); glow_ is not None and limb(a, glow_, t, .0026, .0185, .002, oid=oid + 1, tilt=3 * (-1) ** i)
@role
def shangchi(v=''):
    """he keeps a monastery between two worlds"""
    a = Actor('shangchi', dict(sex=1, age=.55, muscle=.82, weight=.38, height=.55, ideal=1., race=(0, 1, 0), head=.95, morphs=mf('head-oval .2 head-square .2 chin-prominent .2 cheek-bones .4 nose-scale-horiz .05')), skin='#d9aa80', eyes='#33231a', hair='#1b1719', brow=1.2, lines=dict(naso=.2, crow=.1), blush=.2, hairdo=crop(S.part_at(-14, .55, .5), L=.052, side=.013, y=80, height=.018, hi='#4e4648'))
    def f(o): hw = np.interp(o.v, [.2, .5, .8, 1.], [.055, .070, .095, .10]); t = np.where(o.fr > 0, hw - o.ax, -.02); return o.pick(t, -1., -1.), np.where(o.arm, np.arctan2(o.af, o.ao_) / PI2 * 16, np.arctan2(o.fr, o.x) / PI2 * 40), np.where(o.arm, o.al, o.y) / .026
    z = zone(torso=(-.14, 1.3), arms=1.35, neck=.08); s = put(a, paint(shell(a, z, .012, 5, folds=.005, cut=trim(hem=-.03, sl=1.06, neck=(1.06, .05))), f), suitm('#a8292f', '#7c1c28', '#6b1722', '#d9a441', line=0, pipe=(0., .0022, 3), scales=(.0010, .026, 0), fold=.7, gloss=.12, gpow=30), 1); collar(a, cloth('#7c1c28'), .034, .02, 9, 0, off=.012, flare=.002, stand=True, v=1.02); seam(a, [(0, .98), (0, .6), (0, .28)], .0014, .014, s)
    for q in (.88, .72, .56, .40): P_, N = path_on(a, [(-.030, q), (0, q - .004), (.030, q)], s, .0145); t = tube(P_, .0030, 7); a.add(t, *near(a, t.P), mat('flat', '#d9a441', '#8a5a25', gloss=.4, gpow=24), 20); b_ = ball(P_[len(P_) // 2] + N[len(P_) // 2] * .003, .0062, 6); a.add(b_, *near(a, np.repeat(P_[len(P_) // 2][None], len(b_.P), 0)), mat('flat', '#d9a441', gloss=.4, gpow=24), 21)
    belt(a, .24, cloth('#221d24', '#121019', fold=.6), .030, .006, .016, oid=9); P_, N = path_on(a, [(.055, .24), (.060, .05), (.066, -.16)], None, .026); q = slab(P_, N, .018, .003); a.add(q, *near(a, q.P), cloth('#221d24', '#121019', fold=.6), 10); pants(a, cloth('#2a262e', '#17141c', fold=1.), .28, 1.72, .013, .011); boots(a, LEATHER('#26201f'), 1.58, .010, '#141012'); armrings(a, mat('metal', '#5a4630', '#f3d9a0', '#c0934c', '#2a1e14', p=(.3, .8, .1, 0, 0), rim=1.1), glow_=mat('light', '#ffb152', glow=.9) if v == 'anelli' else None); return a
@role
def yelena(v=''):
    """her gift sits in front of her at breakfast"""
    a = Actor('yelena', dict(sex=0, age=.50, muscle=.62, weight=.38, height=.44, ideal=.9, cup=.38, head=.97, morphs=mf('head-round .5 cheek-volume .25 cheek-bones .4 nose-point-up .3 nose-scale-horiz -.1 nose-volume -.2 chin-prominent .15 mouth-lowerlip-volume .3 eye-corner2-down .25 eyebrows-trans-down .2')), skin='#ecc6ac', eyes='#7f8d6a', hair='#dcc28c', browc='#8d713f', brow=1.0, lidw=1.2, lips='#b9685f', lines=dict(naso=.08, bag=.15), blush=.35, hairdo=S.several(S.short(S.back(.32, .03), L=.072, n=360, w=.0066, height=.007, cling=1.4, jitter=.1, hi='#fff0c8'), lambda a: _c.plait(a, (0, .060, -.104), (.035, -.120, -.115), S.hairmat('#dcc28c', '#fff0c8'), .019, 9)))
    g = cloth('#c9cbc2', '#878d94', fold=.8); top(a, g, .0, 1.94, .008, .005, oid=2, neck=(1.08, .04)); vs = cloth('#59614c', '#363c39', fold=.7); s = put(a, shell(a, zone(torso=(-.05, 1.2), arms=.12), .020, 7, folds=.004, cut=trim(hem=.16, sl=.08, neck=(1.0, .10))), vs, 3); seam(a, [(0, .88), (0, .55), (0, .20)], .0018, .024, s); [pocket(a, x, y_, .034, .070, vs, .025, s, True, None) for x, y_ in ((.075, .50), (-.075, .50), (.078, .80))]; P_, N = path_on(a, [(-.095, .90), (-.045, .80)], s, .026)
    lt = LEATHER('#33362f'); belt(a, .20, lt, .020, .007, .015, oid=9, buckle=(.020, .018, FE())); pouches(a, .20, (60, -60, 88, -88), lt); pants(a, cloth('#6b6f60', '#40443f', fold=1.), .28, 1.55, .011, .008); boots(a, LEATHER('#2c2a28'), 1.42, .011, '#171615'); gloves(a, lt, 1.84, .005, cut=None) if False else put(a, shell(a, zone(arms=2.12, arm0=1.80, hands=True), .0045, 1, cover=False, joints=0), lt, 34); limb(a, lt, 1.0, .026, .012, .008, leg=True, oid=32)
    bt = FE('#8b939d'); k = a.b.height / 1.75; c = a.b.h[BN['spine01']] + np.array([0, -.02, -.128]) * k
    for g_ in (1, -1): q = qa((0, 0, 1), 32 * g_); t = place(tube(np.array([(0, -.24, 0), (0, .24, 0)]), .0095, 10), c + np.array([0, 0, -.012 * (g_ > 0)]), q, k); a.add(t, *near(a, np.repeat((c + [0, 0, .06])[None], len(t.P), 0)), bt, 68 + (g_ > 0)); h_ = place(tube(np.array([(0, .10, 0), (0, .245, 0)]), .0125, 10), c + np.array([0, 0, -.012 * (g_ > 0)]), q, k); a.add(h_, *near(a, np.repeat((c + [0, 0, .06])[None], len(h_.P), 0)), LEATHER('#26272b'), 70)
    if v == 'vedova': pass
    return a
@role
def natasha(v=''):
    """alive, and from another world"""
    a = Actor('natasha', dict(sex=0, age=.57, muscle=.62, weight=.37, height=.47, ideal=1., cup=.45, head=.96, morphs=mf('head-oval .3 head-round .2 cheek-bones .5 nose-point-width -.2 nose-scale-horiz -.1 mouth-upperlip-volume .6 mouth-lowerlip-volume .5 chin-prominent .1 eye-corner2-up .25')), skin='#ecc3a7', eyes='#5f8a62', hair='#8f3522', browc='#6b2a1c', brow=.95, lidw=1.4, lips='#a8413e', lines=dict(naso=.1, bag=.1), blush=.25, hairdo=S.several(S.short(S.back(.36, .04), L=.080, n=370, w=.0068, height=.010, cling=1.25, jitter=.1, wander=.06, hi='#d8683e'), lambda a: _c.plait(a, (.0, .050, -.108), (-.055, -.190, -.085), S.hairmat('#8f3522', '#d8683e'), .023, 11)))
    def f(o): hw = np.interp(o.v, [.0, .3, .55, .8, 1.], [.045, .055, .085, .115, .09]); return o.pick(o.ax - hw, o.af - .004, o.lf - .006), -1., -1.
    s = suit(a, f, suitm('#2a2c35', '#2a2c35', '#5f6677', '#8f2f33', line=0, pipe=(0., .0022, 2), fold=.5, gloss=.16, gpow=40, rim=1.4), arms=1.95, legs=1.99, off=.0050, neck=(1.06, .07)); collar(a, cloth('#2a2c35', '#15161d'), .030, .02, 20, 0, off=.008, flare=.004, stand=True, v=1.02); seam(a, [(0, .93), (0, .6), (0, .28)], .0013, .007, s); anatomy(a, .45, abs_=.3, off=.0065); boots(a, LEATHER('#24252d'), 1.25, .009, '#121318', joints=.3); gloves(a, LEATHER('#24252d'), 1.70, .0058)
    lt = LEATHER('#33353f'); belt(a, .235, lt, .018, .006, .010, oid=9); P_, N = path_on(a, [(0, .235), (0, .225)], None, .019); hg = place(solid(np.array([(x, y, .004) for x, y in ((-.016, .018), (.016, .018), (.003, 0), (.016, -.018), (-.016, -.018), (-.003, 0))]), np.array([[0, 5, 2, 1], [5, 4, 3, 2]]), .004)[0], P_[0], qmq(N[0])); a.add(hg, *near(a, np.repeat(P_[:1], len(hg.P), 0)), mat('flat', '#b0343a', gloss=.3, gpow=20), 24)
    for t in (1.40, 1.50, 1.60): limb(a, FE('#7d8694'), t, .013, .008, .006, oid=32)
    limb(a, lt, .62, .017, .012, .006, leg=True, oid=33); h_ = a.b.h; k = a.b.height / 1.75
    for g in (1, -1): c = h_[BN[f'upperleg01.{"L" if g > 0 else "R"}']] * .42 + h_[BN[f'lowerleg01.{"L" if g > 0 else "R"}']] * .58 + np.array([g * .105, .06, 0]) * k; q = join([box(c, np.array([.014, .075, .030]) * k), box(c + np.array([0, .085, -.010]) * k, np.array([.012, .030, .016]) * k)]); a.add(q, *near(a, np.repeat((c - [g * .05 * k, 0, 0])[None], len(q.P), 0)), lt, 35)
    return a
def katana(a, m, hilt, g=1, oid=68):
    """crossed on the back"""
    b = a.b; k = b.height / 1.75; c = b.h[BN['spine01']] + np.array([0, .02, -.135 - .014 * (g > 0)]) * k; q = qa((0, 0, 1), 36 * g); near_ = lambda r: near(a, np.repeat((c + [0, 0, .06])[None], len(r.P), 0)); t = np.linspace(-.40, .24, 11); sc = place(tube(np.stack([.018 * (t / .4) ** 2, t, 0 * t], 1), .0125, 8), c, q, k); a.add(sc, *near_(sc), m, oid); h_ = place(join([tube(np.array([(.008, .245, 0), (.016, .46, 0)]), .0105, 8), place(lathe([(0, .004), (.030, .003), (.030, -.003), (0, -.004)], 18, 'y'), (.008, .246, 0))]), c, q, k); a.add(h_, *near_(h_), hilt, oid + 1)
@role
def deadpool(v=''):
    """awake in stasis, with a photograph of nine people in his pocket"""
    m_ = v != 'volto'; a = Actor('deadpool', dict(sex=1, age=.60, muscle=.90, weight=.42, height=.61, ideal=1., head=.94, shoulders=.010, morphs=mf('head-oval .3 chin-prominent .2 cheek-bones .3 nose-scale-vert .1')), skin='#cf8f78', eyes='#6a5a40', hair=None, brow=0, scalp=False, lines=dict(naso=.4, bag=.5, fore=.4, crow=.4), blush=.5)
    def f(o):
        t = o.ax - np.interp(o.v, [.0, .28, .50, .75, .92, 1.05], [.050, .072, .118, .150, .118, .080]); tb = o.ax - np.interp(o.v, [.0, .28, .50, .75, .92, 1.05], [.050, .070, .110, .140, .118, .080]); bk = np.where(o.fr > -.01, t, tb); sh = np.maximum((.16 - o.ta) * .25, np.maximum(.014 - np.abs(o.ta - 1.0) * .25, (o.ta - 1.52) * .25)); sh = np.maximum(sh, -o.ao_ - .020); lg = np.maximum((o.tl - 1.30) * .42, np.maximum(-o.lo - .024, .035 - np.hypot((o.tl - .98) * .42, 9 * (o.lf < 0)))); return o.pick(np.maximum(bk, np.where(np.abs(o.v - .23) < .06, .018 - np.abs(o.v - .23) * H_, -9)), sh, lg), -1., -1.
    s = suit(a, f, suitm('#a3232b', '#24222a', line=.0011, fold=.6, gloss=.10, gpow=40, rim=1.3), hands=True, legs=1.99, off=.0058, soft=3, folds=.003, neck=(1.09, .045)); boots(a, LEATHER('#24222a'), 1.42, .010, '#131217', joints=.3); anatomy(a, .8, abs_=.6, off=.0080)
    lt = LEATHER('#5a4032'); belt(a, .24, lt, .026, .008, .011, oid=9); pouches(a, .24, (38, 62, 88, -38, -62, -88), lt, .024, .050, .024); P_, N = path_on(a, [(0, .24), (0, .23)], None, .021); d = place(lathe([(0, .006), (.026, .006), (.029, .002), (.029, -.004), (0, -.004)], 28, 'z'), P_[0], qmq(N[0])); a.add(d, *near(a, np.repeat(P_[:1], len(d.P), 0)), mat('flat', '#a3232b', gloss=.3, gpow=20), 24); bar = place(box((0, 0, .008), (.0030, .025, .001)), P_[0], qmq(N[0])); a.add(bar, *near(a, np.repeat(P_[:1], len(bar.P), 0)), mat('flat', '#15141a'), 25)
    for sd in (1, -1): [strap(a, [(g * .12, .98), (g * .02, .74), (-g * .10, .46), (-g * .13, .26)], lt, .013, .004, .013, side=sd, oid=11 + (g > 0)) for g in (1, -1)]
    [katana(a, LEATHER('#26242b', gloss=.4), LEATHER('#8c2a30'), g, 68 + 3 * (g > 0)) for g in (1, -1)]; limb(a, lt, .55, .014, .011, .005, leg=True, sides=(-1,), oid=33); pocket(a, .070, .60, .030, .056, lt, .016, s, True, FE())
    if m_:
        def g(M_): x, y = np.abs(M_[:, 0]), M_[:, 1]; d = 1 - np.sqrt(((x - 33 - (y - 36) * .10) / 23) ** 2 + ((y - 34) / 31) ** 2); return np.where(M_[:, 2] > 0, d * 22 / 1000, -.02), -1., -1.
        c = headwrap(a, .0056, m=suitm('#a3232b', '#24222a', line=.0011, fold=0, gloss=.10, gpow=40, rim=1.3)); paintwrap(c, g); a.brow = []; lens(a, c, [(17, 33), (28, 29.5), (41, 33), (47, 40), (38, 44.5), (25, 42)], mat('flat', '#eceff0', gloss=.2, gpow=20, line=.6), None, squeeze=.62, off=1.4); h, k = headframe(a); kn = h + np.array([0, 44, -112]) / 1000 * k; a.onhead(join([ball(kn, .010 * k, 7, (1.3, .9, .9))]), mat('flat', '#a3232b', '#5d1420'), 43)
    else:
        r = np.random.default_rng(3); w = np.zeros(len(MAP))
        for _ in range(26): x, y, z = r.uniform(-75, 75), r.uniform(-60, 140), r.uniform(-90, 100); q = r.uniform(7, 15); w = np.maximum(w, ss(q, q * .45, np.linalg.norm(MAP - [x, y, z], axis=1)))
        w = (w * (ISHEAD > .4) * .55)[:, None]; a.A[:, 4:7] = a.A[:, 4:7] * (1 - w) + np.array([.78, .52, .50]) * w
    return a
@role
def logan(v=''):
    """the last of his X-Men, once already"""
    m_ = v in ('maschera', 'artigli'); a = Actor('logan', dict(sex=1, age=.68, muscle=1., weight=.55, height=.50, ideal=.8, head=.97, shoulders=.016, morphs=mf('head-square .45 chin-width .35 chin-prominent .3 measure-neck-circ .8 cheek-bones .45 cheek-volume -.25 nose-hump .35 nose-scale-horiz .15 eyebrows-trans-down .5 lowerarm-muscle .7')), skin='#d59f7c', eyes='#7a6a48', hair='#2b2220', brow=1.35, lines=dict(naso=.6, bag=.5, fore=.45, frown=.7, crow=.5, hollow=.35), blush=.25, lidw=.85, scalp=not m_, hairdo=S.several(*(([] if m_ else [S.short(lambda p, s_: np.stack([np.sign(p[:, 0]) * (.55 * ss(28, 60, np.abs(p[:, 0]))), .75 * ss(40, 90, p[:, 1]) + .25, -.95 + 0 * p[:, 0]], 1), L=lambda q: .050 + .046 * ss(34, 62, abs(q[0])) * ss(46, 84, q[1]) * ss(-70, -20, q[2]), n=360, w=.0076, height=.014, jitter=.15, wander=.10, hi='#6a5548')]) + [fullbeard(.013, 900, .0022, None, .9, moust=False, mask=np.where(np.abs(MAP[:, 0]) > np.interp(MAP[:, 1], [-70, -45, -20, 0, 30], [25, 22, 25, 38, 48]), BEARD, -9))])))
    def f(o):
        t = np.interp(o.v, [.05, .30, .60, .85, 1.05], [.030, .078, .098, .120, .10]) - o.ax; zig = .012 * (np.abs(((o.v * 3.2) % 1) - .5) * 4 - 1); side = -(t + 0) ; f1 = o.pick(np.where(o.v > .20, side + 0 * zig, .026 - np.abs(o.v - .02) * H_ * .55 + (o.ax - .055)), np.maximum((.55 - o.ta) * .25, (o.ta - 1.18) * .25), np.maximum((o.tl - 1.16) * .42, -.5)); return f1, o.pick(-1., .008 - np.abs(np.abs(o.ta - 1.18) * .25 - .0) * 1. if False else -1., -1.), -1.
    s = suit(a, f, suitm('#e0ad2f', '#2b4a86', '#1c2f5c', line=.0012, fold=.5, gloss=.10, gpow=40, rim=1.2), arms=.62 if v in ('', 'lame') else 1.95, legs=1.99, off=.0050, soft=2, neck=(1.05, .07)); boots(a, mat('flat', '#2b4a86', '#172a55', gloss=.12, gpow=30, fold=.5), 1.16, .011, '#141d33', joints=.3); anatomy(a, .9, abs_=.8, off=.0072)
    if v not in ('', 'lame'): gloves(a, mat('flat', '#2b4a86', '#172a55', gloss=.12, gpow=30, fold=.5), 1.30, .0080)
    else: put(a, shell(a, zone(arms=2.1, arm0=1.62, hands=True), .0045, 1, cover=False, joints=0, cut=trim(arm0=1.70)), LEATHER('#2b4a86', '#172a55'), 34)
    for t in (.10,): pass
    belt(a, .235, mat('flat', '#a8343a', '#651d2a', gloss=.2, gpow=24), .026, .007, .010, oid=9, buckle=(.030, .028, GOLD()))
    for g in (1, -1): # the fins on the hips and on the shoulders, tiger stripes on the sides
        for i in range(3): seam(a, [(g * (.150 - .004 * i), .62 - .13 * i), (g * (.112 - .006 * i), .585 - .13 * i), (g * (.088 - .002 * i), .60 - .13 * i)], .0052 - .0006 * i, .0068, s, col=(.08, .09, .14)); seam(a, [(g * (.150 - .004 * i), .62 - .13 * i), (g * (.112 - .006 * i), .585 - .13 * i), (g * (.080 - .002 * i), .60 - .13 * i)], .0052 - .0006 * i, .0068, s, side=-1, col=(.08, .09, .14))
    if v in ('artigli', 'lame'): blades(a)
    if m_:
        cut_ = lambda M_: np.where(M_[:, 2] > 0, M_[:, 1] - np.interp(np.abs(M_[:, 0]), [0, 9, 15, 30, 54, 70], [-13, -13, -15, -24, -40, -70]), 20.)
        def blk(M_): x, y, z = np.abs(M_[:, 0]), M_[:, 1], M_[:, 2]; b = np.maximum.reduce([24 - np.hypot((x - 34 - (y - 36) * .35) * .95, (y - 40) * 1.05), np.minimum(np.minimum(y - 40 - (x - 34) * .4, 110 - y), 20 - np.abs(x - 44 - (y - 40) * .22))]); return np.where(z > -30, b, -20) / 1000, -1., -1.
        c = headwrap(a, .0048, nose=.25, keep=cut_, m=None); paintwrap(c, blk); a.add(c.mesh, c.wi, c.ww, suitm('#e0ad2f', '#23222b', line=.0011, fold=0, gloss=.10, gpow=40, rim=1.2), 40); h, k = headframe(a); a.brow = []
        for g in (1, -1): Q = np.array([(g * 50, 62, 34), (g * 74, 102, -4), (g * 96, 150, -46)], float); fin = []; w0 = [.030, .024, .0012]; ax = nz(np.array([g * .25, -.45, -.85])); X = np.stack([h + Q / 1000 * k + ax * np.array(w0)[:, None] * k, h + (Q + [g * 5, 0, 3]) / 1000 * k, h + Q / 1000 * k - ax * np.array(w0)[:, None] * k * .5, h + (Q - [g * 5, 0, 3]) / 1000 * k], 1); fn = flatmesh(grid(X, closed_v=True)); a.onhead(fn, mat('flat', '#23222b', '#121118', gloss=.15, gpow=30, rim=1.3), 42)
        lens(a, c, [(15.5, 32), (28, 28.5), (42, 34), (52, 44), (40, 44.5), (25, 41.5)], mat('flat', '#eceff0', gloss=.2, gpow=20, line=.6), None, squeeze=.5, off=1.2); a.masked = False; a.half = dict(wing=0)
    return a

# ---------------------------------------------------------------- behind the doors of the Vault, and in photographs
@role
def wanda(v=''):
    """a street of little houses, two children: she knows that it is false, and she stayed"""
    a = Actor('wanda', dict(sex=0, age=.565, muscle=.45, weight=.36, height=.50, ideal=.95, cup=.42, head=.96, morphs=mf('head-oval .5 cheek-bones .6 chin-triangle .3 nose-scale-horiz -.2 nose-point-up .15 eye-scale .35 mouth-upperlip-volume .3 mouth-scale-horiz -.1')), skin='#ecc4aa', eyes='#6f7f5a', hair='#6e3524', browc='#4a2418', brow=.95, lidw=1.4, lips='#a8443f', lines=dict(naso=.08, bag=.3), blush=.25,
              hairdo=lambda a: S.locks(a, S.fall(-8), 480, lambda q: .36 if q[2] < 20 else .31, .0086, height=.012, lift=.12, cling=.95, grav=1.2, curl=.012, freq=1.6, seg=13, back_bone='spine01', wander=.16, hi='#a85c3a'))
    if v == 'scarlatta':
        r = cloth('#8f1f2c', '#4a0f20', fold=.7, rim=1.2); r0 = cloth('#8f1f2c', '#4a0f20', fold=0, rim=1.2); d = cloth('#5a1424', '#300a18', fold=.7); top(a, d, .0, 1.95, .007, .004, oid=2, neck=(1.03, .12)); s = put(a, shell(a, zone(torso=(.0, 1.2)), .013, 6, folds=.003, cut=trim(hem=.16, neck=(.90, .02), vee=(.60, .03))), r, 3); [seam(a, [(g * .03, .72), (g * .060, .50), (g * .040, .24)], .0018, .017, s) for g in (1, -1)]; seam(a, [(0, .58), (0, .22)], .0014, .017, s); belt(a, .235, LEATHER('#3a0f1c'), .016, .005, .017, oid=9)
        put(a, shell(a, zone(arms=2.05, arm0=1.12), .010, 3, cover=False, cut=trim(arm0=1.20, sl=1.96)), LEATHER('#6d1826', '#3a0f1c'), 30); a.sheets = [skirt(a, r0, cloth('#4a0f20', fold=0), v=.22, L=.92, arc=(34, 326), nv=52, flare=1.5, off=.016, oid=10, pleats=11, depth=.020), cape(a, r0, cloth('#c23a3a', fold=0), L=1.40, flare=1.6, spread=134, depth=.026, thick=.018, fat=1.15, over=True)]; pants(a, d, .3, 1.6, .007, .004); boots(a, LEATHER('#4a1220'), 1.05, .010, '#1c0a10', joints=.3)
        h, k = headframe(a); z = front_depth(a, 4.); L_ = np.array([(0, 84), (15, 76), (30, 71), (48, 71), (60, 76), (66, 118), (61, 98), (50, 84), (32, 82), (16, 90), (0, 104)], float); L_ = np.vstack([L_, L_[-2:0:-1] * [-1, 1]]); p, f_, zz = sheet_of(lambda q: poly(q, L_), L_.min(0) - 2, L_.max(0) + 2, lambda q: np.maximum(z(np.c_[q[:, 0], np.minimum(q[:, 1], 84)]) - np.maximum(0, q[:, 1] - 84) * .30, -40) + 3, 1.4); full, _ = solid(h + np.c_[p, zz] / 1000 * k, f_, .004); a.onhead(full, mat('flat', '#a3202e', '#5a1020', gloss=.35, gpow=22, rim=1.2), 41); a.chaos = True
        return a
    c = cloth('#a8505a', '#642c3e', fold=1.); top(a, cloth('#efe6d8', fold=.5), .1, .3, .007, .003, oid=2, neck=(1.02, .11)); j = top(a, c, -.03, 1.92, .017, .011, oid=3, open=(.050, .045, .060), soft=9); buttons(a, .047, .06, .44, 4, cloth('#5a2a34'), .008, .021); a.sheets = [skirt(a, cloth('#4f5a74', '#2f3650', fold=0), None, v=.24, L=.62, nv=54, flare=1.7, off=.012, oid=10, pleats=11, depth=.018)]; shoes(a, LEATHER('#5a3a34'), .006); put(a, shell(a, zone(legs=2.1, leg0=.9), .004, 1, cover=False, shoe=False, cut=trim(leg=2.0, leg0=1.0)), cloth('#3a3040'), 6); limb(a, GOLD(), 1.95, .003, .004, .003, sides=(1,), oid=22); return a
def _twin(name, hair, hi, shirt, comb, seed):
    a = person(name, 1, .150, .5, .4, .42, '#eac0a2', hair, '#5f7a6a' if name == 'billy' else '#5a86a8', KID, S.short(comb, L=.046, n=290, w=.0074, height=.012, jitter=.2, hi=hi, wander=.2, cling=1.), head=1.07, blush=.5, seed=seed); return a
@role
def billy(v=''):
    a = _twin('billy', '#3a2720', '#7a5a48', None, S.part_at(18, .6, .3), 3); t = cloth('#8f2f3a', '#551b2a', fold=1.); top(a, t, -.05, .55, .012, .007, neck=(1.03, .07)); [belt(a, q, cloth('#e2dccf', fold=.4), .018, .002, .0135, src=None, oid=30 + i) for i, q in enumerate((.62, .40))] if False else None; pants(a, cloth('#4a5a78', '#2b3650', fold=1.), .3, 1.02, .012, .008); shoes(a, cloth('#3a3f52', fold=0), .008, '#e6e0d6'); put(a, shell(a, zone(legs=2.1, leg0=1.5), .004, 1, cover=False, shoe=False, cut=trim(leg=2.0, leg0=1.62)), cloth('#e2dccf'), 6); return a
@role
def tommy(v=''):
    a = _twin('tommy', '#c9b48a', '#f0e2bb', None, S.back(.8, .3), 5); t = cloth('#4f8a78', '#2c5552', fold=1.); top(a, t, -.05, .55, .012, .007, neck=(1.03, .07)); pants(a, cloth('#7a6a50', '#4c4240', fold=1.), .3, 1.02, .012, .008); shoes(a, cloth('#b0483a', fold=0), .008, '#e6e0d6'); put(a, shell(a, zone(legs=2.1, leg0=1.5), .004, 1, cover=False, shoe=False, cut=trim(leg=2.0, leg0=1.62)), cloth('#e2dccf'), 6); freckles(a, 40, .22, 4); return a
@role
def peggy(v=''):
    """asleep in the Vault; when she wakes, she asks for her son"""
    a = Actor('peggy', dict(sex=0, age=.625, muscle=.48, weight=.42, height=.50, ideal=.95, cup=.52, head=.96, morphs=mf('head-oval .5 cheek-bones .4 cheek-volume .1 nose-scale-horiz -.15 nose-hump .1 nose-scale-vert .1 chin-prominent .15 mouth-upperlip-volume .25 mouth-lowerlip-volume .3')), skin='#eac2a6', eyes='#5a3f2a', hair='#4a2d20', browc='#33201a', brow=1.0, lidw=1.45, lips='#b0302f', lines=dict(naso=.18, bag=.15, crow=.15), blush=.3,
              hairdo=S.several(lambda a: S.locks(a, S.part_at(26, .35, .4), 420, .135, .0088, height=.012, lift=.2, cling=.9, grav=.5, curl=.016, freq=1.3, seg=12, jitter=.08, wander=.06, hi='#8a5c42', back_bone='neck01')))
    n = cloth('#2f4368', '#1a2745', fold=.9); top(a, cloth('#ece5d8', fold=.6), .2, .3, .008, .003, oid=2, neck=(1.05, .08)); j = top(a, n, .0, 1.90, .014, .007, oid=3, vee=(.60, .055), soft=7); collar(a, cloth('#ece5d8'), .024, .040, 16, .024, off=.010); belt(a, .27, n, .016, .005, .016, oid=9, buckle=(.016, .016, GOLD())); buttons(a, .0, .34, .56, 3, GOLD(), .0075, .018)
    for g in (1, -1): P_, N = path_on(a, [(g * .058, .96), (g * .068, .82), (g * .030, .68), (g * .004, .60)], j, .017); q = slab(P_, N, np.interp(np.linspace(0, 1, len(P_)), [0, .45, 1], [.016, .026, .003]), .003); a.add(q, *near(a, q.P), n, 5 + (g > 0)); pocket(a, g * .078, .78, .026, .030, n, .017, j, True, GOLD(), oid=17 + 3 * (g > 0))
    a.sheets = [skirt(a, cloth('#2f4368', '#1a2745', fold=0), None, v=.245, L=.60, nv=50, flare=1.22, off=.013, oid=10, pleats=5, depth=.008)]; shoes(a, LEATHER('#5a2a26'), .005, '#2a1412'); put(a, shell(a, zone(legs=2.1, leg0=.9), .003, 1, cover=False, shoe=False, cut=trim(leg=2.0, leg0=1.0)), mat('flat', '#c99a80', '#7f5a50', fold=0, gloss=.1), 6); return a
def hammer(a, side='R', oid=62):
    """short handle, square head, a leather strap"""
    b = a.b; S_ = side; w, f = b.h[BN[f'wrist.{S_}']], b.h[BN[f'finger3-1.{S_}']]; ax = nz(b.h[BN[f'finger2-1.{S_}']] - b.h[BN[f'finger5-1.{S_}']]); k = b.height / 1.75; pn = nz(np.cross(nz(f - w), ax)); pn = pn if pn[1] < 0 else -pn; o = w + (f - w) * .92 + pn * .030 * k; R = np.stack([nz(f - w), ax, np.cross(nz(f - w), ax)], 1); hd = flatmesh(extrude8(.088, .066, .066)); st = mat('flat', '#8f98a4', '#4c5566', gloss=.4, gpow=26, rim=1.2, line=1.1); rigid(a, placed(hd, R @ RY(90), o + ax * .30 * k, k), st, f'wrist.{S_}', oid); hl = tube(np.array([o - ax * .11 * k, o + ax * .24 * k]), .0145 * k, 10); rigid(a, hl, LEATHER('#6b4a32'), f'wrist.{S_}', oid + 1); pm = place(ball((0, 0, 0), .020, 6), o - ax * .118 * k, ID, k); rigid(a, pm, st, f'wrist.{S_}', oid + 2)
def extrude8(l, h, d):
    """a block with cut corners: half length along x, half height, half depth"""
    c = .30; r = []
    for x, s_ in ((-l, .80), (-l * .80, 1.), (l * .80, 1.), (l, .80)): r.append([(x, y * h * s_, z * d * s_) for y, z in ((1, 1 - c), (1 - c, 1), (-1 + c, 1), (-1, 1 - c), (-1, -1 + c), (-1 + c, -1), (1 - c, -1), (1, -1 + c))])
    m = grid(np.array(r), closed_v=True); m = m if (m.N * m.P).sum() > 0 else grid(np.array(r), closed_v=True, flip=True); cp = []
    for q, sg in ((r[0], -1), (r[-1], 1)): P_ = np.array(q); t = Mesh(np.vstack([P_, P_.mean(0)]), [(i, (i + 1) % 8, 8) for i in range(8)]); cp.append(t if t.N[-1][0] * sg > 0 else Mesh(t.P, t.T[:, ::-1]))
    return join([m] + cp)
@role
def thor(v=''):
    """he left a hammer and a question"""
    a = Actor('thor', dict(sex=1, age=.63, muscle=1., weight=.60, height=.74, ideal=1., head=.92, shoulders=.026, morphs=mf('head-square .3 chin-width .2 chin-prominent .3 cheek-bones .4 nose-scale-horiz .1 nose-greek .3 measure-neck-circ .5 eyebrows-trans-down .3')), skin='#e0aa86', eyes='#4f86c0', hair='#d2a964', browc='#8a6530', brow=1.2, lines=dict(naso=.35, bag=.3, fore=.25, crow=.3), blush=.25,
              hairdo=S.several(lambda a: S.locks(a, S.back(.35, .06), 430, lambda q: .24 if q[1] > 60 else .19, .0088, height=.012, cling=.85, grav=.9, seg=11, hi='#f6dca0', back_bone='spine01', wander=.12), fullbeard(.020, 520, .0032)))
    st = mat('metal', '#5d6774', '#e8edf2', '#a9b3bf', '#2b303c', p=(.3, .85, 0, 0, 0), rim=1.2, line=1.1); lt = LEATHER('#33363f', '#1b1c24'); top(a, lt, -.02, .30, .014, .004, oid=2, neck=(1.03, .06)); cu = put(a, shell(a, zone(torso=(.30, 1.2), arms=.6), .021, 12, folds=0, cut=trim(hem=.52, neck=(.99, .07), wide=.160)), st, 3); [seam(a, [(g * .02, .60), (g * .09, .58), (g * .145, .66)], .002, .024, cu) for g in (1, -1)]; seam(a, [(0, .92), (0, .54)], .0016, .024, cu)
    for x, y in ((.060, .84), (.060, .70), (.056, .57)):
        for g in (1, -1): P_, N = path_on(a, [(g * x, y), (g * x, y - .01)], cu, .003); d = place(lathe([(0, .007), (.018, .006), (.024, .002), (.024, -.004), (0, -.004)], 24, 'z'), P_[0], qmq(N[0])); a.add(d, *near(a, np.repeat(P_[:1], len(d.P), 0)), mat('flat', '#c3cad4', '#66707f', gloss=.45, gpow=20, rim=1.1), 20)
    put(a, shell(a, zone(arms=2.05, arm0=1.0), .007, 2, folds=0, cover=False, cut=trim(arm0=1.10, sl=1.94)), mat('metal', '#5d6774', '#e8edf2', '#a9b3bf', '#2b303c', p=(.3, .85, 0, 22., .5), rim=1.2), 30); belt(a, .25, LEATHER('#5a4030'), .034, .008, .018, oid=9, buckle=(.040, .036, GOLD())); pants(a, lt, .28, 1.6, .010, .006); boots(a, LEATHER('#4a3a30'), 1.10, .014, '#1c1714', joints=.3); limb(a, st, 1.18, .030, .018, .007, leg=True, oid=33); limb(a, GOLD(), 1.62, .012, .018, .006, leg=True, oid=34)
    r = cloth('#a8282f', '#5a1524', fold=0, rim=1.1); a.sheets = [skirt(a, LEATHER('#3b3d48', '#20212b', fold=0), None, v=.24, L=.34, arc=(-150, 150), nv=46, nu=9, flare=1.2, off=.020, oid=10, pleats=13, depth=.010), cape(a, r, cloth('#7a1f2a', fold=0), L=1.46, flare=1.5, spread=128, depth=.026, thick=.024, fat=1.25, over=True)]
    X = a.sheets[1].X0.reshape(a.sheets[1].nu, a.sheets[1].nv, 3)
    for j in (3, -4): c = X[3, j]; d = place(lathe([(0, .012), (.026, .011), (.034, .004), (.034, -.004), (0, -.004)], 26, 'z'), c + nz(np.array([c[0] * 1.2, .35, .3])) * .012, qmq(nz(np.array([c[0] * 1.2, .45, .5])))); a.add(d, *near(a, np.repeat(c[None], len(d.P), 0)), st, 24)
    if v != 'mani': hammer(a)
    return a
@role
def loki(v=''):
    a = Actor('loki', dict(sex=1, age=.61, muscle=.55, weight=.30, height=.64, ideal=.95, head=.94, morphs=mf('head-oval .5 head-rectangular .2 cheek-bones .6 cheek-volume -.35 nose-scale-vert .35 nose-greek .3 nose-point-width -.3 chin-prominent .2 forehead-scale-vert .3 mouth-scale-horiz .15')), skin='#e8cbb4', eyes='#5a8f86', hair='#15131a', brow=1.0, lidw=1.1, lines=dict(naso=.25, bag=.35, hollow=.4), blush=.08, hairdo=S.short(S.back(.30, .02), L=lambda q: .135 if q[1] > 40 else .10, n=460, w=.0072, height=.008, cling=1.25, jitter=.08, wander=.05, hi='#4a4d5e', back_bone='neck01'))
    g = cloth('#2f5a40', '#17332b', fold=.9, rim=1.1); g0 = cloth('#2f5a40', '#17332b', fold=0, rim=1.1); k_ = LEATHER('#1f1f26', '#0f0f15'); gd = GOLD(); top(a, k_, .0, 1.94, .010, .005, oid=2, neck=(1.07, .05)); j = top(a, g, -.02, 1.20, .021, .008, oid=3, open=(.060, .080, .070), soft=9); collar(a, k_, .050, .02, 34, 0, off=.020, flare=.018, stand=True, v=1.0); belt(a, .27, k_, .024, .006, .022, oid=9, buckle=(.026, .022, gd))
    for q in (1, -1): seam(a, [(q * .072, .96), (q * .088, .62), (q * .070, .2)], .0028, .025, col=(.80, .60, .26)); strap(a, [(q * .055, .92), (q * .012, .70), (-q * .050, .46)], gd, .0045, .003, .013, oid=6 + (q > 0))
    put(a, shell(a, zone(arms=2.05, arm0=1.1), .013, 3, folds=0, cover=False, cut=trim(arm0=1.22, sl=1.90)), LEATHER('#2a2a32', '#15151b'), 30); [limb(a, gd, t, .006, .016, .004, oid=31) for t in (1.30, 1.55, 1.82)]; a.sheets = [skirt(a, g0, k_, v=.23, L=.74, arc=(26, 334), nv=52, flare=1.4, off=.021, oid=10, pleats=9, depth=.014)]; pants(a, cloth('#1f1f26', '#0f0f15', fold=.8), .28, 1.7, .009, .006); boots(a, k_, 1.15, .011, '#0c0c10', joints=.3)
    for q in (1, -1): P_, N = path_on(a, [(q * .150, .97), (q * .158, .955)], j, .008); pads(a, gd, .070, (1.0, .45, .95), .018, .004, oid=14, n=2, sides=(q,))
    if v == 'elmo':
        h, k = headframe(a); y_ = lambda x: np.interp(x, [0, 10, 30, 52, 66], [62, 60, 66, 60, 20]); c = headwrap(a, .009, soft=8, nose=1., keep=lambda M_: np.where(M_[:, 2] > 20, np.maximum(M_[:, 1] - y_(np.abs(M_[:, 0])), 0 * M_[:, 1] + np.abs(M_[:, 0]) - 58 - np.maximum(0, -M_[:, 1] - 20) * .3), np.minimum(M_[:, 1] + 40, 90)), m=mat('flat', '#d3a246', '#80561f', gloss=.5, gpow=20, rim=1.2, line=1.1), oid=41)
        for q in (1, -1): Q = catmull(np.array([(q * 24, 84, 88), (q * 40, 128, 112), (q * 50, 188, 100), (q * 54, 246, 52), (q * 50, 290, -8)], float), 6) / 1000 * k + h; t = tube(Q, np.linspace(.0135, .0014, len(Q)) * k, 12); a.onhead(t, mat('flat', '#dcab4c', '#80561f', gloss=.5, gpow=20, rim=1.2), 42)
    return a
def antsuit(a, helmet=False):
    def f(o): hw = np.interp(o.v, [.0, .25, .5, .8, 1.], [.040, .062, .105, .130, .09]); t = o.ax - hw; y_ = np.minimum(t, (.62 - o.v) * H_ * 0 + 1); sh = np.maximum(-o.ao_ - .010, (o.ta - 1.40) * .25); f1 = o.pick(np.where(o.fr > -.02, t, t - .02), sh, np.maximum(-o.lo - .012, (o.tl - 1.25) * .42)); return f1, -1., -1.
    s = suit(a, f, suitm('#a62c32', '#26262e', '#8f98a6', '#26262e', pipe=(-.009, .0026, 2), line=.0010, fold=.5, gloss=.14, gpow=34, rim=1.2), hands=True, legs=1.99, off=.0060, soft=3, folds=.002, neck=(1.10, .03)); boots(a, LEATHER('#26262e'), 1.30, .010, '#131217', joints=.3); belt(a, .245, FE('#7f8896'), .022, .008, .010, oid=9, buckle=(.030, .024, mat('light', '#d84a3e', glow=.35))); anatomy(a, .7, abs_=.4, off=.0082)
    for g in (1, -1): strap(a, [(g * .085, 1.0), (g * .070, .75), (g * .030, .55), (0, .50)], FE('#8a93a1'), .008, .005, .009, oid=11); strap(a, [(g * .085, 1.0), (g * .080, .7), (g * .06, .3)], FE('#8a93a1'), .008, .005, .009, side=-1, oid=12)
    if helmet:
        c = headwrap(a, .013, soft=14, nose=1.4, m=None, swell=lambda M_: 4 * ss(-10, 60, M_[:, 1])); fr = lambda M_: np.where(M_[:, 2] > 5, np.minimum(np.abs(M_[:, 0]) - 0, 9e9) * 0 + np.minimum(-22 - M_[:, 1], 40 - np.abs(M_[:, 0]) * .8), -20); paintwrap(c, lambda M_: (fr(M_) / 1000, .0022 - np.abs(np.abs(M_[:, 0]) - 16) / 1000 * (M_[:, 1] > 60) - 1. * (M_[:, 1] <= 60), -1.)); a.add(c.mesh, c.wi, c.ww, suitm('#a6adb8', '#4b515d', '#a62c32', line=.0011, fold=0, gloss=.35, gpow=20, rim=1.3), 40); a.brow = []; lens(a, c, [(13, 20), (30, 15), (47, 24), (55, 42), (46, 54), (28, 51), (15, 36)], mat('flat', '#c23a34', '#5a1520', gloss=.6, gpow=12), mat('flat', '#23232b'), 3.0, squeeze=.15, off=3.2)
        h, k = headframe(a)
        for g in (1, -1): t = tube(np.array([(g * 58, 60, 20), (g * 68, 110, 24), (g * 72, 156, 34)], float) / 1000 * k + h, np.array([.0032, .0024, .0018]) * k, 7); a.onhead(t, FE('#8a93a1'), 46); q = np.array([(g * 30, -40, 86), (g * 12, -58, 98)], float) / 1000 * k + h; a.onhead(tube(q, .0060 * k, 8), FE('#7f8896'), 47)
    return s
@role
def scott(v=''):
    """he is a photograph, and a place laid at the table"""
    a = Actor('scott', dict(sex=1, age=.66, muscle=.62, weight=.42, height=.48, ideal=.8, head=.97, morphs=mf('head-oval .3 head-square .2 chin-width .1 nose-point-up .1 cheek-volume -.1 eye-corner2-down .3 mouth-scale-horiz .15 mouth-angles-up .2')), skin='#dfb092', eyes='#6d7f58', hair='#3a2820', brow=1.05, stubble=.3, lines=dict(naso=.4, bag=.35, crow=.6, fore=.3), blush=.3, scalp=v != 'elmo', hairdo=None if v == 'elmo' else crop(S.back(.85, .25), L=.042, side=.016, y=80, height=.018, hi='#7d5f4c'))
    if v: antsuit(a, v == 'elmo'); return a
    h = cloth('#8a4038', '#54242c', fold=1.); top(a, cloth('#3f434c', fold=.5), .0, .4, .008, .004, oid=2, neck=(1.03, .07)); j = put(a, paint(shell(a, zone(torso=(-.20, 1.3), arms=2.1, neck=.08), .017, 9, folds=.010, cut=trim(hem=-.06, sl=1.90, neck=(1.04, .07), open=(.040, .036, .040)), cover=False), lambda o: (.0060 - np.abs(((o.pick(o.y, o.al, 0 * o.y)) / .038) % 1 - .5) * .038, .0060 - np.abs((np.where(o.arm, np.arctan2(o.af, o.ao_) * .045, o.x + .004) / .038) % 1 - .5) * .038, .0011 - np.minimum(np.abs(((o.pick(o.y, o.al, 0 * o.y)) / .038 + .5) % 1 - .5), np.abs((np.where(o.arm, np.arctan2(o.af, o.ao_) * .045, o.x + .004) / .038 + .5) % 1 - .5)) * .038)), suitm('#a34a40', '#6d2a30', '#6d2a30', '#d9b98a', line=0, fold=1., gloss=0), 3); collar(a, h, .026, .040, 22, .026, off=.018, v=1.03); pants(a, cloth('#46536e', '#2a3148', fold=1.), .29, 2.02, .012, .009); shoes(a, LEATHER('#5a4030'), .008); return a
@role
def james(v=''):
    """twelve years old"""
    a = Actor('james', dict(sex=1, age=.232, muscle=.46, weight=.38, height=.52, ideal=.8, head=1.03, morphs=mf('eye-scale .5 nose-scale-vert -.35 nose-volume -.4 nose-point-up .3 chin-height -.2 chin-prominent .05 cheek-volume .2 head-round .1 head-square .15 eyebrows-trans-up .1')), skin='#e6b594', eyes='#5a3f2a', hair='#7a5a38', browc='#553a24', brow=.95, blush=.45, lines=dict(wing=.7, under=.5, crease=.8), hairdo=S.short(S.part_at(22, .5, .35), L=.044, n=290, w=.0074, height=.010, jitter=.15, wander=.12, cling=1.1, hi='#b8935e')); freckles(a, 26, .16, 7)
    def f(o): w = (o.pick(o.y, o.al, 0 * o.y) / .044) % 1; return .011 - np.abs(w - .5) * .044, -1., -1.
    z = zone(torso=(-.20, 1.3), arms=.8, neck=.08); put(a, paint(shell(a, z, .011, 6, folds=.006, cut=trim(hem=-.07, sl=.62, neck=(1.03, .07))), f), suitm('#ddd5c5', '#3f5f8f', line=0, fold=.8, gloss=0), 1); neckband(a, cloth('#3f5f8f'), .013, .010) if False else None; pants(a, cloth('#6a5a44', '#40383a', fold=1.), .3, 2.02, .012, .008); shoes(a, cloth('#8a3a34', fold=0), .008, '#e6e0d6'); return a
@role
def franklin(v=''):
    """he believes he is an orphan; he builds very small worlds inside glass jars"""
    a = person('franklin', 1, .135, .52, .38, .42, '#efc8ac', '#dcbf84', '#5b8fc0', KID + ' eye-scale .2 head-oval .2', S.short(S.part_at(-20, .5, .3), L=.046, n=300, w=.0074, height=.010, jitter=.12, hi='#fff0c4', wander=.12, cling=1.15), head=1.08, blush=.5, browc='#9a7a44')
    p = cloth('#46618c', '#28395f', fold=.8); sil = FE('#bfc7d0'); t = top(a, p, -.03, 1.92, .012, .007, neck=(1.04, .05)); collar(a, cloth('#e2ddd2'), .022, .046, 10, .010, off=.010); buttons(a, 0, .12, .86, 5, sil, .0062, .016); belt(a, .25, LEATHER('#2b2f3e'), .012, .004, .014, oid=9, buckle=(.013, .013, sil)); limb(a, cloth('#e2ddd2'), 1.86, .010, .013, .003, oid=22); pants(a, cloth('#2f3a56', '#1b2238', fold=.8), .3, 1.08, .011, .007); put(a, shell(a, zone(legs=2.1, leg0=.9), .005, 1, cover=False, shoe=False, cut=trim(leg=2.0, leg0=1.12)), cloth('#e2ddd2'), 6); shoes(a, LEATHER('#2a2830'), .007); P_, N = path_on(a, [(.052, .74), (.052, .73)], t, .003); d = place(lathe([(0, .004), (.011, .0035), (.012, 0), (0, -.002)], 18, 'z'), P_[0], qmq(N[0])); a.add(d, *near(a, np.repeat(P_[:1], len(d.P), 0)), sil, 24)
    if v == 'barattolo': jar(a)
    return a
def jar(a, side='L', oid=76):
    """a world under glass"""
    b = a.b; k = 1.; w, f = b.h[BN[f'wrist.{side}']], b.h[BN[f'finger3-1.{side}']]; ax = nz(b.h[BN[f'finger2-1.{side}']] - b.h[BN[f'finger5-1.{side}']]); d = nz(f - w); pn = nz(np.cross(d, ax)); pn = pn if pn[1] < 0 else -pn; o = w + d * .055 + pn * .052; up = nz(ax + np.array([0, .9, 0])); x = nz(np.cross(up, d)); R = np.stack([x, up, np.cross(x, up)], 1); bone = f'wrist.{side}'
    P0 = lambda m: placed(m, R, o - up * .055); gl = P0(lathe([(.0, .001), (.040, .002), (.044, .010), (.044, .088), (.036, .100), (.036, .106)], 24, 'y')); lid = P0(lathe([(0, .122), (.038, .121), (.039, .118), (.039, .106), (0, .105)], 24, 'y')); sea = P0(lathe([(0, .030), (.041, .030), (.041, .004), (0, .004)], 24, 'y')); r = np.random.default_rng(4); isl = P0(join([place(ball((0, 0, 0), .020, 7, (1., .75, .9)), (.006, .030, .002)), place(ball((0, 0, 0), .011, 6, (1, 1.1, 1)), (-.016, .031, .010))])); tr = P0(join([place(ball((0, 0, 0), .0060, 5, (1, 1.3, 1)), (r.uniform(-.008, .018), .048 + r.uniform(-.003, .002), r.uniform(-.010, .012))) for _ in range(5)])); sun_ = P0(place(ball((0, 0, 0), .0052, 6), (-.014, .078, -.004)))
    rigid(a, sea, mat('flat', '#3f8fb8', '#1f4f7a', gloss=.4, gpow=16), bone, oid); rigid(a, isl, mat('flat', '#7a9a55', '#4a5f40'), bone, oid + 1); rigid(a, tr, mat('flat', '#3f7a4a', '#234a34'), bone, oid + 2); rigid(a, sun_, mat('light', '#ffd98a', glow=1.), bone, oid + 3); rigid(a, lid, FE('#b9a05a'), bone, oid + 4); g_ = mat('glass', '#d9eef2', '#ffffff', p=(9., .25, .55, .12), alpha=.10); a.add(gl, np.full((len(gl.P), 1), BN[bone], 'i4'), np.ones((len(gl.P), 1), 'f4'), g_, oid + 5, flags=FX)
